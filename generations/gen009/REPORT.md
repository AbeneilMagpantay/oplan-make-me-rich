# Generation 9 - REPORT (one part per round; round 1: PLAN version 3, the premise study of the corner the kernel leaves out, KP-036)

Generation 9 runs on the kernel sealed on 2026-11-26 (combined d09812fdec752a17, semantic 7d923e7e2375986d), unchanged.
It opened on the human's words "continue go test it" (2026-12-06, about 02:45), read by the coordinator as the order
for the one test debate 01 had proposed: a premise study on DEV only of the corner of the stored Binance data that
the kernel leaves out by construction (KERNEL_PROPOSALS.md, KP-036). This part is the researcher's text for round 1;
the coordinator's part follows after its gate.

# Round 1 (PLAN version 3; five hypotheses in two arenas: contracts in their 7th to 90th day, and seasoned contracts ranked 61 and below)

## Sources
- generations/gen009/PLAN.md, version 3 with the coordinator's rulings in section 12, frozen at 06:50 on 2026-12-06
  and committed as abf94c8; sha256 1b9cbbe2a44d4d55d6e312a6b88d4eebd51225a4077cef21c0c6aac90fd169b5, passed to every
  call and logged in every row.
- studies/kp036/ as committed in abf94c8: the four gated files (g9_panel.py 441bf571..., g9_signals.py a3d35bdb...,
  g9_eval.py 5ffa522c..., g9_run.py 034e3bec...; listed in section 12 and checked by the runner before every call),
  and the stage-2 outputs g9_coverage.json (sha256 2f1d90dd...), g9_run_log.jsonl (5 rows, chained; dcf8ded4...) and
  g9_summary.json (55d74ece...). No file of the study and no line of the plan changed after the freeze.
- No ledger file was read or written; no sandbox or evaluator run; no VAL number exists for anything of this round.
  Rows after 2022-06-30 23:00 that reached the study's loader: 0 at every call (klines, funding, mark).

## The premise and the rule, as fixed in advance
- The premise (KP-036): the corner the kernel leaves out holds something the kernel's units cannot reach. ARENA A:
  contracts from their 7th to their 90th day after the first active bar (renames and relistings are not listings).
  ARENA B: contracts seasoned and active by the kernel's own rules and ranked 61 or below by its own ranking; its span
  is 2021-03-01 to the end of DEV (487 days), from its first month with at least ten members.
- The screen (plan section 9; S0 to S7 of 8c as generation 6 made them exact, with KP-036's adaptations): S0 at least
  20 direction changes on DEV, not liquidated, the study's truncation test and hold check passed; S1 |avg net| <=
  0.200; S2 DEV Sharpe at 30 bps per side >= 1.500 (arena A) or >= 2.053 (arena B: 1.5 x sqrt(912 / 487)), AND the
  Sharpe of the same weights at 60 bps > 0; S3 the 2020, 2021 and 2022H1 rows (arena A) or 2021H1, 2021H2 and 2022H1
  (arena B) each above 0; S4 at least 1.000 above the same rule on the kernel's top30 unit (at 12.5 bps); S5 a copy
  lagged 720 hours under half; S6 both corners above 0; S7 the coordinator's reading. The corner as a whole: fewer than
  two hypotheses through S0 to S6 and it is CLOSED FOR GOOD.
- The rulings that shaped the list (section 12): rank books need ten names in every arena, so no ranking can be read
  in arena A (H2 struck); arena A is read through two basket books of at least four names, each scaled by
  min(1, k / 10); costs 30 bps per side on every leg, hedge legs included; funding as stored; the kernel's own
  activity, freshness, membership, weight rule and engine.

## What was run (every g9_run.py call, in order; local time +08:00, 2026-12-06; each with --plan-sha256 1b9cbbe2...)
| # | call | start | end | exit | what it did |
|---|---|---|---|---|---|
| 1 | --coverage | 06:52:14 | 06:52:50 | 0 | the tripwire, from masks only: not set |
| 2 | H1 | 06:52:57 | 06:54:17 | 0 | evaluation 1 (row 1 of the log) |
| 3 | G1 | 06:54:25 | 06:55:45 | 0 | evaluation 2 |
| 4 | H3 | 06:55:51 | 06:57:22 | 0 | evaluation 3 |
| 5 | H4 | 06:57:31 | 06:58:52 | 0 | evaluation 4 |
| 6 | H5 | 06:58:59 | 07:00:22 | 0 | evaluation 5; the runner printed "next: None" |
| 7 | --summary | 07:00:28 | 07:00:32 | 0 | 5 rows, chain verified, order complete |

- Free memory before each call: 4.7 to 5.7 million KB physical, 10.2 to 10.9 million KB commit (floor 1,000,000 and
  4,000,000). Nothing was waited for, refused, re-run or forced.
- The coverage counts (g9_coverage.json): H1, G1 and H4 0 of 70 decisions of arena B's span without a cross-section
  (tradable members per decision: mean 50.7, min 16); H3 and H5 13 of 131 DEV decisions (9.9%; minimum four names;
  mean 12.8, min 0). As forecast in stage 1b. "stop": false.
- FIVE evaluations, the five registered defaults. Every one: status ok; the study's truncation test on 136 cuts (the
  6 fixed cuts, every weekly decision row of DEV and 2 random hours), all equal bit for bit, in 57.5 s (H1), 58.5 s
  (G1), 68.6 s (H3), 59.3 s (H4) and 60.4 s (H5); the row-level hold check on 24,816 rows, 0 differing, 0.2 s each;
  76 to 87 s per evaluation in all. Random cuts: H1 2020-11-26 12:00 and 2021-06-02 02:00; G1 2021-08-15 03:00 and
  2021-11-12 19:00; H3 2020-03-09 06:00 and 2022-04-01 11:00; H4 2021-10-07 03:00 and 2021-11-08 17:00; H5 2021-10-13
  21:00 and 2022-06-28 02:00 (seeds in the log).
- NOT RUN: no control, stale copy or corner. Each was due only for a default that met S0 to S3, and none did.
  5 evaluations of the 14 allowed.

## Result
At 30 bps per side (the screen's reading) and at 60 bps (the second reading, same weights). Arena A over DEV (912
days); arena B over its span (487 days).

| hypothesis | arena | DEV Sharpe 30 bps | 60 bps | floor | S0 | S1 (avg net) | S2 | S3 rows (30 bps) | first failed |
|---|---|---|---|---|---|---|---|---|---|
| H1 b_tier_catchup | B | -0.683 | -1.370 | 2.053 | pass | pass (0.001) | FAIL | -2.109 / 0.658 / -0.759 | S2 |
| G1 b_frog_in_the_pan | B | -1.698 | -2.448 | 2.053 | pass | pass (-0.001) | FAIL | -2.189 / -0.644 / -2.841 | S2 |
| H3 a_listing_catchup | A | -0.603 | -1.145 | 1.500 | pass | pass (0.001) | FAIL | -0.985 / 0.038 / -1.384 | S2 |
| H4 b_momentum | B | -2.215 | -3.121 | 2.053 | pass | pass (-0.003) | FAIL | -1.321 / -2.878 / -2.568 | S2 |
| H5 a_listing_short | A | -0.304 | -0.609 | 1.500 | pass | pass (0.000) | FAIL | 1.531 / -2.071 / 0.303 | S2 |

S3's rows are 2021H1 / 2021H2 / 2022H1 for arena B and 2020 / 2021 / 2022H1 for arena A. S3 failed as well for all five
(it is read from the same default run); S4 to S6 were not due.

Readings of each evaluation (30 bps; 60 bps in brackets where it differs):

| | total return | max DD | avg gross | dir. changes | rebalances | turnover | costs | funding net (paid / received) | liquidated |
|---|---|---|---|---|---|---|---|---|---|
| H1 | -0.279 (-0.454) | 0.312 (0.469) | 1.003 | 515 | 687 | 91.87 | 0.2250 (0.3951) | 0.0313 (0.1578 / 0.1265) | no (no) |
| G1 | -0.554 (-0.680) | 0.570 (0.686) | 0.998 | 1,563 | 745 | 109.85 | 0.2126 (0.3683) | 0.0060 (0.1515 / 0.1455) | no (no) |
| H3 | -0.451 (-0.646) | 0.518 (0.662) | 0.795 | 952 | 1,207 | 145.55 | 0.3567 (0.5879) | 0.0486 (0.3594 / 0.3108) | no (no) |
| H4 | -0.596 (-0.722) | 0.619 (0.727) | 0.990 | 2,492 | 425 | 123.46 | 0.2771 (0.4757) | -0.0065 (0.1756 / 0.1822) | no (no) |
| H5 | -0.301 (-0.448) | 0.631 (0.647) | 0.796 | 298 | 1,291 | 78.84 | 0.2142 (0.3859) | 0.0261 (0.3801 / 0.3540) | no (no) |

Turnover is the engine's traded notional over pre-trade equity, summed over the span; costs and funding are of
equity, at 30 bps (funding paid and received gross at 30 bps). Average gross over the span (arena A's books are flat
or scaled down in thin weeks). Year and half-year rows, Sharpe (return):
- H1: 2021 -0.641 (-0.182), 2022H1 -0.759 (-0.119); halves 2021H1 -2.109 (-0.237), 2021H2 0.658 (0.072). At 60 bps
  halves -2.898, -0.032, -1.399.
- G1: 2021 -1.412 (-0.399), 2022H1 -2.841 (-0.258); halves -2.189, -0.644, -2.841. At 60 bps -2.894, -1.442, -3.746.
- H3: 2020 -0.985 (-0.275), 2021 0.038 (-0.047), 2022H1 -1.384 (-0.205); halves 2020H1 -1.998, 2020H2 -0.820, 2021H1
  0.270, 2021H2 -0.376. At 60 bps years -1.451, -0.587, -1.883.
- H4: 2021 -2.033 (-0.423), 2022H1 -2.568 (-0.300); halves -1.321, -2.878, -2.568. At 60 bps -2.271, -3.832, -3.386.
- H5: 2020 1.531 (0.477), 2021 -2.071 (-0.537), 2022H1 0.303 (0.023); halves 2020H1 1.036, 2020H2 1.938, 2021H1
  -3.131, 2021H2 -0.437. At 60 bps years 1.260, -2.426, 0.037.

## The verdict and what the rule says
- Per hypothesis: H1, G1, H3, H4 and H5 each FAIL the screen at S2 (and S3); none is a default survivor; no control,
  stale copy or corner was due. H2 was struck before any reading (ruling 1a).
- The corner: NO hypothesis cleared S0 to S6, fewer than the two KP-036 asks. By its rule the corner the kernel leaves
  out (contracts in their first 90 days; seasoned contracts ranked 61 and below) is CLOSED FOR GOOD, and with it
  nothing free is left to measure in these data. No counted trial follows; M stays at 6.

## Costs and turnover: the first measurement of what trading these contracts costs on the engine's rule
- These are the engine's costs at an ASSUMED rate (30 and 60 bps per side, every leg); no spread or depth of these
  contracts exists on DEV, so the rate itself is not measured. What is measured is how much the books trade under the
  kernel's rebalance rule (a band of 0.01, every name traded when any is outside it).
- Turnover per year: arena-B rank books 82 (G1) and 93 (H4) times equity; arena-B basket H1 69; arena-A baskets H3 58
  and H5 32 (over DEV, with their thin and flat weeks). At 30 bps that cost 0.16 (G1), 0.21 (H4), 0.17 (H1), 0.14 (H3)
  and 0.09 (H5) of equity a year; at 60 bps nearly twice as much.
- The drop of the Sharpe from 30 to 60 bps: 0.687 (H1), 0.750 (G1), 0.543 (H3), 0.906 (H4), 0.305 (H5), inside the
  plan's bar-check estimates (rank books 0.6 to 1.1, H1 and H3 0.4 to 0.8, H5 0.2 to 0.4).
- By the project's own doubling arithmetic (before costs = Sharpe at 30 + (Sharpe at 30 - Sharpe at 60); an estimate,
  not a reading): H1 +0.004, G1 -0.948, H3 -0.060, H4 -1.309, H5 +0.001. None of the five earned before costs: the
  verdicts are not a cost story.

## What I remember that could colour each verdict
- H1 (arena B against BTC and ETH, side by their week): I knew DEV's alt seasons of 2021 and the fall of 2022H1, and
  that after DEV the small coins lagged bitcoin for long stretches (against this sign). The book lost hardest in
  2021H1 (-2.109), the months of the spring rally and the May crash, as its registered exposure to V-shaped turns
  said it might.
- G1 (the second assistant's): nothing specific remembered of mine; the project's record (LESSONS 82) has
  continuation books losing in 2022H1, and G1 lost in all three half-years.
- H3 (new contracts against BTC and ETH, side by their week): I remembered 2021 listings that rallied beyond the
  market. It lost in 2020 and 2022H1 and was about flat in 2021.
- H4 (weekly winners against losers in arena B): I knew week continuation had read -0.314 on ranks 31 to 60. It lost
  in every half-year (-1.321, -2.878, -2.568).
- H5 (short the new contracts against BTC and ETH): I remembered 2021 listings that rose for months after listing and
  post-DEV listings that fell. It earned in 2020 (1.531) and 2022H1 (0.303) and lost 2021 heavily (-2.071; 2021H1
  -3.131), the sign its registered exposure to the alts' excess beta gave.

## What must NOT be concluded
- That the mirrors are findings. H4 (-2.215) and G1 (-1.698) lost strongly: fading weekly winners in ranks 61 and
  below would be a flipped reading of this DEV, not a discovery; no sign is ever turned, and DEV is spent for them.
- That costs were the reason: by the doubling arithmetic all five were about zero or negative before costs.
- Anything about VAL, about other horizons (every book was decided weekly), about rankings of new contracts (none
  could be read: arena A is too thin for ten names at 45% of decisions), or about other constructions or defaults.
- That the data failed: no row past the cut reached the study; the tripwire was not set; every truncation test and
  hold check passed; coverage decided nothing.

## What was NOT tested
- Spreads, depth or fills of these contracts (no such data on DEV); the 30 and 60 bps rates are assumptions.
- Any ranking in arena A (struck by ruling 1a); the second assistant's hypothesis 2 (written for arena A, not re-filed
  for arena B before the freeze).
- Any decision interval other than a week; any book replaced daily or faster; any input other than the stored klines,
  funding and mark bars; G6, G8, G2's and G4's stresses, the paired reading; VAL in any form.
- The controls, stale copies and corners (never due).

## DEV observations (the researcher's; NOT hypotheses)
- The corner looked like the rest of the record: five weekly books, two arenas, three mechanism classes, Sharpes after
  costs from -2.215 to -0.304; none positive at 30 bps; before costs about zero (H1, H3, H5) or clearly negative (G1,
  H4).
- In arena B both continuation books lost in every half-year, the larger loss in the plain weekly form (H4) than in
  the smoothed 28-day form (G1); on DEV, weekly winners among ranks 61 and below did worse the next week.
- The arena-A short (H5) followed the alt cycle (up in 2020 and 2022H1, down in 2021): the beta exposure it was
  registered with; its stale copy was never due, so whether a listing effect lay under it was not read.
- Arena B's books held their full gross (0.99 to 1.00 on average; H1 1.003, drift between rebalances); arena A's
  basket books averaged 0.80, from flat weeks (13 of 131) and the factor min(1, k / 10) in thin ones.
- H3's 2021 row had a negative return (-0.047) and a positive Sharpe (0.038); S3 reads the Sharpe; it changed nothing.
- WEAK throughout: one DEV period, one default each, five hypotheses; nothing here is a parameter recommendation.

# Round 1 closed, generation 9 closed: the corner the kernel leaves out holds nothing; the search is over (written by the coordinator, 2026-12-06)

## The gate
- The plan (sha256 1b9cbbe2a44d4d55...) and the four gated files are byte for byte those of the freeze (abf94c8).
- The run log: 5 rows, each holding the plan's sha256, chained; the coordinator's own script read every row and
  found the readings equal to the table above to the digits printed, both checks passed in every row, no book
  liquidated, first failed item S2 five times. The summary (5 evaluations, chain verified, order complete, corner
  closed for good) and the coverage file (stop false; 0, 0, 0.099, 0, 0.099) agree with it.
- The worker's own log, read by the coordinator for its commands only: the runner was executed seven times, all
  after the freeze, in the registered order (coverage 06:52, H1, G1, H3, H4, H5, summary 07:00), each once. Three
  other commands name the runner's file and only print text or hashes.
- The kernel lock and the ledger's six chains are unchanged (the gate at the commit). Nothing dated after 2022-06-30
  23:00 was read; no VAL number exists for anything of this generation.
- The researcher's tool would not let it create this file; its text above was saved by the coordinator as it was
  reported, with nothing changed but the two comparison signs its message had escaped.

## The ruling
- All five hypotheses fail S2, and S3 with it. None is a default survivor. By KP-036's rule, fixed before any look,
  the corner is CLOSED FOR GOOD: contracts in their first 90 days, and seasoned contracts ranked 61 and below, are not
  proposed again for these data. S7 has nothing to read.
- No counted trial follows. M stays 6. KP-036 and generation 9 are closed. Nothing is proposed.
- The readings are not near the bar and not a matter of cost: the best is -0.304 where 1.5 was asked, and before
  costs the five stand at about zero or below. The mirrors are not findings and no sign is turned.
- This was the outcome the coordinator had written into the plan before any reading (section 12, ruling 24). The odds
  given beforehand for the whole chain were 1 to 3 in 100 (the coordinator) and 3 to 8 in 100 (the second assistant).
- What stays unread for want of data, not of will: a ranking of new contracts (too few exist at one time); spreads
  and depth of small and new contracts on DEV; the trades and liquidations of the large venues (no free history).
- The search for an edge, as set up, is over: 92 ideas screened or scored, none passing. With this corner the free
  Binance data hold no unmeasured part that the record knows of, and both assistants had said beforehand that a fail
  here means stop.

## What the human was told (2026-12-06, 07:05, in plain words)
All five rules failed and none came near: -0.68, -1.70 and -2.22 where 2.05 was needed (small coins), -0.60 and -0.30
where 1.5 was needed (new contracts); they lost before costs as well. The corner is closed for good, nothing free is
left to measure, and the advice is to stop or to leave the project parked, with none of the 1,000 USD in anything.
The test cost no money.
