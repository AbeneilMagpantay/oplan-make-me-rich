"""KP-030 premise study, STAGE 2 ONLY: the one-minute downloader. Written in stage 1, NOT run in stage 1.

    .venv\\Scripts\\python.exe -I studies\\kp030\\kp030_download.py            (prints the plan; no network, no folder)
    .venv\\Scripts\\python.exe -I studies\\kp030\\kp030_download.py --go       (stage 2: downloads; resumable)

What it fetches: for every perpetual of studies/kp029/spot_symbols.json (the 114 perpetuals ever a member of top30 or
next30 on DEV, from the kernel's own membership) and every month of its window there (from the month holding its
first member month - 97 days to its last member month, clipped to 2019-12 .. 2022-06; 1,911 months), the monthly
one-minute klines file
    https://data.binance.vision/data/futures/um/monthly/klines/<SYM>/1m/<SYM>-1m-<YYYY>-<MM>.zip
and its .CHECKSUM. The checksum file is fetched first: 404 means the month is not in the archive (recorded as absent,
no zip request; stage 0's listing shows three such months, each before its contract's first month: BALUSDT 2020-08,
CRVUSDT 2020-08, OMGUSDT 2020-06). The zip's sha256 must equal the checksum, else it is not kept. Files go to
_build/kp030_study/m1/<SYM>/ (git-ignored), written as .part and renamed when verified; a verified file already there
is not fetched again.

The rules, hard-coded: no URL of a month after 2022-06 (or before 2019-12) can be built (kp030_minute.url raises);
one connection (one requests.Session, pool size 1, requests strictly one after another); a pause of at least 0.25 s
between any two requests; a generic User-Agent "research-data-client/1.0" and no other identifying header; no key,
account or personal detail; only data.binance.vision's USD-M futures one-minute klines path. A log of every request's
outcome (symbol, month, status, size, sha256; no data row) goes to _build/kp030_study/m1/download_log.jsonl. Prints
counts only. A stop (Ctrl+C, a fault) loses nothing: the next call resumes.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for p in (str(ROOT), str(HERE)):
    if p not in sys.path:
        sys.path.insert(0, p)

import kp030_minute as M  # noqa: E402

UA = "research-data-client/1.0"
PAUSE_S = 0.25                      # >= 0.25 s between requests
TIMEOUT_S = 120
RETRIES = 3
PLAN = ROOT / "studies" / "kp029" / "spot_symbols.json"
LISTING = HERE / "listing_stage0.json"


class Client:
    """One connection, one request at a time, a pause before every request."""

    def __init__(self):
        import requests
        from requests.adapters import HTTPAdapter
        self.requests = requests
        self.s = requests.Session()
        self.s.headers.clear()
        self.s.headers.update({"User-Agent": UA, "Accept-Encoding": "identity"})
        ad = HTTPAdapter(pool_connections=1, pool_maxsize=1, max_retries=0, pool_block=True)
        self.s.mount("https://", ad)
        self.s.mount("http://", ad)
        self.last = 0.0
        self.n = 0

    def get(self, u: str):
        if not u.startswith(M.BASE_URL + "/") or "/1m/" not in u:
            raise ValueError(f"refused: not the archive's one-minute futures klines path: {u}")
        for attempt in range(RETRIES + 1):
            wait = PAUSE_S - (time.monotonic() - self.last)
            if wait > 0:
                time.sleep(wait)
            self.last = time.monotonic()
            self.n += 1
            try:
                r = self.s.get(u, timeout=TIMEOUT_S, allow_redirects=False)
            except (self.requests.ConnectionError, self.requests.Timeout):
                if attempt == RETRIES:
                    raise
                time.sleep(2 ** (attempt + 1))
                continue
            if r.status_code >= 500 and attempt < RETRIES:
                time.sleep(2 ** (attempt + 1))
                continue
            return r
        raise RuntimeError("unreachable")


def plan_items() -> list:
    """(perpetual, year, month) for every month of every window, in name and month order."""
    plan = json.loads(PLAN.read_text(encoding="ascii"))
    items = []
    for r in sorted(plan["symbols"], key=lambda x: x["perp"]):
        a, b = r["window_first"], r["window_last"]
        for y, m in M.months_between((int(a[:4]), int(a[5:])), (int(b[:4]), int(b[5:]))):
            if not M.month_allowed(y, m):
                raise M.CeilingError(f"plan holds a month outside the window: {r['perp']} {y}-{m}")
            items.append((r["perp"], y, m))
    return items


def expected_bytes(items: list):
    """Sum of the zip sizes stage 0's listing shows for the planned months (None without the listing)."""
    if not LISTING.exists():
        return None, None
    lst = json.loads(LISTING.read_text(encoding="ascii")).get("all_1m", {})
    tot, n = 0, 0
    for s, y, m in items:
        f = {x["month"]: x for x in lst.get(s, {}).get("files", [])}.get(f"{y:04d}-{m:02d}")
        if f is not None:
            tot += int(f["size"])
            n += 1
    return tot, n


def verified(d: Path, sym: str, y: int, m: int) -> bool:
    name = M.zip_name(sym, y, m)
    z, c = d / name, d / (name + ".CHECKSUM")
    if not (z.exists() and c.exists()):
        return False
    try:
        return M.sha256_bytes(z.read_bytes()) == M.checksum_of(c.read_text(encoding="ascii"), name)
    except ValueError:
        return False


def main(argv=None):
    ap = argparse.ArgumentParser(prog="kp030_download.py")
    ap.add_argument("--go", action="store_true", help="stage 2 only: download")
    a = ap.parse_args(argv)
    items = plan_items()
    syms = sorted({s for s, _, _ in items})
    eb, en = expected_bytes(items)
    print(f"plan: {len(syms)} perpetuals, {len(items)} monthly one-minute files (+ {len(items)} checksum files), "
          f"months 2019-12 .. 2022-06 only; listed in stage 0: {en} files, {eb} bytes; at least "
          f"{2 * len(items) * PAUSE_S / 60:.0f} minutes of pauses alone")
    if not a.go:
        print("no --go: nothing fetched, no folder made")
        return
    M.M1_ROOT.mkdir(parents=True, exist_ok=True)
    log = M.M1_ROOT / "download_log.jsonl"
    cl = Client()
    counts = {"kept": 0, "already": 0, "absent": 0, "bad_checksum": 0, "http_error": 0}
    kept_bytes = 0
    with open(log, "a", encoding="ascii", newline="\n") as lf:
        for sym, y, m in items:
            d = M.M1_ROOT / sym
            d.mkdir(exist_ok=True)
            name = M.zip_name(sym, y, m)
            if verified(d, sym, y, m):
                counts["already"] += 1
                continue
            rec = {"perp": sym, "month": f"{y:04d}-{m:02d}", "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
            rc = cl.get(M.url(sym, y, m, checksum=True))
            if rc.status_code == 404:
                rec["status"] = "absent"
                counts["absent"] += 1
            elif rc.status_code != 200:
                rec["status"] = f"http {rc.status_code} (checksum)"
                counts["http_error"] += 1
            else:
                want = M.checksum_of(rc.content.decode("ascii"), name)
                rz = cl.get(M.url(sym, y, m))
                if rz.status_code != 200:
                    rec["status"] = f"http {rz.status_code} (zip)"
                    counts["http_error"] += 1
                elif M.sha256_bytes(rz.content) != want:
                    rec["status"] = "bad_checksum"
                    counts["bad_checksum"] += 1
                else:
                    part = d / (name + ".part")
                    part.write_bytes(rz.content)
                    part.replace(d / name)
                    (d / (name + ".CHECKSUM")).write_bytes(rc.content)
                    rec.update(status="kept", size=len(rz.content), sha256=want)
                    counts["kept"] += 1
                    kept_bytes += len(rz.content)
            lf.write(json.dumps(rec, sort_keys=True) + "\n")
            lf.flush()
    print(f"requests {cl.n}; {counts}; bytes kept this call {kept_bytes}")


if __name__ == "__main__":
    main()
