"""SPR-65 vòng sửa 1 — `orbit_workflow.py check` giữ hợp đồng mã thoát với đầu vào lạ (Tech Reviewer, Nên sửa 3).

Mã 2 = lỗi đầu vào; không traceback, không mã 1 (mã 1 nghĩa là «có phát hiện»).
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
TOOL = REPO / "scripts" / "orbit_workflow.py"
TEMPLATE = REPO / "hosts" / "orbit" / "sprint-agile.workflow.json"


def run_check(path):
    return subprocess.run(
        [sys.executable, "-B", str(TOOL), "check", str(path)],
        capture_output=True,
        stdin=subprocess.DEVNULL,
        timeout=120,
    )


def test_lone_surrogate_in_name_does_not_crash(tmp_path):
    text = TEMPLATE.read_text(encoding="utf-8")
    text = text.replace('"name": "Sprint agile"', '"name": "\\ud800"', 1)
    assert '"\\ud800"' in text
    path = tmp_path / "surrogate.json"
    path.write_text(text, encoding="utf-8")
    proc = run_check(path)
    assert b"Traceback" not in proc.stderr, proc.stderr.decode("utf-8", "replace")
    assert proc.returncode in (0, 1)


def test_deeply_nested_json_is_input_error(tmp_path):
    depth = 200_000
    path = tmp_path / "deep.json"
    path.write_text("[" * depth + "]" * depth, encoding="utf-8")
    proc = run_check(path)
    assert b"Traceback" not in proc.stderr, proc.stderr.decode("utf-8", "replace")
    assert proc.returncode == 2
    assert proc.stdout == b""
