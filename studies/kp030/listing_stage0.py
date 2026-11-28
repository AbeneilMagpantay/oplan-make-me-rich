"""KP-030 premise study (generation 5, round 1), STAGE 0: do the one-minute files exist? LISTINGS ONLY.

    .venv\\Scripts\\python.exe -I studies\\kp030\\listing_stage0.py            (the eight named contracts, 1m and 1h)
    .venv\\Scripts\\python.exe -I studies\\kp030\\listing_stage0.py --all      (also the 1m folder of every perpetual
                                                                              in studies/kp029/spot_symbols.json)
    .venv\\Scripts\\python.exe -I studies\\kp030\\listing_stage0.py --all --all-1h   (and their 1h folders: first
                                                                              months and write times compared)

It reads the archive's public bucket LISTING (XML: key, size, last-modified) of
    data/futures/um/monthly/klines/<SYM>/1m/   (and /1h/ for the eight named contracts, to compare first months)
1000 keys per page, continued with &marker=<last key>. No data file is requested, downloaded or opened: only the
listing endpoint is called. One connection, a pause of at least 0.5 s between requests, the generic User-Agent
"research-data-client/1.0" and no other identifying header. Output: studies/kp030/listing_stage0.json (file names,
sizes, last-modified dates and counts only; no data row).
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
import time
import xml.etree.ElementTree as ET
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]

LIST_URL = "https://s3-ap-northeast-1.amazonaws.com/data.binance.vision"
PREFIX = "data/futures/um/monthly/klines/{sym}/{tf}/"
UA = "research-data-client/1.0"
PAUSE_S = 0.5
NAMED = ("BTCUSDT", "ETHUSDT", "SOLUSDT", "DOGEUSDT", "LINKUSDT", "LUNAUSDT", "FTTUSDT", "SRMUSDT")
NS = "{http://s3.amazonaws.com/doc/2006-03-01/}"
OUT = HERE / "listing_stage0.json"


class Lister:
    def __init__(self):
        import requests
        from requests.adapters import HTTPAdapter
        self.s = requests.Session()
        self.s.headers.clear()
        self.s.headers.update({"User-Agent": UA, "Accept-Encoding": "identity"})
        ad = HTTPAdapter(pool_connections=1, pool_maxsize=1, max_retries=0, pool_block=True)
        self.s.mount("https://", ad)
        self.last = 0.0
        self.n = 0

    def page(self, prefix: str, marker: str | None) -> bytes:
        wait = PAUSE_S - (time.monotonic() - self.last)
        if wait > 0:
            time.sleep(wait)
        self.last = time.monotonic()
        self.n += 1
        params = {"delimiter": "/", "prefix": prefix}
        if marker:
            params["marker"] = marker
        r = self.s.get(LIST_URL, params=params, timeout=60, allow_redirects=False)
        if r.status_code != 200:
            raise RuntimeError(f"listing HTTP {r.status_code} for {prefix}")
        return r.content

    def list(self, prefix: str) -> list:
        out, marker = [], None
        while True:
            root = ET.fromstring(self.page(prefix, marker))
            keys = []
            for c in root.findall(f"{NS}Contents"):
                k = c.find(f"{NS}Key").text
                keys.append(k)
                out.append({"key": k, "size": int(c.find(f"{NS}Size").text),
                            "last_modified": c.find(f"{NS}LastModified").text})
            trunc = (root.findtext(f"{NS}IsTruncated") or "false").strip().lower() == "true"
            if not trunc or not keys:
                return out
            marker = keys[-1]


def month_of(key: str, sym: str, tf: str):
    name = key.rsplit("/", 1)[-1]
    pre = f"{sym}-{tf}-"
    if not (name.startswith(pre) and name.endswith(".zip")):
        return None
    ym = name[len(pre):-4]
    if len(ym) != 7 or ym[4] != "-":
        return None
    return ym


def summarize(sym: str, tf: str, rows: list) -> dict:
    zips = [(month_of(r["key"], sym, tf), r) for r in rows]
    zips = sorted([(m, r) for m, r in zips if m is not None], key=lambda x: x[0])
    cks = {r["key"] for r in rows if r["key"].endswith(".zip.CHECKSUM")}
    months = [m for m, _ in zips]
    sizes = [r["size"] for _, r in zips]
    late = []
    for m, r in zips:
        y, mo = int(m[:4]), int(m[5:])
        ny, nm = (y + 1, 1) if mo == 12 else (y, mo + 1)
        lm = r["last_modified"][:10]
        # days between the first day of the month after the data month and the file's last-modified date
        d =(dt.date.fromisoformat(lm) - dt.date(ny, nm, 1)).days
        late.append({"month": m, "last_modified": r["last_modified"], "days_after_month_end": d, "size": r["size"]})
    dev = [x for x in late if x["month"] <= "2022-06"]
    lm_dates = sorted({x["last_modified"][:10] for x in late})
    return {"symbol": sym, "tf": tf, "n_zip": len(zips), "n_checksum": len(cks),
            "zip_without_checksum": [m for m, r in zips if r["key"] + ".CHECKSUM" not in cks],
            "first_month": months[0] if months else None, "last_month": months[-1] if months else None,
            "missing_months_between": _gaps(months),
            "size_bytes_total": int(sum(sizes)), "size_bytes_mean": (sum(sizes) / len(sizes)) if sizes else None,
            "dev_months": len(dev), "dev_size_bytes_total": int(sum(x["size"] for x in dev)),
            "dev_size_bytes_mean": (sum(x["size"] for x in dev) / len(dev)) if dev else None,
            "dev_size_bytes_max": max((x["size"] for x in dev), default=None),
            "dev_files_modified_over_60_days_after_month": [x for x in dev if x["days_after_month_end"] > 60],
            "distinct_last_modified_dates": len(lm_dates), "last_modified_min": lm_dates[0] if lm_dates else None,
            "last_modified_max": lm_dates[-1] if lm_dates else None, "files": late}


def _gaps(months: list) -> list:
    if not months:
        return []
    out = []
    y, m = int(months[0][:4]), int(months[0][5:])
    have = set(months)
    while f"{y:04d}-{m:02d}" <= months[-1]:
        k = f"{y:04d}-{m:02d}"
        if k not in have:
            out.append(k)
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(prog="listing_stage0.py")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--all-1h", dest="all_1h", action="store_true", help="also the 1h folders, to compare first months")
    a = ap.parse_args(argv)
    lst = Lister()
    rep = json.loads(OUT.read_text(encoding="ascii")) if OUT.exists() else {}
    rep.setdefault("named", {})
    for sym in NAMED:
        for tf in ("1m", "1h"):
            key = f"{sym}/{tf}"
            if key in rep["named"]:
                continue
            rows = lst.list(PREFIX.format(sym=sym, tf=tf))
            rep["named"][key] = summarize(sym, tf, rows)
            s = rep["named"][key]
            print(f"{key:14s} zips {s['n_zip']:4d} first {s['first_month']} last {s['last_month']} "
                  f"gaps {s['missing_months_between']} mean {s['size_bytes_mean']} "
                  f"lastmod {s['last_modified_min']}..{s['last_modified_max']}")
            OUT.write_text(json.dumps(rep, indent=1, sort_keys=True) + "\n", encoding="ascii", newline="\n")
    if a.all:
        plan = json.loads((ROOT / "studies" / "kp029" / "spot_symbols.json").read_text(encoding="ascii"))
        rep.setdefault("all_1m", {})
        for r in plan["symbols"]:
            sym = r["perp"]
            if sym in rep["all_1m"]:
                continue
            rows = lst.list(PREFIX.format(sym=sym, tf="1m"))
            s = summarize(sym, "1m", rows)
            want = [m for m in _months(r["window_first"], r["window_last"])]
            have = {x["month"]: x for x in s["files"]}
            s["window_first"], s["window_last"] = r["window_first"], r["window_last"]
            s["window_months"] = len(want)
            s["window_missing"] = [m for m in want if m not in have]
            s["window_size_bytes"] = int(sum(have[m]["size"] for m in want if m in have))
            s["files"] = [x for x in s["files"] if x["month"] <= "2022-06"]     # keep the DEV part only
            rep["all_1m"][sym] = s
            OUT.write_text(json.dumps(rep, indent=1, sort_keys=True) + "\n", encoding="ascii", newline="\n")
        tot = sum(v["window_size_bytes"] for v in rep["all_1m"].values())
        nf = sum(v["window_months"] - len(v["window_missing"]) for v in rep["all_1m"].values())
        miss = {k: v["window_missing"] for k, v in rep["all_1m"].items() if v["window_missing"]}
        rep["all_1m_summary"] = {"perps": len(rep["all_1m"]), "window_files_listed": nf,
                                 "window_files_wanted": sum(v["window_months"] for v in rep["all_1m"].values()),
                                 "window_size_bytes": tot, "perps_with_missing_window_months": miss}
        OUT.write_text(json.dumps(rep, indent=1, sort_keys=True) + "\n", encoding="ascii", newline="\n")
        print(f"all: {len(rep['all_1m'])} perpetuals, window files listed {nf}, bytes {tot}, missing {miss}")
    if a.all_1h:
        plan = json.loads((ROOT / "studies" / "kp029" / "spot_symbols.json").read_text(encoding="ascii"))
        rep.setdefault("all_1h", {})
        for r in plan["symbols"]:
            sym = r["perp"]
            if sym in rep["all_1h"]:
                continue
            s = summarize(sym, "1h", lst.list(PREFIX.format(sym=sym, tf="1h")))
            m1 = {x["month"]: x["last_modified"] for x in rep["all_1m"][sym]["files"]}
            dsec = {}
            for x in s["files"]:
                if x["month"] in m1:
                    t1 = dt.datetime.fromisoformat(m1[x["month"]][:19])
                    th = dt.datetime.fromisoformat(x["last_modified"][:19])
                    dsec[x["month"]] = abs((t1 - th).total_seconds())
            rep["all_1h"][sym] = {"first_month": s["first_month"], "last_month": s["last_month"], "n_zip": s["n_zip"],
                                  "dev_months": sum(1 for x in s["files"] if x["month"] <= "2022-06"),
                                  "dev_months_compared": len(dsec),
                                  "dev_months_written_within_60s_of_1m": sum(1 for v in dsec.values() if v <= 60),
                                  "dev_months_written_over_1h_apart": {k: v for k, v in dsec.items() if v > 3600}}
            OUT.write_text(json.dumps(rep, indent=1, sort_keys=True) + "\n", encoding="ascii", newline="\n")
        diff = {k: (rep["all_1m"][k]["first_month"], v["first_month"]) for k, v in rep["all_1h"].items()
                if rep["all_1m"][k]["first_month"] != v["first_month"]}
        rep["all_1h_summary"] = {"perps": len(rep["all_1h"]), "first_month_differs_1m_vs_1h": diff}
        print(f"1m first month differs from 1h first month: {diff}")
    rep["requests"] = rep.get("requests", 0) + lst.n
    rep["listed_at"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    OUT.write_text(json.dumps(rep, indent=1, sort_keys=True) + "\n", encoding="ascii", newline="\n")
    print(f"listing requests this call: {lst.n}")


def _months(a: str, b: str) -> list:
    out = []
    y, m = int(a[:4]), int(a[5:])
    while f"{y:04d}-{m:02d}" <= b:
        out.append(f"{y:04d}-{m:02d}")
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    return out


if __name__ == "__main__":
    main()
