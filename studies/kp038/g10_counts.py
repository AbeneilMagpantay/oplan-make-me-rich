"""KP-038, generation 10, round 1, stage 1: COUNTS ONLY on the real DEV rows of BTCUSDT.

    .venv\\Scripts\\python.exe -I studies\\kp038\\g10_counts.py

Reads BTCUSDT klines, funding and mark bars through the study's loader (the kernel's load_raw(..., upto="dev_end"),
then the study's own cut at 2022-06-30 23:00, strict: a later row would raise). Computes and writes ONLY counts and
times: rows on DEV, the first and last row times, repeated and missing hours, gap rows, the 20 pieces' boundaries as
dates, funding rows per piece and by hour of day, funding intervals, rows without a mark bar, rows dropped at the
cut. No price, return, rate or signal is computed for viewing, printed or written. Builds the study's table once to
show that it builds (it refuses an incomplete grid); nothing of it is printed.
Output: studies/kp038/g10_counts_stage1.json.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for p in (str(ROOT), str(HERE)):
    if p not in sys.path:
        sys.path.insert(0, p)

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from omr import data as DT  # noqa: E402

import g10_eval as EV  # noqa: E402
import g10_panel as G  # noqa: E402

OUT = HERE / "g10_counts_stage1.json"


def ts(ns) -> str:
    return str(pd.Timestamp(int(ns), tz="UTC"))


def main() -> int:
    m = EV.memory_kb()
    print(f"memory: physical {m['phys_kb']} KB, commit {m['commit_kb']} KB")
    if not EV.memory_ok(m):
        print("STOP: under the memory floor")
        return 2
    t0 = time.time()
    kl, fu, mk, dropped = G.load_frames(strict=True)
    idx = DT.ns_index(kl.index)
    dev = np.asarray((idx >= G.DEV_START) & (idx <= G.DEV_CUT))
    di = idx[dev]
    grid = G.dev_grid()
    out = {"what": "KP-038 stage 1 counts on the real DEV rows of BTCUSDT (counts and times only)",
           "stage": "1c (re-run after arm B3 was coded; the counting code is unchanged since stage 1)",
           "symbol": G.SYMBOL, "rows_dropped_at_cut": dropped,
           "klines": {"rows_stored_up_to_dev_end": int(len(idx)), "first_stored_row": str(idx[0]),
                      "rows_on_dev": int(dev.sum()), "rows_expected_on_dev": G.N_DEV,
                      "first_dev_row": str(di[0]), "last_dev_row": str(di[-1]),
                      "repeated_hours_on_dev": int(di.duplicated().sum()),
                      "missing_hours_on_dev": int(len(grid.difference(di))),
                      "rows_after_dev_end": int((idx > G.DEV_CUT).sum()),
                      "gap_rows_on_dev": int(kl["is_gap"].to_numpy(dtype=bool)[dev].sum())}}
    tb = G.table_from_frames(kl, fu, mk, dropped)
    gaps = np.asarray(tb.is_gap, dtype=bool)
    fund = np.asarray(tb.is_fund, dtype=bool)
    fidx = DT.ns_index(fu.index).floor("h")
    fdev = np.asarray((fidx >= G.DEV_START) & (fidx <= G.DEV_CUT))
    no_mark = 0
    if mk is not None:
        mi = DT.ns_index(mk.index)
        no_mark = int(len(grid.difference(mi[(mi >= G.DEV_START) & (mi <= G.DEV_CUT)])))
    out["funding"] = {"settlements_stored_up_to_dev_end": int(len(fu)),
                      "settlements_visible_on_dev": int(fdev.sum()), "rows_with_a_settlement_on_dev": int(fund.sum()),
                      "rows_with_a_settlement_by_hour": {str(h): int((fund & (tb.hour == h)).sum()) for h in range(24)
                                                         if int((fund & (tb.hour == h)).sum())},
                      "interval_hours_on_dev": {str(k): int(v) for k, v in
                                                pd.Series(fu["interval_hours"].to_numpy()[fdev]).value_counts()
                                                .sort_index().items()},
                      "settlements_more_than_60s_off_the_hour_on_dev": int((np.abs(fu["offset_ms"].to_numpy()[fdev])
                                                                            > 60_000).sum())
                      if "offset_ms" in fu else None}
    out["mark"] = {"dev_rows_without_a_mark_bar": no_mark}
    t = tb.times()
    pieces = []
    for i in range(1, G.N_PIECES + 1):
        s, e = G.piece_bounds(i)
        pieces.append({"piece": i, "rows": [s, e - 1], "first_row": str(t[s]), "last_row": str(t[e - 1]),
                       "days": int((e - s) // 24), "funding_rows": int(fund[s:e].sum()), "gap_rows": int(gaps[s:e].sum()),
                       "role": "learning only" if i == 1 else ("scored only" if i == G.N_PIECES else
                                                               "scored, then learning for the next")})
    lo, hi = G.scored_rows()
    out["pieces"] = pieces
    out["warm_up"] = {"rows": [0, G.WARM - 1], "first_row": str(t[0]), "last_row": str(t[G.WARM - 1]),
                      "funding_rows": int(fund[:G.WARM].sum()), "gap_rows": int(gaps[:G.WARM].sum())}
    out["unused_tail"] = {"rows": [G.WARM + G.N_PIECES * G.PIECE, G.N_DEV - 1],
                          "first_row": str(t[G.WARM + G.N_PIECES * G.PIECE]), "last_row": str(t[G.N_DEV - 1]),
                          "n_rows": int(G.N_DEV - G.WARM - G.N_PIECES * G.PIECE)}
    out["scored_account"] = {"rows": [lo, hi], "first_row": str(t[lo]), "last_row": str(t[hi]),
                             "n_rows": int(hi - lo + 1), "days": int((hi - lo + 1) // 24),
                             "days_by_year": {str(y): int(((t[lo:hi + 1].year == y).sum()) // 24)
                                              for y in (2020, 2021, 2022)}}
    out["table_builds"] = True
    out["files_sha256"] = EV.study_hashes()
    out["versions"] = EV.versions()
    out["seconds"] = round(time.time() - t0, 1)
    out["at"] = EV.now_utc()
    del tb, kl, fu, mk
    OUT.write_text(json.dumps(out, indent=1, sort_keys=True) + "\n", encoding="ascii", newline="\n")
    print(json.dumps({k: out[k] for k in ("rows_dropped_at_cut", "klines", "funding", "mark", "warm_up", "unused_tail",
                                          "scored_account")}, indent=1, sort_keys=True))
    for pc in pieces:
        print(f"piece {pc['piece']:2d}: {pc['first_row']} .. {pc['last_row']}  funding rows {pc['funding_rows']}  "
              f"gap rows {pc['gap_rows']}  ({pc['role']})")
    print(f"wrote {OUT.name} in {out['seconds']} s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
