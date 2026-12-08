"""SPR-63 TK2 — kiểm bảy luật SDD qua hồ sơ Markdown và các mẫu sprint."""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

import check
import init
from conftest import REPO, write_lf
from test_check import rules_of

EFFECTIVE = getattr(check, "SDD_CHECKS_EFFECTIVE", "2026-12-08")
OLD_DATE = "2026-01-15"
CHECKLIST_MISSING = "spec-checklist-missing"
US_WITHOUT_FR = "spec-us-without-fr"
FR_WITHOUT_TK = "plan-fr-without-tk"
SC_WITHOUT_MEASURE = "spec-sc-without-measure"
LOCK_MISSING = "test-lock-missing"
LOCK_MISMATCH = "test-lock-mismatch"
FR_NOT_CONVERGED = "report-fr-not-converged"
SDD_RULES = {
    CHECKLIST_MISSING, US_WITHOUT_FR, FR_WITHOUT_TK, SC_WITHOUT_MEASURE,
    LOCK_MISSING, LOCK_MISMATCH, FR_NOT_CONVERGED,
}

CHECKLIST_HEADING = "Checklist soát SPEC"
LOCK_HEADING = "Biên nhận khoá test"
LOCK_COLUMNS = (
    "Việc", "Tệp test", "Commit RED", "Lệnh RED", "Lỗi RED", "sha256 lúc RED",
    "Người soát", "sha256 lúc GREEN", "Mở khoá",
)
HEX_A = "ab" * 32
HEX_B = "cd" * 32
FR1 = "### FR1 — Tra đơn\n- **FR1.1 (tìm đơn):** KHI nhập mã THÌ thấy đơn.\n"


def _write_doc(
    root: Path, kind: str, body: str, *, created: str | None = EFFECTIVE,
    status: str = "draft", locale: str = "vi", fields: tuple[str, ...] = (),
) -> None:
    lines = [
        "---", f"id: SPR-01-{kind}", f"doc: {kind}", f"locale: {locale}",
        "title: Order lookup", "sprint: SPR-01", "request: RQ-001", "feature: null",
        f"status: {status}", "size: medium", "risk: normal", "risk_tags: []",
    ]
    if created is not None:
        lines.append(f"created: {created}")
    lines.extend((f"updated: {EFFECTIVE}", *fields, "---", "", f"# {kind.upper()}", "", body, ""))
    write_lf(root / f"{kind.upper()}.md", "\n".join(lines))


def _rules(root: Path) -> set[str]:
    report = check.check_paths([root], env={})
    assert not report.errors, report.errors
    rules = rules_of(report)
    assert "frontmatter-syntax" not in rules, [f.render() for f in report.findings]
    return rules


def _row(cells: tuple[str, ...]) -> str:
    return "| " + " | ".join(cells) + " |"


def _table(columns: tuple[str, ...], *rows: tuple[str, ...]) -> str:
    return "\n".join(_row(cells) for cells in (columns, ("---",) * len(columns), *rows)) + "\n"


def _checklist(items: str, heading: str = CHECKLIST_HEADING) -> str:
    return f"## {heading}\n\n{items}\n"


def _receipts(
    *rows: tuple[str, ...], heading: str = LOCK_HEADING, columns: tuple[str, ...] = LOCK_COLUMNS,
) -> str:
    return f"## {heading}\n\n" + _table(columns, *rows)


def _receipt(red: str, green: str, unlock: str = "") -> tuple[str, ...]:
    return ("TK1 (tra đơn)", "tests/test_orders.py", "cc33b77", "pytest", "AssertionError",
            red, "agent-a", green, unlock)


@pytest.mark.parametrize(
    "body,should_report",
    [pytest.param("## Ngoài phạm vi\n", True, id="missing"),
     pytest.param(_checklist("- [ ] Soát yêu cầu"), False, id="present")],
)
def test_fr1_3_requires_a_checklist_heading(tmp_path, body, should_report):
    _write_doc(tmp_path, "spec", body, fields=("gate_1: pending",))
    assert (CHECKLIST_MISSING in _rules(tmp_path)) == should_report, CHECKLIST_MISSING


@pytest.mark.parametrize(
    "status,gate,item,should_report",
    [pytest.param("draft", "pending", "- [ ] Soát yêu cầu", False, id="draft"),
     pytest.param("approved", "approved", "- [ ] Soát yêu cầu", True, id="approved"),
     pytest.param("approved", "pending", "- [ ] Soát yêu cầu", True, id="status-alone"),
     pytest.param("draft", "approved", "- [ ] Soát yêu cầu", True, id="gate-alone"),
     pytest.param("approved", "approved", "- [x] Soát yêu cầu", False, id="checked"),
     pytest.param("approved", "approved", "- [ ] Soát yêu cầu — Không áp dụng: dùng lại SPEC", False,
                  id="not-applicable-with-reason"),
     pytest.param("approved", "approved", "- [ ] Soát yêu cầu — Không áp dụng:", True,
                  id="not-applicable-without-reason")],
)
def test_fr1_4_checks_unmarked_items_after_draft(tmp_path, status, gate, item, should_report):
    _write_doc(tmp_path, "spec", _checklist(item), status=status, fields=(f"gate_1: {gate}",))
    assert (CHECKLIST_MISSING in _rules(tmp_path)) == should_report, CHECKLIST_MISSING


@pytest.mark.parametrize(
    "priority,fr,trace_row,should_report",
    [pytest.param("Bắt buộc", FR1, None, True, id="orphan"),
     pytest.param("Bắt buộc", FR1.replace("Tra đơn\n", "Tra đơn (→ US1)\n", 1), None, False, id="fr-heading"),
     pytest.param("Bắt buộc", FR1, ("US1", "FR1", ""), False, id="trace-table-only"),
     pytest.param("Không làm đợt này", FR1, None, False, id="out-of-scope")],
)
def test_fr2_1_requires_fr_for_each_in_scope_story(tmp_path, priority, fr, trace_row, should_report):
    body = "## 2. Câu chuyện người dùng\n\nSPEC có 1 **user story** (US):\n"
    body += _table(("Mã", "Câu chuyện", "Ưu tiên"), ("US1 (xem đơn)", "Tôi muốn xem đơn.", priority))
    body += f"\n## 3. Yêu cầu chức năng\n\n{fr}\n## 8. Truy vết\n"
    if trace_row is not None:
        body += "\n" + _table(("Câu chuyện", "Yêu cầu", "Tiêu chí"), trace_row)
    _write_doc(tmp_path, "spec", body)
    assert (US_WITHOUT_FR in _rules(tmp_path)) == should_report, US_WITHOUT_FR


@pytest.mark.parametrize(
    "extra_frs,tasks,should_report",
    [pytest.param("", "### TK1 — Chuẩn bị dữ liệu", True, id="orphan-fr"),
     pytest.param("", "### TK1 — Đo tốc độ (→ SC1)", True, id="sc-only"),
     pytest.param("", "### TK1 — Viết test (→ FR1.1)", False, id="scenario-reference"),
     pytest.param("### FR2 — Lọc\n### FR3 — Sắp xếp\n", "### TK1 — Tra đơn (→ FR1–FR3)", False, id="range"),
     pytest.param("### FR2 — Lọc — bỏ\n", "### TK1 — Tra đơn (→ FR1)", False, id="dropped-fr"),
     pytest.param("", "### TK1 — Đo tốc độ (→ SC1)\n### TK2 — Chuẩn bị (→ SC1)\n"
                  "- **TK2.1 (viết test):** Kiểm FR1.1.", False, id="subtask-reference")],
)
def test_fr2_2_requires_a_task_that_references_each_fr(tmp_path, extra_frs, tasks, should_report):
    criteria = _table(("Mã", "Tiêu chí", "Cách đo"), ("SC1 (đủ cột)", "Đủ cột", "Đếm cột"))
    _write_doc(tmp_path, "spec", f"## 3. Yêu cầu chức năng\n\n{FR1}{extra_frs}\n"
               f"## 4. Tiêu chí thành công\n\nSPEC có 1 **success criterion** (SC):\n{criteria}")
    _write_doc(tmp_path, "plan", f"## Việc\n\n{tasks}\n", fields=("links:", "  spec: SPEC.md"))
    rules = _rules(tmp_path)
    if "→ SC1" in tasks:
        assert "task-without-trace" not in rules
    assert (FR_WITHOUT_TK in rules) == should_report, FR_WITHOUT_TK


@pytest.mark.parametrize(
    "measure,should_report",
    [pytest.param("", True, id="empty"), pytest.param("—", True, id="em-dash"),
     pytest.param("-", True, id="hyphen"), pytest.param("Đếm cột", False, id="text"),
     pytest.param("`pytest -q`", False, id="code-span-only"), pytest.param(None, False, id="no-column")],
)
def test_fr2_3_requires_a_value_only_when_the_measure_column_exists(tmp_path, measure, should_report):
    columns = ("Mã", "Tiêu chí", "Cách đo", "Ngưỡng")
    if measure is None:
        columns = ("Mã", "Tiêu chí", "Ngưỡng")
        row = ("SC1 (đủ cột)", "Đủ cột", "Ba cột")
    else:
        row = ("SC1 (đủ cột)", "Đủ cột", measure, "Ba cột")
    body = "## 4. Tiêu chí thành công\n\nSPEC có 1 **success criterion** (SC):\n" + _table(columns, row)
    _write_doc(tmp_path, "spec", body)
    assert (SC_WITHOUT_MEASURE in _rules(tmp_path)) == should_report, SC_WITHOUT_MEASURE


@pytest.mark.parametrize(
    "status,body,should_report",
    [pytest.param("in_progress", "## 3. Vướng mắc\n", True, id="missing-heading"),
     pytest.param("in_progress", _receipts(), False, id="empty-in-progress"),
     pytest.param("awaiting_gate_2", _receipts(), True, id="empty-awaiting-gate"),
     pytest.param("done", _receipts(), True, id="empty-done"),
     pytest.param("done", _receipts() + "\nKhông áp dụng: chỉ cập nhật tài liệu.\n", False, id="waived-done"),
     pytest.param("done", _receipts(_receipt(HEX_A, HEX_A)), False, id="populated-done")],
)
def test_fr3_4_requires_a_receipt_section_and_data_at_gate(tmp_path, status, body, should_report):
    _write_doc(tmp_path, "progress", body, status=status)
    assert (LOCK_MISSING in _rules(tmp_path)) == should_report, LOCK_MISSING


@pytest.mark.parametrize(
    "status,red,green,unlock,should_report",
    [pytest.param("done", HEX_A, HEX_A, "", False, id="same-hash"),
     pytest.param("done", HEX_A.upper(), HEX_A, "", False, id="case-insensitive"),
     pytest.param("done", f"`{HEX_A}`", f"`{HEX_A}`", "", False, id="code-spans"),
     pytest.param("done", "chưa", HEX_A, "", True, id="non-hex-red"),
     pytest.param("done", HEX_A, "—", "", True, id="non-hex-green"),
     pytest.param("done", HEX_A, HEX_B, "", True, id="different-hashes"),
     pytest.param("done", HEX_A, HEX_B, "Đã xem", True, id="unrelated-unlock-text"),
     pytest.param("done", HEX_A, HEX_B, "Phán quyết: sửa đường dẫn test", False, id="ruling"),
     pytest.param("in_progress", HEX_A, "", "", False, id="blank-green-in-progress"),
     pytest.param("awaiting_gate_2", HEX_A, "", "", True, id="blank-green-at-gate")],
)
def test_fr3_5_checks_hash_shape_match_and_green_status(tmp_path, status, red, green, unlock, should_report):
    _write_doc(tmp_path, "progress", _receipts(_receipt(red, green, unlock)), status=status)
    assert (LOCK_MISMATCH in _rules(tmp_path)) == should_report, LOCK_MISMATCH


def _write_report(
    root: Path, results: tuple[str, ...], *, created: str | None = EFFECTIVE,
    gate: str = "pass", verdict: str = "pending", locale: str = "vi",
) -> None:
    heading, code, what, result = (
        ("Verification results", "Code", "What is checked", "Result") if locale == "en"
        else ("Kết quả kiểm định", "Mã", "Kiểm cái gì", "Kết quả")
    )
    rows = tuple((f"VR{i} (tra đơn)", "FR1.1", value) for i, value in enumerate(results, start=1))
    body = f"## 1. {heading}\n\nREPORT có **verification result** (VR):\n" + _table((code, what, result), *rows)
    _write_doc(root, "report", body, locale=locale, created=created, status="submitted",
               fields=(f"gate_2: {gate}", f"verdict: {verdict}", "links:", "  spec: SPEC.md"))


@pytest.mark.parametrize(
    "results,gate,verdict,should_report",
    [pytest.param(("Đạt có điều kiện",), "pass", "pending", True, id="conditional-at-gate-pass"),
     pytest.param(("Không đạt",), "pending", "pass", True, id="failure-at-verdict-pass"),
     pytest.param(("Đạt — đã kiểm tra",), "pass", "pass", False, id="pass-with-note"),
     pytest.param(("Đạt có điều kiện", "Đạt"), "pass", "pass", False, id="one-passing-vr"),
     pytest.param(("Không đạt",), "pending", "pending", False, id="not-submitting-pass"),
     pytest.param((), "pass", "pass", False, id="no-vr-keeps-old-rule")],
)
def test_fr4_2_requires_a_passing_vr_for_referenced_frs(tmp_path, results, gate, verdict, should_report):
    _write_doc(tmp_path, "spec", f"## 3. Yêu cầu chức năng\n\n{FR1}")
    _write_report(tmp_path, results, gate=gate, verdict=verdict)
    rules = _rules(tmp_path)
    assert ("report-fr-without-vr" in rules) == (not results)
    assert (FR_NOT_CONVERGED in rules) == should_report, FR_NOT_CONVERGED


@pytest.mark.parametrize(
    "created,expected",
    [pytest.param(EFFECTIVE, SDD_RULES, id="effective-date"), pytest.param(OLD_DATE, set(), id="older"),
     pytest.param(None, set(), id="missing-date"), pytest.param("unknown", set(), id="invalid-date")],
)
def test_fr5_1_runs_all_seven_checks_only_from_the_effective_date(tmp_path, created, expected):
    spec = (
        "## 2. Câu chuyện người dùng\n\nSPEC có 1 **user story** (US):\n"
        + _table(("Mã", "Câu chuyện"), ("US1 (tra đơn)", "Tôi muốn xem đơn."))
        + f"\n## 3. Yêu cầu chức năng\n\n{FR1}\n"
        + "## 4. Tiêu chí thành công\n\nSPEC có 1 **success criterion** (SC):\n"
        + _table(("Mã", "Tiêu chí", "Cách đo"), ("SC1 (đủ cột)", "Xuất đủ cột", "—"))
    )
    _write_doc(tmp_path, "spec", spec, created=created)
    _write_doc(tmp_path, "plan", "## Việc\n\n### TK1 — Đo số cột (→ SC1)\n",
               created=created, fields=("links:", "  spec: SPEC.md"))
    _write_doc(tmp_path, "progress", "## 3. Vướng mắc\n", created=created, status="in_progress")
    _write_report(tmp_path, ("Đạt có điều kiện",), created=created)
    receipt_sprint = tmp_path / "receipt-sprint"
    receipt_sprint.mkdir()
    _write_doc(receipt_sprint, "progress", _receipts(_receipt(HEX_A, HEX_B)), created=created, status="done")
    assert _rules(tmp_path) & SDD_RULES == expected


def test_fr5_2_scripts_readme_lists_all_seven_rules():
    readme = (REPO / "scripts/README.md").read_text(encoding="utf-8")
    rows = set(re.findall(r"^\| `([a-z0-9-]+)` \|", readme, re.M))
    assert SDD_RULES <= rows, f"scripts/README.md thiếu: {sorted(SDD_RULES - rows)}"


def test_fr5_2_templates_readme_names_both_new_sections():
    readme = (REPO / "templates/README.md").read_text(encoding="utf-8")
    missing = [heading for heading in (CHECKLIST_HEADING, LOCK_HEADING) if heading not in readme]
    assert not missing, f"templates/README.md thiếu: {missing}"


@pytest.mark.parametrize("locale,values", [
    ("vi", (CHECKLIST_HEADING, LOCK_HEADING, "Đạt")),
    ("en", ("SPEC checklist", "Test lock receipts", "Pass")),
])
def test_fr5_3_both_locales_define_the_headings_and_pass_label(locale, values):
    labels = json.loads((REPO / f"labels/{locale}.json").read_text(encoding="utf-8"))
    keys = ("heading.spec_checklist", "heading.test_lock", "status.pass")
    assert {key: labels.get(key) for key in keys} == dict(zip(keys, values))


@pytest.mark.parametrize("result,should_report", [
    pytest.param("Pass — checked", False, id="pass"),
    pytest.param("Conditional pass", True, id="conditional-pass"),
])
def test_fr5_3_checks_english_headings_and_vr_results(tmp_path, result, should_report):
    _write_doc(tmp_path, "spec", f"## 3. Functional requirements\n\n{FR1}\n"
               + _checklist("- [x] Review requirements", "SPEC checklist"),
               locale="en", status="approved", fields=("gate_1: approved",))
    columns = ("Task", "Test file", "RED commit", "RED command", "RED error", "sha256 at RED",
               "Reviewer", "sha256 at GREEN", "Unlock")
    _write_doc(tmp_path, "progress", _receipts(_receipt(HEX_A, HEX_A), heading="Test lock receipts", columns=columns),
               status="done", locale="en")
    _write_report(tmp_path, (result,), locale="en")
    expected = {FR_NOT_CONVERGED} if should_report else set()
    assert _rules(tmp_path) & SDD_RULES == expected


def test_fr5_4_init_medium_sprint_is_clean_of_sdd_findings(tmp_path, monkeypatch):
    monkeypatch.setenv("AGENT_AGILE_STATE_DIR", str(tmp_path / "state"))
    args = [str(tmp_path), "--apply", "--date", EFFECTIVE, "--size", "medium",
            "--sprint", "order-lookup", "--title", "Order lookup"]
    assert init.main(args, env={}) == 0, f"init từ chối --date {EFFECTIVE}"
    sprint = tmp_path / "docs/plans" / f"{EFFECTIVE}-order-lookup"
    assert {path.name for path in sprint.glob("*.md")} >= {"SPEC.md", "PLAN.md", "PROGRESS.md", "REPORT.md"}
    assert _rules(sprint).isdisjoint(SDD_RULES)


def _template_section(filename: str, heading: str) -> str:
    text = (REPO / "templates/sprint" / filename).read_text(encoding="utf-8")
    section = re.search(rf"^## {re.escape(heading)}[ \t]*\n(.*?)(?=^#{{1,2}} |\Z)", text, re.M | re.S)
    assert section is not None, f"mẫu {filename} thiếu tiêu đề ## {heading}"
    return section.group(1)


def test_fr1_1_spec_template_has_eight_unchecked_items():
    body = _template_section("SPEC.md", CHECKLIST_HEADING)
    assert len(re.findall(r"^[ \t]*- \[ \] +\S", body, re.M)) == 8


def test_fr3_1_progress_template_has_nine_receipt_columns_in_order():
    body = _template_section("PROGRESS.md", LOCK_HEADING)
    rows = [line.strip() for line in body.splitlines() if line.lstrip().startswith("|")]
    assert len(rows) >= 2, "mẫu PROGRESS.md thiếu bảng biên nhận khoá test"
    assert tuple(cell.strip() for cell in rows[0].strip("|").split("|")) == LOCK_COLUMNS
    separator = rows[1].strip("|").split("|")
    assert len(separator) == len(LOCK_COLUMNS) and all(re.fullmatch(r"\s*:?-{3,}:?\s*", cell) for cell in separator)
