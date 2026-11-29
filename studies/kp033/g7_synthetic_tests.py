"""KP-033, generation 7, round 1, stage 1: SYNTHETIC tests of the data rules, the margin and the look-ahead guards.
No request to any service, no real venue series, no real kernel data: made-up series only.

    .venv\\Scripts\\python.exe -I studies\\kp033\\g7_synthetic_tests.py

Synthetic core frames for BTCUSDT and ETHUSDT (KP-029's synthetic hourly generator, reused read-only, assembled by the
kernel's own omr.datasets.assemble_frame and liquidation_ratios) and made-up venue closes derived from them; scored by
the study's real path (g7_venues, g7_fields, g7_eval, g7_run, the registered programs) and the kernel's interpreter,
stage 1 and core engine. Each check prints PASS or FAIL; the exit code is the number of failures.

  1 fetch plan   234 Upbit and 48 Deribit requests, no window ending after 2022-06-30 23:00 UTC can be built, the
                 client refuses another endpoint and a late window BEFORE any network call, no folder is made
  2 parsing      Upbit stamps at the candle's start, Deribit at the tick (the open); off-hour and duplicate bars
                 refused; bars after the ceiling dropped and counted; a bad close is a missing hour
  3 alignment    a venue series that encodes its own hour: row t reads venue hour t - 1 exactly (the margin), as of at
                 most 6 hours back when hours are missing, unknown from the 7th, never zero
  4 won rate     Upbit prices multiplied by a made-up, moving won-dollar rate: the slots and the weights are unchanged
  5 the margin   with the kernel's engine (costs and funding off): a venue that leads Binance's ETH/BTC by ONE hour
                 earns nothing, by TWO hours it earns; with a deliberate one-row look-ahead the one-hour lead earns
  6 truncation   the study's truncation test passes on the honest path (H1, its control, its stale copy) and FAILS
                 on a deliberate one-row look-ahead
  7 future rows  changing every kernel row and venue bar after a cut never changes a weight, raw value or known flag
                 at or before it, while later rows change
  8 pair         the target weights of ETH and BTC sum to zero on every row (the held net exposure drifts between
                 rebalances only: avg net under 0.001 in the pipeline run)
  9 missing hour a venue outage of 7 hours inside one day takes exactly n = 28 daily decisions out (the norm's
                 window); one missing hour (as of) takes none; the tripwire counts them and stops above 10%
 10 control      the control's slots are known only where H1's are; its reference reads Binance rows before the row only;
                 control B (stage 1b, ruling C4) the same, and a missing index bar makes it unknown, never filled
 11 pipeline     stage 1, truncation test, readings, the screen and one logged row with file hashes; the budget refuses
                 a re-run, a control before H1 met S0 to S3, the 15th evaluation, and enforces control A, then B
 12 harness      (ruling C7) the generation-6 program of the harness reads neither slot: identical weights and readings
                 with the slots replaced; the gate refuses without a passed harness on the venue slots
"""
from __future__ import annotations

import json
import sys
import tempfile
import traceback
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
KP029 = ROOT / "studies" / "kp029"
for p in (str(ROOT), str(HERE), str(KP029)):
    if p not in sys.path:
        sys.path.insert(0, p)

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from omr import constants as C  # noqa: E402
from omr import datasets as D  # noqa: E402
from omr import lang as L  # noqa: E402
from omr import pipeline as PL  # noqa: E402

import g7_eval as EV  # noqa: E402
import g7_fetch as FE  # noqa: E402
import g7_fields as F  # noqa: E402
import g7_run as RS  # noqa: E402
import g7_venues as V  # noqa: E402
import synthetic_tests as S29  # noqa: E402   (KP-029's synthetic hourly generator, reused read-only)

PROGS = HERE / "programs"
H1, CTL, STALE = "kp033_h1_venue_gap", "kp033_h1_venue_gap_ctl", "kp033_h1_venue_gap_stale"
CTLX = "kp033_h1_venue_gap_ctlx"
END = C.DEV_END
RESULTS = []
HOUR = pd.Timedelta(hours=1)


def check(name, cond, detail=""):
    RESULTS.append((name, bool(cond), detail))
    print(f"{'PASS' if cond else 'FAIL'}  {name}  {detail}")


def T(s):
    return pd.Timestamp(s, tz="UTC")


# ---------------------------------------------------------------- synthetic data
def kernel_world(seed=5, perturb_after=None):
    """Synthetic core frames and liquidation ratios, assembled by the kernel's own functions."""
    frames, liq = {}, {}
    for i, (s, p0) in enumerate(((C.CORE[0], 9000.0), (C.CORE[1], 200.0))):
        raw = S29.synth_perp("2019-08-01 00:00", END, seed * 10 + i, p0, 30.0)
        if perturb_after is not None:
            kl = raw["klines"].copy()
            m = kl.index > T(perturb_after)
            prng = np.random.default_rng(seed * 7 + i)
            f = np.exp(np.cumsum(0.03 * prng.standard_normal(int(m.sum()))))
            for col in ("open", "high", "low", "close"):
                kl.loc[m, col] = kl.loc[m, col].to_numpy() * f
            raw["klines"] = kl
        frames[s] = D.assemble_frame(raw, D.PROGRAM_EXTRA)
        liq[s] = D.liquidation_ratios(raw["klines"], raw["mark_klines"])
    return frames, liq


def venue_tables(frames, seed=9, fx=True, lead=0, drop=(), perturb_after=None):
    """Made-up venue closes from the synthetic Binance closes: Upbit in won (a moving made-up rate x a small coin
    premium), Deribit in dollars (a small noise). lead: the venue's ratio equals Binance's ratio `lead` hours LATER
    (a venue that leads Binance). drop: hours removed from every venue table."""
    rng = np.random.default_rng(seed)
    out = {}
    idx = frames[C.CORE[0]].index
    n = len(idx)
    zfx = rng.standard_normal(n)                      # drawn in every case, so fx=False changes nothing else
    rate = 1200.0 * np.exp(np.cumsum(0.001 * zfx)) if fx else np.ones(n)
    for coin, sym in (("BTC", C.CORE[0]), ("ETH", C.CORE[1])):
        c = frames[sym]["close"].to_numpy(dtype=np.float64)
        if lead:
            c = np.r_[c[lead:], np.full(lead, np.nan)]
            prem_u = np.ones(n)
            prem_d = np.ones(n)
        else:
            prem_u = 1.0 + 0.002 * rng.standard_normal(n)
            prem_d = 1.0 + 0.0005 * rng.standard_normal(n)
        cu = c * rate * prem_u
        cd = c * prem_d
        if perturb_after is not None:
            m = idx > T(perturb_after)
            prng = np.random.default_rng(seed + 3)
            cu = np.where(m, cu * prng.uniform(0.95, 1.05, n), cu)
            cd = np.where(m, cd * prng.uniform(0.95, 1.05, n), cd)
        for venue, mkt, v in (("upbit", f"KRW-{coin}", cu), ("deribit", f"{coin}-PERPETUAL", cd)):
            df = pd.DataFrame({"close": v}, index=idx)
            df = df.drop([h for h in drop if h in df.index])
            out[(venue, mkt)] = df[np.isfinite(df["close"].to_numpy())]
    return V.DictVenue(out)


def program(stem):
    return L.parse_file(PROGS / f"{stem}.omr")


def unit_of(prog, frames, venues, which, params=None, shift_rows=0):
    sf = F.study_frames(frames, venues, which, shift_rows=shift_rows)
    grid = PL.core_grid(sf, C.CORE)
    W, raw, kn = PL.unit_full(prog, params or L.default_params(prog), sf, C.CORE, sf[C.BTC], grid)
    return {"grid": grid, "W": W, "raw": raw, "known": kn, "frames": sf}


# ---------------------------------------------------------------- tests
def t1_fetch_plan():
    up, de = FE.upbit_items(), FE.deribit_items()
    ok = len(up) == 234 and len(de) == 48 and all(w <= FE.END_EXCL - HOUR.to_pytimedelta() for *_, w in up + de)
    ok &= up[0][3].endswith("count=200") and "to=2022-07-01T00%3A00%3A00Z" in up[0][3]
    hours_up = sum(int(x[2].split("_n")[1]) for x in up) // 2
    ok &= hours_up == 23352
    refused = 0
    for bad in (lambda: FE._upbit("KRW-BTC", FE.END_EXCL + HOUR.to_pytimedelta(), 200),
                lambda: FE._deribit("BTC-PERPETUAL", FE.START, FE.END_EXCL)):
        try:
            bad()
        except V.CeilingError:
            refused += 1
    import g7_client as G
    for url, wend in (("https://api.upbit.com/v1/candles/days?market=KRW-BTC", 0),
                      ("https://www.deribit.com/api/v2/public/get_tradingview_chart_data?x=1", G.S.DEV_END_MS + 1)):
        try:
            G.get(url, "test", wend)
        except SystemExit:
            refused += 1
    built = (ROOT / "_build" / "kp033").exists()
    check("1 fetch plan: 234 Upbit and 48 Deribit requests over 23,352 hours; no window after 2022-06-30 23:00 can be "
          "built; the client refuses another endpoint and a late window before any network call",
          ok and refused == 4 and G.CAPS == {"upbit": 250, "deribit": 56}, f"refused {refused}; build folder exists "
          f"{built} (made only by --go)")


def t2_parsing():
    rows = [{"market": "KRW-BTC", "candle_date_time_utc": "2022-06-30T23:00:00", "opening_price": 1.0, "high_price": 1.0,
             "low_price": 1.0, "trade_price": 2.0, "timestamp": 1, "candle_acc_trade_price": 5.0,
             "candle_acc_trade_volume": 3.0},
            {"market": "KRW-BTC", "candle_date_time_utc": "2022-07-01T00:00:00", "opening_price": 1.0, "high_price": 1.0,
             "low_price": 1.0, "trade_price": 2.0, "timestamp": 1, "candle_acc_trade_price": 5.0,
             "candle_acc_trade_volume": 3.0}]
    df, after, before = V.parse_upbit(json.dumps(rows).encode("ascii"), "KRW-BTC")
    ok_u = len(df) == 1 and df.index[0] == T("2022-06-30 23:00") and after == 1 and float(df["close"].iloc[0]) == 2.0
    bad = 0
    for r in ({"candle_date_time_utc": "2021-01-01T00:30:00"}, ):
        try:
            V.parse_upbit(json.dumps([dict(rows[0], **r)]).encode("ascii"), "KRW-BTC")
        except ValueError:
            bad += 1
    try:
        V.parse_upbit(json.dumps([rows[0], rows[0]]).encode("ascii"), "KRW-BTC")
    except ValueError:
        bad += 1
    t0 = int(T("2021-03-01 00:00").value // 1_000_000)
    body = {"result": {"status": "ok", "ticks": [t0, t0 + 3_600_000], "open": [1, 2], "high": [1, 2], "low": [1, 2],
                       "close": [1, 0], "volume": [1, 1], "cost": [1, 1]}}
    dd, a2, b2 = V.parse_deribit(json.dumps(body).encode("ascii"))
    cl, nbad = V.clean(dd)
    ok_d = len(dd) == 2 and dd.index[0] == T("2021-03-01 00:00") and len(cl) == 1 and nbad == 1
    try:
        body["result"]["close"] = [1]
        V.parse_deribit(json.dumps(body).encode("ascii"))
    except ValueError:
        bad += 1
    check("2 parsing: Upbit at the candle's start, Deribit at the tick (open); off-hour, duplicate and ragged bodies "
          "refused; bars after 2022-06-30 23:00 dropped and counted; a non-positive close is a missing hour",
          ok_u and ok_d and bad == 3)


def _encoded_world(drop=()):
    """Binance closes constant (ETH 2, BTC 1); each venue's ETH close encodes its own hour: ratio = 2 exp(e x k)."""
    idx = pd.date_range(T("2019-11-01 00:00"), T("2020-03-01 00:00"), freq="h").as_unit("ns")
    k = (idx.asi8 - idx.asi8[0]) // F.HOUR_NS
    eps = 1e-6
    frames = {C.CORE[0]: pd.DataFrame({"close": np.ones(len(idx))}, index=idx),
              C.CORE[1]: pd.DataFrame({"close": np.full(len(idx), 2.0)}, index=idx)}
    tabs = {}
    for venue, me, mb in F.VENUES:
        e = pd.DataFrame({"close": 2.0 * np.exp(eps * k)}, index=idx)
        b = pd.DataFrame({"close": np.ones(len(idx))}, index=idx)
        tabs[(venue, me)] = e.drop([h for h in drop if h in e.index])
        tabs[(venue, mb)] = b
    return frames, V.DictVenue(tabs), idx, eps


def t3_alignment():
    frames, venues, idx, eps = _encoded_world()
    d = F.detail(frames, venues)
    k = (d["index"].asi8 - idx.asi8[0]) // F.HOUR_NS
    with np.errstate(invalid="ignore", divide="ignore"):
        hp = np.round(np.log(d["agg"] / d["ref"]) / eps)
    ok = np.isnan(hp[0]) and bool(np.all(hp[1:] == k[1:] - 1))
    gap = [T("2020-01-10 05:00") + j * HOUR for j in range(3)]            # 3 hours missing: as of
    out = [T("2020-02-01 00:00") + j * HOUR for j in range(10)]           # 10 hours missing: unknown from the 7th
    frames, venues, idx, eps = _encoded_world(drop=gap + out)
    d = F.detail(frames, venues)
    ser = pd.Series(np.round(np.log(d["agg"] / d["ref"]) / eps), index=d["index"])
    kk = pd.Series((d["index"].asi8 - idx.asi8[0]) // F.HOUR_NS, index=d["index"])
    t = T("2020-01-10 07:00")                     # row t reads hour t - 1 = 06:00 (missing) -> as of 04:00
    ok_a = ser[t] == kk[T("2020-01-10 04:00")] and ser[T("2020-01-10 09:00")] == kk[T("2020-01-10 08:00")]
    # outage 2020-02-01 00:00 .. 09:00: row t reads hour t - 1; last bar 2020-01-31 23:00; unknown when t-1-23:00 > 6 h
    r6 = T("2020-02-01 06:00")                    # t - 1 = 05:00, age 6 -> known
    r7 = T("2020-02-01 07:00")                    # age 7 -> unknown
    ok_b = (ser[r6] == kk[T("2020-01-31 23:00")] and np.isnan(ser[r7]) and np.isnan(ser[T("2020-02-01 10:00")])
            and ser[T("2020-02-01 11:00")] == kk[T("2020-02-01 10:00")])
    zero = bool(np.nanmin(np.abs(d["agg"][np.isfinite(d["agg"])])) > 0)
    check("3a alignment: kernel row t reads venue hour t - 1 exactly (venue bar h first trades at the open of h + 2)", ok)
    check("3b missing venue hours: as of at most 6 hours back (like with like, Binance at the same hour); unknown from "
          "the 7th hour; never zero", ok_a and ok_b and zero)


def t4_won_rate(frames):
    a = venue_tables(frames, fx=True)
    b = venue_tables(frames, fx=False)
    da, db = F.detail(frames, a), F.detail(frames, b)
    m = np.isfinite(da["agg"]) & np.isfinite(db["agg"])
    rel = np.nanmax(np.abs(da["agg"][m] / db["agg"][m] - 1.0))
    prog = program(H1)
    ua, ub = unit_of(prog, frames, a, "hypothesis"), unit_of(prog, frames, b, "hypothesis")
    dw = float(np.nanmax(np.abs(ua["W"] - ub["W"])))
    check("4 won rate: a moving made-up won-dollar rate on Upbit's prices leaves the slots (relative 1e-12) and the "
          "weights (1e-9) unchanged: the rate cancels in the ETH/BTC ratio", rel < 1e-12 and dw < 1e-9 and
          np.array_equal(ua["known"], ub["known"]), f"max relative slot change {rel:.2e}, max weight change {dw:.2e}")


HOURLY = '''name = "g7test_hourly_gap"
family = "relative"
kind = "single"
hypothesis = "synthetic test program of the margin: follow the hourly venue gap; never a hypothesis."
k = param(0.001, 0.0005, 0.002)
g = log(volume / taker_buy_volume)
signal = g / k
'''


def t5_margin(frames, liq):
    prog = L.parse(HOURLY, "g7test_hourly_gap")
    out = {}
    for name, lead, shift in (("lead 1 h", 1, 0), ("lead 2 h", 2, 0), ("lead 1 h, look-ahead", 1, 1)):
        ven = venue_tables(frames, fx=True, lead=lead)
        u = unit_of(prog, frames, ven, "hypothesis", shift_rows=shift)
        mk = PL.Market(u["frames"], liq, u["grid"], C.CORE)
        s, e = mk.pos(C.DEV_START), mk.pos(C.DEV_END)
        run = mk.run(u["W"], s, e, cost_mult=0.0, pay=0.0, recv=0.0)
        out[name] = EV._f(PL.dev_sharpe_of(run))
    ok = abs(out["lead 1 h"]) < 2.0 and out["lead 2 h"] > 10.0 and out["lead 1 h, look-ahead"] > 10.0
    check("5 the margin with the kernel's engine (no costs, no funding): a venue leading Binance's ETH/BTC by one hour "
          "earns nothing, by two hours it earns; a deliberate one-row look-ahead makes the one-hour lead earn", ok,
          str(out))


def t6_truncation(frames, venues):
    grid = PL.core_grid(frames, C.CORE)
    cuts = EV.truncation_cuts(grid, np.random.default_rng(1))
    for stem, which in ((H1, "hypothesis"), (CTL, "control"), (CTLX, "control_index"), (STALE, "hypothesis")):
        prog = program(stem)
        base = unit_of(prog, frames, venues, which)
        r = EV.truncation_test(prog, L.default_params(prog), frames, venues, which, base, cuts)
        live = int(base["known"].any(axis=1).sum())
        check(f"6a truncation test passes on the honest path ({stem})", r["pass"] and live > 0,
              f"{len(r['cuts'])} cuts, known rows {live}")
    prog = program(H1)
    leak = unit_of(prog, frames, venues, "hypothesis", shift_rows=1)
    # a daily program sees a one-row leak only through the bin that closes at the cut: cut at a 23:00 decision bar
    c = int(grid.get_loc(T("2021-05-19 23:00")))
    r2 = EV.truncation_test(prog, L.default_params(prog), frames, venues, "hypothesis", leak, [c], shift_rows=1)
    check("6b truncation test FAILS on a deliberate one-row look-ahead at a decision bar (it can fail)",
          not r2["pass"], str(r2["cuts"]))
    hp = L.parse(HOURLY, "g7test_hourly_gap")
    hb = unit_of(hp, frames, venues, "hypothesis", shift_rows=1)
    c2 = int(grid.get_loc(T("2021-05-19 13:00")))
    r3 = EV.truncation_test(hp, L.default_params(hp), frames, venues, "hypothesis", hb, [c2], shift_rows=1)
    check("6c truncation test FAILS on the same look-ahead at a mid-day cut for an hourly program", not r3["pass"],
          str(r3["cuts"]))


def t7_future_rows(frames, venues):
    prog = program(H1)
    base = unit_of(prog, frames, venues, "hypothesis")
    grid = base["grid"]
    for cut in ("2020-09-06 23:00", "2021-06-17 05:00", "2022-02-03 22:00"):
        fp, _ = kernel_world(perturb_after=cut)
        vp = venue_tables(fp, perturb_after=cut)
        mod = unit_of(prog, fp, vp, "hypothesis")
        c = int(grid.get_loc(T(cut)))
        same = (np.array_equal(base["W"][:c + 1], mod["W"][:c + 1]) and np.array_equal(base["known"][:c + 1],
                mod["known"][:c + 1]) and np.array_equal(base["raw"][:c + 1], mod["raw"][:c + 1], equal_nan=True))
        later = not np.array_equal(base["W"][c + 1:], mod["W"][c + 1:])
        check(f"7 future rows: every kernel row and venue bar after {cut} changed -> rows at or before it identical",
              same and later and int(base["known"][:c + 1].any(axis=1).sum()) > 0, f"later rows changed {later}")


def t8_pair(frames, venues):
    u = unit_of(program(H1), frames, venues, "hypothesis")
    s = u["W"].sum(axis=1)
    check("8 pair: ETH's and BTC's weights sum to zero on every row (net exposure 0 by construction)",
          float(np.max(np.abs(s))) < 1e-12 and float(np.abs(u["W"]).sum()) > 0, f"max |sum| {np.max(np.abs(s)):.1e}")


def t9_missing(frames):
    prog = program(H1)
    base = EV.decisions_without_input(prog, L.default_params(prog), frames, venue_tables(frames), "hypothesis")
    one = EV.decisions_without_input(prog, L.default_params(prog), frames,
                                     venue_tables(frames, drop=[T("2021-03-10 12:00")]), "hypothesis")
    seven = EV.decisions_without_input(prog, L.default_params(prog), frames,
                                       venue_tables(frames, drop=[T("2021-03-10 05:00") + j * HOUR for j in range(7)]),
                                       "hypothesis")
    extra = seven["without_input"] - base["without_input"]
    ok = one["without_input"] == base["without_input"] and extra == 28
    check("9a a single missing venue hour (as of) takes no decision out; a 7-hour outage inside one day takes out "
          "exactly the n = 28 daily decisions whose norm window holds that day", ok,
          f"without input: base {base['without_input']}, one hour {one['without_input']}, outage {seven['without_input']}"
          f" of {base['decisions']}; first known decision {base['first_known_decision']}")
    long_out = [T("2020-06-01 00:00") + j * HOUR for j in range(24 * 80)]
    cov = RS.coverage(frames, venue_tables(frames, drop=long_out), out_path=None)
    cov0 = RS.coverage(frames, venue_tables(frames), out_path=None)
    check("9b the tripwire: an 80-day venue outage puts more than 10% of the DEV decisions without input and sets the "
          "stop flag; the clean world does not", cov["stop"] and not cov0["stop"], str(cov["reasons"])[:200])
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / "g7_coverage.json"
        p.write_text(json.dumps({"stop": True, "reasons": ["test"]}), encoding="ascii")
        refused = 0
        for path in (p, Path(td) / "absent.json"):
            try:
                RS.coverage_gate(path)
            except SystemExit:
                refused += 1
        p.write_text(json.dumps({"stop": False, "reasons": []}), encoding="ascii")
        RS.coverage_gate(p)
    check("9c the runner refuses every evaluation on the stop flag and without the coverage file", refused == 2)


def t10_control(frames, venues):
    dh = F.detail(frames, venues)
    cols_h = F.slot_columns(frames, venues, "hypothesis")
    cols_c = F.slot_columns(frames, venues, "control")
    sub = all(bool((np.isfinite(cols_c[s][0]) <= np.isfinite(cols_h[s][0])).all()) for s in C.CORE)
    # the reference at row t must not change when every Binance row at or after t changes
    t = T("2021-02-10 12:00")
    fp = {s: f.copy() for s, f in frames.items()}
    for s in C.CORE:
        m = fp[s].index >= t
        fp[s].loc[m, "close"] = fp[s].loc[m, "close"].to_numpy() * 1.5
    dp = F.detail(fp, venues)
    i = int(np.searchsorted(dh["index"].asi8, t.value))
    same = dh["ctl"][i] == dp["ctl"][i] and np.isfinite(dh["ctl"][i])
    check("10 control: its slots are known only where H1's are; its reference (Binance's own 28-day average) reads "
          "Binance rows before the row only", sub and same)
    # control B (ruling C4): Binance's own index ratio at H1's hours
    cols_x = F.slot_columns(frames, venues, "control_index")
    sub_x = all(bool((np.isfinite(cols_x[s][0]) <= np.isfinite(cols_h[s][0])).all()) for s in C.CORE)
    live_x = int(np.isfinite(cols_x[C.CORE[1]][0]).sum())
    fx = {s: f.copy() for s, f in frames.items()}
    for s in C.CORE:
        m = fx[s].index >= t
        fx[s].loc[m, "index_klines.close"] = fx[s].loc[m, "index_klines.close"].to_numpy() * (1.5 if s == C.CORE[1] else 0.8)
        fx[s].loc[m, "close"] = fx[s].loc[m, "close"].to_numpy() * 1.3
    dx = F.detail(fx, venues)
    same_x = dh["ctlx"][i] == dx["ctlx"][i] and np.isfinite(dh["ctlx"][i]) and dh["ctlx"][i] != dh["agg"][i]
    check("10b control B: its slots are known only where H1's are; it reads index and perpetual rows before the row "
          "only (rows at and after it changed: its value at the row unchanged)", sub_x and same_x and live_x > 0,
          f"known ETH rows {live_x}")
    h0 = T("2021-02-20 07:00")
    fm = {s: f.copy() for s, f in frames.items()}
    fm[C.CORE[1]].loc[h0, "index_klines.new"] = False            # ETH's index bar of hour h0 missing
    dm = F.detail(fm, venues)
    j = int(np.searchsorted(dm["index"].asi8, (h0 + HOUR).value))   # row h0 + 1 reads hour h0
    check("10c control B: a missing index bar at H1's hour makes control B unknown there (never filled from an older "
          "index bar) while H1 stays known", np.isnan(dm["ctlx"][j]) and np.isfinite(dm["agg"][j])
          and np.isfinite(dm["ctlx"][j + 1]))


def t11_pipeline(frames, liq, venues):
    with tempfile.TemporaryDirectory() as td:
        log = Path(td) / "run_log.jsonl"
        row = RS.evaluate_and_log(H1, "default", frames, liq, venues, log, stage1_cuts=3, check_memory=False,
                                  synthetic=True)
        rows = [json.loads(x) for x in log.read_text(encoding="ascii").splitlines() if x.strip()]
    r = row.get("readings") or {}
    ok = (len(rows) == 1 and row["status"] == "ok" and row["truncation_test"]["pass"] and row["stage1"]["ok"]
          and isinstance(r.get("dev_sharpe"), float) and abs(r.get("avg_net")) < 1e-3 and "S3" in row["screen"]["items"]
          and all(v for v in row["study_hashes"].values() if v is not None) and len(r["per_year"]) == 3)
    check("11a pipeline: kernel stage 1 + truncation test + the core sandbox's readings + S0 to S3 + one logged row "
          "with file hashes", ok, f"status {row.get('status')} stage1 {row.get('stage1')} dev {r.get('dev_sharpe')} "
          f"avg net {r.get('avg_net')} years {[y['year'] for y in r.get('per_year', [])]}")
    real = [{"program": H1, "label": "default", "status": "ok", "screen": {"pass": False}}]
    refused = 0
    for stem, lab, rows_ in ((H1, "default", real), (CTL, "default", real), (CTL, "default", []),
                             (H1, "corner08", [{"program": "x", "label": "default", "status": "ok"}] * 14)):
        try:
            RS.budget_check(rows_, stem, lab)
        except SystemExit:
            refused += 1
    passed = [{"program": H1, "label": "default", "status": "ok", "screen": {"pass": True}}]
    a_ok = passed + [{"program": CTL, "label": "default", "status": "ok", "control_vs_idea": {"pass": True}}]
    a_bad = passed + [{"program": CTL, "label": "default", "status": "ok", "control_vs_idea": {"pass": False}}]
    order_refused = 0
    for rows_, stem in ((passed, STALE), (passed, CTLX), (a_ok, STALE), (a_bad, CTLX)):
        try:
            RS.budget_check(rows_, stem, "default")
        except SystemExit:
            order_refused += 1
    RS.budget_check(passed, CTL, "default")
    RS.budget_check(a_ok, CTLX, "default")
    check("11b the budget: no re-run, no control before H1 met S0 to S3, the cap of 14; control A, then control B only "
          "if H1 beat A by 1.000, then the stale copy only if H1 beat B by 1.000", refused == 4 and order_refused == 4
          and RS.CAP == 14 and EV.S2_SHARPE == 1.5 and EV.S1_NET == 0.2 and EV.S4_MARGIN == 1.0 and EV.S5_STALE == 0.5
          and [x[0] for x in RS.ORDER] == [CTL, CTLX, STALE, H1, H1])


def t12_harness(frames, liq, venues):
    """Ruling C7 on synthetic data: the harness program reads neither slot column, so its weights and every reading
    are the same with the slots replaced (made-up values, and the venue slots of H1); the gate refuses as it must."""
    prog = L.parse_file(ROOT / "strategies" / f"{RS.HARNESS_PROG}.omr")
    fields = sorted(set(L.FIELDS) & {n for n in ("volume", "taker_buy_volume") if n in prog.canonical})
    params = L.default_params(prog)
    s_k, _ = EV.stage1(prog, params, frames, seed=3, cuts=3)
    r_k = EV.measure(frames, liq, s_k)
    sv = F.study_frames(frames, venues, "hypothesis")
    s_v, _ = EV.stage1(prog, params, sv, seed=3, cuts=3)
    r_v = EV.measure(sv, liq, s_v)
    out = RS.harness(frames, liq, None, out_path=None, logged_row={"dev_sharpe": r_k["dev_sharpe"],
                     "direction_changes_dev": r_k["direction_changes_dev"], "rebalances": r_k["rebalances"]},
                     stage1_cuts=3)
    logged_equal = all(c["equal"] for c in out["compare"] if "sandbox log" in c["reading"])
    same = np.array_equal(s_k["W"], s_v["W"]) and r_k == r_v
    check("12a harness: the chosen generation-6 program reads neither slot (" + RS.HARNESS_PROG + "); with the slots "
          "replaced (made-up and venue) its weights and readings are identical to the kernel frames'",
          not fields and same and logged_equal and out["slots"] == "made-up" and out["slots_replaced"],
          f"dev {r_k['dev_sharpe']} net {r_k['avg_net']}")
    refused = 0
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / "g7_harness.json"
        for doc in (None, {"stop": False, "slots": "made-up"}, {"stop": True, "slots": "venue"}):
            if doc is not None:
                p.write_text(json.dumps(doc), encoding="ascii")
            try:
                RS.harness_gate(p)
            except SystemExit:
                refused += 1
        p.write_text(json.dumps({"stop": False, "slots": "venue"}), encoding="ascii")
        RS.harness_gate(p)
    check("12b the runner refuses --coverage and every evaluation without the harness file, with made-up slots, or on "
          "its stop flag", refused == 3)


def main():
    t1_fetch_plan()
    t2_parsing()
    t3_alignment()
    frames, liq = kernel_world()
    venues = venue_tables(frames)
    for fn, args in ((t4_won_rate, (frames,)), (t5_margin, (frames, liq)), (t6_truncation, (frames, venues)),
                     (t7_future_rows, (frames, venues)), (t8_pair, (frames, venues)), (t9_missing, (frames,)),
                     (t10_control, (frames, venues)), (t11_pipeline, (frames, liq, venues)),
                     (t12_harness, (frames, liq, venues))):
        try:
            fn(*args)
        except Exception as e:                                   # a crash is a failure, shown in full
            traceback.print_exc()
            check(f"{fn.__name__} raised {type(e).__name__}", False)
    n_fail = sum(1 for _, ok, _ in RESULTS if not ok)
    print(f"{len(RESULTS) - n_fail} of {len(RESULTS)} checks passed")
    sys.exit(n_fail)


if __name__ == "__main__":
    main()
