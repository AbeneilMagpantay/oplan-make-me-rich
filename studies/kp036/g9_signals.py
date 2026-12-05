"""KP-036, generation 9, round 1: THE BOOKS (generations/gen009/PLAN.md, section 8). NOT kernel code.

Every book is decided at the weekly decision rows (Sunday 23:00 UTC) from bars at or before the row, held for the
week, and set to 0 for a name from the first row it stops being tradable until the next decision. Weights pass the
kernel's omr.upipeline.uweights at the decision. Nothing here prints a value.

Registered (defaults; corners every param at 0.8 x and 1.2 x, integers rounded):
  H1 kp036_h1_b_tier_catchup     arena B  basket vs BTC+ETH, side = sign of BTC+ETH's L-hour log return   L 168 [134, 202]
  H2 kp036_h2_a_listing_momentum arena A  rank of the L-hour log return, long winners, short losers        L 168 [134, 202]
  H3 kp036_h3_a_listing_catchup  arena A  as H1 with arena A's basket                                       L 168 [134, 202]
  H4 kp036_h4_b_momentum         arena B  as H2 in arena B                                                  L 168 [134, 202]
  H5 kp036_h5_a_listing_short    arena A  short the arena equally, long BTC+ETH x h                         h 1.0 [0.8, 1.2]
  G1 kp036_g1_b_frog_in_the_pan  arena B  the second assistant's hypothesis 1 (notes/gen009_hypotheses_gemini.md):
                                          centred rank of the L-day return x max(0, sign(R_L) x daily sign agreement),
                                          demeaned and scaled                                                L 28 [14, 56] days
  H2 is STRUCK (ruling 1a: a ranking needs 10 names; arena A has fewer at 45% of decisions); its code stays.
Controls (the same rule on the kernel's top30 unit):
  C-L  H1's and H3's rule on top30 except BTC and ETH (basket), BTC and ETH as the hedge
  C-M  H4's rule on top30 (rank)
  C-S  H5's rule on top30 except BTC and ETH
  C-G1 G1's rule on top30 (rank)
Minimums (ruling 1): rank books 10 names; basket books 4 in arena A, 10 elsewhere; every basket book times min(1, k/10).
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for p in (str(ROOT), str(HERE)):
    if p not in sys.path:
        sys.path.insert(0, p)

from omr import constants as C  # noqa: E402
from omr import upipeline as UP  # noqa: E402

import g9_panel as G  # noqa: E402

BTC, ETH = "BTCUSDT", "ETHUSDT"
STALE_LAG_H = 720
# The minimum cross-section (the coordinator's ruling 1, stage 1b): a RANK book needs 10 names in every arena (the
# kernel's UNIVERSE_MIN_CS); a BASKET book needs 4 in arena A and 10 elsewhere. Every basket book is multiplied,
# whole (basket and hedge legs), by min(1, k / 10), k = the arena names in its cross-section at the decision.
RANK_KINDS = ("momentum", "frog")
BASKET_KINDS = ("catchup", "short")
MIN_RANK = 10
MIN_BASKET = {"A": 4, "B": 10, "T30": 10, "T30X": 10}
BASKET_FULL = 10                                       # the factor min(1, k / BASKET_FULL)


def min_cs(arena: str, kind: str) -> int:
    return MIN_RANK if kind in RANK_KINDS else MIN_BASKET[arena]


def basket_factor(k: int) -> float:
    return min(1.0, k / float(BASKET_FULL))

HYPS = {
    "H1": {"name": "kp036_h1_b_tier_catchup", "arena": "B", "kind": "catchup", "cls": "L", "control": "C-L",
           "params": {"L": (168, 134, 202)}},
    "H2": {"name": "kp036_h2_a_listing_momentum", "arena": "A", "kind": "momentum", "cls": "M", "control": "C-M",
           "params": {"L": (168, 134, 202)}},
    "H3": {"name": "kp036_h3_a_listing_catchup", "arena": "A", "kind": "catchup", "cls": "L", "control": "C-L",
           "params": {"L": (168, 134, 202)}},
    "H4": {"name": "kp036_h4_b_momentum", "arena": "B", "kind": "momentum", "cls": "M", "control": "C-M",
           "params": {"L": (168, 134, 202)}},
    "H5": {"name": "kp036_h5_a_listing_short", "arena": "A", "kind": "short", "cls": "S", "control": "C-S",
           "params": {"h": (1.0, 0.8, 1.2)}},
    # The second assistant's hypothesis 1 (notes/gen009_hypotheses_gemini.md), admitted as G1 by the coordinator.
    "G1": {"name": "kp036_g1_b_frog_in_the_pan", "arena": "B", "kind": "frog", "cls": "M", "control": "C-G1",
           "params": {"L": (28, 14, 56)}},
}
STRUCK_HYPS = ("H2",)                                  # ruling 1a: no ranking can be read in arena A
CONTROLS = {
    "C-G1": {"name": "kp036_ctl_top30_frog", "arena": "T30", "kind": "frog", "params": {"L": (28, 14, 56)}},
    "C-L": {"name": "kp036_ctl_top30_catchup", "arena": "T30X", "kind": "catchup", "params": {"L": (168, 134, 202)}},
    "C-M": {"name": "kp036_ctl_top30_momentum", "arena": "T30", "kind": "momentum", "params": {"L": (168, 134, 202)}},
    "C-S": {"name": "kp036_ctl_top30_short", "arena": "T30X", "kind": "short", "params": {"h": (1.0, 0.8, 1.2)}},
}
LABELS = ("default", "stale", "corner08", "corner12")


def spec(run: str) -> dict:
    if run in HYPS:
        return HYPS[run]
    if run in CONTROLS:
        return CONTROLS[run]
    raise KeyError(run)


def params_for(run: str, label: str) -> dict:
    """Default params; the corners move every declared param to 0.8 x or 1.2 x its default (integers rounded)."""
    ps = spec(run)["params"]
    if label in ("default", "stale"):
        return {k: v[0] for k, v in ps.items()}
    f = {"corner08": 0.8, "corner12": 1.2}[label]
    out = {}
    for k, (d, lo, hi) in ps.items():
        v = int(round(d * f)) if isinstance(d, int) else round(d * f, 10)
        if not (lo <= v <= hi):
            raise ValueError(f"{run} {label}: {k}={v} outside [{lo}, {hi}]")
        out[k] = v
    return out


# ---------------------------------------------------------------- membership of a book's arena
def panel_symbols(store: G.Store, mem, arena: str) -> list:
    """The columns of a book: every name that can be in its arena at some row of the store, plus BTC and ETH."""
    if arena == "A":
        names = [s for s in store.acts if G.first_bar_a(store, s) is not None]
    else:
        band = "arenaB" if arena == "B" else "top30"
        names = set()
        for i in range(len(mem.months)):
            if mem.known[i]:
                names.update(G.band_members(mem, i, band))
        names = list(names)
    return sorted(set(names) | ({BTC, ETH} & set(store.acts)))


def member_mask(store: G.Store, mem, arena: str, ns: np.ndarray, symbols: list) -> np.ndarray:
    if arena == "A":
        M = G.arena_a_mask(store, ns, symbols)
    elif arena == "B":
        M, _ = G.band_member_mask(mem, "arenaB", ns, symbols)
    else:
        M, _ = G.band_member_mask(mem, "top30", ns, symbols)
    if arena in ("A", "B", "T30X"):
        for s in (BTC, ETH):
            if s in symbols:
                M[:, symbols.index(s)] = False      # BTC and ETH are the hedge legs, never basket members
    return M


def _logret(close: np.ndarray, d: int, L: int) -> np.ndarray:
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.log(close[d] / close[d - L]) if d - L >= 0 else np.full(close.shape[1], np.nan)


def rank_weights(x: np.ndarray, sel: np.ndarray) -> np.ndarray:
    """Dollar-neutral rank weights over the selected names: z = rank - (k + 1) / 2 (ranks 1..k ascending, ties by
    column = name order), w = z / sum |z|; 0 elsewhere."""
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


def frog_window_hours(L: int) -> int:
    """G1 reads the daily closes of the decision's day and the L days before it: all 24 (L + 1) hours usable."""
    return 24 * (int(L) + 1) - 1


def kernel_cs_rank(a: np.ndarray) -> np.ndarray:
    """The kernel's cs_rank over the given names (omr/interp.py): average rank r (pandas, method average),
    mapped 2 (r - 1) / (k - 1) - 1 onto [-1, 1]."""
    import pandas as pd
    k = len(a)
    r = pd.Series(a).rank(method="average").to_numpy()
    return 2.0 * (r - 1.0) / (k - 1.0) - 1.0


def frog_weights(close: np.ndarray, d: int, sel: np.ndarray, L: int) -> np.ndarray:
    """G1 at decision row d (a 23:00 bar) over the selected names (all with a clean window of frog_window_hours):
    dc_j = the daily close j days back (close of the 23:00 bar), j = 0..L; R_L = dc_0 / dc_L - 1;
    r_d = dc_j / dc_(j+1) - 1, j = 0..L-1; agree = (#{r_d > 0} - #{r_d < 0}) / L;
    continuity = max(0, sign(R_L) * agree); raw = (u - 0.5) * continuity with u = (r - 1) / (k - 1) the rank on [0, 1]
    (= 0.5 x the kernel's cs_rank); w = cs_scale(cs_demean(raw)) with the kernel's sequential sums; 0 elsewhere.
    All zero when sum |cs_demean(raw)| = 0."""
    w = np.zeros(close.shape[1])
    idx = np.nonzero(sel)[0]
    k = len(idx)
    if k < 2:
        return w
    rows = d - 24 * np.arange(L + 1)
    dc = close[rows][:, idx]                                       # (L + 1) x k, row 0 = the decision's day
    with np.errstate(divide="ignore", invalid="ignore"):
        RL = dc[0] / dc[L] - 1.0
        rd = dc[:-1] / dc[1:] - 1.0
    agree = ((rd > 0).sum(axis=0) - (rd < 0).sum(axis=0)) / float(L)
    cont = np.maximum(0.0, np.sign(RL) * agree)
    if not (np.all(np.isfinite(RL)) and np.all(np.isfinite(rd))):
        raise ValueError("G1: a selected name has a non-finite daily return (its window should not be clean)")
    raw = 0.5 * kernel_cs_rank(RL) * cont
    dm = raw - np.cumsum(raw)[-1] / k                              # cs_demean, sequential sum in name order
    tot = np.cumsum(np.abs(dm))[-1]                                # cs_scale's sum
    if not tot > 0:
        return w
    w[idx] = dm / tot
    return w


def basket_weights(K: int, sel: np.ndarray, jb: int, je: int, kind: str, s: float = 1.0, h: float = 1.0) -> np.ndarray:
    """One basket book at a decision: catchup +s x 0.5 / k on the k selected names, -s x 0.25 on BTC and ETH; short
    -0.5 / k on the names, +h x 0.25 on BTC and ETH; then the kernel's weight rule; then the WHOLE book times
    min(1, k / 10) (ruling 1b)."""
    k = int(sel.sum())
    t = np.zeros(K)
    if kind == "catchup":
        t[sel] = s * 0.5 / k
        t[jb] = t[je] = -s * 0.25
    else:
        t[sel] = -0.5 / k
        t[jb] = t[je] = h * 0.25
    return UP.uweights(t[None, :])[0] * basket_factor(k)


# ---------------------------------------------------------------- one book
def decision_targets(store: G.Store, run: str, params: dict, end=None) -> dict:
    """Targets at every decision row of the store's grid, the panel and the masks. Returns {"panel", "symbols",
    "targets" (n_dec x K), "rows", "cs" (names in the cross-section per decision), "flat_reason"}."""
    sp = spec(run)
    arena, kind = sp["arena"], sp["kind"]
    mem = G.membership(store)
    symbols = panel_symbols(store, mem, arena)
    pan = G.Panel(store, symbols, end=end)
    ns = pan.ns
    M = member_mask(store, mem, arena, ns, symbols)
    tr = pan.tradable
    rows = G.decision_rows(pan.grid)
    K = len(symbols)
    tg = np.zeros((len(rows), K))
    cs = np.zeros(len(rows), dtype=np.int64)
    why = []
    jb, je = (symbols.index(BTC) if BTC in symbols else None), (symbols.index(ETH) if ETH in symbols else None)
    L = params.get("L")
    close = pan.close() if (kind in ("momentum", "catchup", "frog")) else None
    win = frog_window_hours(L) if kind == "frog" else L
    clean = G.window_clean(pan.usable, win) if L is not None else None
    mn = min_cs(arena, kind)
    for n, d in enumerate(rows):
        sel = M[d] & tr[d]
        if kind in RANK_KINDS:
            sel = sel & clean[d]
        cs[n] = int(sel.sum())
        if cs[n] < mn:
            why.append("cross_section")
            continue
        if kind == "momentum":
            tg[n] = rank_weights(_logret(close, d, L), sel)
            why.append(None)
            continue
        if kind == "frog":
            tg[n] = UP.uweights(frog_weights(close, d, sel, L)[None, :])[0]
            why.append(None if np.abs(tg[n]).sum() > 0 else "no_signal")
            continue
        if jb is None or je is None or not (tr[d, jb] and tr[d, je]):
            why.append("hedge_not_tradable")
            continue
        if kind == "catchup":
            if not (clean[d, jb] and clean[d, je]):
                why.append("hedge_unknown")
                continue
            r = _logret(close, d, L)
            m = 0.5 * (r[jb] + r[je])
            s = float(np.sign(m)) if np.isfinite(m) else 0.0
            if s == 0.0:
                why.append("no_side")
                continue
            tg[n] = basket_weights(K, sel, jb, je, "catchup", s=s)
        else:                                          # short: the arena equally short, BTC and ETH long x h
            tg[n] = basket_weights(K, sel, jb, je, "short", h=float(params["h"]))
        why.append(None)
    return {"panel": pan, "symbols": symbols, "targets": tg, "rows": rows, "cs": cs, "flat_reason": why}


def hold(targets: np.ndarray, rows: np.ndarray, tradable: np.ndarray) -> np.ndarray:
    """Hourly weights: the target of decision d from row d until the row before the next decision; a name is set to 0
    from the first row of the week at which it is not tradable, and stays 0 until the next decision."""
    Tn, K = tradable.shape
    W = np.zeros((Tn, K))
    for n, d in enumerate(rows):
        e = rows[n + 1] if n + 1 < len(rows) else Tn
        alive = np.logical_and.accumulate(tradable[d:e], axis=0)
        W[d:e] = targets[n][None, :] * alive
    return W


def stale_copy(W: np.ndarray, tradable: np.ndarray, lag: int = STALE_LAG_H) -> np.ndarray:
    """S5: W_stale[t] = W[t - 720 h] on the same names, 0 where the name is not tradable at t."""
    Ws = np.zeros_like(W)
    if W.shape[0] > lag:
        Ws[lag:] = W[:-lag]
    return np.where(tradable, Ws, 0.0)


def build(store: G.Store, run: str, label: str = "default", end=None) -> tuple:
    """(W on the panel grid, symbols, grid, detail) of one evaluation: run in HYPS or CONTROLS, label in LABELS."""
    p = params_for(run, label)
    dt_ = decision_targets(store, run, p, end=end)
    pan = dt_["panel"]
    W = hold(dt_["targets"], dt_["rows"], pan.tradable)
    if label == "stale":
        W = stale_copy(W, pan.tradable)
    return W, dt_["symbols"], pan.grid, {"params": p, "panel": pan, "cs": dt_["cs"], "rows": dt_["rows"],
                                         "flat_reason": dt_["flat_reason"], "targets": dt_["targets"],
                                         "stale_lag": STALE_LAG_H if label == "stale" else None}


# ---------------------------------------------------------------- the tripwire, from masks only
def coverage(store: G.Store, run: str, span_start) -> dict:
    """Decisions of the span at which the default book would have no cross-section, from masks only (membership,
    usable, funding fresh, clean windows; for basket books BTC and ETH tradable with a clean window). No value."""
    sp = spec(run)
    arena, kind = sp["arena"], sp["kind"]
    p = params_for(run, "default")
    mem = G.membership(store)
    symbols = panel_symbols(store, mem, arena)
    pan = G.Panel(store, symbols)
    M = member_mask(store, mem, arena, pan.ns, symbols)
    tr = pan.tradable
    L = p.get("L")
    win = frog_window_hours(L) if kind == "frog" else L
    clean = G.window_clean(pan.usable, win) if L is not None else None
    clean_h = G.window_clean(pan.usable, L) if L is not None else None     # BTC and ETH's own L-hour window (H1, H3)
    rows = G.decision_rows(pan.grid)
    t = pan.grid[rows]
    keep = (t + G.HOUR <= G.T(C.DEV_END)) & (t + G.HOUR + G.pd.Timedelta(days=7) > G.T(span_start))
    rows = rows[np.asarray(keep)]
    jb, je = symbols.index(BTC), symbols.index(ETH)
    mn = min_cs(arena, kind)
    none = 0
    counts = []
    for d in rows:
        sel = M[d] & tr[d]
        if kind in RANK_KINDS:
            sel = sel & clean[d]
        ok = int(sel.sum()) >= mn
        if kind in BASKET_KINDS:
            ok = ok and tr[d, jb] and tr[d, je] and (kind == "short" or (clean_h[d, jb] and clean_h[d, je]))
        counts.append(int(sel.sum()))
        none += int(not ok)
    return {"run": run, "decisions": int(len(rows)), "without_cross_section": int(none),
            "share": float(none / len(rows)) if len(rows) else None, "min_cs": mn,
            "names_mean": float(np.mean(counts)) if counts else None, "names_min": int(min(counts)) if counts else None}
