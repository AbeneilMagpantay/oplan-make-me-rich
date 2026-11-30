"""KP-035, generation 8, round 1, stage 1: SYNTHETIC tests of the fetch rules, the parsers, the data rules, the margin
and the look-ahead guards. No request to any service (the client's network function is replaced by a stub), no
venue file, no real kernel data: made-up series and made-up archives only.

    .venv\\Scripts\\python.exe -I studies\\kp035\\g8_synthetic_tests.py

Synthetic core frames for BTCUSDT and ETHUSDT (KP-029's synthetic hourly generator, reused read-only, assembled by the
kernel's own omr.datasets.assemble_frame and liquidation_ratios; Binance's taker-buy share made to vary) and made-up
hourly flows of the two venues; scored by the study's real path (g8_parse, g8_store, g8_fields, g8_eval, g8_run, the
registered programs) and the kernel's interpreter, stage 1 and core engine. Each check prints PASS or FAIL; the exit
code is the number of failures.

  1 fetch plan    numbers; no HTX file after 2022-06-30 can be named; the binary search of the first file; the client
                  refuses every request outside the study BEFORE any network call
  2 client        (network stubbed) the route check: no expected-code file, tunnel not connected, a service giving
                  another country -> stop, nothing asked of a venue; the logs hold "own" / "not own" and no code; caps;
                  a refusal marks the host; the pace; a ranged read not honoured is closed unread
  3 HTX parser    a made-up daily zip (6 and 5 columns): hourly sums exact, rows outside the file's window and past the
                  ceiling dropped and counted, bad lines counted, CRC damage -> unreadable, chunked = whole
  4 Kraken        a made-up ZIP64 archive split into parts: the directory from the tail, the two entries by the name
                  rule, the stream across parts and segments STOPS at the ceiling (bytes after it never asked), hourly
                  sums exact, a cut-short request resumed, the revision digests; Range not honoured -> refused
  5 store         hourly files and manifests round trip; covered hours by the rules (HTX windows, Kraken days)
  6 door          R3 at the door: 36 missing days in, 37 out; a 14-day gap in, 15 out; R6 needs two venues
  7 alignment     row t reads venue hour t - 1 exactly; an hour no venue covers is unknown (never zero, never
                  repeated); one venue alone carries the hour (Q1 proposed); the scale reads hours <= h only
  8 units         one venue's sizes in other units (x 1000): slots and weights unchanged (Q2)
  9 the margin    with the kernel's engine (costs and funding off): venues whose flow leads Binance's price by ONE hour
                  earn nothing, by TWO hours they earn; with a deliberate one-row look-ahead the one-hour lead earns
 10 truncation    the study's truncation test passes on the honest path (H1, the control, the stale copy) and FAILS on
                  a deliberate look-ahead
 11 future rows   changing every kernel row and venue hour after a cut never changes a weight, raw value or known flag
                  at or before it
 12 missing hours one venue's outage takes no decision out; both venues out for 7 hours of one day take out exactly the
                  n = 28 decisions of the norm; the tripwire stops above 10%; Q1's other rule shown
 13 control       the control reads the kernel's frames unmodified and no venue hour
 14 pipeline      stage 1, truncation test, readings, the screen, one logged row; the budget and the order
 15 harness       the generation-6 program of the harness reads neither slot; the gates refuse as they must
 16 revision      the HTX and Kraken comparisons find a difference when there is one
 17 programs      parse with the constant probe; fields read; ranges hold 0.8 to 1.2 x the defaults; corners
"""
from __future__ import annotations

import io
import json
import math
import struct
import sys
import tempfile
import traceback
import zipfile
import zlib
from datetime import date, datetime, timedelta, timezone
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

import g8_client as G  # noqa: E402
import g8_eval as EV  # noqa: E402
import g8_fetch as FE  # noqa: E402
import g8_fields as F  # noqa: E402
import g8_parse as P  # noqa: E402
import g8_run as RS  # noqa: E402
import g8_store as ST  # noqa: E402
import synthetic_tests as S29  # noqa: E402   (KP-029's synthetic hourly generator, reused read-only)

UTC = timezone.utc
PROGS = HERE / "programs"
H1P, STALEP = "kp035_h1_flow_follow", "kp035_h1_flow_follow_stale"
RESULTS = []
HOUR = pd.Timedelta(hours=1)
BUILD_EXISTED = (ROOT / "_build" / "kp035").exists()
GRID = pd.date_range(pd.Timestamp(P.FLOOR), pd.Timestamp(P.CEIL) - HOUR, freq="h").as_unit("ns")


def check(name, cond, detail=""):
    RESULTS.append((name, bool(cond), detail))
    print(f"{'PASS' if cond else 'FAIL'}  {name}  {detail}")


def T(s):
    return pd.Timestamp(s, tz="UTC")


# ---------------------------------------------------------------- synthetic data
def kernel_world(seed=5, perturb_after=None):
    frames, liq = {}, {}
    for i, (s, p0) in enumerate(((C.CORE[0], 9000.0), (C.CORE[1], 200.0))):
        raw = S29.synth_perp("2019-08-01 00:00", C.DEV_END, seed * 10 + i, p0, 30.0)
        kl = raw["klines"].copy()
        trng = np.random.default_rng(seed * 13 + i)
        kl["taker_buy_volume"] = kl["volume"].to_numpy() * trng.uniform(0.35, 0.65, len(kl))
        if perturb_after is not None:
            m = kl.index > T(perturb_after)
            prng = np.random.default_rng(seed * 7 + i)
            f = np.exp(np.cumsum(0.03 * prng.standard_normal(int(m.sum()))))
            for col in ("open", "high", "low", "close"):
                kl.loc[m, col] = kl.loc[m, col].to_numpy() * f
            kl.loc[m, "taker_buy_volume"] = kl.loc[m, "volume"].to_numpy() * prng.uniform(0.2, 0.8, int(m.sum()))
        raw["klines"] = kl
        frames[s] = D.assemble_frame(raw, D.PROGRAM_EXTRA)
        liq[s] = D.liquidation_ratios(raw["klines"], raw["mark_klines"])
    return frames, liq


def venue_store(frames, seed=9, lead=0, htx_start=None, drop=(), drop_venue=None, perturb_after=None, htx_mult=1.0):
    """Made-up hourly flows of both venues for both coins on the grid. lead=L: each venue's taker-buy share in hour h
    encodes the kernel's own open-to-open return of the bar opening at h + L (venues that lead Binance). drop: hours
    made uncovered (for drop_venue only, or both venues). The random draws are the same whatever the flags."""
    rng = np.random.default_rng(seed)
    n = P.N_HOURS
    arrays = {}
    for coin, sym in (("BTC", C.CORE[0]), ("ETH", C.CORE[1])):
        o = frames[sym]["open"].reindex(GRID.tz_convert("UTC")).astype(np.float64)
        full_o = frames[sym]["open"].astype(np.float64)
        r = np.log(full_o.shift(-1) / full_o)
        for venue, base in (("htx", 5e5), ("kraken", 40.0)):
            zx = rng.standard_normal(n)
            zs = rng.standard_normal(n)
            x = base * np.exp(0.4 * zx) * (htx_mult if venue == "htx" else 1.0)
            if lead:
                rl = r.shift(-lead).reindex(GRID).to_numpy(dtype=np.float64)
                share = 0.5 + 0.2 * np.tanh(np.nan_to_num(rl, nan=0.0) / 0.012)
            else:
                share = np.clip(0.5 + 0.05 * zs, 0.05, 0.95)
            if perturb_after is not None:
                m = GRID > T(perturb_after)
                prng = np.random.default_rng(seed + (3 if venue == "htx" else 4) + (0 if coin == "BTC" else 10))
                x = np.where(m, x * prng.uniform(0.5, 2.0, n), x)
                share = np.where(m, prng.uniform(0.2, 0.8, n), share)
            cov = np.ones(n, dtype=bool)
            if venue == "htx" and htx_start is not None:
                cov &= GRID >= T(htx_start)
            if drop and (drop_venue is None or drop_venue == venue):
                cov &= ~GRID.isin(pd.DatetimeIndex(list(drop)).as_unit("ns"))
            buy, sell = x * share, x * (1.0 - share)
            arrays[(venue, coin)] = {"buy": np.where(cov, buy, 0.0), "sell": np.where(cov, sell, 0.0),
                                     "nbuy": np.where(cov, 100, 0).astype(np.int64),
                                     "nsell": np.where(cov, 100, 0).astype(np.int64), "covered": cov}
        del o
    return ST.DictStore(arrays)


def program(stem):
    return L.parse_file(PROGS / f"{stem}.omr")


def unit_of(prog, frames, store, which, params=None, shift_rows=0):
    sf = F.study_frames(frames, store, which, shift_rows=shift_rows)
    grid = PL.core_grid(sf, C.CORE)
    W, raw, kn = PL.unit_full(prog, params or L.default_params(prog), sf, C.CORE, sf[C.BTC], grid)
    return {"grid": grid, "W": W, "raw": raw, "known": kn, "frames": sf}


HOURLY = '''name = "g8test_hourly_flow"
family = "flow"
kind = "single"
hypothesis = "synthetic test program of the margin: follow the last venue hour's taker imbalance; never a hypothesis."
k = param(0.1, 0.05, 0.2)
signal = (taker_buy_volume + taker_buy_volume - volume) / volume / k
'''


# ---------------------------------------------------------------- 1. the fetch plan and the refusals
def t1_plan():
    pl = FE.plan()
    ok = (pl["htx"]["daily_files"] == [1460, 1944] and pl["htx"]["recheck_requests"] == 48
          and pl["htx"]["checksum_files_first_read_sample_only"] == [24, 27] and pl["htx"]["requests"] == [1548, 2035]
          and pl["kraken_api"]["requests"] == 20 and pl["caps_asked"] == G.CAPS
          and G.CAPS == {"htx": 2200, "kraken_archive": 80, "kraken_api": 30, "route": 600}
          and pl["htx"]["requests"][1] < G.CAPS["htx"])
    items = FE.htx_items({"BTC-USD": date(2020, 3, 26), "ETH-USD": date(2020, 4, 1)})
    ok &= max(d for d, _ in items) == date(2022, 6, 30) and len(items) == (827 + 821)
    refused = 0
    try:
        P.htx_url("BTC-USD", date(2022, 7, 1))
    except P.CeilingError:
        refused += 1
    bad = [("https://www.htx.com/data/data/trades/swap/daily/BTC-USD/BTC-USD-trades-2022-07-01.zip", "head"),
           ("https://www.htx.com/data?delimiter=/&prefix=data/trades/swap/daily/BTC-USD/", "file"),
           ("https://www.htx.com/data/data/trades/linear-swap/daily/BTC-USDT/BTC-USDT-trades-2021-01-01.zip", "file"),
           ("https://www.htx.com/data/data/trades/swap/daily/BTC-USD/ETH-USD-trades-2021-01-01.zip", "file"),
           ("https://www.htx.com/data/data/trades/swap/daily/BTC-USD/BTC-USD-trades-2021-01-01.zip", "checksum"),
           ("http://www.htx.com/data/data/trades/swap/daily/BTC-USD/BTC-USD-trades-2021-01-01.zip", "file"),
           ("https://assets.kraken.com/marketing/institutions/Kraken_Trades_Full.zip.part14", "range"),
           ("https://assets.kraken.com/marketing/institutions/Kraken_Trades_2026Q3.zip", "range"),
           ("https://assets.kraken.com/marketing/institutions/Kraken_Trades_Full.zip.part03", "file"),
           ("https://api.kraken.com/0/public/Trades?pair=XBTUSD&since=1656600000&count=1000", "data"),
           ("https://api.kraken.com/0/public/Trades?pair=XBTEUR&since=1600000000&count=1000", "data"),
           ("https://api.kraken.com/0/public/Trades?pair=XBTUSD&since=1600000000&count=500", "data"),
           ("https://api.kraken.com/0/public/OHLC?pair=XBTUSD&since=1600000000&count=1000", "data"),
           ("https://example.com/cdn-cgi/trace", "route")]
    for url, kind in bad:
        try:
            G.classify(url, kind)
        except SystemExit:
            refused += 1
    good = [("https://www.htx.com/data/data/trades/swap/daily/ETH-USD/ETH-USD-trades-2022-06-30.zip", "head", "htx"),
            ("https://www.htx.com/data/data/trades/swap/daily/BTC-USD/BTC-USD-trades-2021-01-01.CHECKSUM", "checksum",
             "htx"),
            ("https://assets.kraken.com/marketing/institutions/Kraken_Trades_Full.zip.part13", "range", "kraken_archive"),
            ("https://api.kraken.com/0/public/Trades?pair=ETHUSD&since=1594814400&count=1000", "data", "kraken_api")]
    acc = all(G.classify(u, k)["service"] == s for u, k, s in good)
    check("1a fetch plan (ruling G7): 1,460 to 1,944 HTX daily files, checksum files for the 24 sample files only (24 to "
          "27 with the name's probing), 48 re-read, HTX 1,548 to 2,035 requests under the cap of 2,200; 20 interface "
          "pages; the caps htx 2,200, kraken_archive 80, kraken_api 30, route 600; no HTX file after 2022-06-30 can be "
          "named; the client refuses 15 requests outside the study before any network call",
          ok and refused == 1 + len(bad) and acc, f"refused {refused} of {1 + len(bad)}; plan {pl['htx']}")
    probes_ok = True
    for first in (date(2019, 11, 2), date(2020, 3, 26), date(2020, 7, 1)):
        f, probes = FE.htx_first_day(lambda s, d: 200 if d >= first else 404, "BTC-USD")
        probes_ok &= f == first and len(probes) <= 8
    try:
        FE.htx_first_day(lambda s, d: 500, "BTC-USD")
        probes_ok = False
    except SystemExit:
        pass
    check("1b HTX's first file by HEAD: a binary search finds it in at most 8 requests between 2019-11-01 and "
          "2020-07-01; any other status stops", probes_ok)


# ---------------------------------------------------------------- 2. the client, network stubbed
class FakeNet:
    def __init__(self):
        self.calls, self.country, self.country2, self.warp_on = [], "ZZ", None, True
        self.status_for, self.range_status, self.range_total, self.fed = {}, 206, None, 0

    def __call__(self, url, headers, handler, method="GET", check=None):
        self.calls.append((url, dict(headers or {}), method))
        out = {"status": 200, "headers": {}, "body": None, "bytes": 0, "error": None, "stopped": False,
               "refused_unread": None, "cert_fail": False}
        if "cdn-cgi/trace" in url:
            body = f"fl=1\nip=0.0.0.0\nloc={self.country}\nwarp={'on' if self.warp_on else 'off'}\n".encode()
        elif "ipinfo.io" in url:
            body = json.dumps({"ip": "0.0.0.0", "country": self.country2 or self.country}).encode()
        elif url in self.status_for:
            out["status"] = self.status_for[url]
            body = b""
        elif "assets.kraken.com" in url:
            a, b = (int(x) for x in headers["Range"].split("=")[1].split("-"))
            part = int(url[-2:])
            total = self.range_total or G.PART_SIZES[part]
            out["status"] = self.range_status
            out["headers"] = {"content-range": f"bytes {a}-{b}/{total}"}
            if check is not None:
                why = check(out["status"], out["headers"])
                if why:
                    out["refused_unread"] = why
                    return out
            body = bytes(b - a + 1)
        else:
            body = b"ok"
        if handler is None:
            out["body"], out["bytes"] = body, len(body)
        else:
            handler(body)
            self.fed += len(body)
            out["bytes"] = len(body)
        return out


def _client_reset(tmp: Path, net: FakeNet):
    G.BUILD = tmp
    G._STATE.update(loaded=False, counts={}, last_end={}, n=0, route_at=None)
    G._fetch = net
    G._warp_status = lambda: "Status update: Connected\nNetwork: healthy\n"


def t2_client():
    saved = (G.BUILD, G._fetch, G._warp_status, G.PACE, G.NET_WAIT)
    try:
        G.PACE, G.NET_WAIT = 0.0, 0.0
        url = "https://www.htx.com/data/data/trades/swap/daily/BTC-USD/BTC-USD-trades-2021-01-01.zip"
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td) / "kp035"
            net = FakeNet()
            _client_reset(tmp, net)
            stops = 0
            try:                                                  # no expected-code file
                G.get(url, "head", "t")
            except SystemExit:
                stops += 1
            no_req_1 = len(net.calls) == 0
            tmp.mkdir(parents=True, exist_ok=True)
            (tmp / "own_country.txt").write_text("ZZ\n", encoding="ascii")
            st, h, body, row = G.get(url, "head", "t")
            ok_own = st == 200 and [c[0] for c in net.calls][-1] == url
            net.country2 = "YY"                                   # the two services disagree / another country
            G._STATE["route_at"] = None
            n0 = len(net.calls)
            try:
                G.get(url, "head", "t")
            except SystemExit:
                stops += 1
            no_venue_2 = all("htx.com" not in c[0] for c in net.calls[n0:])
            net.country2 = None
            G._warp_status = lambda: "Status update: Disconnected\n"
            G._STATE["route_at"] = None
            n1 = len(net.calls)
            try:
                G.get(url, "head", "t")
            except SystemExit:
                stops += 1
            no_req_3 = len(net.calls) == n1
            G._warp_status = lambda: "Status update: Connected\n"
            net.warp_on = False                                   # trace shows the tunnel off
            G._STATE["route_at"] = None
            try:
                G.get(url, "head", "t")
            except SystemExit:
                stops += 1
            net.warp_on = True
            rlog = (tmp / "route_log.jsonl").read_text(encoding="ascii")
            qlog = (tmp / "requests_log.jsonl").read_text(encoding="ascii")
            kinds = [json.loads(x)["country"] for x in rlog.splitlines()]
            no_code = ("ZZ" not in rlog and "YY" not in rlog and "ZZ" not in qlog and "YY" not in qlog
                       and "0.0.0.0" not in qlog)
            check("2a the route check: without the expected-code file, with another country, with the tunnel not "
                  "connected or off in the trace -> stop, nothing asked of the venue; the logs say only own / not own "
                  "and hold no code and no address", stops == 4 and no_req_1 and ok_own and no_venue_2 and no_req_3
                  and kinds == ["own", "not own", "not own", "not own"] and no_code, f"route log {kinds}")
            # caps, refusals, pace, kinds
            G._STATE["route_at"] = None
            G._STATE["counts"]["htx"] = G.CAPS["htx"]
            capped = False
            try:
                G.get(url, "head", "t")
            except SystemExit:
                capped = True
            G._STATE["counts"]["htx"] = 0
            u403 = "https://www.htx.com/data/data/trades/swap/daily/BTC-USD/BTC-USD-trades-2021-01-02.zip"
            net.status_for[u403] = 403
            ref = 0
            for _ in range(2):
                try:
                    G.get(u403, "file", "t", handler=lambda b: None)
                except SystemExit:
                    ref += 1
            marked = "www.htx.com" in G.refused()
            calls_403 = sum(1 for c in net.calls if c[0] == u403)
            check("2b the client: the cap stops before a request; a refusal (403) marks the host and nothing more is "
                  "asked of it", capped and ref == 2 and marked and calls_403 == 1)
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td) / "kp035"
            net = FakeNet()
            _client_reset(tmp, net)
            tmp.mkdir(parents=True)
            (tmp / "own_country.txt").write_text("ZZ", encoding="ascii")
            got = bytearray()
            r1 = G.get_range(13, 100, 199, got.extend, "t")
            ok1 = r1["status"] == 206 and len(got) == 100 and net.calls[-1][1].get("Range") == "bytes=100-199"
            closed = 0
            net.range_status = 200
            fed0 = net.fed
            try:
                G.get_range(13, 0, 99, got.extend, "t")
            except SystemExit:
                closed += 1
            net.range_status, net.range_total = 206, 123
            try:
                G.get_range(13, 0, 99, got.extend, "t")
            except SystemExit:
                closed += 1
            unread = net.fed == fed0
            bad_kind = False
            try:
                G.get("https://assets.kraken.com/marketing/institutions/Kraken_Trades_Full.zip.part00", "range", "t")
            except SystemExit:
                bad_kind = True
            headers_only = all(set(c[1]) <= {"Range"} for c in net.calls)
            check("2c ranged reads: the asked range is read; an answer that does not honour it (200, or another size) "
                  "is closed before any byte is read; no ranged read outside get_range; no header but Range",
                  ok1 and closed == 2 and unread and bad_kind and headers_only)
        # the pace (5 s between the end of one request and the next to the same host)
        G.PACE = 5.0
        slept = []
        real_sleep = G.time.sleep
        G.time.sleep = lambda s: slept.append(s)
        try:
            G._STATE["last_end"]["www.htx.com"] = G.time.time() - 1.0
            G._wait_pace("www.htx.com")
        finally:
            G.time.sleep = real_sleep
        check("2d the pace: a request 1 s after the last one to the same host waits about 4 s more",
              len(slept) == 1 and 3.9 < slept[0] < 4.6, str(slept))
    finally:
        G.BUILD, G._fetch, G._warp_status, G.PACE, G.NET_WAIT = saved
        G._STATE.update(loaded=False, counts={}, last_end={}, n=0, route_at=None)


# ---------------------------------------------------------------- 3. HTX
def _htx_rows(day, rng, n=2000, ncol=6, extra_outside=8, bad=2):
    lo, hi = P.htx_window_ms(day)
    ts = np.sort(rng.integers(lo, hi, n))
    amt = rng.integers(1, 500, n)
    side = np.where(rng.random(n) < 0.47, "buy", "sell")
    rows = []
    for i in range(n):
        q = f"{amt[i] * 100 / 35000.0:.10f}"
        cols = [str(1000 + i), str(int(ts[i])), "35000.1", str(int(amt[i]))] + ([q] if ncol == 6 else []) + [side[i]]
        rows.append(",".join(cols))
    outside = []
    for j in range(extra_outside):
        t = lo - 1000 * (j + 1) if j < 5 else hi + 1000 * j
        cols = [str(9000 + j), str(t), "35000.1", "3"] + (["0.0001"] if ncol == 6 else []) + ["buy"]
        outside.append(",".join(cols))
    badl = []
    for j in range(bad):
        cols = [str(9500 + j), str(int(ts[j])), "35000.1", "abc" if j == 0 else "4"] + (["0.1"] if ncol == 6 else []) \
            + ["x" if j else "buy"]
        badl.append(",".join(cols))
    exp_buy, exp_sell = np.zeros(24), np.zeros(24)
    h = (ts - lo) // P.HOUR_MS
    np.add.at(exp_buy, h[side == "buy"], amt[side == "buy"].astype(float))
    np.add.at(exp_sell, h[side == "sell"], amt[side == "sell"].astype(float))
    text = "\n".join(rows[:100] + outside + badl + rows[100:]) + "\n"
    return text.encode("ascii"), exp_buy, exp_sell, n


def _zip_of(name: str, text: bytes) -> bytes:
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr(name, text)
    return b.getvalue()


def t3_htx():
    rng = np.random.default_rng(3)
    day = date(2021, 6, 15)
    ok = True
    details = []
    for ncol in (6, 5):
        text, eb, es, n = _htx_rows(day, rng, ncol=ncol)
        data = _zip_of(f"BTC-USD-trades-{day}.csv", text)
        h = P.HtxFile("BTC-USD", day)
        i = 0
        while i < len(data):                                    # random chunk sizes, as from the network
            j = i + int(rng.integers(1, 9000))
            h(data[i:j])
            i = j
        r = h.result()
        got_b = np.array([x[1] for x in r["hours"]])
        got_s = np.array([x[2] for x in r["hours"]])
        nb = sum(x[3] for x in r["hours"]) + sum(x[4] for x in r["hours"])
        one = (r["outcome"] == "kept" and r["rows_kept"] == n and r["outside_window"] == 8 and r["bad_rows"] == 2
               and np.allclose(got_b, eb, rtol=0, atol=1e-9) and np.allclose(got_s, es, rtol=0, atol=1e-9)
               and len(r["hours"]) == 24 and r["ncol"] == ncol and r["entry_name_expected"]
               and r["sha256"] == P.reduce_htx_zip(data, "BTC-USD", day)["sha256"] and nb == n
               and r["window_hours"][1] - r["window_hours"][0] == 24)
        ok &= one
        details.append(f"{ncol} cols kept {r['rows_kept']} outside {r['outside_window']} bad {r['bad_rows']}")
    # the last DEV file: a row stamped past the ceiling is dropped and counted
    d2 = date(2022, 6, 30)
    text, _, _, n2 = _htx_rows(d2, rng, n=300, extra_outside=0, bad=0)
    late = f"99999,{P.CEIL_MS + 5000},20000.0,7,0.01,buy\n".encode("ascii")
    r2 = P.reduce_htx_zip(_zip_of(f"BTC-USD-trades-{d2}.csv", text + late), "BTC-USD", d2)
    ok_ceiling = r2["past_ceiling"] == 1 and r2["outside_window"] == 0 and r2["rows_kept"] == n2 \
        and r2["last"] < "2022-06-30T16:00:00"
    # CRC damage
    data = bytearray(_zip_of(f"BTC-USD-trades-{day}.csv", text))
    k = data.find(b"PK\x01\x02")
    data[k // 2] ^= 0xFF
    r3 = P.reduce_htx_zip(bytes(data), "BTC-USD", day)
    # too many bad lines
    junk = b"\n".join(b"1,2,3,x,y,z" for _ in range(50)) + b"\n"
    r4 = P.reduce_htx_zip(_zip_of(f"BTC-USD-trades-{day}.csv", text[:2000].rsplit(b"\n", 1)[0] + b"\n" + junk),
                          "BTC-USD", day)
    ck = P.parse_checksum(b"3f" * 32 + b"  BTC-USD-trades-2021-06-15.zip\n")
    check("3 HTX: hourly sums exact for 6 and 5 columns; rows outside the file's window (8) and bad lines (2) dropped "
          "and counted; a row past the ceiling dropped and counted; chunked bytes = whole; CRC damage and >1% bad lines "
          "-> unreadable; checksum parsed", ok and ok_ceiling and r3["outcome"] == "unreadable"
          and r4["outcome"] == "unreadable" and ck == "3f" * 32, "; ".join(details))


# ---------------------------------------------------------------- 4. Kraken's archive
def make_zip64(entries) -> bytes:
    out, cd = bytearray(), bytearray()
    for name, data in entries:
        comp = zlib.compressobj(6, zlib.DEFLATED, -15)
        c = comp.compress(data) + comp.flush()
        crc = zlib.crc32(data) & 0xFFFFFFFF
        off = len(out)
        nb = name.encode("ascii")
        ex_l = struct.pack("<HHQQ", 1, 16, len(data), len(c))
        out += struct.pack("<IHHHHHIIIHH", P.LFH_SIG, 45, 0, 8, 0, 0, crc, 0xFFFFFFFF, 0xFFFFFFFF, len(nb), len(ex_l))
        out += nb + ex_l + c
        ex_c = struct.pack("<HHQQQ", 1, 24, len(data), len(c), off)
        cd += struct.pack("<IHHHHHHIIIHHHHHII", P.CDH_SIG, 45, 45, 0, 8, 0, 0, crc, 0xFFFFFFFF, 0xFFFFFFFF, len(nb),
                          len(ex_c), 0, 0, 0, 0, 0xFFFFFFFF) + nb + ex_c
    cd_off = len(out)
    out += cd
    z64 = len(out)
    n = len(entries)
    out += struct.pack("<IQHHIIQQQQ", P.Z64_EOCD_SIG, 44, 45, 45, 0, 0, n, n, len(cd), cd_off)
    out += struct.pack("<IIQI", P.Z64_LOC_SIG, 0, z64, 1)
    out += struct.pack("<IHHHHIIH", P.EOCD_SIG, 0xFFFF, 0xFFFF, 0xFFFF, 0xFFFF, 0xFFFFFFFF, 0xFFFFFFFF, 0)
    return bytes(out)


def kraken_csv(rng, w0, n_pre=6000, n_post=12000):
    t_pre = np.sort(np.r_[rng.uniform(P.FLOOR_S - 10 * 86400, P.CEIL_S, n_pre), w0 + rng.uniform(0, 7000, 400)])
    t_post = np.sort(rng.uniform(P.CEIL_S, P.CEIL_S + 200 * 86400, n_post))
    t = np.r_[t_pre, t_post]
    vol = rng.uniform(0.001, 3.0, len(t))
    side = np.where(rng.random(len(t)) < 0.5, "b", "s")
    otype = np.where(rng.random(len(t)) < 0.6, "l", "m")
    lines = ["timestamp,price,volume,type,order_type,misc,trade_id"]
    for i in range(len(t)):
        lines.append(f"{t[i]:.4f},{30000 + i % 97}.{i % 10}0000,{vol[i]:.8f},{side[i]},{otype[i]},,{100000 + i}")
    return ("\n".join(lines) + "\n").encode("ascii"), t, vol, side, otype


class FakeParts:
    def __init__(self, blob, sizes):
        self.parts, s = [], 0
        for z in sizes:
            self.parts.append(blob[s:s + z])
            s += z
        self.sizes, self.calls, self.fail_once, self.status = sizes, [], None, 206

    def __call__(self, part, first, last, handler):
        self.calls.append((part, first, last))
        if self.status != 206:
            return {"status": self.status, "bytes": 0, "stopped": False, "error": None}
        data = self.parts[part][first:last + 1]
        n, stopped = 0, False
        cut = None
        if self.fail_once is not None and len(self.calls) == self.fail_once:
            cut = len(data) // 2
            self.fail_once = None
        step = 4096
        for i in range(0, len(data) if cut is None else cut, step):
            b = data[i:min(i + step, len(data) if cut is None else cut)]
            n += len(b)
            try:
                handler(b)
            except Exception as e:  # noqa: BLE001
                if getattr(e, "stop_stream", False):
                    stopped = True
                    break
                raise
        return {"status": 206, "bytes": n, "stopped": stopped, "error": "reset" if cut is not None else None}


def t4_kraken():
    rng = np.random.default_rng(4)
    w0 = P.KRAKEN_SAMPLE[3]
    ents, truth = [], {}
    for name, coin in (("MANIFEST.json", None), ("Kraken_Trades/XBTUSD.csv", "BTC"), ("Kraken_Trades/XBTEUR.csv", None),
                       ("Kraken_Trades/ETHUSD.csv", "ETH")):
        if coin is None:
            ents.append((name, b'{"build": "made up"}\n' if name.endswith("json") else kraken_csv(rng, w0, 500, 500)[0]))
            continue
        text, t, vol, side, otype = kraken_csv(rng, w0)
        ents.append((name, text))
        truth[coin] = (t, vol, side)
    blob = make_zip64(ents)
    valid_zip = all(zipfile.ZipFile(io.BytesIO(blob)).read(n) == d for n, d in ents)
    psize = 150_000
    sizes = tuple([psize] * (len(blob) // psize) + ([len(blob) % psize] if len(blob) % psize else []))
    src = FakeParts(blob, sizes)
    d = P.read_directory(src, sizes)
    chosen = P.choose_entries(d["entries"])
    dir_calls = len(src.calls)
    ok = valid_zip and d["zip64"] and len(d["entries"]) == 4 and chosen["BTC"]["name"].endswith("XBTUSD.csv") \
        and chosen["ETH"]["name"].endswith("ETHUSD.csv") and dir_calls <= 5
    det = [f"archive {len(blob)} bytes in {len(sizes)} parts; directory requests {dir_calls}"]
    for coin in ("BTC", "ETH"):
        e = chosen[coin]
        end = P.entry_end(d["entries"], e, d["cd_offset"])
        red = P.KrakenReducer(sample_starts=(w0,))
        src.calls = []
        if coin == "ETH":
            src.fail_once = 2                                    # the second request is cut short: resumed
        res = P.stream_entry(src, e, end, red, seg=60_000, sizes=sizes, piece=4096)
        starts = P.part_starts(sizes)
        max_byte = max(starts[p] + b for p, a, b in src.calls)
        t, vol, side = truth[coin]
        keep = (t >= P.FLOOR_S) & (t < P.CEIL_S)
        h = ((t[keep] - P.FLOOR_S) // 3600).astype(np.int64)
        eb = np.bincount(h[side[keep] == "b"], weights=vol[keep][side[keep] == "b"], minlength=P.N_HOURS)
        es = np.bincount(h[side[keep] == "s"], weights=vol[keep][side[keep] == "s"], minlength=P.N_HOURS)
        days = np.zeros(P.N_DAYS, dtype=bool)
        days[((t[keep] - P.FLOOR_S) // 86400).astype(np.int64)] = True
        s = red.summary()
        one = (np.allclose(red.buy, eb, rtol=1e-9, atol=1e-6) and np.allclose(red.sell, es, rtol=1e-9, atol=1e-6)
               and s["rows_kept"] == int(keep.sum()) and s["rows_before_floor"] == int((t < P.FLOOR_S).sum())
               and s["reached_ceiling"] and 0 < s["rows_past_ceiling_seen_and_dropped"] <= 4096 // 40
               and max_byte < end - 1 and np.array_equal(red.days, days) and s["bad_rows"] == 0
               and s["out_of_order"] == 0 and len(red.samples[w0]) >= 400 and s["header_ok"])
        if coin == "ETH":
            one &= res["resumed"] == 1
        ok &= one
        det.append(f"{coin}: kept {s['rows_kept']}, seen past the ceiling {s['rows_past_ceiling_seen_and_dropped']}, "
                   f"requests {res['requests']}, resumed {res['resumed']}, last byte asked {max_byte} of entry end {end}")
    src.status = 200
    refused = False
    try:
        P.read_directory(src, sizes)
    except ValueError:
        refused = True
    bad_method = False
    nb = b"Kraken_Trades/XBTUSD.csv"
    hdr = struct.pack("<IHHHHHIIIHH", P.LFH_SIG, 20, 0, 9, 0, 0, 0, 0, 0, len(nb), 0) + nb
    try:
        P.EntryStream({"name": nb.decode(), "method": 9, "csize": 0}, P.KrakenReducer()).feed(hdr + b"xx")
    except ValueError as e:
        bad_method = "method 9" in str(e)
    check("4 Kraken: the ZIP64 directory from the tail; the two pairs by the name rule; each stream crosses parts and "
          "segments, STOPS at the first row at or after 2022-07-01 (no byte after it asked; at most one piece of rows "
          "seen past it, counted), hourly sums and days exact, rows before the floor counted, a cut-short request "
          "resumed; a read that is not 206 refused; an unknown compression refused",
          ok and refused and bad_method, " | ".join(det))
    return truth, blob


# ---------------------------------------------------------------- 5. the store
def t5_store():
    with tempfile.TemporaryDirectory() as td:
        b = Path(td) / "kp035"
        Lo = ST.layout(b)
        rng = np.random.default_rng(5)
        expect = {}
        for sym in ("BTC-USD", "ETH-USD"):
            for d in (date(2021, 3, 1), date(2021, 3, 2), date(2021, 3, 4)):
                lo, hi = P.htx_window_ms(d)
                h0 = (lo - P.FLOOR_MS) // P.HOUR_MS
                hours = [(h0 + j, float(rng.uniform(1, 9)), float(rng.uniform(1, 9)), 3, 4) for j in range(24)]
                ST.write_htx_day(b, sym, d, hours)
                ST.append_jsonl(Lo["manifest_htx"], {"symbol": sym, "day": d.isoformat(), "outcome": "kept",
                                                     "window_hours": [int(h0), int(h0 + 24)]})
                expect[(sym, d)] = hours
            ST.append_jsonl(Lo["manifest_htx"], {"symbol": sym, "day": "2021-03-03", "outcome": "missing"})
        red = P.KrakenReducer(sample_starts=())
        red.buy[100], red.sell[100], red.nbuy[100], red.days[4] = 1.5, 2.5, 7, True
        for coin in ("BTC", "ETH"):
            ST.write_kraken_pair(b, coin, red)
        vs = ST.VenueStore(b)
        a = vs.hours("htx", "BTC")
        hrs = expect[("BTC-USD", date(2021, 3, 2))]
        ok = (all(a["buy"][h] == bb and a["sell"][h] == ss for h, bb, ss, _, _ in hrs)
              and int(a["covered"].sum()) == 72 and vs.days_present("htx", "BTC") == {date(2021, 3, 1), date(2021, 3, 2),
                                                                                     date(2021, 3, 4)})
        k = vs.hours("kraken", "ETH")
        ok &= (k["buy"][100] == 1.5 and k["sell"][100] == 2.5 and int(k["covered"].sum()) == 24
               and bool(k["covered"][4 * 24:5 * 24].all()) and vs.complete())
        check("5 store: hourly files and manifests round trip exactly; HTX covers the 24 hours of each kept file's window, "
              "a missing file none; Kraken covers the days with a kept row", ok)


# ---------------------------------------------------------------- 6. the door
def t6_door():
    allday = [P.DOOR_FIRST + timedelta(days=i) for i in range(730)]
    spread36 = set(allday) - {allday[i] for i in range(0, 730, 20)[:36]}
    spread37 = set(allday) - {allday[i] for i in range(0, 730, 19)[:37]}
    gap14 = set(allday) - set(allday[100:114])
    gap15 = set(allday) - set(allday[100:115])
    r = [P.door(x) for x in (spread36, spread37, gap14, gap15)]
    ok = [x["in"] for x in r] == [True, False, True, False] and r[0]["missing"] == 36 and r[1]["missing"] == 37 \
        and r[2]["longest_gap_days"] == 14 and r[3]["longest_gap_days"] == 15
    # R6 through the runner's door on a store where HTX misses 40 days
    with tempfile.TemporaryDirectory() as td:
        b = Path(td) / "kp035"
        Lo = ST.layout(b)
        for sym in ("BTC-USD", "ETH-USD"):
            for i, d in enumerate(allday):
                if sym == "BTC-USD" and 300 <= i < 340:
                    ST.append_jsonl(Lo["manifest_htx"], {"symbol": sym, "day": d.isoformat(), "outcome": "missing"})
                    continue
                lo, _ = P.htx_window_ms(d)
                h0 = (lo - P.FLOOR_MS) // P.HOUR_MS
                ST.write_htx_day(b, sym, d, [(h0 + j, 1.0, 1.0, 1, 1) for j in range(24)])
                ST.append_jsonl(Lo["manifest_htx"], {"symbol": sym, "day": d.isoformat(), "outcome": "kept",
                                                     "window_hours": [int(h0), int(h0 + 24)]})
        red = P.KrakenReducer(sample_starts=())
        red.days[:] = True
        for coin in ("BTC", "ETH"):
            ST.write_kraken_pair(b, coin, red)
        res = RS.door(build=b, out_path=None)
    ok2 = res["stop"] and res["venues_in"] == 1 and not res["venues"]["htx"]["in"] and res["venues"]["kraken"]["in"]
    check("6 the door (R3, R6): 36 missing days of 730 in, 37 out; a gap of 14 days in, 15 out; one venue out leaves one "
          "venue and stops the study", ok and ok2, str(res["reasons"])[:160])


# ---------------------------------------------------------------- 7. alignment
def _encoded_store(drop_both=(), drop_one=(), eps=1e-7):
    n = P.N_HOURS
    k = np.arange(n, dtype=np.float64)
    arrays = {}
    for coin in ("BTC", "ETH"):
        for venue in ("htx", "kraken"):
            cov = np.ones(n, dtype=bool)
            for h in drop_both:
                cov[F._grid_pos(h)] = False
            if venue == "htx":
                for h in drop_one:
                    cov[F._grid_pos(h)] = False
            share = 0.5 + eps * k
            x = np.full(n, 10.0 if venue == "htx" else 0.3)
            arrays[(venue, coin)] = {"buy": np.where(cov, x * share, 0.0), "sell": np.where(cov, x * (1 - share), 0.0),
                                     "nbuy": np.ones(n, dtype=np.int64), "nsell": np.ones(n, dtype=np.int64),
                                     "covered": cov}
    return ST.DictStore(arrays)


def t7_alignment():
    eps = 1e-7
    idx = pd.date_range(T("2019-10-20 00:00"), T("2020-06-01 00:00"), freq="h").as_unit("ns")
    frames = {s: pd.DataFrame({"close": np.ones(len(idx)), "volume": np.ones(len(idx)),
                               "taker_buy_volume": np.ones(len(idx))}, index=idx) for s in C.CORE}
    st = _encoded_store(eps=eps)
    cols = F.slot_columns(frames, st, "hypothesis")
    vol, tb = cols[C.CORE[1]]
    hp = pd.Series(np.round((tb / vol - 0.5) / eps), index=idx)
    k = pd.Series((idx.asi8 - P.FLOOR_MS * 1_000_000) // F.HOUR_NS, index=idx)
    known = np.isfinite(vol)
    first_known = idx[known][0]
    ok_a = bool((hp[known] == k[known] - 1).all()) and first_known == T("2019-11-01 00:00") + (F.SCALE_MIN) * HOUR
    gap_both = [T("2020-02-10 05:00")]
    gap_one = [T("2020-03-10 07:00")]
    st2 = _encoded_store(drop_both=gap_both, drop_one=gap_one, eps=eps)
    det = F.detail(frames, st2)[C.CORE[1]]
    c2 = F.slot_columns(frames, st2, "hypothesis")[C.CORE[1]]
    s_v = pd.Series(c2[0], index=idx)
    s_b = pd.Series(c2[1], index=idx)
    nv = pd.Series(det["n_venues"], index=idx)
    r_both = T("2020-02-10 06:00")                 # reads the hour no venue covers
    r_one = T("2020-03-10 08:00")                  # reads the hour only Kraken covers
    ok_b = (np.isnan(s_v[r_both]) and np.isnan(s_b[r_both]) and np.isfinite(s_v[r_both + HOUR])
            and np.isfinite(s_v[r_both - HOUR]) and nv[r_one] == 1 and np.isfinite(s_v[r_one])
            and round((s_b[r_one] / s_v[r_one] - 0.5) / eps) == k[r_one] - 1)
    zero = bool(np.nanmin(c2[0]) > 0)
    # the scale reads hours <= h only: change every venue hour after h0, values at hours <= h0 unchanged
    h0 = F._grid_pos(T("2020-04-01 12:00"))
    a = F.aggregate(st, "ETH")
    arr = {kk: {f: v.copy() for f, v in vv.items()} for kk, vv in st._arr.items()}
    for kk in arr:
        arr[kk]["buy"][h0 + 1:] *= 3.0
        arr[kk]["sell"][h0 + 1:] *= 0.2
    b2 = F.aggregate(ST.DictStore(arr), "ETH")
    ok_c = bool(np.array_equal(a["V"][:h0 + 1], b2["V"][:h0 + 1], equal_nan=True)
                and np.array_equal(a["B"][:h0 + 1], b2["B"][:h0 + 1], equal_nan=True)
                and not np.array_equal(a["V"][h0 + 1:], b2["V"][h0 + 1:]))
    req = F.aggregate(st2, "ETH", require_all=True)
    ok_d = (not req["known"][F._grid_pos(gap_one[0])]) and F.aggregate(st2, "ETH")["known"][F._grid_pos(gap_one[0])]
    check("7a alignment: kernel row t reads venue hour t - 1 exactly (venue hour h first trades at the open of h + 2); "
          "the first known row follows the scale's 168 hours", ok_a, f"first known {first_known}")
    check("7b an hour no venue covers is unknown (never zero, never repeated: the next row is known again); an hour one "
          "venue covers is carried by it alone (Q1 proposed; the other rule makes it unknown)", ok_b and zero and ok_d)
    check("7c the scale reads venue hours <= h only: every hour after h changed, every value at or before h unchanged",
          ok_c)


def t8_units(frames):
    a = venue_store(frames)
    b = venue_store(frames, htx_mult=1000.0)
    ca, cb = F.slot_columns(frames, a, "hypothesis"), F.slot_columns(frames, b, "hypothesis")
    rel = max(float(np.nanmax(np.abs(ca[s][j] / cb[s][j] - 1.0))) for s in C.CORE for j in (0, 1))
    prog = program(H1P)
    ua, ub = unit_of(prog, frames, a, "hypothesis"), unit_of(prog, frames, b, "hypothesis")
    dw = float(np.nanmax(np.abs(ua["W"] - ub["W"])))
    check("8 units (Q2): one venue's sizes x 1000 (another unit) leave the slots (relative 1e-12) and the weights (1e-9) "
          "unchanged: each venue counts in units of its own norm", rel < 1e-12 and dw < 1e-9
          and np.array_equal(ua["known"], ub["known"]), f"max relative slot change {rel:.1e}, weight change {dw:.1e}")


def t9_margin(frames, liq):
    prog = L.parse(HOURLY, "g8test_hourly_flow")
    out = {}
    for name, lead, shift in (("lead 1 h", 1, 0), ("lead 2 h", 2, 0), ("lead 1 h, look-ahead", 1, 1)):
        st = venue_store(frames, lead=lead)
        u = unit_of(prog, frames, st, "hypothesis", shift_rows=shift)
        mk = PL.Market(u["frames"], liq, u["grid"], C.CORE)
        s, e = mk.pos(C.DEV_START), mk.pos(C.DEV_END)
        run = mk.run(u["W"], s, e, cost_mult=0.0, pay=0.0, recv=0.0)
        out[name] = EV._f(PL.dev_sharpe_of(run))
    ok = abs(out["lead 1 h"]) < 2.0 and out["lead 2 h"] > 10.0 and out["lead 1 h, look-ahead"] > 10.0
    check("9 the margin with the kernel's engine (no costs, no funding): venues whose flow leads Binance's price by one "
          "hour earn nothing, by two hours they earn; a deliberate one-row look-ahead makes the one-hour lead earn",
          ok, str(out))


def t10_truncation(frames, store):
    grid = PL.core_grid(frames, C.CORE)
    cuts = EV.truncation_cuts(grid, np.random.default_rng(1))
    for stem, which in ((H1P, "hypothesis"), (H1P, "control"), (STALEP, "hypothesis")):
        prog = program(stem)
        base = unit_of(prog, frames, store, which)
        r = EV.truncation_test(prog, L.default_params(prog), frames, store, which, base, cuts)
        live = int(base["known"].any(axis=1).sum())
        check(f"10a truncation test passes on the honest path ({stem}, {which})", r["pass"] and live > 0,
              f"{len(r['cuts'])} cuts, known rows {live}")
    prog = program(H1P)
    leak = unit_of(prog, frames, store, "hypothesis", shift_rows=1)
    c = int(grid.get_loc(T("2021-05-19 23:00")))
    r2 = EV.truncation_test(prog, L.default_params(prog), frames, store, "hypothesis", leak, [c], shift_rows=1)
    check("10b truncation test FAILS on a deliberate one-row look-ahead at a decision bar (it can fail)", not r2["pass"],
          str(r2["cuts"]))
    hp = L.parse(HOURLY, "g8test_hourly_flow")
    hb = unit_of(hp, frames, store, "hypothesis", shift_rows=1)
    c2 = int(grid.get_loc(T("2021-05-19 13:00")))
    r3 = EV.truncation_test(hp, L.default_params(hp), frames, store, "hypothesis", hb, [c2], shift_rows=1)
    check("10c truncation test FAILS on the same look-ahead at a mid-day cut for an hourly program", not r3["pass"],
          str(r3["cuts"]))


def t11_future_rows(frames, store):
    prog = program(H1P)
    base = unit_of(prog, frames, store, "hypothesis")
    grid = base["grid"]
    for cut in ("2020-09-06 23:00", "2021-06-17 05:00", "2022-02-03 22:00"):
        fp, _ = kernel_world(perturb_after=cut)
        sp = venue_store(fp, perturb_after=cut)
        mod = unit_of(prog, fp, sp, "hypothesis")
        c = int(grid.get_loc(T(cut)))
        same = (np.array_equal(base["W"][:c + 1], mod["W"][:c + 1]) and np.array_equal(base["known"][:c + 1],
                mod["known"][:c + 1]) and np.array_equal(base["raw"][:c + 1], mod["raw"][:c + 1], equal_nan=True))
        later = not np.array_equal(base["W"][c + 1:], mod["W"][c + 1:])
        check(f"11 future rows: every kernel row and venue hour after {cut} changed -> rows at or before it identical",
              same and later and int(base["known"][:c + 1].any(axis=1).sum()) > 0, f"later rows changed {later}")


def t12_missing(frames):
    prog = program(H1P)
    p = L.default_params(prog)
    base = EV.decisions_without_input(prog, p, frames, venue_store(frames), "hypothesis")
    hours = [T("2021-03-10 05:00") + j * HOUR for j in range(7)]
    one = EV.decisions_without_input(prog, p, frames, venue_store(frames, drop=hours, drop_venue="htx"), "hypothesis")
    both = EV.decisions_without_input(prog, p, frames, venue_store(frames, drop=hours), "hypothesis")
    extra = both["without_input"] - base["without_input"]
    check("12a one venue out for 7 hours takes no decision out (the other venue carries the hours); both venues out for "
          "the same 7 hours take out exactly the n = 28 daily decisions whose norm window holds that day",
          one["without_input"] == base["without_input"] and extra == 28,
          f"without input: base {base['without_input']}, one venue {one['without_input']}, both {both['without_input']} "
          f"of {base['decisions']}; first known decision {base['first_known_decision']}")
    long_out = [T("2020-06-01 00:00") + j * HOUR for j in range(24 * 80)]
    cov = RS.coverage(frames, venue_store(frames, drop=long_out), out_path=None)
    cov0 = RS.coverage(frames, venue_store(frames), out_path=None)
    check("12b the tripwire: both venues out for 80 days put more than 10% of the DEV decisions without input and set the "
          "stop flag; the clean world does not (the control's count from the kernel's own frames)",
          cov["stop"] and not cov0["stop"] and cov0["decisions"]["H1-control"]["without_input"] == 0,
          str(cov["reasons"])[:200])
    late = venue_store(frames, htx_start="2020-04-01 00:00")
    F.REQUIRE_ALL_VENUES = True
    try:
        q1a = EV.decisions_without_input(prog, p, frames, late, "hypothesis")
    finally:
        F.REQUIRE_ALL_VENUES = False
    q1b = EV.decisions_without_input(prog, p, frames, late, "hypothesis")
    check("12c Q1: with HTX starting 2020-04-01, the rule 'both venues' leaves the first months of DEV without input; "
          "the proposed rule (the venues present) does not", q1a["without_input"] > 100 and
          q1b["without_input"] == base["without_input"], f"both venues {q1a['without_input']}, venues present "
          f"{q1b['without_input']} of {q1a['decisions']}")
    with tempfile.TemporaryDirectory() as td:
        pth = Path(td) / "g8_coverage.json"
        pth.write_text(json.dumps({"stop": True, "reasons": ["test"]}), encoding="ascii")
        refused = 0
        for path in (pth, Path(td) / "absent.json"):
            try:
                RS.coverage_gate(path)
            except SystemExit:
                refused += 1
        pth.write_text(json.dumps({"stop": False, "reasons": []}), encoding="ascii")
        RS.coverage_gate(pth)
    check("12d the runner refuses every evaluation on the stop flag and without the coverage file", refused == 2)


def t13_control(frames, store):
    sf = F.study_frames(frames, store, "control")
    same = all(np.array_equal(sf[s][c].to_numpy(), frames[s][c].to_numpy(), equal_nan=True)
               for s in C.CORE for c in ("volume", "taker_buy_volume", "quote_volume", "close"))
    prog = program(H1P)
    u1 = unit_of(prog, frames, store, "control")
    u2 = unit_of(prog, frames, venue_store(frames, seed=99), "control")
    uh = unit_of(prog, frames, store, "hypothesis")
    check("13 control: the same program on the kernel's frames unmodified (Binance's own taker flow); no venue hour "
          "enters it (another venue world: identical weights); its weights differ from H1's",
          same and np.array_equal(u1["W"], u2["W"]) and not np.array_equal(u1["W"], uh["W"])
          and float(np.abs(u1["W"]).sum()) > 0)


def t14_pipeline(frames, liq, store):
    with tempfile.TemporaryDirectory() as td:
        log = Path(td) / "g8_run_log.jsonl"
        row = RS.evaluate_and_log("H1", "default", frames, liq, store, log, stage1_cuts=3, check_memory=False,
                                  synthetic=True)
        rows = [json.loads(x) for x in log.read_text(encoding="ascii").splitlines() if x.strip()]
    r = row.get("readings") or {}
    ok = (len(rows) == 1 and row["status"] == "ok" and row["truncation_test"]["pass"] and row["stage1"]["ok"]
          and isinstance(r.get("dev_sharpe"), float) and "S3" in row["screen"]["items"]
          and all(v for v in row["study_hashes"].values()) and len(r["per_year"]) == 3)
    check("14a pipeline: kernel stage 1 + truncation test + the core sandbox's readings + S0 to S3 + one logged row with "
          "file hashes", ok, f"status {row.get('status')} dev {r.get('dev_sharpe')} avg net {r.get('avg_net')} "
          f"years {[y['year'] for y in r.get('per_year', [])]}")
    real = [{"run": "H1", "label": "default", "status": "ok", "screen": {"pass": False}}]
    refused = 0
    for run, lab, rows_ in (("H1", "default", real), ("H1-control", "default", real), ("H1-control", "default", []),
                            ("H1", "corner08", [{"run": "x", "label": "default", "status": "ok"}] * 14)):
        try:
            RS.budget_check(rows_, run, lab)
        except SystemExit:
            refused += 1
    passed = [{"run": "H1", "label": "default", "status": "ok", "screen": {"pass": True}}]
    c_ok = passed + [{"run": "H1-control", "label": "default", "status": "ok", "control_vs_idea": {"pass": True}}]
    c_bad = passed + [{"run": "H1-control", "label": "default", "status": "ok", "control_vs_idea": {"pass": False}}]
    order_refused = 0
    for rows_, run, lab in ((passed, "H1-stale", "default"), (passed, "H1", "corner08"), (c_bad, "H1-stale", "default"),
                            (c_ok, "H1", "corner08")):
        try:
            RS.budget_check(rows_, run, lab)
        except SystemExit:
            order_refused += 1
    RS.budget_check(passed, "H1-control", "default")
    RS.budget_check(c_ok, "H1-stale", "default")
    check("14b the budget: no re-run, no control before H1 met S0 to S3, the cap of 14; the control, then the stale copy "
          "only if H1 beat the control by 1.000, then the corners", refused == 4 and order_refused == 4 and RS.CAP == 14
          and EV.S2_SHARPE == 1.5 and EV.S1_NET == 0.2 and EV.S4_MARGIN == 1.0 and EV.S5_STALE == 0.5
          and [x[0] for x in RS.ORDER] == ["H1-control", "H1-stale", "H1", "H1"])


def t15_harness(frames, liq, store):
    prog = L.parse_file(ROOT / "strategies" / f"{RS.HARNESS_PROG}.omr")
    import re
    fields = sorted(f for f in L.FIELDS if re.search(rf"\b{f}\b", prog.canonical))
    params = L.default_params(prog)
    s_k, _ = EV.stage1(prog, params, frames, seed=3, cuts=3)
    r_k = EV.measure(frames, liq, s_k)
    sv = F.study_frames(frames, store, "hypothesis")
    s_v, _ = EV.stage1(prog, params, sv, seed=3, cuts=3)
    r_v = EV.measure(sv, liq, s_v)
    out = RS.harness(frames, liq, None, out_path=None, logged_row={"dev_sharpe": r_k["dev_sharpe"],
                     "direction_changes_dev": r_k["direction_changes_dev"], "rebalances": r_k["rebalances"]},
                     stage1_cuts=3)
    logged_equal = all(c["equal"] for c in out["compare"] if "sandbox log" in c["reading"])
    same = np.array_equal(s_k["W"], s_v["W"]) and r_k == r_v
    check("15a harness: the chosen generation-6 program (" + RS.HARNESS_PROG + ") reads " + ", ".join(fields) +
          " only; with the slots replaced (made-up and venue) its weights and readings are identical to the kernel "
          "frames'", "volume" not in fields and "taker_buy_volume" not in fields and same and logged_equal
          and out["slots"] == "made-up" and out["slots_replaced"], f"dev {r_k['dev_sharpe']} net {r_k['avg_net']}")
    refused = 0
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / "g8_harness.json"
        for doc in (None, {"stop": False, "slots": "made-up"}, {"stop": True, "slots": "venue"}):
            if doc is not None:
                p.write_text(json.dumps(doc), encoding="ascii")
            try:
                RS.harness_gate(p)
            except SystemExit:
                refused += 1
        p.write_text(json.dumps({"stop": False, "slots": "venue"}), encoding="ascii")
        RS.harness_gate(p)
        q = Path(td) / "g8_door.json"
        for doc in (None, {"stop": True, "reasons": ["x"]}):
            if doc is not None:
                q.write_text(json.dumps(doc), encoding="ascii")
            try:
                RS.door_gate(q)
            except SystemExit:
                refused += 1
        q.write_text(json.dumps({"stop": False}), encoding="ascii")
        RS.door_gate(q)
    check("15b the runner refuses the harness, the coverage and every evaluation without a passed door, and the "
          "coverage and evaluations without a harness passed on the venue slots", refused == 5)


def t16_revision(truth):
    first = {"symbol": "BTC-USD", "day": "2021-01-15", "status": 200, "sha256": "a" * 64, "checksum_sha256": "a" * 64}
    hours = [(10, 1.0, 2.0, 3, 4)]
    txt = "hour,buy,sell,nbuy,nsell\n" + f"{P.hour_iso(10)},1.0,2.0,3,4\n"
    same = FE.compare_htx_recheck(first, dict(first, checksum_equal=True), txt, hours)
    diff1 = FE.compare_htx_recheck(first, dict(first, sha256="b" * 64, checksum_equal=False), txt, hours)
    diff2 = FE.compare_htx_recheck(first, dict(first, checksum_equal=True), txt, [(10, 1.0, 2.5, 3, 4)])
    diff3 = FE.compare_htx_recheck(dict(first, status=404), dict(first), None, hours)
    ok_h = not same["differences"] and "sha256" in diff1["differences"] and diff2["differences"] == ["hourly sums"] \
        and diff3["differences"] == ["status"]
    rng = np.random.default_rng(16)
    w0 = P.KRAKEN_SAMPLE[0]
    t = np.sort(w0 + rng.uniform(0, 3000, 1200))
    rows = [[f"{30000 + i}.10000", f"{0.001 * (i + 1):.8f}", float(t[i]), "b" if i % 3 else "s", "l" if i % 2 else "m",
             "", 500000 + i] for i in range(len(t))]
    red = P.KrakenReducer(sample_starts=(w0,))
    red.header_ok = True
    block = "\n".join(f"{r[2]:.4f},{r[0][:-4]},{r[1]},{r[3]},{r[4]},{r[5]},{r[6]}" for r in rows) + "\n"
    red.lines(block.encode("ascii"))
    page = {"error": [], "result": {"XXBTZUSD": rows[:1000], "last": "1"}}
    pr = P.kraken_page(json.dumps(page).encode("ascii"))
    c_eq = P.compare_kraken_page(pr["rows"], red.samples[w0], w0)
    rows2 = [list(r) for r in rows[:1000]]
    rows2[500][1] = "0.99900000"
    c_v = P.compare_kraken_page(P.kraken_page(json.dumps({"error": [], "result": {"X": rows2}}).encode())["rows"],
                                red.samples[w0], w0)
    rows3 = rows[:400] + rows[401:1000]
    c_m = P.compare_kraken_page(P.kraken_page(json.dumps({"error": [], "result": {"X": rows3}}).encode())["rows"],
                                red.samples[w0], w0)
    ok_k = (c_eq["differ"] == 0 and c_eq["equal"] == 1000 and c_v["digest_differs"] == 1 and c_v["differ"] == 1
            and c_m["archive_only_inside_page_span"] == 1 and c_m["differ"] == 1)
    check("16 revision: HTX re-read equal -> no difference; another sha256, another hourly sum or another status -> a "
          "difference; Kraken's interface page against the archive's digests (prices printed with other trailing "
          "zeros): equal; one size changed or one trade missing from the page -> a difference", ok_h and ok_k,
          f"kraken equal {c_eq['equal']}, digest differs {c_v['digest_differs']}, archive only "
          f"{c_m['archive_only_inside_page_span']}")


class FakeHtxClient:
    """A stand-in for g8_client in g8_fetch's HTX steps (no network): made-up daily zips; checksum files exist only in
    the name forms given."""

    def __init__(self, ck_forms=("checksum",)):
        self.urls, self.ck_forms, self.zips, self.routes = [], tuple(ck_forms), {}, 0

    def route_check(self, batch):
        self.routes += 1

    def zip_of(self, sym, d):
        if (sym, d) not in self.zips:
            rng = np.random.default_rng(d.toordinal() * 2 + (0 if sym == "BTC-USD" else 1))
            text = _htx_rows(d, rng, n=150, extra_outside=0, bad=0)[0]
            self.zips[(sym, d)] = _zip_of(f"{sym}-trades-{d}.csv", text)
        return self.zips[(sym, d)]

    def get(self, url, kind, tag, handler=None):
        import hashlib
        import re
        self.urls.append((kind, url))
        row = {"n": len(self.urls), "utc": "2020-01-01T00:00:00.000000Z"}
        m = re.search(r"/(BTC-USD|ETH-USD)-trades-(\d{4}-\d{2}-\d{2})\.(zip|CHECKSUM|zip\.CHECKSUM)$", url)
        sym, d, suf = m.group(1), date.fromisoformat(m.group(2)), m.group(3)
        G.classify(url, kind)                                  # the real client's own check of the URL
        z = self.zip_of(sym, d)
        if kind == "file":
            handler(z)
            return 200, {"etag": '"' + hashlib.md5(z).hexdigest() + '"'}, None, row
        form = "checksum" if suf == "CHECKSUM" else "checksum_zip"
        if form in self.ck_forms:
            return 200, {}, (hashlib.sha256(z).hexdigest() + f"  {sym}-trades-{d}.zip\n").encode("ascii"), row
        return 404, {}, b"", row


def t19_checksum_sample():
    saved = P.DEV_LAST_DAY
    try:
        P.DEV_LAST_DAY = date(2020, 9, 16)                     # a short run of days holding two sample days
        first = {"BTC-USD": date(2020, 7, 13), "ETH-USD": date(2020, 7, 14)}
        n_files = len(FE.htx_items(first))
        res = {}
        for forms in (("checksum",), ("checksum_zip",), ()):
            with tempfile.TemporaryDirectory() as td:
                b = Path(td) / "kp035"
                fake = FakeHtxClient(forms)
                FE.step6_htx_files(fake, b, first)
                rows = ST.read_jsonl(ST.layout(b)["manifest_htx"])
                ck = [u for k, u in fake.urls if k == "checksum"]
                ck_days = sorted({u.split("-trades-")[1][:10] for u in ck})
                state = json.loads(ST.layout(b)["htx_ck_form"].read_text(encoding="ascii"))
                files = sum(1 for k, _ in fake.urls if k == "file")
                non_sample_clean = all(r["checksum_sha256"] is None and r["checksum_equal"] is None
                                       and not r["revision_sample"] for r in rows
                                       if date.fromisoformat(r["day"]) not in FE.RECHECK_DAYS)
                sample_rows = [r for r in rows if r["revision_sample"]]
                res[forms] = {"files": files, "checksum_requests": len(ck), "days": ck_days, "form": state.get("form"),
                              "non_sample_clean": non_sample_clean,
                              "sample_equal": [r["checksum_equal"] for r in sample_rows],
                              "etag": all(r["etag_md5_equal"] is True for r in rows), "rows": len(rows)}
                if forms == ("checksum",):
                    saved_days = FE.RECHECK_DAYS
                    try:
                        FE.RECHECK_DAYS = (date(2020, 7, 15),)
                        n0 = len(fake.urls)
                        rv = FE.recheck_htx(b, G=fake, out_path=Path(td) / "rev.json", min_hours=0)
                        asked = [k for k, _ in fake.urls[n0:]]
                        fake.zips[("BTC-USD", date(2020, 7, 15))] = _zip_of("BTC-USD-trades-2020-07-15.csv",
                                                                           b"1,1594800000000,1.0,5,0.1,buy\n")
                        rv2 = FE.recheck_htx(b, G=fake, out_path=Path(td) / "rev2.json", min_hours=0)
                    finally:
                        FE.RECHECK_DAYS = saved_days
                    res["recheck"] = {"files": rv["files"], "stop": rv["stop"], "asked": asked,
                                      "changed_stop": rv2["stop"], "changed_differing": rv2["differing"]}
                    refused = False
                    try:
                        FE._checksum(fake, "BTC-USD", date(2020, 7, 14), state, b)
                    except SystemExit:
                        refused = True
                    res["outside_refused"] = refused
    finally:
        P.DEV_LAST_DAY = saved
    a, z, n = res[("checksum",)], res[("checksum_zip",)], res[()]
    ok_a = (a["files"] == n_files and a["checksum_requests"] == 4 and a["days"] == ["2020-07-15", "2020-09-15"]
            and a["form"] == "checksum" and a["non_sample_clean"] and a["sample_equal"] == [True] * 4 and a["etag"])
    ok_z = z["checksum_requests"] == 5 and z["form"] == "checksum_zip" and z["sample_equal"] == [True] * 4
    ok_n = n["checksum_requests"] == 6 and n["form"] == "none" and n["sample_equal"] == [None] * 4 and n["non_sample_clean"]
    rc = res["recheck"]
    ok_r = (rc["files"] == 2 and not rc["stop"] and rc["asked"] == ["file", "checksum", "file", "checksum"]
            and rc["changed_stop"] and rc["changed_differing"] == 1 and res["outside_refused"])
    check("19 ruling G7: of " + str(n_files) + " HTX files only the 4 of the revision sample's days ask for a checksum "
          "file (every other file: CRC-32, sha256 and its ETag only); the name's form is probed on the sample alone (the "
          "second form: 5 requests; neither: 6, then none); the re-read asks file and checksum per sample file and "
          "finds a changed file; a checksum request outside the sample is refused", ok_a and ok_z and ok_n and ok_r,
          f"checksum requests {a['checksum_requests']}/{z['checksum_requests']}/{n['checksum_requests']}; recheck {rc}")


def t20_g4_coverage(frames):
    grid = PL.core_grid(frames, C.CORE)
    out = {}
    for name, start in (("clean", None), ("htx_from_2020_04_01", "2020-04-01 00:00"), ("htx_from_2020_08_01",
                                                                                         "2020-08-01 00:00")):
        st = venue_store(frames, htx_start=start)
        by_year, g4 = RS.decisions_by_venues(grid, F.detail(frames, st))
        out[name] = (by_year, g4)
    ok = True
    for sym in C.CORE:
        c = out["clean"][1][sym]
        a = out["htx_from_2020_04_01"][1][sym]
        b = out["htx_from_2020_08_01"][1][sym]
        ok &= (c["resting_on_one_venue"] == 0 and a["decisions_2020"] == 366 and a["resting_on_one_venue"] == 98
               and a["strictly_one_venue"] == 98 and not a["more_than_half"] and a["venue_alone_most_hours"] == "kraken"
               and b["resting_on_one_venue"] == 220 and b["more_than_half"] and b["venue_alone_most_hours"] == "kraken"
               and out["htx_from_2020_04_01"][0][sym]["2021"]["two_venues_every_hour"] == 365)
    check("20 ruling G4: the coverage counts per coin and per year the decisions resting on one venue: HTX from "
          "2020-04-01 leaves 98 of 2020's 366 on Kraken alone (under half); from 2020-08-01, 220 (over half: the 2020 "
          "row is Kraken's and is called so); a clean world none", ok,
          f"BTC: {out['htx_from_2020_04_01'][1][C.CORE[0]]['resting_on_one_venue']} and "
          f"{out['htx_from_2020_08_01'][1][C.CORE[0]]['resting_on_one_venue']} of 366")


def t17_programs():
    import re
    h1, st = program(H1P), program(STALEP)
    fields_h = sorted(f for f in L.FIELDS if re.search(rf"\b{f}\b", h1.canonical))
    fields_s = sorted(f for f in L.FIELDS if re.search(rf"\b{f}\b", st.canonical))
    ranges_ok = True
    for prog in (h1, st):
        for k, q in prog.params.items():
            d = L.default_params(prog)[k]
            lo, hi = 0.8 * d, 1.2 * d
            if q.is_int:
                lo, hi = math.floor(lo + 0.5), math.floor(hi + 0.5)
            ranges_ok &= q.low <= lo and hi <= q.high
    corners_ok = all(h1.params[k].low <= v <= h1.params[k].high for c in RS.CORNERS.values() for k, v in c.items())
    check("17 programs: H1 and its stale copy parse (constant probe); they read volume and taker_buy_volume only; every "
          "range holds 0.8 to 1.2 x the default; the corners are inside the ranges; no literal",
          fields_h == ["taker_buy_volume", "volume"] and fields_s == fields_h and ranges_ok and corners_ok
          and len(h1.literals) == 0 and len(st.literals) == 0 and h1.kind == "single" and st.kind == "single",
          f"lookback H1 {h1.lookback_hours} h, stale {st.lookback_hours} h; canonical H1 "
          f"{__import__('hashlib').sha256(h1.canonical.encode()).hexdigest()[:16]}")


def main():
    for fn in (t1_plan, t2_client, t3_htx):
        try:
            fn()
        except Exception as e:  # noqa: BLE001
            traceback.print_exc()
            check(f"{fn.__name__} raised {type(e).__name__}", False)
    truth = None
    try:
        truth, _ = t4_kraken()
    except Exception as e:  # noqa: BLE001
        traceback.print_exc()
        check(f"t4_kraken raised {type(e).__name__}", False)
    for fn in (t5_store, t6_door, t7_alignment, t17_programs, t19_checksum_sample):
        try:
            fn()
        except Exception as e:  # noqa: BLE001
            traceback.print_exc()
            check(f"{fn.__name__} raised {type(e).__name__}", False)
    frames, liq = kernel_world()
    store = venue_store(frames)
    for fn, args in ((t8_units, (frames,)), (t9_margin, (frames, liq)), (t10_truncation, (frames, store)),
                     (t11_future_rows, (frames, store)), (t12_missing, (frames,)), (t13_control, (frames, store)),
                     (t14_pipeline, (frames, liq, store)), (t15_harness, (frames, liq, store)), (t16_revision, (truth,)),
                     (t20_g4_coverage, (frames,))):
        try:
            fn(*args)
        except Exception as e:  # noqa: BLE001
            traceback.print_exc()
            check(f"{fn.__name__} raised {type(e).__name__}", False)
    made = (ROOT / "_build" / "kp035").exists() and not BUILD_EXISTED
    check("18 nothing was fetched and no build folder was made by the tests (_build/kp035 absent)", not made
          and not BUILD_EXISTED, f"existed before {BUILD_EXISTED}")
    n_fail = sum(1 for _, ok, _ in RESULTS if not ok)
    print(f"{len(RESULTS) - n_fail} of {len(RESULTS)} checks passed")
    sys.exit(n_fail)


if __name__ == "__main__":
    main()
