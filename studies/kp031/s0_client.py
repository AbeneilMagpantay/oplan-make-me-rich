"""KP-031 stage 0: the one HTTP client of every scripted request (standard library only).

- User-Agent exactly "data-research-script/1.0"; no other identifying header, no contact detail anywhere.
- Allowed hosts only; at most one request per PACE seconds per host (GDELT: 10 s); caps of 150 requests to
  Wikimedia hosts and 12 to GDELT hosts in total, counted from the request log (survives restarts).
- 429/403: wait as Retry-After says (at most 120 s), retry ONCE; a second refusal marks the host refused
  (refused_hosts.json) and it is never used again by script. A TLS/certificate failure marks it refused too.
  Certificate verification is never disabled.
- Every request is logged (UTC time, host, path and query, status, bytes) to <scratch>/requests_log.jsonl; the
  body is saved under _build/kp031_stage0/<host>/<n>.<ext> (fetched files never next to the scripts).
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
# Where the request log lives, outside the repository. During stage 0 this was the session's scratch folder (set
# through KP031_SCRATCH); the log and the refusal record are kept under _build/kp031_stage0/.
SCRATCH = Path(os.environ.get("KP031_SCRATCH", str(Path(__file__).resolve().parents[2] / "_build" / "kp031_stage0")))
LOG = SCRATCH / "requests_log.jsonl"
REFUSED = SCRATCH / "refused_hosts.json"
BUILD = Path(__file__).resolve().parents[2] / "_build" / "kp031_stage0"
WIKI_HOSTS = {"wikimedia.org", "en.wikipedia.org", "meta.wikimedia.org", "foundation.wikimedia.org",
              "wikitech.wikimedia.org", "www.mediawiki.org", "doc.wikimedia.org"}
GDELT_HOSTS = {"api.gdeltproject.org", "data.gdeltproject.org", "blog.gdeltproject.org", "www.gdeltproject.org"}
CAP = {"wikimedia": 150, "gdelt": 12}
PACE = {"wikimedia": 6.0, "gdelt": 10.0}
MAX_WAIT = 120.0
LIMIT_HEADERS = ("retry-after", "x-ratelimit-limit", "x-ratelimit-remaining", "x-ratelimit-reset", "ratelimit",
                 "ratelimit-policy", "x-cache", "x-cache-status", "age", "cache-control", "server", "date",
                 "content-type", "last-modified", "x-client-ip-limited", "nel", "x-request-id")


def group(host: str) -> str:
    if host in WIKI_HOSTS:
        return "wikimedia"
    if host in GDELT_HOSTS:
        return "gdelt"
    raise SystemExit(f"host not allowed: {host}")


def now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")


def _log_rows() -> list:
    if not LOG.exists():
        return []
    return [json.loads(x) for x in LOG.read_text(encoding="ascii").splitlines() if x.strip()]


def counts() -> dict:
    out = {"wikimedia": 0, "gdelt": 0}
    for r in _log_rows():
        out[group(r["host"])] += 1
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
    with open(LOG, "a", encoding="ascii", newline="\n") as f:
        f.write(json.dumps(row, sort_keys=True) + "\n")
        f.flush()
        os.fsync(f.fileno())


def _wait_pace(host: str) -> None:
    t = _last_time(host)
    if t is None:
        return
    gap = PACE[group(host)] - (time.time() - t)
    if gap > 0:
        time.sleep(gap + 0.2)


def _one(url: str, tag: str):
    """One request (no retry). Returns (status, headers dict, body bytes, error text)."""
    parts = urllib.parse.urlsplit(url)
    host = parts.hostname
    g = group(host)
    if host in refused():
        raise SystemExit(f"host refused earlier, not used again: {host}")
    if counts()[g] >= CAP[g]:
        raise SystemExit(f"cap reached for {g}: {CAP[g]}")
    _wait_pace(host)
    req = urllib.request.Request(url, headers={"User-Agent": UA}, method="GET")
    ctx = ssl.create_default_context()
    status, headers, body, err = None, {}, b"", None
    t0 = time.time()
    try:
        with urllib.request.urlopen(req, timeout=60, context=ctx) as r:
            status = r.status
            headers = {k.lower(): v for k, v in r.headers.items()}
            body = r.read()
    except urllib.error.HTTPError as e:
        status = e.code
        headers = {k.lower(): v for k, v in (e.headers.items() if e.headers else [])}
        try:
            body = e.read()
        except Exception:  # noqa: BLE001
            body = b""
    except urllib.error.URLError as e:
        err = f"URLError: {e.reason!r}"
        if isinstance(e.reason, ssl.SSLError) or "CERTIFICATE" in str(e.reason).upper():
            _mark_refused(host, {"at": now(), "reason": "TLS/certificate failure", "detail": err})
    except ssl.SSLError as e:
        err = f"SSLError: {e!r}"
        _mark_refused(host, {"at": now(), "reason": "TLS/certificate failure", "detail": err})
    except Exception as e:  # noqa: BLE001
        err = f"{type(e).__name__}: {e!r}"
    n = len(_log_rows()) + 1
    d = BUILD / host
    d.mkdir(parents=True, exist_ok=True)
    ctype = headers.get("content-type", "")
    ext = "json" if "json" in ctype else ("csv" if "csv" in ctype else ("html" if "html" in ctype else "bin"))
    fpath = d / f"{n:04d}_{tag}.{ext}"
    fpath.write_bytes(body)
    row = {"n": n, "utc": now(), "epoch": t0, "host": host, "path_query": parts.path + ("?" + parts.query if parts.query
           else ""), "status": status, "bytes": len(body), "error": err, "tag": tag, "saved": str(fpath),
           "headers": {k: headers[k] for k in LIMIT_HEADERS if k in headers}}
    _append(row)
    return status, headers, body, err, row


def get(url: str, tag: str = "req"):
    """GET with the refusal law: on 429/403 wait Retry-After (<= 120 s), retry once; a second refusal marks the host
    refused. Returns (status, headers, body, row)."""
    status, headers, body, err, row = _one(url, tag)
    if status in (429, 403):
        ra = headers.get("retry-after")
        try:
            wait = min(float(ra), MAX_WAIT) if ra is not None else 10.0
        except ValueError:
            wait = 30.0
        time.sleep(max(wait, PACE[group(row["host"])]))
        status, headers, body, err, row = _one(url, tag + "_retry")
        if status in (429, 403):
            _mark_refused(row["host"], {"at": now(), "status": status, "headers": headers,
                                        "body_head": body[:2000].decode("utf-8", "replace")})
    return status, headers, body, row


def action_api(params: dict, tag: str):
    """MediaWiki action API on en.wikipedia.org (JSON, formatversion 2). prop=pageviews / list=mostviewed refused."""
    p = dict(params)
    for k, v in p.items():
        if "pageviews" in str(v).lower() or "mostviewed" in str(v).lower():
            raise SystemExit("forbidden module (pageviews / mostviewed)")
    p.update({"action": "query", "format": "json", "formatversion": "2"})
    url = "https://en.wikipedia.org/w/api.php?" + urllib.parse.urlencode(p)
    return get(url, tag)
