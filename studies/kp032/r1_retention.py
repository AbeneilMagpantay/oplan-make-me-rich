"""KP-032 stage 0, item 2: retention arithmetic from aggr-server's DEFAULT configuration (no network).

Source (fetched by d2_docs_fetch.py, saved under _build): aggr-server master src/config.js
  influxTimeframe: 10000                      ("this is lowest timeframe that influx will use to group the trades")
  influxResampleTo: [30 s, 1 m, 3 m, 5 m, 15 m, 30 m, 1 h, 2 h, 4 h, 6 h, 24 h]
  influxRetentionPerTimeframe: 5000           ("number of bars to retain within influx db per timeframe")
and src/storage/influx.js ensureRetentionPolicies():
  rpDuration = timeframe * config.influxRetentionPerTimeframe   (one InfluxDB retention policy per bar size,
  created only if it does not exist yet)
The hosted application's build lists these bar sizes (seconds) as supported by the hosted service:
  5,10,15,30,60,180,300,900,1260,1800,3600,7200,14400,21600,28800,43200,86400
Sizes in that list but not in the server defaults (5 s, 15 s, 21 m, 8 h, 12 h) show the hosted server does NOT run the
default configuration; its own configuration is not public. The figures below are what the DEFAULT would keep.

Writes studies/kp032/retention_defaults.json.
"""
from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
PER_TF = 5000
TODAY = datetime(2026, 11, 29, tzinfo=timezone.utc)
DEV_START = datetime(2020, 1, 1, tzinfo=timezone.utc)
CORE_START = datetime(2020, 7, 1, tzinfo=timezone.utc)
DEV_END = datetime(2022, 6, 30, 23, 0, tzinfo=timezone.utc)
DEFAULT_S = [10, 30, 60, 180, 300, 900, 1800, 3600, 7200, 14400, 21600, 86400]
HOSTED_S = [5, 10, 15, 30, 60, 180, 300, 900, 1260, 1800, 3600, 7200, 14400, 21600, 28800, 43200, 86400]


def label(s):
    if s % 86400 == 0:
        return f"{s // 86400}d"
    if s % 3600 == 0:
        return f"{s // 3600}h"
    if s % 60 == 0:
        return f"{s // 60}m"
    return f"{s}s"


def main():
    rows = []
    for s in sorted(set(DEFAULT_S) | set(HOSTED_S)):
        dur = timedelta(seconds=s * PER_TF)
        oldest = TODAY - dur
        rows.append({
            "bar": label(s), "seconds": s,
            "in_server_default_list": s in DEFAULT_S, "in_hosted_app_list": s in HOSTED_S,
            "retention_bars": PER_TF, "retention_days": round(dur.total_seconds() / 86400, 2),
            "retention_years": round(dur.total_seconds() / 86400 / 365.25, 2),
            "oldest_bar_kept_on_2026-11-29_if_default": oldest.strftime("%Y-%m-%d %H:%M"),
            "covers_DEV_start_2020-01-01": oldest <= DEV_START,
            "covers_2020-07-01": oldest <= CORE_START,
            "covers_DEV_end_2022-06-30": oldest <= DEV_END,
        })
    out = {"source": "aggr-server master src/config.js (influxTimeframe, influxResampleTo, "
                     "influxRetentionPerTimeframe) and src/storage/influx.js ensureRetentionPolicies()",
           "rule": "retention duration = bar size x influxRetentionPerTimeframe (default 5000 bars)",
           "as_of": "2026-11-29", "caveat": "defaults only; the hosted server's configuration is not public and differs "
           "from the defaults (it serves bar sizes the defaults do not create)",
           "days_from_DEV_start_to_as_of": (TODAY - DEV_START).days,
           "days_from_2020-07-01_to_as_of": (TODAY - CORE_START).days,
           "days_from_DEV_end_to_as_of": round((TODAY - DEV_END).total_seconds() / 86400, 2),
           "bars": rows}
    (HERE / "retention_defaults.json").write_text(json.dumps(out, indent=1, sort_keys=True) + "\n", encoding="ascii",
                                                  newline="\n")
    print("days DEV start -> as of:", out["days_from_DEV_start_to_as_of"], "| 2020-07-01 -> as of:",
          out["days_from_2020-07-01_to_as_of"], "| DEV end -> as of:", out["days_from_DEV_end_to_as_of"])
    for r in rows:
        print(f"{r['bar']:>4} default={str(r['in_server_default_list']):5} hosted={str(r['in_hosted_app_list']):5} "
              f"keep {r['retention_days']:>9} d ({r['retention_years']:>5} y) oldest {r['oldest_bar_kept_on_2026-11-29_if_default']}"
              f"  DEVstart {r['covers_DEV_start_2020-01-01']!s:5} 2020-07 {r['covers_2020-07-01']!s:5} DEVend {r['covers_DEV_end_2022-06-30']}")


if __name__ == "__main__":
    main()
