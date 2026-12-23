"""KP-042, generation 13, round 1: THE PANEL. NOT kernel code; nothing in omr/ imports it.

COPIED from studies/kp040/g12_panel.py (not imported). Unchanged, line for line but for docstrings: the DEV cut at the
loader, the store of the tables the study needs, the kernel's own activity (S3), funding freshness (R2) and monthly
membership, the Panel, the study's two arenas (generations/gen013/PLAN.md, section 3). CHANGED: only the made-up worlds
of the tests and of the runner's test switch.

  load_table(dataset, symbol)   as g12_panel: the kernel's omr.datasets.load_raw(..., upto="dev_end", cache=False), then
                                the study's own cut at DEV_CUT BEFORE anything else touches the frame; a row after the
                                cut coming from the store raises (strict), a made-up reader's rows after it are dropped
                                and counted (strict=False).
  Store, build_store            as g12_panel: arena "T" (every crypto perpetual for the kernel's membership; the panel
                                tables of the names ever in top30 plus BTCUSDT and ETHUSDT) and arena "E" (BTCUSDT and
                                ETHUSDT). Store.cut(t) is the same store with every table cut at t (the truncation
                                test).
  membership, Panel, arena_masks, t_span_start, window_clean: as g12_panel, unchanged. arena_masks' "inplay" (top30
                                members in play, BTCUSDT among them) is the cross-section of the rules P1 and P2, and
                                the rows at which they may hold a name; "alts" and "alive" (BTCUSDT apart, as a hedge
                                leg) are kept for the second assistant's slots.
  synthetic_tables              CHANGED: MADE-UP worlds (never derived from a stored row) as in generation 12 (a made-up
                                BTC, ETH and 33 coins, a top30 that changes from month to month, one coin listed late,
                                one delisted), with, new: a slow volume factor per coin, ten coins listed at staggered
                                dates (so that long averages are missing), hours missing from one coin's archive (for
                                the rule on known days), and the kinds "same" (nothing planted), "combo", "turned",
                                "flip" (P1), "trend", "revert", "wild" (P2); stage 1b: "pairs", "apart" (G1), "cross",
                                "fall" (G2), added at the end of the file, every earlier world unchanged.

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
DEV_START = pd.Timestamp(C.DEV_START, tz="UTC").as_unit("ns")      # 2020-01-01 00:00 UTC
GRID_START = pd.Timestamp("2019-09-01 00:00", tz="UTC").as_unit("ns")  # before the store's first bar (2019-09-08)
BTC, ETH = C.BTC, "ETHUSDT"
MIN_CS = C.UNIVERSE_MIN_CS                                          # 10 names, the kernel's minimum
BANDS = {"top30": (0, 30)}
KL_PANEL = ["open", "high", "low", "close", "volume", "quote_volume", "trades", "taker_buy_volume", "is_gap"]
KL_SLIM = ["trades", "is_gap", "quote_volume"]


class DevCutError(RuntimeError):
    pass


def T(s) -> pd.Timestamp:
    t = pd.Timestamp(s)
    t = t.tz_localize("UTC") if t.tzinfo is None else t.tz_convert("UTC")
    return t.as_unit("ns")


# ---------------------------------------------------------------- the loader (as g12_panel.py)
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
    """acts: {symbol: Activity} of every name with an active bar; raw: {symbol: {"klines", "funding", "mark_klines"}}
    of the panel names; slim: {symbol: klines(trades, is_gap, quote_volume)}; funding: {symbol: funding(interval)};
    until; end; arena ("T" or "E")."""
    acts: dict
    raw: dict
    slim: dict
    funding: dict
    until: dict
    end: pd.Timestamp
    arena: str = "T"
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
                     arena=self.arena, names=list(self.names))


def _empty_frame(cols) -> pd.DataFrame:
    return pd.DataFrame({c: np.zeros(0) for c in cols}, index=pd.DatetimeIndex([], tz="UTC").as_unit("ns"))


def build_store(arena: str = "T", reader=None, symbols_table: dict | None = None, strict: bool = True,
                log=None) -> Store:
    """Arena T: every crypto perpetual of the kernel's symbol table (klines -> activity, slim columns kept; funding ->
    interval_hours), then the kernel's membership, then the panel tables of the names ever in top30 plus BTC and ETH.
    Arena E: BTCUSDT and ETHUSDT only. Rows after DEV_CUT never pass load_table."""
    if arena not in ("T", "E"):
        raise ValueError(arena)
    table = symbols_table if symbols_table is not None else U.load_symbols()
    allc = U.crypto_symbols(table)
    names = allc if arena == "T" else [s for s in (BTC, ETH) if s in allc]
    until = {s: table["symbols"][s].get("until") for s in names}
    acts, slim, fund, dropped, klp, fur = {}, {}, {}, {}, {}, {}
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
        klp[s] = kl[KL_PANEL].copy()
        try:
            fu = load_table("funding", s, reader=reader, strict=strict, counter=dropped)
        except FileNotFoundError:
            fu = _empty_frame(["rate", "interval_hours"])
        fund[s] = fu[["interval_hours"]].copy()
        fur[s] = fu[["rate", "interval_hours"]].copy()
        del kl
    end = DEV_CUT
    st = Store(acts=acts, raw={}, slim=slim, funding=fund, until=until, end=end, arena=arena, names=names,
               dropped=dropped)
    if arena == "T":
        mem = membership(st)
        panel = set(ever_members(mem)) | ({BTC, ETH} & set(acts))
    else:
        panel = set(acts)
    raw = {}
    for s in sorted(panel):
        try:
            mk = load_table("mark_klines", s, reader=reader, strict=strict, counter=dropped)
            mk = mk[["open", "high", "low"]].copy()
        except FileNotFoundError:
            mk = _empty_frame(["open", "high", "low"])
        raw[s] = {"klines": klp[s], "funding": fur[s], "mark_klines": mk}
    klp.clear()
    fur.clear()
    st.raw = raw
    if log:
        log(f"store {arena}: {len(acts)} names with an active bar, {len(raw)} panel names; rows after the cut "
            f"dropped {dropped}")
    return st


# ---------------------------------------------------------------- grid, membership (as g12_panel.py)
def grid(end=DEV_CUT, start=GRID_START) -> pd.DatetimeIndex:
    return pd.date_range(T(start), T(end), freq="h").as_unit("ns")


def membership(store: Store) -> U.Membership:
    """The kernel's base-run membership: omr.universe.membership over every crypto perpetual with bars, rows from
    UNIVERSE_START to the store's end (omr/upipeline.py, UData.membership as Blocked uses it)."""
    lo = T(C.UNIVERSE_START).value
    hi = T(store.end).value
    if hi < lo:                                        # a store cut before UNIVERSE_START: no month is known
        return U.Membership(months=np.zeros(0, dtype=np.int64), known=np.zeros(0, dtype=bool), ranked=[], scores=[])
    return U.membership(store.acts, list(store.acts), lo, hi)


def band_members(mem: U.Membership, i: int, band: str = "top30") -> tuple:
    a, b = BANDS[band]
    r = mem.ranked[i]
    sel = tuple(r[a:b] if b is not None else r[a:])
    return sel if len(sel) >= C.UNIVERSE_MIN_MEMBERS else ()


def ever_members(mem: U.Membership, band: str = "top30") -> list:
    out = set()
    for i in range(len(mem.months)):
        if mem.known[i]:
            out.update(band_members(mem, i, band))
    return sorted(out)


def unit_months(mem: U.Membership, band: str = "top30") -> list:
    """Month starts (ns) at which the band's unit exists (known, at least 10 members)."""
    return [int(mem.months[i]) for i in range(len(mem.months)) if mem.known[i] and band_members(mem, i, band)]


def month_index(mem: U.Membership, grid_ns: np.ndarray) -> np.ndarray:
    """Membership month in force at each row: the month containing row + 1 hour (the kernel's rule)."""
    return np.searchsorted(mem.months, np.asarray(grid_ns, dtype=np.int64) + HOUR_NS, side="right") - 1


def band_member_mask(mem: U.Membership, band: str, grid_ns: np.ndarray, panel: list) -> tuple:
    """(member T x K, unit_known T): omr.universe.inplay_matrix before its `& active`."""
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


# ---------------------------------------------------------------- per-symbol masks (as g12_panel.py)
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

    def field(self, name: str) -> np.ndarray:
        """A stored kline field where the bar is usable, else NaN (the kernel's klines field rule)."""
        if name not in self._c:
            out = np.full((len(self.ns), len(self.symbols)), np.nan)
            for k, s in enumerate(self.symbols):
                kl = self._kl(s)
                out[:, k] = _scatter(self.ns, DT.ns_int(kl.index), kl[name].to_numpy(dtype=np.float64), np.nan)
            out[~self.usable] = np.nan
            self._c[name] = out
        return self._c[name]

    def close(self) -> np.ndarray:
        return self.field("close")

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


# ---------------------------------------------------------------- the arenas (PLAN section 3; as g12_panel.py)
def arena_symbols(store: Store, mem=None) -> list:
    """The panel columns: arena T = every name ever in top30 on the store's span plus BTC and ETH (if active);
    arena E = BTCUSDT and ETHUSDT."""
    if store.arena == "E":
        return sorted(s for s in (BTC, ETH) if s in store.acts)
    mem = membership(store) if mem is None else mem
    return sorted(set(ever_members(mem)) | ({BTC, ETH} & set(store.acts)))


def arena_masks(store: Store, pan: Panel, mem=None) -> dict:
    """alive (T x K): where a book may hold each column; alts (T x K): the names that can be in a T book (top30 in
    play, not BTC); inplay (T x K): the names in play, BTC among them (the P rules' cross-section and the rows they may
    hold a name); unit_known (T): rows whose top30 unit exists (arena T); for arena E alts = ETH tradable."""
    K = len(pan.symbols)
    jb = pan.col.get(BTC)
    if store.arena == "T":
        mem = membership(store) if mem is None else mem
        M, uk = band_member_mask(mem, "top30", pan.ns, pan.symbols)
        inplay = M & pan.tradable
        alts = inplay.copy()
        alive = inplay.copy()
        if jb is not None:
            alts[:, jb] = False
            alive[:, jb] = pan.tradable[:, jb]
        return {"alive": alive, "alts": alts, "unit_known": uk, "inplay": inplay}
    alive = pan.tradable.copy()
    alts = np.zeros((len(pan.ns), K), dtype=bool)
    je = pan.col.get(ETH)
    if je is not None:
        alts[:, je] = alive[:, je]
    return {"alive": alive, "alts": alts, "unit_known": np.ones(len(pan.ns), dtype=bool), "inplay": alive}


def t_span_start(store: Store, mem=None):
    """00:00 of the first day of the first month at which the kernel's top30 unit exists (arena T), or None."""
    mem = membership(store) if mem is None else mem
    ms = unit_months(mem)
    return None if not ms else pd.Timestamp(ms[0], tz="UTC").as_unit("ns")


def window_clean(usable: np.ndarray, L: int) -> np.ndarray:
    """T x K: every bar t - L .. t usable (False where t - L lies before the grid). As g12_panel."""
    bad = np.cumsum(~usable, axis=0, dtype=np.int64)
    out = np.zeros_like(usable)
    if L + 1 <= usable.shape[0]:
        prev = np.vstack([np.zeros((1, usable.shape[1]), dtype=np.int64), bad[:-L - 1]])
        out[L:] = (bad[L:] - prev) == 0
    return out


# ---------------------------------------------------------------- made-up worlds (CHANGED for generation 13)
SYN_START = "2019-09-08 00:00"          # a Sunday 00:00, so that made-up weeks run from Monday to Sunday
SYN_END = "2022-07-05 23:00"            # rows after the DEV cut on purpose: the loader must drop them
SYN_KINDS = ("same", "combo", "turned", "flip", "trend", "revert", "wild", "pairs", "apart", "cross", "fall")
SYN_N_COINS = 33                         # C01 .. C33, plus BTCUSDT and ETHUSDT: 35 names, top30 = ranks 1..30
SYN_LATE = "C33USDT"                     # listed late (first bar 2020-09-01): enters the top30 after its seasoning
SYN_LATE_START = "2020-09-01 00:00"
SYN_GONE = "C32USDT"                     # delisted inside DEV (last bar 2021-09-15 23:00): leaves the top30
SYN_GONE_END = "2021-09-15 23:00"
SYN_STAGGER = {f"C{21 + k:02d}USDT": str(pd.Timestamp("2019-10-20") + pd.Timedelta(days=10 * k)) for k in range(10)}
#                                          C21 .. C30 listed from 2019-10-20 to 2020-01-18: no 200 days of history yet
#                                          in the first months of the arena
SYN_HOLES = {"C07USDT": (("2020-11-10 10:00", 3), ("2021-02-17 05:00", 6), ("2021-03-10 23:00", 1),
                         ("2021-06-13 20:00", 4), ("2021-08-08 02:00", 6), ("2021-12-31 23:00", 1))}
#                                          hours absent from the archive (gap rows): a day with 3 missing hours (known),
#                                          a day with 6 (unknown), a missing 23:00 bar, a Sunday's last 4 hours (a
#                                          decision row), a Sunday with 6 missing hours but its 23:00 bar, a month's
#                                          last bar
JUMP_P = 0.004                           # chance per coin-hour of an idiosyncratic jump
JUMP_LO, JUMP_HI = 6.0, 10.0             # jump size in units of the coin's idiosyncratic hourly scale
NEWS_SHARE, NEWS_VOL = 0.5, 6.0          # a jump is "news" with this chance: its hour trades NEWS_VOL x (1 + size^2)
VOL_PHI, VOL_SD = 0.9, 0.6               # a slow factor in each coin's log volume: AR(1) from day to day
PLANT_FROM = 110                         # days of made-up history before the first planted week or month
COMBO_K = 0.03                           # "combo": a week's drift = K x (rank(-(20-day average of V) / V) + rank(-the
                                         # band's width))
TURN_K = 0.05                            # "turned": a week's drift = K x rank(20-day average / price): a coin above its
                                         # average falls back (the opposite of the usual trend effect)
FLIP_K = 0.20                            # "flip": a week's drift = K x the sum over six channels of a sign x its rank;
FLIP_CHANNELS = ("vol3", "vol50", "width", "sma5", "sma100", "chaikin")
#                                          the signs are drawn anew every week; the drift falls on the week's Monday
#                                          (spread over the week it would tie the days together, and a daily Sharpe
#                                          would scatter widely)
TREND_MU, TREND_STAY = 0.30, 0.9         # "trend": each coin drifts by +-MU a calendar month; the side stays with
                                         # chance STAY
REVERT_K = 0.50                          # "revert": a month's drift = -K x the coin's own move of the month before
WILD, WILD_X = "C03USDT", 10.0           # "wild": nothing planted; this coin moves ten times as much


def _syn_btc(n: int, rng) -> tuple:
    """A made-up BTC: hourly log returns with fat tails (Student t, 4 degrees of freedom, unit variance) and a slowly
    changing volatility (log-volatility AR(1), persistence 0.995 per hour). Returns (r, sigma). As g12_panel."""
    phi, sd_h = 0.995, 0.4
    eta = rng.standard_normal(n) * sd_h * np.sqrt(1.0 - phi * phi)
    h = np.empty(n)
    h[0] = rng.standard_normal() * sd_h
    for t in range(1, n):
        h[t] = phi * h[t - 1] + eta[t]
    sig = 0.006 * np.exp(h - 0.5 * sd_h * sd_h)
    eps = rng.standard_t(4, n) / np.sqrt(2.0)
    return sig * eps, sig


def flow_of(z: np.ndarray, rng) -> tuple:
    """(relative volume, taker imbalance) of a made-up name from its standardised hourly returns z (as g12_panel)."""
    n = len(z)
    v = (1.0 + z * z) * np.exp(0.2 * rng.standard_normal(n))
    e = rng.standard_normal(n) * 0.05 * np.sqrt(1.0 - 0.95 ** 2)
    f = np.zeros(n)
    for t in range(1, n):
        f[t] = 0.95 * f[t - 1] + e[t]
    return v, np.clip(0.3 * np.tanh(z / 1.5) + f, -0.95, 0.95)


def _qv_levels(n: int, idx: pd.DatetimeIndex, n_coins: int, rng) -> np.ndarray:
    """Quote-volume levels of the made-up coins that rise and fall slowly (periods of 150 to 400 days, phases at
    random), so that the kernel's ranking, and with it the top30, changes from month to month. As g12_panel."""
    days = (idx.asi8 - idx.asi8[0]) / (86400.0 * 1e9)
    per = rng.uniform(150.0, 400.0, n_coins)
    ph = rng.uniform(0.0, 2.0 * np.pi, n_coins)
    base = 1e9 * 0.97 ** np.arange(n_coins)
    return base[None, :] * np.exp(0.6 * np.sin(2.0 * np.pi * days[:, None] / per[None, :] + ph[None, :]))


def _volume_factor(n_days: int, n_coins: int, rng) -> np.ndarray:
    """n_days x n_coins: a slow factor of each coin's log volume (AR(1), stationary standard deviation VOL_SD)."""
    e = rng.standard_normal((n_days, n_coins)) * VOL_SD * np.sqrt(1.0 - VOL_PHI ** 2)
    u = np.empty_like(e)
    u[0] = rng.standard_normal(n_coins) * VOL_SD
    for d in range(1, n_days):
        u[d] = VOL_PHI * u[d - 1] + e[d]
    return u


def _crank(x: np.ndarray) -> np.ndarray:
    """Ranks of made-up values over the coins, mapped to [-0.5, 0.5] (made-up values have no ties)."""
    o = np.argsort(np.argsort(x, kind="stable"), kind="stable")
    return o / (len(x) - 1.0) - 0.5


def _syn_channels(P, H, L, V, d: int) -> dict:
    """What a planted week reads at the close of day d, in plain numpy on daily arrays (written apart from
    g13_signals): averages of the dollar volume and of the price over the last value, the 20-day band's width, the
    21-day money flow."""
    m20 = P[d - 19:d + 1].mean(axis=0)
    p, h, lo, v = (x[d - 20:d + 1] for x in (P, H, L, V))
    return {"vol3": V[d - 2:d + 1].mean(axis=0) / V[d], "vol20": V[d - 19:d + 1].mean(axis=0) / V[d],
            "vol50": V[d - 49:d + 1].mean(axis=0) / V[d], "width": 4.0 * P[d - 19:d + 1].std(axis=0, ddof=1) / m20,
            "sma5": P[d - 4:d + 1].mean(axis=0) / P[d], "sma20": m20 / P[d],
            "sma100": P[d - 99:d + 1].mean(axis=0) / P[d],
            "chaikin": (((p - lo) - (h - p)) / (h - lo) * v).sum(axis=0) / v.sum(axis=0)}


def _bars(lp0: np.ndarray, r: np.ndarray, hn: np.ndarray, ln: np.ndarray) -> tuple:
    """(open, high, low, close, last log price) of hourly bars from log prices lp0 before the first bar."""
    path = lp0 + np.cumsum(r, axis=0)
    close = 100.0 * np.exp(path)
    opn = np.vstack([100.0 * np.exp(lp0)[None, :], close[:-1]])
    return (opn, np.maximum(opn, close) * (1.0 + 0.002 * hn), np.minimum(opn, close) * (1.0 - 0.002 * ln), close,
            path[-1])


def _plant_weeks(kind: str, rng, R: np.ndarray, qv: np.ndarray, hn: np.ndarray, ln: np.ndarray) -> np.ndarray:
    """The coins' returns with a drift added to each made-up week (Monday 00:00 to Sunday 23:00), set by what the days
    up to the Sunday before show (_syn_channels). Simulated week by week, because the prices feed back."""
    n, nc = R.shape
    D = n // 24
    out = R.copy()
    V = qv[:D * 24].reshape(D, 24, nc).sum(axis=1)
    P, H, L = (np.empty((D, nc)) for _ in range(3))
    lp = np.zeros(nc)
    d = 0
    while d < D:
        e = min(d + (1 if d == 0 else 7), D)                 # day 0 is a Sunday; then weeks from Monday to Sunday
        drift = np.zeros(nc)
        if d - 1 >= PLANT_FROM:
            ch = _syn_channels(P, H, L, V, d - 1)
            if kind == "combo":
                drift = COMBO_K * (_crank(-ch["vol20"]) + _crank(-ch["width"]))
            elif kind == "turned":
                drift = TURN_K * _crank(ch["sma20"])
            else:                                              # "flip"
                eps = rng.choice([-1.0, 1.0], len(FLIP_CHANNELS))
                drift = FLIP_K * sum(s * _crank(ch[c]) for s, c in zip(eps, FLIP_CHANNELS))
        a, b = d * 24, e * 24
        m = 24 if kind == "flip" else b - a                    # hours over which the week's drift is spread
        out[a:a + m] = R[a:a + m] + drift / float(m)
        _, hi, lo, cl, lp = _bars(lp, out[a:b], hn[a:b], ln[a:b])
        sh = (e - d, 24, nc)
        P[d:e], H[d:e], L[d:e] = cl[23::24], hi.reshape(sh).max(axis=1), lo.reshape(sh).min(axis=1)
        d = e
    return out


def _plant_months(kind: str, rng, idx: pd.DatetimeIndex, R: np.ndarray) -> np.ndarray:
    """The coins' returns with a drift added to each calendar month: "trend" (a side per coin that mostly stays from
    month to month) or "revert" (against the coin's own total move of the month before)."""
    out = R.copy()
    nc = R.shape[1]
    key = np.asarray(idx.year) * 12 + np.asarray(idx.month)
    starts = np.nonzero(np.r_[True, key[1:] != key[:-1]])[0]
    ends = np.r_[starts[1:], len(idx)]
    side = rng.choice([-1.0, 1.0], nc)
    prev = None
    for a, b in zip(starts, ends):
        drift = np.zeros(nc)
        if a >= PLANT_FROM * 24:
            if kind == "trend":
                side = np.where(rng.random(nc) < TREND_STAY, side, -side)
                drift = TREND_MU * side
            else:                                              # "revert"
                drift = -REVERT_K * prev
        out[a:b] = R[a:b] + drift / float(b - a)
        prev = out[a:b].sum(axis=0)
    return out


def synthetic_noise(kind: str, seed: int, n: int, n_coins: int) -> dict:
    """The returns of a made-up world before anything is planted. r_i(t) = b_i r_btc(t) + g_i f(t) + e_i(t): BTC (fat
    tails, changing volatility), an alt factor f (fat tailed, half BTC's scale), idiosyncratic noise e_i with rare jumps
    (JUMP_P per coin-hour, size JUMP_LO..JUMP_HI times the coin's idiosyncratic hourly scale, either sign), half of them
    "news" with a heavy volume. Column 0 is ETHUSDT. As g12_panel's "same"."""
    rng = np.random.default_rng([20261223, 42, int(seed), SYN_KINDS.index(kind)])
    rb, sig = _syn_btc(n, rng)
    betas = np.r_[1.3, rng.uniform(0.8, 1.5, n_coins - 1)]
    gam = np.r_[0.8, rng.uniform(0.7, 1.3, n_coins - 1)]
    f = 0.5 * sig * rng.standard_t(4, n) / np.sqrt(2.0)
    isig = 0.8 * sig
    E = isig[:, None] * rng.standard_normal((n, n_coins))
    jump = rng.random((n, n_coins)) < JUMP_P
    size = rng.uniform(JUMP_LO, JUMP_HI, (n, n_coins)) * np.where(rng.random((n, n_coins)) < 0.5, -1.0, 1.0)
    news = jump & (rng.random((n, n_coins)) < NEWS_SHARE)
    J = np.where(jump, size * isig[:, None], 0.0)
    R = rb[:, None] * betas[None, :] + gam[None, :] * f[:, None] + E + J
    return {"rb": rb, "R": R, "sig": sig, "J": J, "news": news, "rng": rng}


def synthetic_tables(kind: str = "same", seed: int = 1, start: str = SYN_START, end: str = SYN_END,
                     n_coins: int = SYN_N_COINS, gaps: bool = True) -> tuple:
    """({(dataset, symbol): frame}, symbols table) of a MADE-UP world in the stored tables' form: klines on an hourly
    grid (open = previous close, every stored field; trades 100; quote volume = the coin's slowly moving level times its
    slow factor times its hourly relative volume, NEWS_VOL times more in a news hour; volume = quote volume / close;
    taker-buy volume from flow_of), funding at 00:00, 08:00 and 16:00 UTC (interval 8 h), mark bars equal to the klines'
    open/high/low; three outage hours (zero trades) on one coin, missing hours (gap rows) on another; ten coins listed
    at staggered dates, one listed late (SYN_LATE) and one delisted (SYN_GONE). Kinds:
      same    nothing planted.
      combo   P1's mechanism: next week's drift is set by two indicators together (dollar volume high against its 20-day
              average; a narrow 20-day band), neither of which is the past 21-day return.
      turned  a coin above its 20-day average falls back over the next week: the usual trend effect, its sign turned.
      flip    six indicators set the week's drift with signs drawn anew every week: what the past 26 weeks show is worth
              nothing in the week to come, while a learner that also sees the running week wins.
      trend   P2's mechanism: each coin drifts one way for months.
      revert  a month's move is partly undone in the month after.
      wild    nothing planted; one coin (WILD) moves ten times as much as it would.
    Generated from numpy only; nothing is read."""
    if kind not in SYN_KINDS:
        raise ValueError(f"unknown made-up world {kind!r}")
    idx = pd.date_range(T(start), T(end), freq="h").as_unit("ns")
    n, nc = len(idx), n_coins + 1
    w = synthetic_noise(kind, seed, n, nc)
    rngv, rngh, rngf = (np.random.default_rng([20261223, 42, int(seed), k]) for k in (97, 98, 99))
    z = (w["R"] - w["J"]) / w["sig"][:, None]                  # volume from the ordinary part of the move
    if kind == "wild":
        k = int(WILD[1:3])
        x = WILD_X * w["R"][:, k]
        w["R"][:, k] = np.clip(x, -0.5, 0.5) - 0.5 * np.minimum((WILD_X * 1.6 * w["sig"]) ** 2, 0.02)
    lev = np.column_stack([np.full(n, 5e9), _qv_levels(n, idx, n_coins, rngv)])
    u = _volume_factor(n // 24 + 1, nc, rngv)[np.arange(n) // 24]
    trades = np.full((n, nc), 100.0)
    if gaps:
        trades[[9000, 15000, 15001], 5] = 0.0                  # C05USDT: three outage hours
    vb, ib = flow_of(w["rb"] / w["sig"], rngf)
    qv, imb = np.empty((n, nc)), np.empty((n, nc))
    for j in range(nc):
        vrel, imb[:, j] = flow_of(z[:, j], rngf)
        vrel = np.where(w["news"][:, j],
                        NEWS_VOL * (1.0 + (w["J"][:, j] / w["sig"]) ** 2) * vrel / (1.0 + z[:, j] ** 2), vrel)
        qv[:, j] = np.where(trades[:, j] > 0, lev[:, j] * np.exp(u[:, j]) * vrel / 2.0, 0.0)
    hn, ln = np.abs(rngh.standard_normal((n, nc))), np.abs(rngh.standard_normal((n, nc)))
    R = w["R"]
    if kind in ("combo", "turned", "flip"):
        R = _plant_weeks(kind, w["rng"], R, qv, hn, ln)
    elif kind in ("trend", "revert"):
        R = _plant_months(kind, w["rng"], idx, R)
    opn, hi, lo, close, _ = _bars(np.zeros(nc), R, hn, ln)
    hb, lb = np.abs(rngh.standard_normal((n, 1))), np.abs(rngh.standard_normal((n, 1)))
    ob, hib, lob, cb, _ = _bars(np.zeros(1), w["rb"][:, None], hb, lb)
    cols = [(BTC, ob[:, 0], hib[:, 0], lob[:, 0], cb[:, 0], 1e10 * vb / 2.0, ib, np.full(n, 100.0))]
    for j in range(nc):
        name = ETH if j == 0 else f"C{j:02d}USDT"
        cols.append((name, opn[:, j], hi[:, j], lo[:, j], close[:, j], qv[:, j], imb[:, j], trades[:, j]))
    tables, sym = {}, {"symbols": {}}
    fh = idx[np.isin(idx.hour, (0, 8, 16))]
    for s, o, h, l_, c, q, im, tr in cols:
        o, h, l_, c, q, tr = (np.array(x) for x in (o, h, l_, c, q, tr))
        mk = pd.DataFrame({"open": o.copy(), "high": h.copy(), "low": l_.copy(), "close": c.copy(),
                           "samples": 3600.0}, index=idx)
        gap = np.zeros(n, dtype=bool)
        if gaps:
            for t0, m in SYN_HOLES.get(s, ()):                 # hours absent from the archive, as the store holds them:
                i0 = int(idx.get_loc(T(t0)))                   # the last close before, no volume, no trades, is_gap
                gap[i0:i0 + m] = True
                o[i0:i0 + m] = h[i0:i0 + m] = l_[i0:i0 + m] = c[i0:i0 + m] = c[i0 - 1]
                q[i0:i0 + m] = tr[i0:i0 + m] = 0.0
        vol = q / c
        kl = pd.DataFrame({"open": o, "high": h, "low": l_, "close": c, "volume": vol, "quote_volume": q, "trades": tr,
                           "taker_buy_volume": vol * (1.0 + im) / 2.0, "taker_buy_quote_volume": q * (1.0 + im) / 2.0,
                           "is_gap": gap}, index=idx)
        kl.index.name = mk.index.name = "open_time"
        fu = pd.DataFrame({"rate": 1e-4 + 5e-5 * rngh.standard_normal(len(fh)), "interval_hours": 8.0,
                           "offset_ms": 0.0}, index=fh)
        fu.index.name = "settle_time"
        first = {SYN_LATE: SYN_LATE_START, **SYN_STAGGER}.get(s)
        if first:
            kl, fu, mk = (x[x.index >= T(first)] for x in (kl, fu, mk))
        if s == SYN_GONE:
            kl, fu, mk = (x[x.index <= T(SYN_GONE_END)] for x in (kl, fu, mk))
        tables[("klines", s)], tables[("funding", s)], tables[("mark_klines", s)] = kl, fu, mk
        sym["symbols"][s] = {"class": "crypto_perpetual", "n_months": 1, "until": None}
    return tables, sym


def reader_of(tables: dict):
    """A reader with the kernel reader's signature serving made-up frames (the loader's `reader` argument)."""
    def rd(dataset: str, symbol: str) -> pd.DataFrame:
        if (dataset, symbol) not in tables:
            raise FileNotFoundError(f"no made-up {dataset}/{symbol}")
        return tables[(dataset, symbol)].copy()
    return rd


def synthetic_store(arena: str, kind: str = "same", seed: int = 1, **kw) -> Store:
    """A made-up world's store, built through the study's own loader and store code (rows after the cut dropped)."""
    tables, sym = synthetic_tables(kind, seed, **kw)
    return build_store(arena, reader=reader_of(tables), symbols_table=sym, strict=False)


# ================================================================ stage 1b: made-up worlds for G1 and G2
# Every function above this line is version 1's, byte for byte. A world of a new kind is version 1's world with nothing
# planted (its own random numbers: SYN_KINDS only grew at its end) whose coins then get new price paths.
SECOND_KINDS = ("pairs", "apart", "cross", "fall")
FAMILY = 3                               # "pairs", "apart": C01..C03, C04..C06, ... move as one (the path of the first)
OWN_BACK, OWN_SD = 96.0, 0.02            # "pairs": each member's own part goes back to 0 (mean time in hours; spread)
OWN_STEP, OWN_ON = 0.002, 0.4            # "apart": each member's own hourly step drifts on by 0.4 x its mean over the
OWN_LEN = 72                             # last 72 hours, so that a gap that has opened goes on opening
CROSS_MOVE, CROSS_DAYS = 0.07, 7         # "cross": when its 2-day average crosses its 25-day average a coin drifts by
#                                          7% that way over the next 7 days (a new crossing replaces the drift); "fall":
#                                          the same drift the other way


def _own_parts(kind: str, n: int, n_coins: int, rng) -> np.ndarray:
    """n x n_coins: each coin's own part of its log price in a world of families."""
    e = rng.standard_normal((n, n_coins))
    x = np.zeros((n, n_coins))
    if kind == "pairs":
        phi = 1.0 - 1.0 / OWN_BACK
        for t in range(1, n):
            x[t] = phi * x[t - 1] + OWN_SD * np.sqrt(1.0 - phi * phi) * e[t]
        return x
    g = np.zeros((n, n_coins))
    c = np.zeros((n + 1, n_coins))
    for t in range(n):
        a = max(0, t - OWN_LEN)
        g[t] = OWN_STEP * e[t] + (OWN_ON * (c[t] - c[a]) / (t - a) if t > a else 0.0)
        c[t + 1] = c[t] + g[t]
    return c[1:]


def _cross_drift(b: np.ndarray, way: float) -> np.ndarray:
    """The drift of one coin per day (log), from its daily log closes b: after every close at which its 2-day average
    crosses its 25-day average (of the closes with the drift so far), way x CROSS_MOVE over the next CROSS_DAYS days."""
    n = len(b)
    drift, y, added = np.zeros(n), b.copy(), 0.0
    for d in range(n):
        added += drift[d]
        y[d] = b[d] + added
        if d < 25:
            continue
        p = np.exp(y[d - 25:d + 1])
        was, now = p[-3:-1].mean() - p[:-1].mean(), p[-2:].mean() - p[1:].mean()
        side = 1.0 if was <= 0 < now else (-1.0 if was >= 0 > now else 0.0)
        if side:
            drift[d + 1:] = 0.0
            drift[d + 1:d + 1 + CROSS_DAYS] = side * way * CROSS_MOVE / CROSS_DAYS
    return drift


def _repath(kl: pd.DataFrame, mk: pd.DataFrame, lp: np.ndarray) -> None:
    """Give one coin's bars new closes 100 exp(lp) (in place): the open is the close before, each bar keeps the length
    of its wicks, the dollar volume stays; missing hours hold the last close before them."""
    o0, c0 = mk["open"].to_numpy(), mk["close"].to_numpy()
    up, dn = mk["high"].to_numpy() / np.maximum(o0, c0), mk["low"].to_numpy() / np.minimum(o0, c0)
    c = 100.0 * np.exp(lp)
    o = np.r_[c[0], c[:-1]]
    new = {"open": o, "high": np.maximum(o, c) * up, "low": np.minimum(o, c) * dn, "close": c}
    gap = kl["is_gap"].to_numpy(dtype=bool)
    buy = kl["taker_buy_volume"].to_numpy() / np.where(kl["volume"] > 0, kl["volume"], 1.0)
    for k, x in new.items():
        mk[k] = x
        kl[k] = x
    for i in np.nonzero(gap)[0]:
        kl.iloc[i, [kl.columns.get_loc(k) for k in new]] = kl["close"].iloc[i - 1]
    kl["volume"] = kl["quote_volume"] / kl["close"]
    kl["taker_buy_volume"] = kl["volume"] * buy


def _replant(tables: dict, kind: str, seed: int) -> None:
    """The new price paths of a world of one of SECOND_KINDS (in place). "pairs": families of coins that move as one but
    for a part of each coin's own that drifts away and comes back; "apart": the same families, but what has drifted away
    drifts on; "cross" and "fall": every coin follows, or gives back, the crossings of its own averages for a week."""
    rng = np.random.default_rng([20261223, 42, int(seed), 95])
    n = len(tables[("klines", BTC)])
    coins = range(1, SYN_N_COINS + 1)
    logs = {j: np.log(tables[("mark_klines", f"C{j:02d}USDT")]["close"]) for j in coins}
    if kind in ("pairs", "apart"):
        own = _own_parts(kind, n, SYN_N_COINS, rng)
        t0 = tables[("klines", BTC)].index
        lead = {}
        for j in coins:
            f = (j - 1) // FAMILY
            if f not in lead:                                  # the member of the family with the longest history
                m = max(range(f * FAMILY + 1, min((f + 1) * FAMILY, SYN_N_COINS) + 1), key=lambda q: len(logs[q]))
                lead[f] = logs[m].reindex(t0).ffill().bfill().to_numpy()
            s = f"C{j:02d}USDT"
            kl, mk = tables[("klines", s)], tables[("mark_klines", s)]
            at = t0.get_indexer(kl.index)
            _repath(kl, mk, lead[f][at] - np.log(100.0) + own[at, j - 1])
        return
    way = 1.0 if kind == "cross" else -1.0
    for j in coins:
        s = f"C{j:02d}USDT"
        kl, mk = tables[("klines", s)], tables[("mark_klines", s)]
        b = logs[j].to_numpy()
        day = (np.asarray(kl.index.asi8) - kl.index[0].normalize().value) // (24 * HOUR_NS)
        at23 = np.nonzero(kl.index.hour == 23)[0]
        g = np.zeros(int(day[-1]) + 1)
        g[day[at23]] = _cross_drift(b[at23], way)
        _repath(kl, mk, b - np.log(100.0) + np.cumsum(g[day] / 24.0))


synthetic_tables_own = synthetic_tables                # version 1's


def synthetic_tables(kind: str = "same", seed: int = 1, **kw) -> tuple:  # noqa: F811
    """Version 1's made-up worlds; for SECOND_KINDS one of them with nothing planted, its coins on new price paths."""
    tables, sym = synthetic_tables_own(kind, seed, **kw)
    if kind in SECOND_KINDS:
        _replant(tables, kind, seed)
    return tables, sym
