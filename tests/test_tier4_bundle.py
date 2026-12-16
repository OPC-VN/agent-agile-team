"""Verify bundle hashing and ledger commands against disposable Git repositories."""

from __future__ import annotations

import os
import shutil
import subprocess
from contextlib import redirect_stderr, redirect_stdout
from datetime import datetime
from hashlib import sha256
from io import StringIO
from pathlib import Path

import pytest

import tier4_bundle
from _tier4_ledger import STOP_WORDS, load
from conftest import FIXTURES, run_script, write_lf
from tier4_bundle import BundleError, _git, bundle_files, bundle_hash, normalize_doc

TIER4 = FIXTURES / "tier4"
SPRINT = Path("docs/plans/s")
VERDICT = SPRINT / "evidence/GATE-1-VERDICT.md"
APPROVAL_RECORD = "## Bản ghi duyệt thay\n\n- **Phương án chọn:** giữ phương án đã duyệt.\n"
ROW_AT = "2026-12-20T03:00:01Z"
FIXTURE_NOW = "2027-01-16T00:00:00+00:00"


@pytest.fixture(autouse=True)
def clean_git_env(monkeypatch):
    for name in os.environ:
        if name.startswith("GIT_"):
            monkeypatch.delenv(name)
    monkeypatch.delenv("OPCOS_ROOT", raising=False)


def git(repo: Path, *args: str) -> None:
    subprocess.run(
        ["git", "-C", str(repo), *args],
        check=True,
        stdin=subprocess.DEVNULL,
        capture_output=True,
        timeout=30,
    )


def commit(repo: Path, *paths: str) -> None:
    git(repo, "add", "--", *paths)
    git(repo, "commit", "-m", "Update sprint fixture")


@pytest.fixture
def sprint(tmp_path: Path, monkeypatch) -> Path:
    git(tmp_path, "init", "-q")
    git(tmp_path, "config", "--local", "user.name", "Tier 4 Fixture")
    git(tmp_path, "config", "--local", "user.email", "tier4@example.invalid")
    git(tmp_path, "config", "--local", "commit.gpgsign", "false")
    git(tmp_path, "config", "--local", "core.autocrlf", "false")
    path = tmp_path / SPRINT
    shutil.copytree(TIER4 / "sprint-auth", path)
    commit(tmp_path, SPRINT.as_posix())
    shutil.copyfile(TIER4 / "effective-2.md", tmp_path / "docs/plans/TIER4-APPROVALS.md")
    monkeypatch.setenv("OPCOS_ROOT", str(tmp_path))
    return path


def cli(repo: Path, *args: str) -> subprocess.CompletedProcess:
    if args[0] in {"ledger-row", "verify"} and "--help" not in args:
        now = "2027-01-13T00:00:00+00:00" if args[0] == "verify" else FIXTURE_NOW
        return timed_cli(repo, *args, now=now)
    return run_script("tier4_bundle.py", *args, cwd=repo)


def timed_cli(repo: Path, *args: str, now: str = FIXTURE_NOW) -> subprocess.CompletedProcess:
    """Run the CLI entry point against a fixed UTC clock for the dated fixtures."""
    class FixtureDatetime(datetime):
        @classmethod
        def now(cls, tz=None):
            return datetime.fromisoformat(now).astimezone(tz)

    stdout, stderr = StringIO(), StringIO()
    with pytest.MonkeyPatch.context() as patch, redirect_stdout(stdout), redirect_stderr(stderr):
        patch.chdir(repo)
        patch.setattr(tier4_bundle, "datetime", FixtureDatetime)
        status = tier4_bundle.main(list(args))
    return subprocess.CompletedProcess(args, status, stdout.getvalue(), stderr.getvalue())


def ledger_row(
    repo: Path,
    verdict_file: Path,
    subject_sha: str,
    *extra: str,
    at: str = ROW_AT,
    model: str = "claude-fable-5-2",
    verdict: str = "Đạt",
) -> subprocess.CompletedProcess:
    return cli(
        repo, "ledger-row", "--at", at, "--task", "Cổng 1",
        "--item", "2", "--verdict", verdict, "--verdict-file", str(verdict_file),
        "--subject-sha", subject_sha, "--session", "fixture-session",
        "--model", model, *extra,
    )


def ledger_with_row(destination: Path, row: str) -> None:
    original = (TIER4 / "effective-2.md").read_text(encoding="utf-8")
    marker = "\n## Câu cấp mới"
    write_lf(destination, original.replace(marker, row + "\n" + marker, 1))


def test_bundle_stable_under_gate_keys(sprint: Path, tmp_path: Path) -> None:
    baseline = bundle_hash(sprint, 1)
    plan = sprint / "PLAN.md"
    original = plan.read_text(encoding="utf-8")
    updated = original.replace("gate_1: pending", "gate_1: approved")
    updated = updated.replace("status: draft", "status: active")
    updated = updated.replace("updated: 2026-12-15", "updated: 2026-12-20")
    updated = updated.replace(
        "gate_1_quote: null",
        "gate_1_quote: \"Đạt\"\ngate_1_mode: tier4\ngate_1_signer: reviewer\n"
        "gate_1_note: checked\nverdict: approved",
    )
    updated = updated.replace("gate_1_at: null", "gate_1_at: 2026-12-20T03:00:01Z")
    updated = updated.replace("## Cách kiểm", APPROVAL_RECORD + "\n## Cách kiểm")
    plan.write_bytes(updated.replace("\n", "\r\n").encode("utf-8"))
    write_lf(tmp_path / VERDICT, "# Phán quyết mẫu\n")
    commit(tmp_path, SPRINT.as_posix())
    assert bundle_hash(sprint, 1) == baseline
    assert "gate_1: approved" in normalize_doc(updated, 2)


def test_normalize_doc_preserves_heading_example_and_final_newline() -> None:
    example = "```md\n## Bản ghi duyệt thay\nVí dụ.\n```\n"
    assert normalize_doc(example + "\n" + APPROVAL_RECORD, 1) == example


@pytest.mark.parametrize("continuation", ["  - phương án khác", "  giải thích ở dòng sau"])
def test_bundle_ignores_indented_approval_record_content(sprint: Path, tmp_path: Path, continuation: str) -> None:
    baseline = bundle_hash(sprint, 1)
    plan = sprint / "PLAN.md"
    record = APPROVAL_RECORD + f"- **Phương án bị loại:**\n{continuation}\n"
    updated = plan.read_text(encoding="utf-8").replace("## Cách kiểm", record + "\n## Cách kiểm")
    write_lf(plan, updated)
    commit(tmp_path, (SPRINT / plan.name).as_posix())
    assert bundle_hash(sprint, 1) == baseline


@pytest.mark.parametrize("injected", [
    "### TK10 — đổi quyền X", "Đổi quyền X.", "```",
    "- **Ghi chú thêm:** đổi quyền X.", "  - **Ghi chú thêm:** đổi quyền X.",
])
def test_normalize_doc_rejects_non_record_content(injected: str) -> None:
    with pytest.raises(BundleError, match="dirty_bundle"):
        normalize_doc(APPROVAL_RECORD + f"{injected}\n", 1)


def test_normalize_doc_rejects_indented_line_before_first_label() -> None:
    with pytest.raises(BundleError, match="dirty_bundle"):
        normalize_doc("## Bản ghi duyệt thay\n  Nội dung đứng riêng.\n", 1)


def test_bundle_keeps_approval_heading_in_other_files(sprint: Path, tmp_path: Path) -> None:
    spec = sprint / "SPEC.md"
    original = spec.read_text(encoding="utf-8") + "\n" + APPROVAL_RECORD
    write_lf(spec, original)
    commit(tmp_path, (SPRINT / spec.name).as_posix())
    baseline = bundle_hash(sprint, 1)

    write_lf(spec, original.replace("giữ phương án đã duyệt", "đổi quyền X"))
    commit(tmp_path, (SPRINT / spec.name).as_posix())
    assert bundle_hash(sprint, 1) != baseline


def test_bundle_changes_on_other_byte(sprint: Path, tmp_path: Path) -> None:
    original, _ = bundle_hash(sprint, 1)
    plan = sprint / "PLAN.md"
    plan.write_bytes(plan.read_bytes() + b"x")
    commit(tmp_path, (SPRINT / "PLAN.md").as_posix())
    assert bundle_hash(sprint, 1)[0] != original


def test_bundle_tracked_file_added(sprint: Path, tmp_path: Path) -> None:
    baseline, _ = bundle_hash(sprint, 1)
    evidence = SPRINT / "evidence/x.txt"
    (tmp_path / evidence).write_bytes(b"text\r\n")
    commit(tmp_path, evidence.as_posix())
    digest, manifest = bundle_hash(sprint, 1)
    assert digest != baseline
    assert dict(manifest)[evidence.as_posix()] == sha256(b"text\n").hexdigest()
    result = cli(tmp_path, "hash", str(SPRINT), "--gate", "1", "--manifest")
    assert result.returncode == 0, result.stderr
    assert result.stdout.splitlines() == [digest, *(f"{sha}  {rel}" for rel, sha in manifest)]


def test_bundle_ignores_untracked(sprint: Path) -> None:
    baseline = bundle_hash(sprint, 1)
    write_lf(sprint / "evidence/untracked.txt", "Chưa theo dõi.\n")
    assert bundle_hash(sprint, 1) == baseline


def test_bundle_binary_file(sprint: Path) -> None:
    digest, manifest = bundle_hash(sprint, 1)
    image = SPRINT / "evidence/img.png"
    data = (sprint / "evidence/img.png").read_bytes()
    assert dict(manifest)[image.as_posix()] == sha256(data).hexdigest()
    names = bundle_files(sprint, 1)
    assert names == sorted(dict(manifest))
    combined = "".join(f"{rel}\0{sha}\n" for rel, sha in manifest)
    assert digest == sha256(combined.encode("utf-8")).hexdigest()


def test_bundle_hashes_non_utf8_markdown_as_raw_bytes(sprint: Path, tmp_path: Path) -> None:
    evidence = SPRINT / "evidence/raw.md"
    data = b"\xff\x00\r\n## B\xe1\xba\xa3n ghi duy\xe1\xbb\x87t thay\r\n"
    (tmp_path / evidence).write_bytes(data)
    commit(tmp_path, evidence.as_posix())
    _, manifest = bundle_hash(sprint, 1)
    assert dict(manifest)[evidence.as_posix()] == sha256(data).hexdigest()


@pytest.mark.parametrize("scenario", ["match", "mismatch", "changed-verdict", "record-at-eof", "missing-verdict"])
def test_verify_exit_codes(sprint: Path, tmp_path: Path, scenario: str) -> None:
    digest, _ = bundle_hash(sprint, 1)
    verdict_path = tmp_path / VERDICT
    write_lf(verdict_path, "# Phán quyết mẫu\n")
    row = ledger_row(tmp_path, verdict_path, digest)
    assert row.returncode == 0, row.stderr
    ledger = tmp_path / "ledger.md"
    ledger_with_row(ledger, row.stdout)
    args = ("verify", str(SPRINT), "--gate", "1", "--ledger", str(ledger))
    if scenario in {"match", "record-at-eof"}:
        if scenario == "record-at-eof":
            plan = sprint / "PLAN.md"
            original = plan.read_text(encoding="utf-8")
            write_lf(plan, original + "\n" + APPROVAL_RECORD + "\n \n")
            commit(tmp_path, (SPRINT / plan.name).as_posix())
        result = cli(tmp_path, *args)
        assert result.returncode == 0, result.stdout + result.stderr
        assert result.stdout.splitlines() == [str(ledger), "Đạt"]
    elif scenario == "mismatch":
        write_lf(sprint / "evidence/new.txt", "Bằng chứng mới.\n")
        commit(tmp_path, (SPRINT / "evidence/new.txt").as_posix())
        actual, _ = bundle_hash(sprint, 1)
        result = cli(tmp_path, *args)
        assert result.returncode == 1
        assert result.stdout.splitlines() == [str(ledger), f"expected={digest} actual={actual}"]
    elif scenario == "changed-verdict":
        write_lf(verdict_path, "# Phán quyết đã đổi\n")
        result = cli(tmp_path, *args)
        assert (result.returncode, result.stderr.partition(":")[0]) == (2, "no_row")
    else:
        verdict_path.unlink()
        result = cli(tmp_path, *args)
        assert result.returncode == 2
        assert result.stderr.startswith("missing_verdict: Không có file phán quyết")
        assert verdict_path.name in result.stderr


@pytest.mark.parametrize(
    ("at", "model", "reason"),
    [
        ("2026-12-20T03:00:01Z", "nomodel", "grant_model_mismatch"),
        ("2026-12-20T02:59:59Z", "claude-fable-5-2", "item2_not_effective"),
        ("2027-01-15T03:00:01Z", "claude-fable-5-2", "expired"),
    ],
    ids=["wrong-model", "item-not-effective", "expired-grant"],
)
def test_verify_rejects_unauthorized_row(sprint: Path, tmp_path: Path, at: str, model: str, reason: str) -> None:
    digest, _ = bundle_hash(sprint, 1)
    verdict_path = tmp_path / VERDICT
    write_lf(verdict_path, "# Phán quyết mẫu\n")
    # SPR-206 vòng 22d (Fable duyệt theo tên): dựng dòng để verify kiểm dù CLI ledger-row đã từ chối.
    row = tier4_bundle.format_ledger_row(
        at=at, task="Cổng 1", item=2, verdict="Đạt", verdict_path=VERDICT.as_posix(),
        verdict_sha=sha256(verdict_path.read_bytes()).hexdigest(), subject_sha=digest,
        session="fixture-session", model=model,
    )
    ledger = tmp_path / "ledger.md"
    ledger_with_row(ledger, row + "\n")
    result = timed_cli(tmp_path, "verify", str(SPRINT), "--gate", "1", "--ledger", str(ledger))
    assert (result.returncode, result.stderr.partition(":")[0]) == (2, reason)


@pytest.mark.parametrize(
    ("now", "expected"),
    [("2026-12-20T03:00:00+00:00", (2, "bad_value")), ("2026-12-20T03:00:01+00:00", (0, ""))],
    ids=["future-signing-time", "equal-to-check-time"],
)
def test_verify_signing_time_against_utc_clock(
    sprint: Path, tmp_path: Path, now: str, expected: tuple[int, str]
) -> None:
    digest, _ = bundle_hash(sprint, 1)
    verdict = tmp_path / VERDICT
    write_lf(verdict, "# Phán quyết mẫu\n")
    ledger = tmp_path / "ledger.md"
    row = ledger_row(tmp_path, verdict, digest)
    assert row.returncode == 0, row.stderr
    ledger_with_row(ledger, row.stdout)

    result = timed_cli(tmp_path, "verify", str(SPRINT), "--gate", "1", "--ledger", str(ledger), now=now)
    assert (result.returncode, result.stderr.partition(":")[0]) == expected


def test_verify_explains_stray_stop_marker(sprint: Path, tmp_path: Path) -> None:
    digest, _ = bundle_hash(sprint, 1)
    verdict_path = tmp_path / VERDICT
    write_lf(verdict_path, "# Phán quyết mẫu\n")
    row = ledger_row(tmp_path, verdict_path, digest)
    assert row.returncode == 0, row.stderr
    ledger = tmp_path / "ledger.md"
    ledger_with_row(ledger, row.stdout)
    write_lf(ledger, ledger.read_text(encoding="utf-8") + (
        "\n## Ghi chú\n\nTạm ngừng. `suspend 2026-12-22T09:00:00Z`\n"
    ))
    result = cli(tmp_path, "verify", str(SPRINT), "--gate", "1", "--ledger", str(ledger))
    assert (result.returncode, result.stderr.partition(":")[0]) == (2, "stray_stop_marker")
    assert "nằm ngoài" in result.stderr


@pytest.mark.parametrize(
    ("markers", "check_at", "expected"),
    [
        (("revoke grant=G1 at=2026-12-22T09:00:00Z",), "2027-02-01T00:00:00+00:00", "revoked"),
        (
            (
                "grant id=G2 model=claude-fable-5-2 granted=2026-12-21T00:00:00Z "
                "expires=2027-01-20T00:00:00Z items=1,2,3,4,5",
                "revoke grant=G1 at=2026-12-22T09:00:00Z",
            ),
            "2026-12-22T09:00:00+00:00",
            "revoked",
        ),
        (
            ("suspend at=2026-12-22T09:00:00Z", "resume at=2026-12-23T00:00:00Z"),
            "2026-12-24T00:00:00+00:00",
            "suspended",
        ),
        (("suspend at=2026-12-22T09:00:00Z",), "2026-12-23T00:00:00+00:00", "suspended"),
        ((f"revoke grant=G1 at={ROW_AT}",), "2026-12-23T00:00:00+00:00", "revoked"),
        ((f"suspend at={ROW_AT}",), "2026-12-23T00:00:00+00:00", "suspended"),
        ((f"suspend at={ROW_AT}", f"resume at={ROW_AT}"), "2026-12-23T00:00:00+00:00", "suspended"),
        ((), "2027-01-15T00:00:00+00:00", "expired"),
    ],
    ids=["revoked-then-expired", "revoked-replaced-grant", "suspended-then-resumed",
         "still-suspended", "revoked-at-signing", "suspended-at-signing", "suspended-and-resumed-at-signing",
         "expired-without-stop"],
)
def test_verify_checks_stop_state_at_use(
    sprint: Path, tmp_path: Path,
    markers: tuple[str, ...], check_at: str, expected: str,
) -> None:
    digest, _ = bundle_hash(sprint, 1)
    verdict_path = tmp_path / VERDICT
    write_lf(verdict_path, "# Phán quyết mẫu\n")
    row = ledger_row(tmp_path, verdict_path, digest)
    assert row.returncode == 0, row.stderr
    ledger = tmp_path / "ledger.md"
    ledger_with_row(ledger, row.stdout)
    if markers:
        history = "".join(f"- Ghi sổ. <!-- tier4:{marker} -->\n" for marker in markers)
        write_lf(ledger, ledger.read_text(encoding="utf-8") + history)

    result = timed_cli(tmp_path, "verify", str(sprint), "--gate", "1", "--ledger", str(ledger), now=check_at)
    assert (result.returncode, result.stderr.partition(":")[0]) == (2, expected)


def test_ledger_row_relative_to_sprint_can_be_verified(sprint: Path, tmp_path: Path) -> None:
    digest, _ = bundle_hash(sprint, 1)
    verdict_file = VERDICT.relative_to(SPRINT)
    write_lf(sprint / verdict_file, "# Phán quyết mẫu\n")
    generated = ledger_row(sprint, verdict_file, digest, verdict="Không đạt")
    assert generated.returncode == 0, generated.stderr
    ledger = tmp_path / "ledger.md"
    ledger_with_row(ledger, generated.stdout)
    (entry,) = load(ledger).rows_for(2, VERDICT.as_posix())
    assert entry.verdict_file == VERDICT.as_posix()
    result = cli(tmp_path, "verify", str(SPRINT), "--gate", "1", "--ledger", str(ledger))
    assert result.returncode == 0, result.stderr
    assert result.stdout.splitlines() == [str(ledger), "Không đạt"]


def test_ledger_row_uses_verdict_repo(sprint: Path, tmp_path: Path) -> None:
    caller = tmp_path / "other-repo"
    caller.mkdir()
    git(caller, "init", "-q")
    verdict = tmp_path / VERDICT
    write_lf(verdict, "# Phán quyết ngoài repo hiện tại\n")
    digest, _ = bundle_hash(sprint, 1)
    generated = ledger_row(caller, verdict, digest)
    assert generated.returncode == 0, generated.stderr
    assert generated.stdout.split("|")[5].strip() == VERDICT.as_posix()

    ledger = tmp_path / "ledger.md"
    ledger_with_row(ledger, generated.stdout)
    result = cli(caller, "verify", str(sprint), "--gate", "1", "--ledger", str(ledger))
    assert result.returncode == 0, result.stderr
    assert result.stdout.splitlines() == [str(ledger), "Đạt"]


def test_ledger_row_rejects_verdict_outside_any_repo(tmp_path: Path, monkeypatch) -> None:
    caller = tmp_path / "repo"
    caller.mkdir()
    git(caller, "init", "-q")
    verdict = tmp_path / "no-repo" / VERDICT
    verdict.parent.mkdir(parents=True)
    write_lf(verdict, "# Phán quyết ngoài Git\n")
    monkeypatch.setenv("GIT_CEILING_DIRECTORIES", str(tmp_path))
    result = ledger_row(caller, verdict, "a" * 64)
    assert (result.returncode, result.stderr.partition(":")[0]) == (3, "bad_path")
    assert not result.stdout


@pytest.mark.parametrize(
    "task",
    [
        "Cổng [1", "Cổng 1]", "Tên <ẩn>", "Cổng & 1", "Cổng 😀", "Cổng ©",
        "Co\u0302\u0309ng 1", "tier4:revoke", "tier 4 : suspend",
        "revoke grant=G1 at=2026-12-16T00:00:00Z", "suspend at=2026-12-16T00:00:00Z",
        "revoke", "suspend",
        r"tier4$\vphantom{x}$:revoke at=2026-12-16T00:00:00Z grant=G1",
        "a|b", "", "a\nb", "a\rb",
    ],
)
def test_ledger_row_rejects_task_that_would_invalidate_ledger(
    sprint: Path, tmp_path: Path, task: str
) -> None:
    result = ledger_row(tmp_path, tmp_path / VERDICT, "a" * 64, "--task", task)
    assert (result.returncode, result.stderr.partition(":")[0]) == (3, "bad_value")
    assert not result.stdout


@pytest.mark.parametrize(
    "extra",
    [
        ("--model", "claude-fable-suspend-at"),
        ("--model", "x y"),
        ("--at", "2026-12-20"),
        ("--subject-sha", "—"),
        ("--security-sha", "—"),
        ("--item", "6"),
        ("--verdict", ""),
    ],
)
def test_ledger_row_rejects_invalid_cell_or_context(sprint: Path, tmp_path: Path, extra: tuple) -> None:
    result = ledger_row(tmp_path, tmp_path / VERDICT, "a" * 64, *extra)
    assert (result.returncode, result.stderr.partition(":")[0]) == (3, "bad_value")
    assert not result.stdout


@pytest.mark.parametrize("use_default", [True, False])
def test_ledger_row_requires_existing_ledger(sprint: Path, tmp_path: Path, use_default: bool) -> None:
    """Vòng 17: lỗi đọc/phân tích sổ gốc và file phán quyết của ledger-row thoát 3 (Fable 2026-12-16)."""
    ledger = tmp_path / "docs/plans/TIER4-APPROVALS.md"
    ledger.unlink()
    extra = () if use_default else ("--ledger", str(ledger))
    result = ledger_row(tmp_path, tmp_path / VERDICT, "a" * 64, *extra)
    assert (result.returncode, result.stderr.partition(":")[0]) == (3, "missing")
    assert not result.stdout


def run_ledger_row_with_broken_file(repo: Path, target: str, damage: str, monkeypatch):
    ledger = repo / "docs/plans/TIER4-APPROVALS.md"
    verdict = repo / VERDICT
    sound_path = ledger if target == "ledger" else verdict
    broken_path = sound_path.with_name(f"broken-{target}.md")
    if damage == "directory":
        broken_path.mkdir()
    elif damage == "permission":
        broken_path.write_bytes(sound_path.read_bytes())
        read_bytes = Path.read_bytes

        def read_with_denied_path(path: Path) -> bytes:
            if path == broken_path:
                raise PermissionError("fixture: access denied")
            return read_bytes(path)

        # Inject only the failing read so the case also runs on Windows.
        monkeypatch.setattr(Path, "read_bytes", read_with_denied_path)
    elif damage == "non-utf8":
        broken_path.write_bytes(b"# Dang d\xff\xfe\x80\n")
    elif damage == "utf16-bom":
        broken_path.write_bytes(sound_path.read_text(encoding="utf-8").encode("utf-16"))
    elif damage == "empty":
        broken_path.write_bytes(b"")
    elif damage == "truncated":
        broken_path.write_bytes(sound_path.read_bytes().rstrip(b"\r\n")[:-3])
    if target == "ledger":
        ledger = broken_path
    else:
        verdict = broken_path
    return ledger_row(repo, verdict, "a" * 64, "--ledger", str(ledger))


@pytest.mark.parametrize(("damage", "ledger_reason", "verdict_reason"), [
    ("missing", "missing", "missing_verdict"),
    ("directory", "bad_value", "io_error"),
    ("permission", "bad_value", "io_error"),
    ("non-utf8", "bad_value", "bad_value"),
    ("utf16-bom", "bad_value", "bad_value"),
    # SPR-206 vòng 20 (Fable duyệt theo tên): file phán quyết rỗng nay có mã riêng verdict_empty.
    ("empty", "bad_value", "verdict_empty"),
    # SPR-206 vòng 20 (Fable duyệt theo tên): file phán quyết bị cắt mất xuống dòng cuối nay là verdict_no_newline.
    ("truncated", "bad_value", "verdict_no_newline"),
], ids=["missing", "directory", "permission", "non-utf8", "utf16-bom", "empty", "truncated"])
@pytest.mark.parametrize("target", ["ledger", "verdict"])
def test_ledger_row_rejects_broken_input_file(
    sprint: Path, tmp_path: Path, monkeypatch, target: str, damage: str,
    ledger_reason: str, verdict_reason: str,
) -> None:
    result = run_ledger_row_with_broken_file(tmp_path, target, damage, monkeypatch)
    reason = ledger_reason if target == "ledger" else verdict_reason
    assert (result.returncode, result.stderr.partition(":")[0], result.stdout) == (3, reason, "")


def test_ledger_row_preserves_explicit_ledger_bytes(sprint: Path, tmp_path: Path) -> None:
    ledger = tmp_path / "ledger.md"
    original = (TIER4 / "effective-2.md").read_bytes().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")
    ledger.write_bytes(original)
    subject_sha, _ = bundle_hash(sprint, 1)
    result = ledger_row(tmp_path, tmp_path / VERDICT, subject_sha, "--ledger", str(ledger))
    assert result.returncode == 0, result.stderr
    assert result.stdout.startswith("| ") and len(result.stdout.splitlines()) == 1
    assert ledger.read_bytes() == original


@pytest.mark.parametrize("model", ["claude-fable-5-2[1m]", "claude-fable-5-2[", "x]", "m<x", "m>x"])
def test_ledger_row_explains_bracketed_model(sprint: Path, tmp_path: Path, model: str) -> None:
    result = ledger_row(tmp_path, tmp_path / VERDICT, "a" * 64, model=model)
    assert result.returncode == 3
    assert not result.stdout
    assert result.stderr.startswith("bad_value:")
    assert "mã model trần" in result.stderr


def test_ledger_row_rejects_brackets_in_verdict_filename(sprint: Path, tmp_path: Path) -> None:
    verdict = sprint / "[phán quyết].md"
    write_lf(verdict, "# Phán quyết mẫu\n")
    result = ledger_row(tmp_path, verdict, "a" * 64)
    assert (result.returncode, result.stderr.partition(":")[0]) == (3, "bad_value")
    assert not result.stdout


@pytest.mark.parametrize("word", STOP_WORDS)
def test_ledger_row_rejects_stop_word_in_verdict_filename(sprint: Path, tmp_path: Path, word: str) -> None:
    # The filename and the adjacent verdict hash can form a stop pattern together.
    verdict = sprint / f"{word}.md"
    write_lf(verdict, "# Phán quyết mẫu\n")
    result = ledger_row(tmp_path, verdict, "a" * 64)
    assert (result.returncode, result.stderr.partition(":")[0]) == (3, "bad_value")
    assert not result.stdout


def test_ledger_row_accepts_vietnamese_verdict_filename(sprint: Path, tmp_path: Path) -> None:
    verdict = sprint / "thu-hoi.md"
    write_lf(verdict, "# Phán quyết mẫu\n")
    # SPR-206 vòng 21 (Fable duyệt theo tên): việc 2 cần tên chuẩn; ý kiểm tên tiếng Việt giữ ở việc 3.
    result = ledger_row(tmp_path, verdict, "a" * 64, "--item", "3")
    assert result.returncode == 0, result.stderr
    ledger = tmp_path / "ledger.md"
    ledger_with_row(ledger, result.stdout)
    assert load(ledger).rows_for(3, verdict.name)


def test_ledger_row_rejects_future_signing_time(sprint: Path, tmp_path: Path) -> None:
    result = ledger_row(tmp_path, tmp_path / VERDICT, "a" * 64, at="2099-01-01T00:00:00Z")
    assert (result.returncode, result.stderr.partition(":")[0]) == (3, "bad_value")
    assert not result.stdout


@pytest.mark.parametrize("at", ["0001-01-01T00:00:00+14:00", "9999-12-31T23:59:59-12:00"])
def test_ledger_commands_reject_out_of_range_row_year(sprint: Path, tmp_path: Path, at: str) -> None:
    subject, _ = bundle_hash(sprint, 1)
    rejected = ledger_row(tmp_path, tmp_path / VERDICT, subject, at=at)
    assert (rejected.returncode, rejected.stderr.partition(":")[0]) == (3, "bad_value")
    assert not rejected.stdout


@pytest.mark.parametrize("at", ["0001-01-01T00:00:00+14:00", "9999-12-31T23:59:59-12:00"])
def test_verify_rejects_out_of_range_row_year(sprint: Path, tmp_path: Path, at: str) -> None:
    subject, _ = bundle_hash(sprint, 1)
    generated = ledger_row(tmp_path, tmp_path / VERDICT, subject)
    assert generated.returncode == 0, generated.stderr
    ledger = tmp_path / "ledger.md"
    ledger_with_row(ledger, generated.stdout.replace(ROW_AT, at, 1))
    result = cli(tmp_path, "verify", str(SPRINT), "--gate", "1", "--ledger", str(ledger))
    assert (result.returncode, result.stderr.partition(":")[0]) == (2, "bad_value")


def test_ledger_row_has_12_cells_and_hash(sprint: Path, tmp_path: Path) -> None:
    # SPR-206 vòng 21 (Fable duyệt theo tên): luật tên chuẩn cho việc 2 — chỉ đổi dữ liệu dựng sang tên chuẩn.
    verdict = tmp_path / VERDICT
    data = "# Phán quyết mẫu\r\n".encode("utf-8")
    verdict.write_bytes(data)
    digest = sha256(data.replace(b"\r\n", b"\n")).hexdigest()
    subject_sha, _ = bundle_hash(sprint, 1)
    security_sha = "b" * 64
    row = ledger_row(tmp_path, verdict, subject_sha, "--security-sha", security_sha)
    assert row.returncode == 0, row.stderr
    assert len(row.stdout.splitlines()) == 1
    assert len(row.stdout.strip().strip("|").split("|")) == 12
    assert digest in row.stdout
    assert "| — | — |" in row.stdout

    ledger = tmp_path / "ledger.md"
    ledger_with_row(ledger, row.stdout)
    parsed = load(ledger)
    assert not parsed.warnings
    (entry,) = parsed.rows_for(2, verdict.name)
    assert entry.verdict_sha == digest
    assert entry.subject_sha == subject_sha
    assert entry.security_sha == security_sha


def test_ledger_row_trial_uses_approval_table(sprint: Path, tmp_path: Path, monkeypatch) -> None:
    verdict = tmp_path / VERDICT
    write_lf(verdict, "# Phán quyết mẫu\n")
    contents = (TIER4 / "effective-2.md").read_text(encoding="utf-8").replace(
        "\n## Câu cấp mới", "\n## Ghi chú\n\n| Cột khác |\n|---|\n\n## Câu cấp mới", 1
    )
    ledger_path = tmp_path / "ledger.md"
    write_lf(ledger_path, contents)
    candidates = []
    original_load_text = tier4_bundle.load_text

    def record_candidate(text: str, *, now: datetime):
        # SPR-206 vòng 22d (Fable duyệt theo tên): sổ chạy thử tại giờ ký dòng.
        assert now == datetime.fromisoformat(ROW_AT.replace("Z", "+00:00"))
        ledger = original_load_text(text, now=now)
        candidates.append(ledger.rows_for(2, VERDICT.as_posix()))
        return ledger

    monkeypatch.setattr(tier4_bundle, "load_text", record_candidate)
    # SPR-206 vòng 22d (Fable duyệt theo tên): băm hồ sơ thật để chạy thử qua verify.
    digest, _ = bundle_hash(sprint, 1)
    result = timed_cli(
        tmp_path, "ledger-row", "--at", ROW_AT, "--task", "Cổng 1",
        "--item", "2", "--verdict", "Đạt", "--verdict-file", str(verdict),
        "--subject-sha", digest, "--session", "fixture-session",
        "--model", "claude-fable-5-2", "--ledger", str(ledger_path),
    )
    assert result.returncode == 0, result.stderr
    assert [len(rows) for rows in candidates] == [0, 1, 2]
    assert ledger_path.read_text(encoding="utf-8") == contents


def test_ledger_row_requires_approval_table(sprint: Path, tmp_path: Path) -> None:
    verdict = tmp_path / VERDICT
    write_lf(verdict, "# Phán quyết mẫu\n")
    contents = (TIER4 / "effective-2.md").read_text(encoding="utf-8")
    ledger_path = tmp_path / "ledger.md"
    write_lf(ledger_path, contents.replace("## Bảng duyệt", "## Ghi chú", 1))
    result = ledger_row(tmp_path, verdict, "a" * 64, "--ledger", str(ledger_path))
    assert (result.returncode, result.stderr.partition(":")[0]) == (3, "bad_value")


def test_ledger_lint_reports_bad_row(tmp_path: Path) -> None:
    ledger = TIER4 / "row-bad-cols.md"
    result = cli(tmp_path, "ledger-lint", "--ledger", str(ledger))
    assert result.returncode == 0, result.stderr
    assert result.stdout.splitlines() == [str(ledger), "Số cảnh báo: 1", *load(ledger).warnings]

    missing = tmp_path / "missing.md"
    result = cli(tmp_path, "ledger-lint", "--ledger", str(missing))
    assert result.returncode == 2
    assert str(missing) in result.stdout
    assert result.stderr.partition(":")[0] == "missing"


def test_ledger_lint_exits_2_for_stray_stop_marker(tmp_path: Path) -> None:
    ledger = TIER4 / "stop-outside-section.md"
    result = cli(tmp_path, "ledger-lint", "--ledger", str(ledger))
    assert result.returncode == 2
    assert result.stdout.splitlines() == [str(ledger), "Số cảnh báo: 2", *load(ledger).warnings]


@pytest.mark.parametrize("marker", ["revoke grant=G1", "suspend"])
def test_ledger_lint_reports_future_stop_using_cli_clock(tmp_path: Path, marker: str) -> None:
    ledger = tmp_path / "ledger.md"
    at = "2026-12-21T03:00:00Z"
    text = (TIER4 / "ok.md").read_text(encoding="utf-8").rstrip()
    write_lf(ledger, f"{text}\n- Ghi sổ. <!-- tier4:{marker} at={at} -->\n")
    future = timed_cli(tmp_path, "ledger-lint", "--ledger", str(ledger), now="2026-12-21T09:59:59+07:00")
    assert future.returncode == 2, future.stderr
    assert future.stdout.splitlines()[2:] == [
        f"future_stop_marker: Dòng {len(text.splitlines()) + 1}: tier4:{marker.split()[0]} at={at}"
    ]
    arrived = timed_cli(tmp_path, "ledger-lint", "--ledger", str(ledger), now="2026-12-21T10:00:00+07:00")
    assert arrived.returncode == 0, arrived.stderr
    assert arrived.stdout.splitlines()[-1] == "Số cảnh báo: 0"


def test_ledger_lint_resolves_default_path(tmp_path: Path, monkeypatch) -> None:
    ledger = tmp_path / "docs/plans/TIER4-APPROVALS.md"
    ledger.parent.mkdir(parents=True)
    shutil.copyfile(TIER4 / "ok.md", ledger)
    monkeypatch.setenv("OPCOS_ROOT", str(tmp_path))
    result = cli(tmp_path, "ledger-lint")
    assert result.returncode == 0, result.stderr
    assert result.stdout.splitlines() == [str(ledger), "Số cảnh báo: 0"]


def test_cli_help_documents_exit_codes_and_subcommand_arguments(tmp_path: Path) -> None:
    result = cli(tmp_path, "--help")
    assert result.returncode == 0
    assert all(f"{code} " in result.stdout for code in (0, 1, 2, 3))
    descriptions = {
        "hash": ("Thư mục chứa hồ sơ", "Số thứ tự cổng", "In băm và đường dẫn"),
        "verify": ("Thư mục chứa hồ sơ", "Số thứ tự cổng", "Đường dẫn sổ duyệt"),
        "ledger-lint": ("Đường dẫn sổ duyệt", "Thoát 2 nếu có dấu thu hồi hoặc tạm ngừng ngoài mục dấu máy"),
        "ledger-row": (
            "Thời điểm ký", "Tên việc được duyệt", "Số thứ tự việc", "Kết luận của người ký",
            "Đường dẫn file phán quyết", "Băm SHA-256 của thứ được duyệt",
            "Băm SHA-256 của bản rà bảo mật", "Mã phiên của người ký", "Model thực tế",
        ),
    }
    for command, expected in descriptions.items():
        result = cli(tmp_path, command, "--help")
        assert result.returncode == 0
        help_text = " ".join(result.stdout.split())
        assert all(description in help_text for description in expected)


def test_bundle_empty_or_untracked_exit2(sprint: Path, tmp_path: Path) -> None:
    empty = sprint.parent / "empty"
    empty.mkdir()
    result = cli(tmp_path, "hash", str(empty), "--gate", "1")
    assert (result.returncode, result.stderr.partition(":")[0]) == (2, "empty_bundle")
    write_lf(empty / "PLAN.md", "# Kế hoạch chưa theo dõi\n")
    result = cli(tmp_path, "hash", str(empty), "--gate", "1")
    assert (result.returncode, result.stderr.partition(":")[0]) == (2, "empty_bundle")
    commit(tmp_path, (SPRINT.parent / "empty/PLAN.md").as_posix())
    result = cli(tmp_path, "hash", str(empty), "--gate", "2")
    assert (result.returncode, result.stderr.partition(":")[0]) == (2, "empty_bundle")


def test_bundle_unborn_git_repo_is_empty(tmp_path: Path) -> None:
    git(tmp_path, "init", "-q")
    result = cli(tmp_path, "hash", ".", "--gate", "1")
    assert (result.returncode, result.stderr.partition(":")[0]) == (2, "empty_bundle")


@pytest.mark.parametrize("change", ["unstaged", "staged", "staged-deletion"])
def test_bundle_dirty_tracked(sprint: Path, tmp_path: Path, change: str) -> None:
    path = (SPRINT / "evidence/img.png").as_posix()
    if change == "staged-deletion":
        git(tmp_path, "rm", "--", path)
    else:
        (tmp_path / path).write_bytes(b"changed")
        if change == "staged":
            git(tmp_path, "add", "--", path)
    result = cli(tmp_path, "hash", str(SPRINT), "--gate", "1")
    assert (result.returncode, result.stderr.partition(":")[0]) == (2, "dirty_bundle")


def test_bundle_excludes_old_verdict_name(sprint: Path, tmp_path: Path) -> None:
    baseline = bundle_hash(sprint, 1)
    legacy = sprint / "evidence/gate-3-verdict.md"
    receipts = sprint / "tier-receipts.jsonl"
    write_lf(legacy, "# Phán quyết cũ\n")
    write_lf(receipts, "{}\n")
    commit(tmp_path, SPRINT.as_posix())
    write_lf(legacy, "# Phán quyết cũ đã sửa\n")
    assert bundle_hash(sprint, 1) == baseline


@pytest.mark.parametrize(
    "filename",
    [
        "evidence/GATE-1-extra-VERDICT.md",
        "evidence/sub/GATE-1-VERDICT.md",
        "evidence/Gate-3-VERDICT.md",
        "evidence/tier-receipts.jsonl",
    ],
)
def test_bundle_includes_files_similar_to_exclusions(
    sprint: Path, tmp_path: Path, filename: str
) -> None:
    baseline, _ = bundle_hash(sprint, 1)
    evidence = sprint / filename
    evidence.parent.mkdir(parents=True, exist_ok=True)
    write_lf(evidence, "Bằng chứng nằm trong bộ hồ sơ.\n")
    rel = (SPRINT / filename).as_posix()
    commit(tmp_path, rel)
    digest, manifest = bundle_hash(sprint, 1)
    assert digest != baseline
    assert rel in dict(manifest)


def test_bundle_git_disables_repository_fsmonitor(sprint: Path, tmp_path: Path) -> None:
    git(tmp_path, "config", "--local", "core.fsmonitor", "true")
    assert _git(sprint, "config", "--get", "core.fsmonitor").strip() == b"false"
