"""KP-036, generation 9, round 1, stage 1: the COUNT-ONLY membership script of R2 (the one exception to "no bar of
the arenas is read in stage 1").

    .venv\\Scripts\\python.exe -I studies\\kp036\\g9_counts.py

What it reads: every crypto perpetual's klines and funding through the study's loader (the kernel's
load_raw(..., upto="dev_end"), then the study's own cut at 2022-06-30 23:00); of the klines it KEEPS only trades,
is_gap and quote_volume (the kernel's activity and membership score), of the funding only the settlement hours and
intervals (freshness). No price, return, funding rate or signal is computed, printed or written.

What it writes (studies/kp036/g9_counts_stage1.json): per month the kernel's eligible count and the sizes of top30,
next30 and arena B (ranks 61 and below); arena B's first month with at least 10 members, the days from its first day
to the end of DEV and the floor 1.5 x sqrt(912 / days); per weekly decision of DEV the number of arena-A and arena-B
names that are members and tradable (usable bar and fresh funding, the kernel's rules), with and without a clean
168-hour (and 202-hour) window of usable bars; the share of decisions under 10 names per arena (the tripwire's
forecast from masks); arena-A names by half-year (names allowed); the rows dropped at the cut (must be 0).
"""
from __future__ import annotations

import json
import math
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for p in (str(ROOT), str(HERE)):
    if p not in sys.path:
        sys.path.insert(0, p)

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from omr import constants as C  # noqa: E402

import g9_eval as EV  # noqa: E402
import g9_panel as G  # noqa: E402

OUT = HERE / "g9_counts_stage1.json"
HALVES = (("2019H2", "2019-07-01", "2019-12-31 23:00"), ("2020H1", "2020-01-01", "2020-06-30 23:00"),
          ("2020H2", "2020-07-01", "2020-12-31 23:00"), ("2021H1", "2021-01-01", "2021-06-30 23:00"),
          ("2021H2", "2021-07-01", "2021-12-31 23:00"), ("2022H1", "2022-01-01", "2022-06-30 23:00"))


def dev_decisions(g: pd.DatetimeIndex) -> np.ndarray:
    """Decision rows whose week overlaps DEV: executed at d + 1 h <= DEV end and d + 1 h + 7 days > DEV start."""
    d = G.decision_rows(g)
    t = g[d]
    keep = (t + G.HOUR <= G.T(C.DEV_END)) & (t + G.HOUR + pd.Timedelta(days=7) > G.T(C.DEV_START))
    return d[np.asarray(keep)]


def arena_b_first(mem) -> dict:
    for i, m in enumerate(mem.months):
        if mem.known[i] and len(mem.ranked[i][60:]) >= C.UNIVERSE_MIN_MEMBERS:
            first = pd.Timestamp(int(m), tz="UTC")
            days = int((G.T(C.DEV_END).normalize() - first).days) + 1
            return {"first_month": first.strftime("%Y-%m"), "first_day": first.strftime("%Y-%m-%d"), "days": days,
                    "floor": 1.5 * math.sqrt(912.0 / days), "floor_3dp": round(1.5 * math.sqrt(912.0 / days), 3)}
    return {"first_month": None}


def main() -> int:
    m = EV.memory_kb()
    print(f"memory: physical {m['phys_kb']} KB, commit {m['commit_kb']} KB")
    if not EV.memory_ok(m, light=True):
        print("STOP: under the light-step memory floor; nothing run")
        return 2
    t0 = time.time()
    store = G.build_store(panel_symbols=None, log=print)
    if any(store.dropped.values()):
        print(f"STOP: rows after the cut reached the loader: {store.dropped}")
        return 3
    mem = G.membership(store)
    months = []
    for i, ms in enumerate(mem.months):
        lab = pd.Timestamp(int(ms), tz="UTC").strftime("%Y-%m")
        if lab > "2022-06":
            continue
        months.append({"month": lab, "known": bool(mem.known[i]), "eligible": len(mem.ranked[i]),
                       "top30": len(G.band_members(mem, i, "top30")), "next30": len(G.band_members(mem, i, "next30")),
                       "ranks_61_and_below": len(mem.ranked[i][60:]),
                       "arena_b_unit": len(G.band_members(mem, i, "arenaB")) > 0})
    bfirst = arena_b_first(mem)
    names = sorted(store.acts)
    pan = G.Panel(store, names)
    g, ns = pan.grid, pan.ns
    dd = dev_decisions(g)
    A = G.arena_a_mask(store, ns, pan.symbols)
    B, _ = G.band_member_mask(mem, "arenaB", ns, pan.symbols)
    T30, _ = G.band_member_mask(mem, "top30", ns, pan.symbols)
    tr = pan.tradable
    w168 = G.window_clean(pan.usable, 168)
    w202 = G.window_clean(pan.usable, 202)
    w134 = G.window_clean(pan.usable, 134)
    nobig = np.array([s not in ("BTCUSDT", "ETHUSDT") for s in pan.symbols])
    big = [pan.col.get("BTCUSDT"), pan.col.get("ETHUSDT")]
    rows = []
    for d in dd:
        r = {"decision": str(g[d]),
             "a_members": int(A[d].sum()), "a_tradable": int((A[d] & tr[d]).sum()),
             "a_tradable_clean168": int((A[d] & tr[d] & w168[d]).sum()),
             "a_tradable_clean134": int((A[d] & tr[d] & w134[d]).sum()),
             "a_tradable_clean202": int((A[d] & tr[d] & w202[d]).sum()),
             "b_members": int(B[d].sum()), "b_tradable": int((B[d] & tr[d]).sum()),
             "b_tradable_clean168": int((B[d] & tr[d] & w168[d]).sum()),
             "b_tradable_clean202": int((B[d] & tr[d] & w202[d]).sum()),
             "top30_ex_btc_eth_tradable": int((T30[d] & tr[d] & nobig).sum()),
             "top30_tradable_clean168": int((T30[d] & tr[d] & w168[d]).sum()),
             "btc_eth_tradable_clean168": bool(all(k is not None and tr[d, k] and w168[d, k] for k in big))}
        rows.append(r)
    df = pd.DataFrame(rows)
    span_b = df["decision"] >= (str(pd.Timestamp(bfirst["first_day"], tz="UTC") - G.HOUR) if bfirst.get("first_day")
                                else "9999")

    def share_under(col, mask=None):
        x = df[col] if mask is None else df.loc[mask, col]
        return {"decisions": int(len(x)), "under_10": int((x < 10).sum()),
                "share_under_10": float((x < 10).mean()) if len(x) else None}

    trip = {
        "arena_a_rank_books_L168 (H2)": share_under("a_tradable_clean168"),
        "arena_a_rank_books_L134 (H2 corner 0.8)": share_under("a_tradable_clean134"),
        "arena_a_rank_books_L202 (H2 corner 1.2)": share_under("a_tradable_clean202"),
        "arena_a_basket_books (H3, H5)": share_under("a_tradable"),
        "arena_b_rank_books_L168 (H4), over B's span": share_under("b_tradable_clean168", span_b),
        "arena_b_rank_books_L202 (H4 corner 1.2), over B's span": share_under("b_tradable_clean202", span_b),
        "arena_b_basket_books (H1), over B's span": share_under("b_tradable", span_b),
        "top30_ex_btc_eth (controls of H1, H3, H5)": share_under("top30_ex_btc_eth_tradable"),
        "top30_rank_L168 (control of H2, H4)": share_under("top30_tradable_clean168"),
        "btc_eth_known_at_decision": {"decisions": int(len(df)), "not_known": int((~df["btc_eth_tradable_clean168"]).sum())},
    }
    halves = {}
    for lab, a, b in HALVES:
        nm = G.arena_a_names(store, a, b)
        halves[lab] = {"n": len(nm), "names": nm}
    bnames = {}
    mi = G.month_index(mem, ns)
    for lab, a, b in HALVES[1:]:
        rows_h = (g >= G.T(a)) & (g <= G.T(b))
        cols = B[np.asarray(rows_h)].any(axis=0)
        bnames[lab] = {"n": int(cols.sum()), "names": [pan.symbols[k] for k in np.nonzero(cols)[0]]}
    yearly = {}
    for y in ("2019", "2020", "2021", "2022"):
        x = df[df["decision"].str.startswith(y)]
        yearly[y] = {"decisions": int(len(x)), "a_tradable_clean168_mean": float(x["a_tradable_clean168"].mean()) if len(x) else None,
                     "a_tradable_clean168_min": int(x["a_tradable_clean168"].min()) if len(x) else None,
                     "a_under_10": int((x["a_tradable_clean168"] < 10).sum()),
                     "a_basket_under_10": int((x["a_tradable"] < 10).sum()),
                     "b_tradable_clean168_mean": float(x["b_tradable_clean168"].mean()) if len(x) else None}
    renames = {s: {"predecessor": p, "successor_in_store": s in store.acts, "predecessor_in_store": p in store.acts}
               for s, p in G.RENAMES.items()}
    # Stage 1b: the tripwire forecast of every registered default under the coordinator's minimums (ruling 1), by the
    # runner's own count (g9_signals.coverage: membership, usable, fresh funding, clean windows; no value is read).
    import g9_run as R
    import g9_signals as SG
    trip_reg = {r: SG.coverage(store, r, R.span_of(r)) for r in R.DEFAULTS}
    for r, v in trip_reg.items():
        print(f"  tripwire forecast {r}: {v['without_cross_section']} of {v['decisions']} decisions without a "
              f"cross-section ({v['share']:.3f}; minimum {v['min_cs']}; names mean {v['names_mean']:.1f}, "
              f"min {v['names_min']})")
    out = {"what": "KP-036 stage 1, count-only (R2): membership counts and names; no price, return, funding rate or "
                   "signal read for a reading", "rows_dropped_at_cut": store.dropped,
           "crypto_perpetuals_with_bars": len(store.acts), "months": months, "arena_b_first": bfirst,
           "dev_decisions": int(len(dd)), "first_decision": str(g[dd[0]]), "last_decision": str(g[dd[-1]]),
           "tripwire_forecast": trip, "tripwire_registered_defaults_stage1b": trip_reg, "per_year": yearly, "arena_a_names_by_half_year": halves,
           "arena_b_names_by_half_year": bnames, "renames": renames, "per_decision": rows,
           "seconds": round(time.time() - t0, 1)}
    OUT.write_text(json.dumps(out, indent=1, sort_keys=True) + "\n", encoding="ascii", newline="\n")
    print(f"arena B first month with >= 10: {bfirst}")
    print(f"DEV decisions {len(dd)} ({g[dd[0]]} .. {g[dd[-1]]})")
    for k, v in trip.items():
        print(f"  {k}: {v}")
    for lab, v in halves.items():
        print(f"  arena A names {lab}: {v['n']}")
    for lab, v in bnames.items():
        print(f"  arena B names {lab}: {v['n']}")
    for y, v in yearly.items():
        print(f"  {y}: {v}")
    print(f"wrote {OUT.name} in {out['seconds']} s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
