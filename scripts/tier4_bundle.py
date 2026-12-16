"""Hash committed sprint evidence and check its link to a Tier 4 ledger row."""

from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
from codecs import BOM_UTF8
from dataclasses import dataclass
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path, PurePosixPath
from stat import S_ISREG
from typing import Optional

import _common as c
from _tier4_ledger import (
    Ledger,
    LedgerError,
    Row,
    _MODEL,
    _parse_row,
    has_reserved_markup,
    ledger_path,
    load,
    load_text,
    read_ledger_text,
    valid_ledger_text,
    verdict_sha256,
)

_GATE_DOCS = {1: "PLAN.md", 2: "REPORT.md"}
_GATE_VERDICTS = {gate: PurePosixPath("evidence", f"GATE-{gate}-VERDICT.md") for gate in _GATE_DOCS}
_VERDICT_FILE = re.compile(r"(?:GATE-\d+-VERDICT|gate-\d+-verdict)\.md")
_HEADING_2 = re.compile(r"^ {0,3}##(?:[ \t]+(.*?))?[ \t]*$")
_APPROVAL_HEADING = "Bản ghi duyệt thay"
_APPROVAL_DOCS = {"PLAN.md", "REPORT.md", "SPRINT.md"}
_APPROVAL_LABEL = re.compile(r"^(?P<bullet>(?:[-+*]|\d+[.)]) +)?\*\*(?P<label>[^*:]+):\*\*")
_APPROVAL_LABELS = {"Phương án chọn", "Phương án bị loại", "Nếu sai thì tốn gì", "Lời cấp"}
_DASH = "—"
# SPR-206 vòng 22d (Fable duyệt theo tên): dùng cùng khuôn cho dòng chạy thử và dòng được in.
_LEDGER_ROW_TEMPLATE = "| " + " | ".join((
    "{at}", "{task}", "{item}", "{verdict}", "{verdict_path}", "{verdict_sha}",
    "{subject_sha}", "{security_sha}", _DASH, _DASH, "{session}", "{model}",
)) + " |"
_ERROR_MESSAGES = {
    "bad_path": "Đường dẫn file phán quyết phải nằm trong một kho Git.",
    "bad_value": "Dữ liệu sổ hoặc tham số có giá trị sai hay không đọc được.",
    "bundle_mismatch": "Băm hồ sơ hiện tại lệch băm ghi trong sổ.",
    "dirty_bundle": (
        "Hồ sơ có thay đổi chưa ghi vào Git, không đọc được từ Git hoặc có nội dung "
        "ngoài khuôn trong mục Bản ghi duyệt thay."
    ),
    "duplicate_grant": "Sổ có mã lời cấp bị trùng.",
    "empty_bundle": "Git chưa theo dõi tài liệu chính của cổng trong hồ sơ.",
    "expired": "Lời cấp đã hết hạn tại giờ ký hoặc giờ đối chiếu.",
    "grant_model_mismatch": "Model ghi trong sổ khác model trong dấu máy của lời cấp tương ứng.",
    "io_error": "Không đọc hoặc ghi được dữ liệu kiểm.",
    "item2_not_effective": "Việc (2) không có hiệu lực trong lời cấp tại giờ ký hoặc giờ đối chiếu.",
    "missing": "Không tìm được sổ duyệt. Kiểm tra --ledger hoặc OPCOS_ROOT.",
    "missing_key": "Dấu máy trong sổ thiếu trường bắt buộc.",
    "missing_verdict": "Không có file phán quyết",
    "no_grant": "Sổ thiếu dấu máy của lời cấp.",
    "no_row": "Sổ thiếu dòng việc (2) hợp lệ khớp đường dẫn và băm phán quyết.",
    "not_git": "Không tìm được kho Git chứa hồ sơ.",
    "not_yet": "Lời cấp chưa bắt đầu tại thời điểm ký.",
    "revoked": "Dấu thu hồi làm phán quyết mất hiệu lực.",
    "stray_stop_marker": "Dấu thu hồi hoặc tạm ngừng nằm ngoài mục dấu máy của sổ.",
    "suspended": "Lần tạm ngừng làm dòng đã ký mất hiệu lực.",
    "unknown_kind": "Sổ có loại dấu máy chưa được hỗ trợ.",
    "verdict_empty": "File phán quyết rỗng hoặc chỉ có khoảng trắng.",
    "verdict_no_newline": "File phán quyết phải kết thúc bằng xuống dòng LF hoặc CRLF.",
    "verdict_nul": "File phán quyết chứa ký tự NUL.",
}
_EXIT_HELP = (
    "Mã thoát: 0 thành công, 1 băm hồ sơ lệch dòng sổ, 2 lỗi tham số hoặc dữ liệu kiểm, "
    "3 đường dẫn file phán quyết sai, lỗi đọc hoặc phân tích sổ gốc hay file phán quyết "
    "hoặc giá trị ghi sổ không hợp lệ trong ledger-row. "
    "Nếu verify thiếu file phán quyết thì thoát 2. "
    "Mã lỗi file phán quyết gồm missing_verdict, io_error, bad_value (sai UTF-8), "
    "verdict_bom, verdict_nul, verdict_empty và verdict_no_newline. "
    "Lỗi in kết quả hoặc trợ giúp (io_error) thoát 3 với ledger-row và 2 với các lệnh khác. "
    "dirty_bundle bao gồm mục Bản ghi duyệt thay có nội dung ngoài khuôn."
)
_OUTPUT_ERROR_MESSAGE = "io_error: khong in duoc ket qua ra dau ra chuan"


_BRACKETED_MODEL_MESSAGE = (
    "tên model có ngoặc — ghi mã model trần đúng như lời cấp "
    "(ví dụ claude-fable-5-2, không kèm [1m])."
)


class BundleError(Exception):
    """Bundle failure with a stable reason code for the CLI."""

    def __init__(self, reason_code: str, context: str = "", message: str = "") -> None:
        super().__init__(reason_code)
        self.reason_code = reason_code
        self.context = context
        self.message = message


@dataclass(frozen=True)
class VerdictFile:
    """Validated verdict text, digest and first line from one read."""

    text: str
    sha256: str
    first_line: str


class _OutputError(Exception):
    """The command could not write to stdout."""


def _print_result(text: str, *, end: str = "\n") -> None:
    stream = sys.stdout
    if stream is None:
        raise _OutputError
    try:
        print(text, end=end, file=stream, flush=True)
    except (OSError, ValueError) as error:
        # UnicodeEncodeError also inherits from ValueError.
        if __name__ == "__main__" or stream is sys.__stdout__:
            # A second flush at interpreter shutdown could replace the command's exit code.
            sys.stdout = None
        raise _OutputError from error


def _print_error(text: str) -> None:
    stream = sys.stderr
    if stream is None:
        return
    try:
        print(text, file=stream, flush=True)
    except (OSError, ValueError):
        if __name__ == "__main__" or stream is sys.__stderr__:
            sys.stderr = None


class _ArgumentParser(argparse.ArgumentParser):
    """Use the CLI's guarded writers for help and argument diagnostics."""

    help_error_exit = 2

    def print_help(self, file=None) -> None:
        if file is not None:
            super().print_help(file)
            return
        try:
            _print_result(self.format_help(), end="")
        except _OutputError:
            _print_error(_OUTPUT_ERROR_MESSAGE)
            self.exit(self.help_error_exit)

    def error(self, message: str) -> None:
        _print_error(f"{self.format_usage()}{self.prog}: error: {message}")
        self.exit(2)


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


def normalize_doc(text: str, gate: int, *, approval_record: bool = True) -> str:
    """Ignore recorded gate metadata and, for sprint gate documents, the approval record."""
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
            for line in lines[: end + 1]:
                key, separator, _ = line.partition(":")
                if not separator or key.rstrip() not in ignored:
                    output.append(line)
            end += 1

    if not approval_record:
        return "\n".join(output + lines[end:])

    skipping = False
    continuation_indent = None
    record_tail: list[str] = []
    for line, visible in zip(lines[end:], c.mask_markdown(lines[end:])):
        heading = _HEADING_2.fullmatch(visible)
        if heading:
            title = re.sub(r"[ \t]+#+$", "", heading[1] or "").strip()
            if title == _APPROVAL_HEADING:
                while output and not output[-1].strip():
                    output.pop()
                record_tail.clear()
                skipping = True
                continuation_indent = None
                continue
            if skipping:
                if output:
                    output.extend(record_tail)
                skipping = False
        if skipping:
            if not line.strip():
                record_tail.append(line)
                continue
            expanded = line.expandtabs(4)
            content = expanded.lstrip(" ")
            indent = len(expanded) - len(content)
            label = _APPROVAL_LABEL.match(content)
            if label and label["label"] not in _APPROVAL_LABELS:
                raise BundleError("dirty_bundle")
            bullet = label["bullet"] if label else None
            if bullet and bullet.startswith("- ") and indent <= 3:
                continuation_indent = indent + len(bullet)
            elif continuation_indent is None or indent < continuation_indent:
                raise BundleError("dirty_bundle")
            record_tail.clear()
        else:
            output.append(line)

    while output and not output[-1].strip():
        output.pop()
    return "\n".join(output) + ("\n" if output else "")


def _file_hash(path: PurePosixPath, data: bytes, gate: int) -> str:
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        return sha256(data).hexdigest()
    if path.suffix.lower() == ".md":
        text = normalize_doc(text, gate, approval_record=path.as_posix() in _APPROVAL_DOCS)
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
        (path, _file_hash(PurePosixPath(path).relative_to(sprint), _git(root, "show", f"{revision}:{path}"), gate))
        for path in files
    ]
    if _git(root, "rev-parse", "--verify", "HEAD").strip() != head:
        raise BundleError("dirty_bundle")
    joined = "".join(f"{path}\0{digest}\n" for path, digest in manifest)
    return sha256(joined.encode("utf-8")).hexdigest(), manifest


def _print_hash(args: argparse.Namespace) -> int:
    digest, manifest = bundle_hash(args.directory, args.gate)
    _print_result(digest)
    if args.manifest:
        for path, file_digest in manifest:
            _print_result(f"{file_digest}  {path}")
    return 0


def _resolve_ledger(path: Optional[Path]) -> Path:
    path = path if path is not None else ledger_path()
    if path is None:
        raise LedgerError("missing")
    return path


def _verify_row(directory: Path, gate: int, ledger: Ledger, *, now: datetime) -> Row:
    """Verify the verdict and committed bundle against a ledger snapshot."""
    root, sprint = _repo_sprint(directory)
    verdict = sprint / _GATE_VERDICTS[gate]
    verdict_file = read_verdict(root / verdict)
    rows = ledger.rows_for(2, verdict.as_posix())
    row = next((row for row in reversed(rows) if row.verdict_sha.lower() == verdict_file.sha256), None)
    if row is None:
        raise LedgerError("no_row")
    row_state = ledger.usable_at(row, now)
    if not row_state.valid:
        raise LedgerError(row_state.reason_code)

    digest, _ = bundle_hash(directory, gate)
    if row.subject_sha.lower() != digest:
        raise BundleError("bundle_mismatch", f"expected={row.subject_sha} actual={digest}")
    return row


def _verify(args: argparse.Namespace) -> int:
    path = _resolve_ledger(args.ledger)
    _print_result(str(path))
    now = datetime.now(timezone.utc)
    ledger = load(path, now=now)
    try:
        row = _verify_row(args.directory, args.gate, ledger, now=now)
    except BundleError as error:
        if error.reason_code != "bundle_mismatch":
            raise
        _print_result(error.context)
        _print_error(f"{error.reason_code}: {_ERROR_MESSAGES[error.reason_code]}")
        return 1
    _print_result(row.verdict)
    return 0


def _ledger_lint(args: argparse.Namespace) -> int:
    path = _resolve_ledger(args.ledger)
    _print_result(str(path))
    ledger = load(path, now=datetime.now(timezone.utc))
    _print_result(f"Số cảnh báo: {len(ledger.warnings)}")
    for warning in ledger.warnings:
        _print_result(warning)
    return 2 if ledger.has_stray_stop_marker or ledger.has_future_stop_marker else 0


def _require_verdict_location(path: Path | PurePosixPath) -> int:
    tail = PurePosixPath(path.parent.name, path.name)
    for gate, canonical in _GATE_VERDICTS.items():
        if tail == canonical:
            return gate
    raise BundleError("missing_verdict", str(path))


def read_verdict(path: Path) -> VerdictFile:
    """Read and validate a verdict at the canonical gate path."""
    _require_verdict_location(path)
    return _read_verdict_contents(path)


def _read_verdict_contents(path: Path) -> VerdictFile:
    """Validate a verdict and hash its bytes with LF line endings."""
    try:
        if not S_ISREG(path.stat().st_mode):
            raise BundleError("io_error", str(path), "file phán quyết phải là tệp thường")
        # Honor the verdict filename's exact spelling on case-insensitive filesystems.
        if path.name not in os.listdir(path.parent):
            raise BundleError("missing_verdict", str(path))
        data = path.read_bytes()
    except FileNotFoundError as error:
        raise BundleError("missing_verdict", str(path)) from error
    except OSError as error:
        raise BundleError("io_error", str(path)) from error
    if data.startswith(BOM_UTF8):
        raise BundleError("verdict_bom", str(path), "file phán quyết có BOM UTF-8")
    try:
        contents = data.decode("utf-8")
    except UnicodeDecodeError as error:
        raise BundleError("bad_value", str(path), "file phán quyết có dữ liệu UTF-8 không hợp lệ") from error
    if "\0" in contents:
        raise BundleError("verdict_nul", str(path))
    if not contents.strip():
        raise BundleError("verdict_empty", str(path))
    if not contents.endswith("\n"):
        raise BundleError("verdict_no_newline", str(path))
    first_line = contents.partition("\n")[0].removesuffix("\r")
    return VerdictFile(contents, verdict_sha256(data), first_line)


def format_ledger_row(
    *,
    at: str,
    task: str,
    item: int,
    verdict: str,
    verdict_path: str,
    verdict_sha: str,
    subject_sha: str,
    session: str,
    model: str,
    security_sha: Optional[str] = None,
) -> str:
    """Chỉ định dạng 12 ô, không kiểm dữ liệu hay chạy thử verify.

    Dòng in ra cho người dùng phải đi qua CLI ``ledger-row``.
    """
    return _LEDGER_ROW_TEMPLATE.format(
        at=at, task=task, item=item, verdict=verdict, verdict_path=verdict_path,
        verdict_sha=verdict_sha, subject_sha=subject_sha, session=session, model=model,
        security_sha=_DASH if security_sha is None else security_sha,
    )


def _ledger_row(args: argparse.Namespace) -> str:
    try:
        item = int(args.item)
    except ValueError as error:
        raise BundleError("bad_value") from error

    verdict = args.verdict_file
    try:
        root, directory = _repo_sprint(verdict.parent)
    except (BundleError, OSError, RuntimeError, ValueError) as error:
        if item == 2:
            _require_verdict_location(verdict)
        raise BundleError("bad_path") from error
    relative_verdict = directory / verdict.name

    if any(char in args.model for char in "[]<>"):
        raise BundleError("bad_value", message=_BRACKETED_MODEL_MESSAGE)
    if not _MODEL.fullmatch(args.model):
        raise BundleError("bad_value")

    verdict_file = _read_verdict_contents(verdict)
    contents = read_ledger_text(_resolve_ledger(args.ledger))
    if not contents.endswith("\n"):
        raise BundleError("bad_value", message="Sổ duyệt phải kết thúc bằng xuống dòng.")

    fields = dict(
        at=args.at, task=args.task, verdict=args.verdict, verdict_path=relative_verdict.as_posix(),
        verdict_sha=verdict_file.sha256, subject_sha=args.subject_sha, session=args.session, model=args.model,
    )
    raw_cells = (*fields.values(), args.item, args.security_sha)
    if any(
        not cell.strip() or any(char in cell for char in "|\r\n")
        for cell in raw_cells if cell is not None
    ):
        raise BundleError("bad_value")
    if args.subject_sha.strip() == _DASH or (
        args.security_sha is not None and args.security_sha.strip() == _DASH
    ):
        raise BundleError("bad_value")
    # Trial exactly the text the CLI would emit, including cell boundaries.
    # SPR-206 vòng 22d (Fable duyệt theo tên): chỉ gọi hàm định dạng công khai sau khi xác minh.
    row_text = _LEDGER_ROW_TEMPLATE.format(
        **fields, item=item, security_sha=_DASH if args.security_sha is None else args.security_sha,
    )
    try:
        row = _parse_row([cell.strip() for cell in row_text[1:-1].split("|")])
    except ValueError as error:
        raise BundleError("bad_value") from error
    now = datetime.now(timezone.utc)
    if row is None or row.at > now:
        raise BundleError("bad_value")
    if not valid_ledger_text(row_text) or has_reserved_markup(row_text):
        raise BundleError("bad_value")

    trial_at = row.at if item == 2 else now
    candidate = _check_row_in_ledger(contents, row_text, now=trial_at)
    if item == 2:
        gate = _require_verdict_location(relative_verdict)
        sprint = root / relative_verdict.parent.parent
        if _verify_row(sprint, gate, candidate, now=trial_at) != row:
            # The file may have changed since the candidate's verdict digest was computed.
            raise LedgerError("no_row")
    return format_ledger_row(**fields, item=item, security_sha=args.security_sha)


def _check_row_in_ledger(contents: str, row_text: str, *, now: datetime) -> Ledger:
    try:
        ledger = load_text(contents, now=now)
    except LedgerError as error:
        raise BundleError("bad_value") from error
    insert_after = ledger.last_approval_table_line
    if insert_after is None:
        raise BundleError("bad_value")
    state = ledger.state_at(now)
    lines = contents.splitlines(keepends=True)
    before = "".join(lines[:insert_after])
    after = "".join(lines[insert_after:])
    if before and not before.endswith("\n"):
        before += "\n"

    entry = row_text + "\n"
    # Repetition also checks stop-like text that spans adjacent rows.
    try:
        candidate = load_text(before + entry + after, now=now)
        repeated = load_text(before + entry * 2 + after, now=now)
    except LedgerError as error:
        raise BundleError("bad_value") from error
    for trial in (candidate, repeated):
        trial_state = trial.state_at(now)
        if trial.has_stray_stop_marker or (
            (trial_state.valid, trial_state.grant_id) != (state.valid, state.grant_id)
        ):
            raise BundleError("bad_value")
    return candidate


def main(argv: Optional[list[str]] = None) -> int:
    try:
        c.utf8_stdio()
    except (OSError, ValueError):
        # Let the result and diagnostic writers handle unavailable streams separately.
        pass
    parser = _ArgumentParser(description=__doc__, epilog=_EXIT_HELP)
    commands = parser.add_subparsers(dest="command", required=True)
    hash_parser = commands.add_parser("hash", help="Tính băm hồ sơ đã ghi vào Git.", epilog=_EXIT_HELP)
    verify_parser = commands.add_parser("verify", help="Đối chiếu hồ sơ với dòng sổ đã ký.", epilog=_EXIT_HELP)
    for command in (hash_parser, verify_parser):
        command.add_argument("directory", type=Path, help="Thư mục chứa hồ sơ sprint.")
        command.add_argument("--gate", required=True, type=int, choices=(1, 2), help="Số thứ tự cổng cần kiểm.")
    hash_parser.add_argument("--manifest", action="store_true", help="In băm và đường dẫn của từng file.")
    hash_parser.set_defaults(handler=_print_hash)
    ledger_help = "Đường dẫn sổ duyệt, mặc định tra theo OPCOS_ROOT."
    verify_parser.add_argument("--ledger", type=Path, help=ledger_help)
    verify_parser.set_defaults(handler=_verify)

    lint_parser = commands.add_parser(
        "ledger-lint",
        help="Kiểm cú pháp sổ và in cảnh báo.",
        description="Thoát 2 nếu có dấu thu hồi hoặc tạm ngừng ngoài mục dấu máy.",
        epilog=_EXIT_HELP,
    )
    lint_parser.add_argument("--ledger", type=Path, help=ledger_help)
    lint_parser.set_defaults(handler=_ledger_lint)

    row_parser = commands.add_parser(
        "ledger-row",
        help="In một dòng để người ký ghi vào sổ.",
        description=(
            "Chỉ với việc 2 (cổng sprint), file phán quyết phải có tên GATE-<n>-VERDICT.md "
            "trong thư mục evidence mà verify tìm. Tên khác bị từ chối với missing_verdict."
        ),
        epilog=_EXIT_HELP,
    )
    row_parser.help_error_exit = 3
    row_parser.add_argument("--at", required=True, help="Thời điểm ký theo ISO 8601 có múi giờ.")
    row_parser.add_argument("--task", required=True, help="Tên việc được duyệt.")
    row_parser.add_argument("--subject-sha", required=True, help="Băm SHA-256 của thứ được duyệt.")
    row_parser.add_argument("--session", required=True, help="Mã phiên của người ký.")
    row_parser.add_argument("--model", required=True, help="Model thực tế của người ký.")
    row_parser.add_argument("--item", metavar="{1,2,3,4,5}", required=True, help="Số thứ tự việc trong S8.")
    row_parser.add_argument("--verdict", metavar="{Đạt,Không đạt}", required=True, help="Kết luận của người ký.")
    row_parser.add_argument("--verdict-file", type=Path, required=True, help="Đường dẫn file phán quyết trong kho Git.")
    row_parser.add_argument("--security-sha", help="Băm SHA-256 của bản rà bảo mật nếu có.")
    row_parser.add_argument("--ledger", type=Path, help=ledger_help)

    args = parser.parse_args(argv)
    is_ledger_row = args.command == "ledger-row"
    input_error_exit = 3 if is_ledger_row else 2
    try:
        if is_ledger_row:
            _print_result(_ledger_row(args))
            return 0
        return args.handler(args)
    except _OutputError:
        _print_error(_OUTPUT_ERROR_MESSAGE)
        return input_error_exit
    except (BundleError, LedgerError) as error:
        code = error.reason_code
        context = f" {error.context}" if isinstance(error, BundleError) and error.context else ""
        message = getattr(error, "message", "") or _ERROR_MESSAGES[code]
        _print_error(f"{code}: {message}{context}")
        return input_error_exit
    except (OSError, ValueError) as error:
        if is_ledger_row and isinstance(error, ValueError):
            code = "bad_value"
        elif isinstance(error, (OSError, UnicodeError)):
            code = "io_error"
        else:
            raise
        _print_error(f"{code}: {_ERROR_MESSAGES[code]}")
        return input_error_exit


if __name__ == "__main__":
    sys.exit(main())
