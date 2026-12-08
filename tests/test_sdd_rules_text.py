"""SPR-63 TK2 — neo từ khoá của quy trình SDD trong method/process.md."""

from __future__ import annotations

import re

from conftest import REPO

PROCESS = REPO / "method/process.md"
GATE_CHECK = "Điểm soát trước Cổng 1"
CHECKLIST = "Checklist soát SPEC"
RECEIPTS = "Biên nhận khoá test"
TRACE_RULES = ("spec-us-without-fr", "plan-fr-without-tk", "spec-sc-without-measure")
REPAIR_ROUNDS = "Ba vòng sửa có kiểm chứng"
FLOOR_START = "<!-- san-cung:start -->"
FLOOR_END = "<!-- san-cung:end -->"


def _read_process() -> str:
    return PROCESS.read_text(encoding="utf-8")


def _section(number: str) -> tuple[str, str]:
    match = re.search(rf"^## {re.escape(number)}\.[ \t]+([^\n]*)\n(.*?)(?=^## |\Z)", _read_process(), re.M | re.S)
    assert match is not None, f"method/process.md thiếu tiêu đề ## {number}."
    body = match.group(2).replace("**", "").replace("`", "")
    return match.group(1), " ".join(body.split())


def test_fr1_2_gate_one_section_mentions_spec_checklist():
    heading, body = _section("3b")
    assert GATE_CHECK in heading
    assert CHECKLIST in body


def test_fr2_4_gate_one_section_names_the_three_trace_rules():
    _, body = _section("3b")
    assert all(rule in body for rule in TRACE_RULES), [rule for rule in TRACE_RULES if rule not in body]


def test_fr3_2_fr3_3_section_four_covers_lock_and_unlock():
    _, body = _section("4")
    # Những chỗ nhắc phán quyết sẵn có thuộc phần điều chỉnh nội bộ ở sau đoạn khoá test.
    lock_text = body.split("Cổng điều chỉnh nội bộ", 1)[0]
    missing = [word for word in (RECEIPTS, "Phán quyết", "điều kiện dừng (d)") if word not in lock_text]
    assert not missing, f"mục 4 thiếu từ khoá đoạn khoá test: {missing}"


def test_fr4_1_section_six_requires_pass_before_repair_rounds():
    _, body = _section("6")
    before_rounds, marker, _ = body.partition(REPAIR_ROUNDS)
    assert marker, f"mục 6 thiếu đoạn «{REPAIR_ROUNDS}»"
    assert "VR Đạt" in before_rounds, f"mục 6 thiếu «VR Đạt» trước «{REPAIR_ROUNDS}»"


def test_sdd_keywords_stay_outside_hard_floor_zones():
    # «Phán quyết» và «điều kiện dừng (d)» đã có trong sàn cứng từ trước SPR-63.
    new_words = (
        GATE_CHECK, CHECKLIST, RECEIPTS, "VR Đạt", *TRACE_RULES,
        "spec-checklist-missing", "test-lock-missing", "test-lock-mismatch", "report-fr-not-converged",
    )
    inside = False
    zones = 0
    hits = []
    for lineno, line in enumerate(_read_process().splitlines(), start=1):
        if line.strip() == FLOOR_START:
            assert not inside, f"mốc mở sàn cứng lồng nhau ở dòng {lineno}"
            inside = True
        elif line.strip() == FLOOR_END:
            assert inside, f"mốc đóng sàn cứng không có mốc mở ở dòng {lineno}"
            inside = False
            zones += 1
        elif inside and any(word.casefold() in line.casefold() for word in new_words):
            hits.append(lineno)
    assert zones and not inside, "thiếu cặp mốc sàn cứng hoàn chỉnh"
    assert not hits, f"từ khoá SDD mới nằm trong vùng sàn cứng tại dòng {hits}"
