"""KP-033 stage 0, step 3: history facts per data service, through the one client. Counts and DEV time stamps only.

    python -I -B p1_probe.py upbit|deribit|cdd

No price or volume value is printed, written or kept: each answer is parsed in memory into (status, number of rows,
first and last bar time, per column the count of values present) and discarded. Nothing dated after 2022-06-30 23:00
UTC is requested where a window can be named; the two "recent_day" requests per service keep status and row count
only. A publisher's whole-history file is streamed; every row dated after 2022-06-30 23:00 UTC is dropped at the
door (counted only, plus a count of rows in the last 7 days to show the file is live). Writes facts/<service>.json.
"""
from __future__ import annotations

import json
import sys
import urllib.parse
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import s0_client as S  # noqa: E402

UTC = timezone.utc
DEV_START = datetime(2020, 1, 1, tzinfo=UTC)
CORE_START = datetime(2020, 7, 1, tzinfo=UTC)
DEV_END = datetime(2022, 6, 30, 23, 0, tzinfo=UTC)
FACTS = S.BUILD / "facts"
QUARTERS = [datetime(y, m, 1, tzinfo=UTC) for y in (2020, 2021, 2022) for m in (1, 4, 7, 10)
            if datetime(y, m, 1, tzinfo=UTC) <= datetime(2022, 4, 1, tzinfo=UTC)]


def ms(d: datetime) -> int:
    return int(d.timestamp() * 1000)


def iso(d: datetime) -> str:
    return d.strftime("%Y-%m-%dT%H:%M:%SZ")


def day_stats(days: set) -> dict:
    """Days present / expected in the core window and in DEV, and the longest run of missing days inside DEV."""
    out = {}
    for name, a in (("core_2020-07-01_2022-06-30", CORE_START.date()), ("dev_2020-01-01_2022-06-30", DEV_START.date())):
        b = DEV_END.date()
        exp = (b - a).days + 1
        pres = sum(1 for d in days if a <= d <= b)
        longest, run, d = 0, 0, a
        while d <= b:
            if d in days:
                run = 0
            else:
                run += 1
                longest = max(longest, run)
            d += timedelta(days=1)
        out[name] = {"days_present": pres, "days_expected": exp, "share_missing": round(1 - pres / exp, 4),
                     "longest_gap_days": longest}
    return out


def quarter_of(d: datetime) -> str:
    return f"{d.year}Q{(d.month - 1) // 3 + 1}"


def save(service: str, doc: dict) -> None:
    FACTS.mkdir(parents=True, exist_ok=True)
    (FACTS / f"{service}.json").write_text(json.dumps(doc, indent=1, sort_keys=True) + "\n", encoding="ascii",
                                           newline="\n")
    print("written facts/", service, ".json", sep="")


# ---------------------------------------------------------------- Upbit (KRW-BTC, KRW-ETH)
UPBIT_COLS = ("candle_date_time_utc", "opening_price", "high_price", "low_price", "trade_price", "timestamp",
              "candle_acc_trade_price", "candle_acc_trade_volume")


def upbit_get(path: str, params: dict, window_end: datetime | None, tag: str, exception=None):
    url = "https://api.upbit.com" + path + "?" + urllib.parse.urlencode(params)
    st, h, body, row = S.get(url, tag=tag, window_end_ms=ms(window_end) if window_end else None, exception=exception)
    rows = []
    if st == 200 and body:
        try:
            data = json.loads(body)
            rows = data if isinstance(data, list) else []
        except ValueError:
            rows = []
    times = sorted(datetime.strptime(r["candle_date_time_utc"], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=UTC)
                   for r in rows if r.get("candle_date_time_utc"))
    present = {c: sum(1 for r in rows if r.get(c) is not None) for c in UPBIT_COLS}
    del body, rows
    return st, row, times, present


def probe_upbit():
    doc = {"service": "upbit", "host": "api.upbit.com", "markets": {}}
    for mkt in ("KRW-BTC", "KRW-ETH"):
        m = {"daily": [], "hourly_samples": [], "recent_day": None}
        days = set()
        to = datetime(2022, 7, 1, tzinfo=UTC)
        for i in range(5):
            st, row, times, present = upbit_get("/v1/candles/days", {"market": mkt, "to": iso(to), "count": 200},
                                                to - timedelta(days=1), f"upbit_{mkt}_d{i}")
            days |= {t.date() for t in times}
            m["daily"].append({"n": row["n"], "client": row["client"], "status": st, "to_exclusive": iso(to),
                               "rows": len(times), "first": iso(times[0]) if times else None,
                               "last": iso(times[-1]) if times else None, "present_per_column": present,
                               "remaining_req": row["headers"].get("remaining-req")})
            print(mkt, "daily", st, len(times), times[0] if times else None, times[-1] if times else None)
            to = to - timedelta(days=200)
        m["days"] = day_stats(days)
        windows = [(q + timedelta(days=7), f"first week of {quarter_of(q)}") for q in QUARTERS]
        windows.append((datetime(2022, 7, 1, tzinfo=UTC), "last week of DEV"))
        for k, (end_excl, label) in enumerate(windows):
            st, row, times, present = upbit_get("/v1/candles/minutes/60", {"market": mkt, "to": iso(end_excl),
                                                                            "count": 168},
                                                end_excl - timedelta(hours=1), f"upbit_{mkt}_h{k}")
            m["hourly_samples"].append({"n": row["n"], "client": row["client"], "label": label, "status": st,
                                        "window": [iso(end_excl - timedelta(hours=168)), iso(end_excl)],
                                        "hours_expected": 168, "rows": len(times),
                                        "first": iso(times[0]) if times else None,
                                        "last": iso(times[-1]) if times else None, "present_per_column": present})
            print(mkt, "hourly", label, st, len(times))
        recent_end = datetime(2026, 11, 29, tzinfo=UTC)
        st, row, times, present = upbit_get("/v1/candles/minutes/60", {"market": mkt, "to": iso(recent_end),
                                                                        "count": 24}, None, f"upbit_{mkt}_recent",
                                            exception="recent_day")
        m["recent_day"] = {"n": row["n"], "client": row["client"], "status": st, "rows": len(times),
                           "hours_asked": 24, "day": "2026-11-28 (UTC)"}
        print(mkt, "recent day", st, len(times))
        doc["markets"][mkt] = m
    save("upbit", doc)


# ---------------------------------------------------------------- Deribit (BTC-PERPETUAL, ETH-PERPETUAL)
DERIBIT_COLS = ("ticks", "open", "high", "low", "close", "volume", "cost")


def deribit_get(inst: str, start: datetime, end: datetime, res: str, tag: str, exception=None):
    q = {"instrument_name": inst, "start_timestamp": ms(start), "end_timestamp": ms(end), "resolution": res}
    url = "https://www.deribit.com/api/v2/public/get_tradingview_chart_data?" + urllib.parse.urlencode(q)
    st, h, body, row = S.get(url, tag=tag, window_end_ms=None if exception else ms(end), exception=exception)
    res_obj, status_field = {}, None
    if st == 200 and body:
        try:
            res_obj = json.loads(body).get("result") or {}
            status_field = res_obj.get("status")
        except ValueError:
            res_obj = {}
    ticks = res_obj.get("ticks") or []
    times = sorted(datetime.fromtimestamp(t / 1000, tz=UTC) for t in ticks)
    present = {c: sum(1 for v in (res_obj.get(c) or []) if v is not None) for c in DERIBIT_COLS}
    del body, res_obj
    return st, row, status_field, times, present


def probe_deribit():
    doc = {"service": "deribit", "host": "www.deribit.com", "markets": {}}
    hw = 999
    windows = [(DEV_START, DEV_START + timedelta(hours=hw), "start of DEV (2020Q1)")]
    for b in (datetime(2020, 4, 1, tzinfo=UTC), datetime(2020, 10, 1, tzinfo=UTC), datetime(2021, 4, 1, tzinfo=UTC),
              datetime(2021, 10, 1, tzinfo=UTC), datetime(2022, 4, 1, tzinfo=UTC)):
        prev_q = quarter_of(b - timedelta(days=1))
        windows.append((b - timedelta(hours=500), b + timedelta(hours=499), f"across {prev_q}/{quarter_of(b)}"))
    windows.append((DEV_END - timedelta(hours=hw), DEV_END, "end of DEV (2022Q2)"))
    for inst in ("BTC-PERPETUAL", "ETH-PERPETUAL"):
        m = {"daily": None, "hourly_samples": [], "recent_day": None}
        dend = datetime(2022, 6, 30, tzinfo=UTC)
        st, row, sf, times, present = deribit_get(inst, DEV_START, dend, "1D", f"deribit_{inst}_d")
        days = {t.date() for t in times}
        m["daily"] = {"n": row["n"], "client": row["client"], "status": st, "status_field": sf, "rows": len(times),
                      "first": iso(times[0]) if times else None, "last": iso(times[-1]) if times else None,
                      "present_per_column": present, "hour_of_day_of_ticks": sorted({t.hour for t in times})}
        m["days"] = day_stats(days)
        print(inst, "daily", st, sf, len(times), times[0] if times else None, times[-1] if times else None)
        for k, (a, b, label) in enumerate(windows):
            st, row, sf, times, present = deribit_get(inst, a, b, "60", f"deribit_{inst}_h{k}")
            exp = int((b - a).total_seconds() // 3600) + 1
            quarters = {}
            for t in times:
                quarters[quarter_of(t)] = quarters.get(quarter_of(t), 0) + 1
            m["hourly_samples"].append({"n": row["n"], "client": row["client"], "label": label, "status": st,
                                        "status_field": sf, "window": [iso(a), iso(b)], "hours_expected": exp,
                                        "rows": len(times), "first": iso(times[0]) if times else None,
                                        "last": iso(times[-1]) if times else None,
                                        "rows_per_quarter": quarters, "present_per_column": present,
                                        "minutes_of_ticks": sorted({t.minute for t in times})})
            print(inst, "hourly", label, st, sf, len(times), "of", exp)
        ra, rb = datetime(2026, 11, 28, tzinfo=UTC), datetime(2026, 11, 28, 23, tzinfo=UTC)
        st, row, sf, times, present = deribit_get(inst, ra, rb, "60", f"deribit_{inst}_recent", exception="recent_day")
        m["recent_day"] = {"n": row["n"], "client": row["client"], "status": st, "status_field": sf,
                           "rows": len(times), "hours_asked": 24, "day": "2026-11-28 (UTC)"}
        print(inst, "recent day", st, sf, len(times))
        doc["markets"][inst] = m
    save("deribit", doc)


# ---------------------------------------------------------------- CryptoDataDownload (whole-history hourly files)
class CddCounter:
    """Line handler: header handling, door filter, counts only. Values are never stored or printed."""

    def __init__(self):
        self.lines = 0
        self.notice = None
        self.header = None
        self.ts_col = None
        self.rows_after_dev = 0
        self.rows_last_7_days = 0
        self.rows_before_dev = 0
        self.rows_dev = 0
        self.bad = 0
        self.first_ts = None
        self.last_dev_ts = None
        self.first_dev_ts = None
        self.hours_dev = set()
        self.present = {}
        self.unit = None

    def __call__(self, line: str):
        self.lines += 1
        if not line.strip():
            return
        if self.header is None:
            low = line.lower()
            if low.startswith("http") or "cryptodatadownload" in low and "," not in low[:40]:
                self.notice = "url notice line present"
                return
            self.header = [c.strip() for c in line.split(",")]
            for i, c in enumerate(self.header):
                if c.lower() in ("unix", "unix timestamp", "timestamp"):
                    self.ts_col = i
                    break
            self.present = {c: 0 for c in self.header}
            return
        parts = line.split(",")
        try:
            v = float(parts[self.ts_col])
        except (TypeError, ValueError, IndexError):
            self.bad += 1
            return
        if v > 1e14:
            self.unit = "us"
            v /= 1e6
        elif v > 1e11:
            self.unit = "ms"
            v /= 1e3
        else:
            self.unit = self.unit or "s"
        t = datetime.fromtimestamp(v, tz=UTC)
        if t > DEV_END:                       # the door: counted only
            self.rows_after_dev += 1
            if t >= datetime(2026, 11, 22, tzinfo=UTC):
                self.rows_last_7_days += 1
            return
        if self.first_ts is None or t < self.first_ts:
            self.first_ts = t
        if t < DEV_START:
            self.rows_before_dev += 1
            return
        self.rows_dev += 1
        self.hours_dev.add(t.replace(minute=0, second=0, microsecond=0))
        if self.first_dev_ts is None or t < self.first_dev_ts:
            self.first_dev_ts = t
        if self.last_dev_ts is None or t > self.last_dev_ts:
            self.last_dev_ts = t
        for i, c in enumerate(self.header):
            if i < len(parts) and parts[i].strip() not in ("", "nan", "NaN", "null"):
                self.present[c] += 1


CDD_FILES = {"Bitstamp": ("Bitstamp_BTCUSD_1h.csv", "Bitstamp_ETHUSD_1h.csv"),
             "Gemini": ("Gemini_BTCUSD_1h.csv", "Gemini_ETHUSD_1h.csv"),
             "Bitfinex": ("Bitfinex_BTCUSD_1h.csv", "Bitfinex_ETHUSD_1h.csv")}


def probe_cdd():
    doc = {"service": "cdd", "host": "www.cryptodatadownload.com", "files": {}}
    for venue, files in CDD_FILES.items():
        for fn in files:
            url = "https://www.cryptodatadownload.com/cdd/" + fn
            c = CddCounter()
            st, h, body, row = S.get(url, tag="cdd_" + fn, line_handler=c)
            days = {t.date() for t in c.hours_dev}
            hours_dev_expected = int((DEV_END - DEV_START).total_seconds() // 3600) + 1
            rec = {"n": row["n"], "client": row["client"], "status": st, "bytes": row["bytes"], "venue": venue,
                   "lines": c.lines, "notice_line": c.notice, "header": c.header, "timestamp_unit": c.unit,
                   "rows_before_dev": c.rows_before_dev, "rows_dev": c.rows_dev,
                   "rows_after_dev_dropped_at_door": c.rows_after_dev,
                   "rows_after_dev_in_last_7_days_counted_only": c.rows_last_7_days,
                   "unparsed_rows": c.bad, "first_bar_in_file": iso(c.first_ts) if c.first_ts else None,
                   "first_bar_in_dev": iso(c.first_dev_ts) if c.first_dev_ts else None,
                   "last_bar_in_dev": iso(c.last_dev_ts) if c.last_dev_ts else None,
                   "distinct_hours_in_dev": len(c.hours_dev), "hours_expected_in_dev": hours_dev_expected,
                   "present_per_column_dev": c.present, "days": day_stats(days),
                   "headers": row["headers"]}
            doc["files"][fn] = rec
            print(fn, st, row["client"], "rows dev", c.rows_dev, "hours", len(c.hours_dev), "of", hours_dev_expected,
                  "first", rec["first_bar_in_file"], "after-DEV dropped", c.rows_after_dev,
                  "days", rec["days"]["dev_2020-01-01_2022-06-30"])
    save("cdd", doc)


if __name__ == "__main__":
    {"upbit": probe_upbit, "deribit": probe_deribit, "cdd": probe_cdd}[sys.argv[1]]()
