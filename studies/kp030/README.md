# KP-030 premise study: one-minute bars of the same perpetuals (generation 5, round 1)

A study OUTSIDE the kernel and outside the sandbox, on DEV only (2020-01-01 to 2022-06-30), under the rule and the
data rules KERNEL_PROPOSALS.md fixed in KP-030 before any one-minute file existed here, by the human's direction of
2026-11-29 ("keep looking, in free data"). It asks one question cheaply, before any build: do one-minute bars add
information that a weekly top30 book could use, beyond what the kernel's hourly bars already give? The plan, the
hypotheses, the exact pass rule, the data rules and the guards are in `generations/gen005/PLAN.md`, "PLAN version 1
(round 1: the one-minute premise study, KP-030)", and the coordinator's rulings after it. Those texts rule; this file
only says how to run.

## Rules (from KP-030 and the plan)

- No kernel file is changed. Nothing here is imported by `omr/`. The kernel is CALLED, never copied or patched.
  KP-029's scoring path is REUSED by import, unchanged (`studies/kp029/kp029_eval.py`: stage 1, every reading, the
  screen at 1.85, the corner and control rules, the truncation cuts); `studies/kp029/` is not modified. `omr.sandbox`
  and `omr.evaluate` are never imported or run; nothing is written under `ledger/` or `data/`.
- Perpetual rows only through the kernel's loaders with the `dev_end` ceiling. No ValHandle, no `val_end`, no
  `latest`, no VAL row of any kind.
- One-minute files only of months 2019-12 to 2022-06 (hard-coded; `kp030_minute.url` refuses any other month), stored
  in `_build/kp030_study/m1/<SYMBOL>/` (git-ignored), sha256-checked against their `.CHECKSUM` at download AND at every
  read; minute rows after 2022-06-30 23:59 UTC are dropped on load; a row outside its file's month stops the loader.
- A minute belongs to the hour holding its open time; the pieces of hour t come only from the minutes of hour t; a
  missing minute in a usable hour adds zero volume and a zero return; an hour the kernel does not hold as usable
  stays unknown. The consistency guard: the minutes of an hour must add up to the kernel's hourly quote volume within
  0.1% and end at the hourly close within 0.1%, else the hour is unknown for the minute series.
- Hourly series built from minutes enter the kernel's language through SLOT columns of the perpetual klines table
  (`volume`, `taker_buy_volume`; for H-M3 and its control also `quote_volume`, `taker_buy_quote_volume`), filled by
  the kernel's `UData(loader=...)` argument; each program's map is `kp030_features.SLOT_MAPS[stem]` and its head.
  The controls get the same quantity measured from the kernel's HOURLY bars, served only where the minute series is
  known (coverage matched); their bodies are their hypotheses', line for line.
- Before the first evaluation, `kp030_run.py --coverage` counts the minute data and checks the tripwire (more than
  0.5% of in-play coin-hours unknown for the minute series: stop, report to the coordinator).
- Every evaluation runs the kernel's stage 1 and the study's truncation test (6 fixed + 2 random cuts, perpetual rows
  and minute pieces rebuilt from the rows up to each cut) BEFORE any reading; a run that fails it is VOID. Every
  evaluation, failed ones included, is appended to `run_log.jsonl` (with the sha256 of every study file and of the
  reused KP-029 files) before anything is printed. Budget and order (3 defaults, at most 9 control and corner runs, 2
  in reserve, cap 14) are enforced by `kp030_run.py`.

## Files

| file | what | stage |
|---|---|---|
| `listing_stage0.py` | stage 0: the archive's file LISTINGS (names, sizes, dates); no data file | 0 (run) |
| `listing_stage0.json` | its output | 0 |
| `kp030_minute.py` | ceilings, file format, hash-at-read store, the hourly pieces, the piece cache | both |
| `kp030_features.py` | the slot builder: guard, minute and hourly series, slot maps, the study UData | both |
| `kp030_eval.py` | KP-029's evaluator by import; the truncation test for minute slots; file hashes | both |
| `programs/kp030_hm*.omr` | the three hypotheses H-M1, H-M2, H-M3 | 2 |
| `programs/kp030_cm*.omr` | their controls C-M1, C-M2, C-M3 (hourly measurement, coverage matched) | 2 |
| `kp030_validate.py` | stage 1: three registered programs reproduced through the KP-030 wrapper, no minute data | 1 (run) |
| `validation_stage1.json` | its output (DEV readings already logged) | 1 |
| `kp030_synthetic_tests.py` | stage 1: data-rule, guard, ceiling, store and look-ahead tests on synthetic data | 1 (run) |
| `kp030_download.py` | stage 2: the downloader (`--go`) | 2 only |
| `kp030_run.py` | stage 2: coverage count, one evaluation per call, logged; `--summary` gives the verdict | 2 only |
| `m1_coverage.json` | stage 2: minute data counts and the tripwire, before any evaluation | 2 |
| `run_log.jsonl` | stage 2: every evaluation (created by the first run) | 2 |

## How to run (from the project root; Windows PowerShell)

Stage 1 (done in the stage-1 session):

    .venv\Scripts\python.exe -I studies\kp030\listing_stage0.py --all --all-1h      (stage 0, listings only)
    .venv\Scripts\python.exe -I studies\kp030\kp030_validate.py
    .venv\Scripts\python.exe -I studies\kp030\kp030_synthetic_tests.py
    .venv\Scripts\python.exe -I studies\kp030\kp030_download.py                     (prints the plan; no network)

Stage 2 (only when the coordinator orders it, after stage 1 is committed and on the remote):

    .venv\Scripts\python.exe -I studies\kp030\kp030_download.py --go
    .venv\Scripts\python.exe -I studies\kp030\kp030_run.py --coverage       (counts and tripwire; no book is read)
    (if it prints STOP: report to the coordinator; every evaluation is refused)
    .venv\Scripts\python.exe -I studies\kp030\kp030_run.py kp030_hm1_signed_jumps
    .venv\Scripts\python.exe -I studies\kp030\kp030_run.py kp030_hm2_impact_shock
    .venv\Scripts\python.exe -I studies\kp030\kp030_run.py kp030_hm3_buy_bunching
    then, only for a hypothesis that passed the screen at its default, in this order, stopping at its first failure:
    .venv\Scripts\python.exe -I studies\kp030\kp030_run.py <its control: kp030_cm1_signed_jumps_hourly,
      kp030_cm2_impact_shock_hourly or kp030_cm3_buy_bunching_hourly>
    .venv\Scripts\python.exe -I studies\kp030\kp030_run.py <hypothesis> --label corner08
    .venv\Scripts\python.exe -I studies\kp030\kp030_run.py <hypothesis> --label corner12
    .venv\Scripts\python.exe -I studies\kp030\kp030_run.py --summary

`-I` keeps the interpreter from loading code from the current or the script's folder; every script puts the project
root, its own folder and `studies/kp029` on the path itself. One heavy run at a time, each started with at least
1,000,000 KB of free physical memory and 4,000,000 KB of free commit (checked by the scripts).
