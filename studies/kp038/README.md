# studies/kp038: generation 10, round 1 (KP-038), the premise study of the human's idea that 45 days of BTC are enough because more data can be made from them

The plan, the rules and (after the freeze) the coordinator's rulings are in generations/gen010/PLAN.md. This folder
holds the study's code and its stage-1 outputs. Nothing here is kernel code; nothing in omr/ imports it; omr.sandbox
and omr.evaluate are never imported; no file is written under ledger/, data/ or any kernel path. Nothing is imported
from studies/kp036: the loader (load_table, cut_rows, kernel_reader, T, DevCutError), the gate and chain of the
runner, the memory floor and the file hashes were COPIED from g9_panel.py, g9_run.py and g9_eval.py and adapted.

## Files

| file | what |
|---|---|
| g10_panel.py | the loader (the kernel's load_raw under "dev_end", then the study's own cut at 2022-06-30 23:00 before anything else touches a frame); the table of BTCUSDT on the DEV grid (open, high, low, close, volume, gap flag, funding rate and settlement flag as the kernel's assemble_frame builds them, the kernel's liquidation ratios, hour, gap and body); the pieces (192 warm rows, 20 pieces of 1080 rows); made-up worlds for the tests and the runner's test switch |
| g10_rules.py | the rule family (five numbers L, d, theta, k, e), the starting draws and children, the fitness (fused positions, engine and daily Sharpe over a learning set), the loop of one piece; the seeds |
| g10_make.py | made paths: B1 (reshuffle of 72-row blocks), B2 (imitation: drift and a mean-reverting volatility on redrawn shocks, as the coordinator ruled in stage 1b), B3 (the second assistant's volatility-normalised IAAFT surrogate, coded from notes/gen010_method_gemini.md in stage 1c) |
| g10_engine.py | the array engine: the kernel's core engine for one name, the same operations in the same order; the daily Sharpe of a whole-day run |
| g10_eval.py | learning sets, the arm's walk-forward, the joined account's positions, the yardsticks C and H, the late copy and corners, the scoring through the kernel's own core engine and statistics, the screen S0 to S6, the truncation test, the memory floor, file hashes |
| g10_run.py | the stage-2 entry point: the gate (plan hash, at least 200 characters in section 12, the kernel_combined line, the gated files' hashes on lines of their own, the log's chain), the registered order C, H, A, B1, B2, B3 and the follow-ups in descending order of Sharpe, the cap of 14, the chained run log, the summary (PASS, UNRESOLVED_FAULT, UNRESOLVED_BUDGET, the closes); the test switch. NOT run on real rows in stage 1 |
| g10_counts.py | counts and times only on the real DEV rows -> g10_counts_stage1.json |
| g10_harness.py | the engine check on the real DEV rows, differences only -> g10_harness_stage1.json |
| g10_synthetic_tests.py | tests on made-up worlds only (T0 support, T1 to T8) -> g10_synthetic_stage1.json |
| g10_counts_stage1.json, g10_harness_stage1.json, g10_synthetic_stage1.json | stage-1 outputs |

Stage 2 adds g10_run_log.jsonl and g10_summary.json.

## Commands (from the project root; PowerShell)

Stage 1 (run):

    .venv\Scripts\python.exe -I studies\kp038\g10_synthetic_tests.py
    .venv\Scripts\python.exe -I studies\kp038\g10_counts.py
    .venv\Scripts\python.exe -I studies\kp038\g10_harness.py

Stage 2 (ordered by the coordinator after section 12 of the plan is written and the plan and the gated files are
frozen with their hashes):

    .venv\Scripts\python.exe -I studies\kp038\g10_run.py --plan-sha256 <sha256 of generations/gen010/PLAN.md> --next
    (repeat --next, or --all for the whole registered order and the summary)
    .venv\Scripts\python.exe -I studies\kp038\g10_run.py --plan-sha256 <...> --summary

The test switch (stage 1 only; made-up world, files under _build/kp038 only):

    .venv\Scripts\python.exe -I studies\kp038\g10_run.py --plan-sha256 <sha256 of DIR\PLAN.md> --all --test-world noise:401 --test-dir _build\kp038\DIR

## Gated files

g10_panel.py, g10_rules.py, g10_make.py, g10_engine.py, g10_eval.py, g10_run.py: the runner refuses unless each
file's sha256 appears in the plan's text as "<file> <sha256>".

## Memory floor

Every step: at least 600,000 KB physical and 600,000 KB commit available, else nothing runs (one market only).
