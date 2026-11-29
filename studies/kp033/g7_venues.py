"""KP-033, generation 7, round 1: the VENUE BARS (parsing, ceiling, store). NOT kernel code; nothing in omr/ imports it.

Two venues other than Binance (notes/kp033_stage0_other_venues_2026-11-29.md):
- UPBIT, won markets KRW-BTC and KRW-ETH, spot, endpoint /v1/candles/minutes/60. A candle is stamped at its START
  (candle_date_time_utc, UTC); no candle exists for an hour without a trade; `to` is an exclusive bound; at most 200
  candles per request. Columns kept: opening_price, high_price, low_price, trade_price (the close),
  candle_acc_trade_price (won traded), candle_acc_trade_volume (coin traded), timestamp (last tick stored).
- DERIBIT, inverse perpetuals BTC-PERPETUAL and ETH-PERPETUAL in dollars, public/get_tradingview_chart_data,
  resolution 60. The tick is the bar's OPEN (milliseconds since the epoch). Columns: open, high, low, close, volume
  (coin), cost (dollars). Block trades are not in the bars.

What this module fixes (generations/gen007/PLAN.md, version 1, "The data rules"):
- The CEILING: no bar whose open hour is after 2022-06-30 23:00 UTC is ever kept (dropped and counted at parsing);
  no bar before 2019-11-01 00:00 UTC either (the fetch window's start).
- A bar's hour is its OPEN hour on the UTC clock; every kept bar must open on the hour; a duplicated hour inside
  one body, or across bodies with different values, stops the store.
- Raw bodies live under _build/kp033/raw/<venue>/<market>/ (git-ignored) exactly as received; they are parsed here
  in memory. Importing this module creates no folder.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "_build" / "kp033" / "raw"
FIRST_HOUR = pd.Timestamp("2019-11-01 00:00", tz="UTC")
LAST_HOUR = pd.Timestamp("2022-06-30 23:00", tz="UTC")       # = omr.constants.DEV_END
HOUR_NS = 3_600_000_000_000
MARKETS = {"upbit": ("KRW-BTC", "KRW-ETH"), "deribit": ("BTC-PERPETUAL", "ETH-PERPETUAL")}
COIN = {"KRW-BTC": "BTC", "KRW-ETH": "ETH", "BTC-PERPETUAL": "BTC", "ETH-PERPETUAL": "ETH"}
UPBIT_COLS = {"opening_price": "open", "high_price": "high", "low_price": "low", "trade_price": "close",
              "candle_acc_trade_price": "quote", "candle_acc_trade_volume": "base", "timestamp": "last_tick_ms"}
DERIBIT_COLS = ("open", "high", "low", "close", "volume", "cost")


class CeilingError(RuntimeError):
    """A request or a row beyond the study's window was named or found."""


def _frame(index_ns: np.ndarray, cols: dict) -> pd.DataFrame:
    idx = pd.DatetimeIndex(pd.to_datetime(index_ns, unit="ns", utc=True)).as_unit("ns")
    df = pd.DataFrame(cols, index=idx)
    if df.index.has_duplicates:
        raise ValueError("duplicate bar hours in one body")
    if len(df) and np.any(df.index.asi8 % HOUR_NS != 0):
        raise ValueError("a bar does not open on the hour")
    return df.sort_index()


def _clip(df: pd.DataFrame) -> tuple:
    """(rows inside FIRST_HOUR .. LAST_HOUR, number dropped after the ceiling, number dropped before the floor)."""
    after = int((df.index > LAST_HOUR).sum())
    before = int((df.index < FIRST_HOUR).sum())
    return df[(df.index >= FIRST_HOUR) & (df.index <= LAST_HOUR)], after, before


def parse_upbit(body: bytes, market: str) -> tuple:
    """One /v1/candles/minutes/60 body -> (DataFrame by open hour, dropped after ceiling, dropped before floor)."""
    rows = json.loads(body.decode("utf-8"))
    if not isinstance(rows, list):
        raise ValueError("an Upbit candle body is not a list")
    ns, cols = [], {v: [] for v in UPBIT_COLS.values()}
    for r in rows:
        if r.get("market") not in (None, market):
            raise ValueError(f"an Upbit candle of another market: {r.get('market')!r}")
        t = pd.Timestamp(str(r["candle_date_time_utc"]), tz="UTC")
        ns.append(int(t.as_unit("ns").value))
        for k, v in UPBIT_COLS.items():
            x = r.get(k)
            cols[v].append(float(x) if x is not None else np.nan)
    df = _frame(np.array(ns, dtype=np.int64), {k: np.array(v, dtype=np.float64) for k, v in cols.items()})
    return _clip(df)


def parse_deribit(body: bytes) -> tuple:
    """One get_tradingview_chart_data body -> (DataFrame by open hour, dropped after ceiling, before floor)."""
    doc = json.loads(body.decode("utf-8"))
    res = doc.get("result") or {}
    if res.get("status") not in ("ok", "no_data"):
        raise ValueError(f"a Deribit chart body with status {res.get('status')!r}")
    ticks = res.get("ticks") or []
    n = len(ticks)
    cols = {}
    for c in DERIBIT_COLS:
        v = res.get(c) or []
        if len(v) != n:
            raise ValueError(f"Deribit column {c} has {len(v)} values for {n} ticks")
        cols[c] = np.array([np.nan if x is None else float(x) for x in v], dtype=np.float64)
    ns = np.array([int(t) * 1_000_000 for t in ticks], dtype=np.int64)
    return _clip(_frame(ns, cols))


def clean(df: pd.DataFrame) -> tuple:
    """(rows, number dropped): a bar with a non-finite or non-positive close is dropped (so its hour is missing)."""
    c = df["close"].to_numpy(dtype=np.float64)
    with np.errstate(invalid="ignore"):
        ok = np.isfinite(c) & (c > 0)
    return df[ok], int((~ok).sum())


class VenueStore:
    """The fetched bars of one run of stage 2, by (venue, market): bars(venue, market) -> DataFrame of every kept bar
    (open hour index, UTC, ns), cleaned; counts of what was dropped are kept in self.counts."""

    def __init__(self, root: Path = RAW):
        self.root = Path(root)
        self._c = {}
        self.counts = {}

    def files(self, venue: str, market: str) -> list:
        d = self.root / venue / market
        if not d.is_dir():
            return []
        return sorted(p for p in d.iterdir() if p.suffix == ".json")

    def bars(self, venue: str, market: str):
        key = (venue, market)
        if key in self._c:
            return self._c[key]
        parts, after, before = [], 0, 0
        for p in self.files(venue, market):
            b = p.read_bytes()
            df, a, z = parse_upbit(b, market) if venue == "upbit" else parse_deribit(b)
            parts.append(df)
            after += a
            before += z
        if not parts:
            self._c[key] = None
            return None
        df = pd.concat(parts)
        dup = df.index.duplicated(keep=False)
        if dup.any():
            g = df[dup].groupby(level=0).nunique(dropna=False)
            if (g > 1).any().any():
                raise ValueError(f"{venue} {market}: one hour served with different values by two requests")
            df = df[~df.index.duplicated(keep="first")]
        df = df.sort_index()
        df, bad = clean(df)
        self.counts[key] = {"bars": int(len(df)), "dropped_after_ceiling": after, "dropped_before_floor": before,
                            "dropped_bad_close": bad, "files": len(parts)}
        self._c[key] = df
        return df


class DictVenue:
    """In-memory venue bars {(venue, market): DataFrame with a 'close' column, open-hour index} for tests, with the
    same ceiling and cleaning."""

    def __init__(self, tables: dict):
        self._c, self.counts = {}, {}
        for k, v in tables.items():
            df, a, z = _clip(v.sort_index())
            df, bad = clean(df)
            self._c[k] = df
            self.counts[k] = {"bars": int(len(df)), "dropped_after_ceiling": a, "dropped_before_floor": z,
                              "dropped_bad_close": bad, "files": 0}

    def bars(self, venue: str, market: str):
        return self._c.get((venue, market))
