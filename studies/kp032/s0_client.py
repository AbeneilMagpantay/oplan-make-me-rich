"""KP-032 stage 0: the one HTTP client of every scripted request (standard library only).

Adapted from studies/kp031/s0_client.py (that file is not modified).

- User-Agent exactly "data-research-script/1.0"; no other identifying header (no Origin, no Referer, no cookie, no
  key), no contact detail anywhere.
- Allowed hosts only, in three groups:
    docs    : github.com, raw.githubusercontent.com, api.github.com (at most 30 requests), aggr.trade and the
              documentation hosts its pages link to (added to DOC_HOSTS only when found on a fetched page);
    history : the history service named by the application's own source (HIST_HOSTS); at most 60 requests in
              total, at most one per HIST_PACE seconds (5 s, or the stated pace if slower);
    venue   : the five venue URLs of KP-032 item 6, ONE plain GET each, body neither read nor saved.
  Counts come from the request log, so they survive a restart.
- 429/403: wait as Retry-After says (at most 120 s), retry ONCE; a second refusal marks the host refused
  (refused_hosts.json) and it is never used again. A TLS/certificate failure marks it refused at once.
  Certificate verification is never disabled; no proxy is used (the opener has an empty ProxyHandler).
- Every request is logged (UTC time, host, path and query, status, bytes, error) to
  <build>/requests_log.jsonl, <build> = $KP032_BUILD or <project>/_build/kp032_stage0 (outside git).
- Bodies: docs bodies are saved under <build>/docs/<host>/; history bodies only when the caller says so (DEV-window
  answers); answers of the two after-DEV exceptions are returned in memory only; venue bodies are never read.
"""
from __future__ import annotations

import json
import os
import ssl
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

UA = "data-research-script/1.0"
ROOT = Path(__file__).resolve().parents[2]
BUILD = Path(os.environ.get("KP032_BUILD", str(ROOT / "_build" / "kp032_stage0")))
LOG = BUILD / "requests_log.jsonl"
REFUSED = BUILD / "refused_hosts.json"

DOC_HOSTS = {"github.com", "raw.githubusercontent.com", "api.github.com", "aggr.trade", "www.aggr.trade"}
HIST_HOSTS = {"api.aggr.trade"}
VENUE_URLS = (
    "https://public.bybit.com/trading/",
    "https://www.okx.com/api/v5/public/time",
    "https://api.exchange.coinbase.com/time",
    "https://api-pub.bitfinex.com/v2/platform/status",
    "https://api.kraken.com/0/public/Time",
)
VENUE_HOSTS = {urllib.parse.urlsplit(u).hostname for u in VENUE_URLS}

CAP = {"docs": 400, "api.github.com": 30, "history": 60}
DOC_PACE = 2.0
HIST_PACE = 5.0
MAX_WAIT = 120.0
LIMIT_HEADERS = ("retry-after", "x-ratelimit-limit", "x-ratelimit-remaining", "x-ratelimit-reset",
                 "x-ratelimit-used", "x-ratelimit-resource", "ratelimit", "ratelimit-policy", "ratelimit-limit",
                 "ratelimit-remaining", "ratelimit-reset", "x-cache", "cf-cache-status", "age", "cache-control",
                 "server", "date", "content-type", "content-length", "last-modified", "etag",
                 "access-control-allow-origin", "x-powered-by", "via", "location")

# DEV and the two after-DEV exceptions (KP-032 "What is read").
DEV_START_MS = int(datetime(2020, 1, 1, tzinfo=timezone.utc).timestamp() * 1000)
DEV_END_MS = int(datetime(2022, 6, 30, 23, 0, tzinfo=timezone.utc).timestamp() * 1000)
EXC_CAP = {"recent_day": 1, "after_dev": 6}

class _NoRedirect(urllib.request.HTTPRedirectHandler):
    """Redirects are never followed: the 3xx status and its Location header are logged and returned, so that a
    redirect can never carry a request to a host that was not checked against the allowed lists."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):  # noqa: D401
        return None


_OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}), _NoRedirect(),
                                      urllib.request.HTTPSHandler(context=ssl.create_default_context()))


def group(host: str) -> str:
    if host in HIST_HOSTS:
        return "history"
    if host in VENUE_HOSTS:
        return "venue"
    if host in DOC_HOSTS:
        return "docs"
    raise SystemExit(f"host not allowed: {host}")


def now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")


def _log_rows() -> list:
    if not LOG.exists():
        return []
    return [json.loads(x) for x in LOG.read_text(encoding="ascii").splitlines() if x.strip()]


def counts() -> dict:
    out = {"docs": 0, "api.github.com": 0, "history": 0, "venue": 0}
    exc = {"recent_day": 0, "after_dev": 0}
    venue_urls = set()
    for r in _log_rows():
        g = group(r["host"])
        out[g] += 1
        if r["host"] == "api.github.com":
            out["api.github.com"] += 1
        if r.get("exception") in exc:
            exc[r["exception"]] += 1
        if g == "venue":
            venue_urls.add(r["url"])
    out["exceptions"] = exc
    out["venue_urls_done"] = sorted(venue_urls)
    return out


def _last_time(host: str):
    t = None
    for r in _log_rows():
        if r["host"] == host:
            t = r["epoch"]
    return t


def refused() -> dict:
    return json.loads(REFUSED.read_text(encoding="ascii")) if REFUSED.exists() else {}


def _mark_refused(host: str, info: dict) -> None:
    d = refused()
    d[host] = info
    REFUSED.write_text(json.dumps(d, indent=1, sort_keys=True) + "\n", encoding="ascii", newline="\n")


def _append(row: dict) -> None:
    BUILD.mkdir(parents=True, exist_ok=True)
    with open(LOG, "a", encoding="ascii", newline="\n") as f:
        f.write(json.dumps(row, sort_keys=True) + "\n")
        f.flush()
        os.fsync(f.fileno())


def _wait_pace(host: str) -> None:
    t = _last_time(host)
    if t is None:
        return
    pace = HIST_PACE if group(host) == "history" else DOC_PACE
    gap = pace - (time.time() - t)
    if gap > 0:
        time.sleep(gap + 0.2)


def _is_tls(reason) -> bool:
    return isinstance(reason, ssl.SSLError) or "CERTIFICATE" in str(reason).upper() or "SSL" in str(reason).upper()


def _one(url: str, tag: str, save: bool, read_body: bool, exception=None):
    """One request (no retry). Returns (status, headers dict, body bytes, error text, log row)."""
    parts = urllib.parse.urlsplit(url)
    host = parts.hostname
    g = group(host)
    if host in refused():
        raise SystemExit(f"host refused earlier, not used again: {host}")
    c = counts()
    if g == "history" and c["history"] >= CAP["history"]:
        raise SystemExit(f"cap reached for the history service: {CAP['history']}")
    if g == "docs" and c["docs"] >= CAP["docs"]:
        raise SystemExit("docs cap reached")
    if host == "api.github.com" and c["api.github.com"] >= CAP["api.github.com"]:
        raise SystemExit("api.github.com cap reached (30)")
    if g == "venue" and url in c["venue_urls_done"]:
        raise SystemExit(f"venue URL already requested once: {url}")
    if exception is not None and c["exceptions"][exception] >= EXC_CAP[exception]:
        raise SystemExit(f"after-DEV exception cap reached: {exception}")
    _wait_pace(host)
    req = urllib.request.Request(url, headers={"User-Agent": UA}, method="GET")
    status, headers, body, err = None, {}, b"", None
    t0 = time.time()
    try:
        with _OPENER.open(req, timeout=60) as r:
            status = r.status
            headers = {k.lower(): v for k, v in r.headers.items()}
            if read_body:
                body = r.read()
    except urllib.error.HTTPError as e:
        status = e.code
        headers = {k.lower(): v for k, v in (e.headers.items() if e.headers else [])}
        if read_body:
            try:
                body = e.read()
            except Exception:  # noqa: BLE001
                body = b""
    except urllib.error.URLError as e:
        err = f"URLError: {type(e.reason).__name__}: {e.reason!r}"
        if _is_tls(e.reason):
            _mark_refused(host, {"at": now(), "reason": "TLS/certificate failure", "detail": err})
    except ssl.SSLError as e:
        err = f"SSLError: {e!r}"
        _mark_refused(host, {"at": now(), "reason": "TLS/certificate failure", "detail": err})
    except Exception as e:  # noqa: BLE001
        err = f"{type(e).__name__}: {e!r}"
    n = len(_log_rows()) + 1
    saved = None
    if save and read_body:
        d = BUILD / ("docs" if g == "docs" else "history") / host
        d.mkdir(parents=True, exist_ok=True)
        ctype = headers.get("content-type", "")
        ext = "json" if "json" in ctype else ("html" if "html" in ctype else "txt")
        fpath = d / f"{n:04d}_{tag}.{ext}"
        fpath.write_bytes(body)
        saved = str(fpath.relative_to(BUILD))
    row = {"n": n, "utc": now(), "epoch": t0, "host": host, "group": g, "url": url,
           "path_query": parts.path + ("?" + parts.query if parts.query else ""), "status": status,
           "bytes": (len(body) if read_body else None), "error": err, "tag": tag, "saved": saved,
           "exception": exception, "headers": {k: headers[k] for k in LIMIT_HEADERS if k in headers}}
    _append(row)
    return status, headers, body, err, row


def get(url: str, tag: str = "req", save: bool = True, read_body: bool = True, exception=None):
    """GET with the refusal law: on 429/403 wait Retry-After (<= 120 s), retry once; a second refusal marks the host
    refused. Returns (status, headers, body, row). Venue URLs are never retried (one GET each)."""
    status, headers, body, err, row = _one(url, tag, save, read_body, exception)
    if row["group"] == "venue":
        return status, headers, body, row
    if status in (429, 403):
        ra = headers.get("retry-after")
        try:
            wait = min(float(ra), MAX_WAIT) if ra is not None else 10.0
        except ValueError:
            wait = 30.0
        pace = HIST_PACE if row["group"] == "history" else DOC_PACE
        time.sleep(max(wait, pace))
        status, headers, body, err, row = _one(url, tag + "_retry", save, read_body, exception)
        if status in (429, 403):
            _mark_refused(row["host"], {"at": now(), "status": status,
                                        "headers": {k: headers[k] for k in LIMIT_HEADERS if k in headers}})
    return status, headers, body, row


def add_doc_host(host: str) -> None:
    """A documentation host found linked on a fetched aggr page (recorded by the caller in the report)."""
    DOC_HOSTS.add(host)
