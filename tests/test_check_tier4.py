"""Kiểm cổng Tier 4 bằng hồ sơ, phán quyết và sổ thử trong thư mục tạm."""

from __future__ import annotations

import os
import shutil
import subprocess
import unicodedata
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path

import pytest

import check
from conftest import FIXTURES, write_lf
from test_check import DELEGATION_RECORD, delegate_plan, delegate_report, make_sprint
from test_tier4_bundle import commit, git, timed_cli
from tier4_bundle import bundle_hash

TIER4 = FIXTURES / "tier4"
SPRINT = Path("docs/plans/sprint-auth")
VERDICT = "evidence/GATE-{}-VERDICT.md"
MODEL = "claude-fable-5-2"
TIER4_RECORD = DELEGATION_RECORD.replace("- Lời cấp:", "- **Lời cấp:**")
GATE_AT = "2026-12-21 10:00 +07:00"
ROW_AT = "2026-12-21T09:30:00+07:00"
EFFECTIVE_AT = "2026-12-20T10:00:00+07:00"
RULE = "gate-tier4-invalid"
FLOOR_TABLE = (
    "\n## File luật và file sàn cứng sẽ chạm\n\n"
    "| File | Phạm vi |\n| --- | --- |\n| `method/agile.md` | Mẫu |\n"
)


class FixtureClock(datetime):
    @classmethod
    def now(cls, tz=None):
        return datetime(2027, 1, 16, tzinfo=timezone.utc).astimezone(tz)


def replace(path, old, new):
    text = path.read_text(encoding="utf-8")
    assert old in text
    write_lf(path, text.replace(old, new, 1))


def configure_gate(sprint, gate=1, *, value="approved", verdict=None, label="duyệt Tier 4:"):
    kind = "plan" if gate == 1 else "report"
    file = sprint / f"{kind.upper()}.md"
    source = TIER4 / "sprint-auth" / file.name
    relative = VERDICT.format(gate)
    quote = f"{label} {(SPRINT / relative).as_posix()}"
    prefix = f"gate_{gate}"
    verdict_line = "" if verdict is None else f"verdict: {verdict}\n"
    text = source.read_text(encoding="utf-8")
    start = text.index(f"{prefix}: pending")
    end = text.index("\n---", start)
    write_lf(file, text[:start] + (
        f"{verdict_line}{prefix}: {value}\n{prefix}_mode: tier4\n"
        f"{prefix}_at: {GATE_AT}\n{prefix}_quote: \"{quote}\"\n"
    ).rstrip("\n") + text[end:] + TIER4_RECORD)
    write_lf(sprint / relative, quote + "\n\nPhán quyết thử.\n")
    return file


def append_row(sprint, ledger, *, gate=1, at=ROW_AT, model=MODEL, verdict="Đạt",
               path=None, subject=None, omit_subject=False):
    relative = SPRINT / VERDICT.format(gate)
    subject = subject or sha256((sprint / "SPEC.md").read_bytes()).hexdigest()
    result = timed_cli(
        sprint.parents[2], "ledger-row", "--at", at, "--task", f"Cổng {gate}",
        "--item", "2", "--verdict", verdict, "--verdict-file", str(relative),
        "--subject-sha", subject, "--session", "fixture-session", "--model", model,
    )
    assert result.returncode == 0, result.stderr
    row = result.stdout.strip()
    if path is not None:
        cells = row.strip("|").split("|")
        cells[4] = f" {path} "
        row = "|" + "|".join(cells) + "|"
    if omit_subject:
        row = row.replace(f"| {subject} |", "| — |", 1)
    heading = "\n\n## Câu cấp mới"
    replace(ledger, heading, "\n" + row + heading)


@pytest.fixture
def dossier(tmp_path, monkeypatch):
    for name in list(os.environ):
        if name in {"GIT_DIR", "GIT_WORK_TREE", "GIT_COMMON_DIR", "GIT_INDEX_FILE",
                    "GIT_CEILING_DIRECTORIES"}:
            monkeypatch.delenv(name)
    monkeypatch.delenv("AGENT_AGILE_TIERS", raising=False)
    monkeypatch.setattr(check, "datetime", FixtureClock)
    repo = tmp_path / "repo"
    repo.mkdir()
    subprocess.run(["git", "init", "-q", str(repo)], check=True, timeout=30,
                   stdin=subprocess.DEVNULL, capture_output=True)
    sprint = repo / SPRINT
    shutil.copytree(TIER4 / "sprint-auth", sprint)
    root = tmp_path / "opcos"
    ledger = root / "docs/plans/TIER4-APPROVALS.md"
    ledger.parent.mkdir(parents=True)
    text = (TIER4 / "ok.md").read_text(encoding="utf-8").rstrip()
    write_lf(ledger, text + f"\n- Hiệu lực việc 2. <!-- tier4:effective items=2 at={EFFECTIVE_AT} -->\n")
    monkeypatch.setenv("OPCOS_ROOT", str(root))
    plan = configure_gate(sprint)
    return sprint, plan, ledger


def findings(path, rule=RULE):
    return [f for f in check.check_paths([path]).findings if f.rule == rule]


def assert_mode_valid(path, gate=1):
    line = check.load_doc(path).key_line(f"gate_{gate}_mode")
    assert not [f.render() for f in findings(path, "frontmatter-value") if f.line == line]


def assert_invalid(path, message, *, key="gate_1_mode"):
    hits = findings(path)
    assert len(hits) == 1, [f.render() for f in hits]
    assert hits[0].line == check.load_doc(path).key_line(key)
    assert message in hits[0].render()


@pytest.mark.parametrize("label", ["duyệt Tier 4:", "Tier 4 approval:"])
def test_tier4_valid_pass(dossier, label):
    sprint, plan, ledger = dossier
    configure_gate(sprint, label=label)
    append_row(sprint, ledger)
    assert not findings(plan)
    assert_mode_valid(plan)


@pytest.mark.parametrize("gate,value", [(1, "changes_requested"), (2, "fail")])
def test_tier4_valid_fail_verdict(dossier, gate, value):
    sprint, _, ledger = dossier
    file = configure_gate(sprint, gate, value=value, verdict="fail" if gate == 2 else None)
    append_row(sprint, ledger, gate=gate, verdict="Không đạt")
    assert not findings(file)
    assert_mode_valid(file, gate)


def test_tier4_round2_uses_current_hash(dossier):
    sprint, plan, ledger = dossier
    append_row(sprint, ledger, verdict="Không đạt")
    verdict = sprint / VERDICT.format(1)
    replace(verdict, "Phán quyết thử.", "Phán quyết lần hai.")
    append_row(sprint, ledger)
    assert not findings(plan)
    assert_mode_valid(plan)


def test_tier4_rejects_secret_anywhere_in_dir(dossier):
    sprint, plan, _ = dossier
    write_lf(sprint / "NOTES.md", "---\nrisk_tags: [secret]\n---\n")
    assert_invalid(plan, "risk_tags")


def test_tier4_rejects_capitalized_secret_in_dir(dossier):
    sprint, plan, ledger = dossier
    write_lf(sprint / "NOTES.md", "---\nrisk_tags: [\" Secret \"]\n---\n")
    append_row(sprint, ledger)
    assert_invalid(plan, "không có secret")


def test_tier4_accepts_capitalized_auth_tag(dossier):
    sprint, plan, ledger = dossier
    replace(plan, "risk_tags: [auth]", "risk_tags: [AUTH]")
    replace(sprint / "SPEC.md", "risk_tags: [auth]", "risk_tags: []")
    append_row(sprint, ledger)
    assert not findings(plan)


def test_tier4_rejects_unknown_risk_tag_in_dir(dossier):
    sprint, plan, ledger = dossier
    write_lf(sprint / "NOTES.md", "---\nrisk_tags: [unknown]\n---\n")
    append_row(sprint, ledger)
    assert_invalid(plan, "risk_tags trong NOTES.md")


@pytest.mark.parametrize("target", ["gate_2", "verdict"])
def test_tier4_rejects_conditional_pass(dossier, target):
    sprint, _, _ = dossier
    report = configure_gate(sprint, 2, value="pass", verdict="pass")
    replace(report, f"{target}: pass", f"{target}: conditional_pass")
    assert_invalid(report, "conditional_pass", key="gate_2_mode")


def test_tier4_gate_at_missing(dossier):
    _, plan, _ = dossier
    replace(plan, f"gate_1_at: {GATE_AT}\n", "")
    assert_invalid(plan, "gate_1_at")


@pytest.mark.parametrize("unset", [True, False])
def test_tier4_missing_ledger(dossier, monkeypatch, unset):
    _, plan, ledger = dossier
    if unset:
        monkeypatch.delenv("OPCOS_ROOT")
    else:
        ledger.rename(ledger.with_suffix(".missing"))
    assert_invalid(plan, "sổ")


def test_tier4_row_sha_mismatch(dossier):
    sprint, plan, ledger = dossier
    append_row(sprint, ledger)
    replace(sprint / VERDICT.format(1), "Phán quyết thử.", "Phán quyết đã đổi.")
    assert_invalid(plan, "băm")


def test_tier4_verdict_first_line_mismatch(dossier):
    sprint, plan, ledger = dossier
    replace(sprint / VERDICT.format(1), "duyệt Tier 4:", "Tier 4 approval:")
    append_row(sprint, ledger)
    assert_invalid(plan, "dòng đầu evidence/GATE-1-VERDICT.md lệch gate_1_quote")


def test_tier4_row_of_other_gate_rejected(dossier):
    sprint, plan, ledger = dossier
    append_row(sprint, ledger, path=(SPRINT / VERDICT.format(2)).as_posix())
    assert_invalid(plan, "băm")


def test_tier4_other_root_still_matches(dossier):
    sprint, plan, ledger = dossier
    append_row(sprint, ledger, path=f"D:/other/repo/{(SPRINT / VERDICT.format(1)).as_posix()}")
    assert not findings(plan)
    assert_mode_valid(plan)


def test_tier4_wrong_model(dossier):
    sprint, plan, ledger = dossier
    append_row(sprint, ledger, model="other-model")
    assert_invalid(plan, "model")


@pytest.mark.parametrize("model", ["fable", "Claude Fable 5.2", "claude-fable-5-2"])
def test_tier4_signer_is_advisor(dossier, model):
    sprint, plan, ledger = dossier
    write_lf(sprint / "NOTES.md", f"---\nroles:\n  advisor: [T1, {model}]\n---\n")
    append_row(sprint, ledger)
    assert_invalid(plan, "advisor")


def test_tier4_signer_is_researcher(dossier):
    sprint, plan, ledger = dossier
    write_lf(sprint / "NOTES.md", f"---\nroles:\n  researcher: [T2, {MODEL}]\n---\n")
    append_row(sprint, ledger)
    assert_invalid(plan, "researcher")


def test_tier4_signer_is_dynamic_executor(dossier, tmp_path, monkeypatch):
    sprint, plan, ledger = dossier
    tiers = tmp_path / "tiers.json"
    write_lf(tiers, '{"roles": {"sample-specialist": {"category": "agile_specialist", "group": "executor"}}}')
    monkeypatch.setenv("AGENT_AGILE_TIERS", str(tiers))
    write_lf(sprint / "NOTES.md", f"---\nroles:\n  sample-specialist: [T2, {MODEL}]\n---\n")
    append_row(sprint, ledger)
    assert_invalid(plan, "sample-specialist")


@pytest.mark.parametrize("granted_model", [f"{MODEL}-preview", f"{MODEL}.preview"])
def test_tier4_grant_model_suffix_does_not_hide_advisor(dossier, granted_model):
    sprint, plan, ledger = dossier
    write_lf(ledger, ledger.read_text(encoding="utf-8").replace(MODEL, granted_model))
    write_lf(sprint / "NOTES.md", f"---\nroles:\n  advisor: [T1, {MODEL}]\n---\n")
    append_row(sprint, ledger, model=granted_model)
    assert_invalid(plan, "advisor")


@pytest.mark.parametrize("granted_model", ["123", "claude-preview", "claude-200k"])
def test_tier4_grant_model_needs_distinctive_word(dossier, granted_model):
    sprint, plan, ledger = dossier
    write_lf(ledger, ledger.read_text(encoding="utf-8").replace(MODEL, granted_model))
    append_row(sprint, ledger, model=granted_model)
    assert_invalid(plan, "từ đặc trưng")


@pytest.mark.parametrize("granted_model", [f"{MODEL}[1m]", "claude[1M]-200k"])
def test_tier4_rejects_brackets_in_granted_model(dossier, granted_model):
    sprint, plan, ledger = dossier
    write_lf(ledger, ledger.read_text(encoding="utf-8").replace(MODEL, granted_model))
    relative = SPRINT / VERDICT.format(1)
    result = timed_cli(
        sprint.parents[2], "ledger-row", "--at", ROW_AT, "--task", "Cổng 1",
        "--item", "2", "--verdict", "Đạt", "--verdict-file", str(relative),
        "--subject-sha", sha256((sprint / "SPEC.md").read_bytes()).hexdigest(),
        "--session", "fixture-session", "--model", granted_model,
    )
    assert result.returncode == 3
    assert result.stderr.startswith("bad_value")
    assert result.stdout == ""
    assert_invalid(plan, "bad_value")


def test_tier4_allows_different_execution_model(dossier):
    sprint, plan, ledger = dossier
    write_lf(sprint / "NOTES.md", "---\nroles:\n  implementer: [T2, gpt-6.2-sol]\n---\n")
    append_row(sprint, ledger)
    assert not findings(plan)


@pytest.mark.parametrize("context_size", ["1m", "200K"])
def test_tier4_allows_different_execution_model_with_context_size(dossier, context_size):
    sprint, plan, ledger = dossier
    write_lf(sprint / "NOTES.md", (
        f'---\nroles:\n  implementer: [T2, "claude-opus-5-5[{context_size}]"]\n---\n'
    ))
    append_row(sprint, ledger)
    assert not (hits := findings(plan)), [f.render() for f in hits]


def test_tier4_rejects_same_advisor_model_with_context_size(dossier):
    sprint, plan, ledger = dossier
    write_lf(sprint / "NOTES.md", f'---\nroles:\n  advisor: [T1, "{MODEL}[1m]"]\n---\n')
    append_row(sprint, ledger)
    assert_invalid(plan, "advisor")


@pytest.mark.parametrize("model", [MODEL, "claude-opus-4-8"])
def test_tier4_regrant_checks_model_at_both_times(dossier, model):
    sprint, plan, ledger = dossier
    marker = f"- Hiệu lực việc 2. <!-- tier4:effective items=2 at={EFFECTIVE_AT} -->\n"
    replace(ledger, marker, marker + (
        "- Cấp lại. <!-- tier4:grant id=G2 model=claude-opus-4-8"
        " granted=2026-12-21T09:45:00+07:00 expires=2027-01-15T00:00:00+07:00 items=2 -->\n"
    ))
    append_row(sprint, ledger, model=model)
    assert_invalid(plan, "(grant_model_mismatch)")


def test_tier4_not_yet_granted_reports_grant_state(dossier):
    sprint, plan, ledger = dossier
    replace(plan, GATE_AT, "2026-12-14 10:00 +07:00")
    append_row(sprint, ledger, at="2026-12-14T09:30:00+07:00")
    assert_invalid(plan, "lời cấp Tier 4 không hợp lệ (not_yet)")


def test_tier4_expired_grant(dossier):
    sprint, plan, ledger = dossier
    replace(plan, GATE_AT, "2027-01-14 10:00 +07:00")
    append_row(sprint, ledger, at="2027-01-14T09:30:00+07:00")
    assert_invalid(plan, "expired")


@pytest.mark.parametrize("row_time", ["09:30", "11:00"])
def test_tier4_date_only_gate_checks_item_effectiveness_at_signing(dossier, row_time):
    sprint, plan, ledger = dossier
    replace(plan, GATE_AT, "2026-12-20")
    append_row(sprint, ledger, at=f"2026-12-20T{row_time}:00+07:00")
    if row_time == "09:30":
        assert_invalid(plan, "(item2_not_effective)")
    else:
        assert not findings(plan)


def test_tier4_same_day_expiry_is_expired(dossier):
    sprint, plan, ledger = dossier
    replace(plan, GATE_AT, "2027-01-14")
    append_row(sprint, ledger, at="2027-01-14T00:30:00+07:00")
    assert_invalid(plan, "expired")


def test_tier4_floor_file_routes_to_human(dossier):
    sprint, plan, ledger = dossier
    write_lf(plan, plan.read_text(encoding="utf-8") + (
        "\n## File luật và file sàn cứng sẽ chạm\n\n"
        "| File | Phạm vi |\n| --- | --- |\n| `AGENTS.md` | Mẫu |\n"
    ))
    append_row(sprint, ledger)
    hits = findings(plan, "gate-route-floor")
    assert len(hits) == 1
    assert "gate_1_mode: tier4" in hits[0].render()
    assert not findings(plan)


def test_tier4_gate2_routes_to_human_if_plan_declarations_unreadable(dossier):
    sprint, plan, _ = dossier
    report = configure_gate(sprint, 2, value="pass", verdict="pass")
    replace(report, "gate_2: pass", "gate_2: pending")
    plan.write_bytes(b"\xff")
    (hit,) = findings(report, "gate-route-floor")
    assert hit.line == check.load_doc(report).key_line("gate_2_mode")
    assert "không đọc được khai báo file trong PLAN.md" in hit.message
    assert "chuyển cổng người" in hit.message


@pytest.mark.parametrize("source", ["PLAN.md", "SPRINT.md"])
def test_tier4_gate2_floor_in_plan_routes_to_human(dossier, source):
    sprint, _, ledger = dossier
    declarations = sprint / source
    original = declarations.read_text(encoding="utf-8") if declarations.exists() else "# Sprint mẫu\n"
    write_lf(declarations, original + FLOOR_TABLE)
    report = configure_gate(sprint, 2, value="pass", verdict="pass")
    append_row(sprint, ledger, gate=2)
    assert not findings(report)
    (hit,) = findings(report, "gate-route-floor")
    assert hit.line == check.load_doc(report).key_line("gate_2_mode")
    assert "method/agile.md" in hit.message


def test_delegated_gate2_floor_in_plan_routes_to_human(tmp_path):
    sprint = make_sprint(tmp_path)
    delegate_report(sprint)
    plan = sprint / "PLAN.md"
    report = sprint / "REPORT.md"
    write_lf(plan, plan.read_text(encoding="utf-8") + FLOOR_TABLE)
    (hit,) = findings(report, "gate-route-floor")
    assert "gate_2_mode: delegated" in hit.message
    assert "method/agile.md" in hit.message


def test_tier4_committed_lf_verdict_also_accepts_crlf_checkout(dossier):
    sprint, plan, ledger = dossier
    repo = sprint.parents[2]
    git(repo, "config", "--local", "user.name", "Tier 4 Fixture")
    git(repo, "config", "--local", "user.email", "tier4@example.invalid")
    git(repo, "config", "--local", "commit.gpgsign", "false")
    git(repo, "config", "--local", "core.autocrlf", "false")
    commit(repo, SPRINT.as_posix())
    subject, _ = bundle_hash(sprint, 1)
    append_row(sprint, ledger, subject=subject)
    verdict = sprint / VERDICT.format(1)
    verdict.write_bytes(verdict.read_bytes().replace(b"\n", b"\r\n"))

    result = timed_cli(repo, "verify", str(sprint), "--gate", "1", now="2026-12-21T12:00:00+07:00")
    assert (findings(plan), result.returncode) == ([], 0), result.stderr


def prepare_tier4_comparison(dossier, row_time, markers, *, expire_g1=False):
    sprint, plan, ledger = dossier
    repo = sprint.parents[2]
    replace(plan, GATE_AT, "2026-12-21 12:00 +07:00")
    for key, value in [("user.name", "Tier 4 Fixture"), ("user.email", "tier4@example.invalid"),
                       ("commit.gpgsign", "false"), ("core.autocrlf", "false")]:
        git(repo, "config", "--local", key, value)
    commit(repo, SPRINT.as_posix())
    subject, _ = bundle_hash(sprint, 1)
    append_row(sprint, ledger, at=f"2026-12-21T{row_time}:00+07:00", subject=subject)
    if expire_g1:
        replace(ledger, "expires=2027-01-14T00:00:00+07:00", "expires=2026-12-21T11:00:00+07:00")
    for marker in markers:
        fields = " ".join(
            field.partition("=")[0] + f"=2026-12-21T{field.partition('=')[2]}:00+07:00"
            if field.startswith(("at=", "granted=", "expires=")) else field
            for field in marker.split()
        )
        with ledger.open("a", encoding="utf-8", newline="\n") as stream:
            stream.write(f"- Ghi sổ. <!-- tier4:{fields} -->\n")


@pytest.mark.parametrize(
    ("row_time", "markers", "reason"),
    [
        ("09:00", (), None),
        ("09:00", ("revoke grant=G1 at=08:00",), "revoked"),
        ("09:00", ("revoke grant=G1 at=12:00",), "revoked"),
        ("09:00", ("suspend at=10:00", "resume at=11:00"), "suspended"),
        ("09:00", ("suspend at=09:00", "resume at=09:00"), "suspended"),
        ("09:00", ("suspend at=08:00", "resume at=08:00"), "suspended"),
        ("09:00", ("resume at=08:00", "suspend at=08:00"), "suspended"),
        ("09:00", ("revoke grant=G1 at=13:00",), "revoked"),
        ("09:00", ("suspend at=13:00",), "suspended"),
        ("09:00", ("suspend at=08:00", "resume at=10:00"), "suspended"),
        (
            "11:00",
            (
                "revoke grant=G1 at=09:00",
                f"grant id=G2 model={MODEL} granted=10:00 expires=13:00 items=2",
            ),
            None,
        ),
        (
            "09:00",
            (
                f"grant id=G2 model={MODEL} granted=10:00 expires=15:00 items=2",
                "revoke grant=G2 at=11:00",
                f"grant id=G3 model={MODEL} granted=11:30 expires=15:00 items=2",
            ),
            "revoked",
        ),
        (
            "09:00",
            (f"grant id=G2 model={MODEL} granted=10:00 expires=15:00 items=2", "revoke grant=G2 at=11:00"),
            "revoked",
        ),
        ("09:00", ("grant id=G2 model=claude-opus-4-8 granted=10:00 expires=15:00 items=2",),
         "grant_model_mismatch"),
        ("09:00", (f"grant id=G2 model={MODEL} granted=10:00 expires=15:00 items=3",),
         "item2_not_effective"),
        # Fable quyết hết hạn lúc dùng chặn cả hai lệnh kiểm.
        ("09:00", (), "expired"),
        ("09:00", (f"grant id=G2 model={MODEL} granted=11:30 expires=15:00 items=2",), "expired"),
        ("12:01", (), "bad_value"),
    ],
    ids=["no-stop", "revoke-before-signing", "revoke-at-gate", "suspend-resume",
         "stop-at-signing", "tie-suspend-first", "tie-resume-first", "future-revoke", "future-suspend",
         "signed-while-suspended", "new-grant-after-revoke",
         "revoked-intermediate-grant", "revoked-replacement-grant", "new-grant-changes-model",
         "new-grant-removes-item", "expired-after-signing", "regrant-after-expiry", "future-row"],
)
def test_tier4_verify_and_check_signing_state(dossier, monkeypatch, row_time, markers, reason):
    class GateClock(datetime):
        @classmethod
        def now(cls, tz=None):
            return datetime.fromisoformat("2026-12-21T12:00:00+07:00").astimezone(tz)

    monkeypatch.setattr(check, "datetime", GateClock)
    prepare_tier4_comparison(dossier, row_time, markers, expire_g1=reason == "expired")
    sprint, plan, _ = dossier
    repo = sprint.parents[2]
    result = timed_cli(repo, "verify", str(sprint), "--gate", "1", now="2026-12-21T12:00:00+07:00")
    expected_cli = (2, reason) if reason else (0, "")
    assert (result.returncode, result.stderr.partition(":")[0]) == expected_cli
    if reason:
        assert_invalid(plan, f"({reason})")
    else:
        assert not findings(plan)


def test_tier4_verify_blocks_replacement_grant_revoked_after_gate(dossier):
    prepare_tier4_comparison(dossier, "09:00", (
        f"grant id=G2 model={MODEL} granted=10:00 expires=15:00 items=2",
        "revoke grant=G2 at=13:00",
    ))
    sprint, plan, _ = dossier
    result = timed_cli(sprint.parents[2], "verify", str(sprint), "--gate", "1", now="2026-12-21T14:00:00+07:00")
    assert not findings(plan)
    assert (result.returncode, result.stderr.partition(":")[0]) == (2, "revoked")


@pytest.mark.parametrize("mode", ["human", None, "delegated"])
@pytest.mark.parametrize("prefix", [
    "duyệt  Tier 4:", "duyệt Tier 4 :", unicodedata.normalize("NFD", "duyệt Tier 4:"),
    "Tier  4 approval :",
])
def test_human_mode_tier4_quote_variants(dossier, mode, prefix):
    _, plan, _ = dossier
    replace(plan, "gate_1_mode: tier4\n", f"gate_1_mode: {mode}\n" if mode else "")
    replace(plan, "duyệt Tier 4:", prefix)
    assert_invalid(plan, "tier4", key="gate_1_quote")


def test_delegated_auth_still_forbidden(tmp_path):
    sprint = make_sprint(tmp_path)
    delegate_plan(sprint)
    plan = sprint / "PLAN.md"
    replace(plan, "risk_tags: []", "risk_tags: [auth]")
    hits = findings(plan, "gate-delegation-invalid")
    assert len(hits) == 1
    assert "auth" in hits[0].render()
    assert not findings(plan)


def test_tier4_row_without_subject_sha(dossier):
    sprint, plan, ledger = dossier
    append_row(sprint, ledger, omit_subject=True)
    assert_invalid(plan, "băm")


def test_tier4_gate_at_in_future(dossier):
    sprint, plan, ledger = dossier
    replace(plan, GATE_AT, "2027-01-17 10:00 +07:00")
    replace(ledger, "expires=2027-01-14T00:00:00+07:00", "expires=2027-01-18T00:00:00+07:00")
    append_row(sprint, ledger)
    assert_invalid(plan, "tương lai")


def test_tier4_row_at_after_gate_at(dossier):
    sprint, plan, ledger = dossier
    append_row(sprint, ledger, at="2026-12-21T10:30:00+07:00")
    assert_invalid(plan, "sau")


def test_tier4_row_other_day(dossier):
    sprint, plan, ledger = dossier
    append_row(sprint, ledger, at="2026-12-20T12:00:00+07:00")
    assert_invalid(plan, "dòng sổ S8 phải cùng ngày với gate_1_at")


def test_tier4_old_verdict_name_rejected(dossier):
    sprint, plan, ledger = dossier
    append_row(sprint, ledger)
    verdict = sprint / VERDICT.format(1)
    temporary = verdict.with_name("rename-verdict.md")
    verdict.rename(temporary)
    temporary.rename(verdict.with_name("gate-1-verdict.md"))
    assert_invalid(plan, "GATE-1-VERDICT.md")


def test_tier4_pending_only_checks_tags(dossier):
    sprint, plan, _ = dossier
    replace(plan, "gate_1: approved", "gate_1: pending")
    replace(plan, f"gate_1_at: {GATE_AT}", "gate_1_at: null")
    replace(plan, "duyệt Tier 4:", "sai nhãn:")
    replace(plan, "risk_tags: [auth]", "risk_tags: []")
    assert not findings(plan)
    assert_mode_valid(plan)
    replace(sprint / "SPEC.md", "risk_tags: [auth]", "risk_tags: []")
    assert_invalid(plan, "risk_tags")


def test_tier4_quote_requires_exact_label(dossier):
    sprint, _, _ = dossier
    plan = configure_gate(sprint, label="duyệt Tier ⁴:")
    assert_invalid(plan, "gate_1_quote")


def test_tier4_row_verdict_must_match_gate(dossier):
    sprint, plan, ledger = dossier
    append_row(sprint, ledger, verdict="Không đạt")
    assert_invalid(plan, "Không đạt")


def test_tier4_requires_record(dossier):
    sprint, plan, ledger = dossier
    append_row(sprint, ledger)
    replace(plan, TIER4_RECORD, "")
    assert_invalid(plan, "Bản ghi duyệt thay")


def test_tier4_checks_record_format_while_gate_is_pending(dossier):
    _, plan, _ = dossier
    replace(plan, "gate_1: approved", "gate_1: pending")
    replace(plan, TIER4_RECORD, TIER4_RECORD + "- **Ghi chú thêm:** nội dung ngoài khuôn.\n")
    assert_invalid(plan, "Bản ghi duyệt thay có nội dung ngoài khuôn")


@pytest.mark.parametrize(
    "marker",
    [
        "tier4:revoke G1 2026-12-22T09:00:00Z",
        r"tier4$\vphantom{x}$:revoke 2026-12-22T09:00:00Z G1",
    ],
)
def test_tier4_rejects_stray_stop_marker_in_ledger(dossier, marker):
    sprint, plan, ledger = dossier
    append_row(sprint, ledger)
    write_lf(ledger, ledger.read_text(encoding="utf-8") + (
        f"\n## Ghi chú\n\n> Thu hồi. `{marker}`\n"
    ))
    assert_invalid(plan, "stray_stop_marker")


def test_tier4_rejects_html_comment_stop_marker_outside_section(dossier):
    sprint, plan, ledger = dossier
    append_row(sprint, ledger)
    write_lf(ledger, ledger.read_text(encoding="utf-8") + (
        "\n## Ghi chú\n\n> Thu hồi. `<!-- tier4:revoke grant=G1 at=2026-12-22T09:00:00Z -->`\n"
    ))
    assert_invalid(plan, "bad_value")


def test_tier4_row_day_uses_gate_timezone(dossier):
    sprint, plan, ledger = dossier
    replace(plan, GATE_AT, "2026-12-21 01:00 +07:00")
    append_row(sprint, ledger, at="2026-12-20T17:30:00Z")
    assert not findings(plan)
    assert_mode_valid(plan)


@pytest.mark.parametrize("error", [OverflowError, ValueError])
def test_tier4_reports_timezone_conversion_errors(dossier, monkeypatch, error):
    class BrokenZoneClock(datetime):
        @classmethod
        def now(cls, tz=None):
            return cls(2027, 1, 16, tzinfo=tz)

        def astimezone(self, tz=None):
            raise error("Cannot convert time")

    sprint, plan, ledger = dossier
    replace(plan, GATE_AT, "2026-12-21")
    append_row(sprint, ledger)
    monkeypatch.setattr(check, "datetime", BrokenZoneClock)
    assert_invalid(plan, "múi giờ")


@pytest.mark.parametrize("under_docs", [True, False])
def test_tier4_tail_when_outside_git(dossier, tmp_path, monkeypatch, under_docs):
    sprint, _, ledger = dossier
    relative = Path("group/docs/plans/sprint-auth") if under_docs else Path("group/sprint-auth")
    tail = SPRINT if under_docs else Path("sprint-auth")
    append_row(sprint, ledger, path=(tail / VERDICT.format(1)).as_posix())
    outside = tmp_path / relative
    shutil.copytree(sprint, outside)
    monkeypatch.setenv("GIT_CEILING_DIRECTORIES", str(tmp_path.parent))
    plan = outside / "PLAN.md"
    assert not findings(plan)
    assert_mode_valid(plan)


def test_tier4_sprint_auth_fixture_has_no_findings(dossier):
    sprint, _, ledger = dossier
    configure_gate(sprint, 2, value="pass", verdict="pass")
    shutil.copyfile(TIER4 / "ledger-sprint-auth.md", ledger)
    for gate in (1, 2):
        relative = VERDICT.format(gate)
        shutil.copyfile(TIER4 / "sprint-auth" / relative, sprint / relative)
    report = check.check_paths([sprint])
    assert not report.errors
    assert [f.render() for f in report.findings] == []
