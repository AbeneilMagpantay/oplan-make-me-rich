"""KP-035, generation 8, round 1, STAGE 2 entry point (NOT run in stage 1 except --harness-made-up). One evaluation per
call, logged before anything is printed. Adapted from studies/kp033/g7_run.py (not modified).

    .venv\\Scripts\\python.exe -I studies\\kp035\\g8_run.py --door         (1: R3 counted at the door; R6)
    .venv\\Scripts\\python.exe -I studies\\kp035\\g8_run.py --harness      (2: ruling C7 of generation 7, kept)
    .venv\\Scripts\\python.exe -I studies\\kp035\\g8_run.py --coverage     (3: venue counts and the tripwire)
    .venv\\Scripts\\python.exe -I studies\\kp035\\g8_run.py H1 | H1-control | H1-stale [--label corner08|corner12]
    .venv\\Scripts\\python.exe -I studies\\kp035\\g8_run.py --summary
    .venv\\Scripts\\python.exe -I studies\\kp035\\g8_run.py --harness-made-up   (stage 1 only: made-up slots)

--door: from the manifests under _build/kp035/ only (counts, no value): per venue and coin, the days of 2020-07-01 ..
2022-06-30 with trades (HTX: file dates whose file was read and held at least one trade in its window; Kraken: UTC
days with at least one kept row). More than 5% of the 730 days missing, or a run of missing days longer than 14, for
either coin, puts that venue OUT, and with fewer than two venues R6 fails: "stop": true, written to
studies/kp035/g8_door.json, and every later step is refused. The study then stops with no pass and is reported.
--harness: the logged generation-6 program gen006_wick_rejection (open, high, low, close only; neither slot column)
through this study's path on the kernel's DEV frames with the two slot columns replaced as for H1 (the real venue
slots in stage 2; made-up values with --harness-made-up in stage 1): its DEV Sharpe, direction changes and rebalances
must equal its row in ledger/sandbox_log.jsonl (read only), and its average net and gross exposure, costs, funding and
year Sharpes the numbers that run printed (generations/gen006/PLAN.md, run log row 4), at three decimals (costs and
funding at four). A difference: "stop". Not one of the evaluations; no ledger row.
--coverage: per coin the DEV rows whose slot is known, with two venues, with one, with none; per coin and per year
(ruling G4) the DEV decisions whose daily bin had two venues on every hour, one venue on every hour, one venue on some
hours, or no input on some hour, and for 2020 the share of decisions resting on one venue (more than half: the 2020
row is that venue's and is called so); and THE TRIPWIRE: for
each registered run, from the masks alone (g8_eval.decisions_without_input), the DEV daily decisions at which the book
would have no input. Above 10% for any run: "stop", and every evaluation is refused for a ruling.
Each evaluation: the memory floor (1,000,000 KB physical, 4,000,000 KB commit); the sha256 of every study file; the
kernel's core frames under the dev_end ceiling; the hourly sums from _build/kp035 (g8_store.VenueStore); then, in this
order: the kernel's stage 1; the study's truncation test (6 fixed + 2 random cuts; a failure makes the run VOID: no
reading); every reading the core sandbox prints; S0 to S3 for H1's default, S4 for the control, S5 for the stale
copy, S6 for a corner; one row appended to studies/kp035/g8_run_log.jsonl (flushed, fsynced) BEFORE anything is
printed. Order and budget (PLAN version 1): H1's default; only if it meets S0 to S3: the control; only if H1 beat the
control by 1.000: the stale copy; then the 0.8 corner and the 1.2 corner, stopping at the first failed item. Nothing
is re-run; at most 5 evaluations by this order (the cap of KP-034 is 14).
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

import g8_eval as EV  # noqa: E402
import g8_fields as F  # noqa: E402
import g8_parse as P  # noqa: E402
import g8_store as ST  # noqa: E402

RUN_LOG = HERE / "g8_run_log.jsonl"
COVERAGE = HERE / "g8_coverage.json"
DOOR = HERE / "g8_door.json"
HARNESS = HERE / "g8_harness.json"
HARNESS_STAGE1 = HERE / "g8_harness_stage1.json"
PROGS = HERE / "programs"
CAP = 14
TRIPWIRE = 0.10
H1_PROG, STALE_PROG = "kp035_h1_flow_follow", "kp035_h1_flow_follow_stale"
CORNERS = {"corner08": {"m": 2, "n": 22, "k": 1.6}, "corner12": {"m": 4, "n": 34, "k": 2.4}}
RUNS = {
    "H1": {"program": H1_PROG, "role": "hypothesis", "slots": "hypothesis"},
    "H1-control": {"program": H1_PROG, "role": "control", "slots": "control", "of": "H1"},
    "H1-stale": {"program": STALE_PROG, "role": "stale", "slots": "hypothesis", "of": "H1"},
}
ORDER = [("H1-control", "default", "control_vs_idea"), ("H1-stale", "default", "stale_vs_idea"),
         ("H1", "corner08", "corner_ok"), ("H1", "corner12", "corner_ok")]
HARNESS_PROG = "gen006_wick_rejection"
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


def _write(path, obj) -> None:
    if path is not None:
        Path(path).write_text(json.dumps(obj, indent=1, sort_keys=True) + "\n", encoding="ascii", newline="\n")


def _last(rows, run, label, statuses=("ok",)):
    hit = [r for r in rows if r.get("run") == run and r.get("label") == label and r.get("status") in statuses
           and not r.get("synthetic")]
    return hit[-1] if hit else None


def params_of(prog, run: str, label: str) -> dict:
    p = L.default_params(prog)
    if label == "default":
        return p
    if RUNS[run]["role"] != "hypothesis" or label not in CORNERS:
        raise SystemExit(f"{run}: no registered configuration {label!r}")
    for k, v in CORNERS[label].items():
        q = prog.params[k]
        if not (q.low <= v <= q.high):
            raise SystemExit(f"{run} {label}: {k}={v} outside the declared range")
        p[k] = int(v) if q.is_int else float(v)
    return p


def budget_check(rows: list, run: str, label: str) -> None:
    real = [r for r in rows if not r.get("synthetic")]
    if len(real) >= CAP:
        raise SystemExit(f"the cap of {CAP} evaluations is reached")
    if any(r.get("run") == run and r.get("label") == label for r in real):
        raise SystemExit(f"{run} {label} was already evaluated: nothing is re-run")
    if run == "H1" and label == "default":
        return
    h = _last(rows, "H1", "default")
    if h is None or not h.get("screen", {}).get("pass"):
        raise SystemExit("only after H1's default met S0 to S3")
    for run_, lab_, key in ORDER:
        if (run_, lab_) == (run, label):
            return
        r = _last(rows, run_, lab_)
        if r is None:
            raise SystemExit(f"{run_} {lab_} comes first")
        ok = r.get(key)
        ok = ok.get("pass") if isinstance(ok, dict) else ok
        if not ok:
            raise SystemExit(f"{run_} {lab_} failed its item: H1's runs stop there")
    raise SystemExit(f"not a registered run: {run} {label}")


# ---------------------------------------------------------------- 1. the door (R3, R6)
def door(build: Path = ST.BUILD, out_path=DOOR) -> dict:
    Lo = ST.layout(build)
    store = ST.VenueStore(build)
    res, reasons = {"venues": {}}, []
    htx_rows = ST.last_rows(ST.read_jsonl(Lo["manifest_htx"]), lambda r: (r["symbol"], r["day"]))
    kr_rows = ST.last_rows(ST.read_jsonl(Lo["manifest_kraken"]), lambda r: r["coin"])
    first = json.loads(Lo["htx_first"].read_text(encoding="ascii")) if Lo["htx_first"].exists() else {}
    for venue in ST.VENUES:
        v_in = True
        res["venues"][venue] = {}
        for coin in ST.COINS:
            d = P.door(store.days_present(venue, coin))
            info = {"door": d}
            if venue == "htx":
                sym = P.HTX_SYMBOLS[coin]
                rows = [r for (s, _), r in htx_rows.items() if s == sym]
                info["first_file_day"] = (first.get(sym) or {}).get("first_day")
                info["files_by_outcome"] = {}
                for r in rows:
                    info["files_by_outcome"][r["outcome"]] = info["files_by_outcome"].get(r["outcome"], 0) + 1
                kept = [r for r in rows if r["outcome"] == "kept"]
                # ruling G7: checksum files only for the revision sample; every kept file passed its zip's CRC-32
                info["crc32_checked_files"] = len(kept)
                info["revision_sample_files_kept"] = sum(1 for r in kept if r.get("revision_sample"))
                info["checksum_equal"] = sum(1 for r in kept if r.get("checksum_equal") is True)
                info["checksum_differs"] = sum(1 for r in kept if r.get("checksum_equal") is False)
                info["sample_files_without_checksum"] = sum(1 for r in kept if r.get("revision_sample")
                                                            and r.get("checksum_equal") is None)
                info["checksum_read_outside_sample"] = sum(1 for r in rows if not r.get("revision_sample")
                                                           and r.get("checksum_sha256") is not None)
                info["etag_md5_equal"] = sum(1 for r in kept if r.get("etag_md5_equal") is True)
                info["etag_md5_differs"] = sum(1 for r in kept if r.get("etag_md5_equal") is False)
                info["date_of_change_after_2022_06_30"] = sum(1 for r in rows if r.get("last_modified") == "after_dev")
                for k in ("rows_kept", "bad_rows", "skipped_lines", "outside_window", "past_ceiling", "out_of_order"):
                    info[k] = int(sum(int(r.get(k) or 0) for r in kept))
                if info["checksum_differs"]:
                    reasons.append(f"htx {sym}: {info['checksum_differs']} files differ from their checksum file")
            else:
                r = kr_rows.get(coin) or {}
                info.update({k: r.get(k) for k in ("entry", "rows_read_before_ceiling", "rows_kept", "rows_before_floor",
                                                   "rows_past_ceiling_seen_and_dropped", "bad_rows", "out_of_order",
                                                   "first", "last", "reached_ceiling", "end_of_file_before_ceiling",
                                                   "requests", "bytes_read")})
            res["venues"][venue][coin] = info
            v_in = v_in and d["in"]
            if not d["in"]:
                reasons.append(f"{venue} {coin}: {d['missing']} of {d['days']} days missing (share "
                               f"{d['missing_share']:.4f}), longest gap {d['longest_gap_days']} days: the venue is OUT")
        res["venues"][venue]["in"] = bool(v_in)
    n_in = sum(1 for v in ST.VENUES if res["venues"][v]["in"])
    if n_in < 2:
        reasons.append(f"R6 fails: {n_in} venue(s) other than Binance survive the count at the door")
    res.update({"at": EV.now_utc(), "venues_in": n_in, "stop": bool(reasons), "reasons": reasons,
                "rule": "R3 at the door: more than 5% of the days of 2020-07-01..2022-06-30 missing, or a gap longer "
                        "than 14 days, for either coin, puts the venue out; R6 needs two venues"})
    _write(out_path, res)
    for venue in ST.VENUES:
        for coin in ST.COINS:
            d = res["venues"][venue][coin]["door"]
            print(f"door {venue} {coin}: present {d['present']} of {d['days']}, missing {d['missing']}, longest gap "
                  f"{d['longest_gap_days']} -> {'in' if d['in'] else 'OUT'}")
    print("STOP: " + "; ".join(reasons) if reasons else "the door is passed: both venues in")
    return res


def door_gate(path: Path = DOOR) -> None:
    if not path.exists():
        raise SystemExit("run --door first (R3 counted at the door comes before everything else)")
    d = json.loads(path.read_text(encoding="ascii"))
    if d.get("stop") is not False:
        raise SystemExit(f"STOP: the door failed ({d.get('reasons')}); the study ends with no pass; report")


# ---------------------------------------------------------------- 2. the harness (generation 7's ruling C7, kept)
def harness(kframes: dict, liq: dict, store, out_path=None, logged_row=None, stage1_cuts: int = C.TRUNCATION_CUTS,
            seed: int = 20261130) -> dict:
    t0 = time.time()
    prog = L.parse_file(ROOT / "strategies" / f"{HARNESS_PROG}.omr")
    params = L.default_params(prog)
    if store is not None and store.complete():
        sf = F.study_frames(kframes, store, "hypothesis")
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
    _write(out_path, out)
    for c in cmp:
        print(f"  {c['reading']:40s} logged {c['logged']!s:>22s}  reproduced {c['reproduced']!s:>22s}  "
              f"{'EQUAL' if c['equal'] else 'DIFFERENT'} at {c['decimals']} decimals")
    print(f"harness ({slots} slots): " + ("STOP: " + str(reasons) if reasons else "every reading equal"))
    return out


def harness_gate(path: Path = HARNESS) -> None:
    if not path.exists():
        raise SystemExit("run --harness first (the harness check comes before the coverage step)")
    h = json.loads(path.read_text(encoding="ascii"))
    if h.get("stop") is not False or h.get("slots") != "venue":
        raise SystemExit(f"STOP: the harness check did not pass on the venue slots ({h.get('reasons')}); report")


# ---------------------------------------------------------------- 3. coverage and the tripwire
def decisions_by_venues(grid, det) -> tuple:
    """Ruling G4: per coin and per year, the DEV decisions (23:00 rows) by the venues behind the 24 slot hours of their
    own daily bin: two venues on every hour; one venue on every hour; one venue on some hours and two on the rest;
    no input on some hour. A decision RESTS ON ONE VENUE when at least one hour of its bin had one venue only (the
    wider reading; the strict count, one venue on every hour, is beside it). For 2020, per coin: the share of
    decisions resting on one venue and the venue alone in most of their one-venue hours; above one half, the 2020 row
    is that venue's and is called so (S7)."""
    dev = (grid >= EV.T(C.DEV_START)) & (grid <= EV.T(C.DEV_END))
    dec = np.nonzero(dev & (grid.hour == 23))[0]
    keys = ("two_venues_every_hour", "one_venue_every_hour", "one_venue_some_hours", "no_input_some_hour")
    by_year, g4 = {}, {}
    gi = grid.asi8.tolist()
    for sym in C.CORE:
        d = det[sym]
        pos = dict(zip(d["index"].asi8.tolist(), range(len(d["index"]))))
        idx = np.array([pos.get(t, -1) for t in gi])
        ok = idx >= 0
        nv = np.where(ok, d["n_venues"][np.where(ok, idx, 0)], 0)
        alone = {v: np.where(ok, d["per_venue"][v][np.where(ok, idx, 0)], False) & (nv == 1) for v in d["per_venue"]}
        yrs = {}
        lone = {v: 0 for v in alone}
        for i in dec:
            y = str(int(grid[i].year))
            b = nv[max(i - 23, 0):i + 1]
            if (b == 0).any():
                k = "no_input_some_hour"
            elif (b == 2).all():
                k = "two_venues_every_hour"
            elif (b == 1).all():
                k = "one_venue_every_hour"
            else:
                k = "one_venue_some_hours"
            yrs.setdefault(y, {kk: 0 for kk in keys})
            yrs[y][k] += 1
            if y == "2020" and k in ("one_venue_every_hour", "one_venue_some_hours"):
                for v in alone:
                    lone[v] += int(alone[v][max(i - 23, 0):i + 1].sum())
        by_year[sym] = yrs
        y20 = yrs.get("2020", {kk: 0 for kk in keys})
        n20 = sum(y20.values())
        rest = y20["one_venue_every_hour"] + y20["one_venue_some_hours"]
        share = rest / n20 if n20 else None
        g4[sym] = {"decisions_2020": n20, "resting_on_one_venue": rest, "strictly_one_venue": y20["one_venue_every_hour"],
                   "share": share, "more_than_half": bool(share is not None and share > 0.5),
                   "venue_alone_most_hours": (max(lone, key=lone.get) if rest else None), "one_venue_hours": lone}
    return by_year, g4


def coverage(kframes: dict, store, out_path=COVERAGE) -> dict:
    grid = PL.core_grid(kframes, C.CORE)
    det = F.detail(kframes, store)
    rows = {}
    for sym in C.CORE:
        d = det[sym]
        ix = d["index"]
        dev = (ix >= EV.T(C.DEV_START)) & (ix <= EV.T(C.DEV_END))
        rows[sym] = {"dev_rows": int(dev.sum()), "known": int((d["known"] & dev).sum()),
                     "two_venues": int(((d["n_venues"] == 2) & dev).sum()),
                     "one_venue": int(((d["n_venues"] == 1) & dev).sum()),
                     "no_venue": int(((d["n_venues"] == 0) & dev).sum()),
                     "htx_contributing": int((d["per_venue"]["htx"] & dev).sum()),
                     "kraken_contributing": int((d["per_venue"]["kraken"] & dev).sum())}
    by_year, g4 = decisions_by_venues(grid, det)
    trip, reasons = {}, []
    for run, spec in RUNS.items():
        prog = L.parse_file(PROGS / f"{spec['program']}.omr")
        t = EV.decisions_without_input(prog, L.default_params(prog), kframes, store, spec["slots"])
        trip[run] = {k: t[k] for k in ("decisions", "without_input", "share", "first_known_decision")}
        trip[run]["days_without_input_first20"] = t["days_without_input"][:20]
        if t["share"] is None or t["share"] > TRIPWIRE:
            reasons.append(f"{run}: {t['without_input']} of {t['decisions']} DEV decisions without input "
                           f"(share {t['share']}) > {TRIPWIRE}")
    out = {"at": EV.now_utc(), "margin_rows": F.MARGIN_ROWS, "scale_hours": F.SCALE_HOURS, "scale_min": F.SCALE_MIN,
           "require_all_venues": F.REQUIRE_ALL_VENUES, "tripwire": TRIPWIRE, "rows": rows,
           "decisions_by_year_and_coin": by_year, "g4_2020_one_venue": g4,
           "venue_counts": {f"{k[0]}:{k[1]}": v for k, v in getattr(store, "counts", {}).items()},
           "decisions": trip, "stop": bool(reasons), "reasons": reasons}
    _write(out_path, out)
    print(json.dumps({"rows": rows, "decisions_by_year_and_coin": by_year, "g4_2020_one_venue": g4}, sort_keys=True))
    for s, t in trip.items():
        print(f"{s}: {t['without_input']} of {t['decisions']} DEV decisions without input (share {t['share']})")
    print(f"STOP: {reasons} -> report to the coordinator; no evaluation will run" if reasons else
          "no tripwire set: the runs may go on")
    return out


def coverage_gate(path: Path = COVERAGE) -> None:
    if not path.exists():
        raise SystemExit("run --coverage first (the venue counts and the tripwire come before the first evaluation)")
    cov = json.loads(path.read_text(encoding="ascii"))
    if cov.get("stop") is not False:
        raise SystemExit(f"STOP: the tripwire is set ({cov.get('reasons')}); report to the coordinator")


# ---------------------------------------------------------------- 4. one evaluation
def evaluate_and_log(run: str, label: str, kframes: dict, liq: dict, store, log_path: Path = RUN_LOG,
                     stage1_cuts: int = C.TRUNCATION_CUTS, check_memory: bool = True, synthetic: bool = False) -> dict:
    t0 = time.time()
    spec = RUNS[run]
    which = spec["slots"]
    path = PROGS / f"{spec['program']}.omr"
    prog = L.parse_file(path)
    params = params_of(prog, run, label)
    mem = EV.memory_kb()
    row = {"at": EV.now_utc(), "study": "KP-035", "generation": 8, "round": 1, "run": run, "program": spec["program"],
           "role": spec["role"], "label": label, "params": params, "synthetic": bool(synthetic), "memory_kb": mem,
           "study_hashes": EV.study_hashes(), "program_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
           "canonical_sha256": hashlib.sha256(prog.canonical.encode("ascii")).hexdigest(),
           "lookback_hours": int(prog.lookback_hours), "kernel_hash": kernel_lock.kernel_hash(),
           "versions": EV.versions(), "slots": which, "margin_rows": F.MARGIN_ROWS, "scale_hours": F.SCALE_HOURS,
           "scale_min": F.SCALE_MIN, "require_all_venues": F.REQUIRE_ALL_VENUES}
    if check_memory and not EV.memory_ok(mem):
        raise SystemExit(f"memory below the floor: {mem}")
    try:
        sf = F.study_frames(kframes, store, which)
        s1, st1 = EV.stage1(prog, params, sf, cuts=stage1_cuts)
        row["stage1"] = st1
        if st1.get("code") == "kernel_fault":
            row["status"] = "kernel_fault"
        else:
            seed = secrets.randbits(63)
            cuts = EV.truncation_cuts(s1["grid"], np.random.default_rng(seed))
            tt = EV.truncation_test(prog, params, kframes, store, which, s1, cuts)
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
                    h = _last(read_log(log_path), "H1", "default")
                    if h is None:
                        row["why"] = "no H1 default row"
                    elif spec["role"] == "control":
                        row["control_vs_idea"] = EV.control_ok(h["readings"], r)
                    else:
                        row["stale_vs_idea"] = EV.stale_ok(h["readings"], r)
                row["status"] = "ok"
        row["venue_counts"] = {f"{k[0]}:{k[1]}": v for k, v in getattr(store, "counts", {}).items()}
    except Exception as e:  # noqa: BLE001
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
    print(f"{row['run']} {row['program']} {row['label']} {row['params']}: status {row['status']} ({row.get('seconds')} s)")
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


def summarize(path: Path = RUN_LOG) -> dict:
    rows = read_log(path)
    d = _last(rows, "H1", "default")
    c = _last(rows, "H1-control", "default")
    s = _last(rows, "H1-stale", "default")
    c8, c12 = _last(rows, "H1", "corner08"), _last(rows, "H1", "corner12")
    v = {"S0_S3": None if d is None else d["screen"]["pass"],
         "first_failed": None if d is None else d["screen"]["first_failed"],
         "S4_control": None if c is None else (c.get("control_vs_idea") or {}).get("pass"),
         "S4_margin": None if c is None else (c.get("control_vs_idea") or {}).get("margin"),
         "S5_stale": None if s is None else (s.get("stale_vs_idea") or {}).get("pass"),
         "S6_corner08": None if c8 is None else c8.get("corner_ok"),
         "S6_corner12": None if c12 is None else c12.get("corner_ok")}
    v["survives_S0_S6"] = bool(v["S0_S3"] and v["S4_control"] and v["S5_stale"] and v["S6_corner08"]
                               and v["S6_corner12"])
    print(f"{sum(1 for r in rows if not r.get('synthetic'))} evaluations logged (cap {CAP})")
    print(f"H1: {v}")
    print("a survivor of S0 to S6 goes to the coordinator's reading (S7); it is not a result" if v["survives_S0_S6"]
          else "no survivor: by the rule fixed in KP-034 the study closes with no pass")
    return v


def main(argv=None):
    ap = argparse.ArgumentParser(prog="g8_run.py")
    ap.add_argument("run", nargs="?")
    ap.add_argument("--label", default="default", choices=("default", "corner08", "corner12"))
    ap.add_argument("--summary", action="store_true")
    ap.add_argument("--door", action="store_true")
    ap.add_argument("--harness", action="store_true")
    ap.add_argument("--coverage", action="store_true")
    ap.add_argument("--harness-made-up", dest="harness_made_up", action="store_true",
                    help="stage 1 only: the harness with made-up slots on the kernel's DEV frames")
    a = ap.parse_args(argv)
    if a.summary:
        summarize()
        return
    if a.door:
        door()
        return
    mem = EV.memory_kb()
    if not EV.memory_ok(mem):
        raise SystemExit(f"memory below the floor: {mem}")
    if a.harness_made_up:
        kframes, liq = EV.load_kernel_core()
        harness(kframes, liq, None, out_path=HARNESS_STAGE1)
        return
    door_gate()
    store = ST.VenueStore()
    if not store.complete():
        raise SystemExit("the hourly sums of both venues and both coins are needed (stage 2's fetch)")
    kframes, liq = EV.load_kernel_core()
    if a.harness:
        harness(kframes, liq, store, out_path=HARNESS)
        return
    harness_gate()
    if a.coverage:
        coverage(kframes, store)
        return
    if a.run not in RUNS:
        raise SystemExit(f"not a registered run: {a.run}")
    coverage_gate()
    budget_check(read_log(RUN_LOG), a.run, a.label)
    row = evaluate_and_log(a.run, a.label, kframes, liq, store)
    show(row)


if __name__ == "__main__":
    main()
