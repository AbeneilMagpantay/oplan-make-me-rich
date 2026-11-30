"""KP-035, generation 8, round 1: the BUILDER OF THE ALIGNED FIELDS. NOT kernel code; nothing in omr/ imports it.

The study's programs are in the kernel's own language (studies/kp035/programs/*.omr), unit core (BTCUSDT and ETHUSDT,
each coin alone, kind single), computed by the kernel's interpreter, stage 1 and core engine (omr.pipeline), called
from outside. The language has no field of another venue, so the study serves the other venues' signed flow through
two SLOT columns of each core frame, which the core engine, stage 1, the sandbox and the statistics never read
(pipeline.Market reads open, low, high and funding_rate; the liquidation ratios come from the kernel's own
load_liqs; no file of omr/engine.py, pipeline.py, stats.py, sandbox.py, datasets.py or evaluate.py names a volume
column):

    volume            := V(h) = the sum over the venues of each venue's taker-buy plus taker-sell size in hour h,
                         each in units of that venue's own trailing mean hourly size
    taker_buy_volume  := B(h) = the same sum of the taker-buy size alone

for the coin of the frame (BTCUSDT: HTX BTC-USD and Kraken XBT/USD; ETHUSDT: HTX ETH-USD and Kraken ETH/USD), with
h = the row's hour minus one (the margin). So daily(taker_buy_volume) / daily(volume) is the other venues' taker-buy
share of the day, each venue weighted by its own activity against its own norm: neither venue's size or unit decides
(request Q2 of the plan). The CONTROL is the same program on the kernel's frames UNMODIFIED: Binance's own volume and
taker_buy_volume of the perpetual (KP-034: "the same book with the other venues' signed flow replaced by Binance's
own signed flow of the same kind from the kernel's bars").

How a venue hour enters (PLAN version 1, "The data rules", fixed before any data):
1. THE MARGIN: kernel row t (the bar opening at t) reads venue hour t - 1 hour ONLY (MARGIN_ROWS = 1). Row t's value is
   known at its close, t + 1 hour; the weight decided then is executed at the open of row t + 1. So venue hour h (which
   closed at h + 1) first moves a trade at the open of the bar opening at h + 2: one full hour after it closed. Both
   venues show their trades live, so the venue's own service had shown them by then.
2. A FLOW IS NEVER CARRIED FORWARD. An hour is a sum; repeating it would count it twice. Generation 7's as-of bound of
   6 hours was made for a level (a price) and has nothing to apply to here: an hour that no venue covers is UNKNOWN,
   never zero, never repeated (stricter than the 6-hour bound).
3. THE SCALE of venue v at hour h: S_v(h) = the mean of its hourly size (taker buy + taker sell) over the hours it
   covers among the 720 hours ending at h (h included), defined when it covers at least 168 of them; it reads hours
   <= h only. Venue v contributes at hour h only where it covers h and S_v(h) is defined and positive.
4. THE AGGREGATE (request Q1): with REQUIRE_ALL_VENUES = False (proposed), V(h) and B(h) sum over the venues that
   contribute at h, and are unknown only when none does; with True, both venues must contribute.
Every quantity of row t reads venue hours <= t - 1 hour only.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for p in (str(ROOT), str(HERE)):
    if p not in sys.path:
        sys.path.insert(0, p)

from omr import constants as C  # noqa: E402

import g8_parse as P  # noqa: E402

MARGIN_ROWS = 1
SCALE_HOURS = 720
SCALE_MIN = 168
REQUIRE_ALL_VENUES = False            # request Q1: False = the venues that cover the hour; True = both venues
VENUES = ("htx", "kraken")            # summation order is fixed (bit-identical sums)
COINS = {C.CORE[0]: "BTC", C.CORE[1]: "ETH"}
SLOT_MAPS = {"H1": "hypothesis", "H1-stale": "hypothesis", "H1-control": "control"}
HOUR = pd.Timedelta(hours=1)
HOUR_NS = 3_600_000_000_000
FLOOR_NS = P.FLOOR_MS * 1_000_000


def _grid_pos(ts) -> int:
    """Position on the venue grid of the hour starting at ts (may be outside 0..N_HOURS-1)."""
    return int((pd.Timestamp(ts).as_unit("ns").value - FLOOR_NS) // HOUR_NS)


def venue_hours(store, venue: str, coin: str, cut=None):
    """(x, b, covered) on the grid: x = taker buy + taker sell size, b = taker buy size, zero where not covered. With
    `cut`, every venue hour the margin keeps out at the cut (hour > cut - 1 hour) is removed first."""
    a = store.hours(venue, coin)
    if a is None:
        return None
    cov = np.asarray(a["covered"], dtype=bool).copy()
    x = np.asarray(a["buy"], dtype=np.float64) + np.asarray(a["sell"], dtype=np.float64)
    b = np.asarray(a["buy"], dtype=np.float64).copy()
    if cut is not None:
        j = _grid_pos(pd.Timestamp(cut) - MARGIN_ROWS * HOUR)
        if j + 1 < len(cov):
            cov[max(j + 1, 0):] = False
    x = np.where(cov, x, 0.0)
    b = np.where(cov, b, 0.0)
    return x, b, cov


def trailing_scale(x: np.ndarray, cov: np.ndarray) -> np.ndarray:
    """S(h) = mean of x over the covered hours among h - 719 .. h; NaN with fewer than SCALE_MIN covered hours. A
    prefix sum: the value at h depends on hours <= h only."""
    cx = np.cumsum(x)
    cn = np.cumsum(cov.astype(np.int64))
    cx_lag = np.r_[np.zeros(SCALE_HOURS), cx[:-SCALE_HOURS]] if len(x) > SCALE_HOURS else np.zeros(len(x))
    cn_lag = np.r_[np.zeros(SCALE_HOURS, dtype=np.int64), cn[:-SCALE_HOURS]] if len(x) > SCALE_HOURS else \
        np.zeros(len(x), dtype=np.int64)
    n = cn - cn_lag
    with np.errstate(invalid="ignore", divide="ignore"):
        s = (cx - cx_lag) / np.maximum(n, 1)
    return np.where(n >= SCALE_MIN, s, np.nan)


def aggregate(store, coin: str, cut=None, require_all=None) -> dict:
    """Per venue hour on the grid: V, B (NaN where unknown), known, the number of venues contributing, and which."""
    require_all = REQUIRE_ALL_VENUES if require_all is None else require_all
    V = np.zeros(P.N_HOURS)
    B = np.zeros(P.N_HOURS)
    nv = np.zeros(P.N_HOURS, dtype=np.int64)
    per = {}
    for venue in VENUES:
        vh = venue_hours(store, venue, coin, cut)
        if vh is None:
            per[venue] = np.zeros(P.N_HOURS, dtype=bool)
            continue
        x, b, cov = vh
        s = trailing_scale(x, cov)
        ok = cov & np.isfinite(s) & (s > 0)
        ss = np.where(ok, s, 1.0)
        V = V + np.where(ok, x / ss, 0.0)
        B = B + np.where(ok, b / ss, 0.0)
        nv = nv + ok.astype(np.int64)
        per[venue] = ok
    known = (nv == len(VENUES)) if require_all else (nv > 0)
    return {"V": np.where(known, V, np.nan), "B": np.where(known, B, np.nan), "known": known, "n_venues": nv,
            "per_venue": per}


def _row_hours(ix: pd.DatetimeIndex, shift_rows: int) -> tuple:
    hrs = pd.DatetimeIndex(ix).as_unit("ns").asi8 - (MARGIN_ROWS - shift_rows) * HOUR_NS
    pos = (hrs - FLOOR_NS) // HOUR_NS
    inside = (pos >= 0) & (pos < P.N_HOURS) & ((hrs - FLOOR_NS) % HOUR_NS == 0)
    return np.where(inside, pos, 0), inside


def slot_columns(frames: dict, store, which: str, cut=None, shift_rows: int = 0) -> dict:
    """{symbol: (volume, taker_buy_volume)} on that frame's own index (cut at `cut`); {} for the control (the kernel's
    frames are left as they are). shift_rows: ONLY the synthetic negative tests use it (a deliberate look-ahead)."""
    if which == "control":
        return {}
    if which != "hypothesis":
        raise ValueError(f"unknown slot map {which!r}")
    out = {}
    for sym in C.CORE:
        ag = aggregate(store, COINS[sym], cut)
        ix = pd.DatetimeIndex(frames[sym].index).as_unit("ns")
        if cut is not None:
            ix = ix[ix <= cut]
        pos, inside = _row_hours(ix, shift_rows)
        vol = np.where(inside, ag["V"][pos], np.nan)
        tb = np.where(inside, ag["B"][pos], np.nan)
        out[sym] = (vol, tb)
    return out


def study_frames(frames: dict, store, which: str, cut=None, shift_rows: int = 0) -> dict:
    """The kernel's core frames with the two slots filled (copies; the control: the kernel's own columns); cut: every
    kernel row and every venue hour the margin keeps out dropped first (the truncation test)."""
    cols = slot_columns(frames, store, which, cut, shift_rows)
    out = {}
    for s, f in frames.items():
        g = f if cut is None else f[f.index <= cut]
        g = g.copy()
        if s in cols:
            g["volume"], g["taker_buy_volume"] = cols[s]
        out[s] = g
    return out


def mask_frames(frames: dict, store, which: str) -> dict:
    """The tripwire's input: each slot 1.0 where known and NaN where not (for the control, the kernel's own columns
    so marked), so that the kernel's interpreter computes the program's KNOWN channel without any value entering."""
    cols = slot_columns(frames, store, which)
    out = {}
    for s, f in frames.items():
        g = f.copy()
        if s in C.CORE:
            if s in cols:
                a, b = cols[s]
            else:
                a, b = g["volume"].to_numpy(dtype=np.float64), g["taker_buy_volume"].to_numpy(dtype=np.float64)
            g["volume"] = np.where(np.isfinite(a), 1.0, np.nan)
            g["taker_buy_volume"] = np.where(np.isfinite(b), 1.0, np.nan)
        out[s] = g
    return out


def detail(frames: dict, store) -> dict:
    """Per coin, per kernel row: whether the slot is known, how many venues contribute, and which (counts only)."""
    out = {}
    for sym in C.CORE:
        ag = aggregate(store, COINS[sym])
        ix = pd.DatetimeIndex(frames[sym].index).as_unit("ns")
        pos, inside = _row_hours(ix, 0)
        out[sym] = {"index": ix, "known": inside & ag["known"][pos], "n_venues": np.where(inside, ag["n_venues"][pos], 0),
                    "per_venue": {v: inside & ag["per_venue"][v][pos] for v in VENUES}}
    return out
