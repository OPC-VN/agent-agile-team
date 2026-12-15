"""SPR-60 TK2: khẳng định bước Nghiên cứu (`RESEARCH.md`) trước khi sửa luật, mẫu và máy.

Các test ở đây viết trước nội dung: trên cây `bf55e60` chúng đỏ vì chưa có nội dung, trừ test rào
`test_intake_agile_reference_unchanged` phải xanh ngay. Ý (b) — `init` dựng năm tệp — đã bỏ theo DN2: `init` giữ bốn tệp.
TK8 (Tech Reviewer): thêm test luật mã vẫn áp cho `doc: research`; test rào ghim băm thay vì commit gốc.
"""

from __future__ import annotations

import hashlib
import re
import shutil

import pytest

import check
from conftest import REPO, write_lf
from test_check import rules_of

SAN_START = "<!-- san-cung:start -->"
SAN_END = "<!-- san-cung:end -->"
TEMPLATES = REPO / "templates"
RESEARCH_TEMPLATE = TEMPLATES / "sprint" / "RESEARCH.md"
ALLOWED_PREFIXES = {"US", "FR", "SC", "CQ", "TK", "RK", "DN", "BR", "VR", "RF", "LN", "CO", "RQ", "SPR"}
RESEARCH_HEADINGS = (
    "Kết luận",
    "Câu hỏi nghiên cứu",
    "Nguồn",
    "Nhận định",
    "Thảo luận",
    "Chuyển sang SPEC",
    "Đã đọc, không xác minh được",
)
# Băm tệp rào `skills/intake/references/agile.md` tại bf55e60; sửa tệp rào có lý do thì đổi băm cùng commit.
# SPR-206 TK6 2026-12-15: thêm câu ngoại lệ S8 việc (2) theo chữ chủ máy gật ở Cổng 1 — ghim lại băm.
INTAKE_AGILE_SHA256 = "a015a3d1a3d9d3fb27efc0c5e845c6e092b1ebd5ae547de4ed8a3d1532529d94"


def read(rel: str) -> str:
    return (REPO / rel).read_text(encoding="utf-8")


def outside_san_cung(text: str) -> str:
    """Bỏ mọi dòng nằm giữa cặp mốc sàn cứng (kể cả hai mốc)."""
    kept, inside = [], False
    for line in text.splitlines():
        if line.strip() == SAN_START:
            inside = True
            continue
        if line.strip() == SAN_END:
            inside = False
            continue
        if not inside:
            kept.append(line)
    return "\n".join(kept)


def frontmatter(text: str) -> str:
    lines = text.splitlines()
    assert lines and lines[0].strip() == "---", "thiếu frontmatter"
    end = next(i for i in range(1, len(lines)) if lines[i].strip() == "---")
    return "\n".join(lines[1:end])


def section(text: str, heading_line_index: int) -> str:
    lines = text.splitlines()
    body = []
    for line in lines[heading_line_index + 1:]:
        if line.startswith("## "):
            break
        body.append(line)
    return "\n".join(body)


# (a) check nhận `doc: research`


def test_check_accepts_doc_research(tmp_path):
    write_lf(
        tmp_path / "RESEARCH.md",
        "---\nid: SPR-01-research\ndoc: research\ntitle: t\nsprint: SPR-01\nrequest: RQ-001\n"
        "created: 2026-01-15\nupdated: 2026-01-15\n---\n\n# Nghiên cứu\n\nNội dung.\n",
    )
    rules = rules_of(check.check_paths([tmp_path]))
    assert "doc-unknown" not in rules, f"check chưa nhận doc: research (ADDON_DOCS = {check.ADDON_DOCS})"


def test_check_research_still_applies_id_rules(tmp_path):
    # FR3.1 nửa sau: nhận `doc: research` không miễn luật mã chung.
    write_lf(
        tmp_path / "RESEARCH.md",
        "\n".join([
            "---", "id: SPR-01-research", "doc: research", "title: t", "sprint: SPR-01", "request: RQ-001",
            "created: 2026-01-15", "updated: 2026-01-15", "---", "", "# Nghiên cứu", "",
            "| Mã | Nhận định |", "|---|---|", "| NC1 | nhận định tự đặt mã |", "", "X1 là mã trần.", "",
        ]),
    )
    rules = rules_of(check.check_paths([tmp_path]))
    assert "id-unknown-prefix" in rules and "id-bare-single-letter" in rules, f"luật mã không áp cho research: {rules}"


def test_check_research_template_has_no_doc_unknown(tmp_path):
    assert RESEARCH_TEMPLATE.is_file(), "chưa có templates/sprint/RESEARCH.md"
    shutil.copyfile(RESEARCH_TEMPLATE, tmp_path / "RESEARCH.md")
    assert "doc-unknown" not in rules_of(check.check_paths([tmp_path]))


# (c) method/process.md có mục Nghiên cứu ngoài sàn cứng


def _process_research_heading() -> tuple[str, int]:
    text = read("method/process.md")
    lines = text.splitlines()
    first_san = next(i for i, line in enumerate(lines) if line.strip() == SAN_START)
    hits = [i for i, line in enumerate(lines) if line.startswith("## ") and "Nghiên cứu" in line]
    assert hits, "process.md chưa có tiêu đề cấp 2 chứa «Nghiên cứu»"
    assert hits[0] < first_san, "tiêu đề «Nghiên cứu» phải đứng trước mốc sàn cứng đầu tiên"
    return text, hits[0]


def test_process_research_heading_before_first_san_cung():
    _process_research_heading()


def test_process_research_section_content():
    text, idx = _process_research_heading()
    body = section(text, idx)
    # SPR-60 TK4: Tech Reviewer mở khoá — thân mục dừng ở mốc sàn đầu (mục đứng ngay trước vùng 0).
    lines = body.splitlines()
    if SAN_START in (line.strip() for line in lines):
        body = "\n".join(lines[: [line.strip() for line in lines].index(SAN_START)])
    assert SAN_START not in body and SAN_END not in body, "mục Nghiên cứu không được chứa mốc sàn cứng"
    for needle in ("RESEARCH.md", "quan sát", "suy ra", "chưa biết", "một lượt", "không quá hai lượt", "CQ", "ASSUMPTION", "số nhận định",
                   "trước khi viết SPEC"):
        assert needle in body, f"mục Nghiên cứu thiếu «{needle}»"


def test_process_diagram_has_step_1b():
    text = read("method/process.md")
    lines = text.splitlines()
    start = next(i for i, line in enumerate(lines) if line.startswith("## 1."))
    sec = section(text, start)
    assert any(line.startswith("| 1b") for line in sec.splitlines()), "bảng sơ đồ mục 1 chưa có dòng `| 1b`"


# (d) method/sizing.md


def test_sizing_table_mentions_research():
    text = outside_san_cung(read("method/sizing.md"))
    lines = text.splitlines()
    start = next(i for i, line in enumerate(lines) if line.startswith("## 1."))
    table = [line for line in section(text, start).splitlines() if line.startswith("|")]
    assert table, "không thấy bảng cỡ ở mục 1"
    assert any("RESEARCH.md" in line for line in table), "bảng cỡ chưa nhắc RESEARCH.md"


# (e) mẫu


def test_research_template_frontmatter():
    assert RESEARCH_TEMPLATE.is_file(), "chưa có templates/sprint/RESEARCH.md"
    fm = frontmatter(RESEARCH_TEMPLATE.read_text(encoding="utf-8"))
    assert re.search(r"^doc:\s*research\s*$", fm, re.M), "frontmatter thiếu doc: research"
    for key in ("id", "title", "sprint", "request", "created", "updated"):
        assert re.search(rf"^{key}:", fm, re.M), f"frontmatter thiếu khoá {key}"


def test_research_template_seven_headings():
    assert RESEARCH_TEMPLATE.is_file(), "chưa có templates/sprint/RESEARCH.md"
    heads = [line for line in RESEARCH_TEMPLATE.read_text(encoding="utf-8").splitlines() if line.startswith("## ")]
    for word in RESEARCH_HEADINGS:
        assert any(word in h for h in heads), f"mẫu thiếu tiêu đề cấp 2 «{word}»"


def test_research_template_no_invented_codes():
    assert RESEARCH_TEMPLATE.is_file(), "chưa có templates/sprint/RESEARCH.md"
    codes = re.findall(r"\b[A-Z]{1,3}\d+\b", RESEARCH_TEMPLATE.read_text(encoding="utf-8"))
    bad = sorted({c for c in codes if re.match(r"[A-Z]+", c).group(0) not in ALLOWED_PREFIXES})
    assert bad == [], f"mẫu có mã tự chế: {bad}"


def test_templates_readme_mentions_research_and_legacy_name():
    text = read("templates/README.md")
    assert "RESEARCH.md" in text, "templates/README.md chưa nhắc RESEARCH.md"
    legacy = [line for line in text.splitlines()
              if not line.lstrip().startswith("|") and "RESEARCH-<chủ-đề>.md" in line and "cũ" in line]
    assert legacy, "chưa có câu (ngoài bảng) nói RESEARCH-<chủ-đề>.md là tên hồ sơ cũ"


def test_spec_template_links_research():
    fm = frontmatter(read("templates/sprint/SPEC.md"))
    lines = fm.splitlines()
    start = next(i for i, line in enumerate(lines) if line.startswith("links:"))
    links = []
    for line in lines[start + 1:]:
        if line and not line.startswith(" "):
            break
        links.append(line.strip())
    assert any(item.startswith("research:") for item in links), "SPEC.md links chưa có khoá research:"


@pytest.mark.parametrize("name", ["SPRINT.md", "TASK.md"])
def test_light_templates_point_sources_without_research_file(name):
    text = read(f"templates/sprint/{name}")
    assert "RESEARCH.md" in text, f"{name} chưa có dòng chỉ dẫn ghi nguồn cho việc nhẹ (nhắc RESEARCH.md)"


# (f) skill — chờ TK5


@pytest.mark.parametrize("rel", ["skills/intake/SKILL.md", "skills/shaping-spec/SKILL.md"])
def test_skill_mentions_research(rel):
    assert "RESEARCH.md" in read(rel), f"{rel} chưa nhắc RESEARCH.md"


def test_skill_shaping_spec_mentions_unknowns():
    assert "chưa biết" in read("skills/shaping-spec/SKILL.md"), "shaping-spec chưa nhắc «chưa biết»"


# (g) researcher và feature-expansion

EVIDENCE_TRIGGERS = ("trích", "ghi kết quả", "RESEARCH-", "dossier", "Kết quả là")


def test_researcher_mentions_research_file():
    assert "RESEARCH.md" in read("roles/executor/researcher.md"), "researcher.md chưa nhắc RESEARCH.md"


@pytest.mark.parametrize("rel", ["roles/executor/researcher.md", "method/feature-expansion.md"])
def test_no_instruction_to_store_reading_results_in_evidence(rel):
    """Điều kiện: với mỗi dòng chứa `evidence/`, ghép dòng đó với dòng liền trước (câu trong danh sách bị ngắt dòng,
    ví dụ feature-expansion.md «Kết quả là một file trích / trong `evidence/`»). Đoạn ghép không được chứa một trong
    «trích», «ghi kết quả», «RESEARCH-», «dossier» (researcher.md «ghi dossier vào `evidence/`»), «Kết quả là» — trừ
    khi đoạn ghép cũng chứa chữ «cũ» (nói về hồ sơ cũ).
    """
    lines = read(rel).splitlines()
    bad = []
    for i, line in enumerate(lines):
        if "evidence/" not in line:
            continue
        window = (lines[i - 1] + " " + line) if i > 0 else line
        if any(t in window for t in EVIDENCE_TRIGGERS) and "cũ" not in window:
            bad.append(f"{rel}:{i + 1}")
    assert bad == [], f"còn câu bảo ghi kết quả đọc vào evidence/: {bad}"


# (h) không lùi rào


def test_intake_agile_reference_unchanged():
    rel = "skills/intake/references/agile.md"
    now = (REPO / rel).read_bytes()
    assert hashlib.sha256(now).hexdigest() == INTAKE_AGILE_SHA256, f"{rel} đã đổi so với băm ghim"
