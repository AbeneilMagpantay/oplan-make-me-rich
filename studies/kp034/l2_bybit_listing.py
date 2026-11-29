"""KP-034 stage 0, step C/F for Bybit: parse saved directory listings of public.bybit.com (no network).

    python -I -B l2_bybit_listing.py <root listing file> <instrument listing file> [<instrument listing file> ...]

From the root listing: the BTC and ETH instrument folders (perpetual names printed; other folders counted only).
From each instrument listing (file names <SYMBOL>YYYY-MM-DD.csv.gz; the listing carries no size and no date of
change): first file day, days present / expected in 2019-11-01..2022-06-30 and 2020-07-01..2022-06-30, missing days,
longest gap; for files dated AFTER 2022-06-30 only their count and the last day present. Writes facts/bybit_listing.json.
"""
from __future__ import annotations

import json
import re
import sys
from datetime import date, timedelta
from pathlib import Path

BUILD = Path(__file__).resolve().parents[2] / "_build" / "kp034_stage0"
DEV_LAST = date(2022, 6, 30)
WINDOWS = {"2019-11-01_2022-06-30": date(2019, 11, 1), "2020-07-01_2022-06-30": date(2020, 7, 1)}
PERPS = {"BTCUSDT", "BTCUSD", "ETHUSDT", "ETHUSD"}


def stats(days: set, a: date, b: date) -> dict:
    exp = (b - a).days + 1
    missing = []
    longest, run, d = 0, 0, a
    while d <= b:
        if d in days:
            run = 0
        else:
            run += 1
            missing.append(d.isoformat())
            longest = max(longest, run)
        d += timedelta(days=1)
    pres = exp - len(missing)
    return {"days_present": pres, "days_expected": exp, "share_missing": round(1 - pres / exp, 4),
            "missing_days": missing if len(missing) <= 40 else missing[:40] + [f"... {len(missing) - 40} more"],
            "longest_gap_days": longest}


def main():
    out = {"root": {}, "instruments": {}}
    root = Path(sys.argv[1]).read_text(encoding="utf-8", errors="replace")
    folders = sorted(set(re.findall(r'href="([A-Za-z0-9\-_]+)/"', root)))
    btc = [f for f in folders if f.upper().startswith("BTC")]
    eth = [f for f in folders if f.upper().startswith("ETH")]
    out["root"] = {"folders_total": len(folders), "btc_folders": len(btc), "eth_folders": len(eth),
                   "btc_perpetual_folders_present": sorted(PERPS & set(btc)),
                   "eth_perpetual_folders_present": sorted(PERPS & set(eth))}
    print("root:", json.dumps(out["root"]))
    for p in sys.argv[2:]:
        raw = Path(p).read_text(encoding="utf-8", errors="replace")
        m = re.search(r"Directory listing for /trading/([A-Za-z0-9\-_]+)", raw)
        sym = m.group(1) if m else Path(p).stem
        days = set()
        other = 0
        for name in re.findall(r'href="([^"]+)"', raw):
            mm = re.fullmatch(re.escape(sym) + r"(\d{4})-(\d{2})-(\d{2})\.csv\.gz", name)
            if mm:
                days.add(date(int(mm.group(1)), int(mm.group(2)), int(mm.group(3))))
            else:
                other += 1
        dev = {d for d in days if d <= DEV_LAST}
        post = sorted(d for d in days if d > DEV_LAST)
        rec = {"first_file_day": min(dev).isoformat() if dev else None,
               "files_on_or_before_2022-06-30": len(dev),
               "after_dev_count": len(post), "after_dev_last_day_present": post[-1].isoformat() if post else None,
               "non_matching_entries": other, "listing_has_sizes": False, "listing_has_dates_of_change": False}
        for k, a in WINDOWS.items():
            rec[k] = stats(dev, a, DEV_LAST)
        out["instruments"][sym] = rec
        print(sym, "first", rec["first_file_day"],
              "| 2019-11..2022-06:", rec["2019-11-01_2022-06-30"]["days_present"], "of",
              rec["2019-11-01_2022-06-30"]["days_expected"], "gap", rec["2019-11-01_2022-06-30"]["longest_gap_days"],
              "| 2020-07..2022-06:", rec["2020-07-01_2022-06-30"]["days_present"], "of",
              rec["2020-07-01_2022-06-30"]["days_expected"], "gap", rec["2020-07-01_2022-06-30"]["longest_gap_days"],
              "| after DEV:", rec["after_dev_count"], "files, last", rec["after_dev_last_day_present"],
              "| other entries", other)
    (BUILD / "facts" / "bybit_listing.json").write_text(json.dumps(out, indent=1, sort_keys=True) + "\n",
                                                         encoding="ascii", newline="\n")


if __name__ == "__main__":
    main()
