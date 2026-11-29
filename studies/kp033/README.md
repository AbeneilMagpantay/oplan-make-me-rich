# studies/kp033: KP-033 (the aggregate at bar level), stage 0, facts only

A stage of facts ordered by KP-033 (KERNEL_PROPOSALS.md, 2026-11-29; rules in commit 5e05ada before any request)
on the human's idea of trading on the exchanges taken together: which hourly bars of BTC and ETH on venues other
than Binance can be read freely and lawfully from this connection. It evaluates no trading rule. No price or
volume value was printed, written or looked at, and no body of a data service was saved. The report and the
coordinator's rulings are in `notes/kp033_stage0_other_venues_2026-11-29.md`.

Outcome: two venues survive rules R1 to R5 (a Korean spot exchange, won markets; an options and futures venue,
inverse perpetuals in dollars), each with every day of DEV for both coins; a third exchange is blocked on this
connection and the one independent publisher found is closed by R4. A premise study on DEV follows as generation
7, round 1; its plan and code are added here before any series is fetched.

## Scripts of stage 0, in the order they were run

All Python scripts are standard library, run with `-I` from the project's venv. The copies that ran lived under the
git-ignored `_build/kp033_stage0/scripts/`; the copies here differ only in three path lines, so that nothing is
ever written next to them: the request log, saved documents, raw handshake records and the working fact files go
to `_build/kp033_stage0/`.

1. `t1_tls_diag.ps1` (Windows PowerShell 5.1): one TLS handshake per candidate host, judged by the operating
   system's validator, whose verdict is returned unchanged; nothing is sent after the handshake. It refuses the
   history service of KP-032 and the blocked venues. A host that presents the block page is closed.
2. `s0_client.py`: the one HTTP client. User-Agent exactly `data-research-script/1.0`; no key, account, cookie,
   Origin, Referer or contact detail; allowed hosts only; at most 40 requests per data service, at least 5 seconds
   apart; a data request must name a window that ends inside DEV, except two count-only requests per service for
   a recent day, and whole-history files, which are read as a stream; no redirect followed; certificate
   verification never disabled.
3. `d1_docs.py`, `d2_text.py`: terms and interface documentation, saved outside the repository, and their text.
4. `p1_probe.py`: the probes. Of every answer it keeps the status, the number of rows, the first and last time
   stamps and per column the count of values present, then discards the body. Rows of a whole-history file dated
   after 2022-06-30 are dropped at the door and only counted.
5. `s1_log_summary.py`, `s2_presence_check.py`: the summary of the request log and a check of the fact files.

## Fact files kept here (copies of record; counts and time stamps only)

- `facts_upbit.json`, `facts_deribit.json`: per market the daily bars counted, the hourly windows sampled, the
  days present against the days expected, the count-only request for a recent day.
- `facts_cdd.json`: the publisher's files, every DEV hour counted, the rows after DEV only counted.
- `requests_summary.json`: requests by service against the caps.

## Kept out of the repository

Under `_build/kp033_stage0/`: the request log and the refusal record, the saved documents (including the two
terms texts the coordinator read in a browser), and the raw records of the handshakes, which hold this machine's
resolved addresses and certificate stores.

## Generation 7, round 1: the premise study on DEV (appended; the stage-0 files above are unchanged)

The plan, the hypothesis, the pass rule, the data rules, the margin and the guards are in `generations/gen007/PLAN.md`
(version 1) and the coordinator's rulings after it; those texts rule. Unit core (the BTC and ETH perpetuals of
Binance); the kernel's interpreter, stage 1 and core engine are called from outside (omr.pipeline), the venues are
served through two slot columns of the kernel's own core frames; omr.sandbox and omr.evaluate are never run and no
ledger row is written. New files, all standard library plus the project's numpy and pandas:

| file | what | stage |
|---|---|---|
| `g7_client.py` | wrapper of `s0_client.py` (imported, not changed): log in `_build/kp033/`, caps Upbit 250, Deribit 56, two endpoints | 2 |
| `g7_fetch.py` | the fetch plan (234 Upbit, 48 Deribit requests, nothing after 2022-06-30 23:00 UTC); `--go`; `--recheck` (revision check) | 2 only |
| `g7_venues.py` | parsing of the venue bodies, the ceiling, the store of raw bodies under `_build/kp033/raw/` | 2 |
| `g7_fields.py` | the aligned fields: the margin (venue hour h from kernel row h + 1), as of at most 6 hours, the slot maps | 1, 2 |
| `g7_eval.py` | the core sandbox's calls and readings, S0 to S6, the truncation test, the tripwire from masks | 1, 2 |
| `g7_run.py` | `--harness` (ruling C7), `--coverage` (counts and the tripwire), one evaluation per call into `run_log.jsonl`, `--summary` | 2 only |
| `g7_synthetic_tests.py` | tests on made-up series only (alignment, margin, won rate, truncation, tripwire, control B, harness, budget) | 1 (run) |
| `programs/kp033_h1_venue_gap*.omr` | H1, control A (`_ctl`), control B (`_ctlx`, stage 1b), its stale copy (study programs, never strategies) | 2 |
| `g7_harness_stage1b.json` | stage 1b: the harness on the kernel's DEV frames with made-up slots (a logged program's readings) | 1b |

Stage 1b (done): `.venv\Scripts\python.exe -I studies\kp033\g7_run.py --harness-made-up` (no venue data).

Stage 2, in this order, only when the coordinator orders it (generations/gen007/PLAN.md, section 13):

    .venv\Scripts\python.exe -I studies\kp033\g7_fetch.py --go
    .venv\Scripts\python.exe -I studies\kp033\g7_run.py --harness           (STOP on any difference)
    .venv\Scripts\python.exe -I studies\kp033\g7_run.py --coverage          (STOP above 10%: report)
    .venv\Scripts\python.exe -I studies\kp033\g7_run.py kp033_h1_venue_gap
    then, only if it met S0 to S3, in order and stopping at the first failed item:
    .venv\Scripts\python.exe -I studies\kp033\g7_run.py kp033_h1_venue_gap_ctl       (control A)
    .venv\Scripts\python.exe -I studies\kp033\g7_run.py kp033_h1_venue_gap_ctlx      (control B, if H1 beat A by 1.000)
    .venv\Scripts\python.exe -I studies\kp033\g7_run.py kp033_h1_venue_gap_stale     (if H1 beat B by 1.000)
    .venv\Scripts\python.exe -I studies\kp033\g7_run.py kp033_h1_venue_gap --label corner08
    .venv\Scripts\python.exe -I studies\kp033\g7_run.py kp033_h1_venue_gap --label corner12
    .venv\Scripts\python.exe -I studies\kp033\g7_fetch.py --recheck         (STOP on any difference)
    .venv\Scripts\python.exe -I studies\kp033\g7_fetch.py --recheck --second   (only if H1 survives S0 to S6, >= 24 h later)
    .venv\Scripts\python.exe -I studies\kp033\g7_run.py --summary

Raw bodies stay under `_build/kp033/` (git-ignored) and are never committed; committed after stage 2: `run_log.jsonl`,
`g7_coverage.json`, `g7_harness.json`, `g7_revision_check.json` (readings and counts, no data).

## Outcome of generation 7, round 1 (appended by the coordinator, 2026-11-30)

Stage 2 ran once, in the order above. H1 failed the screen at S2 (DEV Sharpe after costs -0.056 against 1.500), so
no control, stale copy or corner was run: `run_log.jsonl` has one row. The harness check, the coverage count, the
truncation test and the revision check passed (`g7_harness.json`, `g7_coverage.json`, `g7_revision_check.json`).
There is no survivor: the study is closed with no pass, and KP-033 with it. The report is
`generations/gen007/REPORT.md`; the run log of stage 2 is section 14 of `generations/gen007/PLAN.md`.

The raw bodies, the request log (292 rows) and the manifests stay under `_build/kp033/` (about 20 MB, git-ignored);
they are the only copy of what the run read. The condition on the two exchanges' terms (no live use of either
input before the question is settled; STATE.md, decision 22) stays on record for any later study on these inputs.
