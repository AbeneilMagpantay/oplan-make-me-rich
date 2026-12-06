"""KP-040, generation 12, round 1, stage 1: COUNTS on the real DEV rows (counts and times only).

    .venv\\Scripts\\python.exe -I studies\\kp040\\g12_counts.py

Adapted from studies/kp039/g11_counts.py (not imported). What it counts (generations/gen012/PLAN.md, sections 3 and
14), and nothing else:
  arena T: the kernel's top30 months, the span (00:00 of the first day of the first month with a top30 unit to
           2022-06-30 23:00), its days, the floor 1.5 x sqrt(912 / days), its calendar-year parts, the alts in play per
           hour (minimum, median, maximum, by month) from masks only;
  arena E: the same for DEV (ETHUSDT and BTCUSDT tradable hours), for the second assistant's slots;
  bars:    repeated hours, hours missing inside the stored span, gap rows and unusable hours on DEV, repeated funding
           settlements (totals over the panel names; BTCUSDT and ETHUSDT apart);
  books:   for H1, H2, H3, G1, G2 (arena T), G3 (arena E; stage 1b) and their controls, defaults and corners, from
           the books' WEIGHTS only (built from each rule's signal at its own hour; no return of any position, no
           return after a decision is computed): the trigger rows
           per year (events per year for the per-name books, by side), the rows with at least one trigger, the entries
           of the book from flat per year, the share of the span's hours with any position, the average number of names
           with a position of more than 0.01 when held, the average gross of the weights over the span, the longest
           continuous stretch in a position; for G1 the coins in a position per hour and its hours at full gross;
  times:   building the store; one build of each book; the price-free parts of a rebuild at five cuts.
Output: studies/kp040/g12_counts_stage1.json.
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

import g12_eval as EV  # noqa: E402
import g12_panel as G  # noqa: E402
import g12_signals as SG  # noqa: E402

OUT = HERE / "g12_counts_stage1.json"


def bar_totals(store: G.Store, names: list) -> dict:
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


def per_year(rows: np.ndarray, grid: pd.DatetimeIndex, lo: int) -> dict:
    rows = np.asarray(rows, dtype=np.int64)
    rows = rows[rows >= lo]
    if not len(rows):
        return {}
    y = grid[rows].year
    return {str(v): int((y == v).sum()) for v in sorted(set(y))}


def book_counts(store: G.Store, run: str, label: str, span: pd.Timestamp) -> dict:
    t0 = time.time()
    W, syms, g, det = SG.build(store, run, label)
    secs = round(time.time() - t0, 2)
    lo = int(g.get_loc(span))
    held = np.any(W != 0, axis=1)
    ent = np.nonzero(held & ~np.r_[False, held[:-1]])[0]
    ext = np.nonzero(held & ~np.r_[held[1:], False])[0]
    nh = (np.abs(W) > 0.01).sum(axis=1)
    out = {"params": det["params"], "seconds_build": secs,
           "trigger_rows_per_year": per_year(det["rows"], g, lo),
           "rows_with_a_trigger_per_year": per_year(np.unique(det["rows"]), g, lo),
           "entries_from_flat_per_year": per_year(ent, g, lo),
           "share_of_span_hours_in_a_position": float(held[lo:].mean()),
           "avg_names_over_0.01_when_held": float(nh[lo:][held[lo:]].mean()) if held[lo:].any() else 0.0,
           "avg_gross_of_weights_over_span": float(np.abs(W[lo:]).sum(axis=1).mean()),
           "longest_continuous_hours_in_a_position": int((ext - ent + 1).max()) if len(ent) else 0,
           "span_hours": int(len(held) - lo)}
    if "events" in det:
        ev = det["events"]
        r = ev["rows"]
        out["events_by_side_taken"] = {"long": per_year(r[ev["side"] > 0], g, lo),
                                       "short": per_year(r[ev["side"] < 0], g, lo)}
        out["events_flat_for_cross_section"] = int(np.sum(ev["flat"] & (r >= lo)))
        out["distinct_names_with_an_event"] = int(len(np.unique(ev["cols"][r >= lo])))
    elif det.get("gtimer"):
        f2 = det["fire"].reshape(len(g), -1)
        trig = np.repeat(np.arange(len(g)), f2.sum(axis=1))
        out["coin_or_signal_triggers_per_year"] = per_year(trig, g, lo)
        d = det["z_dir"].reshape(len(g), -1)
        out["trigger_rows_by_side"] = {"up": per_year(np.nonzero((f2 & (d > 0)).any(axis=1))[0], g, lo),
                                       "down": per_year(np.nonzero((f2 & (d < 0)).any(axis=1))[0], g, lo)}
        if det["per_coin"]:
            jb = det["jb"]
            coins = (np.abs(np.delete(W, jb, axis=1)) > 0).sum(axis=1)[lo:]
            hl = held[lo:]
            out["coins_in_a_position_per_hour"] = {
                "median_over_span_hours": float(np.median(coins)),
                "median_over_hours_held": float(np.median(coins[hl])) if hl.any() else 0.0,
                "max": int(coins.max())}
            out["hours_at_full_gross"] = int(np.sum(np.abs(W[lo:]).sum(axis=1) >= 0.999))
    else:
        out["decisions_flat"] = int(sum(1 for x in det["flat_reason"] if x))
        out["decision_rows_by_side"] = {"up": per_year(det["rows"][det["side"] > 0], g, lo),
                                        "down": per_year(det["rows"][det["side"] < 0], g, lo)}
    return out


def main() -> int:
    m = EV.memory_kb()
    print(f"memory: physical {m['phys_kb']} KB, commit {m['commit_kb']} KB")
    if not EV.memory_ok(m, light=True):
        print("STOP: under the light-step memory floor")
        return 2
    t0 = time.time()
    out = {"what": "KP-040 stage 1 counts (counts and times only; no return of any position and no return after any "
                   "decision; the books' trigger rows and weights from each rule's signal at its own hour)",
           "stage": "1b (the second assistant's G1, G2, G3 coded and counted from their own signals)"}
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
    sets = [G.band_members(mem, i) for i in range(len(mem.months)) if mem.known[i] and G.band_members(mem, i)]
    changes = [len(set(a) ^ set(b)) // 2 for a, b in zip(sets[:-1], sets[1:])]
    out["arena_T"] = {"crypto_perpetuals_with_an_active_bar": len(sT.acts), "panel_names": len(syms),
                      "top30_unit_months": months, "span_start": str(span), "span_end": str(G.DEV_CUT),
                      "days": days, "floor": EV.floor_for(days), "floor_3dp": round(EV.floor_for(days), 3),
                      "parts": [{"part": a, "days": b} for a, b in EV.part_plan(span)],
                      "names_replaced_at_each_monthly_reconstitution": changes,
                      "alts_in_play_per_hour": {"span_min": int(alts_n[lo:].min()),
                                                "span_median": float(np.median(alts_n[lo:])),
                                                "span_max": int(alts_n[lo:].max()),
                                                "hours_under_10": int((alts_n[lo:] < 10).sum()),
                                                "by_month": per_month},
                      "rows_dropped_at_cut": sT.dropped}
    out["bars_T_panel"] = bar_totals(sT, syms)
    del pan, ms
    books = {}
    for run in ("H1", "C-H1", "H2", "C-H2", "H3", "C-H3", "G1", "C-G1", "G2", "C-G2"):
        for label in ("default", "corner08", "corner12"):
            if run.startswith("C-") and label != "default":
                continue
            books[f"{run} {label}"] = book_counts(sT, run, label, span)
            b = books[f"{run} {label}"]
            print(f"{run} {label}: triggers {b['trigger_rows_per_year']}, entries {b['entries_from_flat_per_year']}, "
                  f"share held {round(b['share_of_span_hours_in_a_position'], 4)}", flush=True)
    out["books"] = books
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
    del sT
    ta = time.time()
    sE = G.build_store("E", strict=True, log=print)
    out["seconds_build_store_E"] = round(time.time() - ta, 1)
    panE = G.Panel(sE, G.arena_symbols(sE))
    mE = G.arena_masks(sE, panE)
    gE = panE.grid
    loE = int(gE.get_loc(G.DEV_START))
    both = mE["alive"].all(axis=1)
    out["arena_E"] = {"names": panE.symbols, "span_start": str(G.DEV_START), "span_end": str(G.DEV_CUT),
                      "days": EV.span_days(G.DEV_START), "floor_3dp": round(EV.floor_for(EV.span_days(G.DEV_START)), 3),
                      "parts": [{"part": a, "days": b} for a, b in EV.part_plan(G.DEV_START)],
                      "hours_both_legs_tradable": int(both[loE:].sum()), "dev_hours": int(len(both) - loE),
                      "rows_dropped_at_cut": sE.dropped}
    for run in ("G3", "C-G3"):                                   # stage 1b: the second assistant's arena-E book
        for label in ("default", "corner08", "corner12"):
            if run.startswith("C-") and label != "default":
                continue
            books[f"{run} {label}"] = book_counts(sE, run, label, G.DEV_START)
            b = books[f"{run} {label}"]
            print(f"{run} {label}: triggers {b['trigger_rows_per_year']}, entries {b['entries_from_flat_per_year']}, "
                  f"share held {round(b['share_of_span_hours_in_a_position'], 4)}", flush=True)
    out["books"] = books
    out["seconds"] = round(time.time() - t0, 1)
    out["kernel_combined"] = json.loads((ROOT / "kernel.lock").read_text(encoding="ascii"))["combined"]
    out["files_sha256"] = EV.study_hashes()
    out["versions"] = EV.versions()
    out["at"] = EV.now_utc()
    OUT.write_text(json.dumps(out, indent=1, sort_keys=True) + "\n", encoding="ascii", newline="\n")
    show = {"arena_T": {k: out["arena_T"][k] for k in ("span_start", "days", "floor_3dp", "parts")},
            "arena_E": {k: out["arena_E"][k] for k in ("days", "floor_3dp", "hours_both_legs_tradable")},
            "bars_T_panel_totals": out["bars_T_panel"]["totals"]}
    print(json.dumps(show, indent=1, sort_keys=True))
    print(f"wrote {OUT.name} in {out['seconds']} s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
