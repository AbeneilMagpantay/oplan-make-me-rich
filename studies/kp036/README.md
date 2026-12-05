# studies/kp036: generation 9, round 1 (KP-036), the premise study of the corner the kernel leaves out

The plan, the rules and the coordinator's rulings are in generations/gen009/PLAN.md. This folder holds the study's
code and its stage-1 outputs. Nothing here is kernel code; nothing in omr/ imports it; omr.sandbox and omr.evaluate
are never imported; no file is written under ledger/, data/ or any kernel path.

## Files

| file | what |
|---|---|
| g9_panel.py | the loader (the kernel's load_raw under "dev_end", then the study's own cut at 2022-06-30 23:00 before anything else touches a frame), the store, the kernel's activity / usable (S3) / funding freshness (R2) / monthly membership, the bands top30, next30 and arenaB (ranks 61 and below), arena A (hours 168 to 2159 after the first active bar; the fixed rename map; relistings keep the first life), the engine arrays |
| g9_signals.py | the registered books H1, G1 (the second assistant's hypothesis 1), H3, H4, H5 (H2 kept in code, struck by ruling 1a) and the controls C-L, C-G1, C-M, C-S, at their defaults, corners and stale copies; the weekly decision, the hold rule, the minimums and the factor min(1, k/10) of ruling 1; the tripwire count from masks only |
| g9_eval.py | the engine path (the kernel's omr.engine.run_block_u on whole-span arrays, the kernel's uweights), the readings at 30 and 60 bps from the same weights (and 12.5 bps for controls), the screen S0 to S6, the study's truncation test, the memory floor, file hashes |
| g9_run.py | the stage-2 entry point: refuses unless the sha256 of PLAN.md equals --plan-sha256, section 12 holds no placeholder, the plan lists the sha256 of g9_panel.py, g9_signals.py, g9_eval.py and g9_run.py, and the run log's chain verifies; the tripwire (--coverage, written once); the budget of 14 and the registered order in the chained g9_run_log.jsonl; each evaluation's truncation test (every DEV decision row and 8 more cuts) and row-level hold check; nothing re-run; --summary. NOT run in stage 1 |
| g9_counts.py | the count-only membership script of R2 (counts and names; no price, return, funding rate or signal) -> g9_counts_stage1.json |
| g9_harness.py | the harness check of D3 on the kernel's own top30 unit -> g9_harness_stage1.json |
| g9_synthetic_tests.py | synthetic tests on made-up worlds only (66 checks) |
| g9_counts_stage1.json | stage-1 output of g9_counts.py |
| g9_harness_stage1.json | stage-1 output of g9_harness.py |

Stage 2 adds g9_coverage.json, g9_run_log.jsonl and g9_summary.json.

## Commands (from the project root; PowerShell)

Stage 1 (run):

    .venv\Scripts\python.exe -I studies\kp036\g9_synthetic_tests.py
    .venv\Scripts\python.exe -I studies\kp036\g9_counts.py
    .venv\Scripts\python.exe -I studies\kp036\g9_harness.py

Stage 2 (ordered by the coordinator after the plan with its rulings and this folder are on the remote):

    .venv\Scripts\python.exe -I studies\kp036\g9_run.py --plan-sha256 <sha256 of generations/gen009/PLAN.md> --coverage
    .venv\Scripts\python.exe -I studies\kp036\g9_run.py --plan-sha256 <...> H1      (then G1, H3, H4, H5)
    (then, only as the runner allows: the control C-L / C-G1 / C-M / C-S, <hyp> --label stale, --label corner08,
     --label corner12)
    .venv\Scripts\python.exe -I studies\kp036\g9_run.py --plan-sha256 <...> --summary

## Memory floor

Heavy steps (g9_harness.py, every g9_run.py step): at least 1,000,000 KB physical and 4,000,000 KB commit available,
else the step is refused and nothing runs. Light steps (g9_counts.py, g9_synthetic_tests.py): 600,000 KB of each.

## Constants set by the coordinator's rulings (stage 1b, before any reading)

- g9_signals.MIN_RANK = 10 (every arena), g9_signals.MIN_BASKET = 4 in arena A and 10 elsewhere, and every basket
  book times min(1, k / 10) (ruling 1).
- g9_signals.STRUCK_HYPS = g9_run.STRUCK = ("H2",) (ruling 1a).
- g9_run.S4_CONTROL_RATE = "r12.5" (ruling 2).
- g9_run.DEFAULTS = H1, G1, H3, H4, H5 (the order of the first readings and of the follow-ups).
