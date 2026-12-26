"""KP-044, the market watch: the daily sheet (rule 5). NOT kernel code.

    python -I studies/kp044/w_sheet.py <k> [news file] [--show]

k = 0: the 168 hours before the last closed hour. k = 1..7: the UTC day 2026-12-24 + k. Writes notes/watch/sheet_<k>.md
(refuses to overwrite); --show prints and writes nothing. The coordinator's calls of a turn stay out of the sheet while
that turn is still sealed. Counts and sums only: no address of a trader.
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
import w_patterns as T  # noqa: E402
import w_pull as P  # noqa: E402

HOUR, DAY = C.HOUR_MS, 24 * C.HOUR_MS
BIG = 4.0


def pct(x, digits=1):
    return "-" if x is None or math.isnan(x) else f"{100 * x:+.{digits}f}%"


def num(x, digits=1, plus=True):
    return "-" if x is None or math.isnan(x) else f"{x:{'+' if plus else ''}.{digits}f}"


def when(t, day=True):
    return C.iso(t)[5:16].replace("T", " ") if day else C.iso(t)[11:16]


def move(book, coin, t, hours, last):
    """Open to open over the hours after t; None while they are not closed."""
    if t + hours * HOUR > last:
        return None
    a, b = book.price(coin, t), book.price(coin, t + hours * HOUR)
    return None if a is None or b is None else b / a - 1


def mean(xs):
    xs = [x for x in xs if x is not None and not math.isnan(x)]
    return sum(xs) / len(xs) if xs else None


def median(xs):
    xs = sorted(x for x in xs if x is not None and not math.isnan(x))
    n = len(xs)
    return None if not n else xs[n // 2] if n % 2 else (xs[n // 2 - 1] + xs[n // 2]) / 2


def coin_facts(book, coin, t0, t1, ctx):
    b = book.bars[coin]
    span = [b[t] for t in range(t0, t1, HOUR) if t in b]
    hours = (t1 - t0) // HOUR
    if not span:
        return None
    u = K.usual_hour(b, t0)
    mv = span[-1][3] / span[0][0] - 1
    before = [K.usd(b[t]) for t in range(t0 - 720 * HOUR, t0, HOUR) if t in b]
    norm = sum(before) / len(before) * hours if before else float("nan")
    steps = [(math.log(b[t][3] / b[t][0]), t) for t in range(t0, t1, HOUR) if t in b]
    big = max(steps, key=lambda x: abs(x[0]))
    inside = [r["ctx"][coin] for r in ctx if t0 <= r["at"] <= t1 + HOUR // 2 and coin in r["ctx"]]
    oi = float(inside[-1][1]) / float(inside[0][1]) - 1 if len(inside) > 1 and float(inside[0][1]) > 0 else None
    rates = [book.funding[coin][t] for t in range(t0 + HOUR, t1 + HOUR, HOUR) if t in book.funding[coin]]
    month = [b[t] for t in range(t1 - 720 * HOUR, t1, HOUR) if t in b]
    return {"coin": coin, "month": month[-1][3] / month[0][0] - 1, "month_hours": len(month), "bars": len(span), "move": mv, "units": math.log(1 + mv) / (u * math.sqrt(hours)),
            "range": max(x[1] for x in span) / min(x[2] for x in span) - 1, "volume": sum(K.usd(x) for x in span) / norm,
            "oi": oi, "funding": sum(rates) if rates else None, "usual_hour": u, "usual_day": u * math.sqrt(24),
            "big": math.exp(big[0]) - 1, "big_units": big[0] / u, "big_at": big[1]}


def group_money(row, g):
    """(USD long, USD short, accounts net long, accounts net short) of a group. Positions off the list enter by their net.
    The interface gives only the perpetuals part of an account's money, so nothing is told as a share of it."""
    up = down = 0.0
    heads = [0, 0]
    for m in row[g]:
        if m is None:
            continue
        signed = [math.copysign(v[1], v[0]) for v in m[1].values()] + [m[2]]
        up += sum(x for x in signed if x > 0)
        down -= sum(x for x in signed if x < 0)
        net = sum(signed)
        heads[0] += net > 0
        heads[1] += net < 0
    return up, down, heads[0], heads[1]


def reading_at(rows, t, slack=HOUR):
    """The first reading at or after t, within the slack; else the last one before t within the slack."""
    late = [r for r in rows if t <= r["at"] < t + slack]
    early = [r for r in rows if t - slack <= r["at"] < t]
    return late[0] if late else early[-1] if early else None


def table(head, rows):
    return ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(r) + " |" for r in rows]


def build(k, book, ctx, pos, now, news="", hide=()):
    coins = list(book.bars)
    last = max(max(b) for b in book.bars.values()) + HOUR          # everything before this is closed
    if k == 0:
        t1, t0 = last, last - 168 * HOUR
        title = f"the seven days before the start: {when(t0)} to {when(t1)} UTC"
    else:
        t0 = C.ms(2026, 12, 24) + k * DAY
        t1 = t0 + DAY
        title = f"{C.iso(t0)[:10]} (UTC)"
        if last < t1:
            raise SystemExit(f"the day of sheet {k} is not closed in the stored bars (they end {C.iso(last)})")
    f = {c: coin_facts(book, c, t0, t1, ctx) for c in coins}
    span = "week" if k == 0 else "day"
    others = [f[c] for c in coins if c not in ("BTC", "ETH") and f[c]]
    out = [f"# Sheet {k}: {title}", ""]
    inside = [r for r in pos if t0 <= r["at"] < t1]
    holes = sum(m is None for r in inside for g in "WL" for m in r[g])
    want = (t1 - t0) // HOUR
    short = [c for c in coins if not f[c] or f[c]["bars"] < want]
    out += [f"Made {C.iso(now)} from Hyperliquid's public interface (KP-044). Readings of open interest and positions inside: "
            f"{len(inside)}{'' if k == 0 else ' of 24'}; accounts that could not be read: {holes}; coins with missing hours: "
            f"{', '.join(short) if short else 'none'}.", ""]

    # 1
    out += [f"## 1. The {span} in short", ""]
    rows = [[c, pct(f[c]["move"]), num(f[c]["units"]), pct(f[c]["range"]), num(f[c]["volume"], 2, False), pct(f[c]["oi"]),
             pct(f[c]["funding"], 3)] for c in ("BTC", "ETH")]
    for word, f_ in (("average", mean), ("median", median)):
        rows.append([f"the {len(others)} others, {word}"] + [pct(f_([x["move"] for x in others])), num(f_([x["units"] for x in others])),
                    pct(f_([x["range"] for x in others])), num(f_([x["volume"] for x in others]), 2, False),
                    pct(f_([x["oi"] for x in others])), pct(f_([x["funding"] for x in others]), 3)])
    out += table(["", "move", f"in usual {span}s", "high to low", "volume, norm = 1", "open interest", f"funding of the {span}"], rows)
    ups = sum(x["move"] > 0 for x in f.values() if x)
    ranked = sorted((x for x in f.values() if x), key=lambda x: -x["move"])
    out += ["", f"Up: {ups} of {len(ranked)}. Best: " + ", ".join(f"{x['coin']} {pct(x['move'])}" for x in ranked[:3]) + ". Worst: "
            + ", ".join(f"{x['coin']} {pct(x['move'])}" for x in ranked[:-4:-1]) + ".", ""]
    if k == 0:
        days = []
        for t in range(t1 - 168 * HOUR, t1, DAY):
            m = {c: move(book, c, t, 24, last) for c in coins}
            days.append([f"{when(t)} to {when(t + DAY)}", pct(m["BTC"]), pct(m["ETH"]),
                         pct(mean([v for c, v in m.items() if c not in ("BTC", "ETH")])), f"{sum(v > 0 for v in m.values() if v is not None)} of {len(m)}"])
        out += table(["24 hours (UTC)", "BTC", "ETH", "the others, average", "coins up"], days) + [""]

    # 2
    out += ["## 2. The thirty coins", "",
            f"Usual hour: the standard deviation of the coin's hourly moves over the 30 days before this {span}"
            f"{' (here the 22 days since 2026-11-25, where the watch begins to read)' if k == 0 else ''}; usual day: that times "
            "the root of 24. Funding above zero: longs pay shorts. Heads: accounts of the group long / short.", ""]
    end = reading_at(pos, t1)
    rows = []
    for x in ranked:
        c = x["coin"]
        w, y = (T.heads(end["W"], c), T.heads(end["L"], c)) if end else (None, None)
        rows.append([c, pct(x["move"]), num(x["units"]), pct(x["month"]), pct(x["move"] - f["BTC"]["move"]), num(x["volume"], 2, False), pct(x["oi"]),
                     pct(x["funding"], 3), f"{pct(x['big'])} = {num(x['big_units'])} at {when(x['big_at'], k == 0)}",
                     pct(x["usual_hour"], 2).lstrip("+"), pct(x["usual_day"]).lstrip("+"),
                     f"{w[0]}/{w[1]}" if w else "-", f"{y[0]}/{y[1]}" if y else "-"])
    out += table(["coin", "move", f"usual {span}s", "30 days", "minus BTC", "volume", "open interest", "funding", "largest hour = usual hours at (UTC)",
                  "usual hour", "usual day", "winners", "losers"], rows) + [""]

    # 3
    big = []
    for c in coins:
        u = f[c]["usual_hour"] if f[c] else float("nan")
        for t in range(t0, t1, HOUR):
            if t in book.bars[c]:
                r = math.log(book.bars[c][t][3] / book.bars[c][t][0])
                if abs(r) >= BIG * u:
                    big.append((abs(r) / u, c, t, r, r / u))
    big.sort(reverse=True)
    out += [f"## 3. The big hours: a coin moved {BIG:.0f} of its usual hours or more ({len(big)} in all; the 15 largest)", ""]
    rows = [[when(t), c, pct(math.exp(r) - 1), num(z), pct(move(book, "BTC", t, 1, last)), pct(move(book, c, t + HOUR, 1, last)),
             pct(move(book, c, t + HOUR, 4, last)), pct(move(book, c, t + HOUR, 12, last))] for _, c, t, r, z in sorted(big[:15], key=lambda b: (b[2], b[1]))]
    out += (table(["hour (UTC)", "coin", "move", "usual hours", "BTC, same hour", "next hour", "next 4 h", "next 12 h"], rows) if rows else ["None."]) + [""]
    if big:
        nx = [(math.copysign(1, r), move(book, c, t + HOUR, 4, last), move(book, c, t + HOUR, 12, last)) for _, c, t, r, _ in big]
        four, twelve = [s * a for s, a, _ in nx if a is not None], [s * b for s, _, b in nx if b is not None]
        names = collections.Counter(b[1] for b in big).most_common(1)[0]
        if four:
            out += [f"Of these {len(big)} ({names[1]} in {names[0]}), before costs: 4 hours later the move had gone on {sum(a > 0 for a in four)} times and come back "
                    f"{sum(a < 0 for a in four)} times (median {pct(median(four), 2)} in its direction); 12 hours later "
                    + (f"{sum(a > 0 for a in twelve)} and {sum(a < 0 for a in twelve)} (median {pct(median(twelve), 2)})." if twelve else "is not known yet."), ""]
        else:
            out += ["What came after is not known yet.", ""]

    # 4
    bt = sorted(((abs(math.log(book.bars["BTC"][t][3] / book.bars["BTC"][t][0])), t) for t in range(t0, t1, HOUR) if t in book.bars["BTC"]), reverse=True)
    alts = [c for c in coins if c not in ("BTC", "ETH")]
    rows = []
    for _, t in sorted(bt[:5 if k == 0 else 3], key=lambda b: b[1]):
        rows.append([when(t), pct(move(book, "BTC", t, 1, last), 2), num(math.log(1 + move(book, "BTC", t, 1, last)) / f["BTC"]["usual_hour"]),
                     pct(mean([move(book, c, t, 1, last) for c in alts]), 2), pct(move(book, "BTC", t + HOUR, 4, last), 2),
                     pct(mean([move(book, c, t + HOUR, 1, last) for c in alts]), 2), pct(mean([move(book, c, t + HOUR, 4, last) for c in alts]), 2)])
    out += ["## 4. BTC's largest hours and the others", ""]
    out += table(["hour (UTC)", "BTC", "usual hours", "others, same hour", "BTC, next 4 h", "others, next hour", "others, next 4 h"], rows) + [""]

    # 5
    out += ["## 5. What the two groups hold", ""]
    begin = reading_at(pos, t0) if k else None
    if end is None:
        out += ["No reading.", ""]
    else:
        out += [f"Reading of {C.iso(end['at'])}. Winners: the 100 with the largest profit of the last month; losers: the 100 with the largest loss."]
        for g, name in (("W", "Winners"), ("L", "Losers")):
            up, down, hu, hd = group_money(end, g)
            line = f"- {name}: {up / 1e6:,.0f} million USD long, {down / 1e6:,.0f} million short ({100 * up / (up + down):.0f}% long); {hu} accounts net long, {hd} net short"
            if begin is not None:
                u0, d0, h0, h1 = group_money(begin, g)
                line += f". A day before: {100 * u0 / (u0 + d0):.0f}% long, {h0} and {h1}"
            out.append(line + ".")
        fell = sum(x["month"] < 0 for x in f.values() if x)
        out.append(f"- Read with care: over the last {f['BTC']['month_hours'] // 24} days BTC moved {pct(f['BTC']['month'])} and {fell} of {len(ranked)} coins fell. "
                   "Whoever was on the right side of that month is in the first list, so the lists may say no more than the month's direction.")
        rows = []
        for c in coins:
            d = T.difference(end, c)
            if d is not None:
                w, y = T.heads(end["W"], c), T.heads(end["L"], c)
                b = T.difference(begin, c) if begin is not None else None
                rows.append((abs(d), [c, f"{w[0]}/{w[1]}", f"{y[0]}/{y[1]}", num(d, 2), num(d - b, 2) if b is not None else "-", pct(f[c]["move"]) if f[c] else "-"]))
        rows.sort(key=lambda r: -r[0])
        out += ["", f"Coins held by at least ten of each group ({len(rows)}), the largest differences first. Lean: (long - short) / holders. Difference: "
                "winners' lean minus losers' lean.", ""]
        out += table(["coin", "winners long/short", "losers long/short", "difference", "change in a day", f"move of the {span}"], [r[1] for r in rows[:12]]) + [""]

    # 6
    out += ["## 6. The calls", ""]
    calls, problems = K.score_all(book, hide=hide)
    if not calls:
        out += ["None scored yet.", ""]
    else:
        rows = []
        for r in calls:
            x = r["result"]
            res = "too late" if r["late"] else "open" if x is None else pct(x["net"], 2)
            rows.append([{"gemini": "Gemini", "claude": "Claude"}[r["who"]], str(r["turn"]), r["coin"], "long" if r["side"] > 0 else "short", str(r["hours"]),
                         f"{100 * r['chance']:.0f}%", when(r["entry"]), res, r["why"].replace("|", "/")])
        out += table(["who", "turn", "coin", "side", "hours", "chance", "from (UTC)", "after costs", "why"], rows) + [""]
        for who, name in (("gemini", "Gemini"), ("claude", "Claude")):
            mine = [r for r in calls if r["who"] == who and r["result"]]
            nets = [r["result"]["net"] for r in mine]
            if nets:
                s = K.summary([x[1] for x in K.by_hour([(r["entry"], r["result"]["net"]) for r in mine])])
                hold = mean([r["result"]["hold"] for r in mine])
                out.append(f"- {name}: {len(nets)} closed, {sum(x > 0 for x in nets)} above zero ({mean([r['chance'] for r in mine]) * len(nets):.1f} expected by the "
                           f"chances given), average {pct(mean(nets), 2)} a call after costs, {10 * 100 * sum(nets):+.0f} USD in all with 1,000 USD in each; the same "
                           f"coins simply held long at the same hours: {pct(hold, 2)} before costs. As cases (calls that start in the same hour are one): {s['n']}"
                           + (f", average {pct(s['mean'], 2)}, one standard error {pct(s['se'], 2).lstrip('+')}" if s["n"] > 1 else "") + ". "
                           + ("It shows something by rule 8." if s["shows_something"] else "Not to be told from luck (rule 8)."))
        out.append("")
    if problems:
        out += ["Lines that could not be read as calls: " + "; ".join(f"{w} turn {t}: {b}" for w, t, b in problems) + ".", ""]

    # 7
    out += ["## 7. The patterns", "", "Events that start in the same hour are one case. Before: days before the pattern was written (they may have "
            "inspired it); for C3 and G3 only the hours since the first reading of the groups' positions (2026-12-24 11:44 UTC).", ""]
    rows = []
    for p in T.count(book, pos):
        def cell(s):
            return ("-" if s is None else "0" if not s["n"] else f"{s['n']} cases, {s['above_zero']} above zero, average {pct(s['mean'], 2)}"
                    + (f" (standard error {pct(s['se'], 2).lstrip('+')})" if s["n"] > 1 else "") + f", median {pct(s['median'], 2)}")
        rows.append([p["id"], p["name"], p["words"], cell(p["after"]), cell(p["before"]),
                     f"{p['loudest']} ({p['loudest_events']} events): {cell(p['without'])}" if p["loudest"] else "-",
                     "yes" if p["after"].get("shows_something") else "no"])
    out += table(["id", "name", "in numbers", "after it was written", "before", "without its most frequent coin", "shows something (rule 8)"], rows) + [""]

    # 8
    out += [f"## 8. News of the {span} (added by the coordinator, from public pages)", "", news.strip() if news.strip() else "None added.", "", "END OF SHEET"]
    text = "\n".join(out) + "\n"
    text.encode("ascii")
    return text


def main(argv):
    k = int(argv[0])
    show = "--show" in argv
    rest = [a for a in argv[1:] if a != "--show"]
    news = Path(rest[0]).read_text(encoding="ascii") if rest else ""
    path = P.WATCH / f"sheet_{k}.md"
    if path.exists() and not show:
        sys.exit(f"{path.name} exists; a sheet is not written twice")
    ctx = [json.loads(x) for x in (C.BUILD / "ctx.jsonl").read_text(encoding="ascii").splitlines()]
    shown = {p.name for p in P.WATCH.glob("claude_*.md")}
    hide = {("claude", n) for n in range(8) if f"claude_{n}.md" not in shown}
    text = build(k, K.Book.stored(), ctx, T.readings(), P.now_ms(), news, hide)
    if show:
        print(text)
    else:
        path.write_text(text, encoding="ascii", newline="\n")
        print(f"written: {path.name}, {len(text.splitlines())} lines, {len(text)} characters")


if __name__ == "__main__":
    main(sys.argv[1:])
