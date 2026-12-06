"""KP-038, generation 10, round 1, stage 1: THE ENGINE CHECK on real DEV rows (differences only).

    .venv\\Scripts\\python.exe -I studies\\kp038\\g10_harness.py

For five fixed rules of the family (generations/gen010/PLAN.md, section 7), spread over the bounds, the positions are
computed on ALL real DEV rows of BTCUSDT (one window from 2020-01-01 00:00, warm from row 0) and fed to two engines:
  the KERNEL'S: omr.pipeline.Market built from the kernel's own frame (omr.datasets.assemble_frame on the study's
                loaded klines and funding) and liquidation ratios (omr.datasets.liquidation_ratios with the mark bars),
                Market.run(W, 1, n - 1): omr.engine.run, the core engine of unit core, cost 7.5 bps per side, band
                0.01, funding as stored, the target at row j = W[j - 1];
  the STUDY'S:  g10_engine.run1 on the study's table (g10_panel), the same targets.
A sixth comparison feeds both the joined account's target series (one fixed rule per scored piece, switching at the
piece boundaries, as the study's account switches picks). Written and printed: ONLY the largest absolute per-row
difference of the net returns (equity[j] / equity[j - 1] - 1) and of the pre-trade returns, whether the rebalance
events and the liquidation flags are identical, the largest differences of the engine inputs (open, funding, ratios)
between the kernel's Market and the study's table, the count of rows compared and (ruling 11, stage 1b) the count of
rebalance events compared. No level, return, Sharpe or other
score of any rule is printed or written. Target: below 1e-9.
Output: studies/kp038/g10_harness_stage1.json.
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

from omr import constants as C  # noqa: E402
from omr import data as DT  # noqa: E402
from omr import datasets as D  # noqa: E402
from omr import pipeline as PL  # noqa: E402

import g10_engine as EN  # noqa: E402
import g10_eval as EV  # noqa: E402
import g10_panel as G  # noqa: E402
import g10_rules as R  # noqa: E402

OUT = HERE / "g10_harness_stage1.json"
TARGET = 1e-9
RULES = (
    {"L": 2, "d": 1, "theta": 0.0, "k": 0.5, "e": 1},
    {"L": 12, "d": -1, "theta": 0.4, "k": 1.0, "e": 3},
    {"L": 48, "d": 1, "theta": 1.0, "k": 1.75, "e": 8},
    {"L": 120, "d": -1, "theta": 1.5, "k": 2.5, "e": 16},
    {"L": 168, "d": 1, "theta": 2.0, "k": 3.0, "e": 24},
)


def pre_returns(pre: np.ndarray, equity: np.ndarray) -> np.ndarray:
    prev = np.r_[1.0, equity[:-1]]
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.where(prev > 0, pre / np.where(prev > 0, prev, 1.0) - 1.0, 0.0)


def compare(run_k, mine) -> dict:
    nk, nm = EN.net_returns(run_k.equity), EN.net_returns(mine["equity"])
    pk, pm = pre_returns(run_k.pre, run_k.equity), pre_returns(mine["pre"], mine["equity"])
    return {"rows_compared": int(len(nk)), "max_abs_diff_net_returns": float(np.max(np.abs(nk - nm))),
            "max_abs_diff_pre_trade_returns": float(np.max(np.abs(pk - pm))),
            "rebalance_events_identical": bool(np.array_equal(run_k.ev_idx, mine["ev_idx"])),
            "rebalance_events_compared": int(len(run_k.ev_idx)),
            "liquidation_flags_identical": bool(run_k.liq_idx == mine["liq_idx"])}


def main() -> int:
    m = EV.memory_kb()
    print(f"memory: physical {m['phys_kb']} KB, commit {m['commit_kb']} KB")
    if not EV.memory_ok(m):
        print("STOP: under the memory floor")
        return 2
    t0 = time.time()
    kl, fu, mk, dropped = G.load_frames(strict=True)
    tb = G.table_from_frames(kl, fu, mk, dropped)
    idx = DT.ns_index(kl.index)
    kl_dev = kl[np.asarray((idx >= G.DEV_START) & (idx <= G.DEV_CUT))]
    frame = D.assemble_frame({"klines": kl_dev, "funding": fu})
    liq = D.liquidation_ratios(kl_dev, mk)
    grid = DT.ns_index(frame.index)
    mkt = PL.Market({G.SYMBOL: frame}, {G.SYMBOL: liq}, grid, [G.SYMBOL])
    n = len(grid)
    inputs = {"rows": int(n), "grid_equal": bool(np.array_equal(grid.asi8, tb.ns)),
              "max_abs_diff_open": float(np.max(np.abs(mkt.op[:, 0] - tb.open))),
              "max_abs_diff_funding": float(np.max(np.abs(mkt.fr[:, 0] - tb.fr))),
              "max_abs_diff_dn": float(np.max(np.abs(mkt.dn[:, 0] - tb.dn))),
              "max_abs_diff_up": float(np.max(np.abs(mkt.up[:, 0] - tb.up)))}
    res = {}
    x = np.log(tb.close)
    for i, rule in enumerate(RULES, 1):
        P = R.positions(x, rule)
        run_k = mkt.run(P.reshape(-1, 1), 1, n - 1)
        mine = EN.run1(tb.open[1:], tb.fr[1:], tb.dn[1:], tb.up[1:], P[:-1])
        res[f"rule{i}"] = dict(compare(run_k, mine), rule=rule)
        del P, run_k, mine
    cyc = [RULES[(j - 2) % len(RULES)] for j in G.SCORED]
    Pj = EV.oos_positions(tb, cyc)
    lo, hi = G.scored_rows()
    run_k = mkt.run(Pj.reshape(-1, 1), lo, hi)
    mine = EN.run1(tb.open[lo:hi + 1], tb.fr[lo:hi + 1], tb.dn[lo:hi + 1], tb.up[lo:hi + 1], Pj[lo - 1:hi])
    res["joined_account_rules_cycled_by_piece"] = compare(run_k, mine)
    del Pj, run_k, mine
    worst = max(max(v["max_abs_diff_net_returns"], v["max_abs_diff_pre_trade_returns"]) for v in res.values())
    ok = (worst < TARGET and all(v["rebalance_events_identical"] and v["liquidation_flags_identical"]
                                 for v in res.values()) and inputs["grid_equal"]
          and max(inputs[k] for k in inputs if k.startswith("max_abs")) == 0.0)
    out = {"what": "KP-038 stage 1 engine check: the study's array engine against the kernel's core engine on every "
                   "real DEV row of BTCUSDT (differences and counts only)",
           "kernel_call": "omr.pipeline.Market({BTCUSDT: omr.datasets.assemble_frame({klines, funding})}, "
                          "{BTCUSDT: omr.datasets.liquidation_ratios(klines, mark)}, grid, [BTCUSDT]).run(W, s, e) "
                          "-> omr.engine.run(cost_rate=omr.constants.COST_RATE)",
           "cost_rate": C.COST_RATE, "band": C.REBALANCE_BAND, "target": TARGET, "inputs": inputs, "comparisons": res,
           "stage": "1c (re-run after arm B3 was coded; the engine check's code unchanged since stage 1b, which added "
                    "the count of rebalance events compared, ruling 11)",
           "rows_compared_total": int(sum(v["rows_compared"] for v in res.values())),
           "rebalance_events_compared_total": int(sum(v["rebalance_events_compared"] for v in res.values())),
           "largest_abs_difference": worst, "pass": bool(ok), "rows_dropped_at_cut": dropped,
           "kernel_combined": json.loads((ROOT / "kernel.lock").read_text(encoding="ascii"))["combined"],
           "files_sha256": EV.study_hashes(), "versions": EV.versions(), "seconds": round(time.time() - t0, 1),
           "at": EV.now_utc()}
    del tb, kl, fu, mk, frame, liq, mkt
    OUT.write_text(json.dumps(out, indent=1, sort_keys=True) + "\n", encoding="ascii", newline="\n")
    print(json.dumps({"inputs": inputs, "comparisons": res, "largest_abs_difference": worst,
                      "rows_compared_total": out["rows_compared_total"],
                      "rebalance_events_compared_total": out["rebalance_events_compared_total"], "pass": out["pass"]},
                     indent=1, sort_keys=True))
    print(f"engine check {'PASS' if ok else 'FAIL'}; wrote {OUT.name} in {out['seconds']} s")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
