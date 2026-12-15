"""Test ghim dòng nối của rào agile (SPR-16 TK2): hằng và validator nằm ở `scripts/_agile_rules.py`,
`check.py` gọi đúng một lần và dùng kết quả, guard không nhập gì từ `check`.

File này thuộc sàn cứng (`FLOOR_FILES`). Nó kiểm bằng đọc văn bản và cây AST, **không nhập** `check` hay
`agile_guard`, để test đột biến xoá hay phá một file không biến assertion thành lỗi nạp test.
"""

from __future__ import annotations

import ast
import hashlib
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
SCRIPTS = REPO / "scripts"
RULES = SCRIPTS / "_agile_rules.py"
CHECK = SCRIPTS / "check.py"
GUARD = SCRIPTS / "agile_guard.py"

# Bản ghim viết tay: mỗi lần danh sách đổi, đổi cả chỗ này trong cùng commit và nêu lý do ở thông điệp commit.
PINNED_FENCE_FILES = (
    "method/agile.md",
    "skills/intake/references/agile.md",
    "skills/running-sprint/references/agile.md",
    "skills/closing-sprint/references/agile.md",
    "scripts/_agile_rules.py",
    "scripts/agile_guard.py",
    "scripts/agile_state.py",
    "scripts/agile_hook.py",
    "scripts/agile-hook.sh",
    "hooks/hooks.json",
)
PINNED_EXCLUSIONS = {"push", "tag", "version", "main_merge", "publish", "license", "irreversible_delete",
                     "rules_unlisted", "user_soul", "secret", "auth", "network_fetch", "branch_merge_local"}
PINNED_NAMES = ("DELEGATION_KEYS", "DELEGATION_OPTIONAL_KEYS", "AGILE_PREFIX", "AGILE_LEVELS", "AGILE_PUSH_FLAG",
                "AGILE_EXCLUSIONS", "AGILE_GATES_BOTH", "AGILE_BRANCH_SUFFIX", "DELEGATION_CHANNELS",
                "DATE", "MOMENT", "parse_moment", "agile_problem", "FENCE_FILES",
                "FLOOR_ZONES", "FLOOR_FILES", "FLOOR_MARKER_START", "FLOOR_MARKER_END", "zone_spans")


def parse(path: Path) -> ast.Module:
    return ast.parse(path.read_text(encoding="utf-8"), filename=str(path))


def module_bindings(tree: ast.Module) -> dict[str, list[ast.AST]]:
    """Mọi chỗ gắn tên ở **phạm vi module** (kể cả trong if/try/with), không đi vào thân hàm hay lớp."""
    found: dict[str, list[ast.AST]] = {}

    def add(name: str, node: ast.AST) -> None:
        found.setdefault(name, []).append(node)

    def walk(nodes) -> None:
        for node in nodes:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                add(node.name, node)
                continue
            if isinstance(node, ast.Assign):
                for target in node.targets:
                    for sub in ast.walk(target):
                        if isinstance(sub, ast.Name):
                            add(sub.id, node)
            elif isinstance(node, (ast.AnnAssign, ast.AugAssign)) and isinstance(node.target, ast.Name):
                add(node.target.id, node)
            elif isinstance(node, (ast.Import, ast.ImportFrom)):
                for alias in node.names:
                    add((alias.asname or alias.name).split(".")[0], node)
            for field in ("body", "orelse", "finalbody"):
                inner = getattr(node, field, None)
                if isinstance(inner, list):
                    walk(inner)
            for handler in getattr(node, "handlers", []) or []:
                walk(handler.body)

    walk(tree.body)
    return found


def rules_constant(name: str):
    """Giá trị literal của hằng module `name` trong `_agile_rules.py`, đọc bằng AST (không nhập module)."""
    nodes = module_bindings(parse(RULES)).get(name, [])
    if not nodes:
        raise AssertionError(f"fence-def-shadowed: {name} không có trong _agile_rules.py")
    node = nodes[-1]
    value = node.value if isinstance(node, (ast.Assign, ast.AnnAssign)) else None
    return _evaluate(value)


def _evaluate(node):
    """`ast.literal_eval` mở rộng cho tên hằng đã định nghĩa ở module và phép `+` giữa các tuple."""
    if isinstance(node, ast.Name):
        return rules_constant(node.id)
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
        return _evaluate(node.left) + _evaluate(node.right)
    return ast.literal_eval(node)


def validator_calls(tree: ast.Module) -> list[tuple[ast.Call, ast.AST | None]]:
    """Mọi `Call` tới `rules.agile_problem` kèm hàm chứa nó."""
    out = []
    for func in ast.walk(tree):
        if isinstance(func, (ast.FunctionDef, ast.AsyncFunctionDef)):
            for node in ast.walk(func):
                if (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                        and node.func.attr == "agile_problem"
                        and isinstance(node.func.value, ast.Name) and node.func.value.id == "rules"):
                    out.append((node, func))
    # `ast.walk` lặp một lời gọi lồng nhiều hàm: giữ hàm trong cùng nhất (xuất hiện cuối)
    unique: dict[int, tuple[ast.Call, ast.AST]] = {}
    for call, func in out:
        unique[id(call)] = (call, func)
    return list(unique.values())


def delegation_call():
    tree = parse(CHECK)
    calls = validator_calls(tree)
    assert len(calls) == 1, (f"fence-call-missing: cần đúng một lời gọi rules.agile_problem trong check.py, "
                             f"có {len(calls)}")
    call, func = calls[0]
    assert func.name == "_delegation", f"fence-call-missing: lời gọi nằm ở {func.name}, không phải _delegation"
    return tree, call, func


def statement_list_with(func: ast.AST, call: ast.Call) -> tuple[list[ast.stmt], int]:
    """Danh sách lệnh (cùng nhánh) chứa câu lệnh mang lời gọi, và chỉ số của nó."""
    for node in ast.walk(func):
        for field in ("body", "orelse", "finalbody"):
            stmts = getattr(node, field, None)
            if isinstance(stmts, list):
                for index, stmt in enumerate(stmts):
                    if any(sub is call for sub in ast.walk(stmt)) and not isinstance(
                            stmt, (ast.If, ast.For, ast.While, ast.Try, ast.With)):
                        return stmts, index
    raise AssertionError("fence-call-missing: không tìm thấy câu lệnh mang lời gọi")


# --- FR1.2/FR1.3: dòng nối ---------------------------------------------------------------------------------------

def test_check_calls_rules_validator():
    delegation_call()


def test_check_uses_validator_result():
    _, call, func = delegation_call()
    stmts, index = statement_list_with(func, call)
    stmt = stmts[index]
    assert (isinstance(stmt, ast.Assign) and stmt.value is call and len(stmt.targets) == 1
            and isinstance(stmt.targets[0], ast.Name)), "fence-result-unused: kết quả lời gọi không được gán vào một tên"
    name = stmt.targets[0].id
    used = False
    for later in stmts[index + 1:index + 3]:
        if isinstance(later, ast.If) and isinstance(later.test, ast.Compare):
            test = later.test
            if (isinstance(test.left, ast.Name) and test.left.id == name and len(test.ops) == 1
                    and isinstance(test.ops[0], ast.IsNot) and isinstance(test.comparators[0], ast.Constant)
                    and test.comparators[0].value is None
                    and any(isinstance(n, ast.Name) and n.id == name for b in later.body for n in ast.walk(b))):
                used = True
    assert used, f"fence-result-unused: sau lời gọi phải có `if {name} is not None:` dùng {name}"


def test_validator_call_reachable():
    _, call, func = delegation_call()
    stmts, index = statement_list_with(func, call)
    for earlier in stmts[:index]:
        assert not isinstance(earlier, (ast.Return, ast.Raise, ast.Continue, ast.Break)), (
            f"fence-call-unreachable: có {type(earlier).__name__} ở dòng {earlier.lineno} trước lời gọi trong cùng nhánh")


# --- FR1.2/FR1.4: mô-đun rào ----------------------------------------------------------------------------------------

@pytest.mark.parametrize("name", PINNED_NAMES)
def test_no_shadowed_definitions(name):
    nodes = module_bindings(parse(RULES)).get(name, [])
    assert len(nodes) == 1, (f"fence-def-shadowed: {name} có {len(nodes)} chỗ gắn tên trong _agile_rules.py "
                             f"(cần đúng 1, không định nghĩa lại sau)")


def test_validator_is_a_function_taking_block():
    node = module_bindings(parse(RULES))["agile_problem"][0]
    assert isinstance(node, ast.FunctionDef) and [a.arg for a in node.args.args] == ["block"]


@pytest.mark.parametrize("path", [GUARD], ids=lambda p: p.name)
def test_guard_does_not_import_check(path):
    if not path.exists():
        pytest.skip(f"{path.name} chưa tồn tại ở thời điểm này")
    for node in ast.walk(parse(path)):
        if isinstance(node, ast.Import):
            assert all(a.name.split(".")[0] != "check" for a in node.names), (
                f"fence-import-from-check: {path.name}:{node.lineno} nhập check")
        if isinstance(node, ast.ImportFrom):
            assert (node.module or "").split(".")[0] != "check", (
                f"fence-import-from-check: {path.name}:{node.lineno} nhập từ check")


def test_guard_imports_exclusions_from_rules():
    imported = [n for n in ast.walk(parse(GUARD)) if isinstance(n, ast.ImportFrom) and n.module == "_agile_rules"]
    names = {a.name for n in imported for a in n.names}
    assert "AGILE_EXCLUSIONS" in names, "fence-import-from-check: guard phải nhập AGILE_EXCLUSIONS từ _agile_rules"


def test_check_imports_rules():
    tree = parse(CHECK)
    assert any(isinstance(n, ast.Import) and any(a.name == "_agile_rules" and a.asname == "rules" for a in n.names)
               for n in ast.walk(tree)), "fence-call-missing: check.py phải có `import _agile_rules as rules`"


# --- FR1.1: danh sách file rào -----------------------------------------------------------------------------------

def test_fence_files_pinned():
    assert tuple(rules_constant("FENCE_FILES")) == PINNED_FENCE_FILES, (
        "fence-files-changed: FENCE_FILES khác bản ghim viết tay; đổi cả hai trong cùng commit, có lý do")


def test_fence_files_exist():
    missing = [f for f in rules_constant("FENCE_FILES") if not (REPO / f).is_file()]
    assert not missing, f"fence-file-missing: {', '.join(missing)}"


def test_exclusions_pinned():
    values = rules_constant("AGILE_EXCLUSIONS")
    assert len(values) == 13 and len(set(values)) == 13 and set(values) == PINNED_EXCLUSIONS, (
        f"fence-exclusions-changed: AGILE_EXCLUSIONS khác 13 mục ghim ({sorted(set(values) ^ PINNED_EXCLUSIONS)})")


# --- FR2.1: vùng sàn cứng ------------------------------------------------------------------------------------------

PINNED_FLOOR_ZONES = {"AGENTS.md": 2, "method/process.md": 3, "method/sizing.md": 1, "method/agile.md": 1}
PINNED_FLOOR_FILES_EXTRA = (
    "scripts/floor_check.py", "scripts/merge_ready.py", "scripts/deploy_scan.py", "tests/test_fence_wiring.py",
    "tests/test_floor_check.py", "tests/test_mutation_floor.py",
    ".github/workflows/verify.yml",
)
# (đường file, số thứ tự cặp mốc) → (SHA-256 của chữ giữa mốc, SHA-256 của hai dòng chữ gần nhất quanh cặp mốc).
# Sửa chữ trong vùng sàn thì đổi cả băm ở đây trong cùng commit, có lý do và có 5 ý Đức gật cho file luật đó.
PINNED_ZONE_HASHES = {
    ("AGENTS.md", 0): (
        "c167e205b4ca025da97166eef9d8f9dd19676d6bd9ecaaf00640d1c8dd9ebe88",  # SPR-205, Đức gật 15/12/2026 'Gật cả bản': ngoại lệ duy nhất cho các việc OpcOS core S8 (Duyệt Tier 4) vào vùng; trước đó: SPR-48 TK9 (Đức gật năm ý nhóm 3, chat 06/12/2026 14:15): vùng 1 đổi "SPRINT.md" thành "TASK.md"/"SPRINT.md" ở câu làm thẳng và câu việc rất nhỏ/nhỏ; trước đó: SPR-32 B5: vùng 1 chỉ thêm tiền tố "Khi agile BẬT (người dùng đã gõ lệnh…)" cho đúng với công tắc người dùng tự bật; TK27b: Gate Delegate không quyết thay ở (a), (b), bảy mục luôn chặn (Sec RF1)  # SPR-32 B1: re-pin, chỉ đổi tên cũ sang agile trong vùng
        "4b323c11af8e6565233ac641e959baa920cf9faec3e1a57044959c4dcbfedb8c"),  # SPR-32 B5: chữ quanh mốc đổi vì AGENTS.md dời mục (dòng trước mốc là tiêu đề mới, dòng sau là "## Văn phong phản hồi")
    ("AGENTS.md", 1): (
        "b2ab61f8f3c47cc2db3724e02a7a894eb0054db1e5651758bd50ba8ca7d81aa4",  # SPR-32 TK6e M1 (R2 Opus): bullet version/đẩy/gộp/tag có nhánh "Khi agile BẬT" (kể cả `manual`: người dùng ký) và "Khi agile TẮT" (không cổng; người dùng quyết); trước đó: TK27b: lệnh phá hoàn tác + đẩy chỉ khi có lời cấp, kiểm ruleset, quét secret (Sec RF3, RF4)  # SPR-32 B1: re-pin, chỉ đổi tên cũ sang agile trong vùng
        "5d18f5eaed17becce2a26b0381cb1a0576ec05b6d3d5948bcef94a80abe411bf"),
    ("method/process.md", 0): (
        "d1fb121a476e5193ee13af3ddbd791cebf810469e7ed65fea1d1294167b4c1d8",  # SPR-48 TK10: nhãn tier theo vai (Tier 1–5), bỏ "bậc model", thêm dòng `tier_scale: 2` ở ví dụ duyệt thay (nhóm 4 đã gật)  # SPR-32 B5: bullet "Agile:" đổi từ "mặc định bật cho mọi sprint / Dừng agile." sang công tắc người dùng gõ + /agile stop; SPR-20 TK8: Khuyến nghị có sẵn khi agile bật + câu mẫu `Mở SPR-NN` (vùng sàn đã duyệt ở PLAN); TK27b: lời cấp thật trích nguyên văn từ chat, câu mẫu chỉ là ví dụ (QA lệch 1)  # SPR-32 B1: re-pin, chỉ đổi tên cũ sang agile trong vùng
        "b2cdd987b31a6b0c364c0814877134cfffc869e737bb4d530d34ff96aba8dad8"),  # SPR-63: dòng sau vùng là tiêu đề mục 3b
    ("method/process.md", 1): (
        "ffe761df012d55c4d9a9c47ef3d857125c9f661f8a5fde7ca2635b76c4cc31b8",  # SPR-205, Đức gật 15/12/2026 'Gật cả bản': ngoại lệ duy nhất cho các việc OpcOS core S8 (Duyệt Tier 4) vào vùng; trước đó: TK27b: điều kiện dừng (a), (b) vào "Việc cần người" (Sec RF1)  # SPR-32 B1: re-pin, chỉ đổi tên cũ sang agile trong vùng
        "2a61b772d7d11e70c57623ef3447b2dc001d4218b8c2aaa09c181ac31d436c5f"),
    ("method/process.md", 2): (
        "a4d227e219acf81466e07c74745e0dee15f9e82a48e34b41030c3abdeb028cd2",
        "b7c7fe0fbd1a77eb08490351e6fe3812eefdec315cb73a9df8fa00de8148ce6a"),
    ("method/sizing.md", 0): (
        "dc327e76921c81fcf4266a5285b617b74cb55af89e71eca950067b4d9018acba",
        "47c90f9685ed7aecfe4ca66bc4e10a217a68813484e3d1eb920f085e292b85d3"),
    ("method/agile.md", 0): (
        "c19b447fdb2631e19d6e275c00b0c0f35c3d6aa475404f92aedd33dac26fec3f",  # SPR-206 TK6, Đức gật 2026-12-15 'Ký theo đề xuất': thêm `auth` (sprint không mang `secret`) vào ngoặc lúc áp; trước đó: SPR-205, Đức gật 15/12/2026 'Gật cả bản': ngoại lệ duy nhất cho các việc OpcOS core S8 (Duyệt Tier 4) vào vùng; trước đó: SPR-37 TK5: ghim lại vì rào theo secure và ngoại lệ trạng thái hỏng; trước đó: SPR-32 TK6k (R5): mục 5.1 luật `claude` xét theo câu lệnh ở mọi vị trí token (start/Start-Process/wsl/ssh/docker/npm exec, alias/iex/-c lồng, thân heredoc/here-string, vế echo/chuỗi trần/tee trong ống, cụm -pc), -EncodedCommand đọc lỏng như PowerShell (tiền tố / và gạch ngang dài, khoảng trắng, byte lẻ, Start-Process -ArgumentList) và giá trị không giải mã được thì CHẶN (trước đó "cho qua"), đuôi ký tự đại diện có { } $ nháy gạch ngược sau cd bị chặn, tên script ký tự đại diện khớp tên file thật cạnh rào, tồn dư mới (python -c subprocess, tên ghép, prompt từ tệp/stdin/biến); trước đó: SPR-32 TK6i (R4): mục 5.1 luật `claude -p` xét từng câu lệnh chạy claude/claude-code (không chặn chữ claude trong grep/git log/commit), -EncodedCommand giải base64 rồi xét lại, tên script có ký tự đại diện, ký tự đại diện sau cd có đuôi khác .json được qua, nhà/`cd ~` ghi rõ, tồn dư chấp nhận (đổi cwd bằng đường khác cd, liên kết tạo và dùng cùng lệnh); trước đó: SPR-32 TK6h (R3): mục 5.1 sửa "năm hook" thành bốn (hooks.json có bốn mục command), thêm luật chống phá công tắc vòng R3 (cd lên tổ tiên, đường tương đối sau cd, lệnh chỉ-đọc mà ghi, thay thế lệnh, claude -p/--resume, hạn nội bộ chỉ rút ngắn), ghi giới hạn phiên con có session_id riêng và giả thuyết --resume chưa đo; trước đó: SPR-32 TK6e: mục 5.1 bỏ `onFailure: block` (đo: thiếu python chặn mọi Bash), thêm luật đường trạng thái trong mã, ký tự đại diện, hạn nội bộ 6 s, tên script chỉ-nhắc, biến chỉ-đọc, giới hạn settings/hooks.json, kết quả đo thiếu python; trước đó: SPR-32 B5: mục 5.1 viết lại cho rào kích hoạt bằng trạng thái agile (không còn file dấu/--clear), năm hook, chống phá công tắc, giới hạn chưa đo; TK28b (Đức 13/11): quét secret bằng công cụ sẵn có hoặc skill security-review/agent security-reviewer + dò mẫu khoá, không cần công cụ chuyên dụng; TK27d: dạng dính `-Destination:x`, cwd trong `.git`, `git -c gc.*=now`, không có công cụ quét secret thì không đẩy (soát hẹp RF1-RF4, RF7); TK7 (DN3 a): hàng `push` mục 5 thêm "trừ đúng hợp đồng đích"; TK27b (đã thay hàng `push` cũ ở TK21): bảy mục luôn chặn, mẫu hook mới, lệnh phá hoàn tác, đẩy chỉ khi có lời cấp (Sec RF1-RF4)  # SPR-32 B1: re-pin, chỉ đổi tên cũ sang agile trong vùng
        "50216a5c13d33462acdf82ef0b8776969af0461ae7933080723ce73d81d7f894"),  # SPR-32 B5: chữ quanh mốc đổi vì mục sau vùng là "5.2 Trạng thái agile"
}


def _sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _spans(text: str) -> list[tuple[int, int]]:
    """Cặp mốc bằng đọc văn bản (không nhập module rào): dòng mốc mở/đóng, đánh số từ 1."""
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


def test_floor_zone_counts_pinned():
    assert rules_constant("FLOOR_ZONES") == PINNED_FLOOR_ZONES, "fence-floor-zones-changed"
    files = tuple(rules_constant("FENCE_FILES")) + PINNED_FLOOR_FILES_EXTRA
    assert tuple(rules_constant("FLOOR_FILES")) == files, "fence-floor-files-changed"


def test_floor_zone_hashes():
    """Chữ giữa mốc và chữ quanh mốc khớp bản ghim: sửa vùng, dời mốc, đổi chữ lân cận đều làm test đỏ."""
    seen = set()
    for rel, count in PINNED_FLOOR_ZONES.items():
        text = (REPO / rel).read_text(encoding="utf-8").replace("\r\n", "\n")
        spans = _spans(text)
        assert len(spans) == count, f"fence-zone-count: {rel} cần {count} cặp mốc, có {len(spans)}"
        lines = text.split("\n")
        for index, (start, end) in enumerate(spans):
            inner = "\n".join(lines[start:end - 1])
            before = start - 2
            while before >= 0 and not lines[before].strip():
                before -= 1
            after = end
            while after < len(lines) and not lines[after].strip():
                after += 1
            around = (lines[before] if before >= 0 else "") + "\n" + (lines[after] if after < len(lines) else "")
            expected = PINNED_ZONE_HASHES[(rel, index)]
            assert _sha(inner) == expected[0], f"floor-zone-hash: chữ giữa mốc {rel} #{index} khác bản ghim"
            assert _sha(around) == expected[1], f"floor-marker-position: chữ quanh mốc {rel} #{index} khác bản ghim"
            seen.add((rel, index))
    assert seen == set(PINNED_ZONE_HASHES), "floor-zone-hash: bản ghim có vùng không còn trong file"


# SPR-20 TK2: chế độ mở chia 13 mục thành 7 luôn chặn + 6 mở mặc định (bản ghim viết tay; đổi thì nêu lý do ở thông điệp commit).
PINNED_OPEN_ALWAYS_BLOCKED = {"network_fetch", "rules_unlisted", "irreversible_delete", "secret", "auth", "user_soul", "license"}
PINNED_OPEN_DEFAULT_OPEN = {"push", "branch_merge_local", "version", "main_merge", "tag", "publish"}


def test_fence_wiring_pins_7_plus_6():
    always = rules_constant("OPEN_ALWAYS_BLOCKED")
    default_open = rules_constant("OPEN_DEFAULT_OPEN")
    assert set(always) == PINNED_OPEN_ALWAYS_BLOCKED and len(always) == 7, "fence-open-always-changed"
    assert set(default_open) == PINNED_OPEN_DEFAULT_OPEN and len(default_open) == 6, "fence-open-default-changed"
    assert set(always) | set(default_open) == PINNED_EXCLUSIONS and not set(always) & set(default_open), "fence-open-partition"
