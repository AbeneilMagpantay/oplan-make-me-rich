"""KP-042, generation 13, round 1, stage 1: THE ENGINE CHECK on real DEV rows (differences only).

    .venv\\Scripts\\python.exe -I studies\\kp042\\g13_harness.py

COPIED from studies/kp040/g12_harness.py (not imported). CHANGED: arena T's patterns run over the names in play with
BTCUSDT among them (this round's cross-section), and four patterns with the form of the round's books are new (T-D to
T-G; the last two in stage 1b).
The study's way of calling the kernel's engine (g13_eval.run_engine: omr.engine.run_block_u over grid rows DEV start ..
DEV end on the study's engine arrays, the target at row j being W[j - 1], at the arena's cost: 12.5 bps per side in
arena T, 7.5 bps in arena E) against a SECOND, INDEPENDENT computation of the same book's per-row returns
(g13_eval.indep_engine: units and cash), for fixed weight series that are NOT hypotheses of the study and read no price:
  T-A  +1/k on every name in play (k = their number, at least 10)
  T-B  the names in play in name order, +1/k and -1/k alternating by position, the whole sign flipped every 24 rows
  T-C  ((column + floor(row / 6)) mod 3 - 1) / k on every name in play (+1/k, 0, -1/k rotating every 6 rows)
  T-D  P1's form: at each of P1's weekly decision rows +0.5/q on q = floor(k / 5) names and -0.5/q on the next q, taken
       from the name order at a place that moves on every week, held to the next decision, a name that leaves play at 0
  T-E  P2's form: at each month end every name in play at + or - 0.45 x (0.5, 1 or 1.5) / k by its place and the month's
       number, held to the next month end
  T-F  G1's form: in blocks of 240 rows, 20 pairs of the names in play picked by place, +1/40 and -1/40, each on for
       part of the time by the row's number, legs added up, nothing in a block's last row or where a leg is not in play
  T-G  G2's form: every name in play at +1, 0 or -1 over their number, its side set by its place and the day's number
  E-A  ETHUSDT +0.5, BTCUSDT -0.5 where both are tradable
  E-B  the same, the sign flipped every 24 rows
  E-C  ETHUSDT +1 for 12 rows, then BTCUSDT -1 for 12 rows, and so on (where tradable)
Also: the study's arena-T in-play mask against the kernel's omr.universe.inplay_matrix (equality).
Written and printed: ONLY the largest absolute per-row difference of the net returns and of the pre-trade returns,
whether the rebalance events and liquidation flags are identical, the rows and rebalance events compared. No level,
return, Sharpe or other score is printed or written. Target: below 1e-9.
Output: studies/kp042/g13_harness_stage1.json.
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

from omr import universe as U  # noqa: E402

import g13_eval as EV  # noqa: E402
import g13_panel as G  # noqa: E402
import g13_signals as SG  # noqa: E402

OUT = HERE / "g13_harness_stage1.json"
TARGET = EV.ENGINE_TOL


def t_patterns(inplay: np.ndarray, grid, unit_known: np.ndarray) -> dict:
    Tn, K = inplay.shape
    k = inplay.sum(axis=1)
    ok = k >= G.MIN_CS
    inv = np.where(ok, 1.0 / np.maximum(k, 1), 0.0)
    rows = np.arange(Tn)
    A = np.where(inplay, inv[:, None], 0.0)
    pos = np.cumsum(inplay, axis=1) - 1                        # position of each name in name order at the row
    sgn_row = np.where((rows // 24) % 2 == 0, 1.0, -1.0)
    B = np.where(inplay, np.where(pos % 2 == 0, 1.0, -1.0) * sgn_row[:, None] * inv[:, None], 0.0)
    cols = np.arange(K)
    Cw = np.where(inplay, (((cols[None, :] + (rows[:, None] // 6)) % 3) - 1.0) * inv[:, None], 0.0)
    dw = SG.week_rows(grid, unit_known, 7)
    td = np.zeros((len(dw), K))
    for n, t in enumerate(dw):
        c = np.nonzero(inplay[t])[0]
        q = len(c) // 5
        if len(c) >= G.MIN_CS:
            place = (np.arange(2 * q) + n) % len(c)
            td[n, c[place[:q]]], td[n, c[place[q:]]] = 0.5 / q, -0.5 / q
    dm, _ = SG.month_rows(grid, unit_known, "month", "month")
    te = np.zeros((len(dm), K))
    for n, t in enumerate(dm):
        c = np.nonzero(inplay[t])[0]
        if len(c) >= G.MIN_CS:
            i = np.arange(len(c)) + n
            te[n, c] = np.where(i % 2 == 0, 1.0, -1.0) * 0.45 * (0.5 + 0.5 * (i % 3)) / len(c)
    tf, start = np.zeros((Tn, K)), int(np.argmax(unit_known)) + 1
    for t0 in range(start, Tn, 240):
        c = np.nonzero(inplay[t0])[0]
        h = np.arange(t0, min(t0 + 240, Tn))
        for n in range(20):
            i, j = c[n % len(c)], c[(n + 3 + n // len(c)) % len(c)]
            on = h[((h - t0 + 13 * n) % 61 < 37) & (h - t0 < 239) & inplay[h, i] & inplay[h, j]]
            tf[on, i] += 1.0 / 40.0
            tf[on, j] -= 1.0 / 40.0
    turn = (np.maximum(pos, 0) * 2 + ((rows + 1) // 24)[:, None]) % 7
    tg = np.where(inplay, np.where(turn < 2, 1.0, np.where((turn == 3) | (turn == 4), -1.0, 0.0)) * inv[:, None], 0.0)
    return {"T-A": A, "T-B": B, "T-C": Cw, "T-D": SG.hold(td, dw, SG.HOLD_TO_NEXT, inplay, False),
            "T-E": SG.hold(te, dm, SG.HOLD_TO_NEXT, inplay, False), "T-F": tf, "T-G": tg}


def e_patterns(alive: np.ndarray, jb: int, je: int) -> dict:
    Tn, K = alive.shape
    rows = np.arange(Tn)
    both = alive[:, jb] & alive[:, je]
    A = np.zeros((Tn, K))
    A[both, je], A[both, jb] = 0.5, -0.5
    s = np.where((rows // 24) % 2 == 0, 1.0, -1.0)
    B = A * s[:, None]
    Cw = np.zeros((Tn, K))
    first = (rows // 12) % 2 == 0
    Cw[first & alive[:, je], je] = 1.0
    Cw[~first & alive[:, jb], jb] = -1.0
    return {"E-A": A, "E-B": B, "E-C": Cw}


def compare_all(pan, pats: dict, cost: float) -> dict:
    g = pan.grid
    s, e = int(g.get_loc(G.DEV_START)), int(g.get_loc(G.DEV_CUT))
    eng = dict(pan.engine())
    eng["index"] = g
    out = {}
    for name, W in pats.items():
        run_k = EV.run_engine(W, eng, s, e, cost)
        mine = EV.indep_engine(W, eng, s, e, cost)
        out[name] = EV.engine_compare(run_k, mine)
        del run_k, mine
    return out


def main() -> int:
    m = EV.memory_kb()
    print(f"memory: physical {m['phys_kb']} KB, commit {m['commit_kb']} KB")
    if not EV.memory_ok(m):
        print("STOP: under the heavy-step memory floor")
        return 2
    t0 = time.time()
    sT = G.build_store("T", strict=True, log=print)
    mem = G.membership(sT)
    pan = G.Panel(sT, G.arena_symbols(sT, mem))
    ms = G.arena_masks(sT, pan, mem)
    kin, _ = U.inplay_matrix(mem, "top30", pan.ns, pan.symbols, pan.tradable)
    inplay_equal = bool(np.array_equal(kin, ms["inplay"]))
    resT = compare_all(pan, t_patterns(ms["inplay"], pan.grid, ms["unit_known"]), EV.COST["T"])
    nT = len(pan.symbols)
    del pan, ms, sT, kin
    sE = G.build_store("E", strict=True, log=print)
    panE = G.Panel(sE, G.arena_symbols(sE))
    mE = G.arena_masks(sE, panE)
    resE = compare_all(panE, e_patterns(mE["alive"], panE.col[G.BTC], panE.col[G.ETH]), EV.COST["E"])
    res = dict(resT, **resE)
    worst = max(max(v["max_abs_diff_net_returns"], v["max_abs_diff_pre_trade_returns"]) for v in res.values())
    ok = (worst < TARGET and inplay_equal and all(v["rebalance_events_identical"] and v["liquidation_flags_identical"]
                                                  for v in res.values()))
    out = {"what": "KP-042 stage 1 engine check: the study's call of the kernel's universe engine against an "
                   "independent units-and-cash computation of the same book, on every real DEV row (differences and "
                   "counts only)",
           "kernel_call": "g13_eval.run_engine -> omr.engine.run_block_u(op, cl, av, dn, up, fr, W[s-1:e], cost_rate) "
                          "over grid rows s = DEV start .. e = DEV end, on g13_panel.Panel.engine() arrays",
           "costs": {"T": EV.COST["T"], "E": EV.COST["E"]}, "target": TARGET, "panel_names_T": nT,
           "inplay_mask_equal_to_kernel_inplay_matrix": inplay_equal, "comparisons": res,
           "rows_compared_total": int(sum(v["rows_compared"] for v in res.values())),
           "rebalance_events_compared_total": int(sum(v["rebalance_events_compared"] for v in res.values())),
           "largest_abs_difference": worst, "pass": bool(ok),
           "kernel_combined": json.loads((ROOT / "kernel.lock").read_text(encoding="ascii"))["combined"],
           "files_sha256": EV.study_hashes(), "versions": EV.versions(), "seconds": round(time.time() - t0, 1),
           "at": EV.now_utc(), "stage": "1b"}
    OUT.write_text(json.dumps(out, indent=1, sort_keys=True) + "\n", encoding="ascii", newline="\n")
    print(json.dumps({"comparisons": res, "inplay_equal": inplay_equal, "largest_abs_difference": worst,
                      "rows_compared_total": out["rows_compared_total"],
                      "rebalance_events_compared_total": out["rebalance_events_compared_total"], "pass": ok},
                     indent=1, sort_keys=True))
    print(f"engine check {'PASS' if ok else 'FAIL'}; wrote {OUT.name} in {out['seconds']} s")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
