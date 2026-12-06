"""KP-040, generation 12, round 1: THE BOOKS (generations/gen012/PLAN.md, sections 4 to 6). NOT kernel code.

The helpers (logret, prior_window_sum, window_sum_incl, basket_return, the hold of a whole-book target, the late copy,
the corners) are COPIED from studies/kp039/g11_signals.py (not imported); the hypotheses, their controls and the
per-name EVENT book are new. Nothing here prints a value.

Registered (defaults; the corners move every horizon and threshold to 0.8 x and 1.2 x: a threshold times f rounded to
10 decimals; a hold H rounded half up and clipped to 1..480 hours; a window rounded half up):
  H1 kp040_h1_t_dump_bounce        arena T  THE DAY-TRADING SETUP. Per alt: at the close of an hour in which the alt's
                                            return net of the other alts (its residual to the equal-weight basket of the
                                            other alts in play, beta over the W hours before) is at least k times that
                                            residual's RMS over the W hours before, take the other side (buy the dumped
                                            coin, short the pumped coin), EVENT_SIZE of equity, hedged with beta times as
                                            much of the other alts in play, equally, for H hours.    k 5.0  H 24  W 720
  H2 kp040_h2_t_style_momentum     arena T  The alt factor beyond BTC (the equal-weight alt basket's hourly return minus
                                            its beta to BTC times BTC's), summed over the last H hours, at least k times
                                            that sum's RMS over the W hours before: hold the alt basket against BTC
                                            (beta-hedged, gross 1) in its direction for H hours.     k 2.0  H 72  W 720
  H3 kp040_h3_t_volume_breakout    arena T  Per alt: the hour's close above the highest (below the lowest) close of the
                                            L hours before, on a quote volume at least k times its RMS over those L hours:
                                            follow the break, EVENT_SIZE of equity, hedged with as much of the other alts,
                                            equally, for H hours.                                    k 3.0  L 168 H 24
  The second assistant's three (notes/gen012_inventions_gemini.md, sha256 d53c60a7...1ca1655; stage 1b, coded word
  for word with the coordinator's readings: a per-column TIMER: if |z| > tau then dir = sign, rem = H; else if rem > 0
  then rem -= 1 and dir = 0 when rem reaches 0; an unknown z is no trigger; the weights on every row from dir):
  G1 kp040_g1_t_altbtc_band_fade   arena T  per coin: z = the coin's log price against BTC minus its W-hour mean, over
                                            its W-hour RMS (both windows include the hour); |z| > tau: dir = -sign(z)
                                            for H hours (reset when the coin leaves the arena); raw_i = dir_i, BTC
                                            -sum raw_i, all divided by the gross.                    W 48  tau 2.0  H 24
  G2 kp040_g2_t_eth_bellwether     arena T  z = ETH's hourly log return minus BTC's, over that spread's W-hour RMS
                                            (the window includes the hour); |z| > tau: dir = sign(z) for H hours;
                                            +0.5 dir / N_t on the other alts in play, -0.5 dir BTC.  W 168 tau 3.0  H 24
  G3 kp040_g3_e_ethbtc_quantile_breakout  arena E  log(ETH / BTC) above its W-hour (1 - q) quantile: dir = +1, below
                                            its q quantile: dir = -1, for H hours; ETH +0.5 dir, BTC -0.5 dir.
                                                                                                     W 240  q 0.05  H 72
Controls (rule 7: the same rule with its claimed ingredient taken out):
  C-H1  H1 triggered and signed by the alt's RAW hourly return in units of its own RMS (the residual taken out)
  C-H2  H2 signalled by the RAW alt basket's H-hour return (BTC's part not taken out); the same hedged position
  C-H3  H3 without the volume condition (every break of the L-hour range)
  C-G1  G1 on the coin's nominal USD log price (its text)
  C-G2  G2 with ETH replaced at each hour by the in-play alt of minimum trailing W-hour quote volume (its text)
  C-G3  G3 on ETH's nominal USD log price (its text)
Late copy (S5): W_late[t] = W[t - 720] where the name may be held at t, else 0.

THE EVENT BOOK (H1, H3 and their controls). An event (name i, decision row d, side s) holds s x EVENT_SIZE in i and
-s x EVENT_SIZE x beta / m in each of the m other alts in play at d (H1, C-H1: beta = the coin's beta to the basket of
the other alts at d; H3, C-H3: beta = 1, a dollar hedge), on rows d .. e - 1 of the weight series, e = min(d + H, the
next decision row of the same name); the whole
event goes to 0 from the first row at which i may not be held, a hedge name from the first row at which it may not be
held. A decision with fewer than 10 other alts in play is flat (it still replaces the earlier event of its name).
Events of different names add up. The kernel's weight rule (scale to gross 1) is applied to the sum.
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

import g12_panel as G  # noqa: E402

BTC, ETH = G.BTC, G.ETH
LATE_LAG_H = 720
H_MIN, H_MAX = 1, 480                                 # KP-040 rule 3: a position held from 1 hour to 20 days
MIN_CS = G.MIN_CS                                     # 10 names (the kernel's UNIVERSE_MIN_CS)
EVENT_SIZE = 0.5 / MIN_CS                             # 0.05 of equity per event leg (10 events at full size: 0.5)
LABELS = ("default", "late", "corner08", "corner12")
CORNERS = {"corner08": 0.8, "corner12": 1.2}

HYPS = {
    "H1": {"name": "kp040_h1_t_dump_bounce", "arena": "T", "kind": "event", "trigger": "residual",
           "control": "C-H1", "params": {"k": 5.0, "H": 24, "W": 720}},
    "H2": {"name": "kp040_h2_t_style_momentum", "arena": "T", "kind": "style", "signal": "residual",
           "control": "C-H2", "params": {"k": 2.0, "H": 72, "W": 720}},
    "H3": {"name": "kp040_h3_t_volume_breakout", "arena": "T", "kind": "event", "trigger": "breakout_volume",
           "control": "C-H3", "params": {"k": 3.0, "L": 168, "H": 24}},
    # The second assistant's three inventions (notes/gen012_inventions_gemini.md, sha256 d53c60a7...1ca1655, commit
    # bbd8931), coded word for word in stage 1b by the coordinator's ruling 5 (section 5.4 of the plan).
    "G1": {"name": "kp040_g1_t_altbtc_band_fade", "arena": "T", "kind": "gtimer", "sig": "altbtc_band",
           "control": "C-G1", "params": {"W": 48, "tau": 2.0, "H": 24}},
    "G2": {"name": "kp040_g2_t_eth_bellwether", "arena": "T", "kind": "gtimer", "sig": "eth_spread",
           "control": "C-G2", "params": {"W": 168, "tau": 3.0, "H": 24}},
    "G3": {"name": "kp040_g3_e_ethbtc_quantile_breakout", "arena": "E", "kind": "gtimer", "sig": "ethbtc_quantile",
           "control": "C-G3", "params": {"W": 240, "q": 0.05, "H": 72}},
}
CONTROLS = {
    "C-H1": {"name": "kp040_ctl_h1_raw_return", "arena": "T", "kind": "event", "trigger": "raw",
             "params": {"k": 5.0, "H": 24, "W": 720}},
    "C-H2": {"name": "kp040_ctl_h2_raw_basket", "arena": "T", "kind": "style", "signal": "raw",
             "params": {"k": 2.0, "H": 72, "W": 720}},
    "C-H3": {"name": "kp040_ctl_h3_no_volume", "arena": "T", "kind": "event", "trigger": "breakout",
             "params": {"k": 3.0, "L": 168, "H": 24}},
    "C-G1": {"name": "kp040_ctl_g1_usd_band", "arena": "T", "kind": "gtimer", "sig": "usd_band",
             "params": {"W": 48, "tau": 2.0, "H": 24}},
    "C-G2": {"name": "kp040_ctl_g2_min_volume_leader", "arena": "T", "kind": "gtimer", "sig": "minvol_spread",
             "params": {"W": 168, "tau": 3.0, "H": 24}},
    "C-G3": {"name": "kp040_ctl_g3_ethusd_quantile", "arena": "E", "kind": "gtimer", "sig": "ethusd_quantile",
             "params": {"W": 240, "q": 0.05, "H": 72}},
}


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
    """Default params; the corners move every horizon and threshold to 0.8 x or 1.2 x its default: the threshold k
    times f rounded to 10 decimals; the hold H times f rounded half up and clipped to 1..480; a window (W, L) times f
    rounded half up, at least 1."""
    p = dict(spec(run)["params"])
    if label in ("default", "late"):
        return p
    f = CORNERS[label]
    out = {}
    for key, v in p.items():
        if key in ("k", "tau", "q"):                   # thresholds (G1, G2: tau; G3: the quantile level q)
            out[key] = round(v * f, 10)
        elif key == "H":
            out[key] = int(min(max(round_half_up(v * f), H_MIN), H_MAX))
        else:
            out[key] = max(1, round_half_up(v * f))
    return out


# ---------------------------------------------------------------- helpers (copied from g11_signals.py)
def logret(close: np.ndarray) -> np.ndarray:
    """r[t] = ln(close[t] / close[t - 1]); NaN where either bar is not usable (close NaN) and at row 0."""
    r = np.full(close.shape, np.nan)
    with np.errstate(divide="ignore", invalid="ignore"):
        r[1:] = np.log(close[1:] / close[:-1])
    return r


def prior_window_sum(x: np.ndarray, W: int) -> tuple:
    """(S, ok): S[t] = sum of x[t - W .. t - 1] (sequential running sums from row 0, so the value at t depends only on
    rows up to t - 1); ok[t] = every x in that window is finite and t >= W. Works on 1-D or T x K arrays."""
    fin = np.isfinite(x)
    x0 = np.where(fin, x, 0.0)
    z = np.zeros((1,) + x.shape[1:])
    c = np.concatenate([z, np.cumsum(x0, axis=0)], axis=0)
    b = np.concatenate([z, np.cumsum(~fin, axis=0, dtype=np.float64)], axis=0)
    S = np.full(x.shape, np.nan)
    ok = np.zeros(x.shape, dtype=bool)
    if x.shape[0] > W:
        S[W:] = c[W:-1] - c[:-W - 1]
        ok[W:] = (b[W:-1] - b[:-W - 1]) == 0
    return S, ok


def window_sum_incl(x: np.ndarray, K: int) -> tuple:
    """(S, ok): S[t] = sum of x[t - K + 1 .. t] (running sums from row 0); ok[t] = every x in it finite, t >= K - 1."""
    fin = np.isfinite(x)
    x0 = np.where(fin, x, 0.0)
    z = np.zeros((1,) + x.shape[1:])
    c = np.concatenate([z, np.cumsum(x0, axis=0)], axis=0)
    b = np.concatenate([z, np.cumsum(~fin, axis=0, dtype=np.float64)], axis=0)
    S = np.full(x.shape, np.nan)
    ok = np.zeros(x.shape, dtype=bool)
    if x.shape[0] >= K:
        S[K - 1:] = c[K:] - c[:-K]
        ok[K - 1:] = (b[K:] - b[:-K]) == 0
    return np.where(ok, S, np.nan), ok


def basket_parts(r: np.ndarray, alts: np.ndarray) -> tuple:
    """(m, x, n, tot): m[t, i] = alt i in play at row t - 1 with a known return at t; x = r where m else 0; n = the
    count; tot = the SEQUENTIAL sum of x in column order (a column that holds 0 changes no bit)."""
    m = np.zeros_like(alts)
    m[1:] = alts[:-1]
    m &= np.isfinite(r)
    x = np.where(m, r, 0.0)
    n = m.sum(axis=1)
    tot = np.cumsum(x, axis=1)[:, -1] if x.shape[1] else np.zeros(x.shape[0])
    return m, x, n, tot


def basket_return(r: np.ndarray, alts: np.ndarray) -> np.ndarray:
    """The equal-weight alt basket's hourly log return (as g11_signals.basket_return): the mean of r[t, i] over the alts
    in play at row t - 1 whose return at t is known; NaN where fewer than 10 names count."""
    m, x, n, tot = basket_parts(r, alts)
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(n >= MIN_CS, tot / np.maximum(n, 1), np.nan)


def loo_basket(r: np.ndarray, alts: np.ndarray) -> np.ndarray:
    """T x K: for each name, the equal-weight basket of the OTHER alts (leave one out): (tot - x_i) / (n - m_i); NaN
    where fewer than 10 other names count."""
    m, x, n, tot = basket_parts(r, alts)
    nl = n[:, None] - m.astype(np.int64)
    with np.errstate(invalid="ignore", divide="ignore"):
        B = (tot[:, None] - x) / np.maximum(nl, 1)
    return np.where(nl >= MIN_CS, B, np.nan)


def hold(targets: np.ndarray, rows: np.ndarray, H: int, alive: np.ndarray, joint: bool) -> np.ndarray:
    """COPIED from g11_signals.hold. Hourly weights: the target of decision row d on rows d .. min(d + H, next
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
    """COPIED from g11_signals.late_copy. S5: W_late[t] = W[t - 720] where the name may be held at t, else 0."""
    L = np.zeros_like(W)
    if W.shape[0] > lag:
        L[lag:] = W[:-lag]
    if joint:
        bad = ((L != 0) & ~alive).any(axis=1)
        return np.where(bad[:, None], 0.0, L)
    return np.where(alive, L, 0.0)


def shift_ahead(a: np.ndarray, k: int) -> np.ndarray:
    """TESTS ONLY (a planted look-ahead): a[t] replaced by a[t + k]; NaN at the end."""
    out = np.full_like(a, np.nan)
    out[:-k] = a[k:]
    return out


# ---------------------------------------------------------------- the context
def context(store: G.Store, leak: int = 0) -> dict:
    """Everything a book needs: the panel, the masks, closes and hourly log returns (leak: TESTS ONLY)."""
    mem = G.membership(store) if store.arena == "T" else None
    syms = G.arena_symbols(store, mem)
    pan = G.Panel(store, syms)
    ms = G.arena_masks(store, pan, mem)
    close = pan.close()
    if leak:
        close = shift_ahead(close, leak)
    return {"panel": pan, "symbols": syms, "alive": ms["alive"], "alts": ms["alts"], "close": close,
            "r": logret(close), "jb": pan.col.get(BTC), "je": pan.col.get(ETH), "mem": mem, "arena": store.arena,
            "leak": leak}


# ---------------------------------------------------------------- the per-name event book (H1, H3, controls)
def residual_stats(r: np.ndarray, B: np.ndarray, W: int) -> dict:
    """Per name and row, from the W hours before t: beta = sum(r B) / sum(B^2) (a regression through the origin on the
    leave-one-out basket), the residual's RMS s = sqrt((sum(r^2) - beta sum(r B)) / W), the raw return's RMS
    sraw = sqrt(sum(r^2) / W); ok where every r and B of the window is known and sum(B^2) > 0."""
    with np.errstate(invalid="ignore"):
        Srb, ok1 = prior_window_sum(r * B, W)
        Sbb, ok2 = prior_window_sum(B * B, W)
        Srr, ok3 = prior_window_sum(r * r, W)
    ok = ok1 & ok2 & ok3 & (np.where(ok2, Sbb, 0.0) > 0)
    with np.errstate(invalid="ignore", divide="ignore"):
        beta = np.where(ok, Srb / np.where(ok, Sbb, 1.0), np.nan)
        s = np.sqrt(np.maximum(Srr - beta * Srb, 0.0) / float(W))
        sraw = np.sqrt(np.maximum(Srr, 0.0) / float(W))
    return {"beta": beta, "s": np.where(ok, s, np.nan), "sraw": np.where(ok, sraw, np.nan), "ok": ok}


def event_triggers(ctx: dict, trigger: str, p: dict) -> dict:
    """(fire T x K, side T x K, beta T x K) of the per-name events. side is the side TAKEN: -sign of the move for H1 and
    C-H1 (take the other side), +sign of the break for H3 and C-H3 (follow it)."""
    r, alts = ctx["r"], ctx["alts"]
    if trigger in ("residual", "raw"):
        B = loo_basket(r, alts)
        st = residual_stats(r, B, p["W"])
        with np.errstate(invalid="ignore"):
            e = r - st["beta"] * B
            if trigger == "residual":
                x, s = e, st["s"]
            else:
                x, s = r, st["sraw"]
            fire = alts & st["ok"] & np.isfinite(x) & np.isfinite(s) & (s > 0) & (np.abs(x) >= p["k"] * s)
        side = np.where(fire, -np.sign(np.where(np.isfinite(x), x, 0.0)), 0.0)
        return {"fire": fire, "side": side, "beta": np.where(fire, st["beta"], 0.0)}   # hedge: beta x the other alts
    if trigger in ("breakout", "breakout_volume"):
        close = ctx["close"]
        qv = ctx["panel"].field("quote_volume")
        if ctx.get("leak"):
            qv = shift_ahead(qv, ctx["leak"])
        L = int(p["L"])
        prev = pd.DataFrame(close).shift(1)
        hi = prev.rolling(L, min_periods=L).max().to_numpy()
        lo = prev.rolling(L, min_periods=L).min().to_numpy()
        with np.errstate(invalid="ignore"):
            Sq, okq = prior_window_sum(qv * qv, L)
            rmsq = np.sqrt(np.maximum(np.where(okq, Sq, 0.0), 0.0) / float(L))
            up = np.isfinite(close) & np.isfinite(hi) & (close > hi)
            dn = np.isfinite(close) & np.isfinite(lo) & (close < lo)
            fire = alts & (up | dn) & np.isfinite(qv) & okq
            if trigger == "breakout_volume":
                fire &= (rmsq > 0) & (qv >= p["k"] * rmsq)
        side = np.where(fire, np.where(up, 1.0, -1.0), 0.0)
        return {"fire": fire, "side": side, "beta": np.where(fire, 1.0, 0.0)}
    raise ValueError(trigger)


def event_list(fire: np.ndarray, side: np.ndarray, beta: np.ndarray, alts: np.ndarray, H: int) -> dict:
    """The events in the order (row, column): rows, cols, side, beta, end (min(d + H, next event row of the same name,
    rows)), flat (fewer than 10 other alts in play at d: the event replaces the earlier one and holds nothing)."""
    Tn = fire.shape[0]
    rows, cols = np.nonzero(fire)                       # row-major: sorted by row, then column
    end = np.minimum(rows + H, Tn)
    for i in np.unique(cols):
        k = np.nonzero(cols == i)[0]
        if len(k) > 1:
            end[k[:-1]] = np.minimum(end[k[:-1]], rows[k[1:]])
    others = alts[rows].sum(axis=1) - alts[rows, cols].astype(np.int64)
    return {"rows": rows.astype(np.int64), "cols": cols.astype(np.int64), "side": side[rows, cols].astype(float),
            "beta": beta[rows, cols].astype(float), "end": end.astype(np.int64), "flat": others < MIN_CS}


def _event_book_impl(rows, ends, cols, side, beta, flat, alive, alts, size, W):
    """The events added in their order: the leg s x size on i while i may be held since d; for beta != 0, the hedge
    -s x size x beta / m on each of the m other alts in play at d, while both i and that alt may be held since d."""
    K = alive.shape[1]
    for n in range(len(rows)):
        if flat[n]:
            continue
        d, e, i = rows[n], ends[n], cols[n]
        s = side[n]
        b = beta[n]
        ok = True
        for u in range(d, e):
            ok = ok and alive[u, i]
            if ok:
                W[u, i] += s * size
        if b != 0.0:
            m = 0
            for j in range(K):
                if j != i and alts[d, j]:
                    m += 1
            hw = -s * size * b / m
            for j in range(K):
                if j == i or not alts[d, j]:
                    continue
                oki = True
                okj = True
                for u in range(d, e):
                    oki = oki and alive[u, i]
                    okj = okj and alive[u, j]
                    if oki and okj:
                        W[u, j] += hw
    return W


try:
    import numba
    _event_book_fast = numba.njit(cache=False, nogil=True)(_event_book_impl)
except Exception:  # pragma: no cover
    _event_book_fast = _event_book_impl


def event_book(ev: dict, alive: np.ndarray, alts: np.ndarray, size: float = EVENT_SIZE) -> np.ndarray:
    """The sum of the events' weights (section 4 of the plan), before the kernel's weight rule."""
    Tn, K = alive.shape
    W = np.zeros((Tn, K))
    if len(ev["rows"]) == 0:
        return W
    return _event_book_fast(np.ascontiguousarray(ev["rows"], dtype=np.int64),
                            np.ascontiguousarray(ev["end"], dtype=np.int64),
                            np.ascontiguousarray(ev["cols"], dtype=np.int64),
                            np.ascontiguousarray(ev["side"], dtype=np.float64),
                            np.ascontiguousarray(ev["beta"], dtype=np.float64),
                            np.ascontiguousarray(ev["flat"], dtype=np.bool_),
                            np.ascontiguousarray(alive, dtype=np.bool_), np.ascontiguousarray(alts, dtype=np.bool_),
                            float(size), W)


def build_event(store: G.Store, run: str, label: str, leak: int = 0) -> tuple:
    sp = spec(run)
    p = params_for(run, label)
    ctx = context(store, leak=leak)
    tr = event_triggers(ctx, sp["trigger"], p)
    ev = event_list(tr["fire"], tr["side"], tr["beta"], ctx["alts"], p["H"])
    W = UP.uweights(event_book(ev, ctx["alive"], ctx["alts"]))
    if label == "late":
        W = late_copy(W, ctx["alive"], False)
    det = {"params": p, "panel": ctx["panel"], "alive": ctx["alive"], "alts": ctx["alts"], "events": ev,
           "rows": ev["rows"], "H": p["H"], "size": EVENT_SIZE, "joint": False, "n_fire": int(len(ev["rows"])),
           "late_lag": LATE_LAG_H if label == "late" else None}
    return W, ctx["symbols"], ctx["panel"].grid, det


# ---------------------------------------------------------------- H2 and C-H2: the alt factor against BTC
def style_signal(ctx: dict, signal: str, p: dict) -> dict:
    """b = the equal-weight alt basket's hourly return; beta_f = sum(b x) / sum(x^2) over the W hours before (x = BTC's
    hourly return); f = b - beta_f x (H2) or b (C-H2); F = the sum of f over the last H hours (rows t - H + 1 .. t);
    sF = the RMS of F over the W hours before; fire where |F| >= k sF."""
    r, jb = ctx["r"], ctx["jb"]
    n = r.shape[0]
    b = basket_return(r, ctx["alts"])
    x = r[:, jb] if jb is not None else np.full(n, np.nan)
    with np.errstate(invalid="ignore", divide="ignore"):
        Sbx, ok1 = prior_window_sum(b * x, p["W"])
        Sxx, ok2 = prior_window_sum(x * x, p["W"])
        okb = ok1 & ok2 & (np.where(ok2, Sxx, 0.0) > 0)
        beta = np.where(okb, Sbx / np.where(okb, Sxx, 1.0), np.nan)
        f = b - beta * x if signal == "residual" else b.copy()
        F, okF = window_sum_incl(f, int(p["H"]))
        SF, okS = prior_window_sum(F * F, p["W"])
        sF = np.where(okS, np.sqrt(np.maximum(np.where(okS, SF, 0.0), 0.0) / float(p["W"])), np.nan)
        fire = np.isfinite(F) & np.isfinite(sF) & (sF > 0) & (np.abs(F) >= p["k"] * sF) & np.isfinite(beta)
    side = np.where(fire, np.sign(np.where(np.isfinite(F), F, 0.0)), 0.0)
    return {"fire": fire, "side": side, "beta": beta, "F": F, "sF": sF}


def build_style(store: G.Store, run: str, label: str, leak: int = 0) -> tuple:
    sp = spec(run)
    p = params_for(run, label)
    ctx = context(store, leak=leak)
    sg = style_signal(ctx, sp["signal"], p)
    rows = np.nonzero(sg["fire"])[0]
    alts, alive, jb = ctx["alts"], ctx["alive"], ctx["jb"]
    K = alive.shape[1]
    tg = np.zeros((len(rows), K))
    why = []
    for n, t in enumerate(rows):
        sel = alts[t]
        k = int(sel.sum())
        if k < MIN_CS or jb is None or not alive[t, jb]:
            why.append("cross_section_or_btc")
            continue
        s, bt = float(sg["side"][t]), float(sg["beta"][t])
        a = 1.0 / (1.0 + abs(bt))
        tg[n, sel] = s * a / k
        tg[n, jb] = -s * a * bt
        why.append(None)
    tg = UP.uweights(tg) if len(rows) else tg
    W = hold(tg, rows, p["H"], alive, False)
    if label == "late":
        W = late_copy(W, alive, False)
    det = {"params": p, "panel": ctx["panel"], "rows": rows, "targets": tg, "alive": alive, "flat_reason": why,
           "n_fire": int(len(rows)), "side": sg["side"][rows], "joint": False, "H": p["H"],
           "late_lag": LATE_LAG_H if label == "late" else None}
    return W, ctx["symbols"], ctx["panel"].grid, det


# ---------------------------------------------------------------- the second assistant's G1, G2, G3 (word for word)
def _timer_impl(z, active, tau, H, sign_mult, reset_inactive):
    """The timer of its text, per column: rem and dir start at 0; where reset_inactive and the column is not active,
    rem = dir = 0 (G1: "reset to 0 whenever coin i leaves active T"; G2: "0 when inactive"); else if |z| > tau
    (strict): dir = sign_mult x sign(z), rem = H; else if rem > 0: rem -= 1, and dir = 0 when rem reaches 0. An unknown
    z (NaN) is no trigger and the timer keeps counting down (the coordinator's ruling)."""
    T, K = z.shape
    d = np.zeros((T, K))
    fire = np.zeros((T, K), dtype=np.bool_)
    for k in range(K):
        rem = 0
        cur = 0.0
        for t in range(T):
            if reset_inactive and not active[t, k]:
                rem = 0
                cur = 0.0
                continue
            s = z[t, k]
            if s == s and abs(s) > tau:
                cur = sign_mult * (1.0 if s > 0 else -1.0)
                rem = H
                fire[t, k] = True
            elif rem > 0:
                rem -= 1
                if rem == 0:
                    cur = 0.0
            d[t, k] = cur
    return d, fire


try:
    import numba as _nb
    _timer_fast = _nb.njit(cache=False, nogil=True)(_timer_impl)
except Exception:  # pragma: no cover
    _timer_fast = _timer_impl


def g_timer(z: np.ndarray, active: np.ndarray, tau: float, H: int, sign_mult: float, reset_inactive: bool) -> tuple:
    z2 = np.ascontiguousarray(z.reshape(z.shape[0], -1), dtype=np.float64)
    a2 = np.ascontiguousarray(active.reshape(active.shape[0], -1), dtype=np.bool_)
    d, fire = _timer_fast(z2, a2, float(tau), int(H), float(sign_mult), bool(reset_inactive))
    return d.reshape(z.shape), fire.reshape(z.shape)


def band_z(x: np.ndarray, W: int) -> np.ndarray:
    """G1 (its line 13): dev[t] = x[t] - mean(x[t - W + 1 : t + 1]); rms[t] = sqrt(mean(dev[t - W + 1 : t + 1] ** 2));
    z = dev / rms where rms > 0, else 0.0; unknown (NaN) where a value of either window is unknown. Running sums from
    row 0 (the windows include the current hour, as written)."""
    S, ok = window_sum_incl(x, W)
    dev = np.where(ok, x - S / float(W), np.nan)
    with np.errstate(invalid="ignore"):
        S2, ok2 = window_sum_incl(dev * dev, W)
        rms = np.sqrt(np.maximum(np.where(ok2, S2, 0.0), 0.0) / float(W))
        z = np.where(rms > 0, dev / np.where(rms > 0, rms, 1.0), 0.0)
    return np.where(ok2, z, np.nan)


def spread_z(e: np.ndarray, W: int) -> np.ndarray:
    """G2 (its line 30): rms[t] = sqrt(mean(e[t - W + 1 : t + 1] ** 2)); z = e / rms where rms > 0, else 0.0; unknown
    where a value of the window is unknown."""
    with np.errstate(invalid="ignore"):
        S2, ok = window_sum_incl(e * e, W)
        rms = np.sqrt(np.maximum(np.where(ok, S2, 0.0), 0.0) / float(W))
        z = np.where(rms > 0, e / np.where(rms > 0, rms, 1.0), 0.0)
    return np.where(ok & np.isfinite(e), z, np.nan)


def quantile_signal(x: np.ndarray, W: int, q: float) -> np.ndarray:
    """G3 (its lines 47-48): over x[t - W + 1 : t + 1], q_hi = quantile(window, 1 - q), q_lo = quantile(window, q)
    (numpy's default, linear); +1 where x[t] > q_hi, -1 where x[t] < q_lo, 0 inside; NaN where a value of the window is
    unknown (no trigger)."""
    n = len(x)
    out = np.full(n, np.nan)
    if n < W:
        return out
    win = np.lib.stride_tricks.sliding_window_view(x, W)
    ok = np.all(np.isfinite(win), axis=1)
    qh = np.full(len(win), np.nan)
    ql = np.full(len(win), np.nan)
    if ok.any():
        qh[ok] = np.quantile(win[ok], 1.0 - q, axis=1)
        ql[ok] = np.quantile(win[ok], q, axis=1)
    xv = x[W - 1:]
    s = np.where(xv > qh, 1.0, np.where(xv < ql, -1.0, 0.0))
    out[W - 1:] = np.where(ok, s, np.nan)
    return out


def g_signal(ctx: dict, sig: str, p: dict) -> dict:
    """The signal and the timer of G1, G2, G3 and their controls (its text, word for word; section 5.4)."""
    close, r, alts, alive, jb, je = ctx["close"], ctx["r"], ctx["alts"], ctx["alive"], ctx["jb"], ctx["je"]
    n = close.shape[0]
    btc = close[:, jb] if jb is not None else np.full(n, np.nan)
    if sig in ("altbtc_band", "usd_band"):                       # G1, C-G1
        with np.errstate(divide="ignore", invalid="ignore"):
            x = np.log(close / btc[:, None]) if sig == "altbtc_band" else np.log(close)
        z = band_z(x, int(p["W"]))
        d, fire = g_timer(z, alts, p["tau"], int(p["H"]), -1.0, True)
        return {"dir": d, "fire": fire, "per_coin": True}
    if sig in ("eth_spread", "minvol_spread"):                   # G2, C-G2
        rb = r[:, jb] if jb is not None else np.full(n, np.nan)
        W = int(p["W"])
        if sig == "eth_spread":
            e = (r[:, je] - rb) if je is not None else np.full(n, np.nan)
            z = spread_z(e, W)
            act = alts[:, je] if je is not None else np.zeros(n, dtype=bool)
            leader = np.full(n, -1 if je is None else je, dtype=np.int64)
        else:
            qv = ctx["panel"].field("quote_volume")
            if ctx.get("leak"):
                qv = shift_ahead(qv, ctx["leak"])
            Sq, okq = window_sum_incl(qv, W)
            elig = alts & okq
            score = np.where(elig, Sq, np.inf)
            leader = np.where(elig.any(axis=1), np.argmin(score, axis=1), -1).astype(np.int64)
            E = r - rb[:, None]
            zall = spread_z(E, W)
            z = np.where(leader >= 0, zall[np.arange(n), np.maximum(leader, 0)], np.nan)
            act = leader >= 0
        d, fire = g_timer(z, act, p["tau"], int(p["H"]), 1.0, True)
        return {"dir": d, "fire": fire, "per_coin": False, "leader": leader}
    if sig in ("ethbtc_quantile", "ethusd_quantile"):            # G3, C-G3
        with np.errstate(divide="ignore", invalid="ignore"):
            x = np.log(close[:, je] / btc) if sig == "ethbtc_quantile" else np.log(close[:, je])
        s = quantile_signal(x, int(p["W"]), float(p["q"]))
        d, fire = g_timer(s, np.ones(n, dtype=bool), 0.5, int(p["H"]), 1.0, False)
        return {"dir": d, "fire": fire, "per_coin": False}
    raise ValueError(sig)


def g_weights(sp: dict, sg: dict, ctx: dict) -> np.ndarray:
    """The weights of every row from the timers' directions, by its formulas: G1 (line 15): raw_i = dir_i on the
    in-play alts, raw_btc = -sum raw_i, all divided by G = sum |raw_i| + |raw_btc|; G2 (line 32): +0.5 dir / N_t on the
    N_t in-play alts other than the leader (ETHUSDT; for C-G2 the minimum-volume coin), -0.5 dir in BTCUSDT; G3 (line
    49): +0.5 dir in ETHUSDT, -0.5 dir in BTCUSDT where both legs may be held (the arena's rule). An arena-T book with
    fewer than 10 names in play, or with BTCUSDT not tradable, is flat (the coordinator's ruling)."""
    alts, alive, jb, je = ctx["alts"], ctx["alive"], ctx["jb"], ctx["je"]
    Tn, K = alive.shape
    W = np.zeros((Tn, K))
    d = sg["dir"]
    if sp["arena"] == "E":
        ok = (d != 0) & alive[:, jb] & alive[:, je]
        W[ok, je] = 0.5 * d[ok]
        W[ok, jb] = -0.5 * d[ok]
        return W
    n_in = alts.sum(axis=1)
    btc_ok = alive[:, jb] if jb is not None else np.zeros(Tn, dtype=bool)
    if sg["per_coin"]:
        raw = np.where(alts, d, 0.0)
        tot = np.cumsum(raw, axis=1)[:, -1]
        gsum = np.cumsum(np.abs(raw), axis=1)[:, -1] + np.abs(tot)
        ok = (gsum > 0) & (n_in >= MIN_CS) & btc_ok
        with np.errstate(invalid="ignore", divide="ignore"):
            W = np.where(ok[:, None], raw / np.where(gsum > 0, gsum, 1.0)[:, None], 0.0)
            W[:, jb] = np.where(ok, -tot / np.where(gsum > 0, gsum, 1.0), 0.0)
        return W
    lead = sg["leader"]
    S = alts.copy()
    has = lead >= 0
    S[np.nonzero(has)[0], lead[has]] = False
    N = S.sum(axis=1)
    dd = d.reshape(-1)
    ok = (dd != 0) & (N >= MIN_CS) & btc_ok & (n_in >= MIN_CS)
    W = np.where(S & ok[:, None], (0.5 * dd / np.maximum(N, 1))[:, None], 0.0)
    W[:, jb] = np.where(ok, -0.5 * dd, 0.0)
    return W


def build_gtimer(store: G.Store, run: str, label: str, leak: int = 0) -> tuple:
    sp = spec(run)
    p = params_for(run, label)
    ctx = context(store, leak=leak)
    sg = g_signal(ctx, sp["sig"], p)
    W = UP.uweights(g_weights(sp, sg, ctx))
    joint = sp["arena"] == "E"
    if label == "late":
        W = late_copy(W, ctx["alive"], joint)
    fire = sg["fire"]
    rows = np.nonzero(fire.any(axis=1) if fire.ndim == 2 else fire)[0]
    det = {"params": p, "panel": ctx["panel"], "rows": rows, "gtimer": True, "sig": sp["sig"], "arena": sp["arena"],
           "fire": fire, "z_dir": sg["dir"], "per_coin": sg["per_coin"], "leader": sg.get("leader"),
           "alive": ctx["alive"], "alts": ctx["alts"], "jb": ctx["jb"], "je": ctx["je"], "H": p["H"],
           "joint": joint, "n_fire": int(np.sum(fire)), "late_lag": LATE_LAG_H if label == "late" else None}
    return W, ctx["symbols"], ctx["panel"].grid, det


# ---------------------------------------------------------------- one evaluation's weights
def build(store: G.Store, run: str, label: str = "default", leak: int = 0) -> tuple:
    """(W on the panel grid, symbols, grid, detail) of one evaluation: run in HYPS or CONTROLS, label in LABELS.
    leak (TESTS ONLY, never used by the runner): every close (and quote volume) read `leak` rows AHEAD."""
    sp = spec(run)
    if label not in LABELS:
        raise ValueError(label)
    if sp["kind"] == "slot":
        raise NotFiled(f"{run}: the second assistant's slot is not filed")
    if store is None or store.arena != sp["arena"]:
        raise ValueError(f"{run} needs a store of arena {sp['arena']}")
    if sp["kind"] == "event":
        return build_event(store, run, label, leak=leak)
    if sp["kind"] == "style":
        return build_style(store, run, label, leak=leak)
    if sp["kind"] == "gtimer":
        return build_gtimer(store, run, label, leak=leak)
    raise ValueError(sp["kind"])
