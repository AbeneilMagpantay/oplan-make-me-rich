"""KP-044 rule 9, generation 14, round 1: COUNTS ONLY on the real DEV rows (stage 1). NOT kernel code.

    python -I studies/kp044_dev/g14_counts.py

How often each pattern fires, on which side, in how many hours, how much its book holds; and how many events the control has.
No return after a decision and no result of any position is computed or shown. Writes g14_counts.json.
"""
from __future__ import annotations

import ctypes
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import g14_book as B  # noqa: E402  (puts the kernel and generation 12's files on the path)
import g12_eval as EV  # noqa: E402
import g12_panel as G  # noqa: E402
from omr import constants as C  # noqa: E402


def peak_mb():
    """The most memory this process has had committed, in MB (Windows)."""
    class Counters(ctypes.Structure):
        _fields_ = [("cb", ctypes.c_ulong), ("faults", ctypes.c_ulong)] + [(n, ctypes.c_size_t) for n in (
            "peak_set", "set", "a", "b", "c", "d", "commit", "peak_commit")]
    x = Counters()
    x.cb = ctypes.sizeof(x)
    f = ctypes.windll.psapi.GetProcessMemoryInfo
    f.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_ulong]
    ctypes.windll.kernel32.GetCurrentProcess.restype = ctypes.c_void_p
    return round(x.peak_commit / 2**20) if f(ctypes.windll.kernel32.GetCurrentProcess(), ctypes.byref(x), x.cb) else None


def main():
    if not EV.memory_ok(EV.memory_kb(), light=True):
        sys.exit(f"too little memory free now: {EV.memory_kb()}")
    st = G.build_store("T", strict=True)
    span = G.t_span_start(st)
    out = {"names_in_the_panel": len(st.raw), "rows_after_the_cut": sum(st.dropped.values()), "arena_starts": str(span)[:10],
           "floor": round(EV.floor_for(EV.span_days(span)), 3)}
    for run, sp in B.RUNS.items():
        W, _, g, det = B.build(st, run)
        lo = int(g.get_loc(G.T(span)))
        s, w = det["side"][lo:], W[lo:]
        year = g.year.to_numpy()[lo:]
        wc, _, _, dc = B.build(st, sp["control"])
        ctl, full = dc["side"][lo:], int((np.abs(wc[lo:]).sum(axis=1) > 1 - 1e-9).sum())
        gross = np.abs(w).sum(axis=1)
        fired, step = (s != 0).any(axis=1), np.abs(np.diff(w, axis=0, prepend=0.0)).max(axis=1)
        out[run] = {"events": int((s != 0).sum()), "long": int((s > 0).sum()), "short": int((s < 0).sum()),
                    "cases": int(fired.sum()), "cases_of_one_coin": int(((s != 0).sum(axis=1) == 1).sum()),
                    "most_events_in_one_hour": int((s != 0).sum(axis=1).max()),
                    "events_by_year": {str(y): int((s[year == y] != 0).sum()) for y in np.unique(year)},
                    "hours_with_a_position": int((gross > 0).sum()), "hours": len(w), "hours_at_the_cap": int((gross > 1 - 1e-9).sum()),
                    "cases_not_traded": int((fired & (step <= C.REBALANCE_BAND)).sum()), "of_these_nothing_changes": int((fired & (step <= 1e-12)).sum()),
                    "average_gross": round(float(gross.mean()), 4), "average_net": round(float(w.sum(axis=1).mean()), 4),
                    "entries_from_flat": len(EV.entry_rows(W, lo, len(W) - 1)), "events_of_its_control": int((ctl != 0).sum()),
                    "hours_with_a_position_of_its_control": int((np.abs(wc[lo:]).sum(axis=1) > 0).sum()), "hours_at_the_cap_of_its_control": full}
        print(run, json.dumps(out[run]), flush=True)
    (HERE / "g14_counts.json").write_text(json.dumps(out, indent=1) + "\n", encoding="ascii", newline="\n")
    print(json.dumps({k: v for k, v in out.items() if not isinstance(v, dict)}), "most memory committed:", peak_mb(), "MB")


if __name__ == "__main__":
    main()
