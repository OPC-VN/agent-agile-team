"""Read the Tier 4 approval ledger without granting authority on parse errors."""

from __future__ import annotations

import os
import re
import unicodedata
from dataclasses import dataclass, field
from datetime import date, datetime, time, timedelta, timezone
from hashlib import sha256
from pathlib import Path
from typing import FrozenSet, Iterator, Mapping, Optional, Union

from _common import body_lines, is_separator_row, mask_markdown, table_cells

_MARKER_SECTION = "Câu cấp mới / xác nhận lại / thu hồi / tạm ngừng"
_HEADING = re.compile(r"^ {0,3}(#{1,2})[ \t]+(.+?)(?:[ \t]+#+)?[ \t]*$")
_MODEL_LABEL = r"^(?:- )?\*\*Model của lời cấp:\*\*"
_MODEL_VALUE = re.compile(_MODEL_LABEL + r"[ \t]+`([^`\s]+)`")
_COMMENT_OPEN = re.compile(r"<!--")
_MARKER = re.compile(r"(?<!\\)<!--\s*(?P<prefix>tier4:)(?P<body>(?:(?!<!--|-->).)*)-->\s*")
_MARKER_PREFIX = re.compile(r"tier4:", re.IGNORECASE)
_REFERENCE_END = re.compile(r"<!--|-->|[`|]")
_STOP_KIND = re.compile(r"(?:revoke|suspend)(?=\s|$)", re.IGNORECASE)
_FIELD_VALUE = re.compile(r"(?<!\S)[a-z][a-z0-9_]*=\S+", re.IGNORECASE)
_PLACEHOLDER_VALUE = re.compile(r"(?<!\S)[a-z][a-z0-9_]*=[^<>\s]*<[^<>]+>[^<>\s]*(?=\s|$)", re.IGNORECASE)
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
        if _arrived(grant.expires, moment, enabling=False):
            return State(False, "expired", grant.grant_id, grant.model, frozenset())
        if any(
            grant_id == grant.grant_id and _arrived(at, moment, enabling=False)
            for at, grant_id in self._revocations
        ):
            return State(False, "revoked", grant.grant_id, grant.model, frozenset())

        suspended = False
        for at, kind in sorted(self._interruptions, key=lambda event: event[0]):
            if _arrived(at, moment, enabling=kind == "resume"):
                suspended = kind == "suspend"
        if suspended:
            return State(False, "suspended", grant.grant_id, grant.model, frozenset())

        effective = set(_DEFAULT_ITEMS)
        for at, items in self._effective:
            if _arrived(at, moment, enabling=True):
                effective.update(items)
        return State(True, "ok", grant.grant_id, grant.model, grant.items & effective)

    def rows_for(self, item: int, rel_tail: str) -> list[Row]:
        """Return valid rows matching the S8 item and verdict path suffix."""
        return [
            row
            for row in self._rows
            if row.item == item and path_tail_matches(row.verdict_file, rel_tail)
        ]

    def _add_marker(self, body: str) -> None:
        kind, fields = _marker_fields(body)
        if kind == "grant":
            grant_id = _grant_id(fields["id"])
            if grant_id in self._grants:
                raise LedgerError("duplicate_grant")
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
        if kind == "effective":
            self._effective.append((at, _items(fields["items"])))
        elif kind == "revoke":
            self._revocations.append((at, _grant_id(fields["grant"])))
        else:
            self._interruptions.append((at, kind))

    def _add_row(self, cells: list[str], line_number: int) -> None:
        try:
            row = _parse_row(cells)
        except ValueError as error:
            self.warnings.append(f"line {line_number}: {error}")
        else:
            if row is not None:
                self._rows.append(row)

    def _warn_misplaced_stops(self, line: str, number: int) -> None:
        for _, body in _marker_references(line):
            kind = _STOP_KIND.match(body)
            if kind is None or _PLACEHOLDER_VALUE.search(body):
                continue
            self.warnings.append(f"Dòng {number}: tier4:{kind[0].lower()} nằm ngoài mục «{_MARKER_SECTION}».")
            if _FIELD_VALUE.search(body, kind.end()):
                self.has_stray_stop_marker = True


def ledger_path(env: Mapping[str, str] = os.environ) -> Optional[Path]:
    """Return the configured ledger path, if an OpcOS root is set."""
    root = env.get("OPCOS_ROOT")
    return Path(root) / "docs" / "plans" / "TIER4-APPROVALS.md" if root else None


def load(path: Path) -> Ledger:
    """Parse grant history and approval rows from the given UTF-8 ledger."""
    try:
        contents = path.read_text(encoding="utf-8-sig")
    except FileNotFoundError as error:
        raise LedgerError("missing") from error
    except (OSError, UnicodeError) as error:
        raise LedgerError("bad_value") from error

    first_line, lines = body_lines(contents)
    document = "\n".join(lines)
    ledger = Ledger()
    for number, line in enumerate(contents.splitlines()[: first_line - 1], start=1):
        ledger._warn_misplaced_stops(line, number)
    section = ""
    approval_header_pending = False
    declared_models: list[str] = []
    offset = 0
    for number, (line, (visible, openers)) in enumerate(
        zip(lines, _visible_markdown(lines)), start=first_line
    ):
        heading = _HEADING.fullmatch(visible)
        if heading:
            if approval_header_pending:
                raise LedgerError("bad_value")
            section = heading[2] if heading[1] == "##" else ""
            approval_header_pending = section == "Bảng duyệt"
        if section == _MARKER_SECTION:
            for marker_body in _marker_bodies(document, offset, line, visible, openers):
                ledger._add_marker(marker_body)
        elif section == "Lời cấp" and re.match(_MODEL_LABEL, visible):
            model = _MODEL_VALUE.match(line)
            declared_models.append(model[1] if model else "")
        elif section == "Bảng duyệt" and visible.lstrip().startswith("|"):
            cells = table_cells(line)
            if approval_header_pending:
                if cells != _ROW_HEADER:
                    raise LedgerError("bad_value")
                approval_header_pending = False
            elif cells is not None:
                ledger._add_row(cells, number)
        if section != _MARKER_SECTION:
            ledger._warn_misplaced_stops(line, number)
        offset += len(line) + 1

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
    cell = cell.replace("\\", "/").casefold().removeprefix("./")
    rel_tail = rel_tail.replace("\\", "/").casefold().removeprefix("./")
    if not cell.strip() or rel_tail.strip() in {"", ".", "/"}:
        return False
    return cell == rel_tail or cell.endswith("/" + rel_tail)


def verdict_sha256(data: bytes) -> str:
    """Hash verdict bytes with LF endings so Git checkouts agree."""
    return sha256(data.replace(b"\r\n", b"\n")).hexdigest()


def _marker_references(line: str) -> Iterator[tuple[int, str]]:
    # Bound each occurrence so an example cannot excuse another marker on the line.
    prefixes = list(_MARKER_PREFIX.finditer(line))
    for index, prefix in enumerate(prefixes):
        end = prefixes[index + 1].start() if index + 1 < len(prefixes) else len(line)
        body = _REFERENCE_END.split(line[prefix.end():end], maxsplit=1)[0]
        yield prefix.start(), body


def normalize_quote(text: str) -> str:
    """Normalize Unicode, whitespace and case for comparison of grant quotes."""
    text = "".join(char for char in text if unicodedata.category(char) != "Cf")
    words = unicodedata.normalize("NFKC", text).split()
    return " ".join(words).replace(" :", ":").casefold()


def _visible_markdown(lines: list[str]) -> Iterator[tuple[str, list[int]]]:
    # A sentinel before each opener survives masking only outside code and comments.
    marked_lines = []
    columns_by_line = []
    for line in lines:
        if line.lstrip().startswith((">", "|")):
            # Quoted and table examples must not open a comment or code span
            # that masks subsequent ledger entries.
            marked_lines.append(line.replace("<!--", "    ").replace("`", " "))
            columns_by_line.append([])
        else:
            marked_lines.append(_COMMENT_OPEN.sub("!<!--", line))
            columns_by_line.append([match.start() for match in _COMMENT_OPEN.finditer(line)])

    for columns, marked in zip(columns_by_line, mask_markdown(marked_lines)):
        visible = list(marked)
        openers = []
        for index in reversed(range(len(columns))):
            column = columns[index]
            if visible.pop(column + index) == "!":
                openers.append(column)
        yield "".join(visible), openers[::-1]


def _marker_bodies(
    document: str, offset: int, line: str, visible: str, openers: list[int]
) -> Iterator[str]:
    unread = {column for column, body in _marker_references(line) if not _PLACEHOLDER_VALUE.search(body)}
    for opener in openers:
        start = offset + opener + len("<!--")
        end = document.find("-->", start)
        comment = document[start : end if end >= 0 else None]
        if "tier4" not in comment.casefold():
            continue
        marker = _MARKER.fullmatch(line, opener)
        if marker is not None and visible.startswith("- ") and marker.start("prefix") in unread:
            unread.remove(marker.start("prefix"))
            yield marker["body"]
        elif not _MARKER_PREFIX.search(comment):
            # Also catch malformed open comments that omit the colon entirely.
            raise LedgerError("bad_value")
    if unread:
        raise LedgerError("bad_value")


def _marker_fields(body: str) -> tuple[str, dict[str, str]]:
    parts = body.split()
    if not parts:
        raise LedgerError("bad_value")
    kind = parts[0]
    if not re.fullmatch(r"[a-z][a-z0-9_-]*", kind):
        raise LedgerError("bad_value")

    fields: dict[str, str] = {}
    for part in parts[1:]:
        key, separator, value = part.partition("=")
        if not separator or not re.fullmatch(r"[a-z][a-z0-9_]*", key) or not value or key in fields:
            raise LedgerError("bad_value")
        fields[key] = value
    if kind not in _REQUIRED_KEYS:
        raise LedgerError("unknown_kind")
    required = _REQUIRED_KEYS[kind]
    if fields.keys() - required:
        raise LedgerError("bad_value")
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
    # Normalize the ISO forms that datetime.fromisoformat in 3.9 cannot read.
    stamp = match["minute"]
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
