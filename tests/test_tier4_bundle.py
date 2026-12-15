"""Verify bundle hashing and ledger commands against disposable Git repositories."""

from __future__ import annotations

import os
import shutil
import subprocess
from hashlib import sha256
from pathlib import Path

import pytest

from _tier4_ledger import load
from conftest import FIXTURES, run_script, write_lf
from tier4_bundle import bundle_files, bundle_hash, normalize_doc

TIER4 = FIXTURES / "tier4"
SPRINT = Path("docs/plans/s")
VERDICT = SPRINT / "evidence/GATE-1-VERDICT.md"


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
def sprint(tmp_path: Path) -> Path:
    git(tmp_path, "init", "-q")
    git(tmp_path, "config", "--local", "user.name", "Tier 4 Fixture")
    git(tmp_path, "config", "--local", "user.email", "tier4@example.invalid")
    git(tmp_path, "config", "--local", "commit.gpgsign", "false")
    git(tmp_path, "config", "--local", "core.autocrlf", "false")
    path = tmp_path / SPRINT
    shutil.copytree(TIER4 / "sprint-auth", path)
    commit(tmp_path, SPRINT.as_posix())
    return path


def cli(repo: Path, *args: str) -> subprocess.CompletedProcess:
    return run_script("tier4_bundle.py", *args, cwd=repo)


def ledger_row(
    repo: Path, verdict_file: Path, subject_sha: str, *extra: str
) -> subprocess.CompletedProcess:
    return cli(
        repo, "ledger-row", "--at", "2026-12-20T03:00:01Z", "--task", "Cổng 1",
        "--item", "2", "--verdict", "Đạt", "--verdict-file", str(verdict_file),
        "--subject-sha", subject_sha, "--session", "fixture-session",
        "--model", "claude-fable-5-2", *extra,
    )


def ledger_with_row(destination: Path, row: str) -> None:
    original = (TIER4 / "ok.md").read_text(encoding="utf-8")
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
    updated = updated.replace("## Cách kiểm", "## Bản ghi duyệt thay\n\nMẫu duyệt.\n\n## Cách kiểm")
    plan.write_bytes(updated.replace("\n", "\r\n").encode("utf-8"))
    write_lf(tmp_path / VERDICT, "# Phán quyết mẫu\n")
    commit(tmp_path, SPRINT.as_posix())
    assert bundle_hash(sprint, 1) == baseline
    assert "gate_1: approved" in normalize_doc(updated, 2)


def test_normalize_doc_preserves_heading_example_and_final_newline() -> None:
    example = "```md\n## Bản ghi duyệt thay\nVí dụ.\n```\n"
    actual = "## Bản ghi duyệt thay\nĐược duyệt.\n### Chi tiết\nĐã đối chiếu."
    assert normalize_doc(example + actual, 1) == example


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


def test_verify_exit_codes(sprint: Path, tmp_path: Path) -> None:
    digest, _ = bundle_hash(sprint, 1)
    verdict_path = tmp_path / VERDICT
    write_lf(verdict_path, "# Phán quyết mẫu\n")
    row = ledger_row(tmp_path, verdict_path, digest)
    assert row.returncode == 0, row.stderr
    ledger = tmp_path / "ledger.md"
    ledger_with_row(ledger, row.stdout)
    args = ("verify", str(SPRINT), "--gate", "1", "--ledger", str(ledger))
    result = cli(tmp_path, *args)
    assert result.returncode == 0, result.stderr
    assert str(ledger) in result.stdout

    write_lf(sprint / "evidence/new.txt", "Bằng chứng mới.\n")
    commit(tmp_path, (SPRINT / "evidence/new.txt").as_posix())
    assert cli(tmp_path, *args).returncode == 1

    write_lf(verdict_path, "# Phán quyết đã đổi\n")
    assert cli(tmp_path, *args).returncode == 2


def test_ledger_row_has_12_cells_and_hash(tmp_path: Path) -> None:
    verdict = tmp_path / VERDICT.name
    data = "# Phán quyết mẫu\r\n".encode("utf-8")
    verdict.write_bytes(data)
    subject_sha = "a" * 64
    security_sha = "b" * 64
    row = ledger_row(tmp_path, verdict, subject_sha, "--security-sha", security_sha)
    assert row.returncode == 0, row.stderr
    assert len(row.stdout.splitlines()) == 1
    assert len(row.stdout.strip().strip("|").split("|")) == 12
    assert sha256(data).hexdigest() in row.stdout
    assert "| — | — |" in row.stdout

    ledger = tmp_path / "ledger.md"
    ledger_with_row(ledger, row.stdout)
    parsed = load(ledger)
    assert not parsed.warnings
    (entry,) = parsed.rows_for(2, verdict.name)
    assert entry.verdict_sha == sha256(data).hexdigest()
    assert entry.subject_sha == subject_sha
    assert entry.security_sha == security_sha


def test_ledger_lint_reports_bad_row(tmp_path: Path) -> None:
    ledger = TIER4 / "row-bad-cols.md"
    result = cli(tmp_path, "ledger-lint", "--ledger", str(ledger))
    assert result.returncode == 0, result.stderr
    assert result.stdout.splitlines() == [str(ledger), *load(ledger).warnings]

    missing = tmp_path / "missing.md"
    result = cli(tmp_path, "ledger-lint", "--ledger", str(missing))
    assert result.returncode == 2
    assert str(missing) in result.stdout
    assert result.stderr.strip() == "missing"


def test_ledger_lint_resolves_default_path(tmp_path: Path, monkeypatch) -> None:
    ledger = tmp_path / "docs/plans/TIER4-APPROVALS.md"
    ledger.parent.mkdir(parents=True)
    shutil.copyfile(TIER4 / "ok.md", ledger)
    monkeypatch.setenv("OPCOS_ROOT", str(tmp_path))
    result = cli(tmp_path, "ledger-lint")
    assert result.returncode == 0, result.stderr
    assert result.stdout.strip() == str(ledger)


def test_bundle_empty_or_untracked_exit2(sprint: Path, tmp_path: Path) -> None:
    empty = sprint.parent / "empty"
    empty.mkdir()
    result = cli(tmp_path, "hash", str(empty), "--gate", "1")
    assert (result.returncode, result.stderr.strip()) == (2, "empty_bundle")
    write_lf(empty / "PLAN.md", "# Kế hoạch chưa theo dõi\n")
    result = cli(tmp_path, "hash", str(empty), "--gate", "1")
    assert (result.returncode, result.stderr.strip()) == (2, "empty_bundle")
    commit(tmp_path, (SPRINT.parent / "empty/PLAN.md").as_posix())
    result = cli(tmp_path, "hash", str(empty), "--gate", "2")
    assert (result.returncode, result.stderr.strip()) == (2, "empty_bundle")


def test_bundle_unborn_git_repo_is_empty(tmp_path: Path) -> None:
    git(tmp_path, "init", "-q")
    result = cli(tmp_path, "hash", ".", "--gate", "1")
    assert (result.returncode, result.stderr.strip()) == (2, "empty_bundle")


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
    assert (result.returncode, result.stderr.strip()) == (2, "dirty_bundle")


def test_bundle_excludes_old_verdict_name(sprint: Path, tmp_path: Path) -> None:
    baseline = bundle_hash(sprint, 1)
    legacy = sprint / "evidence/gate-1-verdict.md"
    receipts = sprint / "tier-receipts.jsonl"
    write_lf(legacy, "# Phán quyết cũ\n")
    write_lf(receipts, "{}\n")
    commit(tmp_path, SPRINT.as_posix())
    write_lf(legacy, "# Phán quyết cũ đã sửa\n")
    assert bundle_hash(sprint, 1) == baseline
