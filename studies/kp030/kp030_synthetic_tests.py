"""KP-030 premise study, stage 1: SYNTHETIC tests of the study's data rules and look-ahead guards (no real minute
data, no network).

    .venv\\Scripts\\python.exe -I studies\\kp030\\kp030_synthetic_tests.py

A synthetic universe of 15 perpetuals (KP-029's synthetic hourly generator, reused by import) whose hourly bars in
2021-01 .. 2021-07 are each split into 60 synthetic one-minute bars that add up to them (a bridge from the hour's
open to its close with symbol-specific jumps and bursts; some flat zero-volume minutes, half of them without a row),
built with the kernel's own test constructor (omr.upipeline.udata_from_tables) and scored by the study's real path
(kp030_minute, kp030_features, kp030_eval, kp030_run and the real study programs). Each check prints PASS or FAIL;
the exit code is the number of failures.

  1 ceiling       no month after 2022-06 (or before 2019-12) can be named; minute rows after 2022-06-30 23:59 are
                  dropped; a stored 2022-07 file, a row outside its file's month and a checksum mismatch stop the loader
  2 csv           millisecond and microsecond open times, header skip, off-minute and duplicate rows refused
  3 pieces        an hour computed by hand: first return from the minute's own open, a missing minute is a zero
                  return carried by the next minute of the SAME hour, nothing read across the hour boundary
  4 guard         0.1% on quote volume and on the last close (0.09% kept, 0.11% unknown); an hour without minute rows
                  is known only with zero hourly volume; an hour without a file is unknown
  5 store         MinuteStore (zips, checksum at read, cache) gives exactly DictMinute's pieces, at every cut too
  6 isolation     inject changes only the mapped slot columns; a perpetual-only program is bit-identical through the
                  wrapper with the two-slot and the four-slot maps
  7 future rows   changing every perpetual and minute row after a cut never changes a weight, raw value or known flag
                  at or before it (three cuts, H-M1 and C-M3), while later rows change
  8 truncation    the study's truncation test passes on the honest path (H-M1, H-M2, H-M3, C-M3) and FAILS on a
                  deliberate one-hour look-ahead
  9 missing min   a flat zero-volume minute without a row changes nothing; a minute row with volume removed makes the
                  hour fail the guard and the coin unknown in exactly the two weekly decisions whose windows hold it
 10 close guard   the hour's minute closes 0.2% off the hourly close: unknown like a missing hour; 0.05% off: kept
 11 slots         every slot of every map is non-negative; each control is known only where its hypothesis is
 12 coverage      the coverage count; the tripwire (> 0.5% of in-play coin-hours unknown) sets the stop flag; the
                  runner refuses on the flag, without the file, and at the cap of 14
 13 pipeline      the kernel's stage 1, the truncation test, every reading and the screen on a study program, one
                  logged row with file hashes; the reused thresholds are KP-030's (1.85, 0.5, S10 corners)
"""
from __future__ import annotations

import io
import json
import sys
import tempfile
import traceback
import zipfile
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
from omr import probe  # noqa: E402
from omr import upipeline as UP  # noqa: E402

import kp029_eval as EV29  # noqa: E402
import kp030_eval as EV  # noqa: E402
import kp030_features as F  # noqa: E402
import kp030_minute as M  # noqa: E402
import kp030_run as RS  # noqa: E402
import synthetic_tests as S29  # noqa: E402   (KP-029's synthetic hourly generator, reused read-only)

PROGS = HERE / "programs"
HM1, HM2, HM3 = "kp030_hm1_signed_jumps", "kp030_hm2_impact_shock", "kp030_hm3_buy_bunching"
CM1, CM2, CM3 = "kp030_cm1_signed_jumps_hourly", "kp030_cm2_impact_shock_hourly", "kp030_cm3_buy_bunching_hourly"
END = C.DEV_END
MONTHS = [(2021, m) for m in range(1, 8)]
COV_A, COV_B = pd.Timestamp("2021-01-01 00:00", tz="UTC"), pd.Timestamp("2021-07-31 23:00", tz="UTC")
NAMES = ["BTCUSDT"] + [f"S{i:02d}USDT" for i in range(1, 15)]
CUTS_IN = ("2021-03-21 23:00", "2021-04-11 23:00", "2021-05-19 13:00", "2021-06-13 22:00")
RESULTS = []
H1 = pd.Timedelta(hours=1)


def check(name, cond, detail=""):
    RESULTS.append((name, bool(cond), detail))
    print(f"{'PASS' if cond else 'FAIL'}  {name}  {detail}")


def T(s):
    return pd.Timestamp(s, tz="UTC")


# ---------------------------------------------------------------- synthetic data
def attach_minutes(kl: pd.DataFrame, seed: int, i: int, perturb_after=None):
    """Split the hourly bars of the covered months into 60 one-minute bars each that add up to them; returns (hourly
    klines with high, low, taker-buy quote volume and trades made consistent, minute rows)."""
    rng = np.random.default_rng(seed)
    cov = (kl.index >= COV_A) & (kl.index <= COV_B)
    hk = kl[cov]
    H = len(hk)
    z = rng.standard_normal((H, 60))
    jm, js, fl, dr = rng.random((H, 60)), rng.random((H, 60)), rng.random((H, 60)), rng.random((H, 60))
    shape = 0.3 + 0.2 * i
    g = rng.gamma(shape, size=(H, 60))
    u = rng.uniform(0.3, 0.7, (H, 60))
    tr = rng.integers(1, 30, (H, 60)).astype(float)
    if perturb_after is not None:
        prng = np.random.default_rng(seed + 77)
        after = hk.index > T(perturb_after)
        g[after] *= prng.uniform(0.2, 5.0, (int(after.sum()), 60))
        u[after] = prng.uniform(0.0, 1.0, (int(after.sum()), 60))
        z[after] *= 1.7
    p_jump, up_share = 0.002 + 0.0006 * i, 0.15 + 0.05 * i
    s_m = 0.012 / np.sqrt(60.0)
    inc = z * s_m + (jm < p_jump) * (8.0 * s_m) * np.where(js < up_share, 1.0, -1.0)
    flat = fl < 0.03
    flat[:, 59] = False
    flat[:, 0] = False
    inc[flat] = 0.0
    O = hk["open"].to_numpy(dtype=np.float64)
    Cc = hk["close"].to_numpy(dtype=np.float64)
    target = np.log(Cc / O)
    nf = (~flat).sum(axis=1)
    adj = (inc.sum(axis=1) - target) / nf
    inc = inc - np.where(~flat, adj[:, None], 0.0)
    cum = np.cumsum(inc, axis=1)
    c = O[:, None] * np.exp(cum)
    c[:, -1] = Cc
    o = np.concatenate([O[:, None], c[:, :-1]], axis=1)
    g[flat] = 0.0
    w = g / g.sum(axis=1, keepdims=True)
    QV = hk["quote_volume"].to_numpy(dtype=np.float64)
    qv = QV[:, None] * w
    tb = qv * u
    trd = np.where(flat, 0.0, tr)
    keep = ~(flat & (dr < 0.5))                        # half of the flat zero-volume minutes have no row
    t0 = hk.index.asi8[:, None] + np.arange(60)[None, :] * M.MIN_NS
    idx = pd.DatetimeIndex(pd.to_datetime(t0[keep], unit="ns", utc=True)).as_unit("ns")
    mins = pd.DataFrame({"open": o[keep], "close": c[keep], "quote_volume": qv[keep],
                         "taker_buy_quote_volume": tb[keep], "trades": trd[keep]}, index=idx)
    kl = kl.copy()
    hi = np.maximum(np.maximum(o, c).max(axis=1), hk["high"].to_numpy())
    lo = np.minimum(np.minimum(o, c).min(axis=1), hk["low"].to_numpy())
    kl.loc[cov, "high"] = hi
    kl.loc[cov, "low"] = lo
    kl.loc[cov, "taker_buy_quote_volume"] = tb.sum(axis=1)
    kl.loc[cov, "trades"] = np.maximum(trd.sum(axis=1), 1.0)
    return kl, mins


def world(seed=3, perturb_after=None):
    """(kernel-like UData, {perpetual: minute rows}). perturb_after: every perpetual row and every minute after it
    is changed (prices, volumes, funding; minute bursts, taker shares and path noise)."""
    rng = np.random.default_rng(seed)
    tables, table, minutes = {}, {"symbols": {}}, {}
    t0 = pd.Timestamp("2019-08-01 00:00", tz="UTC")
    for i, s in enumerate(NAMES):
        start = str(t0 + pd.Timedelta(days=3 * i))[:16]
        raw = S29.synth_perp(start, END, seed * 100 + i, float(np.exp(rng.normal(3, 1))), float(np.exp(rng.normal(0, 1))))
        if perturb_after is not None:
            cut = T(perturb_after)
            prng = np.random.default_rng(seed * 7 + i)
            kl = raw["klines"].copy()
            m = kl.index > cut
            f = np.exp(np.cumsum(0.05 * prng.standard_normal(int(m.sum()))))
            for col in ("open", "high", "low", "close"):
                kl.loc[m, col] = kl.loc[m, col].to_numpy() * f
            kl.loc[m, "quote_volume"] = kl.loc[m, "quote_volume"].to_numpy() * prng.uniform(0.2, 5, int(m.sum()))
            raw["klines"] = kl
            fu = raw["funding"].copy()
            fm = fu.index > cut
            fu.loc[fm, "rate"] = fu.loc[fm, "rate"].to_numpy() + 0.001 * prng.standard_normal(int(fm.sum()))
            raw["funding"] = fu
        kl, mins = attach_minutes(raw["klines"], seed * 1000 + i, i, perturb_after)
        raw["klines"] = kl
        raw["index_klines"] = probe.index_bars(kl)
        tables[s] = raw
        minutes[s] = mins
        table["symbols"][s] = {"class": "crypto_perpetual", "until": None, "n_months": 1}
    btc = D.assemble_frame(S29.synth_perp("2019-08-01 00:00", END, seed + 99, 9000.0, 30.0), D.PROGRAM_EXTRA)
    return UP.udata_from_tables(tables, btc, END, symbols_table=table), minutes


def store_of(minutes):
    return M.DictMinute(minutes, months={s: MONTHS for s in minutes})


def program(stem):
    return L.parse_file(PROGS / f"{stem}.omr")


def unit_of(stem, ud, minutes, **kw):
    prog = program(stem)
    sud = F.study_udata(ud, store_of(minutes), F.slot_map_of(stem), **kw)
    fp = UP.Blocked(sud, "top30", fields=UP.program_fields(prog))
    W, raw, kn = fp.unit(prog, L.default_params(prog))
    return {"grid": fp.grid, "W": W, "raw": raw, "known": kn, "symbols": list(fp.symbols)}


def decisions(grid, a, b):
    i0, i1 = int(grid.get_loc(T(a))), int(grid.get_loc(T(b)))
    return [i for i in range(i0, i1 + 1) if grid[i].day_of_week == 6 and grid[i].hour == 23]


# ---------------------------------------------------------------- tests
def _csv(rows):
    return ("\n".join(rows) + "\n").encode("ascii")


def _minute_rows(ts, close=1.0, qv=100.0, tb=40.0):
    out = []
    for t in ts:
        ms = int(t.value // 1_000_000)
        out.append(f"{ms},{close!r},{close!r},{close!r},{close!r},10,{ms + 59999},{qv!r},5,4,{tb!r},0")
    return out


def _write_zip(d: Path, sym, y, m, csv: bytes, bad_checksum=False):
    name = M.zip_name(sym, y, m)
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr(name[:-4] + ".csv", csv)
    b = buf.getvalue()
    (d / name).write_bytes(b)
    h = "0" * 64 if bad_checksum else M.sha256_bytes(b)
    (d / (name + ".CHECKSUM")).write_text(f"{h}  {name}\n", encoding="ascii")


def t1_ceiling():
    ok = True
    for y, m in ((2022, 7), (2023, 1), (2025, 6), (2019, 11)):
        try:
            M.url("BTCUSDT", y, m)
            ok = False
        except M.CeilingError:
            pass
    ok &= M.url("BTCUSDT", 2022, 6).endswith("/futures/um/monthly/klines/BTCUSDT/1m/BTCUSDT-1m-2022-06.zip")
    ok &= M.url("BTCUSDT", 2019, 12, checksum=True).endswith("BTCUSDT-1m-2019-12.zip.CHECKSUM")
    ok &= M.months_between((2019, 1), (2030, 1))[0] == (2019, 12) and M.months_between((2019, 1), (2030, 1))[-1] == (2022, 6)
    import kp030_download as DL
    items = DL.plan_items()
    ok &= all(M.month_allowed(y, m) for _, y, m in items) and len(items) == 1911
    check("1a ceiling: no month outside 2019-12..2022-06 can be named (downloader plan: 1,911 months, all inside)", ok)
    ts = pd.date_range("2022-06-30 23:55", "2022-07-01 00:04", freq="min", tz="UTC")
    df = M.parse_csv_bytes(_csv(_minute_rows(ts)))
    check("1b ceiling: minute rows after 2022-06-30 23:59 are dropped on load",
          len(df) == 5 and df.index[-1] == M.ROW_CEILING, f"rows kept {len(df)}")
    with tempfile.TemporaryDirectory() as td:
        d = Path(td) / "XUSDT"
        d.mkdir()
        _write_zip(d, "XUSDT", 2022, 6, _csv(_minute_rows(pd.date_range("2022-06-30 22:00", periods=120, freq="min",
                                                                          tz="UTC"))))
        st = M.MinuteStore(Path(td), cache_root=None)
        p = st.pieces("XUSDT")
        ok_load = p is not None and p.index[-1] == M.HOUR_CEILING and float(p["n_min"].iloc[-1]) == 60.0
        _write_zip(d, "XUSDT", 2022, 7, _csv(_minute_rows(pd.date_range("2022-07-01", periods=3, freq="min", tz="UTC"))))
        try:
            M.MinuteStore(Path(td), cache_root=None).pieces("XUSDT")
            ok7 = False
        except M.CeilingError:
            ok7 = True
        (d / "XUSDT-1m-2022-07.zip").unlink()
        (d / "XUSDT-1m-2022-07.zip.CHECKSUM").unlink()
        check("1c ceiling: a stored file of 2022-07 stops the loader (2022-06 loads, last hour 2022-06-30 23:00)",
              ok_load and ok7)
        _write_zip(d, "XUSDT", 2022, 5, _csv(_minute_rows(pd.date_range("2022-05-31 23:58", periods=4, freq="min",
                                                                          tz="UTC"))))
        try:
            M.MinuteStore(Path(td), cache_root=None).pieces("XUSDT")
            okm = False
        except ValueError:
            okm = True
        _write_zip(d, "XUSDT", 2022, 5, _csv(_minute_rows(pd.date_range("2022-05-31 23:50", periods=4, freq="min",
                                                                          tz="UTC"))), bad_checksum=True)
        try:
            M.MinuteStore(Path(td), cache_root=None).pieces("XUSDT")
            okc = False
        except ValueError:
            okc = True
        check("1d a row outside its file's month stops the loader; a checksum mismatch stops it", okm and okc)


def t2_csv():
    t = T("2021-05-01 00:07")
    ms, us = int(t.value // 1_000_000), int(t.value // 1000)
    a = M.parse_csv_bytes(f"{ms},1,1,1,2.0,1,0,10,3,1,4,0\n".encode("ascii"))
    b = M.parse_csv_bytes(f"open_time,o,h,l,c,v,ct,qv,n,tb,tbq,ig\n{us},1,1,1,2.0,1,0,10,3,1,4,0\n".encode("ascii"))
    ok = a.index[0] == t and b.index[0] == t and float(a["quote_volume"].iloc[0]) == 10.0
    bad1 = bad2 = False
    try:
        M.parse_csv_bytes(f"{ms + 1000},1,1,1,2.0,1,0,10,3,1,4,0\n".encode("ascii"))
    except ValueError:
        bad1 = True
    try:
        M.parse_csv_bytes(f"{ms},1,1,1,2.0,1,0,10,3,1,4,0\n{ms},1,1,1,2.0,1,0,10,3,1,4,0\n".encode("ascii"))
    except ValueError:
        bad2 = True
    check("2 csv: ms and us open times, header skipped, off-minute and duplicate rows refused", ok and bad1 and bad2)


def t3_pieces():
    h10, h11 = T("2021-03-01 10:00"), T("2021-03-01 11:00")
    idx = pd.DatetimeIndex([h10 + pd.Timedelta(minutes=k) for k in (0, 1, 3, 59)] + [h11 + pd.Timedelta(minutes=0)])
    rows = pd.DataFrame({"open": [100.0, 101.0, 0.0, 99.0, 50.0], "close": [101.0, 100.0, 0.0, 102.0, 51.0],
                         "quote_volume": [10.0, 20.0, 0.0, 30.0, 5.0], "taker_buy_quote_volume": [4.0, 5.0, 0.0, 30.0, 1.0],
                         "trades": [1.0, 2.0, 0.0, 3.0, 1.0]}, index=idx)
    rows.loc[idx[2], ["open", "close"]] = 100.0          # minute 3: present, flat, zero volume (r = 0)
    grid = pd.date_range(h10, h11, freq="h").as_unit("ns")
    p = M.hour_pieces(_clean(rows), grid)
    r1, r2, r4 = np.log(101 / 100), np.log(100 / 101), np.log(102 / 100)   # minute 59 from minute 3's close
    r5 = np.log(51 / 50)                                                    # hour 11 from ITS OWN open
    a = p.loc[h10]
    ok10 = (a["n_min"] == 4 and np.isclose(a["rs_pos"], r1 ** 2 + r4 ** 2, rtol=0, atol=1e-15)
            and np.isclose(a["rs_neg"], r2 ** 2, rtol=0, atol=1e-15) and a["qv_sum"] == 60.0 and a["last_close"] == 102.0
            and a["first_open"] == 100.0 and a["ami_n"] == 3
            and np.isclose(a["ami_sum"], abs(r1) / 10 + abs(r2) / 20 + abs(r4) / 30, rtol=1e-15)
            and a["qb2"] == 16 + 25 + 900 and a["qs2"] == 36 + 225 + 0 and a["tb2"] == 39.0 ** 2 and a["ts2"] == 21.0 ** 2)
    b = p.loc[h11]
    ok11 = b["n_min"] == 1 and np.isclose(b["rs_pos"], r5 ** 2, rtol=0, atol=1e-15) and b["rs_neg"] == 0.0
    rows2 = rows.drop(idx[2])                             # the flat zero-volume minute without a row
    p2 = M.hour_pieces(_clean(rows2), grid)
    same = all(p2.loc[h10, k] == p.loc[h10, k] for k in M.PIECES if k != "n_min") and p2.loc[h10, "n_min"] == 3
    check("3a pieces by hand: own-open first return, sums, Amihud over traded minutes, squared flows", ok10 and ok11,
          f"hour 10 {dict(a)}")
    check("3b a flat zero-volume minute without a row changes no piece (a missing minute is a zero return)", same)
    prev = rows.copy()
    prev.loc[h10 + pd.Timedelta(minutes=59), "close"] = 500.0          # change the LAST minute of hour 10
    p3 = M.hour_pieces(_clean(prev), grid)
    check("3c nothing is read across the hour boundary (hour 11 unchanged when hour 10's last close changes)",
          all(p3.loc[h11, k] == p.loc[h11, k] or (np.isnan(p3.loc[h11, k]) and np.isnan(p.loc[h11, k])) for k in M.PIECES))


def _clean(rows):
    r, _ = M.clean(rows)
    return r


def _kl_one(n=6, qv=1000.0, close=100.0, start="2021-03-01 00:00"):
    idx = pd.date_range(T(start), periods=n, freq="h").as_unit("ns")
    return pd.DataFrame({"open": np.full(n, close), "close": np.full(n, close), "quote_volume": np.full(n, qv),
                         "taker_buy_quote_volume": np.full(n, qv / 2)}, index=idx)


def _mins_for(kl, scale_qv=None, close_off=None, drop_hours=(), empty=()):
    rows = []
    for j, (t, r) in enumerate(kl.iterrows()):
        if t in drop_hours:
            continue
        if t in empty:
            continue
        q = r["quote_volume"] / 60.0 * (scale_qv.get(j, 1.0) if scale_qv else 1.0)
        c = r["close"] * (close_off.get(j, 1.0) if close_off else 1.0)
        for k in range(60):
            rows.append((t + pd.Timedelta(minutes=k), r["open"], c if k == 59 else r["open"], q, q / 2, 1.0))
    idx = pd.DatetimeIndex([x[0] for x in rows])
    return pd.DataFrame({"open": [x[1] for x in rows], "close": [x[2] for x in rows], "quote_volume": [x[3] for x in rows],
                         "taker_buy_quote_volume": [x[4] for x in rows], "trades": [x[5] for x in rows]}, index=idx)


def t4_guard():
    kl = _kl_one(8)
    kl.loc[kl.index[6], "quote_volume"] = 0.0
    mins = _mins_for(kl, scale_qv={1: 1.0009, 2: 1.0011, 3: 0.9989}, close_off={4: 1.0009, 5: 1.0011},
                     empty=(kl.index[6], kl.index[7]))
    st = M.DictMinute({"X": mins}, months={"X": [(2021, 3)]})
    d = F.series_detail(kl, st.pieces("X"))
    kn = d["known"]
    ok = (kn[0] and kn[1] and not kn[2] and not kn[3] and kn[4] and not kn[5] and kn[6] and not kn[7]
          and d["rs_pos"][6] == 0.0 and d["guard_volume"][2] and d["guard_close"][5] and d["empty"][6])
    check("4a guard 0.1%: volume +0.09% kept, +0.11% and -0.11% unknown; close +0.09% kept, +0.11% unknown; an hour "
          "without minute rows known only with zero hourly volume", ok, f"known {kn.tolist()}")
    kl2 = _kl_one(4, start="2021-02-28 22:00")                       # two hours in a month without a file
    st2 = M.DictMinute({"X": _mins_for(kl2)}, months={"X": [(2021, 3)]})
    d2 = F.series_detail(kl2, st2.pieces("X"))
    check("4b an hour without a stored file is unknown (no file), never zero", (not d2["known"][0]) and (not d2["known"][1])
          and d2["known"][2] and d2["known"][3] and not d2["has_file"][0] and np.isnan(d2["rs_pos"][0]))


def t5_store(ud, minutes):
    syms = NAMES[1:3]
    sub = {s: minutes[s][(minutes[s].index >= T("2021-03-01")) & (minutes[s].index < T("2021-06-01"))] for s in syms}
    ms = [(2021, 3), (2021, 4), (2021, 5)]
    dm = M.DictMinute(sub, months={s: ms for s in syms})
    with tempfile.TemporaryDirectory() as td:
        root, cache = Path(td) / "m1", Path(td) / "pieces"
        for s in syms:
            (root / s).mkdir(parents=True)
            for y, m in ms:
                v = sub[s][(sub[s].index.year == y) & (sub[s].index.month == m)]
                lines = []
                for t, o_, c_, q_, n_, b_ in zip(v.index, v["open"].to_numpy(), v["close"].to_numpy(),
                                                 v["quote_volume"].to_numpy(), v["trades"].to_numpy(),
                                                 v["taker_buy_quote_volume"].to_numpy()):
                    t_ms = int(t.value // 1_000_000)
                    o_, c_, q_, b_ = float(o_), float(c_), float(q_), float(b_)
                    lines.append(f"{t_ms},{o_!r},{o_!r},{o_!r},{c_!r},1,{t_ms + 59999},{q_!r},{int(n_)},1,{b_!r},0")
                _write_zip(root / s, s, y, m, _csv(lines))
        st = M.MinuteStore(root, cache_root=cache)
        ok, n = True, 0
        for s in syms:
            for c in (None, "2021-03-09 05:00", "2021-04-30 23:00", "2021-05-01 00:00", "2021-05-17 13:00"):
                cut = None if c is None else T(c)
                a, b = st.pieces(s, cut=cut), dm.pieces(s, cut=cut)
                eq = a.index.equals(b.index) and all(np.array_equal(a[k].to_numpy(), b[k].to_numpy(), equal_nan=True)
                                                     for k in M.PIECES)
                ok &= eq
                n += 1
        cached = (cache / f"{syms[0]}.npz").exists()
        st2 = M.MinuteStore(root, cache_root=cache)
        a2 = st2.pieces(syms[0])
        same_cache = all(np.array_equal(a2[k].to_numpy(), dm.pieces(syms[0])[k].to_numpy(), equal_nan=True) for k in M.PIECES)
        check("5 MinuteStore (zips, checksum at read, verified cache, cut month rebuilt from its rows) equals the plain "
              "rebuild from cut rows", ok and cached and same_cache, f"{n} comparisons; cache written {cached}")


def t6_isolation(ud, minutes):
    s = NAMES[3]
    t = ud.tables(s)
    st = store_of(minutes)
    for name, mp in (("two-slot", F.slot_map_of(HM1)), ("four-slot", F.slot_map_of(HM3))):
        t2 = F.inject(t, s, st, mp)
        kl, kl2 = t["klines"], t2["klines"]
        same_other = all(kl[c].equals(kl2[c]) for c in kl.columns if c not in mp)
        changed = sorted(c for c in kl2.columns if c in mp and not kl[c].equals(kl2[c]))
        same_tables = all(t2[d] is t[d] for d in ("funding", "mark_klines", "index_klines"))
        check(f"6a isolation ({name} map): only the mapped slot columns change; other tables untouched",
              same_other and changed == sorted(mp) and same_tables, f"changed {changed}")
    prog = L.parse_file(ROOT / "strategies" / "gen003_w01_high_anchor.omr")
    params = L.default_params(prog)
    fpk = UP.Blocked(ud, "top30", fields=UP.program_fields(prog))
    Wk, _, kk = fpk.unit(prog, params)
    s0, e0 = fpk.pos("2020-06-01 00:00"), fpk.pos(C.DEV_END)
    rk = fpk.run(Wk, s0, e0)
    ok = True
    for mp in (F.slot_map_of(HM1), F.slot_map_of(HM3)):
        fps = UP.Blocked(F.study_udata(ud, st, mp), "top30", fields=UP.program_fields(prog))
        Ws, _, ks = fps.unit(prog, params)
        rs = fps.run(Ws, s0, e0)
        ok &= np.array_equal(Wk, Ws) and np.array_equal(kk, ks) and np.array_equal(rk.equity, rs.equity)
    check("6b isolation: a perpetual-only program's weights and engine run are bit-identical through the wrapper "
          "(two-slot and four-slot maps)", ok and np.abs(Wk).sum() > 0)


def t7_future_rows(ud, minutes):
    bases = {stem: unit_of(stem, ud, minutes) for stem in (HM1, CM3)}
    for cut in ("2021-03-17 05:00", "2021-05-02 23:00", "2021-06-24 12:00"):
        udp, mnp = world(perturb_after=cut)
        for stem, base in bases.items():
            grid = base["grid"]
            mod = unit_of(stem, udp, mnp)
            c = int(grid.get_loc(T(cut)))
            same = (np.array_equal(base["W"][:c + 1], mod["W"][:c + 1])
                    and np.array_equal(base["known"][:c + 1], mod["known"][:c + 1])
                    and np.array_equal(base["raw"][:c + 1], mod["raw"][:c + 1], equal_nan=True))
            later = not np.array_equal(base["W"][c + 1:], mod["W"][c + 1:])
            live = int(base["known"][:c + 1].any(axis=1).sum())
            check(f"7 future rows ({stem}): rows and minutes after {cut} changed -> rows at or before it identical",
                  same and later and live > 0, f"known rows before the cut {live}; later rows changed {later}")


def t8_truncation(ud, minutes):
    grid = ud.grid()
    cuts = [int(grid.get_loc(T(c))) for c in CUTS_IN]
    rng = np.random.default_rng(5)
    a, b = int(grid.get_loc(T("2021-02-01 00:00"))), int(grid.get_loc(T("2021-07-31 22:00")))
    cuts = sorted(set(cuts + [int(x) for x in rng.choice(np.arange(a, b), size=2, replace=False)]))
    for stem in (HM1, HM2, HM3, CM3):
        prog = program(stem)
        base = unit_of(stem, ud, minutes)
        r = EV.truncation_test(prog, L.default_params(prog), ud, store_of(minutes), F.slot_map_of(stem), base, cuts)
        live = int(base["known"][:cuts[-1] + 1].any(axis=1).sum())
        check(f"8a truncation test passes on the honest path ({stem})", r["pass"] and live > 0,
              f"{len(r['cuts'])} cuts, known rows {live}")
    prog = program(HM1)
    leak = unit_of(HM1, ud, minutes, shift_hours=1)
    c = int(grid.get_loc(T("2021-04-11 23:00")))
    r2 = EV.truncation_test(prog, L.default_params(prog), ud, store_of(minutes), F.slot_map_of(HM1), leak, [c],
                            shift_hours=1)
    check("8b truncation test FAILS on a deliberate one-hour look-ahead the guard cannot see (it can fail)",
          not r2["pass"] and r2["cuts"][0].get("known_rows_compared", 0) > 0, str(r2["cuts"]))


def t9_missing_minute(ud, minutes):
    A = NAMES[5]
    base = unit_of(HM1, ud, minutes)
    j = base["symbols"].index(A)
    grid = base["grid"]
    h = T("2021-04-07 12:00")                              # a Wednesday
    v = minutes[A]
    inh = v[(v.index >= h) & (v.index < h + H1)]
    traded = inh[inh["quote_volume"] > 0.002 * inh["quote_volume"].sum()]
    # (a) a present flat zero-volume minute (in April) loses its row: nothing changes
    apr = v[(v.index >= T("2021-04-01")) & (v.index < T("2021-05-01")) & (v["quote_volume"] == 0)]
    m_a = dict(minutes)
    m_a[A] = v.drop(apr.index[:3])
    ua = unit_of(HM1, ud, m_a)
    ok_a = len(apr) >= 3 and np.array_equal(ua["W"], base["W"]) and np.array_equal(ua["known"], base["known"])
    check("9a three flat zero-volume minutes lose their rows: weights and known flags bit-identical (a missing minute "
          "adds zero volume and a zero return)", ok_a, f"present flat zero-volume minutes in April {len(apr)}")
    # (b) a minute WITH volume removed: the hour fails the guard -> unknown -> exactly two weekly decisions lost
    m_b = dict(minutes)
    m_b[A] = v.drop(traded.index[:1])
    ub = unit_of(HM1, ud, m_b)
    decs = decisions(grid, "2021-03-28 23:00", "2021-05-09 23:00")
    lost = [str(grid[i]) for i in decs if base["known"][i, j] and not ub["known"][i, j]]
    others = [k for k in range(len(base["symbols"])) if k != j]
    other_same = all(np.array_equal(base["known"][i, others], ub["known"][i, others]) for i in decs)
    check("9b a minute with volume removed: the hour fails the guard and the coin is unknown in exactly the two weekly "
          "decisions whose windows hold it (2021-04-11 and 2021-04-18); the others unchanged",
          lost == ["2021-04-11 23:00:00+00:00", "2021-04-18 23:00:00+00:00"] and other_same, f"lost {lost}")


def t10_close_guard(ud, minutes):
    A = NAMES[6]
    h = T("2021-06-16 08:00")
    base = unit_of(HM1, ud, minutes)
    j = base["symbols"].index(A)
    grid = base["grid"]
    v = minutes[A]
    last = v[(v.index >= h) & (v.index < h + H1)].index[-1]
    res = {}
    for off in (1.002, 1.0005):
        mm = dict(minutes)
        x = v.copy()
        x.loc[last, "close"] = x.loc[last, "close"] * off
        mm[A] = x
        res[off] = unit_of(HM1, ud, mm)
    d1 = decisions(grid, "2021-06-16 09:00", "2021-06-27 23:00")[0]
    check("10 close guard: the hour's last minute close 0.2% off the hourly close makes the coin unknown like a "
          "missing hour; 0.05% off is kept", base["known"][d1, j] and not res[1.002]["known"][d1, j]
          and res[1.002]["W"][d1, j] == 0.0 and res[1.0005]["known"][d1, j])


def t11_slots(ud, minutes):
    st = store_of(minutes)
    ok_nonneg, ok_cov, n = True, True, 0
    for s in NAMES:
        kl = ud.tables(s)["klines"]
        d = F.series_detail(kl, st.pieces(s))
        for k in F.MINUTE_SERIES + F.HOURLY_SERIES:
            x = d[k][np.isfinite(d[k])]
            ok_nonneg &= bool((x >= 0).all())
        for hyp, ctl in ((HM1, CM1), (HM2, CM2), (HM3, CM3)):
            mh, mc = F.slot_map_of(hyp), F.slot_map_of(ctl)
            fh = np.isfinite(d[mh["volume"]])
            for col in mc:
                fc = np.isfinite(d[mc[col]])
                ok_cov &= bool((fc <= fh).all())
            if ctl != CM3:
                ok_cov &= bool(np.array_equal(np.isfinite(d[mc["volume"]]), fh))
        n += int(d["known"].sum())
    check("11 every slot of every map is non-negative; each control slot is known only where its hypothesis is "
          "(equal for C-M1 and C-M2)", ok_nonneg and ok_cov and n > 0, f"known coin-hours {n}")


def t12_coverage(ud, minutes):
    inplay = RS.inplay_rows(ud)
    grid = ud.grid()
    a, b = int(grid.get_loc(COV_A)), int(grid.get_loc(COV_B))
    ip = {s: r[(r >= a) & (r <= b)] for s, r in inplay.items()}
    cov = RS.coverage(ud, store_of(minutes), NAMES, out_path=None, inplay=ip)
    t = cov["totals"]
    check("12a coverage: in-play hours counted, all 60 minutes / filled as zero / no row split, no tripwire",
          t["inplay_hours"] > 0 and t["unknown"] == 0 and t["filled_zero"] > 0 and t["all60"] > 0 and not cov["stop"],
          f"{t}")
    bad = dict(minutes)
    for s in NAMES[1:4]:                                          # three coins with every minute volume +1% in March
        x = minutes[s].copy()
        m = (x.index >= T("2021-03-01")) & (x.index < T("2021-04-01"))
        x.loc[m, "quote_volume"] = x.loc[m, "quote_volume"] * 1.01
        bad[s] = x
    cov2 = RS.coverage(ud, store_of(bad), NAMES, out_path=None, inplay=ip)
    check("12b tripwire: more than 0.5% of in-play coin-hours failing the guard sets the stop flag", cov2["stop"]
          and cov2["totals"]["guard_volume"] > 0, str(cov2["reasons"]))
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / "m1_coverage.json"
        p.write_text(json.dumps({"stop": True, "reasons": ["test"]}), encoding="ascii")
        try:
            RS.coverage_gate(p)
            refused = False
        except SystemExit:
            refused = True
        p.write_text(json.dumps({"stop": False, "reasons": []}), encoding="ascii")
        RS.coverage_gate(p)
        try:
            RS.coverage_gate(Path(td) / "absent.json")
            refused_absent = False
        except SystemExit:
            refused_absent = True
    rows = [{"program": "x", "label": "default", "status": "ok"} for _ in range(RS.CAP)]
    try:
        RS.budget_check(rows, HM1, "default", False)
        capped = False
    except SystemExit:
        capped = True
    try:
        RS.budget_check([], CM1, "default", False)
        ctl_refused = False
    except SystemExit:
        ctl_refused = True
    hyps = [s for s in RS.REGISTERED if RS.REGISTERED[s]["role"] == "hypothesis"]
    check("12c the runner refuses on the stop flag, without a coverage file, at the cap of 14, and a control before its "
          "hypothesis passed", refused and refused_absent and capped and ctl_refused and RS.CAP == 14 and len(hyps) == 3)


def t13_pipeline(ud, minutes):
    st = store_of(minutes)
    with tempfile.TemporaryDirectory() as td:
        log = Path(td) / "run_log.jsonl"
        row = RS.evaluate_and_log(HM1, "default", ud, st, log, stage1_cuts=3, check_memory=False, synthetic=True)
        row3 = RS.evaluate_and_log(HM3, "corner08", ud, st, log, stage1_cuts=3, check_memory=False, synthetic=True)
        rows = [json.loads(x) for x in log.read_text(encoding="ascii").splitlines() if x.strip()]
    r = row.get("readings") or {}
    ok = (len(rows) == 2 and row["status"] == "ok" and row["truncation_test"]["pass"] and row["stage1"]["ok"]
          and isinstance(r.get("dev_sharpe"), float) and "W1" in row["screen"]["items"]
          and all(v for k, v in row["study_hashes"].items() if v is not None) and row["study_hashes"].get("kp029/kp029_eval.py")
          and isinstance(row.get("minute_known_share_inplay"), float) and row["guard_tol"] == 0.001
          and row3["status"] == "ok" and row3["params"] == {"k": 6, "nb": 34} and "corner_ok" in row3)
    check("13a pipeline: kernel stage 1 + truncation test + every reading + the screen + one logged row with file "
          "hashes (default and a corner)", ok, f"status {row.get('status')}/{row3.get('status')} stage1 {row.get('stage1')} "
          f"dev {r.get('dev_sharpe')} minute known {row.get('minute_known_share_inplay')}")
    thr = (EV29.W2_PRE_COST == 1.85 and EV29.CONTROL_MARGIN == 0.5 and EV29.W1_DIRECTION_CHANGES == 30
           and EV29.W1_AVG_GROSS == 0.5 and EV29.W1_NAMES == 15 and EV29.W5_NEXT30 == 0.3 and EV29.W6_SPEED == 0.40
           and EV29.W7_STALE_MAX == 4 and EV29.W8_YEARS == 2)
    c2 = RS.REGISTERED[HM2]["corners"]
    corners = (c2["corner08"] == {"k": 6, "n": 22, "nb": 34} and c2["corner12"] == {"k": 8, "n": 34, "nb": 50}
               and RS.REGISTERED[HM1]["corners"]["corner12"] == {"k": 8, "nb": 50})
    ctl = EV.control_ok({"dev_sharpe": 1.5, "g4_dev_sharpe": 1.2}, {"dev_sharpe": 1.0, "g4_dev_sharpe": 0.8})
    ctl2 = EV.control_ok({"dev_sharpe": 1.5, "g4_dev_sharpe": 1.2}, {"dev_sharpe": 1.3, "g4_dev_sharpe": 1.1})
    check("13b the reused thresholds are KP-030's: W2 1.85, control margin 0.5 before costs (1.8 - 1.2 passes, 1.8 - "
          "1.5 fails), W1/W5..W8 as KP-029, corners by S10", thr and corners and ctl["pass"] and not ctl2["pass"])


def main():
    t1_ceiling()
    t2_csv()
    t3_pieces()
    t4_guard()
    ud, minutes = world()
    for fn in (t5_store, t6_isolation, t7_future_rows, t8_truncation, t9_missing_minute, t10_close_guard, t11_slots, t12_coverage,
               t13_pipeline):
        try:
            fn(ud, minutes)
        except Exception as e:                                   # a crash is a failure, shown in full
            traceback.print_exc()
            check(f"{fn.__name__} raised {type(e).__name__}", False)
    n_fail = sum(1 for _, ok, _ in RESULTS if not ok)
    print(f"{len(RESULTS) - n_fail} of {len(RESULTS)} checks passed")
    sys.exit(n_fail)


if __name__ == "__main__":
    main()
