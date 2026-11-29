"""KP-033 stage 0: the one HTTP client of every scripted request (standard library only).

Adapted from studies/kp032/s0_client.py (that file is not modified).

- User-Agent exactly "data-research-script/1.0"; no other header added (no Origin, Referer, cookie, key, account or
  contact detail). No proxy (empty ProxyHandler). Redirects are never followed.
- Allowed hosts only. Data services (each capped at 40 requests, counted from the log, at most one request per
  5 s per host): upbit (api.upbit.com), deribit (www.deribit.com /api/...), bitvavo (api.bitvavo.com),
  cdd (www.cryptodatadownload.com /cdd/...). Documentation hosts (bodies saved under <build>/docs/<host>/).
  Refused outright: api.aggr.trade, every host of the five blocked venues, and Bitstamp (block page in step 1).
- Data bodies are NEVER written to disk: JSON is parsed in memory; whole-history files are read as a stream line
  by line, and the caller's handler drops rows after 2022-06-30 at the door.
- A data request must name its window end, which must not be after 2022-06-30 23:00 UTC, unless it is one of the
  at most two "recent_day" count requests per service, or a whole-history file (stream mode).
- 429/403: wait as Retry-After says (at most 120 s), retry ONCE; a second refusal marks the host refused.
- Certificates: verification is never disabled. If Python fails certificate verification for a host whose
  certificate the operating system ACCEPTED in step 1 (OS_ACCEPTED), the same request is sent once with Windows
  curl.exe (Schannel, the operating system's validator), argument list, --proto =https --tlsv1.2 --max-time 60,
  the same User-Agent, no other header, no -L, never -k. Each log row says which client made it.
- Log: <build>/requests_log.jsonl, <build> = $KP033_BUILD or the folder above this script's folder.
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
from datetime import datetime, timezone
from pathlib import Path

UA = "data-research-script/1.0"
# The copy that ran on 2026-11-29 lived under _build/kp033_stage0/scripts/ and used the folder above itself; this
# copy points at the same git-ignored folder from its place in the repository. Nothing is written next to it.
BUILD = Path(os.environ.get("KP033_BUILD", str(Path(__file__).resolve().parents[2] / "_build" / "kp033_stage0")))
LOG = BUILD / "requests_log.jsonl"
REFUSED = BUILD / "refused_hosts.json"

REFUSE_RE = re.compile(r"(bybit|okx|okex|coinbase|bitfinex|kraken|bitstamp)", re.I)
REFUSE_EXACT = {"api.aggr.trade"}
# Hosts the operating system accepted in step 1 (tls_diag_result_run1.json / run2.json).
OS_ACCEPTED = {"upbit.com", "api.upbit.com", "docs.upbit.com", "global-docs.upbit.com", "www.deribit.com",
               "docs.deribit.com", "support.deribit.com", "insights.deribit.com", "history.deribit.com",
               "www.cryptodatadownload.com", "bitvavo.com", "api.bitvavo.com", "docs.bitvavo.com",
               "www.upbit.com", "www.bitvavo.com"}
DOC_HOSTS = {"upbit.com", "docs.upbit.com", "global-docs.upbit.com", "www.deribit.com", "docs.deribit.com",
             "support.deribit.com", "insights.deribit.com", "bitvavo.com", "docs.bitvavo.com",
             "www.cryptodatadownload.com", "www.upbit.com", "www.bitvavo.com"}
CAP_DATA = 40
CAP_DOCS = 150
PACE_DATA = 5.0
PACE_DOCS = 2.0
MAX_WAIT = 120.0
EXC_CAP = {"recent_day": 2}
DEV_END_MS = int(datetime(2022, 6, 30, 23, 0, tzinfo=timezone.utc).timestamp() * 1000)
LIMIT_HEADERS = ("retry-after", "remaining-req", "x-ratelimit-limit", "x-ratelimit-remaining", "x-ratelimit-reset",
                 "bitvavo-ratelimit-remaining", "bitvavo-ratelimit-resetat", "ratelimit", "ratelimit-policy",
                 "server", "date", "content-type", "content-length", "last-modified", "etag", "cache-control",
                 "age", "cf-cache-status", "x-cache", "location", "content-encoding")


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):  # noqa: D401
        return None


_OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}), _NoRedirect(),
                                      urllib.request.HTTPSHandler(context=ssl.create_default_context()))


def classify(url: str):
    """Returns (group, service) for an allowed URL; raises SystemExit otherwise."""
    p = urllib.parse.urlsplit(url)
    host = (p.hostname or "").lower()
    if p.scheme != "https":
        raise SystemExit(f"https only: {url}")
    if host in REFUSE_EXACT or REFUSE_RE.search(host):
        raise SystemExit(f"host refused by rule: {host}")
    if host == "api.upbit.com":
        return "data", "upbit"
    if host == "api.bitvavo.com":
        return "data", "bitvavo"
    if host in ("www.deribit.com", "history.deribit.com") and p.path.startswith("/api/"):
        return "data", "deribit"
    if host == "www.cryptodatadownload.com" and p.path.startswith("/cdd/"):
        return "data", "cdd"
    if host in DOC_HOSTS:
        return "docs", "docs"
    raise SystemExit(f"host not allowed: {host}")


def now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")


def _log_rows() -> list:
    if not LOG.exists():
        return []
    return [json.loads(x) for x in LOG.read_text(encoding="ascii").splitlines() if x.strip()]


def counts() -> dict:
    out = {"docs": 0, "upbit": 0, "deribit": 0, "bitvavo": 0, "cdd": 0}
    exc = {}
    for r in _log_rows():
        out[r["service"]] = out.get(r["service"], 0) + 1
        if r.get("exception"):
            k = f"{r['service']}:{r['exception']}"
            exc[k] = exc.get(k, 0) + 1
    out["exceptions"] = exc
    return out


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


def _wait_pace(host: str, group: str) -> None:
    t = None
    for r in _log_rows():
        if r["host"] == host:
            t = r["epoch"]
    if t is None:
        return
    gap = (PACE_DATA if group == "data" else PACE_DOCS) - (time.time() - t)
    if gap > 0:
        time.sleep(gap + 0.2)


def _precheck(url, group, service, window_end_ms, exception, stream):
    host = urllib.parse.urlsplit(url).hostname.lower()
    if host in refused():
        raise SystemExit(f"host refused earlier, not used again: {host}")
    c = counts()
    if group == "data":
        if c.get(service, 0) >= CAP_DATA:
            raise SystemExit(f"cap reached for {service}: {CAP_DATA}")
        if exception is not None:
            if exception not in EXC_CAP:
                raise SystemExit(f"unknown exception {exception}")
            if c["exceptions"].get(f"{service}:{exception}", 0) >= EXC_CAP[exception]:
                raise SystemExit(f"exception cap reached: {service}:{exception}")
        elif not stream:
            if window_end_ms is None or window_end_ms > DEV_END_MS:
                raise SystemExit(f"window end after 2022-06-30 23:00 UTC or not named: {url}")
    elif c["docs"] >= CAP_DOCS:
        raise SystemExit("docs cap reached")
    return host


def _python_fetch(url, line_handler):
    """Returns (status, headers, body_bytes_or_None, nbytes, err, cert_fail)."""
    req = urllib.request.Request(url, headers={"User-Agent": UA}, method="GET")
    status, headers, body, nbytes, err, cert_fail = None, {}, None, 0, None, False
    try:
        with _OPENER.open(req, timeout=60) as r:
            status = r.status
            headers = {k.lower(): v for k, v in r.headers.items()}
            if line_handler is None:
                body = r.read()
                nbytes = len(body)
            else:
                for raw in r:
                    nbytes += len(raw)
                    line_handler(raw.decode("utf-8", "replace").rstrip("\r\n"))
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


MARK = "\n__KP033_HTTP_STATUS__:"


def _curl_fetch(url, line_handler):
    """curl.exe with Schannel (the operating system's validator), verification ON. Argument list, no shell."""
    args = ["curl.exe", "--proto", "=https", "--tlsv1.2", "--max-time", "60", "-sS", "-A", UA,
            "--write-out", MARK + "%{http_code}\n", url]
    status, body, nbytes, err = None, None, 0, None
    proc = subprocess.Popen(args, stdout=subprocess.PIPE, stderr=subprocess.PIPE, shell=False)
    chunks = []
    pending = None
    for raw in proc.stdout:
        line = raw.decode("utf-8", "replace")
        if line.startswith(MARK.strip("\n")):
            try:
                status = int(line.split(":", 1)[1].strip())
            except ValueError:
                status = None
            continue
        nbytes += len(raw)
        if line_handler is None:
            chunks.append(raw)
        else:
            if pending is not None:
                line_handler(pending)
            pending = line.rstrip("\r\n")
    if line_handler is not None and pending is not None and pending != "":
        line_handler(pending)
    proc.wait()
    stderr = proc.stderr.read().decode("utf-8", "replace").strip()
    if proc.returncode != 0:
        err = f"curl exit {proc.returncode}: {stderr[:300]}"
    if line_handler is None:
        body = b"".join(chunks)
        if body.endswith(b"\n"):
            body = body[:-1]  # the newline curl's --write-out marker added
    return status, {}, body, nbytes, err


def _one(url, tag, group, service, window_end_ms, exception, line_handler, client):
    host = _precheck(url, group, service, window_end_ms, exception, line_handler is not None)
    _wait_pace(host, group)
    t0 = time.time()
    cert_fail = False
    if client == "python":
        status, headers, body, nbytes, err, cert_fail = _python_fetch(url, line_handler)
    else:
        status, headers, body, nbytes, err = _curl_fetch(url, line_handler)
    saved = None
    if group == "docs" and body is not None and status is not None:
        d = BUILD / "docs" / host
        d.mkdir(parents=True, exist_ok=True)
        ctype = headers.get("content-type", "")
        ext = "json" if "json" in ctype else ("pdf" if "pdf" in ctype else ("html" if "html" in ctype or client != "python" else "txt"))
        n = len(_log_rows()) + 1
        fpath = d / f"{n:04d}_{tag}.{ext}"
        fpath.write_bytes(body)
        saved = str(fpath.relative_to(BUILD))
    row = {"n": len(_log_rows()) + 1, "utc": now(), "epoch": t0, "host": host, "group": group, "service": service,
           "client": "python-urllib" if client == "python" else "curl-schannel", "url": url,
           "status": status, "bytes": nbytes, "error": err, "tag": tag, "saved": saved, "exception": exception,
           "body_saved": saved is not None, "headers": {k: headers[k] for k in LIMIT_HEADERS if k in headers}}
    _append(row)
    return status, headers, body, row, cert_fail


def get(url, tag="req", window_end_ms=None, exception=None, line_handler=None):
    """GET with the refusal law and the certificate ruling. Returns (status, headers, body, row).
    Data bodies are returned in memory only (body is None in stream mode)."""
    group, service = classify(url)
    status, headers, body, row, cert_fail = _one(url, tag, group, service, window_end_ms, exception, line_handler,
                                                 "python")
    if cert_fail:
        host = row["host"]
        if host not in OS_ACCEPTED:
            _mark_refused(host, {"at": now(), "reason": "certificate failure; not accepted by the OS in step 1"})
            return status, headers, body, row
        status, headers, body, row, _ = _one(url, tag + "_curl", group, service, window_end_ms, exception,
                                             line_handler, "curl")
    if status in (429, 403):
        ra = headers.get("retry-after")
        try:
            wait = min(float(ra), MAX_WAIT) if ra is not None else 10.0
        except ValueError:
            wait = 30.0
        time.sleep(max(wait, PACE_DATA))
        client = "curl" if row["client"].startswith("curl") else "python"
        status, headers, body, row, _ = _one(url, tag + "_retry", group, service, window_end_ms, exception,
                                             line_handler, client)
        if status in (429, 403):
            _mark_refused(row["host"], {"at": now(), "status": status})
    return status, headers, body, row
