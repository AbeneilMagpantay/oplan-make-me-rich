"""KP-042, generation 13, round 1, stage 1: SYNTHETIC TESTS (made-up worlds only; no stored table is read).

    .venv\\Scripts\\python.exe -I studies\\kp042\\g13_synthetic_tests.py --part NAME --scratch DIR   (NAME from --list)
    .venv\\Scripts\\python.exe -I studies\\kp042\\g13_synthetic_tests.py --merge --scratch DIR       (-> the JSON file)

Ported from studies/kp040/g12_synthetic_tests.py (not imported); split into parts that do not depend on each other. Each
part writes DIR/syn_NAME.json; the merge refuses parts made by other files. The made-up worlds are
g13_panel.synthetic_tables, served to the study's code through its loader's `reader` argument. THE BANDS BELOW WERE
WRITTEN BEFORE THESE TESTS RAN (generations/gen013/PLAN.md, section 8; the worlds' sizes were set on other seeds):
  T0  support. The loader's cut; the source scan; the corners; the daily bars and the rule on known days on hand-made
      hours; the hold, the fifths and the late copy on hand-made arrays; the decision rows on the calendar; the ranks;
      the 28 indicators against slow direct loops (g13_precheck.ref_indicators) on random data with gaps for the three
      window sets: known in the same cells, difference below 1e-9; the volatility against a slow direct loop: 1e-12; the
      elastic net against its optimality conditions on problems like P1's (28 columns, two of them the same, one without
      spread): residual below 2e-10, and against a direct minimiser (every pattern of signs) on small problems: 1e-9;
      the corrected AIC against its direct formula: 1e-6; the learning against a direct computation: 1e-12; the made-up
      membership; the runner refuses on the real plan before any row is read; the traceback scrub; the empty slots.
  T1  P1 in the "combo" world (seed 111) and in the "turned" world (112), P2 in the "trend" world (113): clears S2 and
      beats its control by 1.000 after costs AND before costs (S4). "turned" is the indicator with the opposite sign.
  T2  twenty worlds with nothing planted (seeds 201 to 220). P1, C-P1 and P2: the mean Sharpe before costs within 0.5 of
      0; the mean after costs within 0.5 of minus the drag that the turnover implies (turnover a year x 12.5 bps over
      the book's volatility); the mean fall from before to after costs within 0.10 of that drag; P1 and P2 clear S2 in
      at most 2 of 20. Reported: how often P1 has no slope above zero; C-P2.
  T3  the truncation test and the hold check pass for the honest books at every decision row (and month ends, entries
      and 20 random rows) and catch planted leaks: prices and volumes read one row ahead (P1, C-P1, P2), P1 learning
      from the running week, the in-play mask a month early (P1, P2).
  T4  alignment. "flip" worlds (seeds 141 to 145): the copy of P1 that learns from the RUNNING week clears S2 in at
      least 4 of 5; the correct P1 in at most 1 of 5, its mean before costs within 1.2 of 0. Worlds with nothing planted
      (151 to 155): P2 and C-P1 held one decision EARLY clear S2 in at least 4 of 5, the correct books in at most 1 of 5.
      "turned" worlds (181 to 183): the copy of P1 whose learning pairs each week's return with the ranks at the week's
      END (it describes the past week instead of predicting the next) loses in all three, the correct P1 clears S2 in all
      three.
  T5  "revert" worlds (161 to 163): P2 below 0 in each, mean after costs at most -1.0. "wild" world (171): the coin with
      ten times the volatility carries between 0.5 / S and 2 / S of the P2 book's risk (S names), where equal notional
      amounts would give it more than 0.2.
  T6  the screen's functions on hand-made readings (floors, parts, S0 to S6 at their boundaries, S4 after AND before
      costs), the cuts.
  T7  determinism: two runs of the runner on one made-up world give identical logs (time fields aside); the slots are
      logged "not_filed".
  T8  the gate (every refusal), the order with five hypotheses and the cap, the four outcomes, the registered spans.
  T9  the whole order end to end through the runner on a made-up world ("trend", seed 3), the truncation test in its
      registered form (also the timing of a full run).
STAGE 1b, the second assistant's G1 and G2 (bands written before these tests ran; sizes set on other seeds):
  T0  a pair's states on a hand-made path (strict beyond tau, closed at or across 0, a leg out of play closes and does
      not open, open again later, flat in the last hour); the distances, their order and ties; the random draws of C-G1 in
      block order, not touched by later data; the crossover's timer on hand-made closes (5-day count, a missing day, a
      day out of play, an opposite crossing); the corners as filed; the row-level checks agree with the books and catch a
      changed row; both books, controls and corners against the slow reference (g13_precheck) on three worlds, G1 and
      C-G1 also on a world of twin coins, where equal distances meet at the cut in at least 20 blocks: 0 rows differ by
      more than 1e-12; the made-up worlds of version 1 unchanged; G3 raises NotFiled.
  T1  G1 in the "pairs" world (seed 114), G2 in the "cross" world (115): S2 cleared, the control beaten by 1.000 after
      AND before costs.
  T2  the twenty empty worlds: the bands of P1 for G1 and G2, those of C-P1 for C-G1; C-G2 reported.
  T3  honest books pass; caught, which here as above means at no fewer than half of the cuts tried: prices one row ahead
      (G1, at the first trading rows of its blocks; G2), pairs chosen by the trading hours to come (G1, at 25 random
      trading hours), random draws that depend on where the data end (C-G1), the mask a month early (G1, G2). The cuts
      of G1's first two were changed after a first run: half of them were the last rows of blocks, where the book is
      flat whatever it reads (PLAN.md, 14.3); the band stayed.
  T4  five empty worlds (156 to 160): G1 with its pairs chosen by their distance over the TRADING hours to come, and G2
      held one day EARLY, clear S2 in at least 4 of 5; the correct books in at most 1 of 5.
  T5  "apart" worlds (164 to 166), where a gap between two coins goes on opening: G1 below 0 in each, mean at most -1.0;
      "fall" worlds (167 to 169), where a coin gives a crossing back within the week: G2 below 0 in each, mean at most
      -1.0.
  T9  a second end-to-end run on a "pairs" world (seed 3).
Output: studies/kp042/g13_synthetic_stage1.json.
"""
from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import math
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
from omr import upipeline as UP  # noqa: E402

import g13_eval as EV  # noqa: E402
import g13_panel as G  # noqa: E402
import g13_precheck as PC  # noqa: E402
import g13_run as R  # noqa: E402
import g13_signals as SG  # noqa: E402

OUT = HERE / "g13_synthetic_stage1.json"
BUILD = None                                          # the parts' folder (set by main)
RESULTS = []
INFO = {}
REG_RANDOM = EV.TRUNC_RANDOM
REG_CUTS = EV.truncation_cuts
HONEST = (("P1", "default", 3), ("P1", "late", 3), ("P1", "corner12", 3), ("C-P1", "default", 2), ("P2", "default", 1),
          ("P2", "late", 1), ("P2", "corner08", 1), ("C-P2", "default", 1), ("G1", "default", 2), ("G1", "late", 2),
          ("G1", "corner08", 2), ("C-G1", "default", 2), ("G2", "default", 1), ("G2", "late", 1), ("G2", "corner12", 1),
          ("C-G2", "default", 1))
WORLD_HASH = {("same", 1): "4087b6d5dcefbf98939a6deae598db7a4b0fde4f429345ee8b647006624176da",
              ("wild", 171): "8be6b4f79ca5ed3334227af4c3d12f1175f4f23485627d4c71e0a35d2a516c90"}   # version 1's
T2_SEEDS = list(range(201, 221))
T2_PARTS = 5
T2_RUNS = ("P1", "C-P1", "P2", "C-P2", "G1", "C-G1", "G2", "C-G2")


def check(name: str, ok: bool, detail="") -> None:
    RESULTS.append({"check": name, "pass": bool(ok), "detail": str(detail)})
    print(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f"  ({detail})" if detail else ""), flush=True)


def r3(x):
    return None if x is None else round(float(x), 3)


def read(store, run, label="default", W=None, **kw):
    Wb, _, _, det = SG.build(store, run, label, **kw)
    return EV.reading(Wb if W is None else W, det["panel"], SG.arena_of(run), EV.span_of(store, run)), Wb, det


def early_copy(det: dict) -> np.ndarray:
    """The target of decision n held from decision n - 1 to decision n (a misaligned book)."""
    return SG.hold(det["targets"][1:], det["rows"][:-1], SG.HOLD_TO_NEXT, det["alive"], False)


# ---------------------------------------------------------------- T0 support
def t0_loader_and_rows():
    tables, sym = G.synthetic_tables("same", 1)
    rd = G.reader_of(tables)
    kl = tables[("klines", G.BTC)]
    out = G.load_table("klines", G.BTC, reader=rd, strict=False)
    check("T0a klines: last row kept 2022-06-30 23:00, later rows in the source dropped",
          out.index.max() == G.DEV_CUT and (kl.index > G.DEV_CUT).sum() > 0,
          f"{int((kl.index > G.DEV_CUT).sum())} later rows")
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
    for f in sorted(HERE.glob("g13_*.py")):
        if f.name == "g13_synthetic_tests.py":
            continue
        for n, line in enumerate(f.read_text(encoding="ascii").splitlines(), 1):
            if pat.search(line.split("#")[0]) and "never" not in line:
                bad.append(f"{f.name}:{n}")
    check("T0f no study file names another ceiling, a ValHandle, the sandbox, the evaluator or the access log",
          not bad, ", ".join(bad[:5]))
    p8, p12 = SG.params_for("P1", "corner08"), SG.params_for("P1", "corner12")
    keys = SG.WINDOW_KEYS + ("M", "step", "share")
    want8 = (11, 11, 11, 2, 16, 2, 4, 8, 16, 40, 80, 160, 10, 21, 7, 17, 16, 21, 6, 0.16)
    want12 = (17, 17, 17, 4, 24, 4, 6, 12, 24, 60, 120, 240, 14, 31, 11, 25, 24, 31, 8, 0.24)
    q8, q12 = SG.params_for("P2", "corner08"), SG.params_for("P2", "corner12")
    check("T0g the corners: P1's windows, M (21 / 31 decisions), the step (6 / 8 days) and the share (0.16 / 0.24); P2 "
          "24 / 36 days, centre of mass 48 / 72, target 0.32 / 0.48, the 60 known days kept; the controls as their rules",
          tuple(p8[k] for k in keys) == want8 and tuple(p12[k] for k in keys) == want12
          and q8 == {"look": 24, "hold": 24, "com": 48.0, "target": 0.32, "min_known": 60}
          and q12 == {"look": 36, "hold": 36, "com": 72.0, "target": 0.48, "min_known": 60}
          and SG.params_for("C-P2", "corner08") == q8 and SG.params_for("C-P1", "corner08") ==
          {"mom": 17, "M": 21, "step": 6, "share": 0.16}, f"P1 0.8 {p8}; 1.2 {p12}; P2 {q8} {q12}")
    g = G.grid()
    uk = g + G.HOUR >= G.T("2020-05-01")
    wr = [SG.week_rows(g, uk, k) for k in (7, 6, 8)]
    mr, mb = SG.month_rows(g, uk, "month", "month")
    cr, cb = SG.month_rows(g, uk, 24, 24)
    ok = (str(g[wr[0][0]]) == "2020-05-03 23:00:00+00:00"
          and all(set(np.diff(w)) == {24 * k} for w, k in zip(wr, (7, 6, 8)))
          and len({int(w[0]) for w in wr}) == 1 and set(g[wr[0]].day_name()) == {"Sunday"} and len(wr[0]) == 113)
    exp = pd.date_range("2020-04-30 23:00", "2022-06-30 23:00", freq="ME", tz="UTC")
    expb = pd.date_range("2020-03-31 23:00", "2022-05-31 23:00", freq="ME", tz="UTC")
    ok2 = (list(g[mr]) == list(exp) and list(g[mb]) == list(expb) and str(g[cr[0]]) == "2020-04-30 23:00:00+00:00"
           and set(np.diff(cr)) == {24 * 24} and set(cr - cb) == {24 * 24})
    check("T0h the decision rows: P1 every Sunday 23:00 from 2020-05-03 (corners every 6 and 8 days from the same "
          "first Monday); P2 every month's last bar from 2020-04-30 23:00, looking back to the last bar of the month "
          "before (corner every 24 days from the same first decision, looking back 24 days)", ok and ok2,
          f"{len(wr[0])} weekly, {len(mr)} monthly decisions")
    # the daily bars on hand-made hours: 6 days, 4 names
    Tn = 24 * 6 + 5                                    # and five hours of a seventh day: never a day
    c = 100.0 + np.arange(Tn)[:, None] + np.arange(4)[None, :] * 10.0
    hi, lo, q = c + 1.0, c - 1.0, np.ones((Tn, 4)) * 2.0
    us = np.ones((Tn, 4), dtype=bool)
    us[24 + 3:24 + 7, 1] = False                       # day 1, name 1: four hours missing: known
    us[48 + 3:48 + 8, 1] = False                       # day 2: five: unknown
    us[72 + 23, 2] = False                             # day 3, name 2: the 23:00 bar missing: unknown
    us[96:96 + 4, 3] = False                           # day 4, name 3: its first four hours missing: known
    f = [np.where(us, x, np.nan) for x in (c, hi, lo, q)]
    P, H, L, V = SG._daily_impl(*f, us, SG.MAX_BAD_HOURS)
    unknown = sorted((int(a), int(b)) for a, b in zip(*np.nonzero(~np.isfinite(P))))
    check("T0i the daily bars on hand-made hours: close of the 23:00 bar, highest high, lowest low, sum of the quote "
          "volume over usable hours; a day with 4 missing hours is known, with 5 not, without its 23:00 bar not; an "
          "unfinished day is no day",
          P.shape == (6, 4) and unknown == [(2, 1), (3, 2)] and P[1, 1] == c[47, 1] and H[1, 1] == hi[47, 1]
          and L[1, 1] == lo[24, 1] and V[1, 1] == 40.0 and L[4, 3] == lo[100, 3] and V[4, 3] == 40.0
          and V[0, 0] == 48.0,
          f"unknown days {unknown}")
    # hold, late copy, fifths on hand-made arrays
    alive = np.ones((12, 3), dtype=bool)
    alive[4, 1] = False
    tg = np.array([[0.5, -0.5, 0.0], [0.0, 0.0, 0.0], [-0.2, 0.3, 0.1]])
    W = SG.hold(tg, np.array([2, 6, 9]), SG.HOLD_TO_NEXT, alive, False)
    ex = np.zeros((12, 3))
    ex[2:6, 0], ex[2:4, 1] = 0.5, -0.5
    ex[9:12] = tg[2]
    det = {"targets": tg, "rows": np.array([2, 6, 9]), "H": SG.HOLD_TO_NEXT, "alive": alive, "late_lag": None}
    Wx = W.copy()
    Wx[5, 1] = -0.5                                    # a name that comes back inside the hold: wrong
    c1, c2 = EV.hold_check(det, W, 0), EV.hold_check(det, Wx, 0)
    check("T0j the hold: a target stands from its row to the next decision, a name that leaves play goes to 0 and "
          "stays there, a flat decision ends the book; the hold check agrees and catches a changed row",
          np.array_equal(W, ex) and c1["pass"] and not c2["pass"] and c2["rows_differing"] == 1, f"{c1} {c2}")
    Wl = np.zeros((1500, 2))
    Wl[100] = [0.5, -0.5]
    al = np.ones((1500, 2), dtype=bool)
    al[820, 1] = False
    L1 = SG.late_copy(Wl, al, joint=False)
    x = np.array([3.0, 1.0, np.nan, 2.0, 2.0, 5.0, -1.0, 2.0, 0.0, 4.0, 1.0])
    w = SG.fifths(x, 0.2)                              # 10 known names: q = 2; long 5 and 4, short 0 and -1
    y = np.array([1.0] * 10)
    v = SG.fifths(y, 0.24)                             # all tied: name order: the first two long, the last two short
    ok = (np.array_equal(np.nonzero(w > 0)[0], [5, 9]) and np.array_equal(np.nonzero(w < 0)[0], [6, 8]) and
          w[5] == 0.25 and w[6] == -0.25 and np.array_equal(np.nonzero(v > 0)[0], [0, 1]) and
          np.array_equal(np.nonzero(v < 0)[0], [8, 9])
          and np.isclose(np.abs(SG.fifths(np.arange(30.0), 0.2)).sum(), 1.0)
          and [int((SG.fifths(np.arange(float(n)), s) > 0).sum()) for n, s in
               ((30, 0.2), (29, 0.2), (11, 0.2), (10, 0.16), (25, 0.16), (25, 0.24), (29, 0.24))]
          == [6, 5, 2, 1, 4, 6, 6])
    check("T0k the late copy: 720 rows late, 0 where a name may not be held; the fifths: q = floor(n x share), an "
          "unknown value left out, ties by name", L1[820, 0] == 0.5 and L1[820, 1] == 0.0 and not L1[:820].any() and ok)


def t0_formulas():
    rng = np.random.default_rng(42)
    D, K = 330, 5
    P = 100.0 * np.exp(np.cumsum(rng.standard_normal((D, K)) * 0.04, axis=0))
    H = P * (1.0 + 0.03 * np.abs(rng.standard_normal((D, K))))
    L = P * (1.0 - 0.03 * rng.uniform(0.1, 1.0, (D, K)))
    V = np.exp(rng.standard_normal((D, K)) * 0.7 + 10.0)
    P[200:216, 3] = 50.0 * 1.01 ** np.arange(16)       # sixteen rising closes: no losses, the rsi is unknown there
    H[200:216, 3], L[200:216, 3] = P[200:216, 3] * 1.01, P[200:216, 3] * 0.99
    H[250, 4] = L[250, 4] = P[250, 4]                  # a day whose high equals its low
    V[100, 2] = 0.0                                    # a day without volume
    gap = rng.random((D, K)) < 0.01
    gap[:90, 1] = True                                 # listed on day 90
    for x in (P, H, L, V):
        x[gap] = np.nan
    big, one, n_known, n_all = 0.0, 0, 0, 0
    for lab in ("default", "corner08", "corner12"):
        p = SG.params_for("P1", lab)
        A = SG.indicators((P, H, L, V), p)
        B = PC.ref_indicators(P, H, L, V, np.arange(D), p)
        ka, kb = np.isfinite(A), np.isfinite(B)
        one += int(np.sum(ka != kb))
        both = ka & kb
        big = max(big, float(np.max(np.abs(A[both] - B[both]) / np.maximum(1.0, np.abs(B[both])))))
        n_known += int(both.sum())
        n_all += both.size
        if lab == "default":
            rsi_none = not np.isfinite(A[0, 214:216, 3]).any()
            ch_none = not np.isfinite(A[23, 250:260, 4]).any()
            vol0 = not np.isfinite(A[14, 100, 2])
            same = np.array_equal(A[8], A[25], equal_nan=True)     # sma_20d and boll_mid
    check("T0l the 28 indicators equal slow direct loops on random data with gaps, a late listing, a run of rises, a "
          "day without range and one without volume, for the three window sets: known in the same cells, difference < "
          "1e-9; sma_20d and boll_mid are the same number",
          one == 0 and big < 1e-9 and rsi_none and ch_none and vol0 and same,
          f"{n_known} known of {n_all} cells, known in one only {one}, largest difference {big:.1e}")
    r = SG.daily_returns(P)
    A = SG._ewvol_impl(r, np.array([59, 60, 61, 150, 329]), 60.0, 60, 365.0)
    d, errs, cnt_ok = 60.0 / 61.0, [], True
    for n, day in enumerate((59, 60, 61, 150, 329)):
        for k in range(K):
            ws, num, c = 0.0, 0.0, 0
            for i in range(day + 1):                   # equation 1, weight (1 - d) d^i on the return i days back
                if np.isfinite(r[day - i, k]):
                    ws += (1 - d) * d ** i
                    num += (1 - d) * d ** i * r[day - i, k]
                    c += 1
            if c < 60:
                cnt_ok &= bool(np.isnan(A[n, k]))
                continue
            m, sv = num / ws, 0.0
            for i in range(day + 1):
                if np.isfinite(r[day - i, k]):
                    sv += (1 - d) * d ** i / ws * (r[day - i, k] - m) ** 2
            errs.append(abs(A[n, k] - math.sqrt(365.0 * sv)))
    check("T0m the volatility equals a slow direct loop of the source's equation 1 (centre of mass 60 days, weights "
          "rescaled over the days that exist), unknown with fewer than 60 known returns: 1e-12",
          max(errs) < 1e-12 and cnt_ok and len(errs) > 8, f"{len(errs)} values, largest difference {max(errs):.1e}")
    X = np.array([[[3.0, 1.0, np.nan, 2.0, 2.0, 9.0], [np.nan, np.nan, 4.0, np.nan, np.nan, np.nan]]])
    inp = np.array([[True, True, True, True, True, False]])
    Z = SG._ranks_impl(X, inp)
    check("T0n the ranks: average ranks over the names in play mapped to [-0.5, 0.5], an unknown value 0, a name not "
          "in play 0, a single known value 0", np.allclose(Z[0, 0], [0.5, -0.5, 0.0, 0.0, 0.0, 0.0])
          and not Z[0, 1].any(), f"{Z[0, 0].tolist()}")


def _objective(G_, c, l1, l2, b):
    return 0.5 * b @ G_ @ b - c @ b + l1 * np.abs(b).sum() + 0.5 * l2 * b @ b


def t0_elastic_net():
    rng = np.random.default_rng(43)
    worst_on, worst_off, twins, crit_err, scale_err, nonconv, picks = 0.0, 0.0, 0.0, 0.0, 0.0, 0, []
    for trial in range(12):                            # problems like P1's: correlated columns, two the same, one flat
        n = 780
        F = rng.standard_normal((n, 6))
        X = F @ rng.standard_normal((6, 28)) + rng.uniform(0.02, 1.0, 28) * rng.standard_normal((n, 28))
        X[:, 25] = X[:, 8]
        X[:, 17] = 0.013
        y = X @ (rng.standard_normal(28) * (rng.random(28) < 0.2)) * 0.002 * (trial % 3) + 0.08 * rng.standard_normal(n)
        y -= y.mean()
        lam, B, crit, best, good = SG._enet_aicc(X, y, 0.5, 100, 1e-4, 1e-10)
        nonconv += int(not good)
        sd = X.std(axis=0)
        Sx = np.where(sd > 1e-15, (X - X.mean(axis=0)) / np.where(sd > 1e-15, sd, 1.0), 0.0)
        Sx[:, 17] = 0.0
        G_, c = Sx.T @ Sx / n, Sx.T @ y / n
        for i in range(100):
            g = c - G_ @ B[i] - 0.5 * lam[i] * B[i]    # stationarity: g = 0.5 lam sign(b); |g| <= 0.5 lam where b = 0
            on = B[i] != 0
            if on.any():
                worst_on = max(worst_on, float(np.max(np.abs(g[on] - 0.5 * lam[i] * np.sign(B[i][on])))))
            worst_off = max(worst_off, float(np.max(np.abs(g[~on]) - 0.5 * lam[i])))
            twins = max(twins, abs(B[i, 25] - B[i, 8]))
            k = 1 + int(on.sum())
            rss = float(np.sum((y - Sx @ B[i]) ** 2))
            crit_err = max(crit_err, abs(crit[i] - (n * math.log(rss / n) + 2 * k + 2 * k * (k + 1) / (n - k - 1))))
        picks.append((int(best), int(np.sum(B[best] != 0))))
        lam2, B2, _, best2, _ = SG._enet_aicc(X * rng.uniform(0.1, 9.0, 28) + rng.uniform(-3, 3, 28), y, 0.5, 100, 1e-4,
                                              1e-10)
        scale_err = max(scale_err, float(np.max(np.abs(B - B2))) if best == best2 else 1.0)
        spaced = np.allclose(np.diff(np.log(lam)), math.log(1e-4) / 99) and np.isclose(lam[0], np.abs(c).max() / 0.5)
        if not (B[0] == 0).all() or not spaced or best != int(np.argmin(crit)):
            nonconv += 1
    check("T0o the elastic net on twelve problems like P1's (28 columns, two of them the same, one without spread), at "
          "all 100 penalties: the optimality conditions hold (residual < 2e-10), empty at the first penalty, the twin "
          "columns share their weight, the corrected AIC equals its direct formula (1e-6) and its least value is chosen, "
          "a change of a column's scale or level changes nothing", nonconv == 0 and worst_on < 2e-10 and worst_off < 2e-10
          and twins < 1e-9 and crit_err < 1e-6 and scale_err < 1e-9,
          f"residual on {worst_on:.1e}, off {worst_off:.1e}, twins {twins:.1e}, AIC {crit_err:.1e}, rescaled "
          f"{scale_err:.1e}; (chosen penalty, slopes) {picks}")
    worst, n_prob = 0.0, 0
    for trial in range(20):                            # a direct minimiser: every pattern of signs, the best that fits
        p, n = 2 + trial % 4, 40
        X = rng.standard_normal((n, p)) @ (np.eye(p) + 0.9 * rng.standard_normal((p, p)))
        if trial % 5 == 0:
            X[:, -1] = X[:, 0]                         # twin columns here too
        y = X @ rng.standard_normal(p) * 0.03 + 0.1 * rng.standard_normal(n)
        y -= y.mean()
        Sx = (X - X.mean(axis=0)) / X.std(axis=0)
        G_, c = Sx.T @ Sx / n, Sx.T @ y / n
        lam = np.abs(c).max() / 0.5 * 1e-4 ** (np.arange(100) / 99)
        B, good = SG._enet_path(np.ascontiguousarray(G_), c, lam, 0.5, 1e-10)
        for i in range(0, 100, 9):
            l1 = l2 = 0.5 * lam[i]
            best = np.zeros(p)
            for sg in itertools.product((-1.0, 0.0, 1.0), repeat=p):
                A = np.nonzero(sg)[0]
                if not len(A):
                    continue
                x = np.zeros(p)
                x[A] = np.linalg.solve(G_[np.ix_(A, A)] + l2 * np.eye(len(A)), c[A] - l1 * np.array(sg)[A])
                if np.array_equal(np.sign(x), np.array(sg)) and \
                        _objective(G_, c, l1, l2, x) < _objective(G_, c, l1, l2, best):
                    best = x
            worst = max(worst, float(np.max(np.abs(best - B[i]))))
            n_prob += 1
    check("T0p the elastic net equals a direct minimiser (every pattern of signs tried) on small problems: 1e-9",
          worst < 1e-9, f"{n_prob} problems of 2 to 5 columns, largest difference {worst:.1e}")
    # the learning against a direct computation, with the elastic net's choice taken from the code under test
    N, J, K, M = 34, 28, 14, 26
    Z = rng.uniform(-0.5, 0.5, (N, J, K))
    Z[:, 25] = Z[:, 8]
    Z[:, 11] = 0.0                                     # an indicator nobody has a value for
    inp = np.ones((N, K), dtype=bool)
    inp[:, 13] = False
    inp[30, 2] = False
    ret = 0.05 * Z[np.maximum(np.arange(N) - 1, 0), 3] + 0.06 * rng.standard_normal((N, K))
    ret[0] = np.nan
    ret[1:][~inp[:-1]] = np.nan
    ret[20, 5] = np.nan                                # a return that is not known
    ok = SG.full_windows(inp, ret, M)
    sig, nsel, none, good = SG._learn_impl(Z, inp, ret, ok, M, 0, 0.5, 100, 1e-4, 1e-10)
    err = 0.0
    for n in np.nonzero(ok)[0]:
        s2 = PC.ref_learn(Z, inp, ret, int(n), M)
        err = max(err, float(np.nanmax(np.abs(sig[n] - s2))))
        err = max(err, 0.0 if np.array_equal(np.isfinite(sig[n]), inp[n]) else 1.0)
    first = int(np.nonzero(ok)[0][0])
    ret2 = ret.copy()
    ret2[29, 4:] = np.nan                              # a week with four returns: no decision may use it
    ok2 = SG.full_windows(inp, ret2, M)
    check("T0q the learning (steps 1 to 3) equals a direct computation by least squares and another elastic-net "
          "algorithm (1e-12), an indicator without values gives slope 0; the first decision is the one after 26 weeks; a "
          "week with fewer than 10 returns blocks every window that holds it", good and err < 1e-12 and first == M
          and not ok2[29:].any() and ok2[26:29].all(), f"{int(ok.sum())} decisions, largest difference {err:.1e}, "
          f"slopes above zero {nsel[ok].tolist()}")


def t0_world_and_runner():
    sT = G.synthetic_store("T", "same", 1)
    mem = G.membership(sT)
    sets = [tuple(G.band_members(mem, i)) for i in range(len(mem.months)) if mem.known[i] and G.band_members(mem, i)]
    ms_ = [pd.Timestamp(int(mem.months[i]), tz="UTC") for i in range(len(mem.months)) if mem.known[i]
           and G.band_members(mem, i)]
    late_in = [str(m.date()) for m, s in zip(ms_, sets) if G.SYN_LATE in s]
    gone_in = [str(m.date()) for m, s in zip(ms_, sets) if G.SYN_GONE in s]
    ctx = SG.context(sT)
    p = SG.params_for("P1", "default")
    wk = SG.weeks_of(ctx, p)
    X = SG.indicators(ctx["daily"], p)[:, wk["days"]]
    lack = (wk["inp"] & ~np.isfinite(X[11])).sum(axis=1)       # names in play without 200 days
    check("T0r made-up arena T: the span starts 2020-05-01, P1's 2020-11-02; the top30 changes from month to month (at "
          "least 10 distinct sets); the coin listed late enters only after its seasoning; the delisted coin is out "
          "after its end; some names lack 200 days at P1's first decisions",
          str(G.t_span_start(sT).date()) == "2020-05-01" and str(SG.p1_span_start(sT)) == "2020-11-02 00:00:00+00:00"
          and len(set(sets)) >= 10 and late_in and min(late_in) >= "2020-12-01"
          and (not gone_in or max(gone_in) <= "2021-09-01") and lack[:8].max() > 0,
          f"{len(set(sets))} distinct sets; late coin in from {min(late_in) if late_in else None}; delisted coin last "
          f"in {max(gone_in) if gone_in else None}; names without 200 days at the first eight decisions "
          f"{lack[:8].tolist()}")
    P, g, k = ctx["daily"][0], ctx["panel"].grid, ctx["panel"].col["C07USDT"]
    day = {d: bool(np.isfinite(P[g.get_loc(G.T(d + " 00:00")) // 24, k])) for d in
           ("2020-11-10", "2021-02-17", "2021-03-10", "2021-06-13", "2021-08-08", "2021-12-31")}
    at = {d: bool(ctx["panel"].usable[g.get_loc(G.T(d + " 23:00")), k]) for d in day}
    n8 = int(np.nonzero(wk["rows"] == g.get_loc(G.T("2021-08-08 23:00")))[0][0])
    n6 = int(np.nonzero(wk["rows"] == g.get_loc(G.T("2021-06-13 23:00")))[0][0])
    blank = not np.isfinite(X[:, n8, k]).any()
    check("T0s missing hours in a made-up archive: 3 in a day leave the day known, 6 or the 23:00 bar make it unknown; "
          "a coin without its bar at a decision is not in play there; one whose Sunday is unknown but whose 23:00 bar "
          "exists stays in play with no indicator known",
          day == {"2020-11-10": True, "2021-02-17": False, "2021-03-10": False, "2021-06-13": False,
                  "2021-08-08": False, "2021-12-31": False} and not wk["inp"][n6, k] and at["2021-08-08"]
          and wk["inp"][n8, k] and blank,
          f"{day}")
    orig = G.build_store

    def no_store(*a, **kw):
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
    check("T0t the runner refuses on the real plan before any row is read (section 12 empty or no plan)",
          msg.startswith("refused") and ("section 12" in msg or "does not exist" in msg), msg[:120])
    home = "C:" + "\\" + "Users" + "\\" + "someone" + "\\" + "lib" + "\\" + "y.py"
    sample = (f'File "{ROOT}' + '\\' + 'x.py", line 1\n  File "' + home + '", line 2\nError: /mnt/' + "Users"
              + '/abc/z q')
    s = R.scrub(sample)
    check("T0u the runner's traceback scrub leaves no absolute path and no home folder",
          ("Users" not in s) and (str(ROOT) not in s) and s.isascii() and "<root>" in s, s.replace("\n", " | "))
    nf = []
    for run in ("G1", "G2", "G3", "C-G1", "C-G2", "C-G3"):
        try:
            SG.build(sT, run)
        except SG.NotFiled:
            nf.append(run)
    check("T0v the empty slot G3 (and its control) raises NotFiled; G1, G2 and their controls are filed in arena T",
          nf == ["G3", "C-G3"] and SG.arena_of("G3") is None
          and all(SG.arena_of(x) == "T" for x in ("G1", "G2", "C-G1", "C-G2")), f"{nf}")


def t0_second_by_hand():
    """The second assistant's rules on hand-made arrays."""
    z = np.array([9.0, 0.0, 2.0, 2.1, 1.0, 0.0, -2.5, -1.0, 0.1, 3.0, 3.0, 3.0, 3.0, -4.0, -4.0, -4.0])
    close = np.column_stack([100.0 * np.exp(z), np.full(16, 50.0), np.full(16, 7.0)])
    close[0, 0] = 100.0                                # row 0 is the first formation hour (P = 0), rows 1 .. 15 trade
    play = np.ones((16, 3), dtype=bool)
    play[10, 1] = False                                # a leg out of play at row 10: closed there, open again at row 11
    legs = np.zeros((16, 3), dtype=np.int64)
    o, h = SG._pair_states_impl(close, play, 0, 1, 15, 0, 1, 1.0, 2.0, legs)
    want = [0, 0, 0, -1, -1, 0, 1, 1, 0, -1, 0, -1, -1, 0, 1, 0]       # row 13: from -1 past 0 to -4: closes only
    check("T0w a pair's states on a hand-made path: 2.0 does not open and 2.1 does, at 0 or across it closes (and does "
          "not open the other way in the same hour), a leg out of play closes and does not open, open again after it, "
          "flat in the last hour; the second leg the mirror of the first",
          legs[:, 0].tolist() == want and legs[:, 1].tolist() == [-x for x in want] and not legs[:, 2].any()
          and (o, h) == (5, sum(1 for x in want if x)), f"{legs[:, 0].tolist()}, {o} openings, {h} hours")
    rng = np.random.default_rng(8)
    c = 100.0 * np.exp(np.cumsum(rng.standard_normal((40, 5)) * 0.01, axis=0))
    c[:, 3] = c[:, 1] * 3.0                            # the same path at another price: distance 0 to column 1
    d = SG._distances_impl(c, 4, 30, np.array([0, 1, 2, 3, 4]))
    P = np.log(c[4:34] / c[4])
    direct = [float(((P[:, i] - P[:, j]) ** 2).sum()) for i, j in itertools.combinations(range(5), 2)]
    I, J = np.triu_indices(5, 1)
    at = {(int(a), int(b)): n for n, (a, b) in enumerate(zip(I, J))}
    gens = [np.random.default_rng(42) for _ in range(2)]
    a = [gens[0].choice(n, size=20, replace=False).tolist() for n in (45, 300, 406)]
    b = [gens[1].choice(n, size=20, replace=False).tolist() for n in (45, 300)]
    check("T0x the distances equal direct sums, pairs in lexicographic order, the same path at another price at distance "
          "0; one generator drawn in block order gives a block the same pairs whatever comes later",
          np.allclose(d, direct, rtol=1e-12) and list(zip(I.tolist(), J.tolist())) ==
          list(itertools.combinations(range(5), 2)) and d[at[1, 3]] < 1e-20 and np.isclose(d[at[0, 1]], d[at[0, 3]])
          and a[:2] == b,
          f"largest difference {np.max(np.abs(d - np.array(direct))):.1e}")
    x = np.array([100.0] * 6 + [110.0] * 5 + [90.0] * 7)
    X = np.column_stack([x, x, x, x, x])
    X[8, 3] = np.nan                                   # a missing day: no 5 known closes on days 8 .. 12
    on = np.ones((18, 5), dtype=bool)
    on[12, 1] = False                                  # out of play on day 12: dir and timer to 0
    on[:7, 2] = False                                  # in play from day 7: the crossing of day 6 is not seen
    on[6, 4] = False                                   # out of play on the crossing day itself: starts nothing
    dirs, up, down = SG._crossover_impl(X, on, 2, 4, 3)
    u, w = [0] * 6 + [1, 1, 1], [0, 0, -1, -1, -1]     # up on day 6, held after the closes of days 6 to 8; down on 11
    rest = [0] * 4
    ex = {0: u + w + rest, 1: u + [0, 0, -1, 0, 0] + rest, 2: [0] * 9 + w + rest, 3: [0] * 6 + [1, 1] + [0] * 10,
          4: [0] * 9 + w + rest}
    check("T0y the crossover on hand-made closes (averages of 2 and 4 days, 3 days held): long after the closes of the "
          "crossing day and of the next two, then nothing, short after the opposite crossing; a day out of play or "
          "without its known closes sets the coin back to nothing; a crossing on a day out of play starts nothing",
          all(dirs[:, i].astype(int).tolist() == v for i, v in ex.items()) and up[:, 0].nonzero()[0].tolist() == [6]
          and down[:, 0].nonzero()[0].tolist() == [11], f"{[dirs[:, i].astype(int).tolist() for i in range(5)]}")
    cor = {(r, lb): SG.params_for(r, lb) for r in ("G1", "C-G1", "G2", "C-G2") for lb in ("corner08", "corner12", "late")}
    check("T0z the corners as filed: G1 384 / 192 / 1.6 and 576 / 288 / 2.4 with 20 pairs, G2 2 / 20 / 4 and 2 / 30 / 6; "
          "the controls as their rules; the late copy at the defaults",
          all(cor[r, "corner08"] == {"L_form": 384, "L_trade": 192, "tau": 1.6, "K": 20}
              and cor[r, "corner12"] == {"L_form": 576, "L_trade": 288, "tau": 2.4, "K": 20}
              and cor[r, "late"] == {"L_form": 480, "L_trade": 240, "tau": 2.0, "K": 20} for r in ("G1", "C-G1"))
          and all(cor[r, "corner08"] == {"p": 2, "q": 20, "k": 4} and cor[r, "corner12"] == {"p": 2, "q": 30, "k": 6}
                  and cor[r, "late"] == {"p": 2, "q": 25, "k": 5} for r in ("G2", "C-G2")))
    got = {}
    for (kind, seed), h0 in WORLD_HASH.items():
        t, _ = G.synthetic_tables(kind, seed)
        h1 = hashlib.sha256()
        for k in sorted(t):
            h1.update("|".join(k).encode() + np.asarray(t[k].index.asi8).tobytes()
                      + np.ascontiguousarray(t[k].to_numpy(dtype=float)).tobytes())
        got[f"{kind}:{seed}"] = h1.hexdigest() == h0
    check("T0A the made-up worlds of version 1 are unchanged, bit for bit (two of them)", all(got.values()), f"{got}")


def t0_second_against_reference():
    res = {}
    for kind, seed, label in (("same", 121, "default"), ("pairs", 122, "corner08"), ("cross", 123, "corner12")):
        r = PC.ref_compare_second(G.synthetic_store("T", kind, seed), [(x, label) for x in ("G1", "C-G1", "G2", "C-G2")])
        res[f"{kind}:{seed} {label}"] = {k: (v["rows_differing"], v["rows_with_a_position"]) for k, v in r.items()
                                         if k != "pass"}
    check("T0B G1, C-G1, G2 and C-G2 equal a slow reference that reads the filed text hour by hour, on three worlds, for "
          "the defaults and both corners: no row differs by more than 1e-12",
          all(a == 0 and b > 10000 for x in res.values() for a, b in x.values()), f"(rows differing, rows held) {res}")
    tables, sym = G.synthetic_tables("same", 125)
    for j in range(1, 21, 2):                          # C01 and C02, C03 and C04, ...: one path, the second at twice the
        a, b = (tables[("klines", f"C{k:02d}USDT")] for k in (j, j + 1))       # price: their pairs with others tie
        for x in ("open", "high", "low", "close"):
            b[x] = 2.0 * a[x].to_numpy()
    st = G.build_store("T", reader=G.reader_of(tables), symbols_table=sym, strict=False)
    r = PC.ref_compare_second(st, [("G1", "default"), ("C-G1", "default")])
    det, tied = SG.build(st, "G1")[3], 0
    close = np.ascontiguousarray(det["close"])
    for b in det["blocks"]:
        form = slice(b["t0"], b["t0"] + 480)
        names = np.nonzero(det["play"][form].all(axis=0) & (close[form] > 0).all(axis=0))[0]
        d = SG._distances_impl(close, b["t0"], 480, names)
        d = np.sort(d[np.sqrt(d / 480) > 1e-12])
        tied += int(len(d) > b["K"] and d[b["K"] - 1] == d[b["K"]])
    res = {k: v["rows_differing"] for k, v in r.items() if k != "pass"}
    check("T0D a world whose first twenty coins come in twins (one path at two prices): in at least 20 blocks the 20th "
          "and 21st smallest distances are equal and the names decide; G1 and C-G1 (which never draws a twin pair) still "
          "equal the slow reference", tied >= 20 and not any(res.values()),
          f"{tied} of {len(det['blocks'])} blocks; {res}")
    st = G.synthetic_store("T", "same", 124)
    ok = []
    for run in ("G1", "C-G1", "G2", "C-G2"):
        for label in ("default", "late"):
            W, _, g, det = SG.build(st, run, label)
            lo = int(g.get_loc(G.DEV_START)) - 1
            r = int(np.nonzero((W != 0).any(axis=1))[0][500])
            k = int(np.nonzero(W[r])[0][0])
            V, U = W.copy(), W.copy()
            V[r, k] = 0.0                                      # one coin dropped for one hour
            U[r] = -W[r]                                       # one hour with every side turned
            ok.append((EV.hold_check(det, W, lo)["pass"], EV.hold_check(det, V, lo)["rows_differing"],
                       EV.hold_check(det, U, lo)["rows_differing"]))
    check("T0C the row-level checks of G1, G2 and their controls (default and late) agree with the books and catch one "
          "coin dropped for one hour and one hour with its sides turned", all(o == (True, 1, 1) for o in ok), f"{ok}")


# ---------------------------------------------------------------- T1 planted worlds
def t1_planted(run, kind, seed):
    st = G.synthetic_store("T", kind, seed)
    rh, _, det = read(st, run)
    rc, _, _ = read(st, SG.HYPS[run]["control"])
    fb, s4 = EV.first_bar(rh), EV.s4(rh, rc)
    INFO[f"T1 {kind}"] = {
        "world": f"{kind}:{seed}", "rule": run, "sharpe": r3(rh["cost"]["sharpe"]), "before": r3(rh["cost0"]["sharpe"]),
        "control": r3(rc["cost"]["sharpe"]), "control_before": r3(rc["cost0"]["sharpe"]), "floor": r3(rh["floor"]),
        "first_bar": fb["pass"], "S4": s4["margin"], "S4_before": s4["before_costs"]["margin"],
        "decisions_with_no_slope_above_zero": int(det["learn"]["none"].sum()) if "learn" in det else None}
    check(f"T1 {run} in the {kind} world: clears S2 and beats its control by 1.000 after AND before costs",
          fb["items"]["S2"]["pass"] and s4["pass"], INFO[f"T1 {kind}"])


# ---------------------------------------------------------------- T2 nothing planted
def t2_worlds(k: int):
    """The readings of every fifth world; the bands are judged in the merge over all twenty."""
    raw = []
    for seed in T2_SEEDS[k::T2_PARTS]:
        st = G.synthetic_store("T", "same", seed)
        for run in T2_RUNS:
            rd, W, det = read(st, run)
            c = rd["cost"]
            pan, sp = det["panel"], EV.span_of(st, run)
            s, e = int(pan.grid.get_loc(G.DEV_START)), int(pan.grid.get_loc(G.DEV_CUT))
            eng = dict(pan.engine(), index=pan.grid)
            d = EV.run_engine(UP.uweights(W), eng, s, e, EV.COST["T"]).daily_returns()
            d = d[d.index >= sp]
            years = len(d) / 365.0
            drag = c["turnover"] / years * EV.COST["T"] / (float(d.std(ddof=1)) * math.sqrt(365.0))
            row = {"seed": seed, "run": run, "before": rd["cost0"]["sharpe"], "after": c["sharpe"], "drag": drag,
                   "S2": EV.s2(rd)["pass"], "avg_net": c["avg_net"], "avg_gross": c["avg_gross"]}
            if "learn" in det:
                row.update({"decisions": int(det["decided"].sum()), "none": int(det["learn"]["none"].sum()),
                            "slopes": float(det["learn"]["n_selected"][det["decided"]].mean())})
            raw.append(row)
        print("   ", [(r["run"], r3(r["before"]), r3(r["after"]), r3(r["drag"])) for r in raw if r["seed"] == seed],
              flush=True)
    INFO[f"T2 raw {k + 1}"] = raw


def t2_judge(raw: list):
    INFO["T2"] = {}
    for run in T2_RUNS:
        x = [r for r in raw if r["run"] == run]
        b, a, d = (np.array([r[q] for r in x]) for q in ("before", "after", "drag"))
        INFO["T2"][run] = {"worlds": len(x), "mean_before": r3(b.mean()), "sd_before": r3(b.std(ddof=1)),
                           "mean_after": r3(a.mean()), "min_after": r3(a.min()), "max_after": r3(a.max()),
                           "mean_drag_from_turnover": r3(d.mean()), "S2_cleared": sum(bool(r["S2"]) for r in x),
                           "mean_avg_net": r3(np.mean([r["avg_net"] for r in x])),
                           "mean_avg_gross": r3(np.mean([r["avg_gross"] for r in x]))}
        if run == "P1":
            n, m = sum(r["decisions"] for r in x), sum(r["none"] for r in x)
            INFO["T2"][run].update({"decisions": n, "decisions_with_no_slope_above_zero": m, "share": r3(m / n),
                                    "mean_slopes_above_zero": r3(np.mean([r["slopes"] for r in x]))})
        if run in ("C-P2", "C-G2"):
            continue
        ok = (len(x) == 20 and abs(b.mean()) <= 0.5 and abs(a.mean() + d.mean()) <= 0.5
              and abs((b - a).mean() - d.mean()) <= 0.10)
        check(f"T2 {run}: 20 worlds with nothing planted: mean before costs within 0.5 of 0, mean after within 0.5 of "
              "minus the drag its turnover implies, the fall within 0.10 of that drag"
              + (", S2 in at most 2 of 20" if run in SG.HYPS else ""),
              ok and (run not in SG.HYPS or INFO["T2"][run]["S2_cleared"] <= 2), INFO["T2"][run])


# ---------------------------------------------------------------- T3 truncation and leaks
def few_random(g, W, n_random=None, rows=None):
    return REG_CUTS(g, W, 20, rows)


def t3_honest(run, label, i, n):
    st = G.synthetic_store("T", "same", 31)
    W, syms, g, det = SG.build(st, run, label)
    tc = few_random(g, W, rows=EV.decision_rows(det))
    t1 = time.time()
    tt = EV.truncation_test(lambda s: SG.build(s, run, label)[:3], st, W, syms, g, tc["cuts"][i::n])
    hc = EV.hold_check(det, W, int(g.get_loc(G.DEV_START)) - 1)
    check(f"T3 honest {run} {label} ({i + 1} of {n}): truncation test and hold check pass", tt["pass"] and hc["pass"],
          f"{tt['cuts']} of {len(tc['cuts'])} cuts ({tc['monthly']} monthly and month-end, {tc['random']} random, "
          f"{tc['entries']} entries, {tc['decisions']} decisions), {hc['rows_checked']} rows held, "
          f"{round(time.time() - t1, 1)} s")


def t3_leaks(which: str):
    st = G.synthetic_store("T", "same", 31)

    def caught(name, run, every, where=None, **kw):
        W, syms, g, det = SG.build(st, run, **kw)
        rows = det["rows"][det["decided"]] if "decided" in det else det["rows"]
        if where is not None:
            first = np.array([b["t0"] + det["params"]["L_form"] for b in det["blocks"]])
            rows = first if where == "first hours" else np.sort(np.random.default_rng([20261223, 13, 31]).choice(
                np.arange(first[0], len(W)), size=25, replace=False))
        rows = rows[::every]
        tt = EV.truncation_test(lambda s: SG.build(s, run, **kw)[:3], st, W, syms, g, [int(x) for x in rows])
        check(f"T3 leak: {name} is caught", not tt["pass"] and tt["differing"] >= 0.5 * tt["cuts"],
              f"{tt['differing']} of {tt['cuts']} cuts differ; first {tt['first_differing']}")
    if which == "leak_P1":
        caught("P1 with every price and volume read one row ahead", "P1", 4, leak=1)
        caught("P1 learning from the running week", "P1", 4, lead=1)
        return
    if which == "leak_others":
        caught("C-P1 with every price read one row ahead", "C-P1", 4, leak=1)
        caught("P2 with every price read one row ahead", "P2", 1, leak=1)
        return
    if which == "leak_second":
        caught("G1 with every price read one row ahead", "G1", 3, "first hours", leak=1)
        caught("G1 with its pairs chosen by the trading hours to come", "G1", 1, "random hours", lead=1)
        caught("G2 with every price read one row ahead", "G2", 5, leak=1)
        draw = SG.PAIRS_SEED

        def by_the_end(s):                             # C-G1 drawn by a seed that knows where the data end
            SG.PAIRS_SEED = int(s.end.value // G.HOUR_NS)
            try:
                return SG.build(s, "C-G1")
            finally:
                SG.PAIRS_SEED = draw
        W, syms, g, det = by_the_end(st)
        tt = EV.truncation_test(lambda s: by_the_end(s)[:3], st, W, syms, g, [int(x) for x in det["rows"][1::5]])
        check("T3 leak: C-G1 with draws that depend on where the data end is caught",
              not tt["pass"] and tt["differing"] >= 0.5 * tt["cuts"], f"{tt['differing']} of {tt['cuts']} cuts differ")
        return
    orig = G.arena_masks

    def early(store, pan, mem=None):
        ms = orig(store, pan, mem)
        out = dict(ms)
        for k in ("alts", "alive", "inplay"):
            a = np.zeros_like(ms[k])
            a[:-720] = ms[k][720:]
            out[k] = a
        return out
    G.arena_masks = early
    try:
        caught("P1 with the in-play mask a month early (membership look-ahead)", "P1", 5)
        caught("P2 with the in-play mask a month early", "P2", 1)
        caught("G1 with the in-play mask a month early", "G1", 6)
        caught("G2 with the in-play mask a month early", "G2", 5)
    finally:
        G.arena_masks = orig


# ---------------------------------------------------------------- T4 alignment
def t4_learning():
    rows = []
    for seed in range(141, 146):
        st = G.synthetic_store("T", "flip", seed)
        a, _, _ = read(st, "P1")
        b, _, _ = read(st, "P1", lead=1)
        rows.append({"seed": seed, "right": r3(a["cost"]["sharpe"]), "right_before": r3(a["cost0"]["sharpe"]),
                     "running_week": r3(b["cost"]["sharpe"]), "S2_right": EV.s2(a)["pass"],
                     "S2_wrong": EV.s2(b)["pass"]})
    INFO["T4 learning"] = rows
    m = float(np.mean([r["right_before"] for r in rows]))
    check("T4 five flip worlds (what six indicators do changes sign at random every week): the copy of P1 that learns "
          "from the RUNNING week clears S2 in at least 4 of 5, the correct P1 in at most 1 of 5 and its mean before "
          "costs is within 1.2 of 0", sum(r["S2_wrong"] for r in rows) >= 4 and sum(r["S2_right"] for r in rows) <= 1
          and abs(m) <= 1.2, f"mean before costs {m:.3f}; {rows}")


def end_rank_copy(st) -> tuple:
    """P1 with every week's return paired with the ranks at the week's END: the study's own learner, one decision at a
    time, on ranks moved by one decision inside the learning window only (the forecast reads today's ranks)."""
    p, ctx = SG.params_for("P1", "default"), SG.context(st)
    wk, M = SG.weeks_of(ctx, p), int(p["M"])
    X = np.ascontiguousarray(np.moveaxis(SG.indicators(ctx["daily"], p)[:, wk["days"]], 0, 1))
    Z = SG._ranks_impl(X, np.ascontiguousarray(wk["inp"]))
    tg = np.zeros((len(wk["rows"]), len(ctx["symbols"])))
    for n in np.nonzero(wk["ok"])[0]:
        Zn, one = Z.copy(), np.zeros(len(tg), dtype=bool)
        Zn[n - M:n] = Z[n - M + 1:n + 1]
        one[n] = True
        sig = SG._learn_impl(Zn, np.ascontiguousarray(wk["inp"]), np.ascontiguousarray(wk["ret"]), one, M, 0,
                             SG.ENET_ALPHA, SG.ENET_N, SG.ENET_RATIO, SG.ENET_TOL)[0]
        tg[n] = SG.fifths(sig[n], float(p["share"]))
    return SG.hold(UP.uweights(tg), wk["rows"], SG.HOLD_TO_NEXT, ctx["inplay"], False), ctx["panel"]


def t4_ranks():
    rows = []
    for seed in (181, 182, 183):
        st = G.synthetic_store("T", "turned", seed)
        a, _, _ = read(st, "P1")
        W, pan = end_rank_copy(st)
        b = EV.reading(W, pan, "T", EV.span_of(st, "P1"))
        rows.append({"seed": seed, "right": r3(a["cost"]["sharpe"]), "ranks_at_the_end": r3(b["cost"]["sharpe"]),
                     "S2_right": EV.s2(a)["pass"]})
    INFO["T4 ranks"] = rows
    check("T4 three turned worlds: the copy of P1 whose learning pairs a week's return with the ranks at the week's END "
          "(it describes the past week) loses in all three, the correct P1 clears S2 in all three",
          all(r["ranks_at_the_end"] < 0 and r["S2_right"] for r in rows), f"{rows}")


def t4_hold():
    rows = {"P2": [], "C-P1": []}
    for seed in range(151, 156):
        st = G.synthetic_store("T", "same", seed)
        for run in rows:
            a, _, det = read(st, run)
            b = EV.reading(early_copy(det), det["panel"], "T", EV.span_of(st, run))
            rows[run].append({"seed": seed, "right": r3(a["cost"]["sharpe"]),
                              "one_decision_early": r3(b["cost"]["sharpe"]),
                              "S2_right": EV.s2(a)["pass"], "S2_wrong": EV.s2(b)["pass"]})
    INFO["T4 hold"] = rows
    for run, x in rows.items():
        check(f"T4 five worlds with nothing planted: {run} held one decision EARLY (over the time its signal measured) "
              "clears S2 in at least 4 of 5, the correct book in at most 1 of 5",
              sum(r["S2_wrong"] for r in x) >= 4 and sum(r["S2_right"] for r in x) <= 1, f"{x}")


def t4_second():
    rows = {"G1": [], "G2": []}
    for seed in range(156, 161):
        st = G.synthetic_store("T", "same", seed)
        for run in rows:
            a, W, det = read(st, run)
            if run == "G1":
                b, _, _ = read(st, run, lead=1)
            else:
                E = np.zeros_like(W)
                E[:-24] = W[24:]                       # the holding of a daily close held during the day it closes
                b = EV.reading(np.where(det["play"], E, 0.0), det["panel"], "T", EV.span_of(st, run))
            rows[run].append({"seed": seed, "right": r3(a["cost"]["sharpe"]), "wrong": r3(b["cost"]["sharpe"]),
                              "S2_right": EV.s2(a)["pass"], "S2_wrong": EV.s2(b)["pass"]})
    INFO["T4 second"] = rows
    for run, what in (("G1", "with its pairs chosen by their distance over the TRADING hours to come"),
                      ("G2", "held one day EARLY (during the day whose close it reads)")):
        x = rows[run]
        check(f"T4 five worlds with nothing planted: {run} {what} clears S2 in at least 4 of 5, the correct book in at "
              "most 1 of 5", sum(r["S2_wrong"] for r in x) >= 4 and sum(r["S2_right"] for r in x) <= 1, f"{x}")


def t5_second():
    for run, kind, seeds, what in (("G1", "apart", (164, 165, 166), "a gap between two coins goes on opening"),
                                   ("G2", "fall", (167, 168, 169), "a coin gives a crossing back within the week")):
        res = {}
        for seed in seeds:
            rd, _, _ = read(G.synthetic_store("T", kind, seed), run)
            res[seed] = r3(rd["cost"]["sharpe"])
        m = float(np.mean(list(res.values())))
        INFO[f"T5 {kind}"] = res
        check(f"T5 {run} where {what}: below 0 in each of three worlds, mean at most -1.0",
              all(v < 0 for v in res.values()) and m <= -1.0, f"{res}, mean {m:.3f}")


# ---------------------------------------------------------------- T5 reversing months; one wild coin
def t5_p2():
    res = {}
    for seed in (161, 162, 163):
        rd, _, _ = read(G.synthetic_store("T", "revert", seed), "P2")
        res[seed] = r3(rd["cost"]["sharpe"])
    m = float(np.mean(list(res.values())))
    INFO["T5 revert"] = res
    check("T5 P2 where a month's move is half undone in the month after: below 0 in each of three worlds, mean at most "
          "-1.0", all(v < 0 for v in res.values()) and m <= -1.0, f"{res}, mean {m:.3f}")
    st = G.synthetic_store("T", "wild", 171)
    _, syms, _, det = SG.build(st, "P2")
    r = SG.daily_returns(SG.context(st, closes_only=True)["daily"][0])
    k = syms.index(G.WILD)
    own, equal, S_ = [], [], []
    for n in range(len(det["rows"]) - 1):
        tg = det["targets"][n]
        if tg[k] == 0:
            continue
        held = np.nonzero(tg)[0]
        d0, d1 = det["rows"][n] // 24 + 1, det["rows"][n + 1] // 24 + 1
        sd = np.array([np.nanstd(r[d0:d1, j]) for j in held])
        i = int(np.nonzero(held == k)[0][0])
        x = np.abs(tg[held]) * sd
        own.append(x[i] / x.sum())
        equal.append(sd[i] / sd.sum())
        S_.append(len(held))
    a, b, s = float(np.mean(own)), float(np.mean(equal)), float(np.mean(S_))
    INFO["T5 wild"] = {"months": len(own), "names": r3(s), "share_of_risk": round(a, 4), "share_times_names": r3(a * s),
                       "share_at_equal_notional": r3(b)}
    check("T5 one coin with ten times the volatility: its mean share of the P2 book's risk lies between 0.5 / S and 2 / "
          "S, where equal notional amounts would give it more than 0.2",
          0.5 / s <= a <= 2.0 / s and b > 0.2 and len(own) >= 20,
          INFO["T5 wild"])


# ---------------------------------------------------------------- T6 the screen's functions (as g12)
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
    check("T6a floors: 912 days 1.500, 791 days 1.611, 606 days 1.840",
          round(EV.floor_for(912), 3) == 1.5 and round(EV.floor_for(791), 3) == 1.611
          and round(EV.floor_for(606), 3) == 1.84 and EV.span_days("2020-11-02") == 606
          and EV.span_days("2020-05-01") == 791)
    a, b, c, d = (EV.part_plan(x) for x in ("2020-01-01", "2020-05-01", "2020-11-02", "2022-03-01"))
    check("T6b parts: DEV 366/365/181; from 2020-05-01 245/365/181; from 2020-11-02 (P1) the 60-day 2020 joined to "
          "2021 (425) and 181; from 2022-03-01 one part of 122 days",
          a == [("2020", 366), ("2021", 365), ("2022", 181)] and b == [("2020", 245), ("2021", 365), ("2022", 181)]
          and c == [("2020+2021", 425), ("2022", 181)] and d == [("2022", 122)], f"{c} {d}")
    idx = pd.date_range("2020-11-02", "2022-06-30", freq="D", tz="UTC")
    x = pd.Series(np.random.default_rng(5).normal(0.001, 0.01, len(idx)), index=idx)
    pr = EV.parts_of(x, "2020-11-02")
    check("T6c parts_of: the joined part's Sharpe is the kernel's Sharpe of its days",
          pr[0]["part"] == "2020+2021" and abs(pr[0]["sharpe"] - S.sharpe(x[x.index.year <= 2021])) < 1e-12
          and pr[0]["n_days"] == 425)
    check("T6d S0: 20 direction changes pass, 19 fail; a liquidation fails",
          EV.s0(mk_rd(dc=20))["pass"] and not EV.s0(mk_rd(dc=19))["pass"] and not EV.s0(mk_rd(liq=True))["pass"])
    check("T6e S1: avg net 0.2004 (0.200) passes, 0.2006 (0.201) fails, -0.2 passes",
          EV.s1(mk_rd(net=0.2004))["pass"] and not EV.s1(mk_rd(net=0.2006))["pass"] and EV.s1(mk_rd(net=-0.2))["pass"])
    check("T6f S2: a Sharpe equal to the floor at three decimals passes, 0.001 under fails (also at P1's 1.840)",
          EV.s2(mk_rd(sharpe=1.5))["pass"] and EV.s2(mk_rd(sharpe=1.4996))["pass"]
          and not EV.s2(mk_rd(sharpe=1.4994))["pass"] and EV.s2(mk_rd(sharpe=1.84, span="2020-11-02"))["pass"]
          and not EV.s2(mk_rd(sharpe=1.839, span="2020-11-02"))["pass"])
    rd_missing, rd_short = mk_rd(), mk_rd()
    rd_missing["cost"]["parts"] = rd_missing["cost"]["parts"][:2]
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
          not EV.s5(mk_rd(sharpe=2.0), mk_rd(sharpe=1.0))["pass"]
          and EV.s5(mk_rd(sharpe=2.0), mk_rd(sharpe=0.999))["pass"])
    check("T6k S6: twice the costs at 0.000 fails, 0.001 passes; a corner at -0.001 fails, 0.001 passes",
          not EV.s6_cost2x(mk_rd(s2x=0.0004))["pass"] and EV.s6_cost2x(mk_rd(s2x=0.001))["pass"]
          and not EV.s6_corner(mk_rd(sharpe=-0.001))["pass"] and EV.s6_corner(mk_rd(sharpe=0.001))["pass"])
    W = np.zeros((10, 2))
    W[2:4, 0], W[4:6, 0], W[6, 1], W[7:9, 1] = 0.5, -0.5, 0.005, -0.3
    check("T6l direction changes: the kernel's count (entries, exits, flips) and the strict flips",
          EV.strict_flips(W, 1, 9) == 1 and PL.direction_changes(W, 1, 9) == 5)
    g = G.grid()
    rows = SG.week_rows(g, g + G.HOUR >= G.T("2020-05-01"), 7)
    tc = EV.truncation_cuts(g, np.zeros((len(g), 1)), 5, rows)
    late = EV.decision_rows({"rows": rows, "late_lag": 720})
    me = EV.month_end_hours(g)
    check("T6m the truncation cuts include 22:00 and 23:00 UTC of the last day of every DEV month (30 months: 60 rows) "
          "and every decision row of the evaluated book; a late copy's decisions count 720 rows later",
          len(me) == 60 and sorted(set(g[me].hour)) == [22, 23] and set(me) <= set(tc["cuts"])
          and {int(x) for x in rows} <= set(tc["cuts"]) and tc["decisions"] == 113 and late[0] == rows[0] + 720,
          f"{len(me)} rows, {tc['decisions']} decisions")


# ---------------------------------------------------------------- runner plans for tests (as g12)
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
        h = hashlib.sha256((HERE / name).read_bytes()).hexdigest() if files is None or name not in files else \
            files[name]
        lines.append(("old_" if decoy and name == "g13_eval.py" else "") + f"{name} {h}")
    lines.append(f"kernel_combined {kc}")
    lines += ["", "## 13. Questions", ""]
    p = dirp / "PLAN.md"
    p.write_text("\n".join(lines) + "\n", encoding="ascii", newline="\n")
    for f in ("g13_run_log.jsonl", "g13_summary.json"):
        if (dirp / f).exists():
            (dirp / f).unlink()
    return R.plan_sha256(p)


def strip_times(rows: list) -> list:
    return [{k: v for k, v in r.items() if k not in R.TIME_FIELDS} for r in rows]


# ---------------------------------------------------------------- T7 determinism
def t7_determinism():
    def few_cuts(g, W, n_random=EV.TRUNC_RANDOM, rows=None):
        c = REG_CUTS(g, W, 0, rows)
        return dict(c, cuts=c["cuts"][-12:])
    EV.truncation_cuts = few_cuts
    try:
        logs = []
        for i in (1, 2):
            d = BUILD / f"t7_run{i}"
            h = test_plan(d)
            R.main(["--plan-sha256", h, "--all", "--test-world", "combo:71", "--test-dir", str(d), "--quiet"])
            logs.append(strip_times(R.read_log(d / "g13_run_log.jsonl")))
    finally:
        EV.truncation_cuts = REG_CUTS
    same = json.dumps(logs[0], sort_keys=True) == json.dumps(logs[1], sort_keys=True)
    seq = [(r["run"], r["label"], r["status"]) for r in logs[0]]
    check("T7 determinism: two runs of the runner on one made-up world with P1's mechanism planted give identical logs "
          "(time fields aside); G3 is logged not_filed; the follow-ups run in their order",
          same and seq[:5] == [(x, "default", "ok") for x in ("P1", "P2", "G1", "G2")] + [("G3", "default", "not_filed")]
          and all(s[2] in ("ok", "not_filed") for s in seq), f"{seq}")


# ---------------------------------------------------------------- T8 the gate and the order (as g12, five hypotheses)
def hrow(run, label="default", sharpe=2.0, fb=True, s2x=1.0, status="ok", s0=None):
    r = {"run": run, "label": label, "status": status}
    if status == "ok":
        r["reading"] = mk_rd(sharpe=sharpe, s2x=s2x, s0=sharpe if s0 is None else s0)
        if run in SG.HYPS and label == "default":
            r["first_bar"] = {"pass": fb, "first_failed": None if fb else "S2"}
    return r


def nf():
    """The rest of the first readings where P1 and P2 are looked at: G1 and G2 under the first bar, G3 not filed."""
    return [hrow("G1", fb=False, sharpe=0.1), hrow("G2", fb=False, sharpe=0.1),
            {"run": "G3", "label": "default", "status": "not_filed"}]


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
    hf = test_plan(d, files={"g13_eval.py": "0" * 64})
    check("T8h a changed file (its line does not match) is refused", refused(lambda: R.plan_gate(hf, d / "PLAN.md")))
    hd = test_plan(d, decoy=True)
    check("T8i a decoy line old_g13_eval.py <sha256> does not count", refused(lambda: R.plan_gate(hd, d / "PLAN.md")))
    h = test_plan(d)
    log = d / "g13_run_log.jsonl"
    R.append(log, hrow("P1"), h)
    R.append(log, hrow("P2", fb=False, sharpe=0.5), h)
    n = R.verify_chain(log, h)
    txt = log.read_text(encoding="ascii").split("\n")
    row1 = json.loads(txt[1])
    row1["prev_sha256"] = "0" * 64
    txt[1] = json.dumps(row1, sort_keys=True)
    log.write_text("\n".join(txt), encoding="ascii", newline="\n")
    check("T8j the chain verifies, and a broken chain is refused", n == 2 and refused(lambda: R.verify_chain(log, h)))
    rows = [hrow("P1", sharpe=2.0), hrow("P2", sharpe=2.5)] + nf()
    seq = []
    script = {("C-P2", "default"): 1.0, ("P2", "late"): 0.5, ("P2", "corner08"): -0.1, ("C-P1", "default"): 0.5,
              ("P1", "late"): 0.2, ("P1", "corner08"): 0.3, ("P1", "corner12"): 0.4}
    while R.next_expected(rows) is not None:
        nxt = R.next_expected(rows)
        seq.append(nxt)
        rows.append(hrow(nxt[0], nxt[1], sharpe=script[nxt]))
    want = [("C-P2", "default"), ("P2", "late"), ("P2", "corner08"), ("C-P1", "default"), ("P1", "late"),
            ("P1", "corner08"), ("P1", "corner12")]
    summ = R.summary(rows)
    check("T8k the follow-ups go in descending order of Sharpe (P2 2.5, P1 2.0), each stopping at its first failed "
          "item; not_filed rows do not count", seq == want and summ["cleared_S0_S6"] == ["P1"]
          and summ["outcome"] == "PASS" and summ["evaluations"] == 11
          and R.ORDER == ("P1", "P2", "G1", "G2", "G3"), f"{seq}")
    r4 = [hrow("P1", sharpe=2.0, s0=2.0), hrow("P2", fb=False)] + nf() + [hrow("C-P1", sharpe=0.9, s0=1.2)]
    check("T8l S4 binds before costs too in the order: a control 1.1 below after costs but only 0.8 below before costs "
          "ends the hypothesis", R.next_expected(r4) is None and R.summary(r4)["outcome"] == "CLOSED")
    rows2 = [hrow("P1", sharpe=2.0, s2x=-0.1), hrow("P2", fb=False)] + nf() + \
        [hrow("C-P1", sharpe=0.5, s0=0.5), hrow("P1", "late", sharpe=0.1)]
    check("T8m twice the costs at or below 0 ends a hypothesis before its corners (no evaluation)",
          R.next_expected(rows2) is None and R.summary(rows2)["outcome"] == "CLOSED")
    five = [hrow(x, sharpe=s) for x, s in zip(R.ORDER, (3.0, 2.8, 2.6, 2.4, 2.2))]   # the slots as if filed

    def scripted(nxt, c12_p1):
        if nxt[0].startswith("C-"):
            return 0.5
        return {"late": 0.1, "corner08": 0.3}.get(nxt[1], 0.4 if (c12_p1 and nxt[0] == "P1") else -0.2)
    outs = []
    for c12 in (False, True):
        rws, seq5 = list(five), []
        while R.next_expected(rws) is not None and R.n_evaluations(rws) < R.CAP:
            nxt = R.next_expected(rws)
            seq5.append(nxt)
            rws.append(hrow(nxt[0], nxt[1], sharpe=scripted(nxt, c12)))
        try:
            R.budget_check(rws, *R.next_expected(rws))
            cap_ref = False
        except R.Refused as e:
            cap_ref = "cap" in str(e)
        outs.append((seq5, R.summary(rws), cap_ref))
    want5 = [("C-P1", "default"), ("P1", "late"), ("P1", "corner08"), ("P1", "corner12"), ("C-P2", "default"),
             ("P2", "late"), ("P2", "corner08"), ("P2", "corner12"), ("C-G1", "default")]
    check("T8n five hypotheses through the first bar: two are followed in full, the third's control is the 14th "
          "evaluation, the 15th is refused; nothing cleared -> UNRESOLVED_BUDGET; P1 cleared -> PASS",
          outs[0][0] == want5 and outs[0][1]["outcome"] == "UNRESOLVED_BUDGET" and outs[0][1]["evaluations"] == 14
          and outs[0][2] and outs[1][1]["outcome"] == "PASS" and outs[1][1]["cleared_S0_S6"] == ["P1"],
          f"{outs[0][0]}; next due {outs[0][1]['next_due']}")
    closed = [hrow("P1", fb=False), hrow("P2", fb=False)] + nf()
    fault = closed[:1] + [{"run": "P2", "label": "default", "status": "void"}] + closed[2:]
    four = [hrow(x, sharpe=v) for x, v in zip(("P1", "P2", "G1", "G2"), (2.0, 2.2, 2.6, 2.4))] + nf()[2:]
    seq4 = []
    while R.next_expected(four) is not None and R.n_evaluations(four) < R.CAP:
        nxt = R.next_expected(four)
        seq4.append(nxt)
        four.append(hrow(nxt[0], nxt[1], sharpe=scripted(nxt, False)))
    check("T8r four rules through the first bar with G3 not filed: G1 (2.6) and G2 (2.4) are followed in full, P2 (2.2) "
          "to its late copy at the 14th evaluation",
          seq4 == [("C-G1", "default"), ("G1", "late"), ("G1", "corner08"), ("G1", "corner12"), ("C-G2", "default"),
                   ("G2", "late"), ("G2", "corner08"), ("G2", "corner12"), ("C-P2", "default"), ("P2", "late")]
          and R.summary(four)["outcome"] == "UNRESOLVED_BUDGET" and R.summary(four)["evaluations"] == 14, f"{seq4}")
    ffollow = [hrow("P1", sharpe=2.0)] + closed[1:] + [{"run": "C-P1", "label": "default", "status": "fault"}]
    both = [hrow("P1", sharpe=3.0), {"run": "P2", "label": "default", "status": "fault"}] + nf() + \
        [hrow("C-P1", sharpe=0.5), hrow("P1", "late", sharpe=0.1), hrow("P1", "corner08", sharpe=0.5),
         hrow("P1", "corner12", sharpe=0.5)]
    check("T8o the four outcomes: CLOSED; UNRESOLVED_FAULT (a default void; a control fault; and a fault BESIDE a "
          "hypothesis that clears S0 to S6); UNRESOLVED_BUDGET; PASS",
          R.summary(closed)["outcome"] == "CLOSED" and R.summary(fault)["outcome"] == "UNRESOLVED_FAULT"
          and R.summary(ffollow)["outcome"] == "UNRESOLVED_FAULT" and R.next_expected(ffollow) is None
          and R.summary(both)["outcome"] == "UNRESOLVED_FAULT" and R.summary(both)["cleared_S0_S6"] == ["P1"]
          and outs[0][1]["outcome"] == "UNRESOLVED_BUDGET" and R.summary(rows)["outcome"] == "PASS")
    check("T8p out of order and a repeat are refused",
          refused(lambda: R.budget_check(closed[:2], "G1", "late"))
          and refused(lambda: R.budget_check(closed[:1], "P1", "default"))
          and refused(lambda: R.budget_check(closed[:1], "G1", "default")))
    # the registered first days: outside the test switch a span that starts on another day is a fault, for P1 and for P2
    st = G.synthetic_store("T", "same", 1)
    d3 = BUILD / "t8_span"
    h3 = test_plan(d3)
    msgs = []
    for name, orig in (("p1_span_start", SG.p1_span_start), ("t_span_start", G.t_span_start)):
        mod = SG if name == "p1_span_start" else G
        setattr(mod, name, lambda s, *a, _o=orig: _o(s, *a) + pd.Timedelta(days=7))
        try:
            mode = {"test": False, "plan": d3 / "PLAN.md", "log": d3 / "g13_run_log.jsonl",
                    "summary": d3 / "g13_summary.json", "world": None, "stores": {"T": st}}
            row = R.step(mode, h3)
        finally:
            setattr(mod, name, orig)
        msgs.append((row["run"], row["status"], row.get("traceback", "").strip().splitlines()[-1][:110]))
    check("T8q the runner registers P1's and arena T's first days: another day is a fault, not a reading",
          [m[:2] for m in msgs] == [("P1", "fault"), ("P2", "fault")] and R.P1_SPAN_START_REAL in msgs[0][2]
          and R.T_SPAN_START_REAL in msgs[1][2] and str(SG.p1_span_start(st)) == R.P1_SPAN_START_REAL
          and str(G.t_span_start(st)) == R.T_SPAN_START_REAL, f"{msgs}")


# ---------------------------------------------------------------- T9 end to end
def t9_end_to_end(world: str, planted: str):
    d2 = BUILD / f"t9_{world.replace(':', '_')}"
    h2 = test_plan(d2)
    t0 = time.time()
    try:
        R.main(["--plan-sha256", h2, "--all", "--test-world", world, "--test-dir", str(d2), "--quiet"])
        out_ref = None
    except R.Refused as e:
        out_ref = str(e)
    secs = time.time() - t0
    lg = R.read_log(d2 / "g13_run_log.jsonl")
    summ = json.loads((d2 / "g13_summary.json").read_text(encoding="ascii"))
    order_ok = all(R.next_expected(lg[:i]) == (r["run"], r["label"]) for i, r in enumerate(lg))
    INFO[f"T9 {world}"] = {"rows": [[r["run"], r["label"], r["status"],
                            r3((r.get("reading") or {}).get("cost", {}).get("sharpe")),
                            (r.get("truncation") or {}).get("cuts"), r.get("seconds")] for r in lg],
                  "outcome": summ["outcome"], "cleared": summ["cleared_S0_S6"], "seconds_total": round(secs, 1),
                  "refusal": out_ref}
    check(f"T9 end to end on the made-up world {world} ({planted}'s mechanism planted): every row is the one the order "
          "names, at most 14 evaluations, the chain verifies, the truncation test in its registered form, an outcome is "
          "given",
          order_ok and R.n_evaluations(lg) <= 14 and summ["chain_verified"] and summ["outcome"] in ("PASS", "CLOSED")
          and all((r.get("truncation") or {}).get("random") in (None, REG_RANDOM) for r in lg)
          and all(r["status"] in ("ok", "not_filed") for r in lg) and out_ref is None,
          f"{summ['outcome']}, {R.n_evaluations(lg)} evaluations, {round(secs, 1)} s; {INFO[f'T9 {world}']['rows']}")


# ---------------------------------------------------------------- the parts and the merge
def parts() -> dict:
    p = {"T0_loader_and_rows": t0_loader_and_rows, "T0_formulas": t0_formulas, "T0_elastic_net": t0_elastic_net,
         "T0_world_and_runner": t0_world_and_runner, "T0_second_by_hand": t0_second_by_hand,
         "T0_second_against_reference": t0_second_against_reference,
         "T1_combo": lambda: t1_planted("P1", "combo", 111), "T1_turned": lambda: t1_planted("P1", "turned", 112),
         "T1_trend": lambda: t1_planted("P2", "trend", 113), "T1_pairs": lambda: t1_planted("G1", "pairs", 114),
         "T1_cross": lambda: t1_planted("G2", "cross", 115)}
    for k in range(T2_PARTS):
        p[f"T2_{k + 1}"] = lambda k=k: t2_worlds(k)
    for run, label, n in HONEST:
        for i in range(n):
            p[f"T3_{run}_{label}_{i + 1}"] = lambda r=run, lb=label, i=i, n=n: t3_honest(r, lb, i, n)
    for w in ("leak_P1", "leak_others", "leak_mask", "leak_second"):
        p[f"T3_{w}"] = lambda w=w: t3_leaks(w)
    p.update({"T4_learning": t4_learning, "T4_hold": t4_hold, "T4_ranks": t4_ranks, "T4_second": t4_second, "T5": t5_p2,
              "T5_second": t5_second, "T6": t6_screen, "T7": t7_determinism, "T8": t8_gate_order,
              "T9": lambda: t9_end_to_end("trend:3", "P2"), "T9_pairs": lambda: t9_end_to_end("pairs:3", "G1")})
    return p


def stamp() -> dict:
    return {"files_sha256": EV.study_hashes(), "versions": EV.versions(), "at": EV.now_utc()}


def run_part(name: str) -> int:
    m = EV.memory_kb()
    if not EV.memory_ok(m, light=True):
        print(f"STOP: under the light-step memory floor ({m})")
        return 2
    t0 = time.time()
    try:
        parts()[name]()
    except Exception:                                 # a test that raises is a failed test, reported (paths scrubbed)
        import traceback
        check(f"{name} raised", False, R.scrub(traceback.format_exc())[-1200:])
    out = {"part": name, "checks": RESULTS, "info": INFO, "seconds": round(time.time() - t0, 1), **stamp()}
    (BUILD / f"syn_{name}.json").write_text(json.dumps(out, sort_keys=True) + "\n", encoding="ascii", newline="\n")
    n = sum(1 for r in RESULTS if r["pass"])
    print(f"{name}: {n} of {len(RESULTS)} checks pass in {out['seconds']} s", flush=True)
    return 0 if n == len(RESULTS) else 1


def merge() -> int:
    now, got = stamp(), {}
    for name in parts():
        f = BUILD / f"syn_{name}.json"
        if not f.exists():
            print(f"refused: part {name} is missing")
            return 2
        d = json.loads(f.read_text(encoding="ascii"))
        if any(d["files_sha256"][k] != now["files_sha256"][k] for k in now["files_sha256"] if k != "README.md"):
            print(f"refused: part {name} was made by other files")
            return 2
        got[name] = d
    raw = [r for k in range(T2_PARTS) for r in got[f"T2_{k + 1}"]["info"][f"T2 raw {k + 1}"]]
    checks, info = [], {}
    for name, d in got.items():
        if name == f"T2_{T2_PARTS}":
            t2_judge(raw)
            checks += RESULTS
            info.update(INFO)
        checks += d["checks"]
        info.update({k: v for k, v in d["info"].items() if not k.startswith("T2 raw")})
    info["T2 worlds"] = sorted(raw, key=lambda r: (r["run"], r["seed"]))
    n = sum(1 for r in checks if r["pass"])
    out = {"what": "KP-042 stage 1 synthetic tests (made-up worlds only; no stored table read)", "stage": "1b",
           "checks": checks, "passed": n, "total": len(checks), "info_made_up_worlds": info,
           "seconds_by_part": {k: v["seconds"] for k, v in got.items()},
           "seconds": round(sum(v["seconds"] for v in got.values()), 1), **now}
    OUT.write_text(json.dumps(out, indent=1, sort_keys=True) + "\n", encoding="ascii", newline="\n")
    print(f"{n} of {len(checks)} checks pass; wrote {OUT.name} ({out['seconds']} s over {len(got)} parts)")
    return 0 if n == len(checks) else 1


def main(argv=None) -> int:
    global BUILD
    ap = argparse.ArgumentParser(prog="g13_synthetic_tests.py")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--list", action="store_true")
    g.add_argument("--part", choices=list(parts()))
    g.add_argument("--merge", action="store_true")
    ap.add_argument("--scratch", default=None, help="a folder under the system's temporary folder")
    a = ap.parse_args(argv)
    if a.list:
        print(" ".join(parts()))
        return 0
    if not a.scratch:
        ap.error("--scratch DIR is needed")
    BUILD = Path(a.scratch).resolve()
    BUILD.mkdir(parents=True, exist_ok=True)
    return merge() if a.merge else run_part(a.part)


if __name__ == "__main__":
    sys.exit(main())
