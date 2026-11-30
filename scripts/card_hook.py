#!/usr/bin/env python3
"""Status card hooks (SPR-41 FR4, FR5). Stdlib only; never blocks, never raises, never calls a model; exit 0.

- `card_context()` is the card branch of the Claude `SessionStart` hook (`agile_hook.py` calls it after the
  `agile:` line is ready): only when agile is ON and the source is `compact` or `resume`.
  * session bound to a sprint (FR7) + `compact`: fresh card -> the card body and its path; stale card, no card, or
    card over the cap -> one warning line, no card (FR4.1, FR4.2);
  * bound + `resume`: one line pointing at the card (FR4.1);
  * binding broken (unreadable binding, bound file gone): one line saying so, the open sprints and the bind command;
  * not bound (or bound sprint closed): the open sprints seen in this project (at most `MAX_LISTED`) and the
    one-line bind command, never a card (FR4.6); no open sprint seen -> nothing (FR4.3).
- `PreCompact` (`--format claude`, also run here): a short note for the compaction summary (at most `NOTE_CAP`
  characters) when agile is ON and the session is bound; a stale card puts the reminder first (FR5.1).
- `SessionStart` read directly by this script (`--format codex|agy`): same card branch, wrapped for the harness
  (`hookSpecificOutput.additionalContext` for codex/claude, `systemMessage` for agy). Not measured yet (PLAN TK8, TK9).

Every outcome appends one JSON line to `card-hook.jsonl` in the agile state dir: UTC time, event, source, kind,
length, a 10-character hash of the session id (so a measurement can keep its own lines), error class. Never message
text, paths or raw session ids. A failure in the card branch is logged and dropped (FR4.4).
"""

from __future__ import annotations

import hashlib
import json
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import _card  # noqa: E402
import agile_state as st  # noqa: E402

LOG_NAME = "card-hook.jsonl"
LOG_MAX_BYTES = 256 * 1024
MAX_LISTED = 5
NOTE_CAP = 600
MAX_STDIN = 1_000_000
PATH_CAP = 1000
SOURCES = ("compact", "resume")
BROKEN = ("corrupt", "target_missing")


def _shown(path) -> str:
    return st.safe_text(str(path), cap=PATH_CAP)


def session_hash(session_id) -> str:
    return hashlib.sha256(str(session_id or "").encode("utf-8", "replace")).hexdigest()[:10]


def log_event(directory, event: str, source: str, kind: str, chars: int = 0, error: str | None = None,
              session_id=None) -> None:
    try:
        folder = Path(directory or st.state_dir())
        folder.mkdir(parents=True, exist_ok=True)
        path = folder / LOG_NAME
        if path.is_file() and path.stat().st_size > LOG_MAX_BYTES:
            os.replace(path, folder / (LOG_NAME + ".1"))
        entry = {"ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "event": event, "source": source,
                 "kind": kind, "chars": int(chars), "sid": session_hash(session_id)}
        if error:
            entry["error"] = error
        with open(path, "a", encoding="utf-8") as handle:
            handle.write(json.dumps(entry) + "\n")
    except Exception:  # logging must never break the hook
        pass


def _sprint_file(folder: Path) -> Path:
    for name in st.BIND_NAMES:
        if (folder / name).is_file():
            return folder / name
    return folder / "PROGRESS.md"


def _bind_command(session_id) -> str:
    script = Path(__file__).resolve().parent / "agile_state.py"
    sid = st.safe_text(session_id or "<session_id>", 200)
    return f"python {_shown(script)} bind --session {sid} --progress <absolute path of PROGRESS.md or SPRINT.md>"


def _open_list(project, session_id, info, head: str) -> str | None:
    info = info or st.open_sprints(project)
    sprints, root = info["sprints"], info.get("root")
    if not sprints or root is None:
        return None
    lines = [head, "Open sprints seen in this project:"]
    for s in sprints[:MAX_LISTED]:
        lines.append(f"- {s['sprint']}: {_shown(_sprint_file(Path(root) / s['folder']).resolve())}")
    lines.append(f"If you are working on a sprint, bind it once: {_bind_command(session_id)}")
    return "\n".join(lines)


def card_context(project, session_id, source: str, directory=None, state=None, info=None, event="SessionStart"):
    """Text to add after the `agile:` line, or None. Raises on unexpected errors; callers log and drop them."""
    if source not in SOURCES:
        return None
    state = state or st.load_state(project, session_id, directory)
    if not state.get("effective_on"):
        return None
    bound, reason = st.binding_status(session_id, directory)
    if bound is None:
        if reason in BROKEN:
            head = (f"agile card: this session's sprint binding is broken ({reason}); no card was loaded. "
                    "Re-bind the sprint you are working on before continuing.")
            text = _open_list(project, session_id, info, head) or f"{head}\nBind with: {_bind_command(session_id)}"
            log_event(directory, event, source, "binding_error", len(text), reason, session_id)
            return text
        text = _open_list(project, session_id, info,
                          "agile card: this session is not bound to a sprint, so no status card is loaded "
                          "(only a bound sprint's card is ever loaded).")
        log_event(directory, event, source, "unbound" if text else "none", len(text or ""), None, session_id)
        return text
    if source == "resume":
        text = f"agile card: status card of this session's sprint is at the top of {_shown(bound)} (read it if unsure)."
        log_event(directory, event, source, "pointer", len(text), None, session_id)
        return text
    try:
        status = _card.card_status(bound)
    except _card.CardError as exc:
        log_event(directory, event, source, "error", 0, exc.__class__.__name__, session_id)
        return f"agile card: the status card of {_shown(bound)} could not be read; check it before continuing."
    card = status["card"]
    if card is None:
        text = (f"agile card: no status card in {_shown(bound)}; write it (five sections) from PROGRESS/PLAN "
                "before continuing.")
        kind = "missing"
    elif card.length > _card.CARD_BUDGET:
        text = (f"agile card: the card in {_shown(bound)} is over the cap ({card.length}/{_card.CARD_BUDGET} "
                "characters) and was not loaded; shorten it before continuing.")
        kind = "over"
    elif status["state"] == "stale" or status["bad"]:
        reasons = status["reasons"] + [f"{code}: decision cell outside the three forms" for code in status["bad"]]
        text = (f"agile card: stale card in {_shown(bound)} ({len(reasons)}: {st.safe_text('; '.join(reasons), 400)}); "
                "update the card from PROGRESS/PLAN before continuing — do not act on it as is.")
        kind = "stale"
    else:
        text = f"agile card (fresh) of {_shown(bound)} — decisions in force are the ones below:\n{card.body}"
        log_event(directory, event, source, "card", card.length, None, session_id)
        return text
    log_event(directory, event, source, kind, len(text), None, session_id)
    return text


def precompact_note(project, session_id, directory=None) -> str | None:
    state = st.load_state(project, session_id, directory)
    if not state.get("effective_on"):
        return None
    bound = st.read_binding(session_id, directory)
    if bound is None:
        return None
    try:
        status = _card.card_status(bound)
        stale = status["card"] is None or status["state"] == "stale" or bool(status["bad"])
    except Exception:  # unreadable or unexpected: the reminder must still reach the summary
        stale = True
    lead = "STALE status card: update it right after compaction, before the next task. " if stale else ""
    body = ("In this summary do not copy SPEC/PLAN content; keep numbers, codes, approval quotes and negations "
            "verbatim; after compaction read the sprint status card first. Card: ")
    room = max(0, NOTE_CAP - len(lead) - len(body))
    path = _shown(bound)
    note = lead + body + (path if len(path) <= room else "..." + path[-max(0, room - 3):])
    log_event(directory, "PreCompact", "", "note", len(note), None, session_id)
    return note[:NOTE_CAP]


def _wrap(text: str, fmt: str) -> str:
    if fmt == "agy":
        return json.dumps({"systemMessage": text}, ensure_ascii=False)
    return json.dumps({"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": text}},
                      ensure_ascii=False)


def run(payload: dict, fmt: str, directory=None) -> str | None:
    event = payload.get("hook_event_name")
    project = payload.get("cwd") if isinstance(payload.get("cwd"), str) else os.getcwd()
    session_id = payload.get("session_id") if isinstance(payload.get("session_id"), str) else None
    if event == "PreCompact":
        return precompact_note(project, session_id, directory)
    if event == "SessionStart":
        source = payload.get("source") if isinstance(payload.get("source"), str) else ""
        text = card_context(project, session_id, source, directory)
        return _wrap(text, fmt) if text else None
    return None


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    fmt = argv[argv.index("--format") + 1] if "--format" in argv and argv.index("--format") + 1 < len(argv) else "claude"
    try:
        raw = sys.stdin.buffer.read(MAX_STDIN)
        payload = json.loads(raw.decode("utf-8", "replace")) if raw.strip() else None
        if not isinstance(payload, dict):
            return 0
        out = run(payload, fmt)
        if out:
            sys.stdout.buffer.write(out.encode("utf-8") + b"\n")
            sys.stdout.flush()
    except BaseException as exc:  # fail-open: a hook must never block or crash the session
        if isinstance(exc, KeyboardInterrupt):
            raise
        log_event(None, "card_hook", "", "error", 0, exc.__class__.__name__)
    return 0


if __name__ == "__main__":
    sys.exit(main())
