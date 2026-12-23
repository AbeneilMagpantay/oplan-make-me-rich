# studies/kp042: generation 13, round 1 (KP-042), the published-evidence round

The plan, the rules and (after the freeze) the coordinator's rulings are in generations/gen013/PLAN.md. This folder
holds the study's code and its stage-1 outputs. Nothing here is kernel code; nothing in omr/ imports it; omr.sandbox
and omr.evaluate are never imported; no file is written under ledger/, data/ or any kernel path. Nothing is imported
from studies/kp040 or any other study: the g12 files were COPIED into g13 files and changed only where the round's
rules need it (each file's docstring says what).

## Files

| file | what |
|---|---|
| g13_panel.py | as g12_panel, line for line (the loader with the DEV cut, the store, the kernel's membership and masks, the Panel, the arenas); only the made-up worlds are CHANGED: kinds same / combo / turned / flip / trend / revert / wild and, from stage 1b, pairs / apart / cross / fall |
| g13_signals.py | the four rules and their controls. This side's: P1 the learned trend factor (28 indicators, ranks, weekly regressions, an elastic net, fifths), P2 time-series momentum (each coin's own past month, sized by its volatility), C-P1 the past 21-day return, C-P2 always long. The second assistant's (stage 1b, below version 1's last line): G1 hourly distance pairs, G2 five days after a crossing of two averages, C-G1 pairs drawn at random, C-G2 always long. G3 is not filed |
| g13_eval.py | as g12_eval (engine call, independent engine, readings, screen S0 to S6, truncation test, hold check); P1 and its follow-ups read from P1's first day; the cuts gain every decision row; pairs_check and crossover_check, the row-level checks of G1 and G2 (stage 1b) |
| g13_run.py | the stage-2 entry point, as g12_run (the gate, the chained log, the cap of 14, the outcome, the test switch); the order P1, P2, G1, G2, G3; both spans' first days checked. NOT run on real rows in stage 1; unchanged in stage 1b |
| g13_counts.py | counts and times only on the real DEV rows (positions, names, pairs, decisions, gross, net, missing history) -> g13_counts_stage1.json |
| g13_harness.py | the engine check on the real DEV rows for ten fixed weight patterns that are not hypotheses, differences only -> g13_harness_stage1.json |
| g13_precheck.py | A the kernel's own in-play matrix and runs against the study's; B the masks rebuilt at every cut the truncation tests can use; C the books rebuilt from data cut at every decision row, and their row-level checks; D the rules against slow references written apart (ref_*) -> g13_precheck_stage1.json |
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

## State after stage 1b (2026-12-23; section 14 of the plan has the details)

- P1, P2, G1 and G2 are coded, each with its control, late copy and two corners. G3 is empty: a run of it raises
  NotFiled, and the runner logs it "not_filed" (it does not count).
- P1 is read over 606 days (floor 1.840), the others over 791 (floor 1.611). The counts, the engine check, the
  pre-checks and the tests on made-up worlds were all made on the final files; each output holds their hashes.
- No reading of any rule exists. No g13_run_log.jsonl and no g13_summary.json exist in this folder.
