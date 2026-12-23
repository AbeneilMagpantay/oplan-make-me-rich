"""KP-042, generation 13, round 1: THE BOOKS (generations/gen013/PLAN.md, sections 4 to 6). NOT kernel code.

The hold of a whole-book target, the late copy, the planted look-ahead of the tests and the rounding of the corners are
COPIED from studies/kp040/g12_signals.py (not imported). New: the daily bars, the 28 indicators, the learning of P1, the
volatility of P2, the two books and their controls. Stage 1b added the second assistant's two rules at the end of the
file; every function P1, P2 and their controls use is version 1's, byte for byte. Nothing here prints a value.

Registered (defaults; the corners move every horizon, window and share to 0.8 x and 1.2 x):
  P1 kp042_p1_t_ctrend   arena T, BTCUSDT among the names. THE LEARNED TREND FACTOR (Fieberg, Liedtke, Poddig, Walker,
                         Zaremba 2025, DOI 10.1017/S0022109024000747). Decided at the close of the hourly bar opened on
                         Sunday 23:00 UTC, held to the next decision (7 days). 28 indicators from daily bars, each
                         turned into ranks over the names in play, mapped to [-0.5, 0.5], an unknown value 0. Step 1:
                         for each of the last M = 26 weeks and each indicator, the week's returns regressed over the
                         names on the ranks at the week's start; the 26 intercepts and slopes averaged; a forecast per
                         indicator and name. Step 2: over the names and weeks of the window, the return minus its weekly
                         mean on the 28 fitted forecasts by elastic net (mixing 0.5, the penalty by the corrected AIC).
                         Step 3: the signal = the mean of the forecasts whose elastic-net slope is above zero (none: of
                         all 28).
                         +0.5 / q on the q = floor(n / 5) highest, -0.5 / q on the q lowest.
  P2 kp042_p2_t_tsmom    arena T, BTCUSDT among the names. TIME-SERIES MOMENTUM (Moskowitz, Ooi, Pedersen 2012, Journal
                         of Financial Economics 104, 228-250; look-back 1 month, holding 1 month). Decided at the close
                         of the last hourly bar of every calendar month, held one calendar month: each name long if it
                         rose over the month just ended, short if it fell, sized 40% / its ex-ante yearly volatility
                         (their equation 1), divided by the number of names.
  The second assistant's two (notes/gen013_published_gemini.md, sha256 9b1204cf...2cd403; stage 1b), word for word:
  G1 kp042_g1_t_distance_pairs  arena T, BTCUSDT apart. DISTANCE PAIRS (Fil and Kristoufek 2020). In blocks of 240 hours
                         from the arena's first hour: over the 480 hours before the block the 20 pairs of coins whose
                         log prices, set to 0 at the first of them, stayed closest (least sum of squared differences);
                         inside the block, every hour, the dearer coin of a pair is sold against the cheaper when their
                         difference passes 2 of its own root mean squares, until it is back at 0, a leg leaves play or
                         the block ends; 1 / 40 of equity a leg.
  G2 kp042_g2_t_ma_crossover    arena T, BTCUSDT among the names. MA4(2, 25, 0, 1, 5) (Hudson and Urquhart 2021). At
                         every daily close: a coin whose 2-day average crosses above its 25-day average is held long
                         for 5 days, one whose average crosses below is held short for 5 days, then nothing until the
                         next crossing; dir / N(t) of equity, N(t) the names in play.
  G3                     an empty slot: NOT FILED (raises NotFiled).
Controls (rule 7: the same rule with its claimed ingredient taken out):
  C-P1  P1's book, decisions and shares, sorted on the past 21-day return (the learned combination taken out)
  C-P2  P2's names and sizes, always long (the sign taken out)
  C-G1  G1 with 20 pairs drawn at random from the same coins (default_rng(42)): the closeness taken out
  C-G2  G2's holdings, always long (the side of the crossing taken out)
Late copy (S5): W_late[t] = W[t - 720] where the name may be held at t, else 0.

THE BOOK of P1, P2 and their controls. The target of decision row d stands on rows d .. (the next decision row) - 1 of
the weight series, and is executed one row later (the engine's convention). A name is set to 0 from the first of those
rows at which it is not in play, and stays 0 until the next decision. A decision with fewer than 10 names in play is
flat. The kernel's weight rule (omr.upipeline.uweights) is applied to the targets. The books of G1 and G2 are described
at their builders.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for p in (str(ROOT), str(HERE)):
    if p not in sys.path:
        sys.path.insert(0, p)

from omr import upipeline as UP  # noqa: E402

import g13_panel as G  # noqa: E402

try:
    import numba
    _jit = numba.njit(cache=False, nogil=True)
except Exception:  # pragma: no cover
    def _jit(f):
        return f

BTC, ETH = G.BTC, G.ETH
LATE_LAG_H = 720
HOLD_TO_NEXT = 10 ** 7                                # rows: a target stands until the next decision row
MIN_CS = G.MIN_CS                                     # 10 names (the kernel's UNIVERSE_MIN_CS)
MAX_BAD_HOURS = 4                                     # a day is known with at most this many hours not usable
ANN_DAYS = 365.0                                      # coins trade every day (the source: 261)
ENET_ALPHA, ENET_N, ENET_RATIO, ENET_TOL = 0.5, 100, 1e-4, 1e-10
LABELS = ("default", "late", "corner08", "corner12")
CORNERS = {"corner08": 0.8, "corner12": 1.2}

INDICATORS = ("rsi", "stochRSI", "stochK", "stochD", "cci",
              "sma_3d", "sma_5d", "sma_10d", "sma_20d", "sma_50d", "sma_100d", "sma_200d", "macd", "macd_diff_signal",
              "volsma_3d", "volsma_5d", "volsma_10d", "volsma_20d", "volsma_50d", "volsma_100d", "volsma_200d",
              "volmacd", "volmacd_diff_signal", "chaikin", "boll_low", "boll_mid", "boll_high", "boll_width")
WINDOWS = {"rsi": 14, "stochrsi": 14, "stochk": 14, "stochd": 3, "cci": 20, "sma1": 3, "sma2": 5, "sma3": 10,
           "sma4": 20, "sma5": 50, "sma6": 100, "sma7": 200, "fast": 12, "slow": 26, "signal": 9, "chaikin": 21,
           "boll": 20}                                # days, as the source's Appendix A prints them
WINDOW_KEYS = tuple(WINDOWS)

HYPS = {
    "P1": {"name": "kp042_p1_t_ctrend", "arena": "T", "kind": "ctrend", "control": "C-P1",
           "params": dict(WINDOWS, M=26, step=7, share=0.2)},
    "P2": {"name": "kp042_p2_t_tsmom", "arena": "T", "kind": "tsmom", "side": "sign", "control": "C-P2",
           "params": {"look": "month", "hold": "month", "com": 60.0, "target": 0.40, "min_known": 60}},
    # The second assistant's two (stage 1b); the corners as its items 7 file them.
    "G1": {"name": "kp042_g1_t_distance_pairs", "arena": "T", "kind": "pairs", "choose": "distance", "control": "C-G1",
           "params": {"L_form": 480, "L_trade": 240, "tau": 2.0, "K": 20},
           "corner08": {"L_form": 384, "L_trade": 192, "tau": 1.6},
           "corner12": {"L_form": 576, "L_trade": 288, "tau": 2.4}},
    "G2": {"name": "kp042_g2_t_ma_crossover", "arena": "T", "kind": "crossover", "side": "cross", "control": "C-G2",
           "params": {"p": 2, "q": 25, "k": 5}, "corner08": {"p": 2, "q": 20, "k": 4},
           "corner12": {"p": 2, "q": 30, "k": 6}},
    "G3": {"name": None, "arena": None, "kind": "slot", "control": "C-G3", "params": {}},
}
CONTROLS = {
    "C-P1": {"name": "kp042_ctl_p1_mom21", "arena": "T", "kind": "mom", "params": {"mom": 21, "M": 26, "step": 7,
                                                                                    "share": 0.2}},
    "C-P2": {"name": "kp042_ctl_p2_always_long", "arena": "T", "kind": "tsmom", "side": "long",
             "params": {"look": "month", "hold": "month", "com": 60.0, "target": 0.40, "min_known": 60}},
    "C-G1": {"name": "kp042_ctl_g1_random_pairs", "arena": "T", "kind": "pairs", "choose": "random",
             "params": {"L_form": 480, "L_trade": 240, "tau": 2.0, "K": 20},
             "corner08": {"L_form": 384, "L_trade": 192, "tau": 1.6},
             "corner12": {"L_form": 576, "L_trade": 288, "tau": 2.4}},
    "C-G2": {"name": "kp042_ctl_g2_always_long", "arena": "T", "kind": "crossover", "side": "long",
             "params": {"p": 2, "q": 25, "k": 5}, "corner08": {"p": 2, "q": 20, "k": 4},
             "corner12": {"p": 2, "q": 30, "k": 6}},
    "C-G3": {"name": None, "arena": None, "kind": "slot", "params": {}},
}
P1_FAMILY = ("P1", "C-P1")                            # read over the span that starts after P1's first full window


class NotFiled(RuntimeError):
    pass


def spec(run: str) -> dict:
    if run in HYPS:
        return HYPS[run]
    if run in CONTROLS:
        return CONTROLS[run]
    raise KeyError(run)


def arena_of(run: str):
    return spec(run)["arena"]


def round_half_up(v: float) -> int:
    return int(math.floor(v + 0.5))


def params_for(run: str, label: str) -> dict:
    """Default params; the corners move every window (days, at least 2), the learning window M (decisions), the step of
    the decisions (days), the share of names per side and P2's look-back, holding, centre of mass and volatility target
    to 0.8 x or 1.2 x the default: whole numbers rounded half up, shares and targets rounded to 10 decimals. P2's
    calendar month becomes 30 x 0.8 = 24 and 30 x 1.2 = 36 days. The least number of known daily returns (60) is a rule
    on the data, not a horizon, and stays."""
    p = dict(spec(run)["params"])
    if label in ("default", "late"):
        return p
    f = CORNERS[label]
    out = {}
    for key, v in p.items():
        if key in ("share", "target"):
            out[key] = round(v * f, 10)
        elif key == "com":
            out[key] = round(v * f, 10)
        elif key in ("look", "hold"):
            out[key] = round_half_up(30 * f)
        elif key == "min_known":
            out[key] = v
        else:                                          # windows in days, M in decisions, step in days
            out[key] = max(2, round_half_up(v * f))
    return out


# ---------------------------------------------------------------- helpers (copied from g12_signals.py)
def hold(targets: np.ndarray, rows: np.ndarray, H: int, alive: np.ndarray, joint: bool) -> np.ndarray:
    """COPIED from g12_signals.hold. Hourly weights: the target of decision row d on rows d .. min(d + H, next
    decision) - 1; a name is set to 0 from the first row of that span at which it may not be held, and stays 0."""
    Tn, K = alive.shape
    W = np.zeros((Tn, K))
    for n, d in enumerate(rows):
        e = min(d + H, rows[n + 1] if n + 1 < len(rows) else Tn, Tn)
        seg = alive[d:e]
        if joint:
            nz = targets[n] != 0
            ok = np.logical_and.accumulate(seg[:, nz].all(axis=1)) if nz.any() else np.ones(e - d, dtype=bool)
            W[d:e] = np.where(ok[:, None], targets[n][None, :], 0.0)
        else:
            al = np.logical_and.accumulate(seg, axis=0)
            W[d:e] = np.where(al, targets[n][None, :], 0.0)
    return W


def late_copy(W: np.ndarray, alive: np.ndarray, joint: bool = False, lag: int = LATE_LAG_H) -> np.ndarray:
    """COPIED from g12_signals.late_copy. S5: W_late[t] = W[t - 720] where the name may be held at t, else 0."""
    L = np.zeros_like(W)
    if W.shape[0] > lag:
        L[lag:] = W[:-lag]
    if joint:
        bad = ((L != 0) & ~alive).any(axis=1)
        return np.where(bad[:, None], 0.0, L)
    return np.where(alive, L, 0.0)


def shift_ahead(a: np.ndarray, k: int) -> np.ndarray:
    """COPIED from g12_signals.shift_ahead. TESTS ONLY (a planted look-ahead): a[t] replaced by a[t + k]; NaN at the
    end."""
    out = np.full_like(a, np.nan)
    out[:-k] = a[k:]
    return out


# ---------------------------------------------------------------- the daily bars
@_jit
def _daily_impl(close, high, low, qv, usable, max_bad):
    """Per UTC day and name: the close of the 23:00 bar, the highest high, the lowest low and the sum of the quote
    volume over the day's usable bars; NaN unless the 23:00 bar is usable and at most max_bad of the 24 are not."""
    D, K = close.shape[0] // 24, close.shape[1]
    P = np.full((D, K), np.nan)
    H = np.full((D, K), np.nan)
    L = np.full((D, K), np.nan)
    V = np.full((D, K), np.nan)
    for d in range(D):
        t0 = 24 * d
        for k in range(K):
            if not usable[t0 + 23, k]:
                continue
            bad = 0
            hi, lo, v = -np.inf, np.inf, 0.0
            for t in range(t0, t0 + 24):
                if usable[t, k]:
                    if high[t, k] > hi:
                        hi = high[t, k]
                    if low[t, k] < lo:
                        lo = low[t, k]
                    v += qv[t, k]
                else:
                    bad += 1
            if bad <= max_bad:
                P[d, k], H[d, k], L[d, k], V[d, k] = close[t0 + 23, k], hi, lo, v
    return P, H, L, V


def daily_returns(P: np.ndarray) -> np.ndarray:
    """Simple daily returns P(d) / P(d - 1) - 1, known where both days are."""
    r = np.full(P.shape, np.nan)
    with np.errstate(invalid="ignore", divide="ignore"):
        r[1:] = P[1:] / P[:-1] - 1.0
    return r


# ---------------------------------------------------------------- the 28 indicators (the source's Appendix A)
@_jit
def _mean_last(x, d, n):
    """The plain mean of x[d - n + 1 .. d], summed oldest first; NaN if it reaches before the first day or any value is
    unknown."""
    if d - n + 1 < 0:
        return np.nan
    s = 0.0
    for u in range(d - n + 1, d + 1):
        s += x[u]
    return s / n


@_jit
def _ema(x, n):
    """EMA(t) = a x(t) + (1 - a) EMA(t - 1), a = 1 / (1 + n) AS PRINTED, started from the first known value. A day whose
    x is unknown has no value and leaves the average where it was."""
    out = np.full(len(x), np.nan)
    a = 1.0 / (1.0 + n)
    e, on = 0.0, False
    for t in range(len(x)):
        if x[t] == x[t]:
            e = a * x[t] + (1.0 - a) * e if on else x[t]
            on = True
            out[t] = e
    return out


@_jit
def _spread_of_emas(x, fast, slow):
    """(EMA(x, fast) - EMA(x, slow)) / EMA(x, fast), known where x is."""
    ef, es = _ema(x, fast), _ema(x, slow)
    out = np.full(len(x), np.nan)
    for t in range(len(x)):
        if ef[t] == ef[t] and ef[t] != 0.0:
            out[t] = (ef[t] - es[t]) / ef[t]
    return out


@_jit
def _indicators_impl(P, H, L, V, w):
    """28 x D x K, NaN where unknown (a window that reaches before the coin's first day or holds an unknown day; a zero
    denominator). w: the windows in the order of WINDOW_KEYS."""
    D, K = P.shape
    out = np.full((28, D, K), np.nan)
    n_rsi, n_srsi, n_k, n_d, n_cci = w[0], w[1], w[2], w[3], w[4]
    fast, slow, n_sig, n_ch, n_b = w[12], w[13], w[14], w[15], w[16]
    for k in range(K):
        p, h, lo, v = P[:, k].copy(), H[:, k].copy(), L[:, k].copy(), V[:, k].copy()
        rsi = np.full(D, np.nan)
        stk = np.full(D, np.nan)
        typ = (p + h + lo) / 3.0
        macd = _spread_of_emas(p, fast, slow)
        vmacd = _spread_of_emas(v, fast, slow)
        smacd = _ema(macd, n_sig)
        svmacd = _ema(vmacd, n_sig)
        for d in range(D):
            if d >= n_rsi:                                     # rsi: the closes of days d - n .. d
                g, s, ok = 0.0, 0.0, True
                for u in range(d - n_rsi + 1, d + 1):
                    c = p[u] - p[u - 1]
                    if c != c:
                        ok = False
                    elif c > 0.0:
                        g += c
                    else:
                        s -= c
                mg, ml = g / n_rsi, s / n_rsi
                if ok and ml > 0.0:
                    rsi[d] = 100.0 - 100.0 / (1.0 + mg / ml)
            out[0, d, k] = rsi[d]
            if d >= n_srsi - 1:                                # stochRSI
                a, b, ok = np.inf, -np.inf, True
                for u in range(d - n_srsi + 1, d + 1):
                    if rsi[u] != rsi[u]:
                        ok = False
                    if rsi[u] < a:
                        a = rsi[u]
                    if rsi[u] > b:
                        b = rsi[u]
                if ok and b > a:
                    out[1, d, k] = (rsi[d] - a) / (b - a)
            if d >= n_k - 1:                                   # stochK
                a, b, ok = np.inf, -np.inf, True
                for u in range(d - n_k + 1, d + 1):
                    if p[u] != p[u]:
                        ok = False
                    if lo[u] < a:
                        a = lo[u]
                    if h[u] > b:
                        b = h[u]
                if ok and b > a:
                    stk[d] = (p[d] - a) / (b - a)
            out[2, d, k] = stk[d]
            out[3, d, k] = _mean_last(stk, d, n_d)             # stochD
            m = _mean_last(typ, d, n_cci)                      # cci
            if m == m:
                dev = 0.0
                for u in range(d - n_cci + 1, d + 1):
                    dev += abs(typ[u] - m)
                if dev > 0.0:
                    out[4, d, k] = (typ[d] - m) / (0.015 * dev)
            for j in range(7):                                 # sma_3d .. 200d, volsma_3d .. 200d
                m = _mean_last(p, d, w[5 + j])
                if m == m:
                    out[5 + j, d, k] = m / p[d]
                m = _mean_last(v, d, w[5 + j])
                if m == m and v[d] > 0.0:
                    out[14 + j, d, k] = m / v[d]
            out[12, d, k] = macd[d]
            out[13, d, k] = macd[d] - smacd[d]
            out[21, d, k] = vmacd[d]
            out[22, d, k] = vmacd[d] - svmacd[d]
            if d >= n_ch - 1:                                  # chaikin
                a, b, ok = 0.0, 0.0, True
                for u in range(d - n_ch + 1, d + 1):
                    if not h[u] > lo[u]:                       # also where the day is unknown
                        ok = False
                    else:
                        a += ((p[u] - lo[u]) - (h[u] - p[u])) / (h[u] - lo[u]) * v[u]
                        b += v[u]
                if ok and b > 0.0:
                    out[23, d, k] = a / b
            m = _mean_last(p, d, n_b)                          # boll_low, boll_mid, boll_high, boll_width
            if m == m:
                s = 0.0
                for u in range(d - n_b + 1, d + 1):
                    s += (p[u] - m) * (p[u] - m)
                sd = np.sqrt(s / (n_b - 1))
                a, c, b = (m - 2.0 * sd) / p[d], m / p[d], (m + 2.0 * sd) / p[d]
                out[24, d, k], out[25, d, k], out[26, d, k], out[27, d, k] = a, c, b, (b - a) / c
    return out


def indicators(daily: tuple, p: dict) -> np.ndarray:
    P, H, L, V = (np.ascontiguousarray(x, dtype=np.float64) for x in daily)
    return _indicators_impl(P, H, L, V, np.array([int(p[k]) for k in WINDOW_KEYS], dtype=np.int64))


# ---------------------------------------------------------------- ranks over the names in play
@_jit
def _ranks_impl(X, inp):
    """X: N x J x K values at the decisions; inp: N x K names in play. Average ranks 1 .. m over the names in play with
    a known value, mapped linearly to [-0.5, 0.5]; 0 (the middle) where the value is unknown, where only one name has a
    value, and for a name not in play."""
    N, J, K = X.shape
    Z = np.zeros((N, J, K))
    idx = np.empty(K, np.int64)
    for n in range(N):
        for j in range(J):
            m = 0
            for k in range(K):
                if inp[n, k] and X[n, j, k] == X[n, j, k]:
                    idx[m] = k
                    m += 1
            if m < 2:
                continue
            for a in range(m):
                x = X[n, j, idx[a]]
                less, same = 0, 0
                for b in range(m):
                    y = X[n, j, idx[b]]
                    if y < x:
                        less += 1
                    elif y == x:
                        same += 1
                Z[n, j, idx[a]] = (less + (same + 1) / 2.0 - 1.0) / (m - 1.0) - 0.5
    return Z


# ---------------------------------------------------------------- the elastic net (step 2)
@_jit
def _sweep(G_, c, l1, l2, b, q):
    """One cyclic sweep of coordinate descent on 0.5 b'Gb - c'b + l1 |b|_1 + 0.5 l2 |b|^2 (q = Gb kept up to date).
    Returns the largest change of a coefficient. A column without spread (G[j, j] = 0) stays 0."""
    big = 0.0
    for j in range(len(b)):
        if G_[j, j] == 0.0:
            continue
        g = c[j] - q[j] + G_[j, j] * b[j]
        if g > l1:
            x = (g - l1) / (G_[j, j] + l2)
        elif g < -l1:
            x = (g + l1) / (G_[j, j] + l2)
        else:
            x = 0.0
        d = x - b[j]
        if d != 0.0:
            b[j] = x
            for m in range(len(b)):
                q[m] += G_[j, m] * d
            if abs(d) > big:
                big = abs(d)
    return big


@_jit
def _exact_step(G_, c, l1, l2, b, q):
    """Between sweeps: the exact minimiser on the present support with the present signs (a Cholesky solve), or as far
    towards it as every sign holds (the coefficient that reaches 0 is set to 0). It never raises the objective; it is
    there because plain sweeps crawl where two columns are alike (sma_20d and boll_mid are the same column). Returns the
    largest change; q is recomputed from b."""
    p = len(b)
    idx = np.empty(p, np.int64)
    m = 0
    for j in range(p):
        if b[j] != 0.0:
            idx[m] = j
            m += 1
    if m == 0:
        return 0.0
    A = np.empty((m, m))
    x = np.empty(m)
    for u in range(m):
        for v in range(u + 1):
            A[u, v] = G_[idx[u], idx[v]]
        A[u, u] += l2
        x[u] = c[idx[u]] - (l1 if b[idx[u]] > 0.0 else -l1)
    for u in range(m):
        for v in range(u + 1):
            s = A[u, v]
            for z in range(v):
                s -= A[u, z] * A[v, z]
            if u == v:
                if s <= 1e-14:
                    return 0.0                                 # not positive definite at this precision: sweeps only
                A[u, u] = np.sqrt(s)
            else:
                A[u, v] = s / A[v, v]
    for u in range(m):
        for z in range(u):
            x[u] -= A[u, z] * x[z]
        x[u] /= A[u, u]
    for u in range(m - 1, -1, -1):
        for z in range(u + 1, m):
            x[u] -= A[z, u] * x[z]
        x[u] /= A[u, u]
    step, hit = 1.0, -1
    for u in range(m):
        o = b[idx[u]]
        if o * x[u] <= 0.0:
            t = o / (o - x[u])
            if t < step:
                step, hit = t, u
    big = 0.0
    for u in range(m):
        o = b[idx[u]]
        nw = x[u] if hit < 0 else (0.0 if u == hit else o + step * (x[u] - o))
        b[idx[u]] = nw
        if abs(nw - o) > big:
            big = abs(nw - o)
    for j in range(p):
        s = 0.0
        for u in range(m):
            s += G_[j, idx[u]] * b[idx[u]]
        q[j] = s
    return big


@_jit
def _enet_path(G_, c, lam, alpha, tol):
    """The elastic net's coefficients at every penalty of lam (from the largest down, warm starts): coordinate descent,
    with exact steps between sweeps, until neither an exact step nor the full sweep after it moves any coefficient by
    tol. Returns (coefficients L x p, converged)."""
    p = len(c)
    B = np.zeros((len(lam), p))
    b, q = np.zeros(p), np.zeros(p)
    good = True
    for i in range(len(lam)):
        l1, l2 = lam[i] * alpha, lam[i] * (1.0 - alpha)
        done = False
        for _ in range(5000):
            for _ in range(5):
                if _sweep(G_, c, l1, l2, b, q) < tol:
                    break
            d1 = _exact_step(G_, c, l1, l2, b, q)
            d2 = _sweep(G_, c, l1, l2, b, q)
            if d1 < tol and d2 < tol:
                done = True
                break
        good = good and done
        B[i] = b
    return B, good


@_jit
def _standardise(X):
    """Each column minus its mean over its standard deviation (1 / n); a column without spread becomes 0."""
    n, p = X.shape
    S = np.zeros((n, p))
    for j in range(p):
        lo, hi, s = X[0, j], X[0, j], 0.0
        for i in range(n):
            lo, hi = min(lo, X[i, j]), max(hi, X[i, j])
            s += X[i, j]
        if hi == lo:
            continue
        m, v = s / n, 0.0
        for i in range(n):
            v += (X[i, j] - m) * (X[i, j] - m)
        sd = np.sqrt(v / n)
        for i in range(n):
            S[i, j] = (X[i, j] - m) / sd
    return S


@_jit
def _enet_aicc(X, y, alpha, n_lam, ratio, tol):
    """Pooled elastic net of y (weekly means taken out before) on standardised columns: minimise (1 / 2n) |y - Sb|^2 +
    lambda (alpha |b|_1 + (1 - alpha) / 2 |b|^2) on n_lam penalties evenly spaced in logs from the smallest that empties
    the model down to ratio times it; the penalty with the smallest corrected AIC, n ln(RSS / n) + 2k + 2k(k + 1) /
    (n - k - 1), k = the slopes that are not zero + 1 (the larger penalty on a tie). Returns (penalties, coefficients,
    criterion, chosen row, converged)."""
    n, p = X.shape
    S = _standardise(X)
    G_, c = np.zeros((p, p)), np.zeros(p)
    yy = 0.0
    for i in range(n):
        yy += y[i] * y[i]
    yy /= n
    for j in range(p):
        for m in range(j + 1):
            s = 0.0
            for i in range(n):
                s += S[i, j] * S[i, m]
            G_[j, m] = G_[m, j] = s / n
        s = 0.0
        for i in range(n):
            s += S[i, j] * y[i]
        c[j] = s / n
    top = 0.0
    for j in range(p):
        top = max(top, abs(c[j]))
    lam, crit = np.zeros(n_lam), np.full(n_lam, np.inf)
    if not top > 0.0:
        return lam, np.zeros((n_lam, p)), crit, 0, True
    for i in range(n_lam):
        lam[i] = top / alpha * ratio ** (i / (n_lam - 1.0))
    B, good = _enet_path(G_, c, lam, alpha, tol)
    best = 0
    for i in range(n_lam):
        k, bc, bgb = 1, 0.0, 0.0
        for j in range(p):
            if B[i, j] != 0.0:
                k += 1
                bc += B[i, j] * c[j]
                s = 0.0
                for m in range(p):
                    s += G_[j, m] * B[i, m]
                bgb += B[i, j] * s
        if n - k - 1 > 0:
            crit[i] = n * np.log(yy - 2.0 * bc + bgb) + 2.0 * k + 2.0 * k * (k + 1.0) / (n - k - 1.0)
        if crit[i] < crit[best]:
            best = i
    return lam, B, crit, best, good


# ---------------------------------------------------------------- the learning of P1 (steps 1 to 3)
def full_windows(inp: np.ndarray, ret: np.ndarray, M: int, lead: int = 0) -> np.ndarray:
    """Per decision n: at least 10 names in play, and every one of the M weeks that end at decisions n - M + 1 .. n has
    at least 10 names with a return. Reads which returns are known, never their values. lead: TESTS ONLY."""
    N = len(inp)
    good = np.isfinite(ret).sum(axis=1) >= MIN_CS          # week s runs from decision s - 1 to decision s
    ok = np.zeros(N, dtype=bool)
    for n in range(N):
        a, b = n - M + 1 + lead, n + lead
        ok[n] = a >= 1 and b < N and bool(good[a:b + 1].all()) and int(inp[n].sum()) >= MIN_CS
    return ok


@_jit
def _learn_impl(Z, inp, ret, ok, M, lead, alpha, n_lam, ratio, tol):
    """Z: N x J x K ranks at the decisions; ret: N x K, the return of the week that ends at decision n for the names in
    play at decision n - 1 (NaN elsewhere). Returns (signal N x K, NaN where there is none; slopes above zero per
    decision; decisions at which there was none; converged)."""
    N, J, K = Z.shape
    A, B = np.zeros((N, J)), np.zeros((N, J))
    for n in range(1, N):                                      # step 1: one regression per week and indicator
        m, sy = 0, 0.0
        for k in range(K):
            if ret[n, k] == ret[n, k]:
                m += 1
                sy += ret[n, k]
        if m == 0:
            continue
        my = sy / m
        for j in range(J):
            sx, lo, hi = 0.0, np.inf, -np.inf
            for k in range(K):
                if ret[n, k] == ret[n, k]:
                    x = Z[n - 1, j, k]
                    sx += x
                    lo, hi = min(lo, x), max(hi, x)
            A[n, j] = my
            if hi > lo:                                        # no spread in the ranks: slope 0, intercept the mean
                mx, sxx, sxy = sx / m, 0.0, 0.0
                for k in range(K):
                    if ret[n, k] == ret[n, k]:
                        x = Z[n - 1, j, k] - mx
                        sxx += x * x
                        sxy += x * (ret[n, k] - my)
                B[n, j] = sxy / sxx
                A[n, j] = my - B[n, j] * mx
    sig = np.full((N, K), np.nan)
    nsel = np.zeros(N, np.int64)
    none = np.zeros(N, np.bool_)
    good = True
    for n in range(N):
        if not ok[n]:
            continue
        w0, w1 = n - M + 1 + lead, n + lead
        a, b = np.zeros(J), np.zeros(J)
        for j in range(J):
            for s in range(w0, w1 + 1):
                a[j] += A[s, j]
                b[j] += B[s, j]
            a[j] /= M
            b[j] /= M
        m = 0
        for s in range(w0, w1 + 1):
            for k in range(K):
                if ret[s, k] == ret[s, k]:
                    m += 1
        X, y = np.empty((m, J)), np.empty(m)
        i = 0
        for s in range(w0, w1 + 1):                            # step 2: the pool, week by week, name by name
            c, sy = 0, 0.0
            for k in range(K):
                if ret[s, k] == ret[s, k]:
                    c += 1
                    sy += ret[s, k]
            for k in range(K):
                if ret[s, k] == ret[s, k]:
                    y[i] = ret[s, k] - sy / c
                    for j in range(J):
                        X[i, j] = a[j] + b[j] * Z[s - 1, j, k]
                    i += 1
        lam, path, crit, best, conv = _enet_aicc(X, y, alpha, n_lam, ratio, tol)
        good = good and conv
        use = path[best] > 0.0                                 # step 3
        nsel[n] = np.sum(use)
        if nsel[n] == 0:
            none[n] = True
            use = np.ones(J, np.bool_)
        c = np.sum(use)
        for k in range(K):
            if inp[n, k]:
                s = 0.0
                for j in range(J):
                    if use[j]:
                        s += a[j] + b[j] * Z[n, j, k]
                sig[n, k] = s / c
    return sig, nsel, none, good


# ---------------------------------------------------------------- the volatility of P2 (the source's equation 1)
@_jit
def _ewvol_impl(r, days, com, min_known, ann):
    """Yearly volatility before each decision, per name: sqrt(ann x the weighted mean of (r(d - i) - rbar)^2), weights
    (1 - g) g^i with g / (1 - g) = com, i in calendar days from the decision's day d back, rbar the mean under the same
    weights, the weights rescaled to sum to one over the days with a known return; NaN with fewer than min_known."""
    g = com / (1.0 + com)
    out = np.full((len(days), r.shape[1]), np.nan)
    for n in range(len(days)):
        for k in range(r.shape[1]):
            sw, sr, c, w = 0.0, 0.0, 0, 1.0
            for u in range(days[n], -1, -1):
                if r[u, k] == r[u, k]:
                    sw += w
                    sr += w * r[u, k]
                    c += 1
                w *= g
            if c < min_known:
                continue
            m, sv, w = sr / sw, 0.0, 1.0
            for u in range(days[n], -1, -1):
                if r[u, k] == r[u, k]:
                    sv += w * (r[u, k] - m) * (r[u, k] - m)
                w *= g
            out[n, k] = np.sqrt(ann * sv / sw)
    return out


# ---------------------------------------------------------------- the decision rows
def week_rows(grid: pd.DatetimeIndex, unit_known: np.ndarray, step_days: int) -> np.ndarray:
    """P1's decisions: the first bar opened on a Sunday at 23:00 UTC at which the top30 unit exists (its close is Monday
    00:00), then every step_days days."""
    f = np.nonzero((grid.weekday == 6) & (grid.hour == 23) & unit_known)[0]
    return np.arange(f[0], len(grid), 24 * step_days) if len(f) else np.zeros(0, dtype=np.int64)


def month_ends(grid: pd.DatetimeIndex) -> np.ndarray:
    """The last hourly bar of every calendar month (known from the clock alone)."""
    return np.nonzero((grid + G.HOUR).month != grid.month)[0]


def month_rows(grid: pd.DatetimeIndex, unit_known: np.ndarray, look, hold_) -> tuple:
    """P2's decisions and the rows their look-back starts at: every month end from the first at which the top30 unit
    exists, looking back to the month end before; at a corner every hold_ days from that same first decision, looking
    back `look` days."""
    e = month_ends(grid)
    f = np.nonzero(unit_known[e])[0]
    if not len(f):
        return np.zeros(0, dtype=np.int64), np.zeros(0, dtype=np.int64)
    if look == "month":
        return e[f[0]:], np.r_[-1, e][f[0]:-1]
    rows = np.arange(e[f[0]], len(grid), 24 * hold_)
    return rows, rows - 24 * look


# ---------------------------------------------------------------- the context
def context(store: G.Store, leak: int = 0, closes_only: bool = False) -> dict:
    """Everything a book needs: the panel, the masks, the hourly closes, the daily bars (closes_only: the daily closes
    alone, for the books that read nothing else). leak: TESTS ONLY."""
    mem = G.membership(store) if store.arena == "T" else None
    syms = G.arena_symbols(store, mem)
    pan = G.Panel(store, syms)
    if pan.grid[0].hour != 0:
        raise ValueError("the grid must start at 00:00 UTC (daily bars)")
    ms = G.arena_masks(store, pan, mem)
    names = ("close", "high", "low", "quote_volume")
    f = {k: pan.field(k) for k in (names[:1] if closes_only else names)}
    if leak:
        f = {k: shift_ahead(x, leak) for k, x in f.items()}
    arr = [np.ascontiguousarray(f.get(k, f["close"]), dtype=np.float64) for k in names]
    daily = _daily_impl(*arr, np.ascontiguousarray(pan.usable, dtype=np.bool_), MAX_BAD_HOURS)
    if closes_only:
        daily = (daily[0], None, None, None)
    return {"panel": pan, "symbols": syms, "alive": ms["alive"], "alts": ms["alts"], "inplay": ms["inplay"],
            "unit_known": ms["unit_known"], "close": f["close"], "daily": daily, "jb": pan.col.get(BTC),
            "je": pan.col.get(ETH), "mem": mem, "arena": store.arena, "leak": leak}


def move(close: np.ndarray, rows: np.ndarray, back: np.ndarray) -> np.ndarray:
    """Simple return from the close of bar back[n] to the close of bar rows[n], known where both bars are usable."""
    out = np.full((len(rows), close.shape[1]), np.nan)
    ok = back >= 0
    with np.errstate(invalid="ignore", divide="ignore"):
        out[ok] = close[rows[ok]] / close[back[ok]] - 1.0
    return out


def weeks_of(ctx: dict, p: dict, lead: int = 0) -> dict:
    """P1's decisions: rows, days, names in play, the return of the week that ends at each decision for the names in
    play at its start, and whether the learning window is full."""
    rows = week_rows(ctx["panel"].grid, ctx["unit_known"], int(p["step"]))
    inp = ctx["inplay"][rows]
    ret = move(ctx["close"], rows, np.r_[-1, rows[:-1]] if len(rows) else rows)
    ret[1:][~inp[:-1]] = np.nan
    return {"rows": rows, "days": rows // 24, "inp": inp, "ret": ret, "ok": full_windows(inp, ret, int(p["M"]), lead)}


def p1_span_start(store: G.Store):
    """00:00 of the first day on which P1's default can hold a book: the day after its first decision with a full
    learning window (from the masks and from which closes exist; no value is read). None if there is none."""
    ctx = context(store, closes_only=True)
    w = weeks_of(ctx, params_for("P1", "default"))
    n = np.nonzero(w["ok"])[0]
    return None if not len(n) else ctx["panel"].grid[w["rows"][n[0]]] + G.HOUR


# ---------------------------------------------------------------- the books
def fifths(x: np.ndarray, share: float) -> np.ndarray:
    """+0.5 / q on the q = floor(n x share) names with the highest x, -0.5 / q on the q lowest, of the n names with a
    known x. One order for both ends: x from high to low, ties by name (the columns are in name order)."""
    w = np.zeros(len(x))
    known = [k for k in range(len(x)) if np.isfinite(x[k])]
    order = sorted(known, key=lambda k: -x[k])                 # stable: equal values stay in name order
    q = int(math.floor(len(order) * share + 1e-9))
    if q > 0:
        w[order[:q]], w[order[-q:]] = 0.5 / q, -0.5 / q
    return w


def _finish(ctx: dict, rows: np.ndarray, targets: np.ndarray, label: str, p: dict, extra: dict) -> tuple:
    alive = ctx["inplay"]
    tg = UP.uweights(targets) if len(rows) else targets
    W = hold(tg, rows, HOLD_TO_NEXT, alive, False)
    if label == "late":
        W = late_copy(W, alive, False)
    det = {"params": p, "panel": ctx["panel"], "rows": rows, "targets": tg, "alive": alive, "joint": False,
           "H": HOLD_TO_NEXT, "late_lag": LATE_LAG_H if label == "late" else None}
    det.update(extra)
    return W, ctx["symbols"], ctx["panel"].grid, det


def build_ctrend(store: G.Store, run: str, label: str, leak: int = 0, lead: int = 0) -> tuple:
    """P1. lead (TESTS ONLY): the learning window ends with the running week instead of the past one."""
    p = params_for(run, label)
    ctx = context(store, leak=leak)
    wk = weeks_of(ctx, p, lead)
    N, K = len(wk["rows"]), len(ctx["symbols"])
    tg = np.zeros((N, K))
    nsel, none = np.zeros(N, dtype=np.int64), np.zeros(N, dtype=bool)
    if wk["ok"].any():
        X = np.ascontiguousarray(np.moveaxis(indicators(ctx["daily"], p)[:, wk["days"]], 0, 1))
        inp = np.ascontiguousarray(wk["inp"], dtype=np.bool_)
        Z = _ranks_impl(X, inp)
        sig, nsel, none, good = _learn_impl(Z, inp, np.ascontiguousarray(wk["ret"]), wk["ok"], int(p["M"]), lead,
                                            ENET_ALPHA, ENET_N, ENET_RATIO, ENET_TOL)
        if not good:
            raise RuntimeError("the elastic net did not converge")
        for n in np.nonzero(wk["ok"])[0]:
            tg[n] = fifths(sig[n], float(p["share"]))
    return _finish(ctx, wk["rows"], tg, label, p, {"decided": wk["ok"], "learn": {"n_selected": nsel, "none": none}})


def build_mom(store: G.Store, run: str, label: str, leak: int = 0) -> tuple:
    """C-P1: P1's decisions (those with a full learning window), names and shares, sorted on the past 21-day return."""
    p = params_for(run, label)
    ctx = context(store, leak=leak, closes_only=True)
    wk = weeks_of(ctx, p)
    P, m = ctx["daily"][0], int(p["mom"])
    tg = np.zeros((len(wk["rows"]), len(ctx["symbols"])))
    dec = wk["ok"].copy()
    for n in np.nonzero(wk["ok"])[0]:
        d = wk["days"][n]
        with np.errstate(invalid="ignore", divide="ignore"):
            x = np.where(wk["inp"][n], P[d] / P[d - m] - 1.0, np.nan)
        if np.isfinite(x).sum() >= MIN_CS:
            tg[n] = fifths(x, float(p["share"]))
        else:
            dec[n] = False
    return _finish(ctx, wk["rows"], tg, label, p, {"decided": dec})


def build_tsmom(store: G.Store, run: str, label: str, leak: int = 0) -> tuple:
    """P2 and C-P2: every name in play with a known side and volatility at side x (target / sigma) / their number."""
    p = params_for(run, label)
    ctx = context(store, leak=leak, closes_only=True)
    rows, back = month_rows(ctx["panel"].grid, ctx["unit_known"], p["look"], p["hold"])
    inp = ctx["inplay"][rows]
    past = move(ctx["close"], rows, back)
    vol = _ewvol_impl(np.ascontiguousarray(daily_returns(ctx["daily"][0])), rows // 24, float(p["com"]),
                      int(p["min_known"]), ANN_DAYS)
    tg = np.zeros((len(rows), len(ctx["symbols"])))
    dec = np.zeros(len(rows), dtype=bool)
    for n in range(len(rows)):
        use = inp[n] & np.isfinite(past[n]) & np.isfinite(vol[n]) & (np.nan_to_num(vol[n]) > 0.0)
        if inp[n].sum() < MIN_CS or not use.any():
            continue
        side = np.sign(past[n, use]) if spec(run)["side"] == "sign" else np.ones(int(use.sum()))
        tg[n, use] = side * (float(p["target"]) / vol[n, use]) / int(use.sum())
        dec[n] = True
    return _finish(ctx, rows, tg, label, p, {"decided": dec})


# ---------------------------------------------------------------- one evaluation's weights
def build(store: G.Store, run: str, label: str = "default", leak: int = 0, lead: int = 0) -> tuple:
    """(W on the panel grid, symbols, grid, detail) of one evaluation: run in HYPS or CONTROLS, label in LABELS.
    leak, lead (TESTS ONLY, never used by the runner): every price and volume read `leak` rows AHEAD; P1 learns from the
    running week."""
    sp = spec(run)
    if label not in LABELS:
        raise ValueError(label)
    if sp["kind"] == "slot":
        raise NotFiled(f"{run}: the second assistant's slot is not filed")
    if store is None or store.arena != sp["arena"]:
        raise ValueError(f"{run} needs a store of arena {sp['arena']}")
    if sp["kind"] == "ctrend":
        return build_ctrend(store, run, label, leak=leak, lead=lead)
    if sp["kind"] == "mom":
        return build_mom(store, run, label, leak=leak)
    if sp["kind"] == "tsmom":
        return build_tsmom(store, run, label, leak=leak)
    raise ValueError(sp["kind"])


# ================================================================ stage 1b: the second assistant's two rules
# notes/gen013_published_gemini.md (sha256 9b1204cf796337b4130f2c678ccb6caf86fa043e6197016bf0c206ecb92cd403): items 3,
# 4, 7 and 9 of "Rule G1" and of "Rule G2", word for word, with the coordinator's rulings of stage 1b (PLAN.md, 5.3 and
# 5.4).
# Every function above this line is version 1's, byte for byte; nothing below is used by P1, P2, C-P1 or C-P2 except the
# two dispatchers at the end, which hand those runs to version 1's functions.
PAIRS_SEED = 42                                       # C-G1's one generator (its item 9)
SIGMA_MIN = 1e-12                                     # a pair without spread is no pair (its item 4)
CUT_EVERY_DAYS = 7                                    # G2: every seventh daily decision row is a truncation cut


def first_hour(ctx: dict):
    """Hour 0 of G1's schedule: the row of the first hour of arena T's span (from the masks), or None."""
    g, t = ctx["panel"].grid, G.t_span_start(ctx["panel"].store, ctx["mem"])
    return None if t is None else int((t - g[0]) / G.HOUR)


@_jit
def _distances_impl(close, t0, n_form, names):
    """For every pair a < b of the given columns (name order, so the pairs run in lexicographic order): the sum over the
    formation hours u = t0 .. t0 + n_form - 1 of (P_a - P_b)^2, P = log(close(u) / close(t0))."""
    m = len(names)
    P = np.empty((n_form, m))
    for a in range(m):
        for u in range(n_form):
            P[u, a] = np.log(close[t0 + u, names[a]] / close[t0, names[a]])
    out = np.empty(m * (m - 1) // 2)
    n = 0
    for a in range(m):
        for b in range(a + 1, m):
            s = 0.0
            for u in range(n_form):
                s += (P[u, a] - P[u, b]) * (P[u, a] - P[u, b])
            out[n] = s
            n += 1
    return out


@_jit
def _pair_states_impl(close, play, t0, first, last, i, j, sigma, tau, legs):
    """The state of one pair at the close of every trading hour first .. last (its item 7), counted into legs: state -1
    holds -1 leg of i and +1 leg of j, state +1 the mirror. z = (P_i - P_j) / sigma. From 0: z > tau opens -1, z < -tau
    opens +1, only with both legs in play (ruling 2). From -1: z <= 0 closes; from +1: z >= 0 closes; a leg out of play
    closes either. At `last`: 0. Returns (openings, hours held)."""
    state, opened, held = 0, 0, 0
    for t in range(first, min(last, close.shape[0] - 1) + 1):
        if t == last or not (play[t, i] and play[t, j]):
            state = 0
        else:
            z = (np.log(close[t, i] / close[t0, i]) - np.log(close[t, j] / close[t0, j])) / sigma
            if state == 0:
                if z > tau:
                    state = -1
                    opened += 1
                elif z < -tau:
                    state = 1
                    opened += 1
            elif (state == -1 and z <= 0.0) or (state == 1 and z >= 0.0):
                state = 0
        if state != 0:
            legs[t, i] += state
            legs[t, j] -= state
            held += 1
    return opened, held


def build_pairs(store: G.Store, run: str, label: str, leak: int = 0, lead: int = 0) -> tuple:
    """G1 (and C-G1): blocks b = 0, 1, ... from hour 0; formation hours L_trade b .. L_trade b + L_form - 1; the coins
    in play (BTCUSDT apart) with a close at every formation hour; the K = min(20, number of pairs) pairs with the
    smallest distance (ties by name) or, for C-G1, K pairs drawn from the same pairs without replacement by one
    generator in block order; trading hours L_trade b + L_form .. + L_trade - 1, flat from the last; every leg 1 / (2K)
    of equity.
    lead (TESTS ONLY): the pairs are chosen by their distance over the TRADING hours to come."""
    p = params_for(run, label)
    ctx = context(store, leak=leak, closes_only=True)
    close, play = np.ascontiguousarray(ctx["close"]), np.ascontiguousarray(ctx["alts"])
    Tn, L, M, h0 = len(close), int(p["L_form"]), int(p["L_trade"]), first_hour(ctx)
    W, legs = np.zeros(close.shape), np.zeros(close.shape, dtype=np.int64)
    rng, random_pairs = np.random.default_rng(PAIRS_SEED), spec(run)["choose"] == "random"
    blocks, rows = [], []
    for t0 in range(0 if h0 is None else h0, 0 if h0 is None else Tn - L, M):
        first, last = t0 + L, t0 + L + M - 1
        form = slice(t0, first)
        with np.errstate(invalid="ignore"):
            names = np.nonzero(play[form].all(axis=0) & (close[form] > 0.0).all(axis=0))[0]
        a, b = np.triu_indices(len(names), 1)
        d = _distances_impl(close, t0, L, names)
        sigma = np.sqrt(d / L)
        key = d
        if lead:                                               # an unknown close makes the pair's key unknown
            key = np.full(len(d), np.nan) if last >= Tn else _distances_impl(close[t0:last + 1], 0, L + M, names) - d
        pairs = np.nonzero((sigma > SIGMA_MIN) & np.isfinite(key))[0]      # the eligible pairs, in lexicographic order
        K = min(int(p["K"]), len(pairs))
        if random_pairs:
            pick = pairs[rng.choice(len(pairs), size=K, replace=False)] if K else pairs
        else:
            pick = pairs[np.argsort(key[pairs], kind="stable")[:K]]
        n_open, hours = 0, 0
        for n in pick:
            o, h = _pair_states_impl(close, play, t0, first, last, names[a[n]], names[b[n]], sigma[n], float(p["tau"]),
                                     legs)
            n_open, hours = n_open + o, hours + h
        if K:
            W[first:last + 1] = legs[first:last + 1] / (2.0 * K)
        blocks.append({"t0": t0, "coins": len(names), "eligible_pairs": len(pairs), "K": K, "openings": n_open,
                       "pair_hours": hours, "pairs": [(int(names[a[n]]), int(names[b[n]])) for n in pick]})
        rows += [first] + ([last] if last < Tn else [])
    W = UP.uweights(W)
    if label == "late":
        W = late_copy(W, play, False)
    det = {"params": p, "panel": ctx["panel"], "rows": np.array(rows, dtype=np.int64), "second": "pairs", "play": play,
           "close": ctx["close"], "random": random_pairs, "blocks": blocks,
           "late_lag": LATE_LAG_H if label == "late" else None}
    return W, ctx["symbols"], ctx["panel"].grid, det


@_jit
def _crossover_impl(P, play, p, q, k):
    """dir of every coin after every daily close D (its item 7, in its order): not in play: dir = rem = 0; else, with
    the q + 1 daily closes D - q .. D known: the timer first (rem - 1; dir 0 when rem reaches 0), then the crossover:
    MA_p at or below MA_q the day before and above it now: +1 for k days; at or above, then below: -1 for k days.
    Without those closes: dir = rem = 0. Returns (dir, crossovers up, crossovers down)."""
    D, K = P.shape
    out = np.zeros((D, K))
    up, down = np.zeros((D, K), np.bool_), np.zeros((D, K), np.bool_)
    for i in range(K):
        x = P[:, i].copy()
        side, rem = 0.0, 0
        for d in range(D):
            known = play[d, i] and _mean_last(x, d, q + 1) == _mean_last(x, d, q + 1)
            if not known:
                side, rem = 0.0, 0
                continue
            if rem > 0:
                rem -= 1
                if rem == 0:
                    side = 0.0
            s0, l0 = _mean_last(x, d - 1, p), _mean_last(x, d - 1, q)
            s1, l1 = _mean_last(x, d, p), _mean_last(x, d, q)
            if s0 <= l0 and s1 > l1:
                side, rem = 1.0, k
                up[d, i] = True
            elif s0 >= l0 and s1 < l1:
                side, rem = -1.0, k
                down[d, i] = True
            out[d, i] = side
    return out, up, down


def build_crossover(store: G.Store, run: str, label: str, leak: int = 0) -> tuple:
    """G2 (and C-G2): at every daily close (the 23:00 bar) each name in play gets its dir (_crossover_impl); on the rows
    from that close to the next one a name in play holds dir / N(t), N(t) the names in play at that row, any other 0.
    C-G2: the same holdings, always long (|w|)."""
    p = params_for(run, label)
    ctx = context(store, leak=leak, closes_only=True)
    play, P = ctx["inplay"], ctx["daily"][0]
    Tn = len(play)
    dirs, up, down = _crossover_impl(np.ascontiguousarray(P), np.ascontiguousarray(play[23::24][:len(P)]), int(p["p"]),
                                     int(p["q"]), int(p["k"]))
    day = (np.arange(Tn) + 1) // 24 - 1                        # the last day whose 23:00 bar has closed at this row
    held = np.where((day >= 0)[:, None], dirs[np.maximum(day, 0)] if len(P) else 0.0, 0.0)
    N = np.maximum(play.sum(axis=1), 1)[:, None]
    W = np.where(play, held / N, 0.0)
    if spec(run)["side"] == "long":
        W = np.abs(W)
    W = UP.uweights(W)
    if label == "late":
        W = late_copy(W, play, False)
    start = np.nonzero((ctx["panel"].grid.hour == 23) & ctx["unit_known"])[0]
    rows = np.arange(start[0], Tn, 24 * CUT_EVERY_DAYS) if len(start) else np.zeros(0, dtype=np.int64)
    det = {"params": p, "panel": ctx["panel"], "rows": rows, "second": "crossover", "play": play, "close": ctx["close"],
           "long_only": spec(run)["side"] == "long", "up": up, "down": down,
           "late_lag": LATE_LAG_H if label == "late" else None}
    return W, ctx["symbols"], ctx["panel"].grid, det


# ---------------------------------------------------------------- the dispatchers (stage 1b)
params_own, build_own = params_for, build             # version 1's, for P1, P2, their controls and the empty slot


def params_for(run: str, label: str) -> dict:  # noqa: F811
    """Version 1's params_for for P1, P2 and their controls; for G1, G2 and theirs the defaults, and the corners as its
    items 7 file them."""
    sp = spec(run)
    if sp["kind"] not in ("pairs", "crossover"):
        return params_own(run, label)
    return dict(sp["params"], **({} if label in ("default", "late") else sp[label]))


def build(store: G.Store, run: str, label: str = "default", leak: int = 0, lead: int = 0) -> tuple:  # noqa: F811
    """(W on the panel grid, symbols, grid, detail) of one evaluation: version 1's build for P1, P2, their controls and
    the empty slot; build_pairs for G1 and C-G1, build_crossover for G2 and C-G2. leak, lead: TESTS ONLY."""
    kind = spec(run)["kind"]
    if kind not in ("pairs", "crossover"):
        return build_own(store, run, label, leak=leak, lead=lead)
    if label not in LABELS:
        raise ValueError(label)
    if store is None or store.arena != "T":
        raise ValueError(f"{run} needs a store of arena T")
    if kind == "pairs":
        return build_pairs(store, run, label, leak=leak, lead=lead)
    if lead:
        raise ValueError("lead: only for P1, G1 and C-G1")
    return build_crossover(store, run, label, leak=leak)
