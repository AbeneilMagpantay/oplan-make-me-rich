"""KP-044, the market watch: the patterns (rule 7) and how they are counted (rule 8). NOT kernel code.

A pattern is a function of the stored rows that returns events: (moment of the decision in ms, coin, side, hours) or, when a
fifth item names a hedge, half the money in the coin and half in the hedge on the other side, each paying its costs. An event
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
GEMINI_0_MS = 1_798_117_074_152     # the moment the second assistant's turn 0 was finished
SEALED_1_MS = 1_798_245_979_794     # turn 1: sealed 2026-12-26 00:46:19 UTC
GEMINI_1_MS = 1_798_259_182_436     # turn 1: finished 2026-12-26 04:26:22 UTC
SEALED_2_MS = 1_798_356_691_390     # turn 2: sealed 2026-12-27T07:31:31Z UTC
GEMINI_2_MS = 1_798_358_042_555     # turn 2: finished 2026-12-27 07:54:02 UTC
SEALED_3_MS = 1_798_419_303_914     # turn 3: sealed 2026-12-28 00:55:03 UTC
GEMINI_5_MS = 1_798_642_606_572     # turn 5: finished 2026-12-30 14:56:46 UTC
TINY = 1e-9                         # a number exactly on a pattern's line is not lost to rounding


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


def by_the_hour(rows):
    """{hour: the first reading made in it}: what a pattern calls the reading of that hour, also when it was late."""
    out = {}
    for row in rows:
        out.setdefault(row["at"] // HOUR * HOUR, row)
    return out


def stand(member, coin):
    """1 long, -1 short, 0 without a position."""
    size = member[1][coin][0] if coin in member[1] else 0
    return (size > 0) - (size < 0)


def usual_of(book):
    """usual(coin, t): the coin's usual hour from the 30 days before the UTC day of t, as in the sheet."""
    kept = {}

    def usual(coin, t):
        day = t // DAY * DAY
        if (coin, day) not in kept:
            kept[coin, day] = K.usual_hour(book.bars[coin], day)
        return kept[coin, day]

    return usual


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
    out, usual = [], usual_of(book)

    def units(coin, t):
        b = book.bars[coin].get(t)
        return None if b is None or math.isnan(usual(coin, t)) else math.log(b[3] / b[0]) / usual(coin, t)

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


def climax_fade(book, rows, first_ms):
    """G1: at an hour's close of any coin: the last hour's move is 2.5 usual hours or more, it goes on from the three hours
    before it, and the four hours together make 5 or more: the opposite side, 4 hours."""
    out, usual = [], usual_of(book)
    for coin, b in book.bars.items():
        for t in sorted(b):
            if t < first_ms or t - HOUR not in b or t - 4 * HOUR not in b or math.isnan(usual(coin, t)):
                continue
            u, c, c1, c4 = usual(coin, t), b[t][3], b[t - HOUR][3], b[t - 4 * HOUR][3]
            if abs(math.log(c / c1)) >= 2.5 * u and (c - c1) * (c1 - c4) > 0 and abs(math.log(c / c4)) >= 5.0 * u:
                out.append((t + HOUR, coin, -1 if c > c1 else 1, 4))
    return out


def quiet_breakout(book, rows, first_ms):
    """G2: at an hour's close of any coin but BTC: the 24 hourly moves before it spread no more than a usual hour; the hour moves
    3 usual hours or more on 2.5 times the mean volume of those 24 (USD, as the sheet counts it) and closes in the outer 30
    percent of its range on the side of its move: with the move, half in the coin, half against it in BTC, 8 hours."""
    out, usual = [], usual_of(book)
    for coin, b in book.bars.items():
        if coin == "BTC":
            continue
        for t in sorted(b):
            if t < first_ms or math.isnan(usual(coin, t)) or any(t - i * HOUR not in b for i in range(1, 26)):
                continue
            u, c, c1, high, low = usual(coin, t), b[t][3], b[t - HOUR][3], b[t][1], b[t][2]
            if abs(math.log(c / c1)) < 3.0 * u or high <= low:
                continue
            back = [math.log(b[t - i * HOUR][3] / b[t - (i + 1) * HOUR][3]) for i in range(1, 25)]
            m = sum(back) / 24
            if math.sqrt(sum((x - m) ** 2 for x in back) / 23) > 1.0 * u:
                continue
            if K.usd(b[t]) < 2.5 * sum(K.usd(b[t - i * HOUR]) for i in range(1, 25)) / 24:
                continue
            place = (c - low) / (high - low)
            if (c > c1 and place >= 0.70) or (c < c1 and place <= 0.30):
                out.append((t + HOUR, coin, 1 if c > c1 else -1, 8, "BTC"))
    return out


def follow_turns(book, rows, first_ms, written=SEALED_1_MS):
    """C3: at the reading of an hour, for each coin, over the winners read both then and eight hours before: accounts that stepped
    toward long (short to none, none to long, short to long) minus those that stepped toward short; +2 or more: long, -2 or less:
    short; 8 hours. Not again in the same coin for eight hours; no event when either reading is missing. That wait runs apart before
    and after the writing: what the rule would have done earlier takes no event from it."""
    first, out, last = by_the_hour(rows), [], {}
    for hour in sorted(first):
        back, row = first.get(hour - 8 * HOUR), first[hour]
        if hour < first_ms or back is None:
            continue
        both = [(x, y) for x, y in zip(back["W"], row["W"], strict=True) if x is not None and y is not None]
        for coin in book.bars:
            steps = [stand(y, coin) - stand(x, coin) for x, y in both]
            net = sum(s > 0 for s in steps) - sum(s < 0 for s in steps)
            key = coin, row["end"] >= written
            if abs(net) >= 2 and hour - last.get(key, -math.inf) >= 8 * HOUR:
                last[key] = hour
                out.append((row["end"], coin, 1 if net > 0 else -1, 8))
    return out


def winners_fade_spike(book, rows, first_ms):
    """G3: at the reading just after hour t closed (none: no event), a coin held by four winners and two losers at least: the winners'
    lean minus the losers' at -0.40 or less and t's close 1.8 usual hours or more above the close before it: short; at +0.40 or
    more and 1.8 or more below: long; 4 hours from the next full hour."""
    out, usual = [], usual_of(book)
    for hour, row in sorted(by_the_hour(rows).items()):
        t = hour - HOUR
        if t < first_ms:
            continue
        for coin, b in book.bars.items():
            w, x = lean(row["W"], coin, 4), lean(row["L"], coin, 2)
            if w is None or x is None or t not in b or t - HOUR not in b or math.isnan(usual(coin, t)):
                continue
            move = math.log(b[t][3] / b[t - HOUR][3]) / usual(coin, t)
            if w - x <= -0.40 + TINY and move >= 1.8:
                out.append((row["end"], coin, -1, 4))
            elif w - x >= 0.40 - TINY and move <= -1.8:
                out.append((row["end"], coin, 1, 4))
    return out


def with_the_money(book, rows, first_ms, written=SEALED_2_MS):
    """C4: at the reading of an hour, for each coin, against the reading of four hours before: the price (mark) has moved 2.5 usual
    hours or more, up or down, and the open interest, in coins, has changed by 2 percent or more: grown: with the move; fallen:
    against it; 8 hours. Not again in the same coin for eight hours, a wait that begins anew with the writing, as in C3; no event
    when either reading is missing. The usual hour is the one of the UTC day of the hour that has just closed. The groups' positions
    (rows) are not used."""
    first, out, last, usual = by_the_hour(book.ctx), [], {}, usual_of(book)
    for hour in sorted(first):
        back, row = first.get(hour - 4 * HOUR), first[hour]
        if hour < first_ms or back is None:
            continue
        for coin in book.bars:
            a, b, u = back["ctx"].get(coin), row["ctx"].get(coin), usual(coin, hour - HOUR)
            if not a or not b or math.isnan(u) or not float(a[1]):
                continue
            move, grown = math.log(float(b[0]) / float(a[0])) / u, float(b[1]) / float(a[1]) - 1
            key = coin, row["at"] >= written
            if abs(move) >= 2.5 - TINY and abs(grown) >= 0.02 - TINY and hour - last.get(key, -math.inf) >= 8 * HOUR:
                last[key] = hour
                out.append((row["at"], coin, 1 if (move > 0) == (grown > 0) else -1, 8))
    return out


def sweep_rejected(book, rows, first_ms):
    """G4: at an hour's close of any coin but BTC: from its low to its high the hour reached 3 usual hours or more, on 2.0 times the mean
    volume of the 24 hours before it (USD, as the sheet counts it). It went above their highest high and closed in the lower 40
    percent of its range: short; or under their lowest low and closed in the upper 40 percent: long. Half in the coin, half the
    other way in BTC, 6 hours."""
    out, usual = [], usual_of(book)
    for coin, b in book.bars.items():
        if coin == "BTC":
            continue
        for t in sorted(b):
            if t < first_ms or math.isnan(usual(coin, t)) or any(t - i * HOUR not in b for i in range(1, 25)):
                continue
            high, low, back = b[t][1], b[t][2], [b[t - i * HOUR] for i in range(1, 25)]
            if high <= low or math.log(high / low) < 3.0 * usual(coin, t) or K.usd(b[t]) < 2.0 * sum(K.usd(x) for x in back) / 24:
                continue
            place = (b[t][3] - low) / (high - low)
            if high > max(x[1] for x in back) and place <= 0.40 + TINY:
                out.append((t + HOUR, coin, -1, 6, "BTC"))
            elif low < min(x[2] for x in back) and place >= 0.60 - TINY:
                out.append((t + HOUR, coin, 1, 6, "BTC"))
    return out


def big_step(before, after, coin):
    """1 when the member bought a quarter or more between two readings, -1 when it sold as much, else 0: the change of its position in
    coins, with its sign, against the larger of its two sizes."""
    a, b = (float(m[1][coin][0]) if coin in m[1] else 0.0 for m in (before, after))
    large = max(abs(a), abs(b))
    return 0 if not large or abs(b - a) < (0.25 - TINY) * large else 1 if b > a else -1


def against_losers(book, rows, first_ms, written=SEALED_3_MS):
    """C5: at the reading of an hour, for each coin but BTC, over the losers read both then and one hour before: those that bought a
    quarter or more minus those that sold a quarter or more; above zero: short, below zero: long; half in the coin, half the other way
    in BTC, from the next full hour, 8 hours. Not again in the same coin for eight hours, a wait that begins anew with the writing, as in
    C3; no event when either reading is missing."""
    first, out, last = by_the_hour(rows), [], {}
    for hour in sorted(first):
        back, row = first.get(hour - HOUR), first[hour]
        if hour < first_ms or back is None:
            continue
        both = [(x, y) for x, y in zip(back["L"], row["L"], strict=True) if x is not None and y is not None]
        for coin in book.bars:
            net, key = sum(big_step(x, y, coin) for x, y in both), (coin, row["end"] >= written)
            if coin != "BTC" and net and hour - last.get(key, -math.inf) >= 8 * HOUR:
                last[key] = hour
                out.append((row["end"], coin, -1 if net > 0 else 1, 8, "BTC"))
    return out


def confirmed_turn(book, rows, first_ms):
    """G5: at the close of hour t of any coin but BTC: from the close five hours back to the close one hour back the coin moved 4.5 usual
    hours or more, and hour t itself went 1.0 or more the other way (close to close): with the turn, half in the coin, half the other
    way in BTC, 6 hours. The words name no wait: each hour that fits is an event."""
    out, usual = [], usual_of(book)
    for coin, b in book.bars.items():
        if coin == "BTC":
            continue
        for t in sorted(b):
            if t < first_ms or t - HOUR not in b or t - 5 * HOUR not in b or math.isnan(usual(coin, t)):
                continue
            u, c, c1, c5 = usual(coin, t), b[t][3], b[t - HOUR][3], b[t - 5 * HOUR][3]
            run, turn = math.log(c1 / c5) / u, math.log(c / c1) / u
            if run >= 4.5 - TINY and turn <= -1.0 + TINY:
                out.append((t + HOUR, coin, -1, 6, "BTC"))
            elif run <= -4.5 + TINY and turn >= 1.0 - TINY:
                out.append((t + HOUR, coin, 1, 6, "BTC"))
    return out


# id, whose, name, words, written at (ms), function(book, rows, first_ms), counted on days before it was written?
PATTERNS = [
    ("C1", "claude", "follow the winners against the losers",
     "at 00:00 UTC, coins held by ten of each group: winners' lean minus losers' lean; long above zero, short below; 24 h",
     C.ms(2026, 12, 24, 11), follow_winners, False),
    ("C2", "claude", "the big hour comes back",
     "a coin's closed hour is 4 or more of its usual hours, up or down, and BTC's same hour under 2 of its own; the opposite side at "
     "the next open; 4 h", SEALED_0_MS, spike_comes_back, True),
    ("G1", "gemini", "parabolic climax fade",
     "an hour of 2.5 usual hours or more that goes on from the three before it, the four together 5 or more; the opposite side; 4 h",
     GEMINI_0_MS, climax_fade, True),
    ("G2", "gemini", "quiet base breakout",
     "after 24 hours no wilder than usual, an hour of 3 usual hours or more on 2.5 times their mean volume, closed in the outer 30% of "
     "its range; with the move, half in the coin and half against it in BTC; 8 h", GEMINI_0_MS, quiet_breakout, True),
    ("C3", "claude", "follow the winners when they turn",
     "at an hour's reading, the winners that stepped toward long in eight hours minus those that stepped toward short: long at 2 or "
     "more, short at -2 or less, from the next full hour; not twice in a coin within eight hours; 8 h", SEALED_1_MS, follow_turns, True),
    ("G3", "gemini", "winners fade the spike",
     "a coin's closed hour moves 1.8 usual hours or more against the winners' side (their lean minus the losers' is 0.40 or more the "
     "other way; at least four winners and two losers hold it); the winners' side from the next full hour; 4 h", GEMINI_1_MS,
     winners_fade_spike, True),
    ("C4", "claude", "with the new bets, against the closed ones",
     "at an hour's reading, a coin has moved 2.5 usual hours or more in four hours while its open interest (in coins) changed by 2% or "
     "more: with the move when it grew, against it when it fell, from the next full hour; not twice in a coin within eight hours; 8 h",
     SEALED_2_MS, with_the_money, True),
    ("G4", "gemini", "sweep wick rejection",
     "an hour that reaches 3 usual hours or more from low to high, on 2 times the mean volume of the 24 before it, goes beyond their high "
     "(or low) and closes in the lower (or upper) 40% of its range; against the spike, half in the coin and half the other way in BTC; 6 h",
     GEMINI_2_MS, sweep_rejected, True),
    ("C5", "claude", "against the losers' big steps",
     "at an hour's reading, any coin but BTC: the losers that bought a quarter or more (of the larger of the position's two sizes) in the last "
     "hour minus those that sold as much: above zero short, below zero long, from the next full hour; not twice in a coin within eight hours; "
     "half in the coin and half the other way in BTC; 8 h", SEALED_3_MS, against_losers, True),
    ("G5", "gemini", "confirmed climax turn",
     "any coin but BTC: four hours that moved 4.5 usual hours or more in all, then an hour of 1 or more the other way; with the turn, half in "
     "the coin and half the other way in BTC; 6 h", GEMINI_5_MS, confirmed_turn, True),
]


def cases(book, events):
    """[(start hour, average net, coins)] of the closed events, one case per start hour."""
    done = []
    for at, coin, side, hours, *hedge in events:
        entry = math.ceil(at / HOUR) * HOUR
        if entry >= C.WEEK1_MS:
            continue
        legs = [book.trade(coin, side, entry, hours)] + [book.trade(h, -side, entry, hours) for h in hedge]
        if None not in legs:
            done.append((entry, sum(r["net"] for r in legs) / len(legs)))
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
