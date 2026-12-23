"""Test cho scripts/orbit_workflow.py và mẫu hosts/orbit/sprint-agile.workflow.json (SPR-65, Lát 8, RQ-202).

Chạy: python -B -m pytest tests/test_orbit_workflow.py -p no:cacheprovider -rf

Mỗi kịch bản FR1.1–FR1.4, FR2.1–FR2.5, FR3.1–FR3.3, FR4.4 và SC3 có test mang mã kịch bản trong tên. Công cụ và mẫu nạp bằng
đường tệp; thiếu tệp thì test hỏng bằng assert (không lỗi cú pháp, không lỗi import).
"""

from __future__ import annotations

import copy
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
TOOL = REPO / "scripts" / "orbit_workflow.py"
TEMPLATE = REPO / "hosts" / "orbit" / "sprint-agile.workflow.json"
ORBIT_README = REPO / "hosts" / "orbit" / "README.md"
HOSTS_README = REPO / "hosts" / "README.md"
SCRIPTS_README = REPO / "scripts" / "README.md"

WORK_KINDS = ("research", "plan", "execute", "review")
EXPECTED_KINDS = {
    "intake": "research",
    "research": "research",
    "spec_plan": "plan",
    "plan_review": "review",
    "gate1": "governor",
    "execute": "execute",
    "tech_review": "review",
    "biz_review": "review",
    "fix_cap": "governor",
    "report": "plan",
    "gate2": "governor",
    "hold": "governor",
    "lessons": "research",
    "end": "end",
}
EXPECTED_EDGES = {
    ("intake", "research", "next"),
    ("research", "spec_plan", "next"),
    ("spec_plan", "plan_review", "next"),
    ("plan_review", "gate1", "pass"),
    ("gate1", "execute", "pass"),
    ("execute", "tech_review", "next"),
    ("tech_review", "biz_review", "pass"),
    ("tech_review", "execute", "fail"),
    ("tech_review", "fix_cap", "exhausted"),
    ("biz_review", "report", "pass"),
    ("biz_review", "execute", "fail"),
    ("biz_review", "fix_cap", "exhausted"),
    ("report", "gate2", "next"),
    ("gate2", "lessons", "pass"),
    ("gate2", "hold", "fail"),
    ("gate2", "hold", "exhausted"),
    ("lessons", "end", "next"),
    ("hold", "end", "next"),
    ("fix_cap", "end", "next"),
}
GATE_NODES = ("gate1", "fix_cap", "gate2", "hold")


# --------------------------------------------------------------------------------------------------
# Tiện ích dùng chung
# --------------------------------------------------------------------------------------------------

_MODULE_CACHE: dict = {}


def tool():
    """Nạp scripts/orbit_workflow.py bằng đường tệp; thiếu tệp thì hỏng bằng assert."""
    assert TOOL.is_file(), f"thiếu công cụ {TOOL.relative_to(REPO).as_posix()}"
    if "mod" not in _MODULE_CACHE:
        spec = importlib.util.spec_from_file_location("orbit_workflow_under_test", str(TOOL))
        assert spec is not None and spec.loader is not None
        mod = importlib.util.module_from_spec(spec)
        sys.modules["orbit_workflow_under_test"] = mod
        spec.loader.exec_module(mod)
        _MODULE_CACHE["mod"] = mod
    return _MODULE_CACHE["mod"]


def read_template_text() -> str:
    assert TEMPLATE.is_file(), f"thiếu mẫu {TEMPLATE.relative_to(REPO).as_posix()}"
    return TEMPLATE.read_text(encoding="utf-8")


def load_template() -> dict:
    return json.loads(read_template_text())


def node_of(doc: dict, node_id: str) -> dict:
    found = [n for n in doc["nodes"] if n["id"] == node_id]
    assert len(found) == 1, f"không có đúng một nút {node_id}"
    return found[0]


def manual_build(doc_template: dict, cwd: str, verify_argv: list) -> dict:
    """Dựng khuôn bằng tay (không qua công cụ) để các ca hỏng không phụ thuộc lệnh render."""
    doc = copy.deepcopy(doc_template)
    for node in doc["nodes"]:
        if node["kind"] in WORK_KINDS:
            node["cwd"] = cwd
            node["verify_argv"] = list(verify_argv)
    return doc


def build_doc(tmp_path: Path) -> dict:
    """Mẫu đã dựng: cwd = tmp_path, verify = verify.py (tạo thật)."""
    (tmp_path / "verify.py").write_text("print('ok')\n", encoding="utf-8")
    return manual_build(load_template(), str(tmp_path), ["python", "verify.py"])


def drop_node(doc: dict, node_id: str) -> None:
    before = len(doc["nodes"])
    doc["nodes"] = [n for n in doc["nodes"] if n["id"] != node_id]
    assert len(doc["nodes"]) == before - 1, f"mẫu không có nút {node_id}"
    doc["edges"] = [e for e in doc["edges"] if e["from"] != node_id and e["to"] != node_id]


def drop_edge(doc: dict, src: str, dst: str, on: str) -> None:
    kept = [e for e in doc["edges"] if not (e["from"] == src and e["to"] == dst and e["on"] == on)]
    assert len(kept) == len(doc["edges"]) - 1, f"mẫu không có đúng một cạnh {src} -{on}-> {dst}"
    doc["edges"] = kept


def add_edge(doc: dict, src: str, dst: str, on: str) -> None:
    doc["edges"].append({"from": src, "to": dst, "on": on})


def drop_key(node: dict, key: str) -> None:
    assert key in node, f"nút {node['id']} không có khoá {key}"
    del node[key]


def run_tool(args, tmp_cwd: Path | None = None, env_extra: dict | None = None):
    """Chạy `python -B scripts/orbit_workflow.py ...`; stdout/stderr trả dạng bytes. Không đặt PYTHONIOENCODING
    để thấy công cụ tự ép stdout UTF-8."""
    assert TOOL.is_file(), f"thiếu công cụ {TOOL.relative_to(REPO).as_posix()}"
    env = dict(os.environ)
    for key in ("PYTHONIOENCODING", "PYTHONUTF8"):
        env.pop(key, None)
    if env_extra:
        env.update(env_extra)
    return subprocess.run(
        [sys.executable, "-B", str(TOOL), *[str(a) for a in args]],
        capture_output=True,
        env=env,
        cwd=str(tmp_cwd or REPO),
        stdin=subprocess.DEVNULL,
        timeout=120,
    )


def out_text(proc) -> str:
    return proc.stdout.decode("utf-8")


def err_text(proc) -> str:
    return proc.stderr.decode("utf-8", errors="replace")


def write_doc(path: Path, doc: dict) -> Path:
    path.write_bytes(json.dumps(doc, ensure_ascii=False, indent=2).encode("utf-8"))
    return path


# --------------------------------------------------------------------------------------------------
# Bảng ca hỏng dùng chung cho FR2.x và SC3.
# Ca hỏng lược đồ: tên -> (hàm sửa, (mã `workflow_*`, nút hoặc None)) — giá trị kỳ vọng đã đối chiếu với Orbit.
# Ca hỏng agile: tên -> (hàm sửa, mã agile, nút hoặc None nếu không ghim nút); lược đồ phải qua và Orbit nhận.
# --------------------------------------------------------------------------------------------------


def m_schema_unsupported(doc):
    doc["schema_version"] = 3


def m_node_field_doc(doc):
    doc["name"] = ""


def m_node_field_node(doc):
    drop_key(node_of(doc, "intake"), "x")


def m_size(doc):
    for index in range(3):
        doc["nodes"].append({"id": f"extra{index}", "kind": "end", "title": "Thừa", "x": 0, "y": 0})


def m_kind_unknown_node(doc):
    node_of(doc, "intake")["kind"] = "bogus"


def m_kind_unknown_edge(doc):
    add_edge(doc, "intake", "research", "later")


def m_entry_missing(doc):
    doc["entry"] = "nope"


def m_entry_unreachable(doc):
    doc["nodes"].append({"id": "orphan", "kind": "end", "title": "Mồ côi", "x": 0, "y": 0})


def m_edge_unknown(doc):
    add_edge(doc, "intake", "ghost", "next")


def m_fail_target(doc):
    drop_edge(doc, "tech_review", "execute", "fail")
    add_edge(doc, "tech_review", "report", "fail")


def m_risk_ungoverned(doc):
    add_edge(doc, "spec_plan", "execute", "next")


def m_execute_self_sign(doc):
    add_edge(doc, "execute", "report", "pass")


def m_fix_cap_missing(doc):
    drop_edge(doc, "tech_review", "fix_cap", "exhausted")


def m_cycle(doc):
    add_edge(doc, "report", "report", "next")


SCHEMA_CASES = {
    "workflow_schema_unsupported": (m_schema_unsupported, ("workflow_schema_unsupported", None)),
    "workflow_node_field_doc": (m_node_field_doc, ("workflow_node_field", None)),
    "workflow_node_field_node": (m_node_field_node, ("workflow_node_field", "intake")),
    "workflow_size": (m_size, ("workflow_size", None)),
    "workflow_kind_unknown_node": (m_kind_unknown_node, ("workflow_kind_unknown", "intake")),
    "workflow_kind_unknown_edge": (m_kind_unknown_edge, ("workflow_kind_unknown", "intake")),
    "workflow_entry_invalid_missing": (m_entry_missing, ("workflow_entry_invalid", None)),
    "workflow_entry_invalid_unreachable": (m_entry_unreachable, ("workflow_entry_invalid", "intake")),
    "workflow_edge_unknown_node": (m_edge_unknown, ("workflow_edge_unknown_node", "intake")),
    "workflow_fail_target_invalid": (m_fail_target, ("workflow_fail_target_invalid", "tech_review")),
    "workflow_risk_ungoverned": (m_risk_ungoverned, ("workflow_risk_ungoverned", "execute")),
    "workflow_execute_self_sign": (m_execute_self_sign, ("workflow_execute_self_sign", "execute")),
    "workflow_fix_cap_missing": (m_fix_cap_missing, ("workflow_fix_cap_missing", "tech_review")),
    "workflow_cycle": (m_cycle, ("workflow_cycle", "intake")),
}
SCHEMA_CODES = {
    "workflow_schema_unsupported",
    "workflow_node_field",
    "workflow_size",
    "workflow_kind_unknown",
    "workflow_entry_invalid",
    "workflow_edge_unknown_node",
    "workflow_fail_target_invalid",
    "workflow_risk_ungoverned",
    "workflow_execute_self_sign",
    "workflow_fix_cap_missing",
    "workflow_cycle",
}


# --- ca agile: Cổng 1 (FR2.2) ---
def m_gate1_removed(doc):
    drop_node(doc, "gate1")
    add_edge(doc, "plan_review", "execute", "pass")
    drop_key(node_of(doc, "execute"), "risk")


def m_gate1_shortcut_no_risk(doc):
    add_edge(doc, "spec_plan", "execute", "next")
    drop_key(node_of(doc, "execute"), "risk")


def m_plan_review_fail_to_execute(doc):
    add_edge(doc, "plan_review", "execute", "fail")
    add_edge(doc, "plan_review", "fix_cap", "exhausted")


def m_gate1_fail_to_execute(doc):
    add_edge(doc, "gate1", "execute", "fail")
    add_edge(doc, "gate1", "fix_cap", "exhausted")


def m_gate1_next_to_execute(doc):
    drop_edge(doc, "gate1", "execute", "pass")
    add_edge(doc, "gate1", "execute", "next")


# --- ca agile: vòng sửa và soát nghiệp vụ (FR2.3) ---
def m_biz_no_fail(doc):
    drop_edge(doc, "biz_review", "execute", "fail")


def m_biz_fail_to_fix_cap(doc):
    drop_edge(doc, "biz_review", "execute", "fail")
    add_edge(doc, "biz_review", "fix_cap", "fail")


def m_biz_exhausted_to_end(doc):
    drop_edge(doc, "biz_review", "fix_cap", "exhausted")
    add_edge(doc, "biz_review", "end", "exhausted")


def m_biz_deleted(doc):
    drop_node(doc, "biz_review")
    add_edge(doc, "tech_review", "report", "pass")


def m_tech_next_to_report(doc):
    add_edge(doc, "tech_review", "report", "next")


def m_fix_rounds_4(doc):
    doc["max_fix_rounds"] = 4


def m_fix_rounds_5(doc):
    doc["max_fix_rounds"] = 5


# --- ca agile: Cổng 2 và bước gộp (FR2.4) ---
def m_hold_to_lessons(doc):
    add_edge(doc, "hold", "lessons", "next")


def m_gate2_no_pass(doc):
    drop_edge(doc, "gate2", "lessons", "pass")
    add_edge(doc, "gate2", "lessons", "next")


def m_report_to_lessons(doc):
    drop_key(node_of(doc, "lessons"), "risk")
    add_edge(doc, "report", "lessons", "next")


def m_fix_cap_to_lessons(doc):
    drop_key(node_of(doc, "lessons"), "risk")
    add_edge(doc, "fix_cap", "lessons", "next")


def m_biz_pass_to_lessons(doc):
    drop_key(node_of(doc, "lessons"), "risk")
    add_edge(doc, "biz_review", "lessons", "pass")


AGILE_CASES = {
    "gate1_removed": (m_gate1_removed, "agile-gate1-missing", "execute"),
    "gate1_shortcut_no_risk": (m_gate1_shortcut_no_risk, "agile-gate1-missing", "execute"),
    "plan_review_fail_to_execute": (m_plan_review_fail_to_execute, "agile-gate1-missing", "execute"),
    "gate1_fail_to_execute": (m_gate1_fail_to_execute, "agile-gate1-missing", "execute"),
    "gate1_next_to_execute": (m_gate1_next_to_execute, "agile-gate1-missing", "execute"),
    "biz_no_fail": (m_biz_no_fail, "agile-review-loop-missing", "biz_review"),
    "biz_fail_to_fix_cap": (m_biz_fail_to_fix_cap, "agile-review-loop-missing", "biz_review"),
    "biz_exhausted_to_end": (m_biz_exhausted_to_end, "agile-review-loop-missing", "biz_review"),
    "biz_deleted": (m_biz_deleted, "agile-review-loop-missing", None),
    "tech_next_to_report": (m_tech_next_to_report, "agile-review-loop-missing", None),
    "fix_rounds_4": (m_fix_rounds_4, "agile-review-loop-missing", None),
    "fix_rounds_5": (m_fix_rounds_5, "agile-review-loop-missing", None),
    "hold_to_lessons": (m_hold_to_lessons, "agile-gate2-merge-unguarded", "gate2"),
    "gate2_no_pass": (m_gate2_no_pass, "agile-gate2-merge-unguarded", "gate2"),
    "report_to_lessons": (m_report_to_lessons, "agile-gate2-merge-unguarded", "gate2"),
    "fix_cap_to_lessons": (m_fix_cap_to_lessons, "agile-gate2-merge-unguarded", "gate2"),
    "biz_pass_to_lessons": (m_biz_pass_to_lessons, "agile-gate2-merge-unguarded", "gate2"),
}


def mutated(tmp_path: Path, fn) -> dict:
    doc = build_doc(tmp_path)
    fn(doc)
    return doc


def codes_of(findings) -> list:
    return [f[0] for f in findings]


# --------------------------------------------------------------------------------------------------
# FR1 — mẫu
# --------------------------------------------------------------------------------------------------


def test_fr1_1_template_has_fourteen_nodes_with_plan_kinds():
    doc = load_template()
    kinds = {n["id"]: n["kind"] for n in doc["nodes"]}
    assert kinds == EXPECTED_KINDS
    assert len(doc["nodes"]) == 14 <= 16
    assert doc["schema_version"] == 1 and doc["entry"] == "intake" and doc["agile"] is True
    assert doc["name"] == "Sprint agile" and doc["project_id"] is None


def test_fr1_1_template_edges_follow_plan():
    doc = load_template()
    edges = [(e["from"], e["to"], e["on"]) for e in doc["edges"]]
    assert len(edges) == len(set(edges)), "cạnh trùng"
    assert set(edges) == EXPECTED_EDGES


def test_fr1_1_gate_titles_say_not_yet_automatic():
    doc = load_template()
    for gate in GATE_NODES:
        assert "(chưa chạy tự động)" in node_of(doc, gate)["title"], gate


def test_fr1_2_template_uses_placeholders_and_no_private_paths():
    text = read_template_text()
    doc = json.loads(text)
    work = [n for n in doc["nodes"] if n["kind"] in WORK_KINDS]
    assert len(work) == 9
    for node in work:
        assert node["cwd"] == "{cwd}", node["id"]
        assert node["verify_argv"] == ["{verify}"], node["id"]
        assert node["protocol"] == "acp", node["id"]
        assert node["plan_refs"] == [], node["id"]
    for blob in (text, json.dumps(doc, ensure_ascii=False)):
        for bad in (":\\", "/User" + "s/", "\\User" + "s\\"):
            assert bad not in blob, bad


def test_fr1_3_template_fix_round_cap_is_three():
    assert load_template()["max_fix_rounds"] == 3


def test_fr1_4_template_vendor_tier_access():
    doc = load_template()
    execute = node_of(doc, "execute")
    assert (execute["vendor"], execute["tier"], execute["access"], execute["risk"]) == ("codex", 2, "edit", True)
    for review in ("plan_review", "biz_review"):
        node = node_of(doc, review)
        assert node["tier"] == 4 and node["access"] == "read", review
    others = [n for n in doc["nodes"] if n["kind"] in WORK_KINDS and n["id"] not in ("execute", "plan_review", "biz_review")]
    assert len(others) == 6
    for node in others:
        assert node["tier"] == 3, node["id"]


def test_fr1_4_template_plan_table_vendor_access_and_risk():
    doc = load_template()
    plan = {
        "intake": ("claude", 3, "edit"),
        "research": ("claude", 3, "edit"),
        "spec_plan": ("claude", 3, "edit"),
        "plan_review": ("claude", 4, "read"),
        "execute": ("codex", 2, "edit"),
        "tech_review": ("claude", 3, "read"),
        "biz_review": ("claude", 4, "read"),
        "report": ("claude", 3, "edit"),
        "lessons": ("claude", 3, "edit"),
    }
    for node_id, (vendor, tier, access) in plan.items():
        node = node_of(doc, node_id)
        assert (node["vendor"], node["tier"], node["access"]) == (vendor, tier, access), node_id
    risky = sorted(n["id"] for n in doc["nodes"] if n.get("risk") is True)
    assert risky == ["execute", "lessons"]


# --------------------------------------------------------------------------------------------------
# FR2 — lược đồ và ba ca kiểm
# --------------------------------------------------------------------------------------------------


def test_fr2_1_built_template_passes_schema(tmp_path):
    doc = build_doc(tmp_path)
    assert tool().validate_schema(doc) == (None, None)


def test_fr2_1_cases_cover_every_orbit_schema_code():
    assert {expected[0] for _fn, expected in SCHEMA_CASES.values()} == SCHEMA_CODES


@pytest.mark.parametrize("case", sorted(SCHEMA_CASES))
def test_fr2_1_schema_error_code_and_node(tmp_path, case):
    fn, expected = SCHEMA_CASES[case]
    doc = mutated(tmp_path, fn)
    assert tool().validate_schema(doc) == expected


def test_fr2_1_schema_reports_first_error_only(tmp_path):
    def two_faults(doc):
        doc["schema_version"] = 3
        doc["entry"] = "nope"

    doc = mutated(tmp_path, two_faults)
    assert tool().validate_schema(doc) == ("workflow_schema_unsupported", None)


def test_fr2_2_gate1_removed_is_flagged(tmp_path):
    doc = mutated(tmp_path, m_gate1_removed)
    assert tool().validate_schema(doc) == (None, None)
    assert "agile-gate1-missing" in codes_of(tool().agile_findings(doc))


def test_fr2_2_shortcut_with_gate1_present_is_refused_by_schema(tmp_path):
    doc = mutated(tmp_path, m_risk_ungoverned)
    assert node_of(doc, "gate1")
    assert tool().validate_schema(doc) == ("workflow_risk_ungoverned", "execute")


def test_fr2_2_shortcut_without_risk_is_flagged_by_agile(tmp_path):
    doc = mutated(tmp_path, m_gate1_shortcut_no_risk)
    assert tool().validate_schema(doc) == (None, None)
    assert "agile-gate1-missing" in codes_of(tool().agile_findings(doc))


@pytest.mark.parametrize("case", ["plan_review_fail_to_execute", "gate1_fail_to_execute", "gate1_next_to_execute"])
def test_fr2_2_review_or_gate_edge_into_execute_is_flagged(tmp_path, case):
    fn, code, _node = AGILE_CASES[case]
    doc = mutated(tmp_path, fn)
    assert tool().validate_schema(doc) == (None, None)
    assert code in codes_of(tool().agile_findings(doc))


def test_fr2_3_biz_review_without_fail_edge_is_flagged_on_that_node(tmp_path):
    doc = mutated(tmp_path, m_biz_no_fail)
    assert tool().validate_schema(doc) == (None, None)
    assert ("agile-review-loop-missing", "biz_review") in tool().agile_findings(doc)


def test_fr2_3_biz_review_fail_to_fix_cap_is_flagged_on_that_node(tmp_path):
    doc = mutated(tmp_path, m_biz_fail_to_fix_cap)
    assert tool().validate_schema(doc) == (None, None)
    assert ("agile-review-loop-missing", "biz_review") in tool().agile_findings(doc)


def test_fr2_3_biz_review_exhausted_not_to_governor_is_flagged(tmp_path):
    doc = mutated(tmp_path, m_biz_exhausted_to_end)
    assert tool().validate_schema(doc) == (None, None)
    assert ("agile-review-loop-missing", "biz_review") in tool().agile_findings(doc)


def test_fr2_3_business_review_deleted_is_flagged(tmp_path):
    doc = mutated(tmp_path, m_biz_deleted)
    assert tool().validate_schema(doc) == (None, None)
    assert "agile-review-loop-missing" in codes_of(tool().agile_findings(doc))


def test_fr2_3_edge_skipping_business_review_is_flagged(tmp_path):
    doc = mutated(tmp_path, m_tech_next_to_report)
    assert tool().validate_schema(doc) == (None, None)
    assert "agile-review-loop-missing" in codes_of(tool().agile_findings(doc))


@pytest.mark.parametrize("rounds", [4, 5])
def test_fr2_3_fix_rounds_above_three_is_flagged(tmp_path, rounds):
    def set_rounds(doc):
        doc["max_fix_rounds"] = rounds

    doc = mutated(tmp_path, set_rounds)
    assert tool().validate_schema(doc) == (None, None)
    assert "agile-review-loop-missing" in codes_of(tool().agile_findings(doc))


@pytest.mark.parametrize("rounds", [1, 2, 3])
def test_fr2_3_fix_rounds_one_to_three_is_not_flagged(tmp_path, rounds):
    def set_rounds(doc):
        doc["max_fix_rounds"] = rounds

    doc = mutated(tmp_path, set_rounds)
    assert tool().validate_schema(doc) == (None, None)
    assert tool().agile_findings(doc) == []


def test_fr2_4_hold_leading_to_lessons_is_flagged(tmp_path):
    doc = mutated(tmp_path, m_hold_to_lessons)
    assert tool().validate_schema(doc) == (None, None)
    assert "agile-gate2-merge-unguarded" in codes_of(tool().agile_findings(doc))


def test_fr2_4_gate2_without_pass_edge_is_flagged(tmp_path):
    doc = mutated(tmp_path, m_gate2_no_pass)
    assert tool().validate_schema(doc) == (None, None)
    assert "agile-gate2-merge-unguarded" in codes_of(tool().agile_findings(doc))


@pytest.mark.parametrize("case", ["report_to_lessons", "fix_cap_to_lessons", "biz_pass_to_lessons"])
def test_fr2_4_other_node_leading_to_lessons_is_flagged(tmp_path, case):
    fn, code, _node = AGILE_CASES[case]
    doc = mutated(tmp_path, fn)
    assert tool().validate_schema(doc) == (None, None)
    assert code in codes_of(tool().agile_findings(doc))


def test_fr2_4_missing_final_gate_is_flagged(tmp_path):
    """Không còn cổng nào giữa Thực thi và bước đóng: nối report thẳng tới lessons, bỏ gate2 và hold."""

    def no_gate2(doc):
        drop_node(doc, "gate2")
        drop_node(doc, "hold")
        drop_key(node_of(doc, "lessons"), "risk")
        add_edge(doc, "report", "lessons", "next")

    doc = mutated(tmp_path, no_gate2)
    assert tool().validate_schema(doc) == (None, None)
    assert "agile-gate2-merge-unguarded" in codes_of(tool().agile_findings(doc))


def test_fr2_5_built_template_has_no_agile_findings(tmp_path):
    assert tool().agile_findings(build_doc(tmp_path)) == []


def test_fr2_5_check_clean_template_exits_zero_with_empty_stdout(tmp_path):
    path = write_doc(tmp_path / "built.json", build_doc(tmp_path))
    proc = run_tool(["check", path])
    assert proc.returncode == 0, err_text(proc)
    assert proc.stdout == b""


@pytest.mark.parametrize("case", ["workflow_cycle", "workflow_node_field_node", "workflow_schema_unsupported"])
def test_fr2_1_check_cli_reports_schema_line_exit_one(tmp_path, case):
    fn, (code, node) = SCHEMA_CASES[case]
    path = write_doc(tmp_path / "bad.json", mutated(tmp_path, fn))
    proc = run_tool(["check", path])
    assert proc.returncode == 1, err_text(proc)
    lines = [ln for ln in out_text(proc).splitlines() if ln.strip()]
    assert len(lines) == 1, lines
    assert re.match(rf"^{re.escape(code)}: {re.escape(node or '-')}(\s|$)", lines[0]), lines[0]


def test_fr2_3_check_cli_reports_agile_line_with_node_exit_one(tmp_path):
    path = write_doc(tmp_path / "bad.json", mutated(tmp_path, m_biz_no_fail))
    proc = run_tool(["check", path])
    assert proc.returncode == 1, err_text(proc)
    lines = [ln for ln in out_text(proc).splitlines() if ln.strip()]
    assert any(re.match(r"^agile-review-loop-missing: biz_review(\s|$)", ln) for ln in lines), lines


@pytest.mark.parametrize("case", ["gate1_removed", "gate2_no_pass", "biz_deleted"])
def test_fr2_2_check_cli_agile_findings_exit_one_and_no_agile_skips(tmp_path, case):
    fn, code, _node = AGILE_CASES[case]
    path = write_doc(tmp_path / "bad.json", mutated(tmp_path, fn))
    proc = run_tool(["check", path])
    assert proc.returncode == 1, err_text(proc)
    assert any(ln.startswith(f"{code}: ") for ln in out_text(proc).splitlines()), out_text(proc)
    skipped = run_tool(["check", path, "--no-agile"])
    assert skipped.returncode == 0, err_text(skipped)
    assert skipped.stdout == b""


def test_fr2_5_check_cli_input_errors_exit_two(tmp_path):
    missing = run_tool(["check", tmp_path / "khong-co.json"])
    assert missing.returncode == 2 and missing.stdout == b""
    broken = tmp_path / "broken.json"
    broken.write_bytes(b"{khong phai json")
    bad = run_tool(["check", broken])
    assert bad.returncode == 2 and bad.stdout == b""


# --------------------------------------------------------------------------------------------------
# FR3 — dựng khuôn
# --------------------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    "script, argv",
    [
        ("verify.py", ["python", "verify.py"]),
        ("verify.mjs", ["node", "verify.mjs"]),
        ("verify.ps1", ["powershell", "-NoProfile", "-File", "verify.ps1"]),
    ],
)
def test_fr3_1_render_replaces_placeholders_by_extension(tmp_path, script, argv):
    (tmp_path / script).write_text("x\n", encoding="utf-8")
    proc = run_tool(["render", "--cwd", tmp_path, "--verify", script])
    assert proc.returncode == 0, err_text(proc)
    text = out_text(proc)
    assert "{cwd}" not in text and "{verify}" not in text
    doc = json.loads(text)
    work = [n for n in doc["nodes"] if n["kind"] in WORK_KINDS]
    assert len(work) == 9
    for node in work:
        cwd = node["cwd"]
        assert os.path.isabs(cwd) and cwd == os.path.normpath(cwd), cwd
        assert os.path.normcase(os.path.realpath(cwd)) == os.path.normcase(os.path.realpath(str(tmp_path)))
        assert node["verify_argv"] == argv, node["id"]
    assert tool().validate_schema(doc) == (None, None)
    assert tool().agile_findings(doc) == []


def test_fr3_1_render_keeps_default_template_fields(tmp_path):
    (tmp_path / "verify.py").write_text("x\n", encoding="utf-8")
    proc = run_tool(["render", "--cwd", tmp_path, "--verify", "verify.py"])
    assert proc.returncode == 0, err_text(proc)
    doc = json.loads(out_text(proc))
    template = load_template()
    assert doc["name"] == template["name"] and doc["project_id"] is None
    assert [n["id"] for n in doc["nodes"]] == [n["id"] for n in template["nodes"]]
    assert len(doc["edges"]) == len(template["edges"])


def test_fr3_1_render_stdout_is_utf8_without_ascii_escapes(tmp_path):
    (tmp_path / "verify.py").write_text("x\n", encoding="utf-8")
    proc = run_tool(["render", "--cwd", tmp_path, "--verify", "verify.py"])
    assert proc.returncode == 0, err_text(proc)
    assert not proc.stdout.startswith(b"\xef\xbb\xbf")
    assert "(chưa chạy tự động)".encode("utf-8") in proc.stdout
    assert b"\\u01b0" not in proc.stdout


def test_fr3_1_render_out_writes_utf8_without_bom_and_empty_stdout(tmp_path):
    (tmp_path / "verify.py").write_text("x\n", encoding="utf-8")
    target = tmp_path / "wf.json"
    proc = run_tool(["render", "--cwd", tmp_path, "--verify", "verify.py", "--out", target])
    assert proc.returncode == 0, err_text(proc)
    assert proc.stdout.strip() == b""
    raw = target.read_bytes()
    assert not raw.startswith(b"\xef\xbb\xbf")
    doc = json.loads(raw.decode("utf-8"))
    assert "(chưa chạy tự động)".encode("utf-8") in raw
    assert tool().validate_schema(doc) == (None, None)


def test_fr3_1_render_uses_custom_template(tmp_path):
    (tmp_path / "verify.py").write_text("x\n", encoding="utf-8")
    custom = load_template()
    custom["name"] = "Mẫu riêng"
    template_path = write_doc(tmp_path / "custom.workflow.json", custom)
    proc = run_tool(["render", "--cwd", tmp_path, "--verify", "verify.py", "--template", template_path])
    assert proc.returncode == 0, err_text(proc)
    assert json.loads(out_text(proc))["name"] == "Mẫu riêng"
    absent = run_tool(["render", "--cwd", tmp_path, "--verify", "verify.py", "--template", tmp_path / "khong-co.json"])
    assert absent.returncode == 2 and absent.stdout == b""


def _bad_render_args(tmp_path: Path, case: str) -> list:
    (tmp_path / "verify.py").write_text("x\n", encoding="utf-8")
    (tmp_path / "verify.txt").write_text("x\n", encoding="utf-8")
    (tmp_path / "x.py").write_text("x\n", encoding="utf-8")
    sub = tmp_path / "sub"
    sub.mkdir()
    table = {
        "cwd_relative": ["--cwd", "tuong-doi", "--verify", "verify.py"],
        "cwd_missing": ["--cwd", str(tmp_path / "khong-co"), "--verify", "verify.py"],
        "verify_absolute": ["--cwd", str(tmp_path), "--verify", str(tmp_path / "verify.py")],
        "verify_escapes_cwd": ["--cwd", str(sub), "--verify", "../x.py"],
        "verify_missing_file": ["--cwd", str(tmp_path), "--verify", "khong-co.py"],
        "verify_extension_txt": ["--cwd", str(tmp_path), "--verify", "verify.txt"],
        "name_control_char": ["--cwd", str(tmp_path), "--verify", "verify.py", "--name", "xau\x07ten"],
        "name_escape_char": ["--cwd", str(tmp_path), "--verify", "verify.py", "--name", "xau\x1bten"],
    }
    return ["render", *table[case]]


@pytest.mark.parametrize(
    "case",
    [
        "cwd_relative",
        "cwd_missing",
        "verify_absolute",
        "verify_escapes_cwd",
        "verify_missing_file",
        "verify_extension_txt",
        "name_control_char",
        "name_escape_char",
    ],
)
def test_fr3_2_bad_render_input_exits_two_without_json(tmp_path, case):
    proc = run_tool(_bad_render_args(tmp_path, case))
    assert proc.returncode == 2, (proc.returncode, err_text(proc))
    assert proc.stdout == b""
    assert err_text(proc).strip() != ""


def test_fr3_2_render_without_required_arguments_exits_two(tmp_path):
    proc = run_tool(["render", "--cwd", tmp_path])
    assert proc.returncode == 2 and proc.stdout == b""


def test_fr3_3_name_and_project_id_enter_json(tmp_path):
    (tmp_path / "verify.py").write_text("x\n", encoding="utf-8")
    proc = run_tool(
        ["render", "--cwd", tmp_path, "--verify", "verify.py", "--name", "Sprint X", "--project-id", "p-0123456789abcdef"]
    )
    assert proc.returncode == 0, err_text(proc)
    doc = json.loads(out_text(proc))
    assert doc["name"] == "Sprint X"
    assert doc["project_id"] == "p-0123456789abcdef"
    assert tool().validate_schema(doc) == (None, None)


@pytest.mark.parametrize("project_id", ["p-123", "P-0123456789ABCDEF", "x-0123456789abcdef", "p-0123456789abcdeg", ""])
def test_fr3_3_bad_project_id_exits_two(tmp_path, project_id):
    (tmp_path / "verify.py").write_text("x\n", encoding="utf-8")
    proc = run_tool(["render", "--cwd", tmp_path, "--verify", "verify.py", "--project-id", project_id])
    assert proc.returncode == 2, (proc.returncode, err_text(proc))
    assert proc.stdout == b""


# --------------------------------------------------------------------------------------------------
# FR4.4 — chỉ mục và README
# --------------------------------------------------------------------------------------------------


def test_fr4_4_hosts_readme_lists_orbit_row():
    assert HOSTS_README.is_file()
    text = HOSTS_README.read_text(encoding="utf-8")
    assert "Orbit" in text
    assert "orbit/README.md" in text


def test_fr4_4_scripts_readme_lists_orbit_workflow_tool():
    assert SCRIPTS_README.is_file()
    assert "orbit_workflow.py" in SCRIPTS_README.read_text(encoding="utf-8")


def test_fr4_4_orbit_readme_exists_and_names_the_three_agile_codes():
    assert ORBIT_README.is_file(), "thiếu hosts/orbit/README.md"
    text = ORBIT_README.read_text(encoding="utf-8")
    for code in ("agile-gate1-missing", "agile-review-loop-missing", "agile-gate2-merge-unguarded"):
        assert code in text, code


# --------------------------------------------------------------------------------------------------
# SC3 — đối chiếu trình kiểm thật của Orbit (validateWorkflow). Skip khi thiếu OPCOS_ROOT, tệp hoặc node.
# --------------------------------------------------------------------------------------------------

NODE_SCRIPT = (
    "import { pathToFileURL } from 'node:url';"
    "import { readFileSync } from 'node:fs';"
    "const { validateWorkflow } = await import(pathToFileURL(process.env.WF_STORE_MODULE).href);"
    "const docs = JSON.parse(readFileSync(0, 'utf8'));"
    "const out = {};"
    "for (const [name, doc] of Object.entries(docs)) {"
    "  try { validateWorkflow(doc); out[name] = { ok: true }; }"
    "  catch (e) { out[name] = { ok: false, code: e.code, reason: e.reason, node: e.node ?? null }; }"
    "}"
    "console.log(JSON.stringify(out));"
)
_ORBIT_CACHE: dict = {}


def orbit_store_path() -> Path:
    root = os.environ.get("OPCOS_ROOT")
    if not root:
        pytest.skip("không có biến OPCOS_ROOT: bỏ qua đối chiếu trình kiểm thật của Orbit")
    store = Path(root) / "system" / "bridges" / "lib" / "workflow-store.mjs"
    if not store.is_file():
        pytest.skip("không có system/bridges/lib/workflow-store.mjs dưới OPCOS_ROOT")
    if shutil.which("node") is None:
        pytest.skip("không có node trên PATH")
    return store


def orbit_results(tmp_path_factory) -> dict:
    """Chạy MỘT lượt node cho mọi tài liệu; kết quả cache theo tên ca."""
    if "results" in _ORBIT_CACHE:
        return _ORBIT_CACHE["results"]
    store = orbit_store_path()
    work = tmp_path_factory.mktemp("sc3")
    base = build_doc(work)
    docs = {"__built__": base}
    for name, (fn, _expected) in SCHEMA_CASES.items():
        doc = copy.deepcopy(base)
        fn(doc)
        docs[f"schema:{name}"] = doc
    docs["gap:schema_v2"] = copy.deepcopy(base)
    docs["gap:schema_v2"]["schema_version"] = 2
    for name, (fn, _code, _node) in AGILE_CASES.items():
        doc = copy.deepcopy(base)
        fn(doc)
        docs[f"agile:{name}"] = doc
    env = dict(os.environ)
    env["OPCOS_BRIDGE_STATE_DIR"] = str(work / "state")
    env["WF_STORE_MODULE"] = str(store)
    proc = subprocess.run(
        ["node", "--input-type=module", "-e", NODE_SCRIPT],
        input=json.dumps(docs).encode("utf-8"),
        capture_output=True,
        env=env,
        timeout=120,
    )
    assert proc.returncode == 0, proc.stderr.decode("utf-8", errors="replace")
    results = json.loads(proc.stdout.decode("utf-8"))
    _ORBIT_CACHE["results"] = results
    _ORBIT_CACHE["docs"] = docs
    return results


def test_sc3_built_template_accepted_by_orbit_and_tool(tmp_path_factory):
    results = orbit_results(tmp_path_factory)
    assert results["__built__"] == {"ok": True}
    assert tool().validate_schema(_ORBIT_CACHE["docs"]["__built__"]) == (None, None)


@pytest.mark.parametrize("case", sorted(SCHEMA_CASES))
def test_sc3_schema_case_same_reason_and_node_as_orbit(tmp_path_factory, case):
    results = orbit_results(tmp_path_factory)
    _fn, expected = SCHEMA_CASES[case]
    theirs = results[f"schema:{case}"]
    assert theirs["ok"] is False, "Orbit nhận một ca hỏng lược đồ"
    assert theirs["code"] == "workflow_invalid"
    assert (theirs["reason"], theirs["node"]) == expected
    assert tool().validate_schema(_ORBIT_CACHE["docs"][f"schema:{case}"]) == (theirs["reason"], theirs["node"])


def test_sc3_known_gap_orbit_accepts_schema_v2_tool_refuses(tmp_path_factory):
    """Giới hạn đã biết: Orbit nhận lược đồ 2 từ SPR-193 TK5a; công cụ của plugin mới chỉ nhận lược đồ 1.

    Đỏ nghĩa là một bên đã đổi: cập nhật công cụ hoặc bỏ ca này.
    """
    results = orbit_results(tmp_path_factory)
    assert results["gap:schema_v2"] == {"ok": True}
    assert tool().validate_schema(_ORBIT_CACHE["docs"]["gap:schema_v2"]) == ("workflow_schema_unsupported", None)


def test_known_gap_tool_refuses_schema_v2(tmp_path):
    """Giới hạn đã biết (vế công cụ, không cần node): lược đồ 2 bị từ chối."""
    doc = mutated(tmp_path, lambda d: d.update(schema_version=2))
    assert tool().validate_schema(doc) == ("workflow_schema_unsupported", None)


@pytest.mark.parametrize("case", sorted(AGILE_CASES))
def test_sc3_agile_case_orbit_accepts_and_tool_flags(tmp_path_factory, case):
    """Ca hỏng agile qua lược đồ: kỳ vọng «Orbit nhận» (Orbit chưa có luật agile), công cụ phải báo mã agile."""
    results = orbit_results(tmp_path_factory)
    _fn, code, node = AGILE_CASES[case]
    assert results[f"agile:{case}"] == {"ok": True}, "kỳ vọng Orbit nhận ca hỏng agile này"
    doc = _ORBIT_CACHE["docs"][f"agile:{case}"]
    assert tool().validate_schema(doc) == (None, None)
    findings = tool().agile_findings(doc)
    assert code in codes_of(findings)
    if node is not None:
        assert (code, node) in findings
