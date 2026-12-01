#!/usr/bin/env python3
"""Measure cache-weighted effective tokens of one agent session (SPR-41 FR6.1–FR6.2). Read-only, stdlib only.

Claude Code transcript (`~/.claude/projects/<cwd>/<session>.jsonl`):
- usage is repeated on every content block of one API message -> grouped by `message.id`, the last record wins;
- records whose `message.model` is `<synthetic>` are dropped;
- subagent transcripts in `<session>/subagents/*.jsonl` are added;
- the window starts at the first `system/compact_boundary` record and runs to the end of the session.

Effective tokens = sum(field * weight). Default weights are ratios to the input price (Anthropic public price
table: cache read 0.1x, 5-minute cache write 1.25x, 1-hour cache write 2x, output 5x), dated `DEFAULT_DATE`;
`--prices <json>` overrides them with `{"date": ..., "weights": {...}}`.

The injected block (hook log, `chars` per JSON line) is reported in its own column and never subtracted: the
"after" session already pays for it inside `usage` (DE2). Output carries numbers, ids and dates only — never
message text.

Exit 0 on success, 2 when the input is broken (missing file, no usable record, bad prices file, harness not
supported yet).
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

DEFAULT_DATE = "2026-12-01"
DEFAULT_WEIGHTS = {"input": 1.0, "cache_read": 0.1, "cache_write_5m": 1.25, "cache_write_1h": 2.0, "output": 5.0}
FIELDS = tuple(DEFAULT_WEIGHTS)
SYNTHETIC = "<synthetic>"


class InputError(Exception):
    """The input cannot be measured; the CLI exits 2."""


def load_weights(path: Path | None) -> tuple[dict, str]:
    if path is None:
        return dict(DEFAULT_WEIGHTS), DEFAULT_DATE
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise InputError(f"prices file unreadable ({exc.__class__.__name__})") from exc
    if not isinstance(data, dict) or not isinstance(data.get("date"), str) or not isinstance(data.get("weights"), dict):
        raise InputError("prices file needs {\"date\": str, \"weights\": {...}}")
    weights = {}
    for key in FIELDS:
        value = data["weights"].get(key)
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise InputError(f"prices file: weight '{key}' missing or not a number")
        weights[key] = float(value)
    return weights, data["date"]


def _int(value) -> int:
    return value if isinstance(value, int) and not isinstance(value, bool) and value >= 0 else 0


def _usage_fields(usage: dict) -> dict:
    split = usage.get("cache_creation") if isinstance(usage.get("cache_creation"), dict) else None
    if split is not None:
        w5 = _int(split.get("ephemeral_5m_input_tokens"))
        w1 = _int(split.get("ephemeral_1h_input_tokens"))
    else:  # older transcripts: no split, price as 5-minute writes
        w5, w1 = _int(usage.get("cache_creation_input_tokens")), 0
    return {"input": _int(usage.get("input_tokens")), "cache_read": _int(usage.get("cache_read_input_tokens")),
            "cache_write_5m": w5, "cache_write_1h": w1, "output": _int(usage.get("output_tokens"))}


def _read_records(path: Path, stats: dict):
    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            if not line.strip():
                continue
            try:
                rec = json.loads(line)
            except ValueError:
                stats["bad_lines"] += 1
                continue
            if not isinstance(rec, dict):
                stats["bad_lines"] += 1
                continue
            yield rec


def _collect(path: Path, messages: dict, boundaries: list | None, stats: dict) -> None:
    for rec in _read_records(path, stats):
        kind = rec.get("type")
        if kind == "system" and rec.get("subtype") == "compact_boundary" and boundaries is not None:
            ts = rec.get("timestamp")
            if isinstance(ts, str):
                boundaries.append(ts)
            continue
        if kind != "assistant":
            continue
        msg = rec.get("message")
        if not isinstance(msg, dict) or msg.get("model") == SYNTHETIC:
            continue
        mid, usage, ts = msg.get("id"), msg.get("usage"), rec.get("timestamp")
        if not isinstance(mid, str) or not isinstance(usage, dict) or not isinstance(ts, str):
            continue
        prev = messages.get(mid)
        messages[mid] = {"ts": prev["ts"] if prev else ts, **_usage_fields(usage)}  # last usage wins


def _sum(rows, weights: dict) -> dict:
    total = {key: 0 for key in FIELDS}
    for row in rows:
        for key in FIELDS:
            total[key] += row[key]
    total["messages"] = len(rows)
    total["effective"] = round(sum(total[key] * weights[key] for key in FIELDS), 2)
    return total


def _session_hash(session_id: str) -> str:  # 10-character hash of the session id (the injected-block log carries it, never the raw id)
    import hashlib
    return hashlib.sha256(session_id.encode("utf-8", "replace")).hexdigest()[:10]


def _injected_chars(path: Path | None, session_id: str = "") -> int | None:
    """Sum `chars` of the hook log lines of this session only (the log is shared by every session)."""
    if path is None:
        return None
    want = _session_hash(session_id)
    total = 0
    try:
        with open(path, encoding="utf-8", errors="replace") as fh:
            for line in fh:
                try:
                    rec = json.loads(line)
                except ValueError:
                    continue
                if isinstance(rec, dict) and rec.get("sid") == want:
                    total += _int(rec.get("chars"))
    except OSError as exc:
        raise InputError(f"injected log unreadable ({exc.__class__.__name__})") from exc
    return total


def measure_claude(session: Path, weights: dict | None = None, injected_log: Path | None = None,
                   prices_date: str = DEFAULT_DATE) -> dict:
    session = Path(session)
    if not session.is_file():
        raise InputError("session transcript not found")
    weights = weights or dict(DEFAULT_WEIGHTS)
    stats = {"bad_lines": 0}
    messages: dict = {}
    boundaries: list = []
    _collect(session, messages, boundaries, stats)
    sub_dir = session.with_suffix("") / "subagents"
    sub_files = sorted(sub_dir.glob("*.jsonl")) if sub_dir.is_dir() else []
    for sub in sub_files:
        _collect(sub, messages, None, stats)
    if not messages:
        raise InputError("no assistant record with usage")
    rows = list(messages.values())
    total = _sum(rows, weights)
    window_from = min(boundaries) if boundaries else None
    window = _sum([r for r in rows if r["ts"] >= window_from], weights) if window_from else None
    result = {"harness": "claude", "session": session.stem, "compactions": len(boundaries),
              "window_from": window_from, "subagent_files": len(sub_files), "bad_lines": stats["bad_lines"],
              **{key: total[key] for key in FIELDS}, "messages": total["messages"],
              "effective_window": window["effective"] if window else None,
              "effective_session": total["effective"], "window": window,
              "injected_chars": _injected_chars(injected_log, session.stem), "prices_date": prices_date, "weights": weights}
    return result


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Effective token of one session (read-only).")
    parser.add_argument("--harness", choices=("claude", "codex"), required=True)
    parser.add_argument("--session", required=True, help="path of the session transcript")
    parser.add_argument("--prices", help="JSON {date, weights{input, cache_read, cache_write_5m, cache_write_1h, output}}")
    parser.add_argument("--injected-log", help="hook log, one JSON object per line with a 'chars' field")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    try:
        if args.harness != "claude":
            raise InputError("harness codex: reader not built yet (PLAN TK8)")
        weights, date = load_weights(Path(args.prices) if args.prices else None)
        result = measure_claude(Path(args.session), weights, Path(args.injected_log) if args.injected_log else None,
                                prices_date=date)
    except InputError as exc:
        sys.stderr.write(f"measure_tokens: {exc}\n")
        return 2
    if args.json:
        print(json.dumps(result, ensure_ascii=False))
    else:
        for key in ("session", "compactions", "window_from", "messages", "effective_window", "effective_session",
                    "injected_chars", "prices_date"):
            print(f"{key}: {result[key]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
