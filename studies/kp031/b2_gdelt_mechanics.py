"""KP-031 stage 0, B2: GDELT DOC 2.0 API mechanics with the generic client, on a NON-crypto, non-finance subject
("volcano") and days before 2020 only. 5 requests (cap 12), at least 10 s apart; the first request is repeated
identically at least 10 minutes later. Writes studies/kp031/b2_mechanics.json (statuses, shapes, checks).
"""
from __future__ import annotations

import json
import statistics
import sys
import time
import urllib.parse
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import s0_client as CL  # noqa: E402

BASE = "https://api.gdeltproject.org/api/v2/doc/doc?"


def url(query, mode, start, end):
    assert end < "20200101000000"
    return BASE + urllib.parse.urlencode({"query": query, "mode": mode, "startdatetime": start, "enddatetime": end,
                                          "format": "json"})


PLAN = [
    ("raw_2018_2019", "volcano", "TimelineVolRaw", "20180101000000", "20191231235959"),
    ("pct_2018_2019", "volcano", "TimelineVol", "20180101000000", "20191231235959"),
    ("raw_reach_2016_12", "volcano", "TimelineVolRaw", "20161201000000", "20170131235959"),
    ("raw_phrase_context", "\"mount etna\" eruption", "TimelineVolRaw", "20180101000000", "20191231235959"),
]


def shape(body: bytes) -> dict:
    try:
        d = json.loads(body.decode("utf-8"))
    except Exception as e:  # noqa: BLE001
        return {"json": False, "error": repr(e)[:200], "body_head": body[:400].decode("utf-8", "replace")}
    tl = d.get("timeline") or []
    out = {"json": True, "top_keys": sorted(d.keys()), "n_series": len(tl)}
    if tl:
        s = tl[0]
        data = s.get("data") or []
        out["series_name"] = s.get("series")
        out["n_points"] = len(data)
        out["point_keys"] = sorted(data[0].keys()) if data else []
        if data:
            out["first_date"], out["last_date"] = data[0]["date"], data[-1]["date"]
            ds = [time.mktime(time.strptime(x["date"], "%Y%m%dT%H%M%SZ")) for x in data]
            steps = [b - a for a, b in zip(ds, ds[1:])]
            out["median_step_hours"] = statistics.median(steps) / 3600 if steps else None
            v = [x.get("value") for x in data]
            out["value_min_max"] = [min(v), max(v)]
            out["value_zeros"] = sum(1 for x in v if x == 0)
            if "norm" in data[0]:
                nm = [x.get("norm") for x in data]
                out["norm_min_max"] = [min(nm), max(nm)]
                out["norm_first_last_month_mean"] = [round(statistics.mean(nm[:31]), 1), round(statistics.mean(nm[-31:]), 1)]
            out["_data"] = data
    return out


def main():
    res = {"client_user_agent": CL.UA, "requests": [], "checks": {}}
    first_epoch = None
    for tag, q, mode, s, e in PLAN:
        status, headers, body, row = CL.get(url(q, mode, s, e), "b2_" + tag)
        if first_epoch is None:
            first_epoch = row["epoch"]
        sh = shape(body) if status == 200 else {"body_head": body[:600].decode("utf-8", "replace")}
        rec = {"tag": tag, "query": q, "mode": mode, "start": s, "end": e, "status": status, "bytes": len(body),
               "headers": row["headers"], "error": row["error"]}
        rec.update({k: v for k, v in sh.items() if k != "_data"})
        res["requests"].append(rec)
        res.setdefault("_data", {})[tag] = sh.get("_data")
        print(f"{tag}: status {status} bytes {len(body)} " + json.dumps({k: v for k, v in rec.items()
                                                                        if k not in ("headers",)}, default=str)[:700])
        print(f"   headers {row['headers']}")
        if status != 200 or row["host"] in CL.refused():
            res["stopped"] = f"stopped at {tag}: status {status}"
            break
    if "stopped" not in res:
        wait = first_epoch + 610 - time.time()
        if wait > 0:
            print(f"waiting {wait:.0f} s for the repeat (>= 10 minutes after the first request)")
            time.sleep(wait)
        tag, q, mode, s, e = PLAN[0]
        status, headers, body, row = CL.get(url(q, mode, s, e), "b2_" + tag + "_repeat")
        sh = shape(body) if status == 200 else {"body_head": body[:600].decode("utf-8", "replace")}
        rec = {"tag": tag + "_repeat", "status": status, "bytes": len(body), "headers": row["headers"],
               "minutes_after_first": round((row["epoch"] - first_epoch) / 60, 2)}
        rec.update({k: v for k, v in sh.items() if k != "_data"})
        res["requests"].append(rec)
        a, b = res["_data"].get(PLAN[0][0]), sh.get("_data")
        if a and b:
            da = {x["date"]: (x.get("value"), x.get("norm")) for x in a}
            db = {x["date"]: (x.get("value"), x.get("norm")) for x in b}
            diff = [k for k in da if da[k] != db.get(k)]
            res["checks"]["repeat_identical"] = (da == db)
            res["checks"]["repeat_points_differing"] = len(diff)
            res["checks"]["repeat_minutes_after_first"] = rec["minutes_after_first"]
            if diff:
                res["checks"]["repeat_example_diffs"] = [[k, da[k], db.get(k)] for k in diff[:5]]
        print(f"repeat: status {status}; checks {res['checks']}")
    pr, pp = res["_data"].get("raw_2018_2019"), res["_data"].get("pct_2018_2019")
    if pr and pp:
        dp = {x["date"]: x["value"] for x in pp}
        ratios = [(x["value"] / x["norm"] * 100, dp.get(x["date"])) for x in pr if x.get("norm") and x["date"] in dp][:5]
        res["checks"]["pct_vs_raw_over_norm_x100_first5"] = [[round(a, 5), b] for a, b in ratios]
    res.pop("_data", None)
    res["requests_sent_by_host"] = CL.counts()
    (HERE / "b2_mechanics.json").write_text(json.dumps(res, indent=1, sort_keys=True, default=str) + "\n",
                                            encoding="ascii", newline="\n")
    print(json.dumps(res["checks"], default=str))
    print(res["requests_sent_by_host"])


if __name__ == "__main__":
    main()
