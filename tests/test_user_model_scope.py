"""SPR-40 / RQ-156: the user's own words name a model per role and override the tier model (SPEC SC1-SC14, FR11)."""

from __future__ import annotations

import io
import json
import subprocess
import sys

import pytest

from conftest import REPO
import agile_state as st
import tier_hook as th
import user_model as um
from test_tier_hook import DEFAULTS, SID, make_repo, out_of, standalone_env

pytestmark = pytest.mark.usefixtures("agile_state_dir")


@pytest.fixture(autouse=True)
def _clean_env(monkeypatch, tmp_path_factory):
    for var in um.CHILD_ENV_VARS:
        monkeypatch.delenv(var, raising=False)
    monkeypatch.setenv("AGENT_AGILE_TIER_WARN_DIR", str(tmp_path_factory.mktemp("warned")))


def say(repo, text, sid=SID, env=None):
    """The user types `text` (UserPromptSubmit). Returns the hook output (or None)."""
    return th.on_user_prompt({"hook_event_name": "UserPromptSubmit", "prompt": text, "session_id": sid, "cwd": str(repo)},
                             standalone_env() if env is None else env)


def call(repo, role, model=None, tag_extra="", sid=SID, generic=True, env=None, agent_id=None):
    """The agent calls the Agent tool for `role`. generic=True uses a role-card tag on general-purpose."""
    tool_input = {"description": "x", "subagent_type": "general-purpose" if generic else role}
    first = f"[AAT role={role}{(' ' + tag_extra) if tag_extra else ''}]" if generic else (f"[AAT role={role} {tag_extra}]" if tag_extra else "")
    tool_input["prompt"] = (first + "\n" if first else "") + "do the thing"
    if model is not None:
        tool_input["model"] = model
    p = {"hook_event_name": "PreToolUse", "tool_name": "Agent", "tool_input": tool_input, "cwd": str(repo), "session_id": sid}
    if agent_id:
        p["agent_id"] = agent_id
    return th.decide(p, standalone_env() if env is None else env)


def model_of(res):
    return out_of(res)["updatedInput"]["model"]


def denied(res, code):
    hso = out_of(res)
    return hso["permissionDecision"] == "deny" and code in hso["permissionDecisionReason"] and res["receipt"]["error_code"] == code


def table_with(tmp_path, tier, model):
    data = json.loads(DEFAULTS.read_text(encoding="utf-8"))
    data["tiers"][str(tier)]["models"]["claude"] = model
    path = tmp_path / f"table-{tier}.json"
    path.write_text(json.dumps(data), encoding="utf-8")
    return path


def sprint_repo(tmp_path, status="in_progress", sprint="SPR-07"):
    repo = make_repo(tmp_path)
    (repo / ".agile.json").write_text('{"schema": 1}', encoding="utf-8")
    folder = repo / "docs" / "plans" / "2026-11-30-demo"
    folder.mkdir(parents=True)
    (folder / "PROGRESS.md").write_text(f"---\nsprint: {sprint}\nstatus: {status}\ntitle: demo\n---\n", encoding="utf-8")
    return repo, folder / "PROGRESS.md"


# --- SC13: names -> concrete model ids ------------------------------------------------------------------------------


def test_sc13_family_name_resolves_to_the_newest_mapped_version():
    aliases = dict(th.BUILTIN_ALIASES)
    found = um.detect("cho Fable review, Opus 5.5 giám sát, claude-sonnet-5-5 làm, Opus 4.1 thử", aliases)
    ids = {c["id"] for c in found["candidates"]}
    assert ids == {"claude-fable-5-2", "claude-opus-5-5", "claude-sonnet-5-5"}
    assert [u["id"] for u in found["unmappable"]] == ["claude-opus-4-1"]
    newer = {**aliases, "claude-fable-5-3": "fable"}
    assert um.detect("dùng Fable", newer)["candidates"][0]["id"] == "claude-fable-5-3"


def test_words_that_are_not_model_names_are_ignored():
    found = um.detect("fabled opuses sonnets haikus; review the diff", dict(th.BUILTIN_ALIASES))
    assert found["candidates"] == [] and found["unmappable"] == []


# --- SC1-SC7: role mapping ------------------------------------------------------------------------------------------


def test_sc1_three_roles_three_models_override_the_tier_table(tmp_path):
    repo = make_repo(tmp_path)
    env = standalone_env(table=table_with(tmp_path, 3, "claude-fable-5-2"))  # the table gives tech-reviewer fable
    say(repo, "Sprint này: Sonnet thực hiện, Opus giám sát, Fable chốt cổng", env=env)
    assert denied(call(repo, "tech-reviewer", env=env), "user_model_unassigned")  # not yet declared: ask, do not guess
    res = call(repo, "implementer", tag_extra="model=sonnet", env=env)
    assert model_of(res) == "sonnet" and res["receipt"]["model_source"] == "agent_declared"
    res = call(repo, "tech-reviewer", tag_extra="model=opus", env=env)
    assert model_of(res) == "opus" and res["receipt"]["model_source"] == "agent_declared"
    assert res["receipt"]["user_model_quote"] and res["receipt"]["scope_id"]
    assert model_of(call(repo, "gate-delegate", tag_extra="model=fable", generic=False, env=env)) == "fable"


def test_sc2_no_model_named_keeps_the_tier(tmp_path):
    repo = make_repo(tmp_path)
    say(repo, "review the diff please")
    res = call(repo, "tech-reviewer")
    assert model_of(res) == "opus" and res["receipt"]["model_source"] == "tier"


def test_sc3_agent_filled_model_without_user_words_is_overridden_by_the_tier(tmp_path):
    repo = make_repo(tmp_path)
    res = call(repo, "tech-reviewer", model="fable")
    assert model_of(res) == "opus" and res["receipt"]["model_source"] == "tier"
    res = call(repo, "tech-reviewer", tag_extra="model=fable")
    assert model_of(res) == "opus"


def test_sc4_locked_role_rejects_another_model_even_one_the_user_named(tmp_path):
    repo = make_repo(tmp_path)
    say(repo, "Sonnet làm, Opus giám sát")
    assert model_of(call(repo, "tech-reviewer", tag_extra="model=opus")) == "opus"
    assert denied(call(repo, "tech-reviewer", tag_extra="model=sonnet"), "user_model_mismatch")


def test_sc5_locked_role_without_a_model_is_filled_by_the_hook(tmp_path):
    repo = make_repo(tmp_path)
    say(repo, "Opus giám sát")
    call(repo, "tech-reviewer", tag_extra="model=opus")
    res = call(repo, "tech-reviewer")
    assert model_of(res) == "opus" and res["receipt"]["model_source"] == "locked"


def test_sc6_scope_with_an_unlocked_role_and_no_model_is_denied_with_a_quote(tmp_path):
    repo = make_repo(tmp_path)
    say(repo, "cho Fable review nhé")
    res = call(repo, "implementer")
    assert denied(res, "user_model_unassigned")
    reason = out_of(res)["permissionDecisionReason"]
    assert "«Fable»" in reason and "claude-fable-5-2" in reason


def test_model_outside_the_named_set_is_a_mismatch(tmp_path):
    repo = make_repo(tmp_path)
    say(repo, "Fable review")
    assert denied(call(repo, "implementer", tag_extra="model=haiku"), "user_model_mismatch")
    assert denied(call(repo, "implementer", model="haiku", generic=False), "user_model_unassigned")  # tool_input.model alone never locks


def test_sc7_tier_fallback_only_for_an_unlocked_role(tmp_path):
    repo = make_repo(tmp_path)
    say(repo, "Opus giám sát")
    res = call(repo, "implementer", tag_extra="model=tier reason=no_reply")
    assert model_of(res) == "sonnet" and res["receipt"]["model_source"] == "tier_fallback"
    assert "tier" in res["output"].get("systemMessage", "") or any("tier" in w for w in res["warnings"])
    call(repo, "tech-reviewer", tag_extra="model=opus")
    assert denied(call(repo, "tech-reviewer", tag_extra="model=tier reason=no_reply"), "user_model_locked")
    assert denied(call(repo, "qa", tag_extra="model=tier reason=because"), "role_tag_malformed")


# --- explicit form, direct, broken table ----------------------------------------------------------------------------


def test_explicit_role_equals_model_locks_without_the_agent(tmp_path):
    repo = make_repo(tmp_path)
    say(repo, "tech-reviewer=opus, gate-delegate=fable 5.2, nobody=haiku")
    res = call(repo, "tech-reviewer")
    assert model_of(res) == "opus" and res["receipt"]["model_source"] == "locked"
    assert model_of(call(repo, "gate-delegate")) == "fable"
    scope = um.load_scope(SID)
    assert scope["map"]["tech-reviewer"]["source"] == "user_explicit" and "nobody" not in scope["map"]


def test_user_lock_wins_even_when_the_tier_table_is_broken(tmp_path):
    repo = make_repo(tmp_path)
    broken = tmp_path / "broken.json"
    broken.write_text("{ nope", encoding="utf-8")
    env = standalone_env(table=broken)
    say(repo, "gate-delegate=fable", env=env)
    assert model_of(call(repo, "gate-delegate", env=env)) == "fable"


def test_direct_inside_a_scope_passes_with_a_flag_and_a_warning(tmp_path):
    repo = make_repo(tmp_path)
    say(repo, "Opus giám sát")
    res = call(repo, "direct")
    assert res["receipt"]["decision"] == "pass_direct" and res["receipt"]["in_user_scope"] is True
    assert any("direct" in w for w in res["warnings"])


# --- SC8, SC14: lifetime --------------------------------------------------------------------------------------------


def test_sc8_follow_up_without_a_model_keeps_the_scope_and_cancel_drops_it(tmp_path):
    repo = make_repo(tmp_path)
    say(repo, "Opus giám sát")
    call(repo, "tech-reviewer", tag_extra="model=opus")
    say(repo, "ok tiếp đi")
    assert call(repo, "tech-reviewer")["receipt"]["model_source"] == "locked"
    out = say(repo, "thôi, về tier nhé")
    assert "tier" in out["hookSpecificOutput"]["additionalContext"]
    assert um.load_scope(SID) is None
    assert call(repo, "tech-reviewer", model="fable")["receipt"]["model_source"] == "tier"


def test_sc8_bound_sprint_scope_ends_when_the_sprint_closes_and_merges_corrections(tmp_path):
    repo, progress = sprint_repo(tmp_path)
    say(repo, "Sonnet làm, Opus giám sát, Fable chốt cổng")
    call(repo, "implementer", tag_extra="model=sonnet sprint=SPR-07")
    assert um.load_scope(SID)["sprint"] == "SPR-07"
    say(repo, "à, chốt cổng dùng Opus thôi")  # a correction inside the sprint merges, it does not wipe the locks
    assert call(repo, "implementer")["receipt"]["model_source"] == "locked"
    progress.write_text("---\nsprint: SPR-07\nstatus: done\ntitle: demo\n---\n", encoding="utf-8")
    assert call(repo, "implementer")["receipt"]["model_source"] == "tier"


def test_binding_to_a_sprint_that_is_not_open_is_refused(tmp_path):
    repo, _ = sprint_repo(tmp_path)
    say(repo, "Opus giám sát")
    assert denied(call(repo, "tech-reviewer", tag_extra="model=opus sprint=SPR-99"), "user_scope_sprint_unknown")


def test_sc14_unbound_scope_new_assignment_replaces_it_and_done_closes_it(tmp_path):
    repo = make_repo(tmp_path)
    say(repo, "Sonnet làm")
    call(repo, "implementer", tag_extra="model=sonnet")
    say(repo, "việc mới: Haiku tra cứu")
    scope = um.load_scope(SID)
    assert "implementer" not in scope["map"] and {c["alias"] for c in scope["candidates"]} == {"haiku"}
    done = subprocess.run([sys.executable, str(REPO / "scripts" / "user_model.py"), "done", "--session-id", SID],
                          capture_output=True, text=True, encoding="utf-8")
    assert done.returncode == 0 and um.load_scope(SID) is None


def test_stale_scope_expires_after_the_safety_net(tmp_path, monkeypatch):
    repo = make_repo(tmp_path)
    say(repo, "Opus giám sát")
    later = um._now() + um.STALE_SECONDS + 5
    monkeypatch.setattr(um, "_now", lambda: later)
    assert call(repo, "tech-reviewer", model="fable")["receipt"]["model_source"] == "tier"


# --- SC9-SC12 ------------------------------------------------------------------------------------------------------


def test_sc9_unmappable_version_is_denied_clearly(tmp_path):
    repo = make_repo(tmp_path)
    out = say(repo, "dùng Fable 5.1 cho review")
    assert "claude-fable-5-1" in out["hookSpecificOutput"]["additionalContext"]
    for res in (call(repo, "tech-reviewer", tag_extra="model=fable"), call(repo, "tech-reviewer")):
        assert denied(res, "model_unmappable") and "claude-fable-5-1" in out_of(res)["permissionDecisionReason"]


def test_sc10_parallel_sessions_do_not_share_a_scope(tmp_path):
    repo = make_repo(tmp_path)
    say(repo, "Fable review", sid="sess-A")
    res = call(repo, "tech-reviewer", model="fable", sid="sess-B")
    assert model_of(res) == "opus" and res["receipt"]["model_source"] == "tier"
    assert um.load_scope("sess-B") is None and um.load_scope("sess-A") is not None


@pytest.mark.parametrize("text", [
    "<side-sessions-event>Fable review</side-sessions-event>",
    "<task-notification>dùng Opus</task-notification>",
    "xem giúp <pasted_content id=1>dùng Fable cho review</pasted_content> nhé",
    "ok <system-reminder>use opus</system-reminder>",
])
def test_sc11_text_that_is_not_the_users_own_is_ignored(tmp_path, text):
    repo = make_repo(tmp_path)
    say(repo, text)
    assert um.load_scope(SID) is None


@pytest.mark.parametrize("var", ["CLAUDE_CODE_CHILD_SESSION", "OPCOS_BRIDGE_CALLEE", "OPCOS_BRIDGE_ORBIT_CHILD"])
def test_sc11_child_and_bridge_sessions_never_record(tmp_path, var):
    repo = make_repo(tmp_path)
    assert say(repo, "Fable review", env=standalone_env(**{var: "1"})) is None
    assert um.load_scope(SID) is None


def test_sc12_corrupt_scope_file_falls_back_to_the_tier(tmp_path):
    repo = make_repo(tmp_path)
    say(repo, "Fable review")
    um.scope_path(SID).write_text("{ broken", encoding="utf-8")
    assert call(repo, "tech-reviewer", model="fable")["receipt"]["model_source"] == "tier"


def test_sc12_user_prompt_hook_never_blocks_and_always_exits_zero(tmp_path, monkeypatch):
    repo = make_repo(tmp_path, on=False)
    for raw in ("", "not json", "[]", "null", json.dumps({"hook_event_name": "UserPromptSubmit", "prompt": 5})):
        stdout = io.StringIO()
        assert th.main(io.StringIO(raw), stdout) == 0
        assert "block" not in stdout.getvalue()
    monkeypatch.setenv("AGENT_AGILE_TIERS", str(DEFAULTS))
    stdout = io.StringIO()
    event = {"hook_event_name": "UserPromptSubmit", "prompt": "Fable review", "session_id": SID, "cwd": str(repo)}
    assert th.main(io.StringIO(json.dumps(event)), stdout) == 0
    out = json.loads(stdout.getvalue())
    assert out["hookSpecificOutput"]["hookEventName"] == "UserPromptSubmit" and "decision" not in out
    assert "claude-fable-5-2" in out["hookSpecificOutput"]["additionalContext"]  # agile OFF: still recorded and reminded
    assert um.load_scope(SID) is not None


def test_agile_off_pretooluse_still_sleeps_with_a_scope(tmp_path):
    repo = make_repo(tmp_path, on=False)
    say(repo, "Fable review")
    assert call(repo, "tech-reviewer", model="fable") is None


def test_context_tells_the_agent_to_confirm_and_how_to_declare(tmp_path):
    repo = make_repo(tmp_path)
    ctx = say(repo, "Sonnet làm, Opus giám sát")["hookSpecificOutput"]["additionalContext"]
    assert "[AAT role=" in ctx and "model=" in ctx and "xác nhận" in ctx and um.load_scope(SID)["scope_id"] in ctx


# --- FR11: child sessions read the mapping by scope ------------------------------------------------------------------


def test_fr11_child_session_reads_locked_roles_of_the_root_scope(tmp_path):
    repo, _ = sprint_repo(tmp_path)
    say(repo, "Sonnet làm, Opus giám sát")
    call(repo, "tech-reviewer", tag_extra="model=opus sprint=SPR-07")
    scope_id = um.load_scope(SID)["scope_id"]
    child_env = standalone_env(CLAUDE_CODE_CHILD_SESSION="1")
    card = f"scope={scope_id} sprint=SPR-07"
    res = call(repo, "tech-reviewer", tag_extra=card, sid="child-1", env=child_env)
    assert model_of(res) == "opus" and res["receipt"]["model_source"] == "locked" and res["receipt"]["scope_id"] == scope_id
    assert denied(call(repo, "implementer", tag_extra=f"{card} model=sonnet", sid="child-1", env=child_env),
                  "user_scope_role_unassigned")
    assert denied(call(repo, "tech-reviewer", tag_extra=f"{card} model=sonnet", sid="child-1", env=child_env),
                  "user_model_mismatch")
    plain = call(repo, "tech-reviewer", model="fable", sid="child-2", env=child_env)
    assert model_of(plain) == "opus" and plain["receipt"]["model_source"] == "tier"  # no scope declared: tier
    res = call(repo, "tech-reviewer", tag_extra="scope=um-00000000 sprint=SPR-07", sid="child-3", env=child_env)
    assert model_of(res) == "opus" and any("scope" in w for w in res["warnings"])  # unknown scope in a child: tier + warning
    assert res["receipt"]["model_source"] == "tier_fallback"


def test_co1_child_reads_only_a_sprint_bound_scope_of_the_sprint_it_declares(tmp_path):
    repo = make_repo(tmp_path)
    say(repo, "Opus giám sát")
    call(repo, "tech-reviewer", tag_extra="model=opus")
    unbound = um.load_scope(SID)["scope_id"]
    child_env = standalone_env(CLAUDE_CODE_CHILD_SESSION="1")
    assert denied(call(repo, "tech-reviewer", tag_extra=f"scope={unbound}", sid="child-9", env=child_env), "user_scope_unbound")
    srepo, _ = sprint_repo(tmp_path / "s")
    say(srepo, "Opus giám sát", sid="sess-s")
    call(srepo, "tech-reviewer", tag_extra="model=opus sprint=SPR-07", sid="sess-s")
    bound = um.load_scope("sess-s")["scope_id"]
    assert denied(call(srepo, "tech-reviewer", tag_extra=f"scope={bound}", sid="child-8", env=child_env), "user_scope_sprint_mismatch")
    assert denied(call(srepo, "tech-reviewer", tag_extra=f"scope={bound} sprint=SPR-99", sid="child-8", env=child_env),
                  "user_scope_sprint_mismatch")
    assert model_of(call(srepo, "tech-reviewer", tag_extra=f"scope={bound} sprint=SPR-07", sid="child-8", env=child_env)) == "opus"


def test_nested_subagent_call_uses_the_root_session_scope(tmp_path):
    repo = make_repo(tmp_path)
    say(repo, "Opus giám sát")
    call(repo, "tech-reviewer", tag_extra="model=opus")
    assert model_of(call(repo, "tech-reviewer", agent_id="a-nested")) == "opus"


def test_hooks_json_registers_user_prompt_submit():
    config = json.loads((REPO / "hooks" / "hooks.json").read_text(encoding="utf-8"))
    entry = config["hooks"]["UserPromptSubmit"]
    assert entry == [{"hooks": [{"type": "command", "command": "python", "args": ["${CLAUDE_PLUGIN_ROOT}/scripts/tier_hook.py"], "timeout": 10}]}]


# --- security review round 1 (RF1-RF6) -------------------------------------------------------------------------------


def test_rf1_root_session_cannot_escape_its_lock_with_a_fake_or_foreign_scope(tmp_path):
    repo = make_repo(tmp_path)
    say(repo, "implementer=haiku")
    assert denied(call(repo, "implementer", tag_extra="scope=um-00000000"), "user_scope_foreign")
    say(repo, "tech-reviewer=opus", sid="sess-other")
    other = um.load_scope("sess-other")["scope_id"]
    assert denied(call(repo, "implementer", tag_extra=f"scope={other}"), "user_scope_foreign")
    fresh = make_repo(tmp_path / "fresh")
    assert denied(call(fresh, "tech-reviewer", tag_extra=f"scope={other}", sid="sess-nothing"), "user_scope_foreign")
    own = um.load_scope(SID)["scope_id"]
    assert model_of(call(repo, "implementer", tag_extra=f"scope={own}")) == "haiku"


def test_rf1_child_with_a_closed_scope_falls_back_and_says_so(tmp_path):
    repo = make_repo(tmp_path)
    res = call(repo, "tech-reviewer", tag_extra="scope=um-00000000", sid="child-9", env=standalone_env(CLAUDE_CODE_CHILD_SESSION="1"))
    assert model_of(res) == "opus" and res["receipt"]["model_source"] == "tier_fallback"


def test_rf2_quote_is_only_the_matched_words_never_the_text_around_them(tmp_path):
    repo = make_repo(tmp_path)
    say(repo, "dùng opus nhé, token ghp_abcdefghijklmnopqrstuvwxyz0123456789 để push")
    res = call(repo, "tech-reviewer", tag_extra="model=opus")
    assert "ghp_" not in json.dumps(res["receipt"]) and "ghp_" not in um.scope_path(SID).read_text(encoding="utf-8")
    assert res["receipt"]["user_model_quote"] == "opus"


def test_rf3_long_prompt_with_many_open_tags_stays_fast():
    import time
    text = "<system-reminder>" * 20000 + " dùng opus"
    start = time.perf_counter()
    um.clean_prompt(text)
    assert time.perf_counter() - start < 1.0


def test_rf4_negated_model_is_not_a_candidate(tmp_path):
    repo = make_repo(tmp_path)
    ctx = say(repo, "đừng dùng opus nhé, Sonnet làm")["hookSpecificOutput"]["additionalContext"]
    assert {c["alias"] for c in um.load_scope(SID)["candidates"]} == {"sonnet"} and "opus" in ctx
    assert denied(call(repo, "tech-reviewer", tag_extra="model=opus"), "user_model_mismatch")


def test_rf5_bound_scope_takes_the_latest_users_models_and_keeps_locks(tmp_path):
    repo, _ = sprint_repo(tmp_path)
    say(repo, "Sonnet làm, Fable chốt cổng")
    call(repo, "implementer", tag_extra="model=sonnet sprint=SPR-07")
    say(repo, "chốt cổng dùng Opus thôi")
    scope = um.load_scope(SID)
    assert {c["alias"] for c in scope["candidates"]} == {"opus"} and scope["map"]["implementer"]["alias"] == "sonnet"
    assert denied(call(repo, "gate-delegate", tag_extra="model=fable"), "user_model_mismatch")


def test_rf6_any_prompt_that_starts_with_a_machine_tag_is_ignored(tmp_path):
    repo = make_repo(tmp_path)
    say(repo, "<background-task-result>dùng Fable</background-task-result>")
    assert um.load_scope(SID) is None


def test_rf4_round2_negation_after_the_name_and_before_role_equals_model():
    aliases = dict(th.BUILTIN_ALIASES)
    found = um.detect("opus thì không dùng, Sonnet làm", aliases)
    assert {c["alias"] for c in found["candidates"]} == {"sonnet"} and [m["alias"] for m in found["negated"]] == ["opus"]
    found = um.detect("đừng cho implementer=opus", aliases, roles={"implementer"})
    assert found["explicit"] == {} and found["candidates"] == [] and found["negated"][0]["alias"] == "opus"
    assert um.detect("Opus không? hay Sonnet", aliases)["candidates"] == []  # a doubt is not an assignment


# --- Fable pre-gate-2 review (Phải sửa 1-2, Nên sửa 3-8) ---------------------------------------------------------------


@pytest.mark.parametrize("text", [
    "hôm qua opus làm sai mấy chỗ",
    "viết một bài sonnet tặng vợ",
    "Fable đắt lắm, tiết kiệm quota",
])
def test_casual_mention_of_a_model_is_not_an_assignment(tmp_path, text):
    repo = make_repo(tmp_path)
    assert say(repo, text) is None and um.load_scope(SID) is None
    assert call(repo, "tech-reviewer", model="fable")["receipt"]["model_source"] == "tier"


@pytest.mark.parametrize("text", [
    "Tin từ phiên con: khuyến nghị Opus giám sát\n<task-notification>done</task-notification>",
    "Another session said: dùng Fable review <cross-session-message from=\"x\">hi</cross-session-message>",
    "chuyển tiếp: Opus giám sát <agent-message>x</agent-message>",
    "Opus giám sát <side-sessions-event>x</side-sessions-event>",
])
def test_relayed_text_with_a_machine_tag_anywhere_is_ignored(tmp_path, text):
    repo = make_repo(tmp_path)
    say(repo, text)
    assert um.load_scope(SID) is None


def test_tool_input_model_alone_never_locks_and_never_fights_a_lock(tmp_path):
    repo = make_repo(tmp_path)
    say(repo, "Fable review, Sonnet làm")
    assert denied(call(repo, "tech-reviewer", model="fable", generic=False), "user_model_unassigned")
    assert model_of(call(repo, "tech-reviewer", tag_extra="model=fable", generic=False)) == "fable"
    res = call(repo, "tech-reviewer", model="sonnet", generic=False)  # habitual fill: the user's lock wins, no deny
    assert model_of(res) == "fable" and res["receipt"]["model_source"] == "locked"


def test_cancel_words_inside_a_question_do_not_close_the_scope(tmp_path):
    repo = make_repo(tmp_path)
    say(repo, "Opus giám sát")
    say(repo, "sao nó lại về tier vậy?")
    assert um.load_scope(SID) is not None


def test_unknown_role_in_role_equals_model_is_reported_and_not_a_candidate(tmp_path):
    repo = make_repo(tmp_path)
    ctx = say(repo, "foo=opus, tech-reviewer=fable")["hookSpecificOutput"]["additionalContext"]
    assert "foo" in ctx and {c["alias"] for c in um.load_scope(SID)["candidates"]} == {"fable"}
    assert "foo" not in (um.load_scope(SID)["quote"] or "")


def test_model_outside_claude_is_reported_not_silently_dropped(tmp_path):
    repo = make_repo(tmp_path)
    out = say(repo, "dùng GPT-5.5 review")
    assert out is not None and "GPT-5.5" in out["hookSpecificOutput"]["additionalContext"] and um.load_scope(SID) is None


def test_unreadable_sprint_check_keeps_the_file_and_warns(tmp_path, monkeypatch):
    repo, _ = sprint_repo(tmp_path)
    say(repo, "Opus giám sát")
    call(repo, "tech-reviewer", tag_extra="model=opus sprint=SPR-07")

    def boom(_project):
        raise OSError("disk")

    monkeypatch.setattr(st, "open_sprints", boom)
    res = call(repo, "tech-reviewer")
    assert res["receipt"]["model_source"] == "tier" and any("unreadable" in w or "kiểm" in w for w in res["warnings"])
    assert um.scope_path(SID).exists()


def test_catalog_is_not_loaded_for_child_sessions_or_prompts_without_a_model(tmp_path, monkeypatch):
    repo = make_repo(tmp_path)

    def boom(_path):
        raise AssertionError("catalog loaded")

    monkeypatch.setattr(th.tr, "load_catalog", boom)
    assert say(repo, "ok tiếp đi") is None
    assert say(repo, "Fable review", env=standalone_env(CLAUDE_CODE_CHILD_SESSION="1")) is None
