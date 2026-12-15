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
    ],
)
def test_path_tail_matches(cell: str, rel_tail: str, matches: bool) -> None:
    assert path_tail_matches(cell, rel_tail) is matches


def test_marker_outside_list_ignored() -> None:
    ledger = load(FIXTURES / "marker-outside-list.md")
    assert ledger.state_at(date(2026, 12, 21)).items == frozenset({3, 4, 5})
    assert not ledger.warnings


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
    "example",
    [
        "`<!-- tier4:example -->`",
        "``<!-- tier4:example -->``",
        "<!-- tier4:example --> phần tiếp theo",
        "<!-- ghi chú <!-- tier4:example -->",
    ],
)
def test_inline_examples_do_not_become_markers(tmp_path: Path, example: str) -> None:
    path = tmp_path / "inline.md"
    original = (FIXTURES / "ok.md").read_text(encoding="utf-8")
    with path.open("w", encoding="utf-8", newline="\n") as stream:
        stream.write(original + f"\n- Mẫu {example}\n")
    assert load(path).state_at(date(2026, 12, 17)).valid
