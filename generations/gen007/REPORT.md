# Generation 7 - REPORT (one part per round; round 1: PLAN version 1, the premise study of the human's idea at bar level, unit core)

Generation 7 runs on the kernel sealed on 2026-11-26 (semantic 7d923e7e2375986d; G6 0.05 in unit core, 0.10 in unit
top30), unchanged. It opened on the human's words of the evening of 2026-11-29 ("aggr trading", "aggregate", "i
think aggr trading is the one" and, on the block, "we need proxy or something or a vpn"), read as an idea and a
data source he brings: trading on the exchanges taken together. KP-032 closed the tool he named at a stage of
facts; KP-033 found two venues other than Binance whose hourly bars of BTC and ETH this connection reaches
lawfully, and ordered this round: a premise study on DEV, outside the sandbox, under a pass rule fixed before any
request (KERNEL_PROPOSALS.md, the entries of that evening). Each part is the researcher's text for its round,
saved by the coordinator after its gate, followed by the coordinator's own part.

# Round 1 (PLAN version 1, one hypothesis on the gap between venues, unit core)

## Sources
- generations/gen007/PLAN.md: PLAN version 1, the coordinator's rulings (section 12) and stage 1b (section 13), as
  pre-registered in 08643f3 (35,007 bytes, sha256 61167d210fec4917...), with section 14 appended (the stage-2 run
  log, the amendments (none), the round's reading and the DEV observations; 43,431 bytes, sha256
  9c9ea72e34a4b174...).
- studies/kp033/ as committed in 08643f3 (unchanged) and its outputs g7_harness.json, g7_coverage.json,
  run_log.jsonl (one row) and g7_revision_check.json. Raw bodies, the request log and the manifests are under
  _build/kp033/ (git-ignored).
- No returns file, no trial detail file and no calibration file was read; no sandbox or evaluator run was made and
  no ledger row written; no VAL number exists for anything of this round.

## The premise and the rule, as fixed in advance
- The premise (KP-033): the hourly bars of BTC and ETH on two other venues, a Korean spot exchange (won markets)
  and an options and futures venue (inverse perpetuals in dollars), add to what the Binance tape already says;
  tested on DEV in unit core.
- The rule (KP-033; the screen of RESEARCH_PLAYBOOK 8c as generation 6 made it exact; plan sections 2 and 12): S0
  stage 1 passes and the run is not liquidated; S1 |avg net| <= 0.200; S2 DEV Sharpe after costs >= 1.500; S3 the
  2020, 2021 and 2022H1 Sharpes each above 0; S4 at least 1.000 above EACH of two controls (A: Binance's own ratio
  against its 28-day average; B: Binance's own index ratio in the venues' place); S5 a copy lagged 30 days under
  half; S6 both corners above 0; S7 the coordinator's reading. At most 6 evaluations of the 14 allowed, in a fixed
  order, nothing re-run, the sign never turned. No survivor: the study closes with no pass.
- The data rules (plan sections 6 and 7): a venue hour enters one full hour after its bar closed; as of at most 6
  hours, else unknown; a tripwire at 10% of decisions without input; the truncation test before every reading; a
  revision check at the end, not before two hours after the first fetch.

## What was run
- One hypothesis, H1 kp033_h1_venue_gap: the other venues' ETH/BTC price (the geometric mean of the two venues'
  ratios; the won rate cancels inside the won venue's own ratio) over Binance's at the same hour, its daily mean
  against its own four-week norm, held as a daily pair on Binance (long the coin the other venues price richer,
  short the other), net zero.
- The fetch: 282 requests (234 and 48), each answered 200, none retried, at least 5.2 seconds apart, every window
  inside 2019-11-01 00:00 to 2022-06-30 23:00 UTC. Bars kept: 23,323 and 23,321 on the won markets (29 and 30 of
  the 21,888 DEV hours without a bar) and 23,352 on each perpetual (none missing).
- The harness check (ruling C7): with the real venue fields in the slot columns, the study's runner reproduced the
  logged run gen006_wick_rejection in every one of ten readings (DEV Sharpe 0.21889640994261533, equal to the last
  digit).
- Coverage: the venue gap is known on all 21,888 DEV rows (31 filled as of, never more than 6 hours back); H1's
  decisions without input 0 of 912; the tripwire was not set.
- ONE evaluation: H1 at its defaults (m 3, n 28, k 2.0), 6.7 seconds; the truncation test passed on 8 cuts.
- Not run: control A, control B, the stale copy and the two corners (each due only after the step before it passed).
- The revision check, two hours and one minute after the first request: 10 windows re-read (10 more requests, 292
  in all: 240 of a cap of 250 and 52 of 56), 5,200 bars compared, every field equal, no hour in one fetch only.

## Result
| | DEV Sharpe after costs | avg net | avg gross | costs | funding paid | dir. ch. | 2020 | 2021 | 2022H1 | first failed |
|---|---|---|---|---|---|---|---|---|---|---|
| H1 kp033_h1_venue_gap | -0.056 | 0.000 | 0.307 | 0.116 | -0.010 | 388 | -0.090 | 0.041 | -0.299 | S2 |

Net return over DEV -0.030; maximum drawdown 0.146; 1,348 rebalances. S0 and S1 passed; S2 and S3 failed.

## The verdict and what the rule says
There is no survivor of S0 to S6: by the rule fixed in KP-033 the study closes with no pass. No counted trial
follows and M stays at 6.

## What must NOT be concluded
- That other venues hold nothing: one construction, one default and one DEV period were read, on hourly bars.
- That the data failed: they were complete for a daily rule and came back unchanged on the re-read.
- That the mirror is a finding: betting that Binance moves away from the other venues would be a flipped reading
  of this DEV (ruling C2).
- Anything about minutes, trades, the split into buying and selling, or liquidations: none of them was in the data.

## DEV observations (the researcher's; NOT hypotheses)
- Costs (0.116 of equity over DEV) exceeded the loss (0.030): by simple addition the book was slightly positive
  before costs, which is not a Sharpe and not a finding. The average gross of 0.307 says the shock seldom reached
  full size.
- The coverage file's field "control_b_decisions_lost_to_index_gaps" counts control B's 19 warm-up decisions (the
  kernel's index bars begin 2019-12-23 11:00, so its norm is complete from 2020-01-20); no index hour is missing
  inside DEV. The name is wrong and the count is right; control B was never run.
- WEAK: one DEV period, one default, one hypothesis; nothing here is a parameter recommendation.

# Round 1 closed, generation 7 closed: the human's idea at bar level found nothing; the search stays over as set up (written by the coordinator, 2026-11-30)

The gate. The plan's pre-registered prefix (35,007 bytes, commit 08643f3) is unchanged and section 14 stands below
stage 1b (114 lines added, none removed). The eleven study files hash to what the harness record and the run-log
row carry, and git shows no change to a committed file under studies/kp033/: the code that ran is the code
pre-registered. The request log was recounted by a script of the coordinator's own after the decisive run and
again after the revision check: 292 requests, to the two allowed hosts only, each answered 200, inside the caps,
never less than 5.2 seconds apart within a service, no window after 2022-06-30 23:00 UTC, the revision check's
ten requests after the two-hour mark. The coordinator read the run-log row, the harness record, the coverage
record and the revision record itself. No ledger row was written and no kernel file changed; the lock verifies,
sealed. No price or volume value of a venue is in a committed file.

The rule. A survivor needs a DEV Sharpe after costs of at least 1.5 among other things, and the one registered
hypothesis read -0.056, positive in one of three DEV years. No hypothesis survives; no control, stale copy or
corner was due; S7 is not reached; no counted trial follows. KP-033 IS CLOSED. M stays at 6.

What the coordinator adds.
- It did not come near, like every screen since generation 3. The estimate said to the human before the run was
  under 1 chance in 100.
- It was the cheap kind of no: an evening of a researcher's time, half an hour of slow requests and seven seconds
  of evaluation; nothing paid, no account, no route past the block.
- Of the two things added at the gate, control B (Binance's own index ratio, to hold the perpetuals' premium) was
  never needed, and the harness check is what makes the "no" believable: the result is the rule's and not the
  runner's. It is added to the form of a premise study (RESEARCH_PLAYBOOK 10).
- The constructions considered and not registered (the won market's premium over the dollar venues; the dollar
  venue against Binance directly; the venues' share of volume; H1 with one venue at a time) stay unregistered:
  outside evidence gave them no sign before the data were seen, and after this result any of them would be shaped
  on DEV.
- What the human's idea reads in the tool he named, the trades and liquidations of many exchanges, was NOT tested:
  it has no free history (KP-032), and the exchanges that would supply it are blocked on this connection by a
  government order, which is not passed. A paid history is his decision (STATE.md, decision 20), advised against
  at this account size.
- Process: the stage's last step had a fixed wait of two hours, the researcher reports at the end, and the
  coordinator's wake-up was set after the wait; so the decisive reading lay on disk for an hour before the human
  was told, and at the wake-up the coordinator first took the wait for a stall (corrected within minutes; nothing
  ran early or twice). LESSONS 104.

Generation 7 is closed with it: 1 evaluation of 14, outside the sandbox; 0 sandbox runs; 0 of 5 counted submissions.

Where the project stands. Eighty-six ideas have been screened or scored (eighteen in unit core, sixty-eight in unit
top30), six of them in counted trials; none passed, and none came close on held-back data. THE SEARCH FOR AN EDGE,
AS SET UP, STAYS OVER. The human's words of the evening of 2026-11-29 were carried out to the end of what they
covered (two stages of facts and this one study, by lawful free routes) and order nothing further. The kernel
stays sealed and usable: an idea or a data source of his, more capital, or a changed goal (decision 10) is taken
up as before. Ending the project is his decision. None of his money belongs in any rule tested here.

The kernel's full test suite is run at this close, as the playbook asks; its result is recorded in STATE.md.
