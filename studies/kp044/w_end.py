"""KP-044, the market watch: how last month's winners and losers did in the week (addendum 8). NOT kernel code.

    python -I studies/kp044/w_end.py wait     waits for 2026-12-31 23:57 UTC and reads the leaderboard file for the second and last
                                              time (rule 1); keeps numbers without any address; gives up at 00:20
    python -I studies/kp044/w_end.py tell     the counts; refuses until the week is over

A description of one week, no pattern and no claim: accounts that lean the same way are one case, not two hundred. The
repository gets counts and sums only (end_facts.json).
"""
from __future__ import annotations

import csv
import json
import math
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import w_calls as K  # noqa: E402
import w_client as C  # noqa: E402
import w_patterns as T  # noqa: E402
import w_pull as P  # noqa: E402

HOUR = C.HOUR_MS
ASK_MS, STOP_MS = C.WEEK1_MS - 3 * 60_000, C.WEEK1_MS + 20 * 60_000
WINDOWS = ("day", "week", "month", "allTime")
N = 100


# ---- the venue's own count of each account's profit ---------------------------------------------------------------
def slim(board, groups):
    """One row for each account that belongs to a group or passes the size and turnover of rule 4 as it stood before the week:
    [group and place or "", equity, profit and volume of the day, the week, the month and all time]. No address."""
    place = {r[0].lower(): f"{g}{i}" for g in "WL" for i, r in enumerate(groups[g])}
    out = []
    for r in board["leaderboardRows"]:
        perf, equity, who = dict(r["windowPerformances"]), float(r["accountValue"]), place.get(r["ethAddress"].lower(), "")
        nums = [float(perf[w][k]) for w in WINDOWS for k in ("pnl", "vlm")]
        before = equity - nums[2]                               # its money a week ago if nothing was paid in or out
        if who or (before >= P.MIN_EQUITY and P.MIN_TURN <= nums[5] / before <= P.MAX_TURN):
            out.append([who, equity, *nums])
    return out


def wait(door, now=P.now_ms, sleep=time.sleep):
    """True when the file was read and kept. Before 23:57 UTC nothing is asked; after 00:20 nothing any more."""
    while now() < ASK_MS:
        sleep(min(60, max(1, (ASK_MS - now()) / 1000)))
    while now() < STOP_MS:
        try:
            at, board = now(), door.board()
        except (C.NotAllowed, C.Refused) as e:                  # read twice already, or the source said no: never asked again
            print(f"{C.iso()} STOPPED: {e}", flush=True)
            return False
        except (RuntimeError, ValueError) as e:
            print(f"{C.iso()} no answer ({str(e)[:80]}); the next try is in a minute", flush=True)
            sleep(60)
            continue
        P.save("board_end_raw.json", board)                     # there is no third read: kept until its numbers are out
        rows = slim(board, P.load("groups.json"))
        with open(P.BUILD / "board_end.csv", "w", encoding="ascii", newline="") as f:
            csv.writer(f, lineterminator="\n").writerows(rows)
        P.save("board_end.json", {"at": at, "rows": len(board["leaderboardRows"]), "kept": len(rows)})
        (P.BUILD / "board_end_raw.json").unlink()               # it holds addresses
        print(f"{C.iso(at)} the leaderboard was read the second time: {len(board['leaderboardRows'])} rows, {len(rows)} kept", flush=True)
        return True
    print(f"{C.iso()} gave up: no answer until {C.iso(STOP_MS)}", flush=True)
    return False


def middle(xs):
    xs = sorted(xs)
    n = len(xs)
    return None if not n else xs[n // 2] if n % 2 else (xs[n // 2 - 1] + xs[n // 2]) / 2


def record(pairs):
    """pairs of (week's profit in USD, money before the week)."""
    return {"n": len(pairs), "gained": sum(p > 0 for p, _ in pairs), "lost": sum(p < 0 for p, _ in pairs),
            "sum_usd": round(sum(p for p, _ in pairs)), "middle_share": middle([p / m for p, m in pairs if m > 0])}


def side_of(member):
    """1 net long, -1 net short, 0 flat or not read: all its perpetuals, those off the list by their net."""
    if member is None:
        return 0
    net = sum(math.copysign(v[1], v[0]) for v in member[1].values()) + member[2]
    return (net > 0) - (net < 0)


def told_by_venue(rows, groups, first):
    """The week's profit as the venue counts it: the two groups, each also by the side it stood on when the week began, and
    everybody else of their size: all, and by the profit of the three weeks before (the month's less the week's)."""
    out = {}
    mine = {r[0]: r for r in rows if r[0]}
    for g in "WL":
        got = [(i, mine[f"{g}{i}"]) for i in range(len(groups[g])) if f"{g}{i}" in mine]
        pair = {i: (r[4], groups[g][i][1]) for i, r in got}
        out[g] = {**record(list(pair.values())), "not_on_the_file": len(groups[g]) - len(got)}
        for side, word in ((1, "long"), (-1, "short"), (0, "flat")):
            out[g][word] = record([p for i, p in pair.items() if side_of(first[g][i]) == side])
    crowd = []
    for r in rows:
        before = r[1] - r[4]
        if before >= P.MIN_EQUITY and P.MIN_TURN <= r[7] / before <= P.MAX_TURN:
            crowd.append((r[6] - r[4], r[4], before))           # three weeks before, the week, money before the week
    crowd.sort()
    out["everybody"] = record([c[1:] for c in crowd])
    out["gained_before"] = record([c[1:] for c in crowd if c[0] > 0])
    out["lost_before"] = record([c[1:] for c in crowd if c[0] < 0])
    out["best_100_before"] = record([c[1:] for c in crowd if c[0] > 0][-N:])
    out["worst_100_before"] = record([c[1:] for c in crowd if c[0] < 0][:N])
    return out


# ---- our own count, from what they held at every reading ------------------------------------------------------------
def walk(rows, marks, funding, start=C.WEEK0_MS, end=C.WEEK1_MS):
    """For each account the result of its positions in the thirty coins, held from one hour's reading to the next, in USD:
    market   its net position times the average move of the thirty coins
    choice   what its coins did beyond that average
    paid     the funding of the hours closed in between (above zero: received)
    held     what the first reading's positions would have brought unchanged, funding included
    Fees, and trades undone inside an hour, are not seen. A step in which it could not be read counts nothing."""
    first = T.by_the_hour(rows)
    hours = [h for h in sorted(first) if start <= h <= end]
    if hours[:1] != [start]:
        raise SystemExit("the first reading of the week is not there")
    out = {g: [{"market": 0.0, "choice": 0.0, "paid": 0.0, "held": 0.0} for _ in first[start][g]] for g in "WL"}
    for h0, h1 in zip(hours, hours[1:]):
        a, b = first[h0], first[h1]
        m0, m1 = marks[a["at"]], marks[b["at"]]
        move = {c: float(m1[c][0]) / float(m0[c][0]) - 1 for c in m0 if c in m1}
        mean = sum(move.values()) / len(move)
        rate = {c: sum(r for t, r in funding[c].items() if a["at"] < t <= b["at"]) for c in move}
        for g in "WL":
            for x, now, then in zip(out[g], a[g], first[start][g], strict=True):
                if now is not None:
                    for c, (size, _) in now[1].items():
                        usd = size * float(m0[c][0])
                        x["market"] += usd * mean
                        x["choice"] += usd * (move[c] - mean)
                        x["paid"] -= usd * rate[c]
                if then is not None:
                    for c, (size, _) in then[1].items():
                        x["held"] += size * float(m0[c][0]) * (move[c] - rate[c])
    return out


def whole(x):
    return x["market"] + x["choice"] + x["paid"]


def told_by_us(walked):
    out = {}
    for g, xs in walked.items():
        total = [whole(x) for x in xs]
        own = [t - x["held"] for t, x in zip(total, xs)]
        out[g] = {"n": len(xs), "gained": sum(t > 0 for t in total), "lost": sum(t < 0 for t in total), "sum_usd": round(sum(total)),
                  **{f"{k}_usd": round(sum(x[k] for x in xs)) for k in ("market", "choice", "paid", "held")},
                  "choice_above_zero": sum(x["choice"] > 0 for x in xs), "choice_below_zero": sum(x["choice"] < 0 for x in xs),
                  "trading_usd": round(sum(own)), "trading_above_zero": sum(t > 0.5 for t in own), "trading_below_zero": sum(t < -0.5 for t in own)}
    return out


# ---- the second count of a pattern that passes rule 8 (addendum 3) -----------------------------------------------------
def apart(book, events):
    """Its closed cases that do not overlap: in order of time, the next one starts when the last one has ended."""
    hold = {math.ceil(e[0] / HOUR) * HOUR: e[3] for e in events}
    nets, free = [], 0
    for entry, net, _ in T.cases(book, events):
        if entry >= free:
            nets.append(net)
            free = entry + hold[entry] * HOUR
    return K.summary(nets)


def agree(rows, walked):
    """(accounts whose week has the same sign in both counts, accounts that both counts tell of): do they speak of the same thing?"""
    both = [(r[4], whole(walked[r[0][0]][int(r[0][1:])])) for r in rows if r[0]]
    both = [(a, b) for a, b in both if a and b]
    return [sum((a > 0) == (b > 0) for a, b in both), len(both)]


def tell(now):
    if now < C.WEEK1_MS:
        raise SystemExit("the week is not over: nothing is counted yet")
    groups, rows, book = P.load("groups.json"), T.readings(), K.Book.stored()
    hours = T.by_the_hour(rows)
    walked = walk(rows, {r["at"]: r["ctx"] for r in book.ctx}, book.funding)
    out = {"made": C.iso(now), "last_reading": C.iso(hours[max(h for h in hours if h <= C.WEEK1_MS)]["at"]),
           "from_what_they_held": told_by_us(walked)}
    path = P.BUILD / "board_end.csv"
    if path.exists():
        with open(path, encoding="ascii", newline="") as f:
            board = [[r[0], *map(float, r[1:])] for r in csv.reader(f)]
        kept = P.load("board_end.json")
        out["from_the_venue"] = {"read": C.iso(kept["at"]), "rows": kept["rows"], **told_by_venue(board, groups, hours[C.WEEK0_MS])}
        out["same_sign_in_both_counts"] = agree(board, walked)
    passed = [p for p, n in zip(T.PATTERNS, T.count(book, rows), strict=True) if n["after"].get("shows_something")]
    out["patterns_that_pass_rule_8_without_overlap"] = {
        p[0]: apart(book, [e for e in p[5](book, rows, C.FIRST_MS) if e[0] >= max(p[4], C.WEEK0_MS)]) for p in passed}
    return out


if __name__ == "__main__":
    if sys.argv[1:] == ["wait"]:
        sys.exit(0 if wait(C.Door(300)) else 1)
    elif sys.argv[1:] == ["tell"]:
        text = json.dumps(tell(P.now_ms()), indent=1) + "\n"
        (HERE / "end_facts.json").write_text(text, encoding="ascii", newline="\n")
        print(text)
    else:
        sys.exit(__doc__)
