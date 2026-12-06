"""KP-039, generation 11, round 1, stage 1: SYNTHETIC TESTS (made-up worlds only; no stored table is read).

    .venv\\Scripts\\python.exe -I studies\\kp039\\g11_synthetic_tests.py

Made-up worlds (g11_panel.synthetic_tables: a made-up BTC with fat tails and changing volatility, ETH and 29 more
made-up coins with every stored field, funding every 8 hours, rows after the DEV cut included on purpose) are served to
the study's code through its loader's `reader` argument. Checked (generations/gen011/PLAN.md, section 8):
  T0  support: the loader drops (non-strict) or refuses (strict) rows after 2022-06-30 23:00 for klines, funding and
      mark; the store holds nothing after the cut; no study file names another ceiling, a ValHandle, the sandbox, the
      evaluator or the access log; the corners; the hold and the late copy on hand-made arrays; the trigger on a
      hand-made series; the made-up world's arena T; the runner refuses on the real plan before any row is read.
  T1  a world in which the coins follow BTC two hours late: H1 clears S2 and its control does not explain it (S4).
  T2  twenty worlds in which the coins move with BTC inside the hour and nothing is delayed: every hypothesis averages
      about zero before costs (within 0.5) and at most zero after, clearing S2 in at most two of twenty.
  T3  planted leaks are caught by the truncation test (the driver read one row ahead, for BTC and for ETH; the in-play
      mask a month early); every honest book (defaults, a late copy, a corner, controls) passes it and the hold check.
  T4  the world of T2 with a deliberately misaligned copy of H1 (BTC's bar of hour t held during hour t): the
      misaligned copy clears S2 and the correctly aligned rule does not.
  T5  a world in which the coins' OWN past move drives the next hours: wherever a hypothesis clears S2 there, S4 fails
      because its control does as well (and at least one hypothesis clears S2, so the test bites).
  T6  the screen's functions on hand-made readings with known answers (floors, the yearly parts and their joining,
      S0 to S6 at their boundaries, the corners).
  T7  determinism: two runs of the runner on one made-up world give identical logs (time fields aside).
  T8  the gate and the order: refusals (wrong plan hash, empty or short section 12, a wrong kernel line, a changed
      file, a decoy line, a broken chain, the 15th evaluation, out of order, a repeat), the follow-up order on
      hand-made logs, each of the four outcomes, and the whole order end to end through the runner on a made-up world
      (the truncation test in its registered form: this run is also the timing of a full run).
  Stage 1b (the second assistant's G1 and G2): T0o to T0q (the timer, the K-hour imbalance and return, their corners);
  G1 and G2 in T2, T3 (honest books and a leak each), T7 and T8 (five first readings; the cap allows at most two
  hypotheses followed in full, T8o); T4b: G2's misaligned copy wins in the same-hour world; T9: a world in which the
  coins follow BTC's one-sided taker flow, where G2 clears S2; G1 and G2 on the delay world for information (T1).
Some checks run the truncation test with fewer random cuts than registered (TRUNC_RANDOM set in this process only; the
runner refuses that form on real rows); the end-to-end run of T8 uses the registered 300.
Output: studies/kp039/g11_synthetic_stage1.json.
"""
from __future__ import annotations

import hashlib
import json
import re
import shutil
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
from omr import stats as S  # noqa: E402

import g11_eval as EV  # noqa: E402
import g11_panel as G  # noqa: E402
import g11_run as R  # noqa: E402
import g11_signals as SG  # noqa: E402

OUT = HERE / "g11_synthetic_stage1.json"
BUILD = ROOT / "_build" / "kp039"
RESULTS = []
INFO = {}
REG_RANDOM = EV.TRUNC_RANDOM


def check(name: str, ok: bool, detail="") -> None:
    RESULTS.append({"check": name, "pass": bool(ok), "detail": str(detail)})
    print(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f"  ({detail})" if detail else ""), flush=True)


def stores(kind: str, seed: int) -> tuple:
    return G.synthetic_store("T", kind, seed), G.synthetic_store("E", kind, seed)


def read(store, run, label="default", W=None):
    Wb, syms, g, det = SG.build(store, run, label)
    arena = SG.arena_of(run)
    return EV.reading(Wb if W is None else W, det["panel"], arena, EV.span_of(store, arena)), Wb, det


def r3(x):
    return None if x is None else round(float(x), 3)


# ---------------------------------------------------------------- T0 support
def t0_support():
    tables, sym = G.synthetic_tables("same", 1)
    rd = G.reader_of(tables)
    kl = tables[("klines", G.BTC)]
    out = G.load_table("klines", G.BTC, reader=rd, strict=False)
    check("T0a klines: last row kept 2022-06-30 23:00, later rows in the source dropped",
          out.index.max() == G.DEV_CUT and (kl.index > G.DEV_CUT).sum() > 0, f"{int((kl.index > G.DEV_CUT).sum())} later rows")
    fu = tables[("funding", G.BTC)]
    out = G.load_table("funding", G.BTC, reader=rd, strict=False)
    check("T0b funding: 2022-06-30 16:00 kept, 2022-07-01 00:00 dropped",
          out.index.max() == G.T("2022-06-30 16:00") and (fu.index >= G.T("2022-07-01")).sum() > 0)
    out = G.load_table("mark_klines", G.BTC, reader=rd, strict=False)
    check("T0c mark: last row 2022-06-30 23:00", out.index.max() == G.DEV_CUT)
    try:
        G.load_table("klines", G.BTC, reader=rd, strict=True)
        ok = False
    except G.DevCutError:
        ok = True
    check("T0d the strict loader refuses rows after the cut", ok)
    st = G.build_store("T", reader=rd, symbols_table=sym, strict=False)
    mx = max(max(t.index.max() for t in tb.values() if len(t)) for tb in st.raw.values())
    mx2 = max(t.index.max() for t in st.slim.values())
    check("T0e the store holds nothing after the cut", mx <= G.DEV_CUT and mx2 <= G.DEV_CUT, f"dropped {st.dropped}")
    bad = []
    pat = re.compile(r"val_end|\"latest\"|'latest'|ValHandle|omr\.sandbox|omr\.evaluate|val_access|import sandbox|"
                     r"import evaluate")
    for f in sorted(HERE.glob("g11_*.py")):
        if f.name == "g11_synthetic_tests.py":
            continue
        for n, line in enumerate(f.read_text(encoding="ascii").splitlines(), 1):
            code = line.split("#")[0]
            if pat.search(code) and "never" not in line:
                bad.append(f"{f.name}:{n}")
    check("T0f no study file names another ceiling, a ValHandle, the sandbox, the evaluator or the access log",
          not bad, ", ".join(bad[:5]))
    p8, p12 = SG.params_for("H1", "corner08"), SG.params_for("H1", "corner12")
    check("T0g corners: k 3.2 / 4.8, H 19 / 29, W 576 / 864 (half up)",
          p8 == {"k": 3.2, "H": 19, "W": 576} and p12 == {"k": 4.8, "H": 29, "W": 864}, f"{p8} {p12}")
    SG.HYPS["_X"] = {"name": "x", "arena": "T", "kind": "follow", "driver": "btc", "control": "C-H1",
                     "params": {"k": 4.0, "H": 72, "W": 720}}
    SG.HYPS["_Y"] = {"name": "y", "arena": "T", "kind": "follow", "driver": "btc", "control": "C-H1",
                     "params": {"k": 4.0, "H": 1, "W": 720}}
    clip = SG.params_for("_X", "corner12")["H"] == 72 and SG.params_for("_Y", "corner08")["H"] == 1
    del SG.HYPS["_X"], SG.HYPS["_Y"]
    check("T0h corners clip H to 1..72", clip)
    # hold and late copy on hand-made arrays
    alive = np.ones((12, 3), dtype=bool)
    alive[5, 1] = False
    tg = np.array([[0.5, 0.5, 0.0], [-0.5, 0.0, 0.5]])
    W = SG.hold(tg, np.array([1, 8]), 4, alive, joint=False)
    exp = np.zeros((12, 3))
    exp[1:5] = [0.5, 0.5, 0.0]
    exp[8:12] = [-0.5, 0.0, 0.5]
    Wj = SG.hold(tg, np.array([1, 3]), 4, alive, joint=True)
    expj = np.zeros((12, 3))
    expj[1:3] = [0.5, 0.5, 0.0]
    expj[3:5] = [-0.5, 0.0, 0.5]
    expj[5:7] = [-0.5, 0.0, 0.5]
    alive2 = alive.copy()
    alive2[4, 0] = False
    Wj2 = SG.hold(tg, np.array([1, 3]), 4, alive2, joint=True)
    expj2 = expj.copy()
    expj2[4:7] = 0.0
    W3 = SG.hold(tg, np.array([1, 6]), 4, alive, joint=False)
    exp3 = np.zeros((12, 3))
    exp3[1:5] = [0.5, 0.5, 0.0]
    exp3[6:10] = [-0.5, 0.0, 0.5]
    check("T0i hold: H rows from each decision, a later decision replaces, a name that drops stays 0, a joint book "
          "drops whole", np.array_equal(W, exp) and np.array_equal(Wj, expj) and np.array_equal(Wj2, expj2)
          and np.array_equal(W3, exp3))
    Wl = np.zeros((1500, 2))
    Wl[100] = [0.5, -0.5]
    al = np.ones((1500, 2), dtype=bool)
    al[820, 1] = False
    L1 = SG.late_copy(Wl, al, joint=False)
    L2 = SG.late_copy(Wl, al, joint=True)
    check("T0j late copy: 720 rows late, 0 where a name may not be held (joint: the whole book)",
          L1[820, 0] == 0.5 and L1[820, 1] == 0.0 and not L2[820].any() and not L1[:820].any())
    x = np.full(800, np.nan)
    x[1:] = np.where(np.arange(799) % 2 == 0, 0.01, -0.01)
    x[760] = 0.0399
    x[761] = -0.05
    x[762] = 0.0405
    x[770] = 0.05
    fire, side = SG.triggers(x, 4.0, 720)
    check("T0k trigger: |x| >= k x RMS of the W hours before t (RMS 0.01: 0.0399 does not fire, -0.05 does; then the "
          "window holds both, RMS about 0.0104, so 0.0405 does not and 0.05 does)",
          list(np.nonzero(fire)[0]) == [761, 770] and side[761] == -1.0 and side[770] == 1.0,
          f"fires {list(np.nonzero(fire)[0])}")
    sT = G.synthetic_store("T", "same", 1)
    pan = G.Panel(sT, G.arena_symbols(sT))
    ms = G.arena_masks(sT, pan)
    n_alts = ms["alts"].sum(axis=1)
    lo = int(pan.grid.get_loc(G.t_span_start(sT)))
    check("T0l made-up arena T: the span starts 2020-05-01; 29 alts in play (top30 minus BTC; C29 ranked 31 out); "
          "none before 2020-04-30 23:00, whose decision (the month containing t + 1 hour) is May's",
          str(G.t_span_start(sT).date()) == "2020-05-01" and int(np.median(n_alts[lo:])) == 29
          and int(n_alts[:lo - 1].max()) == 0 and int(n_alts[lo - 1]) == 29,
          f"median {np.median(n_alts[lo:])}, before {int(n_alts[:lo - 1].max())}, at the last April hour {int(n_alts[lo - 1])}")
    # the runner refuses on the real plan before any row is read (the data source disabled in this test)
    orig = G.build_store

    def no_store(*a, **k):
        raise AssertionError("a store was built")
    G.build_store = no_store
    try:
        h = R.plan_sha256(R.PLAN) if R.PLAN.exists() else "0" * 64
        try:
            R.main(["--plan-sha256", h, "--next", "--quiet"])
            msg = "no refusal"
        except R.Refused as e:
            msg = str(e)
        except AssertionError as e:
            msg = "store built: " + str(e)
    finally:
        G.build_store = orig
    check("T0m the runner refuses on the real plan before any row is read (section 12 empty or no plan)",
          msg.startswith("refused") and ("section 12" in msg or "does not exist" in msg), msg[:120])
    home = "C:" + "\\" + "Users" + "\\" + "someone" + "\\" + "lib" + "\\" + "y.py"
    sample = (f'File "{ROOT}' + '\\' + 'x.py", line 1\n  File "' + home + '", line 2\nError: /mnt/' + "Users" + '/abc/z q')
    s = R.scrub(sample)
    check("T0n the runner's traceback scrub leaves no absolute path and no home folder",
          ("Users" not in s) and (str(ROOT) not in s) and s.isascii() and "<root>" in s, s.replace("\n", " | "))
    # stage 1b: the second assistant's timer, its signals and corners
    sig = np.full(60, 0.0)
    sig[3], sig[10], sig[12], sig[40] = 0.03, -0.021, np.nan, 0.020
    d, fire = SG.timer(sig, 0.020, 5, 2)
    exp = np.zeros(60)
    exp[3:8] = 1.0
    exp[10:15] = -1.0
    check("T0o the timer of G1 and G2: dir on H rows from a trigger (|sig| > tau, strict), a later trigger resets with "
          "its own sign, an unknown signal and |sig| = tau do not trigger",
          np.array_equal(d, exp) and list(np.nonzero(fire)[0]) == [3, 10], f"fires {list(np.nonzero(fire)[0])}")
    tb = np.array([1.0, 2.0, 3.0, 4.0, np.nan, 1.0, 1.0])
    vv = np.array([2.0, 2.0, 4.0, 4.0, 1.0, 0.0, 0.0])
    oi = SG.k_imbalance(tb, vv, 2)
    kr = SG.k_return(np.array([100.0, 110.0, 121.0, np.nan, 133.1]), 2)
    check("T0p G2's K-hour imbalance 2 T_K / V_K - 1 (0 when V_K = 0; unknown when a bar is unknown) and G1's K-hour "
          "log return", np.isnan(oi[0]) and abs(oi[1] - 0.5) < 1e-15 and abs(oi[2] - (2 * 5 / 6 - 1)) < 1e-15
          and abs(oi[3] - 0.75) < 1e-15 and np.isnan(oi[4]) and np.isnan(oi[5]) and oi[6] == 0.0
          and abs(kr[2] - np.log(1.21)) < 1e-15 and np.isnan(kr[3]) and abs(kr[4] - np.log(1.1)) < 1e-12,
          f"oib {[round(float(v), 4) for v in oi]}, kret {[round(float(v), 4) for v in kr]}")
    g18, g112 = SG.params_for("G1", "corner08"), SG.params_for("G1", "corner12")
    g28, g212 = SG.params_for("G2", "corner08"), SG.params_for("G2", "corner12")
    check("T0q G1 / G2 corners: K 5 / 7, H 19 / 29, tau 0.016 / 0.024 and 0.12 / 0.18",
          g18 == {"K": 5, "tau": 0.016, "H": 19} and g112 == {"K": 7, "tau": 0.024, "H": 29}
          and g28 == {"K": 5, "tau": 0.12, "H": 19} and g212 == {"K": 7, "tau": 0.18, "H": 29}, f"{g18} {g112} {g28} {g212}")


# ---------------------------------------------------------------- T1 a planted delay
def t1_delay():
    sT, sE = stores("delay", 11)
    rh, _, _ = read(sT, "H1")
    rc, _, _ = read(sT, "C-H1")
    fb = EV.first_bar(rh)
    s4 = EV.s4(rh, rc)
    INFO["T1"] = {"H1": r3(rh["cost"]["sharpe"]), "C-H1": r3(rc["cost"]["sharpe"]), "floor": r3(rh["floor"]),
                  "H1_first_bar": fb["pass"], "S4_margin": s4["margin"]}
    check("T1a delay world: H1 clears S2", fb["items"]["S2"]["pass"], f"H1 {INFO['T1']['H1']} floor {INFO['T1']['floor']}")
    check("T1b delay world: its control (the basket's own bars) does not explain it (S4)", s4["pass"],
          f"control {INFO['T1']['C-H1']} margin {s4['margin']}")
    r3h, _, _ = read(sE, "H3")
    r3c, _, _ = read(sE, "C-H3")
    INFO["T1"].update({"H3": r3(r3h["cost"]["sharpe"]), "C-H3": r3(r3c["cost"]["sharpe"]),
                       "H3_S4": EV.s4(r3h, r3c)["margin"]})
    h2, _, _ = read(sT, "H2")
    INFO["T1"]["H2"] = r3(h2["cost"]["sharpe"])
    for run, st in (("G1", sE), ("C-G1", sE), ("G2", sT), ("C-G2", sT)):     # stage 1b, for information
        rg, _, _ = read(st, run)
        INFO["T1"][run] = r3(rg["cost"]["sharpe"])
    print("    T1 info (made-up world):", INFO["T1"], flush=True)


# ---------------------------------------------------------------- T2 noise
def t2_noise():
    res = {h: {"before": [], "after": []} for h in ("H1", "H2", "H3", "G1", "G2")}
    s2 = {h: 0 for h in res}
    for seed in range(201, 221):
        sT, sE = stores("same", seed)
        for h, st in (("H1", sT), ("H2", sT), ("H3", sE), ("G1", sE), ("G2", sT)):
            rd, _, _ = read(st, h)
            res[h]["before"].append(rd["cost0"]["sharpe"])
            res[h]["after"].append(rd["cost"]["sharpe"])
            s2[h] += int(EV.s2(rd)["pass"])
    INFO["T2"] = {}
    for h in res:
        b, a = np.array(res[h]["before"]), np.array(res[h]["after"])
        INFO["T2"][h] = {"mean_before": r3(b.mean()), "sd_before": r3(b.std(ddof=1)), "mean_after": r3(a.mean()),
                         "min_after": r3(a.min()), "max_after": r3(a.max()), "S2_cleared": s2[h], "worlds": len(a)}
        check(f"T2 {h}: 20 worlds, mean before costs within 0.5 of 0, mean after costs <= 0, S2 in at most 2 of 20",
              abs(b.mean()) <= 0.5 and a.mean() <= 0.0 and s2[h] <= 2 and len(a) == 20, INFO["T2"][h])


# ---------------------------------------------------------------- T3 leaks
def trunc(store, run, label="default", leak=0, cuts=None):
    W, syms, g, det = SG.build(store, run, label, leak=leak)
    tc = EV.truncation_cuts(g, W, EV.TRUNC_RANDOM)
    cl = tc["cuts"] if cuts is None else cuts
    tt = EV.truncation_test(lambda st: SG.build(st, run, label, leak=leak)[:3], store, W, syms, g, cl)
    hc = EV.hold_check(det, W, int(g.get_loc(G.DEV_START)) - 1)
    return tt, hc, tc


def t3_leaks():
    EV.TRUNC_RANDOM = 50
    try:
        sT, sE = stores("same", 31)
        for st, run, label in ((sT, "H1", "default"), (sT, "H1", "late"), (sT, "H2", "corner12"), (sT, "C-H1", "default"),
                               (sE, "H3", "default"), (sE, "H3", "late"), (sE, "C-H3", "corner08"),
                               (sE, "G1", "default"), (sE, "G1", "late"), (sE, "C-G1", "corner08"),
                               (sT, "G2", "default"), (sT, "G2", "corner12"), (sT, "C-G2", "default")):
            tt, hc, tc = trunc(st, run, label)
            check(f"T3 honest {run} {label}: truncation test and hold check pass", tt["pass"] and hc["pass"],
                  f"{tt['cuts']} cuts ({tc['monthly']} monthly, {tc['random']} random, {tc['entries']} entries), "
                  f"{hc['rows_checked']} rows held")
        for st, run in ((sT, "H1"), (sE, "H3"), (sE, "C-H3"), (sE, "G1"), (sT, "G2")):
            tt, hc, tc = trunc(st, run, leak=1)
            check(f"T3 leak: {run} with its driver read one row ahead is caught", not tt["pass"],
                  f"{tt['differing']} of {tt['cuts']} cuts differ; first {tt['first_differing']}")
        orig = G.arena_masks

        def early(store, pan, mem=None):
            ms = orig(store, pan, mem)
            out = dict(ms)
            for k in ("alts", "alive"):
                a = np.zeros_like(ms[k])
                a[:-720] = ms[k][720:]
                out[k] = a
            return out
        G.arena_masks = early
        try:
            tt, hc, tc = trunc(sT, "H1")
        finally:
            G.arena_masks = orig
        check("T3 leak: H1 with the in-play mask a month early (membership look-ahead) is caught", not tt["pass"],
              f"{tt['differing']} of {tt['cuts']} cuts differ; first {tt['first_differing']}")
    finally:
        EV.TRUNC_RANDOM = REG_RANDOM


# ---------------------------------------------------------------- T4 alignment
def t4_alignment():
    sT, sE = stores("same", 41)
    rd, W, det = read(sT, "H1")
    Wm = np.zeros_like(W)
    Wm[:-1] = W[1:]                                    # the decision of hour t held DURING hour t (one row early)
    rm = EV.reading(Wm, det["panel"], "T", EV.span_of(sT, "T"))
    INFO["T4"] = {"H1_aligned": r3(rd["cost"]["sharpe"]), "H1_misaligned": r3(rm["cost"]["sharpe"]), "floor": r3(rd["floor"])}
    check("T4 same-hour world: the misaligned copy of H1 clears S2 and the correctly aligned H1 does not",
          EV.s2(rm)["pass"] and not EV.s2(rd)["pass"], INFO["T4"])
    re3, W3, det3 = read(sE, "H3")
    W3m = np.zeros_like(W3)
    W3m[:-1] = W3[1:]
    rm3 = EV.reading(W3m, det3["panel"], "E", G.DEV_START)
    INFO["T4"].update({"H3_aligned": r3(re3["cost"]["sharpe"]), "H3_misaligned": r3(rm3["cost"]["sharpe"])})
    rg, Wg, detg = read(sT, "G2")
    Wgm = np.zeros_like(Wg)
    Wgm[:-1] = Wg[1:]
    rgm = EV.reading(Wgm, detg["panel"], "T", EV.span_of(sT, "T"))
    INFO["T4"].update({"G2_aligned": r3(rg["cost"]["sharpe"]), "G2_misaligned": r3(rgm["cost"]["sharpe"])})
    check("T4b same-hour world (the taker flow moves with BTC inside the hour, nothing planted): the misaligned copy of "
          "G2 clears S2 and the correctly aligned G2 does not", EV.s2(rgm)["pass"] and not EV.s2(rg)["pass"],
          {"G2_aligned": INFO["T4"]["G2_aligned"], "G2_misaligned": INFO["T4"]["G2_misaligned"]})
    print("    T4 info (made-up world):", INFO["T4"], flush=True)


# ---------------------------------------------------------------- T9 a planted taker flow (stage 1b)
def t9_flow():
    sT, sE = stores("flow", 91)
    rg, _, _ = read(sT, "G2")
    rc, _, _ = read(sT, "C-G2")
    rg1, _, _ = read(sE, "G1")
    INFO["T9"] = {"G2": r3(rg["cost"]["sharpe"]), "C-G2": r3(rc["cost"]["sharpe"]), "G1": r3(rg1["cost"]["sharpe"]),
                  "floor": r3(rg["floor"])}
    check("T9 flow world (the coins follow BTC's one-sided taker flow of the last six hours): G2 clears S2",
          EV.s2(rg)["pass"], INFO["T9"])


# ---------------------------------------------------------------- T5 the coins' own move
def t5_own():
    INFO["T5"] = {}
    bite = 0
    for seed in (51, 52):
        sT, sE = stores("own", seed)
        for h, st in (("H1", sT), ("H2", sT), ("H3", sE)):
            rh, _, _ = read(st, h)
            rc, _, _ = read(st, SG.HYPS[h]["control"])
            s2p = EV.s2(rh)["pass"]
            s4 = EV.s4(rh, rc)
            INFO["T5"][f"{h} seed {seed}"] = {"hyp": r3(rh["cost"]["sharpe"]), "control": r3(rc["cost"]["sharpe"]),
                                              "S2": s2p, "S4_margin": s4["margin"]}
            bite += int(s2p)
            check(f"T5 own-move world seed {seed}: {h} clears S2 -> S4 fails", (not s2p) or (not s4["pass"]),
                  INFO["T5"][f"{h} seed {seed}"])
    check("T5 the test bites: at least one hypothesis clears S2 in the own-move worlds", bite >= 1, f"{bite} clear S2")


# ---------------------------------------------------------------- T6 the screen's functions
def mk_rd(sharpe=2.0, s2x=1.0, s0=2.5, net=0.0, dc=100, liq=False, span="2020-01-01", parts=None, floor=None):
    sp = str(G.T(span))
    plan = EV.part_plan(span)
    if parts is None:
        parts = [1.0] * len(plan)
    pp = [{"part": lab, "n_days": n, "planned_days": n, "sharpe": v} for (lab, n), v in zip(plan, parts)]
    fl = EV.floor_for(EV.span_days(span)) if floor is None else floor
    return {"cost": {"sharpe": sharpe, "span_start": sp, "parts": pp, "avg_net": net, "direction_changes": dc,
                     "liquidated": liq}, "cost2x": {"sharpe": s2x}, "cost0": {"sharpe": s0}, "floor": fl}


def t6_screen():
    check("T6a floors: 912 days 1.500, 791 days 1.611, 487 days 2.053",
          round(EV.floor_for(912), 3) == 1.5 and round(EV.floor_for(791), 3) == 1.611
          and round(EV.floor_for(487), 3) == 2.053)
    a = EV.part_plan("2020-01-01")
    b = EV.part_plan("2020-05-01")
    c = EV.part_plan("2020-09-15")
    d = EV.part_plan("2022-03-01")
    check("T6b parts: DEV 366/365/181; from 2020-05-01 245/365/181; from 2020-09-15 the 108-day 2020 joined to 2021 "
          "(473); from 2022-03-01 one part of 122 days",
          a == [("2020", 366), ("2021", 365), ("2022", 181)] and b == [("2020", 245), ("2021", 365), ("2022", 181)]
          and c == [("2020+2021", 473), ("2022", 181)] and d == [("2022", 122)], f"{c} {d}")
    idx = pd.date_range("2020-09-15", "2022-06-30", freq="D", tz="UTC")
    rng = np.random.default_rng(5)
    x = pd.Series(rng.normal(0.001, 0.01, len(idx)), index=idx)
    pr = EV.parts_of(x, "2020-09-15")
    exp = S.sharpe(x[x.index.year <= 2021])
    check("T6c parts_of: the joined part's Sharpe is the kernel's Sharpe of its days",
          pr[0]["part"] == "2020+2021" and abs(pr[0]["sharpe"] - exp) < 1e-12 and pr[0]["n_days"] == 473)
    check("T6d S0: 20 direction changes pass, 19 fail; a liquidation fails",
          EV.s0(mk_rd(dc=20))["pass"] and not EV.s0(mk_rd(dc=19))["pass"] and not EV.s0(mk_rd(liq=True))["pass"])
    check("T6e S1: avg net 0.2004 (0.200) passes, 0.2006 (0.201) fails, -0.2 passes",
          EV.s1(mk_rd(net=0.2004))["pass"] and not EV.s1(mk_rd(net=0.2006))["pass"] and EV.s1(mk_rd(net=-0.2))["pass"])
    fl = round(EV.floor_for(912), 3)
    check("T6f S2: a Sharpe equal to the floor at three decimals passes, 0.001 under fails",
          EV.s2(mk_rd(sharpe=1.5))["pass"] and EV.s2(mk_rd(sharpe=1.4996))["pass"]
          and not EV.s2(mk_rd(sharpe=1.4994))["pass"] and fl == 1.5)
    rd_missing = mk_rd()
    rd_missing["cost"]["parts"] = rd_missing["cost"]["parts"][:2]
    rd_short = mk_rd()
    rd_short["cost"]["parts"][2]["n_days"] = 100
    check("T6g S3: every part > 0 passes; a part at 0.000 fails; a missing part fails; a part with fewer days fails",
          EV.s3(mk_rd())["pass"] and not EV.s3(mk_rd(parts=[1.0, 0.0004, 1.0]))["pass"]
          and not EV.s3(rd_missing)["pass"] and not EV.s3(rd_short)["pass"])
    fb = EV.first_bar(mk_rd(sharpe=1.0))
    check("T6h first bar: the first failed item is named", (not fb["pass"]) and fb["first_failed"] == "S2")
    check("T6i S4: margin 1.000 passes, 0.999 fails, a missing control fails",
          EV.s4(mk_rd(sharpe=2.5), mk_rd(sharpe=1.5))["pass"] and not EV.s4(mk_rd(sharpe=2.5), mk_rd(sharpe=1.501))["pass"]
          and not EV.s4(mk_rd(sharpe=2.5), None)["pass"])
    check("T6j S5: the late copy at half the Sharpe fails, just under passes",
          not EV.s5(mk_rd(sharpe=2.0), mk_rd(sharpe=1.0))["pass"] and EV.s5(mk_rd(sharpe=2.0), mk_rd(sharpe=0.999))["pass"])
    check("T6k S6: twice the costs at 0.000 fails, 0.001 passes; a corner at -0.001 fails, 0.001 passes",
          not EV.s6_cost2x(mk_rd(s2x=0.0004))["pass"] and EV.s6_cost2x(mk_rd(s2x=0.001))["pass"]
          and not EV.s6_corner(mk_rd(sharpe=-0.001))["pass"] and EV.s6_corner(mk_rd(sharpe=0.001))["pass"])
    W = np.zeros((10, 2))
    W[2:4, 0] = 0.5
    W[4:6, 0] = -0.5
    W[6, 1] = 0.005
    W[7:9, 1] = -0.3
    check("T6l direction changes: the kernel's count (entries, exits, flips) and the strict flips",
          EV.strict_flips(W, 1, 9) == 1 and PL.direction_changes(W, 1, 9) == 5,
          f"strict {EV.strict_flips(W, 1, 9)}, kernel {PL.direction_changes(W, 1, 9)}")


# ---------------------------------------------------------------- runner plans for tests
def test_plan(dirp: Path, n12: int = 260, kernel: str | None = None, files: dict | None = None, decoy=False) -> str:
    dirp.mkdir(parents=True, exist_ok=True)
    kc = R.kernel_combined() if kernel is None else kernel
    lines = ["# test plan (made-up world only)", "", "## 11. Stage 2", "", "## 12. The coordinator's rulings", ""]
    body = ("x" * n12)
    lines.append(body)
    lines.append("")
    for name in R.GATED_FILES:
        h = hashlib.sha256((HERE / name).read_bytes()).hexdigest() if files is None or name not in files else files[name]
        lines.append(("old_" if decoy and name == "g11_eval.py" else "") + f"{name} {h}")
    lines.append(f"kernel_combined {kc}")
    lines += ["", "## 13. Questions", ""]
    p = dirp / "PLAN.md"
    p.write_text("\n".join(lines) + "\n", encoding="ascii", newline="\n")
    for f in ("g11_run_log.jsonl", "g11_summary.json"):
        if (dirp / f).exists():
            (dirp / f).unlink()
    return R.plan_sha256(p)


def strip_times(rows: list) -> list:
    out = []
    for r in rows:
        x = {k: v for k, v in r.items() if k not in R.TIME_FIELDS}
        out.append(x)
    return out


# ---------------------------------------------------------------- T7 determinism
def t7_determinism():
    EV.TRUNC_RANDOM = 20
    try:
        logs = []
        for i in (1, 2):
            d = BUILD / f"t7_run{i}"
            h = test_plan(d)
            R.main(["--plan-sha256", h, "--all", "--test-world", "same:71", "--test-dir", str(d), "--quiet"])
            logs.append(strip_times(R.read_log(d / "g11_run_log.jsonl")))
    finally:
        EV.TRUNC_RANDOM = REG_RANDOM
    same = json.dumps(logs[0], sort_keys=True) == json.dumps(logs[1], sort_keys=True)
    check("T7 determinism: two runs of the runner on one made-up world give identical logs (time fields aside)",
          same and len(logs[0]) >= 5, f"{len(logs[0])} rows; statuses {[r['status'] for r in logs[0]]}")


# ---------------------------------------------------------------- T8 the gate and the order
def hrow(run, label="default", sharpe=2.0, fb=True, s2x=1.0, status="ok"):
    r = {"run": run, "label": label, "status": status}
    if status == "ok":
        r["reading"] = mk_rd(sharpe=sharpe, s2x=s2x)
        if run in SG.HYPS and label == "default":
            r["first_bar"] = {"pass": fb, "first_failed": None if fb else "S2"}
    return r


def t8_gate_order():
    d = BUILD / "t8_gate"
    h = test_plan(d)
    try:
        R.plan_gate(h, d / "PLAN.md")
        ok0 = True
    except R.Refused:
        ok0 = False
    check("T8a a complete test plan passes the gate", ok0)

    def refused(fn) -> bool:
        try:
            fn()
            return False
        except R.Refused:
            return True
    check("T8b a wrong plan hash is refused", refused(lambda: R.plan_gate("0" * 64, d / "PLAN.md")))
    h0 = test_plan(d, n12=0)
    check("T8c a section 12 that holds only the hash lines (no rulings) is refused",
          refused(lambda: R.plan_gate(h0, d / "PLAN.md")))
    h200 = test_plan(d, n12=200)
    ok200 = not refused(lambda: R.plan_gate(h200, d / "PLAN.md"))
    h199 = test_plan(d, n12=199)
    check("T8d 199 non-space characters of rulings in section 12 are refused, 200 pass (the hash lines not counted)",
          refused(lambda: R.plan_gate(h199, d / "PLAN.md")) and ok200)
    hk = test_plan(d, kernel="f" * 64)
    check("T8e a wrong kernel_combined line is refused", refused(lambda: R.plan_gate(hk, d / "PLAN.md")))
    hf = test_plan(d, files={"g11_eval.py": "0" * 64})
    check("T8f a changed file (its line does not match) is refused", refused(lambda: R.plan_gate(hf, d / "PLAN.md")))
    hd = test_plan(d, decoy=True)
    check("T8g a decoy line old_g11_eval.py <sha256> does not count", refused(lambda: R.plan_gate(hd, d / "PLAN.md")))
    h = test_plan(d)
    log = d / "g11_run_log.jsonl"
    R.append(log, hrow("H1"), h)
    R.append(log, hrow("H2", fb=False, sharpe=0.5), h)
    n = R.verify_chain(log, h)
    txt = log.read_text(encoding="ascii").split("\n")
    row1 = json.loads(txt[1])
    row1["prev_sha256"] = "0" * 64
    txt[1] = json.dumps(row1, sort_keys=True)
    log.write_text("\n".join(txt), encoding="ascii", newline="\n")
    check("T8h the chain verifies, and a broken chain is refused", n == 2 and refused(lambda: R.verify_chain(log, h)))
    # the order on hand-made logs
    rows = [hrow("H1", sharpe=2.0), hrow("H2", sharpe=2.5), hrow("H3", sharpe=1.8),
            {"run": "G1", "label": "default", "status": "not_filed"}, {"run": "G2", "label": "default", "status": "not_filed"}]
    seq = []
    script = {("C-H2", "default"): 1.0, ("H2", "late"): 0.5, ("H2", "corner08"): -0.1,
              ("C-H1", "default"): 0.5, ("H1", "late"): 0.2, ("H1", "corner08"): 0.3, ("H1", "corner12"): 0.4,
              ("C-H3", "default"): 1.5}
    while True:
        nxt = R.next_expected(rows)
        if nxt is None:
            break
        seq.append(nxt)
        rows.append(hrow(nxt[0], nxt[1], sharpe=script[nxt]))
    want = [("C-H2", "default"), ("H2", "late"), ("H2", "corner08"), ("C-H1", "default"), ("H1", "late"),
            ("H1", "corner08"), ("H1", "corner12"), ("C-H3", "default")]
    summ = R.summary(rows)
    check("T8i the follow-ups go in descending order of Sharpe (H2 2.5, H1 2.0, H3 1.8), each stopping at its first "
          "failed item; not_filed rows do not count",
          seq == want and summ["cleared_S0_S6"] == ["H1"] and summ["outcome"] == "PASS" and summ["evaluations"] == 11,
          f"{seq}")
    rows2 = [hrow("H1", sharpe=2.0, s2x=-0.1), hrow("H2", fb=False), hrow("H3", fb=False),
             {"run": "G1", "label": "default", "status": "not_filed"}, {"run": "G2", "label": "default", "status": "not_filed"},
             hrow("C-H1", sharpe=0.5), hrow("H1", "late", sharpe=0.1)]
    check("T8j twice the costs at or below 0 ends a hypothesis before its corners (no evaluation)",
          R.next_expected(rows2) is None and R.summary(rows2)["outcome"] == "CLOSED")
    nf = [{"run": "G1", "label": "default", "status": "not_filed"},
          {"run": "G2", "label": "default", "status": "not_filed"}]
    full = [hrow(x) for x in ("H1", "H2", "H3")] + nf
    for hname in ("H1", "H2", "H3"):
        full += [hrow(f"C-{hname}", sharpe=0.0), hrow(hname, "late", sharpe=0.0), hrow(hname, "corner08", sharpe=-1.0)]
    s_full = R.summary(full)
    capped = [hrow(x, sharpe=2.0) for x in ("H1", "H2", "H3")]
    capped += [{"run": "G1", "label": "default", "status": "not_filed"},
               {"run": "G2", "label": "default", "status": "not_filed"}]
    for hname in ("H1", "H2", "H3"):
        capped += [hrow(f"C-{hname}", sharpe=0.5), hrow(hname, "late", sharpe=0.1), hrow(hname, "corner08", sharpe=0.2)]
    capped = capped[:5 + 3 * 3]
    capped.append(hrow("H1", "corner12", sharpe=-0.2))
    capped.append(hrow("H2", "corner12", sharpe=-0.2))
    s_cap = R.summary(capped)
    try:
        R.budget_check(capped, *R.next_expected(capped))
        cap_ref = False
    except R.Refused as e:
        cap_ref = "cap" in str(e)
    check("T8k the cap: 14 evaluations with an item due is UNRESOLVED_BUDGET and the 15th is refused",
          R.n_evaluations(capped) == 14 and s_cap["outcome"] == "UNRESOLVED_BUDGET" and cap_ref,
          f"next {s_cap['next_due']}")
    closed = [hrow("H1", fb=False), hrow("H2", fb=False), hrow("H3", fb=False),
              {"run": "G1", "label": "default", "status": "not_filed"},
              {"run": "G2", "label": "default", "status": "not_filed"}]
    fault = closed[:2] + [{"run": "H3", "label": "default", "status": "void"}] + closed[3:]
    ffollow = [hrow("H1", sharpe=2.0)] + closed[1:] + [{"run": "C-H1", "label": "default", "status": "fault"}]
    passed = rows
    check("T8l the four outcomes: CLOSED, UNRESOLVED_FAULT (a default void; a control fault), UNRESOLVED_BUDGET, PASS",
          R.summary(closed)["outcome"] == "CLOSED" and R.summary(fault)["outcome"] == "UNRESOLVED_FAULT"
          and R.summary(ffollow)["outcome"] == "UNRESOLVED_FAULT" and R.next_expected(ffollow) is None
          and s_cap["outcome"] == "UNRESOLVED_BUDGET" and R.summary(passed)["outcome"] == "PASS"
          and s_full["outcome"] == "CLOSED")

    def ref_budget(rws, run, label):
        try:
            R.budget_check(rws, run, label)
            return False
        except R.Refused:
            return True
    check("T8m out of order and a repeat are refused",
          ref_budget(closed[:2], "H3", "late") and ref_budget(closed[:2], "H1", "default")
          and ref_budget(closed[:2], "H2", "default"))
    # stage 1b: five hypotheses through the first bar; at most two can be followed in full under the cap
    five = [hrow(h, sharpe=s) for h, s in zip(R.ORDER, (3.0, 2.8, 2.6, 2.4, 2.2))]

    def scripted(nxt, c12_h1):
        if nxt[0].startswith("C-"):
            return 0.5
        if nxt[1] == "late":
            return 0.1
        if nxt[1] == "corner08":
            return 0.3
        return 0.4 if (c12_h1 and nxt[0] == "H1") else -0.2
    outs = []
    for c12 in (False, True):
        rws = list(five)
        seq5 = []
        while R.next_expected(rws) is not None and R.n_evaluations(rws) < R.CAP:
            nxt = R.next_expected(rws)
            seq5.append(nxt)
            rws.append(hrow(nxt[0], nxt[1], sharpe=scripted(nxt, c12)))
        outs.append((seq5, R.summary(rws)))
    want5 = [("C-H1", "default"), ("H1", "late"), ("H1", "corner08"), ("H1", "corner12"), ("C-H2", "default"),
             ("H2", "late"), ("H2", "corner08"), ("H2", "corner12"), ("C-H3", "default")]
    check("T8o five hypotheses through the first bar: two are followed in full (13 evaluations), the third's control is "
          "the 14th; nothing cleared -> UNRESOLVED_BUDGET; H1 cleared -> PASS",
          outs[0][0] == want5 and outs[0][1]["outcome"] == "UNRESOLVED_BUDGET" and outs[0][1]["evaluations"] == 14
          and outs[1][1]["outcome"] == "PASS" and outs[1][1]["cleared_S0_S6"] == ["H1"],
          f"{outs[0][0]}; next due {outs[0][1]['next_due']}")
    # end to end through the runner, the truncation test in its registered form (also the timing of a full run)
    d2 = BUILD / "t8_end_to_end"
    h2 = test_plan(d2)
    t0 = time.time()
    try:
        R.main(["--plan-sha256", h2, "--all", "--test-world", "delay:3", "--test-dir", str(d2), "--quiet"])
        out_ref = None
    except R.Refused as e:
        out_ref = str(e)
    secs = time.time() - t0
    lg = R.read_log(d2 / "g11_run_log.jsonl")
    summ = json.loads((d2 / "g11_summary.json").read_text(encoding="ascii"))
    order_ok = True
    for i, r in enumerate(lg):
        if R.next_expected(lg[:i]) != (r["run"], r["label"]):
            order_ok = False
    INFO["T8_end_to_end"] = {"rows": [[r["run"], r["label"], r["status"],
                                       r3((r.get("reading") or {}).get("cost", {}).get("sharpe")),
                                       (r.get("truncation") or {}).get("cuts"), r.get("seconds")] for r in lg],
                             "outcome": summ["outcome"], "cleared": summ["cleared_S0_S6"],
                             "follow_up_order": summ["follow_up_order"], "seconds_total": round(secs, 1),
                             "refusal": out_ref}
    print("    T8 end to end (made-up world):", INFO["T8_end_to_end"], flush=True)
    check("T8n end to end on a made-up delay world: every row is the one the order names, at most 14 evaluations, "
          "the chain verifies, an outcome is given",
          order_ok and R.n_evaluations(lg) <= 14 and summ["chain_verified"] and summ["outcome"] in
          ("PASS", "CLOSED", "UNRESOLVED_FAULT", "UNRESOLVED_BUDGET") and all(
              (r.get("truncation") or {}).get("random") in (None, REG_RANDOM) for r in lg),
          f"{summ['outcome']}, {R.n_evaluations(lg)} evaluations, {round(secs, 1)} s")
    INFO["timing_full_run_made_up_world_seconds"] = round(secs, 1)


def main() -> int:
    m = EV.memory_kb()
    print(f"memory: physical {m['phys_kb']} KB, commit {m['commit_kb']} KB")
    if not EV.memory_ok(m, light=True):
        print("STOP: under the light-step memory floor")
        return 2
    BUILD.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    times = {}
    for name, fn in (("T0", t0_support), ("T1", t1_delay), ("T2", t2_noise), ("T3", t3_leaks), ("T4", t4_alignment),
                     ("T5", t5_own), ("T6", t6_screen), ("T9", t9_flow), ("T7", t7_determinism),
                     ("T8", t8_gate_order)):
        t1 = time.time()
        try:
            fn()
        except Exception:                             # a test that raises is a failed test, reported (paths scrubbed)
            import traceback
            check(f"{name} raised", False, R.scrub(traceback.format_exc())[-600:])
        times[name] = round(time.time() - t1, 1)
        print(f"  {name} took {times[name]} s", flush=True)
    n_pass = sum(1 for r in RESULTS if r["pass"])
    out = {"what": "KP-039 stage 1 synthetic tests (made-up worlds only; no stored table read)",
           "stage": "1b (the coordinator's rulings; the second assistant's G1 and G2 coded; tests extended to them)",
           "checks": RESULTS, "passed": n_pass, "total": len(RESULTS), "info_made_up_worlds": INFO,
           "seconds_by_test": times, "seconds": round(time.time() - t0, 1),
           "files_sha256": EV.study_hashes(), "versions": EV.versions(), "at": EV.now_utc()}
    OUT.write_text(json.dumps(out, indent=1, sort_keys=True) + "\n", encoding="ascii", newline="\n")
    print(f"{n_pass} of {len(RESULTS)} checks pass; wrote {OUT.name} in {out['seconds']} s")
    return 0 if n_pass == len(RESULTS) else 1


if __name__ == "__main__":
    sys.exit(main())
