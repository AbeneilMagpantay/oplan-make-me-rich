"""KP-042, generation 13, round 1, stage 1: THE PRE-CHECKS on real DEV rows (differences and counts only).

    .venv\\Scripts\\python.exe -I studies\\kp042\\g13_precheck.py --part NAME --scratch DIR   (NAME from --list)
    .venv\\Scripts\\python.exe -I studies\\kp042\\g13_precheck.py --merge --scratch DIR       (-> the JSON file)

Adapted from studies/kp040/g12_precheck.py (not imported): checks A and B as there, checks C and D new. The parts do not
depend on each other and may run side by side; each writes DIR/pre_NAME.json and the merge refuses parts made by other
files. Nothing here computes a score, a return of a book or a return of any position, and nothing P1 learns is printed
or written. Output: studies/kp042/g13_precheck_stage1.json.

CHECK A, the engine path against the kernel's OWN data path (as g12_precheck):
  A1  the kernel's own in-play matrix of unit top30 on DEV (omr.upipeline.load_udata("dev_end"), Blocked(ud, "top30")
      .inplay()) against the study's arena-T masks (the in-play matrix, BTCUSDT among the names; the alts), matched by
      symbol and timestamp: cells compared, cells that differ.
  A2  the seven fixed weight patterns of arena T (g13_harness.t_patterns; none is a hypothesis, none reads a price) run
      by the kernel's own Blocked.run(W, s, e) against g13_eval.run_engine on the study's arrays; and the three of
      arena E run by the kernel's unit-core path against g13_eval.run_engine: the largest absolute difference of the
      per-row net returns and of the pre-trade returns, the rows compared, whether the rebalance events and the
      liquidation flags are identical. Never a level.
CHECK B, the masks at the truncation cuts: for every cut row the runner's truncation tests of P1, P2, their controls,
  late copies and corners can use (the first and last row of every DEV month, 22:00 and 23:00 of its last day, the 300
  random rows of the registered seed, every decision row of every one of these books, for the late copies 720 rows
  later) and, in stage 1b, every registered cut of G1, G2, their controls, late copies and corners, the store is cut
  at that row exactly as g13_eval.truncation_test cuts it (Store.cut), the kernel's membership and the masks are
  rebuilt, and the masks a book reads on the rows up to the cut must equal the full store's, by name.
  The merge checks that the cuts of B cover every registered cut of every book built in C.
CHECK C, the books themselves at the decision rows: the store cut at EVERY decision row of P1 and of P2 and at 20 random
  rows; P1, C-P1, P2 and C-P2 rebuilt from what is left must equal the full books bit for bit up to the cut. The corners
  and the late copies likewise at every decision row of their own. Stage 1b: G1 and C-G1 at the first and the last
  trading row of every block, G2 and C-G2 at every seventh daily decision row, all four at the same 20 random rows,
  their corners and late copies at those rows of their own. Every book's row-level check (g13_eval.hold_check) runs too.
CHECK D, the rules against a slow reference of the same rules written apart from g13_signals (ref_* below: pandas
  group-bys, scipy's ranks and filter, numpy's least squares, another algorithm for the elastic net): the daily bars,
  the 28 indicators and their ranks at every decision, and the targets of P1, P2, their corners and controls: the cells
  that differ and the largest differences. Stage 1b: the weights of G1, G2, their corners and controls on every row
  against ref_pairs_book and ref_crossover_book, which read the filed text hour by hour in plain Python.
"""
from __future__ import annotations

import argparse
import itertools
import json
import math
import statistics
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
from scipy.signal import lfilter  # noqa: E402
from scipy.stats import rankdata  # noqa: E402

from omr import constants as C  # noqa: E402
from omr import datasets as D  # noqa: E402
from omr import pipeline as PL  # noqa: E402
from omr import upipeline as UP  # noqa: E402

import g13_eval as EV  # noqa: E402
import g13_harness as HN  # noqa: E402
import g13_panel as G  # noqa: E402
import g13_signals as SG  # noqa: E402

OUT = HERE / "g13_precheck_stage1.json"
TOL = EV.ENGINE_TOL
MAIN = (("P1", "default"), ("C-P1", "default"), ("P2", "default"), ("C-P2", "default"))
OWN = (("P1", "corner08"), ("P1", "corner12"), ("P2", "corner08"), ("P2", "corner12"), ("P1", "late"), ("P2", "late"))
SECOND = (("G1", "default"), ("C-G1", "default"), ("G2", "default"), ("C-G2", "default"))
SECOND_OWN = (("G1", "corner08"), ("G1", "corner12"), ("G1", "late"), ("G2", "corner08"), ("G2", "corner12"),
              ("G2", "late"))
SECOND_C = {"C_G1_default": (("G1", "default"), ("C-G1", "default")),
            "C_G2_default": (("G2", "default"), ("C-G2", "default")), "C_G1_corner08": (("G1", "corner08"),),
            "C_G1_corner12": (("G1", "corner12"),), "C_G1_late": (("G1", "late"),),
            "C_G2_corners": (("G2", "corner08"), ("G2", "corner12")), "C_G2_late": (("G2", "late"),)}
SECOND_SPLIT = {"C_G1_default": 4, "C_G2_default": 2, "C_G1_corner08": 3, "C_G1_corner12": 2, "C_G1_late": 2,
                "C_G2_corners": 2, "C_G2_late": 2}   # parts of each
N_B, N_C = 12, 6
PARTS = (["A"] + [f"B{i + 1}" for i in range(N_B)] + [f"C{i + 1}" for i in range(N_C)]
         + ["C_P1_corner08a", "C_P1_corner08b", "C_P1_corner12a", "C_P1_corner12b", "C_P2_corners", "C_P1_latea",
            "C_P1_lateb", "C_P2_late", "D_default", "D_corner08", "D_corner12"]
         + ["C_G_random"] + [f"{k}_{i + 1}" for k, n in SECOND_SPLIT.items() for i in range(n)]
         + ["D_G_default", "D_G_corner08", "D_G_corner12"])


# ---------------------------------------------------------------- the slow reference (written apart from g13_signals)
def ref_daily(pan) -> tuple:
    """The daily bars by pandas group-bys: P, H, L, V as days x names arrays, NaN for an unknown day; the days."""
    idx, names = pan.grid, pan.symbols
    us = pd.DataFrame(pan.usable, index=idx, columns=names)
    f = {k: pd.DataFrame(pan.field(k), index=idx, columns=names) for k in ("close", "high", "low", "quote_volume")}
    day = idx.floor("D")
    rows = pd.Series(1, index=idx).groupby(day).sum()
    days = rows.index[rows == 24]
    bad = (~us).groupby(day).sum().loc[days]
    at23 = idx.hour == 23
    c = f["close"][at23].set_axis(idx[at23].floor("D")).loc[days]
    u23 = us[at23].set_axis(idx[at23].floor("D")).loc[days]
    ok = u23 & (bad <= 4)
    out = [c, f["high"].groupby(day).max().loc[days], f["low"].groupby(day).min().loc[days],
           f["quote_volume"].groupby(day).sum().loc[days]]
    return tuple(x.where(ok).to_numpy(dtype=float) for x in out) + (days,)


def ref_ema(x: np.ndarray, n: int) -> np.ndarray:
    """EMA with alpha = 1 / (1 + n) from the first known value, by scipy's recursive filter over the known values."""
    out = np.full(len(x), np.nan)
    k = np.isfinite(x)
    if k.any():
        a, v = 1.0 / (1.0 + n), x[k]
        out[k] = lfilter([a], [1.0, a - 1.0], v, zi=[(1.0 - a) * v[0]])[0]
    return out


def ref_indicators(P, H, L, V, at: np.ndarray, w: dict) -> np.ndarray:
    """28 x len(at) x K: the indicators at the days `at`, one name and one day at a time, from slices."""
    nD, K = P.shape
    out = np.full((28, len(at), K), np.nan)

    def last(x, d, n):
        s = x[d - n + 1:d + 1]
        return s if d - n + 1 >= 0 and np.isfinite(s).all() else None

    def rsi_at(p, d, n):
        s = last(p, d, n + 1)
        if s is None:
            return np.nan
        ch = np.diff(s)
        up, dn = ch[ch > 0].sum(), -ch[ch < 0].sum()
        return 100.0 * up / (up + dn) if dn > 0 else np.nan
    for k in range(K):
        p, h, lo, v = P[:, k], H[:, k], L[:, k], V[:, k]
        if not np.isfinite(p).any():
            continue
        m = {}
        with np.errstate(invalid="ignore", divide="ignore"):
            for nm, x in (("p", p), ("v", v)):
                ef, es = ref_ema(x, w["fast"]), ref_ema(x, w["slow"])
                m[nm] = np.where(ef != 0, 1.0 - es / ef, np.nan)
                m[nm + "s"] = m[nm] - ref_ema(m[nm], w["signal"])
        typ = (p + h + lo) / 3.0

        def stoch(d):
            a, b, c = last(h, d, w["stochk"]), last(lo, d, w["stochk"]), last(p, d, w["stochk"])
            if a is None or b is None or c is None or not a.max() > b.min():
                return np.nan
            return (p[d] - b.min()) / (a.max() - b.min())
        for i, d in enumerate(at):
            r = np.array([rsi_at(p, u, w["rsi"]) for u in range(d - w["stochrsi"] + 1, d + 1)])
            out[0, i, k] = r[-1]
            if np.isfinite(r).all() and np.ptp(r) > 0:
                out[1, i, k] = (r[-1] - r.min()) / np.ptp(r)
            sk = np.array([stoch(u) for u in range(d - w["stochd"] + 1, d + 1)])
            out[2, i, k], out[3, i, k] = sk[-1], sk.mean()
            s = last(typ, d, w["cci"])
            if s is not None and np.abs(s - s.mean()).sum() > 0:
                out[4, i, k] = (s[-1] - s.mean()) / (0.015 * np.abs(s - s.mean()).sum())
            for j in range(7):
                s, q = last(p, d, w[f"sma{j + 1}"]), last(v, d, w[f"sma{j + 1}"])
                if s is not None:
                    out[5 + j, i, k] = s.mean() / s[-1]
                if q is not None and q[-1] > 0:
                    out[14 + j, i, k] = q.mean() / q[-1]
            out[12, i, k], out[13, i, k] = m["p"][d], m["ps"][d]
            out[21, i, k], out[22, i, k] = m["v"][d], m["vs"][d]
            n = w["chaikin"]
            a, b, c, q = last(h, d, n), last(lo, d, n), last(p, d, n), last(v, d, n)
            if a is not None and (a > b).all() and q.sum() > 0:
                out[23, i, k] = np.sum((2.0 * c - a - b) / (a - b) * q) / q.sum()
            s = last(p, d, w["boll"])
            if s is not None:
                mid, sd = s.mean(), s.std(ddof=1)
                out[24, i, k], out[26, i, k] = (mid - 2 * sd) / s[-1], (mid + 2 * sd) / s[-1]
                out[25, i, k] = mid / s[-1]
                out[27, i, k] = 4.0 * sd / mid
    return out


def ref_ranks(X: np.ndarray, inp: np.ndarray) -> np.ndarray:
    """N x J x K ranks of X (J x N x K) by scipy.stats.rankdata, mapped to [-0.5, 0.5]; 0 where there is none."""
    J, N, K = X.shape
    Z = np.zeros((N, J, K))
    for n in range(N):
        for j in range(J):
            k = np.nonzero(inp[n] & np.isfinite(X[j, n]))[0]
            if len(k) > 1:
                Z[n, j, k] = (rankdata(X[j, n, k], method="average") - 1.0) / (len(k) - 1.0) - 0.5
    return Z


def ref_enet(Q: np.ndarray, c: np.ndarray, l1: float, b: np.ndarray) -> np.ndarray:
    """The minimiser of 0.5 b'Qb - c'b + l1 |b|_1 (Q positive definite) by feature-sign search (an active-set method:
    numpy's solver on the active set, the best of the sign changes on the way), started from b."""
    b = b.copy()
    s = np.sign(b)
    eps = 1e-12 * max(1.0, np.abs(c).max())

    def value(x, A):
        return 0.5 * x @ Q[np.ix_(A, A)] @ x - c[A] @ x + l1 * np.abs(x).sum()
    for _ in range(10000):
        g = Q @ b - c
        off = b == 0
        if off.any():
            v = np.where(off, np.abs(g), -1.0)
            j = int(np.argmax(v))
            if v[j] > l1 + eps:
                s[j] = -np.sign(g[j])
            elif np.all(np.abs(g[~off] + l1 * np.sign(b[~off])) <= eps):
                return b
        elif np.all(np.abs(g + l1 * np.sign(b)) <= eps):
            return b
        while True:
            A = np.nonzero(s)[0]
            if not len(A):
                break
            x = np.linalg.solve(Q[np.ix_(A, A)], c[A] - l1 * s[A])
            if np.all(np.sign(x) == s[A]):
                b[A] = x
                break
            o = b[A]
            ts = [1.0] + [oi / (oi - xi) for oi, xi in zip(o, x) if oi != 0 and oi * xi <= 0]
            pts = []
            for t in ts:
                y = o + t * (x - o)
                if t < 1.0:
                    y[np.abs(y) < 1e-14 * max(1.0, np.abs(o).max())] = 0.0
                    y[[i for i, (oi, xi) in enumerate(zip(o, x))
                       if oi != 0 and oi * xi <= 0 and oi / (oi - xi) == t]] = 0.0
                pts.append((value(y, A), y))
            y = min(pts, key=lambda q: q[0])[1]
            b[A] = y
            s[A] = np.sign(y)
            if np.all(y != 0) and np.array_equal(y, x):
                break
    raise RuntimeError("the reference elastic net did not finish")


def ref_learn(Z: np.ndarray, inp: np.ndarray, ret: np.ndarray, n: int, M: int) -> np.ndarray:
    """Steps 1 to 3 at decision n by numpy (the week that ends at decision s: s = n - M + 1 .. n). Returns the signal of
    the names in play (NaN elsewhere)."""
    J = Z.shape[1]
    weeks = range(n - M + 1, n + 1)
    co = np.zeros((M, J, 2))
    for i, s in enumerate(weeks):
        k = np.nonzero(np.isfinite(ret[s]))[0]
        for j in range(J):
            A = np.column_stack([np.ones(len(k)), Z[s - 1, j, k]])
            co[i, j] = np.linalg.lstsq(A, ret[s, k], rcond=None)[0]
    a, b = co[:, :, 0].mean(axis=0), co[:, :, 1].mean(axis=0)
    X = np.vstack([a + b * Z[s - 1][:, np.isfinite(ret[s])].T for s in weeks])
    y = np.concatenate([ret[s, np.isfinite(ret[s])] - ret[s, np.isfinite(ret[s])].mean() for s in weeks])
    pooled = np.concatenate([Z[s - 1][:, np.isfinite(ret[s])] for s in weeks], axis=1)
    use = np.array([np.ptp(X[:, j]) > 0 and np.ptp(pooled[j]) > 0 for j in range(J)])
    S = (X[:, use] - X[:, use].mean(axis=0)) / X[:, use].std(axis=0)
    N = len(y)
    Gm, c = S.T @ S / N, S.T @ y / N
    top = np.abs(c).max() / 0.5
    best, pick = np.inf, None
    coef = np.zeros(S.shape[1])
    for i, lam in enumerate(np.geomspace(top, top * 1e-4, 100)):
        coef = ref_enet(Gm + 0.5 * lam * np.eye(len(c)), c, 0.5 * lam, coef) if i else coef   # empty at the top
        k = 1 + int(np.sum(coef != 0))
        rss = np.sum((y - S @ coef) ** 2)
        crit = N * np.log(rss / N) + 2 * k + 2 * k * (k + 1) / (N - k - 1)
        if crit < best - 1e-9:
            best, pick = crit, coef.copy()
    pos = np.zeros(J, dtype=bool)
    pos[np.nonzero(use)[0][pick > 0]] = True
    if not pos.any():
        pos[:] = True
    f = a[:, None] + b[:, None] * Z[n]
    return np.where(inp[n], f[pos].mean(axis=0), np.nan)


def ref_fifths(x: np.ndarray, names: list, share: float) -> np.ndarray:
    t = pd.DataFrame({"x": x, "name": names, "k": range(len(x))}).dropna()
    t = t.sort_values(["x", "name"], ascending=[False, True])
    q = int(np.floor(round(len(t) * share, 9)))
    w = np.zeros(len(x))
    if q:
        w[t["k"].to_numpy()[:q]] = 0.5 / q
        w[t["k"].to_numpy()[-q:]] = -0.5 / q
    return w


def ref_vol(r: np.ndarray, d: int, com: float) -> tuple:
    """(yearly volatility per name at day d by explicit weights, number of known daily returns)."""
    g = com / (1.0 + com)
    w = (1.0 - g) * g ** np.arange(d, -1, -1)
    out, cnt = np.full(r.shape[1], np.nan), np.isfinite(r[:d + 1]).sum(axis=0)
    for k in range(r.shape[1]):
        i = np.isfinite(r[:d + 1, k])
        if i.any():
            v, x = w[i] / w[i].sum(), r[:d + 1, k][i]
            out[k] = np.sqrt(365.0 * np.sum(v * (x - np.sum(v * x)) ** 2))
    return out, cnt


def ref_targets(pan, inplay: np.ndarray, run: str, label: str, inner: dict | None = None) -> tuple:
    """(decision rows, targets before the weight rule) of one book by the reference. inner: filled with the indicators
    and ranks (P1)."""
    g, names = pan.grid, pan.symbols
    P, H, L, V, days = ref_daily(pan)
    pos = {t: i for i, t in enumerate(days)}
    close = pan.field("close")
    p = SG.params_for(run, label)
    any_in = pd.Series(inplay.any(axis=1), index=g)
    if run in ("P1", "C-P1"):
        sun = g[(g.hour == 23) & (g.day_name() == "Sunday")]
        first = next(t for t in sun if any_in[t])
        at = pd.date_range(first, g[-1], freq=f"{p['step']}D")
    else:
        ends = pd.date_range(G.T("2019-09-30 23:00"), g[-1] + pd.Timedelta(days=31), freq="ME")
        ends = pd.DatetimeIndex([t for t in ends if t in any_in.index])
        first = next(t for t in ends if any_in[t])
        at = ends[ends >= first] if p["look"] == "month" else pd.date_range(first, g[-1], freq=f"{p['hold']}D")
    rows = np.array([g.get_loc(t) for t in at], dtype=np.int64)
    dd = np.array([pos[t.floor("D")] for t in at])
    inp = inplay[rows]
    N, K = len(rows), len(names)
    T = np.zeros((N, K))
    if run in ("P1", "C-P1"):
        ret = np.full((N, K), np.nan)
        for n in range(1, N):
            for k in np.nonzero(inp[n - 1])[0]:
                ret[n, k] = close[rows[n], k] / close[rows[n - 1], k] - 1.0
        enough = np.isfinite(ret).sum(axis=1) >= 10
        ok = [n for n in range(int(p["M"]), N) if enough[n - int(p["M"]) + 1:n + 1].all() and inp[n].sum() >= 10]
        if run == "P1":
            X = ref_indicators(P, H, L, V, dd, p)
            Z = ref_ranks(X, inp)
            if inner is not None:
                inner.update({"X": X, "Z": Z, "days": dd, "inp": inp})
            for n in ok:
                T[n] = ref_fifths(ref_learn(Z, inp, ret, n, int(p["M"])), names, p["share"])
        else:
            for n in ok:
                x = np.where(inp[n], P[dd[n]] / P[dd[n] - p["mom"]] - 1.0, np.nan)
                if np.isfinite(x).sum() >= 10:
                    T[n] = ref_fifths(x, names, p["share"])
        return rows, T
    r = pd.DataFrame(P).pct_change(fill_method=None).to_numpy()
    for n in range(N):
        back = at[n].replace(day=1).floor("D") - G.HOUR if p["look"] == "month" else \
            at[n] - pd.Timedelta(days=p["look"])
        mv = close[rows[n]] / close[g.get_loc(back)] - 1.0
        vol, cnt = ref_vol(r, dd[n], p["com"])
        use = inp[n] & np.isfinite(mv) & (cnt >= 60) & (np.nan_to_num(vol) > 0)
        if inp[n].sum() >= 10 and use.any():
            side = np.where(mv > 0, 1.0, np.where(mv < 0, -1.0, 0.0)) if run == "P2" else np.ones(K)
            T[n, use] = side[use] * p["target"] / vol[use] / use.sum()
    return rows, T


def ref_compare(store, books: list) -> dict:
    """The main code's daily bars, indicators, ranks and targets against the reference's: counts and differences."""
    mem = G.membership(store)
    pan = G.Panel(store, G.arena_symbols(store, mem))
    inplay = G.arena_masks(store, pan, mem)["inplay"]
    out = {}
    ctx = SG.context(store)
    R = ref_daily(pan)
    cells, unk, big = 0, 0, 0.0
    for a, b in zip(ctx["daily"], R[:4]):
        cells += a.size
        unk += int(np.sum(np.isfinite(a) != np.isfinite(b)))
        both = np.isfinite(a) & np.isfinite(b)
        big = max(big, float(np.max(np.abs(a[both] / b[both] - 1.0))))
    out["daily_bars"] = {"cells_compared": cells, "known_in_one_only": unk, "largest_relative_difference": big,
                         "days_equal": bool(len(R[4]) == len(ctx["daily"][0]))}
    ok = unk == 0 and big < 1e-12 and out["daily_bars"]["days_equal"]
    for run, label in books:
        W, syms, g, det = SG.build(store, run, label)
        inner = {} if run == "P1" else None
        rows, T = ref_targets(pan, inplay, run, label, inner)
        tg = UP.uweights(T)
        same_rows = np.array_equal(rows, det["rows"])
        res = {"decisions": int(len(rows)), "decision_rows_equal": bool(same_rows),
               "decisions_with_a_book": int(det["decided"].sum()),
               "largest_abs_difference_of_a_target": float(np.max(np.abs(tg - det["targets"]))) if same_rows else None,
               "decisions_whose_long_or_short_names_differ":
                   int(np.any(np.sign(tg) != np.sign(det["targets"]), axis=1).sum()) if same_rows else None}
        good = same_rows and res["largest_abs_difference_of_a_target"] < 1e-9 and \
            res["decisions_whose_long_or_short_names_differ"] == 0
        if inner:
            p = SG.params_for(run, label)
            X = SG.indicators(ctx["daily"], p)[:, inner["days"]]
            Z = SG._ranks_impl(np.ascontiguousarray(np.moveaxis(X, 0, 1)), np.ascontiguousarray(inner["inp"]))
            m = np.broadcast_to(inner["inp"], X.shape)          # names in play at the decisions
            ka, kb = np.isfinite(X) & m, np.isfinite(inner["X"]) & m
            both = ka & kb
            dv = np.abs(X[both] - inner["X"][both]) / np.maximum(1.0, np.abs(inner["X"][both]))
            res.update({"indicator_cells_compared": int(m.sum()), "indicator_known_in_one_only": int(np.sum(ka != kb)),
                        "indicator_largest_difference": float(dv.max()), "rank_cells_differing": int(np.sum(
                            np.abs(Z - inner["Z"]) > 1e-12))})
            good = good and res["indicator_known_in_one_only"] == 0 and res["indicator_largest_difference"] < 1e-9 \
                and res["rank_cells_differing"] == 0
        res["pass"] = bool(good)
        ok = ok and good
        out[f"{run} {label}"] = res
        del W, det
    out["pass"] = bool(ok)
    return out


# ---------------------------------------------------------------- the slow reference of G1 and G2 (stage 1b)
def ref_pairs_book(pan, alts: np.ndarray, run: str, label: str) -> np.ndarray:
    """The weights of G1 or C-G1 read off the filed text (items 4, 7 and 9, the coordinator's rulings 2 and 3) hour by
    hour in plain Python: names and time stamps, exact sums for the distances, the chain of states as its item 7 prints
    it, the legs added one by one."""
    p, g, names = SG.params_for(run, label), pan.grid, pan.symbols
    L, M, tau, hour = p["L_form"], p["L_trade"], p["tau"], pd.Timedelta(hours=1)
    close = pan.field("close")
    W, col, rng = np.zeros(close.shape), {s: k for k, s in enumerate(names)}, np.random.default_rng(42)
    t0 = pd.Series(alts.any(axis=1), index=g).idxmax() + hour          # the first hour of the first month with a unit
    while t0 + L * hour <= g[-1]:
        a = g.get_loc(t0)
        coins = [s for s in names if all(alts[a:a + L, col[s]]) and all(x > 0 for x in close[a:a + L, col[s]])]
        P = {s: [math.log(x / close[a, col[s]]) for x in close[a:a + L, col[s]].tolist()] for s in coins}
        ssd = {(i, j): math.fsum((x - y) ** 2 for x, y in zip(P[i], P[j])) for i, j in itertools.combinations(coins, 2)}
        pairs = [q for q in ssd if math.sqrt(ssd[q] / L) > 1e-12]
        K = min(p["K"], len(pairs))
        if run == "C-G1":
            top = [pairs[int(m)] for m in rng.choice(len(pairs), size=K, replace=False)] if K else []
        else:
            top = sorted(pairs, key=lambda q: (ssd[q], q))[:K]
        state = dict.fromkeys(top, 0)
        for h in range(M):
            t = a + L + h
            if t >= len(g):
                break
            for i, j in top:
                ok = bool(alts[t, col[i]]) and bool(alts[t, col[j]])
                z = (math.log(close[t, col[i]] / close[a, col[i]]) - math.log(close[t, col[j]] / close[a, col[j]])) \
                    / math.sqrt(ssd[i, j] / L) if ok else math.nan
                prior = state[i, j]
                if h == M - 1:
                    now = 0
                elif prior == 0 and z > tau:
                    now = -1
                elif prior == 0 and z < -tau:
                    now = 1
                elif (prior == -1 and z <= 0) or (prior == 1 and z >= 0) or not ok:
                    now = 0
                else:
                    now = prior
                state[i, j] = now
                W[t, col[i]] += now / (2 * K)
                W[t, col[j]] -= now / (2 * K)
        t0 += M * hour
    return W


def ref_crossover_book(pan, inplay: np.ndarray, run: str, label: str) -> np.ndarray:
    """The weights of G2 or C-G2 read off the filed text (items 4, 7 and 9, ruling 4) coin by coin and day by day in
    plain Python: daily closes by pandas group-bys (ref_daily), averages by exact sums, the timer first."""
    p, g, names = SG.params_for(run, label), pan.grid, pan.symbols
    P, _, _, _, days = ref_daily(pan)
    n_in, W = inplay.sum(axis=1), np.zeros(inplay.shape)
    at23 = [g.get_loc(d + pd.Timedelta(hours=23)) for d in days]
    for k in range(len(names)):
        side, rem = 0, 0
        for n, r in enumerate(at23):
            c = P[n - p["q"]:n + 1, k].tolist() if n >= p["q"] else [math.nan]
            if not inplay[r, k] or any(x != x for x in c):
                side, rem = 0, 0
            else:
                if rem > 0:
                    rem -= 1
                    side = 0 if rem == 0 else side
                f0, s0, f1, s1 = (statistics.fmean(x) for x in (c[-p["p"] - 1:-1], c[:-1], c[-p["p"]:], c[1:]))
                if f0 <= s0 and f1 > s1:
                    side, rem = 1, p["k"]
                elif f0 >= s0 and f1 < s1:
                    side, rem = -1, p["k"]
            for t in range(r, min(r + 24, len(g))):
                if inplay[t, k]:
                    W[t, k] = (abs(side) if run == "C-G2" else side) / n_in[t]
    return W


def ref_compare_second(store, books: list) -> dict:
    """The weights of the second assistant's books against the reference's on every row: counts and differences."""
    mem = G.membership(store)
    pan = G.Panel(store, G.arena_symbols(store, mem))
    ms = G.arena_masks(store, pan, mem)
    out, ok = {}, True
    for run, label in books:
        W, _, _, det = SG.build(store, run, label)
        R = ref_pairs_book(pan, ms["alts"], run, label) if det["second"] == "pairs" else \
            ref_crossover_book(pan, ms["inplay"], run, label)
        d = np.abs(W - R)
        res = {"rows_compared": int(len(W)), "rows_with_a_position": int(np.any(W != 0, axis=1).sum()),
               "rows_differing": int(np.any(d > 1e-12, axis=1).sum()), "largest_abs_difference": float(d.max())}
        res["pass"] = res["rows_differing"] == 0
        ok = ok and res["pass"]
        out[f"{run} {label}"] = res
    out["pass"] = bool(ok)
    return out


# ---------------------------------------------------------------- check A (as g12_precheck)
def masked_names(names: list) -> dict:
    return {s: f"N{k + 1:02d}" for k, s in enumerate(sorted(names))}


def compare_runs(nk_equity, nk_pre, ev_k, liq_k, run_m) -> dict:
    nk, nm = EV.net_returns(nk_equity), EV.net_returns(run_m.equity)
    pk, pm = EV.pre_returns(nk_pre, nk_equity), EV.pre_returns(run_m.pre, run_m.equity)
    return {"rows_compared": int(len(nk)), "max_abs_diff_net_returns": float(np.max(np.abs(nk - nm))),
            "max_abs_diff_pre_trade_returns": float(np.max(np.abs(pk - pm))),
            "rebalance_events_identical": bool(np.array_equal(np.asarray(ev_k), np.asarray(run_m.ev_idx))),
            "rebalance_events_compared": int(len(ev_k)), "liquidation_flags_identical": bool(liq_k == run_m.liq_idx)}


def check_a(sT, sE, log) -> dict:
    out = {}
    mem = G.membership(sT)
    syms = G.arena_symbols(sT, mem)
    pan = G.Panel(sT, syms)
    ms = G.arena_masks(sT, pan, mem)
    ud = UP.load_udata("dev_end", fields={"close"}, log=log)
    fp = UP.Blocked(ud, "top30", fields={"close"})
    kin = fp.inplay()
    off = int(pan.grid.get_loc(fp.grid[0]))
    if not pan.grid[off:].equals(fp.grid):
        raise SystemExit("the kernel's grid is not a tail of the study's grid")
    ks, ms_ = list(fp.symbols), list(pan.symbols)
    allnames = sorted(set(ks) | set(ms_))
    cells = {"inplay": [0, 0], "alts": [0, 0]}
    first = None
    for s in allnames:
        k = kin[:, fp.col[s]] if s in fp.col else np.zeros(len(fp.grid), dtype=bool)
        m_in = ms["inplay"][off:, pan.col[s]] if s in pan.col else np.zeros(len(fp.grid), dtype=bool)
        m_alt = ms["alts"][off:, pan.col[s]] if s in pan.col else np.zeros(len(fp.grid), dtype=bool)
        k_alt = k if s != G.BTC else np.zeros_like(k)
        for name, a, b in (("inplay", k, m_in), ("alts", k_alt, m_alt)):
            d = int(np.sum(a != b))
            cells[name][0] += len(a)
            cells[name][1] += d
            if d and first is None:
                first = {"mask": name, "row": str(fp.grid[int(np.nonzero(a != b)[0][0])]), "name": s}
    mk = masked_names(allnames)
    out["A1"] = {"kernel_call": "omr.upipeline.Blocked(omr.upipeline.load_udata('dev_end'), 'top30').inplay()",
                 "rows": int(len(fp.grid)), "first_row": str(fp.grid[0]), "last_row": str(fp.grid[-1]),
                 "kernel_symbols": len(ks), "study_symbols": len(ms_), "BTCUSDT_among_the_names": G.BTC in ks,
                 "symbols_only_kernel": [mk[x] for x in sorted(set(ks) - set(ms_))],
                 "symbols_only_study": [mk[x] for x in sorted(set(ms_) - set(ks))],
                 "cells_compared": {k_: v[0] for k_, v in cells.items()},
                 "cells_differing": {k_: v[1] for k_, v in cells.items()},
                 "first_difference": None if first is None else dict(first, name=mk[first["name"]]),
                 "pass": all(v[1] == 0 for v in cells.values()) and set(ks) == set(ms_)}
    pats = HN.t_patterns(ms["inplay"], pan.grid, ms["unit_known"])
    g = pan.grid
    s_m, e_m = int(g.get_loc(G.DEV_START)), int(g.get_loc(G.DEV_CUT))
    s_k, e_k = fp.pos(C.DEV_START), fp.pos(C.DEV_END)
    eng = dict(pan.engine())
    eng["index"] = g
    resT = {}
    for name, W0 in pats.items():
        W = UP.uweights(W0)
        Wk = np.zeros((len(fp.grid), len(ks)))
        for s, j in fp.col.items():
            if s in pan.col:
                Wk[:, j] = W[off:, pan.col[s]]
        run_k = fp.run(Wk, s_k, e_k)
        run_m = EV.run_engine(W, eng, s_m, e_m, EV.COST["T"])
        resT[name] = compare_runs(run_k.equity, run_k.pre, run_k.ev_idx, run_k.liq_idx, run_m)
        resT[name]["timestamps_equal"] = bool(run_k.index.equals(run_m.index))
        del run_k, run_m
    del fp, ud, kin
    panE = G.Panel(sE, G.arena_symbols(sE))
    mE = G.arena_masks(sE, panE)
    patsE = HN.e_patterns(mE["alive"], panE.col[G.BTC], panE.col[G.ETH])
    syms_e = list(panE.symbols)
    frames = {s: D.load_frame(s, (), upto="dev_end") for s in syms_e}
    liqs = D.load_liqs(syms_e, upto="dev_end")
    gk = PL.core_grid(frames, syms_e)
    mkt = PL.Market(frames, liqs, gk, syms_e)
    gE = panE.grid
    offE = int(gE.get_loc(gk[0]))
    if not gE[offE:].equals(pd.DatetimeIndex(gk).as_unit("ns")):
        raise SystemExit("the kernel's core grid is not a tail of the study's grid")
    sE_m, eE_m = int(gE.get_loc(G.DEV_START)), int(gE.get_loc(G.DEV_CUT))
    sE_k, eE_k = mkt.pos(C.DEV_START), mkt.pos(C.DEV_END)
    engE = dict(panE.engine())
    engE["index"] = gE
    resE = {}
    for name, W0 in patsE.items():
        W = UP.uweights(W0)
        run_k = mkt.run(np.ascontiguousarray(W[offE:]), sE_k, eE_k)
        run_m = EV.run_engine(W, engE, sE_m, eE_m, EV.COST["E"])
        resE[name] = compare_runs(run_k.equity, run_k.pre, run_k.ev_idx, run_k.liq_idx, run_m)
        resE[name]["timestamps_equal"] = bool(pd.DatetimeIndex(run_k.index).equals(run_m.index))
    res = dict(resT, **resE)
    worst = max(max(v["max_abs_diff_net_returns"], v["max_abs_diff_pre_trade_returns"]) for v in res.values())
    out["A2"] = {"kernel_call_T": "Blocked.run(W, s, e) (omr.upipeline; block by block, its own engine columns, "
                                  "cost C.UNIVERSE_COST_RATE)",
                 "kernel_call_E": "omr.pipeline.Market({s: omr.datasets.load_frame(s, (), upto='dev_end')}, "
                                  "omr.datasets.load_liqs(symbols, upto='dev_end'), core_grid, symbols).run(W, s, e) "
                                  "(omr.engine.run, cost C.COST_RATE)",
                 "comparisons": res, "largest_abs_difference": worst,
                 "rows_compared_total": int(sum(v["rows_compared"] for v in res.values())),
                 "rebalance_events_compared_total": int(sum(v["rebalance_events_compared"] for v in res.values())),
                 "pass": bool(worst < TOL and all(v["rebalance_events_identical"] and v["liquidation_flags_identical"]
                                                  and v["timestamps_equal"] for v in res.values()))}
    out["rows_dropped_at_cut"] = {"T": sT.dropped, "E": sE.dropped}
    out["pass"] = bool(out["A1"]["pass"] and out["A2"]["pass"])
    return out


# ---------------------------------------------------------------- check B (as g12_precheck)
def masks_of(store):
    mem = G.membership(store) if store.arena == "T" else None
    syms = G.arena_symbols(store, mem)
    pan = G.Panel(store, syms)
    ms = G.arena_masks(store, pan, mem)
    return {"symbols": list(pan.symbols), "col": dict(pan.col), "alts": ms["alts"], "alive": ms["alive"],
            "inplay": ms["inplay"], "unit_known": ms["unit_known"], "usable": pan.usable, "fresh": pan.fresh,
            "grid": pan.grid}


def schedule(g, unit_known: np.ndarray, run: str, label: str) -> np.ndarray:
    """The rows at which a book is decided (for a late copy 720 rows later), from the clock and the unit alone."""
    p = SG.params_for(run, label)
    rows = SG.week_rows(g, unit_known, int(p["step"])) if run in SG.P1_FAMILY else \
        SG.month_rows(g, unit_known, p["look"], p["hold"])[0]
    return rows + (SG.LATE_LAG_H if label == "late" else 0)


def cuts_for_b(store, g, unit_known: np.ndarray) -> list:
    s, e = int(g.get_loc(G.DEV_START)), int(g.get_loc(G.DEV_CUT))
    allc = set(EV.truncation_cuts(g, np.zeros((len(g), 1)), EV.TRUNC_RANDOM)["cuts"])
    for run, label in MAIN + OWN:
        allc |= {int(x) for x in schedule(g, unit_known, run, label) if s <= x <= e}
    for run, label in SECOND + SECOND_OWN:                     # these books enter from flat inside a block or a week
        W, _, _, det = SG.build(store, run, label)
        allc |= set(EV.truncation_cuts(g, W, EV.TRUNC_RANDOM, EV.decision_rows(det))["cuts"])
    return sorted(allc)


def check_cuts(store, full: dict, cuts: list, mk: dict) -> dict:
    g = full["grid"]
    n_cells, n_diff, first, per_mask = 0, 0, None, {}
    for c in cuts:
        st = store.cut(g[c])
        m = masks_of(st)
        if not (m["grid"][0] == g[0] and len(m["grid"]) == c + 1):
            n_diff += 1
            first = first or {"cut": str(g[c]), "mask": "grid", "name": None, "row": None}
            continue
        for key in ("alts", "alive", "inplay", "usable", "fresh"):
            A, F = m[key], full[key]
            for s in set(m["symbols"]) | set(full["symbols"]):
                if s in m["col"] and s in full["col"]:
                    a, f = A[:, m["col"][s]], F[:c + 1, full["col"][s]]
                elif s in full["col"]:
                    if key in ("usable", "fresh"):
                        continue                         # a name outside the cut panel: no book reads its flags
                    a, f = np.zeros(c + 1, dtype=bool), F[:c + 1, full["col"][s]]
                else:
                    a, f = A[:, m["col"][s]], np.zeros(c + 1, dtype=bool)
                d = a != f
                n_cells += len(a)
                nd = int(d.sum())
                if nd:
                    n_diff += nd
                    per_mask[key] = per_mask.get(key, 0) + nd
                    if first is None:
                        first = {"cut": str(g[c]), "mask": key, "name": mk.get(s, "N??"),
                                 "row": str(g[int(np.nonzero(d)[0][0])])}
        a, f = m["unit_known"], full["unit_known"][:c + 1]
        n_cells += len(a)
        nd = int(np.sum(a != f))
        if nd:
            n_diff += nd
            per_mask["unit_known"] = per_mask.get("unit_known", 0) + nd
            first = first or {"cut": str(g[c]), "mask": "unit_known", "name": None,
                              "row": str(g[int(np.nonzero(a != f)[0][0])])}
        del st, m
    return {"cuts": len(cuts), "cells_compared": int(n_cells), "cells_differing": int(n_diff),
            "differing_by_mask": per_mask, "first_differing": first}


def check_b(store, k: int) -> dict:
    full = masks_of(store)
    cuts = cuts_for_b(store, full["grid"], full["unit_known"])
    mine = cuts[k::N_B]
    res = check_cuts(store, full, mine, masked_names(full["symbols"]))
    return dict(res, cuts_of_all_parts=len(cuts), cut_rows=mine, **{"pass": res["cells_differing"] == 0})


# ---------------------------------------------------------------- check C: the books at the decision rows
def books_at_cuts(store, books: list, cuts: list) -> dict:
    """Every book rebuilt from the store cut at every cut row, against the full book up to that row, bit for bit."""
    full, reg = {}, {}
    for run, label in books:
        W, syms, g, det = SG.build(store, run, label)
        full[(run, label)] = (W, {s: k for k, s in enumerate(syms)}, g)
        reg[f"{run} {label}"] = EV.truncation_cuts(g, W, EV.TRUNC_RANDOM, EV.decision_rows(det))["cuts"]
        s_ = int(g.get_loc(G.DEV_START))
        hc = EV.hold_check(det, W, s_ - 1)
        reg.setdefault("hold_checks", {})[f"{run} {label}"] = hc
    bad = {f"{r} {lab}": 0 for r, lab in books}
    first = None
    for c in cuts:
        g = full[books[0]][2]
        st = store.cut(g[c])
        for run, label in books:
            W, col, g = full[(run, label)]
            Wt, syms_t, gt, _ = SG.build(st, run, label)
            ok = len(gt) == c + 1 and gt[0] == g[0]
            if ok:
                for k, s in enumerate(syms_t):
                    ok &= bool(np.array_equal(Wt[:, k], W[:c + 1, col[s]])) if s in col else not Wt[:, k].any()
                for s in set(col) - set(syms_t):
                    ok &= not W[:c + 1, col[s]].any()
            if not ok:
                bad[f"{run} {label}"] += 1
                first = first or {"cut": str(g[c]), "book": f"{run} {label}"}
        del st
    holds = reg.pop("hold_checks")
    return {"books": [f"{r} {lab}" for r, lab in books], "cuts": len(cuts), "cut_rows": [int(c) for c in cuts],
            "rebuilds": len(cuts) * len(books), "rebuilds_differing_by_book": bad, "first_differing": first,
            "registered_cuts": reg, "hold_checks": holds,
            "pass": bool(cuts) and not any(bad.values()) and all(h["pass"] for h in holds.values())}


def main_cuts(g, unit_known: np.ndarray) -> list:
    """Every decision row of P1 and of P2 on DEV and 20 random DEV rows (numpy default_rng([20261223, 13, 20]))."""
    s, e = int(g.get_loc(G.DEV_START)), int(g.get_loc(G.DEV_CUT))
    rnd = np.random.default_rng([20261223, 13, 20]).choice(np.arange(s, e + 1), size=20, replace=False)
    dec = set(schedule(g, unit_known, "P1", "default")) | set(schedule(g, unit_known, "P2", "default"))
    return sorted({int(x) for x in dec if s <= x <= e} | {int(x) for x in rnd})


def check_c_second(store, name: str) -> dict:
    """The second assistant's books at the cut rows the coordinator's ruling 6 names, and at the 20 random rows."""
    if name == "C_G_random":
        g = G.grid(store.end)
        s, e = int(g.get_loc(G.DEV_START)), int(g.get_loc(G.DEV_CUT))
        rnd = np.random.default_rng([20261223, 13, 20]).choice(np.arange(s, e + 1), size=20, replace=False)
        return books_at_cuts(store, list(SECOND), sorted(int(x) for x in rnd))
    key, i = name.rsplit("_", 1)
    cuts = set()
    for run, label in SECOND_C[key]:
        _, _, g, det = SG.build(store, run, label)
        cuts |= {int(x) for x in EV.decision_rows(det) if int(g.get_loc(G.DEV_START)) <= x <= int(g.get_loc(G.DEV_CUT))}
    return books_at_cuts(store, list(SECOND_C[key]), sorted(cuts)[int(i) - 1::SECOND_SPLIT[key]])


def check_c(store, name: str) -> dict:
    if name.startswith("C_G"):
        return check_c_second(store, name)
    m = masks_of(store)
    g, uk = m["grid"], m["unit_known"]
    s, e = int(g.get_loc(G.DEV_START)), int(g.get_loc(G.DEV_CUT))
    if name[1:].isdigit():
        return books_at_cuts(store, list(MAIN), main_cuts(g, uk)[int(name[1:]) - 1::N_C])
    books = {"C_P1_corner08": [("P1", "corner08")], "C_P1_corner12": [("P1", "corner12")],
             "C_P2_corners": [("P2", "corner08"), ("P2", "corner12")], "C_P1_late": [("P1", "late")],
             "C_P2_late": [("P2", "late")]}
    key, half = (name, None) if name in books else (name[:-1], "ab".index(name[-1]))
    cuts = sorted({int(x) for b in books[key] for x in schedule(g, uk, *b) if s <= x <= e})
    return books_at_cuts(store, books[key], cuts if half is None else cuts[half::2])


# ---------------------------------------------------------------- the parts and the merge
def stamp() -> dict:
    return {"kernel_combined": json.loads((ROOT / "kernel.lock").read_text(encoding="ascii"))["combined"],
            "files_sha256": EV.study_hashes(), "versions": EV.versions(), "at": EV.now_utc()}


def run_part(name: str, scratch: Path) -> int:
    m = EV.memory_kb()
    if not EV.memory_ok(m):
        print(f"STOP: under the heavy-step memory floor ({m})")
        return 2
    t0 = time.time()
    sT = G.build_store("T", strict=True)
    if name == "A":
        res = check_a(sT, G.build_store("E", strict=True), lambda *a: None)
    elif name.startswith("B"):
        res = check_b(sT, int(name[1:]) - 1)
    elif name.startswith("C"):
        res = check_c(sT, name)
    elif name.startswith("D_G_"):
        lab = name[4:]
        res = ref_compare_second(sT, [("G1", lab), ("C-G1", lab), ("G2", lab), ("C-G2", lab)])
    else:
        lab = name[2:]
        res = ref_compare(sT, [("P1", lab), ("P2", lab)] + ([("C-P1", lab), ("C-P2", lab)] if lab == "default" else []))
    out = {"part": name, "result": res, "seconds": round(time.time() - t0, 1), **stamp()}
    (scratch / f"pre_{name}.json").write_text(json.dumps(out, sort_keys=True) + "\n", encoding="ascii", newline="\n")
    show = {k: v for k, v in res.items() if k not in ("cut_rows", "registered_cuts", "hold_checks", "A2")}
    if name == "A":
        show["A2"] = {k: res["A2"][k] for k in ("largest_abs_difference", "rows_compared_total",
                                                "rebalance_events_compared_total", "pass")}
    print(f"{name}: {'PASS' if res['pass'] else 'FAIL'} in {out['seconds']} s: {json.dumps(show, sort_keys=True)}")
    return 0 if res["pass"] else 1


def merge(scratch: Path) -> int:
    now = stamp()
    parts = {}
    for name in PARTS:
        f = scratch / f"pre_{name}.json"
        if not f.exists():
            print(f"refused: part {name} is missing")
            return 2
        d = json.loads(f.read_text(encoding="ascii"))
        if d["kernel_combined"] != now["kernel_combined"] or any(
                d["files_sha256"][k] != now["files_sha256"][k] for k in now["files_sha256"] if k != "README.md"):
            print(f"refused: part {name} was made by other files")
            return 2
        parts[name] = d
    res = {k: v["result"] for k, v in parts.items()}
    b = [res[f"B{i + 1}"] for i in range(N_B)]
    b_cuts = {c for x in b for c in x["cut_rows"]}
    c_parts = [k for k in PARTS if k.startswith("C")]
    reg = {}
    for k in c_parts:
        for book, cuts in res[k]["registered_cuts"].items():
            reg[book] = cuts
    uncovered = {book: len(set(cuts) - b_cuts) for book, cuts in reg.items()}
    main_c = [res[f"C{i + 1}"] for i in range(N_C)]
    out = {"what": "KP-042 stage 1 pre-checks on real DEV rows (differences and counts only; no score, no return of a "
                   "book or of any position, nothing of what P1 learns)", "stage": "1b",
           "A": res["A"],
           "B": {"cuts": len(b_cuts), "cells_compared": sum(x["cells_compared"] for x in b),
                 "cells_differing": sum(x["cells_differing"] for x in b),
                 "first_differing": next((x["first_differing"] for x in b if x["first_differing"]), None),
                 "registered_cuts_by_book": {k: len(v) for k, v in reg.items()},
                 "registered_cuts_not_covered_by_book": uncovered,
                 "pass": all(x["pass"] for x in b) and not any(uncovered.values())
                 and len(b_cuts) == b[0]["cuts_of_all_parts"]},
           "C": {"at_every_decision_row_of_P1_and_P2_and_20_random_rows": {
                     "books": main_c[0]["books"], "cuts": sum(x["cuts"] for x in main_c),
                     "rebuilds": sum(x["rebuilds"] for x in main_c),
                     "rebuilds_differing": sum(sum(x["rebuilds_differing_by_book"].values()) for x in main_c)},
                 "corners_and_late_copies_at_every_decision_row_of_their_own": {
                     k: {q: res[k][q] for q in ("books", "cuts", "rebuilds", "rebuilds_differing_by_book")}
                     for k in c_parts if not k[1:].isdigit() and not k.startswith("C_G")},
                 "G1_at_every_blocks_first_and_last_trading_row_G2_at_every_seventh_daily_row_all_at_20_random_rows": {
                     k: {q: res[k][q] for q in ("books", "cuts", "rebuilds", "rebuilds_differing_by_book")}
                     for k in c_parts if k.startswith("C_G")},
                 "hold_checks": {k2: v2 for k in c_parts for k2, v2 in res[k]["hold_checks"].items()},
                 "pass": all(res[k]["pass"] for k in c_parts)},
           "D": {k[2:]: res[k] for k in PARTS if k.startswith("D")},
           "seconds_by_part": {k: v["seconds"] for k, v in parts.items()}, **now}
    out["D"]["pass"] = all(res[k]["pass"] for k in PARTS if k.startswith("D"))
    out["pass"] = bool(out["A"]["pass"] and out["B"]["pass"] and out["C"]["pass"] and out["D"]["pass"])
    OUT.write_text(json.dumps(out, indent=1, sort_keys=True) + "\n", encoding="ascii", newline="\n")
    print(json.dumps({"A": out["A"]["pass"], "B": out["B"]["pass"], "B_cuts": out["B"]["cuts"], "C": out["C"]["pass"],
                      "D": out["D"]["pass"], "pass": out["pass"]}, sort_keys=True))
    print(f"pre-checks {'PASS' if out['pass'] else 'FAIL'}; wrote {OUT.name}")
    return 0 if out["pass"] else 1


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="g13_precheck.py")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--list", action="store_true")
    g.add_argument("--part", choices=PARTS)
    g.add_argument("--merge", action="store_true")
    ap.add_argument("--scratch", default=None, help="a folder outside the project for the parts' results")
    a = ap.parse_args(argv)
    if a.list:
        print(" ".join(PARTS))
        return 0
    if not a.scratch:
        ap.error("--scratch DIR is needed")
    d = Path(a.scratch).resolve()
    d.mkdir(parents=True, exist_ok=True)
    return merge(d) if a.merge else run_part(a.part, d)


if __name__ == "__main__":
    sys.exit(main())
