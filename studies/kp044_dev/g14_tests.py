"""KP-044 rule 9, generation 14, round 1: THE CHECKS. NOT kernel code. No stored row of the old years is read.

    python -I studies/kp044_dev/g14_tests.py [part ...]        all of them without a name; they do not depend on each other:
        watch, made_up, book, planted_G1, planted_G2, planted_G4, planted_G5, ahead, runner

watch     the events of each pattern on the watch's own hourly bars (days already spent), against the watch's own code
          (studies/kp044/w_patterns.py), which was written earlier and apart; events only, no result of any
made_up   the same on a made-up world of 34 months, and there the cases as well: how many, and what they earn on average
book      one hour's case alone, one coin or several, through the kernel's engine, against the watch's own way of counting it; what a
          name that stops trading does
planted_  the first bar is cleared where the pattern's effect was planted and not where nothing was
ahead     a look-ahead of one hour is caught in each
runner    the runner from its gate to its outcome on a made-up world, and what it refuses
"""
from __future__ import annotations

import contextlib
import functools
import hashlib
import io
import math
import shutil
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for p in (str(ROOT), str(ROOT / "studies" / "kp040"), str(ROOT / "studies" / "kp044"), str(HERE)):
    if p not in sys.path:
        sys.path.insert(0, p)

import g12_eval as EV  # noqa: E402
import g12_panel as G  # noqa: E402
import g12_run as RN  # noqa: E402
import g12_signals as SG  # noqa: E402
import g14_book as B  # noqa: E402
import g14_run as R  # noqa: E402
import w_calls as K  # noqa: E402
import w_client as C  # noqa: E402
import w_patterns as W  # noqa: E402

HOUR = C.HOUR_MS
WATCH = {"G1": (W.climax_fade, 4), "G2": (W.quiet_breakout, 8), "G4": (W.sweep_rejected, 6), "G5": (W.confirmed_turn, 6)}
SCRATCH = ROOT / "_build" / "kp044_dev"
done = 0


def ok(name, cond):
    global done
    if not cond:
        raise SystemExit(f"FAILED: {name}")
    done += 1
    print(f"  holds: {name}", flush=True)


def raises(f, kind):
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            f()
    except kind:
        return True
    return False


# ---------------------------------------------------------------- the events, against the watch's code
def study_sides(run, bars, coins):
    """(ms of the first row, side, opens) by the study's code from the watch's bars; 800 empty hours are put before the first."""
    first = min(min(b) for b in bars.values()) - 800 * HOUR
    first -= first % (24 * HOUR)
    last = max(max(b) for b in bars.values())
    n = (last - first) // HOUR + 1
    f = {k: np.full((n, len(coins)), np.nan) for k in ("open", "close", "high", "low", "volume")}
    for i, c in enumerate(coins):
        for t, b in bars[c].items():
            j = (t - first) // HOUR
            f["open"][j, i], f["close"][j, i], f["high"][j, i], f["low"][j, i], f["volume"][j, i] = b[0], b[3], b[1], b[2], K.usd(b)
    f["u"] = B.usual_hour(SG.logret(f["close"]), np.arange(n) % 24, 720)
    s = B.sides(run, f, B.params_for(run))
    if not B.RUNS[run]["btc"]:
        s[:, coins.index("BTC")] = 0.0
    return first, s, f["open"]


class Opens:
    """As much of a panel as g14_book.cases looks at."""
    def __init__(self, op, coins):
        self.op, self.col = op, {G.BTC: coins.index("BTC"), G.ETH: coins.index("ETH")}

    def engine(self):
        return {"op": self.op}


def same_events(what, bars, start, cases=False):
    coins = sorted(bars)
    book = K.Book(bars, {c: {} for c in bars})
    for run, (fn, hours) in WATCH.items():
        want = fn(book, [], start)
        first, s, op = study_sides(run, bars, coins)
        mine = {(first + int(j) * HOUR, coins[i], int(s[j, i])) for j, i in zip(*np.nonzero(s)) if first + int(j) * HOUR >= start}
        hedged = {len(e) == 5 for e in want}
        ok(f"{what}: {run} gives the watch's {len(want)} events, sides, hold and hedge", len(want) > 0 and mine == {(e[0] - HOUR, e[1], e[2]) for e in want}
           and {e[3] for e in want} == {hours} == {B.RUNS[run]["params"]["H"]} and hedged == {B.RUNS[run]["hedge"]})
        if cases:
            pan = Opens(op, coins)
            b = B.cases({"panel": pan, "side": s, "params": {"H": hours}, "jb": pan.col[G.BTC], "hedge": pan.col[G.BTC] if B.RUNS[run]["hedge"] else None}, 0, len(s) - 1)
            w = [x[1] for x in W.cases(book, want)]
            ok(f"{what}: {run}'s {len(w)} cases earn the same on average as by the watch's count, costs and all", b["cases"] == len(w) > 50
               and math.isclose(b["average"], sum(w) / len(w), abs_tol=1e-12) and b["above_zero"] == sum(x > 0 for x in w))


def part_watch():
    same_events("the watch's hours", K.Book.stored().bars, C.FIRST_MS)


def part_made_up():
    tables, _ = G.synthetic_tables("idio", 3, gaps=False)
    bars = {}
    for (kind, s), kl in tables.items():
        if kind == "klines" and s in ("BTCUSDT", "ETHUSDT", "C01USDT", "C02USDT", "C31USDT"):
            v = kl["quote_volume"].to_numpy() / kl[["high", "low", "close"]].mean(axis=1).to_numpy()
            cols = [kl[c].to_numpy() for c in ("open", "high", "low", "close")] + [v]
            ms = kl.index.asi8 // 1_000_000
            bars[s[:3] if s in ("BTCUSDT", "ETHUSDT") else s] = {int(t): [float(c[j]) for c in cols] + [1.0] for j, t in enumerate(ms)}
    same_events("a made-up world", bars, min(bars["BTC"]), cases=True)


# ---------------------------------------------------------------- the book
def part_book():
    st = G.synthetic_store("T", "same", 5)
    mem = G.membership(st)
    pan = G.Panel(st, G.arena_symbols(st, mem))
    ms = G.arena_masks(st, pan, mem)
    eng, span = pan.engine(), G.t_span_start(st)
    jb, op = pan.col[G.BTC], eng["op"]
    rng = np.random.default_rng([14, 1])
    lo, hi = int(pan.grid.get_loc(G.T("2020-06-01"))), int(pan.grid.get_loc(G.T("2022-06-01")))

    def net(j, x, t, H):
        """The watch's sum for a call, at the arena's costs: from the open of t + 1 to the open H hours later, funding as paid."""
        way = x * (op[t + 1 + H, j] / op[t + 1, j] - 1.0)
        fees = 0.00125 * (1.0 + op[t + 1 + H, j] / op[t + 1, j])
        return way - fees - sum(x * eng["fr"][r, j] * op[r, j] / op[t + 1, j] for r in range(t + 2, t + 2 + H))

    worst = {}
    for n in range(24):
        hedge, coins = n % 2 == 1, 1 if n < 12 else 28 if n == 12 else int(rng.integers(2, 9))
        for _ in range(1000):
            t, H = int(rng.integers(lo, hi)), int(rng.integers(3, 9))
            fit = [i for i in np.nonzero(ms["alts"][t])[0] if ms["alive"][t:t + H + 2, i].all()]
            if len(fit) >= coins:
                break
        else:
            raise SystemExit(f"no hour with {coins} coins in play")
        side = np.zeros(ms["alive"].shape)
        for i in rng.choice(fit, size=coins, replace=False):
            side[t, i] = 1.0 if rng.random() < 0.5 else -1.0
        w = B.book(side, ms["alive"], H, jb if hedge else None)
        each = [0.5 * net(i, side[t, i], t, H) + 0.5 * net(jb, -side[t, i], t, H) if hedge else net(i, side[t, i], t, H) for i in np.nonzero(side[t])[0]]
        apart = abs(EV.score(w, pan, 0.00125, span)["total_return"] / B.CASE - sum(each) / len(each))
        # sides that cancel in BTC pay no costs there: the watch charges both, the engine charges what is traded
        if hedge and coins > 1:
            free = 1.0 - abs(side[t].sum()) / coins
            apart = abs(EV.score(w, pan, 0.00125, span)["total_return"] / B.CASE - sum(each) / len(each) - 0.5 * free * 0.00125 * (1.0 + op[t + 1 + H, jb] / op[t + 1, jb]))
        key = "one coin" if coins == 1 else "several coins"
        worst[key] = max(worst.get(key, 0.0), apart)
    ok("one hour's case through the kernel's engine is the average of the watch's sums for its coins (largest difference "
       + ", ".join(f"{k} {v:.1e}" for k, v in worst.items()) + " of its money; the engine re-trades a weight that drifts by 0.01)", len(worst) == 2 and max(worst.values()) < 5e-4)
    alive = np.ones((12, 3), dtype=bool)
    alive[4, 1] = False
    alive[8, 0] = False
    side = np.zeros((12, 3))
    side[2, 1], side[3, 1], side[6, 2] = 1.0, 1.0, -1.0
    w, leg = B.book(side, alive, 4, 0), B.CASE / 2
    ok("cases add up; a name that may not be held is dropped for good, its hedge with it; the hedge alone can end first",
       np.allclose(w[:, 1], [0, 0, leg, 2 * leg, 0, 0, 0, 0, 0, 0, 0, 0]) and np.allclose(w[:, 2], [0] * 6 + [-leg] * 4 + [0] * 2)
       and np.allclose(w[:, 0], [0, 0, -leg, -2 * leg, 0, 0, leg, leg, 0, 0, 0, 0]))
    det = {"side": side, "alive": alive, "params": {"H": 4}, "hedge": 0, "late_lag": None}
    ok("the second writing of the book agrees, and notices one changed row", B.book_check(det, w, 0)["pass"] and not B.book_check(det, w + (np.arange(12) == 5)[:, None] * 1e-6, 0)["pass"])
    many = np.zeros((40, 30))
    many[5:13, 1:], many[20:23, 1:5] = 1.0, -1.0
    w8 = B.fit(B.book(many, np.ones(many.shape, dtype=bool), 8, 0))
    ok("29 coins in each of eight hours on end: the gross stays at 1 and the hedge as large as what it hedges",
       np.abs(w8.sum(axis=1)).max() < 1e-12 and math.isclose(np.abs(w8).sum(axis=1).max(), 1.0) and math.isclose(w8[12, 0], -0.5)
       and B.book_check({"side": many, "alive": np.ones(many.shape, dtype=bool), "params": {"H": 8}, "hedge": 0, "late_lag": None}, w8, 0)["pass"])
    fl = B.fields(pan, 720)
    for run, sp in B.RUNS.items():
        a, c = B.sides(run, fl, B.params_for(run)), B.sides(sp["control"], fl, B.params_for(sp["control"]))
        fired = a != 0
        if run == "G4":                                 # the control leaves out hours that went beyond both ends
            fired &= c != 0
        ok(f"{run}: its control holds each of its {int(fired.sum())} events, on the same side, and more ({int((c != 0).sum())})", fired.sum() > 100 and (a[fired] == c[fired]).all()
           and (c != 0).sum() > (a != 0).sum())
    n = 300                                             # series whose last volume is, as the watch works it out, exactly 2.5 times the mean before it
    vol = {k: np.full((60, n), x) for k, x in (("close", 100.0), ("high", 100.1), ("low", 99.9), ("u", 0.01))}
    vol["volume"] = rng.uniform(0.1, 9e6, (60, n))
    vol["close"][50], vol["high"][50], vol["low"][50] = 104.0, 104.0, 99.9
    vol["volume"][50] = [2.5 * sum(vol["volume"][50 - k, j] for k in range(1, 25)) / 24 for j in range(n)]
    less = {**vol, "volume": np.where(np.arange(60)[:, None] == 50, vol["volume"] * 0.999, vol["volume"])}
    ok(f"a volume exactly on the line counts in each of {n} series, a hair under it in none", (B.sides("G2", vol, B.params_for("G2"))[50] == 1.0).all()
       and not B.sides("G2", less, B.params_for("G2"))[50].any())
    two = np.zeros((12, 3))
    two[1, 1], two[1, 2], two[2, 2] = 1.0, -1.0, -1.0
    a, h = B.book(two, alive, 4, None), B.book(two, alive, 4, 0)
    ok("two coins of one hour share its money, each keeps its part when the other drops out, and sides that differ need no hedge",
       np.allclose(a[:, 1], np.array([0] + [1] * 3 + [0] * 8) * leg) and np.allclose(a[:, 2], np.array([0, -1, -3, -3, -3, -2] + [0] * 6) * leg)
       and not a[:, 0].any() and np.allclose(h[:, 1:], a[:, 1:] / 2) and np.allclose(h[:, 0], np.array([0, 0, 1, 1, 1.5, 1] + [0] * 6) * leg))
    x = np.array([[1.0], [2.0], [np.nan], [4.0]] + [[5.0 + (i % 7)] for i in range(996)])
    r = SG.logret(x)
    u = B.usual_hour(r, np.arange(1000) % 24, 720)
    known = r[960 - 720:960, 0]
    ok("the usual hour: the 720 returns before the day, sample deviation", math.isclose(u[983, 0], known.std(ddof=1), rel_tol=1e-9)
       and np.isnan(u[:720]).all() and not np.isnan(u[720:]).any())
    few = B.usual_hour(np.where(np.arange(1000)[:, None] < 760, np.nan, r), np.arange(1000) % 24, 720)
    ok("the usual hour: 200 known returns are enough, 176 are not", np.isnan(few[:960]).all() and not np.isnan(few[960:]).any())
    ok("corners: thresholds times 0.8 and 1.2, hours rounded", B.params_for("G1", "corner08") == {"a": 2.0, "b": 4.0, "L": 2, "W": 576, "H": 3}
       and B.params_for("C-G2", "corner12") == {"q": 1.2, "a": 3.6, "v": 3.0, "x": 0.36, "B": 29, "W": 864, "H": 10} and B.params_for("G4") == B.params_for("G4", "late"))


# ---------------------------------------------------------------- planted worlds
def plant(run, seed, size):
    """A made-up world in which each event of the pattern is followed, over its hold, by `size` of its coin's price in the direction the
    pattern takes (size 0: nothing planted). Later events are those of the new prices, so not every one was planted."""
    tables, sym = G.synthetic_tables("same", seed)
    if size:
        st = G.build_store("T", reader=G.reader_of(tables), symbols_table=sym, strict=False)
        _, syms, g, det = B.build(st, run)
        H = det["params"]["H"]
        for i, s in enumerate(syms):
            kl = tables[("klines", s)]
            add = np.zeros(len(g) + H + 2)
            for t in np.nonzero(det["side"][:, i])[0]:
                add[t + 1:t + 1 + H] += det["side"][t, i] * size / H
            d = pd.Series(np.cumsum(add[:len(g)]), index=g).reindex(kl.index).ffill().fillna(0.0).to_numpy()
            up, before = np.exp(d), np.exp(np.r_[0.0, d[:-1]])
            o, c = kl["open"] * before, kl["close"] * up
            tables[("klines", s)] = kl.assign(open=o, close=c, high=np.maximum(kl["high"] * up, np.maximum(o, c)), low=np.minimum(kl["low"] * up, np.minimum(o, c)))
            tables[("mark_klines", s)] = tables[("mark_klines", s)].assign(**{k: tables[("klines", s)][k] for k in ("open", "high", "low", "close")})
    return G.build_store("T", reader=G.reader_of(tables), symbols_table=sym, strict=False)


@contextlib.contextmanager
def fewer_cuts(n=24):
    """The checks take a sample of the truncation test's cuts; the reading takes all of them."""
    whole = EV.truncation_cuts

    def some(g, w, n_random=0):
        c = whole(g, w, 10)
        every = c["cuts"]
        return {**c, "cuts": every[::max(1, len(every) // n)]}

    EV.truncation_cuts = some
    try:
        yield
    finally:
        EV.truncation_cuts = whole


def part_planted(run):
    with fewer_cuts(8):
        t0 = time.time()
        a = B.evaluate(plant(run, 21, 0.03), run)
        b = B.evaluate(plant(run, 22, 0.0), run)
        sa, sb = (x["reading"]["cost"]["sharpe"] for x in (a, b))
        print(f"    {run}: planted {sa:.2f} ({a['cases']['cases']} cases, {100 * a['cases']['average']:+.2f}%), nothing planted {sb:.2f} "
              f"({b['cases']['cases']} cases, {100 * b['cases']['average']:+.2f}%), {time.time() - t0:.0f} s", flush=True)
        ok(f"{run}: the first bar is cleared where its effect was planted and not where nothing was", a["status"] == b["status"] == "ok"
           and a["first_bar"]["pass"] and not b["first_bar"]["pass"] and a["cases"]["average"] > 0.01 and abs(b["cases"]["average"] + 0.0022) < 0.004)
        held = [(x["hours_in_the_book"], x["reading"]["cost"]["hours_with_position"]) for x in (a, b)]
        ok(f"{run}: the engine holds a position in as many hours as the book, within one in a hundred ({held})", all(abs(m - n) <= 0.01 * m for m, n in held))


def part_ahead():
    with fewer_cuts():
        st = plant("G1", 22, 0.0)
        for run in B.RUNS:
            w, syms, g, _ = B.build(st, run, leak=1)
            cuts = EV.truncation_cuts(g, w)["cuts"]
            ok(f"{run}: a look-ahead of one hour is caught by the truncation test",
               not EV.truncation_test(lambda s, run=run: B.build(s, run, leak=1)[:3], st, w, syms, g, cuts)["pass"])


# ---------------------------------------------------------------- the runner
def part_runner():
    d = SCRATCH / "runner_check"
    shutil.rmtree(d, ignore_errors=True)
    d.mkdir(parents=True)
    lines = [f"{n} {hashlib.sha256((folder / n).read_bytes()).hexdigest()}" for n, folder in R.GATED.items()] + [f"kernel_combined {RN.kernel_combined()}"]
    (d / "PLAN.md").write_text("# a plan for the checks\n\n" + "\n".join(lines) + "\n", encoding="ascii", newline="\n")
    ph = hashlib.sha256((d / "PLAN.md").read_bytes()).hexdigest()
    args = ["--plan-sha256", ph, "--run", "G2", "--world", "same:31", "--dir", str(d)]
    ok("no closing turn, no reading", raises(lambda: R.main(args), R.Refused))
    turn = d / "gemini_7.md"
    turn.write_text("SEEN: G1 did well\nTEST | G2 | why\n", encoding="ascii")
    ok("a closing turn that is not finished counts for nothing", raises(lambda: R.main(args), R.Refused))

    def names(text):
        turn.write_text(text + "\nEND OF TURN\n", encoding="ascii")
        return {run for run in B.RUNS if not raises(lambda run=run: R.named(run, turn), R.Refused)}

    ok("the pattern on the TEST line is the one, by its id or its name, whatever else the turn speaks of", names("SEEN: G1 did well\nTEST | G2 | G1 and G5 had luck") == {"G2"}
       and names("SEEN: G1\nTEST | sweep_wick_rejection | why") == {"G4"} and names("TEST | confirmed_climax_turn (G5) | why") == {"G5"})
    ok("NONE, a pattern without a past, or two at once: nothing is read", not names("SEEN: G1\nTEST | NONE | G1 is too close to a closed one") and not names("TEST | G3 | why")
       and not names("TEST | G2 or G4 | why") and not names("I name none"))
    ok("the turn may speak of all of them and still name none: nothing is read", not any(names("SEEN: G1, G2, G4 and G5 in the week\n" + x) for x in (
        "- TEST | NONE | why", "**TEST | NONE | why**", "TEST NONE", "NO TEST", "nothing for the old years", "TEST | G3 | more cases than G1", "TEST | C4 | G1 has too few",
        "TEST | no pattern | not even G1", "TEST | - | G1 had luck", "TEST | not G1 | why", "TEST: NONE", "Test results: only G1 is above zero, too few to go on.", "TEST | <pattern> | why")))
    ok("marks before the word TEST, and other lines about tests, do not hide the pattern", names("- TEST | G1 | why") == names("**TEST** | G1 | why") == {"G1"}
       and names("| TEST | G1 | why |") == {"G1"} and names("Tested by the week: G2 and G4 were winless\nTest of the week: G5\nTEST | G1 | why") == {"G1"})
    turn.write_text("SEEN: G1 and G2 had luck\nI want parabolic_climax_fade on the old years.\nEND OF TURN\n", encoding="ascii")
    ok("without a TEST line the sentence that names it must be given, word for word, and its whole line is kept", raises(lambda: R.named("G1", turn), R.Refused)
       and R.named("G1", turn, "want parabolic climax fade") == "I want parabolic_climax_fade on the old years." and raises(lambda: R.named("G2", turn, "test G2"), R.Refused)
       and raises(lambda: R.named("G2", turn, "G1 and G2 had luck"), R.Refused))
    for line in ("TEST | NONE | why", "TEST: NONE", "TEST: G5, on 2020 to mid-2022.", "TEST | G3 | why"):
        turn.write_text(f"G1 holds +5.21 percent.\n{line}\nEND OF TURN\n", encoding="ascii")
        ok(f"no sentence overrules a line that says something else: {line}", raises(lambda: R.named("G1", turn, "G1 holds +5.21 percent"), R.Refused))
    turn.write_text("SEEN: x\n3. TEST | G1 | why\nTEST: G1, on the old years\nEND OF TURN\n", encoding="ascii")
    ok("a plain wish in a looser form passes with its sentence", R.named("G1", turn, "TEST | G1 | why") == "TEST: G1, on the old years / 3. TEST | G1 | why")
    names("TEST | G2 | why")
    ok("a pattern that the closing turn does not name is not read", raises(lambda: R.main(["--plan-sha256", ph, "--run", "G4", *args[4:]]), R.Refused))
    ok("a wrong hash of the plan is refused", raises(lambda: R.main(["--plan-sha256", "0" * 64, *args[2:]]), R.Refused))
    good = (d / "PLAN.md").read_text(encoding="ascii")
    for n in [*R.GATED, "kernel_combined"]:             # as if that file had changed after the freeze
        (d / "PLAN.md").write_text("".join(x[:-2] + ("0" if x[-2] != "0" else "1") + "\n" if x.startswith(n) else x for x in good.splitlines(True)), encoding="ascii", newline="\n")
        other = hashlib.sha256((d / "PLAN.md").read_bytes()).hexdigest()
        ok(f"a plan that lists another {n} is refused", other != ph and raises(lambda other=other: R.gate(other, d / "PLAN.md"), R.Refused))
    (d / "PLAN.md").write_text(good, encoding="ascii", newline="\n")
    held = R.alone(d / "g14_run_log.lock")
    with fewer_cuts(8):
        ok("while one start is at work a second one is refused", raises(lambda: R.main(args), R.Refused))
    held.close()

    def no_memory(*_, **__):
        raise MemoryError

    whole, B.evaluate = B.evaluate, no_memory
    ok("a stop for want of memory leaves no row, so that it can be started again", raises(lambda: R.main(args), R.Refused) and not (d / "g14_run_log.jsonl").exists())

    def no_file(*_, **__):
        raise OSError("the paging file is too small")

    B.evaluate = no_file
    ok("nor does one for want of a file's room", raises(lambda: R.main(args), R.Refused) and not (d / "g14_run_log.jsonl").exists())
    def broken(*_, **__):
        raise RuntimeError("a fault of the code")

    B.evaluate = broken
    with contextlib.redirect_stdout(io.StringIO()) as said:
        R.main(args)
    B.evaluate = whole
    ok("a fault of the code is a row; the round is unresolved and nothing follows", "OUTCOME UNRESOLVED" in said.getvalue()
       and RN.read_log(d / "g14_run_log.jsonl")[0]["status"] == "fault" and raises(lambda: R.main(args), R.Refused))
    (d / "g14_run_log.jsonl").unlink()
    RN.append(d / "g14_run_log.jsonl", {"run": "G2", "label": "default", "status": "ok", "first_bar": {"pass": True, "first_failed": None}, "reading": {"cost2x": {"sharpe": 1.0}}}, ph)
    RN.append(d / "g14_run_log.jsonl", {"run": "C-G2", "label": "default", "status": "fault"}, ph)
    B.evaluate = broken
    ok("after a fault in the control no late copy and no corner is read", raises(lambda: R.main(args), R.Refused) and len(RN.read_log(d / "g14_run_log.jsonl")) == 2)
    B.evaluate = whole
    (d / "g14_run_log.jsonl").unlink()
    ok("a made-up world stays under _build", raises(lambda: R.main([*args[:-1], str(ROOT / "notes")]), R.Refused))
    with fewer_cuts(8), contextlib.redirect_stdout(io.StringIO()) as said:
        R.main(args)
    rows = RN.read_log(d / "g14_run_log.jsonl")
    ok("one row, chained to the plan, with the words that named it, and an outcome", len(rows) == 1 and rows[0]["status"] == "ok" and rows[0]["prev_sha256"] == ph
       and rows[0]["named"] == "TEST | G2 | why"
       and "OUTCOME CLOSED: the first bar is not cleared (S2)" in said.getvalue())
    with fewer_cuts(8):
        ok("nothing is read twice", raises(lambda: R.main(args), R.Refused))
    ok("one pattern is read, not two, also when the turn is changed afterwards", names("TEST | G4 | why") == {"G4"}
       and raises(lambda: R.main(["--plan-sha256", ph, "--run", "G4", *args[4:]]), R.Refused))
    good = {"cost": {"sharpe": 2.0}, "cost0": {"sharpe": 3.0}, "cost2x": {"sharpe": 1.0}}
    weak = {"cost": {"sharpe": 0.4}, "cost0": {"sharpe": 0.9}}
    seq = [{"run": "G1", "label": "default", "status": "ok", "first_bar": {"pass": True, "first_failed": None}, "reading": good}]
    order = []
    while R.following(seq, "G1")[0]:
        order.append(R.following(seq, "G1")[0])
        seq.append({"run": order[-1][0], "label": order[-1][1], "status": "ok", "reading": weak})
    ok("after a passed first bar: the control, the late copy, the corners; then the outcome", order == [("C-G1", "default"), ("G1", "late"), ("G1", "corner08"), ("G1", "corner12")]
       and R.outcome(seq, "G1").startswith("PASS"))
    seq[2]["reading"] = good
    ok("a late copy as good as the pattern closes it", R.outcome(seq, "G1") == "CLOSED: S5 not cleared")
    seq[1]["status"] = "void"
    ok("a row without a reading settles nothing", R.outcome(seq, "G1").startswith("UNRESOLVED"))
    shutil.rmtree(d)


PARTS = {"watch": part_watch, "made_up": part_made_up, "book": part_book, **{"planted_" + run: functools.partial(part_planted, run) for run in B.RUNS},
         "ahead": part_ahead, "runner": part_runner}

if __name__ == "__main__":
    for name in sys.argv[1:] or PARTS:
        print(name, flush=True)
        PARTS[name]()
    print(f"{done} of {done} checks hold")
