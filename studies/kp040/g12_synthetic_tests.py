"""KP-040, generation 12, round 1, stage 1: SYNTHETIC TESTS (made-up worlds only; no stored table is read).

    .venv\\Scripts\\python.exe -I studies\\kp040\\g12_synthetic_tests.py [--only T0,T6,...]

Made-up worlds (g12_panel.synthetic_tables: a made-up BTC with fat tails and changing volatility, an alt factor, ETH
and 33 more made-up coins with every stored field, idiosyncratic jumps, quote-volume levels that rise and fall so that
the top30 CHANGES from month to month, one coin listed late and one delisted inside DEV, funding every 8 hours, rows
after the DEV cut included on purpose) are served to the study's code through its loader's `reader` argument. Checked
(generations/gen012/PLAN.md, section 8):
  T0  support: the loader's cut; the source scan; the corners and the clip of H to 1..480; the event book and its
      check on hand-made arrays; the late copy; H1's residual, H2's factor signal and H3's break on hand-made or
      directly recomputed values; the made-up membership changes; the runner refuses on the real plan before any row is
      read; the traceback scrub; the slots raise "not filed".
  T1  for each hypothesis, a world in which its mechanism is planted: it clears S2 and beats its control by 1.000
      after costs AND before costs (S4).
  T2  twenty worlds with nothing planted: each hypothesis averages within 0.5 of zero before costs, at most zero
      after, and clears S2 in at most two of twenty.
  T3  the truncation test and the hold check pass for honest books and catch planted leaks (every close read one row
      ahead, for each hypothesis; the in-play mask a month early).
  T4  a world with nothing planted in which only a misaligned copy (the decision of hour t held during hour t) wins
      (H2, H3); H1's misaligned copy reads far below its aligned copy.
  T6  the screen's functions on hand-made readings (floors, parts, S0 to S6 at their boundaries; S4 after AND before
      costs).
  T7  determinism: two runs of the runner on one made-up world give identical logs (time fields aside).
  T8  the gate (every refusal, the "<token> <64 hex>" rule, the kernel's recomputed hash against the lock), the order
      with six hypotheses and the cap, the four outcomes (a fault beside a pass is UNRESOLVED_FAULT).
  T9  the whole order end to end through the runner on a made-up world with the truncation test in its registered form
      (also the timing of a full run).
Some checks run the truncation test with fewer random cuts than registered, or (T7 and the leak checks) on a shorter
list of cuts; the runner refuses a changed truncation test on real rows. The end-to-end run of T9 uses the registered
form. Output: studies/kp040/g12_synthetic_stage1.json.
"""
from __future__ import annotations

import hashlib
import json
import re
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

import g12_eval as EV  # noqa: E402
import g12_panel as G  # noqa: E402
import g12_run as R  # noqa: E402
import g12_signals as SG  # noqa: E402

OUT = HERE / "g12_synthetic_stage1.json"
BUILD = ROOT / "_build" / "kp040"
RESULTS = []
INFO = {}
REG_RANDOM = EV.TRUNC_RANDOM
REG_CUTS = EV.truncation_cuts


def check(name: str, ok: bool, detail="") -> None:
    RESULTS.append({"check": name, "pass": bool(ok), "detail": str(detail)})
    print(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f"  ({detail})" if detail else ""), flush=True)


def read(store, run, label="default", W=None):
    Wb, syms, g, det = SG.build(store, run, label)
    ar = SG.arena_of(run)
    return EV.reading(Wb if W is None else W, det["panel"], ar, EV.span_of(store, ar)), Wb, det


def stores(kind, seed):
    return {"T": G.synthetic_store("T", kind, seed), "E": G.synthetic_store("E", kind, seed)}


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
    for f in sorted(HERE.glob("g12_*.py")):
        if f.name == "g12_synthetic_tests.py":
            continue
        for n, line in enumerate(f.read_text(encoding="ascii").splitlines(), 1):
            code = line.split("#")[0]
            if pat.search(code) and "never" not in line:
                bad.append(f"{f.name}:{n}")
    check("T0f no study file names another ceiling, a ValHandle, the sandbox, the evaluator or the access log",
          not bad, ", ".join(bad[:5]))
    c = {h: (SG.params_for(h, "corner08"), SG.params_for(h, "corner12")) for h in ("H1", "H2", "H3")}
    want = {"H1": ({"k": 4.0, "H": 19, "W": 576}, {"k": 6.0, "H": 29, "W": 864}),
            "H2": ({"k": 1.6, "H": 58, "W": 576}, {"k": 2.4, "H": 86, "W": 864}),
            "H3": ({"k": 2.4, "L": 134, "H": 19}, {"k": 3.6, "L": 202, "H": 29})}
    check("T0g corners: H1 (k 4.0 / 6.0, H 19 / 29, W 576 / 864), H2 (k 1.6 / 2.4, H 58 / 86, W 576 / 864), H3 (k "
          "2.4 / 3.6, L 134 / 202, H 19 / 29); the controls as their hypotheses",
          c == want and all(SG.params_for(f"C-{h}", lab) == SG.params_for(h, lab)
                            for h in ("H1", "H2", "H3") for lab in ("corner08", "corner12")), f"{c}")
    SG.HYPS["_X"] = {"name": "x", "arena": "T", "kind": "event", "trigger": "raw", "control": "C-H1",
                     "params": {"k": 4.0, "H": 480, "W": 720}}
    SG.HYPS["_Y"] = {"name": "y", "arena": "T", "kind": "event", "trigger": "raw", "control": "C-H1",
                     "params": {"k": 4.0, "H": 1, "W": 720}}
    clip = SG.params_for("_X", "corner12")["H"] == 480 and SG.params_for("_Y", "corner08")["H"] == 1
    del SG.HYPS["_X"], SG.HYPS["_Y"]
    check("T0h corners clip H to 1..480 (20 days)", clip)
    # the event book on hand-made arrays
    Tn, K = 14, 13
    alive = np.ones((Tn, K), dtype=bool)
    alts = np.ones((Tn, K), dtype=bool)
    alts[:, 12] = False                                 # column 12 is never an alt (BTC's place)
    alive[6, 2] = False                                 # name 2 may not be held at row 6
    alive[4, 5] = False                                 # name 5 (a hedge name) may not be held at row 4
    fire = np.zeros((Tn, K), dtype=bool)
    side = np.zeros((Tn, K))
    beta = np.zeros((Tn, K))
    fire[1, 0], side[1, 0], beta[1, 0] = True, 1.0, 1.0        # event A: name 0 long, hedged, from row 1
    fire[3, 0], side[3, 0], beta[3, 0] = True, -1.0, 1.0       # event B replaces A at row 3
    fire[2, 2], side[2, 2], beta[2, 2] = True, -1.0, 0.0       # event C: name 2 short, no hedge; drops at row 6
    ev = SG.event_list(fire, side, beta, alts, 5)
    Wb = SG.event_book(ev, alive, alts, 0.05)
    exp = np.zeros((Tn, K))
    hw = -0.05 / 11.0
    exp[1:3, 0] += 0.05
    for j in range(1, 12):
        exp[1:3, j] += hw
    exp[3:8, 0] += -0.05
    for j in range(1, 12):
        rows_j = range(3, 4) if j == 5 else (range(3, 6) if j == 2 else range(3, 8))
        for u in rows_j:
            exp[u, j] += -hw
    exp[2:6, 2] += -0.05
    ok_book = np.allclose(Wb, exp, atol=1e-15) and list(ev["end"]) == [3, 7, 8]
    det = {"events": ev, "H": 5, "alive": alive, "alts": alts, "size": 0.05, "late_lag": None}
    from omr import upipeline as UP
    Wu = UP.uweights(Wb)
    c1 = EV.event_check(det, Wu, 0)
    Wbad = Wu.copy()
    Wbad[7, 0] = 0.0
    c2 = EV.event_check(det, Wbad, 0)
    check("T0i event book: a leg from its row for H rows, a later event of the same name replaces it, a name that "
          "drops stays 0, a hedge name drops alone, no hedge where beta is 0; event_check agrees and catches a changed "
          "row", ok_book and c1["pass"] and not c2["pass"], f"ends {list(ev['end'])}, check {c1}, changed {c2}")
    Wl = np.zeros((1500, 2))
    Wl[100] = [0.5, -0.5]
    al = np.ones((1500, 2), dtype=bool)
    al[820, 1] = False
    L1 = SG.late_copy(Wl, al, joint=False)
    check("T0j late copy: 720 rows late, 0 where a name may not be held",
          L1[820, 0] == 0.5 and L1[820, 1] == 0.0 and not L1[:820].any())
    # H1's residual against a direct computation
    rng = np.random.default_rng(7)
    n, K2, W = 400, 14, 100
    r = rng.standard_normal((n, K2)) * 0.01
    r[50, 3] = np.nan
    alts2 = np.ones((n, K2), dtype=bool)
    alts2[:, 13] = False
    alts2[200:, 4] = False
    B = SG.loo_basket(r, alts2)
    st2 = SG.residual_stats(r, B, W)
    errs = []
    for t, i in ((300, 0), (350, 5), (260, 4), (399, 13)):
        m = alts2[t - 1] & np.isfinite(r[t])
        others = [j for j in range(K2) if m[j] and j != i]
        b_direct = np.mean(r[t, others])
        bw = []
        for u in range(t - W, t):
            mu = alts2[u - 1] & np.isfinite(r[u])
            bw.append(np.mean(r[u, [j for j in range(K2) if mu[j] and j != i]]))
        bw = np.array(bw)
        rw = r[t - W:t, i]
        beta_d = np.sum(rw * bw) / np.sum(bw * bw)
        s_d = np.sqrt(np.mean((rw - beta_d * bw) ** 2))
        errs.append(max(abs(B[t, i] - b_direct), abs(st2["beta"][t, i] - beta_d), abs(st2["s"][t, i] - s_d)))
    nan_ok = not st2["ok"][120, 3] and st2["ok"][160, 3]
    check("T0k H1's leave-one-out basket, beta and residual RMS equal a direct computation; a missing return makes the "
          "window unknown", max(errs) < 1e-12 and nan_ok, f"largest difference {max(errs):.2e}")
    sT = G.synthetic_store("T", "same", 1)
    mem = G.membership(sT)
    sets = [tuple(G.band_members(mem, i)) for i in range(len(mem.months)) if mem.known[i] and G.band_members(mem, i)]
    ms_ = [pd.Timestamp(int(mem.months[i]), tz="UTC") for i in range(len(mem.months)) if mem.known[i]
           and G.band_members(mem, i)]
    late_in = [str(m.date()) for m, s in zip(ms_, sets) if G.SYN_LATE in s]
    gone_in = [str(m.date()) for m, s in zip(ms_, sets) if G.SYN_GONE in s]
    check("T0l made-up arena T: the span starts 2020-05-01; the top30 changes from month to month (at least 10 "
          "distinct sets); the coin listed late enters only after its seasoning; the delisted coin is out after its end",
          str(G.t_span_start(sT).date()) == "2020-05-01" and len(set(sets)) >= 10 and late_in
          and min(late_in) >= "2020-12-01" and (not gone_in or max(gone_in) <= "2021-09-01"),
          f"{len(set(sets))} distinct sets; late coin in from {min(late_in) if late_in else None}; "
          f"delisted coin last in {max(gone_in) if gone_in else None}")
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
    cg = {g: (SG.params_for(g, "corner08"), SG.params_for(g, "corner12")) for g in ("G1", "G2", "G3")}
    wantg = {"G1": ({"W": 38, "tau": 1.6, "H": 19}, {"W": 58, "tau": 2.4, "H": 29}),
             "G2": ({"W": 134, "tau": 2.4, "H": 19}, {"W": 202, "tau": 3.6, "H": 29}),
             "G3": ({"W": 192, "q": 0.04, "H": 58}, {"W": 288, "q": 0.06, "H": 86})}
    check("T0o stage 1b: G1, G2, G3 filed (arenas T, T, E) with their controls; corners W and H by the plan's rounding, "
          "tau times 0.8 and 1.2 exactly, G3's q 0.04 and 0.06",
          cg == wantg and [SG.arena_of(g) for g in ("G1", "G2", "G3", "C-G1", "C-G2", "C-G3")] == list("TTETTE"),
          f"{cg}")
    # the second assistant's timer, band, spread and quantile on hand-made series
    z = np.full((12, 2), 0.0)
    z[2, 0], z[5, 0], z[3, 1] = 2.5, np.nan, -3.0
    act = np.ones((12, 2), dtype=bool)
    act[6, 1] = False                                   # coin 1 leaves at row 6: its timer resets
    d, fire = SG.g_timer(z, act, 2.0, 4, -1.0, True)
    exp_d = np.zeros((12, 2))
    exp_d[2:6, 0] = -1.0                                 # a fade: -sign(z); an unknown z keeps the countdown
    exp_d[3:6, 1] = 1.0
    x = np.cumsum(np.random.default_rng(3).standard_normal(200)) * 0.01
    bz = SG.band_z(x, 10)
    t = 150
    dev = [x[u] - np.mean(x[u - 9:u + 1]) for u in range(t - 9, t + 1)]
    zd = dev[-1] / np.sqrt(np.mean(np.square(dev)))
    e = np.random.default_rng(4).standard_normal(300) * 0.01
    sz = SG.spread_z(e, 20)
    zs = e[250] / np.sqrt(np.mean(e[231:251] ** 2))
    qs = SG.quantile_signal(x, 30, 0.05)
    hi, lo_ = np.quantile(x[121:151], 0.95), np.quantile(x[121:151], 0.05)
    qd = 1.0 if x[150] > hi else (-1.0 if x[150] < lo_ else 0.0)
    check("T0r the second assistant's timer (strict, a fade signs -z, an unknown z keeps counting down, a coin leaving "
          "the arena resets its timer), the 48-hour band z, the spread z (the window includes the hour) and the "
          "quantile channel (numpy's linear quantile on the window that includes the hour) equal direct computations",
          np.array_equal(d, exp_d) and list(zip(*np.nonzero(fire))) == [(2, 0), (3, 1)] and abs(bz[t] - zd) < 1e-9
          and np.isnan(bz[17]) and not np.isnan(bz[18]) and abs(sz[250] - zs) < 1e-12 and qs[150] == qd
          and np.isnan(qs[28]) and not np.isnan(qs[29]),
          f"band z {bz[t]:.6f} / {zd:.6f}; spread z {sz[250]:.6f} / {zs:.6f}; channel {qs[150]} / {qd}")
    # H3's break on a hand-made series
    ctx = {"close": None, "alts": None, "panel": None}
    Tn3, K3 = 30, 12
    close = np.full((Tn3, K3), 100.0)
    qv = np.full((Tn3, K3), 10.0)
    close[20, 0], qv[20, 0] = 101.0, 40.0              # a break up on heavy volume (40 >= 3 x RMS 10)
    close[21, 1], qv[21, 1] = 99.0, 25.0               # a break down on light volume (25 < 30)
    close[22, 2], qv[22, 2] = 100.0, 50.0              # heavy volume, no break (equal to the range's high)
    close[10, 3] = np.nan                              # a hole in the window: no trigger at 15
    close[15, 3], qv[15, 3] = 102.0, 99.0

    class P:
        def field(self, name):
            return qv
    ctx = {"close": close, "r": SG.logret(close), "alts": np.ones((Tn3, K3), dtype=bool), "panel": P(), "leak": 0}
    tv = SG.event_triggers(ctx, "breakout_volume", {"k": 3.0, "L": 8, "H": 5})
    tn = SG.event_triggers(ctx, "breakout", {"k": 3.0, "L": 8, "H": 5})
    fv = sorted(zip(*np.nonzero(tv["fire"])))
    fn = sorted(zip(*np.nonzero(tn["fire"])))
    check("T0p H3's break: a close above the L-hour high on volume >= k x its RMS fires up; a break on light volume "
          "fires only without the volume condition (C-H3); heavy volume with no break, or a hole in the window, does "
          "not fire", fv == [(20, 0)] and tv["side"][20, 0] == 1.0 and (21, 1) in fn and tn["side"][21, 1] == -1.0
          and (22, 2) not in fn and (15, 3) not in fn, f"H3 {fv}, C-H3 {fn[:6]}")
    # H2's factor signal against a direct computation at a few rows (made-up world)
    ctxw = SG.context(sT)
    p2 = SG.params_for("H2", "default")
    sg = SG.style_signal(ctxw, "residual", p2)
    rr, jb = ctxw["r"], ctxw["jb"]
    Hh, Ww = p2["H"], p2["W"]
    rv = pd.DataFrame(rr)
    am = pd.DataFrame(ctxw["alts"]).shift(1).fillna(False).astype(bool).to_numpy()
    mm = am & np.isfinite(rr)
    cnt = mm.sum(axis=1)
    bk = pd.Series(np.where(cnt >= 10, np.where(mm, rr, 0.0).sum(axis=1) / np.maximum(cnt, 1), np.nan))
    xs = rv[jb]
    be = (bk * xs).shift(1).rolling(Ww, min_periods=Ww).sum() / (xs * xs).shift(1).rolling(Ww, min_periods=Ww).sum()
    fd = bk - be * xs
    Fd = fd.rolling(Hh, min_periods=Hh).sum()
    sFd = np.sqrt((Fd * Fd).shift(1).rolling(Ww, min_periods=Ww).mean())
    rows = np.nonzero(sg["fire"])[0]
    pick = list(rows[::max(1, len(rows) // 20)][:20])
    errs2 = [abs(Fd.iloc[t] - sg["F"][t]) / max(abs(sg["F"][t]), 1e-12) for t in pick]
    errs2 += [abs(sFd.iloc[t] - sg["sF"][t]) / sg["sF"][t] for t in pick]
    sides_ok = all(np.sign(Fd.iloc[t]) == sg["side"][t] and abs(Fd.iloc[t]) >= p2["k"] * sFd.iloc[t] * (1 - 1e-9)
                   for t in pick)
    check("T0q H2's factor signal and its scale equal an independent computation (pandas rolling sums) at its trigger "
          "rows, with the side taken and |F| >= k x its scale", len(pick) > 0 and max(errs2) < 1e-8 and sides_ok,
          f"{len(rows)} trigger rows in the made-up world, {len(pick)} checked, largest relative difference "
          f"{max(errs2) if errs2 else None:.2e}")


# ---------------------------------------------------------------- T1 planted worlds
def t1_planted():
    INFO["T1"] = {}
    for h, kind, seed in (("H1", "idio", 11), ("H2", "style", 12), ("H3", "breakout", 13), ("G1", "band", 14),
                          ("G2", "ethlead", 15), ("G3", "ethtrend", 16)):
        st = G.synthetic_store(SG.arena_of(h), kind, seed)
        rh, _, _ = read(st, h)
        rc, _, _ = read(st, SG.HYPS[h]["control"])
        fb = EV.first_bar(rh)
        s4 = EV.s4(rh, rc)
        INFO["T1"][h] = {"world": f"{kind}:{seed}", "hyp": r3(rh["cost"]["sharpe"]), "hyp_before": r3(rh["cost0"]["sharpe"]),
                         "control": r3(rc["cost"]["sharpe"]), "control_before": r3(rc["cost0"]["sharpe"]),
                         "floor": r3(rh["floor"]), "first_bar": fb["pass"], "S4": s4["margin"],
                         "S4_before": s4["before_costs"]["margin"]}
        check(f"T1 {h} in the {kind} world: clears S2 and beats its control by 1.000 after AND before costs",
              fb["items"]["S2"]["pass"] and s4["pass"], INFO["T1"][h])


# ---------------------------------------------------------------- T2 noise
def t2_noise():
    res = {h: {"before": [], "after": []} for h in ("H1", "H2", "H3", "G1", "G2", "G3")}
    s2 = {h: 0 for h in res}
    for seed in range(201, 221):
        st = stores("same", seed)
        for h in res:
            rd, _, _ = read(st[SG.arena_of(h)], h)
            res[h]["before"].append(rd["cost0"]["sharpe"])
            res[h]["after"].append(rd["cost"]["sharpe"])
            s2[h] += int(EV.s2(rd)["pass"])
        del st
    INFO["T2"] = {}
    for h in res:
        b, a = np.array(res[h]["before"]), np.array(res[h]["after"])
        INFO["T2"][h] = {"mean_before": r3(b.mean()), "sd_before": r3(b.std(ddof=1)), "mean_after": r3(a.mean()),
                         "min_after": r3(a.min()), "max_after": r3(a.max()), "S2_cleared": s2[h], "worlds": len(a)}
        check(f"T2 {h}: 20 worlds, mean before costs within 0.5 of 0, mean after costs <= 0, S2 in at most 2 of 20",
              abs(b.mean()) <= 0.5 and a.mean() <= 0.0 and s2[h] <= 2 and len(a) == 20, INFO["T2"][h])


# ---------------------------------------------------------------- T3 truncation and leaks
def trunc(store, run, label="default", leak=0, max_cuts=None):
    W, syms, g, det = SG.build(store, run, label, leak=leak)
    tc = EV.truncation_cuts(g, W, EV.TRUNC_RANDOM)
    cl = tc["cuts"] if max_cuts is None else tc["cuts"][:max_cuts]
    tt = EV.truncation_test(lambda st: SG.build(st, run, label, leak=leak)[:3], store, W, syms, g, cl)
    hc = EV.hold_check(det, W, int(g.get_loc(G.DEV_START)) - 1)
    return tt, hc, tc


def t3_leaks():
    EV.TRUNC_RANDOM = 20
    try:
        sts = stores("same", 31)
        st = sts["T"]
        for run, label in (("H1", "default"), ("H1", "late"), ("C-H1", "default"), ("H2", "default"),
                           ("C-H2", "corner08"), ("H3", "default"), ("H3", "corner12"), ("G1", "default"),
                           ("G1", "late"), ("G2", "default"), ("C-G2", "default"), ("G3", "default"), ("G3", "late"),
                           ("C-G3", "corner08")):
            t1 = time.time()
            tt, hc, tc = trunc(sts[SG.arena_of(run)], run, label)
            check(f"T3 honest {run} {label}: truncation test and hold check pass", tt["pass"] and hc["pass"],
                  f"{tt['cuts']} cuts ({tc['monthly']} monthly and month-end, {tc['random']} random, {tc['entries']} "
                  f"entries), {hc['rows_checked']} rows held, {round(time.time() - t1, 1)} s")
        for run in ("H1", "H2", "H3", "G1", "G2", "G3"):
            tt, hc, tc = trunc(sts[SG.arena_of(run)], run, leak=1, max_cuts=60)
            check(f"T3 leak: {run} with every close (and quote volume) read one row ahead is caught", not tt["pass"],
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
            tt, hc, tc = trunc(st, "H1", max_cuts=60)
        finally:
            G.arena_masks = orig
        check("T3 leak: H1 with the in-play mask a month early (membership look-ahead) is caught", not tt["pass"],
              f"{tt['differing']} of {tt['cuts']} cuts differ; first {tt['first_differing']}")
    finally:
        EV.TRUNC_RANDOM = REG_RANDOM


# ---------------------------------------------------------------- T4 alignment
def t4_alignment():
    sts = stores("same", 41)
    sts["T_ethsame"] = G.synthetic_store("T", "ethsame", 41)
    INFO["T4"] = {}
    ok = {}
    for h in ("H1", "H2", "H3", "G1", "G2", "G3"):
        ar = SG.arena_of(h)
        st = sts["T_ethsame"] if h == "G2" else sts[ar]  # G2: the coins move with ETH's own move in the same hour
        rd, W, det = read(st, h)
        sh = 1 if h != "H2" else int(det["H"])         # H2 (72-hour holds): held over the 72 hours its signal measured
        Wm = np.zeros_like(W)
        Wm[:-sh] = W[sh:]                              # the decision of hour t held DURING hour t (one row early)
        rm = EV.reading(Wm, det["panel"], ar, EV.span_of(st, ar))
        INFO["T4"][h] = {"aligned": r3(rd["cost"]["sharpe"]), "misaligned": r3(rm["cost"]["sharpe"]), "floor": r3(rd["floor"])}
        ok[h] = (EV.s2(rm)["pass"] and not EV.s2(rd)["pass"]) if h not in ("H1", "G1") else \
            (rm["cost"]["sharpe"] < rd["cost"]["sharpe"] - 3.0)
    check("T4 a world with nothing planted (for G2: the coins move with ETH's own move in the same hour, nothing "
          "later): the misaligned copies of H3, G2, G3 (one row early) and H2 (72 rows early: held over the hours its "
          "signal measured) clear S2 and the aligned books do not",
          ok["H2"] and ok["H3"] and ok["G2"] and ok["G3"], {k: INFO["T4"][k] for k in ("H2", "H3", "G2", "G3")})
    check("T4b H1 and G1 (which take the other side of a move): their misaligned copies read more than 3 below the "
          "aligned books", ok["H1"] and ok["G1"], {k: INFO["T4"][k] for k in ("H1", "G1")})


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
    check("T6f S2: a Sharpe equal to the floor at three decimals passes, 0.001 under fails",
          EV.s2(mk_rd(sharpe=1.5))["pass"] and EV.s2(mk_rd(sharpe=1.4996))["pass"]
          and not EV.s2(mk_rd(sharpe=1.4994))["pass"])
    rd_missing = mk_rd()
    rd_missing["cost"]["parts"] = rd_missing["cost"]["parts"][:2]
    rd_short = mk_rd()
    rd_short["cost"]["parts"][2]["n_days"] = 100
    check("T6g S3: every part > 0 passes; a part at 0.000 fails; a missing part fails; a part with fewer days fails",
          EV.s3(mk_rd())["pass"] and not EV.s3(mk_rd(parts=[1.0, 0.0004, 1.0]))["pass"]
          and not EV.s3(rd_missing)["pass"] and not EV.s3(rd_short)["pass"])
    fb = EV.first_bar(mk_rd(sharpe=1.0))
    check("T6h first bar: the first failed item is named", (not fb["pass"]) and fb["first_failed"] == "S2")
    check("T6i S4: margins of 1.000 after costs AND 1.000 before costs pass; 0.999 after (before 1.0) fails; 1.0 after "
          "with 0.999 before fails; a missing control fails",
          EV.s4(mk_rd(sharpe=2.5, s0=3.0), mk_rd(sharpe=1.5, s0=2.0))["pass"]
          and not EV.s4(mk_rd(sharpe=2.5, s0=3.0), mk_rd(sharpe=1.501, s0=2.0))["pass"]
          and not EV.s4(mk_rd(sharpe=2.5, s0=3.0), mk_rd(sharpe=1.5, s0=2.001))["pass"]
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
    g = pd.date_range(G.GRID_START, G.DEV_CUT, freq="h")
    tc = EV.truncation_cuts(pd.DatetimeIndex(g).as_unit("ns"), np.zeros((len(g), 1)), 5)
    me = EV.month_end_hours(pd.DatetimeIndex(g).as_unit("ns"))
    hrs = sorted(set(pd.DatetimeIndex(g)[me].hour))
    check("T6m the truncation cuts include 22:00 and 23:00 UTC of the last day of every DEV month (30 months: 60 rows)",
          len(me) == 60 and hrs == [22, 23] and set(me) <= set(tc["cuts"]), f"{len(me)} rows, hours {hrs}")


# ---------------------------------------------------------------- runner plans for tests
def test_plan(dirp: Path, n12: int = 260, kernel: str | None = None, files: dict | None = None, decoy=False,
              junk_hash_lines: int = 0) -> str:
    dirp.mkdir(parents=True, exist_ok=True)
    kc = R.kernel_combined() if kernel is None else kernel
    lines = ["# test plan (made-up world only)", "", "## 11. Stage 2", "", "## 12. The coordinator's rulings", ""]
    lines.append("x" * n12)
    lines.append("")
    for k in range(junk_hash_lines):
        lines.append(f"note_{k} " + hashlib.sha256(str(k).encode("ascii")).hexdigest())
    for name in R.GATED_FILES:
        h = hashlib.sha256((HERE / name).read_bytes()).hexdigest() if files is None or name not in files else files[name]
        lines.append(("old_" if decoy and name == "g12_eval.py" else "") + f"{name} {h}")
    lines.append(f"kernel_combined {kc}")
    lines += ["", "## 13. Questions", ""]
    p = dirp / "PLAN.md"
    p.write_text("\n".join(lines) + "\n", encoding="ascii", newline="\n")
    for f in ("g12_run_log.jsonl", "g12_summary.json"):
        if (dirp / f).exists():
            (dirp / f).unlink()
    return R.plan_sha256(p)


def strip_times(rows: list) -> list:
    return [{k: v for k, v in r.items() if k not in R.TIME_FIELDS} for r in rows]


# ---------------------------------------------------------------- T7 determinism
def t7_determinism():
    def few_cuts(g, W, n_random=EV.TRUNC_RANDOM):
        c = REG_CUTS(g, W, 0)
        return dict(c, cuts=c["cuts"][:12])
    EV.truncation_cuts = few_cuts
    try:
        logs = []
        for i in (1, 2):
            d = BUILD / f"t7_run{i}"
            h = test_plan(d)
            R.main(["--plan-sha256", h, "--all", "--test-world", "same:71", "--test-dir", str(d), "--quiet"])
            logs.append(strip_times(R.read_log(d / "g12_run_log.jsonl")))
    finally:
        EV.truncation_cuts = REG_CUTS
    same = json.dumps(logs[0], sort_keys=True) == json.dumps(logs[1], sort_keys=True)
    check("T7 determinism: two runs of the runner on one made-up world give identical logs (time fields aside)",
          same and len(logs[0]) >= 6, f"{len(logs[0])} rows; statuses {[r['status'] for r in logs[0]]}")


# ---------------------------------------------------------------- T8 the gate and the order
def hrow(run, label="default", sharpe=2.0, fb=True, s2x=1.0, status="ok", s0=None):
    r = {"run": run, "label": label, "status": status}
    if status == "ok":
        r["reading"] = mk_rd(sharpe=sharpe, s2x=s2x, s0=sharpe if s0 is None else s0)
        if run in SG.HYPS and label == "default":
            r["first_bar"] = {"pass": fb, "first_failed": None if fb else "S2"}
    return r


NF = [{"run": g, "label": "default", "status": "not_filed"} for g in ("G1", "G2", "G3")]


def t8_gate_order():
    d = BUILD / "t8_gate"
    h = test_plan(d)

    def refused(fn) -> bool:
        try:
            fn()
            return False
        except R.Refused:
            return True
    check("T8a a complete test plan passes the gate", not refused(lambda: R.plan_gate(h, d / "PLAN.md")))
    check("T8b a wrong plan hash is refused", refused(lambda: R.plan_gate("0" * 64, d / "PLAN.md")))
    h0 = test_plan(d, n12=0)
    check("T8c a section 12 that holds only the hash lines (no rulings) is refused",
          refused(lambda: R.plan_gate(h0, d / "PLAN.md")))
    h200 = test_plan(d, n12=200)
    ok200 = not refused(lambda: R.plan_gate(h200, d / "PLAN.md"))
    h199 = test_plan(d, n12=199)
    check("T8d 199 non-space characters of rulings in section 12 are refused, 200 pass (the hash lines not counted)",
          refused(lambda: R.plan_gate(h199, d / "PLAN.md")) and ok200)
    hj = test_plan(d, n12=150, junk_hash_lines=8)
    check("T8e any line '<token> <64 hex>' is a hash line: 150 characters of rulings with eight such lines are refused",
          refused(lambda: R.plan_gate(hj, d / "PLAN.md")))
    hk = test_plan(d, kernel="f" * 64)
    check("T8f a plan whose kernel_combined line is not the lock's value is refused",
          refused(lambda: R.plan_gate(hk, d / "PLAN.md")))
    he = test_plan(d, kernel="e" * 64)
    ok_same = not refused(lambda: R.plan_gate(he, d / "PLAN.md", kernel="e" * 64, recomputed="e" * 64))
    check("T8g the kernel's recomputed hash must equal the lock's stored value: a lock value the files do not "
          "reproduce is refused even when the plan's line matches the lock",
          refused(lambda: R.plan_gate(he, d / "PLAN.md", kernel="e" * 64)) and ok_same
          and R.kernel_recomputed() == R.kernel_combined())
    hf = test_plan(d, files={"g12_eval.py": "0" * 64})
    check("T8h a changed file (its line does not match) is refused", refused(lambda: R.plan_gate(hf, d / "PLAN.md")))
    hd = test_plan(d, decoy=True)
    check("T8i a decoy line old_g12_eval.py <sha256> does not count", refused(lambda: R.plan_gate(hd, d / "PLAN.md")))
    h = test_plan(d)
    log = d / "g12_run_log.jsonl"
    R.append(log, hrow("H1"), h)
    R.append(log, hrow("H2", fb=False, sharpe=0.5), h)
    n = R.verify_chain(log, h)
    txt = log.read_text(encoding="ascii").split("\n")
    row1 = json.loads(txt[1])
    row1["prev_sha256"] = "0" * 64
    txt[1] = json.dumps(row1, sort_keys=True)
    log.write_text("\n".join(txt), encoding="ascii", newline="\n")
    check("T8j the chain verifies, and a broken chain is refused", n == 2 and refused(lambda: R.verify_chain(log, h)))
    # the order with three filed and three slots not filed
    rows = [hrow("H1", sharpe=2.0), hrow("H2", sharpe=2.5), hrow("H3", sharpe=1.8)] + NF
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
    check("T8k the follow-ups go in descending order of Sharpe (H2 2.5, H1 2.0, H3 1.8), each stopping at its first "
          "failed item; not_filed rows do not count",
          seq == want and summ["cleared_S0_S6"] == ["H1"] and summ["outcome"] == "PASS" and summ["evaluations"] == 11,
          f"{seq}")
    r4 = [hrow("H1", sharpe=2.0, s0=2.0)] + [hrow(x, fb=False) for x in ("H2", "H3")] + NF
    r4.append(hrow("C-H1", sharpe=0.9, s0=1.2))
    check("T8l S4 binds before costs too in the order: a control 1.1 below after costs but only 0.8 below before costs "
          "ends the hypothesis", R.next_expected(r4) is None and R.summary(r4)["outcome"] == "CLOSED")
    rows2 = [hrow("H1", sharpe=2.0, s2x=-0.1)] + [hrow(x, fb=False) for x in ("H2", "H3")] + NF + \
        [hrow("C-H1", sharpe=0.5, s0=0.5), hrow("H1", "late", sharpe=0.1)]
    check("T8m twice the costs at or below 0 ends a hypothesis before its corners (no evaluation)",
          R.next_expected(rows2) is None and R.summary(rows2)["outcome"] == "CLOSED")
    # six hypotheses through the first bar (the slots as if filed): at most two followed in full under the cap
    six = [hrow(x, sharpe=s) for x, s in zip(R.ORDER, (3.0, 2.8, 2.6, 2.4, 2.2, 2.1))]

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
        rws = list(six)
        seq6 = []
        while R.next_expected(rws) is not None and R.n_evaluations(rws) < R.CAP:
            nxt = R.next_expected(rws)
            seq6.append(nxt)
            rws.append(hrow(nxt[0], nxt[1], sharpe=scripted(nxt, c12)))
        try:
            R.budget_check(rws, *R.next_expected(rws))
            cap_ref = False
        except R.Refused as e:
            cap_ref = "cap" in str(e)
        outs.append((seq6, R.summary(rws), cap_ref))
    want6 = [("C-H1", "default"), ("H1", "late"), ("H1", "corner08"), ("H1", "corner12"), ("C-H2", "default"),
             ("H2", "late"), ("H2", "corner08"), ("H2", "corner12")]
    check("T8n six hypotheses through the first bar: two are followed in full (14 evaluations), the 15th is refused; "
          "nothing cleared -> UNRESOLVED_BUDGET; H1 cleared -> PASS",
          outs[0][0] == want6 and outs[0][1]["outcome"] == "UNRESOLVED_BUDGET" and outs[0][1]["evaluations"] == 14
          and outs[0][2] and outs[1][1]["outcome"] == "PASS" and outs[1][1]["cleared_S0_S6"] == ["H1"],
          f"{outs[0][0]}; next due {outs[0][1]['next_due']}")
    closed = [hrow(x, fb=False) for x in ("H1", "H2", "H3")] + NF
    fault = closed[:2] + [{"run": "H3", "label": "default", "status": "void"}] + closed[3:]
    ffollow = [hrow("H1", sharpe=2.0)] + closed[1:] + [{"run": "C-H1", "label": "default", "status": "fault"}]
    pass_and_fault = [hrow("H1", sharpe=3.0), hrow("H2", fb=False), {"run": "H3", "label": "default", "status": "fault"}] \
        + NF + [hrow("C-H1", sharpe=0.5), hrow("H1", "late", sharpe=0.1), hrow("H1", "corner08", sharpe=0.5),
                hrow("H1", "corner12", sharpe=0.5)]
    check("T8o the four outcomes: CLOSED; UNRESOLVED_FAULT (a default void; a control fault; and a fault BESIDE a "
          "hypothesis that clears S0 to S6); UNRESOLVED_BUDGET; PASS",
          R.summary(closed)["outcome"] == "CLOSED" and R.summary(fault)["outcome"] == "UNRESOLVED_FAULT"
          and R.summary(ffollow)["outcome"] == "UNRESOLVED_FAULT" and R.next_expected(ffollow) is None
          and R.summary(pass_and_fault)["outcome"] == "UNRESOLVED_FAULT"
          and R.summary(pass_and_fault)["cleared_S0_S6"] == ["H1"]
          and outs[0][1]["outcome"] == "UNRESOLVED_BUDGET" and R.summary(rows)["outcome"] == "PASS")

    def ref_budget(rws, run, label):
        try:
            R.budget_check(rws, run, label)
            return False
        except R.Refused:
            return True
    check("T8p out of order and a repeat are refused",
          ref_budget(closed[:2], "H3", "late") and ref_budget(closed[:2], "H1", "default")
          and ref_budget(closed[:2], "H2", "default"))


def t9_end_to_end():
    """The whole order end to end through the runner, the truncation test in its registered form (also the timing of
    a full run)."""
    d2 = BUILD / "t8_end_to_end"
    h2 = test_plan(d2)
    t0 = time.time()
    try:
        R.main(["--plan-sha256", h2, "--all", "--test-world", "ethtrend:3", "--test-dir", str(d2), "--quiet"])
        out_ref = None
    except R.Refused as e:
        out_ref = str(e)
    secs = time.time() - t0
    lg = R.read_log(d2 / "g12_run_log.jsonl")
    summ = json.loads((d2 / "g12_summary.json").read_text(encoding="ascii"))
    order_ok = all(R.next_expected(lg[:i]) == (r["run"], r["label"]) for i, r in enumerate(lg))
    INFO["T8_end_to_end"] = {"rows": [[r["run"], r["label"], r["status"],
                                       r3((r.get("reading") or {}).get("cost", {}).get("sharpe")),
                                       (r.get("truncation") or {}).get("cuts"), r.get("seconds")] for r in lg],
                             "outcome": summ["outcome"], "cleared": summ["cleared_S0_S6"],
                             "follow_up_order": summ["follow_up_order"], "seconds_total": round(secs, 1),
                             "refusal": out_ref}
    print("    T8 end to end (made-up world):", INFO["T8_end_to_end"], flush=True)
    check("T9 end to end on a made-up world (G3's mechanism planted; six hypotheses filed): every row is the one the order names, at most "
          "14 evaluations, the chain verifies, the truncation test in its registered form, an outcome is given",
          order_ok and R.n_evaluations(lg) <= 14 and summ["chain_verified"] and summ["outcome"] in
          ("PASS", "CLOSED", "UNRESOLVED_FAULT", "UNRESOLVED_BUDGET") and all(
              (r.get("truncation") or {}).get("random") in (None, REG_RANDOM) for r in lg)
          and all(r["status"] in ("ok", "not_filed") for r in lg),
          f"{summ['outcome']}, {R.n_evaluations(lg)} evaluations, {round(secs, 1)} s")
    INFO["timing_full_run_made_up_world_seconds"] = round(secs, 1)


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    only = None
    if len(argv) == 2 and argv[0] == "--only":
        only = set(argv[1].split(","))
    m = EV.memory_kb()
    print(f"memory: physical {m['phys_kb']} KB, commit {m['commit_kb']} KB")
    if not EV.memory_ok(m, light=True):
        print("STOP: under the light-step memory floor")
        return 2
    BUILD.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    times = {}
    for name, fn in (("T0", t0_support), ("T1", t1_planted), ("T2", t2_noise), ("T3", t3_leaks),
                     ("T4", t4_alignment), ("T6", t6_screen), ("T7", t7_determinism), ("T8", t8_gate_order),
                     ("T9", t9_end_to_end)):
        if only is not None and name not in only:
            continue
        t1 = time.time()
        try:
            fn()
        except Exception:                             # a test that raises is a failed test, reported (paths scrubbed)
            import traceback
            check(f"{name} raised", False, R.scrub(traceback.format_exc())[-800:])
        times[name] = round(time.time() - t1, 1)
        print(f"  {name} took {times[name]} s", flush=True)
    n_pass = sum(1 for r in RESULTS if r["pass"])
    if only is not None:
        print(f"{n_pass} of {len(RESULTS)} checks pass (partial run; nothing written)")
        return 0 if n_pass == len(RESULTS) else 1
    out = {"what": "KP-040 stage 1 synthetic tests (made-up worlds only; no stored table read)", "stage": "1",
           "checks": RESULTS, "passed": n_pass, "total": len(RESULTS), "info_made_up_worlds": INFO,
           "seconds_by_test": times, "seconds": round(time.time() - t0, 1),
           "files_sha256": EV.study_hashes(), "versions": EV.versions(), "at": EV.now_utc()}
    OUT.write_text(json.dumps(out, indent=1, sort_keys=True) + "\n", encoding="ascii", newline="\n")
    print(f"{n_pass} of {len(RESULTS)} checks pass; wrote {OUT.name} in {out['seconds']} s")
    return 0 if n_pass == len(RESULTS) else 1


if __name__ == "__main__":
    sys.exit(main())
