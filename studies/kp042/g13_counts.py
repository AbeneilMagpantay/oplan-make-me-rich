"""KP-042, generation 13, round 1, stage 1: COUNTS on the real DEV rows (counts and times only).

    .venv\\Scripts\\python.exe -I studies\\kp042\\g13_counts.py

Adapted from studies/kp040/g12_counts.py (not imported). What it counts (generations/gen013/PLAN.md, sections 3 and
14), and nothing else:
  arena T: the kernel's top30 months, the span, its days, floor and calendar-year parts, the names in play per hour
           (BTCUSDT among them: minimum, median, maximum, by month) from masks only;
  arena E: the same for DEV (ETHUSDT and BTCUSDT tradable hours), for the second assistant's slots;
  bars:    repeated and missing hours, gap rows and unusable hours on DEV, repeated funding settlements;
  days:    at P1's decisions, the names in play whose daily bar is unknown although their 23:00 bar is usable;
  P1:      the scheduled decisions, the first with a full learning window, the span, days, floor and parts that
           follow; names in play and names with a known weekly return per decision; the names in play that lack 50, 100
           and 200 days of history; per indicator the name-decisions without a value; the book's names per side, average
           gross and net, the change of the target at a decision, names that left play between decisions;
  P2:      the decisions, the names with a side and a volatility, the names left out; from the book's own weights the
           average gross, the average net and net over gross (over the span and by calendar-year part), the names long
           and short, the change of the target at a decision;
  every book: the kernel's count of changes of direction over DEV (S0 asks for 20) and the share of its positions of
           at most 0.01 of equity, which that count and the engine's band treat as flat;
  the controls and the corners: decisions, average gross and net;
  times:   building the store; one build of each book; the price-free parts of a rebuild at five cuts.
NOT counted, because it would say how well something fitted: anything P1 learns (slopes, chosen indicators, penalties,
how often no slope is above zero). No return of any position is computed. Output: studies/kp042/g13_counts_stage1.json.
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

from omr import pipeline as PL  # noqa: E402

import g13_eval as EV  # noqa: E402
import g13_panel as G  # noqa: E402
import g13_signals as SG  # noqa: E402

OUT = HERE / "g13_counts_stage1.json"


def bar_totals(store: G.Store, names: list) -> dict:
    """As g12_counts.bar_totals."""
    tot = {"repeated_hours": 0, "missing_hours_inside_stored_span": 0, "dev_gap_rows": 0,
           "dev_unusable_hours_after_first_active_bar": 0, "funding_repeated": 0}
    one = {}
    g = G.grid(G.DEV_CUT, G.DEV_START)
    for s in names:
        kl = store.raw[s]["klines"]
        idx = kl.index
        rep = int(idx.duplicated().sum())
        span = int((idx.max() - idx.min()) / G.HOUR) + 1 if len(idx) else 0
        miss = span - int(len(idx.unique()))
        d = kl[(idx >= G.DEV_START) & (idx <= G.DEV_CUT)]
        us = G.usable_on(store, s, g.asi8)
        after = g.asi8 >= store.acts[s].start
        fu = store.raw[s]["funding"]
        row = {"repeated_hours": rep, "missing_hours_inside_stored_span": int(miss),
               "dev_gap_rows": int(d["is_gap"].sum()),
               "dev_unusable_hours_after_first_active_bar": int((after & ~us).sum()),
               "funding_repeated": int(fu.index.duplicated().sum())}
        for k in tot:
            tot[k] += row[k]
        if s in (G.BTC, G.ETH):
            one[s] = dict(row, dev_rows=int(len(d)), funding_settlements=int(len(fu)))
    return {"totals": tot, "BTCUSDT_ETHUSDT": one}


def spread(x) -> dict:
    x = np.asarray(x, dtype=float)
    return {"min": float(x.min()), "median": float(np.median(x)), "mean": round(float(x.mean()), 3),
            "max": float(x.max())} if len(x) else {}


def by_half_year(x, at: pd.DatetimeIndex) -> dict:
    """Mean per half-year of the decisions' trading day."""
    t = at + G.HOUR
    key = np.array([f"{y}H{1 if m <= 6 else 2}" for y, m in zip(t.year, t.month)])
    x = np.asarray(x, dtype=float)
    return {str(k): round(float(x[key == k].mean()), 2) for k in sorted(set(key))}


def book_counts(W: np.ndarray, det: dict, g: pd.DatetimeIndex, span: pd.Timestamp) -> dict:
    """From a book's own weights and masks: decisions, gross, net, names, the change of the target."""
    lo = int(g.get_loc(span))
    rows, tg, dec = det["rows"], det["targets"], det["decided"]
    w = W[lo:]
    gross, net = np.abs(w).sum(axis=1), w.sum(axis=1)
    held = gross > 0
    in_span = (rows >= lo - 1) & dec
    n = np.nonzero(in_span)[0]
    chg = [float(np.abs(tg[i] - tg[i - 1]).sum()) for i in n if i > 0 and dec[i - 1]]
    big = [float(np.abs(tg[i] - tg[i - 1]).max()) for i in n if i > 0 and dec[i - 1]]
    left = 0
    for a, i in enumerate(n):
        end = rows[i + 1] if i + 1 < len(rows) else len(g)
        left += int((~det["alive"][rows[i]:end][:, tg[i] != 0]).any(axis=0).sum())
    ag, an = float(gross.mean()), float(net.mean())
    s_, e_ = int(g.get_loc(G.DEV_START)), int(g.get_loc(G.DEV_CUT))
    pos = np.abs(tg[n][tg[n] != 0])
    out = {"params": det["params"], "decisions_scheduled": int(len(rows)), "decisions_with_a_book_in_span": int(len(n)),
           "first_decision_with_a_book": str(g[rows[n[0]]]) if len(n) else None,
           "last_decision_with_a_book": str(g[rows[n[-1]]]) if len(n) else None,
           "direction_changes_over_DEV_kernel_count": PL.direction_changes(W, s_ - 1, e_ - 1),
           "share_of_target_positions_of_at_most_0.01": float((pos <= 0.01).mean()) if len(pos) else None,
           "share_of_span_hours_in_a_position": float(held.mean()), "average_gross": ag, "average_net": an,
           "net_over_gross": an / ag if ag else None, "abs_net_max": float(np.abs(net).max()),
           "names_long_per_decision": spread((tg[n] > 0).sum(axis=1)),
           "names_short_per_decision": spread((tg[n] < 0).sum(axis=1)),
           "target_changed_per_decision_sum_of_abs": spread(chg),
           "decisions_whose_largest_change_of_a_name_is_within_the_engines_band_0.01":
               int(np.sum(np.array(big) <= 0.01)),
           "names_that_left_play_before_the_next_decision": left}
    for lab, _ in EV.part_plan(span):
        sel = np.isin(g[lo:].year, [int(x) for x in lab.split("+")])
        out.setdefault("by_part", {})[lab] = {"average_gross": float(gross[sel].mean()),
                                              "average_net": float(net[sel].mean())}
    return out


def p1_facts(store: G.Store) -> dict:
    """P1's decisions, learning window and history, from masks and from which values exist."""
    ctx = SG.context(store)
    p = SG.params_for("P1", "default")
    wk = SG.weeks_of(ctx, p)
    g = ctx["panel"].grid
    rows, days, inp = wk["rows"], wk["days"], wk["inp"]
    X = SG.indicators(ctx["daily"], p)[:, days]                # 28 x N x K, only whether a value exists is used
    has = np.isfinite(X)
    n_in = inp.sum(axis=1)
    n_ret = np.isfinite(wk["ret"]).sum(axis=1)
    f = int(np.nonzero(wk["ok"])[0][0])
    ix = {k: i for i, k in enumerate(SG.INDICATORS)}
    usable23 = ctx["panel"].usable[rows]
    day_known = np.isfinite(ctx["daily"][0][days])
    lack = {}
    for L in (50, 100, 200):
        c = (inp & ~has[ix[f"sma_{L}d"]]).sum(axis=1)
        lack[f"{L}_days"] = {"at_all_scheduled_decisions": spread(c), "at_decisions_with_a_book": spread(c[wk["ok"]]),
                             "mean_by_half_year": by_half_year(c, g[rows]),
                             "decisions_with_none_lacking": int((c == 0).sum())}
    missing = {k: int((inp & ~has[i]).sum()) for k, i in ix.items()}
    return {"first_monday_decision": str(g[rows[0]]), "decisions_scheduled": int(len(rows)),
            "decisions_with_a_full_learning_window": int(wk["ok"].sum()),
            "first_decision_with_a_full_learning_window": str(g[rows[f]]), "its_number_in_the_schedule_from_0": f,
            "weeks_after_the_first_decision_with_fewer_than_10_returns": int((n_ret[1:] < G.MIN_CS).sum()),
            "names_in_play_per_decision": dict(spread(n_in), mean_by_half_year=by_half_year(n_in, g[rows])),
            "names_with_a_weekly_return": spread(n_ret[1:]),
            "names_in_play_at_a_decision_without_a_return_of_the_week_after": int(n_in[:-1].sum() - n_ret[1:].sum()),
            "names_lacking_history": lack, "name_decisions_in_play": int(inp.sum()),
            "name_decisions_without_a_value_by_indicator": missing,
            "name_decisions_whose_day_is_unknown_though_the_23h_bar_is_usable":
                int((inp & usable23 & ~day_known).sum())}


def main() -> int:
    m = EV.memory_kb()
    print(f"memory: physical {m['phys_kb']} KB, commit {m['commit_kb']} KB")
    if not EV.memory_ok(m, light=True):
        print("STOP: under the light-step memory floor")
        return 2
    t0 = time.time()
    out = {"what": "KP-042 stage 1 counts (counts and times only; no return of any position, nothing of what P1 "
                   "learns)",
           "stage": "1"}
    ta = time.time()
    sT = G.build_store("T", strict=True, log=print)
    out["seconds_build_store_T"] = round(time.time() - ta, 1)
    mem = G.membership(sT)
    span = G.t_span_start(sT)
    days = EV.span_days(span)
    syms = G.arena_symbols(sT, mem)
    pan = G.Panel(sT, syms)
    ms = G.arena_masks(sT, pan, mem)
    n_in = ms["inplay"].sum(axis=1)
    g = pan.grid
    lo = int(g.get_loc(span))
    t = g[lo:]
    per_month = {}
    for key in sorted(set(zip(t.year, t.month))):
        v = n_in[lo:][(t.year == key[0]) & (t.month == key[1])]
        per_month[f"{key[0]}-{key[1]:02d}"] = {"min": int(v.min()), "median": float(np.median(v))}
    sets = [G.band_members(mem, i) for i in range(len(mem.months)) if mem.known[i] and G.band_members(mem, i)]
    jb = pan.col[G.BTC]
    out["arena_T"] = {
        "crypto_perpetuals_with_an_active_bar": len(sT.acts), "panel_names": len(syms),
        "top30_unit_months": [str(pd.Timestamp(int(x), tz="UTC").date()) for x in G.unit_months(mem)],
        "span_start": str(span), "span_end": str(G.DEV_CUT), "days": days, "floor": EV.floor_for(days),
        "floor_3dp": round(EV.floor_for(days), 3), "parts": [{"part": a, "days": b} for a, b in EV.part_plan(span)],
        "names_replaced_at_each_monthly_reconstitution":
            [len(set(a) ^ set(b)) // 2 for a, b in zip(sets[:-1], sets[1:])],
        "names_in_play_per_hour_BTC_among_them": {
            "span_min": int(n_in[lo:].min()), "span_median": float(np.median(n_in[lo:])),
            "span_max": int(n_in[lo:].max()),
            "hours_under_10": int((n_in[lo:] < 10).sum()), "by_month": per_month},
        "hours_of_the_span_with_BTCUSDT_in_play": int(ms["inplay"][lo:, jb].sum()), "span_hours": int(len(g) - lo),
        "rows_dropped_at_cut": sT.dropped}
    out["bars_T_panel"] = bar_totals(sT, syms)
    del pan, ms
    out["P1_facts"] = p1_facts(sT)
    p1s = SG.p1_span_start(sT)
    d1 = EV.span_days(p1s)
    out["P1_span"] = {"span_start": str(p1s), "span_end": str(G.DEV_CUT), "days": d1, "floor": EV.floor_for(d1),
                      "floor_3dp": round(EV.floor_for(d1), 3),
                      "parts": [{"part": a, "days": b} for a, b in EV.part_plan(p1s)]}
    books = {}
    for run in ("P1", "C-P1", "P2", "C-P2"):
        for label in ("default", "corner08", "corner12"):
            if run.startswith("C-") and label != "default":
                continue
            t1 = time.time()
            W, _, gb, det = SG.build(sT, run, label)
            secs = round(time.time() - t1, 2)
            b = dict(book_counts(W, det, gb, EV.span_of(sT, run)), seconds_build=secs)
            books[f"{run} {label}"] = b
            print(f"{run} {label}: decisions {b['decisions_with_a_book_in_span']} (first "
                  f"{b['first_decision_with_a_book']}), gross {b['average_gross']:.3f}, net {b['average_net']:.3f}, "
                  f"net over gross {b['net_over_gross']:.3f}, build {secs} s", flush=True)
            del W, det
    out["books"] = books
    ctx = SG.context(sT)                                           # P2: how many names have a side and a volatility
    rows, back = SG.month_rows(ctx["panel"].grid, ctx["unit_known"], "month", "month")
    inp = ctx["inplay"][rows]
    past = np.isfinite(SG.move(ctx["close"], rows, back))
    r = SG.daily_returns(ctx["daily"][0])
    known = np.array([np.isfinite(r[:d // 24 + 1]).sum(axis=0) for d in rows])
    out["P2_facts"] = {"decisions_scheduled": int(len(rows)), "first": str(g[rows[0]]), "last": str(g[rows[-1]]),
                       "last_decision_trades_after_the_cut": bool(rows[-1] == len(g) - 1),
                       "names_in_play": spread(inp.sum(axis=1)),
                       "name_decisions_in_play": int(inp.sum()),
                       "name_decisions_without_a_return_over_the_month": int((inp & ~past).sum()),
                       "name_decisions_with_fewer_than_60_known_daily_returns": int((inp & (known < 60)).sum()),
                       "fewest_known_daily_returns_of_a_name_in_play": int(known[inp].min())}
    del ctx
    tt = []
    for x in ("2020-08-16 23:00", "2021-01-31 23:00", "2021-06-30 12:00", "2021-12-01 00:00", "2022-05-10 07:00"):
        t1 = time.time()
        st = sT.cut(G.T(x))
        mm = G.membership(st)
        pp = G.Panel(st, G.arena_symbols(st, mm))
        G.arena_masks(st, pp, mm)
        tt.append(round(time.time() - t1, 2))
        del st, pp
    out["seconds_price_free_rebuild_T_at_5_cuts"] = tt
    del sT
    ta = time.time()
    sE = G.build_store("E", strict=True, log=print)
    out["seconds_build_store_E"] = round(time.time() - ta, 1)
    panE = G.Panel(sE, G.arena_symbols(sE))
    mE = G.arena_masks(sE, panE)
    loE = int(panE.grid.get_loc(G.DEV_START))
    both = mE["alive"].all(axis=1)
    out["arena_E"] = {"names": panE.symbols, "span_start": str(G.DEV_START), "span_end": str(G.DEV_CUT),
                      "days": EV.span_days(G.DEV_START), "floor_3dp": round(EV.floor_for(EV.span_days(G.DEV_START)), 3),
                      "parts": [{"part": a, "days": b} for a, b in EV.part_plan(G.DEV_START)],
                      "hours_both_legs_tradable": int(both[loE:].sum()), "dev_hours": int(len(both) - loE),
                      "rows_dropped_at_cut": sE.dropped}
    out["seconds"] = round(time.time() - t0, 1)
    out["kernel_combined"] = json.loads((ROOT / "kernel.lock").read_text(encoding="ascii"))["combined"]
    out["files_sha256"] = EV.study_hashes()
    out["versions"] = EV.versions()
    out["at"] = EV.now_utc()
    OUT.write_text(json.dumps(out, indent=1, sort_keys=True) + "\n", encoding="ascii", newline="\n")
    show = {"arena_T": {k: out["arena_T"][k] for k in ("span_start", "days", "floor_3dp", "parts")},
            "P1_span": out["P1_span"], "P1_facts": {k: v for k, v in out["P1_facts"].items()
                                                    if k != "name_decisions_without_a_value_by_indicator"},
            "P2_facts": out["P2_facts"], "bars_T_panel_totals": out["bars_T_panel"]["totals"]}
    print(json.dumps(show, indent=1, sort_keys=True))
    print(f"wrote {OUT.name} in {out['seconds']} s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
