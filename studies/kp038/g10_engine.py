"""KP-038, generation 10, round 1: THE ARRAY ENGINE. NOT kernel code; nothing in omr/ imports it.

The kernel's core engine (omr/engine.py, _core_impl, the engine of unit core) written again for ONE name, on arrays,
with the same order of floating-point operations, so that its per-row net returns equal the kernel's (checked on
every real DEV row by g10_harness.py before the freeze, and on made-up rows by g10_synthetic_tests.py):

  at every row j of a run (bars indexed by open time; the target executed at row j was decided at row j - 1):
    1. mark to the open: h *= O[j] / O[j - 1]; equity += the change      (not at the run's first row)
    2. funding: equity -= h x rate[j]   (rate settled at that open, 0 when no settlement); pre[j] = equity
    3. rebalance when |tgt[j] - h / equity| > band (0.01): notional = |tgt[j] x equity - h|, cost = notional x
       cost_rate, equity -= cost, h = tgt[j] x equity
    4. liquidation flag when the worst intrabar equity is at most 2.5% of the gross (a flag only)
  The run starts flat with equity 1.0; equity at or below 0 ends it (0 afterwards).

The band makes holdings path dependent, so the engine is a compiled loop over the arrays (numba, as the kernel's own
core), not a closed-form vector formula. daily_sharpe(pre, equity, n_days) is omr.engine.daily_returns followed by
omr.stats.sharpe for a run that starts at a 00:00 row and spans whole days (mean / std(ddof=1) x sqrt(365); 0 when
the standard deviation is under 1e-12).
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from omr import constants as C  # noqa: E402

try:
    import numba
    HAVE_NUMBA = True
except Exception:  # pragma: no cover
    HAVE_NUMBA = False

COST = C.COST_RATE                 # 7.5 bps per side (unit core)
BAND = C.REBALANCE_BAND            # 0.01
LIQ = C.LIQUIDATION_FRAC           # 0.025
SQRT_ANN = math.sqrt(C.PERIODS_PER_YEAR)
SD_TOL = 1e-12


def _njit(f):
    return numba.njit(cache=False, nogil=True)(f) if HAVE_NUMBA else f


def _core1_impl(op, fr, dn, up, tgt, cost_rate, band, liq_frac):
    T = op.shape[0]
    equity = np.zeros(T)
    pre = np.zeros(T)
    net = np.zeros(T)
    ev_idx = np.empty(T, np.int64)
    ev_turn = np.empty(T)
    ev_cost = np.empty(T)
    n_ev = 0
    h = 0.0
    eq = 1.0
    funding_paid = 0.0
    liq_idx = -1
    dead = False
    for t in range(T):
        if dead:
            continue
        if t > 0:
            pnl = 0.0
            if h != 0.0:
                nv = h * (op[t] / op[t - 1])
                pnl += nv - h
                h = nv
            eq += pnl
        pay = 0.0
        p = h * fr[t]
        if p > 0.0:
            pay += p * 1.0
        elif p < 0.0:
            pay += p * 1.0
        eq -= pay
        funding_paid += pay
        if eq <= 0.0:
            dead = True
            if liq_idx < 0:
                liq_idx = t
            continue
        pre[t] = eq
        if abs(tgt[t] - h / eq) > band:
            notional = 0.0
            notional += abs(tgt[t] * eq - h)
            cost = notional * cost_rate
            eq2 = eq - cost
            h = tgt[t] * eq2
            ev_idx[n_ev] = t
            ev_turn[n_ev] = notional / eq
            ev_cost[n_ev] = cost
            n_ev += 1
            eq = eq2
        g = 0.0
        n = 0.0
        worst = eq
        g += abs(h)
        n += h
        if h > 0.0:
            worst += h * (dn[t] - 1.0)
        elif h < 0.0:
            worst += h * (up[t] - 1.0)
        if g > 0.0 and worst <= liq_frac * g + 1e-12 * g and liq_idx < 0:
            liq_idx = t
        equity[t] = eq
        net[t] = n / eq
    return equity, pre, net, ev_idx[:n_ev], ev_turn[:n_ev], ev_cost[:n_ev], funding_paid, liq_idx


def _daily_sharpe_impl(pre, equity, n_days):
    """omr.engine.daily_returns + omr.stats.sharpe for a run starting at 00:00 and spanning n_days whole days."""
    vals = np.empty(n_days)
    ends = np.empty(n_days)
    for d in range(n_days):
        vals[d] = pre[24 * d]
    vals[0] = 1.0
    for d in range(n_days - 1):
        ends[d] = vals[d + 1]
    ends[n_days - 1] = equity[24 * n_days - 1]
    r = np.empty(n_days)
    for d in range(n_days):
        if vals[d] > 0.0:
            x = ends[d] / vals[d] - 1.0
        elif ends[d] > 0.0:
            x = np.inf
        else:
            x = 0.0
        if not np.isfinite(x):
            x = -1.0
        r[d] = x
    if n_days < 2:
        return 0.0
    s = 0.0
    for d in range(n_days):
        s += r[d]
    m = s / n_days
    q = 0.0
    for d in range(n_days):
        q += (r[d] - m) * (r[d] - m)
    sd = math.sqrt(q / (n_days - 1))
    if not np.isfinite(sd) or sd < 1e-12:
        return 0.0
    return m / sd * math.sqrt(365.0)


_core1 = _njit(_core1_impl)
daily_sharpe = _njit(_daily_sharpe_impl)


def run1(op, fr, dn, up, tgt, cost_rate: float = COST, band: float = BAND, liq_frac: float = LIQ) -> dict:
    """One name on aligned 1-d arrays; tgt[j] is the target executed at row j. Returns the run as a dict."""
    op, fr, dn, up, tgt = (np.ascontiguousarray(np.asarray(x, dtype=np.float64)) for x in (op, fr, dn, up, tgt))
    if not (op.shape == fr.shape == dn.shape == up.shape == tgt.shape) or op.ndim != 1:
        raise ValueError("engine inputs must be 1-d arrays of one length")
    if not np.all(np.isfinite(tgt)) or np.any(np.abs(tgt) > 1.0):
        raise ValueError("targets must be finite and within [-1, 1]")
    if not (np.all(np.isfinite(op)) and np.all(op > 0)):
        raise ValueError("open prices must be finite and > 0")
    if not (np.all(np.isfinite(fr)) and np.all(np.isfinite(dn)) and np.all(np.isfinite(up))):
        raise ValueError("funding and liquidation ratios must be finite")
    out = _core1(op, fr, dn, up, tgt, float(cost_rate), float(band), float(liq_frac))
    return {"equity": out[0], "pre": out[1], "net": out[2], "ev_idx": out[3], "ev_turn": out[4], "ev_cost": out[5],
            "funding_paid": float(out[6]), "liq_idx": int(out[7])}


def net_returns(equity: np.ndarray) -> np.ndarray:
    """Per-row net returns of a run: equity[j] / equity[j - 1] - 1, with equity before the first row = 1.0."""
    e = np.asarray(equity, dtype=np.float64)
    prev = np.r_[1.0, e[:-1]]
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.where(prev > 0, e / np.where(prev > 0, prev, 1.0) - 1.0, 0.0)
