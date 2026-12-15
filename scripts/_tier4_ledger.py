"""Read the Tier 4 approval ledger without granting authority on parse errors."""

from __future__ import annotations

import os
import re
import unicodedata
from dataclasses import dataclass, field
from datetime import date, datetime, time, timedelta, timezone
from hashlib import sha256
from pathlib import Path
from typing import FrozenSet, Literal, Mapping, Optional, Union

from _common import is_separator_row, table_cells

_MARKER_SECTION = "Câu cấp mới / xác nhận lại / thu hồi / tạm ngừng"
_MARKER_HEADING = f"## {_MARKER_SECTION}"
GUIDE_LINE = (
    "Chỉ thêm, năm loại dòng (câu cấp mới · lời xác nhận lại sau tạm ngừng · lời thu hồi · dòng hiệu lực — chép nguyên văn kèm ngày giờ và mã phiên · dòng tạm ngừng kèm lý do, bằng chứng). "
    "Mỗi dòng là một dòng danh sách kết thúc bằng dấu máy: "
    "`<!-- tier4:grant id=G<n> model=<model> granted=<ISO> expires=<ISO> items=<danh sách> -->` · "
    "`<!-- tier4:resume at=<ISO> -->` · "
    "`<!-- tier4:revoke grant=G<n> at=<ISO> -->` · "
    "`<!-- tier4:effective items=<danh sách> at=<ISO> -->` · "
    "`<!-- tier4:suspend at=<ISO> -->`."
)
_HEADING = re.compile(r"^ {0,3}(#{1,2})[ \t]+(.+?)(?:[ \t]+#+)?[ \t]*$")
_MODEL_LABEL = r"^(?:- )?\*\*Model của lời cấp:\*\*"
_MODEL_VALUE = re.compile(_MODEL_LABEL + r"[ \t]+`([^`\s]+)`")
_MODEL = re.compile(r"[A-Za-z0-9._-]+")
_MARKER = re.compile(r"- (?P<prose>[^<>]+) <!-- tier4:(?P<body>[^\s<>]+(?:[ \t]+[^\s<>]+)*) -->\s*")
STOP_WORDS = {
    "revoke": ("revoke", "revocation", "revoking"),
    "suspend": ("suspend", "suspension"),
}
STOP_VALUES = (r"g[0-9]", r"[0-9]{8}")
_STOP_VALUE = rf"(?:{'|'.join(STOP_VALUES)})"
_STOP_GAP = r"[a-z0-9]{0,40}"
_STOP_PATTERNS = {
    kind: re.compile("|".join(
        f"tier4{word}|{word}{_STOP_GAP}{_STOP_VALUE}|{_STOP_VALUE}{_STOP_GAP}{word}"
        for word in words
    ))
    for kind, words in STOP_WORDS.items()
}
_RESERVED_KEYS = {"grant", "at", "items", "id", "model", "expires", "granted"}
_ALLOWED_NON_ASCII = "«»·–—“”‘’…"
_REQUIRED_KEYS = {
    "grant": {"id", "model", "granted", "expires", "items"},
    "effective": {"items", "at"},
    "revoke": {"grant", "at"},
    "suspend": {"at"},
    "resume": {"at"},
}
_GRANT_ID = re.compile(r"G[0-9]+")
_ITEMS = re.compile(r"[1-5](?:,[1-5])*")
_HASH = re.compile(r"[0-9a-fA-F]{64}")
_ISOTIME = re.compile(
    r"(?P<minute>[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2})"
    r"(?::(?P<second>[0-9]{2})(?:[.,](?P<fraction>[0-9]{1,6}))?)?"
    r"(?P<zone>Z|[+-](?:[01][0-9]|2[0-3])(?::?[0-5][0-9])?)"
)
_DEFAULT_ITEMS = frozenset({3, 4, 5})
_ROW_HEADER = [
    "Giờ",
    "Việc",
    "Việc S8 (1–5)",
    "Phán quyết",
    "File phán quyết",
    "Băm phán quyết",
    "Băm thứ được duyệt",
    "Băm rà bảo mật",
    "Đường + băm bản sao lưu",
    "Tên secret + cờ «cần xoay vòng»",
    "Mã phiên",
    "Model thật",
]
_EARLIEST_DAY_ZONE = timezone(timedelta(hours=14))
_LATEST_DAY_ZONE = timezone(timedelta(hours=-12))


class LedgerError(Exception):
    """A ledger-wide failure, identified by a stable reason code."""

    def __init__(self, reason_code: str) -> None:
        super().__init__(reason_code)
        self.reason_code: str = reason_code


class _YearOutOfRange(ValueError):
    """The timestamp year is outside the supported ledger range."""


@dataclass(frozen=True)
class Row:
    at: datetime
    task: str
    item: int
    verdict: str
    verdict_file: str
    verdict_sha: str
    subject_sha: str
    security_sha: Optional[str]
    session: str
    model: str


@dataclass(frozen=True)
class State:
    valid: bool
    reason_code: str
    grant_id: Optional[str]
    model: Optional[str]
    items: FrozenSet[int]


@dataclass(frozen=True)
class _Grant:
    grant_id: str
    model: str
    granted: datetime
    expires: datetime
    items: FrozenSet[int]


@dataclass
class Ledger:
    warnings: list[str] = field(default_factory=list)
    has_stray_stop_marker: bool = False
    has_future_stop_marker: bool = field(default=False, init=False)
    last_approval_table_line: Optional[int] = field(default=None, init=False)
    _grants: dict[str, _Grant] = field(default_factory=dict)
    _effective: list[tuple[datetime, FrozenSet[int]]] = field(default_factory=list)
    _revocations: list[tuple[datetime, str]] = field(default_factory=list)
    _interruptions: list[tuple[datetime, str]] = field(default_factory=list)
    _rows: list[Row] = field(default_factory=list)

    def state_at(self, moment: Union[datetime, date]) -> State:
        """Resolve the current grant and effective items at the supplied time."""
        if isinstance(moment, datetime) and moment.utcoffset() is None:
            raise LedgerError("bad_value")
        if self.has_stray_stop_marker:
            return State(False, "stray_stop_marker", None, None, frozenset())
        # Later ledger entries win ties between simultaneous grants.
        grant = max(
            (
                grant
                for grant in reversed(self._grants.values())
                if _arrived(grant.granted, moment, enabling=True)
            ),
            key=lambda grant: grant.granted,
            default=None,
        )
        if grant is None:
            return State(False, "not_yet", None, None, frozenset())
        if any(
            grant_id == grant.grant_id and _arrived(at, moment, enabling=False)
            for at, grant_id in self._revocations
        ):
            return State(False, "revoked", grant.grant_id, grant.model, frozenset())
        if _arrived(grant.expires, moment, enabling=False):
            return State(False, "expired", grant.grant_id, grant.model, frozenset())

        suspended = False
        for at, kind in sorted(self._interruptions, key=lambda event: (event[0], event[1] == "suspend")):
            if _arrived(at, moment, enabling=kind == "resume"):
                suspended = kind == "suspend"
        if suspended:
            return State(False, "suspended", grant.grant_id, grant.model, frozenset())

        effective = set(_DEFAULT_ITEMS)
        for at, items in self._effective:
            if _arrived(at, moment, enabling=True):
                effective.update(items)
        return State(True, "ok", grant.grant_id, grant.model, grant.items & effective)

    def usable_at(self, row: Row, moment: datetime) -> State:
        """Check the grant at signing and use, without any intervening stop."""
        if moment.utcoffset() is None or row.at > moment:
            return State(False, "bad_value", None, None, frozenset())

        item_error = f"item{row.item}_not_effective"
        signing = self.state_at(row.at)
        if not signing.valid:
            return signing
        if row.item not in signing.items:
            return State(False, item_error, signing.grant_id, signing.model, frozenset())
        if row.model != signing.model:
            return State(False, "grant_model_mismatch", signing.grant_id, signing.model, frozenset())

        stop = self.stops_between(row.at, moment)
        if stop is not None:
            return State(False, stop, signing.grant_id, signing.model, frozenset())
        assert signing.grant_id is not None
        if row.at <= self._grants[signing.grant_id].expires <= moment:
            return State(False, "expired", signing.grant_id, signing.model, frozenset())

        checkpoints = {moment}
        for grant in self._grants.values():
            checkpoints.update((grant.granted, grant.expires))
        for events in (self._effective, self._revocations, self._interruptions):
            checkpoints.update(at for at, _ in events)

        current = signing
        for at in sorted(at for at in checkpoints if row.at <= at <= moment):
            current = self.state_at(at)
            if not current.valid:
                return current
            if row.model != current.model:
                return State(False, "grant_model_mismatch", current.grant_id, current.model, frozenset())
            if row.item not in current.items:
                return State(False, item_error, current.grant_id, current.model, frozenset())
        return current

    def stops_between(self, start: datetime, end: datetime) -> Optional[str]:
        """Find any revocation or suspension in [start, end], with revocation first."""
        if any(start <= at <= end for at, _ in self._revocations):
            return "revoked"
        if any(kind == "suspend" and start <= at <= end for at, kind in self._interruptions):
            return "suspended"
        return None

    def rows_for(self, item: int, rel_tail: str) -> list[Row]:
        """Return valid rows matching the S8 item and verdict path suffix."""
        return [
            row
            for row in self._rows
            if row.item == item and path_tail_matches(row.verdict_file, rel_tail)
        ]

    def _add_marker(self, body: str, *, now: datetime, line_number: int) -> None:
        kind, fields = _marker_fields(body)
        if kind == "grant":
            grant_id = _grant_id(fields["id"])
            if grant_id in self._grants:
                raise LedgerError("duplicate_grant")
            if not _MODEL.fullmatch(fields["model"]):
                raise LedgerError("bad_value")
            granted = _time(fields["granted"])
            expires = _time(fields["expires"])
            if expires <= granted:
                raise LedgerError("bad_value")
            self._grants[grant_id] = _Grant(
                grant_id,
                fields["model"],
                granted,
                expires,
                _items(fields["items"]),
            )
            return

        at = _time(fields["at"])
        if kind in STOP_WORDS and at > now:
            self.has_future_stop_marker = True
            self.warnings.append(f"future_stop_marker: Dòng {line_number}: tier4:{kind} at={fields['at']}")
            at = now
        if kind == "effective":
            self._effective.append((at, _items(fields["items"])))
        elif kind == "revoke":
            self._revocations.append((at, _grant_id(fields["grant"])))
        else:
            self._interruptions.append((at, kind))

    def _add_row(self, cells: list[str], line_number: int) -> None:
        try:
            row = _parse_row(cells)
        except _YearOutOfRange as error:
            raise LedgerError("bad_value") from error
        except ValueError as error:
            self.warnings.append(f"line {line_number}: {error}")
        else:
            if row is not None:
                self._rows.append(row)

    def _scan_stray_stops(self, lines: list[tuple[int, str]]) -> None:
        raw = "\n".join(line for _, line in lines)
        stops = outside_stop_kinds(raw)
        self.has_stray_stop_marker = bool(stops)
        for kind in stops:
            pattern = _STOP_PATTERNS[kind]
            location = next(
                (f"Dòng {number}: " for number, line in lines if pattern.search(_squeeze(line))),
                "",
            )
            self.warnings.append(f"{location}tier4:{kind} nằm ngoài mục «{_MARKER_SECTION}».")


def ledger_path(env: Mapping[str, str] = os.environ) -> Optional[Path]:
    """Return the configured ledger path, if an OpcOS root is set."""
    root = env.get("OPCOS_ROOT")
    return Path(root) / "docs" / "plans" / "TIER4-APPROVALS.md" if root else None


def load(path: Path, now: Optional[datetime] = None) -> Ledger:
    """Parse grant history and approval rows from the given UTF-8 ledger."""
    return load_text(read_ledger_text(path), now=now)


def read_ledger_text(path: Path) -> str:
    """Read the ledger as UTF-8, preserving line endings."""
    try:
        return path.read_bytes().decode("utf-8")
    except FileNotFoundError as error:
        raise LedgerError("missing") from error
    except (OSError, UnicodeError) as error:
        raise LedgerError("bad_value") from error


def load_text(contents: str, now: Optional[datetime] = None) -> Ledger:
    """Parse grant history and approval rows from a ledger snapshot."""
    if now is None:
        now = datetime.now(timezone.utc)
    if now.utcoffset() is None:
        raise LedgerError("bad_value")
    contents = contents.replace("\r\n", "\n")
    if not valid_ledger_text(contents):
        raise LedgerError("bad_value")
    lines = contents.split("\n")
    body_start = _body_start(lines)
    if lines.count(_MARKER_HEADING) != 1 or _MARKER_HEADING in lines[:body_start]:
        raise LedgerError("bad_value")

    ledger = Ledger()
    in_marker_section = False
    guide_seen = False
    section = ""
    approval_header_pending = False
    declared_models: list[str] = []
    outside_lines: list[str] = []
    stop_lines: list[tuple[int, str]] = []
    for index, line in enumerate(lines):
        number = index + 1
        if in_marker_section and not line.startswith(("# ", "## ")):
            if not line.strip():
                continue
            if line == GUIDE_LINE and not guide_seen:
                guide_seen = True
                continue
            marker = _MARKER.fullmatch(line)
            if marker is None or not marker["prose"].strip():
                raise LedgerError("bad_value")
            prose = _squeeze(marker["prose"])
            kind = marker["body"].split(maxsplit=1)[0]
            if (
                _has_reserved_key_value(marker["prose"])
                or any(f"tier4{marker_kind}" in prose for marker_kind in _REQUIRED_KEYS)
                or any(pattern.search(prose) for pattern in _STOP_PATTERNS.values())
                or any(
                    word in prose
                    for stop_kind, words in STOP_WORDS.items() if stop_kind != kind
                    for word in words
                )
            ):
                raise LedgerError("bad_value")
            ledger._add_marker(marker["body"], now=now, line_number=number)
            if kind in STOP_WORDS:
                # Hide the row's own stop words without shortening the scan window.
                prose = re.sub("|".join(STOP_WORDS[kind]), lambda word: "x" * len(word[0]), prose)
            stop_lines.append((number, prose))
            continue

        if line != _MARKER_HEADING:
            outside_lines.append(line)
            stop_lines.append((number, line))
        if index < body_start:
            continue
        in_marker_section = line == _MARKER_HEADING
        heading = _HEADING.fullmatch(line)
        if heading:
            if approval_header_pending:
                raise LedgerError("bad_value")
            section = heading[2] if heading[1] == "##" else ""
            approval_header_pending = section == "Bảng duyệt"
        if section == "Lời cấp" and re.match(_MODEL_LABEL, line):
            model = _MODEL_VALUE.match(line)
            declared_models.append(model[1] if model else "")
        elif section == "Bảng duyệt" and line.lstrip().startswith("|"):
            ledger.last_approval_table_line = number
            cells = table_cells(line)
            if approval_header_pending:
                if cells != _ROW_HEADER:
                    raise LedgerError("bad_value")
                approval_header_pending = False
            elif cells is not None:
                ledger._add_row(cells, number)

    outside = "\n".join(outside_lines)
    if has_reserved_markup(outside) or _has_reserved_key_value(outside):
        raise LedgerError("bad_value")
    ledger._scan_stray_stops(stop_lines)
    if approval_header_pending or any(
        grant_id not in ledger._grants for _, grant_id in ledger._revocations
    ):
        raise LedgerError("bad_value")
    if not ledger._grants:
        raise LedgerError("no_grant")
    initial = ledger._grants.get("G1")
    if initial is not None and declared_models != [initial.model]:
        raise LedgerError("grant_model_mismatch")
    return ledger


def path_tail_matches(cell: str, rel_tail: str) -> bool:
    """Match complete, case-insensitive path components at the end of a path."""
    cell = _fold(cell.replace("\\", "/"), form=None).removeprefix("./")
    rel_tail = _fold(rel_tail.replace("\\", "/"), form=None).removeprefix("./")
    if not cell.strip() or rel_tail.strip() in {"", ".", "/"}:
        return False
    return cell == rel_tail or cell.endswith("/" + rel_tail)


def verdict_sha256(data: bytes) -> str:
    """Hash verdict bytes with LF endings so Git checkouts agree."""
    return sha256(data.replace(b"\r\n", b"\n")).hexdigest()


def _body_start(lines: list[str]) -> int:
    """Return the first body index after a delimited frontmatter block."""
    if lines[0].rstrip() == "---":
        return next((i + 1 for i, line in enumerate(lines[1:], 1) if line.rstrip() == "---"), 0)
    return 0


def valid_ledger_text(text: str) -> bool:
    """Check NFC and the ledger's closed character set."""
    return text == unicodedata.normalize("NFC", text) and all(
        _allowed_character(char) for char in text
    )


def _fold(text: str, *, form: Optional[Literal["NFKD", "NFKC"]] = "NFKD") -> str:
    """Fold scan text, retaining accents for quote and path comparisons."""
    if form is not None:
        text = unicodedata.normalize(form, text)
    if form == "NFKD":
        text = "".join(char for char in text if unicodedata.category(char) != "Mn")
        text = text.replace("đ", "d").replace("Đ", "d")
    return text.casefold()


def _allowed_character(char: str) -> bool:
    if char.isascii():
        return char == "\n" or (" " <= char <= "~" and char != "&")
    if char in _ALLOWED_NON_ASCII:
        return True
    return char.isalpha() and re.fullmatch(r"[a-z]", _fold(char)) is not None


def _squeeze(text: str) -> str:
    return re.sub(r"[^a-z0-9]", "", _fold(text))


def has_reserved_markup(text: str) -> bool:
    """Check for characters reserved for the ledger's machine section."""
    return any(char in text for char in "<[]")


def _has_reserved_key_value(text: str) -> bool:
    normalized = _fold(text)
    # Keep the last complete alphanumeric cluster across any separators before "=".
    previous_cluster = ""
    cluster_start = None
    for index, char in enumerate(normalized):
        if char.isalnum():
            if cluster_start is None:
                cluster_start = index
            continue
        if cluster_start is not None:
            previous_cluster = normalized[cluster_start:index]
            cluster_start = None
        if char == "=" and previous_cluster in _RESERVED_KEYS:
            return True
    return False


def outside_stop_kinds(text: str) -> list[str]:
    """Find stray stop patterns in text with machine comments removed."""
    squeezed = _squeeze(text)
    return [kind for kind, pattern in _STOP_PATTERNS.items() if pattern.search(squeezed)]


def normalize_quote(text: str) -> str:
    """Normalize Unicode, whitespace and case for comparison of grant quotes."""
    text = "".join(char for char in text if unicodedata.category(char) != "Cf")
    words = _fold(text, form="NFKC").split()
    return " ".join(words).replace(" :", ":")


def _marker_fields(body: str) -> tuple[str, dict[str, str]]:
    if not all(" " <= char <= "~" for char in body):
        raise LedgerError("bad_value")
    kind, *pairs = body.split()
    if kind not in _REQUIRED_KEYS:
        raise LedgerError("unknown_kind")

    required = _REQUIRED_KEYS[kind]
    fields: dict[str, str] = {}
    for part in pairs:
        key, separator, value = part.partition("=")
        if not separator or key not in required or not value or key in fields:
            raise LedgerError("bad_value")
        fields[key] = value
    if required - fields.keys():
        raise LedgerError("missing_key")
    return kind, fields


def _grant_id(value: str) -> str:
    if not _GRANT_ID.fullmatch(value):
        raise LedgerError("bad_value")
    return value


def _items(value: str) -> FrozenSet[int]:
    if not _ITEMS.fullmatch(value):
        raise LedgerError("bad_value")
    return frozenset(int(item) for item in value.split(","))


def _time(value: str) -> datetime:
    try:
        return _iso_datetime(value)
    except ValueError as error:
        raise LedgerError("bad_value") from error


def _iso_datetime(value: str) -> datetime:
    match = _ISOTIME.fullmatch(value)
    if match is None:
        raise ValueError("expected ISO 8601 time with timezone")
    stamp = match["minute"]
    if not 2000 <= int(stamp[:4]) <= 9000:
        raise _YearOutOfRange("expected year between 2000 and 9000")
    # Normalize the ISO forms that datetime.fromisoformat in 3.9 cannot read.
    if match["second"]:
        stamp += ":" + match["second"]
    if match["fraction"]:
        stamp += "." + match["fraction"].ljust(6, "0")
    zone = match["zone"]
    if zone == "Z":
        zone = "+00:00"
    elif len(zone) == 3:
        zone += ":00"
    elif len(zone) == 5:
        zone = zone[:3] + ":" + zone[3:]
    return datetime.fromisoformat(stamp + zone)


def _arrived(at: datetime, moment: Union[datetime, date], *, enabling: bool) -> bool:
    if isinstance(moment, datetime):
        return at <= moment
    # A date with no timezone represents every possible local occurrence of that date.
    if enabling:
        return at < datetime.combine(moment, time.min, tzinfo=_EARLIEST_DAY_ZONE)
    latest_start = datetime.combine(moment, time.min, tzinfo=_LATEST_DAY_ZONE)
    # Compare elapsed time so the end boundary also works for date.max.
    return at - latest_start < timedelta(days=1)


def _parse_row(cells: list[str]) -> Optional[Row]:
    if len(cells) != 12:
        raise ValueError(f"expected 12 approval cells, found {len(cells)}")
    if is_separator_row(cells):
        return None
    at = _iso_datetime(cells[0])
    if cells[2] not in {"1", "2", "3", "4", "5"}:
        raise ValueError("invalid S8 item")
    if cells[3] not in {"Đạt", "Không đạt"}:
        raise ValueError("invalid verdict")
    if any(value != "—" and not _HASH.fullmatch(value) for value in cells[5:8]):
        raise ValueError("invalid approval hash")
    return Row(
        at=at,
        task=cells[1],
        item=int(cells[2]),
        verdict=cells[3],
        verdict_file=cells[4],
        verdict_sha=cells[5],
        subject_sha=cells[6],
        security_sha=None if cells[7] == "—" else cells[7],
        session=cells[10],
        model=cells[11],
    )
