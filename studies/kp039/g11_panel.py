"""KP-039, generation 11, round 1: THE PANEL. NOT kernel code; nothing in omr/ imports it.

The DEV cut at the loader, the store of the tables the study needs, the kernel's own activity (S3), funding
freshness (R2) and monthly membership, the study's two arenas (generations/gen011/PLAN.md, section 3), and the
made-up worlds of the tests and of the runner's test switch.

  load_table(dataset, symbol)   COPIED from studies/kp036/g9_panel.py (load_table, cut_rows, kernel_reader, T,
                                DevCutError, visible_from): the kernel's omr.datasets.load_raw(..., upto="dev_end",
                                cache=False), then the study's own cut at DEV_CUT BEFORE anything else touches the
                                frame; a row after the cut coming from the store raises (strict), a made-up reader's
                                rows after it are dropped and counted (strict=False).
  Store, build_store            arena "T": every crypto perpetual of the kernel's symbol table (activity and funding
                                intervals, for the kernel's membership), and the panel tables (klines, funding, mark)
                                of the names ever in the kernel's top30 on the store's span plus BTCUSDT and ETHUSDT;
                                arena "E": BTCUSDT and ETHUSDT only. Store.cut(t) is the same store with every table cut
                                at t (the truncation test). Adapted from g9_panel.Store / build_store.
  membership, band_member_mask  COPIED from g9_panel (top30 only): the kernel's omr.universe.membership over every
                                crypto perpetual from UNIVERSE_START to the store's end; the month in force at row t
                                is the month containing t + 1 hour.
  Panel                         COPIED from g9_panel and extended: hourly grid GRID_START .. end, columns = a sorted
                                list of symbols: usable (S3), fresh funding (R2), tradable = both, close (NaN where not
                                usable), any stored kline field, and the engine arrays (open, close, av, dn, up,
                                funding rate) exactly as the kernel's FullPanel builds them.
  arena_masks                   arena T: alive = the kernel's top30 in-play matrix (member, usable, fresh funding)
                                with BTCUSDT's column replaced by BTCUSDT tradable (a hedge leg), alts = in play and not
                                BTCUSDT; arena E: alive = tradable for BTCUSDT and ETHUSDT.
  synthetic_tables              MADE-UP worlds (never derived from a stored row): a made-up BTC and thirty made-up
                                coins with every stored field and a funding schedule, rows after the cut included.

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


# ---------------------------------------------------------------- grid, membership (copied from g9_panel.py)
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


# ---------------------------------------------------------------- per-symbol masks (copied from g9_panel.py)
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


# ---------------------------------------------------------------- the arenas (PLAN section 3)
def arena_symbols(store: Store, mem=None) -> list:
    """The panel columns: arena T = every name ever in top30 on the store's span plus BTC and ETH (if active);
    arena E = BTCUSDT and ETHUSDT."""
    if store.arena == "E":
        return sorted(s for s in (BTC, ETH) if s in store.acts)
    mem = membership(store) if mem is None else mem
    return sorted(set(ever_members(mem)) | ({BTC, ETH} & set(store.acts)))


def arena_masks(store: Store, pan: Panel, mem=None) -> dict:
    """alive (T x K): where a book may hold each column; alts (T x K): the names that can be in a T book (top30 in
    play, not BTC); unit_known (T): rows whose top30 unit exists (arena T); for arena E alts = ETH tradable."""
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
    """T x K: every bar t - L .. t usable (False where t - L lies before the grid). Copied from g9_panel."""
    bad = np.cumsum(~usable, axis=0, dtype=np.int64)
    out = np.zeros_like(usable)
    if L + 1 <= usable.shape[0]:
        prev = np.vstack([np.zeros((1, usable.shape[1]), dtype=np.int64), bad[:-L - 1]])
        out[L:] = (bad[L:] - prev) == 0
    return out


# ---------------------------------------------------------------- made-up worlds (tests and the runner's test switch)
SYN_START = "2019-09-08 00:00"
SYN_END = "2022-07-05 23:00"            # rows after the DEV cut on purpose: the loader must drop them
SYN_KINDS = ("same", "delay", "own", "flow")
FLOW_GAMMA = 10.0                        # the "flow" world: the coins drift by FLOW_GAMMA x sigma x BTC's last 6-hour imbalance
SYN_N_COINS = 29                         # C01 .. C29, plus BTCUSDT and ETHUSDT: 31 names, top30 = ranks 1..30


def _syn_btc(n: int, rng) -> tuple:
    """A made-up BTC: hourly log returns with fat tails (Student t, 4 degrees of freedom, unit variance) and a slowly
    changing volatility (log-volatility AR(1), persistence 0.995 per hour). Returns (r, sigma)."""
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
    """(relative volume, taker imbalance) of a made-up name from its standardised hourly returns z: the volume rises
    with z^2 (a big hour is a busy hour); the hourly imbalance 2 x taker-buy / volume - 1 = 0.3 tanh(z / 1.5) plus a
    persistent flow of its own (AR(1), persistence 0.95, standard deviation 0.05), clipped to [-0.95, 0.95]."""
    n = len(z)
    v = (1.0 + z * z) * np.exp(0.2 * rng.standard_normal(n))
    e = rng.standard_normal(n) * 0.05 * np.sqrt(1.0 - 0.95 ** 2)
    f = np.zeros(n)
    for t in range(1, n):
        f[t] = 0.95 * f[t - 1] + e[t]
    return v, np.clip(0.3 * np.tanh(z / 1.5) + f, -0.95, 0.95)


def oib_k(v: np.ndarray, i: np.ndarray, K: int = 6) -> np.ndarray:
    """The made-up worlds' own K-hour volume-weighted imbalance (rows t - K + 1 .. t; 0 before row K - 1)."""
    num = np.convolve(v * i, np.ones(K))[:len(v)]
    den = np.convolve(v, np.ones(K))[:len(v)]
    out = np.where(den > 0, num / np.where(den > 0, den, 1.0), 0.0)
    out[:K - 1] = 0.0
    return out


def synthetic_returns(kind: str, seed: int, n: int, n_coins: int = SYN_N_COINS + 1, own_kappa: float = 0.35,
                      delay: int = 2, flow_gamma: float = FLOW_GAMMA) -> tuple:
    """(r_btc (n), R (n x n_coins), betas, (BTC's relative volume, BTC's imbalance)) of a made-up world. Column 0 of R
    is ETHUSDT. BTC's volume and taker flow come from flow_of on a separate random stream (so they change none of the
    returns of the first three kinds).
      same : r_i(t) = b_i r_btc(t) + e_i(t)                     (everything inside the hour; nothing delayed)
      delay: r_i(t) = b_i r_btc(t - delay) + e_i(t)              (the coins follow BTC two hours late)
      own  : r_i(t) = b_i r_btc(t) + m(t) + c(t) + e_i(t), m(t) = own_kappa x the mean over the last 6 hours of the
             coins' own common move (1.15 r_btc + m + c), c = the coins' own common shocks (fat tailed, as large as
             BTC's): the coins' OWN past move drives the next hours, whatever caused it.
      flow : r_i(t) = b_i r_btc(t) + flow_gamma x sigma(t) x oib6_btc(t - 1) + e_i(t): the coins follow BTC's
             one-sided taker flow of the last six hours, one hour later.
    e_i: idiosyncratic noise scaled with BTC's volatility."""
    if kind not in SYN_KINDS:
        raise ValueError(f"unknown made-up world {kind!r}")
    rng = np.random.default_rng([20261206, 39, int(seed), SYN_KINDS.index(kind)])
    rb, sig = _syn_btc(n, rng)
    betas = np.r_[1.3, rng.uniform(0.8, 1.5, n_coins - 1)]
    idio = sig[:, None] * 0.8 * rng.standard_normal((n, n_coins))
    vb, ib = flow_of(rb / sig, np.random.default_rng([20261206, 39, int(seed), 77]))
    if kind == "same":
        R = rb[:, None] * betas[None, :] + idio
    elif kind == "flow":
        o = oib_k(vb, ib, 6)
        lagged = np.r_[0.0, o[:-1]]
        R = rb[:, None] * betas[None, :] + (flow_gamma * sig * lagged)[:, None] + idio
    elif kind == "delay":
        lag = np.r_[np.zeros(delay), rb[:-delay]]
        R = lag[:, None] * betas[None, :] + idio
    else:
        common = sig * rng.standard_t(4, n) / np.sqrt(2.0)          # the coins' own common shocks, as large as BTC's
        m = np.zeros(n)
        tot = np.zeros(n)
        for t in range(n):
            lo = max(0, t - 6)
            m[t] = own_kappa * (tot[lo:t].mean() if t > lo else 0.0)
            tot[t] = 1.15 * rb[t] + m[t] + common[t]
        R = rb[:, None] * betas[None, :] + (m + common)[:, None] + idio
    return rb, R, betas, (vb, ib), sig


def synthetic_tables(kind: str = "same", seed: int = 1, start: str = SYN_START, end: str = SYN_END,
                     n_coins: int = SYN_N_COINS, gaps: bool = True, **kw) -> tuple:
    """({(dataset, symbol): frame}, symbols table) of a MADE-UP world in the stored tables' form: klines on a
    complete hourly grid (open = previous close, every stored field, trades 100, constant quote-volume levels so the
    kernel's ranking is BTC, ETH, C01, C02, ...; C29 is ranked 31 and stays outside top30; volume and taker-buy volume
    from flow_of, stage 1b), funding at 00:00, 08:00 and
    16:00 UTC (interval 8 h), mark bars equal to the klines' open/high/low; three outage hours (zero trades) on one
    coin. Generated from numpy only; nothing is read."""
    idx = pd.date_range(T(start), T(end), freq="h").as_unit("ns")
    n = len(idx)
    rb, R, _, (vb, ib), sig = synthetic_returns(kind, seed, n, n_coins + 1, **kw)
    names = [(BTC, rb, 1e10), (ETH, R[:, 0], 5e9)]
    for j in range(n_coins):
        names.append((f"C{j + 1:02d}USDT", R[:, j + 1], 1e9 * 0.95 ** j))
    rng = np.random.default_rng([20261206, 39, int(seed), 99])
    rngf = np.random.default_rng([20261206, 39, int(seed), 98])        # the coins' own volume and taker flow
    tables, sym = {}, {"symbols": {}}
    fh = idx[np.isin(idx.hour, (0, 8, 16))]
    for s, r, qv in names:
        if s == BTC:
            vrel, imb = vb, ib
        else:
            vrel, imb = flow_of(r / sig, rngf)
        close = 100.0 * np.exp(np.cumsum(r))
        opn = np.r_[100.0, close[:-1]]
        hi = np.maximum(opn, close) * (1.0 + 0.002 * np.abs(rng.standard_normal(n)))
        lo = np.minimum(opn, close) * (1.0 - 0.002 * np.abs(rng.standard_normal(n)))
        trades = np.full(n, 100.0)
        if gaps and s == "C05USDT":
            trades[[9000, 15000, 15001]] = 0.0
        vol = 1000.0 * vrel                    # quote volume stays at its level (the kernel's ranking); volume and
        kl = pd.DataFrame({"open": opn, "high": hi, "low": lo, "close": close, "volume": vol,   # taker flow vary
                           "quote_volume": np.where(trades > 0, qv, 0.0), "trades": trades,
                           "taker_buy_volume": vol * (1.0 + imb) / 2.0, "taker_buy_quote_volume": qv / 2.0,
                           "is_gap": False}, index=idx)
        kl.index.name = "open_time"
        fu = pd.DataFrame({"rate": 1e-4 + 5e-5 * rng.standard_normal(len(fh)), "interval_hours": 8.0,
                           "offset_ms": 0.0}, index=fh)
        fu.index.name = "settle_time"
        mk = pd.DataFrame({"open": opn, "high": hi, "low": lo, "close": close, "samples": 3600.0}, index=idx)
        mk.index.name = "open_time"
        tables[("klines", s)] = kl
        tables[("funding", s)] = fu
        tables[("mark_klines", s)] = mk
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
