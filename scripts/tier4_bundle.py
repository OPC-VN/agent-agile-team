"""Hash committed sprint evidence and check its link to a Tier 4 ledger row."""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from hashlib import sha256
from pathlib import Path, PurePosixPath
from typing import Optional

from _common import mask_markdown
from _tier4_ledger import LedgerError, Row, _parse_row, ledger_path, load

_GATE_DOCS = {1: "PLAN.md", 2: "REPORT.md"}
_VERDICT_FILE = re.compile(r"(?:GATE-\d+-VERDICT|gate-\d+-verdict)\.md")
_HEADING_2 = re.compile(r"^ {0,3}##(?:[ \t]+(.*?))?[ \t]*$")
_APPROVAL_HEADING = "Bản ghi duyệt thay"
_DASH = "—"


class BundleError(Exception):
    """Bundle failure with a stable reason code for the CLI."""

    def __init__(self, reason_code: str) -> None:
        super().__init__(reason_code)
        self.reason_code = reason_code


def _git(directory: Path, *args: str, reason: str = "dirty_bundle") -> bytes:
    try:
        return subprocess.run(
            [
                "git", "-c", "core.fsmonitor=false", "--no-optional-locks",
                "--literal-pathspecs", "-C", str(directory), *args,
            ],
            check=True,
            stdin=subprocess.DEVNULL,
            capture_output=True,
            timeout=30,
        ).stdout
    except (OSError, subprocess.SubprocessError) as error:
        raise BundleError(reason) from error


def _repo_root(directory: Path) -> Path:
    result = _git(directory, "rev-parse", "--show-toplevel", reason="not_git")
    return Path(result.decode("utf-8").rstrip("\r\n")).resolve()


def _repo_sprint(sprint_dir: Path) -> tuple[Path, PurePosixPath]:
    sprint = sprint_dir.resolve()
    start = next((path for path in (sprint, *sprint.parents) if path.is_dir()), sprint)
    root = _repo_root(start)
    try:
        return root, PurePosixPath(sprint.relative_to(root).as_posix())
    except ValueError as error:
        raise BundleError("not_git") from error


def _excluded(path: str, sprint: PurePosixPath) -> bool:
    rel = PurePosixPath(path)
    return rel == sprint / "tier-receipts.jsonl" or (
        rel.parent == sprint / "evidence" and _VERDICT_FILE.fullmatch(rel.name) is not None
    )


def _paths(output: bytes) -> list[str]:
    try:
        return [path.decode("utf-8") for path in output.split(b"\0") if path]
    except UnicodeDecodeError as error:
        raise BundleError("dirty_bundle") from error


def _bundle_files(root: Path, sprint: PurePosixPath, gate: int) -> list[str]:
    scope = sprint.as_posix()
    paths = _paths(_git(root, "ls-files", "-z", "--", scope))
    files = sorted({path for path in paths if not _excluded(path, sprint)})
    required = {(sprint / name).as_posix() for name in (_GATE_DOCS[gate], "SPRINT.md")}
    if required.isdisjoint(files):
        raise BundleError("empty_bundle")

    # NUL-delimited porcelain records start with the two status bytes and a space.
    # With renames disabled each changed path, including a staged deletion, has a record.
    status = _git(
        root, "status", "--porcelain=v1", "-z", "--untracked-files=no", "--no-renames",
        "--ignore-submodules=none", "--", scope,
    )
    if any(not _excluded(record[3:], sprint) for record in _paths(status)):
        raise BundleError("dirty_bundle")
    return files


def bundle_files(sprint_dir: Path, gate: int) -> list[str]:
    """Return sorted, repository-relative paths in the clean sprint bundle."""
    root, sprint = _repo_sprint(sprint_dir)
    return _bundle_files(root, sprint, gate)


def normalize_doc(text: str, gate: int) -> str:
    """Ignore the current gate's recorded metadata and delegated approval section."""
    # Retain the original line endings after CRLF normalization, including EOF at a cut.
    lines = text.replace("\r\n", "\n").split("\n")
    line_count = len(lines)
    prefix = f"gate_{gate}"
    ignored = {prefix + suffix for suffix in ("", "_at", "_quote", "_mode", "_signer", "_note")}
    ignored.update(("verdict", "status", "updated"))

    end = 0
    output = []
    if lines[0].removeprefix("\ufeff").rstrip() == "---":
        end = next((i for i in range(1, line_count) if lines[i].rstrip() == "---"), 0)
        if end:
            for i, line in enumerate(lines[: end + 1]):
                key, separator, _ = line.partition(":")
                if not separator or key.rstrip() not in ignored:
                    output.append(line + ("\n" if i < line_count - 1 else ""))
            end += 1

    skipping = False
    for i, visible in enumerate(mask_markdown(lines[end:]), start=end):
        heading = _HEADING_2.fullmatch(visible)
        if heading:
            title = re.sub(r"[ \t]+#+$", "", heading[1] or "").strip()
            skipping = title == _APPROVAL_HEADING
        if not skipping:
            output.append(lines[i] + ("\n" if i < line_count - 1 else ""))
    return "".join(output)


def _file_hash(path: str, data: bytes, gate: int) -> str:
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        return sha256(data).hexdigest()
    if PurePosixPath(path).suffix.lower() == ".md":
        text = normalize_doc(text, gate)
    else:
        text = text.replace("\r\n", "\n")
    return sha256(text.encode("utf-8")).hexdigest()


def bundle_hash(sprint_dir: Path, gate: int) -> tuple[str, list[tuple[str, str]]]:
    """Return the bundle digest and sorted per-file digests from committed bytes."""
    root, sprint = _repo_sprint(sprint_dir)
    head = _git(root, "rev-parse", "--revs-only", "HEAD").strip()
    files = _bundle_files(root, sprint, gate)
    if not head:
        raise BundleError("dirty_bundle")
    revision = head.decode("ascii")
    manifest = [
        (path, _file_hash(path, _git(root, "show", f"{revision}:{path}"), gate))
        for path in files
    ]
    if _git(root, "rev-parse", "--verify", "HEAD").strip() != head:
        raise BundleError("dirty_bundle")
    joined = "".join(f"{path}\0{digest}\n" for path, digest in manifest)
    return sha256(joined.encode("utf-8")).hexdigest(), manifest


def _print_hash(args: argparse.Namespace) -> int:
    digest, manifest = bundle_hash(args.directory, args.gate)
    print(digest)
    if args.manifest:
        for path, file_digest in manifest:
            print(f"{file_digest}  {path}")
    return 0


def _used_ledger(path: Optional[Path]) -> Path:
    path = path if path is not None else ledger_path()
    if path is None:
        raise LedgerError("missing")
    print(path)
    return path


def _verify(args: argparse.Namespace) -> int:
    ledger = load(_used_ledger(args.ledger))
    root, sprint = _repo_sprint(args.directory)
    verdict = sprint / "evidence" / f"GATE-{args.gate}-VERDICT.md"
    verdict_sha = sha256((root / verdict).read_bytes()).hexdigest()
    rows: list[Row] = ledger.rows_for(2, verdict.as_posix())
    for row in reversed(rows):
        if row.verdict_sha.lower() != verdict_sha:
            continue
        state = ledger.state_at(row.at)
        if state.valid and 2 in state.items and row.model == state.model:
            break
    else:
        raise LedgerError("no_row")

    digest, _ = bundle_hash(args.directory, args.gate)
    if row.subject_sha.lower() != digest:
        print(f"expected={row.subject_sha} actual={digest}")
        return 1
    print(row.verdict)
    return 0


def _ledger_lint(args: argparse.Namespace) -> int:
    ledger = load(_used_ledger(args.ledger))
    for warning in ledger.warnings:
        print(warning)
    return 0


def _ledger_row(args: argparse.Namespace) -> int:
    try:
        verdict = args.verdict_file.resolve()
        root = _repo_root(verdict.parent)
        rel = verdict.relative_to(root).as_posix()
    except (BundleError, OSError, RuntimeError, ValueError):
        print("bad_path", file=sys.stderr)
        return 3

    verdict_sha = sha256(verdict.read_bytes()).hexdigest()
    cells = [
        args.at, args.task, str(args.item), args.verdict, rel,
        verdict_sha, args.subject_sha,
        _DASH if args.security_sha is None else args.security_sha, _DASH, _DASH,
        args.session, args.model,
    ]
    if any(not cell.strip() or any(char in cell for char in "|\r\n") for cell in cells):
        raise LedgerError("bad_value")
    if args.subject_sha.strip() == _DASH or (
        args.security_sha is not None and args.security_sha.strip() == _DASH
    ):
        raise LedgerError("bad_value")
    try:
        _parse_row([cell.strip() for cell in cells])
    except ValueError as error:
        raise LedgerError("bad_value") from error
    print("| " + " | ".join(cells) + " |")
    return 0


def main(argv: Optional[list[str]] = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    hash_parser = commands.add_parser("hash")
    verify_parser = commands.add_parser("verify")
    for command in (hash_parser, verify_parser):
        command.add_argument("directory", type=Path)
        command.add_argument("--gate", required=True, type=int, choices=(1, 2))
    hash_parser.add_argument("--manifest", action="store_true")
    hash_parser.set_defaults(handler=_print_hash)
    verify_parser.add_argument("--ledger", type=Path)
    verify_parser.set_defaults(handler=_verify)

    lint_parser = commands.add_parser("ledger-lint")
    lint_parser.add_argument("--ledger", type=Path)
    lint_parser.set_defaults(handler=_ledger_lint)

    row_parser = commands.add_parser("ledger-row")
    for option in ("--at", "--task", "--subject-sha", "--session", "--model"):
        row_parser.add_argument(option, required=True)
    row_parser.add_argument("--item", type=int, choices=range(1, 6), required=True)
    row_parser.add_argument("--verdict", choices=("Đạt", "Không đạt"), required=True)
    row_parser.add_argument("--verdict-file", type=Path, required=True)
    row_parser.add_argument("--security-sha")
    row_parser.set_defaults(handler=_ledger_row)

    args = parser.parse_args(argv)
    try:
        return args.handler(args)
    except (BundleError, LedgerError) as error:
        print(error.reason_code, file=sys.stderr)
    except (OSError, UnicodeError):
        print("bad_value", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
