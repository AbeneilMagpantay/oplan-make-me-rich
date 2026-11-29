"""KP-033, generation 7, round 1, STAGE 2 ONLY: the fetch of the venues' hourly bars. Written in stage 1, NOT run then.

    .venv\\Scripts\\python.exe -I studies\\kp033\\g7_fetch.py              (prints the plan; no network, no folder)
    .venv\\Scripts\\python.exe -I studies\\kp033\\g7_fetch.py --go         (stage 2: fetches; resumable)
    .venv\\Scripts\\python.exe -I studies\\kp033\\g7_fetch.py --recheck    (stage 2, last step: the revision check)

The plan (generations/gen007/PLAN.md, version 1, "The fetch plan"), hourly bars from 2019-11-01 00:00 to 2022-06-30
23:00 UTC (23,352 hours; the two months before DEV are the programs' warm-up), each window requested ONCE:
- Upbit, https://api.upbit.com/v1/candles/minutes/60?market=<M>&to=<T>&count=<N>, M = KRW-BTC and KRW-ETH; `to` is an
  exclusive bound: the first request has to = 2022-07-01T00:00:00Z (its last candle is 2022-06-30 23:00), each next
  one ends where the previous began; count = 200 (the last request fewer). 117 requests per market, 234 in all.
- Deribit, https://www.deribit.com/api/v2/public/get_tradingview_chart_data?instrument_name=<I>&start_timestamp=<a>&
  end_timestamp=<b>&resolution=60, I = BTC-PERPETUAL and ETH-PERPETUAL, windows of 1,000 hours [a, a + 999 h], the last
  one ending at 2022-06-30 23:00. 24 requests per instrument, 48 in all.
Through g7_client (s0_client underneath): generic client name, no key, no account, no contact detail, at least 5 s
between two requests to a host (about 25 minutes in all), caps Upbit 250 and Deribit 56 including the revision check
and any retry, no window ending after 2022-06-30 23:00 UTC ever named. A body is written as received to
_build/kp033/raw/<venue>/<market>/<tag>.json (git-ignored, never committed) only when the status is 200 and it parses
as the venue's format; a manifest line (tag, status, bytes, sha256, rows, first and last hour; no value) is appended to
_build/kp033/fetch_manifest.jsonl. A window already stored is not requested again.

--recheck: the revision check (CONSTITUTION 3.2 (e)), at the end of stage 2: a FIXED sample of 10 windows is fetched a
second time (Upbit: per market the 200 hours before 2020-07-01, 2021-07-01 and 2022-07-01; Deribit: per instrument
the 1,000 hours from 2020-07-01 00:00 and the 1,000 hours ending 2022-06-30 23:00) into _build/kp033/recheck/, and
every bar of every field is compared with the bar of the same hour from the first fetch, exactly. The counts (bars
compared, bars and fields that differ, hours present in one fetch only) go to studies/kp033/g7_revision_check.json;
no value is written. Any difference sets "stop": the study is reported to the coordinator before any reading is used.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import urllib.parse
from datetime import datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for p in (str(ROOT), str(HERE)):
    if p not in sys.path:
        sys.path.insert(0, p)

import numpy as np  # noqa: E402

import g7_venues as V  # noqa: E402

UTC = timezone.utc
START = datetime(2019, 11, 1, tzinfo=UTC)
END_EXCL = datetime(2022, 7, 1, tzinfo=UTC)            # exclusive: the last hour fetched is 2022-06-30 23:00
UPBIT_COUNT = 200
DERIBIT_HOURS = 1000
BUILD = ROOT / "_build" / "kp033"
RAW = BUILD / "raw"
RECHECK = BUILD / "recheck"
MANIFEST = BUILD / "fetch_manifest.jsonl"
REVISION = HERE / "g7_revision_check.json"


def ms(d: datetime) -> int:
    return int(d.timestamp() * 1000)


def iso(d: datetime) -> str:
    return d.strftime("%Y-%m-%dT%H:%M:%SZ")


def upbit_items(to_list=None) -> list:
    """(venue, market, tag, url, window_end) for the Upbit plan (or for the given exclusive `to` bounds)."""
    out = []
    for mkt in V.MARKETS["upbit"]:
        if to_list is None:
            to = END_EXCL
            while to > START:
                n = min(UPBIT_COUNT, int((to - START).total_seconds() // 3600))
                out.append(_upbit(mkt, to, n))
                to = to - timedelta(hours=n)
        else:
            out += [_upbit(mkt, t, UPBIT_COUNT) for t in to_list]
    return out


def _upbit(mkt: str, to: datetime, n: int) -> tuple:
    if to > END_EXCL:
        raise V.CeilingError(f"an Upbit bound after 2022-07-01 00:00 UTC: {iso(to)}")
    q = {"market": mkt, "to": iso(to), "count": n}
    url = "https://api.upbit.com/v1/candles/minutes/60?" + urllib.parse.urlencode(q)
    return ("upbit", mkt, f"to_{to.strftime('%Y%m%dT%H')}_n{n}", url, to - timedelta(hours=1))


def deribit_items(windows=None) -> list:
    out = []
    for inst in V.MARKETS["deribit"]:
        if windows is None:
            a = START
            while a < END_EXCL:
                b = min(a + timedelta(hours=DERIBIT_HOURS - 1), END_EXCL - timedelta(hours=1))
                out.append(_deribit(inst, a, b))
                a = b + timedelta(hours=1)
        else:
            out += [_deribit(inst, a, b) for a, b in windows]
    return out


def _deribit(inst: str, a: datetime, b: datetime) -> tuple:
    if b >= END_EXCL:
        raise V.CeilingError(f"a Deribit window ending after 2022-06-30 23:00 UTC: {iso(b)}")
    q = {"instrument_name": inst, "start_timestamp": ms(a), "end_timestamp": ms(b), "resolution": "60"}
    url = "https://www.deribit.com/api/v2/public/get_tradingview_chart_data?" + urllib.parse.urlencode(q)
    return ("deribit", inst, f"from_{a.strftime('%Y%m%dT%H')}_to_{b.strftime('%Y%m%dT%H')}", url, b)


RECHECK_UPBIT = [datetime(2020, 7, 1, tzinfo=UTC), datetime(2021, 7, 1, tzinfo=UTC), END_EXCL]
RECHECK_DERIBIT = [(datetime(2020, 7, 1, tzinfo=UTC), datetime(2020, 7, 1, tzinfo=UTC) + timedelta(hours=999)),
                   (END_EXCL - timedelta(hours=1000), END_EXCL - timedelta(hours=1))]


def parse(venue: str, market: str, body: bytes):
    df, after, before = V.parse_upbit(body, market) if venue == "upbit" else V.parse_deribit(body)
    return df, after, before


def fetch(items: list, root: Path, manifest: Path) -> dict:
    import g7_client as G                                     # imported only when fetching
    counts = {"kept": 0, "already": 0, "http_error": 0, "bad_body": 0}
    root.mkdir(parents=True, exist_ok=True)
    for venue, mkt, tag, url, wend in items:
        d = root / venue / mkt
        f = d / f"{tag}.json"
        if f.exists():
            counts["already"] += 1
            continue
        status, body, row = G.get(url, tag=f"{venue}_{mkt}_{tag}", window_end_ms=ms(wend))
        rec = {"venue": venue, "market": mkt, "tag": tag, "status": status, "n": row.get("n"), "utc": row.get("utc")}
        if status != 200 or body is None:
            rec["outcome"] = "http_error"
            counts["http_error"] += 1
        else:
            try:
                df, after, before = parse(venue, mkt, body)
                d.mkdir(parents=True, exist_ok=True)
                part = f.with_suffix(".part")
                part.write_bytes(body)
                part.replace(f)
                rec.update(outcome="kept", bytes=len(body), sha256=hashlib.sha256(body).hexdigest(), rows=int(len(df)),
                           first=str(df.index[0]) if len(df) else None, last=str(df.index[-1]) if len(df) else None,
                           dropped_after_ceiling=after, dropped_before_floor=before)
                counts["kept"] += 1
            except Exception as e:  # noqa: BLE001
                rec.update(outcome="bad_body", error=f"{type(e).__name__}: {str(e)[:200]}")
                counts["bad_body"] += 1
        manifest.parent.mkdir(parents=True, exist_ok=True)
        with open(manifest, "a", encoding="ascii", newline="\n") as mf:
            mf.write(json.dumps(rec, sort_keys=True) + "\n")
    return counts


def compare(first: V.VenueStore, second: V.VenueStore) -> dict:
    """Every bar of every field of the re-read sample against the bar of the same hour of the first fetch, exactly."""
    out, stop = {}, False
    for venue, mkts in V.MARKETS.items():
        for m in mkts:
            a, b = first.bars(venue, m), second.bars(venue, m)
            if b is None or len(b) == 0:
                out[f"{venue}:{m}"] = {"compared": 0, "note": "no re-read bars"}
                stop = True
                continue
            if a is None:
                out[f"{venue}:{m}"] = {"compared": 0, "note": "no first-fetch bars"}
                stop = True
                continue
            common = a.index.intersection(b.index)
            only_second = int(len(b.index.difference(a.index)))
            cols = [c for c in b.columns if c in a.columns]
            x, y = a.reindex(common)[cols].to_numpy(dtype=np.float64), b.reindex(common)[cols].to_numpy(dtype=np.float64)
            same = (x == y) | (np.isnan(x) & np.isnan(y))
            nb = int((~same.all(axis=1)).sum())
            nf = {c: int((~same[:, j]).sum()) for j, c in enumerate(cols)}
            out[f"{venue}:{m}"] = {"compared": int(len(common)), "bars_differing": nb, "fields_differing": nf,
                                   "hours_in_reread_only": only_second}
            stop = stop or nb > 0 or only_second > 0
    return {"stop": bool(stop), "markets": out}


def main(argv=None):
    ap = argparse.ArgumentParser(prog="g7_fetch.py")
    ap.add_argument("--go", action="store_true", help="stage 2 only: fetch the plan")
    ap.add_argument("--recheck", action="store_true", help="stage 2, last step: the revision check")
    ap.add_argument("--second", action="store_true", help="with --recheck: the second reading of ruling C5, at least "
                    "24 hours later and only if H1 survives S0 to S6 (own folder recheck2/, own g7_revision_check_2.json)")
    a = ap.parse_args(argv)
    items = upbit_items() + deribit_items()
    rc = upbit_items(RECHECK_UPBIT) + deribit_items(RECHECK_DERIBIT)
    nu = sum(1 for x in items if x[0] == "upbit")
    nd = len(items) - nu
    print(f"plan: Upbit {nu} requests ({nu // 2} per market), Deribit {nd} ({nd // 2} per instrument), hours "
          f"{iso(START)} .. 2022-06-30T23:00:00Z; revision check {len(rc)} requests; at least 5 s apart: about "
          f"{(len(items) + len(rc)) * 5.2 / 60:.0f} minutes")
    if a.go:
        print(fetch(items, RAW, MANIFEST))
    elif a.recheck:
        folder = BUILD / "recheck2" if a.second else RECHECK
        target = HERE / "g7_revision_check_2.json" if a.second else REVISION
        print(fetch(rc, folder, BUILD / ("recheck2_manifest.jsonl" if a.second else "recheck_manifest.jsonl")))
        res = compare(V.VenueStore(RAW), V.VenueStore(folder))
        res["at"] = datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
        res["reading"] = "second (ruling C5)" if a.second else "first"
        target.write_text(json.dumps(res, indent=1, sort_keys=True) + "\n", encoding="ascii", newline="\n")
        print("STOP: a re-read bar differs from the first fetch; report to the coordinator" if res["stop"] else
              "revision check: every re-read bar equal to the first fetch")
    else:
        print("no --go and no --recheck: nothing fetched, no folder made")


if __name__ == "__main__":
    main()
