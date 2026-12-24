"""KP-044, the market watch: the one door to the outside. NOT kernel code.

Two addresses only: https://api.hyperliquid.xyz/info (documented public `info` requests, four kinds) and the site's
public leaderboard file. Generic client name, certificates verified, no redirect followed, nothing taken from the
environment (no proxy), no key, no account. Every request is one row of _build/kp044/requests_log.jsonl; a trader is
named there by group and number, never by address.

Pace: a budget of the documented weight a minute, given by the caller (rule 1: 600 of 1200 for everything together; the
hourly loop takes 300 and a pull by hand 300 while the loop runs). A 429 or 403 is waited out once; a second one writes
refused.json and from then on nothing is asked any more. No request may name a time before 2026-11-25 00:00 UTC.
"""
from __future__ import annotations

import collections
import datetime as dt
import json
import threading
import time
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[2]
BUILD = ROOT / "_build" / "kp044"
INFO = "https://api.hyperliquid.xyz/info"
BOARD = "https://stats-data.hyperliquid.xyz/Mainnet/leaderboard"
AGENT = "research-data-client/1.0"
KINDS = {"metaAndAssetCtxs", "candleSnapshot", "fundingHistory", "clearinghouseState"}

UTC = dt.timezone.utc


def ms(year, month, day, hour=0):
    return int(dt.datetime(year, month, day, hour, tzinfo=UTC).timestamp() * 1000)


FIRST_MS = ms(2026, 11, 25)     # no row before this is asked for (rule 2)
WEEK0_MS = ms(2026, 12, 25)     # the week begins
WEEK1_MS = ms(2027, 1, 1)       # the week ends; nothing is asked for later days
HOUR_MS = 3_600_000


class Refused(RuntimeError):
    """The source said no twice: rule 1 ends its use."""


class NotAllowed(ValueError):
    """A request outside the rules; nothing was sent."""


def iso(t_ms=None):
    t = dt.datetime.now(UTC) if t_ms is None else dt.datetime.fromtimestamp(t_ms / 1000, UTC)
    return t.strftime("%Y-%m-%dT%H:%M:%SZ")


def check(body):
    """Refuses a body outside the rules. Pure; used by the tests."""
    kind = body.get("type")
    if kind not in KINDS:
        raise NotAllowed(f"request kind {kind!r} is not one of the four")
    start = end = None
    if kind == "candleSnapshot":
        start, end = body["req"]["startTime"], body["req"]["endTime"]
    elif kind == "fundingHistory":
        start, end = body["startTime"], body["endTime"]
    if start is not None:
        if start < FIRST_MS:
            raise NotAllowed(f"start {iso(start)} is before {iso(FIRST_MS)}")
        if end > WEEK1_MS:
            raise NotAllowed(f"end {iso(end)} is after the week")
        if end < start:
            raise NotAllowed("end before start")


class Door:
    def __init__(self, budget, session=None, build=BUILD, clock=time.monotonic, sleep=time.sleep):
        self.budget = budget
        self.build = Path(build)
        self.session = session or requests.Session()
        self.session.trust_env = False
        self.session.headers.update({"User-Agent": AGENT})
        self.clock, self.sleep = clock, sleep
        self.spent = collections.deque()    # (moment, weight) of the last minute
        self.lock = threading.Lock()
        self.log_lock = threading.Lock()
        self.warned = False
        self.build.mkdir(parents=True, exist_ok=True)
        self._last_minute()

    def _last_minute(self):
        """What other runs asked for in the last minute counts against this one's budget too."""
        p = self.build / "requests_log.jsonl"
        if not p.exists():
            return
        now, wall = self.clock(), time.time()
        for x in p.read_text(encoding="ascii").splitlines()[-400:]:
            r = json.loads(x)
            ago = wall - dt.datetime.fromisoformat(r["at"].replace("Z", "+00:00")).timestamp()
            if ago < 60:
                self.spent.append((now - ago, r["weight"]))

    # ---- pace -------------------------------------------------------------------------------------------------
    def _take(self, weight):
        while True:
            with self.lock:
                now = self.clock()
                while self.spent and now - self.spent[0][0] >= 60:
                    self.spent.popleft()
                if not self.spent or sum(w for _, w in self.spent) + weight <= 0.8 * self.budget:   # a margin for slow answers
                    self.spent.append((now, weight))
                    return
                wait = 60 - (now - self.spent[0][0]) + 0.05
            self.sleep(max(0.05, wait))

    def _log(self, row):
        with self.log_lock, open(self.build / "requests_log.jsonl", "a", encoding="ascii", newline="\n") as f:
            f.write(json.dumps(row, sort_keys=True) + "\n")

    def _refused(self):
        return (self.build / "refused.json").exists()

    # ---- requests ---------------------------------------------------------------------------------------------
    def _send(self, make, weight, label):
        if self._refused():
            raise Refused("the source refused earlier; nothing more is asked (refused.json)")
        last = None
        for attempt in range(5):
            self._take(weight)
            t0 = time.time()
            try:
                r = make()
                status, size = r.status_code, len(r.content)
            except requests.exceptions.SSLError as e:       # never passed, never retried
                self._log({"at": iso(), "what": label, "status": "certificate", "weight": weight})
                raise RuntimeError(f"certificate not accepted for {label}: {type(e).__name__}") from e
            except requests.RequestException as e:
                status, size, last = type(e).__name__, 0, type(e).__name__
                r = None
            self._log({"at": iso(), "what": label, "status": status, "bytes": size, "weight": weight,
                       "s": round(time.time() - t0, 3)})
            if status == 200:
                return r
            if status in (403, 429):
                with self.lock:
                    second, self.warned = self.warned, True
                if second:
                    (self.build / "refused.json").write_text(json.dumps({"at": iso(), "status": status, "what": label}),
                                                             encoding="ascii")
                    raise Refused(f"status {status} twice; the use of the source ends (rule 1)")
                self.sleep(65)
                continue
            if isinstance(status, int) and status < 500:
                raise RuntimeError(f"status {status} for {label}")
            last = last or f"status {status}"
            self.sleep((3, 8, 15, 25, 0)[attempt])
        raise RuntimeError(f"no answer for {label} after five tries ({last})")

    def info(self, body, weight, label):
        check(body)
        r = self._send(lambda: self.session.post(INFO, json=body, timeout=30, allow_redirects=False), weight, label)
        return r.json()

    def board(self):
        """The public leaderboard file. At most two reads in the week (rule 1), counted in board_reads.jsonl."""
        book = self.build / "board_reads.jsonl"
        reads = len(book.read_text(encoding="ascii").splitlines()) if book.exists() else 0
        if reads >= 2:
            raise NotAllowed("the leaderboard was read twice already")
        r = self._send(lambda: self.session.get(BOARD, timeout=120, allow_redirects=False), 20, "leaderboard")
        with open(book, "a", encoding="ascii", newline="\n") as f:
            f.write(json.dumps({"at": iso(), "bytes": len(r.content)}) + "\n")
        return r.json()
