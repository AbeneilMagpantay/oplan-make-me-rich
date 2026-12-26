"""KP-044, the market watch: waits for something worth waking the coordinator, says it in one line and ends. NOT kernel code.

Ends on: a new row in alarms.jsonl (rule 5: BTC, or five of the coins, moved four of their usual hours within an hour); a new
turn file of the second assistant on record; a day of the week closed for more than an hour while its sheet is missing; the
hourly loop silent for more than two hours while the machine is awake (a lost connection is not silence: the loop then writes
a failed try every few minutes and goes on by itself, and so does this program); the end of the week. It reads files only and
asks nothing of anybody.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import w_client as C  # noqa: E402


def lines(name):
    p = C.BUILD / name
    return p.read_text(encoding="ascii").splitlines() if p.exists() else []


def due(now, last_reading, sheets):
    """The number of the last closed day of the week if its sheet is missing for more than an hour, else 0."""
    day = 24 * C.HOUR_MS
    k = min(7, (now - C.WEEK0_MS) // day)
    closed = C.WEEK0_MS + k * day
    return k if k >= 1 and now - closed > C.HOUR_MS and last_reading >= closed and f"sheet_{k}.md" not in sheets else 0


def dead(now, last_reading, last_failure):
    """The loop itself is gone: for more than two hours it has neither made a reading nor failed at one."""
    return now - max(last_reading, last_failure) > 2.1 * C.HOUR_MS


def main():
    alarms, filed, silent = len(lines("alarms.jsonl")), len(lines("filed.jsonl")), 0
    while True:
        time.sleep(30)
        now = int(time.time() * 1000)
        a, f = lines("alarms.jsonl"), lines("filed.jsonl")
        if len(a) > alarms:
            r = json.loads(a[-1])
            print("ALARM", C.iso(r["at"]), "moves in usual hours:", json.dumps(r["moves_in_usual_hours"]))
            return 0
        if len(f) > filed and json.loads(f[-1])["file"].startswith("gemini_"):
            r = json.loads(f[-1])
            print("FILED", r["file"], "finished", C.iso(r["mtime"]))
            return 0
        filed = len(f)
        state = C.BUILD / "loop_state.json"
        last = json.loads(state.read_text(encoding="ascii"))["last_ok"] if state.exists() else 0
        k = due(now, last, {p.name for p in (C.ROOT / "notes" / "watch").glob("sheet_*.md")})
        if k:
            print(f"DAY {k} is closed and its sheet is missing")
            return 0
        failures = lines("loop_errors.jsonl")
        silent = silent + 1 if dead(now, last, json.loads(failures[-1])["at"] if failures else 0) else 0
        if silent >= 20:
            print("SILENT: the hourly loop has made no reading and no try since", C.iso(last))
            return 2
        if now > C.WEEK1_MS + 10 * 60_000:
            print("the week is over")
            return 0


if __name__ == "__main__":
    sys.exit(main())
