"""KP-038, generation 10, round 1, stage 1: SYNTHETIC TESTS (made-up worlds only; no stored table is read).

    .venv\\Scripts\\python.exe -I studies\\kp038\\g10_synthetic_tests.py

Every world here is generated from numpy (g10_panel.synthetic_frames: hourly BTC-like rows with gap rows, funding at
00:00, 08:00 and 16:00 UTC, mark bars with holes) and served through the study's own loader (its reader argument);
nothing is derived from a stored row. Checked (generations/gen010/PLAN.md, section 8):
  T0  support: the loader's DEV cut (rows after 2022-06-30 23:00 refused in strict mode, dropped and counted
      otherwise); a source scan (no other ceiling, no import of the sandbox, the evaluator or the access layer; since
      stage 1c the method file may be named); the array engine equals the kernel's core engine on made-up rows; the
      daily Sharpe equals omr.engine.daily_returns + omr.stats.sharpe; the rule family against an independent numpy
      implementation; the pieces' geometry.
  T1  a planted persistent signal: arm A's joined out-of-sample series clears S2 (B3 reported for information).
  T2  twenty worlds of pure noise (changing volatility, no drift), read by the coordinator's ruling 4 (stage 1b; set
      after seeing results on made-up worlds only): every arm scored on all 20 worlds; before costs each arm's mean
      joined Sharpe within +/-0.5 and the mean of (B minus A) within +/-0.5; after costs each arm's mean at most +0.5
      and S2 cleared in at most two of twenty.
  T3  planted leaks (a rule using row t + 1; a z scaled by the whole window) are caught by the truncation test at
      every piece boundary and 200 random rows; every honest builder passes.
  T4  changing every row after piece i leaves the picks of pieces 1..i and the learning set of piece i unchanged,
      for every arm (and changing a row inside piece i does change its learning set).
  T5  made paths: every B1 row is a row of its piece; B2 as ruled (ruling 2) follows its recursions exactly, every
      path's variance within [1/4, 4] times the piece's and the pooled drift within 1.0 piece standard error of mu,
      on made-up noise pieces and crash pieces (12 hours at 8 times the volatility); no made path of piece i (B1, B2)
      uses a row outside piece i; T5e, B3 (ruling 15): the form, determinism, x exactly a rearrangement of z, the
      amplitude spectrum within the stated band, the reconstruction, the real warm-up rows, the funding rows on the
      funding hours, no dependence on rows after the piece. T4 and T2 include B3.
  T6  determinism and common random numbers: two runs of the runner (one in this process, one in a child process)
      give identical logs (time fields aside); all four arms share the starting draws and the mutation draws; the
      picks of B1, B2 and B3 each differ from A's on at least one piece (rulings 9, 15).
  T7  the screen's functions (S4 after AND before costs, ruling 3), the engine self-check's void (ruling 7), the order
      and the summary (UNRESOLVED_FAULT, ruling 6) on hand-made readings with known answers.
  T8  the gate: refusals with an empty section 12, a changed file, a wrong plan hash, a broken log chain, at the
      15th evaluation, and for a test directory outside _build/kp038; the real plan (section 12 empty) refuses;
      (ruling 10) a wrong kernel_combined line, a decoy line "old_g10_eval.py <sha256>", a section 12 of "TBD";
      (ruling 16) the order with four arms: follow-ups in descending order of Sharpe, the cap, UNRESOLVED_BUDGET, on a
      hand-made log and end to end on a made-up planted world in which at least three arms clear S4.
  T9  the walk-forward's alignment (ruling 8): on a world whose planted momentum flips sign every piece, arm A's
      walk-forward reads at most -1.0 after costs and the same picks traded on their own learning piece at least
      1.549 (B3 reported for information).
Writes studies/kp038/g10_synthetic_stage1.json; every runner file goes under _build/kp038.
"""
from __future__ import annotations

import ast
import hashlib
import json
import math
import shutil
import subprocess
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
from omr import engine as E  # noqa: E402
from omr import stats as S  # noqa: E402

import g10_engine as EN  # noqa: E402
import g10_eval as EV  # noqa: E402
import g10_make as MK  # noqa: E402
import g10_panel as G  # noqa: E402
import g10_rules as R  # noqa: E402
import g10_run as RUN  # noqa: E402

OUT = HERE / "g10_synthetic_stage1.json"
WORK = ROOT / "_build" / "kp038"
RESULTS = []
NUMBERS = {}


def check(name: str, ok: bool, detail="") -> None:
    RESULTS.append({"check": name, "pass": bool(ok), "detail": detail})
    print(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f"  ({detail})" if detail else ""))


def refused(fn) -> bool:
    try:
        fn()
    except RUN.Refused:
        return True
    return False


def r4(x):
    return None if x is None else round(float(x), 4)


# ---------------------------------------------------------------- T0 support
def t0_loader():
    fr = G.synthetic_frames("noise", 5, end="2022-07-03 23:00")
    rd = G.synthetic_reader(fr)
    for ds in ("klines", "funding", "mark_klines"):
        try:
            G.load_table(ds, G.SYMBOL, reader=rd, strict=True)
            check(f"T0a strict loader refuses rows after the cut ({ds})", False)
        except G.DevCutError:
            check(f"T0a strict loader refuses rows after the cut ({ds})", True)
        cnt = {}
        df = G.load_table(ds, G.SYMBOL, reader=rd, strict=False, counter=cnt)
        idx = G.visible_from(ds, df)
        last_ok = G.T("2022-06-30 23:00") in set(idx) if ds != "funding" else G.T("2022-06-30 16:00") in set(idx)
        check(f"T0a non-strict loader drops and counts rows after the cut ({ds})",
              cnt.get(ds, 0) > 0 and idx.max() <= G.DEV_CUT and last_ok and G.T("2022-07-01 00:00") not in set(idx),
              f"dropped {cnt.get(ds)}")
    try:
        G.build_table(reader=rd, strict=True)
        check("T0a build_table refuses a world with rows after the cut", False)
    except G.DevCutError:
        check("T0a build_table refuses a world with rows after the cut", True)
    tb = G.build_table(reader=rd, strict=False)
    check("T0a the table ends at 2022-06-30 23:00 with 21888 rows", len(tb) == G.N_DEV and int(tb.ns[-1]) ==
          G.DEV_CUT.value and int(tb.ns[0]) == G.DEV_START.value, f"dropped {tb.dropped}")


def t0_source_scan():
    bad = []
    ceilings = {"val" + "_end", "lat" + "est"}
    banned_mods = {"omr." + "sandbox", "omr." + "evaluate", "omr." + "access", "omr." + "ledger"}
    for f in sorted(HERE.glob("g10_*.py")):
        text = f.read_text(encoding="ascii")
        tree = ast.parse(text)
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant) and isinstance(node.value, str) and node.value in ceilings:
                bad.append(f"{f.name}:{node.lineno} ceiling {node.value}")
            if isinstance(node, (ast.Import, ast.ImportFrom)):
                mods = [a.name for a in node.names] + ([node.module] if isinstance(node, ast.ImportFrom) and
                                                       node.module else [])
                if isinstance(node, ast.ImportFrom) and node.module == "omr":
                    mods += ["omr." + a.name for a in node.names]
                if any(m in banned_mods for m in mods):
                    bad.append(f"{f.name}:{node.lineno} import {mods}")
            if isinstance(node, ast.Name) and node.id == "Val" + "Handle":
                bad.append(f"{f.name}:{node.lineno} name")
    check("T0b source scan: no other ceiling, no sandbox / evaluator / access / ledger import (the method file may be "
          "named since stage 1c)", not bad, "; ".join(bad))


def t0_engine():
    rng = np.random.default_rng([20261206, 501])
    worst, worst_pre, ev_eq, liq_eq, sh_diff = 0.0, 0.0, True, True, 0.0
    for case in range(12):
        n = 24 * 40
        op = 100.0 * np.exp(np.cumsum(0.01 * rng.standard_normal(n)))
        fr = np.where(np.arange(n) % 8 == 0, 1e-4 * rng.standard_normal(n), 0.0)
        dn = np.exp(-0.01 * np.abs(rng.standard_normal(n)))
        up = np.exp(0.01 * np.abs(rng.standard_normal(n)))
        tgt = np.clip(np.repeat(rng.uniform(-1.2, 1.2, n // 6), 6) + 0.003 * rng.standard_normal(n), -1, 1)
        if case % 3 == 0:
            tgt = np.round(tgt, 1)
        if case == 11:                                     # a crash that kills a long account
            op[500:] = op[500:] * 0.001
            dn[499] = 0.0005
            tgt[480:520] = 1.0
        k = E.run_arrays(op, dn, up, fr, tgt, cost_rate=C.COST_RATE)
        m = EN.run1(op, fr, dn, up, tgt)
        worst = max(worst, float(np.max(np.abs(m["equity"] - k[0]))),
                    float(np.max(np.abs(EN.net_returns(m["equity"]) - EN.net_returns(k[0])))))
        worst_pre = max(worst_pre, float(np.max(np.abs(m["pre"] - k[8]))), float(np.max(np.abs(m["net"] - k[2]))))
        ev_eq &= bool(np.array_equal(m["ev_idx"], k[3]) and np.array_equal(m["ev_cost"], k[5]))
        liq_eq &= m["liq_idx"] == int(k[7])
        idx = pd.date_range("2021-03-01 00:00", periods=n, freq="h", tz="UTC")
        sk = S.sharpe(E.daily_returns(k[8], k[0], idx))
        sh_diff = max(sh_diff, abs(sk - EN.daily_sharpe(m["pre"], m["equity"], n // 24)))
    check("T0c the array engine equals the kernel's core engine on made-up rows (12 runs, one killed)",
          worst == 0.0 and worst_pre == 0.0 and ev_eq and liq_eq,
          f"max |diff| equity/net returns {worst:.1e}, pre/net {worst_pre:.1e}, events equal {ev_eq}, liq equal {liq_eq}")
    check("T0c daily Sharpe equals omr.engine.daily_returns + omr.stats.sharpe within 1e-12", sh_diff < 1e-12,
          f"max |diff| {sh_diff:.1e}")


def ref_positions(x, rule):
    """An independent numpy implementation of the rule family (two-pass population standard deviation)."""
    L, d, th, k, e = rule["L"], rule["d"], rule["theta"], rule["k"], rule["e"]
    W = max(L, 24)
    n = len(x)
    r = np.r_[np.nan, np.diff(x)]
    p = np.zeros(n)
    a = 2.0 / (e + 1.0)
    prev = 0.0
    for t in range(W, n):
        s = np.std(r[t - W + 1:t + 1]) * math.sqrt(L)
        z = (x[t] - x[t - L]) / s if s > 0 else 0.0
        g = d * min(1.0, max(-1.0, z / k)) if abs(z) >= th else 0.0
        cur = g if e == 1 else a * g + (1 - a) * prev
        p[t] = cur
        prev = cur
    return p


def t0_family():
    tb = G.synthetic_table("noise", 6)
    x = np.log(tb.close[:3000])
    rules = [{"L": 2, "d": 1, "theta": 0.0, "k": 0.5, "e": 1}, {"L": 24, "d": -1, "theta": 0.5, "k": 1.0, "e": 4},
             {"L": 168, "d": 1, "theta": 2.0, "k": 3.0, "e": 24}, {"L": 37, "d": -1, "theta": 1.3, "k": 0.7, "e": 9},
             {"L": 90, "d": 1, "theta": 0.1, "k": 2.2, "e": 2}]
    worst = 0.0
    zero_before = True
    for rl in rules:
        pm = R.positions(x, rl)
        pr = ref_positions(x, rl)
        worst = max(worst, float(np.max(np.abs(pm - pr))))
        zero_before &= bool(np.all(pm[:max(rl["L"], 24)] == 0.0))
    check("T0d the rule family equals an independent numpy implementation (5 rules, 3000 made-up rows)",
          worst < 1e-9 and zero_before, f"max |diff| {worst:.1e}; p = 0 before W: {zero_before}")
    xc = np.r_[np.log(100.0) * np.ones(200), np.log(100.0) + 0.01 * np.arange(1, 101)]
    pc = R.positions(xc, {"L": 24, "d": 1, "theta": 0.0, "k": 1.0, "e": 1})
    check("T0d z = 0 where s = 0 (a flat stretch gives position 0)", bool(np.all(pc[24:200] == 0.0)))
    st = R.starting_draws(1)
    ok = R.in_bounds(st) and R.n_rules(st) == 32
    for pc_i in range(1, 20):
        ok &= R.in_bounds(R.starting_draws(pc_i))
        for rr in range(1, 8):
            ok &= R.in_bounds(R.mutate(R.take(R.starting_draws(pc_i), np.arange(8)), R.mutation_draws(pc_i, rr)))
    check("T0d starting draws and children stay within the bounds (19 pieces x 7 rounds)", ok)


def t0_geometry():
    tb = G.synthetic_table("noise", 7)
    lo, hi = G.scored_rows()
    dlo, dhi = G.decision_rows()
    t = tb.times()
    b = [(str(t[G.piece_bounds(i)[0]]), str(t[G.piece_bounds(i)[1] - 1])) for i in (1, 2, 20)]
    ok = (G.piece_bounds(1) == (192, 1272) and G.piece_bounds(20) == (20712, 21792) and hi - lo + 1 == 20520 and
          dlo == lo - 1 and str(t[lo]) == "2020-02-23 00:00:00+00:00" and str(t[hi]) == "2022-06-26 23:00:00+00:00")
    rd = EV.score(EV.h_positions(tb), tb)
    check("T0e pieces: piece 1 rows 192..1271, scored rows 2020-02-23 00:00 .. 2022-06-26 23:00 (20520), 855 days",
          ok and rd["n_days"] == 855 and len(rd["piece_sharpe"]) == 19, f"{b}; days {rd['n_days']}")


# ---------------------------------------------------------------- T1 planted, T2 noise
def t1_planted():
    tb = G.synthetic_table("planted", 1)
    ar = EV.run_arm(tb, "A")
    rd = EV.score(EV.oos_positions(tb, ar["picks"]), tb)
    oracle = [{"L": G.PLANT_L0, "d": 1, "theta": 0.0, "k": 1.0, "e": 1}] * 19
    ro = EV.score(EV.oos_positions(tb, oracle), tb)
    nL = sum(1 for p in ar["picks"] if p["d"] == 1)
    a3 = EV.run_arm(tb, "B3")
    r3b = EV.score(EV.oos_positions(tb, a3["picks"]), tb)
    NUMBERS["T1_B3_for_information"] = {"B3_sharpe": r4(r3b["sharpe"]),
                                        "B3_sharpe_before_costs": r4(r3b["sharpe_before_costs"])}
    NUMBERS["T1"] = {"world": "planted:1", "beta": G.PLANT_BETA, "L0": G.PLANT_L0, "A_sharpe": r4(rd["sharpe"]),
                     "A_sharpe_before_costs": r4(rd["sharpe_before_costs"]),
                     "A_years": {k: r4(v["sharpe"]) for k, v in rd["years"].items()},
                     "picks_with_d_plus": nL, "oracle_rule_sharpe": r4(ro["sharpe"])}
    check("T1 planted signal: arm A's joined out-of-sample series clears S2", EV.s2(rd)["pass"],
          f"A {rd['sharpe']:.3f} (before costs {rd['sharpe_before_costs']:.3f}) vs floor {round(EV.FLOOR, 3)}; "
          f"oracle rule {ro['sharpe']:.3f}; picks with d = +1: {nL} of 19; for information B3 {r3b['sharpe']:.3f}")


def t2_noise():
    res = {a: [] for a in ("A", "B1", "B2", "B3")}
    res0 = {a: [] for a in ("A", "B1", "B2", "B3")}
    faults = {a: [] for a in res}
    yard = {"C_after_costs": [], "C_before_costs": [], "H_after_costs": []}
    t0 = time.time()
    for seed in range(201, 221):
        tb = G.synthetic_table("noise", seed)
        rc = EV.score(EV.c_positions(tb), tb)
        yard["C_after_costs"].append(r4(rc["sharpe"]))
        yard["C_before_costs"].append(r4(rc["sharpe_before_costs"]))
        yard["H_after_costs"].append(r4(EV.score(EV.h_positions(tb), tb)["sharpe"]))
        for arm in res:
            try:
                ar = EV.run_arm(tb, arm)
            except MK.MadePathOverflow as exc:             # the method as written; logged as a fault in stage 2
                faults[arm].append({"world": seed, "error": str(exc)[:120]})
                continue
            rd = EV.score(EV.oos_positions(tb, ar["picks"]), tb)
            res[arm].append(rd["sharpe"])
            res0[arm].append(rd["sharpe_before_costs"])
    out = {}
    for arm in res:
        v, v0 = res[arm], res0[arm]
        m = float(np.mean(v)) if v else float("nan")
        m0 = float(np.mean(v0)) if v0 else float("nan")
        n2 = int(sum(1 for x in v if round(x, 3) >= round(EV.FLOOR, 3)))
        ok = len(v) == 20 and abs(m0) <= 0.5 and m <= 0.5 and n2 <= 2
        out[arm] = {"worlds_scored": len(v), "faults_made_path_overflow": faults[arm], "mean_after_costs": r4(m),
                    "mean_before_costs": r4(m0), "sd_after_costs": r4(np.std(v)) if v else None,
                    "min_after_costs": r4(min(v)) if v else None, "max_after_costs": r4(max(v)) if v else None,
                    "clears_S2": n2, "values_after_costs": [r4(x) for x in v], "values_before_costs": [r4(x) for x in v0]}
        check(f"T2 noise ({arm}): all 20 worlds scored; before costs mean within +/-0.5; after costs mean at most "
              f"+0.5 and S2 cleared in at most 2 of 20 (ruling 4)", ok,
              f"{len(v)} of 20 scored ({len(faults[arm])} faults); before costs mean {m0:+.3f}; after costs mean "
              f"{m:+.3f}" + (f" (range {min(v):+.2f} .. {max(v):+.2f})" if v else "") + f"; S2 cleared {n2}")
    for b in ("B1", "B2", "B3"):
        ok_n = len(res0[b]) == 20 and len(res0["A"]) == 20
        dif = [x - y for x, y in zip(res0[b], res0["A"])] if ok_n else []
        md = float(np.mean(dif)) if dif else float("nan")
        out[f"{b}_minus_A_before_costs"] = {"mean": r4(md), "values": [r4(x) for x in dif]}
        check(f"T2 noise ({b} minus A): before costs the mean of the difference within +/-0.5 over 20 worlds "
              f"(ruling 4)", ok_n and abs(md) <= 0.5, f"mean {md:+.3f}")
    NUMBERS["T2"] = {"worlds": "noise:201..220", "seconds": round(time.time() - t0, 1), "arms": out,
                     "yardsticks_informational": yard,
                     "band": "ruling 4 (stage 1b), set after seeing results on made-up worlds only"}


# ---------------------------------------------------------------- T3 leaks
def leak_positions_next_row(tb, picks):
    """A planted leak: every window reads x one row ahead (the last row of a table repeats itself)."""
    P = np.zeros(len(tb))
    for j in G.SCORED:
        s, e = G.piece_bounds(j)
        w0 = s - G.WARM
        hi = min(e - 1, len(tb))
        if hi <= s - 1:
            break
        nxt = np.log(tb.close[w0 + 1:min(hi + 1, len(tb))])
        if len(nxt) < hi - w0:
            nxt = np.r_[nxt, np.log(tb.close[len(tb) - 1])]
        p = R.positions(nxt, picks[j - 2])
        P[s - 1:s - 1 + len(p) - (G.WARM - 1)] = p[G.WARM - 1:]
    return P


def leak_positions_window_scale(tb, picks):
    """A planted leak: z scaled by the standard deviation of the whole window (rows not yet seen)."""
    P = np.zeros(len(tb))
    for j in G.SCORED:
        s, e = G.piece_bounds(j)
        w0 = s - G.WARM
        hi = min(e - 1, len(tb))
        if hi <= s - 1:
            break
        x = np.log(tb.close[w0:hi])
        p = R.positions(x, picks[j - 2])
        sc = float(np.std(np.diff(x))) / 0.007
        P[s - 1:s - 1 + len(p) - (G.WARM - 1)] = np.clip(p[G.WARM - 1:] * sc, -1, 1)
    return P


def t3_leaks():
    tb = G.synthetic_table("noise", 31)
    ar = EV.run_arm(tb, "A", upto=19)
    picks = ar["picks"]
    cuts = EV.truncation_cuts()
    nb = 2 * len(G.SCORED)
    honest = {}
    for name, build in (("A default", EV.builder("A", "default", picks)), ("A late", EV.builder("A", "late", picks)),
                        ("A corner08", EV.builder("A", "corner08", picks)),
                        ("A corner12", EV.builder("A", "corner12", picks)), ("C", EV.builder("C", "default", None)),
                        ("H", EV.builder("H", "default", None))):
        tt = EV.truncation_test(build, tb, build(tb), cuts)
        honest[name] = tt["pass"]
    check("T3 every honest builder passes the truncation test (A, late, corners, C, H)", all(honest.values()),
          f"{honest}; {len(cuts)} cuts = {nb} boundary rows + 200 random")
    for name, fn in (("next row", leak_positions_next_row), ("whole-window scale", leak_positions_window_scale)):
        build = (lambda f: (lambda t: f(t, picks)))(fn)
        tt = EV.truncation_test(build, tb, build(tb), cuts)
        bnd = [c for c in cuts if c in {G.piece_bounds(j)[0] - 1 for j in G.SCORED} | {G.piece_bounds(j)[0]
                                                                                        for j in G.SCORED}]
        tb_only = EV.truncation_test(build, tb, build(tb), bnd)
        check(f"T3 a planted leak ({name}) is caught by the truncation test", not tt["pass"],
              f"{tt['differing']} of {tt['cuts']} cuts differ; at the {len(bnd)} boundary cuts alone "
              f"{tb_only['differing']} differ")
    ev = EV.evaluate(tb, "C", "default")
    check("T3 an evaluation runs the truncation test and records it", ev["status"] == "ok" and ev["truncation"]["pass"]
          and ev["truncation"]["cuts"] == len(cuts))


# ---------------------------------------------------------------- T4 boundary
def spliced(tb, other, c):
    """tb with every row after c taken from another made-up world (carried columns recomputed)."""
    over = {}
    for k in ("open", "high", "low", "close", "volume", "is_gap", "fr", "is_fund", "dn", "up"):
        a = np.array(getattr(tb, k))
        a[c + 1:] = getattr(other, k)[c + 1:]
        over[k] = a
    return G.table_with(tb, **over)


def t4_boundary():
    w1 = G.synthetic_table("noise", 301)
    w2o = G.synthetic_table("noise", 302)
    out = {}
    ok_all = True
    for arm in ("A", "B1", "B2", "B3"):
        for i in (2, 11):
            e = G.piece_bounds(i)[1]
            w2 = spliced(w1, w2o, e - 1)
            a1 = EV.run_arm(w1, arm, upto=i, keep_sets=(i,))
            a2 = EV.run_arm(w2, arm, upto=i, keep_sets=(i,))
            same = (a1["picks"] == a2["picks"] and a1["fitness"] == a2["fitness"] and
                    all(np.array_equal(a1["sets"][i][k], a2["sets"][i][k]) for k in ("X", "OP", "FR")))
            changed_after = not np.array_equal(w1.close[e:], w2.close[e:])
            out[f"{arm} piece {i}"] = same and changed_after
            ok_all &= same and changed_after
    check("T4 changing every row after piece i leaves the picks 1..i and the learning set of piece i unchanged "
          "(A, B1, B2, B3; i = 2, 11)", ok_all, str(out))
    s, e = G.piece_bounds(11)
    cl = np.array(w1.close)
    cl[s + 500] *= 1.01
    w3 = G.table_with(w1, close=cl)
    l1 = EV.learning_set(w1.cut(e - 1), 11, "B1")
    l3 = EV.learning_set(w3.cut(e - 1), 11, "B1")
    check("T4 control: changing one row inside piece i changes its learning set", not np.array_equal(l1["X"], l3["X"]))


# ---------------------------------------------------------------- T5 made paths
B2_VAR_BAND = (0.25, 4.0)        # every made path's variance within [1/4, 4] times the piece's (stage 1b)
B2_DRIFT_SE = 1.0                # the pooled mean of the 20 paths within 1.0 piece standard error of mu (stage 1b)
CRASH_AT = {1: 100, 7: 500, 14: 700, 19: 1000}


def crash_piece(pr: dict, c0: int, seed: int) -> dict:
    """A made-up crash piece: 12 consecutive hours from piece-local row c0 replaced by gap 0 and body
    8 x sd(r) x N(0,1) - 3 x sd(r) (8 times the volatility, with a fall of about 36 standard deviations)."""
    q = {k: np.array(v) for k, v in pr.items()}
    sd = float(np.std(q["gap"] + q["body"], ddof=1))
    eps = np.random.default_rng([20261206, 503, seed]).standard_normal(12)
    q["gap"][c0:c0 + 12] = 0.0
    q["body"][c0:c0 + 12] = 8.0 * sd * eps - 3.0 * sd
    return q


def b2_checks(pr: dict, pre: dict, i: int) -> dict:
    """B2 on one piece: the model rebuilt independently, the paths rebuilt from the drawn shocks, funding, the
    variance band of every path and the pooled drift."""
    r = pr["gap"] + pr["body"]
    mu_w, v1_w = float(r.mean()), float(r.var(ddof=1))
    v = np.empty(1080)
    v[0] = v1_w
    for t in range(1, 1080):
        v[t] = 0.03 * (r[t - 1] - mu_w) ** 2 + 0.94 * v[t - 1] + 0.03 * v1_w
    zw = (r - mu_w) / np.sqrt(v)
    zw = zw - zw.mean()
    zw = zw / np.sqrt(np.mean(zw * zw))
    mu, v1, z = MK.b2_model(pr)
    try:
        m2 = MK.make("B2", pr, pre, 20, R.gen(R.P_B2, i, 0))
        over = False
    except MK.MadePathOverflow:
        return {"recursion_exact": False, "funding_ok": False, "drift_ok": False, "variance_ok": False, "ratios": [],
                "drift_se": None, "ratio_summary": None, "overflow": True}
    rs = np.log(m2["close"] / np.concatenate([np.ones((20, 1)), m2["close"][:, :-1]], axis=1))
    vs = np.full(20, v1)
    rec = np.empty((20, 1272))
    for t in range(1272):
        rec[:, t] = mu + np.sqrt(vs) * z[m2["shock_idx"][:, t]]
        vs = 0.03 * (rec[:, t] - mu) ** 2 + 0.94 * vs + 0.03 * v1
    exact = (mu == mu_w and v1 == v1_w and float(np.max(np.abs(z - zw))) < 1e-12 and abs(float(z.mean())) < 1e-12
             and abs(float(np.mean(z * z)) - 1.0) < 1e-12 and float(np.max(np.abs(rec - rs))) < 1e-9
             and bool(np.all(m2["open"][:, 1:] == m2["close"][:, :-1])) and bool(np.all(m2["open"][:, 0] == 1.0)))
    fm = MK.b2_funding(pr)
    hrs = np.arange(1272) % 24
    want_fr = np.array([fm.get(int(h), 0.0) for h in hrs])
    fund = (sorted(fm) == [0, 8, 16] and bool(np.all(m2["fr"] == want_fr[None, :])) and
            bool(np.all(m2["is_fund"] == np.isin(hrs, (0, 8, 16))[None, :])))
    drift = (float(rs.mean()) - mu) / (math.sqrt(v1) / math.sqrt(1080))
    ratios = rs.var(axis=1, ddof=1) / v1
    return {"recursion_exact": bool(exact and not over), "funding_ok": bool(fund),
            "drift_ok": abs(drift) <= B2_DRIFT_SE,
            "variance_ok": bool(np.all((ratios >= B2_VAR_BAND[0]) & (ratios <= B2_VAR_BAND[1]))),
            "ratios": [float(x) for x in ratios], "drift_se": round(drift, 3),
            "ratio_summary": [round(float(ratios.min()), 3), round(float(np.median(ratios)), 3),
                              round(float(ratios.max()), 3)], "overflow": over}


def t5_made():
    tb = G.synthetic_table("noise", 501)
    detail = {}
    ok_b1, ok_b2r, ok_fund, ok_mean, ok_var = True, True, True, True, True
    ratios_all = {}
    for i in (1, 7, 14, 19):
        s, e = G.piece_bounds(i)
        pr, pre = tb.rows(s, e), tb.rows(s - G.WARM, s)
        m1 = MK.make_paths_b1(pr, pre, 20, R.gen(R.P_B1, i, 0))
        src = m1["src"]
        blocks_ok = True
        for b in range(18):
            blk = src[:, b * 72:min(b * 72 + 72, 1272)]
            st = blk[:, :1] // 24
            want = ((st + np.arange(blk.shape[1])[None, :] // 24) % 45) * 24 + np.arange(blk.shape[1])[None, :] % 24
            blocks_ok &= bool(np.array_equal(blk, want))
        xg = np.log(m1["open"] / np.concatenate([np.ones((20, 1)), m1["close"][:, :-1]], axis=1))
        xb = np.log(m1["close"] / m1["open"])
        ok_b1 &= (bool(np.all((src >= 0) & (src < 1080))) and blocks_ok and
                  float(np.max(np.abs(xg - pr["gap"][src]))) < 1e-9 and float(np.max(np.abs(xb - pr["body"][src]))) < 1e-9
                  and np.array_equal(m1["fr"], pr["fr"][src]) and np.array_equal(m1["is_fund"], pr["is_fund"][src])
                  and np.array_equal(m1["hour"], np.tile(np.arange(1272) % 24, (20, 1))))
        for kind, prx in (("noise", pr), ("crash", crash_piece(pr, CRASH_AT[i], i))):
            b = b2_checks(prx, pre, i)
            ok_b2r &= b["recursion_exact"]
            ok_fund &= b["funding_ok"]
            ok_mean &= b["drift_ok"]
            ok_var &= b["variance_ok"]
            ratios_all.setdefault(kind, []).extend(b["ratios"])
            detail[f"{kind} piece {i}"] = {"pooled drift in piece standard errors": b["drift_se"],
                                           "per-path variance ratio min / median / max": b["ratio_summary"],
                                           "overflow": b["overflow"]}
    check("T5a every B1 row is a row of its piece (gap, body, funding, hour; whole 72-row blocks of 3 days, wrapping)",
          ok_b1)
    check("T5b B2 as ruled (ruling 2): the model (mean-reverting variance; shocks centred, unit mean square) and the "
          "paths follow their recursions exactly from the drawn shocks, gap 0, no overflow (noise and crash pieces)",
          ok_b2r)
    check("T5b B2 funding: the piece's mean rate at 00:00, 08:00 and 16:00, none elsewhere", ok_fund)
    check(f"T5b B2 drift: the pooled mean of the 20 paths within {B2_DRIFT_SE} of the piece's standard errors "
          f"(sd(r) / sqrt(1080)) of mu, on 4 noise and 4 crash pieces", ok_mean,
          json.dumps({k: v["pooled drift in piece standard errors"] for k, v in detail.items()}))
    check(f"T5b B2 variance band: EVERY path's var(r*) / var(r) within [{B2_VAR_BAND[0]}, {B2_VAR_BAND[1]}], on 4 noise "
          f"and 4 crash pieces (12 hours at 8 times the volatility)", ok_var,
          json.dumps({k: v["per-path variance ratio min / median / max"] for k, v in detail.items()}))
    NUMBERS["T5"] = {"pieces": detail, "bands": {"variance_ratio_every_path": list(B2_VAR_BAND),
                                                 "pooled_drift_piece_standard_errors": B2_DRIFT_SE,
                                                 "set": "after a scratch probe on other made-up pieces (seeds "
                                                        "601..610): noise 0.57..1.69, crash 0.42..3.25, drift <= 0.61"},
                     "crash": "12 consecutive hours of a made-up noise piece replaced by gap 0 and body 8 x sd(r) x "
                              "N(0,1) - 3 x sd(r), starting at piece-local rows 100 / 500 / 700 / 1000",
                     "all_ratios": {k: {"min": r4(min(v)), "median": r4(np.median(v)), "max": r4(max(v))}
                                    for k, v in ratios_all.items()}}
    # no made path of piece i uses a row outside piece i
    i = 9
    s, e = G.piece_bounds(i)
    rng = np.random.default_rng([20261206, 502])
    over = {}
    for k in ("open", "high", "low", "close", "volume", "fr"):
        a = np.array(getattr(tb, k))
        f = np.exp(0.05 * rng.standard_normal(len(a))) if k != "fr" else None
        outside = np.ones(len(a), dtype=bool)
        outside[s:e] = False
        if k == "close":
            outside[s - 1] = False                         # the close that defines the first row's gap stays
        a[outside] = (a[outside] * f[outside]) if f is not None else (a[outside] + 1e-4)
        over[k] = a
    tbp = G.table_with(tb, **over)
    same = True
    for arm in ("B1", "B2"):
        p1 = MK.make(arm, tb.rows(s, e), tb.rows(s - 192, s), 20, R.gen(MK.PURPOSE[arm], i, 0))
        p2 = MK.make(arm, tbp.rows(s, e), tbp.rows(s - 192, s), 20, R.gen(MK.PURPOSE[arm], i, 0))
        same &= all(np.array_equal(p1[k], p2[k]) for k in ("open", "close", "fr", "is_fund"))
    over2 = dict(over)
    c2 = np.array(over["close"])
    c2[s + 100] *= 1.02
    over2["close"] = c2
    tbq = G.table_with(tb, **over2)
    q1 = MK.make("B1", tb.rows(s, e), tb.rows(s - 192, s), 20, R.gen(3, i, 0))
    q2 = MK.make("B1", tbq.rows(s, e), tbq.rows(s - 192, s), 20, R.gen(3, i, 0))
    check("T5c no made path of piece i uses a row outside piece i (every row outside changed, B1 and B2 identical; "
          "a row inside changed, B1 differs)", same and not np.array_equal(q1["close"], q2["close"]))
    t5_b3(tb)


B3_SPEC_BAND = 0.05      # every path: ||abs(rfft(x)) - amp|| / ||amp|| <= 0.05 (stage 1c; set after a scratch probe on
                         # other made-up pieces, seeds 611..615: IAAFT 0.0030..0.0088; a plain permutation 0.60..0.71)


def spec_err(x: np.ndarray, amp: np.ndarray) -> float:
    return float(np.linalg.norm(np.abs(np.fft.rfft(x)) - amp) / np.linalg.norm(amp))


def t5_b3(tb):
    """B3 (ruling 15): the form, determinism, x a rearrangement of z, the amplitude spectrum, the warm-up rows, the
    funding rows on the funding hours, no dependence on rows after the piece."""
    ok_form, ok_det, ok_perm, ok_spec, ok_cons, ok_warm, ok_fund, ok_after = (True,) * 8
    worst_spec, contrast = 0.0, []
    keys = ("open", "high", "low", "close", "volume", "fr", "is_fund", "hour", "x", "d_shift")
    rng = np.random.default_rng([20261206, 504])
    for i in (1, 7, 14, 19):
        s, e = G.piece_bounds(i)
        pr, pre = tb.rows(s, e), tb.rows(s - G.WARM, s)
        m = MK.make("B3", pr, pre, 20, R.gen(MK.PURPOSE["B3"], i, 0))
        m2 = MK.make("B3", pr, pre, 20, np.random.default_rng(12345))        # another rng argument: not used
        ok_det &= all(np.array_equal(m[k], m2[k]) for k in keys)
        shapes = all(np.shape(m[k]) == (20, 1272) for k in keys[:8])
        made = slice(G.WARM, 1272)
        ok_form &= (shapes and np.shape(m["x"]) == (20, 1080) and bool(np.all((m["d_shift"] >= 0) &
                                                                                (m["d_shift"] <= 44)))
                    and bool(np.all(m["high"][:, made] >= np.maximum(m["open"][:, made], m["close"][:, made])))
                    and bool(np.all(m["low"][:, made] <= np.minimum(m["open"][:, made], m["close"][:, made])))
                    and bool(np.all(m["low"] > 0)) and bool(np.all(m["open"][:, G.WARM] == pre["close"][-1])))
        pc = MK.b3_precompute(MK.b3_input(pr, pre))
        for p in range(20):
            ok_perm &= bool(np.array_equal(np.sort(m["x"][p]), pc["z_sorted"]))
            se = spec_err(m["x"][p], pc["amp"])
            worst_spec = max(worst_spec, se)
            ok_spec &= se <= B3_SPEC_BAND
            contrast.append(spec_err(rng.permutation(pc["z"]), pc["amp"]))
            rs = np.diff(np.log(m["close"][p, G.WARM - 1:]))
            want = m["x"][p] * np.roll(pc["sigma"], 24 * int(m["d_shift"][p]))
            ok_cons &= float(np.max(np.abs(rs - want))) < 1e-9
            hrs = np.arange(1080) % 24
            vol_ok = all(m["volume"][p, G.WARM + k] in set(pr["volume"][hrs == (k % 24)]) for k in range(0, 1080, 37))
            ok_form &= vol_ok
        for k in ("open", "high", "low", "close", "volume", "fr", "is_fund", "hour"):
            ok_warm &= bool(np.all(m[k][:, :G.WARM] == np.asarray(pre[k])[None, :]))
        fh = set(np.asarray(pr["hour"])[np.asarray(pr["is_fund"], dtype=bool)].tolist())
        for p in range(20):
            mh = m["hour"][p, G.WARM:][m["is_fund"][p, G.WARM:]]
            sh = 24 * int(m["d_shift"][p])
            ok_fund &= (set(mh.tolist()) <= fh and int(m["is_fund"][p, G.WARM:].sum()) == int(pr["is_fund"].sum()) and
                        bool(np.array_equal(m["fr"][p, G.WARM:], np.roll(np.where(pr["is_fund"], pr["fr"], 0.0), sh)))
                        and bool(np.array_equal(m["hour"][p, G.WARM:], pr["hour"])))
        over = {}
        for k in ("open", "high", "low", "close", "volume", "fr"):
            a = np.array(getattr(tb, k))
            a[e:] = a[e:] * 1.07 + (1e-4 if k == "fr" else 0.0)
            over[k] = a
        tbp = G.table_with(tb, **over)
        mp = MK.make("B3", tbp.rows(s, e), tbp.rows(s - G.WARM, s), 20, R.gen(5, i, 0))
        ok_after &= all(np.array_equal(m[k], mp[k]) for k in keys)
    s, e = G.piece_bounds(7)
    cl = np.array(tb.close)
    cl[s + 300] *= 1.02
    tbq = G.table_with(tb, close=cl)
    mq = MK.make("B3", tbq.rows(s, e), tbq.rows(s - G.WARM, s), 20, R.gen(5, 7, 0))
    m7 = MK.make("B3", tb.rows(s, e), tb.rows(s - G.WARM, s), 20, R.gen(5, 7, 0))
    ctrl = not np.array_equal(mq["close"], m7["close"])
    check("T5e B3 form: open, high, low, close, volume, fr, is_fund, hour of shape (20, 1272), x (20, 1080), d_shift in "
          "0..44, high >= max(open, close) >= min(open, close) >= low > 0, the made part opens at close[191], volumes "
          "taken from rows of the same hour", ok_form)
    check("T5e B3 determinism: the same paths twice, and with another rng argument (its own seed 38000; ruling 14a)",
          ok_det)
    check("T5e B3: in every path the 1080 standardized values x are exactly a rearrangement of z", ok_perm)
    check(f"T5e B3 amplitude spectrum: every path's ||abs(rfft(x)) - amp|| / ||amp|| <= {B3_SPEC_BAND}", ok_spec,
          f"worst {worst_spec:.4f}; a plain permutation of z reads {min(contrast):.3f} .. {max(contrast):.3f}")
    check("T5e B3 reconstruction: the made log returns equal x times sigma rolled by 24 x d_shift (step 3)", ok_cons)
    check("T5e B3 warm-up rows equal the real 192 rows (every field)", ok_warm)
    check("T5e B3 funding: the made part's funding rows fall on the piece's funding hours (00, 08, 16), as many as the "
          "piece's, the rates rolled with the flag; hours are the real hours", ok_fund)
    check("T5e B3: changing every row after the piece cannot change the paths (4 pieces); a row inside changes them",
          ok_after and ctrl)
    NUMBERS["T5_B3"] = {"spectral_error_worst": r4(worst_spec), "band": B3_SPEC_BAND,
                        "plain_permutation_contrast": [r4(min(contrast)), r4(max(contrast))],
                        "band_set": "after a scratch probe on other made-up pieces (seeds 611..615): 0.0030..0.0088"}


# ---------------------------------------------------------------- T6 determinism and common random numbers
RULINGS_TEXT = " ".join(["Made-up rulings of a test plan for the runner's gate (stage 1b synthetic tests only)."] * 4)


def test_plan(path: Path, rulings: str = RULINGS_TEXT, hashes: dict | None = None, kernel: str | None = None,
              decoy_for: str | None = None) -> str:
    """A made-up plan: the gated files' lines and the kernel line in section 11, the rulings in section 12.
    decoy_for: that file is listed only as "old_<file> <sha256>" (a substring of the true line, not the line)."""
    h = hashes if hashes is not None else {n: hashlib.sha256((HERE / n).read_bytes()).hexdigest()
                                           for n in RUN.GATED_FILES}
    body = "\n".join((f"old_{n} {v}" if n == decoy_for else f"- {n} {v}") for n, v in h.items())
    kc = RUN.kernel_combined() if kernel is None else kernel
    txt = (f"# test plan (made-up)\n\n## 11. stage 2\n\n{body}\n    kernel_combined {kc}\n\n"
           f"## 12. The coordinator's rulings\n\n{rulings + chr(10) if rulings else ''}\n## 13. Questions\n\nnone\n")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(txt, encoding="ascii", newline="\n")
    return hashlib.sha256(path.read_bytes()).hexdigest()


def fresh_dir(name: str) -> Path:
    d = WORK / name
    if d.exists():
        shutil.rmtree(d)
    d.mkdir(parents=True)
    return d


def strip_time(rows):
    return [{k: v for k, v in r.items() if k not in RUN.TIME_FIELDS} for r in rows]


def t6_determinism():
    d1, d2 = fresh_dir("t6_run1"), fresh_dir("t6_run2")
    h1 = test_plan(d1 / "PLAN.md")
    h2 = test_plan(d2 / "PLAN.md")
    t0 = time.time()
    RUN.main(["--plan-sha256", h1, "--all", "--test-world", "noise:401", "--test-dir", str(d1), "--quiet"])
    secs_in = time.time() - t0
    t0 = time.time()
    cp = subprocess.run([sys.executable, "-I", str(HERE / "g10_run.py"), "--plan-sha256", h2, "--all", "--test-world",
                         "noise:401", "--test-dir", str(d2), "--quiet"], capture_output=True, text=True, cwd=str(ROOT))
    secs_child = time.time() - t0
    r1, r2 = RUN.read_log(d1 / "g10_run_log.jsonl"), RUN.read_log(d2 / "g10_run_log.jsonl")
    s1 = json.loads((d1 / "g10_summary.json").read_text(encoding="ascii"))
    s2 = json.loads((d2 / "g10_summary.json").read_text(encoding="ascii"))
    runs = [(r["run"], r["label"], r["status"]) for r in r1]
    check("T6 two runs of the runner give identical logs (time fields aside) and identical summaries",
          cp.returncode == 0 and len(r1) > 0 and strip_time(r1) == strip_time(r2) and s1 == s2,
          f"rows {len(r1)} = {len(r2)}: {runs}; child exit {cp.returncode}")
    ok_tr = all(r.get("truncation", {}).get("pass") for r in r1 if r["status"] == "ok")
    eng = max(r["reading"]["engine_check_max_abs_diff"] for r in r1 if r["status"] == "ok")
    check("T6 every logged evaluation passed its truncation test; the array engine beside the kernel's differs by 0",
          ok_tr and eng == 0.0, f"max engine diff {eng}")
    NUMBERS["T6"] = {"world": "noise:401", "seconds_full_run_in_process": round(secs_in, 1),
                     "seconds_full_run_child_process": round(secs_child, 1), "rows": runs, "outcome": s1["outcome"],
                     "sharpes": {f"{r['run']} {r['label']}": r4(r["reading"]["sharpe"]) for r in r1
                                 if r["status"] == "ok"}}
    # common random numbers
    tb = G.synthetic_table("noise", 402)
    npc = G.N_PIECES - 1
    arms = {a: EV.run_arm(tb, a) for a in ("A", "B1", "B2", "B3")}
    dg = {a: arms[a]["digests"] for a in arms}
    same_fresh = all(dg["A"][p]["fresh"] == dg[a][p]["fresh"] for a in arms for p in range(npc))
    same_mut = all(dg["A"][p]["mutation"] == dg[a][p]["mutation"] for a in arms for p in range(npc))
    want_fresh = [R.rules_digest(R.starting_draws(1))] + [R.rules_digest(R.take(R.starting_draws(p), np.arange(24)))
                                                          for p in range(2, npc + 1)]
    c_ok = [dg["A"][p]["fresh"] for p in range(npc)] == want_fresh
    shas = {a: EV.draws_sha256(dg[a]) for a in arms}
    check("T6 common random numbers: every arm uses the same starting draws (C's 32 = piece's draws; the arms' 24 "
          "fresh = their first 24) and the same mutation draws, on all 19 pieces", same_fresh and same_mut and c_ok
          and len(set(shas.values())) == 1, f"draws sha256 equal across arms: {len(set(shas.values())) == 1}")
    nd = {b: int(sum(1 for pa, pb in zip(arms["A"]["picks"], arms[b]["picks"]) if pa != pb))
          for b in ("B1", "B2", "B3")}
    NUMBERS["T6_picks_differing_from_A"] = {"world": "noise:402", "B1": nd["B1"], "B2": nd["B2"], "B3": nd["B3"],
                                            "of": npc}
    check("T6 the made paths change what the loop picks: on a noise world the picks of B1, B2 and B3 each differ "
          "from A's on at least one piece (rulings 9, 15)", all(nd[b] >= 1 for b in nd),
          f"B1 differs on {nd['B1']} of {npc} pieces, B2 on {nd['B2']}, B3 on {nd['B3']}")


# ---------------------------------------------------------------- T7 screen, order, summary
def fake_reading(sharpe, avg=0.0, nd=30, years=(1.0, 1.0, 1.0), before=None):
    ys = {str(y): {"sharpe": v, "n_days": 100, "return": 0.0} for y, v in zip((2020, 2021, 2022), years) if v is not None}
    return {"sharpe": sharpe, "sharpe_before_costs": sharpe if before is None else before, "avg_position": avg,
            "direction_changes": nd, "years": ys, "piece_sharpe": [0.0] * 19}


def t7_screen():
    ok = True
    ok &= EV.direction_flips(np.array([0.5, -0.005, 0.3])) == 0 and EV.direction_flips(np.array([0.5, -0.005, 0.3]),
                                                                                         0.0) == 2
    ok &= EV.direction_flips(np.array([0.5, 0.0, -0.3, 0.0, -0.2, 0.4, 0.4, -0.02])) == 3
    check("T7 changes of direction: sign flips, |p| <= 0.01 skipped (exact-zero variant beside it)", ok)
    cases = [(EV.s0(fake_reading(1, nd=20)), True), (EV.s0(fake_reading(1, nd=19)), False),
             (EV.s1(fake_reading(1, avg=0.2004)), True), (EV.s1(fake_reading(1, avg=0.2006)), False),
             (EV.s1(fake_reading(1, avg=-0.2)), True), (EV.s2(fake_reading(1.549)), True),
             (EV.s2(fake_reading(1.548)), False), (EV.s3(fake_reading(1, years=(0.1, 0.2, 0.001))), True),
             (EV.s3(fake_reading(1, years=(0.1, 0.2, None))), False),
             (EV.s3(fake_reading(1, years=(0.1, 0.2, 0.0004))), False),
             (EV.s3(fake_reading(1, years=(-0.1, 0.2, 0.3))), False),
             (EV.s4(fake_reading(2.0), fake_reading(1.0)), True), (EV.s4(fake_reading(2.0), fake_reading(1.001)), False),
             (EV.s4(fake_reading(2.0, before=1.5), fake_reading(0.5, before=0.6)), False),
             (EV.s4(fake_reading(2.0, before=2.6), fake_reading(1.2, before=1.6)), False),
             (EV.s4(fake_reading(2.0, before=2.6), fake_reading(1.0, before=1.6)), True),
             (EV.s4(fake_reading(2.0), None), False), (EV.s5(fake_reading(2.0), fake_reading(0.999)), True),
             (EV.s5(fake_reading(2.0), fake_reading(1.0)), False), (EV.s6(fake_reading(0.001)), True),
             (EV.s6(fake_reading(0.0004)), False), (EV.s6(fake_reading(-0.5)), False)]
    got = [bool(c["pass"]) == want for c, want in cases]
    check(f"T7 S0..S6 on hand-made readings ({len(cases)} cases with known answers; floor 1.549; S4 after AND before "
          f"costs, ruling 3)", all(got) and round(EV.FLOOR, 3) == 1.549, f"{sum(got)} of {len(got)}")
    ev_cases = [({"engine_check_max_abs_diff": 0.0, "engine_check_events_equal": True}, None),
                ({"engine_check_max_abs_diff": 1e-17, "engine_check_events_equal": True}, "void"),
                ({"engine_check_max_abs_diff": 0.0, "engine_check_events_equal": False}, "void"),
                ({"engine_check_max_abs_diff": None, "engine_check_events_equal": True}, "void")]
    ok_ev = all((EV.engine_check_void(rd) is None) == (want is None) for rd, want in ev_cases)
    check("T7 the engine self-check makes an evaluation void on any difference or different events (ruling 7)", ok_ev)
    fb = EV.first_bar(fake_reading(2.0, avg=0.25))
    check("T7 first bar: the first failed item is named", (not fb["pass"]) and fb["first_failed"] == "S1")
    cp = EV.corner([{"L": 2, "d": 1, "theta": 0.3, "k": 1.0, "e": 1}, {"L": 168, "d": -1, "theta": 0.3, "k": 1.0, "e": 24},
                    {"L": 10, "d": 1, "theta": 0.3, "k": 1.0, "e": 5}], 0.8)
    cq = EV.corner([{"L": 168, "d": -1, "theta": 0.3, "k": 1.0, "e": 24}, {"L": 10, "d": 1, "theta": 0.3, "k": 1.0,
                                                                         "e": 5}], 1.2)
    check("T7 corners: L and e times 0.8 / 1.2, rounded half up, clipped",
          [(c["L"], c["e"]) for c in cp] == [(2, 1), (134, 19), (8, 4)] and [(c["L"], c["e"]) for c in cq] ==
          [(168, 24), (12, 6)])
    P = np.zeros(G.N_DEV)
    dlo, dhi = G.decision_rows()
    P[dlo:dhi + 1] = np.arange(dhi - dlo + 1) + 1.0
    Q = EV.late(P)
    check("T7 the late copy is the same positions 720 rows later, 0 on the first 720 decision rows",
          bool(np.all(Q[dlo:dlo + 720] == 0) and Q[dlo + 720] == P[dlo] and Q[dhi] == P[dhi - 720]))
    x = np.array([0.01, -0.01, 0.02])
    check("T7 the Sharpe of a hand series (mean / sd(ddof 1) x sqrt(365))",
          abs(S.sharpe(x) - (x.mean() / x.std(ddof=1) * math.sqrt(365))) < 1e-12 and abs(S.sharpe(x) - 8.3383) < 1e-3)
    # the order and the summary on fake rows
    good = {"status": "ok", "reading": fake_reading(2.8), "first_bar": {"pass": True, "first_failed": None}}
    badr = {"status": "ok", "reading": fake_reading(0.3), "first_bar": {"pass": False, "first_failed": "S2"}}
    rows = [dict(run="C", label="default", status="ok", reading=fake_reading(1.5)),
            dict(run="H", label="default", status="ok", reading=fake_reading(1.0)),
            dict(good, run="A", label="default"), dict(badr, run="B1", label="default"),
            dict(badr, run="B2", label="default"), dict(run="B3", label="default", status="not_filed")]
    n1 = RUN.next_expected(rows)
    rows2 = rows + [dict(run="A", label="late", status="ok", reading=fake_reading(0.5))]
    n2 = RUN.next_expected(rows2)
    rows3 = rows2 + [dict(run="A", label="corner08", status="ok", reading=fake_reading(1.0)),
                     dict(run="A", label="corner12", status="ok", reading=fake_reading(0.2))]
    sm = RUN.summary(rows3)
    rows4 = rows2[:-1] + [dict(run="A", label="late", status="ok", reading=fake_reading(1.5))]
    sm4 = RUN.summary(rows4)
    rows5 = [dict(r) for r in rows[:2]] + [dict(badr, run=a, label="default") for a in ("A", "B1", "B2")] + [rows[5]]
    sm5 = RUN.summary(rows5)
    rows6 = [dict(rows[0], reading=fake_reading(2.0))] + rows[1:]
    rows7 = rows5[:2] + [dict(run="A", label="default", status="fault")] + rows5[3:]
    rows8 = rows5[:2] + [dict(run="A", label="default", status="void", void_cause="truncation")] + rows5[3:]
    sm7, sm8 = RUN.summary(rows7), RUN.summary(rows8)
    check("T7 summary: a fault or a void in a due arm's default gives UNRESOLVED_FAULT, never a close; B3's not_filed "
          "is not a fault (ruling 6)", sm7["outcome"] == "UNRESOLVED_FAULT" and sm8["outcome"] == "UNRESOLVED_FAULT"
          and sm5["outcome"] == "CLOSED_AT_FIRST_BAR" and sm7["arms_with_fault_or_void"] == ["A"],
          f"{sm7['outcome']}, {sm8['outcome']}, {sm5['outcome']}")
    check("T7 order: after the first readings, A (through S0..S4) gets its late copy, then its corners; "
          "not_filed is not an evaluation", n1 == ("A", "late") and n2 == ("A", "corner08") and
          RUN.n_evaluations(rows) == 5 and RUN.next_expected(rows3) is None, f"{n1}, {n2}")
    check("T7 summary: PASS when an arm clears S0..S6; stops at a failed late copy; CLOSED_AT_FIRST_BAR when no arm "
          "clears the first bar; S4 failing stops the follow-ups",
          sm["outcome"] == "PASS" and sm["cleared_S0_S6"] == ["A"] and sm4["outcome"] == "CLOSED_NO_ARM_THROUGH_S0_S6"
          and sm5["outcome"] == "CLOSED_AT_FIRST_BAR" and RUN.next_expected(rows6) is None,
          f"{sm['outcome']}, {sm4['outcome']}, {sm5['outcome']}")


# ---------------------------------------------------------------- T8 the gate
def simulate_order(sharpes: dict, follow: dict, cap_stop: bool = True) -> tuple:
    """A hand-made log grown by the runner's own order: base rows C, H, A, B1, B2, B3 (C 1.0 after and before costs,
    each arm through the first bar at its given Sharpe), then every evaluation next_expected names, with the reading
    follow[(arm, label)]; stops at the cap or when the order is complete."""
    good = {"status": "ok", "first_bar": {"pass": True, "first_failed": None}}
    rows = [dict(run="C", label="default", status="ok", reading=fake_reading(1.0)),
            dict(run="H", label="default", status="ok", reading=fake_reading(0.5))]
    rows += [dict(good, run=a, label="default", reading=fake_reading(sharpes[a])) for a in ("A", "B1", "B2", "B3")]
    seq = []
    while True:
        nxt = RUN.next_expected(rows)
        if nxt is None or (cap_stop and RUN.n_evaluations(rows) >= RUN.CAP):
            break
        rows.append(dict(run=nxt[0], label=nxt[1], status="ok", reading=fake_reading(follow[nxt])))
        seq.append(nxt)
    return rows, seq


def t8_four_arms():
    """Ruling 16: follow-ups in descending order of the joined Sharpe after costs; the cap; UNRESOLVED_BUDGET."""
    sh = {"A": 2.5, "B1": 3.0, "B2": 2.8, "B3": 2.6}
    follow = {(a, lab): v for a in sh for lab, v in (("late", 0.1), ("corner08", 1.0), ("corner12", -0.1))}
    rows, seq = simulate_order(sh, follow)
    want = [("B1", "late"), ("B1", "corner08"), ("B1", "corner12"), ("B2", "late"), ("B2", "corner08"),
            ("B2", "corner12"), ("B3", "late"), ("B3", "corner08")]
    sm = RUN.summary(rows)
    ok1 = (RUN.follow_up_arms(rows) == ["B1", "B2", "B3", "A"] and seq == want and RUN.n_evaluations(rows) == 14
           and RUN.next_expected(rows) == ("B3", "corner12") and refused(lambda: RUN.budget_check(rows, "B3", "corner12"))
           and sm["outcome"] == "UNRESOLVED_BUDGET")
    check("T8 four arms through S4 (hand-made log): follow-ups in descending order of Sharpe (B1, B2, B3, A), each "
          "stopping at its first failure; the cap stops at 14 with B3's 1.2 corner due; outcome UNRESOLVED_BUDGET "
          "(ruling 16)", ok1, f"follow-up order {RUN.follow_up_arms(rows)}; {len(seq)} follow-ups; outcome {sm['outcome']}")
    follow2 = dict(follow)
    follow2[("B1", "corner12")] = 0.4
    rows2, _ = simulate_order(sh, follow2)
    sm2 = RUN.summary(rows2)
    sh3 = {"A": 2.6, "B1": 2.6004, "B2": 2.0, "B3": 2.0}
    rows3, seq3 = simulate_order(sh3, {k: 0.1 for k in follow})
    check("T8 the cap reached with a follow-up due but an arm through S0..S6 is a PASS; ties at three decimals go in "
          "the order A, B1, B2, B3", sm2["outcome"] == "PASS" and sm2["cap_reached_with_evaluation_due"] and
          RUN.follow_up_arms(rows3)[:2] == ["A", "B1"] and RUN.follow_up_arms(rows3)[2:] == ["B2", "B3"],
          f"{sm2['outcome']}; tie order {RUN.follow_up_arms(rows3)}")
    # end to end on a made-up planted world, four arms, through the runner
    d = fresh_dir("t8_four_arms")
    h = test_plan(d / "PLAN.md")
    t0 = time.time()
    stopped = None
    try:
        RUN.main(["--plan-sha256", h, "--all", "--test-world", "planted:1", "--test-dir", str(d), "--quiet"])
    except RUN.Refused as exc:
        stopped = str(exc)[:200]
    secs = time.time() - t0
    lg = RUN.read_log(d / "g10_run_log.jsonl")
    sm = json.loads((d / "g10_summary.json").read_text(encoding="ascii")) if (d / "g10_summary.json").exists() else {}
    in_order = all(RUN.next_expected(lg[:i]) == (lg[i]["run"], lg[i]["label"]) for i in range(len(lg)))
    through_s4 = RUN.follow_up_arms(lg)
    sharpes = {a: r4(RUN._row(lg, a)["reading"]["sharpe"]) for a in EV.ARMS if RUN._ok(RUN._row(lg, a))}
    desc = [sharpes[a] for a in through_s4] == sorted([sharpes[a] for a in through_s4], reverse=True)
    due = RUN.next_expected(lg)
    n_ev = RUN.n_evaluations(lg)
    ok_cap = n_ev <= RUN.CAP and (due is None or (n_ev == RUN.CAP and stopped is not None))
    ok_out = (sm.get("outcome") == "PASS") if sm.get("cleared_S0_S6") else (
        sm.get("outcome") == "UNRESOLVED_BUDGET" if due is not None else sm.get("outcome", "").startswith("CLOSED"))
    NUMBERS["T8_four_arms_end_to_end"] = {"world": "planted:1", "seconds": round(secs, 1), "evaluations": n_ev,
                                          "rows": [(r["run"], r["label"], r["status"]) for r in lg],
                                          "arms_through_S4": through_s4, "sharpes": sharpes, "next_due": due,
                                          "outcome": sm.get("outcome"), "cleared_S0_S6": sm.get("cleared_S0_S6"),
                                          "runner_stopped": stopped}
    check("T8 end to end on a made-up planted world with four arms: at least three arms through S4; every row in the "
          "order the runner names; follow-ups in descending order of Sharpe; at most 14 evaluations, the runner stopping "
          "at the cap with an evaluation due; the outcome never CLOSED while one is due",
          len(through_s4) >= 3 and in_order and desc and ok_cap and ok_out,
          f"arms through S4 {through_s4} (Sharpes {sharpes}); {n_ev} evaluations; next due {due}; outcome "
          f"{sm.get('outcome')}; {secs:.0f} s")


def chained_rows(path: Path, plan_h: str, n: int, status="ok") -> None:
    for i in range(n):
        RUN.append(path, {"run": f"X{i}", "label": "default", "status": status}, plan_h)


def t8_gate():
    d = fresh_dir("t8_gate")
    h = test_plan(d / "PLAN.md")
    ok_pos = RUN.plan_gate(h, d / "PLAN.md") == h
    check("T8 control: a plan with rulings and the right hashes passes the gate", ok_pos)
    he = test_plan(d / "PLAN_empty.md", rulings="")
    check("T8 refused: section 12 empty", refused(lambda: RUN.plan_gate(he, d / "PLAN_empty.md")))
    hp = test_plan(d / "PLAN_ph.md", rulings=RUN.PLACEHOLDER)
    check("T8 refused: section 12 holding only the placeholder", refused(lambda: RUN.plan_gate(hp, d / "PLAN_ph.md")))
    check("T8 refused: a wrong plan hash", refused(lambda: RUN.plan_gate("0" * 64, d / "PLAN.md")))
    cdir = d / "files"
    cdir.mkdir()
    for n in RUN.GATED_FILES:
        shutil.copyfile(HERE / n, cdir / n)
    with open(cdir / "g10_eval.py", "a", encoding="ascii", newline="\n") as f:
        f.write("# changed\n")
    check("T8 refused: a changed file", refused(lambda: RUN.plan_gate(h, d / "PLAN.md", files_dir=cdir)))
    hw = test_plan(d / "PLAN_wrong.md", hashes={n: ("f" * 64 if n == "g10_rules.py" else
                                                    hashlib.sha256((HERE / n).read_bytes()).hexdigest())
                                                for n in RUN.GATED_FILES})
    check("T8 refused: the plan lists another hash for a file", refused(lambda: RUN.plan_gate(hw, d / "PLAN_wrong.md")))
    hk = test_plan(d / "PLAN_kernel.md", kernel="0" * 64)
    check("T8 refused: a wrong kernel_combined line (ruling 10)", refused(lambda: RUN.plan_gate(hk, d / "PLAN_kernel.md")))
    hd = test_plan(d / "PLAN_decoy.md", decoy_for="g10_eval.py")
    sha_eval = hashlib.sha256((HERE / "g10_eval.py").read_bytes()).hexdigest()
    sub = f"g10_eval.py {sha_eval}" in (d / "PLAN_decoy.md").read_text(encoding="ascii")
    check("T8 refused: a decoy line \"old_g10_eval.py <sha256>\" does not satisfy the gate, although the true line is a "
          "substring of it (ruling 10)", sub and refused(lambda: RUN.plan_gate(hd, d / "PLAN_decoy.md")))
    ht = test_plan(d / "PLAN_tbd.md", rulings="TBD")
    h199 = test_plan(d / "PLAN_199.md", rulings="x" * 199)
    h200 = test_plan(d / "PLAN_200.md", rulings="x" * 100 + " " + "x" * 100)
    check("T8 refused: section 12 holding only \"TBD\", or 199 non-space characters; 200 pass (ruling 10)",
          refused(lambda: RUN.plan_gate(ht, d / "PLAN_tbd.md")) and refused(lambda: RUN.plan_gate(h199, d / "PLAN_199.md"))
          and RUN.plan_gate(h200, d / "PLAN_200.md") == h200)
    lg = d / "g10_run_log.jsonl"
    chained_rows(lg, h, 3)
    ok_chain = RUN.verify_chain(lg, h) == 3
    lines = lg.read_text(encoding="ascii").split("\n")
    lines[1] = lines[1].replace('"X1"', '"X9"')
    lg.write_text("\n".join(lines), encoding="ascii", newline="\n")
    check("T8 refused: a broken log chain (one row edited)", ok_chain and refused(lambda: RUN.verify_chain(lg, h)) and
          refused(lambda: RUN.main(["--plan-sha256", h, "--summary", "--test-world", "noise:1", "--test-dir", str(d),
                                    "--quiet"])))
    lg.unlink()
    chained_rows(lg, h, 14)
    rows = RUN.read_log(lg)
    check("T8 refused: the 15th evaluation", RUN.n_evaluations(rows) == 14 and
          refused(lambda: RUN.budget_check(rows, "B1", "late")) and
          refused(lambda: RUN.main(["--plan-sha256", h, "--next", "--test-world", "noise:1", "--test-dir", str(d),
                                    "--quiet"])))
    lg.unlink()
    chained_rows(lg, h, 13)
    RUN.append(lg, {"run": "B3", "label": "default", "status": "not_filed"}, h)
    check("T8 a not_filed row is not counted (13 evaluations + 1 not_filed)", RUN.n_evaluations(RUN.read_log(lg)) == 13)
    out = ROOT / "_build" / "kp038_outside"
    check("T8 refused: a test directory outside _build/kp038, or half a test switch",
          refused(lambda: RUN.resolve_mode("noise:1", str(out))) and refused(lambda: RUN.resolve_mode("noise:1", None))
          and refused(lambda: RUN.resolve_mode(None, str(d))) and not out.exists())
    real = ROOT / "generations" / "gen010" / "PLAN.md"
    if real.exists():
        hr = hashlib.sha256(real.read_bytes()).hexdigest()
        saved = (RUN.load_data, RUN.RUN_LOG, RUN.SUMMARY)

        def no_real_rows(mode):                            # stage 1: even a broken gate could not read a stored row
            raise RuntimeError("stage 1: the data source is disabled in this test")
        RUN.load_data, RUN.RUN_LOG, RUN.SUMMARY = no_real_rows, d / "real_log.jsonl", d / "real_summary.json"
        try:
            ok_real = refused(lambda: RUN.main(["--plan-sha256", hr, "--next", "--quiet"]))
        except RuntimeError:
            ok_real = False
        finally:
            RUN.load_data, RUN.RUN_LOG, RUN.SUMMARY = saved
        check("T8 refused: the real plan as written (section 12 empty) refuses before any row is read",
              ok_real and not (d / "real_log.jsonl").exists() and not (HERE / "g10_run_log.jsonl").exists())
    else:
        check("T8 refused: the real plan as written (section 12 empty)", False, "generations/gen010/PLAN.md missing")


# ---------------------------------------------------------------- T9 the walk-forward's alignment
def flip_frames(seed: int = 1, beta: float = G.PLANT_BETA, L0: int = G.PLANT_L0) -> dict:
    """A MADE-UP world whose planted momentum flips sign every piece: the expected hourly return is
    s x beta x sigma x tanh(z), z the past L0 hours' move over sigma sqrt(L0), s = +1 on odd pieces (and the warm-up and
    the rows before DEV), -1 on even pieces (pieces on the study's own grid)."""
    rng = np.random.default_rng([20261206, 78, int(seed)])
    idx = pd.date_range(G.T(G.SYN_START), G.T(C.DEV_END), freq="h").as_unit("ns")
    n = len(idx)
    k = (idx.asi8 - G.DEV_START.value) // G.HOUR_NS
    piece = np.where(k >= G.WARM, (k - G.WARM) // G.PIECE + 1, 1)
    sgn = np.where(piece % 2 == 1, 1.0, -1.0)
    sig = G.SYN_SIGMA
    eps = rng.standard_normal(n)
    r = np.zeros(n)
    x = np.zeros(n + 1)
    den = sig * math.sqrt(L0)
    for t in range(n):
        zz = (x[t] - x[t - L0]) / den if t >= L0 else 0.0
        r[t] = sgn[t] * beta * sig * math.tanh(zz) + sig * eps[t]
        x[t + 1] = x[t] + r[t]
    a = 0.1 * sig * rng.standard_normal(n)
    close = 20000.0 * np.exp(np.cumsum(r))
    op = np.r_[20000.0, close[:-1]] * np.exp(a)
    hi = np.maximum(op, close) * np.exp(0.3 * sig * np.abs(rng.standard_normal(n)))
    lo = np.minimum(op, close) * np.exp(-0.3 * sig * np.abs(rng.standard_normal(n)))
    vol = 1000.0 * np.exp(0.3 * rng.standard_normal(n))
    kl = pd.DataFrame({"open": op, "high": hi, "low": lo, "close": close, "volume": vol, "quote_volume": vol * close,
                       "trades": np.full(n, 100.0), "taker_buy_volume": vol / 2, "taker_buy_quote_volume": vol * close / 2,
                       "is_gap": np.zeros(n, dtype=bool)}, index=idx)
    fh = idx[np.isin(idx.hour, (0, 8, 16))]
    fu = pd.DataFrame({"rate": 1e-4 + 1e-4 * rng.standard_normal(len(fh)), "interval_hours": np.full(len(fh), 8.0),
                       "offset_ms": np.zeros(len(fh))}, index=fh)
    mk = pd.DataFrame({"open": op, "high": hi, "low": lo, "close": close, "samples": np.full(n, 3600.0)}, index=idx)
    return {"klines": kl, "funding": fu, "mark_klines": mk}


def score_rows(P: np.ndarray, tb, lo: int, hi: int) -> dict:
    """The kernel's core engine and statistics over rows lo..hi (the target at row j = P[j - 1])."""
    sl = slice(lo, hi + 1)
    out = {}
    for key, cost in (("after_costs", C.COST_RATE), ("before_costs", 0.0)):
        run = E.run(tb.times()[sl], tb.open[sl], tb.dn[sl], tb.up[sl], tb.fr[sl], np.ascontiguousarray(P[lo - 1:hi]),
                    cost_rate=cost)
        d = run.daily_returns()
        out[key] = float(S.sharpe(d))
        out["n_days"] = int(len(d))
    return out


def t9_flip():
    tb = G.build_table(reader=G.synthetic_reader(flip_frames(1)), strict=True)
    ar = EV.run_arm(tb, "A")
    picks = ar["picks"]
    wf = EV.score(EV.oos_positions(tb, picks), tb)
    P = np.zeros(len(tb))
    for j in range(1, G.N_PIECES):                     # the pick of piece j traded on piece j itself (the planted leak)
        lo, v = EV.piece_positions(tb, j, picks[j - 1])
        P[lo:lo + len(v)] = v
    own = score_rows(P, tb, G.piece_bounds(1)[0], G.piece_bounds(G.N_PIECES - 1)[1] - 1)
    d_match = int(sum(1 for j, p in enumerate(picks, 1) if p["d"] == (1 if j % 2 == 1 else -1)))
    a3 = EV.run_arm(tb, "B3")
    P3 = np.zeros(len(tb))
    for j in range(1, G.N_PIECES):
        lo, v = EV.piece_positions(tb, j, a3["picks"][j - 1])
        P3[lo:lo + len(v)] = v
    NUMBERS["T9_B3_for_information"] = {
        "walk_forward_sharpe_after_costs": r4(EV.score(EV.oos_positions(tb, a3["picks"]), tb)["sharpe"]),
        "own_piece_sharpe_after_costs": r4(score_rows(P3, tb, G.piece_bounds(1)[0],
                                                      G.piece_bounds(G.N_PIECES - 1)[1] - 1)["after_costs"])}
    NUMBERS["T9"] = {"world": "flip:1 (planted momentum flipping sign every piece; beta 0.12, L0 24)",
                     "walk_forward_sharpe_after_costs": r4(wf["sharpe"]),
                     "walk_forward_sharpe_before_costs": r4(wf["sharpe_before_costs"]),
                     "own_piece_sharpe_after_costs": r4(own["after_costs"]),
                     "own_piece_sharpe_before_costs": r4(own["before_costs"]), "own_piece_days": own["n_days"],
                     "picks_whose_d_matches_their_own_piece": d_match}
    check("T9 alignment: on a world whose planted momentum flips every piece, the correct walk-forward of arm A reads "
          "at most -1.0 after costs AND the same picks traded on their own learning piece read at least 1.549 "
          "(ruling 8)", round(wf["sharpe"], 3) <= -1.0 and round(own["after_costs"], 3) >= round(EV.FLOOR, 3),
          f"walk-forward {wf['sharpe']:+.3f}; own piece {own['after_costs']:+.3f} ({own['n_days']} days); "
          f"picks whose d matches their own piece: {d_match} of 19")


def main() -> int:
    t_all = time.time()
    m = EV.memory_kb()
    print(f"memory: physical {m['phys_kb']} KB, commit {m['commit_kb']} KB")
    if not EV.memory_ok(m):
        print("STOP: under the memory floor")
        return 2
    WORK.mkdir(parents=True, exist_ok=True)
    for fn in (t0_loader, t0_source_scan, t0_engine, t0_family, t0_geometry, t1_planted, t2_noise, t3_leaks,
               t4_boundary, t5_made, t6_determinism, t7_screen, t8_gate, t8_four_arms, t9_flip):
        t0 = time.time()
        try:
            fn()
        except Exception as exc:                           # a test that crashes is a failed check
            check(f"{fn.__name__} crashed", False, repr(exc)[:500])
        NUMBERS.setdefault("seconds", {})[fn.__name__] = round(time.time() - t0, 1)
    n_pass = sum(1 for r in RESULTS if r["pass"])
    out = {"what": "KP-038 stage 1 synthetic tests (made-up worlds only; no stored table read)",
           "stage": "1c (arm B3 coded from the second assistant's text, ruling 14; its tests, ruling 15: T5e, T4, T2, "
                    "T6, T1 and T9 for information; the order with four arms and UNRESOLVED_BUDGET, ruling 16: T8; "
                    "stage 1b's rulings 1 to 13 kept)",
           "checks": RESULTS, "passed": n_pass, "total": len(RESULTS), "numbers": NUMBERS,
           "files_sha256": EV.study_hashes(), "versions": EV.versions(), "seconds": round(time.time() - t_all, 1),
           "at": EV.now_utc()}
    OUT.write_text(json.dumps(out, indent=1, sort_keys=True) + "\n", encoding="ascii", newline="\n")
    print(f"{n_pass} of {len(RESULTS)} checks pass; wrote {OUT.name} in {out['seconds']} s")
    return 0 if n_pass == len(RESULTS) else 1


if __name__ == "__main__":
    sys.exit(main())
