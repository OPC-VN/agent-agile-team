"""Công cụ trích kịch bản và kiểm tệp tiêu chí thử áp lực."""

import argparse
import re
import sys
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

SEPARATOR = re.compile(r"^={3,}\s*(.*?)\s*={3,}$")
GRADING_HINT = re.compile(r"CHẤM|Đáp án|Kỳ vọng", re.IGNORECASE)
DEFAULT_MIN_LEN = 40


class InputError(Exception):
    """Tệp đầu vào không đọc được."""


@dataclass
class ScenarioBlock:
    """Thân khối và vị trí dòng đầu của thân trong tệp nguồn."""

    code: str
    first_line: int
    lines: list[str]


def _read_lines(path: Path) -> list[str]:
    try:
        with path.open(encoding="utf-8-sig", newline="") as source:
            return source.readlines()
    except UnicodeDecodeError as exc:
        raise InputError(f"{path}: không đọc được UTF-8 ({exc.reason})") from exc
    except OSError as exc:
        raise InputError(f"{path}: {exc.strerror or exc}") from exc


def read_scenarios(path: Path) -> list[ScenarioBlock]:
    """Đọc theo thứ tự gốc, giữ cả các khối có mã trùng."""
    blocks: list[ScenarioBlock] = []
    for number, line in enumerate(_read_lines(path), start=1):
        separator = SEPARATOR.fullmatch(line.rstrip())
        fields = separator[1].split(maxsplit=1) if separator else []
        if fields:
            blocks.append(ScenarioBlock(fields[0], number + 1, []))
        elif blocks:
            blocks[-1].lines.append(line)
    return blocks


def _extract(path: Path, code: str, no_grading: bool) -> int:
    matches = [block for block in read_scenarios(path) if block.code == code]
    if not matches:
        print(f"{path}: không có mã {code}", file=sys.stderr)
        return 2
    if len(matches) > 1:
        print(f"{path}: mã trùng {code}", file=sys.stderr)
        return 2

    block = matches[0]
    lines = block.lines
    if no_grading:
        for index, line in enumerate(lines):
            if line.lstrip().casefold().startswith("--- chấm"):
                lines = lines[:index]
                break

    for number, line in enumerate(lines, start=block.first_line):
        if GRADING_HINT.search(line):
            print(f"{path}:{number}: cảnh báo có dấu hiệu chấm trong khối {code}", file=sys.stderr)
            break

    sys.stdout.write("".join(lines))
    return 0


def _check_criteria(criteria: Path, scenarios: list[Path], min_len: int) -> int:
    sources: dict[str, list[tuple[Path, str]]] = defaultdict(list)
    for path in scenarios:
        for block in read_scenarios(path):
            for raw in block.lines:
                line = raw.strip()
                if len(line) >= min_len and line and not line.startswith(("#", "===")):
                    sources[line].append((path, block.code))

    found = False
    for number, raw in enumerate(_read_lines(criteria), start=1):
        for path, code in dict.fromkeys(sources.get(raw.strip(), [])):
            print(f"{criteria}:{number}: trùng {path} khối {code}")
            found = True
    return int(found)


def main(argv: Optional[list[str]] = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    extract = commands.add_parser("extract", help="in thân khối kịch bản theo mã")
    extract.add_argument("scenarios", type=Path)
    extract.add_argument("code", metavar="mã")
    extract.add_argument("--no-grading", action="store_true", help="cắt từ dòng --- CHẤM")

    check = commands.add_parser("check-criteria", help="tìm dòng kịch bản bị dán vào tệp tiêu chí")
    check.add_argument("criteria", type=Path)
    check.add_argument("scenarios", type=Path, nargs="+")
    check.add_argument(
        "--min-len", type=int, default=DEFAULT_MIN_LEN, help="ngưỡng độ dài dòng mặc định %(default)s"
    )
    args = parser.parse_args(argv)

    try:
        if args.command == "extract":
            return _extract(args.scenarios, args.code, args.no_grading)
        return _check_criteria(args.criteria, args.scenarios, args.min_len)
    except InputError as exc:
        print(exc, file=sys.stderr)
        return 2


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", newline="")
    sys.exit(main())
