#!/usr/bin/env python3
"""Dựng và kiểm mẫu Workflow «Sprint agile» cho Orbit (SPR-65, RQ-202).

Hai lệnh, chỉ dùng thư viện chuẩn (Python 3.9+):

  render --cwd <thư mục> --verify <script> [--name N] [--project-id p-<16 hex>] [--template <tệp>] [--out <tệp>]
      Đọc mẫu (mặc định hosts/orbit/sprint-agile.workflow.json), thay «{cwd}» bằng đường tuyệt đối đã chuẩn
      hoá và «["{verify}"]» bằng argv theo đuôi script (.py, .js/.cjs/.mjs, .ps1), kiểm lược đồ và ba bất biến
      agile, rồi in JSON (UTF-8, không BOM) ra stdout hoặc ghi vào --out.
  check <tệp> [--no-agile]
      Kiểm một tài liệu Workflow đã dựng: mỗi phát hiện một dòng «<mã>: <nút hoặc -> <lời>».

Mã thoát: 0 sạch / dựng xong · 1 có phát hiện (chỉ `check`) · 2 lỗi đầu vào (stdout rỗng, lý do ở stderr).

Nguồn luật lược đồ: bản chép bằng Python của `validateWorkflow` (hằng và hàm kiểm nút, cạnh, vòng, tới được) trong
mã Orbit `system/bridges/lib/workflow-store.mjs`, đối chiếu ở commit OpcOS 08b495650, `schema_version` hỗ trợ: 1.
Hàm `validate_schema` trả LỖI ĐẦU TIÊN, cùng mã lý do `workflow_*` và cùng nút như Orbit. Khác biệt có chủ đích:
không gọi `redactSecrets` (Orbit từ chối chuỗi trông như bí mật; công cụ này không có bộ che đó), nên Orbit có thể
từ chối thêm một tài liệu mà công cụ nhận. Orbit còn kiểm lúc biên dịch (đường thư mục cấm, liên kết, cỡ tệp kiểm
chứng); công cụ này không kiểm các việc đó. Ba bất biến agile (`agile_findings`) là luật của riêng plugin, Orbit
chưa có: «đồ thị tiến» là các cạnh `next` và `pass`.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import re
import sys
from pathlib import Path

DEFAULT_TEMPLATE = Path(__file__).resolve().parent.parent / "hosts" / "orbit" / "sprint-agile.workflow.json"

# --- hằng chép từ Orbit (dòng 11-19 của workflow-store.mjs) ---
PROJECT_ID = re.compile(r"p-[a-f0-9]{16}")
WORKFLOW_ID = re.compile(r"wf-[a-f0-9]{16}")
NODE_ID = re.compile(r"[a-z][a-z0-9_-]{0,31}")
WORK_KINDS = ("research", "plan", "execute", "review")
EDGE_KINDS = ("next", "pass", "fail", "exhausted")
DOC_KEYS = ("schema_version", "workflow_id", "rev", "name", "project_id", "agile", "max_fix_rounds", "entry", "nodes", "edges")
NODE_KEYS = ("id", "kind", "title", "x", "y")
WORK_KEYS = NODE_KEYS + ("vendor", "tier", "protocol", "access", "cwd", "verify_argv", "plan_refs", "risk")
SCRIPT_EXTENSIONS = {"node": (".js", ".cjs", ".mjs"), "python": (".py",), "powershell": (".ps1",), "pwsh": (".ps1",)}
_UNSAFE_LINE = re.compile("[\x00-\x1f\x7f\u0085\u2028\u2029]")
_WIN = sys.platform == "win32"


# --------------------------------------------------------------------------------------------------
# Bản chép luật lược đồ
# --------------------------------------------------------------------------------------------------


class _Invalid(Exception):
    def __init__(self, reason, node=None):
        super().__init__(reason)
        self.reason = reason
        self.node = node


def _invalid(reason, node=None):
    raise _Invalid(reason, node)


def _is_obj(value):
    return isinstance(value, dict)


def _is_str(value):
    return isinstance(value, str)


def _is_num(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def _is_int(value):
    if isinstance(value, bool):
        return False
    return isinstance(value, int) or (isinstance(value, float) and math.isfinite(value) and value.is_integer())


def _ulen(value):
    """Độ dài tính theo đơn vị UTF-16, như `.length` của JavaScript."""
    return len(value.encode("utf-16-le", "surrogatepass")) // 2


def _known_keys(value, keys):
    return all(key in keys for key in value)


def _label(value):
    return _is_str(value) and 0 < _ulen(value) <= 200


def _revision(value):
    return _is_int(value) and 0 < value <= 2**53 - 1


def _matches(pattern, value):
    return _is_str(value) and pattern.fullmatch(value) is not None


def _safe_line(value):
    return _is_str(value) and len(value) > 0 and _UNSAFE_LINE.search(value) is None


def _local_path(value):
    return _safe_line(value) and _ulen(value) <= 4096 and not re.match(r"[\\/]{2}", value)


def _is_abs(value):
    """Như `path.isAbsolute` của Node trên máy đang chạy."""
    if _WIN:
        return re.match(r"([\\/]|[A-Za-z]:[\\/])", value) is not None
    return value.startswith("/")


def _extname(value):
    base = re.split(r"[\\/]" if _WIN else r"/", value)[-1]
    index = base.rfind(".")
    return base[index:] if index > 0 else ""


def _valid_argv(argv):
    if not isinstance(argv, list) or len(argv) < 2 or len(argv) > 64 or not all(_safe_line(a) for a in argv):
        return False
    if _ulen(" ".join(argv)) > 2000:
        return False
    exe, args = argv[0], argv[1:]
    if exe not in SCRIPT_EXTENSIONS:
        return False
    shell = exe in ("powershell", "pwsh")
    if shell and (len(args) < 2 or args[0] != "-NoProfile" or args[1] != "-File"):
        return False
    index = 2 if shell else 0
    if index >= len(args):
        return False
    script = args[index]
    return (
        _local_path(script)
        and not script.startswith("-")
        and (re.match(r"[A-Za-z]:", script) is None or _is_abs(script))
        and _extname(script).lower() in SCRIPT_EXTENSIONS[exe]
    )


def _valid_work_fields(node):
    if node.get("vendor") not in ("claude", "codex", "agy") or node.get("protocol") not in ("print", "acp"):
        return False
    if node.get("access") not in ("read", "edit", "workspace"):
        return False
    cwd = node.get("cwd")
    if not (_local_path(cwd) and _is_abs(cwd)):
        return False
    if "tier" not in node:
        return False
    tier = node["tier"]
    if tier is not None and not (_is_int(tier) and 1 <= tier <= (5 if node.get("kind") == "review" else 4)):
        return False
    if "risk" in node and not isinstance(node["risk"], bool):
        return False
    refs = node.get("plan_refs")
    if not isinstance(refs, list) or len(refs) > 31:
        return False
    if not all(_safe_line(ref) and _ulen(ref) <= 4096 for ref in refs):
        return False
    return _valid_argv(node.get("verify_argv"))


def _has_cycle(node_id, outgoing, active, done):
    if node_id in active:
        return True
    if node_id in done:
        return False
    active.add(node_id)
    for edge in outgoing[node_id]:
        if edge["on"] != "fail" and _has_cycle(edge["to"], outgoing, active, done):
            return True
    active.discard(node_id)
    done.add(node_id)
    return False


def _reachable(start, outgoing, stop_at=lambda _i: False):
    visited = set()
    pending = [start]
    while pending:
        node_id = pending.pop()
        if node_id in visited or stop_at(node_id):
            continue
        visited.add(node_id)
        for edge in outgoing[node_id]:
            pending.append(edge["to"])
    return visited


def _validate(doc):
    if not _is_obj(doc) or not (_is_int(doc.get("schema_version")) and doc["schema_version"] == 1):
        _invalid("workflow_schema_unsupported")
    project_id = doc.get("project_id")
    if (
        not _known_keys(doc, DOC_KEYS)
        or not _label(doc.get("name"))
        or not isinstance(doc.get("agile"), bool)
        or (project_id is not None and not _matches(PROJECT_ID, project_id))
        or ("workflow_id" in doc and not _matches(WORKFLOW_ID, doc["workflow_id"]))
        or ("rev" in doc and not _revision(doc["rev"]))
    ):
        _invalid("workflow_node_field")
    node_list = doc.get("nodes")
    if not isinstance(node_list, list) or len(node_list) < 2 or len(node_list) > 16:
        _invalid("workflow_size")
    if not isinstance(doc.get("edges"), list):
        _invalid("workflow_node_field")

    nodes = {}
    for node in node_list:
        if not _is_obj(node):
            _invalid("workflow_node_field")
        node_id = node["id"] if _matches(NODE_ID, node.get("id")) else None
        kind = node.get("kind")
        work = _is_str(kind) and kind in WORK_KINDS
        if not work and not (_is_str(kind) and kind in ("governor", "end")):
            _invalid("workflow_kind_unknown", node_id)
        if (
            node_id is None
            or node_id in nodes
            or not _label(node.get("title"))
            or not _is_num(node.get("x"))
            or not _is_num(node.get("y"))
            or not _known_keys(node, WORK_KEYS if work else NODE_KEYS)
            or (work and not _valid_work_fields(node))
        ):
            _invalid("workflow_node_field", node_id)
        nodes[node_id] = node
    if not any(n["kind"] in WORK_KINDS for n in nodes.values()):
        _invalid("workflow_size")
    entry = doc.get("entry")
    if not (_is_str(entry) and entry in nodes):
        _invalid("workflow_entry_invalid")

    outgoing = {node_id: [] for node_id in nodes}
    for edge in doc["edges"]:
        if not _is_obj(edge) or not _known_keys(edge, ("from", "to", "on")):
            _invalid("workflow_node_field")
        src, dst = edge.get("from"), edge.get("to")
        src_known = _is_str(src) and src in nodes
        if not (_is_str(edge.get("on")) and edge["on"] in EDGE_KINDS):
            _invalid("workflow_kind_unknown", src if src_known else None)
        if not src_known or not (_is_str(dst) and dst in nodes):
            _invalid("workflow_edge_unknown_node", src if src_known else None)
        outgoing[src].append(edge)
        if edge["on"] == "fail" and nodes[dst]["kind"] not in ("execute", "governor"):
            _invalid("workflow_fail_target_invalid", src)
        if edge["on"] != "fail" and dst == entry:
            _invalid("workflow_entry_invalid", entry)
        if edge["on"] != "fail" and nodes[dst].get("risk") and nodes[src]["kind"] != "governor":
            _invalid("workflow_risk_ungoverned", dst)

    done = set()
    rounds = doc.get("max_fix_rounds")
    for node_id, node in nodes.items():
        edges = outgoing[node_id]
        if node["kind"] == "execute" and any(e["on"] in ("pass", "fail") for e in edges):
            _invalid("workflow_execute_self_sign", node_id)
        if any(e["on"] == "fail" for e in edges) and (
            not _is_int(rounds)
            or rounds < 1
            or rounds > 5
            or not any(e["on"] == "exhausted" and nodes[e["to"]]["kind"] in ("end", "governor") for e in edges)
        ):
            _invalid("workflow_fix_cap_missing", node_id)
        if _has_cycle(node_id, outgoing, set(), done):
            _invalid("workflow_cycle", node_id)
    if len(_reachable(entry, outgoing)) != len(nodes):
        _invalid("workflow_entry_invalid", entry)
    for node_id, node in nodes.items():
        if node["kind"] != "execute":
            continue
        unchecked = _reachable(node_id, outgoing, lambda nxt: nodes[nxt]["kind"] in ("governor", "review"))
        if any(nodes[nxt]["kind"] == "end" for nxt in unchecked):
            _invalid("workflow_execute_self_sign", node_id)
    return nodes, outgoing


def validate_schema(doc):
    """Trả (mã, nút) của lỗi lược đồ ĐẦU TIÊN như `validateWorkflow` của Orbit, hoặc (None, None) khi hợp lệ."""
    try:
        _validate(doc)
    except _Invalid as error:
        return error.reason, error.node
    return None, None


# --------------------------------------------------------------------------------------------------
# Ba bất biến agile (luật riêng của plugin; chỉ chạy khi lược đồ hợp lệ)
# --------------------------------------------------------------------------------------------------

_FORWARD = ("next", "pass")
_NOT_FAIL = ("next", "pass", "exhausted")
_EVERY = EDGE_KINDS


def _walk(start, outgoing, edge_ok, blocked=lambda _i: False):
    seen = set()
    pending = [start]
    while pending:
        node_id = pending.pop()
        if node_id in seen or blocked(node_id):
            continue
        seen.add(node_id)
        for edge in outgoing[node_id]:
            if edge_ok(edge):
                pending.append(edge["to"])
    return seen


def _forward(start, outgoing):
    return _walk(start, outgoing, lambda e: e["on"] in _FORWARD)


def _final_gates(nodes, outgoing):
    """Cổng cuối: `governor` tới được từ một `execute` trên đồ thị tiến và từ nó còn tới nút làm việc."""
    gates = set()
    for node_id, node in nodes.items():
        if node["kind"] != "execute":
            continue
        for gate in _forward(node_id, outgoing):
            if nodes[gate]["kind"] != "governor":
                continue
            if any(nodes[n]["kind"] in WORK_KINDS for n in _forward(gate, outgoing) - {gate}):
                gates.add(gate)
    return gates


def _gate1_findings(doc, nodes, outgoing):
    found = []
    entry = doc["entry"]
    reached = _walk(entry, outgoing, lambda e: e["on"] in _NOT_FAIL, lambda i: nodes[i]["kind"] == "governor")
    for node_id in nodes:
        if node_id in reached and nodes[node_id]["kind"] == "execute":
            found.append(("agile-gate1-missing", node_id))
    for src, edges in outgoing.items():
        for edge in edges:
            target = edge["to"]
            if nodes[target]["kind"] != "execute":
                continue
            if edge["on"] == "fail" and not (nodes[src]["kind"] == "review" and src in _forward(target, outgoing)):
                found.append(("agile-gate1-missing", target))
            if nodes[src]["kind"] == "governor" and edge["on"] != "pass":
                found.append(("agile-gate1-missing", target))
    return found


def _review_findings(doc, nodes, outgoing):
    found = []
    code = "agile-review-loop-missing"
    executes = [i for i, n in nodes.items() if n["kind"] == "execute"]
    for execute in executes:
        for review in _forward(execute, outgoing):
            if nodes[review]["kind"] != "review":
                continue
            edges = outgoing[review]
            has_fail = any(e["on"] == "fail" and e["to"] == execute for e in edges)
            has_cap = any(e["on"] == "exhausted" and nodes[e["to"]]["kind"] == "governor" for e in edges)
            if not (has_fail and has_cap):
                found.append((code, review))
    finals = _final_gates(nodes, outgoing)
    if finals:

        def strong(node_id):
            node = nodes[node_id]
            return node["kind"] == "review" and _is_int(node.get("tier")) and node["tier"] >= 4

        for execute in executes:
            if _walk(execute, outgoing, lambda e: e["on"] in _FORWARD, strong) & finals:
                found.append((code, None))
                break
    rounds = doc.get("max_fix_rounds")
    if not _is_int(rounds) or rounds > 3:
        found.append((code, None))
    return found


def _gate2_findings(doc, nodes, outgoing):
    code = "agile-gate2-merge-unguarded"
    finals = _final_gates(nodes, outgoing)
    if not finals:
        return [(code, None)]
    found = []
    for gate in sorted(finals):
        if not any(e["on"] == "pass" for e in outgoing[gate]):
            found.append((code, gate))
            continue
        closing = {n for n in _forward(gate, outgoing) - {gate} if nodes[n]["kind"] in WORK_KINDS}
        seen = _walk(doc["entry"], outgoing, lambda e, g=gate: not (e["from"] == g and e["on"] == "pass"))
        if closing & seen:
            found.append((code, gate))
    return found


def agile_findings(doc):
    """Danh sách (mã agile, nút hoặc None) của ba bất biến; giả định lược đồ đã hợp lệ."""
    nodes = {n["id"]: n for n in doc["nodes"]}
    outgoing = {node_id: [] for node_id in nodes}
    for edge in doc["edges"]:
        outgoing[edge["from"]].append(edge)
    found = _gate1_findings(doc, nodes, outgoing) + _review_findings(doc, nodes, outgoing) + _gate2_findings(doc, nodes, outgoing)
    unique = []
    for item in found:
        if item not in unique:
            unique.append(item)
    return unique


_AGILE_TEXT = {
    "agile-gate1-missing": "có đường tới nút Thi công không đi qua Cổng 1 hoặc cổng vào Thi công không phải cạnh Đạt",
    "agile-review-loop-missing": "vòng sửa và soát nghiệp vụ không đủ: thiếu cạnh Không đạt về Thi công, cạnh Hết vòng về cổng, "
    "bước soát Tier 4, hoặc trần vòng sửa lớn hơn 3",
    "agile-gate2-merge-unguarded": "bước đóng sprint có thể tới được mà không qua cạnh Đạt của Cổng 2",
}
_SCHEMA_TEXT = "Orbit sẽ từ chối tài liệu này (lược đồ Workflow)"


# --------------------------------------------------------------------------------------------------
# Vào ra
# --------------------------------------------------------------------------------------------------


def _emit(stream, text):
    stream.buffer.write(text.encode("utf-8", "backslashreplace"))
    stream.buffer.flush()


def _fail(message):
    _emit(sys.stderr, f"orbit_workflow: {message}\n")
    return 2


def _read_doc(path):
    try:
        text = Path(path).read_bytes().decode("utf-8-sig")
    except (OSError, UnicodeDecodeError) as error:
        raise ValueError(f"không đọc được {path}: {error.__class__.__name__}") from None
    try:
        return json.loads(text)
    except (ValueError, RecursionError):
        raise ValueError(f"{path} không phải JSON") from None


def _lines(doc, with_agile):
    code, node = validate_schema(doc)
    if code:
        return [f"{code}: {node or '-'} {_SCHEMA_TEXT}"]
    if not with_agile:
        return []
    return [f"{c}: {n or '-'} {_AGILE_TEXT[c]}" for c, n in agile_findings(doc)]


def cmd_check(args):
    try:
        doc = _read_doc(args.file)
    except ValueError as error:
        return _fail(str(error))
    try:
        lines = _lines(doc, not args.no_agile)
    except RecursionError:
        return _fail(f"{args.file} lồng quá sâu")
    if lines:
        _emit(sys.stdout, "\n".join(lines) + "\n")
        return 1
    return 0


def _verify_argv(script):
    ext = _extname(script).lower()
    if ext == ".py":
        return ["python", script]
    if ext in (".js", ".cjs", ".mjs"):
        return ["node", script]
    if ext == ".ps1":
        return ["powershell", "-NoProfile", "-File", script]
    raise ValueError("--verify phải có đuôi .py, .js, .cjs, .mjs hoặc .ps1")


def _check_args(args):
    cwd = args.cwd
    if not _local_path(cwd) or not _is_abs(cwd):
        raise ValueError("--cwd phải là đường tuyệt đối, một dòng, không ký tự điều khiển")
    cwd = os.path.normpath(cwd)
    if not os.path.isdir(cwd):
        raise ValueError("--cwd không phải thư mục có thật")
    script = args.verify
    if not _local_path(script) or script.startswith("-"):
        raise ValueError("--verify phải là một đường tương đối, một dòng, không ký tự điều khiển")
    if _is_abs(script) or os.path.isabs(script) or re.match(r"[A-Za-z]:", script):
        raise ValueError("--verify phải là đường tương đối so với --cwd")
    if ".." in re.split(r"[\\/]", script):
        raise ValueError("--verify không được chứa «..»")
    argv = _verify_argv(script)
    target = os.path.join(cwd, script)
    if not os.path.isfile(target):
        raise ValueError("--verify không trỏ tới tệp có thật dưới --cwd")
    real_cwd = os.path.normcase(os.path.realpath(cwd))
    real_target = os.path.normcase(os.path.realpath(target))
    if os.path.commonpath([real_cwd, real_target]) != real_cwd:
        raise ValueError("--verify thoát khỏi --cwd qua liên kết")
    if args.name is not None and not _label(args.name):
        raise ValueError("--name phải từ 1 tới 200 ký tự")
    if args.name is not None and not _safe_line(args.name):
        raise ValueError("--name không được chứa ký tự điều khiển")
    if args.project_id is not None and not _matches(PROJECT_ID, args.project_id):
        raise ValueError("--project-id phải có dạng p-<16 ký tự 0-9a-f>")
    return cwd, argv


def cmd_render(args):
    try:
        cwd, argv = _check_args(args)
        template_path = Path(args.template) if args.template else DEFAULT_TEMPLATE
        doc = _read_doc(template_path)
        if not _is_obj(doc) or not isinstance(doc.get("nodes"), list):
            raise ValueError("mẫu không đúng hình Workflow")
        for node in doc["nodes"]:
            if _is_obj(node) and node.get("kind") in WORK_KINDS:
                if node.get("cwd") == "{cwd}":
                    node["cwd"] = cwd
                if node.get("verify_argv") == ["{verify}"]:
                    node["verify_argv"] = list(argv)
        if args.name is not None:
            doc["name"] = args.name
        if args.project_id is not None:
            doc["project_id"] = args.project_id
        text = json.dumps(doc, ensure_ascii=False, indent=2) + "\n"
        if "{cwd}" in text or "{verify}" in text:
            raise ValueError("mẫu còn chỗ giữ «{cwd}» hoặc «{verify}» chưa thay")
        lines = _lines(doc, True)
        if lines:
            raise ValueError("tài liệu dựng ra không đạt:\n" + "\n".join(lines))
        if args.out:
            parent = Path(args.out).resolve().parent
            if not parent.is_dir():
                raise ValueError("thư mục của --out không có")
    except ValueError as error:
        return _fail(str(error))
    if args.out:
        try:
            Path(args.out).write_bytes(text.encode("utf-8"))
        except OSError as error:
            return _fail(f"không ghi được --out: {error.__class__.__name__}")
        return 0
    _emit(sys.stdout, text)
    return 0


def build_parser():
    parser = argparse.ArgumentParser(prog="orbit_workflow.py", description="Dựng và kiểm mẫu Workflow «Sprint agile» cho Orbit.")
    sub = parser.add_subparsers(dest="command", required=True)
    render = sub.add_parser("render", help="thay {cwd} và {verify} trong mẫu, kiểm, rồi in JSON")
    render.add_argument("--cwd", required=True, help="thư mục làm việc tuyệt đối của mọi nút làm việc")
    render.add_argument("--verify", required=True, help="script kiểm, đường tương đối so với --cwd (.py, .js, .cjs, .mjs, .ps1)")
    render.add_argument("--name", help="tên Workflow (mặc định lấy từ mẫu)")
    render.add_argument("--project-id", dest="project_id", help="mã dự án Orbit dạng p-<16 ký tự 0-9a-f>")
    render.add_argument("--template", help="tệp mẫu khác (mặc định: mẫu trong hosts/orbit)")
    render.add_argument("--out", help="ghi UTF-8 không BOM vào tệp này thay vì in ra stdout")
    render.set_defaults(func=cmd_render)
    check = sub.add_parser("check", help="kiểm một tài liệu Workflow đã dựng")
    check.add_argument("file", help="tệp JSON cần kiểm")
    check.add_argument("--no-agile", action="store_true", help="chỉ kiểm lược đồ, bỏ ba bất biến agile")
    check.set_defaults(func=cmd_check)
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
