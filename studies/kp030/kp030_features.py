"""KP-030 premise study (generation 5, round 1): the SLOT BUILDER. NOT kernel code; nothing in omr/ imports it.

The study's programs are written in the kernel's own language (studies/kp030/programs/*.omr) and computed by the
kernel's own interpreter, block machinery, stage 1 and engine, exactly as KP-029's were. The language has no
one-minute field, so the study serves hourly series built from one-minute bars through SLOT columns of the
perpetual klines table, filled by the kernel's UData(loader=...) argument (nothing of the kernel is replaced):

    volume, taker_buy_volume                    (unit V in the language)    - the two slots KP-029 used
    quote_volume, taker_buy_quote_volume        (unit P V)                  - two more, for H-M3 and C-M3 only

None of the four is read by the engine, the activity, the membership or the in-play mask (omr/upipeline.py
ENGINE_KLINE_COLS = open, high, low, close, trades, is_gap; the activity is the kernel's own, built by load_udata's
first pass from its own klines and handed over unchanged), so a slot changes what the PROGRAM reads and nothing else.
A ratio is formed in the program only within a pair of the same unit, so units cancel; every slot holds an ADDITIVE,
NON-NEGATIVE quantity of the hour (the kernel aggregates a slot over days by summing it). Each program's map is
SLOT_MAPS[stem] and is stated in the program's head.

How a value enters at hour t (open time on the exchange clock), from rows at or before t only:
1. MINUTE series (kp030_minute pieces of hour t, built only from the minutes of hour t) are KNOWN at t when: the
   hour lies in a stored month (else 'no file'), and the CONSISTENCY GUARD holds against the kernel's own hourly
   row t: |sum of minute quote volume - hourly quote volume| <= 0.001 x hourly quote volume, AND the last present
   minute's close lies within 0.001 x the hourly close of it; an hour with NO minute row passes only if the hourly
   quote volume is 0 (no trade: zero pieces; the close check has no minute close to compare). Else unknown (NaN).
2. HOURLY series (the controls) are built from the kernel's own hourly row t (open, close, quote volume, taker-buy
   quote volume), and are served only where the minute series of the same hour is known (coverage matched: the
   control holds the same coins in the same weeks as its hypothesis). The day pieces of C-M3 sit at each day's 23:00
   hour and read that day's 24 hourly rows only (all at or before 23:00); every other hour holds 0.
3. The kernel then masks every klines field outside the perpetual's usable bars (S3) and treats NaN as unknown; a
   window or daily bin holding an unknown hour is unknown, so the coin drops out of those decisions.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
KP029 = ROOT / "studies" / "kp029"
for p in (str(ROOT), str(HERE), str(KP029)):
    if p not in sys.path:
        sys.path.insert(0, p)

from omr import constants as C  # noqa: E402
from omr import upipeline as UP  # noqa: E402

import kp029_features as F29  # noqa: E402   (cut_tables: the kernel tables cut at a truncation point; reused)
import kp030_minute as M  # noqa: E402

GUARD_TOL = 0.001                    # KP-030: quote volume and last close within 0.1% of the kernel's hourly bar
SLOT_COLUMNS = ("volume", "taker_buy_volume", "quote_volume", "taker_buy_quote_volume")
MINUTE_SERIES = ("rs_pos", "rs_neg", "ami_sum", "ami_n", "qb2", "tb2", "qs2", "ts2")
HOURLY_SERIES = ("h_rs_pos", "h_rs_neg", "h_ami_sum", "h_ami_n", "h_tb2", "d_tb2", "h_ts2", "d_ts2")
SLOT_MAPS = {   # program stem -> {slot column: series}; PLAN version 1, "The hypotheses"
    "kp030_hm1_signed_jumps": {"volume": "rs_pos", "taker_buy_volume": "rs_neg"},
    "kp030_cm1_signed_jumps_hourly": {"volume": "h_rs_pos", "taker_buy_volume": "h_rs_neg"},
    "kp030_hm2_impact_shock": {"volume": "ami_sum", "taker_buy_volume": "ami_n"},
    "kp030_cm2_impact_shock_hourly": {"volume": "h_ami_sum", "taker_buy_volume": "h_ami_n"},
    "kp030_hm3_buy_bunching": {"volume": "qb2", "taker_buy_volume": "tb2", "quote_volume": "qs2",
                               "taker_buy_quote_volume": "ts2"},
    "kp030_cm3_buy_bunching_hourly": {"volume": "h_tb2", "taker_buy_volume": "d_tb2", "quote_volume": "h_ts2",
                                      "taker_buy_quote_volume": "d_ts2"},
}
HOUR = pd.Timedelta(hours=1)


def series_detail(kl: pd.DataFrame, pieces, tol: float = GUARD_TOL) -> dict:
    """Per hour of kl.index (the kernel's klines of one perpetual, contiguous hourly): every minute and hourly
    series, the KNOWN mask of the minute series, and the reasons. pieces: the perpetual's hourly piece table
    (kp030_minute) or None. Every value at hour t reads row t of kl and the pieces of hour t only (the day pieces:
    the rows of t's own day up to t)."""
    n = len(kl)
    out = {k: np.full(n, np.nan) for k in MINUTE_SERIES + HOURLY_SERIES}
    z = np.zeros(n, dtype=bool)
    out.update(known=z.copy(), has_file=z.copy(), guard_volume=z.copy(), guard_close=z.copy(), all60=z.copy(),
               filled=z.copy(), empty=z.copy(), n_min=np.zeros(n))
    if n == 0 or pieces is None or len(pieces) == 0:
        return out
    if "quote_volume" not in kl.columns:
        raise ValueError("the kernel's hourly quote_volume is needed for the consistency guard (needed_fields)")
    P = pieces.reindex(kl.index)
    has = np.isfinite(P["n_min"].to_numpy(dtype=np.float64))
    nmin = np.where(has, P["n_min"].to_numpy(dtype=np.float64), 0.0)
    qv_k = kl["quote_volume"].to_numpy(dtype=np.float64)
    c_k = kl["close"].to_numpy(dtype=np.float64)
    o_k = kl["open"].to_numpy(dtype=np.float64)
    qv_m = P["qv_sum"].to_numpy(dtype=np.float64)
    lc_m = P["last_close"].to_numpy(dtype=np.float64)
    with np.errstate(invalid="ignore"):
        vol_ok = has & np.isfinite(qv_k) & (qv_k >= 0) & np.isfinite(qv_m) & (np.abs(qv_m - qv_k) <= tol * qv_k)
        close_ok = has & (((nmin == 0) & (qv_k == 0)) |
                          ((nmin > 0) & np.isfinite(c_k) & (c_k > 0) & np.isfinite(lc_m) & (np.abs(lc_m - c_k) <= tol * c_k)))
    known = vol_ok & close_ok
    for s in MINUTE_SERIES:
        v = P[s].to_numpy(dtype=np.float64)
        out[s] = np.where(known & np.isfinite(v), v, np.nan)
    # the controls, from the kernel's own hourly row t, served only where the minute series of hour t is known
    with np.errstate(invalid="ignore", divide="ignore"):
        rh = np.log(c_k / o_k)
        tbq = kl["taker_buy_quote_volume"].to_numpy(dtype=np.float64) if "taker_buy_quote_volume" in kl.columns \
            else np.full(n, np.nan)
        tsq = np.clip(qv_k - tbq, 0.0, None)
        h = {"h_rs_pos": np.where(rh > 0, rh * rh, 0.0), "h_rs_neg": np.where(rh < 0, rh * rh, 0.0),
             "h_ami_sum": np.where(qv_k > 0, np.abs(rh) / np.where(qv_k > 0, qv_k, 1.0), 0.0),
             "h_ami_n": np.where(qv_k > 0, 1.0, 0.0), "h_tb2": tbq * tbq, "h_ts2": tsq * tsq}
    h["h_rs_pos"] = np.where(np.isfinite(rh), h["h_rs_pos"], np.nan)
    h["h_rs_neg"] = np.where(np.isfinite(rh), h["h_rs_neg"], np.nan)
    h["h_ami_sum"] = np.where(np.isfinite(rh) & np.isfinite(qv_k), h["h_ami_sum"], np.nan)
    h["h_ami_n"] = np.where(np.isfinite(qv_k), h["h_ami_n"], np.nan)
    d = _day_pieces(kl.index, tbq, tsq, known)
    h.update(d)
    for s in HOURLY_SERIES:
        out[s] = np.where(known & np.isfinite(h[s]), h[s], np.nan)
    out["known"], out["has_file"] = known, has
    out["guard_volume"], out["guard_close"] = has & ~vol_ok, has & vol_ok & ~close_ok
    out["n_min"] = nmin
    out["all60"] = has & (nmin == 60)
    out["filled"] = has & (nmin > 0) & (nmin < 60)
    out["empty"] = has & (nmin == 0)
    return out


def _day_pieces(idx: pd.DatetimeIndex, tbq: np.ndarray, tsq: np.ndarray, known: np.ndarray) -> dict:
    """C-M3's day pieces: at the 23:00 hour of each UTC day whose 24 hours are all present in idx, finite and
    minute-known, (sum of the day's hourly taker-buy quote volume)^2 and the same for taker-sell; 0 at every other
    hour; NaN at a 23:00 hour whose day is incomplete. Reads only the rows of the day up to its 23:00 hour."""
    n = len(idx)
    db, ds = np.zeros(n), np.zeros(n)
    if n == 0:
        return {"d_tb2": db, "d_ts2": ds}
    hrs = idx.hour.to_numpy()
    day = (pd.DatetimeIndex(idx).as_unit("ns").asi8 // (24 * M.HOUR_NS))
    ok = known & np.isfinite(tbq) & np.isfinite(tsq)
    for j in np.nonzero(hrs == 23)[0]:
        i0 = j - 23
        if i0 < 0 or day[i0] != day[j] or not ok[i0:j + 1].all():
            db[j] = ds[j] = np.nan
            continue
        db[j] = float(np.sum(tbq[i0:j + 1])) ** 2
        ds[j] = float(np.sum(tsq[i0:j + 1])) ** 2
    return {"d_tb2": db, "d_ts2": ds}


def slot_columns(kl: pd.DataFrame, pieces, slot_map: dict, tol: float = GUARD_TOL) -> dict:
    d = series_detail(kl, pieces, tol)
    return {col: d[s] for col, s in slot_map.items()}


def inject(tables: dict, perp: str, store, slot_map: dict, cut=None, tol: float = GUARD_TOL,
           shift_hours: int = 0) -> dict:
    """The kernel's tables of one perpetual with the program's slots filled in the klines table. cut: drop every
    perpetual row after it and rebuild the pieces from the minute rows up to it (truncation test). The guard reads
    the kernel's ORIGINAL quote volume and close before any slot overwrites a column. shift_hours: ONLY the
    synthetic negative test uses it (a deliberate look-ahead the guard cannot see: the series pieces of hour
    t + shift are served at t, the guard's own pieces stay those of hour t)."""
    t = dict(tables) if cut is None else F29.cut_tables(tables, cut)
    kl = t["klines"]
    pieces = store.pieces(perp, cut=cut) if store is not None else None
    if shift_hours and pieces is not None:
        pieces = pieces.copy()
        moved = pieces[list(MINUTE_SERIES)].reindex(pieces.index + shift_hours * HOUR)
        for s in MINUTE_SERIES:
            pieces[s] = moved[s].to_numpy()
    cols = slot_columns(kl, pieces, slot_map, tol)
    kl2 = kl.copy()
    for col, v in cols.items():
        kl2[col] = v
    t["klines"] = kl2
    return t


def study_udata(ud: UP.UData, store, slot_map: dict, cut=None, tol: float = GUARD_TOL, shift_hours: int = 0):
    """A UData with the kernel's activity, membership inputs, ceiling and BTC frame, whose per-symbol tables are the
    kernel's own with the program's slots injected (the UData `loader` hook, as KP-029). cut: the truncation test's
    input with every perpetual and minute row after the cut dropped."""
    def loader(s):
        return inject(ud.tables(s), s, store, slot_map, cut=cut, tol=tol, shift_hours=shift_hours)
    btc = ud.btc if cut is None or ud.btc is None else ud.btc[ud.btc.index <= cut]
    return UP.UData(acts=ud.acts, raw={}, btc=btc, end=ud.end, until=dict(ud.until), loader=loader,
                    loadable=frozenset(set(ud.raw) | set(ud.loadable)))


def needed_fields(prog_fields: set) -> set:
    """Fields to load from the kernel for a study program: its own, plus close and quote_volume (the guard) and
    taker_buy_quote_volume (C-M3's hourly pieces); the slots are then overwritten by inject."""
    return set(prog_fields) | {"close", "quote_volume", "taker_buy_quote_volume"}


def slot_map_of(stem: str) -> dict:
    if stem not in SLOT_MAPS:
        raise KeyError(f"no slot map for {stem}")
    return dict(SLOT_MAPS[stem])


def dev_end_ok(ud: UP.UData) -> bool:
    return ud.end == UP.T(C.DEV_END)
