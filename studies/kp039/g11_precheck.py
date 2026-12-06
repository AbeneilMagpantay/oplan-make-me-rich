"""KP-039, generation 11, round 1, stage 1c: TWO PRE-CHECKS on real DEV rows (differences and counts only).

    .venv\\Scripts\\python.exe -I studies\\kp039\\g11_precheck.py

Asked by the independent reading before the freeze, so that the single reading cannot be wasted by a void and so that
the engine check proves what it says. No existing file is changed; nothing here computes a score, a return of a book
or a return of any traded coin. Output: studies/kp039/g11_precheck_stage1.json.

CHECK A, the engine path against the kernel's OWN data path:
  A1  the kernel's own in-play matrix of unit top30 on DEV (omr.upipeline.load_udata("dev_end"), Blocked(ud, "top30")
      .inplay(): the kernel's loader, membership, usable and freshness) against the study's arena-T masks (g11_panel:
      the in-play matrix, the alts, and BTCUSDT's column of `alive`), matched by symbol and timestamp: cells compared,
      cells that differ.
  A2  the three fixed weight patterns of arena T (g11_harness.t_patterns; none is a hypothesis, none reads a price) run
      by the kernel's own Blocked.run(W, s, e) (its block-by-block engine on its own engine columns) against
      g11_eval.run_engine on the study's arrays, matched by symbol and timestamp; and the three of arena E
      (g11_harness.e_patterns) run by the kernel's unit-core path (omr.datasets.load_frame and load_liqs under
      "dev_end", omr.pipeline.Market(...).run(W, s, e)) against g11_eval.run_engine: the largest absolute difference
      of the per-row net returns and of the pre-trade returns, the rows compared, whether the rebalance events and the
      liquidation flags are identical. Never a level.
CHECK B, the masks at the truncation cuts: for every cut row the registered truncation test will use (the first and
  last row of every DEV month, the 300 random rows of the registered seed, the rows at which each of the five
  hypotheses' default books enters from flat, found from BTCUSDT's own bars and the masks only), the store is cut at
  that row exactly as g11_eval.truncation_test cuts it (Store.cut), the kernel's membership and the masks are rebuilt,
  and the masks a book reads (alts, alive, in play, the unit's known rows; the usable and fresh flags of the cut
  panel's names) on the rows up to the cut must equal the full store's, by name. Also, for this check only, 22:00 and
  23:00 UTC of the last day of every DEV month (reported apart). H2's entries are found from an indicator book (every
  selected name), not from its fifths, since its fifths need the alts' returns (a stated approximation).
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

from omr import constants as C  # noqa: E402
from omr import datasets as D  # noqa: E402
from omr import pipeline as PL  # noqa: E402
from omr import upipeline as UP  # noqa: E402

import g11_eval as EV  # noqa: E402
import g11_harness as HN  # noqa: E402
import g11_panel as G  # noqa: E402
import g11_signals as SG  # noqa: E402

OUT = HERE / "g11_precheck_stage1.json"
TOL = EV.ENGINE_TOL


def masked_names(names: list) -> dict:
    return {s: f"N{k + 1:02d}" for k, s in enumerate(sorted(names))}


def compare_runs(run_k, nk_equity, nk_pre, ev_k, liq_k, run_m) -> dict:
    nk, nm = EV.net_returns(nk_equity), EV.net_returns(run_m.equity)
    pk, pm = EV.pre_returns(nk_pre, nk_equity), EV.pre_returns(run_m.pre, run_m.equity)
    return {"rows_compared": int(len(nk)), "max_abs_diff_net_returns": float(np.max(np.abs(nk - nm))),
            "max_abs_diff_pre_trade_returns": float(np.max(np.abs(pk - pm))),
            "rebalance_events_identical": bool(np.array_equal(np.asarray(ev_k), np.asarray(run_m.ev_idx))),
            "rebalance_events_compared": int(len(ev_k)), "liquidation_flags_identical": bool(liq_k == run_m.liq_idx)}


# ---------------------------------------------------------------- check A
def check_a(sT, sE, log) -> dict:
    out = {}
    mem = G.membership(sT)
    syms = G.arena_symbols(sT, mem)
    pan = G.Panel(sT, syms)
    ms = G.arena_masks(sT, pan, mem)
    ud = UP.load_udata("dev_end", fields={"close"}, log=log)
    fp = UP.Blocked(ud, "top30", fields={"close"})
    kin = fp.inplay()
    off = int(pan.grid.get_loc(fp.grid[0]))
    if not pan.grid[off:].equals(fp.grid):
        raise SystemExit("the kernel's grid is not a tail of the study's grid")
    ks, ms_ = list(fp.symbols), list(pan.symbols)
    allnames = sorted(set(ks) | set(ms_))
    jb = fp.col.get(G.BTC)
    uk = np.zeros(len(fp.grid), dtype=bool)
    if jb is not None:
        uk = kin.any(axis=1)
    cells = {"inplay": [0, 0], "alts": [0, 0], "btc_alive_on_unit_rows": [0, 0]}
    first = None
    for s in allnames:
        k = kin[:, fp.col[s]] if s in fp.col else np.zeros(len(fp.grid), dtype=bool)
        m_in = ms["inplay"][off:, pan.col[s]] if s in pan.col else np.zeros(len(fp.grid), dtype=bool)
        m_alt = ms["alts"][off:, pan.col[s]] if s in pan.col else np.zeros(len(fp.grid), dtype=bool)
        k_alt = k if s != G.BTC else np.zeros_like(k)
        for name, a, b in (("inplay", k, m_in), ("alts", k_alt, m_alt)):
            d = int(np.sum(a != b))
            cells[name][0] += len(a)
            cells[name][1] += d
            if d and first is None:
                first = {"mask": name, "row": str(fp.grid[int(np.nonzero(a != b)[0][0])]), "name": s}
        if s == G.BTC:
            a = ms["alive"][off:, pan.col[s]][uk]
            b = k[uk]
            cells["btc_alive_on_unit_rows"][0] += int(len(a))
            cells["btc_alive_on_unit_rows"][1] += int(np.sum(a != b))
    mk = masked_names(allnames)
    out["A1"] = {"kernel_call": "omr.upipeline.Blocked(omr.upipeline.load_udata('dev_end'), 'top30').inplay()",
                 "rows": int(len(fp.grid)), "first_row": str(fp.grid[0]), "last_row": str(fp.grid[-1]),
                 "kernel_symbols": len(ks), "study_symbols": len(ms_),
                 "symbols_only_kernel": [mk[x] for x in sorted(set(ks) - set(ms_))],
                 "symbols_only_study": [mk[x] for x in sorted(set(ms_) - set(ks))],
                 "cells_compared": {k_: v[0] for k_, v in cells.items()},
                 "cells_differing": {k_: v[1] for k_, v in cells.items()},
                 "first_difference": None if first is None else dict(first, name=mk[first["name"]]),
                 "pass": all(v[1] == 0 for v in cells.values()) and set(ks) == set(ms_)}
    # A2, arena T: the kernel's Blocked.run against the study's run_engine on the same weights
    pats = HN.t_patterns(ms["alts"])
    g = pan.grid
    s_m, e_m = int(g.get_loc(G.DEV_START)), int(g.get_loc(G.DEV_CUT))
    s_k, e_k = fp.pos(C.DEV_START), fp.pos(C.DEV_END)
    eng = dict(pan.engine())
    eng["index"] = g
    resT = {}
    for name, W0 in pats.items():
        W = UP.uweights(W0)                              # the kernel's weight rule, given to both paths alike
        Wk = np.zeros((len(fp.grid), len(ks)))
        for s, j in fp.col.items():
            if s in pan.col:
                Wk[:, j] = W[off:, pan.col[s]]
        run_k = fp.run(Wk, s_k, e_k)
        run_m = EV.run_engine(W, eng, s_m, e_m, EV.COST["T"])
        resT[name] = compare_runs(run_k, run_k.equity, run_k.pre, run_k.ev_idx, run_k.liq_idx, run_m)
        resT[name]["timestamps_equal"] = bool(run_k.index.equals(run_m.index))
        del run_k, run_m
    del fp, ud, kin
    # A2, arena E: the kernel's unit-core path (Market on load_frame / load_liqs) against run_engine
    panE = G.Panel(sE, G.arena_symbols(sE))
    mE = G.arena_masks(sE, panE)
    patsE = HN.e_patterns(mE["alive"], panE.col[G.BTC], panE.col[G.ETH])
    syms_e = list(panE.symbols)
    frames = {s: D.load_frame(s, (), upto="dev_end") for s in syms_e}
    liqs = D.load_liqs(syms_e, upto="dev_end")
    gk = PL.core_grid(frames, syms_e)
    mkt = PL.Market(frames, liqs, gk, syms_e)
    gE = panE.grid
    offE = int(gE.get_loc(gk[0]))
    if not gE[offE:].equals(pd.DatetimeIndex(gk).as_unit("ns")):
        raise SystemExit("the kernel's core grid is not a tail of the study's grid")
    sE_m, eE_m = int(gE.get_loc(G.DEV_START)), int(gE.get_loc(G.DEV_CUT))
    sE_k, eE_k = mkt.pos(C.DEV_START), mkt.pos(C.DEV_END)
    engE = dict(panE.engine())
    engE["index"] = gE
    resE = {}
    for name, W0 in patsE.items():
        W = UP.uweights(W0)
        run_k = mkt.run(np.ascontiguousarray(W[offE:]), sE_k, eE_k)
        run_m = EV.run_engine(W, engE, sE_m, eE_m, EV.COST["E"])
        resE[name] = compare_runs(run_k, run_k.equity, run_k.pre, run_k.ev_idx, run_k.liq_idx, run_m)
        resE[name]["timestamps_equal"] = bool(pd.DatetimeIndex(run_k.index).equals(run_m.index))
    res = dict(resT, **resE)
    worst = max(max(v["max_abs_diff_net_returns"], v["max_abs_diff_pre_trade_returns"]) for v in res.values())
    out["A2"] = {"kernel_call_T": "Blocked.run(W, s, e) (omr.upipeline; block by block, its own engine columns, "
                                  "cost C.UNIVERSE_COST_RATE)",
                 "kernel_call_E": "omr.pipeline.Market({s: omr.datasets.load_frame(s, (), upto='dev_end')}, "
                                  "omr.datasets.load_liqs(symbols, upto='dev_end'), core_grid, symbols).run(W, s, e) "
                                  "(omr.engine.run, cost C.COST_RATE)",
                 "comparisons": res, "largest_abs_difference": worst,
                 "rows_compared_total": int(sum(v["rows_compared"] for v in res.values())),
                 "rebalance_events_compared_total": int(sum(v["rebalance_events_compared"] for v in res.values())),
                 "pass": bool(worst < TOL and all(v["rebalance_events_identical"] and v["liquidation_flags_identical"]
                                                  and v["timestamps_equal"] for v in res.values()))}
    return out


# ---------------------------------------------------------------- check B
def masks_of(store):
    mem = G.membership(store) if store.arena == "T" else None
    syms = G.arena_symbols(store, mem)
    pan = G.Panel(store, syms)
    ms = G.arena_masks(store, pan, mem)
    return {"symbols": list(pan.symbols), "col": dict(pan.col), "alts": ms["alts"], "alive": ms["alive"],
            "inplay": ms["inplay"], "unit_known": ms["unit_known"], "usable": pan.usable, "fresh": pan.fresh,
            "grid": pan.grid}


def entries_from_btc(store, full: dict) -> dict:
    """The rows at which each default book of the store's arena enters from flat, from BTC's own bars and the masks
    only (indicator targets on every selected name; the hold and the timer as registered)."""
    g = full["grid"]
    s, e = int(g.get_loc(G.DEV_START)), int(g.get_loc(G.DEV_CUT))
    pb = G.Panel(store, [G.BTC])
    close = pb.close()[:, 0]
    out = {}
    alive, alts = full["alive"], full["alts"]
    if store.arena == "T":
        x = SG.logret(close[:, None])[:, 0]
        for h in ("H1", "H2"):
            p = SG.params_for(h, "default")
            fire, _ = SG.triggers(x, p["k"], p["W"])
            rows = np.nonzero(fire)[0]
            sel = alts if h == "H1" else alts & G.window_clean(full["usable"], p["W"] + 1)
            tg = np.zeros((len(rows), alive.shape[1]))
            for n, t in enumerate(rows):
                if sel[t].sum() >= SG.MIN_CS:
                    tg[n, sel[t]] = 1.0
            W = SG.hold(tg, rows, p["H"], alive, False)
            out[h] = EV.entry_rows(W, s, e)
        p = SG.params_for("G2", "default")
        sig = SG.k_imbalance(pb.field("taker_buy_volume")[:, 0], pb.field("volume")[:, 0], p["K"])
        d, _ = SG.timer(sig, p["tau"], p["H"], p["K"] - 1)
        held = (d != 0) & (alts.sum(axis=1) >= SG.MIN_CS)
        out["G2"] = EV.entry_rows(held[:, None].astype(float), s, e)
    else:
        jb, je = full["col"][G.BTC], full["col"][G.ETH]
        x = SG.logret(close[:, None])[:, 0]
        p = SG.params_for("H3", "default")
        fire, _ = SG.triggers(x, p["k"], p["W"])
        rows = np.nonzero(fire)[0]
        tg = np.zeros((len(rows), alive.shape[1]))
        for n, t in enumerate(rows):
            if alive[t, jb] and alive[t, je]:
                tg[n, jb] = tg[n, je] = 1.0
        out["H3"] = EV.entry_rows(SG.hold(tg, rows, p["H"], alive, True), s, e)
        p = SG.params_for("G1", "default")
        d, _ = SG.timer(SG.k_return(close, p["K"]), p["tau"], p["H"], p["K"])
        held = (d != 0) & alive[:, jb] & alive[:, je]
        out["G1"] = EV.entry_rows(held[:, None].astype(float), s, e)
    return out


def check_cuts(store, full: dict, cuts: list, mk: dict) -> dict:
    g = full["grid"]
    n_cells, n_diff, first, per_mask = 0, 0, None, {}
    for c in cuts:
        st = store.cut(g[c])
        m = masks_of(st)
        if not (m["grid"][0] == g[0] and len(m["grid"]) == c + 1):
            n_diff += 1
            first = first or {"cut": str(g[c]), "mask": "grid", "name": None, "row": None}
            continue
        for key in ("alts", "alive", "inplay", "usable", "fresh"):
            A, F = m[key], full[key]
            for s in set(m["symbols"]) | set(full["symbols"]):
                if s in m["col"] and s in full["col"]:
                    a, f = A[:, m["col"][s]], F[:c + 1, full["col"][s]]
                elif s in full["col"]:
                    if key in ("usable", "fresh"):
                        continue                         # a name outside the cut panel: no book reads its flags
                    a, f = np.zeros(c + 1, dtype=bool), F[:c + 1, full["col"][s]]
                else:
                    a, f = A[:, m["col"][s]], np.zeros(c + 1, dtype=bool)
                d = a != f
                n_cells += len(a)
                nd = int(d.sum())
                if nd:
                    n_diff += nd
                    per_mask[key] = per_mask.get(key, 0) + nd
                    if first is None:
                        first = {"cut": str(g[c]), "mask": key, "name": mk.get(s, "N??"),
                                 "row": str(g[int(np.nonzero(d)[0][0])])}
        a, f = m["unit_known"], full["unit_known"][:c + 1]
        n_cells += len(a)
        nd = int(np.sum(a != f))
        if nd:
            n_diff += nd
            per_mask["unit_known"] = per_mask.get("unit_known", 0) + nd
            first = first or {"cut": str(g[c]), "mask": "unit_known", "name": None,
                              "row": str(g[int(np.nonzero(a != f)[0][0])])}
        del st, m
    return {"cuts": len(cuts), "cells_compared": int(n_cells), "cells_differing": int(n_diff),
            "differing_by_mask": per_mask, "first_differing": first}


def month_end_hours(g: pd.DatetimeIndex) -> list:
    s, e = int(g.get_loc(G.DEV_START)), int(g.get_loc(G.DEV_CUT))
    t = g[s:e + 1]
    last_day = (t + pd.Timedelta(days=1)).month != t.month
    return [s + int(i) for i in np.nonzero(last_day & np.isin(t.hour, (22, 23)))[0]]


def check_b(sT, sE, log) -> dict:
    out = {}
    for arena, store in (("T", sT), ("E", sE)):
        t0 = time.time()
        full = masks_of(store)
        g = full["grid"]
        mk = masked_names(full["symbols"])
        ent = entries_from_btc(store, full)
        reg = EV.truncation_cuts(g, np.zeros((len(g), 1)), EV.TRUNC_RANDOM)
        base = set(reg["cuts"])
        allent = sorted(set().union(*[set(v) for v in ent.values()]))
        cuts = sorted(base | set(allent))
        extra = sorted(set(month_end_hours(g)) - set(cuts))
        r1 = check_cuts(store, full, cuts, mk)
        r2 = check_cuts(store, full, extra, mk)
        out[arena] = {"registered_cuts": {"monthly": reg["monthly"], "random": reg["random"],
                                          "entries_by_hypothesis": {h: len(v) for h, v in ent.items()},
                                          "entries_union": len(allent), "total_distinct": len(cuts), "result": r1},
                      "month_end_22_23_cuts_not_already_cut": {"cuts": len(extra), "result": r2},
                      "seconds": round(time.time() - t0, 1)}
        log(f"check B arena {arena}: {len(cuts)} cuts, differing {r1['cells_differing']}; month-end extra "
            f"{len(extra)}, differing {r2['cells_differing']}; {out[arena]['seconds']} s")
    out["pass"] = all(out[a][k]["result"]["cells_differing"] == 0 for a in ("T", "E")
                      for k in ("registered_cuts", "month_end_22_23_cuts_not_already_cut"))
    return out


def main() -> int:
    m = EV.memory_kb()
    print(f"memory: physical {m['phys_kb']} KB, commit {m['commit_kb']} KB")
    if not EV.memory_ok(m):
        print("STOP: under the heavy-step memory floor")
        return 2
    t0 = time.time()
    sT = G.build_store("T", strict=True, log=print)
    sE = G.build_store("E", strict=True, log=print)
    ta = time.time()
    a = check_a(sT, sE, print)
    a_secs = round(time.time() - ta, 1)
    print(json.dumps({"A1": {k: a["A1"][k] for k in ("cells_compared", "cells_differing", "pass")},
                      "A2": {k: a["A2"][k] for k in ("largest_abs_difference", "rows_compared_total",
                                                       "rebalance_events_compared_total", "pass")}}, sort_keys=True))
    tb = time.time()
    b = check_b(sT, sE, print)
    b_secs = round(time.time() - tb, 1)
    out = {"what": "KP-039 stage 1c pre-checks on real DEV rows (differences and counts only; no score, no return of a "
                   "book or of any traded coin)", "stage": "1c", "A": a, "B": b,
           "seconds": {"A": a_secs, "B": b_secs, "total": round(time.time() - t0, 1)},
           "pass": bool(a["A1"]["pass"] and a["A2"]["pass"] and b["pass"]),
           "rows_dropped_at_cut": {"T": sT.dropped, "E": sE.dropped},
           "kernel_combined": json.loads((ROOT / "kernel.lock").read_text(encoding="ascii"))["combined"],
           "files_sha256": dict(EV.study_hashes(), **{"g11_precheck.py": own_hash()}),
           "versions": EV.versions(), "at": EV.now_utc()}
    OUT.write_text(json.dumps(out, indent=1, sort_keys=True) + "\n", encoding="ascii", newline="\n")
    print(f"pre-checks {'PASS' if out['pass'] else 'FAIL'}; wrote {OUT.name} in {out['seconds']['total']} s")
    return 0 if out["pass"] else 1


def own_hash() -> str:
    import hashlib
    return hashlib.sha256(Path(__file__).read_bytes()).hexdigest()


if __name__ == "__main__":
    sys.exit(main())
