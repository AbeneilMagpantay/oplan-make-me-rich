"""KP-041 stage A: fetch ONE public page (or a HEAD) from this machine, standard library only.

    python -I f0_fetch.py <work> <label> <url> [--head]

- Generic User-Agent "research-facts/1.0"; no cookie, no other identifying header; certificates verified
  (the default context; never disabled).
- At least 1.1 s between two requests to the same host (read back from <work>/requests.jsonl).
- Host allowlist below; on fapi.binance.com only /fapi/v1/ping and /fapi/v1/time, once each.
- On data.binance.vision and the archive's listing bucket no .zip is fetched with GET (HEAD only).
- Redirects are followed by hand (at most 5 hops), each hop is checked against the allowlist and logged.
- Writes <work>/pages/<label>.body, <label>.meta.json and <label>.txt (text of an HTML page, scripts and
  styles removed). These raw files stay in <work>, outside the repository.
- Every request is appended to <work>/requests.jsonl (time, host, method, url, status or failure kind).
Exit 0 = HTTP 2xx, 3 = refused/blocked/other status, 4 = certificate failure, 5 = network failure, 6 = not allowed.
"""
import datetime as dt
import html.parser
import json
import ssl
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

UA = "research-facts/1.0"
PAUSE_S = 1.1
VENUE_HOSTS = {"www.binance.com", "binance.com", "developers.binance.com", "binance-docs.github.io",
               "data.binance.vision", "s3-ap-northeast-1.amazonaws.com"}
REPO_HOSTS = {"github.com", "raw.githubusercontent.com"}
FAPI = "fapi.binance.com"
FAPI_PATHS = {"/fapi/v1/ping", "/fapi/v1/time"}
VENDOR_SUFFIXES = ("tardis.dev", "crypto-lake.com", "coinapi.io", "coinglass.com", "amberdata.io", "kaiko.com",
                   "cryptodatadownload.com", "coinalyze.net", "laevitas.ch", "databento.com", "velo.xyz",
                   "cryptoquant.com", "glassnode.com", "coinmetrics.io", "cryptocompare.com", "ccdata.io",
                   "blockworks.co", "algoseek.com", "lseg.com", "kaiko.io", "tiingo.com", "polygon.io",
                   "finage.co.uk", "cryptotick.com", "dxfeed.com", "coindesk.com", "cryptoarchive.com.au",
                   "cryptohftdata.com", "theblock.co", "amberdata.com", "hyblockcapital.com", "coinmarketcap.com",
                   "coingecko.com", "token-terminal.com", "massive.com", "shrimpy.io", "lakeapi.io", "quantconnect.com",
                   "velodata.gitbook.io")


class _Text(html.parser.HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out, self.skip = [], 0

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style", "noscript", "svg"):
            self.skip += 1
        elif tag in ("p", "div", "br", "li", "tr", "h1", "h2", "h3", "h4", "h5", "h6", "section", "table", "td",
                     "th", "pre", "article"):
            self.out.append("\n")

    def handle_endtag(self, tag):
        if tag in ("script", "style", "noscript", "svg") and self.skip:
            self.skip -= 1

    def handle_data(self, data):
        if not self.skip:
            self.out.append(data)


def allowed(url: str, method: str, work: Path):
    u = urllib.parse.urlsplit(url)
    h = (u.hostname or "").lower()
    if u.scheme != "https":
        return False, "not https"
    if h in VENUE_HOSTS:
        if h in ("data.binance.vision", "s3-ap-northeast-1.amazonaws.com") and method == "GET":
            p = u.path.lower()
            if p.endswith(".zip") or p.endswith(".csv") or ".zip" in p:
                return False, "no GET of an archive data file"
        return True, ""
    if h in REPO_HOSTS:
        p = u.path
        if h == "github.com" and not p.startswith("/binance/binance-public-data"):
            return False, "github.com outside binance/binance-public-data"
        if h == "raw.githubusercontent.com" and not p.startswith("/binance/binance-public-data/"):
            return False, "raw outside binance/binance-public-data"
        return True, ""
    if h == FAPI:
        if u.path not in FAPI_PATHS or u.query:
            return False, "fapi: only ping and time"
        done = [r for r in read_log(work) if r.get("host") == FAPI and urllib.parse.urlsplit(r["url"]).path == u.path]
        if done:
            return False, "fapi: already called once"
        return True, ""
    if any(h == s or h.endswith("." + s) for s in VENDOR_SUFFIXES):
        return True, ""
    return False, f"host not on the allowlist: {h}"


def read_log(work: Path):
    f = work / "requests.jsonl"
    if not f.exists():
        return []
    return [json.loads(x) for x in f.read_text(encoding="ascii").splitlines() if x.strip()]


def log(work: Path, row: dict):
    with open(work / "requests.jsonl", "a", encoding="ascii", newline="\n") as f:
        f.write(json.dumps(row, sort_keys=True) + "\n")


def wait_host(work: Path, host: str):
    last = None
    for r in read_log(work):
        if r.get("host") == host:
            last = r["t_epoch"]
    if last is not None:
        d = PAUSE_S - (time.time() - last)
        if d > 0:
            time.sleep(d)


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def one(work: Path, url: str, method: str):
    host = urllib.parse.urlsplit(url).hostname.lower()
    wait_host(work, host)
    req = urllib.request.Request(url, method=method, headers={"User-Agent": UA, "Accept-Encoding": "identity",
                                                               "Accept": "text/html,application/json,*/*"})
    opener = urllib.request.build_opener(_NoRedirect, urllib.request.HTTPSHandler(context=ssl.create_default_context()))
    t0 = time.time()
    row = {"t_epoch": t0, "t_utc": dt.datetime.fromtimestamp(t0, dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
           "host": host, "method": method, "url": url}
    try:
        r = opener.open(req, timeout=60)
        status, headers = r.status, dict(r.headers.items())
        body = r.read() if method == "GET" else b""
        row.update(status=status, kind="ok")
    except urllib.error.HTTPError as e:
        status, headers = e.code, dict(e.headers.items()) if e.headers else {}
        body = e.read() if method == "GET" else b""
        row.update(status=status, kind="redirect" if status in (301, 302, 303, 307, 308) else "http_error")
    except urllib.error.URLError as e:
        reason = str(e.reason)
        kind = "certificate" if ("CERTIFICATE" in reason.upper() or isinstance(e.reason, ssl.SSLCertVerificationError)) else "network"
        row.update(status=None, kind=kind, reason=reason[:200])
        log(work, row)
        return row, {}, b""
    except Exception as e:  # noqa: BLE001
        row.update(status=None, kind="network", reason=f"{type(e).__name__}: {str(e)[:200]}")
        log(work, row)
        return row, {}, b""
    log(work, row)
    return row, headers, body


def main(argv):
    if len(argv) < 3:
        print(__doc__)
        return 2
    work, label, url = Path(argv[0]), argv[1], argv[2]
    method = "HEAD" if "--head" in argv[3:] else "GET"
    (work / "pages").mkdir(parents=True, exist_ok=True)
    chain = []
    for _hop in range(6):
        ok, why = allowed(url, method, work)
        if not ok:
            print(f"NOT ALLOWED: {why}: {url}")
            chain.append({"url": url, "not_allowed": why})
            (work / "pages" / f"{label}.meta.json").write_text(json.dumps({"chain": chain}, indent=1), encoding="ascii")
            return 6
        row, headers, body = one(work, url, method)
        chain.append({k: row.get(k) for k in ("url", "status", "kind", "reason", "t_utc")})
        if row.get("kind") == "redirect":
            loc = headers.get("Location") or headers.get("location")
            if not loc:
                break
            url = urllib.parse.urljoin(url, loc)
            continue
        break
    meta = {"label": label, "method": method, "chain": chain, "final_url": url, "status": row.get("status"),
            "kind": row.get("kind"), "headers": {k: v for k, v in headers.items()
                                                if k.lower() in ("content-type", "content-length", "last-modified",
                                                                 "date", "server", "etag", "x-cache", "cf-ray")},
            "bytes": len(body), "read_utc": row.get("t_utc")}
    (work / "pages" / f"{label}.meta.json").write_text(json.dumps(meta, indent=1, sort_keys=True), encoding="ascii")
    if body:
        (work / "pages" / f"{label}.body").write_bytes(body)
        ct = (headers.get("Content-Type") or headers.get("content-type") or "").lower()
        text = body.decode("utf-8", "replace")
        if "html" in ct or text.lstrip().lower().startswith(("<!doctype html", "<html")):
            p = _Text()
            p.feed(text)
            text = "".join(p.out)
            lines = [" ".join(x.split()) for x in text.splitlines()]
            text = "\n".join(x for x in lines if x)
        (work / "pages" / f"{label}.txt").write_text(text, encoding="utf-8")
    print(json.dumps({"label": label, "status": row.get("status"), "kind": row.get("kind"), "final": url,
                      "bytes": len(body), "text_chars": len(text) if body else 0,
                      "last_modified": meta["headers"].get("Last-Modified") or meta["headers"].get("last-modified"),
                      "reason": row.get("reason")}))
    s = row.get("status")
    if row.get("kind") == "certificate":
        return 4
    if row.get("kind") == "network":
        return 5
    return 0 if s and 200 <= s < 300 else 3


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
