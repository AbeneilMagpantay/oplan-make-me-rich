"""KP-036, generation 9, round 1, stage 1: SYNTHETIC TESTS (made-up worlds only; no stored table is read).

    .venv\\Scripts\\python.exe -I studies\\kp036\\g9_synthetic_tests.py

A made-up world of about 110 hourly series from 2019-09-08 to 2022-07-05 (rows AFTER the DEV cut included on
purpose), with listings, a rename, a relisting, delistings with padding, funding settlements and constant quote-volume
levels, is served to the study's code through its loader's `reader` argument. Checked:
  T1  the loader: rows after 2022-06-30 23:00 are dropped (non-strict) or refused (strict), 23:00 kept, for klines,
      funding and mark; the store keeps nothing after the cut; no study file names another ceiling, ValHandle, the
      sandbox, the evaluator or the VAL access log.
  T2  no look-ahead: arena A and arena B membership and tradability at row t do not change when every row after t is
      altered (three cuts); the study's truncation test passes for an arena-A rank book and an arena-B stale copy,
      and FAILS for a book that looks one row ahead.
  T3  a rename does not create a listing; a relisting does not restart arena A; a new name is in arena A from its
      168th to its 2159th hour only.
  T4  padding and delisting: weights go to 0 from the first row a name is not tradable (funding stale) and stay 0
      until the next decision; a held position whose bar stops being usable (25th zero-trade bar) is closed by the
      kernel's engine at the frozen last close with the normal cost.
  T5  a known turnover produces the known cost at 30 and at 60 bps, exactly.
  T6  a planted effect is found and a shuffled one is not: cross-sectional momentum in arena B (H4) and a lead of
      BTC and ETH over arena B (H1), each against the same world with its weeks shuffled.
  T7  the books: rank weights dollar-neutral at gross 1, basket weights net 0, the stale copy is a 720-hour lag, the
      corners are 0.8 x and 1.2 x the defaults inside the ranges, the minimum cross-section makes a book flat.
  T8  the runner: the plan-hash check refuses a wrong hash; the budget refuses the 15th evaluation, a repeat, a struck
      hypothesis (H2) and an evaluation out of the registered order (H1, G1, H3, H4, H5); a shared control is
      evaluated once; S4 reads the control at 12.5 bps; the summary closes the corner when fewer than two hypotheses
      clear S0 to S6; the tripwire stops at more than 10%.
  T9  the whole stage-2 path on the made-up world, into temporary files only.
  T10 ruling 1: the factor min(1, k/10) exact at k = 4, 7, 10, 12; the minimums (rank 10; basket 4 in arena A, 10
      elsewhere); an arena-A basket book is k/10 of a full book at 4 to 9 names and flat below 4; a rank book is flat
      below 10.
  T11 G1: a hand-computed case; the kernel's cs_rank; planted steady momentum found and the joint-permutation null not.
  The null of every "shuffled" world permutes all (week, name) cells of the non-BTC/ETH names jointly.
"""
from __future__ import annotations

import json
import re
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for p in (str(ROOT), str(HERE)):
    if p not in sys.path:
        sys.path.insert(0, p)

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from omr import constants as C  # noqa: E402

import g9_eval as EV  # noqa: E402
import g9_panel as G  # noqa: E402
import g9_run as R  # noqa: E402
import g9_signals as SG  # noqa: E402

RAW_START = G.T("2019-09-08 00:00")
RAW_END = G.T("2022-07-05 23:00")
MONDAY0 = G.T("2019-09-09 00:00")
RESULTS = []


def check(name: str, ok: bool, detail="") -> None:
    RESULTS.append((name, bool(ok)))
    print(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f"  ({detail})" if detail else ""))


# ---------------------------------------------------------------- the made-up world
def _names():
    out = [("BTCUSDT", RAW_START, None, 1e10), ("ETHUSDT", RAW_START, None, 5e9)]
    for j in range(70):
        out.append((f"S{j:02d}USDT", RAW_START + pd.Timedelta(days=4 * j), None, 1e9 * 0.95 ** j))
    for j in range(15):
        out.append((f"N{j:02d}USDT", G.T("2020-11-01") + pd.Timedelta(days=2 * j), None, 2e8))
    for j in range(15):
        out.append((f"M{j:02d}USDT", G.T("2021-09-01") + pd.Timedelta(days=2 * j), None, 2e8))
    out.append(("LENDUSDT", G.T("2020-07-01"), G.T("2020-10-15 23:00"), 5e8))
    out.append(("AAVEUSDT", G.T("2020-10-16"), None, 5e8))
    out.append(("RELUSDT", G.T("2020-03-01"), None, 3e8))
    out.append(("DELUSDT", RAW_START, G.T("2021-05-31 23:00"), 4e8))
    out.append(("DEL2USDT", RAW_START, G.T("2021-05-31 23:00"), 3.5e8))
    # stage 1c: seasoned for the month that starts on Tuesday 2021-06-01 (first bar after 2021-01-31, before 2021-03-03)
    # and liquid, so arena B's set changes at a Tuesday month start (where a "day early" membership leak would bite)
    out.append(("TUEUSDT", G.T("2021-02-15"), None, 6e8))
    return out


def weekly_returns(effect: str, n_names: int, n_weeks: int, rng, big_idx=(0, 1)):
    R_ = rng.normal(0.0, 0.08, size=(n_weeks, n_names))
    if effect in ("momentum", "momentum_shuffled"):
        for w in range(1, n_weeks):
            R_[w] = 0.6 * R_[w - 1] + rng.normal(0.0, 0.08, size=n_names)
        R_[:, list(big_idx)] = rng.normal(0.0, 0.05, size=(n_weeks, len(big_idx)))
    if effect in ("steady", "steady_shuffled"):           # persistent weekly drift: continuous multi-week moves
        for w in range(1, n_weeks):
            R_[w] = 0.85 * R_[w - 1] + rng.normal(0.0, 0.04, size=n_names)
        R_[:, list(big_idx)] = rng.normal(0.0, 0.05, size=(n_weeks, len(big_idx)))
    if effect in ("leadlag", "leadlag_shuffled"):
        b = rng.normal(0.0, 0.06, size=n_weeks)
        R_[:, big_idx[0]] = b
        R_[:, big_idx[1]] = b + rng.normal(0.0, 0.01, size=n_weeks)
        lag = np.r_[0.0, b[:-1]]
        for i in range(n_names):
            if i not in big_idx:
                R_[:, i] = 0.8 * lag + 1.0 * b + rng.normal(0.0, 0.03, size=n_weeks)
    if effect.endswith("_shuffled"):
        # The null: every (week, name) cell of the non-BTC/ETH names permuted JOINTLY, so neither the autocorrelation
        # nor a name's own average drift survives (a per-name shuffle keeps each name's mean, which in a persistent
        # world is a level premium that a 28-day window finds: G1 read 5.9 and 7.5 on such a "null").
        cols = [i for i in range(n_names) if i not in big_idx]
        blk = R_[:, cols].ravel()
        R_[:, cols] = blk[rng.permutation(blk.size)].reshape(n_weeks, len(cols))
    return R_


def make_world(effect: str = "none", seed: int = 7, alter_after=None, extra_after=False, cost_world=False):
    """{(dataset, symbol): DataFrame}, symbols table. alter_after: every row after that hour is altered."""
    rng = np.random.default_rng(seed)
    idx = pd.date_range(RAW_START, RAW_END, freq="h").as_unit("ns")
    names = _names() if not cost_world else [("C1USDT", RAW_START, None, 1e9), ("C2USDT", RAW_START, None, 9e8)]
    if extra_after:
        names = names + [("LATEUSDT", G.T(alter_after) + pd.Timedelta(days=2), None, 6e8)]
    week = ((idx - MONDAY0) // pd.Timedelta(days=7)).to_numpy().astype(np.int64) + 1
    nw = int(week.max()) + 2
    Rw = weekly_returns(effect, len(names), nw, rng)
    tables, sym = {}, {"symbols": {}}
    for i, (s, start, last_active, qv) in enumerate(names):
        if cost_world:
            lr = np.zeros(len(idx))
        else:
            lr = Rw[week, i] / 168.0 + rng.normal(0.0, 0.002, size=len(idx))
        close = 100.0 * np.exp(np.cumsum(lr))
        opn = np.r_[close[0], close[:-1]]
        keep = idx >= start
        end_rows = idx <= RAW_END
        trades = np.full(len(idx), 100.0)
        if last_active is not None:                    # padding: frozen price, zero trades, 10 days, then rows end
            pad = idx > last_active
            frozen = close[np.searchsorted(idx, last_active)]
            close = np.where(pad, frozen, close)
            opn = np.where(pad, frozen, opn)
            trades = np.where(pad, 0.0, trades)
            end_rows = idx <= last_active + pd.Timedelta(days=10)
        if s == "RELUSDT":                             # 14 days without an active bar, then active again
            gap = (idx >= G.T("2020-08-01")) & (idx < G.T("2020-08-15"))
            trades = np.where(gap, 0.0, trades)
        rows = keep & end_rows
        hi = np.maximum(opn, close) * 1.001
        lo = np.minimum(opn, close) * 0.999
        q = np.where(trades > 0, qv, 0.0)
        kl = pd.DataFrame({"open": opn, "high": hi, "low": lo, "close": close, "trades": trades, "is_gap": False,
                           "quote_volume": q}, index=idx)[rows]
        st = idx[rows][(idx[rows].hour % 8) == 0]
        fund_stop = last_active if (last_active is not None and s != "DEL2USDT") else RAW_END
        st = st[st <= fund_stop]
        fu = pd.DataFrame({"rate": 0.0 if cost_world else 0.0001, "interval_hours": 8.0}, index=st)
        mk = kl[["open", "high", "low"]].copy()
        if alter_after is not None:
            a = G.T(alter_after)
            m = kl.index > a
            kl.loc[m, "trades"] = 0.0
            kl.loc[m, "quote_volume"] = kl.loc[m, "quote_volume"] * 50.0
            kl.loc[m, ["open", "high", "low", "close"]] = kl.loc[m, ["open", "high", "low", "close"]] * 3.0
            fu = fu[fu.index <= a]
        tables[("klines", s)] = kl
        tables[("funding", s)] = fu
        tables[("mark_klines", s)] = mk
        sym["symbols"][s] = {"class": "crypto_perpetual", "n_months": 1, "until": None}
    return tables, sym


def reader_of(tables):
    def rd(ds, s):
        if (ds, s) not in tables:
            raise FileNotFoundError(f"{ds}/{s}")
        return tables[(ds, s)].copy()
    return rd


def store_of(effect="none", seed=7, **kw):
    tables, sym = make_world(effect, seed, **kw)
    return G.build_store(panel_symbols="all", reader=reader_of(tables), symbols_table=sym, strict=False), tables


# ---------------------------------------------------------------- tests
def t1_loader(store, tables):
    kl = tables[("klines", "BTCUSDT")]
    fu = tables[("funding", "BTCUSDT")]
    rd = reader_of(tables)
    out = G.load_table("klines", "BTCUSDT", reader=rd, strict=False)
    check("T1a klines: last row kept is 2022-06-30 23:00", out.index.max() == G.T("2022-06-30 23:00")
          and (kl.index > G.DEV_CUT).sum() > 0, f"{(kl.index > G.DEV_CUT).sum()} rows after the cut in the source")
    out = G.load_table("funding", "BTCUSDT", reader=rd, strict=False)
    check("T1b funding: rows visible after the cut dropped (2022-07-01 00:00 out, 2022-06-30 16:00 in)",
          out.index.max() == G.T("2022-06-30 16:00") and (fu.index >= G.T("2022-07-01")).sum() > 0)
    out = G.load_table("mark_klines", "BTCUSDT", reader=rd, strict=False)
    check("T1c mark: last row 2022-06-30 23:00", out.index.max() == G.T("2022-06-30 23:00"))
    try:
        G.load_table("klines", "BTCUSDT", reader=rd, strict=True)
        ok = False
    except G.DevCutError:
        ok = True
    check("T1d strict loader refuses rows after the cut", ok)
    mx = max(max(t.index.max() for t in tb.values() if len(t)) for tb in store.raw.values())
    mx2 = max(t.index.max() for t in store.slim.values())
    check("T1e the store holds nothing after the cut", mx <= G.DEV_CUT and mx2 <= G.DEV_CUT,
          f"dropped at the loader {store.dropped}")
    bad = []
    pat = re.compile(r"val_end|\"latest\"|'latest'|ValHandle|omr\.sandbox|omr\.evaluate|val_access|import sandbox|"
                     r"import evaluate")
    for f in sorted(HERE.glob("g9_*.py")):
        if f.name == "g9_synthetic_tests.py":
            continue
        for n, line in enumerate(f.read_text(encoding="ascii").splitlines(), 1):
            code = line.split("#")[0]
            if pat.search(code) and "never" not in line and "no ValHandle" not in line:
                bad.append(f"{f.name}:{n}")
    check("T1f no study file names another ceiling, a ValHandle, the sandbox, the evaluator or the access log",
          not bad, ", ".join(bad[:5]))


def _masks(store, end=None):
    mem = G.membership(store)
    syms = sorted(store.acts)
    pan = G.Panel(store, syms, end=end)
    A = G.arena_a_mask(store, pan.ns, syms)
    B, _ = G.band_member_mask(mem, "arenaB", pan.ns, syms)
    T30, _ = G.band_member_mask(mem, "top30", pan.ns, syms)
    return syms, pan, A, B, T30


def t2_lookahead(store):
    syms, pan, A, B, T30 = _masks(store)
    check("T2 world: arena B exists and arena A reaches 10 names", B.any(axis=1).sum() > 0
          and (A & pan.tradable).sum(axis=1).max() >= 10,
          f"arena B rows {int(B.any(axis=1).sum())}, max arena A names {(A & pan.tradable).sum(axis=1).max()}")
    for cut in ("2020-11-15 10:00", "2021-05-31 23:00", "2022-02-20 23:00"):
        st2, _ = store_of("none", 7, alter_after=cut, extra_after=True)
        s2, p2, A2, B2, T2_ = _masks(st2)
        c = int(pan.grid.get_loc(G.T(cut)))
        ok = True
        for k, s in enumerate(syms):
            if s not in s2:                            # no active bar left in the altered world: listed after the cut
                ok &= not (A[:c + 1, k].any() or B[:c + 1, k].any() or T30[:c + 1, k].any()
                           or pan.tradable[:c + 1, k].any())
                continue
            j = s2.index(s)
            ok &= np.array_equal(A[:c + 1, k], A2[:c + 1, j]) and np.array_equal(B[:c + 1, k], B2[:c + 1, j])
            ok &= np.array_equal(T30[:c + 1, k], T2_[:c + 1, j])
            ok &= np.array_equal(pan.tradable[:c + 1, k], p2.tradable[:c + 1, j])
        late = s2.index("LATEUSDT") if "LATEUSDT" in s2 else None
        ok &= late is None or (not A2[:c + 1, late].any() and not p2.tradable[:c + 1, late].any())
        common = [s for s in syms if s in s2]
        changed = not np.array_equal(pan.tradable[c + 1:, [syms.index(s) for s in common]],
                                     p2.tradable[c + 1:, [s2.index(s) for s in common]])
        check(f"T2a membership and tradability up to {cut} unchanged when every later row is altered", ok and changed,
              "later rows did change" if changed else "later rows did NOT change")
    g = G.grid(store.end)
    cuts = EV.truncation_cuts(g, np.random.default_rng(11))          # 6 fixed, 2 random, every DEV decision row
    check("T2a2 the truncation test's cuts hold every weekly decision row of DEV and the 8 others",
          set(EV.dev_decision_rows(g)) <= set(cuts) and len(EV.dev_decision_rows(g)) == 131 and len(cuts) >= 131 + 5,
          f"{len(cuts)} cuts")
    for run, label in (("G1", "default"), ("H3", "default"), ("H1", "stale")):
        W, syms_b, gb, det = SG.build(store, run, label)

        def rebuild(st, run=run, label=label):
            Wt, s_t, g_t, _ = SG.build(st, run, label, end=st.end)
            return Wt, s_t, g_t
        tt = EV.truncation_test(rebuild, store, W, syms_b, gb, cuts)
        hc = EV.hold_check(det["targets"], det["rows"], det["panel"].tradable, W, det["stale_lag"], 0)
        nz = int((W != 0).any(axis=1).sum())
        check(f"T2b truncation test ({len(cuts)} cuts) and the hold check pass for {run} {label}",
              tt["pass"] and hc["pass"] and nz > 0, f"rows with a position {nz}; hold rows {hc['rows_checked']}")
    orig = SG._logret

    def cheat(close, d, L):
        e = min(d + 1, close.shape[0] - 1)
        with np.errstate(divide="ignore", invalid="ignore"):
            return np.log(close[e] / close[d - L])
    SG._logret = cheat
    try:
        W, syms_b, gb, det = SG.build(store, "H4", "default")

        def rebuild(st):
            Wt, s_t, g_t, _ = SG.build(st, "H4", "default", end=st.end)
            return Wt, s_t, g_t
        c = [int(gb.get_loc(G.T("2021-04-11 23:00")))]
        tt = EV.truncation_test(rebuild, store, W, syms_b, gb, c)
    finally:
        SG._logret = orig
    check("T2c truncation test FAILS for a book that looks one row ahead", not tt["pass"], str(tt["cuts"]))
    t2_planted_leaks(store, cuts)


def t2_planted_leaks(store, cuts):
    """Stage 1c: the independent reader's three planted leaks, each must be caught."""
    orig_lr, orig_mi, orig_hold = SG._logret, G.month_index, SG.hold

    def side_late(close, d, L):                         # H1 takes its side from a bar 24 h after the decision
        e = min(d + 24, close.shape[0] - 1)
        with np.errstate(divide="ignore", invalid="ignore"):
            return np.log(close[e] / close[d - L])

    def month_early(mem, grid_ns):                      # next month's members a day early
        return np.searchsorted(mem.months, np.asarray(grid_ns, dtype=np.int64) + 25 * G.HOUR_NS, side="right") - 1

    def hold_early(targets, rows, tradable):            # a name dropped one row before it stops being tradable
        Tn, K = tradable.shape
        nxt = np.vstack([tradable[1:], tradable[-1:]])
        W = np.zeros((Tn, K))
        for n, d in enumerate(rows):
            e = rows[n + 1] if n + 1 < len(rows) else Tn
            W[d:e] = targets[n][None, :] * np.logical_and.accumulate(tradable[d:e] & nxt[d:e], axis=0)
        return W

    def caught_by_truncation(run):
        W, syms_b, gb, det = SG.build(store, run, "default")

        def rebuild(st):
            Wt, s_t, g_t, _ = SG.build(st, run, "default", end=st.end)
            return Wt, s_t, g_t
        return EV.truncation_test(rebuild, store, W, syms_b, gb, cuts)
    try:
        SG._logret = side_late
        tt = caught_by_truncation("H1")
    finally:
        SG._logret = orig_lr
    n_bad = sum(1 for x in tt["cuts"] if not x["equal"])
    check("T2d planted leak 1 (H1's side from a bar 24 h after the decision) is caught", not tt["pass"],
          f"{n_bad} of {len(tt['cuts'])} cuts differ")
    try:
        G.month_index = month_early
        tt = caught_by_truncation("H1")
    finally:
        G.month_index = orig_mi
    n_bad = sum(1 for x in tt["cuts"] if not x["equal"])
    check("T2e planted leak 2 (next month's members a day early) is caught", not tt["pass"],
          f"{n_bad} of {len(tt['cuts'])} cuts differ: {[x['cut'][:16] for x in tt['cuts'] if not x['equal']][:3]}")
    try:
        SG.hold = hold_early
        W, syms_b, gb, det = SG.build(store, "C-S", "default")
    finally:
        SG.hold = orig_hold
    hc = EV.hold_check(det["targets"], det["rows"], det["panel"].tradable, W, None, 0)
    W0, _, _, det0 = SG.build(store, "C-S", "default")
    hc0 = EV.hold_check(det0["targets"], det0["rows"], det0["panel"].tradable, W0, None, 0)
    check("T2f planted leak 3 (a name dropped one row before it stops being tradable) is caught by the hold check",
          (not hc["pass"]) and hc0["pass"], f"{hc['rows_differing']} rows differ, first {hc['first_differing_row']}; "
          f"honest book passes {hc0['pass']}")


def t3_renames(store):
    syms, pan, A, B, T30 = _masks(store)
    k = {s: i for i, s in enumerate(syms)}
    check("T3a the rename successor AAVEUSDT is never in arena A", not A[:, k["AAVEUSDT"]].any()
          and G.first_bar_a(store, "AAVEUSDT") == G.first_bar_a(store, "LENDUSDT"))
    rel = A[:, k["RELUSDT"]]
    after = pan.grid >= G.T("2020-08-15")
    check("T3b a relisting does not restart arena A", rel[~np.asarray(after)].any() and not rel[np.asarray(after)].any())
    n0 = A[:, k["N00USDT"]]
    rows = np.nonzero(n0)[0]
    first, last = pan.grid[rows[0]], pan.grid[rows[-1]]
    F = pd.Timestamp(G.first_bar_a(store, "N00USDT"), tz="UTC")
    check("T3c a new name is in arena A from hour 168 to hour 2159 after its first active bar",
          first == F + pd.Timedelta(hours=168) and last == F + pd.Timedelta(hours=2159) and len(rows) == 2160 - 168)
    check("T3d arena A, arena B and top30 never share a name at a row", not (A & B).any() and not (A & T30).any()
          and not (B & T30).any())


def t4_delisting(store):
    pan = G.Panel(store, ["BTCUSDT", "DELUSDT", "DEL2USDT", "ETHUSDT"])
    g = pan.grid
    k = pan.col["DELUSDT"]
    us, fr, tr = pan.usable[:, k], pan.fresh[:, k], pan.tradable[:, k]
    p0 = int(g.get_loc(G.T("2021-06-01 00:00")))
    check("T4a padding usable for 24 zero-trade bars, then not", us[p0:p0 + 24].all() and not us[p0 + 24:].any())
    f_end = int(g.get_loc(G.T("2021-06-01 08:00")))
    check("T4b funding fresh until 16 h after the last settlement, then not (no position)", fr[f_end]
          and not fr[f_end + 1:].any())
    rows = G.decision_rows(g)
    d = int(g.get_loc(G.T("2021-05-30 23:00")))
    n = int(np.nonzero(rows == d)[0][0])
    tg = np.zeros((len(rows), 4))
    tg[n, k] = -0.5
    tg[n, pan.col["BTCUSDT"]] = 0.5
    tg[n + 1, pan.col["BTCUSDT"]] = 0.5
    W = SG.hold(tg, rows, pan.tradable)
    z = int(np.argmax(~tr[d:])) + d
    check("T4c the weight is 0 from the first row the name is not tradable, until the next decision",
          (W[d:z, k] == -0.5).all() and (W[z:rows[n + 1], k] == 0).all() and W[rows[n + 1], k] == 0)
    k2 = pan.col["DEL2USDT"]
    check("T4d DEL2USDT (funding kept during padding) stays tradable through its 24 usable padding bars",
          pan.tradable[p0:p0 + 24, k2].all() and not pan.tradable[p0 + 24, k2])
    eng = dict(pan.engine())
    eng["index"] = g
    W2 = np.zeros_like(W)
    W2[:, k2] = 0.5
    s, e = int(g.get_loc(G.T(C.DEV_START))), int(g.get_loc(G.T(C.DEV_END)))
    run = EV.run_engine(W2, eng, s, e, EV.COST_30)
    fr_row = p0 + 24 - s                          # the 25th zero-trade bar: not usable -> forced close
    ev = list(run.ev_idx)
    ok = fr_row in ev and run.gross[fr_row] == 0.0 and np.all(run.gross[fr_row:] == 0.0)
    pre = run.equity[fr_row - 1]
    held = run.gross[fr_row - 1] * pre                   # |h| carried into the forced row (frozen price: no drift)
    c = run.ev_cost[ev.index(fr_row)] if fr_row in ev else None
    ok &= c is not None and abs(c - held * EV.COST_30) < 1e-12 * max(1.0, pre)
    ok &= abs(run.pre[fr_row] + c - pre) < 1e-12 * max(1.0, pre)   # marked at the frozen last close: no price PnL
    check("T4e a held position whose bar stops being usable is closed at the frozen last close with the normal cost",
          bool(ok), f"forced row {g[s + fr_row]}, cost {c}")


def t5_costs():
    tables, sym = make_world("none", 3, cost_world=True)
    st = G.build_store(panel_symbols="all", reader=reader_of(tables), symbols_table=sym, strict=False)
    pan = G.Panel(st, ["C1USDT", "C2USDT"])
    g = pan.grid
    rows = G.decision_rows(g)
    s, e = int(g.get_loc(G.T(C.DEV_START))), int(g.get_loc(G.T(C.DEV_END)))
    use = rows[(rows >= s - 1) & (rows < e)]
    tg = np.zeros((len(rows), 2))
    flips = 0
    for n, d in enumerate(rows):
        if d < s - 1 or d >= e:
            continue
        sgn = 1.0 if (np.nonzero(use == d)[0][0] % 2 == 0) else -1.0
        tg[n] = [0.5 * sgn, -0.5 * sgn]
    W = SG.hold(tg, rows, pan.tradable)
    first = rows[rows >= s - 1][0]
    W[s - 1:first] = 0.0
    nflip = len(use) - 1
    for rate in (EV.COST_30, EV.COST_60):
        r = EV.score(W, pan, rate)
        eq = 1.0
        cost = eq * 1.0 * rate
        eq -= cost
        for _ in range(nflip):
            c = eq * 2.0 * rate
            cost += c
            eq -= c
        check(f"T5 known turnover -> known cost at {rate * 1e4:g} bps", abs(r["costs"] - cost) < 1e-12
              and r["rebalances"] == nflip + 1 and abs(r["turnover"] - (1 + 2 * nflip)) < 1e-9,
              f"costs {r['costs']:.12f} expected {cost:.12f}; rebalances {r['rebalances']}; flips {nflip}")
    flips = nflip
    return flips


def t6_planted():
    out = {}
    for run, eff in (("H4", "momentum"), ("H1", "leadlag")):
        res = {}
        for e in (eff, eff + "_shuffled"):
            st, _ = store_of(e, 21)
            W, syms, g, det = SG.build(st, run, "default")
            rd = EV.reading(W, det["panel"], span_start=R.SPAN_B)
            res[e] = rd["r30"]["dev_sharpe"]
            del st
        out[run] = res
        check(f"T6 planted effect found and shuffled one not ({run}: {eff})", res[eff] >= 3.0
              and res[eff + "_shuffled"] < 2.053,
              f"planted {res[eff]:.3f}, shuffled {res[eff + '_shuffled']:.3f} (floor of arena B 2.053)")
    return out


def t7_books(store):
    x = np.array([3.0, 1.0, 2.0, np.nan, 5.0, 4.0])
    sel = np.array([True, True, True, False, True, False])
    w = SG.rank_weights(x, sel)
    check("T7a rank weights: dollar-neutral, gross 1, long the highest, 0 outside the selection",
          abs(w.sum()) < 1e-15 and abs(np.abs(w).sum() - 1) < 1e-15 and w[4] > 0 and w[1] < 0 and w[3] == 0 and w[5] == 0)
    dt_ = SG.decision_targets(store, "H1", {"L": 168})
    nets = dt_["targets"].sum(axis=1)
    gross = np.abs(dt_["targets"]).sum(axis=1)
    live = gross > 0
    check("T7b basket book (H1): net 0 and gross 1 at every live decision", live.any()
          and np.all(np.abs(nets[live]) < 1e-12) and np.all(np.abs(gross[live] - 1) < 1e-12), f"live {int(live.sum())}")
    dt5 = SG.decision_targets(store, "H5", {"h": 1.2})
    g5 = np.abs(dt5["targets"]).sum(axis=1)
    lv = g5 > 0
    f5 = np.minimum(1.0, dt5["cs"] / 10.0)
    check("T7c H5 at h = 1.2: gross scaled to 1 by the kernel's weight rule, then x min(1, k/10); net +0.09 x the factor",
          lv.any() and np.allclose(g5[lv], f5[lv], atol=1e-12)
          and np.allclose(dt5["targets"].sum(axis=1)[lv], 0.1 / 1.1 * f5[lv], atol=1e-9))
    cs = dt_["cs"]
    flat = np.array([r == "cross_section" for r in dt_["flat_reason"]])
    check("T7d a decision with fewer than 10 names is flat", np.all(gross[cs < 10] == 0) and flat[cs < 10].all())
    W, syms, g, det = SG.build(store, "H2", "default")
    Ws, _, _, _ = SG.build(store, "H2", "stale")
    tr = det["panel"].tradable
    lag = np.zeros_like(W)
    lag[720:] = W[:-720]
    check("T7e the stale copy is W[t - 720 h], 0 where not tradable", np.array_equal(Ws, np.where(tr, lag, 0.0))
          and (Ws != 0).any())
    want = {"H1": ({"L": 134}, {"L": 202}), "H2": ({"L": 134}, {"L": 202}), "H3": ({"L": 134}, {"L": 202}),
            "H4": ({"L": 134}, {"L": 202}), "H5": ({"h": 0.8}, {"h": 1.2}), "G1": ({"L": 22}, {"L": 34})}
    ok = all(SG.params_for(h, "corner08") == want[h][0] and SG.params_for(h, "corner12") == want[h][1] for h in SG.HYPS)
    check("T7f corners: L 134 / 202 h, h 0.8 / 1.2, G1's L 22 / 34 days, inside the declared ranges", ok)
    pan = det["panel"]
    rows = G.decision_rows(pan.grid)
    seg_ok = True
    for n in range(len(rows) - 1):
        a, b = rows[n], rows[n + 1]
        blk = W[a:b]
        nz = blk != 0
        if not nz.any():
            continue
        changed = np.any((blk[1:] != blk[:-1]) & (blk[1:] != 0))
        seg_ok &= not changed
    check("T7g within a week a weight only stays or drops to 0", bool(seg_ok))


def t8_runner():
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / "PLAN.md"
        p.write_text("plan text\n", encoding="ascii", newline="\n")
        h = R.plan_sha256(p)
        try:
            R.plan_check("0" * 64, p)
            ok = False
        except R.Refused:
            ok = True
        check("T8a the plan-hash check refuses a wrong hash and accepts the right one", ok and R.plan_check(h, p) == h)

        def refused(fn, *a):
            try:
                fn(*a)
                return False
            except R.Refused:
                return True
        import hashlib as _h
        lines = [f"{n} {_h.sha256((HERE / n).read_bytes()).hexdigest()}" for n in R.GATED_FILES]
        p.write_text("## 12. The coordinator's rulings\n\n" + R.PLACEHOLDER + "\n\n" + "\n".join(lines) + "\n",
                     encoding="ascii", newline="\n")
        check("T8k (FIX 2a) refused while section 12 holds its placeholder", refused(R.plan_gate, R.plan_sha256(p), p))
        p.write_text("## 12. The coordinator's rulings\n\nRULINGS\n" + "\n".join(lines) + "\n", encoding="ascii",
                     newline="\n")
        ok_gate = R.plan_gate(R.plan_sha256(p), p) == R.plan_sha256(p)
        bad = lines[:]
        bad[1] = bad[1][:-1] + ("0" if bad[1][-1] != "0" else "1")
        p.write_text("## 12.\n\nRULINGS\n" + "\n".join(bad) + "\n", encoding="ascii", newline="\n")
        r1 = refused(R.plan_gate, R.plan_sha256(p), p)
        p.write_text("## 12.\n\nRULINGS\n" + "\n".join(lines[:3]) + "\n", encoding="ascii", newline="\n")
        r2 = refused(R.plan_gate, R.plan_sha256(p), p)
        check("T8l (FIX 2b) accepted when the plan lists all four files' sha256; refused for a changed or missing one",
              ok_gate and r1 and r2)
        lg = Path(td) / "log.jsonl"
        ph = "a" * 64
        for i in range(3):
            R.append(lg, {"run": "H1", "label": f"x{i}"}, plan_h=ph)
        n3 = R.verify_chain(lg, ph)
        first = json.loads(lg.read_text(encoding="ascii").splitlines()[0])["prev_sha256"]
        good = lg.read_text(encoding="ascii")
        ls = good.splitlines()
        ls[1] = ls[1].replace('"x1"', '"x9"')
        lg.write_text("\n".join(ls) + "\n", encoding="ascii", newline="\n")
        t_edit = refused(R.verify_chain, lg, ph)
        lg.write_text("\n".join(good.splitlines()[1:]) + "\n", encoding="ascii", newline="\n")
        t_drop = refused(R.verify_chain, lg, ph)
        lg.write_text(good, encoding="ascii", newline="\n")
        R.append(lg, {"run": "H1", "label": "unchained"})
        t_unch = refused(R.verify_chain, lg, ph)
        lg.write_text(good, encoding="ascii", newline="\n")
        t_plan = refused(R.verify_chain, lg, "b" * 64)
        check("T8m (FIX 2c) the run log is chained (first row holds the plan's sha256); an edited, dropped or unchained "
              "row, or another plan, is refused", n3 == 3 and first == ph and t_edit and t_drop and t_unch and t_plan)

    def d(run, sharpe, passed):
        return {"run": run, "label": "default", "status": "ok", "readings": {"r30": {"dev_sharpe": sharpe}},
                "screen": {"pass": passed}}

    def ref(rows, run, label):
        try:
            R.budget_check(rows, run, label)
            return False
        except R.Refused:
            return True
    rows = []
    check("T8b the first evaluation must be H1's default; G1 comes second; H2 is refused (struck)",
          R.next_expected(rows) == ("H1", "default") and ref(rows, "G1", "default") and ref(rows, "H2", "default")
          and R.DEFAULTS == ["H1", "G1", "H3", "H4", "H5"] and R.STRUCK == ("H2",))
    rows.append(d("H1", 2.5, True))
    check("T8b2 after H1's default the next is G1's default", R.next_expected(rows) == ("G1", "default"))
    rows += [d("G1", 1.0, True), d("H3", 1.0, True), d("H4", -0.3, False), d("H5", 0.2, False)]
    check("T8c after the defaults the next is H1's control", R.next_expected(rows) == ("C-L", "default")
          and ref(rows, "H1", "stale") and ref(rows, "C-G1", "default") and ref(rows, "H2", "default"))
    rows.append({"run": "C-L", "label": "default", "status": "ok",
                 "readings": {"span_A": {"r12.5": {"dev_sharpe": 0.2}}, "span_B": {"r12.5": {"dev_sharpe": 0.5}}}})
    check("T8d H1 beat its control by 1.0 (at 12.5 bps): next is its stale copy", R.next_expected(rows) == ("H1", "stale")
          and R.S4_CONTROL_RATE == "r12.5")
    rows.append({"run": "H1", "label": "stale", "status": "ok", "readings": {"r30": {"dev_sharpe": 0.5}}})
    rows.append({"run": "H1", "label": "corner08", "status": "ok", "readings": {"r30": {"dev_sharpe": 1.0}}})
    check("T8e then the 1.2 corner", R.next_expected(rows) == ("H1", "corner12"))
    rows.append({"run": "H1", "label": "corner12", "status": "ok", "readings": {"r30": {"dev_sharpe": 0.4}}})
    check("T8e2 then G1's own control", R.next_expected(rows) == ("C-G1", "default"))
    rows.append({"run": "C-G1", "label": "default", "status": "ok",
                 "readings": {"span_A": {"r12.5": {"dev_sharpe": 0.3}}, "span_B": {"r12.5": {"dev_sharpe": 0.1}}}})
    check("T8f G1 fails S4 (0.9 < 1.0); the shared control C-L is not run again; H3 fails S4 on it (0.8); complete",
          R.next_expected(rows) is None and ref(rows, "C-L", "default") and ref(rows, "H3", "stale")
          and ref(rows, "G1", "stale"))
    sm = R.summary(rows)
    check("T8g summary: one hypothesis cleared S0 to S6, so the corner is closed for good",
          sm["cleared_S0_S6"] == ["H1"] and sm["corner_closed_for_good"])
    full = [dict(d("H1", 0.0, False), label=f"x{i}") for i in range(R.CAP)]
    check("T8h the 15th evaluation is refused", ref(full, "H1", "default"))
    with tempfile.TemporaryDirectory() as td:
        cp = Path(td) / "cov.json"
        cp.write_text(json.dumps({"stop": True}), encoding="ascii")
        try:
            R.coverage_gate(cp)
            ok = False
        except R.Refused:
            ok = True
        try:
            R.coverage_gate(Path(td) / "missing.json")
            ok2 = False
        except R.Refused:
            ok2 = True
        check("T8i evaluations are refused without a coverage file and when it says stop", ok and ok2)


def t8_tripwire(store):
    cov = {r: SG.coverage(store, r, R.span_of(r)) for r in R.DEFAULTS}
    stop = any(v["share"] > R.TRIPWIRE for v in cov.values())
    check("T8j the tripwire: arena A basket books in the made-up world (4 names only in two bursts) stop the study",
          stop and cov["H3"]["share"] > 0.10 and cov["H3"]["min_cs"] == 4 and cov["G1"]["min_cs"] == 10,
          ", ".join(f"{k} {v['share']:.3f}" for k, v in cov.items()))


def t10_minimums(store):
    K = 16
    jb, je = 14, 15
    ok = True
    det = []
    for k in (4, 7, 10, 12):
        sel = np.zeros(K, dtype=bool)
        sel[:k] = True
        f = min(1.0, k / 10.0)
        for kind in ("catchup", "short"):
            w = SG.basket_weights(K, sel, jb, je, kind, s=1.0, h=1.0)
            arena_w = 0.5 / k * f
            ok &= abs(np.abs(w).sum() - f) < 1e-12 and np.allclose(np.abs(w[:k]), arena_w, rtol=0, atol=1e-15)
            ok &= np.allclose(np.abs(w[[jb, je]]), 0.25 * f, rtol=0, atol=1e-15) and abs(w.sum()) < 1e-12
            ok &= np.abs(w[:k]).max() <= 0.05 + 1e-15
        det.append(f"k {k}: gross {f:g}")
    check("T10a the factor min(1, k/10): exact gross, legs and the cap of a basket of ten at k = 4, 7, 10, 12", bool(ok),
          "; ".join(det))
    check("T10b minimums: rank books 10 in every arena, basket books 4 in arena A and 10 elsewhere",
          SG.min_cs("A", "momentum") == 10 and SG.min_cs("B", "frog") == 10 and SG.min_cs("A", "catchup") == 4
          and SG.min_cs("A", "short") == 4 and SG.min_cs("B", "catchup") == 10 and SG.min_cs("T30X", "short") == 10
          and SG.min_cs("T30", "frog") == 10)
    d3 = SG.decision_targets(store, "H5", {"h": 1.0})
    d2 = SG.decision_targets(store, "H2", {"L": 168})
    g3 = np.abs(d3["targets"]).sum(axis=1)
    cs3 = d3["cs"]
    live = np.array([r is None for r in d3["flat_reason"]])
    mid = live & (cs3 >= 4) & (cs3 < 10)
    ok = mid.any() and np.allclose(g3[mid], cs3[mid] / 10.0, rtol=0, atol=1e-12)
    ok &= np.all(g3[cs3 < 4] == 0) and np.allclose(g3[live & (cs3 >= 10)], 1.0, atol=1e-12)
    check("T10c on the made-up world: an arena-A basket book (H5) is k/10 of a full book at 4 to 9 names, flat below 4",
          bool(ok), f"decisions with 4 to 9 names {int(mid.sum())}, below 4 {int((cs3 < 4).sum())}")
    g2 = np.abs(d2["targets"]).sum(axis=1)
    check("T10d an arena-A rank book (H2's code) is flat whenever fewer than 10 names", np.all(g2[d2["cs"] < 10] == 0)
          and (d2["cs"] < 10).any() and ((d2["cs"] >= 4) & (d2["cs"] < 10)).any())


def t11_frog(store):
    close = np.array([[100.0, 100.0, 100.0], [101.0, 99.0, 110.0], [102.0, 98.0, 101.0]])
    rows = np.zeros((49, 3))
    rows[0], rows[24], rows[48] = close
    w = SG.frog_weights(rows, 48, np.array([True, True, True]), 2)
    check("T11a G1 by hand: continuous winner long, continuous loser short, a jumpy mover 0 (L = 2, three names)",
          np.allclose(w, [0.5, -0.5, 0.0], rtol=0, atol=1e-15), str(w))
    rk = SG.kernel_cs_rank(np.array([3.0, 1.0, 2.0, 2.0]))
    check("T11b the kernel's cs_rank: average ranks mapped onto [-1, 1]", np.allclose(rk, [1.0, -1.0, 0.0, 0.0]))
    res = {}
    for e in ("steady", "steady_shuffled"):
        st, _ = store_of(e, 31)
        W, syms, g, det = SG.build(st, "G1", "default")
        res[e] = EV.reading(W, det["panel"], span_start=R.SPAN_B)["r30"]["dev_sharpe"]
        del st
    check("T11c planted steady momentum found by G1, shuffled not", res["steady"] >= 3.0
          and res["steady_shuffled"] < 2.053,
          f"planted {res['steady']:.3f}, shuffled {res['steady_shuffled']:.3f} (floor of arena B 2.053)")


def t9_stage2_path(store):
    """The whole stage-2 path on the made-up world, into temporary files only (never studies/kp036's run log)."""
    g = G.grid(store.end)
    cuts = [int(g.get_loc(G.T("2021-04-11 23:00"))), int(g.get_loc(G.T("2021-08-18 13:00")))]
    row = R.evaluate(store, "H1", "default", seed=5, cuts=cuts)
    rd = row.get("readings", {})
    ok = (row["status"] == "ok" and row["truncation"]["pass"] and set(rd) == {"r30", "r60"}
          and "screen" in row and set(row["screen"]["items"]) == {"S0", "S1", "S2", "S3"}
          and rd["r60"]["costs"] > rd["r30"]["costs"] > 0 and row["screen"]["items"]["S2"]["floor"] == 2.053)
    check("T9a the stage-2 evaluation of a hypothesis: truncation test, both readings, S0 to S3 with B's floor", ok,
          f"status {row['status']}, items {list(row.get('screen', {}).get('items', {}))}")
    row = R.evaluate(store, "C-L", "default", seed=5, cuts=cuts[:1])
    rd = row.get("readings", {})
    check("T9b the stage-2 evaluation of a control: both spans at 30, 60 and 12.5 bps, no screen of its own",
          row["status"] == "ok" and set(rd) == {"span_A", "span_B"} and set(rd["span_A"]) == {"r30", "r60", "r12.5"}
          and "screen" not in row)
    with tempfile.TemporaryDirectory() as td:
        out = R.do_coverage(store, out=Path(td) / "cov.json")
        before = (Path(td) / "cov.json").read_bytes()
        try:
            R.do_coverage(store, out=Path(td) / "cov.json")
            again = False
        except R.Refused:
            again = True
        check("T9c --coverage writes the counts and sets stop when a default exceeds 10%", out["stop"]
              and (Path(td) / "cov.json").exists())
        check("T9e (FIX 2d) --coverage refuses to overwrite its file", again
              and (Path(td) / "cov.json").read_bytes() == before)
    check("T9f the evaluation row holds the hold check and the truncation test's time", "hold_check" in row
          and row["hold_check"]["pass"] and "seconds" in row["truncation"])
    try:
        R.main(["--plan-sha256", "0" * 64, "--coverage"])
        ok = False
    except R.Refused:
        ok = True
    check("T9d the entry point refuses a wrong plan hash before anything is loaded", ok)


def main() -> int:
    m = EV.memory_kb()
    print(f"memory: physical {m['phys_kb']} KB, commit {m['commit_kb']} KB")
    if not EV.memory_ok(m, light=True):
        print("STOP: under the light-step memory floor")
        return 2
    t0 = time.time()
    store, tables = store_of("none", 7)
    t1_loader(store, tables)
    t3_renames(store)
    t7_books(store)
    t4_delisting(store)
    t2_lookahead(store)
    t8_tripwire(store)
    t5_costs()
    t8_runner()
    t10_minimums(store)
    t9_stage2_path(store)
    t6_planted()
    t11_frog(store)
    n_ok = sum(1 for _, ok in RESULTS if ok)
    print(f"{n_ok} of {len(RESULTS)} checks pass ({time.time() - t0:.0f} s)")
    return 0 if n_ok == len(RESULTS) else 1


if __name__ == "__main__":
    sys.exit(main())
