"""KP-031 stage 0, A2: page-view API mechanics with the generic client, on a NON-crypto article ("Volcano") and days
before 2020 only. 8 requests at most (cap 20 in the brief). Stops at the first refusal of the host.
Writes studies/kp031/a2_mechanics.json (statuses, headers, item counts, checks; the Volcano counts are not copied).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import s0_client as CL  # noqa: E402

BASE = "https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/en.wikipedia.org"
PLAN = [
    ("user_jan", "all-access", "user", "Volcano", "20190101", "20190131"),
    ("user_feb", "all-access", "user", "Volcano", "20190201", "20190228"),
    ("user_mar", "all-access", "user", "Volcano", "20190301", "20190331"),
    ("allagents_jan", "all-access", "all-agents", "Volcano", "20190101", "20190131"),
    ("spider_jan", "all-access", "spider", "Volcano", "20190101", "20190131"),
    ("automated_jan", "all-access", "automated", "Volcano", "20190101", "20190131"),
    ("redirect_volcanoes_jan", "all-access", "user", "Volcanoes", "20190101", "20190131"),
    ("user_jan_repeat", "all-access", "user", "Volcano", "20190101", "20190131"),
]


def main():
    out = {"client_user_agent": CL.UA, "requests": [], "checks": {}}
    series = {}
    for tag, acc, agent, art, s, e in PLAN:
        assert s < "20200101" and e < "20200101"
        url = f"{BASE}/{acc}/{agent}/{art}/daily/{s}/{e}"
        status, headers, body, row = CL.get(url, "a2_" + tag)
        rec = {"tag": tag, "url": url, "status": status, "bytes": len(body), "headers": row["headers"]}
        if status == 200:
            items = json.loads(body.decode("utf-8")).get("items", [])
            rec["n_items"] = len(items)
            rec["first_ts"] = items[0]["timestamp"] if items else None
            rec["last_ts"] = items[-1]["timestamp"] if items else None
            rec["item_keys"] = sorted(items[0].keys()) if items else []
            series[tag] = {i["timestamp"]: i["views"] for i in items}
        else:
            rec["body_head"] = body[:600].decode("utf-8", "replace")
        out["requests"].append(rec)
        print(f"{tag}: status {status}, bytes {len(body)}, items {rec.get('n_items')}, headers {row['headers']}")
        if status in (429, 403) or row["host"] in CL.refused():
            out["stopped"] = f"refused at {tag}: status {status}"
            print(out["stopped"])
            break
    if "user_jan" in series and "user_jan_repeat" in series:
        out["checks"]["repeat_identical"] = series["user_jan"] == series["user_jan_repeat"]
    if all(k in series for k in ("user_jan", "spider_jan", "allagents_jan")):
        ts = sorted(series["allagents_jan"])
        diff = [series["allagents_jan"][t] - series["user_jan"].get(t, 0) - series["spider_jan"].get(t, 0) for t in ts]
        out["checks"]["allagents_minus_user_minus_spider_min_max"] = [min(diff), max(diff)]
    if "user_jan" in series and "redirect_volcanoes_jan" in series:
        out["checks"]["redirect_series_differs_from_target"] = series["user_jan"] != series["redirect_volcanoes_jan"]
        a = sum(series["user_jan"].values())
        b = sum(series["redirect_volcanoes_jan"].values())
        out["checks"]["redirect_to_target_ratio_jan2019"] = round(b / a, 5) if a else None
    out["requests_sent_by_host"] = CL.counts()
    (HERE / "a2_mechanics.json").write_text(json.dumps(out, indent=1, sort_keys=True) + "\n", encoding="ascii",
                                           newline="\n")
    print(json.dumps(out["checks"], sort_keys=True))
    print(out["requests_sent_by_host"])


if __name__ == "__main__":
    main()
