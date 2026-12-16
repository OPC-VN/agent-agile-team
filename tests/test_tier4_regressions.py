"""Bộ hồi quy cố định cho Duyệt Tier 4 (SPR-206 TK8, review vòng 1–12).

Mỗi phát hiện review là một ca tên `test_r<vòng>_<mô tả>`. Dòng tổng theo vòng đếm bằng tiền tố tên.
Không xoá hay đổi kỳ vọng ca nào; cần đổi thì hỏi Fable trước (quyết của điều phối, 2026-12-16).
Vòng 12: siết/đổi tên/gộp theo quyết Fable 2026-12-16. Ca `test_behavior_*` giữ từ các vòng cũ nhưng không đếm vào dòng tổng theo vòng;
ca `test_r9_control_*` là đối chứng (sổ sạch vẫn `ok`).
Vòng 13: đổi tên theo máy kiểm; revoke-after-use đổi kỳ vọng theo quyết Fable 2026-12-16.
Vòng 14: r1 guard + dạng assert hai ca r1 theo quyết Fable 2026-12-16
Ca `test_r<N>_guard_*` PASS ở mốc trước sửa vòng N (đo bằng evidence/regression_namecheck.py) — giữ làm lưới chặn, không đếm là ca bắt lỗi.

Phát hiện không viết thành ca (một dòng mỗi phát hiện):
- r1: SC6 đo mốc, hồ sơ `evidence/review-*.md`, PLAN `TK9`, số coverage, ghim `skill_sha` — bỏ, vì là việc hồ sơ/đo, không phải hành vi của mã.
- r1: `subject_sha` không gắn cổng — bỏ, vì Fable quyết ngoài phạm vi (ghi `CO`), mã không đổi.
- r1: FR1.4 «không tính» lệch mã đóng cả sổ — bỏ, vì là lệch chữ SPEC chờ lời gật Cổng 2; hành vi đóng an toàn có ca ở r2–r4.
- r1: `lane merge --gate2` không đọc `gate_2_mode`/sổ — bỏ, vì nằm ngoài plugin này.
- r2: `check.py`/`verify` không đọc `ledger.warnings` — bỏ ca riêng, vì thiết kế đã đổi: dấu dừng lạc làm chính `state_at` hỏng (`stray_stop_marker`), kiểm ở ca r2.
- r3: bộ che mã `_can_continue`/`_closes_later` — bỏ ca đọc hàm, vì hàm đã xoá ở vòng 4; chỉ giữ ca hành vi (code span nối qua mục → `bad_value`).
- r3: `ledger-lint` lỗi `io_error` trên console cp1252 không đặt `PYTHONIOENCODING` — bỏ, vì chưa sửa ở HEAD (giới hạn đã biết, Ghi chú), viết ca sẽ là ca giả.
"""

from __future__ import annotations

import re
import subprocess
from datetime import datetime
from pathlib import Path

import pytest

import check
from _tier4_ledger import STOP_WORDS, LedgerError, load, verdict_sha256
from conftest import FIXTURES, SCRIPTS, run_script, write_lf
from test_check_tier4 import (  # noqa: F401  (dossier là fixture)
    FLOOR_TABLE,
    GATE_AT,
    MODEL,
    TIER4_RECORD,
    append_row,
    assert_invalid,
    assert_mode_valid,
    configure_gate,
    dossier,
    findings,
    replace,
)
from test_tier4_bundle import (  # noqa: F401  (sprint, clean_git_env là fixture)
    APPROVAL_RECORD,
    ROW_AT,
    SPRINT,
    VERDICT,
    bundle_hash,
    clean_git_env,
    cli,
    commit,
    git,
    ledger_row,
    ledger_with_row,
    sprint,
    timed_cli,
)
from test_tier4_ledger import STOP_AT, write_ledger_with
from tier4_bundle import BundleError, format_ledger_row, normalize_doc

NOW = "2026-12-21T12:00:00+07:00"
SIGNING = datetime.fromisoformat(NOW)  # giờ có múi giờ, như `verify` và `check.py`
CHECK_VERDICT = "evidence/GATE-1-VERDICT.md"


def reasons(result: subprocess.CompletedProcess) -> tuple:
    return result.returncode, result.stderr.partition(":")[0]


def assert_never_authorizes(path: Path) -> None:
    """Sổ hoặc bị đóng (`bad_value`) hoặc báo dấu dừng lạc; không bao giờ `ok`.

    Dùng giờ có múi giờ: sửa cách gọi cho khớp đường thật verify/check.py, không phải ca bắt lỗi — Fable 2026-12-16.
    """
    try:
        ledger = load(path)
    except LedgerError as error:
        assert error.reason_code == "bad_value"
        return
    state = ledger.state_at(SIGNING)
    assert (state.valid, state.reason_code) == (False, "stray_stop_marker")


def assert_bad_value(path: Path) -> None:
    with pytest.raises(LedgerError, match="^bad_value$"):
        load(path)


def stop_text(template: str, word: str = "revoke") -> str:
    return template.format(word=word, at=STOP_AT, g="G1", day="20261216")


def prepare_tier4_comparison(dossier, row_time, markers, *, expire_g1=False):
    """Ký dòng sổ lúc `row_time` (ngày 21/12), thêm các dấu máy, cổng ghi 12:00 cùng ngày."""
    sprint_dir, plan, ledger = dossier
    repo = sprint_dir.parents[2]
    replace(plan, GATE_AT, "2026-12-21 12:00 +07:00")
    for key, value in [("user.name", "Tier 4 Fixture"), ("user.email", "tier4@example.invalid"),
                       ("commit.gpgsign", "false"), ("core.autocrlf", "false")]:
        git(repo, "config", "--local", key, value)
    commit(repo, "docs/plans/sprint-auth")
    subject, _ = bundle_hash(sprint_dir, 1)
    append_row(sprint_dir, ledger, at=f"2026-12-21T{row_time}:00+07:00", subject=subject)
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


def verify_both(dossier, row_time, markers, *, expire_g1=False, now=NOW):
    """Chạy `verify` (giờ `now`) và để `check.py` đối chiếu tại giờ cổng; trả (plan, kết quả verify)."""
    prepare_tier4_comparison(dossier, row_time, markers, expire_g1=expire_g1)
    sprint_dir, plan, _ = dossier
    return plan, timed_cli(sprint_dir.parents[2], "verify", str(sprint_dir), "--gate", "1", now=now)


def signed_ledger(sprint_dir: Path, tmp_path: Path, markers: tuple = ()) -> Path:
    digest, _ = bundle_hash(sprint_dir, 1)
    verdict = tmp_path / VERDICT
    write_lf(verdict, "# Phán quyết mẫu\n")
    row = format_ledger_row(
        at=ROW_AT, task="Cổng 1", item=2, verdict="Đạt", verdict_path=VERDICT.as_posix(),
        verdict_sha=verdict_sha256(verdict.read_bytes()), subject_sha=digest,
        session="fixture-session", model=MODEL,
    )
    ledger = tmp_path / "ledger.md"
    ledger_with_row(ledger, row + "\n")
    if markers:
        write_lf(ledger, ledger.read_text(encoding="utf-8") + "".join(
            f"- Ghi sổ. <!-- tier4:{marker} -->\n" for marker in markers
        ))
    return ledger


# ---------------------------------------------------------------- vòng 1

def test_r1_crlf_checkout_of_verdict_still_verifies(dossier):
    sprint_dir, plan, ledger = dossier
    repo = sprint_dir.parents[2]
    for key, value in [("user.name", "Tier 4 Fixture"), ("user.email", "tier4@example.invalid"),
                       ("commit.gpgsign", "false"), ("core.autocrlf", "false")]:
        git(repo, "config", "--local", key, value)
    commit(repo, "docs/plans/sprint-auth")
    subject, _ = bundle_hash(sprint_dir, 1)
    append_row(sprint_dir, ledger, subject=subject)
    verdict = sprint_dir / CHECK_VERDICT
    verdict.write_bytes(verdict.read_bytes().replace(b"\n", b"\r\n"))
    result = timed_cli(repo, "verify", str(sprint_dir), "--gate", "1", now=NOW)
    assert (findings(plan), result.returncode) == ([], 0), result.stderr


def test_r1_approval_record_appended_after_blank_line_keeps_hash():
    base = "# Kế hoạch\n\nNội dung.\n"
    assert normalize_doc(base + "\n" + APPROVAL_RECORD + "\n", 1) == normalize_doc(base, 1)


def test_r1_subheading_under_approval_record_is_dirty():
    with pytest.raises(BundleError, match="dirty_bundle"):
        normalize_doc(APPROVAL_RECORD + "\n### TK10 — đổi quyền X\n", 1)


@pytest.mark.parametrize("marker", [
    "`<!-- tier4:revoke grant=G1 at=2026-12-16T00:00:00Z -->`",
    "``<!-- tier4:suspend at=2026-12-16T00:00:00Z -->``",
])
def test_r1_stop_marker_in_code_span_never_silently_ignored(tmp_path, marker):
    assert_bad_value(write_ledger_with(tmp_path, f"Mẫu {marker} trong đoạn văn."))


def test_r1_gate2_floor_declared_in_plan_routes_to_human(dossier):
    sprint_dir, _, ledger = dossier
    plan = sprint_dir / "PLAN.md"
    write_lf(plan, plan.read_text(encoding="utf-8") + FLOOR_TABLE)
    report = configure_gate(sprint_dir, 2, value="pass", verdict="pass")
    append_row(sprint_dir, ledger, gate=2)
    assert not findings(report)
    hits = findings(report, "gate-route-floor")
    assert len(hits) == 1, f"cần đúng 1 phát hiện gate-route-floor, có {len(hits)}"
    hit = hits[0]
    assert "method/agile.md" in hit.message


def test_r1_help_documents_exit_codes_and_dirty_bundle(tmp_path):
    result = run_script("tier4_bundle.py", "--help", cwd=tmp_path)
    text = " ".join(result.stdout.split())
    assert result.returncode == 0
    _, marker, section = text.partition("Mã thoát:")
    assert marker, "trợ giúp thiếu mục `Mã thoát:`"
    meanings = {
        0: "thành công",
        1: "băm hồ sơ lệch dòng sổ",
        2: "lỗi tham số hoặc dữ liệu kiểm",
        3: "đường dẫn file phán quyết",
    }
    for code, meaning in meanings.items():
        assert re.search(rf"(?:^|[ ,]){code} {re.escape(meaning)}", section), (code, meaning)
    assert "dirty_bundle bao gồm mục Bản ghi duyệt thay" in section


def test_r1_guard_ledger_row_uses_verdict_repo_not_cwd(sprint, tmp_path):
    """PASS ở 0c44c67 (đo bằng evidence/regression_namecheck.py, có chêm: tier4_bundle.datetime import, load_text bọc load, STOP_WORDS) — giữ làm lưới chặn."""
    caller = tmp_path / "other-repo"
    caller.mkdir()
    git(caller, "init", "-q")
    verdict = tmp_path / VERDICT
    write_lf(verdict, "# Phán quyết ngoài repo hiện tại\n")
    digest, _ = bundle_hash(sprint, 1)
    generated = ledger_row(caller, verdict, digest)
    assert generated.returncode == 0, generated.stderr
    assert generated.stdout.split("|")[5].strip() == VERDICT.as_posix()


def readme_lines(path: str) -> list[str]:
    return (Path(SCRIPTS).parent / path).read_text(encoding="utf-8").splitlines()


def test_r1_readmes_describe_tier4_templates():
    lines = readme_lines("templates/README.md")
    (mode_row,) = [line for line in lines if line.startswith("| `gate_1_mode` · `gate_2_mode` |")]
    assert "`tier4` (Người duyệt Tier 4 ký theo sổ `S8`" in mode_row
    assert "`duyệt Tier 4:`" in mode_row
    (record,) = [line for line in lines if line.startswith("**Cổng `delegated` hoặc `tier4`**")]
    assert "`## Bản ghi duyệt thay`" in record and "`- **Lời cấp:**`" in record
    assert "`gate-tier4-invalid`" in record


def test_r1_readmes_describe_tier4_scripts():
    lines = readme_lines("scripts/README.md")
    bundle_rows = [line for line in lines if line.startswith("| `tier4_bundle.py` |")]
    assert len(bundle_rows) == 1, f"cần đúng 1 dòng bảng `tier4_bundle.py`, có {len(bundle_rows)}"
    bundle_row = bundle_rows[0]
    for command in ("`hash ", "`verify ", "`ledger-lint", "`ledger-row --help`"):
        assert command in bundle_row, command
    assert "Mã thoát 0 khi thành công, 1 khi băm hồ sơ lệch dòng sổ" in bundle_row
    assert "3 khi đường dẫn file phán quyết" in bundle_row
    assert any(line.startswith("| `_tier4_ledger.py` |") for line in lines)
    floors = [line for line in lines if line.startswith("| `gate-route-floor` |")]
    assert len(floors) == 1, f"cần đúng 1 dòng bảng `gate-route-floor`, có {len(floors)}"
    floor = floors[0]
    assert "`PLAN.md` và `SPRINT.md` cùng thư mục" in floor


# ---------------------------------------------------------------- vòng 2

@pytest.mark.parametrize("wrapper", [
    "* `{m}`", "+ `{m}`", "1. `{m}`", "-\t`{m}`", "> `{m}`", "| `{m}` |", "Đoạn văn `{m}`",
], ids=["asterisk", "plus", "numbered", "dash-tab", "quote", "table", "paragraph"])
def test_r2_backticked_stop_in_machine_section_fails_closed(tmp_path, wrapper):
    marker = f"<!-- tier4:revoke grant=G1 at={STOP_AT} -->"
    assert_bad_value(write_ledger_with(tmp_path, wrapper.format(m=marker)))


@pytest.mark.parametrize("fields", [
    "grant=G1 at={at} note=<x>", "grant=G<n> at={at}", "grant=G1 at=<ISO>", "grant=G1 x=<y> at={at}",
])
def test_r2_guard_placeholder_field_in_real_revoke_is_not_exempt(tmp_path, fields):
    """PASS ở 35b9b74 (đo bằng evidence/regression_namecheck.py, có chêm) — giữ làm lưới chặn."""
    line = f"- Thu hồi. <!-- tier4:revoke {fields.format(at=STOP_AT)} -->"
    assert_bad_value(write_ledger_with(tmp_path, line))


@pytest.mark.parametrize("text", [
    f"tier4: revoke grant=G1 at={STOP_AT}", "tier4: revoke", "tier4 :suspend", "tier4:\nrevoke",
])
def test_r2_spaced_stop_kind_outside_section_never_authorizes(tmp_path, text):
    assert_never_authorizes(write_ledger_with(tmp_path, text, "outside"))


def test_r2_stray_marker_stops_both_verify_and_check(dossier):
    sprint_dir, plan, ledger = dossier
    append_row(sprint_dir, ledger)
    write_lf(ledger, ledger.read_text(encoding="utf-8") + "\n## Ghi chú\n\n> Thu hồi. `tier4:revoke G1 2026-12-22T09:00:00Z`\n")
    assert_invalid(plan, "stray_stop_marker")
    result = timed_cli(sprint_dir.parents[2], "verify", str(sprint_dir), "--gate", "1", now=NOW)
    assert reasons(result) == (2, "stray_stop_marker")


def test_r2_approval_record_rejects_label_and_text_outside_template(dossier):
    _, plan, _ = dossier
    replace(plan, TIER4_RECORD, TIER4_RECORD + "- **Ghi chú thêm:** nội dung ngoài khuôn.\n")
    assert_invalid(plan, "Bản ghi duyệt thay có nội dung ngoài khuôn")


def test_r2_guard_gate2_floor_unreadable_plan_declarations_route_to_human(dossier):
    """PASS ở 35b9b74 (đo bằng evidence/regression_namecheck.py, có chêm) — giữ làm lưới chặn."""
    sprint_dir, plan, _ = dossier
    report = configure_gate(sprint_dir, 2, value="pass", verdict="pass")
    replace(report, "gate_2: pass", "gate_2: pending")
    plan.write_bytes(b"\xff")
    (hit,) = findings(report, "gate-route-floor")
    assert "không đọc được khai báo file trong PLAN.md" in hit.message


# ---------------------------------------------------------------- vòng 3

@pytest.mark.parametrize("line", [
    f"- x <!-- tier 4:revoke grant=G1 at={STOP_AT} -->",
    f"- x <!-- tier:revoke grant=G1 at={STOP_AT} -->",
    f"- x <!-- tіer4:revoke grant=G1 at={STOP_AT} -->",
], ids=["spaced-tier-4", "tier-without-4", "cyrillic-i"])
def test_r3_misspelled_prefix_in_machine_section_fails_closed(tmp_path, line):
    assert_bad_value(write_ledger_with(tmp_path, line))


@pytest.mark.parametrize("line", [
    "- x <!-- tier4:revoke grant=G1<x> at={at} -->",
    "- x `<!-- tier4:revoke grant=G1<x> at=<{at}> -->`",
    "- Mở `\n- Thu hồi <!-- tier4:revoke grant=G1<x> at=<{at}> -->`",
    "- Mở \\` <!-- tier4:revoke grant=G1 at=<{at}> -->`",
], ids=["grant-suffix", "inline-code", "cross-list-backtick", "escaped-backtick"])
def test_r3_placeholder_lookalike_values_do_not_exempt_a_real_stop(tmp_path, line):
    assert_bad_value(write_ledger_with(tmp_path, line.format(at=STOP_AT)))


@pytest.mark.parametrize("field", ["grant = G1", "grant:G1"])
def test_behavior_body_without_key_value_fields_is_not_accepted(tmp_path, field):
    assert_bad_value(write_ledger_with(tmp_path, f"- Thu hồi. <!-- tier4:revoke {field} at={STOP_AT} -->"))


@pytest.mark.parametrize("separator", [" ", "\x0c"])
def test_r3_odd_line_break_in_frontmatter_cannot_hide_stop(tmp_path, separator):
    text = f"tier4:{separator}revoke grant=G1 at={STOP_AT}"
    assert_bad_value(write_ledger_with(tmp_path, text, "frontmatter"))


def test_r3_ledger_lint_exits_2_on_stray_stop_marker(tmp_path):
    result = cli(tmp_path, "ledger-lint", "--ledger", str(FIXTURES / "tier4" / "stop-outside-section.md"))
    assert result.returncode == 2
    assert "Số cảnh báo: 2" in result.stdout


# ---------------------------------------------------------------- vòng 4

R4_STOPS = [
    "<!--\ntier4:revoke grant=G1 at={at}\n-->",
    "<!-- ghi chú\ntier4:revoke grant=G1\n at={at} -->",
    "tier4:révoke grant=G1 at={at}",
    "tier4:révoke",
    "tier4:r⃝evoke grant=G1 at={at}",
    "tier4&#58;revoke grant=G1 at={at}",
    "tier4&amp;colon;revoke grant=G1 at={at}",
    "tier4&#58;revoke",
    "tier4:reᴠoke grant=G1 at={at}",
    "tier4:reᴠoke",
]


@pytest.mark.parametrize("template", R4_STOPS[2:], ids=[f"r4-{i}" for i in range(2, len(R4_STOPS))])
@pytest.mark.parametrize("location", ["outside", "frontmatter"])
def test_r4_hidden_stop_spellings_never_authorize(tmp_path, template, location):
    path = write_ledger_with(tmp_path, template.format(at=STOP_AT), location)
    assert_never_authorizes(path)


@pytest.mark.parametrize("template", R4_STOPS[:2], ids=["r4-0", "r4-1"])
@pytest.mark.parametrize("location", ["outside", "frontmatter"])
def test_r4_guard_hidden_stop_spellings_never_authorize(tmp_path, template, location):
    """PASS ở bff3582 (đo bằng evidence/regression_namecheck.py, có chêm) — giữ làm lưới chặn."""
    path = write_ledger_with(tmp_path, template.format(at=STOP_AT), location)
    assert_never_authorizes(path)


def test_behavior_multiline_html_comment_inside_section_fails_closed(tmp_path):
    line = f"- Dừng. <!--\n tier4:revoke grant=G1 at={STOP_AT} -->"
    assert_bad_value(write_ledger_with(tmp_path, line))


# ---------------------------------------------------------------- vòng 5

R5_STOPS = [
    "tier4&amp;#58;revoke grant=G1 at={at}",
    "tier4&amp;amp;colon;revoke grant=G1 at={at}",
    "t¡er4:revoke grant=G1 at={at}",
    "tier4:re∨oke grant=G1 at={at}",
    "tier4:s∪spend at={at}",
    "tier4<!--x-->:revoke grant=G1 at={at}",
    "tier4:re<!--x-->voke grant=G1 at={at}",
    "tier4<x>:revoke grant=G1 at={at}",
    "tier4:<b></b>revoke",
]


@pytest.mark.parametrize("template", R5_STOPS[:5] + R5_STOPS[6:],
                         ids=[f"r5-{i}" for i in range(len(R5_STOPS)) if i != 5])
@pytest.mark.parametrize("location", ["outside", "frontmatter"])
def test_r5_nested_entity_lookalike_and_hidden_syntax_never_authorize(tmp_path, template, location):
    assert_never_authorizes(write_ledger_with(tmp_path, template.format(at=STOP_AT), location))


@pytest.mark.parametrize("template", [R5_STOPS[5]], ids=["r5-5"])
@pytest.mark.parametrize("location", ["outside", "frontmatter"])
def test_r5_guard_nested_entity_lookalike_and_hidden_syntax_never_authorize(tmp_path, template, location):
    """PASS ở d4e4f7e (đo bằng evidence/regression_namecheck.py, có chêm) — giữ làm lưới chặn."""
    assert_never_authorizes(write_ledger_with(tmp_path, template.format(at=STOP_AT), location))


# ---------------------------------------------------------------- vòng 6

@pytest.mark.parametrize("info", [
    "```tier4:revoke\n```",
    "```tier4:revoke grant=G1 at={at}\n```",
    "~~~tier4:suspend\n~~~",
    "```md tier4:suspend at={at}\n```",
], ids=["info-bare", "info-fields", "tilde-bare", "info-with-lang"])
def test_r6_guard_fence_info_string_stop_never_authorizes(tmp_path, info):
    """PASS ở 80531af (đo bằng evidence/regression_namecheck.py, có chêm) — giữ làm lưới chặn."""
    assert_never_authorizes(write_ledger_with(tmp_path, info.format(at=STOP_AT), "outside"))


@pytest.mark.parametrize("word", STOP_WORDS)
def test_r6_at_before_grant_order_never_authorizes(tmp_path, word):
    text = f"at={STOP_AT} grant=G1 {word}"
    assert_bad_value(write_ledger_with(tmp_path, text, "outside"))


def test_r6_two_table_rows_joined_into_suspend_pattern_never_authorize(tmp_path):
    assert_never_authorizes(write_ledger_with(tmp_path, "| suspend |\n| at 20261216 |", "outside"))


@pytest.mark.parametrize("model", ["claude-fable-5-2[1m]", "claude-fable-5-2[", "x]"])
def test_r6_ledger_row_rejects_bracketed_model_with_exit_3(sprint, tmp_path, model):
    result = ledger_row(tmp_path, tmp_path / VERDICT, "a" * 64, model=model)
    assert result.returncode == 3 and not result.stdout
    assert result.stderr.startswith("bad_value:") and "mã model trần" in result.stderr


@pytest.mark.parametrize("task", ["a|b", "Cổng | 1", "a|"])
def test_r6_pipe_in_argument_exits_3_not_abnormal_2(sprint, tmp_path, task):
    result = ledger_row(tmp_path, tmp_path / VERDICT, "a" * 64, "--task", task)
    assert reasons(result) == (3, "bad_value")
    assert not result.stdout


@pytest.mark.parametrize(("markers", "now", "reason"), [
    (("revoke grant=G1 at=2026-12-22T09:00:00Z",), "2026-12-21T00:00:00+00:00", "revoked"),
    (("suspend at=2026-12-22T09:00:00Z",), "2026-12-21T00:00:00+00:00", "suspended"),
    ((), "2027-01-15T00:00:00+00:00", "expired"),
], ids=["revoked", "suspended", "expired"])
def test_r6_verify_checks_state_at_use(sprint, tmp_path, markers, now, reason):
    """sửa vòng 13 theo quyết Fable: dấu dừng tương lai có hiệu lực tại min(at, now)"""
    ledger = signed_ledger(sprint, tmp_path, markers)
    result = timed_cli(tmp_path, "verify", str(SPRINT), "--gate", "1", "--ledger", str(ledger), now=now)
    assert reasons(result) == (2, reason)


# ---------------------------------------------------------------- vòng 7

@pytest.mark.parametrize("prose", [
    "revoke G1 20261216",
    "Thu hồi suspend at 20261216",
    "20261216 revoke",
])
def test_r7_prose_with_stop_pattern_in_machine_section_is_bad_value(tmp_path, prose):
    line = f"- {prose} <!-- tier4:effective items=2 at={STOP_AT} -->"
    assert_bad_value(write_ledger_with(tmp_path, line))


@pytest.mark.parametrize("prose", ["Ghi tier4:revoke ngay"])
def test_r7_guard_prose_with_stop_pattern_in_machine_section_is_bad_value(tmp_path, prose):
    """PASS ở 270a8c1 (đo bằng evidence/regression_namecheck.py, có chêm) — giữ làm lưới chặn."""
    line = f"- {prose} <!-- tier4:effective items=2 at={STOP_AT} -->"
    assert_bad_value(write_ledger_with(tmp_path, line))


def test_r7_verify_catches_revoke_after_signing_when_grant_expired(dossier):
    plan, result = verify_both(dossier, "09:00", ("revoke grant=G1 at=12:00",), expire_g1=True)
    assert reasons(result) == (2, "revoked")
    assert_invalid(plan, "(revoked)")


def test_r7_verify_catches_revoke_after_signing_when_replacement_grant_exists(dossier):
    markers = (f"grant id=G2 model={MODEL} granted=10:00 expires=15:00 items=2", "revoke grant=G1 at=10:30")
    plan, result = verify_both(dossier, "09:00", markers)
    assert reasons(result) == (2, "revoked")
    assert_invalid(plan, "(revoked)")


# ---------------------------------------------------------------- vòng 8

@pytest.mark.parametrize("word", STOP_WORDS)
@pytest.mark.parametrize("template", [
    "at={at} {word}", "grant=G1 at={at} {word}", "{word} at={at} grant=G1",
])
def test_r8_reversed_key_value_order_is_bad_value(tmp_path, word, template):
    assert_bad_value(write_ledger_with(tmp_path, stop_text(template, word), "outside"))


@pytest.mark.parametrize("word", STOP_WORDS)
@pytest.mark.parametrize("template", ["{word} G1 {at}", "{word} {at} G1", "{at} G1 {word}"])
def test_r8_bare_value_stop_without_keys_never_authorizes(tmp_path, word, template):
    assert_never_authorizes(write_ledger_with(tmp_path, stop_text(template, word), "outside"))


def test_r8_future_signing_time_rejected_by_verify_and_check(dossier):
    plan, result = verify_both(dossier, "12:01", ())
    assert reasons(result) == (2, "bad_value")
    assert_invalid(plan, "(bad_value)")


@pytest.mark.parametrize("prose", ["suspend", "thu hồi revoke"])
def test_r8_stop_word_in_prose_of_other_kind_is_bad_value(tmp_path, prose):
    line = f"- {prose} <!-- tier4:resume at={STOP_AT} -->"
    assert_bad_value(write_ledger_with(tmp_path, line))


@pytest.mark.parametrize("prose", ["tier4:suspend"])
def test_r8_guard_stop_word_in_prose_of_other_kind_is_bad_value(tmp_path, prose):
    """PASS ở 94bf6a2 (đo bằng evidence/regression_namecheck.py, có chêm) — giữ làm lưới chặn."""
    line = f"- {prose} <!-- tier4:resume at={STOP_AT} -->"
    assert_bad_value(write_ledger_with(tmp_path, line))


def assert_stop_range(dossier, markers, expected):
    """Ca `test_r8_*` FAIL trên mốc 94bf6a2 (trước khi sửa r8); ca `test_r8_guard_*` PASS ở đó, chỉ giữ làm lưới chặn.

    Đo tại 94bf6a2: revoke-at-signing, suspend-at-signing, revoke-before-signing FAIL; revoke-at-use, suspend-at-use,
    revoke-after-use, suspend-resume-before-signing PASS (Fable 2026-12-16).
    """
    plan, result = verify_both(dossier, "09:00", markers)
    if expected is None:
        assert (result.returncode, findings(plan)) == (0, []), result.stderr
    elif expected == "revoked-verify-only":
        # dấu ghi giờ sau giờ cổng: `check.py` (đối chiếu tại giờ cổng) chưa thấy, `verify` (giờ đọc) đã thấy — như ca r11
        assert findings(plan) == []
        assert reasons(result) == (2, "revoked")
    else:
        assert reasons(result) == (2, expected)
        assert_invalid(plan, f"({expected})")


@pytest.mark.parametrize(("marker", "expected"), [
    ("revoke grant=G1 at=09:00", "revoked"),
    ("suspend at=09:00", "suspended"),
], ids=["revoke-at-signing", "suspend-at-signing"])
def test_r8_stop_at_signing_time_blocks_verify_and_check(dossier, marker, expected):
    assert_stop_range(dossier, (marker,), expected)


def test_r8_revoke_before_signing_blocks_verify_and_check(dossier):
    markers = (f"grant id=G2 model={MODEL} granted=07:00 expires=15:00 items=2", "revoke grant=G2 at=08:00")
    assert_stop_range(dossier, markers, "revoked")


@pytest.mark.parametrize(("markers", "expected"), [
    (("revoke grant=G1 at=12:00",), "revoked"),
    (("suspend at=12:00",), "suspended"),
    (("revoke grant=G1 at=12:01",), "revoked-verify-only"),
    (("suspend at=08:00", "resume at=08:30"), None),
], ids=["revoke-at-use", "suspend-at-use", "revoke-written-after-use-time", "suspend-resume-before-signing"])
def test_r8_guard_stop_range_through_verify_and_check(dossier, markers, expected):
    """Dấu thu hồi ghi giờ sau lúc dùng là dấu tương lai, có hiệu lực tại min(at, giờ đọc) — luật vòng 13, Fable 2026-12-16;
    trường hợp thu hồi sau lần dùng theo nghĩa thật do ca r11 thu hồi sau giờ cổng bao phủ."""
    assert_stop_range(dossier, markers, expected)


def test_r8_guard_revocation_wins_over_suspension_in_same_range(dossier):
    """PASS ở 94bf6a2 (đo bằng evidence/regression_namecheck.py, có chêm) — giữ làm lưới chặn."""
    plan, result = verify_both(dossier, "09:00", ("suspend at=10:00", "revoke grant=G1 at=11:00"))
    assert reasons(result) == (2, "revoked")
    assert_invalid(plan, "(revoked)")


# ---------------------------------------------------------------- vòng 9

@pytest.mark.parametrize("word", STOP_WORDS)
@pytest.mark.parametrize("template", [
    "{word} {g}", "{g} {word}", "{word} {day}", "{day} {word}",
    "{word}ghichu {day}", "{day}ghichu{word}", "{word} G1 {at}", "{at} {word}",
])
def test_r9_every_stop_word_pattern_in_both_directions(tmp_path, word, template):
    assert_never_authorizes(write_ledger_with(tmp_path, stop_text(template, word), "outside"))


@pytest.mark.parametrize("word", STOP_WORDS)
@pytest.mark.parametrize("template", ["tier4:{word}", "{word} grant=G1 at={at}"])
def test_r9_guard_every_stop_word_pattern_in_both_directions(tmp_path, word, template):
    """PASS ở 764bdb9 (đo bằng evidence/regression_namecheck.py, có chêm) — giữ làm lưới chặn."""
    assert_never_authorizes(write_ledger_with(tmp_path, stop_text(template, word), "outside"))


@pytest.mark.parametrize("word", [w for w in STOP_WORDS if w != "suspend"])
def test_r9_verdict_file_named_after_stop_word_is_rejected(sprint, tmp_path, word):
    verdict = sprint / f"{word}.md"
    write_lf(verdict, "# Phán quyết mẫu\n")
    result = ledger_row(tmp_path, verdict, "a" * 64)
    assert reasons(result) == (3, "bad_value") and not result.stdout


@pytest.mark.parametrize("word", ["suspend"])
def test_r9_guard_verdict_file_named_after_stop_word_is_rejected(sprint, tmp_path, word):
    """PASS ở 764bdb9 (đo bằng evidence/regression_namecheck.py, có chêm) — giữ làm lưới chặn."""
    verdict = sprint / f"{word}.md"
    write_lf(verdict, "# Phán quyết mẫu\n")
    result = ledger_row(tmp_path, verdict, "a" * 64)
    assert reasons(result) == (3, "bad_value") and not result.stdout


@pytest.mark.parametrize("task", ["revoke"])
def test_r9_task_named_after_stop_word_is_rejected(sprint, tmp_path, task):
    result = ledger_row(tmp_path, tmp_path / VERDICT, "a" * 64, "--task", task)
    assert reasons(result) == (3, "bad_value") and not result.stdout


@pytest.mark.parametrize("task", ["suspend", "tier4:revoke", "Thu hồi suspend 20261216"])
def test_r9_guard_task_named_after_stop_word_is_rejected(sprint, tmp_path, task):
    """PASS ở 764bdb9 (đo bằng evidence/regression_namecheck.py, có chêm) — giữ làm lưới chặn."""
    result = ledger_row(tmp_path, tmp_path / VERDICT, "a" * 64, "--task", task)
    assert reasons(result) == (3, "bad_value") and not result.stdout


def test_r9_control_vietnamese_verdict_file_name_is_accepted(sprint, tmp_path):
    verdict = sprint / "thu-hoi.md"
    write_lf(verdict, "# Phán quyết mẫu\n")
    # SPR-206 vòng 21 (Fable duyệt theo tên): việc 2 cần tên chuẩn; ý kiểm tên tiếng Việt giữ ở việc 3.
    result = ledger_row(tmp_path, verdict, "a" * 64, "--item", "3")
    assert result.returncode == 0, result.stderr
    ledger = tmp_path / "ledger.md"
    ledger_with_row(ledger, result.stdout)
    assert load(ledger).rows_for(3, verdict.name)


@pytest.mark.parametrize("text", [
    "Cách thu hồi: thêm dòng revoke vào mục dấu máy.", "Ghi chú suspend at 2026", "Ghi chú: thu hồi xong.",
])
def test_r9_control_plain_notes_with_bare_stop_words_keep_ledger_open(tmp_path, text):
    ledger = load(write_ledger_with(tmp_path, text, "outside"))
    assert not ledger.warnings
    assert ledger.state_at(SIGNING).reason_code == "ok"


# ---------------------------------------------------------------- vòng 10

LONG_GAP = "x" * 41


@pytest.mark.parametrize("text", [
    "- suspend ngay: máy chạy vòng lặp gọi API dồn dập, Đức yêu cầu dừng at=2026-12-16T09:00+07:00",
    f"revoke {LONG_GAP} grant=G1 at={STOP_AT}",
    f"suspend {LONG_GAP} at={STOP_AT}",
    "| grant=G1 | Ghi chú |",
], ids=["suspend-sentence", "revoke-long-gap", "suspend-long-gap", "table-key"])
def test_r10_key_value_outside_section_is_bad_value_whatever_the_gap(tmp_path, text):
    assert_bad_value(write_ledger_with(tmp_path, text, "outside"))


@pytest.mark.parametrize("text", ["ＧＲＡＮＴ＝Ｇ１"], ids=["fullwidth-key"])
def test_r10_guard_key_value_outside_section_is_bad_value_whatever_the_gap(tmp_path, text):
    """PASS ở ecbc7fc (đo bằng evidence/regression_namecheck.py, không chêm) — giữ làm lưới chặn."""
    assert_bad_value(write_ledger_with(tmp_path, text, "outside"))


@pytest.mark.parametrize("key", ["grant", "at", "items", "id", "model", "expires", "granted"])
def test_r10_keys_split_across_lines_are_still_detected(tmp_path, key):
    assert_bad_value(write_ledger_with(tmp_path, f"{key}\n =x", "frontmatter"))


def test_r10_suspend_resume_between_signing_and_gate_blocks_verify_and_check(dossier):
    plan, result = verify_both(dossier, "09:00", ("suspend at=10:00", "resume at=11:00"))
    assert reasons(result) == (2, "suspended")
    assert_invalid(plan, "(suspended)")


def test_r10_guard_revoke_newer_grant_after_signing_blocks_verify(dossier):
    """PASS ở ecbc7fc (đo bằng evidence/regression_namecheck.py, không chêm) — giữ làm lưới chặn."""
    markers = (f"grant id=G2 model={MODEL} granted=10:00 expires=15:00 items=2", "revoke grant=G2 at=11:00")
    plan, result = verify_both(dossier, "09:00", markers)
    assert reasons(result) == (2, "revoked")
    assert_invalid(plan, "(revoked)")


def test_r10_narrowing_regrant_without_revoke_blocks_both(dossier):
    markers = (f"grant id=G2 model={MODEL} granted=10:00 expires=15:00 items=3",)
    plan, result = verify_both(dossier, "09:00", markers)
    assert reasons(result) == (2, "item2_not_effective")
    assert_invalid(plan, "(item2_not_effective)")


def test_r10_guard_ledger_state_matches_between_usable_at_callers(dossier):
    """PASS ở ecbc7fc (đo bằng evidence/regression_namecheck.py, không chêm) — giữ làm lưới chặn."""
    plan, result = verify_both(dossier, "09:00", ())
    assert result.returncode == 0, result.stderr
    assert not findings(plan)
    assert_mode_valid(plan)


# ---------------------------------------------------------------- vòng 11

def test_r11_replacement_grant_with_other_model_blocks_both(dossier):
    markers = ("grant id=G2 model=claude-opus-4-8 granted=10:00 expires=15:00 items=2",)
    plan, result = verify_both(dossier, "09:00", markers)
    assert reasons(result) == (2, "grant_model_mismatch")
    assert_invalid(plan, "(grant_model_mismatch)")


def test_r11_grant_expired_before_check_time_blocks_both(dossier):
    plan, result = verify_both(dossier, "09:00", (), expire_g1=True)
    assert reasons(result) == (2, "expired")
    assert_invalid(plan, "(expired)")


def test_r11_revoke_after_gate_time_is_seen_by_verify_only(dossier):
    markers = (f"grant id=G2 model={MODEL} granted=10:00 expires=15:00 items=2", "revoke grant=G2 at=13:00")
    plan, result = verify_both(dossier, "09:00", markers, now="2026-12-21T14:00:00+07:00")
    assert not findings(plan)
    assert reasons(result) == (2, "revoked")


def test_r11_guard_revoke_of_signing_grant_after_gate_time_is_seen_by_verify_only(dossier):
    """PASS ở d46160f (đo bằng evidence/regression_namecheck.py, không chêm) — giữ làm lưới chặn."""
    plan, result = verify_both(dossier, "09:00", ("revoke grant=G1 at=13:00",), now="2026-12-21T14:00:00+07:00")
    assert not findings(plan)
    assert reasons(result) == (2, "revoked")


@pytest.mark.parametrize(("marker", "reason"), [
    ("revoke grant=G1 at=13:00", "revoked"),
    ("suspend at=13:00", "suspended"),
])
def test_r12_future_stop_takes_effect_at_read(dossier, marker, reason):
    _, result = verify_both(dossier, "09:00", (marker,))
    assert reasons(result) == (2, reason)


def test_r12_suspend_wins_tie_with_later_resume(dossier):
    plan, result = verify_both(dossier, "09:00", ("suspend at=08:00", "resume at=08:00"))
    assert reasons(result) == (2, "suspended")
    assert_invalid(plan, "(suspended)")


def test_r12_expired_signing_grant_cannot_be_replaced(dossier):
    markers = (f"grant id=G2 model={MODEL} granted=11:30 expires=15:00 items=2",)
    plan, result = verify_both(dossier, "09:00", markers, expire_g1=True)
    assert reasons(result) == (2, "expired")
    assert_invalid(plan, "(expired)")


def test_r12_accentless_keys_outside_section_are_bad_value(tmp_path):
    text = f"revoke {LONG_GAP} grȧnt=G1 ȧt={STOP_AT}"
    assert_bad_value(write_ledger_with(tmp_path, text, "outside"))


def test_r12_check_reads_ledger_at_machine_time_future_stop_blocks(dossier, monkeypatch):
    """Giờ máy của check.py là 12:00 (đúng giờ cổng): dấu thu hồi `at=12:01` là dấu tương lai, có hiệu lực ngay (Fable 2026-12-16)."""
    class MachineClock(datetime):
        @classmethod
        def now(cls, tz=None):
            return datetime.fromisoformat("2026-12-21T12:00:00+07:00").astimezone(tz)

    monkeypatch.setattr(check, "datetime", MachineClock)
    prepare_tier4_comparison(dossier, "09:00", ("revoke grant=G1 at=12:01",))
    assert_invalid(dossier[1], "(revoked)")


# ---------------------------------------------------------------- vòng 13

@pytest.mark.parametrize("text", [
    "**grant**=G1",
    r"grant\=G1",
    "grant`=`G1",
    "`grant`=G1",
    f"*at*={STOP_AT}",
    f"at:={STOP_AT}",
], ids=["bold-key", "escaped-equals", "quoted-equals", "code-key", "italic-key", "colon"])
def test_r13_whole_key_before_equals_survives_punctuation(tmp_path, text):
    control = load(write_ledger_with(tmp_path, "Đạt = có\nformat=x\n| Đạt |", "outside"))
    assert control.state_at(SIGNING).reason_code == "ok"
    assert_bad_value(write_ledger_with(tmp_path, text, "outside"))


@pytest.mark.parametrize(("interruption", "reason"), [
    (f"model={MODEL} expires=15:00 items=3", "item2_not_effective"),
    ("model=claude-opus-4-8 expires=15:00 items=2", "grant_model_mismatch"),
    (f"model={MODEL} expires=10:30 items=2", "expired"),
], ids=["narrowing", "different-model", "expired-replacement"])
def test_r13_interrupted_grant_does_not_revive_in_verify_or_check(dossier, interruption, reason):
    markers = (
        f"grant id=G3 granted=10:00 {interruption}",
        f"grant id=G2 model={MODEL} granted=11:00 expires=15:00 items=2",
    )
    plan, result = verify_both(dossier, "09:00", markers)
    assert (reasons(result), [f.rule for f in findings(plan)]) == ((2, reason), ["gate-tier4-invalid"])
    assert_invalid(plan, f"({reason})")


def test_r13_revoking_outside_machine_section_stops_ledger(tmp_path):
    path = write_ledger_with(tmp_path, f"revoking grant G1 at {STOP_AT}", "outside")
    assert load(path).state_at(SIGNING).reason_code == "stray_stop_marker"


@pytest.mark.parametrize("text", [
    f"tier4:suspenđ at {STOP_AT}",
    f"TIER4:SUSPENĐ AT {STOP_AT}",
], ids=["lowercase", "uppercase"])
def test_r14_stroke_d_stop_outside_machine_section(tmp_path, text):
    path = write_ledger_with(tmp_path, text, "outside")
    ledger = load(path, now=datetime.fromisoformat("2026-12-16T12:00:00+00:00"))
    state = ledger.state_at(datetime.fromisoformat("2026-12-20T00:00:00+00:00"))
    assert (state.valid, state.reason_code) == (False, "stray_stop_marker")


def test_r14_stroke_d_stop_in_other_marker_prose(tmp_path):
    path = write_ledger_with(tmp_path, f"- suspenđ at 2026-12-16 <!-- tier4:resume at={STOP_AT} -->")
    with pytest.raises(LedgerError, match="^bad_value$"):
        load(path, now=datetime.fromisoformat("2026-12-16T12:00:00+00:00"))


def test_r14_ledger_row_rejects_stroke_d_stop_in_filename(sprint, tmp_path):
    verdict = sprint / "suspenđ.md"
    write_lf(verdict, "# Phán quyết mẫu\n")
    result = ledger_row(tmp_path, verdict, "a" * 64)
    assert reasons(result) == (3, "bad_value") and not result.stdout


def test_r14_ledger_row_rejects_stroke_d_stop_in_task(sprint, tmp_path):
    result = ledger_row(tmp_path, tmp_path / VERDICT, "a" * 64, "--task", "suspenđ")
    assert reasons(result) == (3, "bad_value") and not result.stdout


@pytest.mark.parametrize("marker", [
    f"suspenđ at={STOP_AT}",
    f"suspend— at={STOP_AT}",
], ids=["vietnamese-kind", "em-dash"])
def test_r14_load_rejects_non_ascii_in_machine_marker(tmp_path, marker):
    assert_bad_value(write_ledger_with(tmp_path, f"- Tạm ngừng. <!-- tier4:{marker} -->"))


@pytest.mark.parametrize("marker", [
    f"suspend at={STOP_AT} id=G1 note=đ",
    f"suspend at={STOP_AT}\u00a0",
], ids=["vietnamese-value", "nbsp"])
def test_r14_guard_load_rejects_non_ascii_value_in_machine_marker(tmp_path, marker):
    """PASS ở 5bbe830 và 929b49c (đã bị luật giá trị chặn từ trước) — giữ làm lưới chặn."""
    assert_bad_value(write_ledger_with(tmp_path, f"- Tạm ngừng. <!-- tier4:{marker} -->"))


def test_r14_ledger_lint_rejects_non_ascii_in_machine_marker(tmp_path):
    path = write_ledger_with(tmp_path, f"- Tạm ngừng. <!-- tier4:suspenđ at={STOP_AT} -->")
    result = run_script("tier4_bundle.py", "ledger-lint", "--ledger", str(path))
    assert reasons(result) == (2, "bad_value")


def test_r14_guard_grant_with_unicode_prose_and_ascii_marker_is_ok():
    """ca đối chứng — PASS ở mốc trước sửa theo thiết kế."""
    path = FIXTURES / "tier4" / "ok.md"
    state = load(path, now=SIGNING).state_at(SIGNING)
    assert (state.valid, state.reason_code, state.grant_id) == (True, "ok", "G1")
    result = run_script("tier4_bundle.py", "ledger-lint", "--ledger", str(path))
    assert result.returncode == 0, result.stderr


@pytest.mark.parametrize(("stop", "prose", "marker"), [
    ("suspend", "at=2026-12-16T00:00:00Z", "resume at=2026-12-16T00:00:00Z"),
    ("revoke", "grant=G1", "effective items=2 at=2026-12-16T00:00:00Z"),
], ids=["suspend-resume", "revoke-effective"])
def test_r15_key_value_in_marker_prose_is_bad_value(tmp_path, stop, prose, marker):
    original = (FIXTURES / "tier4" / "ok.md").read_text(encoding="utf-8")
    path = tmp_path / "ledger.md"
    text = original.replace("## Câu cấp mới", f"Ghi chú: {stop}\n## Câu cấp mới", 1)
    text = text.replace("\n- 2026-12-15 —", f"\n- {prose} <!-- tier4:{marker} -->\n- 2026-12-15 —", 1)
    write_lf(path, text)
    assert_bad_value(path)


def test_r15_stop_pattern_crosses_machine_heading_and_guide(tmp_path):
    original = (FIXTURES / "tier4" / "ok.md").read_text(encoding="utf-8")
    path = tmp_path / "ledger.md"
    text = original.replace("## Câu cấp mới", "suspend\n## Câu cấp mới", 1)
    text = text.replace(
        "\n- 2026-12-15 —",
        "\n- 2026-12-16T00:00:00Z <!-- tier4:resume at=2026-12-16T00:00:00Z -->\n- 2026-12-15 —",
        1,
    )
    write_lf(path, text)
    state = load(path, now=SIGNING).state_at(SIGNING)
    assert (state.valid, state.reason_code) == (False, "stray_stop_marker")


def test_r15_ledger_row_exits_three_when_source_ledger_is_malformed(sprint, tmp_path):
    verdict = sprint / "verdict.md"
    write_lf(verdict, "# Phán quyết mẫu\n")
    ledger = write_ledger_with(tmp_path, "- x <!-- tier4:bogus -->")
    result = ledger_row(tmp_path, verdict, "a" * 64, "--ledger", str(ledger))
    assert reasons(result) == (3, "bad_value") and not result.stdout


def test_r15_guard_dated_vietnamese_grant_prose_remains_ok():
    path = FIXTURES / "tier4" / "ok.md"
    state = load(path, now=SIGNING).state_at(SIGNING)
    assert (state.valid, state.reason_code, state.grant_id) == (True, "ok", "G1")


@pytest.mark.parametrize("lines", [
    (
        f"- ghi chu revoke <!-- tier4:revoke grant=G2 at={STOP_AT} -->\n"
        f"- grant:G1 at:{STOP_AT} <!-- tier4:grant id=G2 model={MODEL} "
        "granted=2026-12-14T12:00:00Z expires=2027-01-13T00:00:00Z items=3 -->"
    ),
    (
        f"- ghi chu suspend <!-- tier4:suspend at={STOP_AT} -->\n"
        f"- at:{STOP_AT} <!-- tier4:resume at=2026-12-16T00:01:00Z -->"
    ),
], ids=["revoke-grant", "suspend-resume"])
def test_r16_adjacent_machine_prose_cannot_hide_stop(tmp_path, lines):
    assert_bad_value(write_ledger_with(tmp_path, lines))


@pytest.mark.parametrize("prose", ["revoke"], ids=["bare"])
def test_r16_matching_stop_word_in_machine_prose_is_bad_value(tmp_path, prose):
    line = f"- {prose} <!-- tier4:revoke grant=G2 at={STOP_AT} -->"
    grant = (
        f"- Lời cấp mới. <!-- tier4:grant id=G2 model={MODEL} "
        "granted=2026-12-15T12:00:00Z expires=2027-01-13T00:00:00Z items=3 -->"
    )
    assert_bad_value(write_ledger_with(tmp_path, grant + "\n" + line))


@pytest.mark.parametrize("prose", ["revoke grant G2"], ids=["with-grant"])
def test_r16_guard_matching_stop_word_in_machine_prose_is_bad_value(tmp_path, prose):
    """PASS ở 2190171 (mã cũ đã chặn sẵn) — giữ làm lưới chặn; tách theo duyệt Fable 2026-12-16."""
    line = f"- {prose} <!-- tier4:revoke grant=G2 at={STOP_AT} -->"
    grant = (
        f"- Lời cấp mới. <!-- tier4:grant id=G2 model={MODEL} "
        "granted=2026-12-15T12:00:00Z expires=2027-01-13T00:00:00Z items=3 -->"
    )
    assert_bad_value(write_ledger_with(tmp_path, grant + "\n" + line))


@pytest.mark.parametrize(("target", "damage", "reason"), [
    ("ledger", "missing", "missing"),
    ("ledger", "directory", "bad_value"),
    ("ledger", "permission", "bad_value"),
    ("ledger", "non-utf8", "bad_value"),
    ("ledger", "utf16-bom", "bad_value"),
    ("verdict", "missing", "missing_verdict"),
    ("verdict", "directory", "io_error"),
    ("verdict", "permission", "io_error"),
    ("verdict", "non-utf8", "bad_value"),
    ("verdict", "utf16-bom", "bad_value"),
    # SPR-206 vòng 20 (Fable duyệt theo tên): mã lý do riêng cho file phán quyết rỗng / thiếu xuống dòng cuối.
    ("verdict", "empty", "verdict_empty"),
    ("verdict", "truncated", "verdict_no_newline"),
], ids=[
    "ledger-missing", "ledger-directory", "ledger-permission", "ledger-non-utf8",
    "ledger-utf16-bom", "verdict-missing",
    "verdict-directory", "verdict-permission", "verdict-non-utf8", "verdict-utf16-bom",
    "verdict-empty", "verdict-truncated",
])
def test_r16_ledger_row_broken_inputs_exit_three(sprint, tmp_path, monkeypatch, target, damage, reason):
    from test_tier4_bundle import run_ledger_row_with_broken_file

    result = run_ledger_row_with_broken_file(tmp_path, target, damage, monkeypatch)
    assert reasons(result) == (3, reason) and not result.stdout


@pytest.mark.parametrize(("target", "damage", "reason"), [
    ("ledger", "empty", "bad_value"),
    ("ledger", "truncated", "bad_value"),
], ids=["ledger-empty", "ledger-truncated"])
def test_r16_guard_ledger_row_broken_inputs_exit_three(sprint, tmp_path, monkeypatch, target, damage, reason):
    """PASS ở 2190171 (mã cũ đã chặn sẵn) — giữ làm lưới chặn; tách theo duyệt Fable 2026-12-16."""
    from test_tier4_bundle import run_ledger_row_with_broken_file

    result = run_ledger_row_with_broken_file(tmp_path, target, damage, monkeypatch)
    assert reasons(result) == (3, reason) and not result.stdout


@pytest.mark.parametrize(("line", "reason"), [
    (f"- tạm ngừng <!-- tier4:suspend at={STOP_AT} -->", "suspended"),
    (f"- thu hồi <!-- tier4:revoke grant=G1 at={STOP_AT} -->", "revoked"),
], ids=["suspend", "revoke"])
def test_r16_guard_vietnamese_machine_prose_preserves_stop(tmp_path, line, reason):
    ledger = load(write_ledger_with(tmp_path, line), now=SIGNING)
    state = ledger.state_at(SIGNING)
    assert (state.valid, state.reason_code) == (False, reason)


PAST_ROW_AT = "2020-12-20T03:00:01Z"


def past_ledger(tmp: Path) -> Path:
    """SPR-206 vòng 22d (Fable duyệt theo tên): lùi mọi mốc để ca CLI tới được bước in."""
    source = FIXTURES / "tier4" / "effective-2.md"
    contents = source.read_text(encoding="utf-8")
    contents = (
        contents.replace("2026-12-15", "2020-12-15")
        .replace("15/12/2026", "15/12/2020")
        .replace("2026-12-20", "2020-12-20")
        .replace("2027-01-14", "2021-01-14")
    )
    path = tmp / "past-ledger.md"
    write_lf(path, contents)
    return path


def test_r17_ledger_row_pipe_emits_utf8(sprint, tmp_path):
    import os
    import sys

    # SPR-206 vòng 21 (Fable duyệt theo tên): luật tên chuẩn cho việc 2 — chỉ đổi dữ liệu dựng sang tên chuẩn.
    verdict = sprint / "evidence" / "GATE-1-VERDICT.md"
    write_lf(verdict, "# Phán quyết mẫu\n")
    # SPR-206 vòng 22d (Fable duyệt theo tên): sổ quá khứ và băm thật cho phép thử in UTF-8.
    digest, _ = bundle_hash(sprint, 1)
    env = os.environ.copy()
    env.pop("PYTHONIOENCODING", None)
    env.pop("PYTHONUTF8", None)
    # Reproduce a Windows cp1252 pipe even on machines with a different locale.
    runner = (
        "import runpy, sys; from pathlib import Path; "
        "sys.stdout.reconfigure(encoding='cp1252', errors='strict'); "
        "sys.stderr.reconfigure(encoding='utf-8'); "
        "sys.argv.pop(0); sys.path.insert(0, str(Path(sys.argv[0]).parent)); "
        "runpy.run_path(sys.argv[0], run_name='__main__')"
    )
    result = subprocess.run(
        [
            sys.executable, "-c", runner, str(SCRIPTS / "tier4_bundle.py"), "ledger-row",
            # SPR-206 vòng 22 (Fable duyệt theo tên): giờ ký nằm trong lời cấp mẫu.
            "--at", PAST_ROW_AT, "--task", "Cổng 1", "--item", "2",
            "--verdict", "Đạt", "--verdict-file", str(verdict), "--subject-sha", digest,
            "--session", "fixture-session", "--model", MODEL, "--ledger", str(past_ledger(tmp_path)),
        ],
        cwd=tmp_path, env=env, stdin=subprocess.DEVNULL, capture_output=True, timeout=30,
    )
    assert result.returncode == 0, result.stderr.decode("utf-8")
    assert "Đạt" in result.stdout.decode("utf-8")


def test_r17_ledger_row_stdout_failure_reports_io_error(sprint, tmp_path, monkeypatch, capsys):
    import sys

    import tier4_bundle

    class UnencodableStdout:
        def write(self, value):
            raise UnicodeEncodeError("cp1252", value, 0, 1, "stdout fixture")

    # SPR-206 vòng 21 (Fable duyệt theo tên): luật tên chuẩn cho việc 2 — chỉ đổi dữ liệu dựng sang tên chuẩn.
    verdict = sprint / "evidence" / "GATE-1-VERDICT.md"
    write_lf(verdict, "# Phán quyết mẫu\n")
    # SPR-206 vòng 22d (Fable duyệt theo tên): sổ quá khứ và băm thật cho phép thử lỗi stdout.
    digest, _ = bundle_hash(sprint, 1)
    ledger = past_ledger(tmp_path)
    with monkeypatch.context() as patch:
        patch.setattr(sys, "stdout", UnencodableStdout())
        status = tier4_bundle.main([
            # SPR-206 vòng 22 (Fable duyệt theo tên): giờ ký nằm trong lời cấp mẫu.
            "ledger-row", "--at", PAST_ROW_AT, "--task", "Cổng 1",
            "--item", "2", "--verdict", "Đạt", "--verdict-file", str(verdict),
            "--subject-sha", digest, "--session", "fixture-session", "--model", MODEL,
            "--ledger", str(ledger),
        ])
    assert (status, capsys.readouterr().err.partition(":")[0]) == (3, "io_error")


def test_r17_ledger_row_rejects_utf8_bom(sprint, tmp_path):
    verdict = sprint / "verdict.md"
    verdict.write_bytes("# Phán quyết mẫu\n".encode("utf-8-sig"))
    result = ledger_row(tmp_path, verdict, "a" * 64)
    # SPR-206 vòng 20 (Fable duyệt theo tên): tiền tố mã lý do thống nhất với verify.
    assert reasons(result) == (3, "verdict_bom") and not result.stdout


def test_r17_ledger_row_help_scopes_exit_three():
    result = run_script("tier4_bundle.py", "ledger-row", "--help")
    text = " ".join(result.stdout.split())
    assert result.returncode == 0, result.stderr
    assert (
        "3 đường dẫn file phán quyết sai, lỗi đọc hoặc phân tích sổ gốc hay file phán quyết "
        "hoặc giá trị ghi sổ không hợp lệ trong ledger-row."
    ) in text
    assert "verify thiếu file phán quyết thì thoát 2." in text


def test_r17_ledger_row_print_failure_message_is_ascii(sprint, tmp_path, monkeypatch, capsys):
    import sys

    import tier4_bundle

    class UnencodableStdout:
        def write(self, value):
            raise UnicodeEncodeError("cp1252", value, 0, 1, "stdout fixture")

        def flush(self):
            pass

    # SPR-206 vòng 21 (Fable duyệt theo tên): luật tên chuẩn cho việc 2 — chỉ đổi dữ liệu dựng sang tên chuẩn.
    verdict = sprint / "evidence" / "GATE-1-VERDICT.md"
    write_lf(verdict, "# Phán quyết mẫu\n")
    # SPR-206 vòng 22d (Fable duyệt theo tên): sổ quá khứ và băm thật cho phép thử thông báo lỗi in.
    digest, _ = bundle_hash(sprint, 1)
    ledger = past_ledger(tmp_path)
    with monkeypatch.context() as patch:
        patch.setattr(sys, "stdout", UnencodableStdout())
        status = tier4_bundle.main([
            # SPR-206 vòng 22 (Fable duyệt theo tên): giờ ký nằm trong lời cấp mẫu.
            "ledger-row", "--at", PAST_ROW_AT, "--task", "Cổng 1",
            "--item", "2", "--verdict", "Đạt", "--verdict-file", str(verdict),
            "--subject-sha", digest, "--session", "fixture-session", "--model", MODEL,
            "--ledger", str(ledger),
        ])
    captured = capsys.readouterr()
    assert status == 3
    assert captured.err.isascii() and "khong in duoc" in captured.err
    assert captured.out == ""


def test_r17_ledger_row_pipe_with_pythonioencoding_cp1252(sprint, tmp_path):
    import os
    import sys

    # SPR-206 vòng 21 (Fable duyệt theo tên): luật tên chuẩn cho việc 2 — chỉ đổi dữ liệu dựng sang tên chuẩn.
    verdict = sprint / "evidence" / "GATE-1-VERDICT.md"
    write_lf(verdict, "# Phán quyết mẫu\n")
    # SPR-206 vòng 22d (Fable duyệt theo tên): sổ quá khứ và băm thật cho phép thử cấu hình cp1252.
    digest, _ = bundle_hash(sprint, 1)
    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "cp1252"
    env.pop("PYTHONUTF8", None)
    result = subprocess.run(
        [
            sys.executable, str(SCRIPTS / "tier4_bundle.py"), "ledger-row",
            # SPR-206 vòng 22 (Fable duyệt theo tên): giờ ký nằm trong lời cấp mẫu.
            "--at", PAST_ROW_AT, "--task", "Cổng 1", "--item", "2",
            "--verdict", "Đạt", "--verdict-file", str(verdict), "--subject-sha", digest,
            "--session", "fixture-session", "--model", MODEL, "--ledger", str(past_ledger(tmp_path)),
        ],
        cwd=tmp_path, env=env, stdin=subprocess.DEVNULL, capture_output=True, timeout=30,
    )
    assert result.returncode == 0, result.stderr.decode("utf-8", "replace")
    assert "Đạt" in result.stdout.decode("utf-8")


def test_r18_verify_rejects_verdict_bom(sprint, tmp_path):
    from hashlib import sha256

    verdict = tmp_path / VERDICT
    ledger = signed_ledger(sprint, tmp_path)
    original = verdict.read_bytes()
    with_bom = b"\xef\xbb\xbf" + original
    verdict.write_bytes(with_bom)
    replace(ledger, sha256(original).hexdigest(), sha256(with_bom).hexdigest())
    result = cli(tmp_path, "verify", str(sprint), "--gate", "1", "--ledger", str(ledger))
    assert reasons(result) == (2, "verdict_bom"), result.stderr


def test_r18_check_reports_verdict_bom(dossier):
    sprint_dir, plan, ledger = dossier
    append_row(sprint_dir, ledger)
    verdict = sprint_dir / CHECK_VERDICT
    verdict.write_bytes(b"\xef\xbb\xbf" + verdict.read_bytes())
    assert_invalid(plan, "file phán quyết có BOM")


def test_r18_ledger_row_reports_verdict_bom(sprint, tmp_path):
    verdict = sprint / "verdict.md"
    verdict.write_bytes("# Phán quyết mẫu\n".encode("utf-8-sig"))
    result = ledger_row(tmp_path, verdict, "a" * 64)
    assert result.returncode == 3 and not result.stdout
    assert "verdict_bom" in result.stderr and "file phán quyết có BOM" in result.stderr


@pytest.mark.parametrize("command", ["ledger-lint", "hash", "verify"])
def test_r18_closed_output_pipe_keeps_exit_two(sprint, tmp_path, command):
    import sys

    if command == "ledger-lint":
        args = ["--ledger", str(FIXTURES / "tier4" / "stop-outside-section.md")]
    else:
        args = [str(sprint), "--gate", "1"]
        if command == "verify":
            args += ["--ledger", str(signed_ledger(sprint, tmp_path))]
    # The child waits on stdin until the parent has closed the output pipe's reader.
    runner = (
        "import runpy, sys; from pathlib import Path; sys.stdin.read(); "
        "sys.argv.pop(0); sys.path.insert(0, str(Path(sys.argv[0]).parent)); "
        "runpy.run_path(sys.argv[0], run_name='__main__')"
    )
    with subprocess.Popen(
        [sys.executable, "-X", "utf8", "-c", runner, str(SCRIPTS / "tier4_bundle.py"), command, *args],
        cwd=tmp_path, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
    ) as process:
        process.stdout.close()
        process.stdout = None
        _, stderr = process.communicate(timeout=30)
    assert process.returncode == 2, stderr
    assert stderr.isascii() and stderr.startswith(b"io_error:"), stderr


@pytest.mark.parametrize("missing_stream", ["stdout", "stderr"])
def test_r18_ledger_row_missing_stream(sprint, tmp_path, missing_stream, monkeypatch, capsys):
    import sys

    import tier4_bundle

    # SPR-206 vòng 21 (Fable duyệt theo tên): luật tên chuẩn cho việc 2 — chỉ đổi dữ liệu dựng sang tên chuẩn.
    verdict = sprint / "evidence" / "GATE-1-VERDICT.md"
    write_lf(verdict, "# Phán quyết mẫu\n")
    model = MODEL if missing_stream == "stdout" else f"{MODEL}[1m]"
    # SPR-206 vòng 22 (Fable duyệt theo tên): giờ ký nằm trong lời cấp mẫu.
    at = "2020-01-01T00:00:00Z"
    subject_sha = "a" * 64
    ledger = tmp_path / "docs/plans/TIER4-APPROVALS.md"
    # SPR-206 vòng 22d (Fable duyệt theo tên): chỉ nhánh stdout cần qua verify để tới bước in.
    if missing_stream == "stdout":
        at = PAST_ROW_AT
        subject_sha, _ = bundle_hash(sprint, 1)
        ledger = past_ledger(tmp_path)
    with monkeypatch.context() as patch:
        patch.setattr(sys, missing_stream, None)
        status = tier4_bundle.main([
            "ledger-row", "--at", at, "--task", "Cổng 1",
            "--item", "2", "--verdict", "Đạt", "--verdict-file", str(verdict),
            "--subject-sha", subject_sha, "--session", "fixture-session", "--model", model,
            "--ledger", str(ledger),
        ])
    captured = capsys.readouterr()
    assert status == 3 and captured.out == ""
    if missing_stream == "stdout":
        assert captured.err.isascii() and captured.err.startswith("io_error:")


@pytest.mark.parametrize(("kind", "reason"), [
    ("empty", "verdict_empty"),
    ("lf-only", "verdict_empty"),
    ("whitespace", "verdict_empty"),
    ("bom", "verdict_bom"),
    ("no-final-newline", "verdict_no_newline"),
    ("bare-cr", "verdict_no_newline"),
    ("nul", "verdict_nul"),
    ("missing", "missing_verdict"),
], ids=lambda value: str(value))
def test_r19_verdict_file_kinds_agree_across_tools(dossier, kind, reason):
    _assert_verdict_file_kinds_agree_across_tools(dossier, kind, reason)


@pytest.mark.parametrize(("kind", "reason"), [
    ("valid", None),
    ("crlf", None),
    ("mixed-crlf-lf", None),
    ("invalid-utf8-first-line", "bad_value"),
    ("invalid-utf8-middle", "bad_value"),
    ("trailing-garbage", "bad_value"),
    ("trailing-valid-text", None),
    ("large", None),
    ("directory", "io_error"),
    ("wrong-quote", None),
    ("utf16", "bad_value"),
], ids=lambda value: str(value))
def test_r19_guard_verdict_file_kinds_agree_across_tools(dossier, kind, reason):
    _assert_verdict_file_kinds_agree_across_tools(dossier, kind, reason)


def _assert_verdict_file_kinds_agree_across_tools(dossier, kind, reason):
    from hashlib import sha256

    sprint_dir, plan, ledger = dossier
    repo = sprint_dir.parents[2]
    verdict = sprint_dir / CHECK_VERDICT
    relative = verdict.relative_to(repo).as_posix()
    valid = verdict.read_bytes()
    first_line, _, body = valid.partition(b"\n")
    payload = {
        "valid": valid,
        "empty": b"",
        "lf-only": b"\n",
        "whitespace": b" \t\r\n\n",
        "bom": b"\xef\xbb\xbf" + valid,
        "no-final-newline": valid.rstrip(b"\n"),
        "crlf": valid.replace(b"\n", b"\r\n"),
        "mixed-crlf-lf": valid.replace(b"\n", b"\r\n", 1),
        "bare-cr": valid.replace(b"\n", b"\r"),
        "invalid-utf8-first-line": b"\xff" + valid,
        "invalid-utf8-middle": first_line + b"\n\xff\n" + body,
        "nul": first_line + b"\n\x00\n" + body,
        "trailing-garbage": valid + b"\xff\n",
        "trailing-valid-text": valid + b"Additional text.\n",
        "large": valid + b"Additional text.\n" * 65_536,
        "directory": None,
        "missing": None,
        "wrong-quote": b"Different first line.\n" + body,
        "utf16": valid.decode("utf-8").encode("utf-16"),
    }[kind]
    git(repo, "config", "--local", "user.name", "Tier 4 Fixture")
    git(repo, "config", "--local", "user.email", "tier4@example.invalid")
    git(repo, "config", "--local", "commit.gpgsign", "false")
    git(repo, "config", "--local", "core.autocrlf", "false")
    commit(repo, sprint_dir.relative_to(repo).as_posix())
    subject, _ = bundle_hash(sprint_dir, 1)

    if payload is None:
        verdict.unlink()
        if kind == "directory":
            verdict.mkdir()
    else:
        verdict.write_bytes(payload)

    # Write the row independently of ledger-row so malformed bytes have a matching digest too.
    digest = sha256((payload or b"").replace(b"\r\n", b"\n")).hexdigest()
    row = (
        f"| 2026-12-21T09:30:00+07:00 | Cổng 1 | 2 | Đạt | {relative} | "
        f"{digest} | {subject} | — | — | — | fixture-session | {MODEL} |"
    )
    replace(ledger, "\n## Câu cấp mới", f"{row}\n\n## Câu cấp mới")
    verified = timed_cli(repo, "verify", str(sprint_dir), "--gate", "1", "--ledger", str(ledger), now=NOW)
    generated = timed_cli(
        repo, "ledger-row", "--at", "2026-12-21T09:30:00+07:00", "--task", "Cổng 1",
        "--item", "2", "--verdict", "Đạt", "--verdict-file", str(verdict), "--subject-sha", subject,
        "--session", "fixture-session", "--model", MODEL, "--ledger", str(ledger), now=NOW,
    )
    checked = [finding.render() for finding in findings(plan)]

    if reason is not None:
        assert (reasons(verified), reasons(generated)) == ((2, reason), (3, reason)), (verified, generated, checked)
        assert len(checked) == 1 and f"({reason})" in checked[0], checked
    else:
        assert (verified.returncode, generated.returncode) == (0, 0), (verified, generated)
        assert generated.stdout.strip() == row
        if kind == "wrong-quote":
            assert len(checked) == 1 and "lệch gate_1_quote" in checked[0], checked
        else:
            assert not checked, checked


@pytest.mark.parametrize(("command", "status"), [
    ((), 2),
    (("hash",), 2),
    (("verify",), 2),
    (("ledger-lint",), 2),
    (("ledger-row",), 3),
], ids=["top-level", "hash", "verify", "ledger-lint", "ledger-row"])
def test_r19_help_closed_stdout_not_120(tmp_path, command, status):
    import sys

    runner = (
        "import runpy, sys; from pathlib import Path; sys.stdin.read(); "
        "sys.argv.pop(0); sys.path.insert(0, str(Path(sys.argv[0]).parent)); "
        "runpy.run_path(sys.argv[0], run_name='__main__')"
    )
    with subprocess.Popen(
        [sys.executable, "-X", "utf8", "-c", runner, str(SCRIPTS / "tier4_bundle.py"), *command, "--help"],
        cwd=tmp_path, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
    ) as process:
        process.stdout.close()
        process.stdout = None
        _, stderr = process.communicate(timeout=30)
    assert process.returncode == status, (process.returncode, stderr)
    assert stderr.isascii() and stderr.startswith(b"io_error:") and len(stderr.splitlines()) == 1, stderr


@pytest.mark.parametrize("name", [
    "verdict.md",
    "gate-1-verdict.md",
    "GATE-1-VERDICT.MD",
    "GATE-1-VERDICT.md.",
])
def test_r20_ledger_row_rejects_noncanonical_verdict_name(sprint, tmp_path, name):
    from os import name as os_name

    subject, _ = bundle_hash(sprint, 1)
    canonical = tmp_path / VERDICT
    canonical.unlink()
    verdict = canonical.with_name(name)
    if os_name == "nt" and name.endswith("."):
        # Use a verbatim Windows path so the filesystem preserves the final dot.
        verdict = Path("\\\\?\\" + str(verdict))
    write_lf(verdict, "# Phán quyết mẫu\n")

    generated = ledger_row(tmp_path, verdict, subject)

    assert reasons(generated) == (3, "missing_verdict"), generated
    assert generated.stdout == ""


def test_r20_guard_ledger_row_canonical_verdict_verifies(sprint, tmp_path):
    subject, _ = bundle_hash(sprint, 1)
    verdict = tmp_path / VERDICT
    write_lf(verdict, "# Phán quyết mẫu\n")

    generated = ledger_row(tmp_path, verdict, subject)

    assert generated.returncode == 0, generated.stderr
    ledger = tmp_path / "docs/plans/TIER4-APPROVALS.md"
    ledger_with_row(ledger, generated.stdout)
    verified = cli(tmp_path, "verify", str(sprint), "--gate", "1", "--ledger", str(ledger))
    assert verified.returncode == 0, verified.stderr


def test_r20_guard_ledger_row_accepts_any_name_outside_gate_item(sprint, tmp_path):
    from test_tier4_bundle import ROW_AT

    subject, _ = bundle_hash(sprint, 1)
    verdict = sprint / "thu-hoi.md"
    write_lf(verdict, "# Phán quyết mẫu\n")

    generated = cli(
        tmp_path, "ledger-row", "--at", ROW_AT, "--task", "Sửa file luật",
        "--item", "3", "--verdict", "Đạt", "--verdict-file", str(verdict),
        "--subject-sha", subject, "--session", "fixture-session", "--model", MODEL,
    )

    assert generated.returncode == 0, generated.stderr
    assert "| 3 | Đạt | docs/plans/s/thu-hoi.md |" in generated.stdout


@pytest.mark.parametrize(("case", "reason"), [
    ("nested-sprint", "empty_bundle"),
    ("nested-evidence", "empty_bundle"),
    ("plans-root", "empty_bundle"),
    ("repo-root", "empty_bundle"),
    ("uncommitted-sprint", "empty_bundle"),
    ("wrong-subject", "bundle_mismatch"),
    ("expired", "expired"),
    ("revoked", "revoked"),
    ("suspended", "suspended"),
    ("wrong-model", "grant_model_mismatch"),
    ("item-outside-grant", "item2_not_effective"),
])
def test_r21_ledger_row_writes_iff_verify_accepts(sprint, tmp_path, case, reason):
    _assert_r21_ledger_row_writes_iff_verify_accepts(sprint, tmp_path, case, reason)


@pytest.mark.parametrize("case", ["valid", "valid-gate2-untracked-verdict", "expires-after-signing"])
def test_r21_guard_ledger_row_writes_iff_verify_accepts(sprint, tmp_path, case):
    _assert_r21_ledger_row_writes_iff_verify_accepts(sprint, tmp_path, case, None)


def _assert_r21_ledger_row_writes_iff_verify_accepts(sprint, repo, case, reason):
    from hashlib import sha256

    gate = 2 if case == "valid-gate2-untracked-verdict" else 1
    target = {
        "nested-sprint": sprint / "sub",
        "nested-evidence": sprint / "evidence",
        "plans-root": sprint.parent,
        "repo-root": repo,
        "uncommitted-sprint": sprint.parent / "uncommitted",
        "valid-gate2-untracked-verdict": sprint / "complete",
    }.get(case, sprint)
    verdict = target / "evidence" / f"GATE-{gate}-VERDICT.md"
    verdict.parent.mkdir(parents=True, exist_ok=True)
    if case == "uncommitted-sprint":
        write_lf(target / "PLAN.md", (sprint / "PLAN.md").read_text(encoding="utf-8"))
    if gate == 2:
        report = target / "REPORT.md"
        write_lf(report, (sprint / "REPORT.md").read_text(encoding="utf-8"))
        commit(repo, report.relative_to(repo).as_posix())
    verdict_text = "# Phán quyết mẫu\n"
    write_lf(verdict, verdict_text)
    subject, _ = bundle_hash(target if gate == 2 else sprint, gate)
    if case == "wrong-subject":
        subject = "0" * 64

    ledger = repo / "docs/plans/TIER4-APPROVALS.md"
    at = "2026-12-21T09:30:00+07:00"
    stop_at = "2026-12-21T09:00:00+07:00"
    if case == "expired":
        replace(ledger, "expires=2027-01-14T00:00:00+07:00", f"expires={stop_at}")
    if case == "expires-after-signing":
        replace(ledger, "expires=2027-01-14T00:00:00+07:00", "expires=2026-12-21T10:00:00+07:00")
    if case == "item-outside-grant":
        replace(ledger, "items=1,2,3,4,5", "items=1,3,4,5")
    marker = {"revoked": f"revoke grant=G1 at={stop_at}", "suspended": f"suspend at={stop_at}"}.get(case)
    if marker is not None:
        with ledger.open("a", encoding="utf-8", newline="\n") as stream:
            stream.write(f"- Ghi sổ. <!-- tier4:{marker} -->\n")
    model = "other-model" if case == "wrong-model" else MODEL

    original = ledger.read_bytes()
    generated = timed_cli(
        repo, "ledger-row", "--at", at, "--task", f"Cổng {gate}", "--item", "2",
        "--verdict", "Đạt", "--verdict-file", str(verdict), "--subject-sha", subject,
        "--session", "fixture-session", "--model", model, "--ledger", str(ledger), now=NOW,
    )
    assert ledger.read_bytes() == original

    # Supply an independent candidate when the producer rejects, so verify still has a row to check.
    digest = sha256(verdict_text.encode("utf-8")).hexdigest()
    relative = verdict.relative_to(repo).as_posix()
    row = f"| {at} | Cổng {gate} | 2 | Đạt | {relative} | {digest} | {subject} | — | — | — | fixture-session | {model} |\n"
    replace(ledger, "\n## Câu cấp mới", (generated.stdout or row) + "\n## Câu cấp mới")
    verified = timed_cli(repo, "verify", str(target), "--gate", str(gate), "--ledger", str(ledger), now=at)

    verify_code = 0 if reason is None else 1 if reason == "bundle_mismatch" else 2
    assert reasons(verified) == (verify_code, reason or ""), verified
    assert bool(generated.stdout) == (verified.returncode == 0), (generated, verified)
    if verified.returncode == 0:
        assert generated.returncode == 0 and generated.stdout == row, generated
    else:
        assert reasons(generated) == (3, reasons(verified)[1]), generated


def test_r21_guard_format_ledger_row_has_no_production_caller():
    import ast
    import os

    bundle_path = SCRIPTS / "tier4_bundle.py"
    bundle = ast.parse(bundle_path.read_bytes(), filename=str(bundle_path))
    formatter_name = "format_ledger_row"
    references = []
    for directory, subdirs, files in os.walk(SCRIPTS.parent):
        subdirs[:] = [
            name for name in subdirs
            if name not in {".git", ".tmp", ".pytest_cache", "__pycache__", "tests"}
        ]
        for filename in sorted(files):
            if not filename.endswith(".py"):
                continue
            path = Path(directory) / filename
            tree = bundle if path == bundle_path else ast.parse(path.read_bytes(), filename=str(path))
            for node in ast.walk(tree):
                if (
                    isinstance(node, ast.Name) and node.id == formatter_name
                    or isinstance(node, ast.Attribute) and node.attr == formatter_name
                    or isinstance(node, ast.alias) and node.name == formatter_name
                ):
                    references.append((path, node))

    assert len(references) == 1, [(path, node.lineno) for path, node in references]
    cli_handler = next(
        node for node in bundle.body if isinstance(node, ast.FunctionDef) and node.name == "_ledger_row"
    )
    emitted = cli_handler.body[-1]
    assert isinstance(emitted, ast.Return) and isinstance(emitted.value, ast.Call)
    assert references == [(bundle_path, emitted.value.func)]

    gate_item = ast.parse("item == 2", mode="eval").body
    (trial,) = [
        node for node in cli_handler.body
        if isinstance(node, ast.If) and ast.dump(node.test) == ast.dump(gate_item)
    ]
    (verify,) = [
        node for statement in trial.body if isinstance(statement, ast.If)
        for node in ast.walk(statement.test)
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "_verify_row"
    ]
    assert verify.lineno < emitted.lineno

    formatter = next(
        node for node in bundle.body if isinstance(node, ast.FunctionDef) and node.name == formatter_name
    )
    # Allow string formatting only, so any file API or new helper call fails the guard.
    allowed = ast.parse("_LEDGER_ROW_TEMPLATE.format", mode="eval").body
    assert all(
        ast.dump(node.func) == ast.dump(allowed)
        for node in ast.walk(formatter) if isinstance(node, ast.Call)
    )
