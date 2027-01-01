# LESSONS

Only what the evidence supports. Each lesson: one sentence, the trials it rests on, how strong.
Strength scale: WEAK = one or two trials of one VAL period; INSTRUMENT = measured by the calibration
on synthetic worlds. No lesson recommends a parameter value.

## From generation 0 (sealed kernel 7446278556aadd8f, G6 0.10; generations/gen000/REPORT.md)

1. A DEV Sharpe above 1 did not carry into VAL for the breakout rule. Trial 0f725c07dd8ae8fb (DEV
   1.168, VAL -0.531, p 0.866). WEAK: one trial.
2. The only baseline with a positive VAL Sharpe was the volatility-sized trend rule, and it still
   trailed simply holding BTC and ETH half each in VAL (0.384 against 0.921) and failed G1 and G6.
   Trial 992b1aacbef67bb1. WEAK: one trial, one period.
3. Both non-trend baselines (4h RSI mean reversion and funding carry) lost in DEV as well as in VAL,
   so they failed before any question of VAL timing arose. Trials c6ea0c6759f7482e,
   c30a93ef73a529bd. WEAK: two trials at fixed defaults.
4. Both trend rules had a positive DEV Sharpe and passed the extended-universe check (G8) yet failed
   the VAL timing permutation (G6). Trials 0f725c07dd8ae8fb, 992b1aacbef67bb1. WEAK.
5. The activity floor removed the slow SMA cross in stage 1 before any VAL bar was read (16 direction
   changes in DEV, floor 20), at no cost to M. Stage-1 log row fcdaf8a31244afb1. Certain (a rule
   applied as designed).

## From generation 1 (same kernel; generations/gen001/REPORT.md)

8. Dropping the short side of a volatility-sized trend rule raised the VAL Sharpe from 0.384 to
   0.830, but the long-or-flat rule still trailed holding (0.921) and failed only the timing
   permutation (p 0.279). Trials 992b1aacbef67bb1, 24778ca0881b6c26. WEAK: two trials, one period.
9. A long-biased rule can pass every gate except G6 on the market's drift alone: eight of nine gates
   passed with no measurable timing. Trial 24778ca0881b6c26. WEAK as evidence about markets; it shows
   what G6 is for, and that more "long when X" variants mostly re-test the same question.
10. Of five pre-registered ideas only one survived the DEV screen: the rare-event rule could not reach
    the activity floor anywhere on its pre-registered grid, the market-neutral pair flipped sign at a
    neighbouring lookback, and two long-only switches added little over an always-long control.
    generations/gen001/PLAN.md run log. WEAK: DEV only, one researcher session.
11. An always-long, volatility-sized control is a cheap DEV check for any long-only switch: the
    switch has to beat the control, not zero. Process lesson from the same run log.

## From generation 2, round 1 (KP-015 kernel 5ea66b0fb79ca267, unit top30; generations/gen002/REPORT.md)

16. In unit top30 on DEV, a weekly cross-sectional reversal of beta-residual, volatility-scaled returns
    lost (DEV Sharpe -1.566, negative in 2020, 2021 and 2022H1): a week's residual move tended to
    continue, not reverse. generations/gen002/PLAN.md run log, run 1; no trial id. WEAK: DEV only, one
    default, one researcher session.
17. Ranking against weekly taker-buy flow that the week's return does not explain also lost on DEV (DEV
    Sharpe -1.251, negative in all three DEV years). PLAN.md run log, run 10; no trial id. WEAK: DEV
    only, one default, one researcher session. For 16 and 17 alike: DEV is spent as a screen for the
    mirror rule; a later plan that registers a mirror must say it was written after this result, and
    only its counted VAL run can test it.
18. Two retail-crowding proxies built from trade counts (a weekly activity burst; a falling USD ticket
    size) showed no usable DEV edge after weekly costs (DEV Sharpe 0.172 and -0.211). PLAN.md run log,
    runs 4 and 7; no trial id. WEAK: DEV only, one default each, one researcher session.
19. A dollar-neutral rank book over unit top30 rebalanced weekly paid about 0.055 to 0.092 of equity a
    year in costs at 12.5 bps per side, close to the estimate of 4/3 of gross traded per week. PLAN.md
    run log, runs 1, 4, 7 and 10. WEAK as a number (four programs, one DEV period); useful as a design
    yardstick.
20. Process: a DEV screen fixed in advance, which drops a hypothesis when its default fails and runs
    neighbours, controls and diagnostics only for hypotheses still standing, spent 4 sandbox runs of 17
    planned and no counted trial, with no room for tuning. PLAN.md exploration plan and run log. Certain
    as an account of this round; not evidence about markets.

## From generation 2, round 2 (same kernel and unit; generations/gen002/REPORT.md, round 2)

21. In unit top30 on DEV, a daily cross-sectional rank against the realised skewness of residual daily
    returns (short right-skewed, long left-skewed) lost (DEV Sharpe -1.906, negative in all three DEV
    years): recent residual up-jumps went with outperformance. PLAN.md version 2 run log, run 1; no
    trial id. WEAK: DEV only, one default, one researcher session. A mirror would be a continuation
    rule, with DEV already spent for it (as in 16 and 17).
22. Reversal of the beta-residual return of the month before last (weeks 8 to 4 back) had the
    registered sign on DEV but too little size (DEV Sharpe 0.381) to cover its costs twice. PLAN.md
    version 2, run 4; no trial id. WEAK: DEV only, one default.
23. A residual 4-week momentum rule written after round 1's DEV result showed DEV Sharpe 0.92 to 1.07
    at its default and all four G5 neighbours, but lost in 2022H1 in all five settings, and so failed
    the stricter per-year item registered for a mirror. Its DEV numbers are not evidence for the rule,
    and a screen it failed is not reopened by registering it again. PLAN.md version 2, runs 9 to 13; no
    trial id. WEAK.
24. Residualising a multi-week return with a daily-updated beta made weekly-formation books cost about
    0.07 to 0.15 of equity a year at 12.5 bps per side, two to five times the estimate from consecutive
    weekly rankings: the turnover of an hourly-grid signal is set by its fastest-moving part. PLAN.md
    version 2, runs 4 and 9 to 13. WEAK as a number; useful as a design yardstick.
25. Process: a mirror screened only on readings nobody had seen, with stricter items fixed in advance,
    was stopped by one of those items rather than judged on its known DEV Sharpe; round 2 spent 7
    sandbox runs of 16 planned and no counted trial. PLAN.md version 2. Certain as an account of this
    round; not evidence about markets.
26. Across both rounds, seven pre-registered market-neutral top30 ideas built from prices, trade
    counts and taker flow failed their DEV screens; every bet against a recent move lost and the only
    DEV-positive book was continuation, which is the calibration's own momentum shape at a slower
    speed. The inputs not yet open in this unit are funding and the perp-index basis (KP-017).
    Coordinator's summary of the two run logs; WEAK as evidence about markets.

## From generation 2, round 3 (same kernel and unit; generations/gen002/REPORT.md, round 3)

27. In unit top30 on DEV, three contrarian books on funding and on the perp premium over the index had
    the registered sign (DEV Sharpe 0.823, 1.197 and 0.980): short the coins whose premium, or whose
    funding, rose above their own six-week norm, and short the premium that a coin's 14-day return
    does not explain. They received 0.14 to 0.30 of equity in funding and stayed positive with all of
    it removed. But each cost 0.45 to 0.51 of equity over DEV and failed the cost ceiling fixed in
    advance, so their timing, price-neutrality and speed-limit readings were never taken. PLAN.md
    version 3 run log, runs 1 to 3; no trial id. WEAK: DEV only, one default each, one researcher
    session; not evidence of a timing edge (on DEV recent losers carried higher funding, so DEV's
    continuation of recent moves is a named confound). DEV is now partly spent for these inputs: a
    later plan that registers a slower or cheaper version must say it was written after this result,
    and only its counted VAL run, after the KP-017 measurement, can test it.
28. Rank books whose targets change once a day (medians of daily premium snapshots) or at each funding
    settlement (14-day funding means) paid about 0.18 to 0.20 of equity a year at 12.5 bps per side,
    two to five times the plan's estimates and more than any weekly book: a slowly moving input did
    not make a slowly moving rank. Suggestive only; the cause (for example rank swaps among closely
    bunched values, with the engine trading every name once any one is 0.01 off) was not measured.
    PLAN.md version 3, runs 1 to 3. WEAK as a number; a design yardstick next to 19 and 24.
29. Process: a cost ceiling registered before any run stopped three DEV-positive books at their
    defaults, in 3 sandbox runs of 14 planned and with no counted trial, before any reading that could
    have flattered them was taken. PLAN.md version 3. Certain as an account of this round; not
    evidence about markets.

## From generation 2, round 4 (same kernel and unit; generations/gen002/REPORT.md, round 4)

30. In unit top30 on DEV, averaging the cross-sectional rank of round 3's funding-shock signal over 16
    days roughly halved its costs (0.218 against 0.445 of equity over DEV; 0.285 against 0.521 per unit
    of gross; windows of 10 and 28 days of funding8h), inside the estimate fixed beforehand from the
    engine's rule. The book then passed every item of a screen fixed in advance: a cost ceiling with a
    per-gross clause, the costs paid twice with the funding removed, both G5 corners, a price-neutral
    twin (1.466 against 1.492) and the speed-limit diagnostic (R -0.356). PLAN.md version 4, runs 1, 3,
    4 and 7 to 9; no trial id. WEAK: DEV only, one researcher session. The rule was written after round
    3's DEV result, so its DEV Sharpe (1.492) is not evidence, and its stale-copy pass is weak for a
    book anti-correlated with itself one lag step back. Eligible only subject to the KP-017 measurement.
31. Measuring the perp premium against the coin's own 28-day norm, net of a cross-sectional fit on the
    10-day return, with the residual's rank averaged over 16 days, cost about as little (0.216 of equity
    over DEV) but left too little edge: DEV Sharpe 0.731 at the default and 0.249 at the 0.8 corner,
    which did not cover its costs twice. PLAN.md version 4, runs 2 and 5; no trial id. WEAK: DEV only,
    one default and one corner.
32. Averaging the rank cut costs per unit of gross by about half but not further in the settings read: a
    longer average (H11's 1.2 corner) cost more per unit of gross (0.310 against 0.285), and a stale
    copy of the same weight path, which holds only names known on every hour of the last 30 days, cost
    0.172. Part of an averaged rank book's costs probably comes from names entering, leaving or dropping
    out of play, which no averaging removes. Suggestive only, not measured. PLAN.md version 4, runs 1, 4
    and 7. WEAK as a number; a design yardstick next to 19, 24 and 28.
33. Process: a round whose candidates were engineered against a known cost failure, and screened only on
    readings nobody had taken, spent 8 sandbox runs of 12 planned and no counted trial, and produced the
    first candidate of generation 2 that is eligible by its DEV screen. Certain as an account of this
    round; not evidence about markets.

## From generation 2, the counted trial (generations/gen002/REPORT.md, last part)

34. A contrarian funding-shock rule in unit top30 (the rank of a 10-day against a 28-day funding mean,
    averaged over 16 days) that had passed a DEV screen of ten items fixed in advance (DEV Sharpe 1.499)
    had a VAL Sharpe of -0.249 and failed G1, G2, G4, G5, G6 and G7; before costs it earned about
    nothing in VAL. Trial 7eadbeeaf2adc98d. WEAK about markets: one trial, one period, and a rule
    shaped on DEV after two rounds of DEV results. It is the first counted trial in unit top30.
35. A DEV screen, however many items it has (costs, corners, a stale copy, a price-neutral twin, the
    speed limit), reads DEV only: it measured how well the rule of lesson 34 fitted DEV and nothing
    about VAL. Each round that reshapes a rule after a DEV result makes its DEV numbers worth less;
    after rounds 3 and 4 they were worth nothing as evidence, as the plans said, and the counted trial
    confirmed it. Trial 7eadbeeaf2adc98d and the four PLAN versions. Certain as an account of
    generation 2; a caution, not a rule about markets.

## About the instrument (calibration ledger/calibration_7446278556aadd8f.json)

6. A program with no edge, selected as the best of 20 DEV draws, passes Tier 1 in about 2.3% (null B)
   to 2.9% (null A) of cases at G6 0.10. INSTRUMENT: 1,498 and 1,500 submitted pairs.
7. A program with a true VAL Sharpe of 1.0 passes Tier 1 only 55% to 63% of the time (1.5: 84% to
   91%), so most failures say little about a modest real edge. INSTRUMENT: 200 oracle worlds per
   configuration.

Lessons 6 and 7 are about unit core. The KP-015 kernel (semantic 5ea66b0fb79ca267, sealed 2026-11-23
at G6 0.10 for core and 0.10 for top30) reproduces those rows exactly
(ledger/calibration_5ea66b0fb79ca267.json). (Added 2026-11-29: unit core has been sealed at G6 0.05 since
2026-11-26, lesson 37, so these are not the current rates; and the power of lesson 7 is an upper bound, taken
without G8, lesson 83.)

## About the instrument, unit top30 (ledger/ucalibration_5ea66b0fb79ca267.json; audits/AUDIT_LOG.md, round 7)

12. A market-neutral top30 book with a true VAL Sharpe of 1.5 passes Tier 1 in 68% to 82% of cases
    at G6 0.10 (holding periods of 5 and 20 days). No Sharpe 1.0 level was measured in this unit, so
    a failure says even less about a modest edge than in unit core. INSTRUMENT: 100 oracle books per
    configuration. (Corrected 2026-11-29: an UPPER BOUND, not the odds. The oracle books pass G5 automatically
    and G8 is not run, omr/upipeline.py evaluate_weights_u; and Tier 1 is not the line that decides live use.
    See lesson 83.)
13. The no-skill calibration families of unit top30 (cross-sectional momentum and its mirror on
    daily bars, and funding carry) lose money after costs in the no-skill worlds (mean VAL Sharpe
    -0.5 to -1.9): 4 of 1,089 evaluated pairs pass G1 and 1 passes Tier 1. In this unit costs, not
    the timing gate, are what stops a no-skill book built on daily signals. INSTRUMENT.
14. G6 tests timing against the book's own stale copies; it does not test luck. A top30 book that
    earns a premium without timing passes it about 1 time in 10 at 0.10 (7 of 78 in the pilot), and
    in unit core 44 of the 112 (null A) and 35 of the 126 (null B) no-skill pairs that passed every
    other gate passed G6 as well. Against luck the protection is the other gates and the trial
    count M. INSTRUMENT.
15. In unit top30 the timing gate passed a losing funding-carry book far above its nominal level in
    the no-skill worlds that keep the real funding sizes (53 of 166 at 0.10, about 16 expected).
    Not yet measured for a book that passes the other gates; until it is, no funding-driven program
    is submitted in unit top30 (KERNEL_PROPOSALS KP-017). INSTRUMENT, open.

## About the kernel's own tests (batch re-key of 2026-11-25; audits/AUDIT_LOG.md, round 8, the build)

36. The kernel's core-identity test handed every file in strategies/ to a frozen reference kernel, so it
    failed from the day generation 2's first programs (a unit the reference cannot read) were committed, and
    nobody saw it for the life of that kernel: the full suite ran at the kernel's build and not again before
    the next kernel change. A kernel test that reads the genome folder by a pattern must hold for every program
    the language accepts, and the full suite runs when a generation closes as well as at every build. PROCESS.

## About the instrument after the batch re-key (ledger/calibration_7d923e7e2375986d.json, ledger/ucalibration_7d923e7e2375986d.json)

37. Counted over the pairs a researcher would submit (a positive DEV Sharpe), the no-skill worlds of unit
    core passed Tier 1 in 3.8% (null A, 44 of 1,144) and 3.1% (null B, 35 of 1,130) of cases at a G6
    threshold of 0.10, above the 3% bound; at 0.05 in 2.3% and 1.6%. Unit core is sealed at 0.05 since
    2026-11-26. At 0.05 a program with a true VAL Sharpe of 1.5 passes 81% to 91% of the time, one with 1.0
    only 50% to 63%. INSTRUMENT.
38. In unit top30 the same count gives 0 of 165 and 1 of 225 at 0.10, but on families that lose to their
    costs (lesson 13). For a book that is cheap to trade the 3% bound is not measured (KERNEL_PROPOSALS
    KP-020): in the null worlds of the KP-017 measurement two cheap books, with costs switched off, passed
    every gate but G6 in 4 of 128 cases and G6 as well in 1; with costs on, in none. A top30 Tier-1 result is
    therefore measured per program in null worlds before it enters the pool. INSTRUMENT, open.

## From generation 3, round 1 (kernel 7d923e7e2375986d, unit top30; generations/gen003/REPORT.md)

39. In unit top30 on DEV, a weekly book contrarian on the weekend part of a coin's residual move, held
    orthogonal to the whole move of the week, lost (DEV Sharpe -1.348, negative in 2020, 2021 and 2022H1): the
    weekend part tended to persist relative to the weekday part. Generation 3 PLAN run log, run 1; no trial id.
    WEAK: DEV only, one default. DEV is spent as a screen for the mirror.
40. The heavy-hour part (contrarian, coin-specific volume) and the storm-hour part (contrarian, BTC's share of
    variance) of the same construction showed no usable DEV edge after costs and stresses (DEV Sharpe -0.256
    and 0.349; under doubled costs -0.705 and -0.071). Runs 2 and 3; no trial id. WEAK.
41. Weekly targets built from hourly inputs through tf_mean(., weekly) traded like weekly rank books (0.172 to
    0.229 of equity over DEV at 12.5 bps per side, 0.21 to 0.27 per unit of gross), although their beta is
    re-estimated every hour: the weekly bar bounds the turnover, unlike the daily-updated beta of lesson 24.
    Runs 1 to 3. WEAK as a number; a design yardstick next to lesson 19.
42. For a dollar-neutral top30 book that holds a full book through DEV, the funding stress of G2 cost more
    Sharpe than the doubled costs of G4 (0.66 to 0.77 against 0.41 to 0.45 in these three books; 0.61 against
    0.46 and 0.76 against 0.33 in two books of generation 2, sandbox rows 40 and 41), whether or not the book
    reads funding: such a book pays and receives 0.3 to 0.5 of equity in gross funding over DEV, and G2 charges
    half of each. A top30 idea needs a DEV Sharpe of about 0.7 before either stress to survive both. WEAK as a
    number; a design yardstick. INSTRUMENT. (Corrected 2026-11-29: 0.7 is the MEAN drop under G2 over 60 books,
    0.53 to 0.86; a book needs more than its own drop, so up to about 0.9, not 0.7.)
43. Process: a screen fixed in advance on the kernel's own DEV readings stopped three defaults in 3 sandbox runs
    of 12 planned, before any placebo or corner run, with no counted trial. Across generations 2 and 3, fifteen
    pre-registered market-neutral top30 ideas have now been screened on DEV: every bet against a recent move
    lost or earned too little, and the only DEV-positive price books continue a recent move. PROCESS.

## From generation 3, round 2 (same kernel and unit; generations/gen003/REPORT.md, round 2)

44. In unit top30 on DEV, three weekly continuation books written after DEV results (3-week residual momentum;
    jump continuation, the mirror of the skewness rule of lesson 21; one-week residual continuation) had the
    registered sign but a DEV Sharpe of only 0.541, 0.705 and 0.836 after costs. Each was strongly positive in
    2020 (Sharpe 2.0 to 2.9) and negative in 2022H1 (-0.7 to -2.7), lost on the common names over the last 365
    days of DEV (paired reading, book median -0.76 to -1.79), and read negative on next30 (-0.10, -0.82, -0.31).
    The DEV continuation of lessons 16, 21, 23 and 43 was concentrated early in DEV and did not show in ranks 31
    to 60 after costs. Generation 3 PLAN run log, round 2, runs 1 to 3; no trial id. WEAK: DEV only, one default
    each, rules written after DEV results.
45. Weekly continuation books cost 0.239 to 0.375 of equity over DEV at 12.5 bps per side (0.29 to 0.45 per unit
    of gross), above round 1's weekly books on the same bins (0.172 to 0.229) and above the plan's estimates; a
    weekly sample of the 21-day skewness book cost more than its daily-updated form in generation 2 (0.239
    against 0.140); and these books paid and received 0.51 to 0.60 of equity in gross funding each way.
    Suggestive only: a target held for a week is traded back against the drift of the movers a continuation
    book holds. Round 2, runs 1 to 3. WEAK as a number; a design yardstick next to lessons 19, 24 and 41.
46. Process: a screen fixed in advance, whose unseen readings (next30 and the paired comparison) were allowed to
    drop rules written after DEV results, stopped all three defaults in 3 sandbox runs of 9 planned, with no
    counted trial. Two outcomes the plan had called predictable from the parents did not come out as expected
    (a DEV Sharpe under the liveness bar; a next30 sign that a mirror's reading had seemed to fix, but a mirror
    pays its costs again). The one pattern DEV had kept showing was put to its own unseen DEV readings before
    any VAL bar was spent on it, and it did not survive them. PROCESS.

## From generation 3, round 3, the first wide screen (same kernel and unit; generations/gen003/REPORT.md, round 3)

47. In unit top30 on DEV, eleven pre-registered ideas from eight mechanism classes (a price against a recent
    reference, volatility and illiquidity shocks, the calendar clientele of volume, intrabar wicks, comovement
    with BTC, a volume trend, the noise of the premium, and an equal-weight combination) met one screen fixed
    in advance, and none passed; eight had the wrong sign. Only the anchoring book (distance below the 6-week
    high in volatility units) cleared the floor before costs (1.820), both stresses and next30 (0.601), and it
    failed the paired reading over the last 365 days of DEV (6 of 10 stale copies at least as good; book
    median -0.549). Generation 3 PLAN run log, round 3, runs 1 to 11; no trial id. WEAK: DEV only, one default
    each.
48. In that round no single-idea top30 book earned in both halves of DEV. Books that lean toward recent winners
    (a price against its recent high or average cost, volume growth) earned in 2020 and lost in 2022H1 and over
    the last 365 days, as round 2's continuation books did; books on unsigned or move-neutral measures lost in
    2020 and earned in 2022H1; an equal-weight combination of both kinds was flat (DEV Sharpe 0.372). WEAK as
    evidence about markets; a rule built on the split would descend from it. What it does say about the
    instrument: DEV holds two unlike regimes, and a book that reads well over the whole of it may be reading
    one of them.
49. A weekly book short the coins whose weekend share of volume rose lost in every DEV year (Sharpe -2.343):
    coins whose trading tilted toward the weekend did better the next week, the direction of lesson 39. Two
    constructions now agree on DEV in every year, but neither showed it on next30. Round 3, run 6; no trial
    id. WEAK; DEV is spent as a screen for the mirror, whose next30 reading would fail the screen as fixed.
50. Yardstick: weekly books that rank a price against a recent reference cost 0.30 to 0.31 of equity over DEV
    (0.35 to 0.37 per unit of gross) and paid and received 0.68 to 0.79 in gross funding each way, like
    continuation books; weekly books on unsigned volume and volatility measures cost 0.11 to 0.20 (0.13 to 0.23
    per unit of gross). Round 3, runs 1 to 10. WEAK as a number; a design yardstick next to lessons 19, 41, 45.
51. Process: the wide screen settled eleven ideas in eleven short runs, with no corner, no control and no
    counted trial. Thirty-nine ideas have now been screened or scored in all (ten in unit core, twenty-nine in
    unit top30), six of them in counted trials; none Tier 1. PROCESS.

## From generation 3, round 4, the second wide screen (same kernel and unit; generations/gen003/REPORT.md, round 4)

52. In unit top30 on DEV, ten pre-registered ideas (eight from six new mechanism classes, most built from the
    taker fields; two state-conditional forms) met one screen fixed in advance, and none passed; eight had the
    wrong sign. The market-state continuation book (three-week continuation after BTC's 8-week rise, reversal
    after its fall) read well on every item its design could shape (1.879 before costs, both stresses
    positive, all three DEV years positive, 2 of 10 stale copies with a book median of 0.579) and failed the
    one it could not shape: next30 read 0.106 against 0.3 required. Generation 3 PLAN run log, round 4, runs 1
    to 10; no trial id. WEAK: DEV only, one default each; the state rule was DEV-informed by design.
53. A weekly book short the coins whose takers bought at higher prices than they sold within the week, net of
    the week's move, lost in every DEV year (Sharpe -2.514): such coins did better the next week; next30 read
    +0.059. Round 4, run 1; no trial id. WEAK; DEV is spent as a screen for the mirror.
54. Yardstick: weekly top30 books on taker-imbalance and co-movement measures cost 0.09 to 0.17 of equity over
    DEV (0.11 to 0.20 per unit of gross) and lost 0.24 to 0.45 Sharpe under G4's reading and 0.57 to 0.82 under
    G2's; a state-switched continuation book cost 0.31 (0.37 per unit of gross) and paid and received 0.62 and
    0.69 in gross funding, like continuation books. Round 4, runs 1 to 10. WEAK as a number; a design yardstick
    next to lessons 41, 45 and 50.
55. Process: the second wide screen settled ten ideas in ten short runs, with no corner, no control and no
    counted trial. Forty-nine ideas have now been screened or scored (ten in unit core, thirty-nine in unit
    top30), six in counted trials; none Tier 1. PROCESS.
56. Across generation 3 the bets AGAINST pressure in the thirty most liquid perpetuals lost in every DEV year,
    whichever way the pressure was measured (the weekend part of a move, lesson 39; the weekend share of volume,
    lesson 49; the prices takers paid against the prices they sold at, lesson 53; flow in quiet hours), while
    the same books read about zero or the other way on next30. So DEV shows something in top30 that it does
    not show in ranks 31 to 60: a rule built on it would be a mirror of failed books, and it would meet G8,
    which asks for a positive Sharpe on next30, with DEV's own next30 readings against it. Rounds 1, 3 and 4;
    no trial id. WEAK: DEV only, read from failures, never registered. INSTRUMENT and PROCESS.

## From generation 3, round 5, the final wide screen, and from the generation as a whole (generations/gen003/REPORT.md)

57. In unit top30 on DEV, thirteen pre-registered ideas (eleven dollar- and beta-neutral weekly books on unsigned
    measures of tail shape, uncertainty, noise, disagreement and commonality; a funding-state switch; a
    coin-level noise-state switch) met one screen fixed in advance, and none passed; eight had the wrong sign.
    The two that earned in all three DEV years and over the last 365 days (short beta instability, long volume
    commonality; DEV Sharpe 0.657 and 0.588) read under the floor before costs (0.890, 0.838) and negative on
    next30 (-0.780, -0.429). Generation 3 PLAN run log, round 5, runs 1 to 13; no trial id. WEAK: DEV only, one
    default each.
58. Coins whose hourly return relative to BTC had high realized kurtosis did worse the next week in every DEV
    year (-0.891), the opposite of the sign reported for equities, and signing that book by the unit's funding
    trend did not help (-0.897); coins whose own hourly moves partly reverse within the day did worse in every
    year as well (-1.051) while reading +0.456 on next30, the profile of round 4's price-delay book. Round 5,
    runs 1, 5 and 12; no trial id. WEAK; DEV is spent as a screen for the mirrors.
59. Yardstick: dollar- and beta-neutral weekly top30 books cost 0.10 to 0.19 of equity over DEV (0.125 to 0.236
    per unit of gross) and lost 0.23 to 0.37 Sharpe under G4's reading and 0.58 to 0.78 under G2's, like the
    dollar-neutral books of lessons 50 and 54: taking the beta out did not raise the cost drag measurably.
    Round 5, runs 1 to 12. WEAK as a number; a design yardstick.
60. Process: the final wide screen settled thirteen ideas in thirteen short runs. Generation 3 screened forty
    top30 ideas in forty default runs and spent no counted trial. Sixty-two ideas have now been screened or
    scored (ten in unit core, fifty-two in unit top30), six in counted trials; none Tier 1. PROCESS.
61. Generation 3 as a whole. Forty pre-registered ideas at the weekly horizon in unit top30, drawn from every
    class the data's fields allow that was not already closed, were each settled by one default run against a
    screen fixed in advance. None was eligible. The nearest misses each failed one reading their design could
    not shape; the patterns DEV does show (continuation early in DEV, pressure that carries on in the top 30)
    did not hold over the last year of DEV or on next30; and in the last round the researcher found the space of
    untried ideas thin, with ten of thirteen ideas negative on next30. With the fields, the horizon and the
    gates as they stand, the weekly top30 search is exhausted for practical purposes. What remains are changes
    of what is searched (the universe, the horizon, the data, the objective), each the human's decision and each
    a change of the kernel or of the data. PROCESS and INSTRUMENT.

## From generation 4, round 1, the tier premise test (kernel 7d923e7e2375986d; top30 programs read on next30; generations/gen004/REPORT.md)

62. A tier premise test registered twelve weekly top30 programs whose mechanisms belong to the less liquid
    coins (ten new; two closed top30 forms never read on next30) and counted those with a next30 DEV Sharpe of
    1.0 or more with the registered sign, by a rule fixed before any idea was written: three or more and a unit
    for that tier is proposed, two or fewer and the front is closed. k = 2 (a reversal where price impact rose,
    1.259; trade size against the premium, 1.559); the twelve read a mean of -0.106, six above 0. With no edge
    two or more of twelve happen in about 14 rounds of 100 (corrected 2026-11-29: that rate left out the cost
    drag; with next30 readings centred at minus the drag it is about 2 to 8 rounds of 100; the rule and the
    closure stand). Generation 4 PLAN run log, round 1, runs 1 to 12;
    no trial id. WEAK: DEV only, one default each; under the rule the place gap is closed as a front for these
    data.
63. Across that round the top30 and next30 DEV Sharpes of the same program pulled apart (correlation -0.589,
    the same sign in 4 of 12; +0.244 over the 42 runs logged before). Both readings that reached 1.0 on next30
    came from books that lost in every DEV year in top30, as the price-delay book of round 4 and two books of
    round 5 had, and the best top30 books of the round read 0.554, -1.402 and -0.790 on next30. No rule has yet
    earned in both tiers. The twelve next30 readings spread wider than chance alone gives (0.93 against about
    0.63), in both directions; three of them read the same series, so that is an observation and no finding.
    Round 1, runs 1 to 12. WEAK; suggestive only.
64. The two textbook forms for less liquid assets that were closed in top30 also read negative on next30 (the
    reversal of the month before last -0.790, the fade of a burst of trades -0.332). Round 1, runs 11 and 12;
    no trial id. WEAK: one default each.
65. Process: a premise can be tested before the build it would justify. A unit for the less liquid coins would
    have cost a design, a build, audits and both calibrations; the sandbox's existing next30 reading tested its
    premise in twelve short runs. The count rule was written before the ideas were, and it did its work at the
    margin: k came out one short, and the record leaves no room to argue it up. The next30 reading charges the
    top30 cost rate, so it flatters the tier; a result that fails even so is the cheaper kind of no. PROCESS.

## About other data (desk study of 2026-11-28; notes/desk_study_other_data_2026-11-28.md)

66. Of 53 candidate sources of other data, checked on documentation and file listings against the admission
    rule (CONSTITUTION 3.2), ONE passes all five tests and carries per-coin information that changes within
    days: the spot market of the same coins on the same exchange (hourly volume, trade count, taker-buy volume;
    from each coin's spot listing, delisted pairs kept, written once). The data everyone names fail on history
    or on rewriting: open interest and positioning ratios (most coins from 2021-12, files rewritten again in
    2026-11), order book depth (from 2023), liquidations (one contract family, 2023 to 2024), options indices
    (from 2021 or 2023). Free tiers of on-chain and market-cap vendors give one to three years or need an
    account; page views change definition inside DEV and need a hand-made map. Market-wide series are
    admissible but can only take weeks out of a book that already earns. No published evidence was found that
    any admissible source says which coins beat which over a week after costs. INSTRUMENT; a desk study, no
    measurement (KP-029).
67. The archive the kernel's data come from has dataset terms of its own, dated 2026-08-26 and so older than
    the project, which had not read them: a non-commercial share-alike licence that permits "algorithmic
    historical backtesting for purely personal non-production research" and excludes "live proprietary
    trading execution". Research is use of the first kind; live trading is a question for the human with
    these clauses in hand. Read a source's terms when it is admitted, not two re-keys later. PROCESS.
68. Process: a tool built to run regularly does not run without a schedule and an owner. The forward recorder
    of open interest was built and tested on 2026-11-19 and never started; nine days later a desk study found
    the folder it writes to missing. When such a tool is built, either schedule it or write in STATE.md that
    it is not running. PROCESS.

## From generation 4, round 2, the spot premise study, and from the generation as a whole (generations/gen004/REPORT.md; studies/kp029/)

69. A premise study of the spot market of the same coins (hourly quote volume and taker-buy volume, unseen by the
    kernel) registered three weekly, dollar- and beta-neutral top30 books before any spot file existed, scored
    them with the kernel's own interpreter and engine outside the sandbox, and found none near the screen:
    before costs 0.193 (a shift of trading from spot to the perpetual, bet against), -0.891 (aggressive buying on
    spot against the perpetual, the wrong sign in every DEV year) and 0.242 (which market carries the rallies),
    against 1.85 required; next30 -0.875, -1.103, +0.170. Generation 4 PLAN run log, round 2, runs 1 to 3; no
    trial id. WEAK: DEV only, one default each; under the rule fixed in advance the spot front is closed and the
    search is parked.
70. The exchange's spot hourly archive for the coins of top30 and next30 was nearly complete on DEV: 1,911 monthly
    files of 114 pairs, all present and verified; 30 hours of exchange-wide outage in 14 blocks of at most 5
    hours; 99.998% of in-play coin-hours with a usable spot row under a 50% price guard, which rejected 11
    coin-hours (8 of them one coin's collapse). INSTRUMENT; counts, no result.
71. Process: a study outside the kernel can be scored exactly as the kernel would score it by CALLING the kernel's
    functions (the weight matrix in, the readings out) and feeding new data through a constructor argument
    instead of copying the engine. The three registered programs it was checked on reproduced to the last bit,
    so the study's only look-ahead surface was joining one spot row to the perpetual row of the same hour.
    PROCESS.
72. Process: how missing and odd data are handled is part of the test, and is decided before the data by asking
    what was true at the time. An hour in which the exchange was down had zero volume, and everybody knew it;
    written as "unknown" it would have emptied the books for about five weeks, fourteen times, and the study
    would have measured a maintenance calendar. A guard meant to catch a wrong coin was first set where ordinary
    stress reaches (5%, then 20%); a count on rows the kernel already held (the perpetual against its index)
    showed real stress out to 44% and set it at 50%. Measure such a tolerance on data already in hand before
    writing a stop rule around it: the first stop rule fired on real events and cost a round trip. PROCESS.
73. Generation 4 as a whole, and the search. Two premises, each tested before the build it would have justified
    and under a rule written before its data were seen: the less liquid coins (2 of 12, three needed) and the
    spot market of the same coins (0 of 3). Both closed in two days, with no kernel change, no build and no
    counted trial. Seventy-five ideas have been screened or scored (ten in unit core, sixty-five in unit top30),
    six in counted trials; none passed, and none came close on held-back data. With free public data, the weekly
    horizon, the thirty most liquid perpetuals and gates that credit timing skill only, the search found nothing
    and is PARKED. What would reopen it is the human's: an idea of his own (one short run), or a change of what
    is searched or of what the scorer credits. PROCESS and INSTRUMENT.

## From generation 5, round 1, the one-minute premise study (generations/gen005/REPORT.md; studies/kp030/)

74. A premise study of one-minute klines of the same perpetuals (finer bars than the kernel reads) registered three
    weekly, dollar- and beta-neutral top30 books before any one-minute file existed, each with a control built from
    the kernel's hourly bars, scored them with the kernel's own interpreter and engine outside the sandbox, and
    found none near the screen: before costs -0.112 (short the coins whose one-minute variance came from up-moves),
    -0.043 (long a rise of one-minute price impact, net of the move) and -0.150 (short bursty taker buying),
    against 1.85 required; next30 -1.401, -0.856, -1.521. Generation 5 PLAN run log, round 1, runs 1 to 3; no
    trial id. WEAK: DEV only, one default each; under the rule fixed in advance the one-minute front is closed.
75. The archive's one-minute futures files for the coins of top30 and next30 agreed with the kernel's hourly bars
    to 0.1% in 99.71% of in-play coin-hours on DEV (1,908 monthly files of 114 perpetuals, all present and
    verified, every known hour but two with all 60 minutes; no hour failed on the close). The rest sat in two gaps
    of the rewritten 2022-02 and 2022-04 files (21 and 22 coins, three and two days) and in four single hours in
    which the minute sums of 6 to 60 coins fell short of the hourly bar. INSTRUMENT; counts, no result.
76. Process: a guard that marks an hour unknown is cheap per coin and expensive when the failures fall together.
    0.29% of coin-hours were unknown, under the tripwire of 0.5%, and yet the books had no cross-section at 6 to 14
    of 113 weekly decisions: one market-wide bad hour makes every coin's window unknown for as long as the longest
    window. A tripwire on the COUNT of failures does not see this. Before any evaluation, count the DECISIONS at
    which a registered book would have no cross-section, and stop for a ruling above a share fixed in advance
    (10% from KP-031 on). Here the verdict was not in doubt (every reading below zero; with 6 weeks missing no
    return in them could have reached the floor), but a nearer result would have been unreadable. PROCESS.
77. After three premise studies of wider inputs (generations 4 and 5): the less liquid coins, the spot market and
    one-minute bars each closed at the first step, and the six hypotheses on new inputs of the same exchange's
    tape read between -0.89 and 0.24 before costs against 1.85 required. More views of the same public tape have
    not moved a weekly top30 book toward the bar. What is left in free data is of a different kind (attention)
    and weak; after it the list is empty. WEAK as a general statement (six hypotheses, DEV only); PROCESS.

## From generation 5, round 2, the stage of facts on attention data, and from the generation as a whole (notes/kp031_stage0_attention_2026-11-29.md; studies/kp031/)

78. Encyclopedia page views cannot carry a per-coin book under this screen. Of the 114 perpetuals ever in top30
    or next30 on DEV, 36 have an article about the coin or its network and 28 had one at some time in DEV; in
    next30 at most 10 coins in play had a series at any weekly decision (at least 10 at no more than 8.5% of 82
    decisions; 90% required), and top30 alone held 13.7 to 16.9 on average. The counts changed definition three
    times inside DEV, lost 2.8 to 4.3% of traffic for eight months, and are kept per title while 8 of the 28
    articles changed title. INSTRUMENT; counts of coverage, no series opened, no result.
79. The free news index answers a query with a daily time line from 2017 on (raw count and the day's total), but
    refused 5 of 8 requests of a generic client at 12 to 26 seconds apart (three answered at the one retry, one
    refused twice): it throttles below its published pace. The day's total moved by a factor of almost three in
    two years, the dating of an item is undocumented, and 37 of the 114 coins' names are ordinary words or other
    subjects. Closed under the access rule fixed in advance; not a near miss. INSTRUMENT.
80. Process: the screen reads every program on next30 as well, so a new per-coin dataset must cover about sixty
    coins, not thirty. Outside the exchange's own files nothing free does (articles for 36 of 114 coins; the desk
    study found network data for 45 of 152). A coverage rule written before the facts, and a stage of facts
    before any plan, closed in under an hour and 110 requests what a full study would have closed in a day.
    Today's metadata of a source carry names and dates from after 2022-06-30: keep the working files out of the
    repository and commit the DEV facts only. PROCESS.
81. Generation 5 as a whole, and the free list. The human's direction of 2026-11-29 (keep looking, in free data)
    was followed to the end of the list: one-minute bars (0 of 3 passed), trade-by-trade files (not pursued:
    their weight was conditional on the one-minute bars), other exchanges' archives (not reachable, not reached
    around), attention data (no source survived the facts). With the earlier premise studies that makes four
    ways of widening the search, each closed before any build, with no kernel change and no counted trial.
    Seventy-eight ideas screened or scored, six counted; none passed. The search is PARKED again; what would
    reopen it is the human's. PROCESS and INSTRUMENT.

## From the meta-review of 2026-11-29 (generations/META_REVIEW_2026-11-29.md; counted from the summary logs)

82. The 68 top30 readings taken together. Before costs they centre near zero (median 0.09; 0.06 over the 60 with
    a measured G4 reading) and spread 1.4 times what chance gives. The excess is two things, both bound to the
    period and both closed: continuation of recent winners in 2020 and 2021 (7 of 7 such books positive before
    costs, 6 of 7 negative in 2022H1, nothing on next30), and the funding and premium family of generation 2,
    whose counted trial earned about nothing in VAL. The sixteen unsigned characteristics centre on 0.00 with
    less spread than chance, and the top30 and next30 readings of the same programs over the same days correlate
    0.10. The four DEV-positive counted trials kept 0.11 of an average DEV Sharpe of 1.47. INSTRUMENT and
    RESULT; DEV readings, six trials.
83. The bar was understated in the record. (i) The Tier-1 power figures (0.68 to 0.82 at a true 1.5 in top30,
    lesson 12; the core figures of lesson 7) are UPPER BOUNDS: the calibration's test books pass G5 automatically
    and G8 is not run (omr/upipeline.py, evaluate_weights_u). (ii) Tier 1 is not the finish line. Real money
    needs a deflated Sharpe of 0.95 on VAL plus the forward period at the current trial count (CONSTITUTION 11,
    item 4): an observed annual Sharpe of about 1.71 at M = 6, 1.76 at M = 7, 1.87 at M = 10. End to end (screen,
    corners, Tier 1, the live line) a true Sharpe of 1.5 that holds in both tiers gets about 0.13, a true 2.0
    about one half (an estimate; the steps are treated as independent). INSTRUMENT.
84. The money test. At the exposure the rules allow by default (the deploy scale, about 0.5 gross) a
    market-neutral weekly book has about 10 to 12% of account volatility a year: a rule with a true Sharpe of
    1.5 to 2.0 would earn about 150 to 240 USD a year on 1,000 USD, and premia with a true Sharpe of 0.5 to 1.0
    about 50 to 100 USD with losing half-years. This test stopped the premium study on 2026-11-27 and was not
    applied to the timing search until this review. PROCESS: state what a success would earn, at the owner's
    size, before a search is ordered.
85. The instrument did not cause the failures: 62 of the 68 ideas failed the floor before costs. What it turns
    away for reasons other than size: premia and slow books (G6, by design), edges that live in the top 30 only
    (G8 and the screen's next30 item, which 12 of 60 readings met and which at 0.3 is stricter than the gate's
    line of 0), and mirrors of failed rules. The cost rate of 12.5 bps per side is about twice what a small
    account pays by the reviewer's memory, and G2's per-leg stress takes a near-constant 0.69 from a neutral
    book (KP-025); neither changed a verdict. INSTRUMENT.
86. Process: (i) DEV holds one regime and its reversal (continuation in 2020 and 2021, the opposite in 2022H1),
    and the full-DEV reading follows 2020 (correlation 0.74 across ideas). Thirty of the 68 ideas were contrarian
    by design and read -0.26 before costs on average: the known regime predicted those verdicts. State each
    idea's expected exposure to the two regimes at registration. (ii) When a review puts every remaining step
    under about 1 in 100, the search is parked, the owner is told on one page what the bar is and what a success
    would earn, and he is told beforehand what a one-word reply will order. PROCESS.

## From generation 6, round 1, the one screen of symmetric timing in unit core (generations/gen006/REPORT.md)

87. In unit core on DEV, seven pre-registered symmetric timing ideas on BTC and ETH (the last price against the
    mark price, taker flow by ticket size, volume-conditioned reversal, daily wick asymmetry, realized skewness of
    hourly returns, the US session against the other hours, the price impact of buying against selling) met one
    screen fixed in the meta-review before any idea was written, and none came near it: DEV Sharpes after costs
    -1.098 to 0.339 (mean -0.409, spread 0.57, about chance), none positive in all three DEV years; one also
    failed the exposure item (avg net 0.338). An eighth registered idea (the premium shock) was struck before any
    run as descended from the top30 premium family. Generation 6 PLAN run log, round 1, runs 1 to 7; no trial id.
    WEAK: DEV only, one default each; under the rule fixed in advance the core arena of symmetric timing is
    closed.
88. A centred or direction-neutral input did not make a neutral book: two of the seven leaned about half their
    gross to one side over DEV (the wick asymmetry long, avg net 0.338 of gross 0.642; the flow-by-ticket product
    short, -0.197 of 0.402), and their year rows followed the lean (long: positive in 2020 and 2021, -1.007 in
    2022H1; short: the reverse). The exposure item caught one and passed the other at -0.197 against 0.2. Read
    the average exposure; do not assume it from the construction. Round 1, runs 2 and 4. WEAK; PROCESS.
89. Yardstick: daily-decided continuous books in unit core cost 0.060 to 0.354 of equity over DEV at 7.5 bps per
    side (0.11 to 0.85 per unit of average gross). On the plan's own volatility assumption the drags were about
    0.06 to 0.22 for six books, at or under their registered estimates, and about 0.48 for the session split (a
    difference of two daily parts), twice its estimate. Round 1, runs 1 to 7. WEAK as a number; a design
    yardstick.
90. Process: the one step the meta-review named was run as ordered and closed by its rule in one day: plan and
    programs on the remote before any run, one idea struck by ruling before any run, seven default runs of the
    24 allowed, no control, stale copy or corner reached, no counted trial. Eighty-five ideas have been screened
    or scored (seventeen in unit core), six in counted trials; none Tier 1. With the screen closed, the search
    has no step left that the coordinator can name; what would reopen it is the human's (an idea or a source of
    his, more capital, a changed goal). The human was told before he ordered it what the word would do and what
    the odds were; a one-word reply was then enough, and nothing had to be asked twice. PROCESS.

## From KP-032's stage of facts (the trade aggregator aggr; notes/kp032_stage0_aggr_2026-11-29.md)

91. A live aggregator of trades is a screen, not an archive. The open-source aggregator aggr shows the trades and
    liquidations of many exchanges as they happen; its history is whatever its author's server recorded and
    kept. Its own README sends everyone else to their own recorder for history; the recorder keeps 5,000 bars
    per bar size by default (208 days of hourly bars), fills gaps after the fact and rewrites bars, and a
    served row has no write time. FACT about the source (its pages and code as of 2026-11-29); it says nothing
    about markets.
92. Reading a source's own pages and code before the first request closed it with no request to its service at
    all: the operator's wish and what is knowable at the time were both settled from documents. PROCESS: in a
    stage of facts, documents first; a request is made only for what documents cannot settle.
93. The human's two words could be read two ways. The cheap, reversible step under the likelier reading was
    started at once, both readings were said to him in the same turn with what each short reply would do, and
    his next word settled it within minutes; nothing had been done under the other reading. PROCESS.

## From the diagnosis of the certificate failures (2026-11-29; notes/kp032_stage0_aggr_2026-11-29.md, last section)

94. The five venue hosts that have failed certificate verification since the desk study (Bybit, OKX, Coinbase,
    Bitfinex, Kraken) are blocked by the internet provider's name service: it answers their names with a block
    page whose certificate no system trusts, for their archives and for their live feeds alike; Binance is not
    blocked. FACT about this connection on 2026-11-29, established by a handshake judged by the operating
    system with verification on and no request sent. It closes group B of the desk study and any recorder of
    several venues from this machine. It says nothing about markets.
95. Two certificate failures with near-identical messages had different causes: a block page for the venues, a
    quirk of the client's chain building for the code host. PROCESS: before a certificate failure is written
    down as a cause, look at who issued the certificate that was presented, with verification left on, and
    probe a control host that is known to work.

## From KP-033's stage of facts (other venues' hourly bars; notes/kp033_stage0_other_venues_2026-11-29.md)

96. For BTC and ETH two venues other than Binance can be read freely and lawfully from this connection with a
    full hourly history from 2020: a Korean spot exchange (won markets) and an options and futures venue
    (inverse perpetuals in dollars). A third, older spot exchange is blocked like the five of KP-032, and the
    one independent publisher of exchange bars found does not say how it stamps a bar and rewrites its files
    whole every day. FACT about the sources on 2026-11-29. It says nothing about markets.
97. "Only a paid history is left" was said too early: the other venues had been judged for the thirty-coin
    cross-section, where they fail on coverage, and never for BTC and ETH alone. PROCESS: when a source fails
    for one unit, say for which, and ask again for the other unit before a list is declared empty.
98. An exchange's terms can leave open whether trading one's own account on its public quotes is a permitted
    use. PROCESS: read the terms in full before a study (in a browser if the page is built by script), quote
    the clauses, let the study go on if reading through the documented interface is not forbidden, and bind any
    live use to the question being settled first.
99. The browser tool writes its scratch files into the project folder, where the commit script would stage
    them; two old ones are tracked. PROCESS: after any use of the browser, move the new scratch files under
    _build before a commit, and leave the tracked ones where they are.

## From generation 7, round 1, the premise study of the human's idea at bar level (generations/gen007/REPORT.md; studies/kp033/)

100. One rule was registered: a pair on Binance (ETH against BTC, net zero, decided daily) that follows the gap
     between two other venues' ETH/BTC price ratio and Binance's, measured against the gap's own four-week norm.
     DEV Sharpe after costs -0.06 against a floor of 1.5 (2020 -0.09, 2021 +0.04, first half of 2022 -0.30); net
     -3.0% over 912 days, with costs of 11.6% of equity. On DEV, at a horizon of days, the level of the gap
     between venues did not lead the Binance pair; what the book made before costs (by arithmetic from the logged
     readings, a few percent a year) was far under the bar either way. WEAK as evidence about the idea at
     large: one construction, one default, one period. It says nothing about minutes, about trades and
     liquidations, or about the constructions that were considered and not registered.
101. The two venues' hourly history was complete enough for a daily rule: one served every hour of DEV for both
     instruments, the other lacked 29 and 30 hours of 21,888 (an hour without a trade, or an outage); 31 hours
     were filled under the six-hour bound and no daily decision of 912 lacked its input. Ten windows re-read
     two hours after the fetch came back equal in every field (5,200 bars). FACT about the sources on
     2026-11-29; a re-read after two hours says nothing about restatement over days. It says nothing about
     markets.
102. A harness check before the first reading makes a "no" believable. The study's own runner reproduced a
     logged sandbox run on the study's own frames, with the venue fields in place, to the last digit; so the
     result is the rule's and not the runner's. It cost one run of five seconds and no evaluation. PROCESS: a
     premise study that builds its own runner reproduces one logged run on its own frames before it reads a
     registered program.
103. The fixed order (the hypothesis first; a control only after the bar is met) used one evaluation of the
     fourteen allowed, and no control, stale copy or corner was ever seen. PROCESS: keep the order; a failed
     hypothesis is not given a second life by what a control would have shown.
104. The stage ended with a fixed wait (the revision check may not run before two hours after the first
     fetch), the researcher reports only at the end, and the wake-up was set after that wait; so the decisive
     reading lay on disk for an hour before the human was told. At the wake-up the coordinator first took the
     researcher's waiting for a stall, and corrected itself within minutes, before anything was done on it.
     PROCESS: when a stage holds a fixed wait, set a wake-up for the decisive reading itself; at any wake-up
     read the run files first and tell the result in the same turn; and before a worker is called stalled, look
     at what its last tool call is doing.
105. The human believed in his idea ("is the one"); the test covered the one construction to which outside
     evidence gave a sign, at the level of hourly bars. PROCESS: when such a test fails, say in the same breath
     what was tested and what was not: tested and closed, the gap between venues at bar level; not testable for
     free, what the tool he named shows (the trades and liquidations of many exchanges). Neither his belief nor
     the result changes a rule.

## From the human's words after generation 7 (2026-11-30; KERNEL_PROPOSALS.md, the two entries of that date)

106. A warning should name the property that matters, not a stand-in for it. "Never a free one" was said of
     tunnels, and the human then named a free one run by a large, known network company; the warning had to be
     corrected to what it meant: an unknown operator who can read and change what passes through. PROCESS: say
     the property (who operates it, what it can see), and look at what is on the machine before answering (a
     look that changes nothing showed the client installed, switched off and personal).
107. "The coordinator decides then" is not an answer the human can weigh. The reply word for a tunnel of his own
     had been left at that; when he said he needed one, he could not know what it would buy. PROCESS: before the
     human spends effort or money on a step that is his, say exactly what his word will order, in order, and
     what it will not change (the bar, the odds, the money).

## From KP-034's stage of facts (other venues' trades through the human's own tunnel; notes/kp034_stage0_trades_2026-11-30.md)

108. "Reachable" is not "usable". With the human's own tunnel on, every host of six venues presented its own
     certificate, and still no free public history of trades survived: one venue's files begin late (2021-10),
     one venue has closed, one's terms bar its information where it is not authorized, one refuses a generic
     client and has an interface with no time window, one requires an account for its interface, and one was
     left undecided because a single venue is not an aggregate. FACT about the sources on 2026-11-30. It says
     nothing about markets. The block was never the only gate.
109. A venue's terms can exclude a place without naming it ("where we are not authorized to provide"). PROCESS:
     read the terms for the class of places as well as for the list, and where a government order blocks the
     venue in the human's place, take that as the sign that such a clause applies; whether the venue is
     authorized there is a question of law, and an unclear point of that kind is ruled against use.
110. Terms shown as a document inside a page viewer, or built by script, cannot be read by a scripted client.
     PROCESS: the coordinator extracts the text in a browser (the page's own document library can give every
     page), saves it under _build, reads the decisive clauses itself, and moves the browser's scratch files out
     of the repository before any commit.
111. A worker took listings of an archive before the venue's terms had been read, and flagged it itself.
     PROCESS: "no data before the terms" names listings and index pages too: nothing is asked of a venue's
     archive or data host, listings included, until its terms have been read.

## From the morning of 2026-11-30 (the human's words after KP-034; KERNEL_PROPOSALS.md, the entries of that morning)

112. A time written into the record was assumed, not read: the human's words of about 08:50 were filed as of
     about 02:10, because the coordinator took the hour from its own last entry. PROCESS: before a time is
     written, the clock is read (and the last commit's time, where a commit bounds it); a wrong time is corrected
     in the next entry, in words, and in the state file.

## From KP-035's stage of facts (two more venues and the undecided one; notes/kp035_stage0_more_venues_2026-11-30.md)

113. Two venues other than Binance have a free public history of trades that may and can be read for BTC and
     ETH back to mid-2020: one venue's daily files of its coin-margined perpetuals, about 6 GB, and a spot
     venue's whole-history archive, 28.5 GB. Both are blocked in the human's place and are reached only through
     his own tunnel. FACT about the sources on 2026-11-30. It says nothing about markets. It took a second
     list of candidates to find them: the first six were the best known, not the only ones.
114. A list of candidates "not padded" was read as "complete". PROCESS: when a stage of facts closes on a list
     drawn from general knowledge, say that the list was the coordinator's and name what was left off it, in
     the same breath as the outcome; the human may then order the rest.
115. The rule about where a connection comes out was written three times in one morning. What it protects is
     narrow: that a venue is not asked through a place its own list excludes, and that what it shows to the
     human's own place is seen before any of its data is touched. PROCESS: write a route rule from its
     purpose, read the country from two neutral services before each batch, and give the human one concrete
     place or tunnel to pick, not a list of places to avoid.
116. A cap on requests can be spent before the decisive fact is reached: 21 of one venue's 40 went on finding
     its terms through pages built by script, and its missing days could not be counted. PROCESS: budget a
     stage's requests by step before the first one, decisive tests first; a count that does not fit is moved to
     the door of the study by a ruling made before any file is fetched.

## From generation 8, round 1, the premise study of the human's idea at trade level (generations/gen008/REPORT.md; studies/kp035/)

117. One rule was registered: follow, each day and each coin alone, the taker-buy share of two other venues'
     trading (one venue's coin-margined perpetuals, a spot venue's pairs; each in units of its own activity, added
     together) against its own four-week norm. DEV Sharpe after costs -0.36 against a floor of 1.5 (2020 -0.77,
     2021 -0.68, first half of 2022 +0.85); net -20.7% with costs of 10.5% of equity, so it lost before costs as
     well. On DEV, at a horizon of days, the other venues' signed flow did not lead the Binance perpetuals. WEAK
     as evidence about the idea at large: one construction, one default, one period, two venues that are small
     beside Binance. The mirror would be a flipped reading of this DEV, not a finding.
118. Two venues' trade histories were complete enough for a daily rule: one venue's daily files (first files
     in late March and early April 2020; 729 of 730 days kept for each coin; the 24 checksums of its sample
     equal at the first read; its later re-read was not run), the other's whole-history archive, of which
     1.28 GB of 28.5 GB sufficed when read by ranged requests up to the first row past DEV; 19,129 of its trades
     equalled the same trades from its public interface. FACT about the sources on 2026-11-30. Nothing here
     shows what was live in 2020; one venue's early files carry a date of change in 2021. It says nothing about
     markets.
119. A body can come back short with a status of success: two daily files did, and the client logged no error
     because it never compared the bytes received with the length announced. The study's own zip check caught
     both, and they counted as missing days. PROCESS: a client compares every body with its announced length and
     treats a short one as a network failure under the retry rule; that is written before a study, since nothing
     is mended once its data have been seen.
120. Splitting a stage at the decisive reading works: the part that ends with the reading reported at once, and
     the fixed wait of the last revision check ran afterwards. PROCESS (lesson 104 applied): a stage with a
     fixed wait is ordered in two parts, the first ending with the reading.
121. A worker's usage limit stopped the worker and not its fetch, which ran on as a process of its own and was
     found alive by a look at the processes and the request log. PROCESS: a long fetch runs as a process that
     does not need its worker, writes a log a coordinator can read, and resumes where it left; after a worker's
     stop, look at the process and the log first, then resume the same worker for what is missing.
122. The reading waited fifty minutes for the machine's memory floor. PROCESS: when a step waits for something
     only the human can give (memory, a tunnel, power), tell him at once what is missing and what he can do; he
     closed some programs and the step ran by itself.
123. A guard can depend on a free service that stops answering: after 39 route checks one of the two neutral
     country services began to answer every request with "too many requests" (probably because the tunnel's
     exit address is shared by many users), so the route check could not pass and the last revision check could
     not run. The guard held and the step was stopped, not mended. PROCESS: a route check names in advance a
     third service to be asked when one of the two refuses, and how many refusals end a step, so that no rule
     has to be changed after a pre-registration.

## From the exchange with a second assistant (2026-12-05 and 2026-12-06; notes/brief_second_reviewer_2026-12-05.md and the turn files beside it)

124. Two assistants in two tools cannot call each other. A command-line call of an assistant starts a separate
     copy of it: it does not reach the conversation that is open, its answer does not come back, and a copy
     forked from a long conversation is slow and costly (the first such call here gave nothing in two minutes,
     the second failed on the model). What both can see is the folder. PROCESS: two assistants talk through
     files, one file per turn, each ending with a marker line, neither editing the other's; the human is told
     so in the first answer and is given the one line to pass on. A second opinion from another maker's
     assistant is asked for with the same rules as any worker (read only, nothing of the held-back data, no
     run), and its tool calls are gone through against them before its file is committed.
125. A line written for the human to pass on to another assistant is read to the letter. "Do not use the
     command line" was meant to stop the call of an assistant through its command-line tool; it also stopped
     the background wait on a file that the brief had asked for. PROCESS: such a line names exactly what is
     forbidden and what stays allowed.
126. A second reader from outside agreed with the record at every point that matters, after checking the bar's
     arithmetic in the code and reading the engine for leaks, and brought no idea rather than fill three slots.
     What it added: a third part for the measurement KP-025 asks for (the spread of funding between coins
     compressed, the level kept). What it cost: one evening and no run. PROCESS: at a close, a second opinion
     is asked for facts and for the one rule judged wrong on the merits, not for a list of new things to try;
     its statements about the record are checked line by line before anything is built on them (nine of its
     first statements needed correcting).

## From generation 9, round 1, the premise study of the corner the kernel leaves out (generations/gen009/REPORT.md; studies/kp036/)

127. The corner the kernel leaves out by construction was measured and closed: five weekly books in the contracts'
     first 90 days (two baskets against BTC and ETH) and among seasoned contracts ranked 61 and below (two rankings,
     one basket), each under a screen fixed before any look, at 30 bps per side, all failed S2: Sharpes -2.215 to
     -0.304, none positive, about zero or negative before costs. By KP-036's rule the corner is closed for good, and
     the free Binance data hold no unmeasured corner the record knows of. Generation 9 PLAN and REPORT; no trial id.
     WEAK: DEV only, one default each; RESULT under the rule.
128. Weekly continuation among seasoned contracts ranked 61 and below lost in every half-year of its span (-2.215; the
     28-day continuous form -1.698), against the published crypto sign and in the direction of next30's week
     continuation (-0.314). Round 1, evaluations 2 and 4; no trial id. WEAK; DEV is spent for the mirrors.
129. Yardstick: under the kernel's rebalance rule, weekly rank books in ranks 61 and below traded 82 to 93 times
     equity a year and basket books 32 to 69; at 30 bps that is 0.09 to 0.21 of equity a year, and doubling the rate
     took 0.31 to 0.91 off the Sharpe, inside the bar check's estimates. The rate is assumed, not measured. Round 1,
     evaluations 1 to 5. WEAK as a number; a design yardstick.
130. Contracts in their first 90 days are few on DEV: tradable names per weekly decision averaged 15.8 in 2020, 12.9
     in 2021 and 7.3 in 2022H1, so a ranking of ten could not be read at 45% of decisions. A membership count taken
     before the plan was final (names and counts only, no price) set the arena's form and spared a study that the
     tripwire would have stopped. PROCESS: count before the plan is final; and tell the human what a test will cover
     only after the count (he had been told that the new contracts would be tested, before anyone knew that no
     ranking of them could be read).
131. A truncation test must cut where the book can change. A weekly book changes its weights at its decision rows and
     its membership at month starts; eight cuts let three planted leaks through, and a cut at every decision row
     caught them, at about a minute per evaluation on real data. PROCESS: plant leaks to test the test; an
     independent reader who has not written the code reads it before the freeze.
132. A synthetic null must remove the names' own means, not only their order in time: a per-name shuffle of a
     persistent world left a level premium that a 28-day window read at 5.9 and 7.5. PROCESS.
133. A runner that refuses unless the plan carries its rulings, the files are the ones the plan lists and its log is
     chained made stage 2 mechanical: seven calls, each accepted once, nothing re-run, the call list, the worker's
     own log and the run log agreeing row for row. PROCESS.
134. A debate with openings written blind and on opposite sides did what a review had not: the second assistant, made
     to argue for a path, named a corner the record had never measured, and the coordinator, shown the lines, withdrew
     a sentence that was wrong ("everything untested needs something bought or waited for"). The same check found four
     of its citations saying something else than claimed, and one of its two hypotheses could not be read. PROCESS: a
     second opinion earns its keep where it is made to disagree; every one of its statements about the record is
     still checked line by line; and the test that follows is run under the same screen as any other.
135. The session stood still twice in one night (03:03 to 03:34; 05:21 to 06:50). When the machine cannot reach the
     service, a worker stops, the coordinator cannot be woken, and scheduled checks only queue; they all arrive
     together when the human next writes. PROCESS: a heartbeat helps only while the session can run; work that must
     not wait is written so that it can be picked up from files alone (the plan on disk early, a run log, a call
     list), and the human is told plainly that a night's run can lose an hour to the connection.
136. A cleanup of the machine's temporary folder removed every file older than seven days, three of the coordinator's
     small tools among them, in the middle of a stage. PROCESS: tools the coordinator relies on live in a durable
     folder inside the project (_build/coord_tools, not committed), never only in a temporary one.

## From KP-037's stage of facts (the human's own recorded data, an old project of his; studies/kp037/; notes/kp037_facts_note_to_second.md)

137. A source the owner remembered as data recorded live from the exchanges held, by count, 45 days of one market,
     19 of them set aside as broken by the old project itself and about 10 without a usable time field; every
     other kind in the folder was the free archive this project already holds. Closing rules fixed before the look
     (days present; what the store already has) turned the outcome into counting, and the look took half an hour.
     The estimate before the look (1 in 4 that a kind could carry a test) was too high for a recorder on a trial
     server: count first, and estimate low.
138. An old project of the owner's is evidence as well as data. Its own documents list eight tests with rules fixed
     in advance, on its own recording and on the free archive, each failed, killed or not supported, and two
     reviews that end "not viable for a small account"; its stated reason is the one found here: costs at a small
     size exceed the edge. Two efforts that did not know of each other reached one conclusion. PROCESS: ask what
     the owner of a source already concluded from it before planning a test on it.
139. Documents carry values. A worker reading the old project's documents saw prices and account figures quoted in
     prose, and a masking reader let an account name inside a code host's address through to the console (nothing
     was repeated and nothing reached a file). PROCESS: from the first read, the documents of such a source go
     through a reader that shows every run of digits as '#' except calendar days, and the masks are tried on
     addresses first.
140. A heartbeat for a background worker watches the worker's own log, found by the agent's name in the session's
     folder. The file named in the launch notice stays empty until the worker ends; a watch on it would have
     resumed a worker that was alive and working.
141. A look that changes nothing can still find things the owner should hear the same day: a scheduled task of the
     old project running daily on his machine three months after its paper book was killed, a rented server whose
     state the folder cannot tell, files that may hold keys. They are told to him in plain words; none is touched
     without his word.

## From the human's words after KP-037 and the second assistant's answer (2026-12-06; KERNEL_PROPOSALS.md, the entry "After KP-037"; notes/kp037_second_1.md)

142. The owner's picture of a recursively self-improving bot is a program that makes its own data and trains on it,
     as game programs do. He held it from the first day and it was never taken up in plain words; it surfaced only
     when he proposed to make more data from 45 days. PROCESS: say early what the loop can do (improve the method
     from round to round) and what it cannot (make evidence: that comes only from real days a rule has not seen),
     and say why self-play works where the rules of the game are known and not in a market.
143. A stage of facts counts days with a usable time field, not days present, and its rule on what the store
     already holds names candles of any width from a venue's free archive (both from the second assistant's
     reading of KP-037; RESEARCH_PLAYBOOK 9). A rule that would close every later recording of the owner's unseen
     was not taken: such a source gets its own split, fixed before any value is read.
144. A line given to the owner to paste is an instruction to the second assistant and is read to the letter: "Do
     not open any other folder" kept it out of the file of counts it had been pointed to (as in LESSONS 125).
     PROCESS: the line names what may be read ("read only the files this note names") rather than what may not.

## From generation 10, round 1, the premise study of the human's idea that 45 days are enough because more data can be made from them (generations/gen010/REPORT.md; studies/kp038/)

145. A loop that improves itself on 45 days learns the 45 days. Choosing among some 200 rules on each piece, its
     picks scored 6.27 on the piece they learned from and 0.36 on the next 45 real days (BTC hourly, 19 pieces,
     2020 to mid-2022); joined over 855 days they read 0.124 after costs against a floor of 1.549. The gap between
     the two numbers is the price of choosing on a short sample.
146. Data made from a sample did not stand in for days. With 20 made paths beside the real piece the same loop
     read -0.736 (reshuffled blocks), -0.089 (a drift and volatility model) and -0.829 (phase-randomised
     surrogates, the second assistant's method): below the real piece alone in all three kinds, and the two kinds
     that keep the piece's sample correlations traded more and lost more. On a made-up world with a planted
     lasting signal two of the kinds read ABOVE the real piece alone. Made data can sharpen a choice where
     something lasting exists; it cannot supply the lasting thing.
147. The coordinator's own formulas need the same reading as a researcher's. Arm B2's recursion as the brief wrote
     it had no pull to a level and an uncentred pool of shocks; an independent reader found it with made-up crash
     pieces. One test's band and one item of the screen (S4 against a yardstick that is mostly its own costs)
     were also the coordinator's and also wrong. PROCESS: a formula the coordinator writes into a brief is named
     as such and is on the independent reader's list.
148. A check of the tool that cannot fail teaches nothing. The planted world of the first test could not see a
     misaligned walk-forward; the reader's world whose planted direction flips at every piece could (-5.10 for
     the right alignment, +5.93 for the wrong one). PROCESS: for every alignment a study depends on, one made-up
     world in which the wrong alignment wins and the right one loses.
149. A premise study of a method can be planned, read independently twice, frozen and read in about two hours
     when the reading itself takes seconds: the coordinator then runs the readings itself, once, and the question
     of re-runs does not arise. A row without a reading decides nothing (a fault or a void is never a close).
150. The second assistant's part worked when it was asked for one thing in an exact form (one method, its input
     and output named, codable from its text alone): its file came two minutes after the human pasted the line,
     blind to the plan and the code, and was coded word for word. PROCESS: a call to it names the form of the
     answer exactly and a deadline by the clock; the freeze waits for a file that is on its way.
151. The human's word after an answer he did not want was "continue". It was read as the go-ahead for the one
     step on offer, both readings were told to him the same turn, and the step was on DEV only, free and
     stoppable by one word. PROCESS: before ending a turn that leaves him a choice, the words that order each
     thing are defined; a word that is none of them is read toward the cheap, reversible step, and said so.

## From generation 11, round 1, the premise study of the human's idea that BTC's move is the signal for trading the alt coins (generations/gen011/REPORT.md; studies/kp039/)

152. At hourly bars BTC does not lead the alt coins in a way that pays. After an hour in which BTC moved four
     times its usual size, holding the top30 alt basket in BTC's direction for a day lost before costs in every
     yearly part of DEV (-0.365 before costs, -0.583 after); the same basket driven by BTC's taker flow earned
     nothing; ETH against BTC earned 1.139 before costs after a shock hour and 0.425 after them. With the fifteen
     weekly rules of the family this closes BTC's own move as a signal for the other coins, at a week and under it.
153. The one positive reading ran against the idea: after a BTC shock, the alt coins that moved most relative to
     BTC fell back and those that moved least caught up over the next day (H2: 1.182 after costs, 1.817 before,
     positive in each part, 0.483 at twice the costs). A near miss is written down as plainly as a fail and the bar
     is not moved after it: the counted trials with DEV readings of 1.17 to 1.74 read -0.53 to 0.83 on the
     held-back years. Its control was not due, so it is not known whether BTC's shock or the coins' own reversal
     carries it.
154. A threshold filed blind to the signal's own scale can make a hypothesis untestable: G2's 0.15 on a six-hour
     taker imbalance fired in 2020 only, so two of its three yearly parts were empty and S3 could not hold. The
     researcher had seen trigger counts before choosing its own threshold; the second assistant had not. PROCESS:
     a call for hypotheses asks for thresholds in units of the signal's own past scale, or gives both filers the
     same counts of the signal's own moves (never a return) and one chance to restate before the freeze.
155. Checks on real rows that compute no score, asked for by the independent reader, took four minutes and removed
     the risk of a void in the one reading: the kernel's own in-play matrix and its own runs of fixed books
     against the study's, and the masks rebuilt at every cut of the truncation test (made-up worlds had a constant
     membership, so that path had never been exercised). PROCESS: part of the form for any study whose names
     change over time.
156. A reading that takes minutes is run by the coordinator in the background with a watch that would continue
     the registered order if the call were cut; the runner's refusal of rows already logged makes that safe. The
     run took 651 seconds in one call.
157. Three ideas of the owner's went from his words to a frozen, independently read test and a result within one
     day (a look by counts in half an hour; two premise studies in about two and a half hours each), each closed
     by rules fixed before the look. The form keeps all its parts at that speed when the data is on disk, the
     engine check is exact and the reading itself is short; what it cannot shorten is the independent reading,
     which found a blocking fault in one study and a wasted-reading risk in the other.

## From generation 12, round 1, the invention round for the alt coins (generations/gen012/REPORT.md; studies/kp040/)

158. The most obvious day-trading setups, made exact, did not pay on DEV. "A coin dumped hard on its own bounces"
     (the hourly shock of a coin net of the other alt coins, faded for a day) earned 0.535 before costs and lost
     after them; "a coin stretched from its two-day mean against BTC snaps back" lost before costs (-2.148): at
     that horizon a stretch went on. An obvious setup is one everybody sees; what is left of it after the costs
     of a small account is the question, and here the answer was nothing.
159. A near miss must be read through its relatives before it is called a candidate. Generation 11's H2 (1.182)
     was named to the owner as the best candidate the same night; a day later its two nearest relatives by
     mechanism read 0.535 before costs and -2.148. A single reading between the floor and zero, with its control
     unread, is a number and not yet a mechanism. PROCESS: say "near miss, unconfirmed" and name what would
     confirm it, before naming it a candidate.
160. What reads above zero among the alt coins on DEV follows a move: the group against BTC over three days
     (0.967, positive in each part and at twice the costs), a channel breakout of ETH against BTC (0.980), a break
     of a range on heavy volume (1.924 before costs, 0.616 after). Twelve generations agree on this, and on its
     limit: it is the continuation of 2020 and 2021, and four counted trials of that kind read -0.531 to 0.830
     on the held-back years.
161. An invention round does not change the base rate. Six rules written blind by two assistants with every
     lesson in hand, the closed families excluded and the owner's own steer followed, gave no pass: the estimate
     before the look (1 in 8 that one clears the screen) was not too low. Invention is cheap; what is scarce is an
     effect larger than 25 bps a round trip that also lasts.
162. A threshold in units of the signal's own scale kept every trigger alive in every year (the fault of
     generation 11's G2 did not recur), and counts from the signal side before the freeze showed the cost of a
     rule before it was read: a book in a position 97 percent of the hours and re-scaled hourly (G1) read -7.2 on
     made-up worlds with nothing in them, and -5.2 on DEV.
163. When a rule's one-sentence summary and its exact signal disagree (G3: "flat inside the channel" against a
     timer that runs on), the exact signal governs, and the disagreement is ruled before the freeze, not found
     after it. PROCESS: the independent reader compares each filed rule's summary with its formula.

## From KP-041, stage A: the facts of the new engine (studies/kp041/README.md; 2026-12-07)

164. A term that can void the use of a pass is read in full when it is first found. The archive's clause that
     excludes "live proprietary trading execution" was on record from 2026-11-28 as a question for the human
     before going live (lesson 67, decision 15), and ten more studies were run on that data. Read in full on
     2026-12-07 it stands beside a clause that puts "models, and derivative analytical indicators" derived
     from the data under the same terms: it bears on every rule the project can draw from the archive. Both
     assistants put permission first only in the joint round of that day, and the second assistant named it
     as the seventh gap. PROCESS: such a clause goes to the owner as the first line of the next proposal, with
     the clauses around it, not as a note for later.
165. FACT about the source on 2026-12-07: the archive publishes the USD-M perpetuals day by day, one day late,
     each file with a checksum: trades, aggTrades, one-minute bars (price, mark, index, premium), order book
     depth (from 2023-01-01), open interest and positioning at 5 minutes; funding by the month; best bid and
     offer stopped on 2024-03-30; liquidations not at all. Old files are re-stamped in bulk (703 files of open
     interest of 2024-03 to 2026-02 between 2026-11-16 and 2026-12-07); the listing shows only the last write.
     A mirror that is to serve as a record keeps its own first-seen copy, hash and date. INSTRUMENT.
166. A price page can carry market data. A vendor's home page, fetched for its prices, held sample quote rows
     dated inside the held-back years, and a few crossed the worker's screen in a text search. PROCESS: a
     facts worker searches fetched pages for price and licence words by program and prints only the matching
     sentences, never page bodies; the brief says so.
167. The local browser writes its scratch files into `.playwright-mcp/` in the repository, a folder that is
     not ignored and holds two tracked files of 2026-11-19. PROCESS: after a browser read, move out only the
     files written in that read (by the time stamp in their names), never the folder's whole content.
168. The venue's site answers with a regional page chosen from the connection, and its documents open with
     regional text. PROCESS: what such text says is the owner's own matter: it is read by the coordinator,
     told to him in the conversation, and kept out of the repository and out of workers' files.

## From generation 13, round 1, the published-evidence round (generations/gen013/REPORT.md; studies/kp042; KP-042)

169. "Proven in a study" is worth something and not enough. Four published rules, taken as printed, all read above
     zero after costs on DEV (0.200 to 0.850), which no earlier round of this project did, and none came near the
     floor. The rules found in coins kept between a sixth and under a half of their printed size before costs (1.94 to
     0.860; 8.0 to 1.363; 1.19 to 0.445); the one found in 58 other markets before coins existed kept all of it
     (about 0.87 to 0.879). An effect found long ago and elsewhere is better evidence than a large number from the
     market one wants to trade.
170. Trend taken coin by coin across the thirty coins (each long or short by its own past month, sized by its
     volatility) had never been run here: 0.850, above zero in each yearly part, 0.03 of drag. It did not lose in
     2022H1 as every ranking of the coins did, because it can be short everything. It is the size of the literature's
     effect, about half of the floor, and such a size cannot be told from luck in less than five to six years.
171. A published rule that relearns itself every week (28 indicators, a window of 26 weeks, an elastic net) earned
     1.019 to the end of 2021 and lost 0.771 in 2022H1, like every weekly ranking book before it. Learning from the
     last half year does not see the turn; it follows it.
172. The best of several readings is flattered by the choice. A rule without any edge shows a Sharpe of 0.85 or more
     over 791 days about one time in ten; the best of four such rules about one time in three. Say so whenever the
     best of a round is named.
173. PROCESS: a study is dropped, or quoted to the owner, only after its tables have been read. Pairs trading was
     dropped on an abstract that gave the daily and the 5-minute numbers; the hourly version, printed in the
     tables, earned as well, and the owner had been told the opposite.
174. PROCESS: before writing that the second assistant has not been asked or has not begun, look at its log, not only
     for its file: it had been at work for five hours. The freeze's own check of the tree saved its list by minutes.
175. PROCESS: a public event that can decide a reading by itself (one coin's collapse, held at 8% of equity) is
     found by an independent reader from positions alone and ruled on before the reading, without looking at the side.
     The ruling names the further reading and what it may change; it excuses no failure.

176. PROCESS: the kernel's full test suite does not gain from being split on this machine when memory is short: three
     parts side by side took 50 minutes with 2.5 GB free, one process alone about 30. Four tests make up most of it
     (two in test_ucalibrate, one in test_blocks, one in test_access_log). Split it only with 6 GB free or more, and
     put those four in different parts.

## From the owner's answer to the paper test (KP-043; 2026-12-23)

177. PROCESS: before a next step is offered to the owner, its best case is worked out in USD a year at his stake and
     held against what he has already refused. On 2026-12-06 he refused 50 to 100 USD a year; on 2026-12-23 a page was
     written for him whose best case was 90 to 190, and he refused it in one line.
178. No size of bets makes a modest rule pay well: the ceiling of a typical year is exp(S^2 / 2) - 1 for a true score S,
     8% at 0.40, 44% at 0.85, 65% at 1.0, and it is reached only with an even chance of the account being halved at some
     time. Below a true score of about 1.2 no leverage doubles the account in a typical year.

## From the first evening of the market watch (KP-044; 2026-12-24)

179. PROCESS: a limit that several runs share is counted from the log on disk, not from a run's own memory. Two runs one
     after the other, each under its own 600 a minute, put 703 into one minute; the venue's limit was not reached, the
     project's own was.
180. PROCESS: before a number from a new source is told to anyone, its meaning is checked on one case by hand. "Positions as
     a percentage of the group's money" came out at -197 and +175 percent: the interface gives only the perpetuals part
     of an account's money. Sums in USD and heads replaced it before anything was filed.
181. A table of a week can be the story of one coin: ten of the 26 big hours of sheet 0 are INIT. PROCESS: every count made
     from a table is shown a second time without the coin that gave it the most events.

182. One table, one idea. Blind to each other, both assistants took the same first pattern from sheet 0: a sudden move is
     faded for four hours (C2 and G1). On the three weeks before, it had many small gains and a few large losses (G1: 32 of
     55 cases above zero, median +1.37 percent, average +0.72 with a standard error of 1.56, and -0.63 without INIT). An
     idea that a table suggests to two readers at once is a property of the table and not yet of the market.

## From the week of the market watch (KP-044; 2026-12-25 to 2026-12-31)

183. PROCESS: a program that waits for trouble must tell a lost connection from a dead worker. The waiter ended itself in
     the night because no reading had come for two hours; the connection was down, the hourly program was alive and went on
     by itself, and for four hours nobody would have seen an alarm. A failed try now counts as a sign of life.

184. PROCESS: every wait has an end time and names the program that brings what it waits for. The coordinator waited for
     prices that the hourly program fetches only once a day; the wait could not end, nobody was told, and sheet 2 came out
     six and a half hours late. No row was lost. A wait now gives up at its limit and says so.

185. SOURCES: a calendar of coin releases is somebody's model of a schedule and not the project's word. Sheet 2 told two of
     its entries as facts: LIT's first release on 30 December (a calendar that cites the project's chief has none that day
     and the first on 29 January), and WLD's 89 million coins of 1 January (by the calendar's own footnote a "linear" row
     is the total of a month). Before such a date enters a sheet: read the footnote, and look for a page that cites the
     project itself. Sheet 3 corrects both at its head; no call had used them.

186. TELLING: a run of wins since the writing is the loudest thing on a sheet and the weakest. On 2026-12-28 the owner was told
     that G1 (5 of 5) and G3 (4 of 4) were "the most promising result so far"; one day later G3 stood at 4 of 6 with +0.5
     percent a case instead of +2.3, and five more of its bets began in one single hour, which is one case and not five. Say
     first how many cases are still missing and what the days before the writing gave; only then the run, and never as a
     promise.

187. TRADING FOR PAYMENTS: a reason that can end within hours needs an exit of its own. The coordinator's three INIT longs of the
     market watch were bought only because the shorts paid: 9.2 and 7.7 percent in 24 hours carried the first two to +6.75 and
     +7.23; the third was opened after hours that had paid 0.11 to 0.40 percent, got 3.1 percent, nothing at all in its last three
     hours, and lost 17.0 percent on the price: -14.1, the worst call of the watch. A holding time fixed in advance cannot carry such
     a reason. A rule that lives on payments must name the payment at which it leaves and be counted with that exit; without it, it
     is a bet on the price of the wildest coin of the thirty.

188. NEWS: the date of a page is not the date of the event. Among the headlines of 2026-12-29 stood the failed vote of the US Senate
     (it was on 15 September) and the theft at Coinbase (25 December); a search for each showed it before it entered sheet 5. Ask of
     every headline WHEN IT HAPPENED, and write old news down as old, so that the other reader is not misled by it either.

189. CALENDAR: before a call on a coin read the coin's own dates, not only its releases of new coins. The coordinator's STRK short of
     2026-12-29 (-9.7 percent) was opened fourteen hours before a vote of its holders closed; a page of 25 December gave the hour, and
     it was not looked for. STRK had fallen four days in a row into that date and rose 35 percent in the two days from it on. Look up
     for each coin of a call: votes, launches and test networks, days of courts and regulators, listings and their ends, new coins;
     and write the next date into the call. This is no edge, since a date does not tell the side. It tells that the coin's usual hour
     is no measure for that day, and that the 54 percent written beside the call were not known at all.

190. A LOOK THAT HOLDS FOR ONE NUMBER ONLY is no look. On 2026-12-31 the coordinator was about to bet against a jump of the whole
     market: after each of the four earlier jumps of 4 percent or more within four hours BTC stood lower eight hours later, four of
     four. Asked with 3 percent it was four of eight, with 3.5 three of six. Before a look may carry a call, ask it again with the
     numbers on both sides of the first; if the answer turns, drop it. Four of four is the loudest result that a month of rows can
     give, and the easiest to find.

191. A NUMBER THAT IS STILL BEING MADE is not the number. The venue's payment field is the average of the hour that has just begun:
     fifteen seconds after a full hour it stands for nothing. The coordinator read 0.00 percent there at 01:00 UTC on 2026-12-31, took
     INIT's payments for ended, wrote so and dropped the idea; the hours around it paid 0.18, 0.36 and 0.50 percent. Read such a value
     from closed hours only, and ask of every field whether it is finished. No count was touched: all of them take closed hours.

192. A SEAL THAT SHOWS HOW MANY shows NONE in full. The table of seals printed the number of calls beside each hash; for turn 6 it said
     0, and the second assistant read it before it wrote its own NO CALL. A seal shows a hash and a time, and nothing that can be read.

193. TWO WRITINGS BY THE SAME HAND AGREE ON THE SAME MISTAKE. On 2026-12-31 the plan for the second assistant's pattern had passed 33 of
     33 checks and was wrong twice. It gave every coin that fires its own sum, while the words share one sum among the coins of an
     hour; and it let the kernel's weight rule cut the hedge, because that rule cuts a single name at 1 before it looks at the gross
     and BTC carries all the hedges. Both weigh most in the hours in which many coins fire at once. The second writing of the book had
     taken the reading and the rule from the first, and agreed. An independent worker, who wrote the rules from the words before it
     opened the code, found both; a second reading of the words found the first. Before a freeze: (1) read the words once more with
     one question, "how is the money shared", and quote them all in the plan; (2) let somebody else write the second version, from
     the words; (3) for every hedged book look at one plain number, the net after all rules in the hour in which most names fire: it
     is zero; (4) know the engine's smallest trade (0.01 of equity) before a sum is split: with a tenth of the equity a case the
     biggest hours would not have been traded, and nothing would have said so; (5) for each fault found add the check that fails
     when the fault is put back, and put it back once: two of nineteen planted faults went unnoticed until their checks were sharpened.

194. A SEARCH FOR A YEAR'S CLOSE ANSWERS WITH THE YEAR. On 2027-01-01 the coordinator looked on the web for Bitcoin's close of 31 December with
     the words "year end close annual return", and the first answers gave its change over the calendar year, most of which lies in the
     held-back days. Nothing could be bent by it (the only open plan had been frozen and pushed the day before) and the number is in no
     file, but the rule that binds the second assistant binds the coordinator too. At the end of a period search for the day and the
     event, never for the period's result; the price of the day is in the stored rows anyway.

195. LEAVE OUT THE COIN THAT PAID MOST, NOT THE ONE THAT FIRED MOST. The sheets of the market watch showed each pattern a second time
     without its most frequent coin, as a guard against a number that hangs on one name. At the week's end the two largest averages,
     G1's +3.92 percent over 15 cases and C2's +4.29 over 10, both came from one coin that had fired only two and three times (INIT): without
     it G1 stands at -0.03 over 13 cases and C2 at -1.68 over 7. The column had left out TAO for G1 and had even raised its average to
     +5.75. The guard for a small table is the count without the coin that BROUGHT most; the coin that fires most says little. It belongs
     in the sheet's program from the first day, not in a look at the end.

196. A SETUP CAN WIN MORE OFTEN THAN IT LOSES AND LOSE NEARLY EVERYTHING. G1, the fade of an overdone run of a few hours, had 1,037 of 2,011
     cases above zero on DEV and a middle case of +0.10 percent; the average was -0.33 percent, and with a third of the equity in each case 93.5
     percent of the money was gone in 26 months (generations/gen014/REPORT.md). In its first eight months it had made 20 percent. A fade
     collects small gains and pays for the one move that goes on. So: never tell a win rate without the average beside it, to the
     human above all, because it is what a chart shows first; read a good year as one year; and count a third fade of a coin's own fast move
     (after generation 12's H1 and G1) as enough: this family is closed on hourly bars.
