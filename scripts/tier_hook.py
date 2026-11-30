#!/usr/bin/env python3
"""Tier hook (ADR-008 #6-#8, RQ-435 L2a): PreToolUse on `Agent|Task`; forces the model of a Claude subagent by its role.

Usage: python tier_hook.py            (event JSON on stdin; output JSON on stdout; always exit 0)

MANDATORY TURN (definition): a turn is mandatory exactly when agile is ON for the event: the `always` switch of the repo or the
`session_id` of the event is switched on (`agile_state.load_state(...)["effective_on"]`, the same state the agile guard reads).
When agile is OFF the hook sleeps: no output, no receipt, exit 0. When the state cannot be read (corrupt file, unloadable layer) the
turn is NOT treated as mandatory: the hook passes with a warning (ADR-008 #8: hard block only on a mandatory turn).

Flow when agile is ON:
  1. `tool_input.subagent_type` (only the prefix `agent-agile-team:` is dropped; another plugin's prefix keeps the name outside the
     catalog) is looked up in the role catalog (`tier_resolve`). A name outside the catalog passes untouched (receipt `pass`).
     If the catalog cannot be loaded, only the nine core roles (CORE_ROLES, hard-coded here for exactly this case) are denied;
     any other agent passes with a warning.
  2. `tier_resolve.resolve(role, "claude")`: OpcOS mode reads the snapshot, standalone mode resolves from the user table.
  3. The resolved model id becomes the `model` of the Agent tool. The tool takes ALIASES: the id is mapped through an explicit table
     (BUILTIN_ALIASES, extended by the JSON object in `AGENT_AGILE_MODEL_ALIASES`; keys must look like model ids and values must be one
     of ALIAS_VALUES, a bad entry is ignored with a warning). An id outside it is `model_unmappable` and is denied, never guessed.
     `updatedInput` carries EVERY key of the old `tool_input` plus `model` (it replaces the whole input).
  3b. Role card (CO16): when the type is general-purpose, claude, Plan, Explore or empty, the role comes from the `[AAT role=<role>]`
     tag on the FIRST NON-EMPTY LINE of `tool_input.prompt` (case-insensitive; a tag elsewhere does not count; receipt `role_source` = `tag`;
     an agent file gives `agent`). A known role goes through steps 2-3 exactly like the agent of that role; `role=direct` passes with decision
     `pass_direct` (no model forced); an unknown role is denied `unknown_role`; no tag is denied `role_tag_required`; a first line that starts
     like a tag but is malformed is denied `role_tag_malformed`. With an unusable catalog every tag other than `role=direct` is denied.
  3c. User model scope (SPR-40, `user_model.py`): when the user's own words named models (recorded by this script on
     UserPromptSubmit, see `on_user_prompt`), the role runs the model the user gave it: a lock role -> model wins over the tier
     (receipt `model_source` locked|agent_declared); the agent may lock a role only to a model the user named
     (`[AAT role=<role> model=<alias>]` or `tool_input.model`), never another; no model for an unlocked role is denied
     `user_model_unassigned` (ask the user), a different model `user_model_mismatch`, `model=tier reason=no_reply|role_not_named`
     falls back to the tier for an unlocked role only (`tier_fallback`, warned). `sprint=SPR-NN` binds the scope to an open sprint;
     `scope=um-xxxxxxxx` lets a child session read the locks of the root scope, only when that scope is bound to a sprint and
     the child also declares the same `sprint=` (CO1: `user_scope_unbound`, `user_scope_sprint_mismatch`). No scope -> exactly the tier flow below
     (`model_source` = `tier`), whatever `tool_input.model` says.
  4. Any resolution error is a `deny`; the reason names the code and a way out (`/agent-agile-team:agile stop`, or fix the cause).

Receipt: one JSONL line per run, append, no prompt text and no secret. Place: `tier-receipts.jsonl` in the folder of the open sprint
the role tag DECLARES (`[AAT role=<role> sprint=SPR-NN]`, the sprint must be open in `agile_state.open_sprints`); no declared open
sprint -> `<repo root or cwd>/.tmp/tier-receipts.jsonl` with `sprint` null (never "the newest open sprint": RF1 of OpcOS SPR-102),
and only when `git check-ignore` (3 s timeout) confirms the file is ignored; an error or doubt means no write and a warning.
Fields: schema, ts, session_id, tool_use_id, sprint, role, tier, requested_model, actual_model (null on this PreToolUse line: the hook
does not see the real model yet), model_identity_status (`unverified` on this line), enforcement `hook`, resolver,
snapshot_revision, role_source agent|tag|null, decision allow|deny|pass|pass_direct, error_code, claude_code_version (from `claude_code_version` of the event or the env
`CLAUDE_CODE_VERSION` when it looks like a version, else null; never guessed), alias_table_source (`default` or `env`).
A write failure never breaks the turn; on a mandatory turn it adds a warning (`systemMessage`) for an allow or deny decision, once per
session_id (marker file in the temp folder, or `AGENT_AGILE_TIER_WARN_DIR`); never for a `pass`.

Real model (SubagentStop, same script): after an `allow` receipt is written, a pending note keyed by `tool_use_id` is kept in the temp
folder (`AGENT_AGILE_TIER_WARN_DIR` or the OS temp, sub-folder `agent-agile-tier-pending`). When the subagent stops, the hook reads
`<session>/subagents/agent-<id>.meta.json` (`toolUseId`) and the first real `message.model` of `agent-<id>.jsonl` (layout measured
30/11/2026, Claude Code desktop), then appends a second line next to the first: `event` `subagent_stop`, tool_use_id, agent_id,
requested_model, forced_model, actual_model, model_identity_status `verified` (the real id maps to the forced alias) | `mismatch` |
`unknown` (no model line: never guessed). No pending note, agile OFF or an incomplete event -> nothing written, no output.

Known trade-off: when the role catalog is unusable, roles that only inherit a core role (python-reviewer, the specialists ...) are not
forced to a model, because the nine core roles are the only names the hook can still recognise (accepted).

Limits: Codex and Antigravity are not forced by this hook ("rule + check afterwards"); only the Claude Agent tool is.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import tier_resolve as tr  # noqa: E402
import user_model as um  # noqa: E402

# Explicit id -> alias table; an id outside it is never guessed (model_unmappable).
# Source of the fable/opus rows: measured 22/11/2026 in a Claude Code session: Agent tool `model: "fable"` gave real model
# claude-fable-5-2 and `model: "opus"` gave claude-opus-5-5 (message.model in the subagent transcript). Measure again when the Claude Code
# version changes. Haiku/sonnet rows: m06 aliases of Sprint 0 (Claude Code 2.1.310). claude-fable-5-1 is deliberately NOT mapped.
BUILTIN_ALIASES = {
    "claude-haiku-5-5": "haiku",
    "claude-sonnet-5-5": "sonnet",
    "claude-opus-5-5": "opus",
    "claude-fable-5-2": "fable",
}
ALIAS_VALUES = ("haiku", "sonnet", "opus", "fable")
# Used ONLY to decide a deny when the role catalog cannot be loaded (the catalog is the source of truth otherwise).
CORE_ROLES = ("researcher", "qa", "implementer", "analyst", "architect", "tech-reviewer", "business-reviewer", "gate-delegate", "advisor")
PLUGIN_PREFIX = "agent-agile-team:"
RECEIPT_NAME = "tier-receipts.jsonl"
HOOK_NAMES = ("Agent", "Task")
# Role-card path (CO16): a delegation through a generic subagent type must say its role in the first `[AAT role=<role>]` tag of the prompt.
# The tag counts only on the FIRST non-empty line of the prompt (anchored); case-insensitive, extra spaces allowed; the role is lower-cased.
GENERIC_TYPES = ("general-purpose", "claude", "plan", "explore")
ROLE_TAG_RE = re.compile(r"\[AAT\s+role\s*=\s*([A-Za-z0-9-]+)((?:\s+[A-Za-z_]+\s*=\s*[A-Za-z0-9._-]+)*)\s*\]", re.IGNORECASE)
TAG_PAIR_RE = re.compile(r"([A-Za-z_]+)\s*=\s*([A-Za-z0-9._-]+)")
# SPR-40: optional keys after the role (user model scope): model=<alias|tier>, sprint=SPR-NN, reason=<fallback reason>, scope=um-xxxxxxxx.
TAG_KEYS = ("model", "sprint", "reason", "scope")
TAG_START_RE = re.compile(r"\[AAT(?![A-Za-z0-9])", re.IGNORECASE)
NOT_TAGGABLE = ("human-arbiter",)
_VERSION_RE = re.compile(r"^\d+\.\d+\.\d+([-.+][0-9A-Za-z.-]+)?$")


def _text(value):
    return value if isinstance(value, str) and value else None


def model_aliases(env=None):
    """(table, env_keys, warnings). Env entries need a model-id-shaped key and a value in ALIAS_VALUES; others are ignored with a warning."""
    env = os.environ if env is None else env
    table = dict(BUILTIN_ALIASES)
    used: set = set()
    warnings: list = []
    raw = env.get("AGENT_AGILE_MODEL_ALIASES")
    if raw:
        try:
            extra = json.loads(raw)
        except ValueError:
            extra = None
        if not isinstance(extra, dict):
            warnings.append("AGENT_AGILE_MODEL_ALIASES is not a JSON object; ignored")
            extra = {}
        for key, value in extra.items():
            if isinstance(key, str) and tr._MODEL_ID_RE.match(key) and value in ALIAS_VALUES:
                table[key] = value
                used.add(key)
            else:
                warnings.append(f"AGENT_AGILE_MODEL_ALIASES entry {str(key)[:40]!r} ignored (key must be a model id, value one of {'|'.join(ALIAS_VALUES)})")
    return table, used, warnings


def agile_state_for(payload: dict):
    """(effective_on, problem). problem is a short text when the state cannot be read."""
    try:
        import agile_state as st

        cwd = _text(payload.get("cwd")) or os.getcwd()
        state = st.load_state(cwd, _text(payload.get("session_id")))
        if state.get("state_problem"):
            return False, state["state_problem"]
        return bool(state["effective_on"]), None
    except Exception as exc:  # noqa: BLE001 - an unreadable state is a warning, not a block
        return False, type(exc).__name__


def agent_name(subagent_type):
    """The subagent name with the prefix of THIS plugin dropped; another plugin's prefix stays (so it is outside the catalog)."""
    name = _text(subagent_type)
    name = name.strip().lower() if name else None
    if not name:
        return None
    return name[len(PLUGIN_PREFIX):] if name.startswith(PLUGIN_PREFIX) else name


def first_line_card(prompt):
    """(role, extras, malformed). Only the first non-empty line of the prompt is read; role and keys are lower-cased.
    An unknown or repeated key after the role makes the tag malformed."""
    for line in (prompt or "").splitlines():
        line = line.strip().strip("\ufeff\u200b").strip()
        if not line:
            continue
        found = ROLE_TAG_RE.match(line)
        if found:
            extras: dict = {}
            for key, value in TAG_PAIR_RE.findall(found.group(2) or ""):
                key = key.lower()
                if key not in TAG_KEYS or key in extras:
                    return None, {}, True
                extras[key] = value if key == "sprint" else value.lower()
            return found.group(1).lower(), extras, False
        return None, {}, bool(TAG_START_RE.match(line))
    return None, {}, False


def first_line_tag(prompt):
    """(role, malformed). Only the first non-empty line of the prompt is read; role is lower-cased."""
    role, _extras, malformed = first_line_card(prompt)
    return role, malformed


def role_of(subagent_type, catalog: dict):
    name = agent_name(subagent_type)
    return name if name and name in catalog["roles"] else None


def claude_code_version(payload: dict, env) -> str | None:
    for value in (payload.get("claude_code_version"), env.get("CLAUDE_CODE_VERSION")):
        if isinstance(value, str) and _VERSION_RE.match(value.strip()):
            return value.strip()
    return None


def exit_hint(code: str, env=None) -> str:
    """Way out for a deny, chosen by the error code (and by which table variables are set). Always names the switch that turns agile off."""
    env = os.environ if env is None else env
    stop = "turn agile off with /agent-agile-team:agile stop"
    if code.startswith("snapshot_"):
        return (f"Fix: run `node system/bridges/lib/tier-snapshot.mjs snapshot`, or unset AGENT_AGILE_TIER_SNAPSHOT and open a new session; or {stop}.")
    if code in ("tiers_file_missing", "model_tier_unavailable"):
        if env.get("AGENT_AGILE_TIERS") or env.get("AGENT_AGILE_TIER_SNAPSHOT"):
            return ("Fix: correct or unset AGENT_AGILE_TIERS (the right path is %OPCOS_ROOT%/system/workshop/records/agent-agile-team/tiers.json) "
                    f"or set AGENT_AGILE_TIER_SNAPSHOT, then RESTART the app/session; or {stop}.")
        # Absolute path: the plugin lives in the host's cache, so a path relative to the project would not exist for the user.
        return (f'Fix: run `"{sys.executable}" "{HERE / "tier_setup.py"}"` (standalone install; creates your tier table once), '
                f"then open a new session; or {stop}.")
    if code == "role_tag_malformed":
        return f"Fix: write the first line as [AAT role=<role>], or [AAT role=direct]; or {stop}."
    if code.startswith("catalog_"):
        return f"Fix: restore tiers/role-catalog.json or point AGENT_AGILE_ROLE_CATALOG at it; or {stop}."
    if code == "model_unmappable":
        return f"Fix: add the alias through AGENT_AGILE_MODEL_ALIASES (after measuring it) or measure the model id again; or {stop}."
    return f"Fix the cause named above, or {stop}."


def declared_sprint(payload: dict) -> str | None:
    """`sprint=SPR-NN` of the role tag on the first line of the brief, or None."""
    tool_input = payload.get("tool_input") if isinstance(payload.get("tool_input"), dict) else {}
    try:
        _role, extras, _bad = first_line_card(_text(tool_input.get("prompt")))
    except Exception:  # noqa: BLE001
        return None
    return _text((extras or {}).get("sprint"))


def receipt_target(payload: dict, sprint: str | None = None):
    """(path, sprint, fallback). The folder of the open sprint the tag DECLARES (`sprint=SPR-NN`), else <root or cwd>/.tmp
    (fallback True, sprint None). No declared sprint is never charged to "the newest open sprint" (RF1 of OpcOS SPR-102)."""
    cwd = _text(payload.get("cwd")) or os.getcwd()
    root = None
    try:
        import agile_state as st

        found = st.open_sprints(cwd)
        root = found.get("root")
        if root is not None and sprint:
            for item in found.get("sprints") or []:
                if item.get("sprint") == sprint:
                    return Path(root) / item["folder"] / RECEIPT_NAME, sprint, False
    except Exception:  # noqa: BLE001
        pass
    return Path(root or cwd) / ".tmp" / RECEIPT_NAME, None, True


_SAFE_ID_RE = re.compile(r"^[A-Za-z0-9_-]{1,120}$")


def _pending_dir() -> Path:
    import tempfile

    return Path(os.environ.get("AGENT_AGILE_TIER_WARN_DIR") or tempfile.gettempdir()) / "agent-agile-tier-pending"


def remember_pending(tool_use_id, path: Path, receipt: dict, forced_model) -> None:
    """Note where the PreToolUse receipt went, so SubagentStop can add the real model next to it. Best effort, never raises."""
    if not (isinstance(tool_use_id, str) and _SAFE_ID_RE.match(tool_use_id)):
        return
    try:
        folder = _pending_dir()
        folder.mkdir(parents=True, exist_ok=True)
        note = {"path": str(path), "sprint": receipt.get("sprint"), "role": receipt.get("role"), "tier": receipt.get("tier"),
                "forced_model": forced_model, "session_id": receipt.get("session_id")}
        (folder / f"{tool_use_id}.json").write_text(json.dumps(note, ensure_ascii=False), encoding="utf-8")
    except OSError:
        pass


def first_model(transcript: Path, limit: int = 5000) -> str | None:
    """`message.model` of the first real assistant line of a subagent transcript (`<synthetic>` skipped). None when absent."""
    try:
        with open(transcript, encoding="utf-8") as fh:
            for i, line in enumerate(fh):
                if i >= limit:
                    break
                try:
                    item = json.loads(line)
                except ValueError:
                    continue
                msg = item.get("message") if isinstance(item, dict) else None
                model = msg.get("model") if isinstance(msg, dict) else None
                if isinstance(model, str) and model and not model.startswith("<") and msg.get("role") == "assistant":
                    return model
    except OSError:
        return None
    return None


def on_subagent_stop(payload: dict, env=None) -> tuple[Path, dict] | None:
    """SubagentStop: read the real model of the subagent from its transcript and return (receipt path, record) to append next to
    the PreToolUse receipt. None when agile is OFF, the event is incomplete, or no PreToolUse receipt of this hook is pending."""
    env = os.environ if env is None else env
    on, problem = agile_state_for(payload)
    if problem is not None or not on:
        return None
    agent_id = payload.get("agent_id")
    if not (isinstance(agent_id, str) and _SAFE_ID_RE.match(agent_id)):
        return None
    agent_path = _text(payload.get("agent_transcript_path"))
    if agent_path:
        transcript = Path(agent_path)
    else:
        session = _text(payload.get("transcript_path"))
        if not session:
            return None
        transcript = Path(session).with_suffix("") / "subagents" / f"agent-{agent_id}.jsonl"
    try:
        meta = json.loads(transcript.with_name(f"agent-{agent_id}.meta.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    tool_use_id = meta.get("toolUseId") if isinstance(meta, dict) else None
    if not (isinstance(tool_use_id, str) and _SAFE_ID_RE.match(tool_use_id)):
        return None
    pending = _pending_dir() / f"{tool_use_id}.json"
    try:
        note = json.loads(pending.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    actual = first_model(transcript)
    forced = note.get("forced_model")
    if actual is None:
        status = "unknown"
    else:
        aliases, _keys, _warn = model_aliases(env)
        status = "verified" if forced and aliases.get(actual) == forced else "mismatch"
    rec = {"schema": 1, "ts": datetime.now(timezone.utc).isoformat(timespec="seconds"), "event": "subagent_stop",
           "session_id": _text(payload.get("session_id")) or note.get("session_id"), "sprint": note.get("sprint"),
           "role": note.get("role"), "tier": note.get("tier"), "tool_use_id": tool_use_id, "agent_id": agent_id,
           "requested_model": _text(meta.get("model")), "forced_model": forced, "actual_model": actual,
           "model_identity_status": status, "enforcement": "hook", "model_source_of_truth": "subagent transcript message.model"}
    try:
        pending.unlink()
    except OSError:
        pass
    return Path(note["path"]), rec


def tmp_is_ignored(path: Path) -> bool:
    """True only when git confirms `.tmp/tier-receipts.jsonl` is ignored. Any error, timeout or doubt is False."""
    try:
        done = subprocess.run(["git", "check-ignore", "-q", f".tmp/{RECEIPT_NAME}"], cwd=str(path.parent.parent), timeout=3,
                              stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return done.returncode == 0
    except (OSError, subprocess.SubprocessError):
        return False


def write_receipt(path: Path, record: dict) -> str | None:
    """Append one line. Returns an error text or None."""
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        line = json.dumps(record, ensure_ascii=False, separators=(",", ":")) + "\n"
        fd = os.open(str(path), os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o644)
        try:
            os.write(fd, line.encode("utf-8"))
        finally:
            os.close(fd)
        return None
    except OSError as exc:
        return type(exc).__name__


def _first_warning(session_id) -> bool:
    """True the first time a receipt warning is due for this session_id (marker file); without a session id it is always due."""
    sid = re.sub(r"[^A-Za-z0-9._-]", "_", session_id)[:80] if session_id else None
    if not sid:
        return True
    try:
        import tempfile

        folder = Path(os.environ.get("AGENT_AGILE_TIER_WARN_DIR") or tempfile.gettempdir())
        folder.mkdir(parents=True, exist_ok=True)
        marker = folder / f"agent-agile-tier-receipt-warned-{sid}"
        if marker.exists():
            return False
        marker.write_text("1", encoding="utf-8")
    except OSError:
        return True
    return True


def decide(payload: dict, env=None) -> dict | None:
    """Pure decision. None = sleep (agile OFF / not our tool). Else {"output", "receipt", "mandatory", "write", "warnings"}."""
    if payload.get("tool_name") not in HOOK_NAMES:
        return None
    env = os.environ if env is None else env
    on, problem = agile_state_for(payload)
    tool_input = payload.get("tool_input") if isinstance(payload.get("tool_input"), dict) else {}
    rec = {"schema": 1, "ts": datetime.now(timezone.utc).isoformat(timespec="seconds"), "session_id": _text(payload.get("session_id")),
           "sprint": None, "role": None, "tier": None, "requested_model": _text(tool_input.get("model")), "actual_model": None,
           "model_identity_status": "unverified", "enforcement": "hook", "resolver": None, "snapshot_revision": None,
           "decision": "pass", "error_code": None, "claude_code_version": claude_code_version(payload, env),
           "alias_table_source": "default", "role_source": None, "tool_use_id": _text(payload.get("tool_use_id")),
           "model_source": None, "scope_id": None, "user_model_quote": None, "in_user_scope": None}
    if problem is not None:
        rec["error_code"] = "agile_state_unreadable"
        warn = f"tier hook: agile state unreadable ({problem}); subagent model not enforced"
        return {"output": {"systemMessage": warn}, "receipt": rec, "mandatory": False, "write": False, "warnings": []}
    if not on:
        return None
    aliases, env_keys, warnings = model_aliases(env)
    name = agent_name(tool_input.get("subagent_type"))
    tag = None
    generic = name is None or name in GENERIC_TYPES
    tag_role, extras, malformed = first_line_card(_text(tool_input.get("prompt")))
    if generic:
        tag = tag_role
        if malformed:
            return _deny(rec, "role_tag_malformed", "thẻ sai định dạng, dạng đúng: [AAT role=<vai>] "
                         "(khoá thêm được: model=, sprint=, reason=, scope=)", warnings, env)
        if tag is None:
            return _deny(rec, "role_tag_required", "a generic subagent needs a role: start the brief with `[AAT role=<role>]` "
                         "(valid roles are the names in tiers/role-catalog.json, e.g. researcher, implementer, qa, tech-reviewer), "
                         "or `[AAT role=direct]` for direct work with no sprint role", warnings, env)
        if tag == "direct":
            rec.update(decision="pass_direct", role_source="tag")
            scope = _user_scope(payload, extras, warnings, env)["scope"]
            if scope is not None:
                rec.update(in_user_scope=True, scope_id=scope["scope_id"])
                warnings.append(f"tier hook: [AAT role=direct] inside user model scope {scope['scope_id']}: no model is forced for this call")
            return {"output": None, "receipt": rec, "mandatory": True, "write": True, "warnings": warnings}
    elif malformed:
        extras = {}  # an agent-file call keeps working with a bad tag line, exactly as before (the tag is optional there)
    try:
        catalog = tr.load_catalog(tr.catalog_path(env))
    except tr.TierError as exc:
        if tag is not None:
            # every tag other than `direct` is denied: the tag cannot be checked without the catalog
            rec.update(role=tag if tag in CORE_ROLES else None, role_source="tag")
            return _deny(rec, exc.code, f"{exc.message}; the role tag {tag!r} cannot be checked. Use `[AAT role=direct]` for direct work", warnings, env)
        if name in CORE_ROLES:
            rec.update(role=name, role_source="agent")
            return _deny(rec, exc.code, exc.message, warnings, env)
        rec["error_code"] = exc.code
        warnings.append(f"tier hook: role catalog unusable ({exc.code}); subagent model not enforced for {name or 'this agent'}")
        return {"output": None, "receipt": rec, "mandatory": True, "write": True, "warnings": warnings}
    if tag is not None:
        if tag in NOT_TAGGABLE or tag not in catalog["roles"]:
            valid = ", ".join(sorted(r for r in catalog["roles"] if r not in NOT_TAGGABLE))
            return _deny(rec, "unknown_role", f"role {tag!r} in the [AAT role=...] tag is not a known role; valid roles: {valid}; "
                         "use `[AAT role=direct]` for direct work with no sprint role", warnings, env)
        role = tag
    else:
        role = role_of(tool_input.get("subagent_type"), catalog)
    if role is None:
        return {"output": None, "receipt": rec, "mandatory": True, "write": True, "warnings": warnings}
    rec.update(role=role, role_source="tag" if tag else "agent")
    found = _user_scope(payload, extras, warnings, env)
    if found["deny"]:
        return _deny(rec, found["deny"]["code"], found["deny"]["message"], warnings, env)
    fallback, scope, child = found["fallback"], found["scope"], found["child"]
    if scope is not None:
        rec.update(scope_id=scope["scope_id"], user_model_quote=scope.get("quote"))
        if extras.get("sprint") and not child:
            bad = um.bind_sprint(scope, extras["sprint"], _text(payload.get("cwd")) or os.getcwd())
            if bad:
                return _deny(rec, bad["code"], bad["message"], warnings, env)
        # only the tag declares: `tool_input.model` is often filled out of habit, so it never locks a role and never fights a lock
        declared = extras.get("model")
        verdict = um.decide_role(scope, role, declared, extras.get("reason"), child, aliases)
        if verdict["action"] == "deny":
            return _deny(rec, verdict["code"], verdict["message"], warnings, env)
        if verdict["action"] == "allow":
            lock = scope["map"].get(role) or {}
            rec.update(model_source=verdict["source"], user_model_quote=lock.get("quote") or scope.get("quote"))
            updated = dict(tool_input)
            updated["model"] = verdict["alias"]
            rec["decision"] = "allow"
            out = {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "allow",
                                          "permissionDecisionReason": f"agile tier: role {role} -> model {verdict['alias']} "
                                                                      f"(user's words, scope {scope['scope_id']}, {verdict['source']})",
                                          "updatedInput": updated}}
            return {"output": out, "receipt": rec, "mandatory": True, "write": True, "warnings": warnings}
        fallback = True
        if verdict.get("warn"):
            warnings.append(verdict["warn"])
    res = tr.resolve(role, "claude", env=env)
    if res["status"] != "ok":
        return _deny(rec, res["code"], res.get("message", res["code"]), warnings, env)
    rec.update(tier=res["tier"], resolver=res["resolver"])
    try:
        rec["snapshot_revision"] = tr.detect_mode(env)["snapshot"].get("revision") if res["mode"] == "opcos" else None
    except Exception:  # noqa: BLE001
        rec["snapshot_revision"] = None
    alias = aliases.get(res["model"])
    if not alias:
        return _deny(rec, "model_unmappable", f"model id {res['model']!r} has no alias in the explicit table; not guessed", warnings, env)
    if res["model"] in env_keys:
        rec["alias_table_source"] = "env"
    updated = dict(tool_input)
    updated["model"] = alias
    rec.update(decision="allow", model_source="tier_fallback" if fallback else "tier")
    out = {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "allow",
                                  "permissionDecisionReason": f"agile tier: role {role} tier {res['tier']} -> model {alias}",
                                  "updatedInput": updated}}
    return {"output": out, "receipt": rec, "mandatory": True, "write": True, "warnings": warnings}


def _user_scope(payload: dict, extras: dict, warnings: list, env) -> dict:
    """{"scope", "child", "deny", "fallback"} for this call. The session's own scope wins; `scope=` is read only in a child or
    bridge session that has no scope of its own (RF1: a root session declaring another or an unknown scope is denied, it never
    escapes its locks or borrows another session's). A child whose declared scope is closed falls back to the tier (said so)."""
    none = {"scope": None, "child": False, "deny": None, "fallback": False}
    try:
        um.LAST_PROBLEM = None
        own = um.load_scope(_text(payload.get("session_id")))
        if um.LAST_PROBLEM:
            warnings.append(um.LAST_PROBLEM)
        declared = extras.get("scope")
        if not declared:
            return {**none, "scope": own}
        if own is not None and declared == own["scope_id"]:
            return {**none, "scope": own}
        if own is not None or not um.is_child(env):
            return {**none, "deny": {"code": "user_scope_foreign", "message": f"scope={declared[:20]} is not this session's user model "
                                     "scope; only a child session may read a scope of its root session"}}
        scope = um.find_scope(declared)
        if scope is None:
            warnings.append(f"tier hook: user model scope {declared[:20]!r} not found or closed; tier model used")
            return {**none, "child": True, "fallback": True}
        # CO1: a child follows the user's words only for the SPRINT they were given for; the scope must be bound to an open
        # sprint and the child must name that sprint (an unrelated session's scope cannot be borrowed by its id alone)
        if not scope.get("sprint"):
            return {**none, "deny": {"code": "user_scope_unbound", "message": f"scope {declared} is not bound to a sprint; a child "
                                     "session reads only a sprint-bound scope (root session: declare sprint=SPR-NN)"}}
        if extras.get("sprint") != scope["sprint"]:
            return {**none, "deny": {"code": "user_scope_sprint_mismatch", "message": f"scope {declared} belongs to {scope['sprint']}; "
                                     f"declare sprint={scope['sprint']} with it"}}
        return {**none, "scope": scope, "child": True}
    except Exception:  # noqa: BLE001 - a broken scope means the tier
        return none


def on_user_prompt(payload: dict, env=None) -> dict | None:
    """UserPromptSubmit (SPR-40): record the models the user named (user_model.py). Never blocks the prompt."""
    env = os.environ if env is None else env
    if um.is_child(env) or not um.might_mention(payload.get("prompt")):
        return None  # cheap exits first: no catalog or file work for child sessions or prompts without a model word
    aliases, _keys, _warnings = model_aliases(env)
    try:
        roles = {r for r in tr.load_catalog(tr.catalog_path(env))["roles"] if r not in NOT_TAGGABLE}
    except tr.TierError:
        roles = set()
    return um.on_user_prompt(payload, env, aliases, roles)


def table_source(env=None) -> str | None:
    """Which tier table produced the model (SPR-40 CO2): the snapshot path, revision, time and its tiers input, or the user table.
    Never raises; None when it cannot be told."""
    try:
        mode = tr.detect_mode(os.environ if env is None else env)
    except Exception:  # noqa: BLE001
        return None
    if mode.get("mode") == "opcos":
        snap = mode.get("snapshot") or {}
        tiers = next((i.get("path") for i in snap.get("inputs") or [] if isinstance(i, dict) and i.get("kind") == "tiers"), None)
        return (f"tier table: snapshot {mode.get('source')} (revision {snap.get('revision')}, generated {snap.get('generated_at')}, "
                f"tiers input {tiers})")
    return f"tier table: {mode.get('source')}"


def _deny(rec: dict, code: str, message: str, warnings: list, env=None) -> dict:
    rec.update(decision="deny", error_code=code)
    if code == "model_unmappable" or code == "model_tier_unavailable":
        source = table_source(env)
        if source:
            message = f"{message} [{source}]"
    reason = f"agile tier: {code}: {message}. Subagent not started (agile is ON, tier is mandatory). {exit_hint(code, env)}"
    out = {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": reason}}
    return {"output": out, "receipt": rec, "mandatory": True, "write": True, "warnings": warnings}


def main(stdin=None, stdout=None) -> int:
    stdin = sys.stdin if stdin is None else stdin
    stdout = sys.stdout if stdout is None else stdout
    try:
        payload = json.loads(stdin.read() or "{}")
        if not isinstance(payload, dict):
            return 0
        if payload.get("hook_event_name") == "UserPromptSubmit":
            prompt_out = on_user_prompt(payload)
            if prompt_out:
                stdout.write(json.dumps(prompt_out, ensure_ascii=False) + "\n")
            return 0
        if payload.get("hook_event_name") == "SubagentStop":
            done = on_subagent_stop(payload)
            if done is not None:
                write_receipt(*done)
            return 0
        result = decide(payload)
    except Exception:  # noqa: BLE001 - never break a turn on a hook bug
        return 0
    if result is None:
        return 0
    notes = list(result.get("warnings") or [])
    if result.get("write", True):
        path, sprint, fallback = receipt_target(payload, declared_sprint(payload))
        result["receipt"]["sprint"] = sprint
        err = None
        if fallback and not tmp_is_ignored(path):
            err = "no declared open sprint and .tmp is not confirmed git-ignored"
        else:
            err = write_receipt(path, result["receipt"])
        if err is None and result["receipt"]["decision"] == "allow":
            forced = (result.get("output") or {}).get("hookSpecificOutput", {}).get("updatedInput", {}).get("model")
            remember_pending(result["receipt"].get("tool_use_id"), path, result["receipt"], forced)
        if err and result["mandatory"] and result["receipt"]["decision"] not in ("pass", "pass_direct") and _first_warning(result["receipt"]["session_id"]):
            notes.append(f"tier hook: receipt not written ({err})")
    output = result["output"]
    if notes:
        output = dict(output or {})
        output["systemMessage"] = " ".join(filter(None, [output.get("systemMessage"), *notes]))
    if output:
        stdout.write(json.dumps(output, ensure_ascii=False) + "\n")
    return 0


if __name__ == "__main__":
    for stream in (sys.stdin, sys.stdout):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    sys.exit(main())
