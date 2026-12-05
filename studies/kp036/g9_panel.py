"""KP-036, generation 9, round 1: THE PANEL. NOT kernel code; nothing in omr/ imports it.

The DEV cut at the loader, the store of the tables a study needs, the kernel's own activity (S3), funding freshness
(R2) and monthly membership, and the study's two arenas (generations/gen009/PLAN.md, section 3):

  load_table(dataset, symbol)   the kernel's omr.datasets.load_raw(..., upto="dev_end", cache=False), then the study's
                                own cut at DEV_CUT BEFORE anything else touches the frame; a row after the cut coming
                                from the store raises (strict), a synthetic reader's rows after it are dropped and
                                counted (strict=False).
  Store                         per crypto perpetual: the kernel's Activity (omr.universe.activity_of) from its klines;
                                for "panel" symbols the columns the engine and the signals need. Store.cut(t) gives the
                                same store with every table cut at t (the truncation test).
  Panel                         hourly grid GRID_START .. end, columns = a sorted list of symbols: usable (S3), fresh
                                funding (R2), tradable = both, close, and the engine arrays (open, close, av, dn, up,
                                funding_rate) exactly as the kernel's FullPanel builds them.
  membership                    the kernel's omr.universe.membership over every crypto perpetual with bars, rows from
                                UNIVERSE_START to the store's end (the kernel's base-run membership).
  band_member_mask              the kernel's inplay_matrix without the active mask, for bands top30 (ranks 1-30),
                                next30 (31-60) and arenaB (61 and below), each needing >= 10 names that month.
  arena_a_mask                  168 h <= (row - F) < 2160 h, F = the arena-A first active bar (renames inherit the
                                predecessor's F; relistings keep the first life's F).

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
from omr import universe as U  # noqa: E402

HOUR_NS = U.HOUR_NS
HOUR = pd.Timedelta(hours=1)
DEV_CUT = pd.Timestamp(C.DEV_END, tz="UTC").as_unit("ns")          # 2022-06-30 23:00 UTC, the last bar ever read
GRID_START = pd.Timestamp("2019-09-01 00:00", tz="UTC").as_unit("ns")  # before the store's first bar (2019-09-08)
ARENA_A_MIN_H = 7 * 24                                              # the 7th day
ARENA_A_MAX_H = 90 * 24                                             # up to (not including) the 90th day
MIN_CS = C.UNIVERSE_MIN_CS                                          # 10 names, the kernel's minimum
BANDS = {"top30": (0, 30), "next30": (30, 60), "arenaB": (60, None)}
# The fixed rename map, from the record (notes/kp015_tables_v2.txt lines 107-112), entries inside DEV only:
# successor -> predecessor. A rename is not a listing (KP-036).
RENAMES = {"AAVEUSDT": "LENDUSDT", "1000BTTCUSDT": "BTTUSDT"}
KL_ENGINE = ["open", "high", "low", "close", "trades", "is_gap"]
KL_SLIM = ["trades", "is_gap", "quote_volume"]


class DevCutError(RuntimeError):
    pass


def T(s) -> pd.Timestamp:
    t = pd.Timestamp(s)
    t = t.tz_localize("UTC") if t.tzinfo is None else t.tz_convert("UTC")
    return t.as_unit("ns")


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


# ---------------------------------------------------------------- the store

@dataclass
class Store:
    """acts: {symbol: Activity} of every crypto perpetual with an active bar (as omr.upipeline.load_udata builds it);
    raw: {symbol: {"klines", "funding", "mark_klines"}} of the panel symbols (engine and signal columns only);
    slim: {symbol: klines(trades, is_gap, quote_volume)} of every crypto perpetual (activity only);
    funding: {symbol: funding(interval_hours)} of every crypto perpetual (freshness only); until; end."""
    acts: dict
    raw: dict
    slim: dict
    funding: dict
    until: dict
    end: pd.Timestamp
    names: list = field(default_factory=list)
    dropped: dict = field(default_factory=dict)

    def cut(self, t) -> "Store":
        """The same store with every table cut at t (bars by open time, funding by visible_from): the truncation
        test's world. Activity is recomputed from the cut klines by the kernel's activity_of."""
        t = T(t)

        def ct(ds, df):
            return cut_rows(ds, df, t)[0]
        slim = {s: ct("klines", k) for s, k in self.slim.items()}
        raw = {s: {d: ct(d, x) for d, x in tb.items()} for s, tb in self.raw.items()}
        fund = {s: ct("funding", f) for s, f in self.funding.items()}
        acts = {}
        for s, k in slim.items():
            a = U.activity_of(k, self.until.get(s))
            if len(a.active):
                acts[s] = a
        return Store(acts=acts, raw=raw, slim=slim, funding=fund, until=dict(self.until), end=min(t, self.end),
                     names=list(self.names))


def build_store(panel_symbols=None, reader=None, symbols_table: dict | None = None, strict: bool = True,
                keep_panel_cols=True, log=None) -> Store:
    """Every crypto perpetual of the kernel's symbol table: klines -> activity (slim columns kept), funding ->
    interval_hours (freshness). panel_symbols: symbols whose engine / signal columns are kept as well (None: none;
    "all": every name). Rows after DEV_CUT never pass load_table."""
    table = symbols_table if symbols_table is not None else U.load_symbols()
    names = U.crypto_symbols(table)
    until = {s: table["symbols"][s].get("until") for s in names}
    want = set(names) if panel_symbols == "all" else set(panel_symbols or ())
    acts, raw, slim, fund, dropped = {}, {}, {}, {}, {}
    for s in names:
        try:
            kl = load_table("klines", s, reader=reader, strict=strict, counter=dropped)
        except FileNotFoundError:
            continue
        a = U.activity_of(kl, until[s])
        if not len(a.active):
            continue
        acts[s] = a
        slim[s] = kl[KL_SLIM].copy()
        try:
            fu = load_table("funding", s, reader=reader, strict=strict, counter=dropped)
        except FileNotFoundError:
            fu = pd.DataFrame({"rate": np.zeros(0), "interval_hours": np.zeros(0)},
                              index=pd.DatetimeIndex([], tz="UTC").as_unit("ns"))
        fund[s] = fu[["interval_hours"]].copy()
        if s in want and keep_panel_cols:
            try:
                mk = load_table("mark_klines", s, reader=reader, strict=strict, counter=dropped)
            except FileNotFoundError:
                mk = pd.DataFrame({c: np.zeros(0) for c in ("open", "high", "low")},
                                  index=pd.DatetimeIndex([], tz="UTC").as_unit("ns"))
            raw[s] = {"klines": kl[KL_ENGINE].copy(), "funding": fu[["rate", "interval_hours"]].copy(),
                      "mark_klines": mk[["open", "high", "low"]].copy()}
        del kl
    end = DEV_CUT
    if log:
        log(f"store: {len(acts)} crypto perpetuals with an active bar, {len(raw)} panel symbols; rows after the cut "
            f"dropped {dropped}")
    return Store(acts=acts, raw=raw, slim=slim, funding=fund, until=until, end=end, names=names, dropped=dropped)


# ---------------------------------------------------------------- grid, membership, arenas

def grid(end=DEV_CUT, start=GRID_START) -> pd.DatetimeIndex:
    return pd.date_range(T(start), T(end), freq="h").as_unit("ns")


def decision_rows(g: pd.DatetimeIndex) -> np.ndarray:
    """Positions of the weekly decision rows: every Sunday 23:00 UTC (the kernel's weekly schedule)."""
    return np.nonzero((g.dayofweek == 6) & (g.hour == 23))[0]


def membership(store: Store) -> U.Membership:
    """The kernel's base-run membership: omr.universe.membership over every crypto perpetual with bars, rows from
    UNIVERSE_START to the store's end (omr/upipeline.py, UData.membership as Blocked uses it)."""
    lo = T(C.UNIVERSE_START).value
    hi = T(store.end).value
    if hi < lo:                                        # a store cut before UNIVERSE_START (the truncation test's first
        return U.Membership(months=np.zeros(0, dtype=np.int64), known=np.zeros(0, dtype=bool), ranked=[], scores=[])
    return U.membership(store.acts, list(store.acts), lo, hi)   # decision row): no month is known, as in the full run


def band_members(mem: U.Membership, i: int, band: str) -> tuple:
    a, b = BANDS[band]
    r = mem.ranked[i]
    sel = tuple(r[a:b] if b is not None else r[a:])
    return sel if len(sel) >= C.UNIVERSE_MIN_MEMBERS else ()


def month_index(mem: U.Membership, grid_ns: np.ndarray) -> np.ndarray:
    """Membership month in force at each row: the month containing row + 1 hour (the kernel's rule)."""
    return np.searchsorted(mem.months, np.asarray(grid_ns, dtype=np.int64) + HOUR_NS, side="right") - 1


def band_member_mask(mem: U.Membership, band: str, grid_ns: np.ndarray, panel: list) -> tuple:
    """(member T x K, unit_known T): omr.universe.inplay_matrix before its `& active`, for any band of BANDS."""
    mi = month_index(mem, grid_ns)
    col = {s: k for k, s in enumerate(panel)}
    M = np.zeros((len(grid_ns), len(panel)), dtype=bool)
    uk = np.zeros(len(grid_ns), dtype=bool)
    for i in np.unique(mi):
        rows = mi == i
        if i < 0 or not mem.known[i]:
            continue
        m_i = band_members(mem, int(i), band)
        if not m_i:
            continue
        uk[rows] = True
        for s in m_i:
            if s in col:
                M[rows, col[s]] = True
    return M, uk


def first_bar_a(store: Store, s: str):
    """The arena-A first active bar F (ns) of a name: the kernel's first active bar; a renamed successor inherits its
    predecessor's F (RENAMES); a relisting keeps the first life's F. None when the name has no active bar."""
    pred = RENAMES.get(s)
    if pred is not None and pred in store.acts:
        return int(store.acts[pred].start)
    a = store.acts.get(s)
    return None if a is None else int(a.start)


def arena_a_mask(store: Store, grid_ns: np.ndarray, panel: list) -> np.ndarray:
    """T x K: 168 h <= row - F < 2160 h (arena A at that row)."""
    g = np.asarray(grid_ns, dtype=np.int64)
    out = np.zeros((len(g), len(panel)), dtype=bool)
    for k, s in enumerate(panel):
        F = first_bar_a(store, s)
        if F is None or s not in store.acts:
            continue
        age = g - F
        own = g >= int(store.acts[s].start)                # the name itself exists (a successor not before its own bar)
        out[:, k] = (age >= ARENA_A_MIN_H * HOUR_NS) & (age < ARENA_A_MAX_H * HOUR_NS) & own
    return out


def arena_a_names(store: Store, lo, hi) -> list:
    """Names in arena A at some hour of [lo, hi] (by F alone; tradability not applied)."""
    lo_ns, hi_ns = T(lo).value, T(hi).value
    out = []
    for s in sorted(store.acts):
        F = first_bar_a(store, s)
        if F is None:
            continue
        a0 = max(F + ARENA_A_MIN_H * HOUR_NS, int(store.acts[s].start))
        a1 = F + ARENA_A_MAX_H * HOUR_NS - HOUR_NS
        if a0 <= hi_ns and a1 >= lo_ns:
            out.append(s)
    return out


# ---------------------------------------------------------------- per-symbol masks on a grid

def usable_on(store: Store, s: str, grid_ns: np.ndarray) -> np.ndarray:
    """The kernel's S3 usable flags of s placed on the grid (omr/upipeline.py FullPanel._active)."""
    out = np.zeros(len(grid_ns), dtype=bool)
    a = store.acts.get(s)
    if a is None:
        return out
    i0, i1 = U.rows_in(a, int(grid_ns[0]), int(grid_ns[-1]))
    if i1 > i0:
        p0 = (a.start + i0 * HOUR_NS - int(grid_ns[0])) // HOUR_NS
        out[p0:p0 + (i1 - i0)] = a.usable[i0:i1]
    return out


def fresh_on(store: Store, s: str, grid_ns: np.ndarray) -> np.ndarray:
    """The kernel's R2 freshness of s on the grid (omr/upipeline.py FullPanel._fresh)."""
    fu = store.funding.get(s)
    if fu is None:
        return np.zeros(len(grid_ns), dtype=bool)
    u = store.until.get(s)
    if u:
        fu = fu[fu.index < T(u)]
    return U.funding_fresh(np.asarray(grid_ns, dtype=np.int64), DT.ns_int(D.get("funding").visible_from(fu)),
                           fu["interval_hours"].to_numpy(dtype=np.float64))


def _scatter(grid_ns, idx_ns, vals, fill):
    out = np.full(len(grid_ns), fill, dtype=np.float64)
    pos = np.searchsorted(grid_ns, idx_ns)
    ok = (pos < len(grid_ns)) & (grid_ns[np.minimum(pos, len(grid_ns) - 1)] == idx_ns)
    out[pos[ok]] = np.asarray(vals, dtype=np.float64)[ok]
    return out


class Panel:
    """Hourly arrays of a sorted list of symbols on a grid. Masks are always built; price and engine columns only
    for symbols whose tables the store holds (store.raw)."""

    def __init__(self, store: Store, symbols, end=None, start=GRID_START):
        self.store = store
        self.symbols = sorted(symbols)
        self.col = {s: k for k, s in enumerate(self.symbols)}
        self.grid = grid(store.end if end is None else end, start)
        self.ns = self.grid.asi8
        K = len(self.symbols)
        self.usable = np.zeros((len(self.ns), K), dtype=bool)
        self.fresh = np.zeros((len(self.ns), K), dtype=bool)
        for k, s in enumerate(self.symbols):
            self.usable[:, k] = usable_on(store, s, self.ns)
            self.fresh[:, k] = fresh_on(store, s, self.ns)
        self.tradable = self.usable & self.fresh
        self._c = {}

    def _kl(self, s):
        kl = self.store.raw[s]["klines"]
        u = self.store.until.get(s)
        return kl[kl.index < T(u)] if u else kl

    def close(self) -> np.ndarray:
        """Close where the bar is usable, else NaN (the kernel's klines field rule)."""
        if "close" not in self._c:
            out = np.full((len(self.ns), len(self.symbols)), np.nan)
            for k, s in enumerate(self.symbols):
                kl = self._kl(s)
                out[:, k] = _scatter(self.ns, DT.ns_int(kl.index), kl["close"].to_numpy(dtype=np.float64), np.nan)
            out[~self.usable] = np.nan
            self._c["close"] = out
        return self._c["close"]

    def engine(self) -> dict:
        """op, cl, av, dn, up, fr on the grid, as omr/upipeline.py FullPanel.col builds them for the engine."""
        if "engine" in self._c:
            return self._c["engine"]
        Tn, K = len(self.ns), len(self.symbols)
        op, cl = np.full((Tn, K), np.nan), np.full((Tn, K), np.nan)
        dn, up = np.full((Tn, K), np.nan), np.full((Tn, K), np.nan)
        fr = np.zeros((Tn, K))
        fds = D.get("funding")
        for k, s in enumerate(self.symbols):
            kl = self._kl(s)
            kn = DT.ns_int(kl.index)
            op[:, k] = _scatter(self.ns, kn, kl["open"].to_numpy(dtype=np.float64), np.nan)
            cl[:, k] = _scatter(self.ns, kn, kl["close"].to_numpy(dtype=np.float64), np.nan)
            mk = self.store.raw[s]["mark_klines"]
            lq = D.liquidation_ratios(kl, mk if len(mk) else None)
            dn[:, k] = _scatter(self.ns, kn, lq["dn"].to_numpy(), np.nan)
            up[:, k] = _scatter(self.ns, kn, lq["up"].to_numpy(), np.nan)
            fu = self.store.raw[s]["funding"]
            u = self.store.until.get(s)
            if u:
                fu = fu[fu.index < T(u)]
            if len(fu):
                asof, new = D.align_to_grid(fu[list(fds.fields)], fds.visible_from(fu), self.grid)
                fr[:, k] = np.where(new, asof["rate"].to_numpy(), 0.0)
        op[~self.usable] = np.nan
        cl[~self.usable] = np.nan
        fr[~self.usable] = 0.0
        self._c["engine"] = {"op": op, "cl": cl, "av": self.usable.copy(), "dn": dn, "up": up, "fr": fr}
        return self._c["engine"]


def window_clean(usable: np.ndarray, L: int) -> np.ndarray:
    """T x K: every bar t - L .. t usable (False where t - L lies before the grid)."""
    bad = np.cumsum(~usable, axis=0, dtype=np.int64)
    out = np.zeros_like(usable)
    if L + 1 <= usable.shape[0]:
        prev = np.vstack([np.zeros((1, usable.shape[1]), dtype=np.int64), bad[:-L - 1]])
        out[L:] = (bad[L:] - prev) == 0
    return out
