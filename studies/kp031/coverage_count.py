"""KP-031 stage 0, A4: the coverage count for the page views (no view count is used or fetched).

    .venv\\Scripts\\python.exe -I -B studies\\kp031\\coverage_count.py

The kernel's own in-play masks on DEV, under the DEV ceiling, exactly as studies/kp030/kp030_run.py obtains them:
omr.upipeline.load_udata("dev_end"), then Blocked(ud, "top30", months=C.UNIVERSE_BLOCK_MONTHS) and
Blocked(ud, "next30", months=C.UNIVERSE_BLOCK_MONTHS_G8), .inplay(); weekly decisions = DEV rows on Sunday 23:00 UTC
(as gen005_r1/flat_weeks.py). A decision "has a unit" when at least one coin of the band is in play there.

A coin in play at decision t "has a series" with history H when its article's series covers the H full UTC days
ending at the last day KNOWN at t. Known (KP-031's data rule): a day's count is known from the bar opening one full
day after the day ends, so at a Sunday 23:00 decision the last known day is the Friday. The series starts at the
later of 2020-05-01 (the page views' change of definition of 2020-04-29) and the article's start, read three ways:
  L (literal brief): the page's first revision (any namespace, prop=revisions rvdir=newer rvlimit=1);
  M (article):       the time the page stood in the article namespace as an article (not draft/user page/redirect);
  T (title-stable):  M, and the TITLE holding the article at the last known day must have held it for the H days
                     (page views are per title; a rename inside the window breaks the series unless spliced).
  U (upper bound, not a reading of the rule): every coin with any article now (or flagged), creation dates ignored.
Each read twice: "strict" (status "article" only) and "broad" (also the 6 flagged judgement calls). R3: the one R3
case (CHZ's two candidate articles) is created after DEV in both forms, so counting it both ways changes nothing
(checked). The readings come from studies/kp031/article_map_dev.json (start_L, start_M, start_T).
KP-031's rule: PASS iff in top30 AND in next30 at least 10 coins have a series at >= 90% of the decisions that have a
unit, AND in top30 the mean count is >= 15. Output: studies/kp031/coverage_stage0.json (counts and DEV dates only).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for p in (str(ROOT), str(ROOT / "studies" / "kp029")):
    if p not in sys.path:
        sys.path.insert(0, p)

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from omr import constants as C  # noqa: E402
from omr import upipeline as UP  # noqa: E402
import kp029_eval as EV  # noqa: E402

FLOOR = pd.Timestamp("2020-05-01", tz="UTC")
HS = (7, 28, 56)
AFTER = "after 2022-06-30"


def ts(x):
    return None if x in (None, AFTER) else pd.Timestamp(x)


def first_full_day(t: pd.Timestamp) -> pd.Timestamp:
    d = t.normalize()
    return d if t == d else d + pd.Timedelta(days=1)


def coin_rules(amap: dict) -> dict:
    """{perp: {"status", "L", "M", "segs"}} from article_map_dev.json (the first article of each perpetual; the only
    R3 case, CHZ, has both of its articles after DEV). segs: the T restart dates (start of each title held in DEV)."""
    out = {}
    for perp, e in amap["perps"].items():
        if e["status"] == "none":
            out[perp] = {"status": e["status"], "L": None, "M": None, "segs": []}
            continue
        if perp == "CHZUSDT":
            assert e["start_L"] == AFTER and e["r3_second_candidate_start_L"] == AFTER, "R3 case no longer after DEV"
        segs = [("", ts(f)) for f in e["start_T"]]
        out[perp] = {"status": e["status"], "L": ts(e["start_L"]), "M": ts(e["start_M"]), "segs": segs}
    return out


def has_series(r: dict, mode: str, last_day: pd.Timestamp, H: int) -> bool:
    need_first = last_day - pd.Timedelta(days=H - 1)            # the first of the H days that must be covered
    if mode == "U":                                             # upper bound: any article now, dates ignored
        return r["status"] in ("article", "flagged")
    if mode == "L":
        st = r["L"]
    else:
        st = r["M"]
    if st is None:
        return False
    start = max(FLOOR, first_full_day(st))
    if mode == "T":
        held = [f for t, f in r["segs"] if f is not None and f <= last_day + pd.Timedelta(days=1)]
        if not held:
            return False
        start = max(start, first_full_day(max(held)))         # the title holding the article at the last known day
    return start <= need_first


def main():
    m = EV.memory_kb()
    if not EV.memory_ok(m):
        raise SystemExit(f"memory below the floor: {m}")
    amap = json.loads((HERE / "article_map_dev.json").read_text(encoding="ascii"))
    rules = coin_rules(amap)
    ud = UP.load_udata("dev_end", fields={"close"})
    if ud.end != UP.T(C.DEV_END):
        raise SystemExit("the kernel's data do not end at DEV end")
    result = {"made_from": "omr.upipeline.load_udata('dev_end'); Blocked(...).inplay(); article_map_dev.json",
              "floor": "2020-05-01", "last_known_day": "decision date minus 2 days (Friday for a Sunday 23:00 decision)",
              "H": list(HS), "bands": {}}
    for band, months in (("top30", C.UNIVERSE_BLOCK_MONTHS), ("next30", C.UNIVERSE_BLOCK_MONTHS_G8)):
        fp = UP.Blocked(ud, band, months=months, fields={"close"})
        ip = fp.inplay()
        grid = fp.grid
        s0, e0 = fp.pos(C.DEV_START), fp.pos(C.DEV_END)
        dec = [i for i in range(s0, e0 + 1) if grid[i].day_of_week == 6 and grid[i].hour == 23]
        unknown = sorted(set(fp.symbols) - set(rules))
        if unknown:
            raise SystemExit(f"{band}: symbols not in the article map: {unknown}")
        n_ip = [int(ip[i].sum()) for i in dec]
        unit = [k for k, i in enumerate(dec) if n_ip[k] >= 1]
        b = {"decisions_dev": len(dec), "decisions_with_unit": len(unit),
             "first_decision_with_unit": str(grid[dec[unit[0]]])[:10] if unit else None,
             "inplay_mean_over_unit": round(float(np.mean([n_ip[k] for k in unit])), 2) if unit else None,
             "decisions_with_unit_and_inplay_lt10": int(sum(1 for k in unit if n_ip[k] < 10)), "cells": {}}
        coins_ever = {}
        for H in HS:
            for mode in ("L", "M", "T", "U"):
                for scope in ("strict", "broad"):
                    ok_status = ("article",) if scope == "strict" else ("article", "flagged")
                    counts = []
                    for k in unit:
                        i = dec[k]
                        last_day = grid[i].normalize() - pd.Timedelta(days=2)
                        c = 0
                        for col in np.nonzero(ip[i])[0]:
                            perp = fp.symbols[col]
                            r = rules[perp]
                            if r["status"] in ok_status and has_series(r, mode, last_day, H):
                                c += 1
                                coins_ever.setdefault(f"{mode}-{scope}-H{H}", set()).add(perp)
                        counts.append(c)
                    arr = np.array(counts) if counts else np.zeros(0)
                    halves = {}
                    for k, cnt in zip(unit, counts):
                        d = grid[dec[k]]
                        key = f"{d.year}H{1 if d.month <= 6 else 2}"
                        halves.setdefault(key, []).append(cnt)
                    b["cells"][f"H{H}-{mode}-{scope}"] = {
                        "mean": round(float(arr.mean()), 2) if len(arr) else None,
                        "min": int(arr.min()) if len(arr) else None, "max": int(arr.max()) if len(arr) else None,
                        "share_ge10": round(float((arr >= 10).mean()), 4) if len(arr) else None,
                        "share_ge15": round(float((arr >= 15).mean()), 4) if len(arr) else None,
                        "n_ge10": int((arr >= 10).sum()), "n_lt10": int((arr < 10).sum()),
                        "mean_by_half_year": {h: round(float(np.mean(v)), 2) for h, v in sorted(halves.items())},
                        "coins_with_a_series_ever": len(coins_ever.get(f"{mode}-{scope}-H{H}", set()))}
        result["bands"][band] = b
        print(f"== {band}: {b['decisions_dev']} DEV decisions, {b['decisions_with_unit']} with a unit (first "
              f"{b['first_decision_with_unit']}), in play mean {b['inplay_mean_over_unit']}, with a unit but in play "
              f"< 10: {b['decisions_with_unit_and_inplay_lt10']}")
        for key, v in b["cells"].items():
            print(f"   {key:16s} mean {v['mean']:6.2f}  min {v['min']:2d}  max {v['max']:2d}  >=10 {v['share_ge10']:.4f}"
                  f"  >=15 {v['share_ge15']:.4f}  coins ever {v['coins_with_a_series_ever']:2d}  by half {v['mean_by_half_year']}")
        del fp, ip
    verdict = {}
    for H in HS:
        for mode in ("L", "M", "T", "U"):
            for scope in ("strict", "broad"):
                key = f"H{H}-{mode}-{scope}"
                t, n = result["bands"]["top30"]["cells"][key], result["bands"]["next30"]["cells"][key]
                ok = (t["share_ge10"] >= 0.90) and (n["share_ge10"] >= 0.90) and (t["mean"] >= 15)
                verdict[key] = {"PASS": bool(ok), "top30_share_ge10": t["share_ge10"], "next30_share_ge10": n["share_ge10"],
                                "top30_mean": t["mean"]}
    result["verdict"] = verdict
    result["any_pass"] = any(v["PASS"] for v in verdict.values())
    (HERE / "coverage_stage0.json").write_text(json.dumps(result, indent=1, sort_keys=True) + "\n", encoding="ascii",
                                               newline="\n")
    print("verdict:", {k: v["PASS"] for k, v in verdict.items()})
    print("any variant passing:", result["any_pass"])


if __name__ == "__main__":
    main()
