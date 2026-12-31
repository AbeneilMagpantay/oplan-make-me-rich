"""KP-044 rule 9, generation 14, round 1: THE BOOKS (generations/gen014/PLAN.md). NOT kernel code; nothing in omr/ imports it.

The second assistant's four patterns of the market watch that the old years can test, as it wrote them down in the week
(notes/watch/gemini_0.md, gemini_2.md, gemini_5.md), read at each hour's close t of a coin in play. m1 = log(close t / close
t - 1); u = the coin's usual hour: the sample standard deviation of its hourly log returns in the 720 hours before the UTC day
of t (at least 200 of them known), as in the watch.

  G1 climax fade        |m1| >= 2.5 u, m1 goes on from the three hours before it, |log(close t / close t - 4)| >= 5 u:
                        the other side of m1, 4 hours; every coin, BTC too; no hedge
  G2 quiet breakout     the 24 hourly returns before t spread at most 1 u; |m1| >= 3 u; the hour's volume (USD) is at least 2.5
                        times the mean of the 24 before it; it closes in the outer 30 percent of its range on the side of m1:
                        with m1, 8 hours, hedged
  G4 sweep rejection    log(high / low) >= 3 u; volume at least 2 times the mean of the 24 hours before; high above their highest
                        high and close in the lower 40 percent of the range: short; low under their lowest low and close in
                        the upper 40 percent: long; 6 hours, hedged
  G5 confirmed turn     log(close t - 1 / close t - 5) >= 4.5 u and m1 <= -1 u: short; both the other way: long; 6 hours, hedged

Controls (read only after a passed first bar; the same rule with its claimed ingredient taken out):
  C-G1 without the run before it (|m1| >= 2.5 u alone); C-G2 without the quiet day; C-G4 without the rejection (wherever the hour
  closes; none when it went beyond both ends); C-G5 without the turn (the same four hours, to t - 1, moved 4.5 u: the other side,
  whatever hour t did).

THE BOOK. What fires in one hour is one case ("equal money across triggered coins", "averaged equally if multiple"): CASE of equity,
split equally over its coins, from the next open for H hours; when hedged, half of each coin's part is in the coin and half the other
way in BTCUSDT. Every hour that fits is a case of its own and cases add up, as they were counted in the watch. A part is dropped from
the first hour at which its coin may not be held, its hedge with it; the other parts stay as they are. The gross is at most 1 (three
cases fit in full): above it all weights shrink alike, so that the hedge stays whole (fit). The kernel's engine trades only when some
weight is off by more than 0.01 of equity: CASE is a third so that thirty coins at once (0.011 each) are still traded. A number exactly
on a line counts (TINY). Everything at t uses rows up to t only.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for p in (str(ROOT), str(ROOT / "studies" / "kp040"), str(HERE)):
    if p not in sys.path:
        sys.path.insert(0, p)

from omr import upipeline as UP  # noqa: E402

import g12_eval as EV  # noqa: E402  (frozen files of generation 12; their hashes are lines of the plan)
import g12_panel as G  # noqa: E402
import g12_signals as SG  # noqa: E402

CASE = 1.0 / 3.0                                        # of equity, on all that fires in one hour together
TINY = 1e-9
LEAST = 200
CORNERS = {"corner08": 0.8, "corner12": 1.2}
WHOLE = ("H", "L", "B", "W")                            # horizons: rounded half up; the others are thresholds
RUNS = {
    "G1": {"hedge": False, "btc": True, "control": "C-G1", "params": {"a": 2.5, "b": 5.0, "L": 3, "W": 720, "H": 4}},
    "G2": {"hedge": True, "btc": False, "control": "C-G2", "params": {"q": 1.0, "a": 3.0, "v": 2.5, "x": 0.30, "B": 24, "W": 720, "H": 8}},
    "G4": {"hedge": True, "btc": False, "control": "C-G4", "params": {"a": 3.0, "v": 2.0, "x": 0.40, "B": 24, "W": 720, "H": 6}},
    "G5": {"hedge": True, "btc": False, "control": "C-G5", "params": {"b": 4.5, "a": 1.0, "L": 4, "W": 720, "H": 6}},
}


def spec(run: str) -> dict:
    return RUNS[run[2:] if run.startswith("C-") else run]


def params_for(run: str, label: str = "default") -> dict:
    p = dict(spec(run)["params"])
    f = CORNERS.get(label, 1.0)
    return p if f == 1.0 else {k: max(1, int(math.floor(v * f + 0.5))) if k in WHOLE else round(v * f, 10) for k, v in p.items()}


# ---------------------------------------------------------------- the fields and the usual hour
def back(x: np.ndarray, k: int) -> np.ndarray:
    out = np.full(x.shape, np.nan)
    out[k:] = x[:-k] if k else x
    return out


def usual_hour(r: np.ndarray, hour_of_day: np.ndarray, W: int) -> np.ndarray:
    """u at row t: over the known returns in the W hours before 00:00 UTC of t's day; NaN under 200 of them."""
    known = np.isfinite(r)
    x = np.where(known, r, 0.0)
    zero = np.zeros((1, r.shape[1]))
    c1, c2 = (np.vstack([zero, np.cumsum(y, axis=0)]) for y in (x, x * x))
    cn = np.vstack([zero, np.cumsum(known, axis=0, dtype=np.float64)])
    d0 = np.arange(len(r)) - hour_of_day
    lo = np.maximum(d0 - W, 0)
    ok = d0 - W >= 0
    d0 = np.maximum(d0, 0)
    n, s1, s2 = cn[d0] - cn[lo], c1[d0] - c1[lo], c2[d0] - c2[lo]
    with np.errstate(divide="ignore", invalid="ignore"):
        u = np.sqrt(np.maximum(s2 - s1 * s1 / n, 0.0) / (n - 1.0))
    return np.where(ok[:, None] & (n >= LEAST) & (u > 0), u, np.nan)


def mean_before(x: np.ndarray, B: int) -> np.ndarray:
    s, ok = SG.prior_window_sum(x, B)
    return np.where(ok, s / float(B), np.nan)


def spread_before(r: np.ndarray, B: int) -> np.ndarray:
    """The sample standard deviation of the B returns before t; NaN when one of them is not known."""
    m = mean_before(r, B)
    s2, ok = SG.prior_window_sum(r * r, B)
    with np.errstate(invalid="ignore"):
        return np.where(ok, np.sqrt(np.maximum(s2 - B * m * m, 0.0) / (B - 1.0)), np.nan)


def sides(run: str, f: dict, p: dict) -> np.ndarray:
    """T x K: the side taken at the close of t (+1 long, -1 short, 0 no event) of every coin, in play or not."""
    c, u = f["close"], f["u"]
    c1 = back(c, 1)
    rule, ctl = (run[2:], True) if run.startswith("C-") else (run, False)
    with np.errstate(divide="ignore", invalid="ignore"):
        m1 = np.log(c / c1)
        if rule == "G1":
            cl = back(c, 1 + p["L"])
            fire = np.abs(m1) >= p["a"] * u - TINY
            if not ctl:
                fire &= ((c - c1) * (c1 - cl) > 0) & (np.abs(np.log(c / cl)) >= p["b"] * u - TINY)
            return np.where(fire, -np.sign(m1), 0.0)
        if rule == "G5":
            run4 = np.log(c1 / back(c, 1 + p["L"]))
            if ctl:
                return np.where((np.abs(run4) >= p["b"] * u - TINY) & np.isfinite(m1), -np.sign(run4), 0.0)
            down = (run4 >= p["b"] * u - TINY) & (m1 <= -p["a"] * u + TINY)
            up = (run4 <= -p["b"] * u + TINY) & (m1 >= p["a"] * u - TINY)
            return np.where(up, 1.0, np.where(down, -1.0, 0.0))
        h, low, v = f["high"], f["low"], f["volume"]
        place = (c - low) / (h - low)
        loud = (h > low) & (v >= p["v"] * mean_before(v, p["B"]) * (1.0 - TINY))
        if rule == "G2":
            fire = loud & (np.abs(m1) >= p["a"] * u - TINY)
            fire &= np.where(m1 > 0, place >= 1.0 - p["x"] - TINY, place <= p["x"] + TINY)
            if not ctl:
                fire &= spread_before(m1, p["B"]) <= p["q"] * u + TINY
            return np.where(fire, np.sign(m1), 0.0)
        if rule == "G4":
            top = pd.DataFrame(back(h, 1)).rolling(p["B"], min_periods=p["B"]).max().to_numpy()
            floor = pd.DataFrame(back(low, 1)).rolling(p["B"], min_periods=p["B"]).min().to_numpy()
            fire = loud & (np.log(h / low) >= p["a"] * u - TINY)
            over, under = fire & (h > top), fire & (low < floor)
            if ctl:
                return np.where(over & ~under, -1.0, np.where(under & ~over, 1.0, 0.0))
            return np.where(over & (place <= p["x"] + TINY), -1.0, np.where(under & (place >= 1.0 - p["x"] - TINY), 1.0, 0.0))
    raise KeyError(run)


# ---------------------------------------------------------------- the book
def book(side: np.ndarray, alive: np.ndarray, H: int, hedge: int | None) -> np.ndarray:
    """The cases' weights before the kernel's weight rule: row t is executed at the open of t + 1. hedge: BTC's column or None."""
    Tn = len(side)
    W = np.zeros(side.shape)
    rows, cols = np.nonzero(side)
    s = side[rows, cols] * CASE / np.count_nonzero(side, axis=1)[rows] * (1.0 if hedge is None else 0.5)
    own, other = np.ones(len(rows), dtype=bool), np.ones(len(rows), dtype=bool)
    for k in range(H):
        r = np.minimum(rows + k, Tn - 1)
        inside = rows + k < Tn
        own &= inside & alive[r, cols]
        np.add.at(W, (r[own], cols[own]), s[own])
        if hedge is not None:
            other &= own & alive[r, hedge]
            np.add.at(W, (r[other], np.full(int(other.sum()), hedge)), -s[other])
    return W


def fit(raw: np.ndarray) -> np.ndarray:
    """At most a gross of 1, every weight scaled alike, so that a hedge stays as large as what it hedges: the kernel's own rule cuts a
    single name (BTC, which carries all hedges) at 1 before it looks at the gross. After this the kernel's rule has nothing to do."""
    gross = np.cumsum(np.abs(raw), axis=1)[:, -1:]      # in column order, as the kernel sums it
    return UP.uweights(np.where(gross > 1.0, raw / np.where(gross > 1.0, gross, 1.0), raw))


def fields(pan: G.Panel, W: int, leak: int = 0) -> dict:
    f = {"close": pan.close(), "high": pan.field("high"), "low": pan.field("low"), "volume": pan.field("quote_volume")}
    if leak:                                            # TESTS ONLY: a planted look-ahead
        f = {k: SG.shift_ahead(x, leak) for k, x in f.items()}
    f["u"] = usual_hour(SG.logret(f["close"]), pan.grid.hour.to_numpy(), W)
    return f


def build(store: G.Store, run: str, label: str = "default", leak: int = 0) -> tuple:
    """(weights T x K, symbols, grid, detail) of one book from one store."""
    sp, p = spec(run), params_for(run, label)
    mem = G.membership(store)
    syms = G.arena_symbols(store, mem)
    pan = G.Panel(store, syms)
    ms = G.arena_masks(store, pan, mem)
    jb = pan.col.get(G.BTC)
    names = ms["alts"].copy()
    if sp["btc"] and jb is not None:
        names[:, jb] = ms["alive"][:, jb] & ms["unit_known"]
    side = np.where(names, sides(run, fields(pan, p["W"], leak), p), 0.0)
    hedge = jb if sp["hedge"] else None
    if sp["hedge"] and jb is None:
        side[:] = 0.0
    W = fit(book(side, ms["alive"], p["H"], hedge))
    if label == "late":
        W = SG.late_copy(W, ms["alive"], False)
    return W, syms, pan.grid, {"params": p, "panel": pan, "alive": ms["alive"], "side": side, "hedge": hedge, "jb": jb,
                               "late_lag": SG.LATE_LAG_H if label == "late" else None}


def book_check(det: dict, W: np.ndarray, lo: int) -> dict:
    """The book written a second time, event by event in plain steps, apart from book(): every row from lo on, within 1e-12."""
    side, alive, H, jb = det["side"], det["alive"], det["params"]["H"], det["hedge"]
    Tn, K = side.shape
    raw = [[0.0] * K for _ in range(Tn)]
    n = 0
    for t in range(Tn):
        fired = [int(i) for i in np.nonzero(side[t])[0]]
        n += len(fired)
        for i in fired:
            money = CASE / len(fired)                   # this coin's part of the hour's money
            leg = float(side[t, i]) * (money if jb is None else money / 2)
            for r in range(t, min(t + H, Tn)):
                if not alive[r, i]:
                    break
                raw[r][i] += leg
            if jb is not None:
                for r in range(t, min(t + H, Tn)):
                    if not alive[r, i] or not alive[r, jb]:
                        break
                    raw[r][jb] -= leg
    want = np.array(raw)
    gross = np.abs(want).sum(axis=1, keepdims=True)
    want = np.where(gross > 1.0, want / np.where(gross > 0, gross, 1.0), want)
    if det["late_lag"]:
        moved = np.zeros_like(want)
        moved[det["late_lag"]:] = want[:-det["late_lag"]]
        want = np.where(alive, moved, 0.0)
    worst = float(np.max(np.abs(want[lo:] - W[lo:]))) if len(W) > lo else 0.0
    return {"pass": bool(worst <= 1e-12), "events": n, "largest_difference": worst}


# ---------------------------------------------------------------- the readings
def cases(det: dict, lo: int, hi: int) -> dict:
    """As the watch counts them, beside the screen and with no part in it: each event from the next open for H hours, less 0.25
    percent (BTC and ETH 0.15; hedged: half in the coin, half in BTC), funding left out; events of one hour are one case. Events of rows
    lo..hi whose hours all lie inside the panel and are usable."""
    op, side, H, jb = det["panel"].engine()["op"], det["side"], det["params"]["H"], det["hedge"]
    cheap = {det["jb"], det["panel"].col.get(G.ETH)}
    box = {}
    for t, i in zip(*np.nonzero(side)):
        if not lo <= t <= hi or t + 1 + H >= len(op):
            continue
        gain = side[t, i] * (op[t + 1 + H, i] / op[t + 1, i] - 1.0) - (0.0015 if i in cheap else 0.0025)
        if jb is not None:
            gain = 0.5 * gain + 0.5 * (-side[t, i] * (op[t + 1 + H, jb] / op[t + 1, jb] - 1.0) - 0.0015)
        if math.isfinite(gain):
            box.setdefault(int(t), []).append(float(gain))
    x = np.array([sum(v) / len(v) for v in box.values()])
    n = len(x)
    return {"events": int(sum(len(v) for v in box.values())), "cases": n, "above_zero": int((x > 0).sum()),
            "average": float(x.mean()) if n else None, "median": float(np.median(x)) if n else None,
            "standard_error": float(x.std(ddof=1) / math.sqrt(n)) if n > 1 else None}


def evaluate(store: G.Store, run: str, label: str = "default", span_start=None, n_random: int = EV.TRUNC_RANDOM) -> dict:
    """One evaluation: the weights; the truncation test, the second writing of the book and the engine check (a failure of any:
    VOID); the readings at the arena's cost, twice it and none; for a pattern's default the first bar and the cases."""
    W, syms, g, det = build(store, run, label)
    span = G.T(span_start) if span_start is not None else G.t_span_start(store)
    s, e = int(g.get_loc(G.DEV_START)), int(g.get_loc(G.DEV_CUT))
    cuts = EV.truncation_cuts(g, W, n_random)
    row = {"run": run, "label": label, "params": det["params"], "events_dev": int((det["side"][s:e + 1] != 0).sum()),
           "hours_in_the_book": int((np.abs(W[int(g.get_loc(span)) - 1:e]).sum(axis=1) > 0).sum())}      # the engine may hold parts under 0.01 longer
    row["truncation"] = EV.truncation_test(lambda st: build(st, run, label)[:3], store, W, syms, g, cuts["cuts"])
    row["book_check"] = book_check(det, W, s - 1)
    for name in ("truncation", "book_check"):
        if not row[name]["pass"]:
            return {**row, "status": "void", "void_cause": name}
    rd = EV.reading(W, det["panel"], "T", span)
    if not EV.engine_check_ok(rd["cost"]["engine_check"]):
        return {**row, "status": "void", "void_cause": "engine_check", "engine_check": rd["cost"]["engine_check"]}
    row.update({"reading": rd, "status": "ok"})
    if label == "default":
        row["cases"] = cases(det, max(s, int(g.get_loc(span))), e)
        if run in RUNS:
            row["first_bar"] = EV.first_bar(rd)
    return row
