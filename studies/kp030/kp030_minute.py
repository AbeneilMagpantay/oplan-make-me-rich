"""KP-030 premise study (generation 5, round 1): ONE-MINUTE file rules and the hourly PIECES built from them.

NOT kernel code. Nothing here is imported by omr/; nothing here writes under data/ or ledger/. Importing this module
creates no folder: the cache folder is made only when a piece table is first written (stage 2).

What this module fixes (generations/gen005/PLAN.md, PLAN version 1, "The data rules made exact"):
- The CEILING. No one-minute file of a month after 2022-06 (or before 2019-12) can be named, requested or read
  (month_allowed, url, MinuteStore.files); minute rows whose open time is after 2022-06-30 23:59 UTC are dropped on
  load; a stored file of a later month stops the loader (CeilingError); a row outside its file's month stops it too.
- The FILE FORMAT. data.binance.vision USD-M futures monthly klines, 1m: one CSV per zip, 12 columns (open time,
  open, high, low, close, base volume, close time, quote volume, trades, taker-buy base volume, taker-buy quote
  volume, ignore); a header line is skipped if present; open time in milliseconds, or microseconds when >= 1e14
  (the archive's format from 2025-01; never reached under the ceiling); every open time on the minute; no duplicate.
- HASH AT READ. A zip is read only after its sha256 equals the one in its own .CHECKSUM file; a cached piece table
  is used only when every zip it was built from still hashes to the recorded value and to its .CHECKSUM.
- THE HOUR OF A MINUTE. A minute belongs to the hour that contains its open time. The pieces of hour t are built
  ONLY from the minute rows of hour t: the first present minute's return is log(close / its own open), every later
  present minute's return is log(close / the previous present minute's close in the same hour). A minute without a
  row (or a row dropped by the cleaning) adds zero volume and a zero return: the price move across it is carried by
  the next present minute of the same hour. The pieces are computed one monthly file at a time (an hour never spans
  two files), so a piece of hour t can depend on nothing but the rows of hour t.

The pieces of an hour (all ADDITIVE over hours; all non-negative except first_open / last_close):
  n_min     minute rows present (after cleaning)          qv_sum, tbqv_sum  sums of quote / taker-buy quote volume
  first_open, last_close  open of the first and close of the last present minute (NaN when none)
  rs_pos, rs_neg   sums of r^2 over present minutes with r > 0 / r < 0 (realized up / down semivariance)
  ami_sum, ami_n   sum of |r| / quote volume over minutes with quote volume > 0, and their number
  qb2, qs2         sums over minutes of (taker-buy quote volume)^2 and of (taker-sell quote volume)^2
  tb2, ts2         (sum of taker-buy quote volume)^2 and (sum of taker-sell quote volume)^2 over the hour
  n_dropped        rows of the hour dropped by the cleaning
"""
from __future__ import annotations

import hashlib
import io
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
STUDY_BUILD = ROOT / "_build" / "kp030_study"                 # git-ignored (_build/)
M1_ROOT = STUDY_BUILD / "m1"
CACHE_ROOT = STUDY_BUILD / "pieces"
FIRST_MONTH = (2019, 12)
LAST_MONTH = (2022, 6)                                         # HARD CEILING: no later month, ever
ROW_CEILING = pd.Timestamp("2022-06-30 23:59", tz="UTC")       # last minute of DEV; later rows dropped on load
HOUR_CEILING = pd.Timestamp("2022-06-30 23:00", tz="UTC")      # = omr.constants.DEV_END
ROW_FLOOR = pd.Timestamp("2019-12-01 00:00", tz="UTC")
BASE_URL = "https://data.binance.vision/data/futures/um/monthly/klines"
MIN_NS = 60_000_000_000
HOUR_NS = 3_600_000_000_000
COLS = ("open_time", "open", "high", "low", "close", "volume", "close_time", "quote_volume", "trades",
        "taker_buy_volume", "taker_buy_quote_volume", "ignore")
KEEP = ("open", "close", "quote_volume", "taker_buy_quote_volume", "trades")
PIECES = ("n_min", "qv_sum", "tbqv_sum", "first_open", "last_close", "rs_pos", "rs_neg", "ami_sum", "ami_n", "qb2",
          "qs2", "tb2", "ts2", "n_dropped")
CACHE_VERSION = "kp030-pieces-1"


class CeilingError(RuntimeError):
    """A month or row beyond the study's DEV ceiling was named or found."""


# ---------------------------------------------------------------- months and names
def month_allowed(y: int, m: int) -> bool:
    return 1 <= int(m) <= 12 and FIRST_MONTH <= (int(y), int(m)) <= LAST_MONTH


def months_between(a: tuple, b: tuple) -> list:
    """Calendar months a..b inclusive, clipped to FIRST_MONTH..LAST_MONTH."""
    a, b = max(tuple(a), FIRST_MONTH), min(tuple(b), LAST_MONTH)
    out, (y, m) = [], a
    while (y, m) <= b:
        out.append((y, m))
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    return out


def zip_name(sym: str, y: int, m: int) -> str:
    return f"{sym}-1m-{int(y):04d}-{int(m):02d}.zip"


def url(sym: str, y: int, m: int, checksum: bool = False) -> str:
    """The archive address of one monthly one-minute file; refuses any month outside 2019-12 .. 2022-06."""
    if not month_allowed(y, m):
        raise CeilingError(f"month {int(y):04d}-{int(m):02d} is outside the study's window {FIRST_MONTH} .. {LAST_MONTH}")
    if not sym.isascii() or not sym.isalnum() or not sym.endswith("USDT"):
        raise ValueError(f"not a USDT perpetual name: {sym!r}")
    u = f"{BASE_URL}/{sym}/1m/{zip_name(sym, y, m)}"
    return u + ".CHECKSUM" if checksum else u


def month_of_name(sym: str, fname: str):
    pre = f"{sym}-1m-"
    if not (fname.startswith(pre) and fname.endswith(".zip")):
        return None
    ym = fname[len(pre):-4]
    if len(ym) != 7 or ym[4] != "-" or not (ym[:4].isdigit() and ym[5:].isdigit()):
        return None
    return int(ym[:4]), int(ym[5:])


def month_bounds(y: int, m: int) -> tuple:
    """(first hour, last hour) of a month as UTC timestamps, the last clipped to the hour ceiling."""
    a = pd.Timestamp(year=int(y), month=int(m), day=1, tz="UTC")
    b = (a + pd.offsets.MonthBegin(1)) - pd.Timedelta(hours=1)
    return a, min(b, HOUR_CEILING)


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def checksum_of(text: str, fname: str) -> str:
    """The sha256 in a .CHECKSUM file ('<hex>  <file name>')."""
    parts = text.strip().split()
    if len(parts) != 2 or parts[1] != fname or len(parts[0]) != 64:
        raise ValueError(f"malformed CHECKSUM for {fname}")
    return parts[0].lower()


# ---------------------------------------------------------------- parsing
def parse_csv_bytes(data: bytes, ym: tuple | None = None) -> pd.DataFrame:
    """One monthly one-minute CSV -> DataFrame indexed by minute open time (UTC, ns) with KEEP columns (float64).
    Raises on an open time off the minute, a duplicate open time, too few columns, or (ym given) a row outside that
    month. Rows outside ROW_FLOOR .. ROW_CEILING are dropped."""
    text = data.decode("ascii")
    first = text.lstrip()[:40].split(",")[0].strip() if text.strip() else ""
    skip = 1 if first and not first.lstrip("-").isdigit() else 0
    if not text.strip() or (skip and len(text.strip().splitlines()) <= 1):
        return pd.DataFrame({c: np.zeros(0) for c in KEEP}, index=pd.DatetimeIndex([], tz="UTC").as_unit("ns"))
    df = pd.read_csv(io.StringIO(text), header=None, skiprows=skip, keep_default_na=False, float_precision="round_trip")
    if df.shape[1] < 11:
        raise ValueError("a one-minute kline row has fewer than 11 columns")
    ot = df[0].to_numpy(dtype=np.int64)
    ns = np.where(ot >= 10 ** 14, ot * 1000, ot * 1_000_000)          # microseconds from 2025-01, else ms
    if np.any(ns % MIN_NS != 0):
        raise ValueError("a one-minute kline open time is not on the minute")
    vals = {c: df[COLS.index(c)].astype(np.float64).to_numpy() for c in KEEP}
    idx = pd.DatetimeIndex(pd.to_datetime(ns, unit="ns", utc=True)).as_unit("ns")
    out = pd.DataFrame(vals, index=idx)
    if out.index.has_duplicates:
        raise ValueError("duplicate one-minute kline open times")
    out = out.sort_index()
    if ym is not None and len(out):
        a, _ = month_bounds(*ym)
        b = a + pd.offsets.MonthBegin(1)
        if out.index[0] < a or out.index[-1] >= b:
            raise ValueError(f"a row outside its file's month {ym}")
    return out[(out.index >= ROW_FLOOR) & (out.index <= ROW_CEILING)]


def clean(df: pd.DataFrame) -> tuple:
    """(rows, dropped mask over the input): rows with a non-finite or non-positive open or close, a non-finite or
    negative quote volume or taker-buy quote volume, or a taker-buy quote volume above the quote volume (beyond 1e-9
    relative) are dropped (so they act as missing minutes)."""
    o, c, q, b = (df[k].to_numpy() for k in ("open", "close", "quote_volume", "taker_buy_quote_volume"))
    with np.errstate(invalid="ignore"):
        ok = (np.isfinite(o) & (o > 0) & np.isfinite(c) & (c > 0) & np.isfinite(q) & (q >= 0) & np.isfinite(b)
              & (b >= 0) & (b <= q * (1 + 1e-9) + 1e-12))
    return df[ok], ~ok


# ---------------------------------------------------------------- the hourly pieces
def hour_pieces(rows: pd.DataFrame, grid: pd.DatetimeIndex, dropped_index=None) -> pd.DataFrame:
    """The pieces (module docstring) of every hour of `grid` (contiguous hours, UTC) from minute rows (cleaned; a
    row outside the grid's hours is ignored). An hour of the grid with no row gets n_min 0, zero sums and NaN
    first_open / last_close. Every quantity of hour t reads only the rows of hour t."""
    grid = pd.DatetimeIndex(grid).as_unit("ns")
    H = len(grid)
    out = {p: np.zeros(H) for p in PIECES}
    out["first_open"] = np.full(H, np.nan)
    out["last_close"] = np.full(H, np.nan)
    if H == 0:
        return pd.DataFrame(out, index=grid)
    g0 = int(grid.asi8[0])
    if dropped_index is not None and len(dropped_index):
        dh = (pd.DatetimeIndex(dropped_index).as_unit("ns").asi8 // HOUR_NS) * HOUR_NS
        di = (dh - g0) // HOUR_NS
        di = di[(di >= 0) & (di < H)]
        out["n_dropped"] = np.bincount(di, minlength=H).astype(np.float64)
    if len(rows) == 0:
        return pd.DataFrame(out, index=grid)
    t = pd.DatetimeIndex(rows.index).as_unit("ns").asi8
    hi = (t // HOUR_NS) * HOUR_NS
    pos = (hi - g0) // HOUR_NS
    keep = (pos >= 0) & (pos < H)
    t, pos = t[keep], pos[keep]
    if len(t) == 0:
        return pd.DataFrame(out, index=grid)
    o = rows["open"].to_numpy(dtype=np.float64)[keep]
    c = rows["close"].to_numpy(dtype=np.float64)[keep]
    q = rows["quote_volume"].to_numpy(dtype=np.float64)[keep]
    b = rows["taker_buy_quote_volume"].to_numpy(dtype=np.float64)[keep]
    order = np.argsort(t, kind="stable")
    t, pos, o, c, q, b = t[order], pos[order], o[order], c[order], q[order], b[order]
    first = np.r_[True, pos[1:] != pos[:-1]]                         # first present minute of its hour
    last = np.r_[pos[1:] != pos[:-1], True]
    ref = np.where(first, o, np.r_[np.nan, c[:-1]])                  # own open, else previous close in the SAME hour
    with np.errstate(invalid="ignore", divide="ignore"):
        r = np.log(c / ref)
    r = np.where(np.isfinite(r), r, 0.0)
    s = np.clip(q - b, 0.0, None)
    bc = lambda w: np.bincount(pos, weights=w, minlength=H)  # noqa: E731
    out["n_min"] = np.bincount(pos, minlength=H).astype(np.float64)
    out["qv_sum"] = bc(q)
    out["tbqv_sum"] = bc(b)
    out["rs_pos"] = bc(np.where(r > 0, r * r, 0.0))
    out["rs_neg"] = bc(np.where(r < 0, r * r, 0.0))
    traded = q > 0
    with np.errstate(invalid="ignore", divide="ignore"):
        out["ami_sum"] = bc(np.where(traded, np.abs(r) / np.where(traded, q, 1.0), 0.0))
    out["ami_n"] = bc(traded.astype(np.float64))
    out["qb2"] = bc(b * b)
    out["qs2"] = bc(s * s)
    out["tb2"] = out["tbqv_sum"] ** 2
    out["ts2"] = bc(s) ** 2
    out["first_open"][pos[first]] = o[first]
    out["last_close"][pos[last]] = c[last]
    return pd.DataFrame(out, index=grid)


def month_grid(y: int, m: int) -> pd.DatetimeIndex:
    a, b = month_bounds(y, m)
    return pd.date_range(a, b, freq="h").as_unit("ns")


def pieces_of_month(raw: pd.DataFrame, y: int, m: int, cut=None) -> pd.DataFrame:
    """The pieces of one month from its parsed rows (cleaned here). cut: an hourly timestamp T; every minute row
    with an open time at or after T + 1 hour is dropped first and the grid ends at T (the truncation test)."""
    grid = month_grid(y, m)
    if cut is not None:
        cut = pd.Timestamp(cut)
        raw = raw[raw.index < cut + pd.Timedelta(hours=1)]
        grid = grid[grid <= cut]
    rows, bad = clean(raw)
    return hour_pieces(rows, grid, raw.index[bad])


# ---------------------------------------------------------------- stores
def _concat(parts: list):
    parts = [p for p in parts if p is not None and len(p)]
    if not parts:
        return None
    df = pd.concat(parts)
    if df.index.has_duplicates or not df.index.is_monotonic_increasing:
        raise ValueError("overlapping or unordered monthly piece tables")
    return df


class MinuteStore:
    """The study's one-minute files: M1_ROOT/<SYM>/<SYM>-1m-YYYY-MM.zip with .CHECKSUM (stage 2). pieces(sym) -> the
    hourly piece table over every stored month (hours of stored months only; an hour outside them is 'no file'),
    or None when the symbol has no stored file. pieces(sym, cut) -> the same up to the hour `cut`, with the month
    holding the cut rebuilt from its zip's rows up to the cut (earlier months: the same deterministic per-month
    computation from unchanged files, read from the verified cache)."""

    def __init__(self, root: Path = M1_ROOT, cache_root: Path | None = CACHE_ROOT):
        self.root, self.cache_root = Path(root), (None if cache_root is None else Path(cache_root))
        self._p, self._months, self._cut = {}, {}, {}
        self.dropped = {}

    def files(self, sym: str) -> list:
        d = self.root / sym
        if not d.is_dir():
            return []
        out = []
        for p in sorted(d.iterdir()):
            if p.name.endswith(".zip"):
                ym = month_of_name(sym, p.name)
                if ym is None:
                    raise ValueError(f"unexpected file in the one-minute folder: {p.name}")
                if not month_allowed(*ym):
                    raise CeilingError(f"stored one-minute file of a month outside the window: {p.name}")
                out.append((ym, p))
        return out

    @staticmethod
    def _verified_bytes(path: Path) -> tuple:
        b = path.read_bytes()
        ck = Path(str(path) + ".CHECKSUM")
        if not ck.exists():
            raise ValueError(f"{path.name}: no .CHECKSUM next to it")
        h = sha256_bytes(b)
        if h != checksum_of(ck.read_text(encoding="ascii"), path.name):
            raise ValueError(f"{path.name}: sha256 differs from its .CHECKSUM")
        return b, h

    @staticmethod
    def _rows(b: bytes, name: str, ym: tuple) -> pd.DataFrame:
        with zipfile.ZipFile(io.BytesIO(b)) as z:
            names = z.namelist()
            want = name[:-4] + ".csv"
            if names != [want]:
                raise ValueError(f"{name}: unexpected members {names[:3]}")
            return parse_csv_bytes(z.read(want), ym)

    def months(self, sym: str) -> list:
        self.pieces(sym)
        return self._months.get(sym, [])

    def pieces(self, sym: str, cut=None):
        if cut is not None:
            return self._pieces_cut(sym, pd.Timestamp(cut))
        if sym in self._p:
            return self._p[sym]
        fl = self.files(sym)
        if not fl:
            self._p[sym], self._months[sym] = None, []
            return None
        hashes = {}
        blobs = {}
        for ym, p in fl:
            b, h = self._verified_bytes(p)                        # hash at read, every zip, every run
            hashes[f"{ym[0]:04d}-{ym[1]:02d}"] = h
            blobs[ym] = b
        cached = self._load_cache(sym, hashes)
        if cached is None:
            parts, nd = [], 0
            for ym, p in fl:
                raw = self._rows(blobs[ym], p.name, ym)
                pm = pieces_of_month(raw, *ym)
                nd += int(pm["n_dropped"].sum())
                parts.append(pm)
            cached = _concat(parts)
            self._save_cache(sym, hashes, cached)
        self.dropped[sym] = int(cached["n_dropped"].sum()) if cached is not None else 0
        self._p[sym], self._months[sym] = cached, [ym for ym, _ in fl]
        return cached

    def _pieces_cut(self, sym: str, cut: pd.Timestamp):
        key = (sym, int(cut.value))
        if key in self._cut:
            return self._cut[key]
        full = self.pieces(sym)
        if full is None:
            self._cut[key] = None
            return None
        ym = (cut.year, cut.month)
        before = full[full.index < month_bounds(*ym)[0]]
        part = None
        if ym in self._months.get(sym, []):
            p = self.root / sym / zip_name(sym, *ym)
            b, _ = self._verified_bytes(p)
            part = pieces_of_month(self._rows(b, p.name, ym), *ym, cut=cut)
        self._cut[key] = _concat([before, part])
        return self._cut[key]

    def clear_cut(self):
        self._cut.clear()

    # cache: one .npz per symbol, valid only for the exact zip hashes it was built from
    def _cache_path(self, sym: str):
        return None if self.cache_root is None else self.cache_root / f"{sym}.npz"

    def _load_cache(self, sym: str, hashes: dict):
        p = self._cache_path(sym)
        if p is None or not p.exists():
            return None
        try:
            z = np.load(p, allow_pickle=False)
            meta = str(z["meta"])
            want = CACHE_VERSION + "|" + "|".join(f"{k}:{v}" for k, v in sorted(hashes.items()))
            if meta != want:
                return None
            idx = pd.DatetimeIndex(pd.to_datetime(z["index"], unit="ns", utc=True)).as_unit("ns")
            return pd.DataFrame({k: z[k] for k in PIECES}, index=idx)
        except Exception:
            return None

    def _save_cache(self, sym: str, hashes: dict, df):
        p = self._cache_path(sym)
        if p is None or df is None:
            return
        p.parent.mkdir(parents=True, exist_ok=True)
        meta = CACHE_VERSION + "|" + "|".join(f"{k}:{v}" for k, v in sorted(hashes.items()))
        tmp = p.with_suffix(".tmp.npz")
        np.savez(tmp, meta=np.array(meta), index=df.index.asi8, **{k: df[k].to_numpy() for k in PIECES})
        tmp.replace(p)


class DictMinute:
    """In-memory one-minute rows {perpetual: DataFrame (open time index, KEEP columns)} for tests, with the months
    each symbol's 'files' cover. pieces(sym, cut) rebuilds EVERYTHING from the rows at or before the cut (open time
    before cut + 1 hour): the plain form of the truncation rule that MinuteStore's shortcut must equal."""

    def __init__(self, tables: dict, months: dict | None = None):
        self.t, self.m = {}, {}
        for k, v in tables.items():
            v = v[(v.index >= ROW_FLOOR) & (v.index <= ROW_CEILING)].sort_index()
            self.t[k] = v
            if months is not None and k in months:
                self.m[k] = sorted(months[k])
            else:
                self.m[k] = sorted({(t.year, t.month) for t in v.index})
        self.dropped = {}
        self._c = {}

    def months(self, sym: str) -> list:
        return self.m.get(sym, [])

    def pieces(self, sym: str, cut=None):
        if sym not in self.t:
            return None
        key = (sym, None if cut is None else int(pd.Timestamp(cut).value))
        if key in self._c:
            return self._c[key]
        v = self.t[sym]
        if cut is not None:
            v = v[v.index < pd.Timestamp(cut) + pd.Timedelta(hours=1)]      # every row after the cut dropped first
        parts = []
        for ym in self.m[sym]:
            a, _ = month_bounds(*ym)
            if cut is not None and a > pd.Timestamp(cut):
                continue
            b = a + pd.offsets.MonthBegin(1)
            parts.append(pieces_of_month(v[(v.index >= a) & (v.index < b)], *ym, cut=cut))
        self._c[key] = _concat(parts)
        return self._c[key]

    def clear_cut(self):
        self._c = {k: v for k, v in self._c.items() if k[1] is None}
