# Generation 5 - REPORT (one part per round; round 1: PLAN version 1, the one-minute premise study, KP-030)

Generation 5 runs on the kernel sealed on 2026-11-26 (semantic 7d923e7e2375986d; G6 0.05 in unit core, 0.10 in unit
top30), unchanged. It opened under the human's direction of 2026-11-29 to keep looking in free data
(KERNEL_PROPOSALS.md, the entry of that date and KP-030): one free candidate at a time, each tested by a premise study on
DEV before any build. Each part is the researcher's text for its round, saved by the coordinator after its gate,
followed by the coordinator's own part.

# Round 1 (PLAN version 1, the one-minute premise study, KP-030)

## Sources
- generations/gen005/PLAN.md: PLAN version 1 and the coordinator's rulings, as pre-registered in 772ce5b (31,254 bytes,
  sha256 5f1f9b3a88b5e11b...), with the stage-2 run log, the amendments (none), the round's reading and the DEV
  observations appended (40,151 bytes, sha256 5f1d84c583da823d...).
- studies/kp030/ as committed in 772ce5b (unchanged since), and its stage-2 outputs: run_log.jsonl (3 rows),
  m1_coverage.json; the downloader's log in _build/kp030_study/m1/download_log.jsonl (git-ignored); the session's
  scratch outputs gen005_r1/download_1.txt, coverage.txt, run_01_hm1.txt to run_03_hm3.txt, summary.txt, and two
  diagnostics of the coverage count that read counts and known masks only (guard_diag.txt, flat_weeks.txt).
- No returns file, no trial detail file, no calibration file was read; perpetual rows only through the kernel's loaders
  under the DEV ceiling; one-minute files of 2019-12 .. 2022-06 only. No VAL number exists for anything of this round;
  no sandbox or evaluator run, no ledger row.

## The premise and the rule, as fixed in advance
- The premise (KERNEL_PROPOSALS.md, KP-030): the exchange's one-minute klines of the same perpetuals, which the kernel
  does not read, add information a weekly top30 book could use beyond what the kernel's hourly bars give. Tested on DEV
  only, outside the sandbox, before any build.
- The rule, fixed in KP-030 before any one-minute file existed here and made exact in PLAN version 1 and the
  coordinator's rulings, all on the remote before the first file was fetched: a hypothesis passes if it meets the wide
  screen of playbook 8b with the floor before costs at 1.85, then holds at both G5 corners (DEV Sharpe and G4 above 0),
  and beats its control (the same book with the quantity measured from the kernel's hourly bars, on the same coins and
  weeks) by at least 0.5 of DEV Sharpe before costs, every run with the study's truncation test passed. At least one
  pass: an independent audit, then a proposal to admit the finer bars. None: the front is closed and the dataset is not
  proposed. The data rules (a minute belongs to the hour of its open time; an hour's value from that hour's minutes
  only; a missing minute in a traded hour adds nothing; the 0.1% consistency guard against the kernel's hourly bar;
  the 0.5% tripwire) were fixed with it.

## What was run
- Three hypotheses, each a weekly, dollar- and beta-neutral top30 book in the kernel's language, the minute-built
  hourly series served through slot columns of the perpetual table (the loader argument; rulings 1 and 2): H-M1, short
  the coins whose one-minute variance over the week came most from up-moves (relative signed jump variation); H-M2, long
  the largest rise of one-minute price impact per dollar over the last week against the four before, net of the week's
  move; H-M3, short the coins whose taker buying came most in bursts within the hour relative to their selling (four
  slots). Controls (never reached): the same programs on the kernel's hourly bars, coverage matched.
- The download: 1,908 monthly one-minute files of 114 perpetuals kept (the three other months of the plan lie before
  their contract's first month and returned 404, as stage 0 had shown), no checksum failure, no HTTP error, 3,819
  requests, 2,904,900,882 bytes, about 36 minutes. The coverage count: 925,033 of 927,748 in-play coin-hours known
  (925,031 with all 60 minutes); 2,715 failed the guard on volume (two gaps in the archive's 2022-02 and 2022-04 files
  of 21 and 22 coins, and four single hours with every minute present but the sums more than 0.1% off); 0.293% against
  the 0.5% tripwire, not set.
- 3 evaluations of the cap of 14, through studies/kp030/kp030_run.py, in the registered order: the three defaults
  (kernel stage 1 with 25 truncation cuts and 7 start cuts, the study's truncation test over 8 cuts, every reading, the
  screen). About 230 s each. No default passed the screen, so no control and no corner was due. No void run, no fault,
  no amendment, the reserve unused.
- Before any of it (stage 1): the evaluation path, KP-029's reused by import, reproduced the sandbox's logged readings
  of three registered programs exactly through the KP-030 wrapper (60 values, difference 0.0), and 34 synthetic checks
  of the data rules and look-ahead guards passed.

## Result
| hypothesis | DEV | G4 DEV | G2 DEV | pre-cost | next30 | speed max | A of 10; B | years + | names held | first failed |
|---|---|---|---|---|---|---|---|---|---|---|
| H-M1 signed_jumps | -0.514 | -0.916 | -1.232 | -0.112 | -1.401 | 0.003 | 3; 0.255 | 1 | 25.7 of 28.0 | W2 |
| H-M2 impact_shock | -0.386 | -0.729 | -0.993 | -0.043 | -0.856 | -0.021 | 3; -0.051 | 1 | 23.0 of 28.0 | W2 |
| H-M3 buy_bunching | -0.603 | -1.055 | -1.411 | -0.150 | -1.521 | 0.058 | 4; -0.334 | 0 | 25.7 of 28.0 | W2 |

Costs 0.142 to 0.162 of equity over DEV (C/G 0.184 to 0.200); none liquidated; benchmark 0.619; next30 over 100
symbols. Each also failed W3, W4, W5 and W8; H-M2 and H-M3 also W7; H-M3 lost in every DEV year.

## The verdict and what the rule says
No hypothesis passed: all three failed the screen at their defaults, at W2 first, each with a negative DEV Sharpe
(best before costs -0.043 against a floor of 1.85). By the rule fixed in advance, the one-minute front is closed: the
dataset is not proposed to the human. No audit is due. Nothing was submitted; M is unchanged at 6.

## What must NOT be concluded
- "One-minute bars hold nothing" is not established: three weekly constructions (signed jump variation, a fast change
  of price impact, the timing of taker flow inside the hour) were tested, in the thirty most liquid perpetuals, on 2.5
  years of DEV, with the kernel's horizon and gates. Levels of intraday variance (the outside paper's main result) were
  set aside by ruling 9 as a question of what the scorer credits, not of finer bars; other horizons and units were not
  tested and are not proposed.
- The data did not fail on quality: 99.71% of in-play coin-hours agreed with the kernel's hourly bars to 0.1%. But the
  disagreements came in a few market-wide hours, and by the rules as fixed they left the books flat in 6 (H-M1, H-M3)
  and 14 (H-M2) of 113 weekly decisions, the May 2021 crash weeks among them. That is a fact about this measurement,
  not a reason to doubt the verdict: every reading is negative and the floor is 1.85.
- H-M1's last year (3 of 10 stale copies, book median 0.255) is one sub-period of one default with next30 -1.401; a
  descendant would need a parent at 2.5 before costs. H-M3's loss in every year is not a finding of its mirror: DEV is
  spent for it, as for the earlier bets against pressure.
- The evaluation path being exact says the study measured what the kernel would have measured; it says nothing about
  VAL.

## After the round
M = 6, Tier 1: 0, pool 0 of 5. Generation 5: 0 sandbox runs and 0 of 5 counted submissions. Seventy-eight ideas have now
been screened or scored (ten in unit core, sixty-eight in unit top30; the three study hypotheses counted once each), six
of them in counted trials; none Tier 1. The plan's pre-registered prefix of 31,254 bytes is unchanged (checked before
and after the append). studies/kp030/run_log.jsonl and m1_coverage.json are new and to be tracked (ruling 8); the
one-minute files and the piece cache stay under _build/kp030_study/ (3.07 GB) and are never committed. What is left in
free data, as KP-030 listed it and not padded: the trade-by-trade files of the same archive (hundreds of gigabytes, worth
the weight only if one-minute bars had shown something; they did not), attention data (messy, weak evidence, and for
page views the human's consent to send a contact address), and other exchanges' archives (not reachable from this
network, not to be reached around).

## Requests to the coordinator
- LESSONS.md entries proposed for review (numbering from 74):
  - 74. A premise study of one-minute klines of the same perpetuals (finer bars than the kernel reads) registered three
    weekly, dollar- and beta-neutral top30 books before any one-minute file existed, each with a control built from the
    kernel's hourly bars, scored them with the kernel's own interpreter and engine outside the sandbox, and found none
    near the screen: before costs -0.112 (short the coins whose one-minute variance came from up-moves), -0.043 (long a
    rise of one-minute price impact, net of the move) and -0.150 (short bursty taker buying), against 1.85 required;
    next30 -1.401, -0.856, -1.521. Generation 5 PLAN run log, round 1, runs 1 to 3; no trial id. WEAK: DEV only, one
    default each; under the rule fixed in advance the one-minute front is closed.
  - 75. The archive's one-minute futures files for the coins of top30 and next30 agreed with the kernel's hourly bars to
    0.1% in 99.71% of in-play coin-hours on DEV (1,908 monthly files of 114 perpetuals, all present and verified, every
    known hour but two with all 60 minutes). The rest sat in two gaps of the rewritten 2022-02 and 2022-04 files and in
    four hours in which nearly every coin's minutes fell short of its hourly bar; under "unknown is unknown" those few
    market-wide hours took the books out of 6 to 14 of 113 weekly decisions. INSTRUMENT; counts, no result.
  - 76. Process: a guard that marks an hour unknown is cheap per coin and expensive when the failure is market-wide: one
    bad hour across the cross-section empties a weekly book for as many weeks as its longest window. When a guard is
    set, count beforehand on data in hand how its failures would cluster in time, as the spot study's outage rule did,
    not only how many there are. PROCESS.
- No kernel defect was seen. The study's runner refused nothing it should not have; the download was clean; every
  evaluation took about 230 s.

# Round 1 closed: the coordinator's gate and the rule applied (written by the coordinator, 2026-11-29)

The gate. The plan's pre-registered prefix (31,254 bytes, commit 772ce5b) is unchanged, and the stage-2 parts stand
below the rulings (40,151 bytes; 96 lines added, none removed, byte for byte the researcher's append file). The
study's committed files are the pre-registered ones (git shows no difference under studies/ but the two new
outputs). The lock verifies, sealed; all chains verify; the sandbox log is at 95 rows, as before the round;
tests/test_structure.py passes with the outputs in place. The stored one-minute files number 1,908 in 114 folders,
of months 2020-01 to 2022-06 and none later. The coordinator recounted the verdict from studies/kp030/run_log.jsonl:
three rows, every truncation cut equal, Sharpe before costs -0.112, -0.043 and -0.150 against a floor of 1.85, and
G4, G2 and next30 below their lines in all three. It agrees with the researcher's tables. The coverage file reads
2,715 unknown of 927,748 in-play coin-hours (0.293%), under the tripwire of 0.5%.

The rule, as fixed in KP-030 before any one-minute file existed here: no hypothesis passes, so the one-minute
front is closed and the dataset is not proposed. No audit is due.

What the coordinator adds.
- Nothing came near. All three read below zero before costs and lost after them; each also failed G4's and G2's
  readings, next30 and the years item. H-M1 carried the best outside support of anything tested in this project
  (the sign of the stock literature and of one paper on cryptocurrencies) and lost 2020 at a Sharpe of -2.5.
- The flat weeks are the coordinator's miss, and they do not change the verdict. The tripwire fixed in KP-030
  counted unknown coin-hours and did not ask how they would fall in time. They fell together: four single hours in
  which the minute sums of 6 to 60 coins were short of the hourly bar, and two gaps in rewritten files. Under "an
  unknown hour is unknown" one such hour makes every coin's window unknown for the length of the window, so the
  books had no cross-section at 6 (H-M1, H-M3) and 14 (H-M2) of the 113 weekly decisions with a unit. LESSONS 72
  said to measure a tolerance on data in hand before writing a stop rule around it; no minute data were in hand,
  and what was missing is a second tripwire, on the number of DECISIONS left without a cross-section. It is added
  to the form (playbook section 9) and to the next study.
- Why the verdict stands all the same. The rule was fixed before the data and is applied as written; a re-run
  under a changed rule after the readings were seen is what the pre-registration forbids, and the reserve was for
  void runs only. And the readings leave no room: each book was in the market at 99 to 107 of the 113 decisions
  and earned nothing there before costs. A rough count, treating a book's weeks as alike: with 6 weeks missing,
  no return in them could lift a book that is flat elsewhere to 1.85; with 14 missing, every one of the fourteen
  would have had to earn more than two and a half times an ordinary week's standard deviation, in the same
  direction. The controls would have been flat in the same weeks.
- The data and the scoring are not in doubt. The one-minute files and the kernel's hourly table are two views of
  one tape, as assumed: 99.71% of in-play hours agreed on quote volume within 0.1%, and every one of them on the
  close. The scoring was the kernel's own (its interpreter, stage 1 and engine, called from outside; sixty logged
  readings of three registered programs reproduced exactly; 34 synthetic checks of the data rules).
- What it cost: one night of one researcher, 2.9 GB of public files (under _build/, never committed; they can be
  deleted), three runs of four minutes.

Where the project stands. Seventy-eight ideas have been screened or scored (ten in unit core, sixty-eight in unit
top30), six of them in counted trials; none passed, and none came close on held-back data. Fifty-two were put to
a wide screen; none passed. Since the review of 2026-11-26 three ways to widen the search were each tested by a
premise study before any build and closed: the less liquid coins (2 of 12), the spot market (0 of 3), one-minute
bars (0 of 3). The six hypotheses on new inputs read between -0.89 and 0.24 before costs against 1.85. Generation
5 stays open as the generation of the free-data direction: 0 of 5 counted submissions, 0 of 60 sandbox runs, 3
study evaluations of a cap of 14 in round 1.

What is left in free data, as the human is told (KP-030 listed three things).
- The trade-by-trade files of the same archive: NOT pursued. KP-030 made them worth their weight only if the
  one-minute bars showed something, and they showed nothing; the desk study put them at 0.5 to 1 TB and their
  new content in a class already closed (flow, ticket size).
- Other exchanges' archives: NOT reachable from this network, and not reached around.
- Attention data (page views of encyclopedia articles, counts of news items): the LAST candidate, a different
  kind of information from the tape, messy and with weak evidence. It is filed next as KP-031 and starts with a
  stage of facts only, because two things can close it before any series is opened: whether enough coins of
  top30 AND of next30 (the screen reads the same program there) have a series at all, and whether the sources
  serve a client that sends no contact detail of the human's. The coordinator's estimate, said in advance: a few
  chances in a hundred.
After KP-031 nothing free, long enough and clean is known to the coordinator. The list is then empty, and that is
said to the human as it is: the search does not go on by inventing a front, and no test is loosened.

# Round 2 (KP-031, attention data): closed at the stage of facts; generation 5 closed; the free list is empty (written by the coordinator, 2026-11-29)

Round 2 had no plan and no run. KP-031 (KERNEL_PROPOSALS.md, 2026-11-29, commit 8eed84c) fixed a pass rule, a
coverage rule and the data rules before any attention series existed here, and ordered a stage of facts first.
The researcher's report of that stage is saved as notes/kp031_stage0_attention_2026-11-29.md; its scripts and
outputs are in studies/kp031/.

What was done. 110 scripted requests under a generic client name with no contact detail: 8 to the page-view
service (a subject that is not a coin, days of 2019), 94 for public page metadata of the encyclopedia (which
article is about which coin, when it was created, how it was renamed), 8 to the news index (a subject that is
not a coin, days before 2020). No count of views or of news items of any coin, for any day, was requested: the
coordinator went through the request log by script (no use of the page-views property; the page-view paths name
articles on volcanoes only; the news queries likewise).

Page views: CLOSED by the coverage rule. Of the 114 perpetuals ever in top30 or next30 on DEV, 36 have an
article about the coin or its network, 6 more are judgement calls, 72 have none; 28 of the 36 existed as articles
at some time in DEV. Counted with the kernel's own in-play masks at the weekly decisions: in top30 at least 10
coins in play have a series at 93 to 99% of the 113 decisions and 13.7 to 16.9 on average; in next30 never more
than 10, and at least 10 at no more than 8.5% of its 82 decisions, against the 90% the rule requires. The verdict
is the same for every reading of an article's start, for 7, 28 and 56 days of history, and whichever way the six
judgement calls go; even counting every article that exists today regardless of dates, next30 reaches 26 to 59%.
The series themselves would not have carried a fair test either: the definition of the counts changed three
times inside DEV (2020-04-29, 2020-07-01, 2020-08-24), 2.8 to 4.3% of traffic went unrecorded from 2021-06 to
2022-01, counts are kept per title and 8 of the 28 articles changed title inside DEV, and some articles were
created during the very events a study would try to foresee.

News counts: CLOSED under the access rule. The index answers a query with a daily time line from 2017 on (raw
count and the day's total), so the raw files would not have been needed. But with the generic client, at 12 to 26
seconds between requests (its own notice asks for one every 5), it refused 5 of 8 requests: three were answered
at their one retry, the fourth was refused twice. It throttles such a client rather than bans it, but it does not
serve it at its published pace, which is what KP-031 requires; its notice points to an e-mail address and to bulk
files, no contact is sent, and the bulk route is the weight the desk study had already declined. The coordinator
adds, so that this is not read as a near miss: the day's total moved by a factor of almost three within two
years, whether an item is dated by publication or by first sight is not documented, nothing is known about
restatement of past counts (the repeat that would have tested it was not sent), and 37 of the 114 coins' names
are ordinary words or other subjects. The human can reopen it with a word (a retry at a slower pace); the
coordinator's estimate for it is one or two chances in a hundred.

The rule, as fixed in KP-031 before the facts: no source survives stage 0, so the attention front is closed and
nothing is proposed. No series was opened, no hypothesis written, no evaluation run. No audit is due.

The gate. git shows only studies/kp031/ as new; the lock verifies, sealed; all chains verify; the sandbox log is
at 95 rows; tests/test_structure.py passes with the folder in place. The files built from today's page metadata
(titles, lists and dates from after 2022-06-30) are kept out of the repository, under _build/; the map committed
holds the DEV facts only, and the coverage count reproduces from it.

Generation 5 is closed with it: 0 of 5 counted submissions, 0 of 60 sandbox runs, 3 study evaluations outside the
sandbox (round 1), a stage of facts (round 2). The free list the human asked to be searched is EMPTY: the
one-minute bars are closed (0 of 3), the trade-by-trade files are not pursued, other exchanges' archives are not
reachable from this network, and neither attention source survived the facts. The coordinator knows nothing else
that is free, long enough and clean, and does not invent a front.

Where the project stands. Seventy-eight ideas screened or scored (ten in unit core, sixty-eight in unit top30),
six in counted trials; none passed, and none came close on held-back data. Four ways to widen the search were
each tested before any build and closed: the less liquid coins, the spot market, one-minute bars, attention
data. THE SEARCH IS PARKED AGAIN. The kernel stays sealed and ready: a single idea or a source the human brings
is tested in one short run or one stage of facts. Everything else (another horizon, what the scorer credits, a
slower retry of the news index, paid data, live trading) is his decision, and none of it is recommended by the
evidence so far. None of his money belongs in any rule tested here.

The kernel's full test suite is run at this close, as the playbook asks; its result is recorded in STATE.md.
