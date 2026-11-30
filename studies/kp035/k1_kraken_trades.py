"""KP-035 stage 0, step 3a: Kraken's public Trades endpoint, at most THREE requests, start inside the test period.

    python -I -B k1_kraken_trades.py

Requests (through the one client, kind "data"):
  1. pair XBTUSD, since 2021-06-15 00:00:00 UTC
  2. pair ETHUSD, since 2021-06-15 00:00:00 UTC
  3. pair XBTUSD, since = the "last" cursor of request 1 (the next page, to see that pages run on)
The body is parsed in memory. Kept ONLY: rows, first and last time stamps, the unit of the stamp, the set of side
letters and of order-type letters, rows dated after 2022-06-30 (counted, dropped), and the time one page covers.
No price or volume value is printed or kept. Writes facts/kraken_trades_pages.json.
"""
from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import s0_client as S  # noqa: E402

SINCE = int(datetime(2021, 6, 15, tzinfo=timezone.utc).timestamp())  # 1623715200
DEV_END_S = S.DEV_END_MS / 1000.0
TEST_START = datetime(2020, 1, 1, tzinfo=timezone.utc).timestamp()


def iso(t):
    return datetime.fromtimestamp(t, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")


def summarise(body):
    d = json.loads(body.decode("utf-8"))
    if d.get("error"):
        return {"api_error": d["error"]}, None
    res = d["result"]
    last = res.get("last")
    keys = [k for k in res if k != "last"]
    rows = res[keys[0]] if keys else []
    ts = [float(r[2]) for r in rows]
    inside = [t for t in ts if t <= DEV_END_S]
    out = {"pair_key": keys[0] if keys else None, "rows": len(rows), "rows_after_2022_06_30_dropped": len(ts) - len(inside),
           "row_width": sorted({len(r) for r in rows}),
           "first_ts": iso(min(inside)) if inside else None, "last_ts": iso(max(inside)) if inside else None,
           "stamp_unit": "seconds since 1970-01-01 UTC, with a decimal fraction (float)" if rows else None,
           "stamp_example_has_fraction": any(t != int(t) for t in ts[:50]),
           "side_letters": sorted({str(r[3]) for r in rows}), "order_type_letters": sorted({str(r[4]) for r in rows}),
           "page_span_seconds": round(max(inside) - min(inside), 3) if len(inside) > 1 else None,
           "rows_sorted_by_time": ts == sorted(ts),
           "last_cursor_is_ns": bool(last) and len(str(last)) >= 18}
    return out, last


def main():
    S.route_check("k1 kraken trades x3")
    out = {"since_utc": iso(SINCE), "requests": []}
    plan = [("XBTUSD", str(SINCE)), ("ETHUSD", str(SINCE))]
    last_btc = None
    for i in range(3):
        if i < 2:
            pair, since = plan[i]
        else:
            if not last_btc:
                break
            pair, since = "XBTUSD", last_btc
        url = f"https://api.kraken.com/0/public/Trades?pair={pair}&since={since}&count=1000"
        st, h, body, row = S.get(url, tag=f"kraken_trades_{pair}_{i + 1}", kind="data", window_end_ms=S.DEV_END_MS)
        rec = {"n": row["n"], "pair": pair, "status": st, "bytes": row["bytes"], "seconds": row["seconds"]}
        if st == 200 and body:
            summ, last = summarise(body)
            rec.update(summ)
            if i == 0:
                last_btc = last
        out["requests"].append(rec)
        body = None
        print(json.dumps(rec))
    spans = [r["page_span_seconds"] for r in out["requests"] if r.get("page_span_seconds")]
    test_seconds = DEV_END_S - TEST_START
    out["test_period_seconds_2020_01_01_to_2022_06_30"] = round(test_seconds)
    out["implied_requests_per_pair_at_each_span"] = [round(test_seconds / s) for s in spans]
    (S.BUILD / "facts" / "kraken_trades_pages.json").write_text(json.dumps(out, indent=1) + "\n", encoding="ascii")
    print("implied requests per pair for 2020-01-01..2022-06-30 at each observed span:",
          out["implied_requests_per_pair_at_each_span"])


if __name__ == "__main__":
    main()
