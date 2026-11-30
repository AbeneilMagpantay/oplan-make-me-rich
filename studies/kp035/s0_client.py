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
# KP-035 stage 0 copy (adapted from studies/kp034/s0_client.py, which is not modified).
BUILD = Path(__file__).resolve().parents[2] / "_build" / "kp035_stage0"
if BUILD.name != "kp035_stage0":
    raise SystemExit("base folder is not _build/kp035_stage0")
LOG = BUILD / "requests_log.jsonl"
ROUTE_LOG = BUILD / "route_log.jsonl"
# Refusals are recorded per route. Earlier routes' files stay untouched.
REFUSED = BUILD / "refused_hosts_route_own_warp.json"
ADDED = BUILD / "added_hosts.json"   # {"host": "venue"} for hosts added after their own handshake check
LOOK_DONE = BUILD / "facts" / "look_done.json"  # ["venue", ...]: step 1 (the look from his own country) done, no refusal
WARP = r"C:\Program Files\Cloudflare\Cloudflare WARP\warp-cli.exe"

# PASS 4 (KERNEL_PROPOSALS 2026-11-30, "warp on", commit b37a898): the owner's WARP tunnel, which keeps his OWN
# country. A batch runs only while warp-cli reads "Connected" and both neutral services give his own country,
# logged as "own". Hosts allowed after their own handshake through this route (tls_diag_result_own1.json).
HOSTS = {
    "www.htx.com": "htx", "huobiapi.github.io": "htx",
    "raw.githubusercontent.com": "htx", "github.com": "htx",   # the HTX demonstration repository ONLY
    "www.kraken.com": "kraken", "support.kraken.com": "kraken", "api.kraken.com": "kraken",
    "docs.kraken.com": "kraken", "assets.kraken.com": "kraken",
}  # Gate CLOSED by R1 (coordinator's ruling): no Gate host is allowed.
PATH_ONLY = {"raw.githubusercontent.com": "/hbdmapi/huobi_public_data/", "github.com": "/hbdmapi/huobi_public_data",
             "assets.kraken.com": "/marketing/institutions/Kraken_Trades_Full.zip.part",
             "futures.huobi.com": "/data/trades/"}  # HTX archive host (repository's base address), after handshake
# Before a venue's look is done, ONLY these URLs may be asked of it (step 1).
LOOK_URLS = {"htx": {"https://www.htx.com/", "https://www.htx.com/support/360000298561"},
             "kraken": {"https://www.kraken.com/", "https://www.kraken.com/legal/global-terms"}}
# Route-check hosts: only the two neutral services, only kind "route", not counted against any venue's cap.
ROUTE_HOSTS = {"www.cloudflare.com": "route", "ipinfo.io": "route"}
THIRD_SEEN = {"TW", "AU"}  # third countries of earlier passes: never acceptable in this pass
OS_ACCEPTED = set(HOSTS)  # every allowed host is handshaked through this route before its first request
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
    if kind == "route":
        if host not in ROUTE_HOSTS:
            raise SystemExit(f"route kind only for the two neutral services: {host}")
        return host, "route"
    hosts = _hosts()
    if host not in hosts:
        raise SystemExit(f"host not allowed: {host}")
    if kind not in ("doc", "listing", "data", "file", "head"):
        raise SystemExit(f"unknown kind {kind}")
    venue = hosts[host]
    if host in PATH_ONLY and not p.path.startswith(PATH_ONLY[host]):
        raise SystemExit(f"only {PATH_ONLY[host]} on {host}: {url}")
    if host == "assets.kraken.com" and kind != "head":
        raise SystemExit(f"archive parts by HEAD only: {url}")
    look = json.loads(LOOK_DONE.read_text(encoding="ascii")) if LOOK_DONE.exists() else []
    if venue not in look and url not in LOOK_URLS.get(venue, set()):
        raise SystemExit(f"the look from his own country is not done for {venue}: only its front and terms page ({url})")
    return host, venue


def _country_check() -> bool:
    """GET the two neutral services (generic client, bodies parsed in memory, never saved or printed whole).
    Prints both answers on the CONSOLE ONLY (compared by eye with the owner's country, which is written nowhere).
    Returns True only if both answers are present and agree, the trace shows warp=on, and the answer is not a third
    country of an earlier pass."""
    _, _, b1, _r1 = _plain_get("https://www.cloudflare.com/cdn-cgi/trace")
    _, _, b2, _r2 = _plain_get("https://ipinfo.io/json")
    loc, warp_on = None, False
    if b1:
        t1 = b1.decode("ascii", "replace")
        m = re.search(r"(?m)^loc=([A-Za-z]{2})\s*$", t1)
        loc = m.group(1).upper() if m else None
        warp_on = bool(re.search(r"(?m)^warp=(on|plus)\s*$", t1))
    country = None
    if b2:
        try:
            country = str(json.loads(b2.decode("utf-8", "replace")).get("country") or "").upper() or None
        except Exception:  # noqa: BLE001
            country = None
    print(f"route check (console only, compare by eye): trace loc={loc} warp_on={warp_on} ; ipinfo country={country}")
    return bool(loc) and loc == country and warp_on and loc not in THIRD_SEEN


def route_check(batch: str) -> str:
    global _route_checked_at
    out = subprocess.run([WARP, "status"], capture_output=True, text=True, shell=False, timeout=60)
    status = (out.stdout or "").strip()
    print("warp status:", status.replace("\n", " | "))
    connected = bool(re.search(r"Status update:\s*Connected", status))
    ok = connected and _country_check()
    with open(ROUTE_LOG, "a", encoding="ascii", newline="\n") as f:
        f.write(json.dumps({"utc": now(), "batch": batch, "warp_status": status,
                            "country": "own" if ok else "STOPPED (see console; recorded by hand)"}) + "\n")
    if not ok:
        raise SystemExit("route check failed (warp not Connected, or the services disagree, or not warp): stop")
    _route_checked_at = time.time()
    return status


def _plain_get(url):
    """One route-check request: logged (no body), at the pace, no cap (not a venue)."""
    host, venue = classify(url, "route")
    _wait_pace(host)
    t0 = time.time()
    status, headers, body, nbytes, err, _ = _python_fetch(url, None)
    t1 = time.time()
    row = {"n": len(_log_rows()) + 1, "utc": now(), "epoch": t0, "epoch_end": t1, "seconds": round(t1 - t0, 3),
           "host": host, "venue": venue, "kind": "route", "client": "python-urllib", "url": url,
           "status": status, "bytes": nbytes, "error": err, "tag": "route", "saved": None, "retry_of": None,
           "headers": {k: headers[k] for k in ("content-type", "date") if k in headers}}
    _append(row)
    return status, headers, body, row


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
    if kind == "head" and host != "assets.kraken.com" and file_day is None:
        raise SystemExit(f"HEAD without a file day: {url}")
    if kind == "head" and file_day is not None and file_day > DEV_LAST_DAY:
        raise SystemExit(f"no file dated after 2022-06-30 is asked, not even by HEAD: {url}")
    if _route_checked_at is None or time.time() - _route_checked_at > ROUTE_EVERY:
        route_check(f"auto before request to {host}")
    return host, venue


def _python_fetch(url, chunk_handler, method="GET"):
    req = urllib.request.Request(url, headers={"User-Agent": UA}, method=method)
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


def _curl_fetch(url, chunk_handler, method="GET"):
    """curl.exe with Schannel (the operating system's validator), verification ON. Argument list, no shell.
    Response headers go to a file in the build folder (no body there); the status to stderr."""
    hdr_file = BUILD / "facts" / "_curl_last_headers.txt"
    args = ["curl.exe", "--proto", "=https", "--tlsv1.2", "--max-time", "300", "-sS", "-A", UA,
            "-D", str(hdr_file), "--write-out", "%{stderr}KP034STATUS:%{http_code}\n"]
    if method == "HEAD":
        args.append("-I")
    args.append(url)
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


POST_DEV_DROP = ("content-length", "last-modified", "etag", "age", "x-amz-meta-mtime", "content-range")


def _one(url, tag, kind, window_end_ms, file_day, chunk_handler, client, retry_of=None, post_dev=False):
    host, venue = _precheck(url, kind, window_end_ms, file_day)
    _wait_pace(host)
    method = "HEAD" if kind == "head" else "GET"
    t0 = time.time()
    cert_fail = False
    if client == "python":
        status, headers, body, nbytes, err, cert_fail = _python_fetch(url, chunk_handler, method)
    else:
        status, headers, body, nbytes, err = _curl_fetch(url, chunk_handler, method)
    t1 = time.time()
    if post_dev:  # a file dated after 2022-06-30: existence only; no size, no date of change is kept
        headers = {k: v for k, v in headers.items() if k not in POST_DEV_DROP}
        body = None
    if host == "assets.kraken.com":  # archive parts running past DEV: size and existence only, no date of change
        headers = {k: v for k, v in headers.items() if k not in ("last-modified", "etag", "age", "x-amz-meta-mtime")}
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
    """GET (or HEAD with kind "head") under the rules above. Returns (status, headers, body, row)."""
    post_dev = kind == "head" and file_day is not None and file_day > DEV_LAST_DAY
    client = "python"
    status, headers, body, row, cert_fail = _one(url, tag, kind, window_end_ms, file_day, chunk_handler, client,
                                                 post_dev=post_dev)
    if cert_fail:
        host = row["host"]
        if host not in OS_ACCEPTED:
            _mark_refused(host, {"at": now(), "reason": "certificate failure; not accepted by the OS in step A"})
            return status, headers, body, row
        client = "curl"
        status, headers, body, row, _ = _one(url, tag + "_curl", kind, window_end_ms, file_day, chunk_handler,
                                             client, retry_of=row["n"], post_dev=post_dev)
    tries = 0
    while status is None and tries < NET_RETRIES:
        tries += 1
        if chunk_handler is not None and hasattr(chunk_handler, "reset"):
            chunk_handler.reset()
        print(f"network failure ({row['error']}); retry {tries} of {NET_RETRIES} in {NET_WAIT:.0f} s")
        time.sleep(NET_WAIT)
        status, headers, body, row, _ = _one(url, f"{tag}_net{tries}", kind, window_end_ms, file_day,
                                             chunk_handler, client, retry_of=row["n"], post_dev=post_dev)
    if status in REFUSAL:
        _mark_refused(row["host"], {"at": now(), "status": status, "url": url})
    return status, headers, body, row
