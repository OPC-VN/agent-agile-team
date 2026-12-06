"""Kiểm chuẩn tài liệu và vùng rào trong phương pháp định cỡ."""

import hashlib
import json
import re
import subprocess
from pathlib import Path

from _common import mask_markdown
from test_install_docs import LINK, broken_links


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


LEGACY_TIER_ALLOWLIST = {
    "tiers/role-catalog.json",
    "CHANGELOG.md",
    "docs/MIGRATION.md",
    "docs/MIGRATION.vi.md",
    "scripts/check.py",
    "scripts/_common.py",
    "tests/",
    "samples/",
    "evals/",
    "skills/*/tests/",
}
LEGACY_TIER_TEMP_ALLOWLIST = {
    "skills/writing-plan/SKILL.md": "lát 3",
    "skills/intake/SKILL.md": "lát 3",
    "skills/running-sprint/SKILL.md": "lát 3",
    "skills/intake/references/agile.md": "lát 3",
    "skills/closing-sprint/references/agile.md": "lát 3",
}
LEGACY_TIER_LABEL = re.compile(r"\bT[123]\b")
SKILL_TEST_PATH = re.compile(r"skills/[^/]+/tests/")
MD_HEADING = re.compile(r"^ {0,3}(#{1,6})[ \t]+(.+)")
TIER_README = "tiers/README.md"


def _conversion_section_lines(lines: list[str]) -> set[int]:
    """Tìm các dòng thuộc mục quy đổi, kể cả mục con."""
    section_lines = set()
    depth = None
    for number, line in enumerate(lines, 1):
        heading = MD_HEADING.match(line)
        if heading:
            level = len(heading[1])
            if depth is not None and level <= depth:
                depth = None
            if depth is None and "quy đổi" in heading[2].casefold():
                depth = level
        if depth is not None:
            section_lines.add(number)
    return section_lines


def test_no_legacy_tier_label_outside_allowlist() -> None:
    types = ("*.md", "*.json", "*.py", "*.toml", "*.yml", "*.yaml", "*.txt")
    tracked = subprocess.check_output(["git", "ls-files", "-z", "--", *types], cwd=REPO)
    prefixes = tuple(path for path in LEGACY_TIER_ALLOWLIST if path.endswith("/") and "*" not in path)
    violations = []
    for path in tracked.decode("utf-8").split("\0"):
        if (
            not path or path in LEGACY_TIER_ALLOWLIST or path in LEGACY_TIER_TEMP_ALLOWLIST
            or path.startswith(prefixes) or SKILL_TEST_PATH.match(path)
        ):
            continue
        original = _read(REPO / path).splitlines()
        lines = mask_markdown(original) if path.endswith(".md") else original
        conversion = _conversion_section_lines(lines) if path == TIER_README else set()
        for number, (line, raw) in enumerate(zip(lines, original), 1):
            if number in conversion:
                continue
            if path == "method/feature-expansion.md":
                if raw.lstrip().startswith("|"):
                    start = 0
                    cells = []
                    for cell in raw.split("|"):
                        end = start + len(cell)
                        if "BA:" not in cell:
                            cells.append(line[start:end])
                        start = end + 1
                    line = "|".join(cells)
                elif "FineFood" in raw:
                    continue
            if LEGACY_TIER_LABEL.search(line):
                violations.append(f"{path}:{number}: {raw.strip()}")
    assert not violations, "\n".join(violations)


def test_legacy_tier_temp_allowlist_names_only_planned_files() -> None:
    planned_files = {
        "skills/code-review/SKILL.md",
        "skills/code-review/references/reviewer.md",
        "skills/code-review/references/risk-tiers.md",
        "skills/security-review/SKILL.md",
        "README.md",
        "README.vi.md",
        "docs/GUIDE.md",
        "docs/GUIDE.vi.md",
        "docs/OVERVIEW.md",
        "docs/OVERVIEW.vi.md",
        "skills/writing-plan/SKILL.md",
        "skills/intake/SKILL.md",
        "skills/running-sprint/SKILL.md",
        "skills/intake/references/agile.md",
        "skills/closing-sprint/references/agile.md",
    }
    assert LEGACY_TIER_TEMP_ALLOWLIST.keys() <= planned_files
    for path, task in LEGACY_TIER_TEMP_ALLOWLIST.items():
        assert task in {"TK10.1", "TK11", "lát 3"}, path
        assert (REPO / path).is_file(), path
        assert LEGACY_TIER_LABEL.search(_read(REPO / path)), f"Gỡ {path} khỏi danh sách tạm"


def test_tiers_readme_has_role_based_conversion_table() -> None:
    expected = {
        "Researcher": 1,
        "Implementer": 2,
        "QA": 2,
        "Analyst": 3,
        "Architect": 3,
        "Tech Reviewer": 3,
        "Business Reviewer": 4,
        "Gate Delegate": 4,
        "Advisor": 4,
        "rust-reviewer": 3,
    }
    lines = _read(REPO / TIER_README).splitlines()
    section = _conversion_section_lines(mask_markdown(lines))
    assert section, "Thiếu mục quy đổi"
    rows = [
        line.strip().strip("|").split("|")
        for number, line in enumerate(lines, 1)
        if number in section and line.lstrip().startswith("|")
    ]
    missing = [
        f"{role} · Tier {tier}"
        for role, tier in expected.items()
        if not any(
            len(row) >= 2 and row[0].strip(" `*") == role and row[1].strip(" `*") == f"Tier {tier}"
            for row in rows
        )
    ]
    assert not missing, f"Thiếu hàng quy đổi: {', '.join(missing)}"
    # Mỗi vai chỉ ứng với đúng một tier: một hàng trùng tên mà sai tier cũng là lỗi.
    conflicting = sorted(
        {
            f"{row[0].strip(' `*')} · {row[1].strip(' `*')}"
            for row in rows
            if len(row) >= 2
            and row[0].strip(" `*") in expected
            and row[1].strip(" `*") != f"Tier {expected[row[0].strip(' `*')]}"
        }
    )
    assert not conflicting, f"Vai có hơn một tier trong bảng quy đổi: {', '.join(conflicting)}"


def test_tier_examples_in_code_blocks_use_new_scale() -> None:
    """Khối code bị che ở test nhãn cũ; ví dụ frontmatter và mẫu khuyến nghị trong luật vẫn phải viết thang mới."""
    legacy_examples = ("tier: T1", "tier: T2", "tier: T3", "[T1,", "[T2,", "[T3,", "Khuyến nghị (T1", "Khuyến nghị (T2", "Khuyến nghị (T3")
    hits = []
    for rel in ("method/agile.md", "method/process.md", "tiers/README.md"):
        for number, line in enumerate(_read(REPO / rel).splitlines(), 1):
            if any(example in line for example in legacy_examples):
                hits.append(f"{rel}:{number}: {line.strip()}")
    assert not hits, "Ví dụ còn nhãn tier cũ:\n" + "\n".join(hits)


def test_tiers_readme_has_no_model_rank_section() -> None:
    lines = mask_markdown(_read(REPO / TIER_README).splitlines())
    headings = [heading[2] for line in lines if (heading := MD_HEADING.match(line))]
    assert not any("bậc model" in heading.casefold() for heading in headings), headings


def test_no_model_rank_wording_outside_allowlist() -> None:
    grep = subprocess.run(
        ["git", "grep", "-i", "-l", "-z", "-e", "bậc model", "--"],
        cwd=REPO,
        capture_output=True,
        check=False,
    )
    assert grep.returncode in (0, 1), grep.stderr.decode("utf-8", errors="replace")
    paths = grep.stdout.decode("utf-8").split("\0")
    violations = [
        path for path in paths if path and path != "CHANGELOG.md" and not path.startswith("tests/")
        and not re.fullmatch(r"docs/MIGRATION[^/]*\.md", path) and not SKILL_TEST_PATH.match(path)
        and path not in LEGACY_TIER_TEMP_ALLOWLIST
    ]
    assert not violations, "\n".join(violations)


def test_no_legacy_tier_schema_wording() -> None:
    obsolete = ("schema 1 or 2", "schema 1 hoặc 2", "(`1` hoặc `2`)")
    for path in ("docs/INSTALL.md", TIER_README):
        content = " ".join(_read(REPO / path).casefold().split())
        assert not any(wording in content for wording in obsolete), path


READMES = {
    "README.md": ("Documentation standard", "By platform", "Install"),
    "README.vi.md": ("Chuẩn tài liệu", "Theo nền tảng", "Cài"),
}
GLOSSARY = REPO / "docs" / "GLOSSARY.md"
CODE_SPAN = re.compile(r"`([^`\n]+)`")


def _h2_section(text: str, title: str) -> str:
    headings = re.split(r"(?m)^##[ \t]+([^\n]+)\n", text)
    for heading, body in zip(headings[1::2], headings[2::2]):
        if heading.startswith(title):
            return body
    raise AssertionError(f"Thiếu mục ## {title}")


def _tables(text: str) -> list[list[str]]:
    tables = []
    blocks = re.findall(r"(?m)(?:^[ \t]*\|[^\n]*\|[ \t]*(?:\n|$))+", text)
    for block in blocks:
        rows = block.splitlines()
        if len(rows) >= 2 and re.fullmatch(r"\s*\|(?:\s*:?-+:?\s*\|)+\s*", rows[1]):
            tables.append(rows)
    return tables


def _cells(row: str) -> list[str]:
    return [cell.strip() for cell in row.strip().strip("|").split("|")]


def _readme_tables(path: str) -> list[list[str]]:
    return _tables(_h2_section(_read(REPO / path), READMES[path][0]))


def _platform_paragraph(path: str) -> str:
    title, label, _ = READMES[path]
    content = _h2_section(_read(REPO / path), title)
    for paragraph in re.split(r"\n\s*\n", content):
        if paragraph.startswith(f"**{label}."):
            return paragraph
    raise AssertionError(f"{path}: thiếu đoạn {label}")


def test_readmes_have_standard_section_with_five_tables() -> None:
    for path in READMES:
        assert len(_readme_tables(path)) == 5, path


def test_readme_tables_have_equal_row_counts_in_both_languages() -> None:
    counts = [[len(table) - 2 for table in _readme_tables(path)] for path in READMES]
    assert counts[0] == counts[1]


def test_readme_code_spans_match_in_both_languages() -> None:
    spans = [
        [set(CODE_SPAN.findall("\n".join(table))) for table in _readme_tables(path)]
        for path in READMES
    ]
    assert spans[0] == spans[1]


def test_readmes_name_three_platforms_and_point_to_hosts() -> None:
    for path in READMES:
        paragraph = _platform_paragraph(path)
        assert all(name in paragraph for name in ("Claude Code", "Codex", "Antigravity")), path
        assert re.search(r"\]\((?:\./)?hosts/[^)\s]*\)", paragraph), path


def test_readme_relative_links_resolve() -> None:
    for path in READMES:
        assert broken_links(_read(REPO / path), REPO) == [], path


def test_readmes_link_to_install_section_near_top() -> None:
    for path, (_, _, title) in READMES.items():
        lines = _read(REPO / path).splitlines()
        assert f"## {title}" in lines, path
        assert re.search(rf"\[[^\]]+\]\(#{title.casefold()}\)", "\n".join(lines[:6])), path


def test_readmes_platform_paragraph_covers_direct_assignment() -> None:
    for path in READMES:
        paragraph = _platform_paragraph(path)
        assert "`TASK.md`" in paragraph, path
        assert re.search(r"\]\(method/agile\.md(?:#[^)]+)?\)", paragraph), path


def test_glossary_covers_every_code_of_id_convention() -> None:
    source = _read(REPO / "skills" / "id-convention" / "SKILL.md")
    codes = {
        _cells(row)[1].strip("`")
        for table in _tables(_h2_section(source, "2. Bảng mã"))
        for row in table[2:]
    }
    assert {"RQ-", "SPR-"} <= codes
    glossary_codes = set(CODE_SPAN.findall(_read(GLOSSARY)))
    assert codes <= glossary_codes, sorted(codes - glossary_codes)


def test_glossary_covers_every_name_of_naming_table() -> None:
    source = _read(REPO / "templates" / "README.md")
    naming = source.split("**Bảng tên chuẩn của file kèm**", 1)[1]
    table = _tables(naming)[0]
    assert _cells(table[0]) == ["Khoá", "Tên chuẩn", "Tên cũ", "Đặt ở"]
    names = set()
    for row in table[2:]:
        key, canonical, old, _ = _cells(row)
        if match := CODE_SPAN.fullmatch(key):
            names.add(match[1])
        names.update(CODE_SPAN.findall(f"{canonical} {old}"))
    glossary = set(CODE_SPAN.findall(_read(GLOSSARY)))
    assert names <= glossary, sorted(names - glossary)


def test_glossary_lists_every_agent_with_its_role() -> None:
    catalog = json.loads(_read(REPO / "tiers" / "role-catalog.json"))["roles"]
    rows = [_cells(row) for table in _tables(_read(GLOSSARY)) for row in table[2:]]
    for agent in sorted((REPO / "agents").glob("*.md")):
        name = agent.stem
        role = catalog[name].get("inherits", name).replace("-", " ")
        matches = [row for row in rows if row[0] == f"`{name}`"]
        assert len(matches) == 1, name
        assert re.search(rf"\b{re.escape(role)}\b", matches[0][1], re.IGNORECASE), (name, role)


def test_glossary_rows_point_to_existing_rule_files() -> None:
    glossary = _read(GLOSSARY)
    assert broken_links(glossary, GLOSSARY.parent) == []
    for table in _tables(glossary):
        assert _cells(table[0])[-1] == "Nguồn luật"
        for row in table[2:]:
            paths = [link.split("#", 1)[0] for link in LINK.findall(_cells(row)[-1])]
            assert paths and all((GLOSSARY.parent / path).is_file() for path in paths), row


# SPR-48 TK12 (Tech Reviewer A, RF1): ghim tier theo vai và `TASK.md` ở các chỗ ngoài `tiers/README.md`, `AGENTS.md`, `sizing.md`.
ROLE_NAMES = {
    "Researcher": "researcher", "Implementer": "implementer", "QA": "qa", "Analyst": "analyst",
    "Architect": "architect", "Tech Reviewer": "tech-reviewer", "Business Reviewer": "business-reviewer",
    "Gate Delegate": "gate-delegate", "Advisor": "advisor",
}


def _catalog_defaults() -> dict[str, int]:
    roles = json.loads(_read(REPO / "tiers" / "role-catalog.json"))["roles"]
    return {key: spec["tier_default"] for key, spec in roles.items() if "tier_default" in spec}


def test_role_cards_and_roles_readme_match_catalog_tier_default() -> None:
    defaults = _catalog_defaults()
    assert set(defaults) == set(ROLE_NAMES.values())
    for key, tier in defaults.items():
        cards = list((REPO / "roles").glob(f"*/{key}.md"))
        assert len(cards) == 1, key
        found = re.findall(r"(?m)^\*\*Tier (\d)\.\*\*", _read(cards[0]))
        assert found == [str(tier)], (key, found)
    rows = 0
    for line in _read(REPO / "roles" / "README.md").splitlines():
        cells = _cells(line) if line.startswith("|") else []
        if len(cells) >= 5 and cells[4].strip("`") in defaults and cells[0].split(" (")[0] in ROLE_NAMES:
            assert cells[2] == f"Tier {defaults[cells[4].strip('`')]}", line
            rows += 1
    assert rows == len(defaults)


def test_role_tier_mentions_follow_catalog_in_rules_and_skills() -> None:
    defaults = _catalog_defaults()
    names = "|".join(sorted(map(re.escape, ROLE_NAMES), key=len, reverse=True))
    mention = re.compile(rf"\b({names}) · Tier (\d)\b")
    checked = 0
    for rel in ("method/agile.md", "method/process.md", "method/task-routing.md"):
        for name, tier in mention.findall(_read(REPO / rel)):
            assert int(tier) == defaults[ROLE_NAMES[name]], (rel, name, tier)
            checked += 1
    for line in _read(REPO / "method" / "task-routing.md").splitlines():
        cells = _cells(line) if line.startswith("|") else []
        if len(cells) >= 2 and cells[0] in ROLE_NAMES and re.fullmatch(r"Tier \d", cells[1]):
            assert cells[1] == f"Tier {defaults[ROLE_NAMES[cells[0]]]}", line
            checked += 1
    idc = next(line for line in _read(REPO / "skills/id-convention/SKILL.md").splitlines() if line.startswith("**Tier**"))
    for group in re.findall(r"((?:[A-Z][A-Za-z ]+, )*[A-Z][A-Za-z ]+) Tier (\d)", idc):
        for name in group[0].split(", "):
            if name in ROLE_NAMES:
                assert int(group[1]) == defaults[ROLE_NAMES[name]], (name, group)
                checked += 1
    assert checked >= 15, checked


def test_tiny_size_names_task_md_in_process_agile_and_progress_report() -> None:
    process = next(l for l in _read(REPO / "method/process.md").splitlines() if l.startswith("Hai cỡ nhẹ có sprint dùng"))
    assert "`TASK.md`" in process
    agile = next(l for l in _read(REPO / "skills/agile/SKILL.md").splitlines() if "instead of `PROGRESS.md`" in l)
    assert "`TASK.md`" in agile
    report = next(l for l in _read(REPO / "skills/progress-report/SKILL.md").splitlines() if l.startswith("| 4 |"))
    assert "việc rất nhỏ: một file `TASK.md`" in report
