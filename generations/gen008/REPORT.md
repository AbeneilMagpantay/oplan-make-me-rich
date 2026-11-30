# Generation 8 - REPORT (one part per round; round 1: PLAN version 1, the premise study of the aggregate of trades, unit core)

Generation 8 runs on the kernel sealed on 2026-11-26 (semantic 7d923e7e2375986d; G6 0.05 in unit core, 0.10 in unit
top30), unchanged. It opened on the human's words of 2026-11-30, "okay check more", after KP-034 had closed with no
venue usable and he had been told that its list of six had been the coordinator's own. KP-035 then found two venues
other than Binance whose free public histories of trades may and can be read through his own tunnel, and ordered
this round: a premise study on DEV, outside the sandbox, under the pass rule fixed in KP-034 before any request
(KERNEL_PROPOSALS.md, the entries of 2026-11-30). Each part is the researcher's text for its round, saved by the
coordinator after its gate, followed by the coordinator's own part.

# Round 1 (PLAN version 1, one hypothesis on the aggregate signed flow of two other venues, unit core)

## Sources
- generations/gen008/PLAN.md: PLAN version 1 (sections 1 to 11), the coordinator's rulings (12 and 14) and stage 1b
  (13), as pre-registered in 18ba0f0, with section 15 appended (the stage-2 run log, the amendments (none), the
  round's reading and the DEV observations; 72,505 bytes, sha256 7cb7b58e4bf5b454...; the 58,038 bytes
  above section 15 unchanged, sha256 8bf621061ff4fb61...).
- studies/kp035/g8_*.py and programs/ as committed in 18ba0f0 (unchanged: the ten study files hash to what the run
  logged), and the outputs g8_door.json, g8_harness.json, g8_coverage.json, g8_run_log.jsonl (one row) and
  g8_revision_kraken.json (HTX's revision check was not run: see below). No raw file of a venue was kept: each was reduced to hourly sums
  on the way; the sums, the request and route logs and the manifests are under _build/kp035/ (git-ignored).
- No returns file, no trial detail file and no calibration file was read; no sandbox or evaluator run was made and
  no ledger row written; no VAL number exists for anything of this round.

## The premise and the rule, as fixed in advance
- The premise (KP-034): the signed flow (who took: buying or selling) of BTC and ETH on venues other than Binance,
  added together, adds to what the Binance tape already says; tested on DEV in unit core. The two venues KP-035
  left: one venue's coin-margined perpetuals (daily files of trades) and a spot venue's pairs (one whole-history
  archive).
- The rule (KP-034; the screen of RESEARCH_PLAYBOOK 8c as generation 6 made it exact; plan sections 2, 12 and 14): S0
  stage 1 passes and the run is not liquidated; S1 |avg net| <= 0.200; S2 DEV Sharpe after costs >= 1.500; S3 the
  2020, 2021 and 2022H1 Sharpes each above 0; S4 at least 1.000 above its CONTROL, the same program on the kernel's
  own unmodified frames (Binance's own flow); S5 a copy lagged 30 days under half; S6 both corners above 0; S7 the
  coordinator's reading. At most 5 evaluations of the 14 allowed, in a fixed order, the hypothesis first and the
  control only after the bar is met, nothing re-run, the sign never turned. No survivor: the study closes with no
  pass.
- The data rules: a venue hour enters one full hour after it closed; an hour no venue covers is unknown and a flow
  is never carried forward; the aggregate is of the venues that contribute at the hour, each in units of its own
  trailing activity; the counts at the door (more than 5% of the days of 2020-07-01 to 2022-06-30 missing, or a gap
  over 14 days, puts a venue out and ends the study); a tripwire at 10% of decisions without input; the truncation
  test before every reading; the harness check before the first reading; two revision checks; no file dated after
  2022-06-30 named, and the archive read as a stream that stops at the first row past DEV.

## What was run
- One hypothesis of the three the rule allows, H1 kp035_h1_flow_follow: each day, the taker-buy share of the two
  venues' trading against its own four-week norm, followed on Binance, each coin alone (defaults m 3, n 28, k 2.0).
  The sign is the continuation sign of two published studies of other markets at a horizon of days. Eight other
  constructions were not registered (plan section 5).
- The fetch, through the human's own tunnel (39 route checks, each "own"; switched by nobody but him): 1,793 requests
  in part A, inside the caps (HTX 1,687 of 2,200; the archive 8 of 80; the spot venue's interface 20 of 30; route 78
  of 600), never less than 5.03 seconds apart on a host; the only answers other than success were the 8 expected
  "not found" of the search for HTX's first file.
  - The archive: of its 1,706 entries the two pairs were found by the name rule; 1.28 GB of its 28.5 GB were read by
    ranged requests; each reading stopped at the first row at or after 2022-07-01 00:00 UTC, and the few thousand
    rows decoded with it were counted and dropped. Rows kept from 2019-11-01: 31.6 million (BTC) and 24.4 million
    (ETH).
  - HTX: its first files are dated 2020-03-25 (BTC) and 2020-04-03 (ETH); 1,647 files were read (6.8 GB), 1,645
    kept; every kept file has six columns and no bad line; the 24 checksum files of the revision sample all agree.
  - A FAULT OF THE CLIENT, reported and not mended: two files came back short with a status of success and no
    error (the client did not compare the bytes received with the length announced). The zip check caught both;
    nothing of them entered; they count as two missing days. They were not fetched again.
- The counts at the door (R3), days present of the 730 from 2020-07-01 to 2022-06-30: HTX 729 for BTC and 729 for
  ETH (the two short files), longest gap one day; the spot venue 730 and 730. Both venues in; R6 met.
- The spot venue's revision check, before any evaluation: 19,129 trades of its archive inside DEV compared with the
  same trades from its public interface by trade number: all equal.
- The harness check: with the real venue fields in the slot columns the study's runner reproduced the logged run
  gen006_wick_rejection in every one of ten readings (DEV Sharpe 0.21889640994261533, equal to the last digit).
- Coverage: none of H1's 912 daily decisions lacked its input; the tripwire was not set. Decisions resting on one
  venue only, by the strict count of ruling G14: 90 (BTC) and 99 (ETH) in 2020, a quarter of that year, none after;
  under one half, so the 2020 row is not one venue's.
- ONE evaluation: H1 at its defaults. The truncation test passed on 8 cuts.
- Not run: the control, the stale copy and the two corners (each due only after the step before it passed).
- HTX's revision check (part B): NOT RUN. It was started two hours after the sampled files' first read, as
  ordered; its route check failed four times, once on a name lookup failure of this machine and then because the
  second of the two neutral route services answered every request with "too many requests" (HTTP 429), while the
  tunnel was on and the first service gave the human's own country. By the stop rule a refusal is reported, not
  mended, and the route check was not changed after the pre-registration, so the coordinator stopped the step.
  No file was re-read. It could not have changed the verdict (there is no survivor); that is said, not used as
  the reason.

## Result
| | DEV Sharpe after costs | avg net | avg gross | costs | funding paid | dir. ch. | 2020 | 2021 | 2022H1 | first failed |
|---|---|---|---|---|---|---|---|---|---|---|
| H1 kp035_h1_flow_follow | -0.360 | -0.004 | 0.219 | 0.105 | 0.015 | 602 | -0.771 | -0.679 | 0.845 | S2 |

Net return over DEV -0.207; maximum drawdown 0.329; 1,269 rebalances. S0 and S1 passed; S2 and S3 failed.

## The verdict and what the rule says
There is no survivor of S0 to S6: by the rule fixed in KP-034 the study closes with no pass. No counted trial
follows and M stays at 6.

## What must NOT be concluded
- That other venues' flow holds nothing at any horizon: one construction, one default and one DEV period were read,
  decided once a day with an hour's margin, on two venues that are small beside Binance.
- That the mirror is a finding: the book lost before costs as well (by simple addition about a tenth of equity over
  DEV, which is not a Sharpe), and fading the flow would be a flipped reading of this DEV.
- Anything about the venues that could not be used (KP-034), or about liquidations: neither was in the data.
- That the data failed: they were complete for a daily rule; the spot venue's revision check came back equal,
  and every checksum of HTX's sample agreed at its first read (its later re-read was not run).

## DEV observations (the researcher's; NOT hypotheses)
- Following the two venues' combined taker-buy share, against its own four-week norm, lost on DEV: -0.360 after
  costs; by year -0.771 (2020), -0.679 (2021) and +0.845 (2022H1). The average gross of 0.219 says the shock
  seldom reached full size; the average net was about zero.
- Costs were 0.105 of equity, about half of the loss of 0.207: before costs it lost too (about 0.10 over two and
  a half years by simple addition; not a Sharpe and not a finding).
- What it says: at a horizon of days, the other venues' net taker buying did not lead Binance's perpetuals on
  DEV, as the daily order-flow evidence of other markets would have it.
- What it does not say: anything about minutes or hours, other venues or instruments, trade sizes, order types
  or liquidations, or another construction or default. One construction, one default and one period were read,
  and the control was never due.
- The mirror: fading the flow would be a flipped reading of this DEV, not a discovery; by the same addition it
  would have earned about nothing after costs.
- The data were near complete: the spot venue had every DEV day for both pairs and matched its own interface on
  19,129 of 19,129 trades; HTX had every day from its first files except the two short reads; 2020 rested on the
  spot venue alone for 90 (BTC) and 99 (ETH) of 366 decisions on the strict count; no decision of H1 lacked its
  input, so coverage decided nothing.
- HTX's files from 2020-03 to 2021-07 were written as a batch in 2021-07: no revision check could show what was
  shown live then.
- WEAK: one period, one default, one hypothesis; nothing here is a parameter recommendation.

# Round 1 closed, generation 8 closed: the human's idea at trade level found nothing; the search stays over as set up (written by the coordinator, 2026-12-01)

The gate. The plan's pre-registered text (commit 18ba0f0) is unchanged and section 15 stands below it. The ten
study files hash to what the run-log row carries, and git shows no change to a committed file: the code that ran
is the code pre-registered. The coordinator recounted the request log with a script of its own (hosts, caps,
pace, no file dated after 2022-06-30, no start after it), and read the run-log row, the door, the harness, the
coverage and the spot venue's revision record itself, and the route log of the step that was not run. No ledger row was written and no kernel file changed; the lock
verifies, sealed. No price or size value of a venue is in a committed file, and the human's place is named in
none.

The rule. A survivor needs a DEV Sharpe after costs of at least 1.5 among other things, and the one registered
hypothesis read -0.360, positive in one of the three DEV years. No hypothesis survives; no control, stale copy or
corner was due; S7 is not reached; no counted trial follows. KP-035 IS CLOSED. M stays at 6.

What the coordinator adds.
- It did not come near, like every screen since generation 3, and it lost before costs as well. The estimate said
  to the human before the run was under 1 chance in 100.
- The cost: a day of the human's switching of tunnels and of two workers' time, 8 GB read over three and a half
  hours, seven seconds of evaluation; nothing paid, no account, no block passed by anyone but the human on his own
  connection.
- The two short files are a fault of the study's client, found by the study's own checks and counted as the rule
  says. They cannot have changed the verdict (one day of 730 for each coin on one venue, the other venue covering
  it). The lesson is for the form: a body is compared with its announced length (LESSONS 119).
- A quarter of 2020's decisions rest on the spot venue alone, because the other venue's files begin in late March
  and early April 2020. That was ruled before any file was read (G4, G14) and is under the bound.
- Splitting the stage at the decisive reading put the result before the human within minutes of its existence,
  while the fixed wait of the last revision check ran afterwards (LESSONS 104 applied; 120).
- The last revision check could not run because a free third-party service the route check relied on began to
  refuse; the guard held, and the step was stopped rather than mended (LESSONS 123).
- What was not tested stays untested: the trades of the large venues that are blocked in his place (one closed by
  its own terms, one without early files), and liquidations anywhere. A paid history is his decision (STATE.md,
  decision 20), advised against at this account size.

Generation 8 is closed with it: 1 evaluation of 14, outside the sandbox; 0 sandbox runs; 0 of 5 counted submissions.

Where the project stands. Eighty-seven ideas have been screened or scored (nineteen in unit core, sixty-eight in
unit top30), six of them in counted trials; none passed, and none came close on held-back data. The human's idea of
trading on the exchanges taken together has now been read at bar level (generation 7: -0.06) and at trade level
with the two venues that may be used (this round: -0.36). THE SEARCH FOR AN EDGE, AS SET UP, STAYS OVER. His words
of 2026-11-30 were carried out to the end of what they covered and order nothing further; the coordinator looks
for no further venue by its own choice. The kernel stays sealed and usable: an idea or a data source of his, more
capital, or a changed goal (decision 10) is taken up as before. Ending the project is his decision. None of his
money belongs in any rule tested here.

The kernel's full test suite is run at this close, as the playbook asks; its result is recorded in STATE.md.
