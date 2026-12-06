"""KP-039, generation 11, round 1, stage 1: COUNTS on the real DEV rows (counts and times only).

    .venv\\Scripts\\python.exe -I studies\\kp039\\g11_counts.py

What it counts (generations/gen011/PLAN.md, sections 3 and 14), and nothing else:
  arena T: the kernel's top30 months, the span (00:00 of the first day of the first month with a top30 unit to
           2022-06-30 23:00), its days, the floor 1.5 x sqrt(912 / days), its calendar-year parts (a part under 120 days
           joined to its neighbour), the alts in play per hour by month (minimum, median) from masks only;
  arena E: the same for DEV (ETHUSDT and BTCUSDT tradable hours);
  bars:    for BTCUSDT, ETHUSDT and every panel name: stored kline rows, repeated hours, hours missing inside the stored
           span, gap rows and unusable hours on DEV; funding settlements and their intervals;
  triggers of H1, H2 and H3 (defaults and corners): from BTCUSDT's own hourly closes ONLY, how many hours fire per
           year (by the sign of BTC's hour), how many positions open from flat, and the share of the span's hours in a
           position, the cross-section tested from masks only (in play, usable bars); NO return of any other coin is
           computed, and no return of any book;
           (stage 1b) G1 and G2 and their corners: from BTCUSDT's own closes (G1) and its own taker-buy volume and
           volume (G2) ONLY, the trigger rows per year (by sign), the positions opened from flat and the share of hours a
           book would hold under the second assistant's timer, the masks only for its legs or its cross-section;
  times:   building the stores; the price-free parts of a rebuild at a cut (store cut, the kernel's membership, the
           masks) at five cuts.
Output: studies/kp039/g11_counts_stage1.json.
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

import g11_eval as EV  # noqa: E402
import g11_panel as G  # noqa: E402
import g11_signals as SG  # noqa: E402

OUT = HERE / "g11_counts_stage1.json"


def bar_counts(store: G.Store, names: list) -> dict:
    out = {}
    dev = (G.DEV_START, G.DEV_CUT)
    for s in names:
        kl = store.raw[s]["klines"]
        idx = kl.index
        rep = int(idx.duplicated().sum())
        span = int((idx.max() - idx.min()) / G.HOUR) + 1 if len(idx) else 0
        miss = span - int(len(idx.unique()))
        d = kl[(idx >= dev[0]) & (idx <= dev[1])]
        g = G.grid(G.DEV_CUT, G.DEV_START)
        us = G.usable_on(store, s, g.asi8)
        a = store.acts[s]
        after_first = g.asi8 >= a.start
        fu = store.raw[s]["funding"]
        out[s] = {"rows_stored": int(len(idx)), "repeated_hours": rep, "missing_hours_inside_stored_span": int(miss),
                  "dev_rows": int(len(d)), "dev_gap_rows": int(d["is_gap"].sum()),
                  "dev_hours_after_first_active_bar": int(after_first.sum()),
                  "dev_unusable_hours_after_first_active_bar": int((after_first & ~us).sum()),
                  "funding_settlements": int(len(fu)), "funding_repeated": int(fu.index.duplicated().sum()),
                  "funding_intervals": sorted(set(float(x) for x in fu["interval_hours"].to_numpy()))}
    return out


def per_year(rows_ns: np.ndarray, lo: pd.Timestamp) -> dict:
    t = pd.DatetimeIndex(rows_ns.astype("datetime64[ns]")).tz_localize("UTC")
    t = t[t >= lo]
    return {str(y): int((t.year == y).sum()) for y in sorted(set(t.year))} if len(t) else {}


def trigger_counts(btc_close: np.ndarray, grid: pd.DatetimeIndex, sel_ok: np.ndarray, alive: np.ndarray, joint: bool,
                   span: pd.Timestamp, p: dict) -> dict:
    """From BTC's closes only: the trigger rows, their years and signs; the positions a book of indicator targets
    (1 on every selected name) would hold under the registered hold, from masks only."""
    x = SG.logret(btc_close[:, None])[:, 0]
    fire, side = SG.triggers(x, p["k"], p["W"])
    rows = np.nonzero(fire)[0]
    tg = np.zeros((len(rows), alive.shape[1]))
    flat = 0
    for n, t in enumerate(rows):
        if sel_ok[t].sum() < (SG.MIN_CS if not joint else 2):
            flat += 1
            continue
        tg[n, sel_ok[t]] = 1.0
    W = SG.hold(tg, rows, p["H"], alive, joint)
    ns = grid.asi8
    lo = int(grid.get_loc(span))
    held = np.any(W != 0, axis=1)
    ent = np.nonzero(held & ~np.r_[False, held[:-1]])[0]
    ext = np.nonzero(held & ~np.r_[held[1:], False])[0]
    longest = int((ext - ent + 1).max()) if len(ent) else 0
    in_span = rows[rows >= lo]
    return {"params": p, "fires_per_year": per_year(ns[rows], span),
            "fires_up_per_year": per_year(ns[rows[side[rows] > 0]], span),
            "fires_down_per_year": per_year(ns[rows[side[rows] < 0]], span),
            "fires_in_span": int(len(in_span)), "fires_flat_for_cross_section_or_legs": int(flat),
            "positions_opened_from_flat_per_year": per_year(ns[ent], span),
            "share_of_span_hours_in_a_position": float(held[lo:].mean()),
            "longest_continuous_hours_in_a_position": longest, "span_hours": int(len(held) - lo)}


def timer_counts(sig: np.ndarray, grid: pd.DatetimeIndex, ok_rows: np.ndarray, span: pd.Timestamp, p: dict,
                 start: int) -> dict:
    """G1, G2 (stage 1b): from BTC's own bars only (closes for G1; taker-buy volume and volume for G2): the trigger rows
    (|signal| > tau) per year and by sign, and the rows a book would hold under the timer of the second assistant's
    text where its masks allow (ok_rows: both legs tradable in E; at least 10 alts in play in T); masks only."""
    d, fire = SG.timer(sig, p["tau"], p["H"], start)
    held = (d != 0) & ok_rows
    ns = grid.asi8
    lo = int(grid.get_loc(span))
    rows = np.nonzero(fire)[0]
    ent = np.nonzero(held & ~np.r_[False, held[:-1]])[0]
    ext = np.nonzero(held & ~np.r_[held[1:], False])[0]
    sgn = np.where(np.isfinite(sig), np.sign(np.where(np.isfinite(sig), sig, 0.0)), 0.0)
    return {"params": p, "trigger_rows_per_year": per_year(ns[rows], span),
            "trigger_rows_up_per_year": per_year(ns[rows[sgn[rows] > 0]], span),
            "trigger_rows_down_per_year": per_year(ns[rows[sgn[rows] < 0]], span),
            "positions_opened_from_flat_per_year": per_year(ns[ent], span),
            "share_of_span_hours_in_a_position": float(held[lo:].mean()),
            "longest_continuous_hours_in_a_position": int((ext - ent + 1).max()) if len(ent) else 0,
            "span_hours": int(len(held) - lo)}


def main() -> int:
    m = EV.memory_kb()
    print(f"memory: physical {m['phys_kb']} KB, commit {m['commit_kb']} KB")
    if not EV.memory_ok(m, light=True):
        print("STOP: under the light-step memory floor")
        return 2
    t0 = time.time()
    out = {"what": "KP-039 stage 1 counts (counts and times only; no return of any coin but BTCUSDT's own trigger "
                   "series, and no return of any book)",
           "stage": "1b (the coordinator's rulings; the second assistant's G1 and G2 coded and counted from BTC's own "
                    "bars)"}
    # ---------------- arena T
    ta = time.time()
    sT = G.build_store("T", strict=True, log=print)
    out["seconds_build_store_T"] = round(time.time() - ta, 1)
    mem = G.membership(sT)
    months = [str(pd.Timestamp(int(x), tz="UTC").date()) for x in G.unit_months(mem)]
    span = G.t_span_start(sT)
    days = EV.span_days(span)
    syms = G.arena_symbols(sT, mem)
    pan = G.Panel(sT, syms)
    ms = G.arena_masks(sT, pan, mem)
    alts_n = ms["alts"].sum(axis=1)
    g = pan.grid
    lo = int(g.get_loc(span))
    per_month = {}
    t = g[lo:]
    for key in sorted(set(zip(t.year, t.month))):
        sel = (t.year == key[0]) & (t.month == key[1])
        v = alts_n[lo:][sel]
        per_month[f"{key[0]}-{key[1]:02d}"] = {"min": int(v.min()), "median": float(np.median(v))}
    out["arena_T"] = {"crypto_perpetuals_with_an_active_bar": len(sT.acts), "panel_names": len(syms),
                      "top30_unit_months": months, "span_start": str(span), "span_end": str(G.DEV_CUT),
                      "first_day": str(span.date()), "last_day": str(G.DEV_CUT.date()), "days": days,
                      "floor": EV.floor_for(days), "floor_3dp": round(EV.floor_for(days), 3),
                      "parts": [{"part": a, "days": b} for a, b in EV.part_plan(span)],
                      "alts_in_play_per_hour": {"span_min": int(alts_n[lo:].min()),
                                                "span_median": float(np.median(alts_n[lo:])),
                                                "span_max": int(alts_n[lo:].max()),
                                                "hours_under_10": int((alts_n[lo:] < 10).sum()), "by_month": per_month},
                      "rows_dropped_at_cut": sT.dropped}
    out["bars_T_panel"] = bar_counts(sT, syms)
    tot = {k: int(sum(v[k] for v in out["bars_T_panel"].values())) for k in
           ("repeated_hours", "missing_hours_inside_stored_span", "dev_gap_rows",
            "dev_unusable_hours_after_first_active_bar", "funding_repeated")}
    out["bars_T_panel_totals"] = tot
    # triggers in arena T, from BTC's closes only
    btc_close = G.Panel(sT, [G.BTC]).close()[:, 0]
    alive = ms["alive"]
    usable = pan.usable
    trig = {}
    for run in ("H1", "H2"):
        for label in ("default", "corner08", "corner12"):
            p = SG.params_for(run, label)
            if run == "H1":
                sel_ok = ms["alts"]
            else:                                         # in play, usable on every bar t - W - 1 .. t (masks only)
                sel_ok = ms["alts"] & G.window_clean(usable, p["W"] + 1)
            trig[f"{run} {label}"] = trigger_counts(btc_close, g, sel_ok, alive, False, span, p)
    # G2 (stage 1b): BTC's own taker-buy volume and volume only
    pb = G.Panel(sT, [G.BTC])
    tbv_b, vol_b = pb.field("taker_buy_volume")[:, 0], pb.field("volume")[:, 0]
    ok_T = ms["alts"].sum(axis=1) >= SG.MIN_CS
    for label in ("default", "corner08", "corner12"):
        p = SG.params_for("G2", label)
        sig = SG.k_imbalance(tbv_b, vol_b, p["K"])
        trig[f"G2 {label}"] = timer_counts(sig, g, ok_T, span, p, p["K"] - 1)
    del pb, tbv_b, vol_b
    # timing of the price-free parts of a rebuild
    cuts = [int(g.get_loc(G.T(x))) for x in ("2020-08-16 23:00", "2021-01-31 23:00", "2021-06-30 12:00",
                                             "2021-12-01 00:00", "2022-05-10 07:00")]
    tt = []
    for c in cuts:
        t1 = time.time()
        st = sT.cut(g[c])
        mm = G.membership(st)
        pp = G.Panel(st, G.arena_symbols(st, mm))
        G.arena_masks(st, pp, mm)
        tt.append(round(time.time() - t1, 2))
        del st, pp
    out["seconds_price_free_rebuild_T_at_5_cuts"] = tt
    del pan, ms, sT
    # ---------------- arena E
    ta = time.time()
    sE = G.build_store("E", strict=True, log=print)
    out["seconds_build_store_E"] = round(time.time() - ta, 1)
    panE = G.Panel(sE, G.arena_symbols(sE))
    mE = G.arena_masks(sE, panE)
    gE = panE.grid
    loE = int(gE.get_loc(G.DEV_START))
    both = mE["alive"].all(axis=1)
    out["arena_E"] = {"names": panE.symbols, "span_start": str(G.DEV_START), "span_end": str(G.DEV_CUT),
                      "first_day": str(G.DEV_START.date()), "last_day": str(G.DEV_CUT.date()),
                      "days": EV.span_days(G.DEV_START), "floor": EV.floor_for(EV.span_days(G.DEV_START)),
                      "floor_3dp": round(EV.floor_for(EV.span_days(G.DEV_START)), 3),
                      "parts": [{"part": a, "days": b} for a, b in EV.part_plan(G.DEV_START)],
                      "hours_both_legs_tradable": int(both[loE:].sum()), "dev_hours": int(len(both) - loE),
                      "rows_dropped_at_cut": sE.dropped}
    out["bars_E"] = bar_counts(sE, panE.symbols)
    btcE = G.Panel(sE, [G.BTC]).close()[:, 0]
    for label in ("default", "corner08", "corner12"):
        p = SG.params_for("H3", label)
        trig[f"H3 {label}"] = trigger_counts(btcE, gE, mE["alive"], mE["alive"], True, G.DEV_START, p)
    for label in ("default", "corner08", "corner12"):           # G1 (stage 1b): BTC's own closes only
        p = SG.params_for("G1", label)
        trig[f"G1 {label}"] = timer_counts(SG.k_return(btcE, p["K"]), gE, both, G.DEV_START, p, p["K"])
    out["triggers"] = trig
    out["seconds"] = round(time.time() - t0, 1)
    out["kernel_combined"] = json.loads((ROOT / "kernel.lock").read_text(encoding="ascii"))["combined"]
    out["files_sha256"] = EV.study_hashes()
    out["versions"] = EV.versions()
    out["at"] = EV.now_utc()
    OUT.write_text(json.dumps(out, indent=1, sort_keys=True) + "\n", encoding="ascii", newline="\n")
    show = {"arena_T": {k: out["arena_T"][k] for k in ("span_start", "days", "floor_3dp", "parts")},
            "arena_E": {k: out["arena_E"][k] for k in ("days", "floor_3dp", "parts")},
            "bars_T_panel_totals": tot,
            "triggers": {k: {"fires_per_year": v.get("fires_per_year", v.get("trigger_rows_per_year")),
                             "opened": v["positions_opened_from_flat_per_year"],
                             "share": round(v["share_of_span_hours_in_a_position"], 4),
                             "longest": v["longest_continuous_hours_in_a_position"]} for k, v in trig.items()}}
    print(json.dumps(show, indent=1, sort_keys=True))
    print(f"wrote {OUT.name} in {out['seconds']} s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
