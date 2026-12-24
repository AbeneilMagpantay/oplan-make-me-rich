"""KP-044, the market watch: what is read, when, and where it is kept. NOT kernel code.

    python -I studies/kp044/w_pull.py start      once: the thirty coins, the two groups of traders (fixed for the week)
    python -I studies/kp044/w_pull.py bars       hourly bars and funding since the last stored hour (fills any gap)
    python -I studies/kp044/w_pull.py funding    once: funding from 2026-11-25 to the first stored row
    python -I studies/kp044/w_pull.py snap       one reading now: open interest and funding, the groups' positions
    python -I studies/kp044/w_pull.py loop       a reading at the start of every hour until the week ends, then stops

Raw rows stay under _build/kp044 (git-ignored): coins.json, groups.json (addresses; never copied anywhere else),
bars/<COIN>.csv, funding/<COIN>.csv, ctx.jsonl, pos.jsonl. The repository gets counts and sums only
(studies/kp044/start_facts.json and the sheets).
"""
from __future__ import annotations

import concurrent.futures as cf
import csv
import hashlib
import json
import math
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import w_client as C  # noqa: E402

BUILD, HOUR = C.BUILD, C.HOUR_MS
BARS, FUND = BUILD / "bars", BUILD / "funding"
WATCH = C.ROOT / "notes" / "watch"
FUND0_MS = C.ms(2026, 12, 17)            # funding is needed from the first sheet's days on
N_COINS, N_GROUP = 30, 100
# pegged to a currency or a metal (rule 3); names of this kind that a perpetuals board may carry
PEGGED = {"PAXG", "XAUT", "XAU", "XAG", "GOLD", "SILVER", "USDC", "USDT", "USDE", "USDS", "USDH", "DAI", "FDUSD", "EUR", "EURC",
          "GBP", "JPY", "STBL", "TUSD", "USD1", "PYUSD"}
MIN_EQUITY, MIN_TURN, MAX_TURN = 100_000.0, 1.0, 60.0


def now_ms():
    return int(time.time() * 1000)


def load(name):
    return json.loads((BUILD / name).read_text(encoding="ascii"))


def save(name, obj):
    p = BUILD / name
    tmp = p.with_suffix(p.suffix + ".tmp")
    tmp.write_text(json.dumps(obj, sort_keys=True), encoding="ascii")
    tmp.replace(p)


def append(name, obj):
    with open(BUILD / name, "a", encoding="ascii", newline="\n") as f:
        f.write(json.dumps(obj, sort_keys=True, separators=(",", ":")) + "\n")


# ---- the choice of coins and traders (pure functions; tested) ------------------------------------------------------
def choose_coins(meta, ctxs, n=N_COINS):
    """BTC, ETH and the others with the largest volume of the day; none delisted, none pegged."""
    rows = []
    for u, c in zip(meta["universe"], ctxs, strict=True):
        if u.get("isDelisted") or u["name"].upper() in PEGGED:
            continue
        rows.append((float(c["dayNtlVlm"]), u["name"]))
    rows.sort(key=lambda r: (-r[0], r[1]))
    rest = [name for _, name in rows if name not in ("BTC", "ETH")]
    return ["BTC", "ETH"] + rest[: n - 2]


def choose_groups(board, n=N_GROUP):
    """Rule 4. Returns (winners, losers, counts); each member = (address, equity, month profit, month volume)."""
    ok, seen = [], 0
    for r in board["leaderboardRows"]:
        seen += 1
        perf = dict(r["windowPerformances"])
        equity = float(r["accountValue"])
        if equity < MIN_EQUITY:
            continue
        month, whole = perf["month"], perf["allTime"]
        volume, profit = float(month["vlm"]), float(month["pnl"])
        if not MIN_TURN <= volume / equity <= MAX_TURN:
            continue
        ok.append((r["ethAddress"], equity, profit, volume, float(whole["pnl"])))
    win = sorted((r for r in ok if r[2] > 0 and r[4] > 0), key=lambda r: (-r[2], r[0]))[:n]
    lose = sorted((r for r in ok if r[2] < 0), key=lambda r: (r[2], r[0]))[:n]
    counts = {"rows": seen, "pass_size_and_turnover": len(ok), "winners": len(win), "losers": len(lose)}
    return [r[:4] for r in win], [r[:4] for r in lose], counts


def start(door):
    if (BUILD / "coins.json").exists():
        sys.exit("the start was made already; the lists are fixed for the week")
    at = now_ms()
    meta, ctxs = door.info({"type": "metaAndAssetCtxs"}, 20, "ctx")
    coins = choose_coins(meta, ctxs)
    win, lose, counts = choose_groups(door.board())
    both = {w[0] for w in win} & {r[0] for r in lose}
    assert not both
    vol = {u["name"]: float(c["dayNtlVlm"]) for u, c in zip(meta["universe"], ctxs, strict=True)}

    def facts(group):
        eq, pn = sorted(r[1] for r in group), sorted(r[2] for r in group)
        return {"n": len(group), "equity_sum": round(sum(eq)), "equity_median": round(eq[len(eq) // 2]),
                "month_profit_smallest": round(pn[0]), "month_profit_median": round(pn[len(pn) // 2]),
                "month_profit_largest": round(pn[-1])}

    save("groups.json", {"at": at, "W": win, "L": lose})
    save("coins.json", {"at": at, "coins": coins})
    out = {"at": C.iso(at), "coins": coins, "day_volume_usd_of_the_smallest_coin": round(vol[coins[-1]]),
           "board_perps": len(meta["universe"]), "leaderboard": counts, "winners": facts(win), "losers": facts(lose),
           "filter": {"min_equity_usd": MIN_EQUITY, "month_volume_over_equity": [MIN_TURN, MAX_TURN]}}
    (HERE / "start_facts.json").write_text(json.dumps(out, indent=1) + "\n", encoding="ascii", newline="\n")
    print(json.dumps(out, indent=1))


# ---- hourly bars and funding ------------------------------------------------------------------------------------
def read_rows(path):
    if not path.exists():
        return {}
    with open(path, encoding="ascii", newline="") as f:
        return {int(r[0]): r[1:] for r in csv.reader(f)}


def write_rows(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    with open(tmp, "w", encoding="ascii", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        for t in sorted(rows):
            w.writerow([t, *rows[t]])
    tmp.replace(path)


def merge(old, new, what, key):
    """Stored rows are never changed; a row that comes back different is written to restated.jsonl and kept as first
    seen. Returns the number of new rows."""
    fresh = 0
    for t, r in new.items():
        if t not in old:
            old[t] = r
            fresh += 1
        elif [float(x) for x in old[t]] != [float(x) for x in r]:
            append("restated.jsonl", {"at": now_ms(), "what": what, "key": key, "t": t, "first": old[t], "now": r})
    return fresh


def pull_bars(door, coin, now):
    path = BARS / f"{coin}.csv"
    rows = read_rows(path)
    begin = max(C.FIRST_MS, (max(rows) - 24 * HOUR) if rows else C.FIRST_MS)
    end = min(now, C.WEEK1_MS)
    n = (end - begin) // HOUR + 1
    got = door.info({"type": "candleSnapshot", "req": {"coin": coin, "interval": "1h", "startTime": begin, "endTime": end}},
                    20 + math.ceil(n / 60), f"bars {coin}")
    new = {}
    for c in got:
        if c["t"] < C.FIRST_MS or c["t"] >= C.WEEK1_MS or c["T"] >= now:      # only closed hours of the watch's days
            continue
        assert c["t"] % HOUR == 0, (coin, c["t"])
        new[c["t"]] = [c["o"], c["h"], c["l"], c["c"], c["v"], str(c["n"])]
    fresh = merge(rows, new, "bar", coin)
    write_rows(path, rows)
    return coin, fresh, len(rows)


def pull_funding(door, coin, now):
    path = FUND / f"{coin}.csv"
    rows = read_rows(path)
    begin = max(FUND0_MS, (max(rows) - 3 * HOUR) if rows else FUND0_MS)
    end = min(now, C.WEEK1_MS)
    n = (end - begin) // HOUR + 1
    got = door.info({"type": "fundingHistory", "coin": coin, "startTime": begin, "endTime": end},
                    20 + math.ceil(n / 20), f"funding {coin}")
    new = {int(round(r["time"] / HOUR)) * HOUR: [r["fundingRate"], r["premium"]] for r in got}
    fresh = merge(rows, new, "funding", coin)
    write_rows(path, rows)
    return coin, fresh, len(rows)


def old_funding(door):
    """The funding of the days before the first sheet's, for counts on days before a pattern was written."""
    for coin in load("coins.json")["coins"]:
        path = FUND / f"{coin}.csv"
        rows = read_rows(path)
        a, end, fresh = C.FIRST_MS, min(rows) - HOUR, 0
        while a <= end:
            b = min(a + 479 * HOUR, end)
            got = door.info({"type": "fundingHistory", "coin": coin, "startTime": a, "endTime": b + HOUR // 2},
                            20 + math.ceil(((b - a) // HOUR + 1) / 20), f"funding {coin}")
            fresh += merge(rows, {int(round(r["time"] / HOUR)) * HOUR: [r["fundingRate"], r["premium"]] for r in got}, "funding", coin)
            a = b + HOUR
        write_rows(path, rows)
        print(f"{C.iso()} {coin}: +{fresh}, {len(rows)} in all", flush=True)


def bars(door, quiet=False):
    coins, now = load("coins.json")["coins"], now_ms()
    with cf.ThreadPoolExecutor(4) as ex:
        jobs = [ex.submit(f, door, c, now) for c in coins for f in (pull_bars, pull_funding)]
        done = [j.result() for j in jobs]
    b, f = done[0::2], done[1::2]
    if not quiet:
        print(f"{C.iso()} bars: +{sum(x[1] for x in b)} rows, {min(x[2] for x in b)} to {max(x[2] for x in b)} a coin; "
              f"funding: +{sum(x[1] for x in f)}, {min(x[2] for x in f)} to {max(x[2] for x in f)} a coin")


# ---- one reading of open interest and positions ------------------------------------------------------------------
def slim(state, coins):
    """[equity, {coin: [size, value]}, value in coins off the list]. Sizes are signed; value is in USD, always >= 0."""
    pos, other = {}, 0.0
    for a in state.get("assetPositions", []):
        p = a["position"]
        size, value = float(p["szi"]), abs(float(p["positionValue"]))
        if size == 0:
            continue
        if p["coin"] in coins:
            pos[p["coin"]] = [size, round(value, 2)]
        else:
            other += math.copysign(value, size)
    return [round(float(state["marginSummary"]["accountValue"]), 2), pos, round(other, 2)]


def snap(door, quiet=False):
    coins = load("coins.json")["coins"]
    groups = load("groups.json")
    known, at = set(coins), now_ms()
    meta, ctxs = door.info({"type": "metaAndAssetCtxs"}, 20, "ctx")
    ctx = {u["name"]: [c["markPx"], c["openInterest"], c["funding"], c["premium"], c["dayNtlVlm"], c["oraclePx"]]
           for u, c in zip(meta["universe"], ctxs, strict=True) if u["name"] in known}
    append("ctx.jsonl", {"at": at, "ctx": ctx})

    bad = []

    def one(g, i, address):
        if len(bad) > 20:                       # the connection is gone: no use in asking the rest one by one
            return g, i, {"error": "skipped"}
        try:
            return g, i, slim(door.info({"type": "clearinghouseState", "user": address}, 2, f"positions {g}{i:03d}"), known)
        except C.Refused:
            raise
        except (RuntimeError, KeyError, ValueError) as e:       # one account that cannot be read is a hole, not a stop
            bad.append(i)
            return g, i, {"error": type(e).__name__}

    with cf.ThreadPoolExecutor(6) as ex:
        jobs = [ex.submit(one, g, i, r[0]) for g in "WL" for i, r in enumerate(groups[g])]
        done = [j.result() for j in jobs]
    if len(bad) > 20:
        raise RuntimeError(f"{len(bad)} accounts could not be read; the reading is not kept")
    row = {"at": at, "end": now_ms(), "W": [None] * len(groups["W"]), "L": [None] * len(groups["L"])}
    holes = 0
    for g, i, s in done:
        holes += isinstance(s, dict)
        row[g][i] = None if isinstance(s, dict) else s
    append("pos.jsonl", row)
    if not quiet:
        print(f"{C.iso(at)} reading: {len(ctx)} coins, {len(done) - holes} accounts, {holes} holes, "
              f"{(row['end'] - at) / 1000:.0f} s")
    return ctx, holes


# ---- the loop ---------------------------------------------------------------------------------------------------
def register_turns():
    """The time a turn file of the second assistant was finished: its last-modified time and hash when first seen."""
    book = BUILD / "filed.jsonl"
    seen = {json.loads(x)["file"] for x in book.read_text(encoding="ascii").splitlines()} if book.exists() else set()
    for p in sorted(WATCH.glob("gemini_*.md")):
        if p.name in seen:
            continue
        b = p.read_bytes()
        if not b.rstrip().endswith(b"END OF TURN"):
            continue
        keep = BUILD / "first_seen"
        keep.mkdir(exist_ok=True)
        (keep / p.name).write_bytes(b)
        append("filed.jsonl", {"file": p.name, "mtime": int(p.stat().st_mtime * 1000), "seen": now_ms(),
                               "sha256": hashlib.sha256(b).hexdigest()})


def usual_hour():
    out = {}
    for coin in load("coins.json")["coins"]:
        rows = read_rows(BARS / f"{coin}.csv")
        c = [float(rows[t][3]) for t in sorted(rows)][-721:]
        r = [math.log(b / a) for a, b in zip(c, c[1:])]
        if len(r) >= 200:
            m = sum(r) / len(r)
            out[coin] = math.sqrt(sum((x - m) ** 2 for x in r) / (len(r) - 1))
    return out


def alarm(before, ctx, usual):
    """Rule 5: BTC, or five of the coins, moved four of their usual hours between two readings an hour apart."""
    big = {}
    for coin, now in ctx.items():
        if coin in before and coin in usual:
            x = math.log(float(now[0]) / float(before[coin][0])) / usual[coin]
            if abs(x) >= 4:
                big[coin] = round(x, 1)
    return big if ("BTC" in big or len(big) >= 5) else {}


def loop(door):
    last_ctx, last_at, usual, usual_day = None, 0, usual_hour(), now_ms() // (24 * HOUR)
    print(f"{C.iso()} loop started; ends by itself after {C.iso(C.WEEK1_MS)}", flush=True)
    while True:
        now = now_ms()
        due = (now // HOUR) * HOUR
        if due > last_at // HOUR * HOUR or last_at == 0:
            try:
                at = now_ms()
                ctx, holes = snap(door, quiet=True)
                if last_ctx is not None and 0.8 * HOUR <= at - last_at <= 1.2 * HOUR:
                    big = alarm(last_ctx, ctx, usual)
                    if big:
                        append("alarms.jsonl", {"at": at, "moves_in_usual_hours": big})
                last_ctx, last_at = ctx, at
                save("loop_state.json", {"last_ok": at, "holes": holes})
                if usual_day != at // (24 * HOUR):              # after the reading of 00:00, so that it is not late
                    bars(door, quiet=True)
                    usual, usual_day = usual_hour(), at // (24 * HOUR)
            except C.Refused as e:
                print(f"{C.iso()} STOPPED: {e}", flush=True)
                return 3
            except Exception as e:  # noqa: BLE001  the next try is in five minutes; the gap is visible in the rows
                append("loop_errors.jsonl", {"at": now_ms(), "error": f"{type(e).__name__}: {str(e)[:200]}"})
                time.sleep(300)
                continue
        if now >= C.WEEK1_MS:
            bars(door, quiet=True)
            print(f"{C.iso()} the week is over; the loop ends", flush=True)
            return 0
        nxt = (now_ms() // HOUR + 1) * HOUR + 15_000
        while now_ms() < nxt:                                   # short sleeps: a laptop that slept wakes up on time
            register_turns()
            time.sleep(min(60, max(1, (nxt - now_ms()) / 1000)))


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else ""
    budget = int(sys.argv[2]) if len(sys.argv) > 2 else 300
    if budget > 600:
        sys.exit("more than 600 a minute is outside rule 1")
    d = C.Door(budget)
    if what == "start":
        start(d)
    elif what == "bars":
        bars(d)
    elif what == "funding":
        old_funding(d)
    elif what == "snap":
        snap(d)
    elif what == "loop":
        sys.exit(loop(d))
    else:
        sys.exit(__doc__)
