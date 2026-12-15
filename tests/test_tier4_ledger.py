"""Verify the Tier 4 ledger against checked-in Markdown examples."""

from __future__ import annotations

import json
import unicodedata
from datetime import date, datetime
from pathlib import Path

import pytest

from _tier4_ledger import (
    LedgerError,
    Row,
    State,
    ledger_path,
    load,
    normalize_quote,
    path_tail_matches,
)

FIXTURES = Path(__file__).parent / "fixtures" / "tier4"
MATRIX = json.loads((FIXTURES / "expected.json").read_text(encoding="utf-8"))
VERDICT_PATH = r"D:\work\repo\docs\plans\s\evidence\GATE-1-VERDICT.md"
VERDICT_TAIL = "docs/plans/s/evidence/GATE-1-VERDICT.md"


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

    ledger = load(path)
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


def test_latest_grant_exposes_id_and_model() -> None:
    ledger = load(FIXTURES / "regrant-narrow.md")
    assert ledger.state_at(date(2026, 12, 23)) == State(
        True, "ok", "G2", "claude-fable-5-2", frozenset({3, 4})
    )


@pytest.mark.parametrize(
    ("old", "new", "reason"),
    [
        (" items=1,2,3,4,5", "", "missing_key"),
        (" items=1,2,3,4,5", " items=0,6", "bad_value"),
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
def test_inline_examples_do_not_become_markers(tmp_path: Path, example_line: str) -> None:
    path = tmp_path / "inline.md"
    original = (FIXTURES / "ok.md").read_text(encoding="utf-8")
    with path.open("w", encoding="utf-8", newline="\n") as stream:
        stream.write(original + f"\n{example_line}\n")
    assert load(path).state_at(date(2026, 12, 17)).valid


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
def test_ignored_examples_cannot_hide_revocation(tmp_path: Path, example_line: str) -> None:
    path = tmp_path / "visible-revoke.md"
    original = (FIXTURES / "ok.md").read_text(encoding="utf-8")
    with path.open("w", encoding="utf-8", newline="\n") as stream:
        stream.write(
            original + f"\n{example_line}\n\n"
            "- Thu hồi. <!-- tier4:revoke grant=G1 at=2026-12-18T09:00:00Z -->\n"
        )
    assert load(path).state_at(date(2026, 12, 19)).reason_code == "revoked"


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
