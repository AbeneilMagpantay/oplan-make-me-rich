"""KP-041 stage A2.1: the archive's own LISTINGS for USD-M futures (key, size, LastModified). No data file is fetched.

    python -I f2_listing.py <work> kinds                 (the folder names under data/futures/um/daily/ and monthly/)
    python -I f2_listing.py <work> folders               (every kind x the four coins x daily/monthly)
    python -I f2_listing.py <work> summary <today>       (summaries from the saved listings; no network)

The listing host is the one the project's own code uses for the archive's bucket (omr/universe.py,
studies/kp030/listing_stage0.py): https://s3-ap-northeast-1.amazonaws.com/data.binance.vision, with
?delimiter=/&prefix=...&marker=... (1000 keys a page). Requests go through the same log and pause as f0_fetch.py
(<work>/requests.jsonl; at least 1.1 s between two requests to the host; User-Agent research-facts/1.0).
Raw listings are kept in <work>/listings/ (outside the repository); summaries go to <work>/listing_summary.json.
"""
import datetime as dt
import importlib.util
import json
import re
import ssl
import sys
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

HERE = Path(__file__).resolve().parent
LIST_URL = "https://s3-ap-northeast-1.amazonaws.com/data.binance.vision"
NS = "{http://s3.amazonaws.com/doc/2006-03-01/}"
UA = "research-facts/1.0"
COINS = ("BTCUSDT", "ETHUSDT", "SOLUSDT", "DOGEUSDT")
# kind -> interval sub-folder (None = files directly in the coin folder)
KINDS = {"aggTrades": None, "trades": None, "klines": "1m", "bookDepth": None, "bookTicker": None,
         "metrics": None, "liquidationSnapshot": None, "fundingRate": None, "markPriceKlines": "1m",
         "indexPriceKlines": "1m", "premiumIndexKlines": "1m"}
DATE_RE = re.compile(r"-(\d{4}-\d{2}(?:-\d{2})?)\.zip$")


def _f0():
    spec = importlib.util.spec_from_file_location("f0_fetch", str(HERE / "f0_fetch.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def page(work: Path, f0, prefix: str, marker):
    host = "s3-ap-northeast-1.amazonaws.com"
    f0.wait_host(work, host)
    q = {"delimiter": "/", "prefix": prefix}
    if marker:
        q["marker"] = marker
    url = LIST_URL + "?" + urllib.parse.urlencode(q)
    t0 = time.time()
    row = {"t_epoch": t0, "t_utc": dt.datetime.fromtimestamp(t0, dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
           "host": host, "method": "GET", "url": url}
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Encoding": "identity"})
    try:
        with urllib.request.urlopen(req, timeout=60, context=ssl.create_default_context()) as r:
            body = r.read()
            row.update(status=r.status, kind="ok")
    except Exception as e:  # noqa: BLE001
        row.update(status=getattr(e, "code", None), kind="error", reason=f"{type(e).__name__}: {str(e)[:200]}")
        f0.log(work, row)
        raise
    f0.log(work, row)
    return body


def list_prefix(work: Path, f0, prefix: str):
    keys, prefixes, marker = [], [], None
    while True:
        root = ET.fromstring(page(work, f0, prefix, marker))
        batch = []
        for c in root.findall(f"{NS}Contents"):
            k = c.find(f"{NS}Key").text
            batch.append(k)
            keys.append({"key": k, "size": int(c.find(f"{NS}Size").text),
                         "last_modified": c.find(f"{NS}LastModified").text})
        for p in root.findall(f"{NS}CommonPrefixes"):
            prefixes.append(p.find(f"{NS}Prefix").text)
            batch.append(prefixes[-1])
        trunc = (root.findtext(f"{NS}IsTruncated") or "false").strip().lower() == "true"
        if not trunc or not batch:
            return keys, prefixes
        nm = root.findtext(f"{NS}NextMarker")
        marker = nm if nm else max(batch)


def save(work: Path, name: str, obj):
    d = work / "listings"
    d.mkdir(parents=True, exist_ok=True)
    (d / name).write_text(json.dumps(obj, indent=0, sort_keys=True), encoding="ascii")


def cmd_kinds(work: Path):
    f0 = _f0()
    out = {}
    for freq in ("daily", "monthly"):
        _, pre = list_prefix(work, f0, f"data/futures/um/{freq}/")
        out[freq] = [p.rstrip("/").rsplit("/", 1)[-1] for p in pre]
    # one more level for the interval folders of the kline kinds (BTCUSDT only), and liquidationSnapshot under cm
    for kind in ("klines", "markPriceKlines", "indexPriceKlines", "premiumIndexKlines"):
        _, pre = list_prefix(work, f0, f"data/futures/um/daily/{kind}/BTCUSDT/")
        out[f"intervals_daily_{kind}_BTCUSDT"] = [p.rstrip("/").rsplit("/", 1)[-1] for p in pre]
    _, pre = list_prefix(work, f0, "data/futures/cm/daily/")
    out["cm_daily"] = [p.rstrip("/").rsplit("/", 1)[-1] for p in pre]
    save(work, "kinds.json", out)
    print(json.dumps(out, indent=1))


def cmd_folders(work: Path):
    f0 = _f0()
    kinds = json.loads((work / "listings" / "kinds.json").read_text(encoding="ascii"))
    for kind, sub in KINDS.items():
        for freq in ("daily", "monthly"):
            if kind not in kinds[freq]:
                continue
            for sym in COINS:
                name = f"{freq}_{kind}_{sym}.json"
                if (work / "listings" / name).exists():
                    continue
                prefix = f"data/futures/um/{freq}/{kind}/{sym}/" + (f"{sub}/" if sub else "")
                keys, _ = list_prefix(work, f0, prefix)
                save(work, name, {"prefix": prefix, "keys": keys})
                print(f"{name}: {len(keys)} keys")


def _runs(dates):
    """contiguous runs of ISO dates (daily) or months, as [first, last, count]."""
    out = []
    for d in sorted(dates):
        if out:
            prev = out[-1][1]
            if len(d) == 10:
                nxt = (dt.date.fromisoformat(prev) + dt.timedelta(days=1)).isoformat()
            else:
                y, m = int(prev[:4]), int(prev[5:7])
                nxt = f"{y + (m == 12):04d}-{(m % 12) + 1:02d}"
            if d == nxt:
                out[-1][1] = d
                out[-1][2] += 1
                continue
        out.append([d, d, 1])
    return out


def summarize(freq: str, keys: list, today: dt.date) -> dict:
    zips, cks = {}, set()
    for k in keys:
        if k["key"].endswith(".zip.CHECKSUM"):
            cks.add(k["key"][: -len(".CHECKSUM")])
            continue
        m = DATE_RE.search(k["key"])
        if m and k["key"].endswith(".zip"):
            zips[m.group(1)] = k
    if not zips:
        return {"n_zip": 0}
    dates = sorted(zips)
    first, last = dates[0], dates[-1]
    # gaps
    gaps = []
    if freq == "daily":
        d = dt.date.fromisoformat(first)
        have = set(dates)
        while d.isoformat() <= last:
            if d.isoformat() not in have:
                gaps.append(d.isoformat())
            d += dt.timedelta(days=1)
    lag = {}
    for d in dates:
        lm = dt.date.fromisoformat(zips[d]["last_modified"][:10])
        if freq == "daily":
            end = dt.date.fromisoformat(d) + dt.timedelta(days=1)
        else:
            y, m = int(d[:4]), int(d[5:7])
            end = dt.date(y + (m == 12), (m % 12) + 1, 1)
        lag[d] = (lm - end).days
    late = [d for d in dates if lag[d] > 30]
    by_lm_month = {}
    for d in late:
        by_lm_month.setdefault(zips[d]["last_modified"][:7], []).append(d)
    late_runs = {k: [[a, b, n] for a, b, n in _runs(v)] for k, v in sorted(by_lm_month.items())}
    lm_dates = {}
    for d in late:
        lm_dates.setdefault(zips[d]["last_modified"][:7], set()).add(zips[d]["last_modified"][:10])
    newest = zips[last]
    recent_sizes = [zips[d]["size"] for d in dates[-30:]]
    res = {"n_zip": len(dates), "n_checksum": len(cks), "zips_without_checksum": len([d for d in dates if zips[d]["key"] not in cks]),
           "first": first, "last": last, "n_gaps": len(gaps), "gaps_runs": _runs(gaps)[:20],
           "newest_size": newest["size"], "newest_last_modified": newest["last_modified"],
           "mean_size_last30": sum(recent_sizes) / len(recent_sizes),
           "total_size": sum(z["size"] for z in zips.values()),
           "n_written_over_30d_after_period": len(late),
           "late_files_by_lastmodified_month": late_runs,
           "late_files_lastmodified_dates": {k: [min(v), max(v)] for k, v in sorted(lm_dates.items())},
           "median_lag_days": sorted(lag.values())[len(lag) // 2]}
    if freq == "daily":
        res["delay_days_newest_vs_today"] = (today - dt.date.fromisoformat(last)).days
    return res


def cmd_summary(work: Path, today: str):
    td = dt.date.fromisoformat(today)
    out = {"today": today, "kinds": json.loads((work / "listings" / "kinds.json").read_text(encoding="ascii")), "folders": {}}
    for f in sorted((work / "listings").glob("*_*_*.json")):
        obj = json.loads(f.read_text(encoding="ascii"))
        freq = f.stem.split("_", 1)[0]
        out["folders"][f.stem] = {"prefix": obj["prefix"], **summarize(freq, obj["keys"], td)}
    (work / "listing_summary.json").write_text(json.dumps(out, indent=1, sort_keys=True), encoding="ascii")
    for k, v in out["folders"].items():
        if v.get("n_zip"):
            print(f"{k:42s} {v['first']}..{v['last']} n={v['n_zip']} ck={v['n_checksum']} gaps={v['n_gaps']} "
                  f"newest={v['newest_size']} lm={v['newest_last_modified'][:10]} late={v['n_written_over_30d_after_period']} "
                  f"delay={v.get('delay_days_newest_vs_today')}")
        else:
            print(f"{k:42s} EMPTY")


if __name__ == "__main__":
    w = Path(sys.argv[1])
    c = sys.argv[2]
    if c == "kinds":
        cmd_kinds(w)
    elif c == "folders":
        cmd_folders(w)
    elif c == "summary":
        cmd_summary(w, sys.argv[3])
