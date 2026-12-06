"""Kiểm chuẩn tài liệu và vùng rào trong phương pháp định cỡ."""

import hashlib
import re
from pathlib import Path


REPO = Path(__file__).resolve().parents[1]
ADDONS = REPO / "method" / "doc-addons.md"
SIZING = REPO / "method" / "sizing.md"
METHOD_README = REPO / "method" / "README.md"

# Nguồn: tests/test_fence_wiring.py, PINNED_ZONE_HASHES[("method/sizing.md", 0)].
SIZING_ZONE_HASHES = (
    "dc327e76921c81fcf4266a5285b617b74cb55af89e71eca950067b4d9018acba",
    "47c90f9685ed7aecfe4ca66bc4e10a217a68813484e3d1eb920f085e292b85d3",
)


def _read(path: Path) -> str:
    return path.read_text(encoding="utf-8").replace("\r\n", "\n")


def _tiny_row() -> str:
    return next(line for line in _read(SIZING).splitlines() if line.startswith("| **Rất nhỏ**"))


def _sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _spans(text: str) -> list[tuple[int, int]]:
    """Lấy cặp dòng mốc mở và đóng, đếm từ 1 như test rào chính."""
    out, opened = [], 0
    for number, raw in enumerate(text.split("\n"), 1):
        line = raw.strip()
        if line == "<!-- san-cung:start -->":
            assert not opened, f"fence-zone-nested: dòng {number}"
            opened = number
        elif line == "<!-- san-cung:end -->":
            assert opened, f"fence-zone-unbalanced: dòng {number}"
            out.append((opened, number))
            opened = 0
    assert not opened, "fence-zone-unbalanced: mốc mở không đóng"
    return out


def test_doc_addons_exists_and_at_most_60_lines() -> None:
    assert ADDONS.is_file()
    assert len(_read(ADDONS).splitlines()) <= 60


def test_doc_addons_lists_exactly_six_kebab_english_signals() -> None:
    assert ADDONS.is_file()
    table = re.search(r"(?:^\|[^\n]*\n)+", _read(ADDONS), re.MULTILINE)
    assert table is not None, "Thiếu bảng dấu hiệu"
    rows = table.group().splitlines()[2:]
    names = re.findall(r"^\|\s*`([^`\n]+)`\s*\|", "\n".join(rows), re.MULTILINE)
    assert len(rows) == 6
    assert all(re.fullmatch(r"[a-z]+(-[a-z]+)+", name) for name in names)
    assert names == [
        "external-source",
        "measured-metric",
        "other-executor",
        "live-consumer",
        "dirty-tree",
        "delegated-research",
    ]


def test_sizing_names_program_and_slice() -> None:
    sizing = _read(SIZING)
    assert "**chương trình**" in sizing
    assert "**lát**" in sizing
    assert "`ROADMAP.md`" in sizing
    assert any(line.startswith("### 3.1") for line in sizing.splitlines())


def test_sizing_tiny_row_names_task_md() -> None:
    row = _tiny_row()
    assert "`TASK.md`" in row
    assert "vẫn hợp lệ" in row


def test_sizing_tiny_row_names_tech_reviewer_delegate() -> None:
    row = _tiny_row()
    assert "Tech Reviewer" in row
    assert "Gate Delegate" in row


def test_method_readme_lists_doc_addons() -> None:
    assert "doc-addons.md" in _read(METHOD_README)
    assert "](doc-addons.md)" in _read(SIZING)


def test_floor_zone_of_sizing_unchanged() -> None:
    sizing = _read(SIZING)
    spans = _spans(sizing)
    assert len(spans) == 1
    start, end = spans[0]
    lines = sizing.split("\n")
    inner = "\n".join(lines[start:end - 1])
    before = start - 2
    while before >= 0 and not lines[before].strip():
        before -= 1
    after = end
    while after < len(lines) and not lines[after].strip():
        after += 1
    around = (lines[before] if before >= 0 else "") + "\n" + (lines[after] if after < len(lines) else "")

    assert _sha(inner) == SIZING_ZONE_HASHES[0], "Chữ giữa hai mốc khác bản ghim"
    assert _sha(around) == SIZING_ZONE_HASHES[1], "Chữ quanh hai mốc khác bản ghim"


def test_agents_md_has_no_legacy_tier_exception() -> None:
    agents = _read(REPO / "AGENTS.md")
    assert "Ngoại lệ duy nhất: tier" not in agents
    assert "`T1/T2/T3`" not in agents


def test_agents_md_not_longer_than_baseline() -> None:
    data = (REPO / "AGENTS.md").read_bytes()
    assert data.count(b"\n") <= 89
    assert len(data) <= 9038


def test_agents_md_floor_zone_names_task_md() -> None:
    agents = _read(REPO / "AGENTS.md")
    start, end = _spans(agents)[0]
    zone = "\n".join(agents.split("\n")[start:end - 1])
    assert "`TASK.md`" in zone
    assert "Việc **rất nhỏ** dùng `TASK.md`" in zone


def test_id_convention_has_no_legacy_tier_exception() -> None:
    convention = _read(REPO / "skills" / "id-convention" / "SKILL.md")
    assert "Ngoại lệ duy nhất có danh sách" not in convention
    assert "`tier_scale: 2`" in convention
    assert "Tier 4" in convention


def test_id_convention_us004_row_excepts_product_codes() -> None:
    convention = _read(REPO / "skills" / "id-convention" / "SKILL.md")
    row = next(
        line for line in convention.splitlines() if line.startswith("|") and "`US-004`" in line
    )
    assert "mã sản phẩm" in row


def test_feature_expansion_defines_product_code_scope() -> None:
    expansion = _read(REPO / "method" / "feature-expansion.md")
    section = expansion.partition("\n## 3.")[2].partition("\n## ")[0]
    assert "**Mã sản phẩm**" in section
    assert "`FR-47`" in section
    assert "`FR3`" in section
