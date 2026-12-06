"""Kiểm cấu trúc chữ chống ngắt quãng của `running-sprint` (SPR-43, RQ-540 và SPR-44, RQ-164).

Test này chỉ bảo đảm chữ có đủ và số chỉ nằm một chỗ (khối «Tham số»); việc agent có làm theo hay không
đo bằng các ca `LV-1`…`LV-6` ở `skills/running-sprint/tests/scenarios.txt` (kết quả ở `pressure.md`).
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
    "bridge_silence_fraction",
    "long_job_min",
)
# Số tham số kèm đơn vị: «10 phút», «90 giây», «+60 s», «75%», «60 phút»… Không khớp «2026», «mục 10», giờ giấc «10:06».
UNIT_NUMBER = re.compile(r"(?<![\d:.])(?:10|20|50|60|75|90)\s*(?:phút|giây|s\b|min\b|%)", re.IGNORECASE)
TIME_AFTER_HEARTBEAT = re.compile(r"\bnhịp[ \t*`:]*<giờ(?: thật)?>", re.IGNORECASE)
HEARTBEAT_START = re.compile(
    TIME_AFTER_HEARTBEAT.pattern + r"[ \t*`]*<múi giờ>[ \t*`]*·[ \t*`]*TKn\b", re.IGNORECASE
)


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


def test_parameter_block_lists_all_names():
    block, _ = split_param_block(read(LIVENESS))
    for name in PARAMS:
        assert name in block, f"khối Tham số thiếu {name}"


def test_each_functional_rule_has_a_heading():
    text = read(LIVENESS)
    for n in range(1, 8):
        assert re.search(rf"^## {n}\.[ \t]+\S", text, re.MULTILINE), f"thiếu tiêu đề cấp 2 «{n}.»"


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


def plain(text: str) -> str:
    """Bỏ dấu định dạng Markdown và gộp khoảng trắng khi kiểm câu văn."""
    return " ".join(re.sub(r"[*`]", "", text).lower().split())


def liveness_parts() -> tuple[str, str]:
    text = read(LIVENESS)
    brief = re.search(
        r"^## Chép vào brief\s*\n.*?^```[^\n]*\n(.*?)^```$", text, re.MULTILINE | re.DOTALL
    )
    assert brief, "khối «Chép vào brief» thiếu nội dung để chép"
    return text[:brief.start()], brief.group(1)


def skill_section(number: int) -> str:
    section = re.search(rf"^## {number}\.[^\n]*\n(.*?)(?=^## |\Z)", read(SKILL), re.MULTILINE | re.DOTALL)
    assert section, f"SKILL.md thiếu mục «{number}.»"
    return plain(section.group(1))


def test_heartbeat_label_then_time_and_pid_wait():
    rules, _ = liveness_parts()
    assert any(
        HEARTBEAT_START.search(line)
        and re.search(r"\bPID(?:\s*:\s*chờ|\s*<số(?:\s*\|\s*chờ)?>)", line)
        for line in rules.splitlines()
    ), "khuôn dòng nhịp phải có giờ, múi giờ ngay sau nhãn «nhịp», rồi TKn và «PID: chờ» hoặc «PID <số>»"


def test_short_line_template_has_time():
    rules, _ = liveness_parts()
    assert any(
        TIME_AFTER_HEARTBEAT.search(line) and "còn chạy:" in line.lower() for line in rules.splitlines()
    ), "khuôn dòng ngắn thiếu ô giờ sau «nhịp» hoặc thiếu «còn chạy:»"
    wording = plain(rules)
    assert re.search(
        r"không (?:có |ghi )?giờ (?:hay|hoặc) (?:có |ghi )?giờ ước lượng[^.!?]*không (?:được )?tính là (?:một )?nhịp",
        wording,
    ), "thiếu luật dòng không giờ hay giờ ước lượng không tính là nhịp"
    assert re.search(r"\b(?:date|get-date)\b", wording), "thiếu lệnh đọc giờ từ đồng hồ hệ thống"


def test_pid_line_after_start():
    rules, _ = liveness_parts()
    paragraphs = re.split(r"\n\s*\n|\n(?=- )", rules)
    assert any(
        "ghi" in wording
        and "dòng ngắn" in wording
        and "pid <số>" in wording
        and re.search(r"(?:lệnh|chạy) nền", wording)
        and re.search(r"ngay sau (?:khi )?(?:khởi động|chạy)\b", wording)
        for wording in map(plain, paragraphs)
    ), "thiếu luật ghi dòng ngắn «PID <số>» ngay sau khi khởi động lệnh nền"


def test_brief_block_has_same_templates():
    rules, brief = liveness_parts()
    templates = [line.strip() for line in rules.splitlines() if TIME_AFTER_HEARTBEAT.search(line)]
    brief_lines = {line.strip() for line in brief.splitlines()}
    assert any(
        HEARTBEAT_START.search(line) and line in brief_lines for line in templates
    ), "khối brief thiếu nguyên khuôn dòng nhịp"
    assert any(
        "còn chạy:" in line.lower() and line in brief_lines for line in templates
    ), "khối brief thiếu nguyên khuôn dòng ngắn"


def test_brief_block_has_overdue_near_cap_and_split_rules():
    _, brief = liveness_parts()
    wording = plain(brief)
    assert "quá hạn" in wording, "khối brief thiếu cách xử lý lệnh quá hạn"
    assert "đọc đuôi log" in wording, "khối brief thiếu bước đọc đuôi log khi quá hạn"
    assert re.search(r"chờ thêm (?:tối đa )?(?:một|1) lần", wording), "khối brief thiếu giới hạn chờ thêm một lần"
    assert "sát trần" in wording, "khối brief thiếu luật «Sát trần»"
    assert re.search(r"chia lượt[^.!?]*không thay[^.!?]*chạy nền", wording), "khối brief thiếu luật chia lượt không thay chạy nền"


def test_brief_block_has_commit_fallback_and_silence():
    _, brief = liveness_parts()
    wording = plain(brief)
    assert "đồng hồ hệ thống" in wording, "khối brief thiếu yêu cầu đọc giờ từ đồng hồ hệ thống"
    assert "commit thay" in wording, "khối brief thiếu cách bàn giao để điều phối commit thay"
    assert re.search(r"ngưỡng [^.!?]*im lặng[^.!?]*đã phân giải", wording), "khối brief thiếu ngưỡng im lặng đã phân giải"


def test_cross_turn_ownership_requires_command_and_start_time():
    rules, _ = liveness_parts()
    paragraphs = re.split(r"\n\s*\n|\n(?=- )", rules)
    matching_both = re.compile(
        r"\bchỉ khi\b[^.!?]*?(?:"
        r"dòng lệnh (?:và|lẫn) giờ khởi động (?:đều )?(?:còn )?khớp"
        r"|(?<!không )\bkhớp (?:cả )?dòng lệnh (?:và|lẫn) giờ khởi động)"
    )
    assert not matching_both.search("chỉ khi dòng lệnh khớp, hoặc PID và giờ khởi động khớp")
    assert not matching_both.search("chỉ khi dòng lệnh không khớp và giờ khởi động không khớp")
    assert any(
        all(phrase in wording for phrase in ("pid", "nhật ký", "cùng sprint"))
        and re.search(r"(?:lượt|phiên)(?:/phiên)? sau\b", wording)
        and matching_both.search(wording)
        for wording in map(plain, paragraphs)
    ), "thiếu luật PID đã ghi cùng sprint chỉ thuộc mình ở lượt sau khi dòng lệnh và giờ khởi động đều khớp"


def test_brief_block_keeps_process_safety_rules():
    _, brief = liveness_parts()
    wording = plain(brief)
    assert "không dừng theo tên." in wording, "khối brief thiếu câu cấm dừng theo tên"
    assert (
        "qua lượt sau cùng sprint, chỉ coi là pid của mình khi dòng lệnh khớp với dòng ghi pid "
        "và giờ khởi động của tiến trình nằm trong khoảng"
    ) in wording, "khối brief thiếu luật nhận PID qua lượt theo dòng lệnh và giờ khởi động"
    assert "ghi nhật ký từng tiến trình đã giữ nguyên" in wording, "khối brief thiếu yêu cầu ghi nhật ký từng tiến trình lạ"


def test_resuming_session_closes_stop_br():
    rules, _ = liveness_parts()
    wording = plain(rules)
    assert re.search(
        r"phiên (?:kế tiếp|tiếp theo|tiếp|mới|sau|nhận việc dở)\b.{0,400}\bbr dừng\b.{0,250}\bđã đóng\b",
        wording,
    ), "thiếu luật phiên tiếp chuyển BR Dừng sang «đã đóng»"
    assert re.search(
        r"đã đóng.{0,240}ghi (?:br dừng )?thay|ghi (?:br dừng )?thay.{0,240}(?:đã đóng|cũng (?:phải )?đóng)", wording
    ), "thiếu luật đóng cả BR Dừng do phiên tiếp tự ghi thay"


def test_no_fr_codes_in_liveness_and_skill():
    files_with_codes = [path.name for path in (LIVENESS, SKILL) if re.search(r"\bFR\d", read(path))]
    assert not files_with_codes, f"còn mã yêu cầu chức năng FR trong {', '.join(files_with_codes)}"


def test_skill_stop_wording_matches_floor():
    section = skill_section(3)
    assert "phải dừng" in section, "SKILL.md mục 3 thiếu cụm «phải dừng»"
    assert "dừng và mở br chỉ khi" not in section, "SKILL.md mục 3 còn câu «Dừng và mở BR chỉ khi»"
    assert "được chọn không dừng" not in section, "SKILL.md mục 3 còn cụm «được chọn không dừng»"


def test_hung_command_exception():
    rules, _ = liveness_parts()
    assert re.search(
        r"lệnh treo[^.!?]*trừ khi[^.!?]*\(a\)\s*[–—-]\s*\(d\)", plain(rules)
    ), "luật lệnh treo thiếu ngoại lệ «trừ khi» thuộc (a)–(d)"


def test_brief_md_exempts_liveness_block():
    assert re.search(
        r"40 dòng[^.!?]*(?:không tính|ngoại trừ|miễn)[^.!?]*(?:liveness|sống và kết thúc)", plain(read(BRIEF))
    ), "trần dòng của brief.md chưa miễn khối liveness"


def test_no_waiting_stop_br_at_step4():
    section = skill_section(5)
    no_waiting_stop = re.compile(
        r"(?:không còn|không vào bước 4 khi còn|(?<!không )\bđóng)"
        r"[^.!?]*br dừng[^.!?]*đã ghi\s*[–—-]\s*chờ phiên tiếp"
    )
    assert not no_waiting_stop.search("không đóng br dừng đã ghi — chờ phiên tiếp")
    assert no_waiting_stop.search(section), "SKILL.md chưa yêu cầu xử lý hết BR Dừng «đã ghi — chờ phiên tiếp» khi vào Bước 4"


def test_skill_keeps_tier_quota_br():
    section = skill_section(3)
    assert "cạn hạn mức tier cũng mở br" in section, "SKILL.md mục 3 phải giữ luật mở BR khi cạn hạn mức tier"
    assert "không tự hạ tier" in section, "SKILL.md mục 3 phải giữ luật không tự hạ tier"


def test_liveness_has_no_chosen_stop_wording():
    assert "được chọn dừng" not in plain(read(LIVENESS)), "liveness.md còn cụm «được chọn dừng»"
