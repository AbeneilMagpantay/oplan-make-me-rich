# studies/kp040: generation 12, round 1 (KP-040), the invention round for the alt coins

The plan, the rules and (after the freeze) the coordinator's rulings are in generations/gen012/PLAN.md. This folder
holds the study's code and its stage-1 outputs. Nothing here is kernel code; nothing in omr/ imports it; omr.sandbox
and omr.evaluate are never imported; no file is written under ledger/, data/ or any kernel path. Nothing is imported
from studies/kp039 or any other study: the loader, the store and its cut, the kernel's membership and the in-play mask,
the Panel, the engine call, the independent engine, the screen, the truncation test, the hold check of a whole-book
target, the gate, chain and summary of the runner, the counts, the engine check and the pre-checks were COPIED from
studies/kp039 (g11_*.py) into g12_*.py and changed only where generation 12 asks (each file's docstring says what).

## Files

| file | what |
|---|---|
| g12_panel.py | as g11_panel (the loader with the DEV cut, the store, the kernel's membership and masks, the Panel, the arenas); made-up worlds CHANGED: the top30 changes from month to month, a coin listed late and one delisted, kinds same / idio / style / breakout |
| g12_signals.py | the three hypotheses and their controls: H1 the dump bounce (the day-trading setup: take the other side of an alt's hour that moved at least 5 times its usual residual size against the other alts, for a day), H2 the alt factor against BTC followed for 72 hours after its 72-hour move reaches 2 times its own scale, H3 the break of a one-week range on heavy volume followed for a day; the per-name event book; the slots G1 to G3 (not filed) |
| g12_eval.py | as g11_eval (engine call, independent engine, readings, screen, truncation test); S4 after AND before costs; the cuts gain 22:00 and 23:00 of each month's last day; event_check, the row-level check of the event books |
| g12_run.py | the stage-2 entry point: the gate (plan hash; 200 characters in section 12 besides any "<token> <64 hex>" line; the kernel's recomputed hash equal to the lock's and on the plan's kernel line; the gated files' hashes; the chain), the order H1, H2, H3, G1, G2, G3 then the follow-ups, the cap of 14, the outcome (a fault anywhere gives UNRESOLVED_FAULT, even beside a pass); the test switch. NOT run on real rows in stage 1 |
| g12_counts.py | counts and times only on the real DEV rows (trigger rows, entries, hours held, from each rule's signal; no return of any position) -> g12_counts_stage1.json |
| g12_harness.py | the engine check on the real DEV rows for six fixed weight patterns that are not hypotheses, differences only -> g12_harness_stage1.json |
| g12_precheck.py | the kernel's own in-play matrix and its own runs of the fixed patterns against the study's; the masks rebuilt at every cut the truncation test will use -> g12_precheck_stage1.json |
| g12_synthetic_tests.py | tests on made-up worlds only (T0 to T8) -> g12_synthetic_stage1.json |

Stage 2 adds g12_run_log.jsonl and g12_summary.json. The gated files are g12_panel.py, g12_signals.py, g12_eval.py
and g12_run.py.

## Commands (from the project root; PowerShell)

Stage 1 (run):

    .venv\Scripts\python.exe -I studies\kp040\g12_counts.py
    .venv\Scripts\python.exe -I studies\kp040\g12_harness.py
    .venv\Scripts\python.exe -I studies\kp040\g12_precheck.py
    .venv\Scripts\python.exe -I studies\kp040\g12_synthetic_tests.py

Stage 2 (ordered by the coordinator after section 12 of the plan is written and the plan and the gated files are
frozen with their hashes and the kernel line):

    .venv\Scripts\python.exe -I studies\kp040\g12_run.py --plan-sha256 <sha256 of generations/gen012/PLAN.md> --all
    .venv\Scripts\python.exe -I studies\kp040\g12_run.py --plan-sha256 <...> --summary

The test switch (made-up worlds only; writes only under _build/kp040):

    .venv\Scripts\python.exe -I studies\kp040\g12_run.py --plan-sha256 <sha256 of DIR\PLAN.md> --all --test-world idio:3 --test-dir _build\kp040\<DIR>

## The second assistant's three (stage 1b)

G1, G2 and G3 are the second assistant's three inventions (notes/gen012_inventions_gemini.md, sha256
d53c60a7e50c8d132db2ec6af1595508e11edc93831fee05a6ad6d10b5ca1655, 11414 bytes), ruled readable by the coordinator and
coded word for word in g12_signals.py (g_timer, band_z, spread_z, quantile_signal, g_signal, g_weights, build_gtimer)
with the controls its text names: C-G1 (the coin's USD price), C-G2 (the minimum-volume coin in ETH's place), C-G3
(ETH's USD price). G1 and G2 trade in arena T, G3 in arena E (ETH against BTC). The row-level check of their timers is
g12_eval.timer_check_g. Made-up worlds for them: "band" (G1), "ethlead" (G2), "ethtrend" (G3). The registered order is
H1, H2, H3, G1, G2, G3.
