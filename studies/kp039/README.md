# studies/kp039: generation 11, round 1 (KP-039), the premise study of the human's idea that BTC's move is the signal for trading the alt coins, at horizons under a week

The plan, the rules and (after the freeze) the coordinator's rulings are in generations/gen011/PLAN.md. This folder
holds the study's code and its stage-1 outputs. Nothing here is kernel code; nothing in omr/ imports it; omr.sandbox
and omr.evaluate are never imported; no file is written under ledger/, data/ or any kernel path. Nothing is imported
from studies/kp036 or studies/kp038: the loader (load_table, cut_rows, kernel_reader, T, DevCutError), the store and
its cut, the kernel's membership and the in-play mask, the Panel, window_clean, rank_weights, the engine call, the
truncation test, the memory floor and file hashes were COPIED from g9_panel.py, g9_signals.py and g9_eval.py, and the
gate, chain and summary of the runner from g10_run.py, then adapted (each file's docstring says what).

## Files

| file | what |
|---|---|
| g11_panel.py | the loader (the kernel's load_raw under "dev_end", then the study's own cut at 2022-06-30 23:00 before anything else touches a frame); the store (arena T: every crypto perpetual for the kernel's membership, the panel tables of the names ever in top30 plus BTC and ETH; arena E: BTC and ETH); the kernel's membership and top30 in-play mask; the Panel (usable, fresh funding, closes, any kline field, the engine arrays); the arenas' masks and arena T's span; made-up worlds for the tests and the runner's test switch |
| g11_signals.py | the event books: the trigger (BTC's hourly log return at least k times its RMS over the W hours before), the decision rows, the targets of H1 (alts in BTC's direction), H2 (extreme fifths against the shock-hour residual to BTC) and H3 (ETH against BTC in BTC's direction), the hold of H hours, the late copy (720 hours), the corners, the controls driven by the coins' own bars; the second assistant's timer rules G1 and G2 and their controls (stage 1b) |
| g11_eval.py | the kernel's universe engine called as kp036 called it, an independent units-and-cash computation of the same book (the engine check), the readings at the arena's cost, twice it and zero, the calendar-year parts, the screen S0 to S6 as functions, the truncation test, the row-level hold check, one evaluation, the memory floor, file hashes |
| g11_run.py | the stage-2 entry point: the gate (plan hash, at least 200 characters in section 12, the kernel_combined line, the gated files' hashes on lines of their own, the log's chain), the order H1, H2, H3, G1, G2 then the follow-ups in descending order of Sharpe, the cap of 14, the chained run log, the summary (PASS, UNRESOLVED_FAULT, UNRESOLVED_BUDGET, CLOSED); the test switch. NOT run on real rows in stage 1 |
| g11_counts.py | counts and times only on the real DEV rows (no return of any coin but BTC's own trigger series, no return of any book) -> g11_counts_stage1.json |
| g11_harness.py | the engine check on the real DEV rows for six fixed weight patterns that are not hypotheses, differences only -> g11_harness_stage1.json |
| g11_synthetic_tests.py | tests on made-up worlds only (T0 support, T1 to T8) -> g11_synthetic_stage1.json |
| g11_counts_stage1.json, g11_harness_stage1.json, g11_synthetic_stage1.json | stage-1 outputs |

Stage 2 adds g11_run_log.jsonl and g11_summary.json. The gated files are g11_panel.py, g11_signals.py, g11_eval.py
and g11_run.py.

## Commands (from the project root; PowerShell)

Stage 1 (run):

    .venv\Scripts\python.exe -I studies\kp039\g11_counts.py
    .venv\Scripts\python.exe -I studies\kp039\g11_harness.py
    .venv\Scripts\python.exe -I studies\kp039\g11_synthetic_tests.py

Stage 2 (ordered by the coordinator after section 12 of the plan is written and the plan and the gated files are
frozen with their hashes and the kernel line):

    .venv\Scripts\python.exe -I studies\kp039\g11_run.py --plan-sha256 <sha256 of generations/gen011/PLAN.md> --all
    (or --next, one evaluation at a time)
    .venv\Scripts\python.exe -I studies\kp039\g11_run.py --plan-sha256 <...> --summary

The test switch (made-up worlds only; writes only under _build/kp039):

    .venv\Scripts\python.exe -I studies\kp039\g11_run.py --plan-sha256 <sha256 of DIR\PLAN.md> --all --test-world delay:3 --test-dir _build\kp039\<DIR>

## The second assistant's hypotheses (stage 1b)

G1 and G2 are the second assistant's two hypotheses (notes/gen011_hypotheses_gemini.md, sha256
9511b06862a20acfd075a81560ea44bbc326334a402836c0f56d9cb4f63b97e1, 8009 bytes), ruled readable by the coordinator and
coded word for word in g11_signals.py (k_return, k_imbalance, basket_imbalance, timer, timer_weights, build_timer) with
their controls C-G1 (ETH's own closes) and C-G2 (the basket's mean of each alt's own imbalance). The row-level check of
their timer is g11_eval.timer_check. The registered order is H1, H2, H3, G1, G2. Stage 1b's made-up worlds carry
volume and taker-buy volume (g11_panel.flow_of) and a "flow" kind (the coins follow BTC's one-sided taker flow).
