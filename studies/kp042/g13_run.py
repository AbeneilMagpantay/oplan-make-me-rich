"""KP-042, generation 13, round 1: the STAGE 2 entry point. NOT RUN IN STAGE 1 on real rows.

    .venv\\Scripts\\python.exe -I studies\\kp042\\g13_run.py --plan-sha256 <hex> --next      (the one evaluation the
                                                                                           registered order allows)
    .venv\\Scripts\\python.exe -I studies\\kp042\\g13_run.py --plan-sha256 <hex> --all       (every evaluation in order
                                                                                           until complete, then the
                                                                                           summary)
    .venv\\Scripts\\python.exe -I studies\\kp042\\g13_run.py --plan-sha256 <hex> --summary

COPIED from studies/kp040/g12_run.py (not imported) and changed only in: the names and paths of generation 13; the
registered order; the first day of the spans the plan registers (arena T's and, new, P1's), both checked on real rows;
the place of the test switch's folder (under the system's temporary folder instead of _build).
THE GATE. Before it reads any row, every call refuses unless: the sha256 of generations/gen013/PLAN.md equals
--plan-sha256; the plan's section 12 (the coordinator's rulings) holds at least 200 non-space characters besides ANY
line of the form "<token> <64 hex>" (optionally after "- "); the kernel's own recomputed hash
(omr.kernel_lock.kernel_hash) equals the combined hash stored in kernel.lock and the plan holds the line
"kernel_combined <that hash>"; the sha256 of each of g13_panel.py, g13_signals.py, g13_eval.py and g13_run.py stands
on a line of its own as "<file> <sha256>" (optionally after "- "; never a substring of a longer line); and the run
log's chain verifies (every row holds the sha256 of the previous row's line, the first row the plan's sha256).

The registered order (PLAN section 10): P1, P2, G1, G2, G3, each once (a slot that is not filed is logged "not_filed"
and does not count); then the hypotheses whose default clears the first bar (S0 to S3), in DESCENDING order of their
Sharpe after costs at three decimals (ties in the order P1, P2, G1, G2, G3), each in turn: its control (S4, after costs
AND before costs), its late copy (S5), the reading at twice the costs from its own row (S6, no evaluation), its 0.8
corner, its 1.2 corner (S6), stopping at its first failed item, before the next hypothesis begins. At most 14
evaluations (rows with status ok, void or fault): the 15th is refused; if the cap is reached while an evaluation is due,
the runner stops. Nothing is re-run.
The summary's outcome (as g12_run): UNRESOLVED_FAULT if ANY row of the log (every logged row is a due row) is a void
or a fault, even beside a hypothesis that clears everything; else PASS if a hypothesis clears S0 to S6; else
UNRESOLVED_BUDGET if the cap is reached with an evaluation due; else CLOSED once the order is complete; else INCOMPLETE.
Each evaluation: the memory floor; the store of its arena (through the study's loader, DEV cut); the weights; the
truncation test and the hold check (a failure: VOID); the readings through the kernel's engine at the arena's cost,
twice it and zero; the engine check (a failure: VOID); ONE chained row appended to studies/kp042/g13_run_log.jsonl
(flushed, fsynced) before anything is printed. No row of data is ever printed.

TEST SWITCH (stage 1): --test-world KIND:SEED --test-dir DIR swaps the data source for a made-up world
(g13_panel.synthetic_store) and reads the plan from DIR/PLAN.md and writes DIR/g13_run_log.jsonl and
DIR/g13_summary.json; DIR must lie under the system's temporary folder. Under the test switch no stored table can be
read; without it the plan, log and summary paths are the fixed ones above, and the truncation test must have its
registered form.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import tempfile
import time
import traceback
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for p in (str(ROOT), str(HERE)):
    if p not in sys.path:
        sys.path.insert(0, p)

from omr import kernel_lock as KL  # noqa: E402

import g13_eval as EV  # noqa: E402
import g13_panel as G  # noqa: E402
import g13_signals as SG  # noqa: E402

PLAN = ROOT / "generations" / "gen013" / "PLAN.md"
RUN_LOG = HERE / "g13_run_log.jsonl"
SUMMARY = HERE / "g13_summary.json"
TEST_ROOT = Path(tempfile.gettempdir())
CAP = 14
ORDER = ("P1", "P2", "G1", "G2", "G3")
FOLLOW = ("control", "late", "cost2x", "corner08", "corner12")
COUNTED = ("ok", "void", "fault")
GATED_FILES = ("g13_panel.py", "g13_signals.py", "g13_eval.py", "g13_run.py")
PLACEHOLDER = "(written by the coordinator before stage 2)"
SECTION12_MIN = 200
TRUNC_RANDOM_REGISTERED = 300
T_SPAN_START_REAL = "2020-05-01 00:00:00+00:00"   # arena T's first month with a top30 unit (g13_counts_stage1.json)
P1_SPAN_START_REAL = "2020-11-02 00:00:00+00:00"  # the day after P1's first full learning window (same file)
TIME_FIELDS = ("at", "seconds", "memory_kb", "prev_sha256")
HEX = "0123456789abcdef"


class Refused(SystemExit):
    pass


# ---------------------------------------------------------------- gates
def plan_sha256(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def is_hash_line(ln: str) -> bool:
    """As g12_run: ANY line of the form "<token> <64 hex>" (optionally after "- ") is a hash line."""
    s = ln.strip()
    if s.startswith("- "):
        s = s[2:].strip()
    parts = s.split()
    return len(parts) == 2 and len(parts[1]) == 64 and all(c in HEX for c in parts[1].lower())


def section12(text: str) -> list:
    """The non-blank lines of the plan's section 12 (between its heading "## 12." and the next "## " heading),
    without the placeholder line and without any hash line."""
    out, inside = [], False
    for ln in text.splitlines():
        if ln.startswith("## "):
            if inside:
                break
            inside = ln.startswith("## 12.")
            continue
        if inside and ln.strip() and ln.strip() != PLACEHOLDER and not is_hash_line(ln):
            out.append(ln)
    return out


def nonspace_chars(lines: list) -> int:
    return sum(len("".join(ln.split())) for ln in lines)


def plan_has_line(text: str, wanted: str) -> bool:
    """A line that is exactly `wanted`, optionally after "- " (surrounding blanks ignored); never a substring."""
    for ln in text.splitlines():
        s = ln.strip()
        if s.startswith("- "):
            s = s[2:].strip()
        if s == wanted:
            return True
    return False


def kernel_combined() -> str:
    """The combined hash stored in the kernel lock (the value the run log records)."""
    return json.loads((ROOT / "kernel.lock").read_text(encoding="ascii"))["combined"]


def kernel_recomputed() -> str:
    """The kernel's own recomputation of its combined hash from its files (omr.kernel_lock.kernel_hash)."""
    return KL.kernel_hash(ROOT)


def plan_gate(given: str | None, path: Path = PLAN, files_dir: Path = HERE, kernel: str | None = None,
              recomputed: str | None = None) -> str:
    """kernel / recomputed: TESTS ONLY (stand-ins for the lock's stored value and the kernel's recomputation)."""
    if not Path(path).exists():
        raise Refused(f"refused: {Path(path).name} does not exist")
    h = plan_sha256(path)
    if not given or given.strip().lower() != h:
        raise Refused(f"refused: the sha256 of {Path(path).name} is {h}, not the value passed ({given})")
    text = Path(path).read_text(encoding="ascii")
    n12 = nonspace_chars(section12(text))
    if n12 < SECTION12_MIN:
        raise Refused(f"refused: the plan's section 12 (the coordinator's rulings) holds {n12} non-space characters "
                      f"besides its hash lines, fewer than {SECTION12_MIN}")
    kc = kernel_combined() if kernel is None else kernel
    kr = kernel_recomputed() if recomputed is None else recomputed
    if kr != kc:
        raise Refused(f"refused: the kernel's recomputed hash {kr} differs from the lock's stored value {kc}")
    if not plan_has_line(text, f"kernel_combined {kc}"):
        raise Refused(f"refused: the plan holds no line \"kernel_combined {kc}\" (the kernel lock's combined hash now)")
    for name in GATED_FILES:
        fh = hashlib.sha256((Path(files_dir) / name).read_bytes()).hexdigest()
        if not plan_has_line(text, f"{name} {fh}"):
            raise Refused(f"refused: {name} (sha256 {fh}) is not the file the plan lists; a changed file is not run")
    return h


def scrub(text: str) -> str:
    """A traceback without absolute paths (the project root becomes <root>, any other drive path <path>) and in ASCII:
    no file of the study may hold the text of a user's home folder. As g12_run.scrub."""
    t = text.replace(str(ROOT), "<root>").replace(str(ROOT).replace("\\", "/"), "<root>")
    out, i = [], 0
    while i < len(t):
        if i + 2 < len(t) and t[i].isalpha() and t[i + 1] == ":" and t[i + 2] in "\\/":
            j = i
            while j < len(t) and t[j] not in "\"'\n":
                j += 1
            out.append("<path>")
            i = j
            continue
        out.append(t[i])
        i += 1
    s = "".join(out)
    for sep in ("\\", "/"):
        k = s.find(sep + "Users" + sep)
        while k >= 0:
            e = k + 7
            while e < len(s) and s[e] not in "\\/\"' \n":
                e += 1
            s = s[:k] + "<home>" + s[e:]
            k = s.find(sep + "Users" + sep)
    return s.encode("ascii", "replace").decode("ascii")


def line_sha256(line: str) -> str:
    return hashlib.sha256(line.encode("ascii")).hexdigest()


def read_log(path: Path) -> list:
    if not Path(path).exists():
        return []
    return [json.loads(x) for x in Path(path).read_text(encoding="ascii").splitlines() if x.strip()]


def verify_chain(path: Path, plan_h: str) -> int:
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


def _ok(r) -> bool:
    return r is not None and r.get("status") == "ok"


def n_evaluations(rows: list) -> int:
    return sum(1 for r in rows if r.get("status") in COUNTED)


def control_of(h: str) -> str:
    return SG.HYPS[h]["control"]


def follow_up_hyps(rows: list) -> list:
    """The hypotheses whose default clears the first bar, in DESCENDING order of their Sharpe after costs at three
    decimals; ties in the registered order."""
    due = []
    for i, h in enumerate(ORDER):
        d = _row(rows, h)
        if not _ok(d) or not d.get("first_bar", {}).get("pass"):
            continue
        due.append((-(EV.r3(d["reading"]["cost"]["sharpe"]) or 0.0), i, h))
    return [h for _, _, h in sorted(due)]


def item_result(rows: list, h: str, item: str):
    """None when the item's evaluation is not in the log; else (pass, detail)."""
    d = _row(rows, h)
    if item == "cost2x":
        x = EV.s6_cost2x(d["reading"])
        return (bool(x["pass"]), x)
    r = _row(rows, control_of(h)) if item == "control" else _row(rows, h, item)
    if r is None:
        return None
    if not _ok(r):
        return (False, {"status": r.get("status")})
    if item == "control":
        x = EV.s4(d["reading"], r["reading"])
    elif item == "late":
        x = EV.s5(d["reading"], r["reading"])
    else:
        x = EV.s6_corner(r["reading"])
    return (bool(x["pass"]), x)


def next_expected(rows: list):
    """The one evaluation the registered order allows next, or None when the order is complete."""
    for h in ORDER:
        if _row(rows, h) is None:
            return (h, "default")
    for h in follow_up_hyps(rows):
        for item in FOLLOW:
            res = item_result(rows, h, item)
            if res is None:
                return (control_of(h), "default") if item == "control" else (h, item)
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


ITEM_NAMES = {"control": "S4", "late": "S5", "cost2x": "S6_cost2x", "corner08": "S6_corner08",
              "corner12": "S6_corner12"}


def summary(rows: list) -> dict:
    out = {"evaluations": n_evaluations(rows), "cap": CAP, "hypotheses": {}}
    cleared, first_bar = [], []
    for h in ORDER:
        d = _row(rows, h)
        if d is None:
            out["hypotheses"][h] = {"evaluated": False}
            continue
        if d.get("status") != "ok":
            out["hypotheses"][h] = {"status": d.get("status")}
            continue
        fb = d["first_bar"]
        items = {"status": "ok", "sharpe": d["reading"]["cost"]["sharpe"], "first_bar": fb["pass"],
                 "first_failed": fb["first_failed"]}
        ok = bool(fb["pass"])
        if ok:
            first_bar.append(h)
            for item in FOLLOW:
                res = item_result(rows, h, item)
                items[ITEM_NAMES[item]] = None if res is None else res[1]
                ok = res is not None and res[0]
                if not ok:
                    break
        items["cleared_S0_S6"] = bool(ok)
        if ok:
            cleared.append(h)
        out["hypotheses"][h] = items
    nxt = next_expected(rows)
    complete = nxt is None
    faults = [[r.get("run"), r.get("label"), r.get("status")] for r in rows if r.get("status") in ("void", "fault")]
    budget_blocked = (not complete) and n_evaluations(rows) >= CAP
    best = None
    if cleared:
        best = sorted(cleared, key=lambda h: (-(EV.r3(_row(rows, h)["reading"]["cost"]["sharpe"]) or 0.0),
                                              ORDER.index(h)))[0]
    out.update({"cleared_first_bar": first_bar, "cleared_S0_S6": cleared, "best_cleared": best,
                "order_complete": complete, "rows_void_or_fault": faults, "follow_up_order": follow_up_hyps(rows),
                "cap_reached_with_evaluation_due": budget_blocked, "next_due": None if nxt is None else list(nxt)})
    if faults:
        out["outcome"] = "UNRESOLVED_FAULT"           # a due row without a reading gives no outcome, even beside a pass
    elif cleared:
        out["outcome"] = "PASS"
    elif budget_blocked:
        out["outcome"] = "UNRESOLVED_BUDGET"
    elif complete:
        out["outcome"] = "CLOSED"
    else:
        out["outcome"] = "INCOMPLETE"
    return out


# ---------------------------------------------------------------- the data source
def resolve_mode(test_world: str | None, test_dir: str | None) -> dict:
    if (test_world is None) != (test_dir is None):
        raise Refused("refused: the test switch needs both --test-world and --test-dir")
    if test_world is None:
        return {"test": False, "plan": PLAN, "log": RUN_LOG, "summary": SUMMARY, "world": None, "stores": {}}
    d = Path(test_dir).resolve()
    if TEST_ROOT.resolve() not in d.parents and d != TEST_ROOT.resolve():
        raise Refused("refused: the test directory must lie under the system's temporary folder")
    kind, _, seed = test_world.partition(":")
    if kind not in G.SYN_KINDS or not seed.isdigit():
        raise Refused(f"refused: --test-world is KIND:SEED with KIND one of {G.SYN_KINDS}")
    return {"test": True, "plan": d / "PLAN.md", "log": d / "g13_run_log.jsonl", "summary": d / "g13_summary.json",
            "world": (kind, int(seed)), "stores": {}}


def store_for(mode: dict, arena: str) -> G.Store:
    if arena not in mode["stores"]:
        if mode["test"]:
            kind, seed = mode["world"]
            mode["stores"][arena] = G.synthetic_store(arena, kind, seed)
        else:
            st = G.build_store(arena, strict=True)
            if any(st.dropped.values()):
                raise Refused(f"refused: rows after the cut reached the loader {st.dropped}")
            mode["stores"][arena] = st
    return mode["stores"][arena]


def step(mode: dict, ph: str, gate_kw: dict | None = None) -> dict:
    """The next evaluation of the registered order: evaluated, appended (chained), returned."""
    rows = read_log(mode["log"])
    nxt = next_expected(rows)
    if nxt is None:
        raise Refused("refused: the registered order is complete")
    run, label = nxt
    budget_check(rows, run, label)
    t0 = time.time()
    try:
        arena = SG.arena_of(run)
        if arena is None:                                  # a slot that is not filed: no store is needed
            row = EV.evaluate(None, run, label, span_start=G.DEV_START, n_random=EV.TRUNC_RANDOM)
        else:
            st = store_for(mode, arena)
            span = EV.span_of(st, run)
            want = P1_SPAN_START_REAL if run in SG.P1_FAMILY else \
                (T_SPAN_START_REAL if arena == "T" else str(G.DEV_START))
            if not mode["test"] and str(span) != want:
                raise RuntimeError(f"the span of {run} starts {span}, not {want} as the plan registers")
            row = EV.evaluate(st, run, label, span_start=span, n_random=EV.TRUNC_RANDOM)
    except Exception:
        row = {"run": run, "label": label, "status": "fault", "traceback": scrub(traceback.format_exc())[-4000:]}
    row.update({"plan_sha256": ph, "files_sha256": EV.study_hashes(), "versions": EV.versions(),
                "memory_kb": EV.memory_kb(), "test_world": None if not mode["test"] else list(mode["world"]),
                "kernel_combined": kernel_combined(), "at": EV.now_utc(), "seconds": round(time.time() - t0, 1)})
    plan_gate(ph, mode["plan"], **(gate_kw or {}))         # nothing changed while the evaluation ran
    append(mode["log"], row, ph)
    return row


def brief(row: dict) -> dict:
    """What is printed of a row: its status and readings, never a row of data."""
    rd = row.get("reading") or {}
    c = rd.get("cost") or {}
    return {"run": row.get("run"), "label": row.get("label"), "status": row.get("status"),
            "sharpe": c.get("sharpe"), "sharpe_2x": (rd.get("cost2x") or {}).get("sharpe"),
            "sharpe_before_costs": (rd.get("cost0") or {}).get("sharpe"),
            "parts": {p["part"]: p["sharpe"] for p in c.get("parts", [])}, "avg_net": c.get("avg_net"),
            "direction_changes": c.get("direction_changes"), "first_bar": row.get("first_bar", {}).get("pass"),
            "first_failed": row.get("first_bar", {}).get("first_failed"),
            "truncation": (row.get("truncation") or {}).get("pass"), "seconds": row.get("seconds")}


def write_summary(mode: dict, ph: str) -> dict:
    n_rows = verify_chain(mode["log"], ph)
    summ = summary(read_log(mode["log"]))
    summ["run_log_rows"] = n_rows
    summ["chain_verified"] = True
    Path(mode["summary"]).write_text(json.dumps(summ, indent=1, sort_keys=True) + "\n", encoding="ascii",
                                     newline="\n")
    return summ


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="g13_run.py")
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
    if not mode["test"] and EV.TRUNC_RANDOM != TRUNC_RANDOM_REGISTERED:
        raise Refused("refused: the truncation test is not in its registered form")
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
    while True:
        row = step(mode, ph)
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
        say(json.dumps({k: summ[k] for k in ("outcome", "cleared_first_bar", "cleared_S0_S6", "best_cleared",
                                             "evaluations", "run_log_rows")}))
    say(f"next: {next_expected(read_log(mode['log']))}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
