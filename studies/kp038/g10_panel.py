"""KP-038, generation 10, round 1: THE PANEL. NOT kernel code; nothing in omr/ imports it.

One market (BTCUSDT perpetual), hourly rows of DEV only (generations/gen010/PLAN.md, section 3):

  load_table(dataset, symbol)   COPIED from studies/kp036/g9_panel.py (load_table, cut_rows, kernel_reader, T,
                                DevCutError): the kernel's omr.datasets.load_raw(..., upto="dev_end", cache=False),
                                then the study's own cut at DEV_CUT BEFORE anything else touches the frame; a row after
                                the cut coming from the store raises (strict), a synthetic reader's rows after it are
                                dropped and counted (strict=False).
  Table                         the DEV grid 2020-01-01 00:00 .. 2022-06-30 23:00 (21888 rows, complete and hourly or
                                the build refuses): open, high, low, close, volume, is_gap; fr = the funding rate
                                settled at the row's open where a settlement became visible at that row, else 0, and
                                is_fund = that flag (both exactly as omr.datasets.assemble_frame / align_to_grid build
                                the kernel's funding_rate); dn, up = the kernel's liquidation ratios
                                (omr.datasets.liquidation_ratios: mark low/open and high/open, last-price fallback);
                                carried: hour of day, gap = ln(open_t / close_t-1) (row 0: 0, a warm-up row only),
                                body = ln(close_t / open_t). Table.cut(c) keeps rows 0..c (the truncation test).
  pieces                        WARM = 192 rows (2020-01-01 00:00 .. 2020-01-08 23:00) only warm the indicators;
                                piece i (1..20) = rows [192 + 1080 (i - 1), 192 + 1080 i); the last 96 DEV rows
                                (2022-06-27 00:00 .. 2022-06-30 23:00) are not used.
  synthetic_frames              MADE-UP worlds (never derived from a stored row) served through the loader's reader
                                argument: "noise" (no drift, changing volatility) and "planted" (a persistent signal).

Nothing here reads a ceiling other than "dev_end"; nothing here prints a price, return or signal.
"""
from __future__ import annotations

import sys
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from omr import constants as C  # noqa: E402
from omr import data as DT  # noqa: E402
from omr import datasets as D  # noqa: E402

SYMBOL = C.BTC                                                   # "BTCUSDT": one market (KP-038, rule 1)
HOUR_NS = 3_600_000_000_000
DEV_CUT = pd.Timestamp(C.DEV_END, tz="UTC").as_unit("ns")        # 2022-06-30 23:00 UTC, the last bar ever read
DEV_START = pd.Timestamp(C.DEV_START, tz="UTC").as_unit("ns")    # 2020-01-01 00:00 UTC, row 0 of the study's grid
N_DEV = 21888                                                    # 912 days x 24
WARM = 192                                                       # rule 2: 8 days only warm the indicators
PIECE = 1080                                                     # rule 2: 45 days
N_PIECES = 20
SCORED = tuple(range(2, N_PIECES + 1))                           # pieces 2..20 are scored (19 x 45 = 855 days)
PATH_ROWS = WARM + PIECE                                         # 1272 rows in every learning path


class DevCutError(RuntimeError):
    pass


def T(s) -> pd.Timestamp:
    t = pd.Timestamp(s)
    t = t.tz_localize("UTC") if t.tzinfo is None else t.tz_convert("UTC")
    return t.as_unit("ns")


# ---------------------------------------------------------------- the loader (copied from g9_panel.py)
def visible_from(dataset: str, df: pd.DataFrame) -> pd.DatetimeIndex:
    """The kernel's knowable rule (omr.datasets): a bar at its own open time, a funding row at its hour."""
    return D.get(dataset).visible_from(df)


def cut_rows(dataset: str, df: pd.DataFrame, cut: pd.Timestamp = DEV_CUT) -> tuple:
    """(rows whose visible_from bar is at or before `cut`, number of rows dropped). The first thing done to any frame."""
    if len(df) == 0:
        return df, 0
    keep = np.asarray(visible_from(dataset, df) <= T(cut))
    return df[keep], int((~keep).sum())


def kernel_reader(dataset: str, symbol: str) -> pd.DataFrame:
    """The kernel's own DEV-ceiling loader (hash-checked against the manifest, sliced at DEV end)."""
    return D.load_raw(dataset, symbol, upto="dev_end", cache=False)


def load_table(dataset: str, symbol: str, reader=None, strict: bool = True, cut: pd.Timestamp = DEV_CUT,
               counter: dict | None = None) -> pd.DataFrame:
    """The study's loader. The cut at DEV_CUT is applied to the frame BEFORE anything else happens to it. strict: a
    row after the cut raises (the kernel's loader must already have cut); else it is dropped and counted."""
    raw = (reader or kernel_reader)(dataset, symbol)
    df, n = cut_rows(dataset, raw, cut)
    if counter is not None:
        counter[dataset] = counter.get(dataset, 0) + n
    if n and strict:
        raise DevCutError(f"{dataset}/{symbol}: {n} rows after {cut} reached the study's loader")
    return df


# ---------------------------------------------------------------- pieces
def piece_bounds(i: int) -> tuple:
    """(s, e): piece i occupies grid rows s .. e - 1 (i = 1..20)."""
    if not 1 <= i <= N_PIECES:
        raise ValueError(f"piece {i} outside 1..{N_PIECES}")
    s = WARM + (i - 1) * PIECE
    return s, s + PIECE


def scored_rows() -> tuple:
    """(lo, hi): the rows of the joined out-of-sample account, pieces 2..20 (hi inclusive)."""
    return piece_bounds(2)[0], piece_bounds(N_PIECES)[1] - 1


def decision_rows() -> tuple:
    """(lo, hi): the decision rows whose targets are executed in the scored rows (lo = first scored row - 1)."""
    lo, hi = scored_rows()
    return lo - 1, hi - 1


# ---------------------------------------------------------------- the table
@dataclass
class Table:
    ns: np.ndarray
    open: np.ndarray
    high: np.ndarray
    low: np.ndarray
    close: np.ndarray
    volume: np.ndarray
    is_gap: np.ndarray
    fr: np.ndarray
    is_fund: np.ndarray
    dn: np.ndarray
    up: np.ndarray
    hour: np.ndarray = field(default=None)
    gap: np.ndarray = field(default=None)
    body: np.ndarray = field(default=None)
    dropped: dict = field(default_factory=dict)

    def __post_init__(self):
        if self.hour is None:
            self.hour = ((self.ns // HOUR_NS) % 24).astype(np.int64)
        if self.gap is None:
            g = np.zeros(len(self.ns))
            if len(self.ns) > 1:
                g[1:] = np.log(self.open[1:] / self.close[:-1])
            self.gap = g
        if self.body is None:
            self.body = np.log(self.close / self.open)

    def __len__(self) -> int:
        return int(len(self.ns))

    COLS = ("ns", "open", "high", "low", "close", "volume", "is_gap", "fr", "is_fund", "dn", "up", "hour", "gap",
            "body")

    def cut(self, c: int) -> "Table":
        """Rows 0..c only (the world as it stood at the close of row c)."""
        c = int(c)
        kw = {k: getattr(self, k)[:c + 1] for k in self.COLS}
        return Table(dropped=dict(self.dropped), **kw)

    def rows(self, lo: int, hi: int) -> dict:
        """Rows lo .. hi - 1 as a dict of arrays (copies): the input form of a method of making paths."""
        if lo < 0 or hi > len(self):
            raise IndexError(f"rows {lo}..{hi} outside the table (0..{len(self)})")
        return {k: np.array(getattr(self, k)[lo:hi]) for k in self.COLS}

    def times(self) -> pd.DatetimeIndex:
        return pd.DatetimeIndex(self.ns.astype("datetime64[ns]")).tz_localize("UTC")


def dev_grid() -> pd.DatetimeIndex:
    return pd.date_range(DEV_START, DEV_CUT, freq="h").as_unit("ns")


def table_from_frames(kl: pd.DataFrame, fu: pd.DataFrame, mk, dropped: dict | None = None) -> Table:
    """The study's table from frames that have passed load_table. Refuses unless the klines cover the DEV grid
    exactly (every hour once). The funding and liquidation columns are the kernel's own functions."""
    kl = kl.copy()
    kl.index = DT.ns_index(kl.index)
    kl = kl[(kl.index >= DEV_START) & (kl.index <= DEV_CUT)]
    grid = dev_grid()
    if len(kl) != N_DEV or not kl.index.equals(grid):
        raise ValueError(f"klines do not cover the DEV grid exactly ({len(kl)} rows, {N_DEV} expected)")
    fds = D.get("funding")
    if len(fu):
        asof, new = D.align_to_grid(fu[list(fds.fields)], fds.visible_from(fu), grid)
        fr = np.where(new, asof["rate"].to_numpy(), 0.0)
    else:
        new = np.zeros(len(grid), dtype=bool)
        fr = np.zeros(len(grid))
    lq = D.liquidation_ratios(kl, mk if (mk is not None and len(mk)) else None)
    return Table(ns=grid.asi8.copy(), open=kl["open"].to_numpy(dtype=np.float64),
                 high=kl["high"].to_numpy(dtype=np.float64), low=kl["low"].to_numpy(dtype=np.float64),
                 close=kl["close"].to_numpy(dtype=np.float64), volume=kl["volume"].to_numpy(dtype=np.float64),
                 is_gap=kl["is_gap"].to_numpy(dtype=bool), fr=np.asarray(fr, dtype=np.float64),
                 is_fund=np.asarray(new, dtype=bool), dn=lq["dn"].to_numpy(dtype=np.float64),
                 up=lq["up"].to_numpy(dtype=np.float64), dropped=dict(dropped or {}))


def load_frames(reader=None, strict: bool = True) -> tuple:
    """(klines, funding, mark or None, rows dropped at the cut) of BTCUSDT through the study's loader."""
    dropped = {}
    kl = load_table("klines", SYMBOL, reader=reader, strict=strict, counter=dropped)
    try:
        fu = load_table("funding", SYMBOL, reader=reader, strict=strict, counter=dropped)
    except FileNotFoundError:
        fu = pd.DataFrame({"rate": np.zeros(0), "interval_hours": np.zeros(0), "offset_ms": np.zeros(0)},
                          index=pd.DatetimeIndex([], tz="UTC").as_unit("ns"))
    try:
        mk = load_table("mark_klines", SYMBOL, reader=reader, strict=strict, counter=dropped)
    except FileNotFoundError:
        mk = None
    return kl, fu, mk, dropped


def build_table(reader=None, strict: bool = True) -> Table:
    kl, fu, mk, dropped = load_frames(reader=reader, strict=strict)
    return table_from_frames(kl, fu, mk, dropped)


def table_with(tb: Table, **over) -> Table:
    """A copy of tb with some base columns replaced; the carried columns (hour, gap, body) are recomputed."""
    kw = {k: np.array(getattr(tb, k)) for k in ("ns", "open", "high", "low", "close", "volume", "is_gap", "fr",
                                                 "is_fund", "dn", "up")}
    kw.update({k: np.array(v) for k, v in over.items()})
    return Table(dropped=dict(tb.dropped), **kw)


# ---------------------------------------------------------------- made-up worlds (tests and the runner's test switch)
SYN_START = "2019-12-25 00:00"
SYN_SIGMA = 0.007            # hourly volatility scale of a made-up world
PLANT_BETA = 0.12            # strength of the planted signal (the expected hourly return is beta x sigma x tanh(z))
PLANT_L0 = 24                # its lookback


def _syn_returns(kind: str, n: int, rng, beta: float, L0: int) -> tuple:
    """(log returns, hourly sigma) of a made-up world."""
    if kind == "noise":
        phi, sd_h = 0.999, 0.5                                   # log-volatility: AR(1), half-life about 29 days
        eta = rng.standard_normal(n) * sd_h * np.sqrt(1.0 - phi * phi)
        h = np.empty(n)
        h[0] = rng.standard_normal() * sd_h
        for t in range(1, n):
            h[t] = phi * h[t - 1] + eta[t]
        sig = SYN_SIGMA * np.exp(h - 0.5 * sd_h * sd_h)
        eps = rng.standard_t(5, n) / np.sqrt(5.0 / 3.0)          # unit variance, fat tails
        return sig * eps, sig
    if kind == "planted":
        sig = np.full(n, SYN_SIGMA)
        eps = rng.standard_normal(n)
        r = np.zeros(n)
        x = np.zeros(n + 1)                                      # x[t + 1] = log price after row t
        den = SYN_SIGMA * np.sqrt(L0)
        for t in range(n):
            zz = (x[t] - x[t - L0]) / den if t >= L0 else 0.0
            r[t] = beta * SYN_SIGMA * np.tanh(zz) + SYN_SIGMA * eps[t]
            x[t + 1] = x[t] + r[t]
        return r, sig
    raise ValueError(f"unknown made-up world {kind!r}")


def synthetic_frames(kind: str = "noise", seed: int = 1, start: str = SYN_START, end: str = C.DEV_END,
                     beta: float = PLANT_BETA, L0: int = PLANT_L0, gaps: int = 3, mark_holes: int = 5) -> dict:
    """{"klines", "funding", "mark_klines"} frames of a MADE-UP BTC world on the hourly grid start..end, in the
    stored tables' form (klines on a complete grid with is_gap rows; funding at 00:00, 08:00 and 16:00 UTC, interval
    8 h; mark bars with a few holes). Generated from numpy only; nothing is read."""
    rng = np.random.default_rng([20261206, 77, int(seed), 1 if kind == "planted" else 0])
    idx = pd.date_range(T(start), T(end), freq="h").as_unit("ns")
    n = len(idx)
    r, sig = _syn_returns(kind, n, rng, beta, L0)
    a = 0.1 * sig * rng.standard_normal(n)                       # gaps (open against the previous close)
    b = r - a
    x = np.log(20000.0) + np.cumsum(r)
    close = np.exp(x)
    prev = np.r_[20000.0, close[:-1]]
    op = prev * np.exp(a)
    hi = np.maximum(op, close) * np.exp(0.3 * sig * np.abs(rng.standard_normal(n)))
    lo = np.minimum(op, close) * np.exp(-0.3 * sig * np.abs(rng.standard_normal(n)))
    vol = 1000.0 * np.exp(0.3 * rng.standard_normal(n))
    is_gap = np.zeros(n, dtype=bool)
    if gaps:
        gp = rng.choice(np.arange(200, n - 200), size=gaps, replace=False)
        for g in gp:                                             # a gap row: o = h = l = c = previous close, no volume
            is_gap[g] = True
    for g in np.nonzero(is_gap)[0]:
        close[g] = close[g - 1]
        op[g] = hi[g] = lo[g] = close[g]
        vol[g] = 0.0
        if g + 1 < n:                                            # the next row opens against the frozen close
            op[g + 1] = close[g] * np.exp(a[g + 1])
            close[g + 1] = op[g + 1] * np.exp(b[g + 1])
            hi[g + 1] = max(hi[g + 1], op[g + 1], close[g + 1])
            lo[g + 1] = min(lo[g + 1], op[g + 1], close[g + 1])
    kl = pd.DataFrame({"open": op, "high": hi, "low": lo, "close": close, "volume": vol,
                       "quote_volume": vol * close, "trades": np.where(is_gap, 0.0, 100.0),
                       "taker_buy_volume": vol / 2, "taker_buy_quote_volume": vol * close / 2, "is_gap": is_gap},
                      index=idx)
    kl.index.name = "open_time"
    fh = idx[np.isin(idx.hour, (0, 8, 16))]
    fu = pd.DataFrame({"rate": 1e-4 + 1e-4 * rng.standard_normal(len(fh)), "interval_hours": np.full(len(fh), 8.0),
                       "offset_ms": np.zeros(len(fh))}, index=fh)
    fu.index.name = "settle_time"
    mk = pd.DataFrame({"open": op * 1.0001, "high": hi * 1.0002, "low": lo * 0.9999, "close": close * 1.0001,
                       "samples": np.full(n, 3600.0)}, index=idx)
    if mark_holes:
        mk = mk.drop(index=idx[rng.choice(np.arange(n), size=mark_holes, replace=False)])
    mk.index.name = "open_time"
    return {"klines": kl, "funding": fu, "mark_klines": mk}


def synthetic_reader(frames: dict):
    """A reader with the kernel reader's signature serving made-up frames (the loader's `reader` argument)."""
    def reader(dataset: str, symbol: str) -> pd.DataFrame:
        if symbol != SYMBOL or dataset not in frames:
            raise FileNotFoundError(f"no made-up {dataset}/{symbol}")
        return frames[dataset].copy()
    return reader


def synthetic_table(kind: str = "noise", seed: int = 1, **kw) -> Table:
    """A made-up world's table, built through the study's own loader and table code."""
    return build_table(reader=synthetic_reader(synthetic_frames(kind, seed, **kw)), strict=True)
