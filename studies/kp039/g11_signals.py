"""KP-039, generation 11, round 1: THE BOOKS (generations/gen011/PLAN.md, sections 5 and 6). NOT kernel code.

Every book is an EVENT book: a TRIGGER fires at the close of hour t when the driver's hourly log return is at least k
times the driver's root mean square hourly log return over the W hours before t; each trigger row is a DECISION row;
its target is held from the open of t + 1 for H hours (rows t .. t + H - 1 of the weight series, which the engine
executes one row later), unless a later trigger replaces it first; a name is set to 0 from the first row at which it
may no longer be held (arena T: not in play in the kernel's top30; arena E: not tradable; in arena E a pair goes flat
as a whole when either leg drops) and stays 0 until the next decision. Nothing here prints a value.

Registered (defaults; the corners move every param to 0.8 x and 1.2 x, H and W rounded half up, H clipped to 1..72):
  H1 kp039_h1_t_follow_through      arena T  driver BTC: after a BTC shock, every top30 alt in play, equally, in the
                                             direction of BTC's shock hour (gross 1)                 k 4.0  H 24  W 720
  H2 kp039_h2_t_shock_residual_rev  arena T  driver BTC: after a BTC shock, the extreme fifths of each alt's shock-hour
                                             residual to BTC (beta over the W hours before): long the lowest fifth,
                                             short the highest (0.5 / q each side; dollar neutral, gross 1)
                                                                                                     k 4.0  H 24  W 720
  H3 kp039_h3_e_eth_catchup         arena E  driver BTC: after a BTC shock, ETH +0.5 and BTC -0.5 in the direction of
                                             BTC's shock hour (ETH against BTC; net 0, gross 1)       k 4.0  H 24  W 720
  The second assistant's two hypotheses (notes/gen011_hypotheses_gemini.md, sha256 9511b068...b97e1; stage 1b, coded
  word for word: a TIMER rule: if |signal| > tau then dir = sign(signal), rem = H; else if rem > 0 then rem -= 1 and
  dir = 0 when rem reaches 0; the weights are computed on every row from dir):
  G1 kp039_g1_e_btc_shock_spread    arena E  signal BTC's K-hour log return of closes; ETH +0.5 dir, BTC -0.5 dir
                                                                                                K 6  tau 0.020  H 24
  G2 kp039_g2_t_btc_taker_flow      arena T  signal BTC's K-hour taker imbalance 2 T_K / V_K - 1; dir / N_t on the
                                             N_t alts in play at each row (at least 10)          K 6  tau 0.15   H 24
Controls (rule 5: the same rule with BTC's bars replaced by the traded coins' own past bars):
  C-H1  H1 driven by the basket (the equal-weight mean of the in-play alts' hourly log returns)
  C-H2  H2 driven by the basket (trigger, direction-free ranking on the residual to the basket)
  C-H3  H3 driven by ETH's own bars
  C-G1  G1 on ETH's own closes (its text)
  C-G2  G2 on the basket's equal-weighted K-hour imbalance, the mean of each alt's own 2 T_K / V_K - 1 (its text)
Late copy (S5): W_late[t] = W[t - 720] where the name may be held at t (arena E: both legs), else 0.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for p in (str(ROOT), str(HERE)):
    if p not in sys.path:
        sys.path.insert(0, p)

from omr import upipeline as UP  # noqa: E402

import g11_panel as G  # noqa: E402

BTC, ETH = G.BTC, G.ETH
LATE_LAG_H = 720
H_MIN, H_MAX = 1, 72
MIN_CS = G.MIN_CS                                     # 10 names for a T book (the kernel's UNIVERSE_MIN_CS)
LABELS = ("default", "late", "corner08", "corner12")
CORNERS = {"corner08": 0.8, "corner12": 1.2}
DEFAULT_PARAMS = {"k": 4.0, "H": 24, "W": 720}

HYPS = {
    "H1": {"name": "kp039_h1_t_follow_through", "arena": "T", "kind": "follow", "driver": "btc",
           "control": "C-H1", "params": dict(DEFAULT_PARAMS)},
    "H2": {"name": "kp039_h2_t_shock_residual_rev", "arena": "T", "kind": "xsrev", "driver": "btc",
           "control": "C-H2", "params": dict(DEFAULT_PARAMS)},
    "H3": {"name": "kp039_h3_e_eth_catchup", "arena": "E", "kind": "pair", "driver": "btc",
           "control": "C-H3", "params": dict(DEFAULT_PARAMS)},
    # The second assistant's two hypotheses (notes/gen011_hypotheses_gemini.md, sha256 9511b068...b97e1), coded word
    # for word in stage 1b by the coordinator's ruling: the timer rule of its text.
    "G1": {"name": "kp039_g1_e_btc_shock_spread", "arena": "E", "kind": "timer", "driver": "btc_kret", "book": "pair",
           "control": "C-G1", "params": {"K": 6, "tau": 0.020, "H": 24}},
    "G2": {"name": "kp039_g2_t_btc_taker_flow", "arena": "T", "kind": "timer", "driver": "btc_oib", "book": "basket",
           "control": "C-G2", "params": {"K": 6, "tau": 0.15, "H": 24}},
}
CONTROLS = {
    "C-H1": {"name": "kp039_ctl_h1_basket_driven", "arena": "T", "kind": "follow", "driver": "basket",
             "params": dict(DEFAULT_PARAMS)},
    "C-H2": {"name": "kp039_ctl_h2_basket_driven", "arena": "T", "kind": "xsrev", "driver": "basket",
             "params": dict(DEFAULT_PARAMS)},
    "C-H3": {"name": "kp039_ctl_h3_eth_driven", "arena": "E", "kind": "pair", "driver": "eth",
             "params": dict(DEFAULT_PARAMS)},
    "C-G1": {"name": "kp039_ctl_g1_eth_closes", "arena": "E", "kind": "timer", "driver": "eth_kret", "book": "pair",
             "params": {"K": 6, "tau": 0.020, "H": 24}},
    "C-G2": {"name": "kp039_ctl_g2_basket_flow", "arena": "T", "kind": "timer", "driver": "basket_oib",
             "book": "basket", "params": {"K": 6, "tau": 0.15, "H": 24}},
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
    """Default params; the corners move every horizon and threshold to 0.8 x or 1.2 x its default: a threshold (k,
    tau) times f rounded to 10 decimals (only binary noise is removed: tau 0.020 -> 0.016 / 0.024); H (hours held)
    times f rounded half up and clipped to 1..72; a window (W, K) times f rounded half up, at least 1."""
    p = dict(spec(run)["params"])
    if label in ("default", "late"):
        return p
    f = CORNERS[label]
    out = {}
    for key, v in p.items():
        if key in ("k", "tau"):
            out[key] = round(v * f, 10)
        elif key == "H":
            out[key] = int(min(max(round_half_up(v * f), H_MIN), H_MAX))
        else:
            out[key] = max(1, round_half_up(v * f))
    return out


# ---------------------------------------------------------------- the driver, the scale, the trigger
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


def scale_rms(x: np.ndarray, W: int) -> np.ndarray:
    """s[t] = sqrt(mean of x[u]^2 over u = t - W .. t - 1); NaN unless every x in the window is finite."""
    S, ok = prior_window_sum(x * x, W)
    with np.errstate(invalid="ignore"):
        s = np.sqrt(np.maximum(S / float(W), 0.0))
    return np.where(ok, s, np.nan)


def triggers(x: np.ndarray, k: float, W: int) -> tuple:
    """(fire, side): fire[t] when x[t] and its scale are known, the scale is positive and |x[t]| >= k x scale;
    side[t] = sign(x[t]) on fire rows, else 0."""
    s = scale_rms(x, W)
    with np.errstate(invalid="ignore", divide="ignore"):
        fire = np.isfinite(x) & np.isfinite(s) & (s > 0) & (np.abs(x) >= k * s)
    side = np.where(fire, np.sign(np.where(np.isfinite(x), x, 0.0)), 0.0)
    return fire, side


def basket_return(r: np.ndarray, alts: np.ndarray) -> np.ndarray:
    """The basket's own hourly log return: rb[t] = the mean of r[t, i] over the alts in play at row t - 1 whose return
    r[t, i] is known, summed SEQUENTIALLY in column order (so a column that holds 0 changes no bit); NaN where fewer
    than 10 names count."""
    m = np.zeros_like(alts)
    m[1:] = alts[:-1]
    m &= np.isfinite(r)
    x = np.where(m, r, 0.0)
    n = m.sum(axis=1)
    tot = np.cumsum(x, axis=1)[:, -1] if x.shape[1] else np.zeros(x.shape[0])
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(n >= MIN_CS, tot / np.maximum(n, 1), np.nan)


# ---------------------------------------------------------------- the books at a decision row
def rank_weights(x: np.ndarray, sel: np.ndarray) -> np.ndarray:
    """COPIED from studies/kp036/g9_signals.py: dollar-neutral rank weights over the selected names: z = rank - (k +
    1) / 2 (ranks 1..k ascending, ties by column = name order), w = z / sum |z|; 0 elsewhere."""
    w = np.zeros(len(x))
    idx = np.nonzero(sel)[0]
    k = len(idx)
    if k < 2:
        return w
    order = idx[np.argsort(x[idx], kind="stable")]
    z = np.empty(k)
    z[:] = np.arange(1, k + 1) - (k + 1) / 2.0
    tot = np.abs(z).sum()
    if tot <= 0:
        return w
    w[order] = z / tot
    return w


def fifths_weights(x: np.ndarray, sel: np.ndarray) -> np.ndarray:
    """Extreme fifths over the selected names: q = floor(k / 5) names with the HIGHEST x get +0.5 / q each, the q with
    the LOWEST x get -0.5 / q each (ties by column = name order, a stable sort); dollar neutral, gross 1; 0 elsewhere.
    Needs k >= 10 (so q >= 2)."""
    w = np.zeros(len(x))
    idx = np.nonzero(sel)[0]
    k = len(idx)
    q = k // 5
    if k < MIN_CS or q < 1:
        return w
    order = idx[np.argsort(x[idx], kind="stable")]          # ascending
    w[order[:q]] = -0.5 / q
    w[order[-q:]] = 0.5 / q
    return w


def context(store: G.Store) -> dict:
    """Everything a book of the store's arena needs: the panel, the masks, closes and hourly log returns."""
    mem = G.membership(store) if store.arena == "T" else None
    syms = G.arena_symbols(store, mem)
    pan = G.Panel(store, syms)
    ms = G.arena_masks(store, pan, mem)
    close = pan.close()
    return {"panel": pan, "symbols": syms, "alive": ms["alive"], "alts": ms["alts"], "r": logret(close),
            "jb": pan.col.get(BTC), "je": pan.col.get(ETH), "mem": mem, "arena": store.arena}


def driver_series(ctx: dict, driver: str) -> np.ndarray:
    n = ctx["r"].shape[0]
    if driver == "btc":
        return ctx["r"][:, ctx["jb"]] if ctx["jb"] is not None else np.full(n, np.nan)
    if driver == "eth":
        return ctx["r"][:, ctx["je"]] if ctx["je"] is not None else np.full(n, np.nan)
    if driver == "basket":
        return basket_return(ctx["r"], ctx["alts"])
    raise ValueError(driver)


def decision_targets(ctx: dict, kind: str, driver: str, p: dict) -> dict:
    """Decision rows (every trigger row), the target at each, and why a target is flat."""
    x = driver_series(ctx, driver)
    fire, side = triggers(x, p["k"], p["W"])
    rows = np.nonzero(fire)[0]
    r, alts, alive = ctx["r"], ctx["alts"], ctx["alive"]
    K = r.shape[1]
    tg = np.zeros((len(rows), K))
    why = []
    if kind == "xsrev":
        y = x[:, None] * np.where(np.isfinite(r), r, np.nan)          # r_i(u) x driver(u)
        Sxy, okxy = prior_window_sum(y, p["W"])
        Sxx, okxx = prior_window_sum(x * x, p["W"])
    for n, t in enumerate(rows):
        s = float(side[t])
        if kind == "follow":
            sel = alts[t]
            k = int(sel.sum())
            if k < MIN_CS:
                why.append("cross_section")
                continue
            tg[n, sel] = s / k
            why.append(None)
        elif kind == "xsrev":
            ok = alts[t] & np.isfinite(r[t]) & okxy[t] & bool(okxx[t]) & (Sxx[t] > 0)
            if int(ok.sum()) < MIN_CS:
                why.append("cross_section")
                continue
            with np.errstate(invalid="ignore", divide="ignore"):
                beta = np.where(ok, Sxy[t] / Sxx[t], 0.0)
                e = np.where(ok, r[t] - beta * x[t], 0.0)
            tg[n] = fifths_weights(-e, ok)
            why.append(None)
        elif kind == "pair":
            jb, je = ctx["jb"], ctx["je"]
            if jb is None or je is None or not (alive[t, jb] and alive[t, je]):
                why.append("legs_not_tradable")
                continue
            tg[n, je] = 0.5 * s
            tg[n, jb] = -0.5 * s
            why.append(None)
        else:
            raise ValueError(kind)
    tg = UP.uweights(tg) if len(rows) else tg                         # the kernel's weight rule (no-op at gross 1)
    return {"rows": rows, "targets": tg, "side": side[rows], "flat_reason": why, "n_fire": int(len(rows))}


def hold(targets: np.ndarray, rows: np.ndarray, H: int, alive: np.ndarray, joint: bool) -> np.ndarray:
    """Hourly weights: the target of decision row d on rows d .. min(d + H, next decision) - 1; a name is set to 0
    from the first row of that span at which it may not be held, and stays 0 (joint: every leg of a book goes to 0
    when any leg with a target drops)."""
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


def late_copy(W: np.ndarray, alive: np.ndarray, joint: bool, lag: int = LATE_LAG_H) -> np.ndarray:
    """S5: W_late[t] = W[t - 720] where the name may be held at t, else 0 (joint: the whole book 0 when any leg with a
    weight may not be held)."""
    L = np.zeros_like(W)
    if W.shape[0] > lag:
        L[lag:] = W[:-lag]
    if joint:
        bad = ((L != 0) & ~alive).any(axis=1)
        return np.where(bad[:, None], 0.0, L)
    return np.where(alive, L, 0.0)


# ---------------------------------------------------------------- the second assistant's timer rules (G1, G2)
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


def k_return(close: np.ndarray, K: int) -> np.ndarray:
    """G1 (its line 12): r[t] = log(close[t] / close[t - K]); NaN where either close is not known."""
    r = np.full(close.shape, np.nan)
    with np.errstate(divide="ignore", invalid="ignore"):
        r[K:] = np.log(close[K:] / close[:-K])
    return r


def k_imbalance(tbv: np.ndarray, vol: np.ndarray, K: int) -> np.ndarray:
    """G2 (its line 28): oib_K = 2 T_K / V_K - 1 when V_K > 0 else 0.0, T_K and V_K the sums of taker-buy volume and
    volume over rows t - K + 1 .. t; NaN where a bar of the window is not known (its text is silent there)."""
    T_, okt = window_sum_incl(tbv, K)
    V_, okv = window_sum_incl(vol, K)
    ok = okt & okv
    with np.errstate(divide="ignore", invalid="ignore"):
        o = np.where(V_ > 0, 2.0 * T_ / np.where(V_ > 0, V_, 1.0) - 1.0, 0.0)
    return np.where(ok, o, np.nan)


def basket_imbalance(tbv: np.ndarray, vol: np.ndarray, alts: np.ndarray, K: int) -> np.ndarray:
    """C-G2 (its line 35): the mean of each alt's own oib_K over the alts in play at t whose oib_K is known, summed
    SEQUENTIALLY in column order; NaN where fewer than 10 count."""
    o = k_imbalance(tbv, vol, K)
    m = alts & np.isfinite(o)
    x = np.where(m, o, 0.0)
    n = m.sum(axis=1)
    tot = np.cumsum(x, axis=1)[:, -1] if x.shape[1] else np.zeros(x.shape[0])
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(n >= MIN_CS, tot / np.maximum(n, 1), np.nan)


def timer(sig: np.ndarray, tau: float, H: int, start: int) -> tuple:
    """The timer of its lines 13 and 29, word for word: rem and dir start at 0 and stay 0 before row `start`; at each
    row, if |sig| > tau: dir = sign(sig), rem = H; else if rem > 0: rem -= 1, and dir = 0 when rem reaches 0. An unknown
    sig (NaN) is not a trigger. Returns (dir per row, trigger flag per row)."""
    n = len(sig)
    d = np.zeros(n)
    fire = np.zeros(n, dtype=bool)
    rem, cur = 0, 0.0
    for t in range(n):
        if t < start:
            continue
        s = sig[t]
        if s == s and abs(s) > tau:
            cur = 1.0 if s > 0 else -1.0
            rem = H
            fire[t] = True
        elif rem > 0:
            rem -= 1
            if rem == 0:
                cur = 0.0
        d[t] = cur
    return d, fire


def timer_signal(ctx: dict, panel, driver: str, K: int) -> np.ndarray:
    jb, je = ctx["jb"], ctx["je"]
    n = len(panel.ns)
    if driver in ("btc_kret", "eth_kret"):
        j = jb if driver == "btc_kret" else je
        return k_return(panel.close()[:, j], K) if j is not None else np.full(n, np.nan)
    tbv, vol = panel.field("taker_buy_volume"), panel.field("volume")
    if driver == "btc_oib":
        return k_imbalance(tbv[:, jb], vol[:, jb], K) if jb is not None else np.full(n, np.nan)
    if driver == "basket_oib":
        return basket_imbalance(tbv, vol, ctx["alts"], K)
    raise ValueError(driver)


def timer_weights(d: np.ndarray, book: str, alive: np.ndarray, alts: np.ndarray, jb, je) -> np.ndarray:
    """Per row, from dir (its lines 14 and 30): pair: ETH +0.5 dir, BTC -0.5 dir where both legs may be held at that row
    (the arena's rule), else 0; basket: dir / N_t on the N_t alts in play at that row when N_t >= 10, else 0."""
    Tn, K = alive.shape
    W = np.zeros((Tn, K))
    on = d != 0
    if book == "pair":
        ok = on & alive[:, jb] & alive[:, je]
        W[ok, je] = 0.5 * d[ok]
        W[ok, jb] = -0.5 * d[ok]
    else:
        N = alts.sum(axis=1)
        ok = on & (N >= MIN_CS)
        W = np.where(alts & ok[:, None], (d / np.maximum(N, 1))[:, None], 0.0)
    return W


def build_timer(store: G.Store, run: str, label: str, leak: int = 0) -> tuple:
    sp = spec(run)
    p = params_for(run, label)
    ctx = context(store)
    pan = ctx["panel"]
    sig = timer_signal(ctx, pan, sp["driver"], p["K"])
    if leak:
        s2 = np.full_like(sig, np.nan)
        s2[:-leak] = sig[leak:]
        sig = s2
    start = p["K"] if sp["driver"] in ("btc_kret", "eth_kret") else p["K"] - 1
    d, fire = timer(sig, p["tau"], p["H"], start)
    W = UP.uweights(timer_weights(d, sp["book"], ctx["alive"], ctx["alts"], ctx["jb"], ctx["je"]))
    joint = sp["book"] == "pair"
    if label == "late":
        W = late_copy(W, ctx["alive"], joint)
    rows = np.nonzero(fire)[0]
    det = {"params": p, "panel": pan, "rows": rows, "side": d[rows], "alive": ctx["alive"], "alts": ctx["alts"],
           "timer": True, "book": sp["book"], "jb": ctx["jb"], "je": ctx["je"], "joint": joint, "H": p["H"],
           "n_fire": int(len(rows)), "late_lag": LATE_LAG_H if label == "late" else None}
    return W, ctx["symbols"], pan.grid, det


# ---------------------------------------------------------------- one evaluation's weights
def build(store: G.Store, run: str, label: str = "default", leak: int = 0) -> tuple:
    """(W on the panel grid, symbols, grid, detail) of one evaluation: run in HYPS or CONTROLS, label in LABELS.
    leak (TESTS ONLY, never used by the runner): the driver read `leak` rows AHEAD (a planted look-ahead)."""
    sp = spec(run)
    if label not in LABELS:
        raise ValueError(label)
    if store is None or store.arena != sp["arena"]:
        raise ValueError(f"{run} needs a store of arena {sp['arena']}")
    if sp["kind"] == "timer":
        return build_timer(store, run, label, leak=leak)
    if store.arena != sp["arena"]:
        raise ValueError(f"{run} needs a store of arena {sp['arena']}, not {store.arena}")
    if label not in LABELS:
        raise ValueError(label)
    p = params_for(run, label)
    ctx = context(store)
    if leak:
        if sp["driver"] not in ("btc", "eth"):
            raise ValueError("a planted leak is defined for the BTC and ETH drivers only")
        col = ctx["jb"] if sp["driver"] == "btc" else ctx["je"]
        rr = ctx["r"].copy()
        xs = np.full(rr.shape[0], np.nan)
        xs[:-leak] = rr[leak:, col]
        rr[:, col] = xs
        ctx = dict(ctx, r=rr)
    dt_ = decision_targets(ctx, sp["kind"], sp["driver"], p)
    joint = sp["arena"] == "E"
    W = hold(dt_["targets"], dt_["rows"], p["H"], ctx["alive"], joint)
    if label == "late":
        W = late_copy(W, ctx["alive"], joint)
    det = {"params": p, "panel": ctx["panel"], "rows": dt_["rows"], "targets": dt_["targets"], "alive": ctx["alive"],
           "flat_reason": dt_["flat_reason"], "n_fire": dt_["n_fire"], "side": dt_["side"], "joint": joint,
           "late_lag": LATE_LAG_H if label == "late" else None, "H": p["H"]}
    return W, ctx["symbols"], ctx["panel"].grid, det
