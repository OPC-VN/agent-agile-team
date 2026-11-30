"""SPR-41 TK6 (FR4.1–FR4.4, FR4.6, FR5.1; SC3, SC4): status card after compaction (SessionStart in `agile_hook.py`)
and the pre-compaction note (`card_hook.py`, PreCompact). The `agile:` line must never be lost."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from conftest import SCRIPTS, write_lf
import agile_hook
import agile_state as st
import card_hook
import init

HOOK = SCRIPTS / "agile_hook.py"
CARD_HOOK = SCRIPTS / "card_hook.py"
DATE = "2026-12-05"
CARD = """<!-- agile:card:start updated=2026-12-05 10:00 -->
- **Mục tiêu và cổng đã qua:** thử; Cổng 1 Đạt.
- **Quyết định đang hiệu lực:** chưa có.
- **Nhật ký đổi quyết định:** chưa có.
- **Vấn đề mới phát sinh:** chưa có.
- **Việc kế tiếp và mốc commit:** TK1. MARKER-CARD-BODY
<!-- agile:card:end -->"""


@pytest.fixture(autouse=True)
def state(tmp_path, monkeypatch):
    sentinel = tmp_path / "sentinel-home"
    for var in ("LOCALAPPDATA", "XDG_STATE_HOME", "HOME", "USERPROFILE"):
        monkeypatch.setenv(var, str(sentinel))
    monkeypatch.delenv("CLAUDE_PROJECT_DIR", raising=False)
    d = tmp_path / "state-dir"
    monkeypatch.setenv(st.ENV_STATE_DIR, str(d))
    return d


@pytest.fixture
def repo(tmp_path, state):
    root = tmp_path / "repo"
    (root / ".git").mkdir(parents=True)
    assert init.main([str(root), "--apply", "--date", DATE, "--sprint", "demo", "--title", "Thử"]) == 0
    prog = root / "docs" / "plans" / f"{DATE}-demo" / "PROGRESS.md"
    text = prog.read_text(encoding="utf-8")
    start = text.index("<!-- agile:card:start")
    end = text.index("<!-- agile:card:end -->") + len("<!-- agile:card:end -->")
    text = text[:start] + CARD + text[end:]
    write_lf(prog, text.replace("status: drafting", "status: in_progress"))
    st.apply_command("always", root, None, directory=state)
    return root


def progress(repo) -> Path:
    return repo / "docs" / "plans" / f"{DATE}-demo" / "PROGRESS.md"


def fire(script, payload, state, args=("--format", "claude"), raw=None):
    env = dict(os.environ, AGENT_AGILE_STATE_DIR=str(state), PYTHONIOENCODING="utf-8")
    data = raw if raw is not None else json.dumps(payload).encode("utf-8")
    return subprocess.run([sys.executable, str(script), *args], input=data, capture_output=True, env=env, timeout=60)


def start(repo, source, sid="s1"):
    return {"hook_event_name": "SessionStart", "session_id": sid, "cwd": str(repo), "source": source,
            "transcript_path": "/t.jsonl"}


def ctx(proc) -> str:
    assert proc.returncode == 0, proc.stderr
    out = json.loads(proc.stdout.decode("utf-8"))
    return out["hookSpecificOutput"]["additionalContext"]


def log_lines(state) -> list:
    path = state / card_hook.LOG_NAME
    if not path.is_file():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


# --- SessionStart: startup/clear unchanged ----------------------------------------------------------------


@pytest.mark.parametrize("source", ["startup", "clear", ""])
def test_startup_and_clear_output_unchanged(repo, state, source):
    st.bind_session("s1", progress(repo), state)
    text = ctx(fire(HOOK, start(repo, source), state))
    assert text.startswith("agile: ON") and "\n" not in text and "MARKER-CARD-BODY" not in text


# --- SessionStart compact ---------------------------------------------------------------------------------


def test_compact_bound_fresh_injects_card(repo, state):
    st.bind_session("s1", progress(repo), state)
    text = ctx(fire(HOOK, start(repo, "compact"), state))
    first, rest = text.split("\n", 1)
    assert first.startswith("agile: ON")
    assert "MARKER-CARD-BODY" in rest and str(progress(repo).resolve()) in rest
    entry = log_lines(state)[-1]
    assert entry["kind"] == "card" and entry["chars"] > 0 and "MARKER" not in json.dumps(entry)


def test_compact_bound_stale_warns_without_card(repo, state):
    p = progress(repo)
    write_lf(p.with_name("PLAN.md"), p.with_name("PLAN.md").read_text(encoding="utf-8")
             .replace("người · mở |", "người · chốt (a) 2026-12-05 «Chọn a» |"))
    st.bind_session("s1", p, state)
    text = ctx(fire(HOOK, start(repo, "compact"), state))
    assert text.startswith("agile: ON") and "MARKER-CARD-BODY" not in text
    assert "stale" in text and "DN1" in text


def test_compact_bound_missing_card_warns(repo, state):
    p = progress(repo)
    text = p.read_text(encoding="utf-8")
    write_lf(p, text.replace(CARD, ""))
    st.bind_session("s1", p, state)
    out = ctx(fire(HOOK, start(repo, "compact"), state))
    assert out.startswith("agile: ON") and "no status card" in out


def test_compact_over_budget_warns(repo, state):
    p = progress(repo)
    write_lf(p, p.read_text(encoding="utf-8").replace("MARKER-CARD-BODY", "y" * 7000))
    st.bind_session("s1", p, state)
    out = ctx(fire(HOOK, start(repo, "compact"), state))
    assert "over" in out and "y" * 100 not in out


def test_compact_unbound_lists_open_sprints_and_bind_command(repo, state):
    out = ctx(fire(HOOK, start(repo, "compact"), state))
    assert out.startswith("agile: ON") and "MARKER-CARD-BODY" not in out
    assert "agile_state.py bind --session s1 --progress" in out
    assert str(progress(repo).resolve()) in out


def test_compact_unbound_lists_at_most_five(repo, state):
    for i in range(6):
        assert init.main([str(repo), "--apply", "--date", DATE, "--sprint", f"extra-{i}", "--title", f"X{i}"]) == 0
    for p in (repo / "docs" / "plans").glob("*-extra-*/PROGRESS.md"):
        write_lf(p, p.read_text(encoding="utf-8").replace("status: drafting", "status: in_progress"))
    out = ctx(fire(HOOK, start(repo, "compact"), state))
    listed = [line for line in out.splitlines() if line.strip().startswith("- ")]
    assert 1 <= len(listed) <= card_hook.MAX_LISTED


def test_compact_binding_to_missing_file_counts_as_unbound(repo, state):
    p = progress(repo)
    st.bind_session("s1", p, state)
    keep = p.read_text(encoding="utf-8")
    p.unlink()
    out = ctx(fire(HOOK, start(repo, "compact"), state))
    assert out.startswith("agile: ON") and "bind --session" in out
    write_lf(p, keep)


def test_compact_with_agile_off_adds_nothing(repo, state):
    st.apply_command("stop", repo, None, directory=state)
    st.bind_session("s1", progress(repo), state)
    out = ctx(fire(HOOK, start(repo, "compact"), state))
    assert out.startswith("agile: OFF") and "\n" not in out


@pytest.mark.parametrize("damage", ["unclosed", "huge", "not-utf8"])
def test_compact_broken_progress_keeps_agile_line(repo, state, damage):  # SC4
    p = progress(repo)
    st.bind_session("s1", p, state)
    if damage == "unclosed":
        write_lf(p, p.read_text(encoding="utf-8").replace("<!-- agile:card:end -->", ""))
    elif damage == "huge":
        p.write_bytes(p.read_bytes() + b"z" * (600 * 1024))
    else:
        p.write_bytes(p.read_bytes() + b"\xff\xfe")
    proc = fire(HOOK, start(repo, "compact"), state)
    out = ctx(proc)
    assert out.startswith("agile: ON") and "MARKER-CARD-BODY" not in out
    assert any(e["kind"] == "error" for e in log_lines(state))


def test_resume_bound_gives_one_pointer_line(repo, state):
    st.bind_session("s1", progress(repo), state)
    out = ctx(fire(HOOK, start(repo, "resume"), state))
    lines = out.split("\n")
    assert len(lines) == 2 and str(progress(repo).resolve()) in lines[1] and "MARKER-CARD-BODY" not in out


def test_card_branch_exception_never_loses_agile_line(repo, state, monkeypatch):  # SC4, RK1
    def boom(*a, **k):
        raise RuntimeError("boom")
    monkeypatch.setattr(card_hook, "card_context", boom)
    out = json.loads(agile_hook.handle_session_start(start(repo, "compact"), state))
    text = out["hookSpecificOutput"]["additionalContext"]
    assert text.startswith("agile: ON") and text.count("\n") == 1 and "MARKER-CARD-BODY" not in text
    assert any(e["kind"] == "error" for e in log_lines(state))


def test_compact_broken_binding_is_reported_not_called_unbound(repo, state):  # review RF1 (silent failure)
    st.bind_session("s1", progress(repo), state)
    write_lf(st.binding_file("s1", state), "{bad")
    out = ctx(fire(HOOK, start(repo, "compact"), state))
    assert out.startswith("agile: ON") and "binding is broken (corrupt)" in out
    assert log_lines(state)[-1]["kind"] == "binding_error"


def test_compact_unbound_without_open_sprint_adds_nothing(repo, state):  # review RF2 (tech): FR4.3
    p = progress(repo)
    write_lf(p, p.read_text(encoding="utf-8").replace("status: in_progress", "status: done"))
    out = ctx(fire(HOOK, start(repo, "compact"), state))
    assert out.startswith("agile: ON") and "\n" not in out


def test_unexpected_card_branch_error_leaves_a_warning_line(repo, state, monkeypatch):  # review RF3 (silent failure)
    def boom(*a, **k):
        raise RuntimeError("boom")
    monkeypatch.setattr(card_hook, "card_context", boom)
    text = json.loads(agile_hook.handle_session_start(start(repo, "compact"), state))["hookSpecificOutput"]["additionalContext"]
    first, rest = text.split("\n", 1)
    assert first.startswith("agile: ON") and "card branch failed (RuntimeError)" in rest


def test_log_carries_session_hash_and_utc_time(repo, state):  # review RF3 (tech)
    st.bind_session("s1", progress(repo), state)
    fire(HOOK, start(repo, "compact"), state)
    entry = log_lines(state)[-1]
    assert entry["sid"] == card_hook.session_hash("s1") and entry["ts"].endswith("Z") and "s1" != entry["sid"]


def test_precompact_stale_reminder_survives_long_path(repo, state, monkeypatch):  # review RF4 / RF6 (notes)
    st.bind_session("s1", progress(repo), state)
    _plan_decide(repo, "b")
    monkeypatch.setattr(card_hook, "_shown", lambda p: "X" * 900)
    note = card_hook.precompact_note(str(repo), "s1", state)
    assert note.startswith("STALE") and len(note) <= card_hook.NOTE_CAP


def test_precompact_unexpected_error_still_gives_note(repo, state, monkeypatch):  # review RF4 (silent failure)
    st.bind_session("s1", progress(repo), state)
    monkeypatch.setattr(card_hook._card, "card_status", lambda p: (_ for _ in ()).throw(KeyError("x")))
    assert card_hook.precompact_note(str(repo), "s1", state).startswith("STALE")


# --- PreCompact (card_hook.py) ---------------------------------------------------------------------------


def precompact(repo, sid="s1"):
    return {"hook_event_name": "PreCompact", "session_id": sid, "cwd": str(repo), "trigger": "manual",
            "custom_instructions": ""}


def test_precompact_bound_fresh_prints_short_note(repo, state):
    st.bind_session("s1", progress(repo), state)
    proc = fire(CARD_HOOK, precompact(repo), state)
    out = proc.stdout.decode("utf-8")
    assert proc.returncode == 0 and 0 < len(out) <= card_hook.NOTE_CAP
    assert "SPEC/PLAN" in out and "stale" not in out.lower()


def test_precompact_bound_stale_adds_reminder(repo, state):
    p = progress(repo)
    write_lf(p.with_name("PLAN.md"), p.with_name("PLAN.md").read_text(encoding="utf-8")
             .replace("người · mở |", "người · chốt (b) 2026-12-05 «Chọn b» |"))
    st.bind_session("s1", p, state)
    out = fire(CARD_HOOK, precompact(repo), state).stdout.decode("utf-8")
    assert "STALE" in out and len(out) <= card_hook.NOTE_CAP


@pytest.mark.parametrize("case", ["off", "unbound"])
def test_precompact_silent_when_off_or_unbound(repo, state, case):
    if case == "off":
        st.apply_command("stop", repo, None, directory=state)
        st.bind_session("s1", progress(repo), state)
    proc = fire(CARD_HOOK, precompact(repo), state)
    assert proc.returncode == 0 and proc.stdout == b""


@pytest.mark.parametrize("raw", [b"", b"not json", b"[1]", b'{"hook_event_name": 5}'])
def test_card_hook_malformed_payload_exit_0(state, raw):
    proc = fire(CARD_HOOK, None, state, raw=raw)
    assert proc.returncode == 0 and proc.stdout == b""


@pytest.mark.parametrize("fmt,key", [("codex", "hookSpecificOutput"), ("agy", "systemMessage"),
                                     ("claude", "hookSpecificOutput")])
def test_card_hook_session_start_formats(repo, state, fmt, key):
    st.bind_session("s1", progress(repo), state)
    proc = fire(CARD_HOOK, start(repo, "compact"), state, args=("--format", fmt))
    out = json.loads(proc.stdout.decode("utf-8"))
    assert key in out and "MARKER-CARD-BODY" in json.dumps(out, ensure_ascii=False)


def test_card_hook_session_start_startup_is_silent(repo, state):
    st.bind_session("s1", progress(repo), state)
    proc = fire(CARD_HOOK, start(repo, "startup"), state, args=("--format", "codex"))
    assert proc.returncode == 0 and proc.stdout == b""


# --- in-process (coverage of the same branches) ---------------------------------------------------------


def _plan_decide(repo, letter):
    plan = progress(repo).with_name("PLAN.md")
    write_lf(plan, plan.read_text(encoding="utf-8").replace("người · mở |", f"người · chốt ({letter}) 2026-12-05 «x» |"))


@pytest.mark.parametrize("case,expect", [
    ("fresh", "MARKER-CARD-BODY"), ("stale", "stale card"), ("missing", "no status card"), ("over", "over the cap"),
    ("unbound", "bind --session"), ("resume", "status card of this session"), ("broken", "could not be read"),
    ("badcell", "outside the three forms"),
])
def test_card_context_in_process(repo, state, case, expect):
    p = progress(repo)
    source = "resume" if case == "resume" else "compact"
    if case == "stale":
        _plan_decide(repo, "a")
    elif case == "missing":
        write_lf(p, p.read_text(encoding="utf-8").replace(CARD, ""))
    elif case == "over":
        write_lf(p, p.read_text(encoding="utf-8").replace("MARKER-CARD-BODY", "y" * 7000))
    elif case == "broken":
        write_lf(p, p.read_text(encoding="utf-8").replace("<!-- agile:card:end -->", ""))
    elif case == "badcell":
        plan = p.with_name("PLAN.md")
        write_lf(plan, plan.read_text(encoding="utf-8").replace("người · mở |", "xong rồi |"))
    if case == "nosprint":
        write_lf(p, p.read_text(encoding="utf-8").replace("status: in_progress", "status: done"))
    elif case != "unbound":
        st.bind_session("s1", p, state)
    text = card_hook.card_context(str(repo), "s1", source, state)
    assert expect in text


def test_card_hook_run_and_main_in_process(repo, state, monkeypatch, capsys):
    import io
    st.bind_session("s1", progress(repo), state)
    assert card_hook.run({"hook_event_name": "Stop"}, "claude", state) is None
    assert card_hook.run(start(repo, "startup"), "claude", state) is None
    assert "systemMessage" in card_hook.run(start(repo, "compact"), "agy", state)
    _plan_decide(repo, "b")
    note = card_hook.run(precompact(repo), "claude", state)
    assert "STALE" in note and len(note) <= card_hook.NOTE_CAP
    st.apply_command("stop", repo, None, directory=state)
    assert card_hook.precompact_note(str(repo), "s1", state) is None
    assert card_hook.card_context(str(repo), "s1", "compact", state) is None
    st.unbind_session("s1", state)
    st.apply_command("always", repo, None, directory=state)
    assert card_hook.precompact_note(str(repo), "s1", state) is None
    monkeypatch.setattr("sys.stdin", io.TextIOWrapper(io.BytesIO(json.dumps(start(repo, "compact")).encode())))
    assert card_hook.main(["--format", "codex"]) == 0 and "bind --session" in capsys.readouterr().out
    monkeypatch.setattr("sys.stdin", io.TextIOWrapper(io.BytesIO(b"[1]")))
    assert card_hook.main([]) == 0


def test_precompact_note_when_progress_unreadable(repo, state):
    p = progress(repo)
    st.bind_session("s1", p, state)
    write_lf(p, p.read_text(encoding="utf-8").replace("<!-- agile:card:end -->", ""))
    assert "STALE" in card_hook.precompact_note(str(repo), "s1", state)


def test_log_rotates_and_never_raises(state, monkeypatch):
    state.mkdir(parents=True, exist_ok=True)
    (state / card_hook.LOG_NAME).write_bytes(b"x" * (card_hook.LOG_MAX_BYTES + 1))
    card_hook.log_event(state, "SessionStart", "compact", "card", 5)
    assert (state / (card_hook.LOG_NAME + ".1")).is_file()
    card_hook.log_event(state / card_hook.LOG_NAME / "nope", "e", "s", "k")  # a file where the folder should be


# --- hooks.json --------------------------------------------------------------------------------------------


def test_hooks_json_keeps_session_start_and_adds_precompact():
    data = json.loads((SCRIPTS.parent / "hooks" / "hooks.json").read_text(encoding="utf-8"))["hooks"]
    ss = data["SessionStart"][0]["hooks"][0]
    assert ss["args"] == ["${CLAUDE_PLUGIN_ROOT}/scripts/agile_hook.py", "--format", "claude"]
    pc = data["PreCompact"][0]["hooks"][0]
    assert pc["args"] == ["${CLAUDE_PLUGIN_ROOT}/scripts/card_hook.py", "--format", "claude"] and pc["timeout"] <= 10
