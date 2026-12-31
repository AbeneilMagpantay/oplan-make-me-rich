"""KP-044 rule 9, generation 14, round 1: THE RUNNER (generations/gen014/PLAN.md). NOT kernel code.

    python -I studies/kp044_dev/g14_run.py --plan-sha256 <sha256 of generations/gen014/PLAN.md> --run G1 [--words "<sentence>"]

Reads ONE pattern of the second assistant on DEV, once: the one its closing turn names (notes/watch/gemini_7.md, which must be
there and end with END OF TURN) on the line TEST | <pattern> | why. If the turn has no such line, --words must give the sentence of
the turn, word for word, that names it; the whole line is kept in the log. The first row of the log binds the round to that pattern; no
row is made twice. After a passed first bar the control, the late copy and the two corners follow by themselves; after a row without a
reading nothing follows. It refuses unless the plan is the file whose hash is given and holds the hashes of every file used and of the
kernel, and while another start of it is at work. An evaluation that the computer ends before there is a reading (no memory, a
restart) leaves no row and may be started again. Each row of g14_run_log.jsonl carries the hash of the line before it, the first one the
plan's. --world KIND:SEED --dir _build/kp044_dev/<DIR> runs the same on a made-up world (tests).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import msvcrt
import sys
import time
import traceback
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OLD = ROOT / "studies" / "kp040"
for p in (str(ROOT), str(OLD), str(HERE)):
    if p not in sys.path:
        sys.path.insert(0, p)

import g12_eval as EV  # noqa: E402
import g12_panel as G  # noqa: E402
import g12_run as RN  # noqa: E402  (its gate's helpers and its chained log)
import g14_book as B  # noqa: E402

PLAN = ROOT / "generations" / "gen014" / "PLAN.md"
LOG = HERE / "g14_run_log.jsonl"
TURN = ROOT / "notes" / "watch" / "gemini_7.md"
TEST_ROOT = ROOT / "_build" / "kp044_dev"
GATED = {"g14_book.py": HERE, "g14_run.py": HERE, "g12_panel.py": OLD, "g12_eval.py": OLD, "g12_signals.py": OLD, "g12_run.py": OLD}
SPAN = "2020-05-01 00:00:00+00:00"                      # arena T's first month (generation 12)
NAMES = {"G1": "parabolic climax fade", "G2": "quiet base breakout", "G4": "sweep wick rejection", "G5": "confirmed climax turn"}
Refused = RN.Refused


def gate(given: str, plan: Path) -> str:
    h = hashlib.sha256(plan.read_bytes()).hexdigest()
    if (given or "").strip().lower() != h:
        raise Refused(f"refused: the sha256 of {plan.name} is {h}, not the value passed")
    text = plan.read_text(encoding="ascii")
    kernel = RN.kernel_combined()
    if RN.kernel_recomputed() != kernel or not RN.plan_has_line(text, f"kernel_combined {kernel}"):
        raise Refused("refused: the kernel's hash, its lock and the plan do not agree")
    for name, folder in GATED.items():
        fh = hashlib.sha256((folder / name).read_bytes()).hexdigest()
        if not RN.plan_has_line(text, f"{name} {fh}"):
            raise Refused(f"refused: {name} (sha256 {fh}) is not the file the plan lists")
    return h


def plain(text: str) -> str:
    return " " + " ".join("".join(ch if ch.isalnum() else " " for ch in text.lower()).split()) + " "


def those_in(text: str) -> set:
    """What a piece of text names: the patterns, by their id or by the second assistant's own name for them; NONE; or another thing."""
    p = plain(text)
    found = {run for run, name in NAMES.items() if f" {run.lower()} " in p or f" {name} " in p}
    return found | ({"NONE"} if {"none", "no", "not", "nothing"} & set(p.split()) else set()) or {"another"}


def named(run: str, turn: Path, words: str = "") -> str:
    """The closing turn must be there, finished, and name this pattern and nothing else for the test: in the second field of its line
    TEST | <pattern> | why; without that line in the one line of the turn that holds the sentence given as `words`. A looser line that
    begins with the word TEST names nothing by itself, but it is heard when it says something else. Returns the lines, for the log."""
    text = turn.read_text(encoding="utf-8", errors="replace") if turn.exists() else ""
    if not text.rstrip().endswith("END OF TURN"):
        raise Refused(f"refused: {turn.name} is not there or not finished")
    strict, loose = [], []                              # (the line, what it names)
    for line in text.splitlines():
        bare = line[next((i for i, ch in enumerate(line) if ch.isalnum()), len(line)):]        # without marks before the first word
        part = bare.split("|")
        if len(part) > 1 and plain(part[0]) == " test " and "<" not in part[1]:                # <: the form itself, quoted
            strict.append((line.strip(), those_in(part[1])))
        elif plain(bare).startswith(" test ") and those_in(bare) != {"another"}:
            loose.append((line.strip(), those_in(bare)))
    chosen = strict
    if not strict and words.strip():
        at = [line.strip() for line in text.splitlines() if plain(words) in plain(line)]
        if len(at) != 1:
            raise Refused(f"refused: these words stand in {len(at)} lines of {turn.name}, not in one")
        chosen = loose + [(at[0], those_in(words))]
    if not chosen:
        raise Refused(f"refused: {turn.name} has no line TEST | <pattern> | why; give the sentence of it that names {run} as --words")
    said = " / ".join(dict.fromkeys(x[0] for x in chosen))
    if set().union(*(x[1] for x in chosen)) != {run}:
        raise Refused(f"refused: {turn.name} does not name {run}, and it alone, for the test: {said}")
    return said


def alone(path: Path):
    """An open file that one process at a time can hold; Windows lets go of it when that process ends, however it ends."""
    path.parent.mkdir(parents=True, exist_ok=True)
    f = open(path, "a+b")
    try:
        f.seek(0)
        msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
    except OSError:
        f.close()
        raise Refused("refused: another start of this runner is at work") from None
    return f


def find(rows: list, run: str, label: str = "default"):
    return next((r for r in rows if (r["run"], r["label"]) == (run, label)), None)


def following(rows: list, run: str):
    """(run, label) of the evaluation that falls due next, or None; what is told of S4 to S6 so far."""
    first, told = find(rows, run), {}
    if first is None:
        return (run, "default"), told
    if first["status"] != "ok" or not first["first_bar"]["pass"]:
        return None, told
    for item, key in (("S4", ("C-" + run, "default")), ("S5", (run, "late")), ("S6_corner08", (run, "corner08")), ("S6_corner12", (run, "corner12"))):
        r = find(rows, *key)
        if r is None:
            return key, told
        if r["status"] != "ok":
            told[item] = {"pass": False, "status": r["status"]}
        elif item == "S4":
            told[item] = EV.s4(first["reading"], r["reading"])
        elif item == "S5":
            told[item] = EV.s5(first["reading"], r["reading"])
        else:
            told[item] = EV.s6_corner(r["reading"])
    told["S6_cost2x"] = EV.s6_cost2x(first["reading"])
    return None, told


def outcome(rows: list, run: str) -> str:
    due, told = following(rows, run)
    if any(r["status"] != "ok" for r in rows):
        return "UNRESOLVED: a row without a reading"
    if due is not None:
        return "INCOMPLETE"
    if not find(rows, run)["first_bar"]["pass"]:
        return "CLOSED: the first bar is not cleared (" + find(rows, run)["first_bar"]["first_failed"] + ")"
    failed = [k for k, x in told.items() if not x["pass"]]
    return "CLOSED: " + ", ".join(failed) + " not cleared" if failed else "PASS: a candidate for one counted trial, on the human's word only"


def brief(row: dict) -> dict:
    rd = row.get("reading") or {}
    c = rd.get("cost") or {}
    return {"run": row["run"], "label": row["label"], "status": row["status"], "sharpe": c.get("sharpe"), "floor": rd.get("floor"),
            "sharpe_before_costs": (rd.get("cost0") or {}).get("sharpe"), "sharpe_2x": (rd.get("cost2x") or {}).get("sharpe"),
            "parts": {p["part"]: p["sharpe"] for p in c.get("parts", [])}, "avg_net": c.get("avg_net"), "total_return": c.get("total_return"),
            "max_drawdown": c.get("max_drawdown"), "events_dev": row.get("events_dev"), "cases": row.get("cases"),
            "hours_in_the_book": row.get("hours_in_the_book"), "hours_in_the_engine": c.get("hours_with_position"),
            "first_bar": (row.get("first_bar") or {}).get("pass"), "seconds": row.get("seconds")}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="g14_run.py")
    ap.add_argument("--plan-sha256", required=True)
    ap.add_argument("--run", required=True, choices=sorted(B.RUNS))
    ap.add_argument("--words", default="")
    ap.add_argument("--world")
    ap.add_argument("--dir")
    a = ap.parse_args(argv)
    plan, log, turn = PLAN, LOG, TURN
    if a.world or a.dir:
        d = Path(a.dir or ".").resolve()
        if not a.world or TEST_ROOT.resolve() not in d.parents:
            raise Refused("refused: a made-up world needs --world and a --dir under _build/kp044_dev")
        plan, log, turn = d / "PLAN.md", d / "g14_run_log.jsonl", d / "gemini_7.md"
    ph = gate(a.plan_sha256, plan)
    said = named(a.run, turn, a.words)
    held = alone(TEST_ROOT / "g14_run.lock" if not a.world else log.with_suffix(".lock"))      # until this process ends
    RN.verify_chain(log, ph)
    rows = RN.read_log(log)
    if rows and rows[0]["run"] != a.run:
        raise Refused(f"refused: the round is bound to {rows[0]['run']}; one pattern is read, not two")
    if any(r["status"] != "ok" for r in rows):
        raise Refused("refused: " + outcome(rows, a.run))
    if following(rows, a.run)[0] is None:
        raise Refused("refused: the round is complete: " + outcome(rows, a.run))
    free = EV.memory_kb()                               # the pre-check on the real rows needed 1.6 GB of commit at most
    if (free["phys_kb"] or 0) < 800_000 or (free["commit_kb"] or 0) < (1_000_000 if a.world else 2_500_000):
        raise Refused(f"refused: too little memory free now {free}")
    if a.world:
        kind, _, seed = a.world.partition(":")
        store = G.synthetic_store("T", kind, int(seed))
    else:
        store = G.build_store("T", strict=True)
    span = G.t_span_start(store)
    if not a.world and str(span) != SPAN:
        raise Refused(f"refused: the arena starts {span}, not {SPAN}")
    while True:
        rows = RN.read_log(log)
        due, _ = following(rows, a.run)
        if due is None:
            break
        t0 = time.time()
        try:
            row = B.evaluate(store, *due, span_start=span)
        except (MemoryError, OSError) as e:             # the computer, not the pattern: no reading, no row
            held.close()
            raise Refused(f"stopped: {type(e).__name__} at {due}; there is no reading and no row; it may be started again") from None
        except Exception:
            row = {"run": due[0], "label": due[1], "status": "fault", "traceback": RN.scrub(traceback.format_exc())[-4000:]}
        row.update({"plan_sha256": ph, "named": said, "versions": EV.versions(), "at": EV.now_utc(), "seconds": round(time.time() - t0, 1), "world": a.world})
        gate(ph, plan)                                  # nothing changed while the evaluation ran
        RN.append(log, row, ph)
        print(json.dumps(brief(row), indent=1), flush=True)
        if row["status"] != "ok":
            break
    rows = RN.read_log(log)
    RN.verify_chain(log, ph)
    held.close()
    print("OUTCOME", outcome(rows, a.run), json.dumps(following(rows, a.run)[1]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
