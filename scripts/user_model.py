#!/usr/bin/env python3
"""User model scope (SPR-40 / RQ-156): the user's own words name a model per role, and that overrides the tier model.

Usage: python user_model.py done --session-id <id>     (closes the scope of a session: everything goes back to the tier)

Trust model. The PreToolUse hook cannot tell a `model` the user asked for from one the agent filled in, so the agent alone can
never widen the tier. The ONLY writer of user words is the UserPromptSubmit hook (`tier_hook.on_user_prompt` -> `on_user_prompt`):
  - it reads the text the user typed, drops text that is not the user's own (`<pasted_content>`, `<system-reminder>`, prompts that
    start with a machine event tag) and records nothing in a child or bridge session (CHILD_ENV_VARS: their first prompt is written
    by another agent);
  - names are resolved to concrete model ids: a family name ("Fable") becomes the NEWEST id of that family in the explicit alias
    table (`tier_hook.model_aliases`), a version ("Opus 5.5") must be in the table, otherwise it is `unmappable` (never guessed);
  - `role=model` typed by the user (role in the role catalog) locks that role at once (source `user_explicit`).
The scope file (`<agile state dir>/user-model-<session>.json`) holds `candidates` (models the user named), `unmappable`, the
`map` role -> model (locks) and an optional `sprint` binding. An agent can only lock a role to a model in `candidates`
(`decide_role`, source `agent_declared`), and only in the root session; a child session reads locks with `scope=<scope_id>`.

Lifetime: a follow-up without a model name keeps the scope. A scope bound to an open sprint merges new names (corrections) and ends
when that sprint leaves the open statuses. An unbound scope is replaced by the next prompt that names a model (a new assignment
ends the old one). Cancel words ("về tier", "bỏ đè model") or `done` close it. A safety net drops a scope unused for STALE_SECONDS.
A broken or unreadable file is treated as no scope (tier).

What counts as the user's words: a model name counts only as an ASSIGNMENT — `role=model` with a known role, an assignment verb
before it ("dùng/cho/giao/để … Opus") or a work word after it ("Opus giám sát", "Sonnet làm") in the same clause, not negated and
not judged ("opus làm sai", "Fable đắt lắm" do not count). A prompt that carries a relay or machine tag ANYWHERE (`<task-notification>`,
`<cross-session-message>`, any `<name-with-hyphen …>`) is not the user's typing and is ignored whole.

Known limit (no sandbox on this machine): a determined agent can forge the scope file, or run this hook script with a fake
UserPromptSubmit event; the receipt records the source and the matched words, but that is NOT proof the user typed them. This design
stops mistakes and lazy shortcuts, not a deliberately hostile agent.
"""

from __future__ import annotations

import argparse
import re
import secrets
import sys
import time
import unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import agile_state as st  # noqa: E402

FAMILIES = ("fable", "opus", "sonnet", "haiku")
CHILD_ENV_VARS = ("CLAUDE_CODE_CHILD_SESSION", "OPCOS_BRIDGE_CALLEE", "OPCOS_BRIDGE_ORBIT_CHILD")
FALLBACK_REASONS = ("role_not_named", "no_reply")
STALE_SECONDS = 7 * 24 * 3600
QUOTE_CAP = 60
SCAN_CAP = 500
_FAM = "|".join(FAMILIES)
_EDGE_L = r"(?<![A-Za-z0-9-])"
_EDGE_R = r"(?![A-Za-z0-9])"
ID_RE = re.compile(_EDGE_L + rf"claude-({_FAM})-(\d+)(?:-(\d+))?" + _EDGE_R, re.IGNORECASE)
NAME_RE = re.compile(_EDGE_L + rf"({_FAM})(?:[ \t]*(\d+)(?:[.,](\d+))?)?" + _EDGE_R, re.IGNORECASE)
EXPLICIT_RE = re.compile(_EDGE_L + rf"([a-z][a-z0-9-]*)[ \t]*=[ \t]*(?:claude-)?({_FAM})(?:[ \t-]*(\d+)(?:[.,-](\d+))?)?" + _EDGE_R, re.IGNORECASE)
PROMPT_CAP = 20000
# A prompt that starts with ANY tag is machine text (events, notifications, relayed messages), never the user's typing.
MACHINE_START_RE = re.compile(r"<[A-Za-z][\w-]*(?=[\s>/])")
# A negation right before a model name (same clause) means "not this model": the name is not a candidate.
NEGATION_RE = re.compile(r"(?:^|\s)(đừng|không|chớ|trừ|ngoại\s+trừ|thay\s+vì|bỏ|don'?t|do\s+not|not|never|no|without|except|instead\s+of)"
                         r"(?:\s+[^\s,.;:!?]+){0,2}\s*$", re.IGNORECASE)
OPEN_BLOCK_RE = re.compile(r"<(pasted_content|system-reminder)\b", re.IGNORECASE)
CANCEL_RE = re.compile(r"(về\s+tier|bỏ\s+đè(\s+model)?|h(?:ủy|uỷ)\s+đè(\s+model)?|reset\s+model|back\s+to\s+tier)", re.IGNORECASE)
QUESTION_RE = re.compile(r"(?:^|\s)(sao|tại\s+sao|vì\s+sao|có\s+phải|liệu|why|is\s+it)(?![^\W\d_])", re.IGNORECASE)
# Relay / machine tags anywhere in the prompt (after pasted and system blocks are removed): the prompt is not the user's typing.
RELAY_TAG_RE = re.compile(r"<[A-Za-z][A-Za-z0-9]*-[A-Za-z0-9-]*(?=[\s>/])")
CLAUSE_SPLIT = ",.;:!?\n"
_W = r"[^\s,.;:!?]+"
ASSIGN_BEFORE_RE = re.compile(r"(?:^|\s)(dùng|cho|giao|để|nhờ|gọi|chọn|chạy|sang|bằng|use|using|assign|with|run|pick|let)"
                              rf"(?:\s+{_W})?\s*$", re.IGNORECASE)
WORK_AFTER_RE = re.compile(rf"\s*(?:{_W}\s+)?(làm|thực\s+hiện|review|rà|soát|giám\s+sát|chốt|duyệt|kiểm|tra\s+cứu|nghiên\s+cứu|code|"
                           r"implement|triển\s+khai|phân\s+tích|test|thử|điều\s+phối|lập\s+kế\s+hoạch|thiết\s+kế|research|check|plan|lead)"
                           r"(?![^\W\d_])", re.IGNORECASE)
JUDGED_RE = re.compile(r"(?:^|\s)(sai|hỏng|tệ|kém|dở|chậm|đắt|rẻ|hôm\s+qua|lúc\s+nãy|vừa\s+rồi|wrong|bad|failed|broke|yesterday)"
                       r"(?![^\W\d_])", re.IGNORECASE)
FOREIGN_RE = re.compile(_EDGE_L + r"(gpt[-\s]?\d[\w.]*|gemini(?:[-\s]?\d[\w.]*)?|llama[-\s]?\d[\w.]*|mistral|grok(?:[-\s]?\d[\w.]*)?|"
                        r"deepseek[\w.-]*|qwen[\w.-]*)" + _EDGE_R, re.IGNORECASE)
MENTION_RE = re.compile(r"(fable|opus|sonnet|haiku|claude-|gpt|gemini|llama|mistral|grok|deepseek|qwen|tier|đè|reset\s+model)", re.IGNORECASE)
LAST_PROBLEM = None  # set by `_alive` when a scope could not be checked (read by tier_hook as a warning)


def _now() -> float:
    return time.time()


def is_child(env) -> bool:
    return any(str(env.get(var) or "").strip() not in ("", "0") for var in CHILD_ENV_VARS)


def clean_prompt(text) -> str:
    """The user's own text: machine events dropped whole, pasted and system blocks removed (an unclosed block drops the rest)."""
    if not isinstance(text, str):
        return ""
    text = unicodedata.normalize("NFC", text[:PROMPT_CAP])
    if MACHINE_START_RE.match(text.lstrip("\ufeff \t\r\n")):
        return ""
    low, out, i = text.lower(), [], 0
    while True:  # linear scan (no backtracking regex over the whole prompt)
        found = OPEN_BLOCK_RE.search(text, i)
        if not found:
            out.append(text[i:])
            break
        out.append(text[i:found.start()])
        end = low.find(f"</{found.group(1).lower()}", found.end())
        close = text.find(">", end) if end >= 0 else -1
        if close < 0:
            break
        out.append(" ")
        i = close + 1
    cleaned = "".join(out)
    return "" if RELAY_TAG_RE.search(cleaned) else cleaned


def might_mention(text) -> bool:
    """Cheap pre-check before any file or catalog work: could this prompt name a model or cancel a scope?"""
    return isinstance(text, str) and bool(MENTION_RE.search(text[:PROMPT_CAP]))


def _clause(text: str, start: int, end: int) -> tuple:
    """(clause start, clause end) around [start, end)."""
    left = max((text.rfind(ch, 0, start) for ch in CLAUSE_SPLIT), default=-1) + 1
    rights = [i for i in (text.find(ch, end) for ch in CLAUSE_SPLIT) if i >= 0]
    return left, (min(rights) if rights else len(text))


def is_cancel(text: str) -> bool:
    """A cancel word as an instruction, not inside a question ("sao nó lại về tier vậy?" does not cancel)."""
    text = unicodedata.normalize("NFC", text or "")
    for m in CANCEL_RE.finditer(text):
        left, right = _clause(text, m.start(), m.end())
        if right < len(text) and text[right] == "?":
            continue
        if QUESTION_RE.search(text[left:right]):
            continue
        return True
    return False


def _assigned(text: str, start: int, end: int) -> bool:
    """The name at [start, end) is handed work: verb before or work word after in the same clause, and not judged."""
    left, right = _clause(text, start, end)
    if JUDGED_RE.search(text[end:right]) or JUDGED_RE.search(text[left:start]):
        return False
    return bool(ASSIGN_BEFORE_RE.search(text[left:start]) or WORK_AFTER_RE.match(text[end:right]))


def _version(model_id: str, family: str):
    found = re.fullmatch(rf"claude-{family}-(\d+)(?:-(\d+))?", model_id)
    return (int(found.group(1)), int(found.group(2) or 0)) if found else None


def resolve(family: str, major, minor, aliases: dict) -> dict:
    """{family, id, alias}; alias None = unmappable. No version -> newest id of the family in the table."""
    family = family.lower()
    known = sorted(((v, k) for k in aliases if (v := _version(k, family))), reverse=True)
    if major is None:
        if known:
            return {"family": family, "id": known[0][1], "alias": aliases[known[0][1]]}
        return {"family": family, "id": f"claude-{family}", "alias": None}
    if minor is None:
        same = [k for v, k in known if v[0] == int(major)]
        if same:
            return {"family": family, "id": same[0], "alias": aliases[same[0]]}
        return {"family": family, "id": f"claude-{family}-{int(major)}", "alias": None}
    model_id = f"claude-{family}-{int(major)}-{int(minor)}"
    return {"family": family, "id": model_id, "alias": aliases.get(model_id)}


POST_NEGATION_RE = re.compile(r"\s*(?:thì\s+|là\s+)?(?:không|đừng|chớ)(?![^\W\d_])", re.IGNORECASE)


def _negated(text: str, start: int, end: int) -> bool:
    """A negation in the same clause right before the name ("đừng dùng opus") or right after it ("opus thì không dùng")."""
    clause = re.split(r"[,.;:!?\n]", text[max(0, start - 40):start])[-1]
    return bool(NEGATION_RE.search(clause) or POST_NEGATION_RE.match(text, end))


def detect(text: str, aliases: dict, roles=()) -> dict:
    """{candidates, unmappable, negated, explicit {role: model}, unknown_roles, foreign, quote}.
    `roles` = role names allowed in `role=model` (another name is reported in `unknown_roles`, its model is not a candidate).
    A bare name counts only when it is handed work (`_assigned`). The quote holds ONLY the matched words, never the text around
    them (that text may hold a secret)."""
    text = text or ""
    found: list = []
    spans: list = []
    words: list = []
    explicit: dict = {}
    negated: list = []
    unknown: list = []
    for m in EXPLICIT_RE.finditer(text):
        role = m.group(1).lower()
        model = resolve(m.group(2), m.group(3), m.group(4), aliases)
        spans.append(m.span())
        if role not in roles:
            unknown.append(st.safe_text(role, cap=40))
            continue
        if _negated(text, m.start(), m.end()):
            negated.append(model)
            continue
        found.append(model)
        words.append(m.group(0))
        if model["alias"]:
            explicit[role] = model
    for regex in (ID_RE, NAME_RE):
        for m in regex.finditer(text):
            if any(a <= m.start() < b for a, b in spans):
                continue
            spans.append(m.span())
            model = resolve(m.group(1), m.group(2), m.group(3), aliases)
            if _negated(text, m.start(), m.end()):
                negated.append(model)
                continue
            if not _assigned(text, m.start(), m.end()):
                continue
            found.append(model)
            words.append(m.group(0))
    foreign = [st.safe_text(m.group(0), cap=40) for m in FOREIGN_RE.finditer(text) if _assigned(text, m.start(), m.end())]
    candidates, unmappable, seen = [], [], set()
    for model in found:
        if model["id"] in seen:
            continue
        seen.add(model["id"])
        (candidates if model["alias"] else unmappable).append(model)
    negated = [m for m in negated if m["id"] not in seen]
    quote = st.safe_text(", ".join(words), cap=QUOTE_CAP) if words else None
    return {"candidates": candidates, "unmappable": unmappable, "negated": negated, "explicit": explicit,
            "unknown_roles": unknown, "foreign": foreign, "quote": quote}


# --- scope file -------------------------------------------------------------------------------------------------------


def scope_path(session_id) -> Path | None:
    sid = st.sanitize_session_id(session_id)
    return st.state_dir() / f"user-model-{sid}.json" if sid else None


def _valid(data) -> bool:
    return (isinstance(data, dict) and data.get("schema") == 1 and isinstance(data.get("scope_id"), str)
            and isinstance(data.get("candidates"), list) and isinstance(data.get("map"), dict))


def _alive(data: dict, path: Path) -> bool:
    """False when stale or when its bound sprint is no longer open (the file is removed: the scope is over). When the sprint
    cannot be checked the file is KEPT, this call uses the tier, and LAST_PROBLEM says why (a warning, never silent)."""
    global LAST_PROBLEM
    try:
        stale = _now() - float(data.get("updated_ts") or 0) > STALE_SECONDS
    except (TypeError, ValueError):
        stale = True
    sprint = data.get("sprint")
    closed = False
    if not stale and sprint:
        try:
            found = st.open_sprints(data.get("sprint_root") or "")
        except Exception as exc:  # noqa: BLE001
            LAST_PROBLEM = (f"tier hook: sprint check unreadable for user model scope {data.get('scope_id')} "
                            f"({type(exc).__name__}); scope kept, tier model used for this call")
            return False
        closed = sprint not in {s["sprint"] for s in found.get("sprints", [])}
    if stale or closed:
        try:
            path.unlink()
        except OSError:
            pass
        return False
    return True


def load_scope(session_id) -> dict | None:
    path = scope_path(session_id)
    if path is None:
        return None
    data, _problem = st.read_json(path)
    if not _valid(data) or not _alive(data, path):
        return None
    return data


def find_scope(scope_id) -> dict | None:
    """The live scope with this id (child sessions declare it with `scope=`)."""
    if not isinstance(scope_id, str) or not re.fullmatch(r"um-[0-9a-f]{8}", scope_id):
        return None
    try:
        files = sorted(st.state_dir().glob("user-model-*.json"))[:SCAN_CAP]
    except OSError:
        return None
    for path in files:
        data, _problem = st.read_json(path)
        if _valid(data) and data["scope_id"] == scope_id:
            return data if _alive(data, path) else None
    return None


def save_scope(scope: dict) -> str | None:
    path = scope_path(scope.get("session_id"))
    if path is None:
        return "no session id"
    scope["updated_ts"] = _now()
    try:
        st.write_json_atomic(path, scope)
        return None
    except OSError as exc:
        return type(exc).__name__


def close_scope(session_id) -> bool:
    path = scope_path(session_id)
    try:
        if path is not None and path.exists():
            path.unlink()
            return True
    except OSError:
        pass
    return False


def _lock(model: dict, source: str, quote) -> dict:
    return {"alias": model["alias"], "id": model["id"], "source": source, "quote": quote}


def _notes(found: dict) -> list:
    out = []
    if found.get("unknown_roles"):
        out.append(f"Tên vai không có trong danh mục vai (không ghi): {', '.join(found['unknown_roles'])} — hỏi lại người dùng.")
    if found.get("foreign"):
        out.append(f"Model ngoài Claude: {', '.join(found['foreign'])} — công cụ Agent không chạy được; hỏi lại người dùng "
                   "(gọi chéo hãng khác chỉ qua cầu OpcOS khi người dùng giao).")
    return out


def _context(scope: dict, notes=()) -> str:
    return " ".join([_context_main(scope), *notes])


def _context_main(scope: dict) -> str:
    named = ", ".join(f"{m['family']} = {m['id']} (alias {m['alias']})" for m in scope["candidates"]) or "không có model dùng được"
    bad = ", ".join(m["id"] for m in scope.get("unmappable", []))
    locks = ", ".join(f"{r}→{v['alias']}" for r, v in sorted(scope["map"].items()))
    parts = [f"agent-agile-team: người dùng nêu model — {named}."]
    if bad:
        parts.append(f"Không có trong bảng model của máy: {bad} → hỏi lại người dùng, không gọi subagent bằng model khác.")
    neg = ", ".join(f"{m['family']} ({m['id']})" for m in scope.get("negated", []))
    if neg:
        parts.append(f"Người dùng loại (câu phủ định): {neg} — không dùng.")
    parts.append(f"Phạm vi model {scope['scope_id']}" + (f", đã khoá: {locks}" if locks else "") + ".")
    parts.append("Trước khi giao việc: nhắc lại toàn bộ vai → model → số bản và chờ người dùng xác nhận một lần; "
                 "chưa rõ vai, model hay số bản thì hỏi (đề xuất bản mới nhất).")
    parts.append(f"Khi agile BẬT, khai ở dòng đầu brief: [AAT role=<vai> model=<alias>] (chạy sprint thêm sprint=SPR-NN; "
                 f"phiên con thêm scope={scope['scope_id']}); người dùng không phản hồi thì [AAT role=<vai> model=tier reason=no_reply].")
    return " ".join(parts)


def _out(text: str) -> dict:
    return {"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": text}}


def on_user_prompt(payload: dict, env, aliases: dict, roles) -> dict | None:
    """Record the models the user named. Returns the hook output or None. Never raises on bad input; never blocks."""
    if is_child(env):
        return None
    sid = payload.get("session_id") if isinstance(payload.get("session_id"), str) else None
    if not sid:
        return None
    text = clean_prompt(payload.get("prompt"))
    if not text.strip():
        return None
    if is_cancel(text):
        if close_scope(sid):
            return _out("agent-agile-team: người dùng huỷ đè model; mọi vai về model theo tier.")
        return None
    found = detect(text, aliases, roles)
    notes = _notes(found)
    if not (found["candidates"] or found["unmappable"]):
        return _out("agent-agile-team: " + " ".join(notes)) if notes else None
    scope = load_scope(sid)
    if scope and scope.get("sprint"):
        # bound to an open sprint: the scope lives until the sprint closes and its locks stay; the models the agent may
        # still lock come from the user's LATEST words only (a model the user dropped is no longer a candidate)
        scope.update(candidates=found["candidates"], unmappable=found["unmappable"], negated=found["negated"], quote=found["quote"])
    else:
        scope = {"schema": 1, "scope_id": f"um-{secrets.token_hex(4)}", "session_id": sid, "created_ts": _now(),
                 "candidates": found["candidates"], "unmappable": found["unmappable"], "negated": found["negated"],
                 "map": {}, "quote": found["quote"], "sprint": None, "sprint_root": None, "fallback_warned": []}
    for role, model in found["explicit"].items():
        scope["map"][role] = _lock(model, "user_explicit", found["quote"])
    save_scope(scope)
    return _out(_context(scope, notes))


# --- PreToolUse decision ------------------------------------------------------------------------------------------------


def _alias_of(declared, aliases: dict):
    if not isinstance(declared, str) or not declared.strip():
        return None
    value = declared.strip().lower()
    return aliases.get(value, value)


def _family(alias: str, aliases: dict):
    for model_id, value in aliases.items():
        if value == alias:
            for fam in FAMILIES:
                if model_id.startswith(f"claude-{fam}-"):
                    return fam
    return alias if alias in FAMILIES else None


def decide_role(scope: dict, role: str, declared, reason, child: bool, aliases: dict) -> dict:
    """{"action": "allow", "alias", "source"} | {"action": "deny", "code", "message"} | {"action": "tier", "warn"}."""
    quote = scope.get("quote")
    lock = scope["map"].get(role)
    said = f"người dùng gõ «{quote}»" if quote else "người dùng đã nêu model"
    names = ", ".join(m["id"] for m in scope["candidates"]) or "—"
    alias = _alias_of(declared, aliases)
    if alias == "tier":
        if reason not in FALLBACK_REASONS:
            return {"action": "deny", "code": "role_tag_malformed",
                    "message": f"model=tier needs reason={'|'.join(FALLBACK_REASONS)}"}
        if lock:
            return {"action": "deny", "code": "user_model_locked",
                    "message": f"role {role} is locked to {lock['id']} by the user's words ({said}); it cannot fall back to the tier"}
        warned = scope.setdefault("fallback_warned", [])
        warn = None
        if role not in warned:
            warned.append(role)
            warn = f"tier hook: role {role} runs the tier model although the user named models ({names}); reason {reason}"
            if not child:
                save_scope(scope)
        return {"action": "tier", "warn": warn}
    if lock:
        if alias in (None, lock["alias"]):
            return {"action": "allow", "alias": lock["alias"], "source": "locked"}
        return {"action": "deny", "code": "user_model_mismatch",
                "message": f"role {role} is locked to {lock['id']} ({said}); the call asked for {alias}. Ask the user before changing it"}
    if child:
        return {"action": "deny", "code": "user_scope_role_unassigned",
                "message": f"role {role} has no model locked in scope {scope['scope_id']} ({said}); go back to the root session and ask the user"}
    unmappable = scope.get("unmappable", [])
    if alias is None:
        if unmappable and not scope["candidates"]:
            return {"action": "deny", "code": "model_unmappable",
                    "message": f"the user named {', '.join(m['id'] for m in unmappable)} ({said}), which has no alias in the explicit table; ask the user, do not guess"}
        return {"action": "deny", "code": "user_model_unassigned",
                "message": f"{said} (models: {names}) but role {role} has no model yet. Ask the user which model this role uses; do not choose for them. "
                           f"Then declare it: [AAT role={role} model=<alias>]; no reply: [AAT role={role} model=tier reason=no_reply]"}
    for model in scope["candidates"]:
        if model["alias"] == alias:
            scope["map"][role] = _lock(model, "agent_declared", quote)
            save_scope(scope)
            return {"action": "allow", "alias": alias, "source": "agent_declared"}
    fam = _family(alias, aliases)
    bad = [m["id"] for m in unmappable if m["family"] == fam]
    if bad:
        return {"action": "deny", "code": "model_unmappable",
                "message": f"the user named {', '.join(bad)} ({said}), which has no alias in the explicit table; ask the user, do not guess"}
    return {"action": "deny", "code": "user_model_mismatch",
            "message": f"{alias} is not a model the user named ({said}; models: {names}). Ask the user"}


def bind_sprint(scope: dict, sprint: str, cwd: str) -> dict | None:
    """None when bound (or already bound to it), else a deny {"code", "message"}."""
    if scope.get("sprint") == sprint:
        return None
    if scope.get("sprint"):
        return {"code": "user_scope_sprint_mismatch", "message": f"scope {scope['scope_id']} is bound to {scope['sprint']}, not {sprint}"}
    try:
        found = st.open_sprints(cwd)
    except Exception:  # noqa: BLE001
        found = {}
    if sprint not in {s["sprint"] for s in found.get("sprints", [])} or not found.get("root"):
        return {"code": "user_scope_sprint_unknown", "message": f"sprint {sprint} is not an open sprint of this repository; not bound"}
    scope["sprint"], scope["sprint_root"] = sprint, str(found["root"])
    save_scope(scope)
    return None


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Close the user model scope of a session (everything goes back to the tier).")
    parser.add_argument("command", choices=["done"])
    parser.add_argument("--session-id", required=True)
    args = parser.parse_args(argv)
    closed = close_scope(args.session_id)
    print("closed" if closed else "no scope")
    return 0


if __name__ == "__main__":
    sys.exit(main())
