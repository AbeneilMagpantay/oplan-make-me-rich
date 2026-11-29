"""KP-034 stage 0, step C/F for OKX: its documented download index GET /api/v5/public/market-data-history (module 1,
tick-by-tick trades), through the one client (kind "listing": the JSON body is saved under listings/okx/).

    python -I -B l1_okx_index.py <tag> <instType> <families comma list> <daily|monthly> <begin YYYY-MM-DD> <end YYYY-MM-DD>

Prints, per instrument group, the number of files and the first and last file day. If <end> is after 2022-06-30 the
window is an AFTER-DEV window: only the count of files and the last day present are printed and written; no size,
no other date. Writes facts/okx_index_<tag>.json.
"""
from __future__ import annotations

import json
import sys
import urllib.parse
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import s0_client as S  # noqa: E402

UTC = timezone.utc
DEV_LAST = datetime(2022, 6, 30, tzinfo=UTC)


def ms(d: str) -> int:
    return int(datetime.strptime(d, "%Y-%m-%d").replace(tzinfo=UTC).timestamp() * 1000)


def main():
    tag, inst_type, fams, aggr, b, e = sys.argv[1:7]
    after_dev = datetime.strptime(e, "%Y-%m-%d").replace(tzinfo=UTC) > DEV_LAST
    q = {"module": "1", "instType": inst_type, "dateAggrType": aggr, "begin": str(ms(b)), "end": str(ms(e))}
    q["instIdList" if inst_type == "SPOT" else "instFamilyList"] = fams
    url = "https://www.okx.com/api/v5/public/market-data-history?" + urllib.parse.urlencode(q, safe=",")
    S.route_check(f"okx index {tag}")
    st, h, body, row = S.get(url, tag=f"okx_index_{tag}", kind="listing")
    out = {"tag": tag, "n": row["n"], "status": st, "url": url, "after_dev_window": after_dev, "groups": {}}
    try:
        doc = json.loads(body) if body else {}
    except ValueError:
        doc = {}
    out["code"] = doc.get("code")
    out["msg"] = doc.get("msg")
    for blk in doc.get("data") or []:
        for g in blk.get("details") or []:
            key = f"{g.get('instType')}:{g.get('instFamily') or g.get('instId')}"
            files = []
            for x in g.get("groupDetails") or []:
                day = datetime.fromtimestamp(int(x["dateTs"]) / 1000, tz=UTC).strftime("%Y-%m-%d")
                files.append((day, x.get("filename"), x.get("sizeMB")))
            files.sort()
            rec = out["groups"].setdefault(key, {"files": []})
            if after_dev:
                post = [f for f in files if f[0] > "2022-06-30"]
                rec["count_after_dev"] = rec.get("count_after_dev", 0) + len(post)
                if post:
                    rec["last_day_present"] = max(rec.get("last_day_present", ""), post[-1][0])
                rec.pop("files", None)
            else:
                rec["files"].extend([{"day": f[0], "filename": f[1], "sizeMB": f[2]} for f in files
                                     if f[0] <= "2022-06-30"])
    (S.BUILD / "facts").mkdir(exist_ok=True)
    (S.BUILD / "facts" / f"okx_index_{tag}.json").write_text(json.dumps(out, indent=1, sort_keys=True) + "\n",
                                                               encoding="ascii", newline="\n")
    print("status", st, "code", out["code"], "msg", out["msg"])
    for k, rec in sorted(out["groups"].items()):
        if after_dev:
            print(k, "files after DEV:", rec.get("count_after_dev"), "last day present:", rec.get("last_day_present"))
        else:
            fs = rec["files"]
            print(k, "files:", len(fs), "first:", fs[0]["day"] if fs else None, "last:", fs[-1]["day"] if fs else None,
                  "names e.g.:", fs[0]["filename"] if fs else None)


if __name__ == "__main__":
    main()
