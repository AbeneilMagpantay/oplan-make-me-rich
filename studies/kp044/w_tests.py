"""KP-044, the market watch: checks on made-up rows whose right answer is known. No network. NOT kernel code.

    python -I studies/kp044/w_tests.py
"""
from __future__ import annotations

import contextlib
import io
import json
import math
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import w_alarm as A  # noqa: E402
import w_calls as K  # noqa: E402
import w_client as C  # noqa: E402
import w_end as E  # noqa: E402
import w_patterns as T  # noqa: E402
import w_pull as P  # noqa: E402
import w_sheet as S  # noqa: E402

HOUR = C.HOUR_MS
W0, W1 = C.WEEK0_MS, C.WEEK1_MS
done = 0


def ok(name, cond):
    global done
    if not cond:
        raise SystemExit(f"FAILED: {name}")
    done += 1


def near(a, b, tol=1e-12):
    return abs(a - b) <= tol


def raises(f, kind):
    try:
        f()
    except kind:
        return True
    return False


# ---- the door ------------------------------------------------------------------------------------------------------
def candle(start, end):
    return {"type": "candleSnapshot", "req": {"coin": "BTC", "interval": "1h", "startTime": start, "endTime": end}}


C.check(candle(C.FIRST_MS, W1))
ok("a start before the watch's days is refused", raises(lambda: C.check(candle(C.FIRST_MS - 1, W0)), C.NotAllowed))
ok("an end after the week is refused", raises(lambda: C.check(candle(W0, W1 + 1)), C.NotAllowed))
ok("funding obeys the same dates", raises(lambda: C.check({"type": "fundingHistory", "coin": "BTC", "startTime": 0, "endTime": 1}), C.NotAllowed))
ok("no other kind of request", raises(lambda: C.check({"type": "order"}), C.NotAllowed) and raises(lambda: C.check({"type": "portfolio"}), C.NotAllowed))


class Answer:
    def __init__(self, status, body=b"{}"):
        self.status_code, self.content = status, body

    def json(self):
        return json.loads(self.content)


class Fake:
    def __init__(self, statuses):
        self.statuses, self.headers, self.calls = list(statuses), {}, 0

    def post(self, url, **kw):
        assert url == C.INFO and kw["allow_redirects"] is False and "verify" not in kw
        self.calls += 1
        return Answer(self.statuses.pop(0) if self.statuses else 200)


class Clock:
    def __init__(self):
        self.t = 0.0

    def now(self):
        return self.t

    def sleep(self, s):
        self.t += s


with tempfile.TemporaryDirectory() as tmp:
    clk = Clock()
    d = C.Door(300, Fake([]), Path(tmp) / "a", clk.now, clk.sleep)
    marks = []
    for _ in range(60):
        d.info({"type": "metaAndAssetCtxs"}, 20, "ctx")
        marks.append(clk.t)
    worst = max(sum(1 for m in marks if a <= m < a + 60) for a in marks)
    ok("never more than the budget in a minute", worst * 20 <= 300)
    ok("the pace is used, not wasted", marks[-1] < 60 * 4 + 5)
    log = (Path(tmp) / "a" / "requests_log.jsonl").read_text(encoding="ascii")
    ok("every request is logged", len(log.splitlines()) == 60)
    clk2 = Clock()
    f = Fake([429, 200])
    d2 = C.Door(300, f, Path(tmp) / "b", clk2.now, clk2.sleep)
    d2.info({"type": "metaAndAssetCtxs"}, 20, "ctx")
    ok("one refusal is waited out", f.calls == 2 and clk2.t >= 65)
    f.statuses = [429]
    ok("the second refusal ends it", raises(lambda: d2.info({"type": "metaAndAssetCtxs"}, 20, "ctx"), C.Refused))
    n = f.calls
    ok("nothing more is sent after it", raises(lambda: d2.info({"type": "metaAndAssetCtxs"}, 20, "ctx"), C.Refused) and f.calls == n)
    ok("a new process stays shut as well", raises(lambda: C.Door(300, Fake([]), Path(tmp) / "b").info({"type": "metaAndAssetCtxs"}, 20, "x"), C.Refused))

# ---- the choice of coins and traders ----------------------------------------------------------------------------------
meta = {"universe": [{"name": n} for n in ("ETH", "BTC", "PAXG", "AAA", "BBB", "OLD")]}
meta["universe"][5]["isDelisted"] = True
ctxs = [{"dayNtlVlm": v} for v in ("5", "9", "99", "7", "8", "100")]
ok("coins: BTC, ETH, then by volume; no delisted, no pegged", P.choose_coins(meta, ctxs, 4) == ["BTC", "ETH", "BBB", "AAA"])


def account(a, equity, month, volume, whole):
    return {"ethAddress": a, "accountValue": str(equity),
            "windowPerformances": [["day", {"pnl": "0", "roi": "0", "vlm": "0"}], ["month", {"pnl": str(month), "roi": "0", "vlm": str(volume)}],
                                   ["allTime", {"pnl": str(whole), "roi": "0", "vlm": "0"}]]}


board = {"leaderboardRows": [account("a", 2e5, 50_000, 4e5, 1), account("b", 2e5, 90_000, 4e5, 1), account("small", 9e4, 9e9, 9e4, 1),
                             account("maker", 2e5, 9e9, 2e5 * 61, 1), account("idle", 2e5, 9e9, 1e5, 1), account("lucky", 2e5, 8e4, 4e5, -1),
                             account("x", 2e5, -10, 4e5, 1), account("y", 2e5, -20, 4e5, -1)]}
w, x, n = P.choose_groups(board, 100)
ok("winners: by profit, the size, turnover and all-time filters", [r[0] for r in w] == ["b", "a"])
ok("losers: the largest loss first", [r[0] for r in x] == ["y", "x"] and n["pass_size_and_turnover"] == 5)
s = P.slim({"marginSummary": {"accountValue": "1000"}, "assetPositions": [
    {"position": {"coin": "BTC", "szi": "-2", "positionValue": "500"}}, {"position": {"coin": "ZZZ", "szi": "3", "positionValue": "40"}},
    {"position": {"coin": "QQQ", "szi": "-3", "positionValue": "10"}}]}, {"BTC"})
ok("positions: signed size, the rest summed", s == [1000.0, {"BTC": [-2.0, 500.0]}, 30.0])

# ---- calls ----------------------------------------------------------------------------------------------------------------
text = """# Turn 0
SEEN: nothing
CALL | btc | Long | 24 | 55% | because
- CALL | AAA | short | 6 h | 60 | why | more
CALL | NOPE | long | 24 | 55 | no such coin
CALL | ETH | long | 25 | 55 | too long
CALL | ETH | long | 5 | 40 | chance too low
CALL | ETH | flat | 5 | 55 | no side
CALL | ETH | long | 1 | 50 | third
CALL | ETH | long | 1 | 50 | fourth
END OF TURN"""
calls, bad = K.parse(text, ["BTC", "ETH", "AAA"])
ok("three calls read", [(c["coin"], c["side"], c["hours"], c["chance"]) for c in calls] == [("BTC", 1, 24, 0.55), ("AAA", -1, 6, 0.6), ("ETH", 1, 1, 0.5)])
ok("five lines refused", len(bad) == 5)
ok("a file finished at 10:54:59 starts at 11:00", K.first_hour(W0 + 10 * HOUR + 54 * 60_000 + 59_000) == W0 + 11 * HOUR)
ok("a file finished at 10:55:00 starts at 11:00", K.first_hour(W0 + 10 * HOUR + 55 * 60_000) == W0 + 11 * HOUR)
ok("a file finished at 10:55:01 starts at 12:00", K.first_hour(W0 + 10 * HOUR + 55 * 60_000 + 1000) == W0 + 12 * HOUR)

t0 = W0 - 800 * HOUR
bars, fund = {}, {}
for c, drift in (("BTC", 0.0), ("ETH", 0.001), ("AAA", -0.002)):
    p, b = 100.0, {}
    for i in range(800 + 48):
        q = p * math.exp(drift + 0.01 * math.sin(i * (1.3 if c == "BTC" else 1.7)))
        b[t0 + i * HOUR] = [p, max(p, q) * 1.001, min(p, q) * 0.999, q, 10.0, 5.0]
        p = q
    bars[c], fund[c] = b, {t: 0.0001 for t in b}
book = K.Book(bars, fund)
e = W0 + 5 * HOUR
r = book.trade("AAA", -1, e, 6)
want = -(bars["AAA"][e + 6 * HOUR][0] / bars["AAA"][e][0] - 1) + 6 * 0.0001 - 0.0025
ok("a short: price, funding received six times, costs", near(r["net"], want))
r = book.trade("BTC", 1, e, 24)
ok("a long: pays funding 24 times", near(r["net"], bars["BTC"][e + 24 * HOUR][0] / bars["BTC"][e][0] - 1 - 24 * 0.0001 - 0.0015))
ok("a call whose end is not closed yet is open", book.trade("BTC", 1, W0 + 40 * HOUR, 24) is None)
end = max(bars["BTC"])
r = book.trade("BTC", 1, end - HOUR, 2)
ok("a call that ends at the last closed bar's close", near(r["hold"], bars["BTC"][end][3] / bars["BTC"][end - HOUR][0] - 1))
last_day = {W1 - i * HOUR: [100.0 + i, 0, 0, 100.0 + i - 1, 1, 1] for i in range(1, 30)}
cut = K.Book({"BTC": last_day}, {"BTC": {}}).trade("BTC", 1, W1 - 3 * HOUR, 24)
ok("no call runs past the week", cut["end"] == W1 and near(cut["hold"], 100.0 / 103.0 - 1) and cut["funding_missing"] == 3)
ok("nothing starts at the week's end", K.Book({"BTC": last_day}, {"BTC": {}}).trade("BTC", 1, W1, 5) is None)
z = K.summary([0.01] * 13 + [0.011])
ok("rule 8: fourteen cases and 2.5 standard errors", z["shows_something"] and not K.summary([0.01] * 12 + [0.011])["shows_something"])
ok("rule 8: a wide spread shows nothing", not K.summary([0.1, -0.09] * 10)["shows_something"])

# ---- patterns ------------------------------------------------------------------------------------------------------------------


def group(up, down):
    return [[1000.0, {"AAA": [1.0, 50.0]}, 0.0]] * up + [[1000.0, {"AAA": [-1.0, 50.0]}, 0.0]] * down + [None, [500.0, {}, 0.0]]


row = {"at": W0 + 15_000, "end": W0 + 90_000, "W": group(9, 3), "L": group(4, 8)}
ok("heads and lean", T.heads(row["W"], "AAA") == (9, 3) and near(T.difference(row, "AAA"), 0.5 + 1 / 3))
ok("fewer than ten holders: no reading", T.difference({"W": group(5, 4), "L": group(9, 9)}, "AAA") is None)
other = dict(row, at=W0 + 7 * HOUR, end=W0 + 7 * HOUR + 1)
again = dict(row, at=W0 + 30 * 60_000, end=W0 + 31 * 60_000)
ev = T.follow_winners(book, [row, again, other], C.FIRST_MS)
ok("one decision a day, at 00:00 only, long where the winners lean more", ev == [(W0 + 90_000, "AAA", 1, 24)])
cs = T.cases(book, ev + [(W0 + 90_000, "ETH", -1, 24)])
both = [book.trade("AAA", 1, W0 + HOUR, 24)["net"], book.trade("ETH", -1, W0 + HOUR, 24)["net"]]
ok("events of one hour are one case", len(cs) == 1 and cs[0][0] == W0 + HOUR and near(cs[0][1], sum(both) / 2) and cs[0][2] == 2)
cs = T.cases(book, [(W0 + 2 * HOUR, "AAA", 1, 4), (W0 + 2 * HOUR + 1, "AAA", 1, 4)])
ok("read from a close: the next open; a moment later: an hour later", [x[0] for x in cs] == [W0 + 2 * HOUR, W0 + 3 * HOUR]
   and near(cs[0][1], book.trade("AAA", 1, W0 + 2 * HOUR, 4)["net"]))
ok("what starts in the same hour is averaged", K.by_hour([(5, 1.0), (3, 4.0), (5, 2.0)]) == [(3, 4.0, 1), (5, 1.5, 2)])



def spiked(changes, hours=800 + 24):
    """Quiet made-up coins (hourly moves of 1 percent up and down in turn), with the changes {(coin, hour after W0): log move}."""
    out = {}
    for c in ("BTC", "AAA", "BBB"):
        p, b = 100.0, {}
        for i in range(hours):
            t = W0 - 800 * HOUR + i * HOUR
            m = changes.get((c, (t - W0) // HOUR), 0.01 if i % 2 else -0.01)
            b[t] = [p, p * 1.1, p * 0.9, p * math.exp(m), 1.0, 1.0]
            p *= math.exp(m)
        out[c] = b
    return K.Book(out, {c: {} for c in out})


usual = K.usual_hour(spiked({}).bars["AAA"], W0)
ok("the made-up usual hour is one percent", near(usual, 0.01, 1e-4))
sb = spiked({("AAA", 3): 0.05, ("AAA", 7): -0.045, ("BBB", 3): 0.041, ("BBB", 9): 0.039, ("AAA", 12): 0.06, ("BTC", 12): 0.03, ("BTC", 15): 0.09})
ev = T.spike_comes_back(sb, [], W0)
ok("C2: four usual hours, both ways, the other side at the next open, not when BTC moves too",
   sorted(ev) == [(W0 + 4 * HOUR, "AAA", -1, 4), (W0 + 4 * HOUR, "BBB", -1, 4), (W0 + 8 * HOUR, "AAA", 1, 4)])
cs = T.cases(sb, ev)
x = sb.bars["AAA"]
want = -(x[W0 + 8 * HOUR][0] / x[W0 + 4 * HOUR][0] - 1) - 0.0025
y = sb.bars["BBB"]
want = (want - (y[W0 + 8 * HOUR][0] / y[W0 + 4 * HOUR][0] - 1) - 0.0025) / 2
ok("C2: two coins in one hour are one case, open to open, after costs", len(cs) == 2 and near(cs[0][1], want) and cs[0][2] == 2)
early = T.spike_comes_back(spiked({("AAA", -650): 0.2}), [], C.FIRST_MS)
ok("C2: no event without two hundred hours behind it", early == [])

# G1: four hours that go one way, the last one large
run = {("AAA", 5): 0.015, ("AAA", 6): 0.01, ("AAA", 7): 0.01, ("AAA", 8): 0.026}
ev = T.climax_fade(spiked(run), [], W0)
ok("G1: faded at the next open for four hours", ev == [(W0 + 9 * HOUR, "AAA", -1, 4)])
ok("G1: the same downwards", T.climax_fade(spiked({k: -v for k, v in run.items()}), [], W0) == [(W0 + 9 * HOUR, "AAA", 1, 4)])
ok("G1: not when the three hours before went the other way", T.climax_fade(spiked({("AAA", 5): -0.01, ("AAA", 6): -0.01, ("AAA", 7): -0.01,
                                                                                 ("AAA", 8): 0.09}), [], W0) == [])
ok("G1: not under five usual hours in all", T.climax_fade(spiked({**run, ("AAA", 5): 0.002}), [], W0) == [])
ok("G1: not under 2.5 in the last hour", T.climax_fade(spiked({**run, ("AAA", 5): 0.03, ("AAA", 8): 0.024}), [], W0) == [])
ok("G1: BTC counts as a coin", T.climax_fade(spiked({("BTC", k[1]): v for k, v in run.items()}), [], W0) == [(W0 + 9 * HOUR, "BTC", -1, 4)])


def calm(coin, sign, volume=3.0, size=0.05):
    """24 hours of half the usual moves, then one large hour (hour 10) on the given volume; its close at 0.76 or 0.26 of the range."""
    book_ = spiked({**{(coin, 10 - i): 0.005 if i % 2 else -0.005 for i in range(1, 25)}, (coin, 10): sign * size})
    book_.bars[coin][W0 + 10 * HOUR][4] = volume
    return book_


ok("G2: with the move, hedged in BTC, eight hours", T.quiet_breakout(calm("AAA", 1), [], W0) == [(W0 + 11 * HOUR, "AAA", 1, 8, "BTC")]
   and T.quiet_breakout(calm("AAA", -1), [], W0) == [(W0 + 11 * HOUR, "AAA", -1, 8, "BTC")])
ok("G2: not on 2.4 times the volume, not after a wild day, never BTC", T.quiet_breakout(calm("AAA", 1, 2.4), [], W0) == []
   and T.quiet_breakout(spiked({("AAA", 10): 0.05}), [], W0) == [] and T.quiet_breakout(calm("BTC", 1), [], W0) == [])
low = calm("AAA", 1)
low.bars["AAA"][W0 + 10 * HOUR][1] *= 1.2
ok("G2: not when it closes in the middle of its range", T.quiet_breakout(low, [], W0) == [])
g = calm("AAA", 1)
cs = T.cases(g, T.quiet_breakout(g, [], W0))
x, y = g.bars["AAA"], g.bars["BTC"]
want = 0.5 * (x[W0 + 19 * HOUR][0] / x[W0 + 11 * HOUR][0] - 1 - 0.0025) + 0.5 * (-(y[W0 + 19 * HOUR][0] / y[W0 + 11 * HOUR][0] - 1) - 0.0015)
ok("G2: half in the coin, half against it in BTC, 0.20 percent in all", len(cs) == 1 and near(cs[0][1], want))


def holders(sizes, coin="AAA"):
    """One account for each size; None: it could not be read; 0: it holds nothing."""
    return [None if s is None else [1000.0, {coin: [float(s), 50.0]} if s else {}, 0.0] for s in sizes]


def read(hour, win, lose=(), late=0):
    at = W0 + hour * HOUR + 15_000 + late * 60_000
    return {"at": at, "end": at + 45_000, "W": holders(win), "L": holders(lose)}


def turned(before, after, **kw):
    """C3 on two readings eight hours apart: [(side, hours)]."""
    return [(e[2], e[3]) for e in T.follow_turns(book, [read(0, before), read(8, after)], C.FIRST_MS, **kw)]


# C3: accounts that change their side
ok("C3: three accounts toward long, one toward short: long; a size alone is no step", turned([-1, 0, -1, 1, 5], [0, 1, 1, 0, 7]) == [(1, 8)]
   and turned([1, 0, 1, -1, -5], [0, -1, -1, 0, -7]) == [(-1, 8)])
ok("C3: one net account is not enough, and short to long is one account, not two", turned([-1, 3], [1, 3]) == [] and turned([-1, 0, 1], [1, 1, 0]) == [])
ok("C3: an account missing in either reading is left out", turned([0, None], [1, 1]) == [] and turned([0, 0], [1, None]) == [] and turned([0, 0, None], [1, 1, 1]) == [(1, 8)])
ok("C3: no event when the reading of eight hours before is missing", T.follow_turns(book, [read(0, [0, 0]), read(9, [1, 1])], C.FIRST_MS) == [])
ok("C3: the first reading of an hour counts, also when it is late",
   T.follow_turns(book, [read(0, [0, 0]), read(8, [0, 0], late=20), read(8, [1, 1], late=40)], C.FIRST_MS) == []
   and T.follow_turns(book, [read(0, [0, 0], late=30), read(8, [1, 1], late=20)], C.FIRST_MS) == [(W0 + 8 * HOUR + 60_000 + 20 * 60_000, "AAA", 1, 8)])
hours = [read(h, [0, 0]) for h in range(8)] + [read(h, [1, 1]) for h in range(8, 16)] + [read(h, [-1, -1]) for h in range(16, 20)]
ev = T.follow_turns(book, hours, C.FIRST_MS, written=W0)
ok("C3: not again in the same coin for eight hours", ev == [(W0 + 8 * HOUR + 60_000, "AAA", 1, 8), (W0 + 16 * HOUR + 60_000, "AAA", -1, 8)])
ev = T.follow_turns(book, hours, C.FIRST_MS, written=W0 + 10 * HOUR)
ok("C3: what it would have done before its writing blocks nothing after it", [(e[0] // HOUR * HOUR - W0) // HOUR for e in ev] == [8, 10, 18])
ok("C3: starts at the next full hour, held eight", [x[0] for x in T.cases(book, ev[:1])] == [W0 + 9 * HOUR]
   and near(T.cases(book, ev[:1])[0][1], book.trade("AAA", 1, W0 + 9 * HOUR, 8)["net"]))

# G3: a large hour against the winners' side


def against(move, win, lose, rows=None):
    """AAA moves by `move` (log) in hour 3; the reading is the one of hour 4."""
    return T.winners_fade_spike(spiked({("AAA", 3): move}), rows or [read(4, win, lose)], C.FIRST_MS)


down4, up2 = [-1] * 4, [1] * 2
at4 = W0 + 4 * HOUR + 60_000
ok("G3: up against short winners: short; down against long winners: long; four hours", against(0.019, down4, up2) == [(at4, "AAA", -1, 4)]
   and against(-0.019, [1] * 4, [-1] * 2) == [(at4, "AAA", 1, 4)])
ok("G3: not with the winners, not under 1.8 usual hours", against(-0.019, down4, up2) == [] and against(0.019, [1] * 4, [-1] * 2) == []
   and against(0.017, down4, up2) == [] and against(-0.017, [1] * 4, [-1] * 2) == [])
ok("G3: four winners and two losers must hold the coin", against(0.019, [-1] * 3 + [0, None], up2) == [] and against(0.019, down4, [1, 0, None]) == [])
ok("G3: a difference of exactly 0.40 counts, 0.38 does not", len(against(0.019, [1] * 3 + [-1] * 7, [1] * 5 + [-1] * 5)) == 1
   and len(against(0.019, [1] * 13 + [-1] * 7, [1] * 17 + [-1] * 3)) == 1 and against(0.019, [1] * 10 + [-1] * 10, [1] * 69 + [-1] * 31) == [])
ok("G3: no reading in the hour after the close: no event", against(0.019, 0, 0, [read(3, down4, up2), read(5, down4, up2)]) == [])
ok("G3: the first reading of the hour counts, also when it is late", against(0.019, 0, 0, [read(4, [0] * 4, up2, late=10), read(4, down4, up2, late=30)]) == []
   and against(0.019, 0, 0, [read(4, down4, up2, late=23)]) == [(at4 + 23 * 60_000, "AAA", -1, 4)])
sb = spiked({("AAA", 3): 0.019})
x = sb.bars["AAA"]
cs = T.cases(sb, T.winners_fade_spike(sb, [read(4, down4, up2)], C.FIRST_MS))
ok("G3: the hour after the reading is skipped, then four hours", [c[0] for c in cs] == [W0 + 5 * HOUR]
   and near(cs[0][1], -(x[W0 + 9 * HOUR][0] / x[W0 + 5 * HOUR][0] - 1) - 0.0025))


# C4: a move with new bets, or on closed ones


def bets(hour, price, size, late=0):
    """One reading of AAA's price and open interest."""
    return {"at": W0 + hour * HOUR + 15_000 + late * 60_000, "ctx": {"AAA": [str(price), str(size), "0", "0", "0", "1"]}}


def money(ctx, **kw):
    """C4 on made-up readings; the made-up usual hour is one percent."""
    quiet_book = spiked({})
    quiet_book.ctx = ctx
    return T.with_the_money(quiet_book, [], C.FIRST_MS, **kw)


def moved(move, grown):
    return [e[1:] for e in money([bets(0, 100, 1000), bets(4, 100 * math.exp(move), 1000 * (1 + grown))])]


ok("C4: new bets: with the move; closed bets: against it; eight hours", moved(0.026, 0.021) == [("AAA", 1, 8)] and moved(-0.026, 0.021) == [("AAA", -1, 8)]
   and moved(0.026, -0.021) == [("AAA", -1, 8)] and moved(-0.026, -0.021) == [("AAA", 1, 8)])
ok("C4: not under 2.5 usual hours, not under 2 percent; exactly 2 percent counts", moved(0.0245, 0.05) == [] and moved(0.05, 0.019) == []
   and moved(0.05, -0.019) == [] and moved(0.03, 0.02) == [("AAA", 1, 8)] and moved(0.03, -0.02) == [("AAA", -1, 8)])
ok("C4: no event when the reading of four hours before is missing", money([bets(0, 100, 1000), bets(5, 110, 1100)]) == [])
ok("C4: the first reading of an hour counts, also when it is late", money([bets(0, 100, 1000), bets(4, 100, 1000, late=20), bets(4, 110, 1100, late=40)]) == []
   and money([bets(0, 100, 1000, late=50), bets(4, 110, 1100, late=20)]) == [(W0 + 4 * HOUR + 15_000 + 20 * 60_000, "AAA", 1, 8)])
climb = [bets(h, 100 * math.exp(0.01 * h), 1000 * 1.01 ** h) for h in range(20)]
ok("C4: not again in the same coin for eight hours", [(e[0] - W0) // HOUR for e in money(climb, written=W0)] == [4, 12])
ok("C4: what it would have done before its writing blocks nothing after it", [(e[0] - W0) // HOUR for e in money(climb, written=W0 + 10 * HOUR)] == [4, 10, 18])
fast = spiked({})
fast.ctx = climb
cs = T.cases(fast, T.with_the_money(fast, [], C.FIRST_MS, written=W0)[:1])
x = fast.bars["AAA"]
ok("C4: starts at the next full hour, held eight, after costs", [c[0] for c in cs] == [W0 + 5 * HOUR]
   and near(cs[0][1], x[W0 + 13 * HOUR][0] / x[W0 + 5 * HOUR][0] - 1 - 0.0025))
ok("C4: a book without readings of open interest gives no event", T.with_the_money(spiked({}), [], C.FIRST_MS) == [])


# G4: a spike beyond the day's high or low that is given back


def swept(high, low, close, volume=3.0, coin="AAA", gap=None):
    """A quiet coin between 99 and 100 for 24 hours; hour 10 gets this high, low, close and volume (theirs is 1)."""
    book_ = spiked({})
    b = book_.bars[coin]
    for i in range(1, 25):
        x = b[W0 + (10 - i) * HOUR]
        x[1], x[2] = max(x[0], x[3]), min(x[0], x[3])
    b[W0 + 10 * HOUR][1:5] = [high, low, close, volume]
    if gap is not None:
        del b[W0 + gap * HOUR]
    return book_


def fades(*a, **kw):
    """The sides of G4's events that are decided at the close of hour 10."""
    return [e[2] for e in T.sweep_rejected(swept(*a, **kw), [], W0) if e[0] == W0 + 11 * HOUR]


ok("G4: over the high and given back: short; under the low and taken back: long; hedged in BTC, six hours",
   T.sweep_rejected(swept(104, 99.5, 100.5), [], W0) == [(W0 + 11 * HOUR, "AAA", -1, 6, "BTC")]
   and T.sweep_rejected(swept(99.6, 95, 98.6), [], W0) == [(W0 + 11 * HOUR, "AAA", 1, 6, "BTC")])
ok("G4: a close at exactly 40 or 60 percent of the range counts, at 42 or 58 it does not", fades(104, 99, 101) == [-1] and fades(104, 99, 101.1) == []
   and fades(99.9, 94.9, 97.9) == [1] and fades(99.9, 94.9, 97.8) == [])
ok("G4: not under 3 usual hours from low to high", fades(102, 99.2, 99.9) == [] and fades(103, 99.2, 99.9) == [-1])
ok("G4: not without a new high or low on the side of the spike", fades(99.9, 95, 96) == [] and fades(104, 99.5, 103) == [] and fades(99.95, 96.5, 97) == [])
ok("G4: beyond both, the close decides; in the middle nothing", fades(103, 97, 98) == [-1] and fades(103, 97, 102) == [1] and fades(103, 97, 100) == [])
ok("G4: twice the mean volume, in USD", fades(104, 99.5, 100.5, 1.9) == [] and fades(104, 99.5, 100.5, 1.98) == [-1])
ok("G4: never BTC, and not with an hour missing in the 24 before", fades(104, 99.5, 100.5, coin="BTC") == [] and fades(104, 99.5, 100.5, gap=-14) == []
   and fades(104, 99.5, 100.5, gap=-15) == [-1])
g = swept(104, 99.5, 100.5)
cs = T.cases(g, T.sweep_rejected(g, [], W0))
x, y = g.bars["AAA"], g.bars["BTC"]
want = 0.5 * (-(x[W0 + 17 * HOUR][0] / x[W0 + 11 * HOUR][0] - 1) - 0.0025) + 0.5 * (y[W0 + 17 * HOUR][0] / y[W0 + 11 * HOUR][0] - 1 - 0.0015)
ok("G4: half in the coin, half the other way in BTC, 0.20 percent in all", len(cs) == 1 and cs[0][0] == W0 + 11 * HOUR and near(cs[0][1], want))


# C5: the other side of what the losers do in an hour


def lost(before, after, **kw):
    """C5 on two readings one hour apart: [(coin, side, hours, hedge)]."""
    return [e[1:] for e in T.against_losers(spiked({}), [read(4, [], before), read(5, [], after)], C.FIRST_MS, **kw)]


short_it, long_it = [("AAA", -1, 8, "BTC")], [("AAA", 1, 8, "BTC")]
ok("C5: they buy: short; they sell: long; hedged in BTC, eight hours", lost([4], [8]) == short_it and lost([8], [4]) == long_it
   and lost([0], [1]) == short_it and lost([1], [0]) == long_it and lost([-8], [-4]) == short_it and lost([-4], [-8]) == long_it and lost([-1], [1]) == short_it)
ok("C5: a quarter of the larger size counts, less does not", lost([3], [4]) == short_it and lost([4], [3]) == long_it and lost([-4], [-3]) == short_it
   and lost([3.01], [4]) == [] and lost([4], [3.01]) == [] and lost([5], [5]) == [] and lost([0], [0]) == [])
ok("C5: accounts are counted, not sizes; as many on either side: nothing", lost([1, 900], [2, 100]) == [] and lost([1, 1, 900], [2, 2, 100]) == short_it)
ok("C5: an account missing in either reading is left out", lost([None, 5], [9, 5]) == [] and lost([9, 5], [None, 5]) == [] and lost([None, 1], [9, 0]) == long_it)
ok("C5: the winners' steps do nothing", T.against_losers(spiked({}), [read(4, [1], [1]), read(5, [9], [1])], C.FIRST_MS) == [])
in_btc = [dict(read(h, []), L=holders([s], "BTC")) for h, s in ((4, 1), (5, 9))]
ok("C5: never BTC", T.against_losers(spiked({}), in_btc, C.FIRST_MS) == [])
ok("C5: no event when the reading of the hour before is missing", T.against_losers(spiked({}), [read(4, [], [1]), read(6, [], [9])], C.FIRST_MS) == [])
ok("C5: the first reading of an hour counts, also when it is late",
   T.against_losers(spiked({}), [read(4, [], [1]), read(5, [], [1], late=20), read(5, [], [9], late=40)], C.FIRST_MS) == []
   and [e[0] for e in T.against_losers(spiked({}), [read(4, [], [1], late=50), read(5, [], [9], late=20)], C.FIRST_MS)] == [W0 + 5 * HOUR + 21 * 60_000])
grow = [read(h, [], [2.0 ** h]) for h in range(20)]
ok("C5: not again in the same coin for eight hours", [(e[0] - W0) // HOUR for e in T.against_losers(spiked({}), grow, C.FIRST_MS, written=W0)] == [1, 9, 17])
ok("C5: what it would have done before its writing blocks nothing after it",
   [(e[0] - W0) // HOUR for e in T.against_losers(spiked({}), grow, C.FIRST_MS, written=W0 + 3 * HOUR)] == [1, 3, 11, 19])
l = spiked({("AAA", 7): 0.03, ("BTC", 8): 0.02})
cs = T.cases(l, T.against_losers(l, [read(4, [], [1]), read(5, [], [2])], C.FIRST_MS))
x, y = l.bars["AAA"], l.bars["BTC"]
want = 0.5 * (-(x[W0 + 14 * HOUR][0] / x[W0 + 6 * HOUR][0] - 1) - 0.0025) + 0.5 * (y[W0 + 14 * HOUR][0] / y[W0 + 6 * HOUR][0] - 1 - 0.0015)
ok("C5: starts at the next full hour, half in the coin, half the other way in BTC, 0.20 percent in all", [c[0] for c in cs] == [W0 + 6 * HOUR] and near(cs[0][1], want))


# G5: a run of four hours, then the first hour that turns


def turns(moves, coin="AAA"):
    """The events of G5 when the coin's hours move as given (log); every other hour is a quiet one, just under one usual hour."""
    return T.confirmed_turn(spiked({(coin, h): m for h, m in moves.items()}), [], W0)


up4 = {5: 0.015, 6: 0.01, 7: 0.01, 8: 0.012}
ok("G5: four hours up, then the turn: short; four hours down, then the turn: long; hedged in BTC, six hours",
   turns({**up4, 9: -0.011}) == [(W0 + 10 * HOUR, "AAA", -1, 6, "BTC")]
   and turns({**{h: -m for h, m in up4.items()}, 9: 0.011}) == [(W0 + 10 * HOUR, "AAA", 1, 6, "BTC")])
ok("G5: not when the last hour turns by less than one usual hour or goes on", turns({**up4, 9: -0.0099}) == [] and turns({**up4, 9: 0.02}) == [])
ok("G5: not after a run under 4.5 usual hours", turns({**up4, 8: 0.0095, 9: -0.03}) == [])
ok("G5: the run is the four hours before the last one: neither the hour before them nor the last", turns({4: 0.056, 9: -0.02}) == []
   and [e[0] for e in turns({5: 0.056, 9: -0.02})] == [W0 + 10 * HOUR] and turns({**up4, 5: 0.002, 9: -0.03}) == [])
one = K.usual_hour(spiked({}).bars["AAA"], W0)
ok("G5: exactly 4.5 and exactly 1.0 count", [e[2] for e in turns({5: 4.5 * one, 6: 0.0, 7: 0.0, 8: 0.0, 9: -one})] == [-1]
   and [e[2] for e in turns({5: -4.5 * one, 6: 0.0, 7: 0.0, 8: 0.0, 9: one})] == [1] and turns({5: 4.49 * one, 6: 0.0, 7: 0.0, 8: 0.0, 9: -one}) == [])
ok("G5: no wait: the next hour counts again when it fits again",
   [(e[0] - W0) // HOUR for e in turns({5: 0.02, 6: 0.03, 7: 0.03, 8: 0.02, 9: -0.015, 10: -0.015})] == [10, 11])
ok("G5: never BTC", turns({**up4, 9: -0.011}, "BTC") == [])
holed = spiked({("AAA", h): m for h, m in {**up4, 9: -0.011}.items()})
del holed.bars["AAA"][W0 + 4 * HOUR]
ok("G5: no event when a close it needs is missing", T.confirmed_turn(holed, [], W0) == [])
g = spiked({**{("AAA", h): m for h, m in {**up4, 9: -0.011, 12: -0.04}.items()}, ("BTC", 13): 0.02})
cs = T.cases(g, T.confirmed_turn(g, [], W0))
x, y = g.bars["AAA"], g.bars["BTC"]
want = 0.5 * (-(x[W0 + 16 * HOUR][0] / x[W0 + 10 * HOUR][0] - 1) - 0.0025) + 0.5 * (y[W0 + 16 * HOUR][0] / y[W0 + 10 * HOUR][0] - 1 - 0.0015)
ok("G5: from the next open, half in the coin, half the other way in BTC, 0.20 percent in all", [c[0] for c in cs] == [W0 + 10 * HOUR] and near(cs[0][1], want))
ids = [p[0] for p in T.PATTERNS]
ok("at most five patterns a side, no name twice", len(set(ids)) == len(ids) and all(sum(p[1] == w for p in T.PATTERNS) <= 5 for w in ("claude", "gemini")))

# ---- the sheet's numbers --------------------------------------------------------------------------------------------------------
f = S.coin_facts(book, "ETH", W0, W0 + 24 * HOUR, [{"at": W0, "ctx": {"ETH": ["1", "200", "0", "0", "0", "1"]}}, {"at": W0 + 24 * HOUR, "ctx": {"ETH": ["1", "210", "0", "0", "0", "1"]}}])
ok("move, open interest, funding", near(f["move"], bars["ETH"][W0 + 23 * HOUR][3] / bars["ETH"][W0][0] - 1) and near(f["oi"], 0.05) and near(f["funding"], 0.0024))
logs = [math.log(bars["ETH"][W0 - i * HOUR][3] / bars["ETH"][W0 - (i + 1) * HOUR][3]) for i in range(1, 721)]
mu = sum(logs) / 720
ok("usual hour: 720 returns that end before the day", near(f["usual_hour"], math.sqrt(sum((v - mu) ** 2 for v in logs) / 719), 1e-10))
changed = {t: (list(v) if t < W0 else [v[0], v[1], v[2], v[3] * 5, v[4], v[5]]) for t, v in bars["ETH"].items()}
ok("the usual hour does not see the day itself", near(K.usual_hour(changed, W0), f["usual_hour"]))
got = S.group_money({"W": [[1000.0, {"AAA": [1.0, 300.0]}, -100.0], [1000.0, {"AAA": [-1.0, 100.0]}, 0.0], [5.0, {}, 0.0], None]}, "W")
ok("the groups' money and heads", got == (300.0, 200.0, 1, 1))
ok("median", S.median([3, None, 1, 2]) == 2 and S.median([4, 1, 2, 3]) == 2.5 and S.median([]) is None)


class Half:
    """A door whose connection dies after thirty accounts."""

    def __init__(self):
        self.n = 0

    def info(self, body, weight, label):
        if body["type"] == "metaAndAssetCtxs":
            return [{"universe": []}, []]
        self.n += 1
        if self.n > 30:
            raise RuntimeError("no answer")
        return {"marginSummary": {"accountValue": "1"}, "assetPositions": []}


with tempfile.TemporaryDirectory() as tmp:
    kept, P.BUILD = P.BUILD, Path(tmp)
    P.save("coins.json", {"coins": ["BTC"]})
    P.save("groups.json", {"W": [["a"]] * 100, "L": [["b"]] * 100})
    h = Half()
    ok("a dead connection keeps no reading and stops asking", raises(lambda: P.snap(h, True), RuntimeError) and h.n < 70 and not (Path(tmp) / "pos.jsonl").exists())
    P.BUILD = kept
u = {"BTC": 0.01, "a": 0.01, "b": 0.01, "c": 0.01, "d": 0.01, "e": 0.01}
flat = {c: ["100"] for c in u}
ok("the alarm: BTC alone", set(P.alarm(flat, dict(flat, BTC=["104.2"]), u)) == {"BTC"})
ok("the alarm: four others are not enough, five are", not P.alarm(flat, dict(flat, a=["105"], b=["105"], c=["95"], d=["95"]), u)
   and len(P.alarm(flat, dict(flat, a=["105"], b=["105"], c=["95"], d=["95"], e=["95"]), u)) == 5)
D = 24 * HOUR
ok("a missing sheet is noticed an hour after its day closed, once there is a reading of the new day",
   [A.due(W0 + D + 2 * HOUR, W0 + D + HOUR, set()), A.due(W0 + D + HOUR // 2, W0 + D, set()), A.due(W0 + D + 2 * HOUR, W0 + D - 1, set()),
    A.due(W0 + D + 2 * HOUR, W0 + D + HOUR, {"sheet_0.md", "sheet_1.md"}), A.due(W0 + 5 * HOUR, W0 + 4 * HOUR, {"sheet_0.md"}),
    A.due(W1 + 2 * HOUR, W1, {"sheet_6.md"})] == [1, 0, 0, 0, 0, 7])
ok("a lost connection is waited out; a loop that neither reads nor tries is reported",
   [A.dead(W0 + 5 * HOUR, W0, W0 + 5 * HOUR - 300_000), A.dead(W0 + 5 * HOUR, W0, 0), A.dead(W0 + 5 * HOUR, W0, W0 + 2 * HOUR),
    A.dead(W0 + 2 * HOUR, W0, 0)] == [False, True, True, False])
text = S.build(1, book, [{"at": W0, "ctx": {c: ["1", "200", "0", "0", "0", "1"] for c in bars}}], [row], W0 + 25 * HOUR)
ok("a sheet is made of made-up rows and names no address", "# Sheet 1: 2026-12-25" in text and "0x" not in text and text.isascii())
ok("a day that is not closed gives no sheet", raises(lambda: S.build(3, book, [], [row], W0), SystemExit))

# ---- the end of the week (addendum 8) ----------------------------------------------------------------------------------------------
def at_end(a, equity, week, month, volume):
    return {"ethAddress": a, "accountValue": str(equity), "windowPerformances": [
        ["day", {"pnl": "1", "roi": "0", "vlm": "2"}], ["week", {"pnl": str(week), "roi": "0", "vlm": "3"}],
        ["month", {"pnl": str(month), "roi": "0", "vlm": str(volume)}], ["allTime", {"pnl": "4", "roi": "0", "vlm": "5"}]]}


teams = {"W": [["AbC", 1000.0, 0, 0], ["d", 2000.0, 0, 0], ["gone", 500.0, 0, 0]], "L": [["e", 100.0, 0, 0]]}
file = {"leaderboardRows": [at_end("aBc", 900.0, -100.0, 50.0, 10.0), at_end("d", 5e5, 100.0, 300.0, 1e6), at_end("e", 2e5, 0.0, -10.0, 4e5),
                            at_end("fell", 9e4, -2e4, -5e4, 2e5), at_end("rose", 1.2e5, 3e4, 1e5, 2e5), at_end("idle", 2e5, 1.0, 1.0, 1e5),
                            at_end("busy", 2e5, 1.0, 1.0, 2e7)]}
kept = E.slim(file, teams)
ok("kept: the groups whatever their size, others by their money before the week; no address", [r[0] for r in kept] == ["W0", "W1", "L0", ""]
   and kept[0] == ["W0", 900.0, 1.0, 2.0, -100.0, 3.0, 50.0, 10.0, 4.0, 5.0] and kept[3][1] == 9e4)
begin = {"W": [[1000.0, {"AAA": [1.0, 300.0]}, -100.0], [2000.0, {"AAA": [-1.0, 100.0]}, 0.0], [500.0, {}, 0.0]], "L": [None]}
ok("the side counts what is off the list too", [E.side_of(m) for m in ([1.0, {"AAA": [1.0, 300.0]}, -400.0], begin["W"][0], begin["W"][1], begin["W"][2], None)]
   == [-1, 1, -1, 0, 0])
v = E.told_by_venue(kept, teams, begin)
ok("the venue's count: gained, lost, sum, the middle as a share of the money before", (v["W"]["n"], v["W"]["gained"], v["W"]["lost"], v["W"]["sum_usd"],
   v["W"]["not_on_the_file"]) == (2, 1, 1, 0, 1) and near(v["W"]["middle_share"], -0.025))
ok("the venue's count by the side at the start", (v["W"]["long"]["lost"], v["W"]["short"]["gained"], v["W"]["flat"]["n"], v["L"]["flat"]["n"]) == (1, 1, 0, 1)
   and (v["L"]["gained"], v["L"]["lost"]) == (0, 0))
ok("everybody of their size, by the three weeks before", [v[x]["n"] for x in ("everybody", "gained_before", "lost_before", "best_100_before", "worst_100_before")]
   == [3, 1, 2, 1, 2] and (v["everybody"]["gained"], v["everybody"]["lost"], v["worst_100_before"]["sum_usd"]) == (1, 1, -20000))
many = E.told_by_venue([["", 2e5 + i, 0.0, 0.0, float(i), 0.0, float(2 * i - 125), 4e5, 0.0, 0.0] for i in range(250)], {"W": [], "L": []}, {"W": [], "L": []})
ok("the hundred best and worst of the three weeks before", (many["best_100_before"]["sum_usd"], many["worst_100_before"]["sum_usd"], many["best_100_before"]["n"],
   many["gained_before"]["n"], many["lost_before"]["n"]) == (19950, 4950, 100, 124, 125))
moments = [W0 + 15_000, W0 + HOUR + 15_000, W0 + 3 * HOUR + 15_000]
price = {m: {"AAA": [a], "BBB": [b]} for m, a, b in zip(moments, ("100", "110", "99"), ("50", "50", "60"))}
paid = {"AAA": {W0: 9.0, W0 + HOUR: 0.01, W0 + 2 * HOUR: 0.02, W0 + 3 * HOUR: 0.03}, "BBB": {}}
trader = [[1.0, {"AAA": [2.0, 200.0]}, 0.0], [1.0, {"AAA": [-1.0, 110.0], "BBB": [4.0, 200.0]}, 5.0], [1.0, {}, 0.0]]
sitter = [1.0, {"AAA": [-1.0, 100.0]}, 0.0]
seen = [{"at": m, "end": m + 1, "W": [trader[i]], "L": [None if i == 1 else sitter, sitter]} for i, m in enumerate(moments)]
walked = E.walk(seen, price, paid)
x = walked["W"][0]
ok("our count: the market, the choice of coins, the funding", near(x["market"], 10 + 4.5, 1e-9) and near(x["choice"], 10 + 46.5, 1e-9) and near(x["paid"], -2 + 5.5, 1e-9))
ok("together they are the change in price times the size, less funding", near(E.whole(x), 2 * 10 - 2 + 11 + 40 + 5.5, 1e-9))
ok("the first positions unchanged", near(x["held"], 2 * (99 - 100) - 200 * 0.01 - 220 * 0.05, 1e-9))
hole, still = walked["L"]
ok("a hole counts nothing; who never trades adds nothing", near(E.whole(hole), -10 + 1, 1e-9) and near(E.whole(still), still["held"], 1e-9) and near(still["held"], 1 + 1 + 5.5, 1e-9))
u = E.told_by_us(walked)
ok("our count, told", (u["W"]["gained"], u["L"]["gained"], u["L"]["lost"], u["W"]["trading_above_zero"], u["L"]["trading_below_zero"], u["L"]["trading_above_zero"]) == (1, 1, 1, 1, 1, 0))
ok("no first reading of the week, no count", raises(lambda: E.walk(seen[1:], price, paid), SystemExit))
ok("do the two counts agree", E.agree([["W0", 0, 0, 0, 5.0], ["L0", 0, 0, 0, 5.0], ["L1", 0, 0, 0, 0.0], ["", 0, 0, 0, 5.0]], walked) == [1, 2])
ok("nothing is told before the week is over", raises(lambda: E.tell(W1 - 1), SystemExit))


class Board:
    """A door whose leaderboard gives these answers, the last one for ever."""

    def __init__(self, *answers):
        self.answers, self.asked, self.clock = list(answers), [], Clock()

    def now(self):
        return E.ASK_MS - 2 * HOUR + int(self.clock.t * 1000)

    def board(self):
        self.asked.append(self.now())
        a = self.answers.pop(0) if len(self.answers) > 1 else self.answers[0]
        if isinstance(a, Exception):
            raise a
        return a


with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()):
    kept_build, P.BUILD = P.BUILD, Path(tmp)
    P.save("groups.json", teams)
    d = Board(RuntimeError("no answer"), file)
    ok("the last read: not before 23:57, once more after a lost connection, kept without an address", E.wait(d, d.now, d.clock.sleep) and len(d.asked) == 2
       and E.ASK_MS <= d.asked[0] < E.ASK_MS + 60_000 and P.load("board_end.json")["rows"] == 7 and "fell" not in (P.BUILD / "board_end.csv").read_text(encoding="ascii")
       and not (P.BUILD / "board_end_raw.json").exists())
    d = Board({"leaderboardRows": [{"ethAddress": "a"}]})
    ok("a file that cannot be read as thought is kept as it came: there is no third read", raises(lambda: E.wait(d, d.now, d.clock.sleep), KeyError)
       and (P.BUILD / "board_end_raw.json").exists())
    d = Board(RuntimeError("no answer"))
    ok("the last read: given up at 00:20", not E.wait(d, d.now, d.clock.sleep) and len(d.asked) > 10 and max(d.asked) < E.STOP_MS)
    d = Board(C.NotAllowed("twice already"))
    ok("the last read: never a third", not E.wait(d, d.now, d.clock.sleep) and len(d.asked) == 1)
    P.BUILD = kept_build
got = E.apart(book, [(W0, "ETH", 1, 4), (W0 + 2 * HOUR, "ETH", 1, 4), (W0 + 4 * HOUR, "ETH", 1, 4), (W0 + 4 * HOUR, "AAA", 1, 4)])
want = [book.trade("ETH", 1, W0, 4)["net"], (book.trade("ETH", 1, W0 + 4 * HOUR, 4)["net"] + book.trade("AAA", 1, W0 + 4 * HOUR, 4)["net"]) / 2]
ok("cases that do not overlap", got["n"] == 2 and near(got["mean"], sum(want) / 2))

print(f"{done} of {done} checks hold")
