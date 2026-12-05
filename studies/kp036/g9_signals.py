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
Controls (the same rule on the kernel's top30 unit):
  C-L  H1's and H3's rule on top30 except BTC and ETH (basket), BTC and ETH as the hedge
  C-M  H2's and H4's rule on top30 (rank)
  C-S  H5's rule on top30 except BTC and ETH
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
# The minimum cross-section per arena (PLAN 3.1: 10 everywhere, the kernel's minimum). Arena A's is put to the
# coordinator (PLAN question 1); a ruling is written here in stage 1b, before any reading, and nowhere else.
MIN_CS = {"A": 10, "B": 10, "T30": 10, "T30X": 10}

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
}
CONTROLS = {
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
    close = pan.close() if (kind in ("momentum", "catchup")) else None
    clean = G.window_clean(pan.usable, L) if L is not None else None
    mn = MIN_CS[arena]
    for n, d in enumerate(rows):
        sel = M[d] & tr[d]
        if kind == "momentum":
            sel = sel & clean[d]
        cs[n] = int(sel.sum())
        if cs[n] < mn:
            why.append("cross_section")
            continue
        if kind == "momentum":
            tg[n] = rank_weights(_logret(close, d, L), sel)
            why.append(None)
            continue
        if jb is None or je is None or not (tr[d, jb] and tr[d, je]):
            why.append("hedge_not_tradable")
            continue
        t = np.zeros(K)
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
            t[sel] = s * 0.5 / cs[n]
            t[jb] = t[je] = -s * 0.25
        else:                                          # short: the arena equally short, BTC and ETH long x h
            h = float(params["h"])
            t[sel] = -0.5 / cs[n]
            t[jb] = t[je] = h * 0.25
        tg[n] = UP.uweights(t[None, :])[0]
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
                                         "flat_reason": dt_["flat_reason"]}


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
    clean = G.window_clean(pan.usable, L) if L is not None else None
    rows = G.decision_rows(pan.grid)
    t = pan.grid[rows]
    keep = (t + G.HOUR <= G.T(C.DEV_END)) & (t + G.HOUR + G.pd.Timedelta(days=7) > G.T(span_start))
    rows = rows[np.asarray(keep)]
    jb, je = symbols.index(BTC), symbols.index(ETH)
    none = 0
    counts = []
    for d in rows:
        sel = M[d] & tr[d]
        if kind == "momentum":
            sel = sel & clean[d]
        ok = int(sel.sum()) >= MIN_CS[arena]
        if kind != "momentum":
            ok = ok and tr[d, jb] and tr[d, je] and (kind == "short" or (clean[d, jb] and clean[d, je]))
        counts.append(int(sel.sum()))
        none += int(not ok)
    return {"run": run, "decisions": int(len(rows)), "without_cross_section": int(none),
            "share": float(none / len(rows)) if len(rows) else None, "min_cs": MIN_CS[arena],
            "names_mean": float(np.mean(counts)) if counts else None, "names_min": int(min(counts)) if counts else None}
