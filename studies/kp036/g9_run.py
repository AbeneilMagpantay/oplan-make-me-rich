"""KP-036, generation 9, round 1: the STAGE 2 entry point. NOT RUN IN STAGE 1 on the arenas.

    .venv\\Scripts\\python.exe -I studies\\kp036\\g9_run.py --plan-sha256 <hex> --coverage
    .venv\\Scripts\\python.exe -I studies\\kp036\\g9_run.py --plan-sha256 <hex> H1        (then G1, H3, H4, H5)
    .venv\\Scripts\\python.exe -I studies\\kp036\\g9_run.py --plan-sha256 <hex> C-L       (a control, when due:
                                                                                     C-L, C-G1, C-M, C-S)
    .venv\\Scripts\\python.exe -I studies\\kp036\\g9_run.py --plan-sha256 <hex> H1 --label stale|corner08|corner12
    .venv\\Scripts\\python.exe -I studies\\kp036\\g9_run.py --plan-sha256 <hex> --summary

Before it does anything, every call refuses (stage 1c, FIX 2): unless the sha256 of generations/gen009/PLAN.md
equals --plan-sha256; while the plan's section 12 still holds its placeholder line; unless the sha256 of each of
g9_panel.py, g9_signals.py, g9_eval.py and g9_run.py appears in the plan's text as "<file> <sha256>"; and unless the
run log's chain verifies (every row holds the sha256 of the previous row's line, the first row the plan's sha256).
Evaluations are refused before the coverage file exists, when it says stop (the tripwire of PLAN section 6: more
than 10% of a registered default's span decisions without a cross-section), at the cap of 14, for anything already
evaluated (nothing is re-run), for a struck hypothesis, and out of the registered order (PLAN section 10). --coverage
writes its file once and refuses to overwrite it.
Each evaluation: the memory floor; the store (every crypto perpetual through the study's loader, DEV cut); the book;
the study's truncation test (6 fixed cuts, 2 random DEV hours and every weekly decision row of DEV, each a full
rebuild from tables cut there, all weights up to the cut bit for bit) and the row-level check of the weekly hold; a
failure of either makes the run VOID (no reading); the readings at 30 and 60 bps from the same weights (controls also
at 12.5 bps and over both spans); for a default, S0 to S3; ONE chained row appended to studies/kp036/g9_run_log.jsonl
(flushed, fsynced) BEFORE anything is printed. Only the defaults' S0 to S3 are written into the log; S4 to S6 are
computed from the logged readings (by the order check and by --summary), never stored as a verdict.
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

import g9_eval as EV  # noqa: E402
import g9_panel as G  # noqa: E402
import g9_signals as SG  # noqa: E402

PLAN = ROOT / "generations" / "gen009" / "PLAN.md"
RUN_LOG = HERE / "g9_run_log.jsonl"
COVERAGE = HERE / "g9_coverage.json"
COUNTS = HERE / "g9_counts_stage1.json"
SUMMARY = HERE / "g9_summary.json"
CAP = 14
TRIPWIRE = 0.10
DEFAULTS = ["H1", "G1", "H3", "H4", "H5"]          # the order of the first readings and follow-ups (ruling, stage 1b)
STRUCK = SG.STRUCK_HYPS                             # ("H2",): struck by ruling 1a
SPAN_B = "2021-03-01 00:00"                         # arena B's first month with >= 10 members (g9_counts_stage1.json)
DAYS_B = 487                                        # its days to the end of DEV; floor 1.5 x sqrt(912 / 487) = 2.053
S4_CONTROL_RATE = "r12.5"                           # the control's rate for S4 (question 2; proposed: 12.5 bps)
STEPS = (("control", "default"), ("stale", "stale"), ("corner08", "corner08"), ("corner12", "corner12"))


class Refused(SystemExit):
    pass


# ---------------------------------------------------------------- gates
def plan_sha256(path: Path = PLAN) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


PLACEHOLDER = "(written by the coordinator before stage 2)"
GATED_FILES = ("g9_panel.py", "g9_signals.py", "g9_eval.py", "g9_run.py")


def plan_check(given: str | None, path: Path = PLAN) -> str:
    h = plan_sha256(path)
    if not given or given.strip().lower() != h:
        raise Refused(f"refused: the sha256 of {Path(path).name} is {h}, not the value passed ({given})")
    return h


def plan_gate(given: str | None, path: Path = PLAN, files_dir: Path = HERE) -> str:
    """FIX 2 a and b: the plan's sha256; no placeholder left in section 12; every gated file's sha256 in the plan's
    text as "<file> <sha256>". Returns the plan's sha256."""
    h = plan_check(given, path)
    text = Path(path).read_text(encoding="ascii")
    if any(line.strip() == PLACEHOLDER for line in text.splitlines()):
        raise Refused("refused: the plan's section 12 still holds its placeholder; the coordinator's rulings are not in")
    for name in GATED_FILES:
        fh = hashlib.sha256((Path(files_dir) / name).read_bytes()).hexdigest()
        if f"{name} {fh}" not in text:
            raise Refused(f"refused: {name} (sha256 {fh}) is not the file the plan lists; a changed file is not run")
    return h


def line_sha256(line: str) -> str:
    return hashlib.sha256(line.encode("ascii")).hexdigest()


def read_log(path: Path) -> list:
    if not Path(path).exists():
        return []
    return [json.loads(x) for x in Path(path).read_text(encoding="ascii").splitlines() if x.strip()]


def verify_chain(path: Path, plan_h: str) -> int:
    """FIX 2 c: every row's prev_sha256 is the sha256 of the previous row's line; the first row's is the plan's
    sha256; no blank or unparsable line. Returns the number of rows; a broken chain is a refusal."""
    if not Path(path).exists():
        return 0
    lines = Path(path).read_text(encoding="ascii").split("\n")
    if lines and lines[-1] == "":
        lines = lines[:-1]
    prev = plan_h
    for i, line in enumerate(lines):
        try:
            row = json.loads(line)
        except Exception:
            raise Refused(f"refused: the run log's line {i + 1} does not parse; the chain is broken")
        if row.get("prev_sha256") != prev:
            raise Refused(f"refused: the run log's chain is broken at line {i + 1}")
        prev = line_sha256(line)
    return len(lines)


def append(path: Path, row: dict, plan_h: str | None = None) -> None:
    """Append one row; with plan_h the row is chained (prev_sha256 = the previous line's sha256, or plan_h)."""
    if plan_h is not None:
        n = verify_chain(path, plan_h)
        prev = plan_h
        if n:
            last = [x for x in Path(path).read_text(encoding="ascii").split("\n") if x][-1]
            prev = line_sha256(last)
        row = dict(row, prev_sha256=prev)
    line = json.dumps(row, sort_keys=True, allow_nan=False)
    line.encode("ascii")
    with open(path, "a", encoding="ascii", newline="\n") as f:
        f.write(line + "\n")
        f.flush()
        os.fsync(f.fileno())


def span_of(run: str) -> str:
    return SPAN_B if SG.spec(run)["arena"] == "B" else C.DEV_START


def _row(rows, run, label):
    hit = [r for r in rows if r.get("run") == run and r.get("label") == label]
    return hit[-1] if hit else None


def item_result(rows: list, hyp: str, step: str):
    """None when the step's evaluation is not in the log; else (pass, detail)."""
    d = _row(rows, hyp, "default")
    if step == "control":
        c = _row(rows, SG.HYPS[hyp]["control"], "default")
        if c is None:
            return None
        if c.get("status") != "ok":
            return (False, {"status": c.get("status")})
        key = "span_B" if SG.HYPS[hyp]["arena"] == "B" else "span_A"
        return _pass(EV.s4_control(d["readings"], c["readings"][key][S4_CONTROL_RATE]))
    r = _row(rows, hyp, {"stale": "stale", "corner08": "corner08", "corner12": "corner12"}[step])
    if r is None:
        return None
    if r.get("status") != "ok":
        return (False, {"status": r.get("status")})
    if step == "stale":
        return _pass(EV.s5_stale(d["readings"], r["readings"]))
    return _pass(EV.s6_corner(r["readings"]))


def _pass(x: dict):
    return (bool(x["pass"]), x)


def next_expected(rows: list, struck=STRUCK):
    """The one evaluation the registered order allows next, or None when the order is complete."""
    real = list(rows)
    for h in DEFAULTS:
        if h in struck:
            continue
        if _row(real, h, "default") is None:
            return (h, "default")
    for h in DEFAULTS:
        if h in struck:
            continue
        d = _row(real, h, "default")
        if d.get("status") != "ok" or not d.get("screen", {}).get("pass"):
            continue
        for step, label in STEPS:
            res = item_result(real, h, step)
            if res is None:
                return (SG.HYPS[h]["control"], "default") if step == "control" else (h, label)
            if not res[0]:
                break
    return None


def budget_check(rows: list, run: str, label: str, struck=STRUCK) -> None:
    if len(rows) >= CAP:
        raise Refused(f"refused: the cap of {CAP} evaluations is reached")
    if _row(rows, run, label) is not None:
        raise Refused(f"refused: {run} {label} was already evaluated; nothing is re-run")
    if run in struck:
        raise Refused(f"refused: {run} was struck by the coordinator's rulings")
    nxt = next_expected(rows, struck)
    if nxt is None:
        raise Refused("refused: the registered order is complete")
    if (run, label) != nxt:
        raise Refused(f"refused: out of the registered order; the next evaluation is {nxt[0]} {nxt[1]}")


def coverage_gate(path: Path = COVERAGE) -> None:
    if not Path(path).exists():
        raise Refused("refused: run --coverage first (the tripwire)")
    cov = json.loads(Path(path).read_text(encoding="ascii"))
    if cov.get("stop"):
        raise Refused("refused: the coverage file says stop (tripwire); report to the coordinator")


# ---------------------------------------------------------------- steps
def do_coverage(store, out: Path = COVERAGE) -> dict:
    if Path(out).exists():
        raise Refused(f"refused: {Path(out).name} exists; the coverage file is written once and never overwritten")
    res = {r: SG.coverage(store, r, span_of(r)) for r in DEFAULTS if r not in STRUCK}
    stop = any(v["share"] is None or v["share"] > TRIPWIRE for v in res.values())
    out_obj = {"what": "KP-036 tripwire (PLAN section 6), from masks only", "books": res, "tripwire": TRIPWIRE,
               "stop": bool(stop), "rows_dropped_at_cut": store.dropped, "at": EV.now_utc()}
    Path(out).write_text(json.dumps(out_obj, indent=1, sort_keys=True) + "\n", encoding="ascii", newline="\n")
    return out_obj


def evaluate(store, run: str, label: str, seed: int | None = None, cuts: list | None = None) -> dict:
    """One evaluation (no logging): the book, the truncation test, the readings and the item it decides."""
    seed = secrets.randbits(63) if seed is None else int(seed)
    W, syms, g, det = SG.build(store, run, label)
    pan = det["panel"]
    cut_rows = cuts if cuts is not None else EV.truncation_cuts(g, np.random.default_rng(seed))

    def rebuild(st):
        Wt, st_syms, gt, _ = SG.build(st, run, label, end=st.end)
        return Wt, st_syms, gt
    t1 = time.time()
    tt = EV.truncation_test(rebuild, store, W, syms, g, cut_rows)
    tt["seconds"] = round(time.time() - t1, 1)
    t1 = time.time()
    hc = EV.hold_check(det["targets"], det["rows"], pan.tradable, W, det["stale_lag"], 0)
    hc["seconds"] = round(time.time() - t1, 1)
    row = {"run": run, "label": label, "name": SG.spec(run)["name"], "params": det["params"], "seed": seed,
           "truncation": tt, "hold_check": hc,
           "decisions_with_cross_section": int(sum(1 for x in det["flat_reason"] if x is None)),
           "decisions": int(len(det["flat_reason"]))}
    if not (tt["pass"] and hc["pass"]):
        row["status"] = "void"
        return row
    if run in SG.CONTROLS:
        row["readings"] = {k: EV.reading(W, pan, span_start=sp, rates=(EV.COST_30, EV.COST_60, EV.COST_KERNEL_TOP30))
                           for k, sp in (("span_A", C.DEV_START), ("span_B", SPAN_B))}
    else:
        row["readings"] = EV.reading(W, pan, span_start=span_of(run))
        if label == "default":
            row["screen"] = EV.screen_default(row["readings"], SG.HYPS[run]["arena"], DAYS_B, tt["pass"])
    row["status"] = "ok"
    return row


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="g9_run.py")
    ap.add_argument("run", nargs="?", choices=sorted(list(SG.HYPS) + list(SG.CONTROLS)))
    ap.add_argument("--label", default="default", choices=SG.LABELS)
    ap.add_argument("--plan-sha256", required=True)
    ap.add_argument("--coverage", action="store_true")
    ap.add_argument("--summary", action="store_true")
    a = ap.parse_args(argv)
    ph = plan_gate(a.plan_sha256)                      # FIX 2 a, b: plan hash, no placeholder, the files' hashes
    n_rows = verify_chain(RUN_LOG, ph)                 # FIX 2 c: the chain, before anything else
    counts = json.loads(COUNTS.read_text(encoding="ascii"))
    if counts["arena_b_first"]["first_day"] != SPAN_B[:10] or counts["arena_b_first"]["days"] != DAYS_B:
        raise Refused("refused: SPAN_B / DAYS_B differ from g9_counts_stage1.json")
    rows = read_log(RUN_LOG)
    if a.summary:
        summ = summary(rows)
        summ["run_log_rows"] = n_rows
        summ["chain_verified"] = True
        SUMMARY.write_text(json.dumps(summ, indent=1, sort_keys=True) + "\n", encoding="ascii", newline="\n")
        print(json.dumps(summ, indent=1, sort_keys=True))
        print(f"run log: {n_rows} rows, chain verified")
        return 0
    if not a.coverage:
        if a.run is None:
            raise Refused("name a run, --coverage or --summary")
        coverage_gate()
        budget_check(rows, a.run, a.label)
    m = EV.memory_kb()
    if not EV.memory_ok(m):
        raise Refused(f"refused: under the memory floor ({m}); nothing run")
    t0 = time.time()
    store = G.build_store(panel_symbols="all")
    if any(store.dropped.values()):
        raise Refused(f"refused: rows after the cut reached the loader {store.dropped}")
    if a.coverage:
        cov = do_coverage(store)
        print(json.dumps(cov, indent=1, sort_keys=True))
        return 0
    try:
        row = evaluate(store, a.run, a.label)
    except Exception:
        row = {"run": a.run, "label": a.label, "status": "fault", "traceback": traceback.format_exc()[-4000:]}
    row.update({"plan_sha256": ph, "files_sha256": EV.study_hashes(), "versions": EV.versions(), "memory_kb": m,
                "kernel_combined": json.loads((ROOT / "kernel.lock").read_text(encoding="ascii"))["combined"],
                "at": EV.now_utc(), "seconds": round(time.time() - t0, 1)})
    plan_gate(a.plan_sha256)                           # nothing changed while the evaluation ran
    append(RUN_LOG, row, plan_h=ph)
    print(json.dumps({k: row.get(k) for k in ("run", "label", "status", "screen", "hold_check")}, indent=1))
    print("truncation:", row.get("truncation", {}).get("pass"), len(row.get("truncation", {}).get("cuts", [])), "cuts")
    for k, v in (row.get("readings") or {}).items():
        print(k, json.dumps(v)[:2000])
    print(f"next: {next_expected(read_log(RUN_LOG))}")
    return 0


def summary(rows: list) -> dict:
    out = {"evaluations": len(rows), "cap": CAP, "hypotheses": {}}
    cleared = []
    for h in DEFAULTS:
        if h in STRUCK:
            out["hypotheses"][h] = {"struck": True}
            continue
        d = _row(rows, h, "default")
        if d is None:
            out["hypotheses"][h] = {"evaluated": False}
            continue
        items = {"S0_S3": d.get("screen", {}).get("pass") if d.get("status") == "ok" else False,
                 "first_failed": d.get("screen", {}).get("first_failed") if d.get("status") == "ok" else d.get("status")}
        ok = bool(items["S0_S3"])
        for step, _ in STEPS:
            if not ok:
                break
            res = item_result(rows, h, step)
            items[step] = None if res is None else res[1]
            ok = res is not None and res[0]
        items["cleared_S0_S6"] = bool(ok)
        if ok:
            cleared.append(h)
        out["hypotheses"][h] = items
    out["cleared_S0_S6"] = cleared
    out["corner_closed_for_good"] = len(cleared) < 2 and next_expected(rows) is None
    out["order_complete"] = next_expected(rows) is None
    return out


if __name__ == "__main__":
    sys.exit(main())
