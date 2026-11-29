"""KP-033, generation 7, round 1: the HTTP client of stage 2, a thin wrapper around the stage-0 client.

It IMPORTS studies/kp033/s0_client.py (that file is not modified) and changes, at run time and for this process only:
- the folder of the request log and the refusal record: _build/kp033/ (git-ignored), not the stage-0 folder, so
  that the stage-0 log stays the record of stage 0;
- the caps: Upbit 250 requests and Deribit 56 requests for all of stage 2, the revision check included (s0_client
  counts every request of its log against its one cap; this wrapper sets that cap to the larger number and checks
  each service's own cap BEFORE every request);
- the hosts: only api.upbit.com and www.deribit.com/api/... are allowed (s0_client also allows documentation hosts,
  a history host, two other services and the stage-0 recent-day exception; none of them is used here).
Everything else is s0_client's: User-Agent exactly "data-research-script/1.0", no other header, no proxy, no
redirect followed, certificate verification never disabled, at least 5 s between two requests to one host, a 429 or
403 waited out once and then the host marked refused, and every data request must name a window that ends at or
before 2022-06-30 23:00 UTC. Bodies come back in memory; the fetch script decides where they are written.
"""
from __future__ import annotations

import sys
import urllib.parse
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import s0_client as S  # noqa: E402

BUILD = ROOT / "_build" / "kp033"
S.BUILD = BUILD
S.LOG = BUILD / "requests_log.jsonl"
S.REFUSED = BUILD / "refused_hosts.json"
CAPS = {"upbit": 250, "deribit": 56}
S.CAP_DATA = max(CAPS.values())
S.EXC_CAP = {}
ALLOWED = {("api.upbit.com", "/v1/candles/minutes/60"), ("www.deribit.com", "/api/v2/public/get_tradingview_chart_data")}


def counts() -> dict:
    return S.counts()


def get(url: str, tag: str, window_end_ms: int):
    """One data request through s0_client.get, after this study's own checks. Returns (status, body bytes, row)."""
    p = urllib.parse.urlsplit(url)
    if (p.scheme, (p.hostname or "").lower(), p.path) not in {("https", h, q) for h, q in ALLOWED}:
        raise SystemExit(f"not an endpoint of this study: {url}")
    if window_end_ms is None or window_end_ms > S.DEV_END_MS:
        raise SystemExit(f"window end after 2022-06-30 23:00 UTC or not named: {url}")
    group, service = S.classify(url)
    if group != "data" or service not in CAPS:
        raise SystemExit(f"not a data service of this study: {url}")
    if S.counts().get(service, 0) >= CAPS[service]:
        raise SystemExit(f"this study's cap is reached for {service}: {CAPS[service]}")
    status, headers, body, row = S.get(url, tag=tag, window_end_ms=window_end_ms)
    return status, body, row
