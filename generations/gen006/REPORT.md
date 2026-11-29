# Generation 6 - REPORT (one part per round; round 1: PLAN version 1, one wide screen of symmetric timing in unit core)

Generation 6 runs on the kernel sealed on 2026-11-26 (semantic 7d923e7e2375986d; G6 0.05 in unit core, 0.10 in unit
top30), unchanged. It opened under the human's word "continue" of 2026-11-29, given after he was told the bar, the
money, the advice to stop and what that word would order (KERNEL_PROPOSALS.md, the last entry of that date): the one
step the meta-review of 2026-11-29 named, a single screen of symmetric timing rules on BTC and ETH in unit core, at
about 1 chance in 100, after which the same word orders nothing more. Each part is the researcher's text for its
round, saved by the coordinator after its gate, followed by the coordinator's own part.

# Round 1 (PLAN version 1, one wide screen of symmetric timing rules on BTC and ETH, unit core)

## Sources
- generations/gen006/PLAN.md: PLAN version 1 and the coordinator's rulings, as pre-registered in e6c8a20 (42,639
  bytes, sha256 36f6f5df03c44d89...), with the stage-2 run log, the amendments (none to the rule; one correction of
  fact), the round's reading and the DEV observations appended (51,440 bytes, sha256 d86727f8b14db978...).
- The 24 programs strategies/gen006_*.omr as committed in e6c8a20 (unchanged): eight ideas, eight controls, eight
  stale copies; the three files of C-01 were not run (ruling 1).
- ledger/sandbox_log.jsonl rows 96 to 102 (the seven runs of this round); the session's scratch outputs
  gen006_r1/run_01_mark_dislocation.txt to run_07_impact_asymmetry.txt (each run's full printed output) and
  gen006_r1/append_log.py (the script that built the run log and the reading from them).
- No returns file, no trial detail file, no calibration file, nothing under data/ was read; no evaluator run; no VAL
  number exists for anything of this round.

## The order and the rule, as fixed in advance
- The order (RESEARCH_PLAYBOOK 8c; KERNEL_PROPOSALS.md, entry of 2026-11-29 "continue"): 8 to 10 symmetric (long and
  short) timing ideas on BTC and ETH in unit core, at most two per mechanism class, none a mirror or close relative of
  a logged core run, each with its sign, defaults, bar check with the finish line, regime exposure and outside
  evidence; one default sandbox run each on DEV.
- The rule, fixed in the meta-review before any idea was written and made exact in PLAN section 3 and the
  coordinator's rulings, all on the remote before the first run: S0 stage 1 passes and the run is not liquidated;
  S1 |avg net| <= 0.200; S2 DEV Sharpe >= 1.500; S3 the 2020, 2021 and 2022H1 Sharpes each above 0 (a missing row or
  a Sharpe at or below 0 fails); then S4 at least 1.0 above a control holding the idea's average exposure constant
  on its known rows; S5 a copy of its own weights lagged 30 days under half its DEV Sharpe; S6 both joint G5 corners
  (every param at 0.8, every param at 1.2) above 0; S7 the coordinator's reading; at most ONE counted trial. No
  survivor: the arena is closed. Budget after ruling 1: seven default runs, at most four more per default survivor,
  at most 24 in all.
- Struck before any run (ruling 1): C-01 gen006_premium_shock, the time-series form of gen002_premium_shock, a top30
  rule whose DEV reading is known (about 1.70 before costs, under the 2.5 asked of a parent) and whose family earned
  about nothing before costs in VAL.

## What was run
- Seven default sandbox runs, in the registered order C-02 to C-08, each `.venv\Scripts\python.exe -m omr.sandbox
  strategies\gen006_<idea>.omr` with no `--set` and no `--quick`, one at a time after a memory check (about 6.7
  million KB physical and 18.4 million KB virtual free at every start). Each passed the kernel's stage 1 (25 truncation
  cuts, at least 20 DEV direction changes); none was liquidated; no kernel fault, no refusal, no memory wait.
- No default survived S0 to S3, so no control, stale copy or corner was due: 7 runs of the 24 allowed. Nothing was
  re-run and no program, default, sign or item was changed after the first run.
- Before the first run: `git log -1` e6c8a20; the lock and the ledger verified; the sandbox log at 95 rows; the plan
  42,639 bytes with the registered sha256. After: the sandbox log at 102 rows; the lock and the ledger verify; the
  plan's prefix unchanged (checked before and after the append).

## Result
| idea (class; sign) | dir. ch. | avg gross | avg net | costs | DEV SR | 2020 | 2021 | 2022H1 | first failed |
|---|---|---|---|---|---|---|---|---|---|
| C-02 mark_dislocation (forced flow; long under the mark) | 372 | 0.291 | 0.000 | 0.087 | -0.357 | -0.000 | -0.958 | 0.180 | S2 |
| C-03 ticket_flow (informed flow; follow large tickets) | 582 | 0.402 | -0.197 | 0.103 | -1.098 | -1.539 | -1.775 | 1.880 | S2 |
| C-04 volume_reversal (fade heavy-volume moves) | 431 | 0.394 | 0.102 | 0.066 | -1.047 | -0.885 | -0.780 | -2.050 | S2 |
| C-05 wick_rejection (long net lower wicks) | 358 | 0.642 | 0.338 | 0.248 | 0.219 | 0.517 | 0.436 | -1.007 | S1 |
| C-06 skew_fade (short right skew) | 198 | 0.555 | 0.150 | 0.060 | -0.681 | -0.376 | -0.753 | -1.281 | S2 |
| C-07 session_split (follow the US session) | 505 | 0.418 | -0.003 | 0.354 | 0.339 | 1.890 | -0.184 | -1.380 | S2 |
| C-08 impact_asymmetry (long effective buying) | 140 | 0.589 | -0.013 | 0.086 | -0.239 | -0.205 | -0.140 | -0.569 | S2 |

Costs of equity over DEV at 7.5 bps per side; avg net and avg gross in equity units over all DEV hours; benchmark (long
BTC and ETH half each) DEV Sharpe 0.925 in every run. Every idea also failed S3: none was positive in all three DEV
years. C-05 also failed S2.

## The verdict and what the rule says
No idea survived the screen. Six failed S2 first (DEV Sharpes -1.098 to 0.339 against a floor of 1.5; the best, C-07,
1.8 standard errors under it), one failed S1 first (C-05, avg net 0.338), and all seven failed S3. S4 to S6 were not
reached. By the rule fixed in advance, the arena of symmetric timing rules on BTC and ETH in unit core, in this form, is
CLOSED. No counted trial follows; M is unchanged at 6. By the entry that ordered this round, the search now has no step
left that the coordinator can name.

## What must NOT be concluded
- "BTC and ETH cannot be timed" is not established. Seven constructions were tested, at their defaults, on 2.5 years of
  DEV that hold one regime and its reversal, with inputs from the kernel's own fields. Trend, breakout and momentum were
  excluded by design because they are logged core runs (generations 0 and 1), not because they were re-tested here.
- C-07's 0.339 and C-05's 0.219 are not near misses: C-07 earned in 2020 only, C-05 leaned long (0.53 of its gross)
  and lost in 2022H1, and both are far under the floor. A rule descended from either would need a parent at 2.5
  before costs.
- C-04, C-06 and C-08 lost in every DEV year; that is not evidence for their mirrors. DEV is spent for them, as for the
  earlier bets against pressure in top30.
- The control, the stale copy and the corners were never run, so nothing is known about how those items would have
  behaved; C-01 was struck on the descended-rule bar, not on a reading, and nothing is known of it.
- The screen reads neither G8 (the extended perps) nor G2 or G4; and a DEV screen kills, it does not select (review
  1.7). A pass would have been a candidate, not a result; the fail is the cheaper kind of no.

## After the round
M = 6, Tier 1: 0, pool 0 of 5. Generation 6: 7 sandbox runs, 0 of 5 counted submissions. Eighty-five ideas have now been
screened or scored (seventeen in unit core, sixty-eight in unit top30; the six study hypotheses counted among the latter
as before), six of them in counted trials; none Tier 1. The plan's pre-registered prefix of 42,639 bytes is unchanged
(checked before and after the append). Changed in the project by this round: generations/gen006/PLAN.md (appended) and,
by the seven sandbox runs, ledger/sandbox_log.jsonl and ledger/HEAD.json; the 24 programs are unchanged. Ruling 7 (the
filing of a counted trial as ledger generation 3) was not needed.

## Requests to the coordinator
- LESSONS.md entries proposed for review (numbering from 87):
  - 87. In unit core on DEV, seven pre-registered symmetric timing ideas on BTC and ETH (the last price against the
    mark price, taker flow by ticket size, volume-conditioned reversal, daily wick asymmetry, realized skewness of
    hourly returns, the US session against the other hours, the price impact of buying against selling) met one screen
    fixed in the meta-review before any idea was written, and none came near it: DEV Sharpes after costs -1.098 to
    0.339 (mean -0.409, spread 0.57, about chance), none positive in all three DEV years; one also failed the exposure
    item (avg net 0.338). An eighth registered idea (the premium shock) was struck before any run as descended from the
    top30 premium family. Generation 6 PLAN run log, round 1, runs 1 to 7; no trial id. WEAK: DEV only, one default
    each; under the rule fixed in advance the core arena of symmetric timing is closed.
  - 88. A centred or direction-neutral input did not make a neutral book: two of the seven leaned about half their
    gross to one side over DEV (the wick asymmetry long, avg net 0.338 of gross 0.642; the flow-by-ticket product
    short, -0.197 of 0.402), and their year rows followed the lean (long: positive in 2020 and 2021, -1.007 in 2022H1;
    short: the reverse). The exposure item caught one and passed the other at -0.197 against 0.2. Read the average
    exposure; do not assume it from the construction. Round 1, runs 2 and 4. WEAK; PROCESS.
  - 89. Yardstick: daily-decided continuous books in unit core cost 0.060 to 0.354 of equity over DEV at 7.5 bps per
    side (0.11 to 0.85 per unit of average gross). On the plan's own volatility assumption the drags were about 0.06 to
    0.22 for six books, at or under their registered estimates, and about 0.48 for the session split (a difference of
    two daily parts), twice its estimate. Round 1, runs 1 to 7. WEAK as a number; a design yardstick.
  - 90. Process: the one step the meta-review named was run as ordered and closed by its rule in one day: plan and
    programs on the remote before any run, one idea struck by ruling before any run, seven default runs of the 24
    allowed, no control, stale copy or corner reached, no counted trial. Eighty-five ideas have been screened or scored
    (seventeen in unit core), six in counted trials; none Tier 1. With the screen closed, the search has no step left
    that the coordinator can name; what would reopen it is the human's (an idea or a source of his, more capital, a
    changed goal). PROCESS.
- A correction of fact to PLAN version 1 (recorded in the appended amendments; no rule touched): section 3.4 and R8
  say a late start would show as fewer days in the sandbox's year rows. It does not: the year rows count every DEV
  day, flat days included (366, 365 and 181 in every run). A late start shows only inside a year's return and Sharpe.
- C-02's 2020 row printed a Sharpe of -0.000 (return -0.046); it was read as at or below 0 under ruling 4 (R8).
- No kernel defect was seen. Every run took under a few minutes; nothing was refused.
- To commit (the coordinator's gate): generations/gen006/PLAN.md (appended), ledger/sandbox_log.jsonl and
  ledger/HEAD.json (the seven sandbox rows); the report text above for generations/gen006/REPORT.md.

# Round 1 closed, generation 6 closed: the one screen found nothing and the search is over as set up (written by the coordinator, 2026-11-29)

The gate. The plan's pre-registered prefix (42,639 bytes, commit e6c8a20) is unchanged and the stage-2 parts stand
below the rulings (51,440 bytes; 90 lines added, none removed). The 24 programs are the registered ones (git shows
no difference under strategies/). The sandbox log went from 95 to 102 rows and its chain verifies; the trial
ledger is at 12 rows as before (no evaluator run); the lock verifies, sealed. The coordinator read the seven rows
itself: the seven registered ideas C-02 to C-08, each at its defaults with the kernel's full stage 1, none of the
struck C-01's files, DEV Sharpes -0.357, -1.098, -1.047, 0.219, -0.681, 0.339 and -0.239. They are the
researcher's table.

The rule, as fixed in the meta-review before any idea was written and made exact before any run: a survivor
needs a DEV Sharpe of at least 1.5 among other things, and the best of the seven read 0.339. No idea survives; no
control, stale copy or corner was due; no counted trial follows. The arena of symmetric timing rules on BTC and
ETH in unit core is CLOSED. M stays at 6.

What the coordinator adds.
- Nothing came near, as with every screen since generation 3: the seven read -0.41 on average with a spread of
  0.57, about what no edge gives after costs. None was positive in all three DEV years.
- The round cost a researcher's afternoon for the plan and about two minutes of machine time for the seven runs.
  It was the cheap kind of no, and it was known to be likely: the estimate said to the human before he ordered
  it was about 1 chance in 100.
- One ruling mattered and one did not. C-01 was struck before any run as the time-series form of a top30 rule
  whose family had failed in VAL; nothing is known of it and nothing is claimed. Ruling 7 (how a counted trial
  would have been filed, the evaluator accepting only ledger generation 2 or 3) was never needed; it stays on
  record for any later round.

Generation 6 is closed with it: 7 sandbox runs of 60, 0 of 5 counted submissions.

Where the project stands. Eighty-five ideas have been screened or scored (seventeen in unit core, sixty-eight in
unit top30), six of them in counted trials; none passed, and none came close on held-back data. The meta-review
of 2026-11-29 answered that the goal is not reachable as set up, and the one step it named has now been run and
closed. THE SEARCH FOR AN EDGE, AS SET UP, IS OVER. The human's word "continue" has been carried out to the end
of what it ordered; as he was told beforehand, the same word now orders nothing, because the coordinator has no
step left to name. The kernel stays sealed and usable: an idea or a data source of his, more capital, or a
changed goal (decision 10) is taken up as before. Ending the project is his decision. None of his money belongs
in any rule tested here.

The kernel's full test suite is run at this close, as the playbook asks; its result is recorded in STATE.md.
