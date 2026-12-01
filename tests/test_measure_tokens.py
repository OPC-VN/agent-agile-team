"""Test `scripts/measure_tokens.py` (SPR-41 TK2, FR6.1–FR6.2): gom usage theo message id, bỏ `<synthetic>`,
cộng subagent, cửa sổ từ lần nén thứ nhất, khối bơm chỉ là cột riêng (không trừ)."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from conftest import run_script, write_lf

import measure_tokens as mt


def _asst(mid, ts, inp=0, cr=0, w5=0, w1=0, out=0, model="claude-opus-5-5", side=False):
    usage = {"input_tokens": inp, "cache_read_input_tokens": cr, "cache_creation_input_tokens": w5 + w1,
             "output_tokens": out,
             "cache_creation": {"ephemeral_5m_input_tokens": w5, "ephemeral_1h_input_tokens": w1}}
    return {"type": "assistant", "timestamp": ts, "isSidechain": side,
            "message": {"id": mid, "model": model, "usage": usage, "content": [{"type": "text", "text": "x"}]}}


def _boundary(ts):
    return {"type": "system", "subtype": "compact_boundary", "timestamp": ts,
            "compactMetadata": {"trigger": "manual", "preTokens": 1000}}


def _write(path: Path, records) -> Path:
    write_lf(path, "\n".join(json.dumps(r) for r in records) + "\n")
    return path


W = {"input": 1.0, "cache_read": 0.1, "cache_write_5m": 1.25, "cache_write_1h": 2.0, "output": 5.0}


def test_usage_repeated_per_content_block_counted_once(tmp_path):
    rec = _asst("m1", "2026-12-01T00:00:01Z", inp=10, cr=100, out=20)
    f = _write(tmp_path / "s.jsonl", [rec, rec, rec])
    r = mt.measure_claude(f, weights=W)
    assert r["messages"] == 1
    assert r["input"] == 10 and r["cache_read"] == 100 and r["output"] == 20


def test_last_record_of_a_message_id_wins(tmp_path):
    a = _asst("m1", "2026-12-01T00:00:01Z", inp=10, out=1)
    b = _asst("m1", "2026-12-01T00:00:02Z", inp=10, out=30)
    r = mt.measure_claude(_write(tmp_path / "s.jsonl", [a, b]), weights=W)
    assert r["output"] == 30


def test_synthetic_records_are_dropped(tmp_path):
    f = _write(tmp_path / "s.jsonl", [_asst("m1", "2026-12-01T00:00:01Z", inp=10),
                                      _asst("m2", "2026-12-01T00:00:02Z", inp=999, model="<synthetic>")])
    r = mt.measure_claude(f, weights=W)
    assert r["messages"] == 1 and r["input"] == 10


def test_subagent_transcripts_are_added(tmp_path):
    main = _write(tmp_path / "s.jsonl", [_asst("m1", "2026-12-01T00:00:01Z", inp=10)])
    sub = tmp_path / "s" / "subagents"
    sub.mkdir(parents=True)
    _write(sub / "agent-a1.jsonl", [_asst("m9", "2026-12-01T00:00:03Z", inp=5, side=True)])
    write_lf(sub / "agent-a1.meta.json", "{}")
    r = mt.measure_claude(main, weights=W)
    assert r["messages"] == 2 and r["input"] == 15 and r["subagent_files"] == 1


def test_window_starts_at_first_compaction(tmp_path):
    recs = [_asst("m1", "2026-12-01T00:00:01Z", inp=100),
            _boundary("2026-12-01T00:00:05Z"),
            _asst("m2", "2026-12-01T00:00:06Z", inp=10, out=2),
            _boundary("2026-12-01T00:00:08Z"),
            _asst("m3", "2026-12-01T00:00:09Z", cr=50, w1=4)]
    r = mt.measure_claude(_write(tmp_path / "s.jsonl", recs), weights=W)
    assert r["compactions"] == 2
    assert r["window_from"] == "2026-12-01T00:00:05Z"
    # window = m2 + m3: 10*1 + 2*5 + 50*0.1 + 4*2 = 33
    assert r["effective_window"] == pytest.approx(33.0)
    # session = window + m1 (100)
    assert r["effective_session"] == pytest.approx(133.0)
    assert r["window"]["messages"] == 2


def test_no_compaction_means_no_window(tmp_path):
    r = mt.measure_claude(_write(tmp_path / "s.jsonl", [_asst("m1", "2026-12-01T00:00:01Z", inp=3)]), weights=W)
    assert r["compactions"] == 0 and r["window_from"] is None and r["effective_window"] is None


def test_cache_write_split_5m_and_1h(tmp_path):
    r = mt.measure_claude(_write(tmp_path / "s.jsonl", [_asst("m1", "2026-12-01T00:00:01Z", w5=8, w1=4)]),
                          weights=W)
    assert r["cache_write_5m"] == 8 and r["cache_write_1h"] == 4
    assert r["effective_session"] == pytest.approx(8 * 1.25 + 4 * 2.0)


def test_cache_creation_without_split_counts_as_5m(tmp_path):
    rec = _asst("m1", "2026-12-01T00:00:01Z")
    rec["message"]["usage"] = {"input_tokens": 0, "output_tokens": 0, "cache_creation_input_tokens": 6}
    r = mt.measure_claude(_write(tmp_path / "s.jsonl", [rec]), weights=W)
    assert r["cache_write_5m"] == 6 and r["cache_write_1h"] == 0


def test_injected_block_is_a_separate_column_not_subtracted(tmp_path):
    f = _write(tmp_path / "s.jsonl", [_asst("m1", "2026-12-01T00:00:01Z", inp=100)])
    log = tmp_path / "hook.jsonl"
    sid = mt._session_hash("s")
    write_lf(log, json.dumps({"event": "SessionStart", "source": "compact", "chars": 1200, "sid": sid}) + "\n"
             + json.dumps({"event": "PreCompact", "chars": 300, "sid": sid}) + "\n" + "not json\n")
    with_log = mt.measure_claude(f, weights=W, injected_log=log)
    without = mt.measure_claude(f, weights=W)
    assert with_log["injected_chars"] == 1500
    assert with_log["effective_session"] == without["effective_session"]


def test_injected_log_counts_only_this_session(tmp_path):  # review RF3 (tech): shared log, filter by session hash
    import hashlib
    sid = lambda v: hashlib.sha256(v.encode("utf-8")).hexdigest()[:10]  # the 10-character session hash the log carries
    f = _write(tmp_path / "abc.jsonl", [_asst("m1", "2026-12-01T00:00:01Z", inp=1)])
    log = tmp_path / "hook.jsonl"
    write_lf(log, json.dumps({"sid": sid("abc"), "chars": 40}) + "\n"
             + json.dumps({"sid": sid("other"), "chars": 999}) + "\n"
             + json.dumps({"chars": 5}) + "\n")
    assert mt.measure_claude(f, weights=W, injected_log=log)["injected_chars"] == 40


def test_bad_lines_are_skipped_and_counted(tmp_path):
    p = tmp_path / "s.jsonl"
    write_lf(p, json.dumps(_asst("m1", "2026-12-01T00:00:01Z", inp=1)) + "\n{broken\n\n" + json.dumps([1]) + "\n")
    r = mt.measure_claude(p, weights=W)
    assert r["messages"] == 1 and r["bad_lines"] == 2


def test_output_never_carries_message_text(tmp_path):
    rec = _asst("m1", "2026-12-01T00:00:01Z", inp=1)
    rec["message"]["content"] = [{"type": "text", "text": "SECRET-LIKE-CONTENT"}]
    r = mt.measure_claude(_write(tmp_path / "s.jsonl", [rec]), weights=W)
    assert "SECRET-LIKE-CONTENT" not in json.dumps(r)


def test_prices_file_sets_weights_and_date(tmp_path):
    prices = tmp_path / "p.json"
    write_lf(prices, json.dumps({"date": "2026-12-01", "source": "test",
                                 "weights": {"input": 2, "cache_read": 0, "cache_write_5m": 0, "cache_write_1h": 0,
                                             "output": 0}}))
    w, date = mt.load_weights(prices)
    assert w["input"] == 2 and date == "2026-12-01"


@pytest.mark.parametrize("payload", [{"weights": {"input": 1}}, {"date": "x", "weights": {"input": "a"}}, [1]])
def test_prices_file_broken_raises(tmp_path, payload):
    prices = tmp_path / "p.json"
    write_lf(prices, json.dumps(payload))
    with pytest.raises(mt.InputError):
        mt.load_weights(prices)


def test_cli_json_output(tmp_path):
    recs = [_asst("m1", "2026-12-01T00:00:01Z", inp=10), _boundary("2026-12-01T00:00:02Z"),
            _asst("m2", "2026-12-01T00:00:03Z", out=1)]
    f = _write(tmp_path / "abc.jsonl", recs)
    res = run_script("measure_tokens.py", "--harness", "claude", "--session", str(f), "--json")
    assert res.returncode == 0, res.stderr
    data = json.loads(res.stdout)
    for key in ("session", "compactions", "window_from", "messages", "input", "cache_read", "cache_write_5m",
                "cache_write_1h", "output", "effective_window", "effective_session", "injected_chars",
                "prices_date"):
        assert key in data
    assert data["session"] == "abc" and data["effective_window"] == pytest.approx(5.0)


def test_cli_text_output(tmp_path):
    f = _write(tmp_path / "abc.jsonl", [_asst("m1", "2026-12-01T00:00:01Z", inp=10)])
    res = run_script("measure_tokens.py", "--harness", "claude", "--session", str(f))
    assert res.returncode == 0 and "effective_session" in res.stdout


def test_cli_missing_file_exit_2(tmp_path):
    res = run_script("measure_tokens.py", "--harness", "claude", "--session", str(tmp_path / "nope.jsonl"))
    assert res.returncode == 2


def test_cli_no_valid_record_exit_2(tmp_path):
    p = tmp_path / "s.jsonl"
    write_lf(p, "garbage\nmore garbage\n")
    res = run_script("measure_tokens.py", "--harness", "claude", "--session", str(p))
    assert res.returncode == 2


def test_main_in_process_json_and_errors(tmp_path, capsys):
    recs = [_asst("m1", "2026-12-01T00:00:01Z", inp=10), _boundary("2026-12-01T00:00:02Z"),
            {"type": "assistant", "timestamp": "2026-12-01T00:00:03Z", "message": {"id": "m2"}},
            {"type": "system", "subtype": "compact_boundary"}]
    f = _write(tmp_path / "abc.jsonl", recs)
    log = tmp_path / "hook.jsonl"
    write_lf(log, json.dumps({"chars": 7, "sid": mt._session_hash("abc")}) + "\n")
    assert mt.main(["--harness", "claude", "--session", str(f), "--injected-log", str(log), "--json"]) == 0
    data = json.loads(capsys.readouterr().out)
    assert data["injected_chars"] == 7 and data["compactions"] == 1 and data["messages"] == 1
    assert mt.main(["--harness", "claude", "--session", str(f)]) == 0
    assert "prices_date: " + mt.DEFAULT_DATE in capsys.readouterr().out
    assert mt.main(["--harness", "codex", "--session", str(f)]) == 2
    assert mt.main(["--harness", "claude", "--session", str(f), "--prices", str(tmp_path / "none.json")]) == 2
    assert mt.main(["--harness", "claude", "--session", str(f), "--injected-log", str(tmp_path / "none")]) == 2
    assert mt.main(["--harness", "claude", "--session", str(tmp_path / "missing.jsonl")]) == 2
    assert mt.load_weights(None) == (mt.DEFAULT_WEIGHTS, mt.DEFAULT_DATE)


def test_cli_codex_not_yet_exit_2(tmp_path):
    f = _write(tmp_path / "abc.jsonl", [_asst("m1", "2026-12-01T00:00:01Z", inp=10)])
    res = run_script("measure_tokens.py", "--harness", "codex", "--session", str(f))
    assert res.returncode == 2 and "TK8" in res.stderr
