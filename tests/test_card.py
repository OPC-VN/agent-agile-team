"""SPR-41 TK4 (FR1, FR3, FR7, SC2): thẻ trạng thái, bộ đọc chung `_card.py`, lệnh gắn phiên, ba luật `check.py`."""

from __future__ import annotations

import json
import os
from pathlib import Path

import pytest

from conftest import run_script, write_lf

import _card
import agile_state as st
import check

CARD_OK = """<!-- agile:card:start updated=2026-12-05 10:00 -->
- **Mục tiêu và cổng đã qua:** xuất CSV; Cổng 1 Đạt 2026-12-05 «Duyệt».
- **Quyết định đang hiệu lực:** DN1 (b) «Đổi DN1 sang b» · DN3 (b) «DN3 chọn b».
- **Nhật ký đổi quyết định:** DN1 (a) → (b) 2026-12-05; DN2 → thay bởi DN3.
- **Vấn đề mới phát sinh:** chưa có.
  - **Mâu thuẫn chờ quyết:** không.
- **Việc kế tiếp và mốc commit:** TK2; commit abc1234.
<!-- agile:card:end -->
"""

DN_TABLE = """## Quyết định cần người

PLAN có 3 **decision** (DN):

| Mã | Câu hỏi | Lựa chọn | Khuyến nghị | Người quyết · trạng thái |
|---|---|---|---|---|
| DN1 (ngày) | ? | (a) · (b) | (a) | người · chốt (b) 2026-12-05 «Đổi DN1 sang b» |
| DN2 (phân cách cũ) | ? | (a) | (a) | người · thay bởi DN3 |
| DN3 (phân cách) | ? | (a) · (b) | (b) | người · chốt (b) 2026-12-05 «DN3 chọn b» |
| DN4 (mở) | ? | (a) · (b) | (a) | người · mở |
"""


def _progress(card: str = CARD_OK, created: str = "2026-12-05") -> str:
    return (f"---\nid: SPR-07-progress\ndoc: progress\ntitle: Thử\nsprint: SPR-07\nrequest: RQ-007\nfeature: null\n"
            f"status: in_progress\nsize: large\nrisk: normal\nrisk_tags: []\nreview_round: 0\nroles:\n"
            f"  implementer: [T2, agent-im1]\ncreated: {created}\nupdated: {created}\nlinks:\n  spec: SPEC.md\n"
            f"  plan: PLAN.md\n  report: REPORT.md\n---\n\n# Thử — Tiến độ (PROGRESS)\n\n> **Kết luận:** 0/2 việc.\n\n"
            f"{card}\n## 1. Bảng trạng thái việc\n\n## 2. Vướng mắc\n\n## 3. Vòng kiểm định hiện tại\n\n## 4. Nhật ký\n")


def _sprint(tmp_path: Path, card: str = CARD_OK, plan_table: str = DN_TABLE, created: str = "2026-12-05") -> Path:
    folder = tmp_path / "docs" / "plans" / f"{created}-demo"
    folder.mkdir(parents=True)
    write_lf(folder / "PROGRESS.md", _progress(card, created))
    write_lf(folder / "PLAN.md", "---\ndoc: plan\n---\n\n# Thử — PLAN\n\n" + plan_table)
    return folder


# --- bộ đọc thẻ ------------------------------------------------------------------------------------------


def test_find_card_reads_block_sections_and_timestamp():
    card = _card.find_card(_progress())
    assert card is not None and card.updated == "2026-12-05 10:00"
    assert _card.missing_sections(card) == []
    assert any("DN1 (b)" in line for line in card.sections["decisions"])
    assert card.length == len(card.body)


def test_find_card_absent_returns_none():
    assert _card.find_card("# không có thẻ\n") is None


def test_unclosed_card_is_an_error():
    with pytest.raises(_card.CardError):
        _card.find_card("<!-- agile:card:start updated=2026-12-05 10:00 -->\n- **Mục tiêu và cổng đã qua:** x\n")


def test_letter_prefixed_sections_are_recognised():
    text = CARD_OK.replace("**Mục tiêu và cổng đã qua:**", "**(a) Mục tiêu · cổng:**")
    card = _card.find_card(text)
    assert _card.missing_sections(card) == []


def test_english_labels_are_recognised():
    text = ("<!-- agile:card:start updated=2026-12-05 10:00 -->\n- **Goal and gates passed:** x\n"
            "- **Decisions in force:** DN1 (a)\n- **Decision change log:** none\n- **New issues:** none\n"
            "- **Next step and commit:** TK1\n<!-- agile:card:end -->\n")
    assert _card.missing_sections(_card.find_card(text)) == []


def test_missing_section_is_named():
    text = CARD_OK.replace("- **Vấn đề mới phát sinh:** chưa có.\n", "")
    text = text.replace("  - **Mâu thuẫn chờ quyết:** không.\n", "")
    assert _card.missing_sections(_card.find_card(text)) == ["issues"]


def test_missing_timestamp_is_reported():
    card = _card.find_card(CARD_OK.replace(" updated=2026-12-05 10:00", ""))
    assert card.updated is None


# --- ô DN và độ tươi (FR1.4) -------------------------------------------------------------------------------


def test_decision_cells_parse_three_forms():
    decisions, bad = _card.parse_decisions(DN_TABLE)
    assert decisions["DN1"] == ("decided", "b") and decisions["DN2"] == ("superseded", "DN3")
    assert decisions["DN4"] == ("open", None) and bad == []


def test_decision_cell_english_forms():
    table = DN_TABLE.replace("người · chốt (b) 2026-12-05 «Đổi DN1 sang b»", 'human · decided (b) 2026-12-05 "switch"')
    table = table.replace("người · thay bởi DN3", "human · superseded by DN3").replace("người · mở", "human · open")
    decisions, bad = _card.parse_decisions(table.replace("Người quyết · trạng thái", "Decider · status")
                                           .replace("| Mã |", "| Code |"))
    assert decisions["DN1"] == ("decided", "b") and decisions["DN2"] == ("superseded", "DN3") and bad == []


def test_decision_cell_outside_three_forms_is_bad():
    decisions, bad = _card.parse_decisions(DN_TABLE.replace("người · mở", "đã quyết (a)"))
    assert "DN4" not in decisions and bad == ["DN4"]


def test_fresh_card():
    status = _card.freshness(_card.find_card(CARD_OK), _card.parse_decisions(DN_TABLE)[0])
    assert status == ("fresh", [])


def test_typo_fix_does_not_make_card_stale():
    edited = DN_TABLE.replace("| DN1 (ngày) | ? |", "| DN1 (ngày hạn) | Ngày hạn ghi thế nào? |")
    assert _card.freshness(_card.find_card(CARD_OK), _card.parse_decisions(edited)[0])[0] == "fresh"


def test_new_decided_dn_missing_from_card_is_stale():
    table = DN_TABLE.replace("người · mở", "người · chốt (a) 2026-12-06 «Chọn a»")
    state, reasons = _card.freshness(_card.find_card(CARD_OK), _card.parse_decisions(table)[0])
    assert state == "stale" and any("DN4" in r for r in reasons)


def test_changed_letter_is_stale():
    table = DN_TABLE.replace("người · chốt (b) 2026-12-05 «DN3 chọn b»", "người · chốt (a) 2026-12-06 «DN3 về a»")
    state, reasons = _card.freshness(_card.find_card(CARD_OK), _card.parse_decisions(table)[0])
    assert state == "stale" and any("DN3" in r and "(b)" in r and "(a)" in r for r in reasons)


def test_superseded_still_in_force_section_is_stale():
    card = CARD_OK.replace("DN3 (b) «DN3 chọn b»", "DN3 (b) «DN3 chọn b» · DN2 (a)")
    state, reasons = _card.freshness(_card.find_card(card), _card.parse_decisions(DN_TABLE)[0])
    assert state == "stale" and any("DN2" in r for r in reasons)


def test_superseded_missing_from_change_log_is_stale():
    card = CARD_OK.replace("DN2 → thay bởi DN3.", "")
    state, reasons = _card.freshness(_card.find_card(card), _card.parse_decisions(DN_TABLE)[0])
    assert state == "stale" and any("DN2" in r for r in reasons)


def test_named_code_with_letter_is_read(tmp_path):  # review RF1 (tech): `DNn (tên) (x)` theo luật mã kèm tên ngắn
    card = CARD_OK.replace("DN1 (b) «Đổi DN1 sang b»", "DN1 (định dạng ngày) (b) «Đổi DN1 sang b»")
    assert _card.freshness(_card.find_card(card), _card.parse_decisions(DN_TABLE)[0]) == ("fresh", [])


def test_superseded_named_in_force_section_without_letter_is_stale():  # review RF1 (tech)
    card = CARD_OK.replace("DN3 (b) «DN3 chọn b».", "DN3 (b) «DN3 chọn b» · DN2 (phân cách cũ) (a).")
    state, reasons = _card.freshness(_card.find_card(card), _card.parse_decisions(DN_TABLE)[0])
    assert state == "stale" and any("DN2" in r for r in reasons)
    card = CARD_OK.replace("DN3 (b) «DN3 chọn b».", "DN3 (b) «DN3 chọn b» · DN2 vẫn dùng.")
    assert _card.freshness(_card.find_card(card), _card.parse_decisions(DN_TABLE)[0])[0] == "stale"


@pytest.mark.parametrize("table", [DN_TABLE.replace("người · chốt (b) 2026-12-05 «Đổi DN1 sang b»", "người · mở"),
                                   DN_TABLE.replace("Người quyết · trạng thái", "Chủ quyết")])
def test_in_force_code_not_decided_in_table_is_stale(table):  # review RF2 (silent failure)
    state, reasons = _card.freshness(_card.find_card(CARD_OK), _card.parse_decisions(table)[0])
    assert state == "stale" and any("DN1" in r for r in reasons)


def test_card_budget_follows_measured_coefficient():  # TK3: 1.698 chars/token, cap ~2,000 tokens (FR1.2)
    assert _card.CARD_BUDGET == int(2000 * 1.698)


@pytest.mark.parametrize("name", ["notes.md", "PLAN.md"])
def test_bind_only_accepts_sprint_state_files(tmp_path, name):  # review RF6 (tech)
    p = tmp_path / name
    write_lf(p, "x")
    with pytest.raises(ValueError):
        st.bind_session("s", p, tmp_path / "state")


@pytest.mark.parametrize("damage,reason", [("corrupt", "corrupt"), ("missing", "target_missing"),
                                           ("closed", "closed"), ("none", "unbound")])
def test_binding_status_reasons(tmp_path, damage, reason):  # review RF1 (silent failure)
    folder = _sprint(tmp_path)
    state = tmp_path / "state"
    if damage != "none":
        st.bind_session("sb", folder / "PROGRESS.md", state)
    if damage == "corrupt":
        write_lf(st.binding_file("sb", state), "{bad")
    elif damage == "missing":
        (folder / "PROGRESS.md").unlink()
    elif damage == "closed":
        p = folder / "PROGRESS.md"
        write_lf(p, p.read_text(encoding="utf-8").replace("status: in_progress", "status: dropped"))
    assert st.binding_status("sb", state) == (None, reason)


def test_card_status_reads_progress_and_plan(tmp_path):
    folder = _sprint(tmp_path)
    res = _card.card_status(folder / "PROGRESS.md")
    assert res["state"] == "fresh" and res["length"] > 0 and res["card"] is not None


def test_card_status_missing_and_too_large(tmp_path):
    folder = _sprint(tmp_path, card="")
    assert _card.card_status(folder / "PROGRESS.md")["state"] == "missing"
    big = tmp_path / "big.md"
    big.write_bytes(b"x" * (_card.MAX_READ + 1))
    with pytest.raises(_card.CardError):
        _card.card_status(big)


# --- luật check.py (FR3) ---------------------------------------------------------------------------------


def _rules(folder: Path) -> list:
    report = check.check_paths([folder / "PROGRESS.md"])
    return [(f.rule, f.message) for f in report.findings if f.rule.startswith("card-")]


def test_check_card_ok(tmp_path):
    assert _rules(_sprint(tmp_path)) == []


def test_check_card_missing(tmp_path):
    found = _rules(_sprint(tmp_path, card=""))
    assert [r for r, _ in found] == ["card-missing"]


def test_check_card_missing_section_named(tmp_path):
    card = CARD_OK.replace("- **Việc kế tiếp và mốc commit:** TK2; commit abc1234.\n", "")
    found = _rules(_sprint(tmp_path, card=card))
    assert found and found[0][0] == "card-missing" and "Việc kế tiếp" in found[0][1]


def test_check_card_missing_timestamp(tmp_path):
    found = _rules(_sprint(tmp_path, card=CARD_OK.replace(" updated=2026-12-05 10:00", "")))
    assert found and found[0][0] == "card-missing"


def test_check_card_over_budget(tmp_path):
    card = CARD_OK.replace("chưa có.", "x" * (_card.CARD_BUDGET + 10))
    found = _rules(_sprint(tmp_path, card=card))
    assert found and found[0][0] == "card-over-budget" and str(_card.CARD_BUDGET) in found[0][1]


def test_check_card_stale(tmp_path):
    table = DN_TABLE.replace("người · mở", "người · chốt (a) 2026-12-06 «Chọn a»")
    found = _rules(_sprint(tmp_path, plan_table=table))
    assert found and found[0][0] == "card-stale-decision" and "DN4" in found[0][1]


def test_check_bad_dn_cell(tmp_path):
    found = _rules(_sprint(tmp_path, plan_table=DN_TABLE.replace("người · mở", "đã xong")))
    assert found and found[0][0] == "card-stale-decision" and "DN4" in found[0][1]


def test_check_old_sprint_is_untouched(tmp_path):
    day_before = "2026-12-01"
    assert day_before < _card.CARD_EFFECTIVE
    assert _rules(_sprint(tmp_path, card="", created=day_before)) == []


def test_check_sprint_single_file(tmp_path):
    folder = tmp_path / "docs" / "plans" / "2026-12-05-tiny"
    folder.mkdir(parents=True)
    text = _progress().replace("doc: progress", "doc: sprint").replace("PROGRESS)", "SPRINT)") + "\n" + DN_TABLE
    write_lf(folder / "SPRINT.md", text)
    report = check.check_paths([folder / "SPRINT.md"])
    assert not [f for f in report.findings if f.rule.startswith("card-")]


def test_card_rules_registered():
    for rule in ("card-missing", "card-over-budget", "card-stale-decision"):
        assert check.RULES[rule][0] == check.PHAI


# --- gắn phiên (FR7) -------------------------------------------------------------------------------------


def test_bind_unbind_roundtrip(tmp_path):
    folder = _sprint(tmp_path)
    state = tmp_path / "state"
    path = st.bind_session("sess-1", folder / "PROGRESS.md", state)
    assert path.is_file() and path.parent.name == "bindings"
    bound = st.read_binding("sess-1", state)
    assert bound == (folder / "PROGRESS.md").resolve()
    assert st.unbind_session("sess-1", state) is True
    assert st.read_binding("sess-1", state) is None
    assert st.unbind_session("sess-1", state) is False


def test_bind_requires_existing_absolute_progress(tmp_path):
    with pytest.raises(ValueError):
        st.bind_session("s", Path("relative/PROGRESS.md"), tmp_path)
    with pytest.raises(ValueError):
        st.bind_session("s", tmp_path / "nope.md", tmp_path)
    with pytest.raises(ValueError):
        st.bind_session("", tmp_path / "nope.md", tmp_path)


def test_binding_to_missing_file_counts_as_unbound(tmp_path):
    folder = _sprint(tmp_path)
    state = tmp_path / "state"
    st.bind_session("s2", folder / "PROGRESS.md", state)
    (folder / "PROGRESS.md").unlink()
    assert st.read_binding("s2", state) is None


def test_binding_to_closed_sprint_counts_as_unbound(tmp_path):
    folder = _sprint(tmp_path)
    state = tmp_path / "state"
    st.bind_session("s3", folder / "PROGRESS.md", state)
    p = folder / "PROGRESS.md"
    write_lf(p, p.read_text(encoding="utf-8").replace("status: in_progress", "status: done"))
    assert st.read_binding("s3", state) is None


def test_corrupt_binding_counts_as_unbound(tmp_path):
    state = tmp_path / "state"
    (state / "bindings").mkdir(parents=True)
    write_lf(state / "bindings" / "s4.json", "{broken")
    assert st.read_binding("s4", state) is None


def test_bind_cli_outside_project(tmp_path):
    folder = _sprint(tmp_path)
    state = tmp_path / "state"
    env = {"AGENT_AGILE_STATE_DIR": str(state)}
    res = run_script("agile_state.py", "bind", "--session", "cli-1", "--progress", str(folder / "PROGRESS.md"),
                     env=env, cwd=tmp_path)
    assert res.returncode == 0, res.stderr
    assert (state / "bindings" / "cli-1.json").is_file()
    res = run_script("agile_state.py", "bind", "--session", "cli-1", env=env, cwd=tmp_path)
    assert res.returncode == 2
    res = run_script("agile_state.py", "unbind", "--session", "cli-1", env=env, cwd=tmp_path)
    assert res.returncode == 0 and not (state / "bindings" / "cli-1.json").exists()


def test_bind_in_process_cli_and_edge_cases(tmp_path, monkeypatch, capsys):
    folder = _sprint(tmp_path)
    state = tmp_path / "state"
    monkeypatch.setenv("AGENT_AGILE_STATE_DIR", str(state))
    progress = str(folder / "PROGRESS.md")
    assert st.main(["bind", "--session", "ip-1", "--progress", progress]) == 0
    assert "bound session ip-1" in capsys.readouterr().out
    assert st.main(["bind", "--progress", progress]) == 2
    assert st.main(["bind", "--session", "ip-1", "--progress", "rel.md"]) == 2
    assert st.main(["unbind", "--session", "ip-1"]) == 0 and "unbound" in capsys.readouterr().out
    assert st.main(["unbind", "--session", "ip-1"]) == 0 and "not bound" in capsys.readouterr().out
    assert st.read_binding(None, state) is None and st.unbind_session(None, state) is False


@pytest.mark.parametrize("head", ["no frontmatter\n", "---\nstatus: done\n", "---\nstatus: [broken\n---\n"])
def test_frontmatter_status_edge_cases(tmp_path, head):
    p = tmp_path / "P.md"
    write_lf(p, head)
    assert st._frontmatter_status(p) is None
    assert st._frontmatter_status(tmp_path / "missing.md") is None


def test_card_status_of_unreadable_utf8(tmp_path):
    p = tmp_path / "PROGRESS.md"
    p.write_bytes(b"\xff\xfe broken")
    with pytest.raises(_card.CardError):
        _card.card_status(p)
    with pytest.raises(_card.CardError):
        _card.card_status(tmp_path / "missing.md")


def test_check_unreadable_card_is_card_missing(tmp_path):
    folder = _sprint(tmp_path, card="<!-- agile:card:start updated=2026-12-05 10:00 -->\n- x\n")
    found = _rules(folder)
    assert found and found[0][0] == "card-missing" and "không đọc được" in found[0][1]


# --- mẫu (FR1.3) ------------------------------------------------------------------------------------------


@pytest.mark.parametrize("name", ["PROGRESS.md", "SPRINT.md", "SPRINT-tiny.md"])
def test_templates_carry_card_skeleton(name):
    text = (check.c.TEMPLATES / "sprint" / name).read_text(encoding="utf-8")
    card = _card.find_card(text)
    assert card is not None and card.updated is not None and _card.missing_sections(card) == []


def test_plan_template_has_decided_cell_example():
    text = (check.c.TEMPLATES / "sprint" / "PLAN.md").read_text(encoding="utf-8")
    assert "chốt (" in text and "thay bởi DN" in text
