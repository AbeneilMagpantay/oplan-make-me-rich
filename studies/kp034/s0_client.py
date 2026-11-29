"""KP-034 stage 0: the one HTTP client of every scripted request (standard library only).

Adapted from studies/kp033/s0_client.py (that file is not modified). Lives in _build/kp034_stage0/scripts/.

- User-Agent exactly "data-research-script/1.0"; no other header added (no Origin, Referer, cookie, key, account or
  contact detail). No proxy (empty ProxyHandler). Redirects are never followed (the Location is logged).
- Allowed hosts only, each mapped to its venue. Every venue is capped at 40 requests IN ALL (documents, listings,
  data, files, retries), counted from the log. At least 5 s between two requests to the same host, every kind.
- Route: before the first request of each batch (each process), and again if 10 minutes have passed, the tunnel's
  own read-only status command is read; if it does not read "Connected" the batch stops (route_log.jsonl).
- A refusal by the venue (401, 403, 429, 451) is NOT retried; the host is marked refused and not used again.
- A failure for a network reason (no HTTP status: name not resolved, timeout, reset) is retried at most twice,
  30 s apart; each try counts toward the cap.
- Certificates: verification is never disabled. If Python fails certificate verification for a host whose
  certificate the operating system ACCEPTED in step A (OS_ACCEPTED), the same request is sent with Windows
  curl.exe (Schannel), argument list, --proto =https --tlsv1.2 --max-time, the same User-Agent, no other header,
  no -L, never -k. Otherwise a verification failure closes the host.
- Kinds: "doc" (body saved under docs/<venue>/), "listing" (body saved under listings/<venue>/), "data" (an
  interface answer, parsed in memory by the caller, never saved; must name a window end on or before
  2022-06-30 23:59:59 UTC), "file" (a daily trade file read as a stream of raw chunks handed to the caller's
  handler, never saved; must name its day, on or before 2022-06-30).
- Log: <build>/requests_log.jsonl (host, url, status, bytes, seconds, time; no body).
"""
from __future__ import annotations

import json
import os
import re
import ssl
import subprocess
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import date, datetime, timezone
from pathlib import Path

UA = "data-research-script/1.0"
BUILD = Path(__file__).resolve().parents[2] / "_build" / "kp034_stage0"
LOG = BUILD / "requests_log.jsonl"
ROUTE_LOG = BUILD / "route_log.jsonl"
REFUSED = BUILD / "refused_hosts.json"
ADDED = BUILD / "added_hosts.json"   # {"host": "venue"} for hosts added after their own handshake check
WARP = r"C:\Program Files\Cloudflare\Cloudflare WARP\warp-cli.exe"

HOSTS = {
    "public.bybit.com": "bybit", "www.bybit.com": "bybit", "bybit-exchange.github.io": "bybit",
    "www.okx.com": "okx", "static.okx.com": "okx",
    "www.bitmex.com": "bitmex", "public.bitmex.com": "bitmex", "s3-eu-west-1.amazonaws.com": "bitmex",
    "www.kraken.com": "kraken", "support.kraken.com": "kraken", "api.kraken.com": "kraken",
    "www.coinbase.com": "coinbase", "api.exchange.coinbase.com": "coinbase", "docs.cdp.coinbase.com": "coinbase",
    "www.bitfinex.com": "bitfinex", "api-pub.bitfinex.com": "bitfinex", "docs.bitfinex.com": "bitfinex",
}
OS_ACCEPTED = set(HOSTS)  # step A, tls_diag_result_run1.json and run2_retry1.json: all accepted by the OS
CAP = 40
PACE = 5.0
NET_RETRIES = 2
NET_WAIT = 30.0
ROUTE_EVERY = 600.0
DEV_LAST_DAY = date(2022, 6, 30)
DEV_END_MS = int(datetime(2022, 6, 30, 23, 59, 59, tzinfo=timezone.utc).timestamp() * 1000)
REFUSAL = (401, 403, 429, 451)
KEEP_HEADERS = ("retry-after", "x-ratelimit-limit", "x-ratelimit-remaining", "x-ratelimit-reset", "ratelimit",
                "server", "date", "content-type", "content-length", "last-modified", "etag", "cache-control",
                "age", "cf-cache-status", "x-cache", "location", "content-encoding", "x-amz-bucket-region")

_route_checked_at = None


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):  # noqa: D401
        return None


_OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}), _NoRedirect(),
                                      urllib.request.HTTPSHandler(context=ssl.create_default_context()))


def now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")


def _hosts() -> dict:
    h = dict(HOSTS)
    if ADDED.exists():
        h.update(json.loads(ADDED.read_text(encoding="ascii")))
    return h


def classify(url: str, kind: str):
    p = urllib.parse.urlsplit(url)
    host = (p.hostname or "").lower()
    if p.scheme != "https":
        raise SystemExit(f"https only: {url}")
    if "aggr" in host:
        raise SystemExit(f"aggr hosts are never contacted: {host}")
    hosts = _hosts()
    if host not in hosts:
        raise SystemExit(f"host not allowed: {host}")
    if host == "s3-eu-west-1.amazonaws.com" and not p.path.startswith("/public.bitmex.com"):
        raise SystemExit(f"only the public.bitmex.com bucket on that endpoint: {url}")
    if kind not in ("doc", "listing", "data", "file"):
        raise SystemExit(f"unknown kind {kind}")
    return host, hosts[host]


def route_check(batch: str) -> str:
    global _route_checked_at
    out = subprocess.run([WARP, "status"], capture_output=True, text=True, shell=False, timeout=60)
    status = (out.stdout or "").strip()
    with open(ROUTE_LOG, "a", encoding="ascii", newline="\n") as f:
        f.write(json.dumps({"utc": now(), "batch": batch, "status": status}) + "\n")
    print("route status:", status.replace("\n", " | "))
    if not re.search(r"Status update:\s*Connected", status):
        raise SystemExit("route not Connected: batch not started")
    _route_checked_at = time.time()
    return status


def _log_rows() -> list:
    if not LOG.exists():
        return []
    return [json.loads(x) for x in LOG.read_text(encoding="ascii").splitlines() if x.strip()]


def counts() -> dict:
    out = {}
    for r in _log_rows():
        out[r["venue"]] = out.get(r["venue"], 0) + 1
    return out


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
    t = None
    for r in _log_rows():
        if r["host"] == host:
            t = r["epoch_end"]
    if t is None:
        return
    gap = PACE - (time.time() - t)
    if gap > 0:
        time.sleep(gap + 0.3)


def _precheck(url, kind, window_end_ms, file_day):
    host, venue = classify(url, kind)
    if host in refused():
        raise SystemExit(f"host refused earlier, not used again: {host}")
    if counts().get(venue, 0) >= CAP:
        raise SystemExit(f"cap reached for {venue}: {CAP}")
    if kind == "data" and (window_end_ms is None or window_end_ms > DEV_END_MS):
        raise SystemExit(f"data request without a window end on or before 2022-06-30: {url}")
    if kind == "file" and (file_day is None or file_day > DEV_LAST_DAY):
        raise SystemExit(f"file request without a day on or before 2022-06-30: {url}")
    if _route_checked_at is None or time.time() - _route_checked_at > ROUTE_EVERY:
        route_check(f"auto before request to {host}")
    return host, venue


def _python_fetch(url, chunk_handler):
    req = urllib.request.Request(url, headers={"User-Agent": UA}, method="GET")
    status, headers, body, nbytes, err, cert_fail = None, {}, None, 0, None, False
    try:
        with _OPENER.open(req, timeout=90) as r:
            status = r.status
            headers = {k.lower(): v for k, v in r.headers.items()}
            if chunk_handler is None:
                body = r.read()
                nbytes = len(body)
            else:
                while True:
                    b = r.read(1 << 16)
                    if not b:
                        break
                    nbytes += len(b)
                    chunk_handler(b)
    except urllib.error.HTTPError as e:
        status = e.code
        headers = {k.lower(): v for k, v in (e.headers.items() if e.headers else [])}
        try:
            body = e.read()
            nbytes = len(body)
        except Exception:  # noqa: BLE001
            body = b""
    except urllib.error.URLError as e:
        err = f"URLError: {type(e.reason).__name__}: {e.reason!r}"
        cert_fail = "CERTIFICATE_VERIFY_FAILED" in str(e.reason).upper()
    except ssl.SSLError as e:
        err = f"SSLError: {e!r}"
        cert_fail = "CERTIFICATE_VERIFY_FAILED" in str(e).upper()
    except Exception as e:  # noqa: BLE001
        err = f"{type(e).__name__}: {e!r}"
    return status, headers, body, nbytes, err, cert_fail


def _curl_fetch(url, chunk_handler):
    """curl.exe with Schannel (the operating system's validator), verification ON. Argument list, no shell.
    Response headers go to a file in the build folder (no body there); the status to stderr."""
    hdr_file = BUILD / "facts" / "_curl_last_headers.txt"
    args = ["curl.exe", "--proto", "=https", "--tlsv1.2", "--max-time", "300", "-sS", "-A", UA,
            "-D", str(hdr_file), "--write-out", "%{stderr}KP034STATUS:%{http_code}\n", url]
    status, body, nbytes, err = None, None, 0, None
    proc = subprocess.Popen(args, stdout=subprocess.PIPE, stderr=subprocess.PIPE, shell=False)
    chunks = []
    while True:
        b = proc.stdout.read(1 << 16)
        if not b:
            break
        nbytes += len(b)
        if chunk_handler is None:
            chunks.append(b)
        else:
            chunk_handler(b)
    proc.wait()
    stderr = proc.stderr.read().decode("utf-8", "replace")
    m = re.search(r"KP034STATUS:(\d+)", stderr)
    if m and m.group(1) != "000":
        status = int(m.group(1))
    if proc.returncode != 0:
        err = f"curl exit {proc.returncode}: {re.sub(r'KP034STATUS:\d+', '', stderr).strip()[:300]}"
    headers = {}
    if hdr_file.exists():
        for line in hdr_file.read_text(encoding="latin-1").splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                headers[k.strip().lower()] = v.strip()
        hdr_file.unlink()
    if chunk_handler is None:
        body = b"".join(chunks)
    return status, headers, body, nbytes, err


def _one(url, tag, kind, window_end_ms, file_day, chunk_handler, client, retry_of=None):
    host, venue = _precheck(url, kind, window_end_ms, file_day)
    _wait_pace(host)
    t0 = time.time()
    cert_fail = False
    if client == "python":
        status, headers, body, nbytes, err, cert_fail = _python_fetch(url, chunk_handler)
    else:
        status, headers, body, nbytes, err = _curl_fetch(url, chunk_handler)
    t1 = time.time()
    saved = None
    if kind in ("doc", "listing") and body is not None and status is not None:
        d = BUILD / ("docs" if kind == "doc" else "listings") / venue
        d.mkdir(parents=True, exist_ok=True)
        ctype = headers.get("content-type", "")
        ext = ("json" if "json" in ctype else "pdf" if "pdf" in ctype else "xml" if "xml" in ctype
               else "html" if "html" in ctype else "txt")
        n = len(_log_rows()) + 1
        fpath = d / f"{n:04d}_{tag}.{ext}"
        fpath.write_bytes(body)
        saved = str(fpath.relative_to(BUILD))
    row = {"n": len(_log_rows()) + 1, "utc": now(), "epoch": t0, "epoch_end": t1, "seconds": round(t1 - t0, 3),
           "host": host, "venue": venue, "kind": kind,
           "client": "python-urllib" if client == "python" else "curl-schannel", "url": url,
           "status": status, "bytes": nbytes, "error": err, "tag": tag, "saved": saved, "retry_of": retry_of,
           "headers": {k: headers[k] for k in KEEP_HEADERS if k in headers}}
    _append(row)
    return status, headers, body, row, cert_fail


class StreamRestart(Exception):
    pass


def get(url, tag="req", kind="doc", window_end_ms=None, file_day=None, chunk_handler=None):
    """GET under the rules above. Returns (status, headers, body, row). body is None in stream mode."""
    client = "python"
    status, headers, body, row, cert_fail = _one(url, tag, kind, window_end_ms, file_day, chunk_handler, client)
    if cert_fail:
        host = row["host"]
        if host not in OS_ACCEPTED:
            _mark_refused(host, {"at": now(), "reason": "certificate failure; not accepted by the OS in step A"})
            return status, headers, body, row
        client = "curl"
        status, headers, body, row, _ = _one(url, tag + "_curl", kind, window_end_ms, file_day, chunk_handler,
                                             client, retry_of=row["n"])
    tries = 0
    while status is None and tries < NET_RETRIES:
        tries += 1
        if chunk_handler is not None and hasattr(chunk_handler, "reset"):
            chunk_handler.reset()
        print(f"network failure ({row['error']}); retry {tries} of {NET_RETRIES} in {NET_WAIT:.0f} s")
        time.sleep(NET_WAIT)
        status, headers, body, row, _ = _one(url, f"{tag}_net{tries}", kind, window_end_ms, file_day,
                                             chunk_handler, client, retry_of=row["n"])
    if status in REFUSAL:
        _mark_refused(row["host"], {"at": now(), "status": status, "url": url})
    return status, headers, body, row
