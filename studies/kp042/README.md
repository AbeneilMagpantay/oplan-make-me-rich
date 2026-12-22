# studies/kp042: generation 13, round 1 (KP-042), the published-evidence round

The plan, the rules and (after the freeze) the coordinator's rulings are in generations/gen013/PLAN.md. This folder
holds the study's code and its stage-1 outputs. Nothing here is kernel code; nothing in omr/ imports it; omr.sandbox
and omr.evaluate are never imported; no file is written under ledger/, data/ or any kernel path. Nothing is imported
from studies/kp040 or any other study: the g12 files were COPIED into g13 files and changed only where the two rules
of this side need it (each file's docstring says what).

## Files

| file | what |
|---|---|
| g13_panel.py | as g12_panel, line for line (the loader with the DEV cut, the store, the kernel's membership and masks, the Panel, the arenas); only the made-up worlds are CHANGED: kinds same / combo / turned / flip / trend / revert / wild, a slow volume factor, staggered listings, missing hours |
| g13_signals.py | the two rules and their controls: P1 the learned trend factor (28 indicators, ranks, weekly regressions, an elastic net, fifths), P2 time-series momentum (each coin's own past month, sized by its volatility), C-P1 the past 21-day return, C-P2 always long; the daily bars; the slots G1 to G3 (not filed); hold, late copy and rounding as g12_signals |
| g13_eval.py | as g12_eval (engine call, independent engine, readings, screen S0 to S6, truncation test, hold check); P1 and its follow-ups read from P1's first day; the cuts gain every decision row |
| g13_run.py | the stage-2 entry point, as g12_run (the gate, the chained log, the cap of 14, the outcome, the test switch); the order P1, P2, G1, G2, G3; both spans' first days checked. NOT run on real rows in stage 1 |
| g13_counts.py | counts and times only on the real DEV rows (positions, names, decisions, gross, net, missing history) -> g13_counts_stage1.json |
| g13_harness.py | the engine check on the real DEV rows for eight fixed weight patterns that are not hypotheses, differences only -> g13_harness_stage1.json |
| g13_precheck.py | A the kernel's own in-play matrix and runs against the study's; B the masks rebuilt at every cut the truncation tests can use; C the books rebuilt from data cut at every decision row; D both rules against a slow reference written apart (ref_*) -> g13_precheck_stage1.json |
| g13_synthetic_tests.py | tests on made-up worlds only (T0 to T9) -> g13_synthetic_stage1.json |

Stage 2 adds g13_run_log.jsonl and g13_summary.json. The gated files are g13_panel.py, g13_signals.py, g13_eval.py
and g13_run.py.

## Commands (from the project root; PowerShell; DIR = a folder under the system's temporary folder)

Stage 1 (run). The pre-checks and the tests are split into parts that do not depend on each other; --list names them:

    .venv\Scripts\python.exe -I studies\kp042\g13_counts.py
    .venv\Scripts\python.exe -I studies\kp042\g13_harness.py
    .venv\Scripts\python.exe -I studies\kp042\g13_precheck.py --part NAME --scratch DIR
    .venv\Scripts\python.exe -I studies\kp042\g13_precheck.py --merge --scratch DIR
    .venv\Scripts\python.exe -I studies\kp042\g13_synthetic_tests.py --part NAME --scratch DIR
    .venv\Scripts\python.exe -I studies\kp042\g13_synthetic_tests.py --merge --scratch DIR

Stage 2 (ordered by the coordinator after section 12 of the plan is written and the plan and the gated files are
frozen with their hashes and the kernel line):

    .venv\Scripts\python.exe -I studies\kp042\g13_run.py --plan-sha256 <sha256 of generations/gen013/PLAN.md> --all
    .venv\Scripts\python.exe -I studies\kp042\g13_run.py --plan-sha256 <...> --summary

The test switch (made-up worlds only; reads and writes only DIR):

    .venv\Scripts\python.exe -I studies\kp042\g13_run.py --plan-sha256 <sha256 of DIR\PLAN.md> --all --test-world combo:3 --test-dir DIR

A part of the pre-checks, T7, T9 and every evaluation of stage 2 refuse to start with less than 1,000,000 KB of
physical memory and 4,000,000 KB of commit free. At most three processes side by side; on a busy machine one at a time.

## State after stage 1 (2026-12-23; section 14 of the plan has the details)

- Counts: P1 87 weekly books over 606 days (floor 1.840), P2 monthly books over 791 days (floor 1.611); average net
  0.003 and 0.030. Engine check PASS (8 patterns, 175,104 rows). Pre-checks PASS (A to D). Made-up worlds 87 of 87.
- No reading of any rule exists. No g13_run_log.jsonl and no g13_summary.json exist in this folder.

## The second assistant's slots

G1, G2 and G3 are empty: a run of one raises NotFiled, and the runner logs it "not_filed" (it does not count). They are
filled only when the coordinator says that the two lists may be read together.
