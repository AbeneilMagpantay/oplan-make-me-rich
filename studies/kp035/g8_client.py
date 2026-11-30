"""KP-035, generation 8, round 1: the ONE HTTP client of stage 2 (written in stage 1, NOT run then).

Based on studies/kp035/s0_client.py, copied and adapted here (that committed file is not modified and not imported):
the same generic client and the same refusals, with this study's hosts, kinds, caps and route check.

- User-Agent exactly "data-research-script/1.0"; no other header, except a Range header on the archive host (and
  only there). No proxy (empty ProxyHandler); redirects never followed; certificate verification never disabled. A
  verification failure stops the batch (nothing is worked around; no other client is tried).
- Allowed requests ONLY (checked from the URL itself before anything is sent):
    htx            HEAD / GET https://www.htx.com/data/data/trades/swap/daily/<SYM>/<SYM>-trades-<YYYY-MM-DD>.zip and
                   GET of its checksum file (.CHECKSUM, or .zip.CHECKSUM; g8_fetch asks it only for the 24 files of the
                   revision sample, ruling G7), SYM = BTC-USD or ETH-USD, the day from
                   2019-11-02 to 2022-06-30: no file dated after 2022-06-30 is named, not even by HEAD; no listing
    kraken_archive GET with a Range header of https://assets.kraken.com/marketing/institutions/Kraken_Trades_Full.zip.
                   part00 .. part13; the answer must be 206 with the asked range and the part's known size, else the
                   connection is closed before any byte of the body is read and the batch stops
    kraken_api     GET https://api.kraken.com/0/public/Trades?pair=XBTUSD|ETHUSD&since=<s>&count=1000, s a whole second
                   from 2019-11-01 to one day before 2022-07-01 (the page of 1,000 trades then ends inside DEV)
    route          GET https://www.cloudflare.com/cdn-cgi/trace and https://ipinfo.io/json (the route check only)
- Caps per service (ruling G7), counted from the request log, every try included: htx 2,200, kraken_archive 80,
  kraken_api 30
  (route: 600). At least 5 s between the end of one request and the start of the next to the same host.
- A refusal by a venue (401, 403, 429, 451) is not retried: the host is marked refused and the batch stops. A failure
  for a network reason is retried at most twice, 30 s apart (whole files and pages from the start; a ranged read is
  resumed by the caller from the next byte); each try counts toward the cap.
- THE ROUTE (KP-034, KP-035, the brief of generation 8): before the first request of every batch, and again before any
  request once 10 minutes have passed: (1) the tunnel client's own read-only status command must read "Connected"
  (the client is never switched, set or changed); (2) both neutral services must answer, the trace must show the
  tunnel on, and both must give the owner's OWN country, compared IN MEMORY with the two-letter code that the stage-2
  worker writes by hand at run time into _build/kp035/own_country.txt (git-ignored, never committed, never printed).
  The route log keeps only "own" or "not own". If the check fails, the batch does not start and nothing is tried
  another way. The services' answers (they hold the machine's address and provider) are parsed in memory and never
  saved or printed.
- Log: _build/kp035/requests_log.jsonl (no body); route log: _build/kp035/route_log.jsonl. The folder is made at the
  first request, never by a plan print or a test.
"""
from __future__ import annotations

import json
import os
import re
import socket
import ssl
import subprocess
import time
import urllib.error
import urllib.parse
import urllib.request
import http.client
from datetime import date, datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
UA = "data-research-script/1.0"
BUILD = ROOT / "_build" / "kp035"
WARP = r"C:\Program Files\Cloudflare\Cloudflare WARP\warp-cli.exe"
CAPS = {"htx": 2200, "kraken_archive": 80, "kraken_api": 30, "route": 600}      # ruling G7
PACE = 5.0
NET_RETRIES = 2
NET_WAIT = 30.0
ROUTE_EVERY = 600.0
REFUSAL = (401, 403, 429, 451)
FIRST_DAY, LAST_DAY = date(2019, 11, 2), date(2022, 6, 30)
FLOOR_S = int(datetime(2019, 11, 1, tzinfo=timezone.utc).timestamp())
CEIL_S = int(datetime(2022, 7, 1, tzinfo=timezone.utc).timestamp())
PART_SIZES = (2_097_152_000,) * 13 + (1_253_291_234,)
MAX_BODY = 8 * 1024 * 1024
HTX_PATH = re.compile(r"^/data/data/trades/swap/daily/(BTC-USD|ETH-USD)/(BTC-USD|ETH-USD)-trades-(\d{4})-(\d{2})-(\d{2})"
                      r"\.(zip|CHECKSUM|zip\.CHECKSUM)$")
ARCH_PATH = re.compile(r"^/marketing/institutions/Kraken_Trades_Full\.zip\.part(\d{2})$")
ROUTE_URLS = {"https://www.cloudflare.com/cdn-cgi/trace": "www.cloudflare.com", "https://ipinfo.io/json": "ipinfo.io"}
KEEP_HEADERS = ("content-length", "content-range", "content-type", "etag", "last-modified", "date", "accept-ranges",
                "retry-after", "server", "cf-cache-status")
KIND_SERVICE = {"head": "htx", "file": "htx", "checksum": "htx", "range": "kraken_archive", "data": "kraken_api",
                "route": "route"}


class RouteStop(SystemExit):
    pass


def now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")


def paths() -> dict:
    return {"log": BUILD / "requests_log.jsonl", "route": BUILD / "route_log.jsonl",
            "refused": BUILD / "refused_hosts.json", "own": BUILD / "own_country.txt"}


# ---------------------------------------------------------------- what may be asked (checked before any network use)
def classify(url: str, kind: str) -> dict:
    """Raises SystemExit for anything this study may not ask; else {host, service, ...}."""
    p = urllib.parse.urlsplit(url)
    host = (p.hostname or "").lower()
    if p.scheme != "https" or p.port not in (None, 443) or p.username or p.password or p.fragment:
        raise SystemExit(f"https on the default port only, no credentials: {url}")
    if kind not in KIND_SERVICE:
        raise SystemExit(f"unknown kind {kind}")
    if kind == "route":
        base = f"https://{host}{p.path}"
        if base not in ROUTE_URLS or p.query:
            raise SystemExit(f"route kind only for the two neutral services: {url}")
        return {"host": host, "service": "route"}
    if kind in ("head", "file", "checksum"):
        m = HTX_PATH.match(p.path)
        if host != "www.htx.com" or not m or p.query or m.group(1) != m.group(2):
            raise SystemExit(f"not an HTX daily trade file of this study: {url}")
        try:
            day = date(int(m.group(3)), int(m.group(4)), int(m.group(5)))
        except ValueError:
            raise SystemExit(f"not a date: {url}")
        if day > LAST_DAY:
            raise SystemExit(f"no file dated after 2022-06-30 is asked, not even by HEAD: {url}")
        if day < FIRST_DAY:
            raise SystemExit(f"no file dated before 2019-11-02: {url}")
        is_ck = m.group(6) != "zip"
        if (kind == "checksum") != is_ck:
            raise SystemExit(f"kind {kind} does not match the file asked: {url}")
        return {"host": host, "service": "htx", "day": day, "symbol": m.group(1)}
    if kind == "range":
        m = ARCH_PATH.match(p.path)
        if host != "assets.kraken.com" or not m or p.query or not (0 <= int(m.group(1)) <= 13):
            raise SystemExit(f"not a part of the archive: {url}")
        return {"host": host, "service": "kraken_archive", "part": int(m.group(1))}
    # kind == "data"
    q = urllib.parse.parse_qs(p.query, keep_blank_values=True, strict_parsing=False)
    if host != "api.kraken.com" or p.path != "/0/public/Trades" or set(q) != {"pair", "since", "count"}:
        raise SystemExit(f"not the public Trades interface as this study asks it: {url}")
    if any(len(v) != 1 for v in q.values()) or q["pair"][0] not in ("XBTUSD", "ETHUSD") or q["count"][0] != "1000":
        raise SystemExit(f"pair XBTUSD or ETHUSD and count 1000 only: {url}")
    s = q["since"][0]
    if not s.isdigit() or not (FLOOR_S <= int(s) <= CEIL_S - 86400):
        raise SystemExit(f"since must be a whole second from 2019-11-01 to one day before 2022-07-01: {url}")
    return {"host": host, "service": "kraken_api", "since": int(s)}


# ---------------------------------------------------------------- state from the log (read once per process)
_STATE = {"loaded": False, "counts": {}, "last_end": {}, "n": 0, "route_at": None}


def _load_state():
    if _STATE["loaded"]:
        return
    lp = paths()["log"]
    if lp.exists():
        for line in lp.read_text(encoding="ascii").splitlines():
            if not line.strip():
                continue
            r = json.loads(line)
            _STATE["counts"][r["service"]] = _STATE["counts"].get(r["service"], 0) + 1
            _STATE["last_end"][r["host"]] = r["epoch_end"]
            _STATE["n"] = max(_STATE["n"], int(r["n"]))
    _STATE["loaded"] = True


def counts() -> dict:
    _load_state()
    return dict(_STATE["counts"])


def refused() -> dict:
    p = paths()["refused"]
    return json.loads(p.read_text(encoding="ascii")) if p.exists() else {}


def _mark_refused(host: str, info: dict) -> None:
    d = refused()
    d[host] = info
    BUILD.mkdir(parents=True, exist_ok=True)
    paths()["refused"].write_text(json.dumps(d, indent=1, sort_keys=True) + "\n", encoding="ascii", newline="\n")


def _append(row: dict) -> None:
    BUILD.mkdir(parents=True, exist_ok=True)
    with open(paths()["log"], "a", encoding="ascii", newline="\n") as f:
        f.write(json.dumps(row, sort_keys=True) + "\n")
        f.flush()
        os.fsync(f.fileno())
    _STATE["counts"][row["service"]] = _STATE["counts"].get(row["service"], 0) + 1
    _STATE["last_end"][row["host"]] = row["epoch_end"]
    _STATE["n"] = int(row["n"])


def _wait_pace(host: str) -> None:
    t = _STATE["last_end"].get(host)
    if t is None:
        return
    gap = PACE - (time.time() - t)
    if gap > 0:
        time.sleep(gap + 0.3)


# ---------------------------------------------------------------- the network (replaced by stubs in the tests)
class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):  # noqa: D401
        return None


_OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}), _NoRedirect(),
                                      urllib.request.HTTPSHandler(context=ssl.create_default_context()))


def _fetch(url: str, headers: dict, handler, method: str = "GET", check=None) -> dict:
    """One HTTP exchange. check(status, headers) -> None or a reason: called BEFORE any byte of the body is read; a
    reason closes the connection unread. handler(chunk): the body in chunks (it may raise an exception with
    stop_stream = True to end the exchange at once). Returns status, headers, body (no handler), bytes, error."""
    req = urllib.request.Request(url, headers=dict({"User-Agent": UA}, **(headers or {})), method=method)
    out = {"status": None, "headers": {}, "body": None, "bytes": 0, "error": None, "stopped": False,
           "refused_unread": None, "cert_fail": False}
    try:
        with _OPENER.open(req, timeout=90) as r:
            out["status"] = r.status
            out["headers"] = {k.lower(): v for k, v in r.headers.items()}
            if check is not None:
                why = check(r.status, out["headers"])
                if why:
                    out["refused_unread"] = why
                    return out
            if method == "HEAD":
                out["body"] = b""
            elif handler is None:
                b = r.read(MAX_BODY + 1)
                if len(b) > MAX_BODY:
                    out["error"] = "body larger than the limit for an in-memory answer"
                    return out
                out["body"], out["bytes"] = b, len(b)
            else:
                while True:
                    b = r.read(1 << 16)
                    if not b:
                        break
                    out["bytes"] += len(b)
                    try:
                        handler(b)
                    except Exception as e:  # noqa: BLE001
                        if getattr(e, "stop_stream", False):
                            out["stopped"] = True
                            break
                        raise
    except urllib.error.HTTPError as e:
        out["status"] = e.code
        out["headers"] = {k.lower(): v for k, v in (e.headers.items() if e.headers else [])}
        try:
            out["body"] = e.read(65536)
        except Exception:  # noqa: BLE001
            out["body"] = b""
    except urllib.error.URLError as e:
        out["error"] = f"URLError: {type(e.reason).__name__}"
        out["cert_fail"] = "CERTIFICATE_VERIFY_FAILED" in str(e.reason).upper()
    except ssl.SSLError as e:
        out["error"] = f"SSLError: {type(e).__name__}"
        out["cert_fail"] = "CERTIFICATE_VERIFY_FAILED" in str(e).upper()
    except (socket.timeout, TimeoutError, ConnectionError, http.client.HTTPException, OSError) as e:
        out["error"] = f"{type(e).__name__}"
    return out


def _warp_status() -> str:
    """The tunnel client's own read-only status command (never a command that changes anything)."""
    r = subprocess.run([WARP, "status"], capture_output=True, text=True, shell=False, timeout=60)
    return r.stdout or ""


# ---------------------------------------------------------------- the route check
def _expected_country() -> str:
    p = paths()["own"]
    if not p.exists():
        raise RouteStop("the route check needs the owner's two-letter code in _build/kp035/own_country.txt, written by "
                        "hand at run time: stop")
    code = p.read_text(encoding="ascii", errors="replace").strip().upper()
    if not re.fullmatch(r"[A-Z]{2}", code):
        raise RouteStop("_build/kp035/own_country.txt does not hold a two-letter code: stop")
    return code


def _route_get(url: str) -> bytes | None:
    info = classify(url, "route")
    host = info["host"]
    _load_state()
    if counts().get("route", 0) >= CAPS["route"]:
        raise RouteStop("the cap of route-check requests is reached: stop")
    _wait_pace(host)
    t0 = time.time()
    r = _fetch(url, {}, None)
    t1 = time.time()
    _append({"n": _STATE["n"] + 1, "utc": now(), "epoch": t0, "epoch_end": t1, "seconds": round(t1 - t0, 3),
             "host": host, "service": "route", "kind": "route", "url": url, "status": r["status"], "bytes": r["bytes"],
             "error": r["error"], "tag": "route", "retry_of": None, "range": None,
             "headers": {k: r["headers"][k] for k in ("content-type", "date") if k in r["headers"]}})
    return r["body"] if r["status"] == 200 else None


def route_check(batch: str) -> None:
    """Stops (RouteStop) unless the tunnel reads Connected and both services give the owner's own country. Logs only
    "own" or "not own"; prints nothing about the country."""
    expected = _expected_country()
    status = _warp_status()
    connected = bool(re.search(r"Status update:\s*Connected", status))
    ok, warp_on = False, False
    if connected:
        b1 = _route_get("https://www.cloudflare.com/cdn-cgi/trace")
        b2 = _route_get("https://ipinfo.io/json")
        loc = None
        if b1:
            t1 = b1.decode("ascii", "replace")
            m = re.search(r"(?m)^loc=([A-Za-z]{2})\s*$", t1)
            loc = m.group(1).upper() if m else None
            warp_on = bool(re.search(r"(?m)^warp=(on|plus)\s*$", t1))
        country = None
        if b2:
            try:
                country = str(json.loads(b2.decode("utf-8", "replace")).get("country") or "").upper() or None
            except ValueError:
                country = None
        ok = bool(loc) and loc == country == expected and warp_on
        loc = country = b1 = b2 = None
    BUILD.mkdir(parents=True, exist_ok=True)
    with open(paths()["route"], "a", encoding="ascii", newline="\n") as f:
        f.write(json.dumps({"utc": now(), "batch": batch, "tunnel_connected": connected, "trace_tunnel_on": warp_on,
                            "country": "own" if ok else "not own"}) + "\n")
    print(f"route check ({batch}): {'own' if ok else 'NOT OWN or tunnel not connected: STOP'}")
    if not ok:
        raise RouteStop("route check failed: the batch does not start and nothing is tried another way")
    _STATE["route_at"] = time.time()


def _route_due() -> bool:
    return _STATE["route_at"] is None or time.time() - _STATE["route_at"] > ROUTE_EVERY


# ---------------------------------------------------------------- requests
def _precheck(url: str, kind: str) -> dict:
    info = classify(url, kind)
    _load_state()
    if info["host"] in refused():
        raise SystemExit(f"host refused earlier, not used again: {info['host']}")
    if counts().get(info["service"], 0) >= CAPS[info["service"]]:
        raise SystemExit(f"this study's cap is reached for {info['service']}: {CAPS[info['service']]}")
    if _route_due():
        route_check(f"auto before a request to {info['host']}")
    return info


def _one(url, kind, tag, handler, headers=None, check=None, retry_of=None) -> tuple:
    info = _precheck(url, kind)
    host = info["host"]
    _wait_pace(host)
    t0 = time.time()
    r = _fetch(url, headers or {}, handler, "HEAD" if kind == "head" else "GET", check)
    t1 = time.time()
    keep = dict(r["headers"])
    if host == "assets.kraken.com":                       # the archive runs past DEV: no date of change is kept
        keep = {k: v for k, v in keep.items() if k not in ("last-modified", "etag", "age")}
    row = {"n": _STATE["n"] + 1, "utc": now(), "epoch": t0, "epoch_end": t1, "seconds": round(t1 - t0, 3),
           "host": host, "service": info["service"], "kind": kind, "url": url, "status": r["status"],
           "bytes": r["bytes"], "error": r["error"], "tag": tag, "retry_of": retry_of,
           "range": (headers or {}).get("Range"), "stopped_by_reader": r["stopped"],
           "closed_unread": r["refused_unread"], "headers": {k: keep[k] for k in KEEP_HEADERS if k in keep}}
    _append(row)
    if r["cert_fail"]:
        raise SystemExit(f"certificate verification failed for {host}: stop (nothing is worked around)")
    if r["status"] in REFUSAL:
        _mark_refused(host, {"at": now(), "status": r["status"], "url": url})
        raise SystemExit(f"refused by the venue ({r['status']}) at {host}: the host is marked refused; stop")
    return r, row


def get(url: str, kind: str, tag: str, handler=None) -> tuple:
    """head / file / checksum / data. Network failures retried at most twice, 30 s apart (handler.reset() first).
    Returns (status, headers, body, row)."""
    if kind == "range":
        raise SystemExit("ranged reads go through get_range only")
    r, row = _one(url, kind, tag, handler)
    tries = 0
    while (r["status"] is None or r["error"]) and not r["stopped"] and tries < NET_RETRIES:
        tries += 1
        if handler is not None and hasattr(handler, "reset"):
            handler.reset()
        print(f"network failure ({r['error']}); retry {tries} of {NET_RETRIES} in {NET_WAIT:.0f} s")
        time.sleep(NET_WAIT)
        r, row = _one(url, kind, f"{tag}_net{tries}", handler, retry_of=row["n"])
    if r["status"] is None or (r["error"] and not r["stopped"]):
        raise SystemExit(f"network failure after {NET_RETRIES} retries: {url}")
    return r["status"], r["headers"], r["body"], row


def get_range(part: int, first: int, last: int, handler, tag: str) -> dict:
    """One ranged GET of an archive part. The answer must be 206 with exactly the range asked and the part's known
    size; otherwise the connection is closed before any byte of the body is read and the batch stops. A network
    failure is returned (status None, or the bytes short of the range) for the caller to resume."""
    if not (0 <= part <= 13) or first < 0 or last < first or last >= PART_SIZES[part]:
        raise SystemExit(f"a range outside part {part}: {first}..{last}")
    url = f"https://assets.kraken.com/marketing/institutions/Kraken_Trades_Full.zip.part{part:02d}"
    want = f"bytes {first}-{last}/{PART_SIZES[part]}"

    def check(status, headers):
        if status != 206:
            return f"status {status}, not 206 (the range was not honoured)"
        cr = (headers.get("content-range") or "").strip()
        if cr != want:
            return f"content-range {cr!r} is not {want!r} (another range, or the part's size changed)"
        return None

    r, row = _one(url, "range", tag, handler, headers={"Range": f"bytes={first}-{last}"}, check=check)
    if r["refused_unread"]:
        raise SystemExit(f"archive part {part}: {r['refused_unread']}; closed unread: stop")
    return {"status": r["status"], "bytes": r["bytes"], "stopped": r["stopped"], "error": r["error"], "n": row["n"]}
