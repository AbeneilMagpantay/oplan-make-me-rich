"""KP-030 premise study, STAGE 2 entry point (NOT run in stage 1). One evaluation per call, logged before printed.

    .venv\\Scripts\\python.exe -I studies\\kp030\\kp030_run.py --coverage    (first: minute data counts, tripwire)
    .venv\\Scripts\\python.exe -I studies\\kp030\\kp030_run.py <program stem> [--label default|corner08|corner12]
                                                              [--reserve]
    .venv\\Scripts\\python.exe -I studies\\kp030\\kp030_run.py --summary

--coverage (once, after the download, before the first evaluation; counts only, no book, no return; written to
studies/kp030/m1_coverage.json): per perpetual of studies/kp029/spot_symbols.json, on its IN-PLAY hours (the kernel's
mask, top30 and next30, DEV): in-play hours, hours with all 60 minutes, hours with missing minutes filled as zero
(1 to 59 rows, guard passed), hours with no minute row, hours without a stored file, hours failing the consistency
guard on quote volume and on the close; the pairs worst hit. TRIPWIRE (KP-030, made stricter): if more than 0.5% of
in-play coin-hours are unknown for the minute series (guard failures plus hours without a file), "stop": true is
written and every evaluation is refused, for a report to the coordinator. No evaluation runs before the file exists.

Each evaluation: the memory floor (1,000,000 KB physical, 4,000,000 KB commit); the sha256 of every study file and
of the reused KP-029 files; the kernel's perpetual rows under the dev_end ceiling (omr.upipeline.load_udata); the
minute pieces from _build/kp030_study/m1 (kp030_minute.MinuteStore: checksum at read, no month after 2022-06, no
minute row after 2022-06-30 23:59); then, in this order:
  1. the kernel's stage 1 on the study program (kp029_eval.stage1 -> omr.upipeline.stage1_u);
  2. the study's truncation test (kp030_eval.truncation_test: 6 fixed + 2 random cuts, perpetual rows and minute
     pieces rebuilt from rows up to each cut); a failure makes the run VOID: no reading is computed;
  3. every reading (kp029_eval.measure) and the screen W1..W8 (kp029_eval.screen, floor before costs 1.85); for a
     corner the corner rule, for a control the margin of 0.5 against its hypothesis's default;
  4. one row appended to studies/kp030/run_log.jsonl (flushed, fsynced) BEFORE anything is printed; a run that faults
     or raises writes its row too (status kernel_fault / void / error).
Budget and order (PLAN version 1): three hypotheses, H-M1, H-M2, H-M3, one default each; for a hypothesis that passed
the screen at its default: its control, then the 0.8 corner, then the 1.2 corner, stopping at the first failure (at
most 9); a re-run only after a void or error row, with --reserve (2 at most); CAP 14 evaluations in all.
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
from omr import upipeline as UP  # noqa: E402

import kp030_eval as EV  # noqa: E402
import kp030_features as F  # noqa: E402
import kp030_minute as M  # noqa: E402

RUN_LOG = HERE / "run_log.jsonl"
COVERAGE = HERE / "m1_coverage.json"
PROGS = HERE / "programs"
PLAN_SYMBOLS = ROOT / "studies" / "kp029" / "spot_symbols.json"
RESERVE_MAX = 2
CAP = 14                                  # 3 defaults + at most 9 control and corner runs + 2 in reserve
TRIPWIRE_SHARE = 0.005                    # KP-030: more than 0.5% of in-play coin-hours unknown -> stop
_C2 = {"corner08": {"k": 6, "nb": 34}, "corner12": {"k": 8, "nb": 50}}
_C3 = {"corner08": {"k": 6, "n": 22, "nb": 34}, "corner12": {"k": 8, "n": 34, "nb": 50}}
REGISTERED = {   # PLAN version 1: the hypotheses in run order, their controls and corners (rule S10)
    "kp030_hm1_signed_jumps": {"id": "H-M1", "role": "hypothesis", "control": "kp030_cm1_signed_jumps_hourly",
                               "corners": _C2},
    "kp030_hm2_impact_shock": {"id": "H-M2", "role": "hypothesis", "control": "kp030_cm2_impact_shock_hourly",
                               "corners": _C3},
    "kp030_hm3_buy_bunching": {"id": "H-M3", "role": "hypothesis", "control": "kp030_cm3_buy_bunching_hourly",
                               "corners": _C2},
    "kp030_cm1_signed_jumps_hourly": {"id": "C-M1", "role": "control", "of": "kp030_hm1_signed_jumps"},
    "kp030_cm2_impact_shock_hourly": {"id": "C-M2", "role": "control", "of": "kp030_hm2_impact_shock"},
    "kp030_cm3_buy_bunching_hourly": {"id": "C-M3", "role": "control", "of": "kp030_hm3_buy_bunching"},
}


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


def params_of(prog, stem: str, label: str) -> dict:
    p = L.default_params(prog)
    if label == "default":
        return p
    spec = REGISTERED[stem]
    if spec["role"] != "hypothesis" or label not in spec["corners"]:
        raise SystemExit(f"{stem}: no registered configuration {label!r}")
    for k, v in spec["corners"][label].items():
        q = prog.params[k]
        if not (q.low <= v <= q.high):
            raise SystemExit(f"{stem} {label}: {k}={v} outside the declared range")
        p[k] = int(v) if q.is_int else float(v)
    return p


def _last(rows, stem, label, statuses=("ok",)):
    hit = [r for r in rows if r.get("program") == stem and r.get("label") == label and r.get("status") in statuses
           and not r.get("synthetic")]
    return hit[-1] if hit else None


def budget_check(rows: list, stem: str, label: str, reserve: bool) -> None:
    """The budget and order of PLAN version 1 (raises SystemExit when the call is not allowed now)."""
    spec = REGISTERED[stem]
    real = [r for r in rows if not r.get("synthetic")]
    if len(real) >= CAP:
        raise SystemExit(f"the cap of {CAP} evaluations is reached")
    if _last(rows, stem, label) is not None:
        raise SystemExit(f"{stem} {label} has already been evaluated (one evaluation per registered configuration)")
    if _last(rows, stem, label, ("void", "error", "kernel_fault")) is not None and not reserve:
        raise SystemExit(f"{stem} {label}: an earlier run is void/error; a re-run needs --reserve (an amendment first)")
    if reserve and sum(1 for r in real if r.get("reserve")) >= RESERVE_MAX:
        raise SystemExit("the reserve of 2 runs is spent")
    if spec["role"] == "control":
        h = _last(rows, spec["of"], "default")
        if h is None or not h.get("screen", {}).get("pass"):
            raise SystemExit(f"{stem}: its hypothesis has not passed the screen at its default")
    elif label == "corner08":
        h = _last(rows, stem, "default")
        c = _last(rows, spec["control"], "default")
        if h is None or not h.get("screen", {}).get("pass"):
            raise SystemExit(f"{stem}: corners only after the default passed the screen")
        if c is None or not (c.get("control_vs_hypothesis") or {}).get("pass"):
            raise SystemExit(f"{stem}: corners only after the control condition passed")
    elif label == "corner12":
        c8 = _last(rows, stem, "corner08")
        if c8 is None or not c8.get("corner_ok"):
            raise SystemExit(f"{stem}: the 1.2 corner only after the 0.8 corner passed")


def coverage_gate(path: Path = COVERAGE) -> None:
    """Refuses every evaluation before the coverage count, or when its tripwire is set."""
    if not path.exists():
        raise SystemExit("run --coverage first (the minute data counts come before the first evaluation)")
    cov = json.loads(path.read_text(encoding="ascii"))
    if cov.get("stop") is not False:
        raise SystemExit(f"STOP: the coverage tripwire is set ({cov.get('reasons')}); report to the coordinator")


def evaluate_and_log(stem: str, label: str, ud_kernel, store, log_path: Path = RUN_LOG,
                     stage1_cuts: int = C.TRUNCATION_CUTS, check_memory: bool = True, synthetic: bool = False,
                     reserve: bool = False) -> dict:
    """One evaluation of a registered study program; returns the logged row."""
    t0 = time.time()
    spec = REGISTERED[stem]
    slot_map = F.slot_map_of(stem)
    path = PROGS / f"{stem}.omr"
    prog = L.parse_file(path)
    params = params_of(prog, stem, label)
    mem = EV.memory_kb()
    row = {"at": EV.now_utc(), "study": "KP-030", "generation": 5, "round": 1, "hypothesis": spec["id"],
           "program": stem, "role": spec["role"], "label": label, "params": params, "synthetic": bool(synthetic),
           "reserve": bool(reserve), "memory_kb": mem, "study_hashes": EV.study_hashes(),
           "program_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
           "canonical_sha256": hashlib.sha256(prog.canonical.encode("ascii")).hexdigest(),
           "lookback_hours": int(prog.lookback_hours), "kernel_hash": kernel_lock.kernel_hash(),
           "versions": EV.versions(), "guard_tol": F.GUARD_TOL, "slot_map": slot_map}
    if check_memory and not EV.memory_ok(mem):
        raise SystemExit(f"memory below the floor (physical {mem['phys_kb']} KB, commit {mem['commit_kb']} KB): not run")
    try:
        sud = F.study_udata(ud_kernel, store, slot_map)
        s1, st1 = EV.stage1(prog, params, sud, cuts=stage1_cuts)
        row["stage1"] = st1
        if st1.get("code") == "kernel_fault":
            row["status"] = "kernel_fault"
        else:
            seed = secrets.randbits(63)
            cuts = EV.truncation_cuts(s1["grid"], np.random.default_rng(seed))
            tt = EV.truncation_test(prog, params, ud_kernel, store, slot_map, s1, cuts)
            row["truncation_test"] = dict(tt, seed=str(seed))
            if not tt["pass"]:
                row["status"] = "void"
            else:
                r = EV.measure(prog, params, sud, s1, g6_lags=True, coverage=True)
                row["readings"] = r
                row["minute_known_share_inplay"] = r.get("spot_known_share_inplay")
                row["pre_cost"] = EV.pre_cost(r)
                row["screen"] = EV.screen(r, st1)
                if label != "default":
                    row["corner_ok"] = EV.corner_ok(r)
                if spec["role"] == "control":
                    h = _last(read_log(log_path), spec["of"], "default")
                    row["control_vs_hypothesis"] = (EV.control_ok(h["readings"], r) if h is not None
                                                    else {"pass": False, "why": "no hypothesis default row"})
                row["status"] = "ok"
        if hasattr(store, "dropped"):
            row["minute_rows_dropped_by_clean"] = int(sum(store.dropped.values()))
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
    print(f"{row['hypothesis']} {row['program']} {row['label']} {row['params']}: status {row['status']} "
          f"({row.get('seconds')} s)")
    print(f"  kernel stage 1: {row.get('stage1')}")
    tt = row.get("truncation_test")
    if tt:
        print(f"  truncation test: {'PASS' if tt['pass'] else 'FAIL -> VOID'} over {len(tt['cuts'])} cuts")
    r = row.get("readings")
    if not r:
        return
    print(f"  DEV Sharpe {r['dev_sharpe']}  G4 {r['g4_dev_sharpe']}  G2 {r['g2_dev_sharpe']}  pre-cost {row['pre_cost']}")
    print(f"  next30 {r['next30_dev_sharpe']} ({r['next30_code']})  speed {r['g6_memory_dev']}  paired "
          f"{r.get('g6_paired_dev')}")
    print(f"  years {[(y['year'], y['return'], y['sharpe']) for y in r['per_year']]}")
    print(f"  names held {r['names_held_avg']} of {r['names_inplay_avg']}  avg gross {r['avg_gross']}  "
          f"costs {r['costs']}  minute known {row.get('minute_known_share_inplay')}")
    sc = row["screen"]
    print(f"  screen: {'PASS' if sc['pass'] else 'fail at ' + str(sc['first_failed'])}  "
          + "  ".join(f"{k} {'P' if v['pass'] else 'F'}" for k, v in sc["items"].items()))
    if "corner_ok" in row:
        print(f"  corner rule (DEV Sharpe > 0 and G4 > 0): {'PASS' if row['corner_ok'] else 'FAIL'}")
    if "control_vs_hypothesis" in row:
        print(f"  control condition: {row['control_vs_hypothesis']}")


# ---------------------------------------------------------------- the coverage count (KP-030's data rules)
def inplay_rows(ud) -> dict:
    """{perpetual: in-play grid rows on DEV} over top30 and next30, by the kernel's own mask (Blocked.inplay)."""
    out = {}
    for band, months in (("top30", C.UNIVERSE_BLOCK_MONTHS), ("next30", C.UNIVERSE_BLOCK_MONTHS_G8)):
        fp = UP.Blocked(ud, band, months=months, fields={"close"})
        ip = fp.inplay()
        s0 = fp.pos(C.DEV_START)
        for k, s in enumerate(fp.symbols):
            rows = np.nonzero(ip[:, k])[0]
            rows = rows[rows >= s0]
            out[s] = np.union1d(out.get(s, np.zeros(0, dtype=np.int64)), rows)
        del fp, ip
    return out


def coverage(ud, store, perps: list, out_path=COVERAGE, inplay: dict | None = None) -> dict:
    """The coverage count and its tripwire (module docstring). perps: perpetual names; inplay: {perpetual: in-play
    grid rows} (tests pass their own; by default the kernel's mask)."""
    inplay = inplay_rows(ud) if inplay is None else inplay
    grid = ud.grid()
    per = {}
    keys = ("inplay_hours", "known", "all60", "filled_zero", "no_minute_row_known", "no_minute_row_unknown", "no_file",
            "guard_volume", "guard_close")
    for s in perps:
        rows = inplay.get(s, np.zeros(0, dtype=np.int64))
        kl = ud.tables(s)["klines"]
        d = F.series_detail(kl, store.pieces(s))
        pos = kl.index.get_indexer(grid[rows]) if len(rows) else np.zeros(0, dtype=np.int64)
        missing_rows = int((pos < 0).sum())
        pos = pos[pos >= 0]
        pick = lambda a: int(np.asarray(a, dtype=bool)[pos].sum())  # noqa: E731
        v = {"inplay_hours": int(len(pos)) + missing_rows, "known": pick(d["known"]), "all60": pick(d["all60"] & d["known"]),
             "filled_zero": pick(d["filled"] & d["known"]), "no_minute_row_known": pick(d["empty"] & d["known"]),
             "no_minute_row_unknown": pick(d["empty"] & ~d["known"]), "no_file": pick(~d["has_file"]) + missing_rows,
             "guard_volume": pick(d["guard_volume"]), "guard_close": pick(d["guard_close"])}
        v["unknown"] = v["inplay_hours"] - v["known"]
        per[s] = v
    tot = {k: sum(v[k] for v in per.values()) for k in keys + ("unknown",)}
    share = (tot["unknown"] / tot["inplay_hours"]) if tot["inplay_hours"] else None
    worst = sorted(((v["unknown"], s) for s, v in per.items() if v["unknown"] > 0), reverse=True)[:15]
    reasons = []
    if not tot["inplay_hours"]:
        reasons.append("no in-play hours counted")
    elif share > TRIPWIRE_SHARE:
        reasons.append(f"{tot['unknown']} of {tot['inplay_hours']} in-play coin-hours unknown for the minute series "
                       f"(share {share:.5f} > {TRIPWIRE_SHARE}): the files and the kernel's table disagree in kind")
    out = {"at": EV.now_utc(), "guard_tol": F.GUARD_TOL, "tripwire_share": TRIPWIRE_SHARE, "pairs": len(per),
           "totals": tot, "unknown_share": share, "worst": [{"perp": s, "unknown": u} for u, s in worst],
           "minute_rows_dropped_by_clean": int(sum(getattr(store, "dropped", {}).values())),
           "stop": bool(reasons), "reasons": reasons, "per_perp": per}
    if out_path is not None:
        Path(out_path).write_text(json.dumps(out, indent=1, sort_keys=True) + "\n", encoding="ascii", newline="\n")
    print(f"in-play coin-hours {tot['inplay_hours']}: minute series known {tot['known']} (all 60 minutes "
          f"{tot['all60']}, missing minutes filled as zero {tot['filled_zero']}, no minute row and no volume "
          f"{tot['no_minute_row_known']}); unknown {tot['unknown']} (no file {tot['no_file']}, guard on volume "
          f"{tot['guard_volume']}, guard on close {tot['guard_close']}); share {share}")
    print(f"worst pairs: {[(w['perp'], w['unknown']) for w in out['worst']]}")
    print(f"STOP: {reasons} -> report to the coordinator; no evaluation will run" if reasons else
          "no tripwire set: the runs may go on")
    return out


def summarize(path: Path = RUN_LOG) -> dict:
    """The verdict per hypothesis from the log: PASS = screen at the default, control margin, both corners, every one
    of those runs with its truncation test passed (status ok)."""
    rows = read_log(path)
    out = {}
    for stem, spec in REGISTERED.items():
        if spec["role"] != "hypothesis":
            continue
        d = _last(rows, stem, "default")
        c = _last(rows, spec["control"], "default")
        c8, c12 = _last(rows, stem, "corner08"), _last(rows, stem, "corner12")
        v = {"default_screen": None if d is None else d["screen"]["pass"],
             "first_failed": None if d is None else d["screen"]["first_failed"],
             "control": None if c is None else (c.get("control_vs_hypothesis") or {}).get("pass"),
             "corner08": None if c8 is None else c8.get("corner_ok"),
             "corner12": None if c12 is None else c12.get("corner_ok")}
        v["PASS"] = bool(v["default_screen"] and v["control"] and v["corner08"] and v["corner12"])
        out[spec["id"]] = v
    n_eval = sum(1 for r in rows if not r.get("synthetic"))
    print(f"{n_eval} evaluations logged (cap {CAP})")
    for k, v in out.items():
        print(f"  {k}: {v}")
    print(f"hypotheses passing: {sum(1 for v in out.values() if v['PASS'])} of {len(out)}")
    return out


def plan_perps() -> list:
    plan = json.loads(PLAN_SYMBOLS.read_text(encoding="ascii"))
    return sorted(r["perp"] for r in plan["symbols"])


def main(argv=None):
    ap = argparse.ArgumentParser(prog="kp030_run.py")
    ap.add_argument("program", nargs="?")
    ap.add_argument("--label", default="default", choices=("default", "corner08", "corner12"))
    ap.add_argument("--reserve", action="store_true")
    ap.add_argument("--summary", action="store_true")
    ap.add_argument("--coverage", action="store_true", help="stage 2, before the first evaluation: minute data counts")
    a = ap.parse_args(argv)
    if a.summary:
        summarize()
        return
    if not M.M1_ROOT.is_dir():
        raise SystemExit(f"no one-minute folder {M.M1_ROOT}: stage 2's download has not run")
    if a.coverage:
        if not EV.memory_ok(EV.memory_kb()):
            raise SystemExit("memory below the floor")
        ud = UP.load_udata("dev_end", fields={"close", "quote_volume", "taker_buy_quote_volume"})
        if not F.dev_end_ok(ud):
            raise SystemExit("the kernel's data do not end at DEV end")
        coverage(ud, M.MinuteStore(), plan_perps())
        return
    if a.program not in REGISTERED:
        raise SystemExit(f"not a registered study program: {a.program}")
    coverage_gate()
    budget_check(read_log(RUN_LOG), a.program, a.label, a.reserve)
    mem = EV.memory_kb()
    if not EV.memory_ok(mem):
        raise SystemExit(f"memory below the floor: {mem}")
    prog = L.parse_file(PROGS / f"{a.program}.omr")
    ud = UP.load_udata("dev_end", fields=F.needed_fields(UP.program_fields(prog)))
    if not F.dev_end_ok(ud):
        raise SystemExit("the kernel's data do not end at DEV end")
    row = evaluate_and_log(a.program, a.label, ud, M.MinuteStore(), RUN_LOG, reserve=a.reserve)
    show(row)


if __name__ == "__main__":
    main()
