"""KP-038, generation 10, round 1: the STAGE 2 entry point. NOT RUN IN STAGE 1 on real rows.

    .venv\\Scripts\\python.exe -I studies\\kp038\\g10_run.py --plan-sha256 <hex> --next      (the one evaluation the
                                                                                           registered order allows)
    .venv\\Scripts\\python.exe -I studies\\kp038\\g10_run.py --plan-sha256 <hex> --all       (every evaluation in order
                                                                                           until complete, then the
                                                                                           summary)
    .venv\\Scripts\\python.exe -I studies\\kp038\\g10_run.py --plan-sha256 <hex> --summary

Before it reads any row, every call refuses unless: the sha256 of generations/gen010/PLAN.md equals --plan-sha256;
the plan's section 12 (the coordinator's rulings) holds at least 200 non-space characters; the plan holds a line
"kernel_combined <hex>" equal to the kernel lock's combined hash now; the sha256 of each of g10_panel.py,
g10_rules.py, g10_make.py, g10_engine.py, g10_eval.py and g10_run.py stands on a line of its own as
"<file> <sha256>" (optionally after "- "; never a substring of a longer line); and the run log's chain verifies
(every row holds the sha256 of the previous row's line, the first row the plan's sha256). (Ruling 10, stage 1b.)
The summary's outcome: PASS if an arm clears S0 to S6; else UNRESOLVED_FAULT if the default row of any arm that was
due is a fault or void (ruling 6; not_filed is not a fault); else UNRESOLVED_BUDGET if the cap is reached while an
evaluation is due (ruling 16); else CLOSED_AT_FIRST_BAR or CLOSED_NO_ARM_THROUGH_S0_S6 once the order is complete;
else INCOMPLETE.
The registered order (PLAN section 10; ruling 16, stage 1c): C, H, A, B1, B2, B3, each once; then the arms whose
default clears S0 to S3 and S4 (computed from the logged C), in DESCENDING order of their joined Sharpe after costs
at three decimals (ties in the order A, B1, B2, B3), each with its late copy, its 0.8 corner and its 1.2 corner,
stopping at its first failed item. A method that is not filed is logged "not_filed" (not an evaluation). At most 14
evaluations (rows with status ok, void or fault): the 15th is refused; if the cap is reached while an evaluation is
still due, the runner stops and the summary's outcome is UNRESOLVED_BUDGET (unless an arm has cleared S0 to S6:
PASS). Nothing is re-run.
Each evaluation: the memory floor; the table (BTCUSDT through the study's loader, DEV cut); for an arm the loop on
pieces 1..19; the positions; the truncation test (every piece boundary and 200 random rows, all positions rebuilt
from the table cut there, bit for bit); a failure makes it VOID (no reading); the reading through the kernel's core
engine; ONE chained row appended to studies/kp038/g10_run_log.jsonl (flushed, fsynced) before anything is printed.
No row of data is ever printed.

TEST SWITCH (stage 1): --test-world KIND:SEED --test-dir DIR swaps the data source for a made-up world
(g10_panel.synthetic_table) and reads the plan from DIR/PLAN.md and writes DIR/g10_run_log.jsonl and
DIR/g10_summary.json; DIR must lie under _build/kp038. Under the test switch no stored table can be read; without
it the plan, log and summary paths are the fixed ones above.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import time
import traceback
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for p in (str(ROOT), str(HERE)):
    if p not in sys.path:
        sys.path.insert(0, p)

import g10_eval as EV  # noqa: E402
import g10_panel as G  # noqa: E402

PLAN = ROOT / "generations" / "gen010" / "PLAN.md"
RUN_LOG = HERE / "g10_run_log.jsonl"
SUMMARY = HERE / "g10_summary.json"
TEST_ROOT = ROOT / "_build" / "kp038"
CAP = 14
ORDER = ("C", "H", "A", "B1", "B2", "B3")
FOLLOW = ("late", "corner08", "corner12")
COUNTED = ("ok", "void", "fault")
GATED_FILES = ("g10_panel.py", "g10_rules.py", "g10_make.py", "g10_engine.py", "g10_eval.py", "g10_run.py")
PLACEHOLDER = "(written by the coordinator before stage 2)"
SECTION12_MIN = 200                                # ruling 10: "not empty" = at least 200 non-space characters
TIME_FIELDS = ("at", "seconds", "memory_kb", "prev_sha256")


class Refused(SystemExit):
    pass


# ---------------------------------------------------------------- gates (the mechanism of studies/kp036/g9_run.py)
def plan_sha256(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def section12(text: str) -> list:
    """The non-blank lines of the plan's section 12 (between its heading "## 12." and the next "## " heading),
    without the placeholder line."""
    lines = text.splitlines()
    out, inside = [], False
    for ln in lines:
        if ln.startswith("## "):
            if inside:
                break
            inside = ln.startswith("## 12.")
            continue
        if inside and ln.strip() and ln.strip() != PLACEHOLDER:
            out.append(ln)
    return out


def nonspace_chars(lines: list) -> int:
    return sum(len("".join(ln.split())) for ln in lines)


def plan_has_line(text: str, wanted: str) -> bool:
    """Ruling 10: a line that is exactly `wanted`, optionally after "- " (surrounding blanks of the line ignored);
    never a substring of a longer line."""
    for ln in text.splitlines():
        s = ln.strip()
        if s.startswith("- "):
            s = s[2:].strip()
        if s == wanted:
            return True
    return False


def kernel_combined() -> str:
    """The kernel lock's combined hash, by the call the run log records it with."""
    return json.loads((ROOT / "kernel.lock").read_text(encoding="ascii"))["combined"]


def plan_gate(given: str | None, path: Path = PLAN, files_dir: Path = HERE, kernel: str | None = None) -> str:
    """The plan's sha256 equals the value given; section 12 holds at least SECTION12_MIN non-space characters; the
    plan holds a line "kernel_combined <hex>" equal to the kernel lock's combined hash now; every gated file's sha256
    is on a line of its own as "<file> <sha256>". Returns the plan's sha256."""
    if not Path(path).exists():
        raise Refused(f"refused: {Path(path).name} does not exist")
    h = plan_sha256(path)
    if not given or given.strip().lower() != h:
        raise Refused(f"refused: the sha256 of {Path(path).name} is {h}, not the value passed ({given})")
    text = Path(path).read_text(encoding="ascii")
    n12 = nonspace_chars(section12(text))
    if n12 < SECTION12_MIN:
        raise Refused(f"refused: the plan's section 12 (the coordinator's rulings) holds {n12} non-space characters, "
                      f"fewer than {SECTION12_MIN}")
    kc = kernel_combined() if kernel is None else kernel
    if not plan_has_line(text, f"kernel_combined {kc}"):
        raise Refused(f"refused: the plan holds no line \"kernel_combined {kc}\" (the kernel lock's combined hash now)")
    for name in GATED_FILES:
        fh = hashlib.sha256((Path(files_dir) / name).read_bytes()).hexdigest()
        if not plan_has_line(text, f"{name} {fh}"):
            raise Refused(f"refused: {name} (sha256 {fh}) is not the file the plan lists; a changed file is not run")
    return h


def line_sha256(line: str) -> str:
    return hashlib.sha256(line.encode("ascii")).hexdigest()


def read_log(path: Path) -> list:
    if not Path(path).exists():
        return []
    return [json.loads(x) for x in Path(path).read_text(encoding="ascii").splitlines() if x.strip()]


def verify_chain(path: Path, plan_h: str) -> int:
    """Every row's prev_sha256 is the sha256 of the previous row's line; the first row's is the plan's sha256; no
    blank or unparsable line. Returns the number of rows; a broken chain is a refusal."""
    if not Path(path).exists():
        return 0
    lines = Path(path).read_text(encoding="ascii").split("\n")
    if lines and lines[-1] == "":
        lines = lines[:-1]
    prev = plan_h
    for i, line in enumerate(lines):
        try:
            row = json.loads(line)
        except Exception:
            raise Refused(f"refused: the run log's line {i + 1} does not parse; the chain is broken")
        if row.get("prev_sha256") != prev:
            raise Refused(f"refused: the run log's chain is broken at line {i + 1}")
        prev = line_sha256(line)
    return len(lines)


def append(path: Path, row: dict, plan_h: str) -> None:
    """Append one chained row (prev_sha256 = the previous line's sha256, or the plan's for the first row)."""
    n = verify_chain(path, plan_h)
    prev = plan_h
    if n:
        last = [x for x in Path(path).read_text(encoding="ascii").split("\n") if x][-1]
        prev = line_sha256(last)
    line = json.dumps(dict(row, prev_sha256=prev), sort_keys=True, allow_nan=False)
    line.encode("ascii")
    with open(path, "a", encoding="ascii", newline="\n") as f:
        f.write(line + "\n")
        f.flush()
        os.fsync(f.fileno())


# ---------------------------------------------------------------- the registered order and the budget
def _row(rows, run, label="default"):
    hit = [r for r in rows if r.get("run") == run and r.get("label") == label]
    return hit[-1] if hit else None


def n_evaluations(rows: list) -> int:
    return sum(1 for r in rows if r.get("status") in COUNTED)


def _ok(r) -> bool:
    return r is not None and r.get("status") == "ok"


def s4_of(rows: list, arm: str) -> dict:
    d, c = _row(rows, arm), _row(rows, "C")
    return EV.s4(d["reading"], c["reading"] if _ok(c) else None)


def follow_item(rows: list, arm: str, label: str):
    """None when the item's evaluation is not in the log; else (pass, detail)."""
    r = _row(rows, arm, label)
    if r is None:
        return None
    if not _ok(r):
        return (False, {"status": r.get("status")})
    d = _row(rows, arm)
    x = EV.s5(d["reading"], r["reading"]) if label == "late" else EV.s6(r["reading"])
    return (bool(x["pass"]), x)


def follow_up_arms(rows: list) -> list:
    """Ruling 16: the arms whose default clears S0 to S3 and S4, in DESCENDING order of their joined Sharpe after
    costs at three decimals (as printed); ties in the order A, B1, B2, B3."""
    due = []
    for i, arm in enumerate(EV.ARMS):
        d = _row(rows, arm)
        if not _ok(d) or not d.get("first_bar", {}).get("pass"):
            continue
        if not s4_of(rows, arm)["pass"]:
            continue
        due.append((-(EV.r3(d["reading"]["sharpe"]) or 0.0), i, arm))
    return [arm for _, _, arm in sorted(due)]


def next_expected(rows: list):
    """The one evaluation the registered order allows next, or None when the order is complete."""
    for run in ORDER:
        if _row(rows, run) is None:
            return (run, "default")
    for arm in follow_up_arms(rows):
        for label in FOLLOW:
            res = follow_item(rows, arm, label)
            if res is None:
                return (arm, label)
            if not res[0]:
                break
    return None


def budget_check(rows: list, run: str, label: str) -> None:
    if n_evaluations(rows) >= CAP:
        raise Refused(f"refused: the cap of {CAP} evaluations is reached")
    if _row(rows, run, label) is not None:
        raise Refused(f"refused: {run} {label} was already evaluated; nothing is re-run")
    nxt = next_expected(rows)
    if nxt is None:
        raise Refused("refused: the registered order is complete")
    if (run, label) != nxt:
        raise Refused(f"refused: out of the registered order; the next evaluation is {nxt[0]} {nxt[1]}")


def summary(rows: list) -> dict:
    out = {"evaluations": n_evaluations(rows), "cap": CAP, "yardsticks": {}, "arms": {}}
    for y in EV.YARDSTICKS:
        r = _row(rows, y)
        out["yardsticks"][y] = (None if r is None else
                                {"status": r.get("status"), "sharpe": (r.get("reading") or {}).get("sharpe")})
    cleared, first_bar = [], []
    for arm in EV.ARMS:
        d = _row(rows, arm)
        if d is None:
            out["arms"][arm] = {"evaluated": False}
            continue
        if d.get("status") != "ok":
            out["arms"][arm] = {"status": d.get("status")}
            continue
        fb = d["first_bar"]
        items = {"status": "ok", "sharpe": d["reading"]["sharpe"], "first_bar": fb["pass"],
                 "first_failed": fb["first_failed"]}
        ok = bool(fb["pass"])
        if ok:
            first_bar.append(arm)
            x = s4_of(rows, arm)
            items["S4"] = x
            ok = bool(x["pass"])
            for label, item in zip(FOLLOW, ("S5", "S6_corner08", "S6_corner12")):
                if not ok:
                    break
                res = follow_item(rows, arm, label)
                items[item] = None if res is None else res[1]
                ok = res is not None and res[0]
        items["cleared_S0_S6"] = bool(ok)
        if ok:
            cleared.append(arm)
        if "vs_A" in d:
            items["vs_A"] = d["vs_A"]
        out["arms"][arm] = items
    a = _row(rows, "A")
    helps = []
    for b in ("B1", "B2", "B3"):
        rb = _row(rows, b)
        if not (_ok(rb) and _ok(a)):
            continue
        sa, sb = EV.r3(a["reading"]["sharpe"]), EV.r3(rb["reading"]["sharpe"])
        if (rb["first_bar"]["pass"] and not a["first_bar"]["pass"]) or (
                sa is not None and sb is not None and round(sb - sa, 3) >= EV.S4_MARGIN):
            helps.append(b)
    nxt = next_expected(rows)
    complete = nxt is None
    unresolved = [arm for arm in EV.ARMS if _row(rows, arm) is not None
                  and _row(rows, arm).get("status") not in ("ok", "not_filed")]
    budget_blocked = (not complete) and n_evaluations(rows) >= CAP
    out.update({"cleared_first_bar": first_bar, "cleared_S0_S6": cleared, "made_data_helps": helps,
                "order_complete": complete, "arms_with_fault_or_void": unresolved,
                "follow_up_order": follow_up_arms(rows), "cap_reached_with_evaluation_due": budget_blocked,
                "next_due": None if nxt is None else list(nxt)})
    if cleared:
        out["outcome"] = "PASS"
    elif unresolved:                                   # ruling 6: a due arm without a reading is never a close
        out["outcome"] = "UNRESOLVED_FAULT"
    elif budget_blocked:                               # ruling 16: never CLOSED while a follow-up is due
        out["outcome"] = "UNRESOLVED_BUDGET"
    elif complete and not first_bar:
        out["outcome"] = "CLOSED_AT_FIRST_BAR"
    elif complete:
        out["outcome"] = "CLOSED_NO_ARM_THROUGH_S0_S6"
    else:
        out["outcome"] = "INCOMPLETE"
    return out


# ---------------------------------------------------------------- the data source
def resolve_mode(test_world: str | None, test_dir: str | None) -> dict:
    if (test_world is None) != (test_dir is None):
        raise Refused("refused: the test switch needs both --test-world and --test-dir")
    if test_world is None:
        return {"test": False, "plan": PLAN, "log": RUN_LOG, "summary": SUMMARY, "world": None}
    d = Path(test_dir).resolve()
    if TEST_ROOT.resolve() not in d.parents and d != TEST_ROOT.resolve():
        raise Refused("refused: the test directory must lie under _build/kp038")
    kind, _, seed = test_world.partition(":")
    if kind not in ("noise", "planted") or not seed.isdigit():
        raise Refused("refused: --test-world is KIND:SEED with KIND noise or planted")
    return {"test": True, "plan": d / "PLAN.md", "log": d / "g10_run_log.jsonl", "summary": d / "g10_summary.json",
            "world": (kind, int(seed))}


def load_data(mode: dict) -> G.Table:
    if mode["test"]:
        kind, seed = mode["world"]
        return G.synthetic_table(kind, seed)
    tb = G.build_table()
    if any(tb.dropped.values()):
        raise Refused(f"refused: rows after the cut reached the loader {tb.dropped}")
    return tb


def step(mode: dict, ph: str, tb: G.Table) -> dict:
    """The next evaluation of the registered order: evaluated, appended (chained), returned."""
    rows = read_log(mode["log"])
    nxt = next_expected(rows)
    if nxt is None:
        raise Refused("refused: the registered order is complete")
    run, label = nxt
    budget_check(rows, run, label)
    t0 = time.time()
    try:
        picks = None if label == "default" else _row(rows, run)["picks"]
        row = EV.evaluate(tb, run, label, picks=picks, arm_a=_row(rows, "A"))
    except Exception:
        row = {"run": run, "label": label, "status": "fault", "traceback": traceback.format_exc()[-4000:]}
    row.update({"plan_sha256": ph, "files_sha256": EV.study_hashes(), "versions": EV.versions(),
                "memory_kb": EV.memory_kb(), "test_world": None if not mode["test"] else list(mode["world"]),
                "kernel_combined": kernel_combined(), "at": EV.now_utc(), "seconds": round(time.time() - t0, 1)})
    plan_gate(ph, mode["plan"])                        # nothing changed while the evaluation ran
    append(mode["log"], row, ph)
    return row


def brief(row: dict) -> dict:
    """What is printed of a row: its status and readings, never a row of data."""
    rd = row.get("reading") or {}
    return {"run": row.get("run"), "label": row.get("label"), "status": row.get("status"),
            "sharpe": rd.get("sharpe"), "sharpe_before_costs": rd.get("sharpe_before_costs"),
            "years": {k: v.get("sharpe") for k, v in (rd.get("years") or {}).items()},
            "avg_position": rd.get("avg_position"), "direction_changes": rd.get("direction_changes"),
            "first_bar": row.get("first_bar", {}).get("pass"), "first_failed": row.get("first_bar", {}).get("first_failed"),
            "truncation": (row.get("truncation") or {}).get("pass"),
            "engine_check_max_abs_diff": rd.get("engine_check_max_abs_diff"), "seconds": row.get("seconds")}


def write_summary(mode: dict, ph: str) -> dict:
    n_rows = verify_chain(mode["log"], ph)
    summ = summary(read_log(mode["log"]))
    summ["run_log_rows"] = n_rows
    summ["chain_verified"] = True
    Path(mode["summary"]).write_text(json.dumps(summ, indent=1, sort_keys=True) + "\n", encoding="ascii",
                                     newline="\n")
    return summ


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="g10_run.py")
    ap.add_argument("--plan-sha256", required=True)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--next", action="store_true")
    g.add_argument("--all", action="store_true")
    g.add_argument("--summary", action="store_true")
    ap.add_argument("--test-world", default=None)
    ap.add_argument("--test-dir", default=None)
    ap.add_argument("--quiet", action="store_true")
    a = ap.parse_args(argv)
    mode = resolve_mode(a.test_world, a.test_dir)
    ph = plan_gate(a.plan_sha256, mode["plan"])
    verify_chain(mode["log"], ph)
    say = (lambda *x: None) if a.quiet else print
    if a.summary:
        summ = write_summary(mode, ph)
        say(json.dumps(summ, indent=1, sort_keys=True))
        return 0
    m = EV.memory_kb()
    if not EV.memory_ok(m):
        raise Refused(f"refused: under the memory floor ({m}); nothing run")
    if a.next:
        budget_check(read_log(mode["log"]), *(next_expected(read_log(mode["log"])) or ("-", "-")))
    tb = load_data(mode)
    while True:
        row = step(mode, ph, tb)
        say(json.dumps(brief(row)))
        if a.next or next_expected(read_log(mode["log"])) is None:
            break
        if n_evaluations(read_log(mode["log"])) >= CAP:
            summ = write_summary(mode, ph)
            raise Refused(f"refused: the cap of {CAP} evaluations is reached before the order is complete; "
                          f"the next would be {next_expected(read_log(mode['log']))}; the summary's outcome is "
                          f"{summ['outcome']}")
    if a.all:
        summ = write_summary(mode, ph)
        say(json.dumps({k: summ[k] for k in ("outcome", "cleared_first_bar", "cleared_S0_S6", "made_data_helps",
                                             "evaluations", "run_log_rows")}))
    say(f"next: {next_expected(read_log(mode['log']))}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
