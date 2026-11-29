"""KP-033, generation 7, round 1, STAGE 2 entry point (NOT run in stage 1). One evaluation per call, logged first.

    .venv\\Scripts\\python.exe -I studies\\kp033\\g7_run.py --coverage    (first: venue counts and the tripwire)
    .venv\\Scripts\\python.exe -I studies\\kp033\\g7_run.py <program stem> [--label default|corner08|corner12]
    .venv\\Scripts\\python.exe -I studies\\kp033\\g7_run.py --summary

--coverage (once, after the fetch, before the first evaluation; counts only, no book, no return; written to
studies/kp033/g7_coverage.json): per venue and market the bars kept, the DEV hours without a bar, the hours dropped by
the ceiling and the cleaning; per kernel row of DEV whether each venue's ratio is known (as of at most 6 hours) and
the aggregate; and THE TRIPWIRE (KP-033): for each registered program, from the masks alone (g7_eval.
decisions_without_input), the DEV daily decisions at which the book would have no input. Above 10% for any program:
"stop": true, and every evaluation is refused for a ruling. No evaluation runs before the file exists.

Each evaluation: the memory floor (1,000,000 KB physical, 4,000,000 KB commit); the sha256 of every study file; the
kernel's core frames under the dev_end ceiling; the venue bars from _build/kp033/raw (g7_venues.VenueStore); then, in
this order: the kernel's stage 1 (omr.pipeline.stage1); the study's truncation test (g7_eval.truncation_test: 6 fixed
+ 2 random cuts; a failure makes the run VOID: no reading); every reading the core sandbox prints (g7_eval.measure);
for a default the items S0 to S3, for the control S4, for the stale copy S5, for a corner S6; one row appended to
studies/kp033/run_log.jsonl (flushed, fsynced) BEFORE anything is printed.
Budget and order (PLAN version 1 and ruling C4): H1's default; only if it meets S0 to S3: control A; only if H1 beat
control A by 1.000: control B; only if H1 beat control B by 1.000: the stale copy, the 0.8 corner, the 1.2 corner, in
that order, stopping at the first failed item. S4 is read on the smaller of the two differences. Nothing is re-run; at
most 6 evaluations by this order (the cap of KP-033 is 14).

    .venv\\Scripts\\python.exe -I studies\\kp033\\g7_run.py --harness     (ruling C7, BEFORE --coverage)

--harness: one logged core program of generation 6 that reads neither slot column (gen006_wick_rejection: open, high,
low and close only, and a book that leaned to one side, so that the average exposure is a real comparison) is run
through this study's own path (g7_eval: the kernel's stage 1 with 24 cuts and the core engine) on the kernel's DEV
frames with the two slot columns replaced as for H1: the real venue slots when the fetched bars exist, made-up values
otherwise (stage 1b only). Its DEV Sharpe, direction changes and rebalances must equal its row in
ledger/sandbox_log.jsonl (read only; the row of the same program, parameters and kernel hash), and its average net and
gross exposure, costs, funding and the 2020, 2021 and 2022 year Sharpes must equal the numbers that sandbox run printed
(generations/gen006/PLAN.md, run log row 4; the log row does not hold them), at three decimals (costs and funding at
the four printed). Written to studies/kp033/g7_harness.json (venue slots) or g7_harness_stage1b.json (made-up slots).
A difference: "stop", and --coverage and every evaluation are refused. Not one of the evaluations; no ledger row.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import secrets
import sys
import time
import traceback
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for p in (str(ROOT), str(HERE)):
    if p not in sys.path:
        sys.path.insert(0, p)

import numpy as np  # noqa: E402

from omr import constants as C  # noqa: E402
from omr import kernel_lock  # noqa: E402
from omr import lang as L  # noqa: E402
from omr import pipeline as PL  # noqa: E402

import g7_eval as EV  # noqa: E402
import g7_fields as F  # noqa: E402
import g7_venues as V  # noqa: E402

RUN_LOG = HERE / "run_log.jsonl"
COVERAGE = HERE / "g7_coverage.json"
PROGS = HERE / "programs"
CAP = 14
TRIPWIRE = 0.10
CORNERS = {"corner08": {"m": 2, "n": 22, "k": 1.6}, "corner12": {"m": 4, "n": 34, "k": 2.4}}
H1 = "kp033_h1_venue_gap"
CTL_A, CTL_B, STALE = "kp033_h1_venue_gap_ctl", "kp033_h1_venue_gap_ctlx", "kp033_h1_venue_gap_stale"
REGISTERED = {
    H1: {"id": "H1", "role": "hypothesis", "controls": (CTL_A, CTL_B), "stale": STALE},
    CTL_A: {"id": "H1-control-A", "role": "control", "of": H1},
    CTL_B: {"id": "H1-control-B", "role": "control", "of": H1},
    STALE: {"id": "H1-stale", "role": "stale", "of": H1},
}
ORDER = [(CTL_A, "default", "control_vs_idea"), (CTL_B, "default", "control_vs_idea"), (STALE, "default", "stale_vs_idea"),
         (H1, "corner08", "corner_ok"), (H1, "corner12", "corner_ok")]
HARNESS = HERE / "g7_harness.json"
HARNESS_1B = HERE / "g7_harness_stage1b.json"
HARNESS_PROG = "gen006_wick_rejection"
# printed by the same sandbox run and tabled in generations/gen006/PLAN.md, run log (round 1), row 4 (C-05)
HARNESS_PRINTED = {"avg_net": 0.338, "avg_gross": 0.642, "costs": 0.2479, "funding_paid": 0.2550,
                   "years": {2020: 0.517, 2021: 0.436, 2022: -1.007}}


def read_log(path: Path) -> list:
    if not path.exists():
        return []
    return [json.loads(x) for x in path.read_text(encoding="ascii").splitlines() if x.strip()]


def append(path: Path, row: dict) -> None:
    line = json.dumps(row, sort_keys=True, allow_nan=False)
    line.encode("ascii")
    with open(path, "a", encoding="ascii", newline="\n") as f:
        f.write(line + "\n")
        f.flush()
        os.fsync(f.fileno())


def _last(rows, stem, label, statuses=("ok",)):
    hit = [r for r in rows if r.get("program") == stem and r.get("label") == label and r.get("status") in statuses
           and not r.get("synthetic")]
    return hit[-1] if hit else None


def params_of(prog, stem: str, label: str) -> dict:
    p = L.default_params(prog)
    if label == "default":
        return p
    if REGISTERED[stem]["role"] != "hypothesis" or label not in CORNERS:
        raise SystemExit(f"{stem}: no registered configuration {label!r}")
    for k, v in CORNERS[label].items():
        q = prog.params[k]
        if not (q.low <= v <= q.high):
            raise SystemExit(f"{stem} {label}: {k}={v} outside the declared range")
        p[k] = int(v) if q.is_int else float(v)
    return p


def budget_check(rows: list, stem: str, label: str) -> None:
    """The order and budget of PLAN version 1; nothing is ever re-run (raises SystemExit when not allowed now)."""
    real = [r for r in rows if not r.get("synthetic")]
    if len(real) >= CAP:
        raise SystemExit(f"the cap of {CAP} evaluations is reached")
    if any(r.get("program") == stem and r.get("label") == label for r in real):
        raise SystemExit(f"{stem} {label} was already evaluated: nothing is re-run")
    spec = REGISTERED[stem]
    if spec["role"] == "hypothesis" and label == "default":
        return
    h = _last(rows, H1, "default")
    if h is None or not h.get("screen", {}).get("pass"):
        raise SystemExit("only after H1's default met S0 to S3")
    for prog_, lab_, key in ORDER:
        if (prog_, lab_) == (stem, label):
            return
        r = _last(rows, prog_, lab_)
        if r is None:
            raise SystemExit(f"{prog_} {lab_} comes first")
        ok = r.get(key)
        ok = ok.get("pass") if isinstance(ok, dict) else ok
        if not ok:
            raise SystemExit(f"{prog_} {lab_} failed its item: H1's runs stop there")
    raise SystemExit(f"not a registered run: {stem} {label}")


def harness_gate(path: Path = HARNESS) -> None:
    """Refuses --coverage and every evaluation before the harness check passed on the real venue slots (ruling C7)."""
    if not path.exists():
        raise SystemExit("run --harness first (ruling C7: the harness check comes before the coverage step)")
    h = json.loads(path.read_text(encoding="ascii"))
    if h.get("stop") is not False or h.get("slots") != "venue":
        raise SystemExit(f"STOP: the harness check did not pass on the venue slots ({h.get('reasons')}); report")


def harness(kframes: dict, liq: dict, venues, out_path=None, logged_row=None, stage1_cuts: int = C.TRUNCATION_CUTS,
            seed: int = 20261129) -> dict:
    """Ruling C7 (module docstring). venues: a store with the fetched bars, or None for made-up slots (stage 1b and
    the synthetic test). logged_row: the sandbox log's row (None: read from ledger/sandbox_log.jsonl)."""
    t0 = time.time()
    prog = L.parse_file(ROOT / "strategies" / f"{HARNESS_PROG}.omr")
    params = L.default_params(prog)
    real_venue = venues is not None and all(venues.bars(v, m) is not None for v, ms in V.MARKETS.items() for m in ms)
    if real_venue:
        sf = F.study_frames(kframes, venues, "hypothesis")
        slots = "venue"
    else:
        rng = np.random.default_rng(seed)
        sf = {}
        for s, f in kframes.items():
            g = f.copy()
            for col in ("volume", "taker_buy_volume"):
                v = np.exp(rng.normal(0.0, 1.0, len(g)))
                v[rng.random(len(g)) < 0.05] = np.nan
                g[col] = v
            sf[s] = g
        slots = "made-up"
    replaced = any(not np.array_equal(sf[s][c].to_numpy(dtype=np.float64), kframes[s][c].to_numpy(dtype=np.float64),
                                      equal_nan=True) for s in C.CORE for c in ("volume", "taker_buy_volume"))
    s1, st1 = EV.stage1(prog, params, sf, cuts=stage1_cuts)
    r = EV.measure(sf, liq, s1) if st1.get("code") != "kernel_fault" else {}
    if logged_row is None:
        kh = kernel_lock.require_kernel()["combined"]
        rows = [json.loads(x) for x in (ROOT / "ledger" / "sandbox_log.jsonl").read_text(encoding="ascii").splitlines()
                if x.strip()]
        hit = [x for x in rows if x.get("program") == HARNESS_PROG and x.get("status") == "ok" and x.get("stage1") == "full"
               and x.get("params") == params and x.get("kernel_hash") == kh]
        logged_row = hit[-1] if hit else {}
    ys = {y["year"]: y["sharpe"] for y in r.get("per_year", [])}
    cmp = []

    def add(name, logged, got, nd=3):
        same = isinstance(logged, (int, float)) and isinstance(got, (int, float)) and round(got, nd) == round(logged, nd)
        cmp.append({"reading": name, "logged": logged, "reproduced": got, "decimals": nd, "equal": bool(same)})
    add("dev_sharpe (sandbox log)", logged_row.get("dev_sharpe"), r.get("dev_sharpe"))
    add("direction_changes_dev (sandbox log)", logged_row.get("direction_changes_dev"), r.get("direction_changes_dev"), 0)
    add("rebalances (sandbox log)", logged_row.get("rebalances"), r.get("rebalances"), 0)
    add("avg_net (printed)", HARNESS_PRINTED["avg_net"], r.get("avg_net"))
    add("avg_gross (printed)", HARNESS_PRINTED["avg_gross"], r.get("avg_gross"))
    add("costs (printed)", HARNESS_PRINTED["costs"], r.get("costs"), 4)
    add("funding_paid (printed)", HARNESS_PRINTED["funding_paid"], r.get("funding_paid"), 4)
    for y, v in HARNESS_PRINTED["years"].items():
        add(f"year {y} sharpe (printed)", v, ys.get(y))
    reasons = [c["reading"] for c in cmp if not c["equal"]]
    if not replaced:
        reasons.append("the slot columns were not replaced")
    if st1.get("code") is not None:
        reasons.append(f"stage 1: {st1}")
    out = {"at": EV.now_utc(), "program": HARNESS_PROG, "params": params, "slots": slots, "slots_replaced": replaced,
           "stage1": st1, "logged_row_at": logged_row.get("at"), "compare": cmp, "stop": bool(reasons),
           "reasons": reasons, "seconds": round(time.time() - t0, 1), "study_hashes": EV.study_hashes()}
    if out_path is not None:
        Path(out_path).write_text(json.dumps(out, indent=1, sort_keys=True) + "\n", encoding="ascii", newline="\n")
    for c in cmp:
        print(f"  {c['reading']:40s} logged {c['logged']!s:>22s}  reproduced {c['reproduced']!s:>22s}  "
              f"{'EQUAL' if c['equal'] else 'DIFFERENT'} at {c['decimals']} decimals")
    print(f"harness ({slots} slots): " + ("STOP: " + str(reasons) if reasons else "every reading equal"))
    return out


def coverage_gate(path: Path = COVERAGE) -> None:
    if not path.exists():
        raise SystemExit("run --coverage first (the venue counts and the tripwire come before the first evaluation)")
    cov = json.loads(path.read_text(encoding="ascii"))
    if cov.get("stop") is not False:
        raise SystemExit(f"STOP: the tripwire is set ({cov.get('reasons')}); report to the coordinator")


def evaluate_and_log(stem: str, label: str, kframes: dict, liq: dict, venues, log_path: Path = RUN_LOG,
                     stage1_cuts: int = C.TRUNCATION_CUTS, check_memory: bool = True, synthetic: bool = False) -> dict:
    t0 = time.time()
    spec = REGISTERED[stem]
    which = F.SLOT_MAPS[stem]
    path = PROGS / f"{stem}.omr"
    prog = L.parse_file(path)
    params = params_of(prog, stem, label)
    mem = EV.memory_kb()
    row = {"at": EV.now_utc(), "study": "KP-033", "generation": 7, "round": 1, "id": spec["id"], "program": stem,
           "role": spec["role"], "label": label, "params": params, "synthetic": bool(synthetic), "memory_kb": mem,
           "study_hashes": EV.study_hashes(), "program_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
           "canonical_sha256": hashlib.sha256(prog.canonical.encode("ascii")).hexdigest(),
           "lookback_hours": int(prog.lookback_hours), "kernel_hash": kernel_lock.kernel_hash(),
           "versions": EV.versions(), "slots": which, "margin_rows": F.MARGIN_ROWS, "stale_hours": F.STALE_HOURS}
    if check_memory and not ((mem.get("phys_kb") or 0) >= 1_000_000 and (mem.get("commit_kb") or 0) >= 4_000_000):
        raise SystemExit(f"memory below the floor: {mem}")
    try:
        sf = F.study_frames(kframes, venues, which)
        s1, st1 = EV.stage1(prog, params, sf, cuts=stage1_cuts)
        row["stage1"] = st1
        if st1.get("code") == "kernel_fault":
            row["status"] = "kernel_fault"
        else:
            seed = secrets.randbits(63)
            cuts = EV.truncation_cuts(s1["grid"], np.random.default_rng(seed))
            tt = EV.truncation_test(prog, params, kframes, venues, which, s1, cuts)
            row["truncation_test"] = dict(tt, seed=str(seed))
            if not tt["pass"]:
                row["status"] = "void"
            else:
                r = EV.measure(sf, liq, s1)
                row["readings"] = r
                row["n_over_g"] = (abs(r["avg_net"]) / r["avg_gross"]) if r.get("avg_gross") else None
                if spec["role"] == "hypothesis" and label == "default":
                    row["screen"] = EV.screen(r, st1)
                elif spec["role"] == "hypothesis":
                    row["corner_ok"] = EV.corner_ok(r)
                else:
                    h = _last(read_log(log_path), H1, "default")
                    if h is None:
                        row["why"] = "no H1 default row"
                    elif spec["role"] == "control":
                        row["control_vs_idea"] = EV.control_ok(h["readings"], r)
                    else:
                        row["stale_vs_idea"] = EV.stale_ok(h["readings"], r)
                row["status"] = "ok"
        row["venue_counts"] = {f"{k[0]}:{k[1]}": v for k, v in getattr(venues, "counts", {}).items()}
    except Exception as e:
        row["status"] = "error"
        row["error"] = f"{type(e).__name__}: {str(e)[:300]}"
        row["seconds"] = round(time.time() - t0, 1)
        append(log_path, row)
        traceback.print_exc()
        raise
    row["seconds"] = round(time.time() - t0, 1)
    append(log_path, row)
    return row


def show(row: dict) -> None:
    print(f"{row['id']} {row['program']} {row['label']} {row['params']}: status {row['status']} ({row.get('seconds')} s)")
    print(f"  kernel stage 1: {row.get('stage1')}")
    tt = row.get("truncation_test")
    if tt:
        print(f"  truncation test: {'PASS' if tt['pass'] else 'FAIL -> VOID'} over {len(tt['cuts'])} cuts")
    r = row.get("readings")
    if not r:
        return
    print(f"  DEV Sharpe {r['dev_sharpe']}  PSR(0) {r['psr0']}  total {r['total_return']}  maxDD {r['max_drawdown']}")
    print(f"  rebalances {r['rebalances']}  avg gross {r['avg_gross']}  avg net {r['avg_net']}  funding paid "
          f"{r['funding_paid']}  costs {r['costs']}  liquidated {r['liquidated']}")
    print(f"  benchmark DEV Sharpe {r['bench_dev_sharpe']}  maxDD {r['bench_max_drawdown']}")
    for y in r["per_year"]:
        print(f"  {y['year']}  {y['n_days']:5d}  return {y['return']}  sharpe {y['sharpe']}  maxDD {y['max_drawdown']}")
    for k in ("screen", "corner_ok", "control_vs_idea", "stale_vs_idea"):
        if k in row:
            print(f"  {k}: {row[k]}")


def coverage(kframes: dict, venues, out_path=COVERAGE) -> dict:
    """Venue counts and the tripwire (module docstring). Counts and known masks only; no value is read or printed."""
    grid = PL.core_grid(kframes, C.CORE)
    dev = (grid >= EV.T(C.DEV_START)) & (grid <= EV.T(C.DEV_END))
    dev_hours = grid[dev]
    per = {}
    for venue, mkts in V.MARKETS.items():
        for m in mkts:
            b = venues.bars(venue, m)
            have = set() if b is None else set(b.index.asi8.tolist())
            missing = [t for t in dev_hours.asi8.tolist() if t not in have]
            per[f"{venue}:{m}"] = dict(venues.counts.get((venue, m), {}), dev_hours=int(len(dev_hours)),
                                       dev_hours_without_bar=int(len(missing)))
    d = F.detail(kframes, venues)
    di = d["index"]
    mask = (di >= EV.T(C.DEV_START)) & (di <= EV.T(C.DEV_END))
    known = {"upbit": int(d["ok_upbit"][mask].sum()), "deribit": int(d["ok_deribit"][mask].sum()),
             "aggregate": int(d["known"][mask].sum()), "control_reference": int(d["known_ctl"][mask].sum()),
             "control_b_index": int(d["known_ctlx"][mask].sum()),
             "control_b_index_missing_where_h1_known": int((d["known"] & ~d["known_ctlx"])[mask].sum()),
             "dev_rows": int(mask.sum()),
             "asof_filled_upbit": int(((d["age_upbit"] > 0) & d["ok_upbit"])[mask].sum()),
             "asof_filled_deribit": int(((d["age_deribit"] > 0) & d["ok_deribit"])[mask].sum())}
    trip, reasons = {}, []
    for stem in REGISTERED:
        prog = L.parse_file(PROGS / f"{stem}.omr")
        t = EV.decisions_without_input(prog, L.default_params(prog), kframes, venues, F.SLOT_MAPS[stem])
        trip[stem] = {k: t[k] for k in ("decisions", "without_input", "share", "first_known_decision")}
        trip[stem]["days_without_input_first20"] = t["days_without_input"][:20]
        if t["share"] is None or t["share"] > TRIPWIRE:
            reasons.append(f"{stem}: {t['without_input']} of {t['decisions']} DEV decisions without input "
                           f"(share {t['share']}) > {TRIPWIRE}")
    lost_b = trip[CTL_B]["without_input"] - trip[H1]["without_input"]
    out = {"at": EV.now_utc(), "margin_rows": F.MARGIN_ROWS, "stale_hours": F.STALE_HOURS, "tripwire": TRIPWIRE,
           "venues": per, "known_rows": known, "decisions": trip,
           "control_b_decisions_lost_to_index_gaps": int(lost_b), "stop": bool(reasons), "reasons": reasons}
    if out_path is not None:
        Path(out_path).write_text(json.dumps(out, indent=1, sort_keys=True) + "\n", encoding="ascii", newline="\n")
    print(json.dumps({"venues": per, "known_rows": known}, sort_keys=True))
    for s, t in trip.items():
        print(f"{s}: {t['without_input']} of {t['decisions']} DEV decisions without input (share {t['share']})")
    print(f"STOP: {reasons} -> report to the coordinator; no evaluation will run" if reasons else
          "no tripwire set: the runs may go on")
    return out


def summarize(path: Path = RUN_LOG) -> dict:
    rows = read_log(path)
    d = _last(rows, H1, "default")
    ca, cb = _last(rows, CTL_A, "default"), _last(rows, CTL_B, "default")
    s = _last(rows, STALE, "default")
    c8, c12 = _last(rows, H1, "corner08"), _last(rows, H1, "corner12")
    ma = None if ca is None else (ca.get("control_vs_idea") or {}).get("margin")
    mb = None if cb is None else (cb.get("control_vs_idea") or {}).get("margin")
    v = {"S0_S3": None if d is None else d["screen"]["pass"],
         "first_failed": None if d is None else d["screen"]["first_failed"],
         "S4_control_A": None if ca is None else (ca.get("control_vs_idea") or {}).get("pass"),
         "S4_control_B": None if cb is None else (cb.get("control_vs_idea") or {}).get("pass"),
         "S4_smaller_difference": None if ma is None or mb is None else min(ma, mb),
         "S5_stale": None if s is None else (s.get("stale_vs_idea") or {}).get("pass"),
         "S6_corner08": None if c8 is None else c8.get("corner_ok"),
         "S6_corner12": None if c12 is None else c12.get("corner_ok")}
    v["S4"] = bool(v["S4_control_A"] and v["S4_control_B"])
    v["survives_S0_S6"] = bool(v["S0_S3"] and v["S4"] and v["S5_stale"] and v["S6_corner08"] and v["S6_corner12"])
    print(f"{sum(1 for r in rows if not r.get('synthetic'))} evaluations logged (cap {CAP})")
    print(f"H1: {v}")
    print("a survivor of S0 to S6 goes to the coordinator's reading (S7); it is not a result" if v["survives_S0_S6"]
          else "no survivor: by the rule fixed in KP-033 the study closes with no pass")
    return v


def main(argv=None):
    ap = argparse.ArgumentParser(prog="g7_run.py")
    ap.add_argument("program", nargs="?")
    ap.add_argument("--label", default="default", choices=("default", "corner08", "corner12"))
    ap.add_argument("--summary", action="store_true")
    ap.add_argument("--coverage", action="store_true")
    ap.add_argument("--harness", action="store_true", help="ruling C7: before --coverage")
    ap.add_argument("--harness-made-up", dest="harness_made_up", action="store_true",
                    help="stage 1b only: the harness with made-up slots on the kernel's DEV frames")
    a = ap.parse_args(argv)
    if a.summary:
        summarize()
        return
    mem = EV.memory_kb()
    if not ((mem.get("phys_kb") or 0) >= 1_000_000 and (mem.get("commit_kb") or 0) >= 4_000_000):
        raise SystemExit(f"memory below the floor: {mem}")
    if a.harness_made_up:
        kframes, liq = EV.load_kernel_core()
        harness(kframes, liq, None, out_path=HARNESS_1B)
        return
    if not V.RAW.is_dir():
        raise SystemExit(f"no venue folder {V.RAW}: stage 2's fetch has not run")
    kframes, liq = EV.load_kernel_core()
    if a.harness:
        ven = V.VenueStore()
        if not all(ven.bars(v, m) is not None for v, ms in V.MARKETS.items() for m in ms):
            raise SystemExit("the harness of stage 2 needs the fetched bars of all four markets")
        harness(kframes, liq, ven, out_path=HARNESS)
        return
    harness_gate()
    if a.coverage:
        coverage(kframes, V.VenueStore())
        return
    if a.program not in REGISTERED:
        raise SystemExit(f"not a registered study program: {a.program}")
    coverage_gate()
    budget_check(read_log(RUN_LOG), a.program, a.label)
    row = evaluate_and_log(a.program, a.label, kframes, liq, V.VenueStore())
    show(row)


if __name__ == "__main__":
    main()
