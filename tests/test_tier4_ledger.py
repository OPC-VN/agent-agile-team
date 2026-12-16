"""Verify the Tier 4 ledger against checked-in Markdown examples."""

from __future__ import annotations

import json
import random
import re
import unicodedata
from datetime import date, datetime, timedelta
from pathlib import Path

import pytest

import _tier4_ledger
from conftest import write_lf
from _tier4_ledger import (
    STOP_WORDS,
    LedgerError,
    Row,
    State,
    ledger_path,
    load,
    load_text,
    normalize_quote,
    path_tail_matches,
)

FIXTURES = Path(__file__).parent / "fixtures" / "tier4"
MATRIX = json.loads((FIXTURES / "expected.json").read_text(encoding="utf-8"))
VERDICT_PATH = r"D:\work\repo\docs\plans\s\evidence\GATE-1-VERDICT.md"
VERDICT_TAIL = "docs/plans/s/evidence/GATE-1-VERDICT.md"
MACHINE_HEADING = "## Câu cấp mới / xác nhận lại / thu hồi / tạm ngừng"
STOP_AT = "2026-12-16T00:00:00Z"
FIXTURE_READ_AT = datetime.fromisoformat("2027-01-16T00:00:00+00:00")


def write_ledger_with(tmp_path: Path, text: str, location: str = "inside") -> Path:
    original = (FIXTURES / "ok.md").read_text(encoding="utf-8")
    if location == "frontmatter":
        note = "note: |\n" + "".join(f"  {line}\n" for line in text.split("\n"))
        original = original.replace("status: active\n", "status: active\n" + note, 1)
    else:
        heading = "\n## Ghi chú\n" if location == "outside" else ""
        original += f"\n{heading}{text}\n"
    path = tmp_path / "ledger.md"
    write_lf(path, original)
    return path


@pytest.mark.parametrize(
    "case",
    MATRIX,
    ids=[f"{case['ledger'] or 'missing'}@{case['at']}" for case in MATRIX],
)
def test_expected_matrix(case: dict) -> None:
    name = case["ledger"]
    path = FIXTURES / (name or "absent-ledger.md")
    if case["error"] is not None:
        with pytest.raises(LedgerError) as raised:
            load(path)
        assert raised.value.reason_code == case["error"]
        return

    ledger = load(path, now=FIXTURE_READ_AT)
    at = case["at"]
    moment = datetime.fromisoformat(at) if "T" in at else date.fromisoformat(at)
    state = ledger.state_at(moment)
    assert {
        "valid": state.valid,
        "reason_code": state.reason_code,
        "items": sorted(state.items),
    } == case["state"]
    assert len(ledger.warnings) == case["warnings"]


@pytest.mark.parametrize(
    ("cell", "rel_tail", "matches"),
    [
        (VERDICT_PATH, VERDICT_TAIL, True),
        (VERDICT_PATH, "docs/plans/t/evidence/GATE-1-VERDICT.md", False),
        ("x" + VERDICT_TAIL, VERDICT_TAIL, False),
        ("./" + VERDICT_TAIL.lower(), "./" + VERDICT_TAIL, True),
        ("", "", False),
        ("./", "./", False),
        (".", ".", False),
        ("/", "/", False),
        ("./", "/", False),
        (" ", " ", False),
    ],
)
def test_path_tail_matches(cell: str, rel_tail: str, matches: bool) -> None:
    assert path_tail_matches(cell, rel_tail) is matches


@pytest.mark.parametrize(
    "name", ["star", "plus", "numbered", "tab", "quote", "table", "paragraph", "mixed"]
)
def test_wrong_line_forms_in_machine_section_fail_closed(name: str) -> None:
    with pytest.raises(LedgerError, match="bad_value"):
        load(FIXTURES / f"marker-code-{name}.md")


def test_bad_row_skipped_with_warning() -> None:
    ledger = load(FIXTURES / "row-bad-cols.md")
    assert len(ledger.warnings) == 1
    assert "11" in ledger.warnings[0]
    assert ledger.rows_for(2, VERDICT_TAIL) == [
        Row(
            at=datetime.fromisoformat("2026-12-20T10:00:01+07:00"),
            task="Cổng 1",
            item=2,
            verdict="Đạt",
            verdict_file=VERDICT_PATH,
            verdict_sha="a" * 64,
            subject_sha="b" * 64,
            security_sha=None,
            session="fixture-session",
            model="claude-fable-5-2",
        )
    ]
    assert not ledger.rows_for(3, VERDICT_TAIL)
    assert not ledger.rows_for(2, "docs/plans/t/evidence/GATE-1-VERDICT.md")


def test_ledger_path_from_env() -> None:
    root = FIXTURES.parent
    assert ledger_path({}) is None
    assert ledger_path({"OPCOS_ROOT": ""}) is None
    assert ledger_path({"OPCOS_ROOT": str(root)}) == (
        root / "docs" / "plans" / "TIER4-APPROVALS.md"
    )


def test_normalize_quote_variants() -> None:
    text = unicodedata.normalize("NFD", "  Duyệt  Tier\t4 :x  ")
    assert normalize_quote(text) == "duyệt tier 4:x"


@pytest.mark.parametrize(
    "text", ["Ｄu\u200byệt Tier ４ ：x", "Duyê\u200b\u0323t Tier 4 :x"]
)
def test_normalize_quote_removes_format_controls(text: str) -> None:
    assert normalize_quote(text) == "duyệt tier 4:x"


def test_state_at_rejects_naive_datetime() -> None:
    ledger = load(FIXTURES / "ok.md")
    with pytest.raises(LedgerError) as raised:
        ledger.state_at(datetime(2026, 12, 16, 9))
    assert raised.value.reason_code == "bad_value"


@pytest.mark.parametrize("at", ["0001-01-01T00:00:00+14:00", "9999-12-31T23:59:59-12:00"])
def test_out_of_range_row_year_invalidates_ledger(at: str) -> None:
    text = (FIXTURES / "row-bad-cols.md").read_text(encoding="utf-8")
    text = text.replace("2026-12-20T10:00:01+07:00", at)
    with pytest.raises(LedgerError, match="^bad_value$"):
        load_text(text).state_at(date(2026, 12, 21))


@pytest.mark.parametrize("at", ["2000-01-01T00:00:00+14:00", "9000-12-31T23:59:59-12:00"])
def test_row_year_boundaries_are_inclusive(at: str) -> None:
    text = (FIXTURES / "row-bad-cols.md").read_text(encoding="utf-8")
    text = text.replace("2026-12-20T10:00:01+07:00", at)
    (row,) = load_text(text).rows_for(2, VERDICT_TAIL)
    assert row.at == datetime.fromisoformat(at)


@pytest.mark.parametrize(
    ("old", "new"),
    [
        ("granted=2026-12-15T00:00:00+07:00", "granted=1999-12-31T23:59:59Z"),
        ("expires=2027-01-14T00:00:00+07:00", "expires=9001-01-01T00:00:00Z"),
    ],
)
def test_out_of_range_grant_year_invalidates_ledger(old: str, new: str) -> None:
    text = (FIXTURES / "ok.md").read_text(encoding="utf-8")
    with pytest.raises(LedgerError, match="^bad_value$"):
        load_text(text.replace(old, new))


def test_out_of_range_event_year_invalidates_ledger(tmp_path: Path) -> None:
    line = "- Tạm ngừng <!-- tier4:suspend at=9001-01-01T00:00:00Z -->"
    with pytest.raises(LedgerError, match="^bad_value$"):
        load(write_ledger_with(tmp_path, line))


def test_latest_grant_exposes_id_and_model() -> None:
    ledger = load(FIXTURES / "regrant-narrow.md")
    assert ledger.state_at(date(2026, 12, 23)) == State(
        True, "ok", "G2", "claude-fable-5-2", frozenset({3, 4})
    )


def test_revocation_remains_visible_after_expiry() -> None:
    ledger = load(FIXTURES / "revoked.md")
    state = ledger.state_at(datetime.fromisoformat("2027-02-01T00:00:00+00:00"))
    assert (state.valid, state.reason_code, state.grant_id) == (False, "revoked", "G1")


@pytest.mark.parametrize(
    ("old", "new", "reason"),
    [
        (" items=1,2,3,4,5", "", "missing_key"),
        (" items=1,2,3,4,5", " items=0,6", "bad_value"),
        (" items=1,2,3,4,5", " items=1,2,3,4,5 items=3", "bad_value"),
        (" items=1,2,3,4,5", " items=3 extra=4", "bad_value"),
        ("claude-fable-5-2", "claude-fable-5-2!", "bad_value"),
        (" id=G1 ", " id=X1 ", "bad_value"),
        ("2026-12-15T00:00:00+07:00", "2026-02-30T00:00:00+07:00", "bad_value"),
        ("2026-12-15T00:00:00+07:00", "2026-12-15T00:00:00", "bad_value"),
        ("expires=2027-01-14T00:00:00+07:00", "expires=2026-12-14T16:59:59Z", "bad_value"),
        ("expires=2027-01-14T00:00:00+07:00", "expires=2026-12-14T17:00:00Z", "bad_value"),
        ("| Băm phán quyết | Băm thứ được duyệt |", "| Băm thứ được duyệt | Băm phán quyết |", "bad_value"),
        (" | Model thật |", " |", "bad_value"),
        ("**Model của lời cấp:**", "**Model khác:**", "grant_model_mismatch"),
    ],
)
def test_malformed_ledger_fails_closed(
    tmp_path: Path, old: str, new: str, reason: str
) -> None:
    path = tmp_path / "invalid.md"
    original = (FIXTURES / "ok.md").read_text(encoding="utf-8")
    with path.open("w", encoding="utf-8", newline="\n") as stream:
        stream.write(original.replace(old, new))
    with pytest.raises(LedgerError) as raised:
        load(path)
    assert raised.value.reason_code == reason


@pytest.mark.parametrize(
    "example_line",
    [
        "Mẫu `<!-- tier4:revoke grant=G<n> at=<ISO> -->` ở trong đoạn văn.",
        "Mẫu ``<!-- tier4:suspend at=<ISO> -->`` ở trong đoạn văn.",
    ],
)
def test_inline_stop_examples_fail_closed(tmp_path: Path, example_line: str) -> None:
    with pytest.raises(LedgerError, match="^bad_value$"):
        load(write_ledger_with(tmp_path, example_line))


@pytest.mark.parametrize("name", ["revoke-code-span.md", "suspend-code-fence.md"])
def test_hidden_list_marker_fails_closed(name: str) -> None:
    with pytest.raises(LedgerError, match="bad_value"):
        load(FIXTURES / name)


def test_stop_markers_outside_machine_section_warn_and_invalidate_grant() -> None:
    ledger = load(FIXTURES / "stop-outside-section.md")
    state = ledger.state_at(date(2026, 12, 21))
    assert (state.valid, state.reason_code, state.items) == (False, "stray_stop_marker", frozenset())
    assert len(ledger.warnings) == 2
    assert "tier4:revoke" in ledger.warnings[0]
    assert "tier4:suspend" in ledger.warnings[1]


@pytest.mark.parametrize(
    "example_line", ["> `<!-- tier4:suspend at=<ISO>`", "| `<!-- tier4:suspend at=<ISO>` |"]
)
def test_disallowed_line_with_following_revocation_fails_closed(
    tmp_path: Path, example_line: str
) -> None:
    path = write_ledger_with(
        tmp_path, f"{example_line}\n\n- Thu hồi. <!-- tier4:revoke grant=G1 at={STOP_AT} -->"
    )
    with pytest.raises(LedgerError, match="^bad_value$"):
        load(path)


@pytest.mark.parametrize(
    "line",
    [
        f"- x <!-- tier 4:revoke grant=G1 at={STOP_AT} -->",
        f"- x <!-- t\u0456er4:revoke grant=G1 at={STOP_AT} -->",
        f"- x `<!-- tier4:revoke grant=G1<x> at=<{STOP_AT}> -->`",
        f"- Mở `\n- Thu hồi <!-- tier4:revoke grant=G1<x> at=<{STOP_AT}> -->`",
        f"- x <!-- tier4:revoke grant=G1<x> at={STOP_AT} -->",
        f"- Mở \\` <!-- tier4:revoke grant=G1 at=<{STOP_AT}> -->`",
        f"- T I E R ４ ： suspend <!-- tier4:suspend at={STOP_AT} -->",
        f"- Có <thẻ> <!-- tier4:suspend at={STOP_AT} -->",
        f"-   <!-- tier4:suspend at={STOP_AT} -->",
    ],
    ids=[
        "spaced-prefix", "cyrillic-i", "grant-suffix", "cross-list-backtick",
        "raw-grant-suffix", "escaped-backtick", "prefix-in-prose", "angle-brackets-in-prose",
        "empty-prose",
    ],
)
def test_disguised_stop_markers_fail_closed(tmp_path: Path, line: str) -> None:
    with pytest.raises(LedgerError, match="^bad_value$"):
        load(write_ledger_with(tmp_path, line))


@pytest.mark.parametrize("location", ["inside", "outside", "frontmatter"])
@pytest.mark.parametrize("kind", STOP_WORDS)
@pytest.mark.parametrize("at", [STOP_AT, "2026-12-17T12:30:00+07:00"])
@pytest.mark.parametrize("prefix", ["tier4:", "TIER 4 ： ", "ghi chu: "])
@pytest.mark.parametrize(
    "wrapper",
    [
        "`{marker}`", "``{marker}``", "```md\n{marker}\n```", "> {marker}",
        "| {marker} |", "Đoạn văn {marker}", "* {marker}", "+ {marker}",
        "1. {marker}", "\t{marker}",
    ],
    ids=["backtick", "double-backtick", "fence", "quote", "table", "paragraph",
         "asterisk", "plus", "numbered", "tab"],
)
def test_wrapped_stops_never_authorize(
    tmp_path: Path, location: str, kind: str, at: str, prefix: str, wrapper: str
) -> None:
    grant = "grant=G1 " if kind == "revoke" else ""
    marker = f"<!-- {prefix}{kind} {grant}at={at} -->"
    path = write_ledger_with(tmp_path, wrapper.format(marker=marker), location)
    with pytest.raises(LedgerError, match="^bad_value$"):
        load(path)


@pytest.mark.parametrize("location", ["inside", "outside", "frontmatter"])
@pytest.mark.parametrize(
    "char",
    list("\r\x0b\x0c\x1c\x1d\x1e\x85\u2028\u2029\u200b\u0456©°😀&４①\u00a0₫"),
)
def test_forbidden_character_anywhere(tmp_path: Path, location: str, char: str) -> None:
    text = f"x{char}y"
    if location == "inside":
        text = f"- {text} <!-- tier4:effective items=2 at={STOP_AT} -->"
    with pytest.raises(LedgerError, match="^bad_value$"):
        load(write_ledger_with(tmp_path, text, location))


@pytest.mark.parametrize(
    "marker",
    ["tier4:re\u034fvoke", "tier4:re\ufe0fvoke", "tier4:re\u2800voke",
     "tier4:re\u1d20oke", "tier٤:revoke", "tierⅩ:revoke"],
)
def test_forbidden_characters_in_misplaced_stop(tmp_path: Path, marker: str) -> None:
    path = write_ledger_with(tmp_path, f"{marker} grant=G1 at={STOP_AT}", "outside")
    with pytest.raises(LedgerError, match="^bad_value$"):
        load(path)


@pytest.mark.parametrize("location", ["inside", "outside", "frontmatter"])
def test_non_nfc_vietnamese_text_fails_closed(tmp_path: Path, location: str) -> None:
    prose = unicodedata.normalize("NFD", "Thu hồi")
    line = f"- {prose} <!-- tier4:effective items=2 at={STOP_AT} -->"
    with pytest.raises(LedgerError, match="^bad_value$"):
        load(write_ledger_with(tmp_path, line, location))


def test_allowed_unicode_characters_preserve_grant(tmp_path: Path) -> None:
    path = write_ledger_with(tmp_path, "Đường đ ễ ｚ 4 « » · – — “…” ‘ ’ … + ^", "outside")
    assert load(path).state_at(date(2026, 12, 21)).reason_code == "ok"


def test_allowed_unicode_characters_have_ascii_scan_equivalents() -> None:
    mismatches = []
    for codepoint in range(0x110000):
        if 0xD800 <= codepoint <= 0xDFFF:
            continue
        char = chr(codepoint)
        if not _tier4_ledger.valid_ledger_text(char):
            continue
        folded = "".join(part for part in _tier4_ledger._fold(char) if part.isalnum())
        if char.isalpha():
            expected = r"[a-z]"
        elif char.isnumeric():
            expected = r"[0-9]"
        else:
            expected = ""
        if not re.fullmatch(expected, folded):
            mismatches.append(f"U+{codepoint:04X} {char!r} -> {folded!r}")
    assert not mismatches, "\n".join(mismatches)


@pytest.mark.parametrize("kind", STOP_WORDS)
@pytest.mark.parametrize("location", ["outside", "frontmatter"])
@pytest.mark.parametrize("line_count", [2, 3, 4])
def test_multiline_stop_outside_machine_section(
    tmp_path: Path, kind: str, location: str, line_count: int
) -> None:
    values = f"G1 {STOP_AT}" if kind == "revoke" else STOP_AT
    lines = ("- Dừng. tier4:", *([""] * (line_count - 2)), f"{kind} {values}")
    ledger = load(write_ledger_with(tmp_path, "\n".join(lines), location))
    assert ledger.state_at(date(2026, 12, 21)).reason_code == "stray_stop_marker"
    assert len(ledger.warnings) == 1 and f"tier4:{kind}" in ledger.warnings[0]


@pytest.mark.parametrize(
    "marker",
    [
        "t&#x456;er4:revoke", "tier&#x664;:revoke", "tier4:re&#x3bd;oke",
        "tier4&#58;revoke", "tier4&colon;revoke", "tier4&amp;colon;revoke",
        "t¡er4:revoke", "tier4:re∨oke", "tier4:s∪spend",
        "tier4<!--x-->:revoke", "tier4:re<!--x-->voke", "tier4:<b></b>revoke",
        "tier4<x>:revoke", "[tier4](x):revoke", "tier4[^1]:revoke",
        "tier4]:revoke", "tier4[:revoke",
    ],
)
@pytest.mark.parametrize("location", ["outside", "frontmatter"])
def test_disallowed_stop_characters_outside_machine_section(
    tmp_path: Path, marker: str, location: str
) -> None:
    grant = "" if "spend" in marker else "grant=G1 "
    path = write_ledger_with(tmp_path, f"{marker} {grant}at={STOP_AT}", location)
    with pytest.raises(LedgerError, match="^bad_value$"):
        load(path)


@pytest.mark.parametrize("word", STOP_WORDS)
@pytest.mark.parametrize(
    "pattern",
    [
        "tier4:{word}", "tier4\\:{word}", "tier\n4:\n{word}",
        "{word} grant=G1 at={at}", "{word} at={at}",
        "at={at} {word}", "grant=G1 at={at} {word}",
        "{word} G1 {at}", "{at} {word}",
    ],
)
@pytest.mark.parametrize("location", ["outside", "frontmatter", "inside"])
def test_stop_patterns_fail_closed(
    tmp_path: Path, word: str, pattern: str, location: str
) -> None:
    text = pattern.format(word=word, at=STOP_AT)
    if location == "inside":
        # Put every spelling in the prose of a marker of a different kind.
        line = f"- {text} <!-- tier4:effective items=2 at={STOP_AT} -->"
        with pytest.raises(LedgerError, match="^bad_value$"):
            load(write_ledger_with(tmp_path, line))
        return
    if "=" in text:
        with pytest.raises(LedgerError, match="^bad_value$"):
            load(write_ledger_with(tmp_path, text, location))
        return
    ledger = load(write_ledger_with(tmp_path, text, location))
    assert ledger.state_at(date(2026, 12, 21)).reason_code == "stray_stop_marker"
    assert len(ledger.warnings) == 1 and f"tier4:{word}" in ledger.warnings[0]


@pytest.mark.parametrize(
    ("text", "kind"),
    [
        (f"tier4:\n```x\n```\nrevoke {STOP_AT} G1", "revoke"),
        (f"tier4:\n~~~a\n~~~\nrevoke {STOP_AT} G1", "revoke"),
        (f"tier4:\n```x\n```\nsuspend {STOP_AT}", "suspend"),
        (rf"tier4$\vphantom{{x}}$:revoke {STOP_AT} G1", "revoke"),
        (rf"tier4$\vphantom{{x}}$:suspend$\vphantom{{x}}$ {STOP_AT}", "suspend"),
        ("revoke:one: G1", "revoke"),
        (f"revoke {STOP_AT} G1", "revoke"),
        (f"revoke {'x' * 40} G1", "revoke"),
    ],
)
def test_stop_within_window_outside_machine_section(tmp_path: Path, text: str, kind: str) -> None:
    ledger = load(write_ledger_with(tmp_path, text, "outside"))
    assert ledger.state_at(date(2026, 12, 21)).reason_code == "stray_stop_marker"
    assert len(ledger.warnings) == 1 and f"tier4:{kind}" in ledger.warnings[0]


@pytest.mark.parametrize(("noun", "kind"), [("revocation", "revoke"), ("suspension", "suspend")])
@pytest.mark.parametrize(
    "pattern",
    ["tier4:{noun}", "{noun} {gap} 20261216", "20261216 {gap} {noun}"],
)
def test_stop_noun_patterns_outside_machine_section(
    tmp_path: Path, noun: str, kind: str, pattern: str
) -> None:
    path = write_ledger_with(tmp_path, pattern.format(noun=noun, gap="x" * 40), "outside")
    ledger = load(path)
    assert ledger.state_at(date(2026, 12, 21)).reason_code == "stray_stop_marker"
    assert len(ledger.warnings) == 1 and f"tier4:{kind}" in ledger.warnings[0]


@pytest.mark.parametrize("text", [f"tier4:revocation grant:G1 at:{STOP_AT}", "tier4:suspension 2026-12-16"])
def test_stop_noun_with_values_outside_machine_section(tmp_path: Path, text: str) -> None:
    ledger = load(write_ledger_with(tmp_path, text, "outside"))
    assert ledger.state_at(date(2026, 12, 21)).reason_code == "stray_stop_marker"


def test_stop_word_after_closed_comment_is_bad_value(tmp_path: Path) -> None:
    path = write_ledger_with(tmp_path, "<!-- ghi chú --> revoke", "outside")
    with pytest.raises(LedgerError, match="^bad_value$"):
        load(path)


@pytest.mark.parametrize(
    "text",
    [
        "cách thu hồi: thêm dòng revoke hoặc suspend",
        "Cách thu hồi: thêm dòng revoke vào mục dấu máy.",
        "Ghi chú suspend at 2026",
        "Ghi chú: thu hồi xong.",
        "Ghi chú format=ISO.",
        f"revoke {'x' * 41} G1",
        f"revocation {'x' * 41} G1",
        f"20261216 {'x' * 41} suspension",
    ],
)
def test_bare_stop_words_in_notes_preserve_grant(tmp_path: Path, text: str) -> None:
    ledger = load(write_ledger_with(tmp_path, text, "outside"))
    assert not ledger.warnings
    assert ledger.state_at(date(2026, 12, 21)).reason_code == "ok"


@pytest.mark.parametrize("word", STOP_WORDS)
def test_bare_stop_word_outside_machine_section_is_allowed(tmp_path: Path, word: str) -> None:
    path = write_ledger_with(tmp_path, f"Cách thu hồi: thêm dòng {word}.", "outside")
    assert load(path).state_at(date(2026, 12, 21)).reason_code == "ok"


@pytest.mark.parametrize(
    "text",
    [
        "- suspend ngay: máy chạy vòng lặp gọi API dồn dập, Đức yêu cầu dừng "
        "at=2026-12-16T09:00+07:00",
        f"revoke {'x' * 41} grant=G1 at={STOP_AT}",
        "| grant=G1 | Ghi chú |",
        "Ghi chú grant=G1 ở đây.",
        "GRANT=G1",
        "ｇｒａｎｔ=G1",
        "ＧＲＡＮＴ＝Ｇ１",
    ],
)
def test_outside_key_values_fail_closed(tmp_path: Path, text: str) -> None:
    with pytest.raises(LedgerError, match="^bad_value$"):
        load(write_ledger_with(tmp_path, text, "outside"))


@pytest.mark.parametrize("key", ["grant", "at", "items", "id", "model", "expires", "granted"])
def test_outside_keys_are_detected_across_lines(tmp_path: Path, key: str) -> None:
    with pytest.raises(LedgerError, match="^bad_value$"):
        load(write_ledger_with(tmp_path, f"{key}\n =x", "frontmatter"))


@pytest.mark.parametrize("word", STOP_WORDS)
def test_bare_stop_word_in_different_marker_prose_is_bad_value(tmp_path: Path, word: str) -> None:
    marker = f"resume at={STOP_AT}" if word == "suspend" else f"effective items=2 at={STOP_AT}"
    line = f"- {word} <!-- tier4:{marker} -->"
    with pytest.raises(LedgerError, match="^bad_value$"):
        load(write_ledger_with(tmp_path, line))


def test_stop_noun_in_different_marker_prose_is_bad_value(tmp_path: Path) -> None:
    line = f"- suspension <!-- tier4:revoke grant=G1 at={STOP_AT} -->"
    with pytest.raises(LedgerError, match="^bad_value$"):
        load(write_ledger_with(tmp_path, line))


def test_revocation_prose_with_revoke_marker_is_bad_value(tmp_path: Path) -> None:
    """Vòng 17: bỏ phép che chữ dừng cùng loại (Fable 2026-12-16)
    — sổ vẫn đóng, chỉ đổi mã từ revoked/suspended sang bad_value.
    """
    line = f"- revocation <!-- tier4:revoke grant=G1 at={STOP_AT} -->"
    with pytest.raises(LedgerError, match="^bad_value$"):
        load(write_ledger_with(tmp_path, line))


@pytest.mark.parametrize("prose", ["tạm ngừng"])
def test_suspend_prose_with_suspend_marker_is_allowed(tmp_path: Path, prose: str) -> None:
    line = f"- {prose} <!-- tier4:suspend at={STOP_AT} -->"
    assert load(write_ledger_with(tmp_path, line)).state_at(date(2026, 12, 21)).reason_code == "suspended"


@pytest.mark.parametrize("prose", ["suspend", "suspension"])
def test_suspend_prose_with_suspend_marker_is_bad_value(tmp_path: Path, prose: str) -> None:
    """Vòng 17: bỏ phép che chữ dừng cùng loại (Fable 2026-12-16)
    — sổ vẫn đóng, chỉ đổi mã từ revoked/suspended sang bad_value.
    """
    line = f"- {prose} <!-- tier4:suspend at={STOP_AT} -->"
    with pytest.raises(LedgerError, match="^bad_value$"):
        load(write_ledger_with(tmp_path, line))


@pytest.mark.parametrize("kind", ["grant", "effective", "revoke", "suspend", "resume"])
def test_squeezed_marker_kind_in_machine_prose_fails_closed(tmp_path: Path, kind: str) -> None:
    line = f"- tier 4 : {kind} <!-- tier4:effective items=2 at={STOP_AT} -->"
    with pytest.raises(LedgerError, match="^bad_value$"):
        load(write_ledger_with(tmp_path, line))


@pytest.mark.parametrize(
    ("prose", "marker"),
    [
        (f"REVOKE grant = G1 at = {STOP_AT}", "effective items=3 at=2026-12-15T00:00:00Z"),
        (f"ＲＥＶＯＫＥ grant = G1 at = {STOP_AT}", "effective items=3 at=2026-12-15T00:00:00Z"),
        (f"ghi suspend at={STOP_AT}", "resume at=2026-12-15T01:00:00Z"),
        ("revoke grant=G1", f"revoke grant=G1 at={STOP_AT}"),
        (f"at={STOP_AT} suspend", f"suspend at={STOP_AT}"),
    ],
    ids=["revoke", "fullwidth-revoke", "suspend", "revoke-with-revoke", "suspend-with-suspend"],
)
def test_stop_values_in_machine_prose_fail_closed(tmp_path: Path, prose: str, marker: str) -> None:
    with pytest.raises(LedgerError, match="^bad_value$"):
        load(write_ledger_with(tmp_path, f"- {prose} <!-- tier4:{marker} -->"))


@pytest.mark.parametrize("field", ["grant = G1", "grant:G1"])
def test_invalid_grant_field_in_machine_section_fails_closed(tmp_path: Path, field: str) -> None:
    line = f"- Thu hồi. <!-- tier4:revoke {field} at={STOP_AT} -->"
    with pytest.raises(LedgerError, match="^bad_value$"):
        load(write_ledger_with(tmp_path, line))


def test_seeded_mutations_of_misplaced_revocation_never_authorize(tmp_path: Path) -> None:
    rng = random.Random(20608)
    other_punctuation = [
        char for char in map(chr, range(0x80, 0x3000))
        if unicodedata.category(char) in {"Po", "Sm"} and char not in "«»·–—“”‘’…"
    ]
    additions = (" ", "\n", "\u00a0", "\u034f", "\ufe0f", "\u2800", "\u200b",
                 "&#58;", "&#x3A;", "&amp;colon;", "\\", "<!--x-->", "<b>", "<x>",
                 "](x)", "[^1]", *rng.sample(other_punctuation, 30))
    lines = (FIXTURES / "ok.md").read_text(encoding="utf-8").splitlines()
    locations = list(range(6, lines.index(MACHINE_HEADING))) + [len(lines) + 2]
    lines.extend(["", "## Ghi chú"])
    path = tmp_path / "mutated-ledger.md"
    marker = "tier4:revoke"
    authorized = []
    for case in range(600):
        mutated = marker
        positions = rng.sample(range(1, len(marker)), rng.randint(1, 4))
        for position in sorted(positions, reverse=True):
            mutated = mutated[:position] + rng.choice(additions) + mutated[position:]
        index = rng.choice(locations)
        line = f"- Thu hồi. {mutated} grant=G1 at={STOP_AT}"
        write_lf(path, "\n".join([*lines[:index], line, *lines[index:]]) + "\n")
        try:
            state = load(path).state_at(date(2026, 12, 21))
        except LedgerError as error:
            assert error.reason_code == "bad_value"
        else:
            if state.valid or state.reason_code != "stray_stop_marker":
                authorized.append(case)
    assert not authorized, f"Unexpected state for mutations {authorized}"


def test_leading_format_control_is_rejected(tmp_path: Path) -> None:
    path = tmp_path / "ledger.md"
    original = (FIXTURES / "ok.md").read_text(encoding="utf-8")
    write_lf(path, "\ufeff" + original)
    with pytest.raises(LedgerError, match="^bad_value$"):
        load(path)


def test_crlf_uses_same_line_numbers_in_frontmatter_and_body(tmp_path: Path) -> None:
    path = write_ledger_with(tmp_path, "`tier 4 : suspend`", "frontmatter")
    data = path.read_bytes()
    path.write_bytes(data.replace(b"\n", b"\r\n"))
    ledger = load(path)
    assert ledger.state_at(date(2026, 12, 21)).reason_code == "stray_stop_marker"
    assert len(ledger.warnings) == 1 and ledger.warnings[0].startswith("Dòng 6:")


@pytest.mark.parametrize("heading", ["", " " + MACHINE_HEADING, MACHINE_HEADING + " ",
                                    f"{MACHINE_HEADING}\n\n{MACHINE_HEADING}"])
def test_exactly_one_literal_machine_heading(tmp_path: Path, heading: str) -> None:
    path = tmp_path / "ledger.md"
    original = (FIXTURES / "ok.md").read_text(encoding="utf-8")
    write_lf(path, original.replace(MACHINE_HEADING, heading))
    with pytest.raises(LedgerError, match="^bad_value$"):
        load(path)


def test_repeated_guide_line_fails_closed(tmp_path: Path) -> None:
    original = (FIXTURES / "ok.md").read_text(encoding="utf-8")
    guide = next(line for line in original.split("\n") if line.startswith("Chỉ thêm, "))
    with pytest.raises(LedgerError, match="^bad_value$"):
        load(write_ledger_with(tmp_path, guide))


@pytest.mark.parametrize("heading", ["# Ghi chú", "## Ghi chú"])
def test_only_non_stop_markers_after_section_are_ignored(tmp_path: Path, heading: str) -> None:
    ledger = load(write_ledger_with(
        tmp_path,
        f"{heading}\n"
        f"- Bật. tier4:effective 2 {STOP_AT}\n"
        "- Cấp lại. tier4:grant G2 test 2026-12-16T00:00:00Z 2027-01-01T00:00:00Z 2\n"
        f"- Xác nhận lại. tier4:resume {STOP_AT}",
    ))
    assert not ledger.warnings
    assert ledger.state_at(date(2026, 12, 21)) == State(
        True, "ok", "G1", "claude-fable-5-2", frozenset({3, 4, 5})
    )


@pytest.mark.parametrize(
    "line",
    [
        "- Mẫu <!-- tier4:example --> phần tiếp theo",
        "- Mẫu <!-- ghi chú <!-- tier4:example -->",
        "- Mẫu <!-- TIER4 :effective items=2 at=2026-12-20T10:00:00Z -->",
        "- Mẫu <!-- tier4:effective ITEMS=2 at=2026-12-20T10:00:00Z -->",
        "Mẫu <!-- tier4:effective items=2 at=2026-12-20T10:00:00Z -->",
        "- Mẫu <!--\n  tier4:effective items=2 at=2026-12-20T10:00:00Z -->",
    ],
)
def test_unprotected_marker_like_comments_fail_closed(tmp_path: Path, line: str) -> None:
    path = tmp_path / "invalid-marker.md"
    original = (FIXTURES / "ok.md").read_text(encoding="utf-8")
    with path.open("w", encoding="utf-8", newline="\n") as stream:
        stream.write(original + f"\n{line}\n")
    with pytest.raises(LedgerError) as raised:
        load(path)
    assert raised.value.reason_code == "bad_value"


def test_revoke_can_reference_later_line(tmp_path: Path) -> None:
    path = tmp_path / "forward-revoke.md"
    original = (FIXTURES / "regrant-narrow.md").read_text(encoding="utf-8")
    with path.open("w", encoding="utf-8", newline="\n") as stream:
        stream.write(
            original.replace(
                "- Cấp lại phạm vi hẹp.",
                "- Thu hồi. <!-- tier4:revoke grant=G2 at=2026-12-29T09:00:00Z -->\n"
                "- Cấp lại phạm vi hẹp.",
            )
        )
    state = load(path).state_at(datetime.fromisoformat("2026-12-29T09:00:00+00:00"))
    assert state.grant_id == "G2"
    assert state.reason_code == "revoked"


@pytest.mark.parametrize(("marker", "reason"), [
    ("revoke grant=G1", "revoked"),
    ("suspend", "suspended"),
])
def test_future_stop_uses_read_time_for_state_and_stop_range(tmp_path: Path, marker, reason) -> None:
    now = datetime.fromisoformat("2026-12-21T12:00:00+07:00")
    earlier = now - timedelta(microseconds=1)
    at = "2026-12-21T12:00:00Z"
    line = f"- Ghi sổ. <!-- tier4:{marker} at={at} -->"
    path = write_ledger_with(tmp_path, line)
    ledger = load(path, now=now)
    assert ledger.state_at(earlier).reason_code == "ok"
    assert ledger.state_at(now).reason_code == reason
    assert ledger.stops_between(earlier, earlier) is None
    assert ledger.stops_between(now, now) == reason
    (warning,) = ledger.warnings
    line_number = path.read_text(encoding="utf-8").splitlines().index(line) + 1
    assert all(fragment in warning for fragment in (
        "future_stop_marker", str(line_number), marker.split()[0], at,
    ))


@pytest.mark.parametrize("reverse", [False, True])
def test_suspend_wins_tie_with_resume_in_either_order(tmp_path: Path, reverse: bool) -> None:
    at = "2026-12-21T12:00:00+07:00"
    lines = [f"- Ghi sổ. <!-- tier4:{kind} at={at} -->" for kind in ("suspend", "resume")]
    if reverse:
        lines.reverse()
    lines.append("- Ghi sổ. <!-- tier4:resume at=2026-12-21T13:00:00+07:00 -->")
    ledger = load(write_ledger_with(tmp_path, "\n".join(lines)), now=FIXTURE_READ_AT)
    assert ledger.state_at(datetime.fromisoformat(at)).reason_code == "suspended"
    assert ledger.state_at(datetime.fromisoformat("2026-12-21T13:00:00+07:00")).reason_code == "ok"


@pytest.mark.parametrize("note", ["Đạt = có", "Kết quả: Đạt=", "| Đạt |", "Đat= có", "đȧt= có"])
def test_vietnamese_words_in_notes_are_not_outside_keys(tmp_path: Path, note: str) -> None:
    ledger = load(write_ledger_with(tmp_path, note, "outside"))
    assert ledger.state_at(date(2026, 12, 21)).reason_code == "ok"
