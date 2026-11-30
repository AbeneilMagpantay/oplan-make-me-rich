"""KP-035, generation 8, round 1: WHERE the hourly sums live, and the store the study reads them from. NOT kernel code.

Everything here is under _build/kp035/ (git-ignored, never committed). Raw files are never kept: a venue file is
streamed, reduced to hourly sums (g8_parse) and discarded. What is kept:
    hourly/htx/<SYM>/<SYM>-<YYYY-MM-DD>.csv   the 24 hours of one HTX file: hour,buy,sell,nbuy,nsell (contracts)
    hourly/kraken/<COIN>.csv                  every hour 2019-11-01 00:00 .. 2022-06-30 23:00 of one Kraken pair
                                              (base coin)
    hourly/kraken/<COIN>_days.json            the UTC days with at least one kept row
    manifest_htx.jsonl, manifest_kraken.jsonl one row per file or stream: bytes, rows, first and last stamps, sha256,
                                              counts of rows dropped (no value)
The hourly sums are never printed. A store keeps them on the fixed hourly grid of g8_parse (N_HOURS hours from
2019-11-01 00:00 UTC) with a COVERED flag per hour:
- HTX: the 24 hours of the window of every file whose outcome is "kept" (an hour of such a file with no trade is a
  covered hour with zero flow); no other hour.
- Kraken: the 24 hours of every UTC day with at least one kept row; no other hour.
"""
from __future__ import annotations

import json
import os
from datetime import date, datetime
from pathlib import Path

import numpy as np

import g8_parse as P

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BUILD = ROOT / "_build" / "kp035"
VENUES = ("htx", "kraken")
COINS = ("BTC", "ETH")


def layout(build: Path = BUILD) -> dict:
    return {"build": build, "hourly": build / "hourly", "manifest_htx": build / "manifest_htx.jsonl",
            "manifest_kraken": build / "manifest_kraken.jsonl", "kraken_dir": build / "kraken_directory.json",
            "htx_first": build / "htx_first_day.json", "htx_ck_form": build / "htx_checksum_form.json",
            "recheck": build / "recheck", "kraken_sample": build / "recheck" / "kraken_archive_sample.json"}


def append_jsonl(path: Path, row: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    line = json.dumps(row, sort_keys=True, allow_nan=False)
    line.encode("ascii")
    with open(path, "a", encoding="ascii", newline="\n") as f:
        f.write(line + "\n")
        f.flush()
        os.fsync(f.fileno())


def read_jsonl(path: Path) -> list:
    if not path.exists():
        return []
    return [json.loads(x) for x in path.read_text(encoding="ascii").splitlines() if x.strip()]


def _atomic_write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".part")
    with open(tmp, "w", encoding="ascii", newline="\n") as f:
        f.write(text)
        f.flush()
        os.fsync(f.fileno())
    tmp.replace(path)


def write_htx_day(build: Path, sym: str, day: date, hours: list) -> Path:
    p = layout(build)["hourly"] / "htx" / sym / f"{sym}-{day.isoformat()}.csv"
    lines = ["hour,buy,sell,nbuy,nsell"] + [f"{P.hour_iso(h)},{b!r},{s!r},{nb},{ns}" for h, b, s, nb, ns in hours]
    _atomic_write(p, "\n".join(lines) + "\n")
    return p


def write_kraken_pair(build: Path, coin: str, red) -> tuple:
    d = layout(build)["hourly"] / "kraken"
    lines = ["hour,buy,sell,nbuy,nsell"] + [f"{P.hour_iso(i)},{float(red.buy[i])!r},{float(red.sell[i])!r},"
                                            f"{int(red.nbuy[i])},{int(red.nsell[i])}" for i in range(P.N_HOURS)]
    p = d / f"{coin}.csv"
    _atomic_write(p, "\n".join(lines) + "\n")
    days = [P.day_of_index(i).isoformat() for i in np.nonzero(red.days)[0]]
    q = d / f"{coin}_days.json"
    _atomic_write(q, json.dumps(days) + "\n")
    return p, q


def _hour_index(iso: str) -> int:
    t = datetime.strptime(iso, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=P.UTC)
    return int((int(t.timestamp() * 1000) - P.FLOOR_MS) // P.HOUR_MS)


def _read_hourly(path: Path, arrays: dict) -> None:
    for line in path.read_text(encoding="ascii").splitlines()[1:]:
        if not line.strip():
            continue
        h, b, s, nb, ns = line.split(",")
        i = _hour_index(h)
        if 0 <= i < P.N_HOURS:
            arrays["buy"][i] = float(b)
            arrays["sell"][i] = float(s)
            arrays["nbuy"][i] = int(nb)
            arrays["nsell"][i] = int(ns)


def _empty() -> dict:
    return {"buy": np.zeros(P.N_HOURS), "sell": np.zeros(P.N_HOURS), "nbuy": np.zeros(P.N_HOURS, dtype=np.int64),
            "nsell": np.zeros(P.N_HOURS, dtype=np.int64), "covered": np.zeros(P.N_HOURS, dtype=bool)}


def last_rows(rows: list, key) -> dict:
    out = {}
    for r in rows:
        out[key(r)] = r
    return out


class VenueStore:
    """The hourly sums on disk (stage 2), on the fixed grid. hours(venue, coin) -> arrays or None."""

    def __init__(self, build: Path = BUILD):
        self.build = Path(build)
        L = layout(self.build)
        self._arr, self._days, self.counts = {}, {}, {}
        htx_rows = last_rows(read_jsonl(L["manifest_htx"]), lambda r: (r["symbol"], r["day"]))
        for coin, sym in P.HTX_SYMBOLS.items():
            a = _empty()
            present, outcomes = set(), {}
            for (s, d), r in htx_rows.items():
                if s != sym:
                    continue
                outcomes[r["outcome"]] = outcomes.get(r["outcome"], 0) + 1
                if r["outcome"] != "kept":
                    continue
                day = date.fromisoformat(d)
                f = L["hourly"] / "htx" / sym / f"{sym}-{d}.csv"
                if not f.exists():
                    continue
                _read_hourly(f, a)
                h0, h1 = r["window_hours"]
                a["covered"][max(h0, 0):min(h1, P.N_HOURS)] = True
                present.add(day)
            if htx_rows:
                self._arr[("htx", coin)] = a
                self._days[("htx", coin)] = present
                self.counts[("htx", coin)] = {"files_by_outcome": outcomes, "hours_covered": int(a["covered"].sum())}
        for coin in COINS:
            f = L["hourly"] / "kraken" / f"{coin}.csv"
            q = L["hourly"] / "kraken" / f"{coin}_days.json"
            if not (f.exists() and q.exists()):
                continue
            a = _empty()
            _read_hourly(f, a)
            days = {date.fromisoformat(x) for x in json.loads(q.read_text(encoding="ascii"))}
            for d in days:
                i = (d - P.FLOOR.date()).days
                if 0 <= i < P.N_DAYS:
                    a["covered"][i * 24:(i + 1) * 24] = True
            self._arr[("kraken", coin)] = a
            self._days[("kraken", coin)] = days
            self.counts[("kraken", coin)] = {"days_with_trades": len(days), "hours_covered": int(a["covered"].sum())}

    def hours(self, venue: str, coin: str):
        return self._arr.get((venue, coin))

    def days_present(self, venue: str, coin: str) -> set:
        return set(self._days.get((venue, coin), set()))

    def complete(self) -> bool:
        return all((v, c) in self._arr for v in VENUES for c in COINS)


class DictStore(VenueStore):
    """A store from arrays in memory (the synthetic tests): {(venue, coin): {buy, sell, nbuy, nsell, covered}}."""

    def __init__(self, arrays: dict, days: dict | None = None):
        self.build = None
        self._arr = {k: {kk: np.asarray(vv) for kk, vv in v.items()} for k, v in arrays.items()}
        self._days = dict(days or {})
        if days is None:
            for k, v in self._arr.items():
                cov = v["covered"].reshape(P.N_DAYS, 24).any(axis=1)
                self._days[k] = {P.day_of_index(i) for i in np.nonzero(cov)[0]}
        self.counts = {k: {"hours_covered": int(v["covered"].sum())} for k, v in self._arr.items()}
