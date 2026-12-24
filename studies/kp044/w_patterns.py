"""KP-044, the market watch: the patterns (rule 7) and how they are counted (rule 8). NOT kernel code.

A pattern is a function of the stored rows that returns events: (moment of the decision in ms, coin, side, hours). An event
starts at the first open at or after its decision and pays a call's costs: read from an hour's close, at the open of the next
bar (the kernel's own convention); read from the groups' positions, which are taken seconds after the hour, an hour later.
EVENTS THAT START IN THE SAME HOUR ARE ONE CASE, their average: coins move together, and thirty coins in one hour are not
thirty proofs. Each pattern is coded from its written words and never changed after its first count.
"""
from __future__ import annotations

import collections
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import w_calls as K  # noqa: E402
import w_client as C  # noqa: E402

HOUR, DAY = C.HOUR_MS, 24 * C.HOUR_MS
SEALED_0_MS = 1_798_112_844_717     # the moment the coordinator's turn 0 was sealed (notes/watch/seals.md)


def readings():
    p = C.BUILD / "pos.jsonl"
    return [json.loads(x) for x in p.read_text(encoding="ascii").splitlines()] if p.exists() else []


def heads(group, coin):
    """(long, short) heads of a group in a coin."""
    sizes = [m[1][coin][0] for m in group if m is not None and coin in m[1]]
    return sum(s > 0 for s in sizes), sum(s < 0 for s in sizes)


def lean(group, coin, least=10):
    up, down = heads(group, coin)
    return None if up + down < least else (up - down) / (up + down)


def difference(row, coin):
    """Winners' lean minus losers' lean, or None when fewer than ten of either group hold the coin."""
    w, x = lean(row["W"], coin), lean(row["L"], coin)
    return None if w is None or x is None else w - x


# ---- the patterns ----------------------------------------------------------------------------------------------
def follow_winners(book, rows, first_ms):
    """C1: at the reading of 00:00 UTC, long the coins where the difference is above zero, short where it is below;
    24 hours. The reading is the first one of that hour; a day without it has no decision."""
    out, done = [], set()
    for row in rows:
        hour = row["at"] // HOUR * HOUR
        if hour % DAY or hour in done or hour < first_ms:
            continue
        done.add(hour)
        for coin in book.bars:
            d = difference(row, coin)
            if d:
                out.append((row["end"], coin, 1 if d > 0 else -1, 24))
    return out


def spike_comes_back(book, rows, first_ms, size=4.0, quiet=2.0, hold=4):
    """C2: a closed hour of 4 usual hours or more, up or down, while BTC's same hour is under 2 of its own: the opposite side of
    that coin at the next open, 4 hours. Usual hour: from the 30 days before the UTC day of the hour."""
    out, usual = [], {}

    def units(coin, t):
        day = t // DAY * DAY
        if (coin, day) not in usual:
            usual[coin, day] = K.usual_hour(book.bars[coin], day)
        b = book.bars[coin].get(t)
        return None if b is None or math.isnan(usual[coin, day]) else math.log(b[3] / b[0]) / usual[coin, day]

    for coin in book.bars:
        for t in sorted(book.bars[coin]):
            if t < first_ms:
                continue
            x = units(coin, t)
            if x is None or abs(x) < size:
                continue
            z = units("BTC", t)
            if z is not None and abs(z) < quiet:
                out.append((t + HOUR, coin, -1 if x > 0 else 1, hold))
    return out


# id, whose, name, words, written at (ms), function(book, rows, first_ms), counted on days before it was written?
PATTERNS = [
    ("C1", "claude", "follow the winners against the losers",
     "at 00:00 UTC, coins held by ten of each group: winners' lean minus losers' lean; long above zero, short below; 24 h",
     C.ms(2026, 12, 24, 11), follow_winners, False),
    ("C2", "claude", "the big hour comes back",
     "a coin's closed hour is 4 or more of its usual hours, up or down, and BTC's same hour under 2 of its own; the opposite side at "
     "the next open; 4 h", SEALED_0_MS, spike_comes_back, True),
]


def cases(book, events):
    """[(start hour, average net, coins)] of the closed events, one case per start hour."""
    done = []
    for at, coin, side, hours in events:
        entry = math.ceil(at / HOUR) * HOUR
        r = book.trade(coin, side, entry, hours) if entry < C.WEEK1_MS else None
        if r is not None:
            done.append((entry, r["net"]))
    return K.by_hour(done)


def count(book, rows):
    out = []
    for pid, who, name, words, written, fn, before_too in PATTERNS:
        ev = fn(book, rows, C.FIRST_MS)
        late = [e for e in ev if e[0] >= max(written, C.WEEK0_MS)]
        after = cases(book, late)
        early = [e for e in ev if e[0] < written] if before_too else []
        before = cases(book, early)
        names = collections.Counter(e[1] for e in (late or early))
        loud = names.most_common(1)[0][0] if names else None      # the coin with the most events; counted without it too
        rest = cases(book, [e for e in (late or early) if e[1] != loud])
        out.append({"id": pid, "who": who, "name": name, "words": words,
                    "after": K.summary([x[1] for x in after]), "before": K.summary([x[1] for x in before]) if before_too else None,
                    "open": len(late) - sum(x[2] for x in after), "loudest": loud, "loudest_events": names[loud] if loud else 0,
                    "without": K.summary([x[1] for x in rest])})
    return out
