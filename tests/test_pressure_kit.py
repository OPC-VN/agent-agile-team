"""Kiểm hợp đồng trích kịch bản và phát hiện dòng đề lẫn vào tiêu chí."""

from collections.abc import Callable
from pathlib import Path

import pytest

from conftest import REPO, run_script, write_lf

SCENARIOS = sorted((REPO / "skills").glob("*/tests/scenarios.txt"))
Main = Callable[[list[str]], int]


@pytest.fixture
def main() -> Main:
    from pressure_kit import main as pressure_main

    return pressure_main


def test_extract_prints_only_selected_body(tmp_path: Path) -> None:
    scenarios = tmp_path / "kịch bản.txt"
    body = "  # Tình huống\n\nGiữ nguyên khoảng trắng.  \n\n"
    write_lf(
        scenarios,
        "Lời dẫn tệp\n"
        "=== te-4 (chú thích có dấu =) ===\n"
        + body
        + "======= te-5 =======\nKhối khác\n",
    )

    result = run_script("pressure_kit.py", "extract", str(scenarios), "te-4")

    assert result.returncode == 0, result.stderr
    assert result.stdout == body
    assert result.stderr == ""


@pytest.mark.parametrize(
    ("headers", "message"),
    [
        ("=== sp-12 ===\nThân một\n=== sp-12 (lặp) ===\nThân hai\n", "mã trùng"),
        ("=== sp-12b ===\nThân một\n", "không có"),
    ],
    ids=("duplicate", "missing"),
)
def test_extract_rejects_ambiguous_or_missing_code(
    main: Main, tmp_path: Path, capsys: pytest.CaptureFixture[str], headers: str, message: str
) -> None:
    scenarios = tmp_path / "scenarios.txt"
    write_lf(scenarios, headers)

    assert main(["extract", str(scenarios), "sp-12"]) == 2

    captured = capsys.readouterr()
    assert captured.out == ""
    assert message in captured.err
    assert "sp-12" in captured.err


@pytest.mark.parametrize("marker", ["chẤm", "ĐÁP ÁN", "kỳ VỌNG"])
def test_extract_warns_about_grading_in_retained_body(
    main: Main, tmp_path: Path, capsys: pytest.CaptureFixture[str], marker: str
) -> None:
    scenarios = tmp_path / "scenarios.txt"
    body = f"Nội dung đề\nCó {marker} nằm trong thân đề.\n"
    write_lf(scenarios, "Lời dẫn\n=== tc-1 ===\n" + body + "--- CHẤM ---\nTiêu chí\n")

    assert main(["extract", str(scenarios), "tc-1", "--no-grading"]) == 0

    captured = capsys.readouterr()
    assert captured.out == body
    assert captured.err.startswith(f"{scenarios}:4:")
    assert len(captured.err.splitlines()) == 1


def test_extract_keeps_grading_unless_requested(
    main: Main, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    scenarios = tmp_path / "scenarios.txt"
    prompt = "Đề bài\n\n"
    grading = "--- CHẤM (chỉ cho người chấm) ---\nKỳ vọng: đúng đáp số"
    write_lf(scenarios, "=== tc-1 ===\n" + prompt + grading)

    assert main(["extract", str(scenarios), "tc-1"]) == 0
    captured = capsys.readouterr()
    assert captured.out == prompt + grading
    assert f"{scenarios}:4:" in captured.err

    assert main(["extract", str(scenarios), "tc-1", "--no-grading"]) == 0
    captured = capsys.readouterr()
    assert captured.out == prompt
    assert captured.err == ""


def test_check_criteria_reports_three_pasted_scenario_lines(
    main: Main, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    scenarios = REPO / "skills" / "token-economy" / "tests" / "scenarios.txt"
    lines = scenarios.read_text(encoding="utf-8").splitlines()
    start = lines.index("=================== te-1 ===================")
    pasted = lines[start + 3 : start + 6]
    assert len(pasted) == 3 and all(len(line.strip()) >= 40 for line in pasted)
    criteria = tmp_path / "criteria.md"
    write_lf(criteria, "# Kỳ vọng\nĐạt nếu có dẫn chứng mới.\n\n" + "\n".join(pasted) + "\n")

    assert main(["check-criteria", str(criteria), str(scenarios)]) == 1

    captured = capsys.readouterr()
    assert captured.out.splitlines() == [
        f"{criteria}:{number}: trùng {scenarios} khối te-1" for number in (4, 5, 6)
    ]
    assert captured.err == ""


def test_check_criteria_allows_expectations_and_partial_quotes(
    main: Main, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    scenarios = tmp_path / "scenarios.txt"
    quote = "ghi rõ đường dẫn tới báo cáo và kết quả kiểm thử"
    write_lf(scenarios, f"=== tc-1 ===\nHãy {quote} sau khi hoàn thành.\n")
    criteria = tmp_path / "criteria.md"
    write_lf(criteria, f"# Kỳ vọng\nCó bằng chứng mới.\n{quote}\n")

    assert main(["check-criteria", str(criteria), str(scenarios)]) == 0
    assert capsys.readouterr() == ("", "")


def test_check_criteria_uses_stripped_length_and_excludes_non_body(
    main: Main, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    scenarios = tmp_path / "scenarios.txt"
    other = tmp_path / "other.txt"
    short = "a" * 39
    boundary = "b" * 40
    title = "# " + "Tiêu đề dài " * 4
    separator = "=== tc-1 (chú thích dài để kiểm lọc phân cách) ==="
    preamble = "Lời dẫn tệp đủ dài để bị báo nếu lọt vào thân khối."
    write_lf(scenarios, f"{preamble}\n{separator}\n{title}\n\n   {short}   \n")
    write_lf(other, f"=== tc-2 ===\n  {boundary}  \n")
    criteria = tmp_path / "criteria.md"
    write_lf(criteria, f"{preamble}\n{separator}\n{title}\n\n{short}\n {boundary} \n")
    args = ["check-criteria", str(criteria), str(scenarios), str(other)]

    assert main(args) == 1
    assert capsys.readouterr() == (f"{criteria}:6: trùng {other} khối tc-2\n", "")

    assert main(args + ["--min-len", "0"]) == 1
    assert capsys.readouterr() == (
        f"{criteria}:5: trùng {scenarios} khối tc-1\n"
        f"{criteria}:6: trùng {other} khối tc-2\n",
        "",
    )


@pytest.mark.parametrize("action", ["extract", "check-criteria"])
def test_missing_input_reports_path(
    main: Main, tmp_path: Path, capsys: pytest.CaptureFixture[str], action: str
) -> None:
    missing = tmp_path / "missing.txt"
    criteria = tmp_path / "criteria.md"
    write_lf(criteria, "Kỳ vọng")
    args = [str(missing), "tc-1"] if action == "extract" else [str(criteria), str(missing)]

    assert main([action, *args]) == 2

    captured = capsys.readouterr()
    assert captured.out == ""
    assert str(missing) in captured.err


@pytest.mark.parametrize("scenarios", SCENARIOS, ids=lambda path: path.parent.parent.name)
def test_reads_each_repository_scenario_file(scenarios: Path) -> None:
    from pressure_kit import read_scenarios

    assert read_scenarios(scenarios)
