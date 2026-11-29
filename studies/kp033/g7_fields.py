"""KP-033, generation 7, round 1: the BUILDER OF THE ALIGNED FIELDS. NOT kernel code; nothing in omr/ imports it.

The study's programs are in the kernel's own language (studies/kp033/programs/*.omr), unit core (BTCUSDT and ETHUSDT,
each coin alone, kind single), computed by the kernel's interpreter, stage 1 and core engine (omr.pipeline), called
from outside. The language has no field of another venue, so the study serves the venues through two SLOT columns of
each core frame, which the core engine and stage 1 never read (pipeline.Market reads open, low, high and funding_rate;
the mark-price liquidation ratios come from the kernel's own load_liqs):

    volume            := the OTHER VENUES' ETH/BTC price ratio (for ETHUSDT; its inverse for BTCUSDT)
    taker_buy_volume  := BINANCE's own ETH/BTC price ratio at the same hour(s) (for ETHUSDT; its inverse for BTCUSDT)

so that log(volume / taker_buy_volume) is the venues' relative price of ETH against BTC over Binance's, +g for ETH
and exactly -g for BTC (the book is long one coin and short the other by construction). Every other column of every
frame is the kernel's own, read by the kernel's loaders under the dev_end ceiling.

How a venue bar enters (PLAN version 1, "The data rules", fixed before any data):
1. A venue's ratio at hour h exists only where BOTH its coins have a bar of hour h (Upbit KRW-ETH / KRW-BTC, both in
   won, so the won-dollar rate cancels exactly; Deribit ETH-PERPETUAL / BTC-PERPETUAL, both in dollars) and Binance's
   two closes of the same hour exist in the kernel's frames.
2. THE MARGIN: the slot of kernel row t (the bar opening at t) may use venue hours h <= t - 1 hour only
   (MARGIN_ROWS = 1). Row t's value is known at its close, t + 1 hour; the weight decided then is executed at the open
   of row t + 1. So venue bar h (which closed at h + 1) first moves a trade at the open of the bar opening at h + 2,
   one full hour after it closed; never earlier.
3. AS-OF, BOUNDED: at row t each venue contributes its last hour h' <= t - 1 with a ratio, if t - 1 - h' <= 6 hours
   (the kernel's own staleness bound for mark_close and index_close, MARK_MAX_STALE_HOURS). Binance's ratio is taken
   at the SAME hour h' (like with like). Older than 6 hours: unknown, never zero, never filled.
4. THE AGGREGATE (the human's "exchanges taken together"): both venues must be known; the slot pair is the geometric
   mean of the two venues' ratios over the geometric mean of Binance's ratios at their two hours.
5. THE CONTROL (KP-033: the same book with the other venues' quantity replaced by the kernel's own Binance quantity of
   the same kind, "its price against its own average"): volume := Binance's own ETH/BTC ratio, geometric mean over
   the CTRL_HOURS (672 = 28 days) hourly ratios ending at hour t - 1 (at least CTRL_MIN of them present); the
   taker_buy_volume slot is the hypothesis's; served only where the hypothesis's slots are known (coverage matched).
Every quantity of row t reads venue bars of hours <= t - 1 and kernel rows <= t - 1 only.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from omr import constants as C  # noqa: E402

MARGIN_ROWS = 1                      # venue hour h usable from kernel row h + 1 (first trade at the open of h + 2)
STALE_HOURS = C.MARK_MAX_STALE_HOURS  # 6: the kernel's own bound for mark_close / index_close
CTRL_HOURS = 672                     # the control's reference: Binance's own ratio over the last 28 days
CTRL_MIN = 600                       # hours of that window that must be present
VENUES = (("upbit", "KRW-ETH", "KRW-BTC"), ("deribit", "ETH-PERPETUAL", "BTC-PERPETUAL"))
SLOT_MAPS = {   # program stem -> which slot pair it reads (PLAN version 1; control B added in stage 1b, ruling C4)
    "kp033_h1_venue_gap": "hypothesis",
    "kp033_h1_venue_gap_stale": "hypothesis",
    "kp033_h1_venue_gap_ctl": "control",
    "kp033_h1_venue_gap_ctlx": "control_index",
}
# Control B (ruling C4, stage 1b): volume := Binance's own INDEX ratio, ETH index_close / BTC index_close, at the SAME
# hour(s) h' as H1's slot (the same margin, the same as-of hours, like with like), taker_buy_volume := Binance's
# perpetual ratio as in H1; the index bar of hour h' itself must exist for both coins (the frame's index_klines.new is
# True at h'), else unknown, never filled; served only where H1's slots are known.
HOUR = pd.Timedelta(hours=1)
HOUR_NS = 3_600_000_000_000


def _ns(ix) -> np.ndarray:
    return pd.DatetimeIndex(ix).as_unit("ns").asi8


def binance_ratio(frames: dict, cut=None) -> pd.Series:
    """Binance's own ETH/BTC close ratio on the hours where both kernel closes exist (rows <= cut)."""
    e = frames[C.CORE[1]]["close"]
    b = frames[C.CORE[0]]["close"]
    if cut is not None:
        e, b = e[e.index <= cut], b[b.index <= cut]
    r = (e / b.reindex(e.index)).astype(np.float64)
    r = r[np.isfinite(r.to_numpy()) & (r.to_numpy() > 0)]
    r.index = pd.DatetimeIndex(r.index).as_unit("ns")
    return r


def venue_ratio(venues, venue: str, m_eth: str, m_btc: str, cut=None) -> pd.Series:
    """The venue's ETH/BTC close ratio on the hours where both its coins have a bar (bars with open hour <= cut - 1
    hour only when cut is given, so that nothing the margin forbids at the cut is even present)."""
    e, b = venues.bars(venue, m_eth), venues.bars(venue, m_btc)
    if e is None or b is None or len(e) == 0 or len(b) == 0:
        return pd.Series(dtype=np.float64, index=pd.DatetimeIndex([], tz="UTC").as_unit("ns"))
    e, b = e["close"], b["close"]
    if cut is not None:
        lim = pd.Timestamp(cut) - MARGIN_ROWS * HOUR
        e, b = e[e.index <= lim], b[b.index <= lim]
    j = e.index.intersection(b.index)
    r = (e.reindex(j) / b.reindex(j)).astype(np.float64)
    r.index = pd.DatetimeIndex(r.index).as_unit("ns")
    return r


def _asof(rows_ns: np.ndarray, hours_ns: np.ndarray, vals: np.ndarray, shift_rows: int = 0):
    """For each kernel row t: the last venue hour h' <= t - MARGIN_ROWS + shift_rows with a value, if that hour is at
    most STALE_HOURS older than t - MARGIN_ROWS + shift_rows. Returns (value, hour h' in ns, ok). shift_rows: ONLY the
    synthetic negative tests use it (a deliberate look-ahead); always 0 in the study."""
    lim = rows_ns - (MARGIN_ROWS - shift_rows) * HOUR_NS
    pos = np.searchsorted(hours_ns, lim, side="right") - 1
    ok = pos >= 0
    p = np.where(ok, pos, 0)
    h = np.where(ok, hours_ns[p] if len(hours_ns) else 0, 0)
    ok = ok & (lim - h <= STALE_HOURS * HOUR_NS) if len(hours_ns) else np.zeros(len(rows_ns), dtype=bool)
    v = np.where(ok, vals[p] if len(vals) else np.nan, np.nan)
    return v, h, ok


def detail(frames: dict, venues, cut=None, shift_rows: int = 0) -> dict:
    """Per kernel row (the union index of the core frames, cut at `cut`): the venues' aggregate ratio, Binance's ratio
    at the same hours, the control's reference ratio, the known masks and the as-of ages. Reads only venue bars of
    hours <= row - 1 hour and kernel rows <= row - 1 hour."""
    idx = pd.DatetimeIndex(frames[C.CORE[0]].index).union(pd.DatetimeIndex(frames[C.CORE[1]].index)).as_unit("ns")
    if cut is not None:
        idx = idx[idx <= cut]
    rows = idx.asi8
    rb = binance_ratio(frames, cut)
    rb_ns, rb_v = _ns(rb.index), rb.to_numpy(dtype=np.float64)
    ib = index_ratio(frames, cut)
    ib_ns, ib_v = _ns(ib.index), ib.to_numpy(dtype=np.float64)
    logs, refs, oks, ages, ilogs = [], [], [], {}, []
    for venue, me, mb in VENUES:
        rv = venue_ratio(venues, venue, me, mb, cut)
        # like with like: keep only venue hours at which Binance's ratio of the same hour exists
        j = np.isin(_ns(rv.index), rb_ns)
        hv = _ns(rv.index)[j]
        vv = rv.to_numpy(dtype=np.float64)[j]
        val, h, ok = _asof(rows, hv, vv, shift_rows)
        bpos = np.searchsorted(rb_ns, h)
        bpos = np.clip(bpos, 0, max(len(rb_ns) - 1, 0))
        bval = np.where(ok, rb_v[bpos] if len(rb_v) else np.nan, np.nan)
        logs.append(np.log(val))
        refs.append(np.log(bval))
        oks.append(ok)
        if len(ib_ns):                                       # control B: the index ratio of the same hour h'
            ipos = np.clip(np.searchsorted(ib_ns, h), 0, len(ib_ns) - 1)
            ihit = ok & (ib_ns[ipos] == h)
            ilogs.append(np.where(ihit, np.log(np.where(ihit, ib_v[ipos], 1.0)), np.nan))
        else:
            ilogs.append(np.full(len(rows), np.nan))
        lim = rows - (MARGIN_ROWS - shift_rows) * HOUR_NS
        ages[venue] = np.where(ok, (lim - h) // HOUR_NS, -1)
    known = np.logical_and.reduce(oks)
    with np.errstate(invalid="ignore"):
        agg = np.where(known, np.exp(0.5 * (logs[0] + logs[1])), np.nan)
        ref = np.where(known, np.exp(0.5 * (refs[0] + refs[1])), np.nan)
    # the control's reference: Binance's own ratio, geometric mean over the CTRL_HOURS hours ending at row - 1 hour
    lr = pd.Series(np.log(rb_v), index=pd.DatetimeIndex(pd.to_datetime(rb_ns, unit="ns", utc=True)).as_unit("ns"))
    full = lr.reindex(pd.date_range(idx[0] - CTRL_HOURS * HOUR, idx[-1], freq="h").as_unit("ns")) if len(idx) else lr
    s = full.rolling(CTRL_HOURS, min_periods=CTRL_MIN).mean()          # window ends at its own hour, trailing only
    ctl_at = s.reindex(pd.DatetimeIndex(pd.to_datetime(rows - (MARGIN_ROWS - shift_rows) * HOUR_NS, unit="ns",
                                                       utc=True)).as_unit("ns")).to_numpy(dtype=np.float64)
    ctl = np.where(known & np.isfinite(ctl_at), np.exp(ctl_at), np.nan)
    with np.errstate(invalid="ignore"):
        ctlx = np.where(known, np.exp(0.5 * (ilogs[0] + ilogs[1])), np.nan)
    return {"index": idx, "agg": agg, "ref": ref, "ctl": ctl, "ctlx": ctlx, "known": known,
            "known_ctl": np.isfinite(ctl), "known_ctlx": np.isfinite(ctlx), "age_upbit": ages["upbit"],
            "age_deribit": ages["deribit"], "ok_upbit": oks[0], "ok_deribit": oks[1]}


def index_ratio(frames: dict, cut=None) -> pd.Series:
    """Binance's own ETH/BTC INDEX ratio on the hours at which BOTH coins' index bar of that hour exists (the frame's
    index_klines.new is True there; the as-of filled column is never used across hours); rows <= cut."""
    e, b = frames[C.CORE[1]], frames[C.CORE[0]]
    cols = ("index_klines.close", "index_klines.new")
    if not all(c in e.columns and c in b.columns for c in cols):
        return pd.Series(dtype=np.float64, index=pd.DatetimeIndex([], tz="UTC").as_unit("ns"))
    if cut is not None:
        e, b = e[e.index <= cut], b[b.index <= cut]
    ee = e["index_klines.close"].where(e["index_klines.new"].astype(bool))
    bb = b["index_klines.close"].where(b["index_klines.new"].astype(bool)).reindex(ee.index)
    r = (ee / bb).astype(np.float64)
    r = r[np.isfinite(r.to_numpy()) & (r.to_numpy() > 0)]
    r.index = pd.DatetimeIndex(r.index).as_unit("ns")
    return r


def slot_columns(frames: dict, venues, which: str, cut=None, shift_rows: int = 0) -> dict:
    """{symbol: (volume, taker_buy_volume) arrays on that frame's own index (cut at `cut`)}."""
    d = detail(frames, venues, cut, shift_rows)
    if which == "hypothesis":
        num, den = d["agg"], d["ref"]
    elif which == "control":
        num, den = d["ctl"], np.where(np.isfinite(d["ctl"]), d["ref"], np.nan)
    elif which == "control_index":
        num, den = d["ctlx"], np.where(np.isfinite(d["ctlx"]), d["ref"], np.nan)
    else:
        raise ValueError(f"unknown slot map {which!r}")
    out = {}
    for s in C.CORE:
        ix = pd.DatetimeIndex(frames[s].index).as_unit("ns")
        if cut is not None:
            ix = ix[ix <= cut]
        sn = pd.Series(num, index=d["index"]).reindex(ix).to_numpy(dtype=np.float64)
        sd = pd.Series(den, index=d["index"]).reindex(ix).to_numpy(dtype=np.float64)
        if s == C.CORE[0]:                                  # BTCUSDT: the inverse ratios (gap exactly -g)
            with np.errstate(divide="ignore", invalid="ignore"):
                sn, sd = 1.0 / sn, 1.0 / sd
        out[s] = (sn, sd)
    return out


def study_frames(frames: dict, venues, which: str, cut=None, shift_rows: int = 0) -> dict:
    """The kernel's core frames with the two slots filled (copies); cut: every kernel row and venue bar after the cut
    dropped first (the truncation test). Every other column is the kernel's own."""
    cols = slot_columns(frames, venues, which, cut, shift_rows)
    out = {}
    for s, f in frames.items():
        g = f if cut is None else f[f.index <= cut]
        g = g.copy()
        if s in cols:
            g["volume"], g["taker_buy_volume"] = cols[s]
        out[s] = g
    return out


def mask_frames(frames: dict, venues, which: str) -> dict:
    """The tripwire's input: the same frames with each slot replaced by 1.0 where known and NaN where not, so that
    the kernel's interpreter computes the program's KNOWN channel without any venue value entering."""
    cols = slot_columns(frames, venues, which)
    out = {}
    for s, f in frames.items():
        g = f.copy()
        if s in cols:
            a, b = cols[s]
            g["volume"] = np.where(np.isfinite(a), 1.0, np.nan)
            g["taker_buy_volume"] = np.where(np.isfinite(b), 1.0, np.nan)
        out[s] = g
    return out
