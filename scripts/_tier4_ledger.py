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
_MARKER = re.compile(r"(?<!\\)<!--\s*tier4:(?P<body>(?:(?!<!--|-->).)*)-->\s*")
_MARKER_PREFIX = re.compile(r"tier4:", re.IGNORECASE)
_COMMENT_BOUNDARY = re.compile(r"<!--|-->")
_REFERENCE_END = re.compile(r"[`|]")
_STOP_KIND = re.compile(r"\s*(revoke|suspend)(?=\s|$)", re.IGNORECASE)
_FIELD_VALUE = re.compile(r"(?<!\S)[a-z][a-z0-9_]*=(?P<value>(?:<[^<>]+>|\S)*)", re.IGNORECASE)
_PLACEHOLDER_VALUE = re.compile(r"<[^<>]+>")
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

    def _warn_stop_bodies(
        self, bodies: Iterator[str], number: int, *, in_comment: bool
    ) -> None:
        for body in bodies:
            kind = _STOP_KIND.match(body)
            if kind is None:
                continue
            self.warnings.append(f"Dòng {number}: tier4:{kind[1].lower()} nằm ngoài mục «{_MARKER_SECTION}».")
            if in_comment or _FIELD_VALUE.search(body, kind.end()):
                self.has_stray_stop_marker = True

    def _warn_misplaced_stops(
        self, text: str, visible: str, comments: list[tuple[int, str]], number: int
    ) -> None:
        self._warn_stop_bodies(_non_example_bodies(text, visible), number, in_comment=False)
        for _, comment in comments:
            self._warn_stop_bodies(
                (body for _, body in _marker_references(_normalize_unicode(comment))),
                number,
                in_comment=True,
            )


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
    ledger = Ledger()
    frontmatter = contents.splitlines()[: first_line - 1]
    for number, (visible, text, comments) in enumerate(_visible_markdown(frontmatter), start=1):
        ledger._warn_misplaced_stops(text, visible, comments, number)
    section = ""
    approval_header_pending = False
    declared_models: list[str] = []
    for number, (line, (visible, text, comments)) in enumerate(
        zip(lines, _visible_markdown(lines)), start=first_line
    ):
        heading = _HEADING.fullmatch(visible)
        if heading:
            if approval_header_pending:
                raise LedgerError("bad_value")
            section = heading[2] if heading[1] == "##" else ""
            approval_header_pending = section == "Bảng duyệt"
        if section == _MARKER_SECTION:
            for opener, comment in comments:
                if "tier4" not in _normalize_unicode(comment).casefold():
                    continue
                marker = _MARKER.fullmatch(line, opener)
                if marker is None or not visible.startswith("- "):
                    raise LedgerError("bad_value")
                ledger._add_marker(marker["body"])
            if next(_non_example_bodies(text, visible), None) is not None:
                raise LedgerError("bad_value")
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
            ledger._warn_misplaced_stops(text, visible, comments, number)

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
        body = line[prefix.end():end]
        boundary = _COMMENT_BOUNDARY.search(body)
        if boundary is not None and boundary[0] == "-->":
            body = body[:boundary.start()]
        else:
            if boundary is not None:
                body = body[:boundary.start()]
            body = _REFERENCE_END.split(body, maxsplit=1)[0]
        yield prefix.start(), body


def _normalize_unicode(text: str) -> str:
    text = "".join(char for char in text if unicodedata.category(char) != "Cf")
    return unicodedata.normalize("NFKC", text)


def normalize_quote(text: str) -> str:
    """Normalize Unicode, whitespace and case for comparison of grant quotes."""
    words = _normalize_unicode(text).split()
    return " ".join(words).replace(" :", ":").casefold()


def _comment_openers(line: str, masked: str) -> tuple[str, list[int]]:
    # The sentinel before each opener survives only outside code and comments.
    columns = [match.start() for match in _COMMENT_OPEN.finditer(line)]
    visible = list(masked)
    openers = []
    for index, column in reversed(list(enumerate(columns))):
        if visible.pop(column + index) == "!":
            openers.append(column)
    return "".join(visible), openers[::-1]


def _visible_markdown(lines: list[str]) -> Iterator[tuple[str, str, list[tuple[int, str]]]]:
    document = "\n".join(lines)
    isolated_lines = [line.lstrip().startswith((">", "|")) for line in lines]
    marked_lines = [
        line.replace("<!--", "    ").replace("`", " ") if isolated else _COMMENT_OPEN.sub("!<!--", line)
        for line, isolated in zip(lines, isolated_lines)
    ]
    offset = comment_end = 0
    for line, masked, isolated in zip(lines, mask_markdown(marked_lines), isolated_lines):
        line_end = offset + len(line)
        if isolated and masked.lstrip().startswith((">", "|")):
            # Scan quotes and tables locally so they cannot mask later ledger lines.
            masked = mask_markdown([_COMMENT_OPEN.sub("!<!--", line)])[0]
            visible, openers = _comment_openers(line, masked)
        elif isolated:
            visible, openers = masked, []
        else:
            visible, openers = _comment_openers(line, masked)

        without_comments = list(line)
        carried = min(len(line), max(0, comment_end - offset))
        without_comments[:carried] = " " * carried
        comments = []
        limit = line_end if isolated else len(document)
        for opener in openers:
            body_start = offset + opener + len("<!--")
            close = document.find("-->", body_start, limit)
            body_end = close if close >= 0 else limit
            comment_end = close + len("-->") if close >= 0 else limit
            stop = min(len(line), comment_end - offset)
            without_comments[opener:stop] = " " * (stop - opener)
            comments.append((opener, document[body_start:body_end]))
        yield visible, "".join(without_comments), comments
        offset = line_end + 1


def _non_example_bodies(line: str, visible: str) -> Iterator[str]:
    normalized = _normalize_unicode(line)
    references = list(_marker_references(normalized))
    if not references:
        return
    # With HTML comments removed from the source, a hidden prefix can only be code.
    code_spans = [span.span() for span in re.finditer(r" +", visible)]
    if normalized != line:
        code_spans = [
            (len(_normalize_unicode(line[:start])), len(_normalize_unicode(line[:end])))
            for start, end in code_spans
            if line[start:end].strip()
        ]
    for column, body in references:
        if any(start <= column < end for start, end in code_spans) and all(
            _PLACEHOLDER_VALUE.search(field["value"]) for field in _FIELD_VALUE.finditer(body)
        ):
            continue
        yield body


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
        if (
            not separator or not re.fullmatch(r"[a-z][a-z0-9_]*", key)
            or not value or "<" in value or ">" in value or key in fields
        ):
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
