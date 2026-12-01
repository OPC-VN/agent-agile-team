"""Status card reader used by `check.py` (SPR-41 FR1, FR1.4, FR3). Stdlib only; not run directly.

A card is the block between `<!-- agile:card:start updated=YYYY-MM-DD HH:MM -->` and `<!-- agile:card:end -->` in a
sprint PROGRESS (or the one-file sprint document). It holds five bullet sections whose bold labels come from the
label tables (`field.card_*`, any shipped locale); a leading `(a)`…`(e)` marker is accepted as well.

Freshness (FR1.4, one definition, used by check.py) compares decision codes and option letters, never
file times: the card is **fresh** when every `DN` cell `<who> · chốt (x) <date> «quote»` has a line in the
decisions section with the same code and letter, and every `<who> · thay bởi DNn` is named in the change log and
not in the decisions section. The cell is read loosely (`read_cell`): history in the same cell, any date format and
trailing notes are allowed; a cell that names no letter (`chốt 21/11 …`, `Phán quyết: …`) only needs its code on the
card. A cell that still cannot be read is reported as bad, with an example of the standard form.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

import _common as c
import _labels as lab

# Characters of the card body: ~2,000 tokens at 1.698 chars/token measured on Claude 2.1.332 (SPR-41 TK3,
# evidence/coef/coef.json); lowered from the provisional 6,000 of Gate 1 (SPEC FR1.2, CQ2: the cap may only go down).
CARD_BUDGET = int(2000 * 1.698)
MAX_READ = 512 * 1024  # bytes read from one sprint file at most
# Rule effective date: sprints created from this day on are checked. Set to merge day + 1 when merged (PLAN TK4).
CARD_EFFECTIVE = "2026-12-02"

START = re.compile(r"<!--\s*agile:card:start(?:\s+updated=(?P<ts>\d{4}-\d{2}-\d{2} \d{2}:\d{2}))?[^>]*?-->")
END = re.compile(r"<!--\s*agile:card:end\s*-->")
SECTIONS = ("goal", "decisions", "changes", "issues", "next")
_KEYS = {"goal": "field.card_goal", "decisions": "field.card_decisions", "changes": "field.card_changes",
         "issues": "field.card_issues", "next": "field.card_next"}
_SUBKEYS = {"field.card_conflicts": "issues"}
_LETTER = re.compile(r"^\(([a-e])\)\s*")
_BULLET = re.compile(r"^- \*\*(?P<label>[^*]+?)\*\*")
_CODE = r"DN[0-9]+(?:\.[0-9]+)*"
# `DN1 (a)`, `DN1 (short name) (a)`, and the joiners agents write in practice: `= (b)`, `: (b)**`, `là (b)`, `phương án (b)`
_IN_FORCE = re.compile(rf"\b({_CODE})(?:\s*\([^()]{{2,}}\))?(?:\s*(?:[:=]|\*\*|là|phương án|option|chọn))*\s*\(([a-z])\)",
                       re.IGNORECASE)
_MENTION = re.compile(rf"\b({_CODE})(?![0-9.])")
_ROW_CODE = re.compile(rf"^({_CODE})(?![0-9.])")
# `DN` status cell (text after the first `·`). Loose on purpose (SPR-41 CO1): agents rewrite the cell when a decision
# changes mid-session, so history, dates in any format and trailing notes are allowed; what is compared is the letter
# now in force. History in brackets (`(trước đó chốt (a))`, `(thay chốt (a) …)`) is dropped before reading.
_HISTORY = re.compile(r"\((?:trước đó|trước|thay|cũ|previously|formerly|replac\w*|was)\b(?:[^()]|\([^()]*\))*\)",
                      re.IGNORECASE)
_SUPERSEDED = re.compile(rf"(?:thay bởi|superseded by|replaced by)\s*({_CODE})(?![0-9.])", re.IGNORECASE)
_CHANGED = re.compile(r"(?:đổi sang|đổi thành|changed to|switched to)\s*:?\s*\(([a-z])\)", re.IGNORECASE)
_CHOSEN = re.compile(r"(?:chốt|decided|chọn|phán quyết)(?:\s*lại|\s*again)?\s*:?\s*\(([a-z])\)", re.IGNORECASE)
_DECIDED_NO_LETTER = re.compile(r"^(?:chốt|decided|phán quyết)\b", re.IGNORECASE)
_OPEN = re.compile(r"^(?:mở|open|pending|chưa chốt|chưa quyết|undecided)\b", re.IGNORECASE)
CELL_EXAMPLE = "`người · chốt (b) 2026-12-05 «câu duyệt nguyên văn»`"


def read_cell(cell: str):
    """(form, value) of one `DN` status cell, or None when it cannot be read. Form is `open`, `decided` (value = the
    letter in force, or None when the cell names no letter) or `superseded` (value = the new code)."""
    status = cell.split("·", 1)[1] if "·" in cell else cell
    status = status.strip()
    if (s := _SUPERSEDED.search(status)) is not None:
        return ("superseded", s.group(1))
    current = _HISTORY.sub(" ", status)
    changed = _CHANGED.findall(current)
    if changed:
        return ("decided", changed[-1].lower())
    chosen = _CHOSEN.findall(current)
    if chosen:
        return ("decided", chosen[-1].lower())
    if _OPEN.match(status):
        return ("open", None)
    if _DECIDED_NO_LETTER.match(status):
        return ("decided", None)
    return None


class CardError(Exception):
    """The file or the card cannot be read (unclosed block, too large, unreadable)."""


@dataclass
class Card:
    body: str
    start_line: int  # 0-based index of the start marker line in the text
    updated: str | None
    sections: dict = field(default_factory=dict)

    @property
    def length(self) -> int:
        return len(self.body)


def read_capped(path: Path) -> str:
    try:
        with open(path, "rb") as handle:
            raw = handle.read(MAX_READ + 1)
    except OSError as exc:
        raise CardError(f"unreadable ({exc.__class__.__name__})") from exc
    if len(raw) > MAX_READ:
        raise CardError(f"file over {MAX_READ} bytes")
    try:
        return c.normalize(raw.decode("utf-8"))
    except UnicodeDecodeError as exc:
        raise CardError("not UTF-8") from exc


def _section_of(label: str) -> str | None:
    text = label.strip().rstrip(":").strip()
    letter = _LETTER.match(text)
    bare = _LETTER.sub("", text).rstrip(":").strip()
    for name, key in _KEYS.items():
        if lab.exact(bare, key):
            return name
    for key, name in _SUBKEYS.items():
        if lab.exact(bare, key):
            return name
    if letter:
        return SECTIONS["abcde".index(letter.group(1))]
    return None


def find_card(text: str) -> Card | None:
    lines = c.normalize(text).split("\n")
    start = next((i for i, line in enumerate(lines) if START.search(line)), None)
    if start is None:
        return None
    end = next((i for i in range(start + 1, len(lines)) if END.search(lines[i])), None)
    if end is None or any(START.search(lines[i]) for i in range(start + 1, end)):
        raise CardError("card start marker without its end marker")
    body_lines = lines[start + 1:end]
    sections: dict = {}
    current = None
    for line in body_lines:
        m = _BULLET.match(line)
        if m:
            current = _section_of(m.group("label")) or current
        if current is not None:
            sections.setdefault(current, []).append(line)
    ts = START.search(lines[start]).group("ts")
    return Card(body="\n".join(body_lines), start_line=start, updated=ts, sections=sections)


def missing_sections(card: Card) -> list:
    return [name for name in SECTIONS if name not in card.sections]


def section_label(name: str, locale: str = "vi") -> str:
    return lab.label(_KEYS[name], locale)


def parse_decisions(text: str) -> tuple[dict, list]:
    """`DN` rows of every table whose first header is the code column and that has an owner column.
    Returns ({code: (form, value)}, [bad codes]); form is `open`, `decided` (value = letter) or `superseded`
    (value = new code). A later row of the same code wins."""
    decisions: dict = {}
    bad: list = []
    owner_col, in_table, prev = -1, False, False
    for line in c.normalize(text).split("\n"):
        cells = c.table_cells(line)
        if cells is None:
            prev = False
            continue
        if not prev:
            prev = True
            in_table = lab.exact(cells[0].strip("* "), "column.code")
            owner_col = next((i for i, cell in enumerate(cells) if lab.contains(cell, "column.owner")), -1)
            continue
        if not in_table or owner_col < 0 or c.is_separator_row(cells):
            continue
        m = _ROW_CODE.match(cells[0].strip("* "))
        if not m or owner_col >= len(cells):
            continue
        code, cell = m.group(1), cells[owner_col].strip()
        if (read := read_cell(cell)) is not None:
            decisions[code] = read
        else:
            decisions.pop(code, None)
            if code not in bad:
                bad.append(code)
    return decisions, bad


def freshness(card: Card, decisions: dict, bad=()) -> tuple[str, list]:
    """`bad` = codes whose cell could not be read: already reported as `card-decision-format` (Nên sửa), so they are
    left out here and a card that names them is not called stale (Phải sửa) for it."""
    in_force: dict = {}
    for line in card.sections.get("decisions", []):
        for code, letter in _IN_FORCE.findall(line):
            in_force.setdefault(code, set()).add(letter)
    named = {m for line in card.sections.get("decisions", []) for m in _MENTION.findall(line)}
    logged = {m for line in card.sections.get("changes", []) for m in _MENTION.findall(line)}
    reasons = []
    for code in sorted(in_force):  # the card says "in force" but no decided cell backs it (cell open, missing, table unread)
        if code in bad:
            continue
        if decisions.get(code, ("", None))[0] not in ("decided", "superseded"):
            reasons.append(f"{code} ghi ở mục quyết định đang hiệu lực nhưng ô DN chưa chốt (hoặc không đọc được bảng DN)")
    for code, (form, value) in decisions.items():
        if form == "decided" and value is None:  # the cell names no letter: only the code must be on the card
            if code not in named:
                reasons.append(f"{code} đã chốt nhưng chưa có ở mục quyết định đang hiệu lực")
        elif form == "decided":
            if code not in in_force:
                reasons.append(f"{code} chốt ({value}) chưa có ở mục quyết định đang hiệu lực")
            elif in_force[code] != {value}:
                shown = ", ".join(f"({x})" for x in sorted(in_force[code]))
                reasons.append(f"{code} lệch phương án: thẻ ghi {shown} nhưng ô DN chốt ({value})")
        elif form == "superseded":
            if code in named:
                reasons.append(f"{code} đã thay bởi {value} nhưng còn ở mục quyết định đang hiệu lực")
            if code not in logged:
                reasons.append(f"{code} đã thay bởi {value} nhưng thiếu ở nhật ký đổi quyết định")
    return ("stale" if reasons else "fresh"), reasons


def card_status(path: Path) -> dict:
    """Card of one sprint file plus freshness against the `DN` cells of the same file and of `PLAN.md` beside it.
    Raises CardError when a file cannot be read or the card block is broken."""
    path = Path(path)
    text = read_capped(path)
    card = find_card(text)
    decisions, bad = {}, []
    sources = []
    plan = path.with_name("PLAN.md")
    if path.name != "PLAN.md" and plan.is_file():
        sources.append(read_capped(plan))
    sources.append(text)
    for source in sources:
        found, wrong = parse_decisions(source)
        decisions.update(found)
        bad.extend(code for code in wrong if code not in bad)
    for code in bad:
        decisions.pop(code, None)
    if card is None:
        return {"state": "missing", "card": None, "reasons": [], "length": 0, "bad": bad, "path": str(path)}
    state, reasons = freshness(card, decisions, bad)
    return {"state": state, "card": card, "reasons": reasons, "length": card.length, "bad": bad, "path": str(path)}
