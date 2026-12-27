"""KP-044, the market watch: the calls (rule 6), how they are read, sealed and scored. NOT kernel code.

    python -I studies/kp044/w_calls.py seal <k> <file>     the coordinator's turn k: hash and time into notes/watch/seals.md
    python -I studies/kp044/w_calls.py reveal <k>          the sealed file, unchanged, into notes/watch/claude_<k>.md
    python -I studies/kp044/w_calls.py score               every call filed so far

A call starts at the open of the first full hour at least five minutes after its file was finished and ends at the open of
the hour named, at the latest at the end of the week. Net = side x (exit / entry - 1) - funding paid - costs.
"""
from __future__ import annotations

import hashlib
import json
import math
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import w_client as C  # noqa: E402
import w_pull as P  # noqa: E402

HOUR = C.HOUR_MS
WAIT_MS = 5 * 60_000
COST = {"BTC": 0.0015, "ETH": 0.0015}
COST_OTHER = 0.0025
MAX_CALLS = 3


def cost(coin):
    return COST.get(coin, COST_OTHER)


def parse(text, coins):
    """(calls, problems). A line that breaks the form is a problem and is not scored; nothing is guessed."""
    calls, problems, upper = [], [], {c.upper(): c for c in coins}
    for line in text.splitlines():
        s = line.strip().lstrip("-* ").strip()
        if not re.match(r"CALL\s*\|", s):
            continue
        part = [x.strip() for x in s.split("|")]
        if len(part) < 6:
            problems.append(f"too few fields: {s[:80]}")
            continue
        coin, side = upper.get(part[1].upper()), {"long": 1, "short": -1}.get(part[2].lower())
        hours, chance = re.sub(r"[^0-9]", "", part[3]), re.sub(r"[^0-9.]", "", part[4])
        if coin is None or side is None or not hours or not chance:
            problems.append(f"coin, side, hours or chance not readable: {s[:80]}")
            continue
        hours, chance = int(hours), float(chance)
        if not 1 <= hours <= 24 or not 50 <= chance <= 95:
            problems.append(f"hours or chance outside the rules: {s[:80]}")
            continue
        if len(calls) == MAX_CALLS:
            problems.append(f"more than {MAX_CALLS} calls: {s[:80]}")
            continue
        calls.append({"coin": coin, "side": side, "hours": hours, "chance": chance / 100, "why": part[5][:160]})
    return calls, problems


def first_hour(filed_ms):
    return math.ceil((filed_ms + WAIT_MS) / HOUR) * HOUR


def usual_hour(bars, t0, hours=720):
    """Standard deviation of the hourly log returns of the 720 hours before t0; not a number under 200 of them."""
    c = [bars[t][3] for t in range(t0 - (hours + 1) * HOUR, t0, HOUR) if t in bars]
    r = [math.log(b / a) for a, b in zip(c, c[1:])]
    if len(r) < 200:
        return float("nan")
    m = sum(r) / len(r)
    return math.sqrt(sum((x - m) ** 2 for x in r) / (len(r) - 1))


class Book:
    """Closed hourly bars and funding of the thirty coins, and the hourly readings that hold their open interest."""

    def __init__(self, bars, funding, ctx=()):
        self.bars, self.funding = bars, funding         # {coin: {t: [o, h, l, c, v, n]}}, {coin: {t: rate}}
        self.ctx = ctx                                  # rows of ctx.jsonl: {"at": ms, "ctx": {coin: [mark, open interest, ...]}}

    @classmethod
    def stored(cls):
        coins = P.load("coins.json")["coins"]
        bars = {c: {t: [float(x) for x in r] for t, r in P.read_rows(P.BARS / f"{c}.csv").items()} for c in coins}
        fund = {c: {t: float(r[0]) for t, r in P.read_rows(P.FUND / f"{c}.csv").items()} for c in coins}
        p = C.BUILD / "ctx.jsonl"
        return cls(bars, fund, [json.loads(x) for x in p.read_text(encoding="ascii").splitlines()] if p.exists() else ())

    def price(self, coin, t):
        """The open of the bar at t; if that bar is not closed yet, the close of the bar before it; None if neither."""
        b = self.bars[coin]
        if t in b:
            return b[t][0]
        if t - HOUR in b:
            return b[t - HOUR][3]
        return None

    def trade(self, coin, side, entry, hours, limit=None):
        """Net of costs and funding, or None while it is still open (or has no price)."""
        end = min(entry + hours * HOUR, C.WEEK1_MS if limit is None else limit)
        if end <= entry:
            return None
        a, b = self.price(coin, entry), self.price(coin, end)
        if a is None or b is None or entry not in self.bars[coin]:
            return None
        rates = [self.funding[coin].get(t) for t in range(entry + HOUR, end + HOUR, HOUR)]
        paid = side * sum(r for r in rates if r is not None)
        gross = side * (b / a - 1)
        return {"entry": entry, "end": end, "gross": gross, "funding": -paid, "net": gross - paid - cost(coin),
                "funding_missing": sum(r is None for r in rates), "hold": b / a - 1}


def turns():
    """[(side, k, filed_ms, text)] of every file whose time is on record, as first seen."""
    out, book = [], C.BUILD / "filed.jsonl"
    if not book.exists():
        return out
    for x in book.read_text(encoding="ascii").splitlines():
        r = json.loads(x)
        m = re.fullmatch(r"(gemini|claude)_(\d+)\.md", r["file"])
        if m:
            folder = "first_seen" if m[1] == "gemini" else "sealed"
            out.append((m[1], int(m[2]), r["mtime"], (C.BUILD / folder / r["file"]).read_text(encoding="utf-8", errors="replace")))
    return sorted(out, key=lambda r: (r[1], r[0]))


def score_all(book, sides=("gemini", "claude"), hide=()):
    """Rows for every call of every turn; the coordinator's turns named in hide are left out (still sealed)."""
    rows, problems = [], []
    for who, k, filed, text in turns():
        if who not in sides or (who, k) in hide:
            continue
        calls, bad = parse(text, list(book.bars))
        problems += [(who, k, b) for b in bad]
        for c in calls:
            entry = first_hour(filed)
            r = book.trade(c["coin"], c["side"], entry, c["hours"]) if entry < C.WEEK1_MS else None
            rows.append({"who": who, "turn": k, **c, "entry": entry, "result": r, "late": entry >= C.WEEK1_MS})
    return rows, problems


def usd(bar):
    """Volume as the sheet counts it: in USD, the bar's volume times the mean of its high, low and close."""
    return bar[4] * (bar[1] + bar[2] + bar[3]) / 3


def by_hour(pairs):
    """[(start hour, net)] -> [(start hour, average, how many)]: what starts in the same hour is one case (rule 8)."""
    box = {}
    for t, x in pairs:
        box.setdefault(t, []).append(x)
    return [(t, sum(v) / len(v), len(v)) for t, v in sorted(box.items())]


def summary(nets):
    n = len(nets)
    if n == 0:
        return {"n": 0}
    m = sum(nets) / n
    sd = math.sqrt(sum((x - m) ** 2 for x in nets) / (n - 1)) if n > 1 else float("nan")
    se = sd / math.sqrt(n) if n > 1 else float("nan")
    t = m / se if n > 1 and se > 0 else float("nan")
    mid = sorted(nets)
    return {"n": n, "above_zero": sum(x > 0 for x in nets), "mean": m, "se": se, "t": t,
            "median": mid[n // 2] if n % 2 else (mid[n // 2 - 1] + mid[n // 2]) / 2,
            "shows_something": bool(n >= 14 and t >= 2.5)}


def seal(k, path):
    b = Path(path).read_bytes()
    text = b.decode("ascii")
    if b"\r" in b or not text.rstrip().endswith("END OF TURN"):
        sys.exit("the file must be ASCII with LF and end with END OF TURN")
    calls, bad = parse(text, P.load("coins.json")["coins"])
    if bad:
        sys.exit(f"not readable: {bad}")
    name, digest, at = f"claude_{k}.md", hashlib.sha256(b).hexdigest(), P.now_ms()
    folder = C.BUILD / "sealed"
    folder.mkdir(exist_ok=True)
    if (folder / name).exists():
        sys.exit(f"{name} is sealed already")
    (folder / name).write_bytes(b)
    P.append("filed.jsonl", {"file": name, "mtime": at, "seen": at, "sha256": digest})
    seals = P.WATCH / "seals.md"
    if not seals.exists():
        seals.write_text("# The coordinator's turns, sealed before the second assistant's file of the same turn is read (KP-044)\n\n"
                         "| turn | sealed at (UTC) | calls | sha256 of claude_<turn>.md |\n|---|---|---|---|\n",
                         encoding="ascii", newline="\n")
    with open(seals, "a", encoding="ascii", newline="\n") as f:
        f.write(f"| {k} | {C.iso(at)} | {len(calls)} | {digest} |\n")
    print(f"sealed {name}: {len(calls)} calls, {digest}, {C.iso(at)}")


def reveal(k):
    name = f"claude_{k}.md"
    src, dst = C.BUILD / "sealed" / name, P.WATCH / name
    if dst.exists():
        sys.exit(f"{name} is shown already")
    b = src.read_bytes()
    if hashlib.sha256(b).hexdigest() not in (P.WATCH / "seals.md").read_text(encoding="ascii"):
        sys.exit("the sealed file does not match its seal")
    dst.write_bytes(b)
    print(f"shown: {name}")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["seal"]:
        seal(int(a[1]), a[2])
    elif a[:1] == ["reveal"]:
        reveal(int(a[1]))
    elif a[:1] == ["score"]:
        rows, problems = score_all(Book.stored())
        for r in rows:
            x = r["result"]
            print(r["who"], r["turn"], r["coin"], {1: "long", -1: "short"}[r["side"]], r["hours"], C.iso(r["entry"]),
                  "open" if x is None else f"net {100 * x['net']:+.2f}%")
        print(problems)
    else:
        sys.exit(__doc__)
