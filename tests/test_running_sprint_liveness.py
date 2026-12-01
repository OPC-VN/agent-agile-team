"""Cơ chế chống ngắt quãng của skill `running-sprint` (SPR-43, RQ-540): kiểm cấu trúc chữ.

Test này chỉ bảo đảm chữ có đủ và số chỉ nằm một chỗ (khối «Tham số»); việc agent có làm theo hay không
đo bằng bốn ca `LV-1`…`LV-4` ở `skills/running-sprint/tests/scenarios.txt` (kết quả ở `pressure.md`).
"""

from __future__ import annotations

import re
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SKILL_DIR = REPO / "skills" / "running-sprint"
LIVENESS = SKILL_DIR / "references" / "liveness.md"
SKILL = SKILL_DIR / "SKILL.md"
BRIEF = SKILL_DIR / "references" / "brief.md"

PARAMS = (
    "heartbeat_gap_min",
    "long_cmd_s",
    "long_cmd_margin_s",
    "bridge_turn_fraction",
    "bridge_silence_s",
    "long_job_min",
)
# Số tham số kèm đơn vị: «10 phút», «90 giây», «+60 s», «75%», «60 phút»… Không khớp «2026», «mục 10», giờ giấc «10:06».
UNIT_NUMBER = re.compile(r"(?<![\d:.])(?:10|20|60|75|90)\s*(?:phút|giây|s\b|min\b|%)", re.IGNORECASE)


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8").replace("\r\n", "\n")


def split_param_block(text: str) -> tuple[str, str]:
    """Trả về (khối Tham số, phần còn lại); khối chạy từ tiêu đề «Tham số» tới tiêu đề cấp 2 kế tiếp."""
    m = re.search(r"^## Tham số[^\n]*\n", text, re.MULTILINE)
    assert m, "liveness.md thiếu tiêu đề cấp 2 «Tham số»"
    nxt = re.search(r"^## ", text[m.end():], re.MULTILINE)
    end = m.end() + (nxt.start() if nxt else len(text) - m.end())
    return text[m.start():end], text[:m.start()] + text[end:]


def test_liveness_reference_exists():
    assert LIVENESS.is_file(), "thiếu skills/running-sprint/references/liveness.md"


def test_parameter_block_lists_all_six_names():
    block, _ = split_param_block(read(LIVENESS))
    for name in PARAMS:
        assert name in block, f"khối Tham số thiếu {name}"


def test_each_functional_rule_has_a_heading():
    text = read(LIVENESS)
    for n in range(1, 8):
        assert re.search(rf"^#{{2,3}} .*\bFR{n}\b", text, re.MULTILINE), f"thiếu tiêu đề mục cho FR{n}"


def test_brief_block_present():
    assert re.search(r"^#{2,3} .*[Cc]hép vào brief", read(LIVENESS), re.MULTILINE), "thiếu khối «chép vào brief»"


def test_parameter_numbers_only_in_parameter_block():
    _, rest = split_param_block(read(LIVENESS))
    hits = UNIT_NUMBER.findall(rest)
    assert not hits, f"số tham số lọt ra ngoài khối Tham số trong liveness.md: {hits}"


def test_skill_points_to_liveness_at_four_places_and_has_section_5a():
    text = read(SKILL)
    assert text.count("liveness.md") >= 4, "SKILL.md phải trỏ tới liveness.md ở ít nhất bốn chỗ"
    assert re.search(r"^## 5A\.", text, re.MULTILINE), "SKILL.md thiếu mục «5A.» (kết thúc phiên: Xong hoặc Dừng)"


def test_new_skill_and_brief_text_has_no_parameter_numbers():
    skill = read(SKILL)
    m = re.search(r"^## 5A\..*?(?=^## )", skill, re.MULTILINE | re.DOTALL)
    chunks = [m.group(0) if m else ""]
    chunks += [ln for ln in skill.splitlines() if "liveness.md" in ln]
    chunks += [ln for ln in read(BRIEF).splitlines() if "liveness.md" in ln]
    for chunk in chunks:
        hits = UNIT_NUMBER.findall(chunk)
        assert not hits, f"số tham số lọt vào chữ mới của SKILL.md/brief.md: {hits}"


def test_brief_points_to_liveness():
    assert "liveness.md" in read(BRIEF), "references/brief.md thiếu dòng trỏ tới liveness.md"


def test_safety_rule_about_own_processes_present():
    text = read(LIVENESS).lower()
    assert "tiến trình do chính" in text, "thiếu luật chỉ dừng tiến trình do chính mình khởi động"
    assert "không dừng theo tên" in text, "thiếu luật không dừng theo tên chương trình"
