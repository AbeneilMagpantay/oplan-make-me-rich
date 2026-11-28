# Generation 5 - PLAN version 1 (round 1: the one-minute premise study, KP-030), stage 1, written 2026-11-29 before any one-minute file exists here

## Head

- What: a premise study of the exchange's ONE-MINUTE klines of the same USD-M perpetuals the kernel reads hourly, on
  DEV only, outside the sandbox and the kernel, under the rules KP-030 fixed in advance. Why: admitting them would be a
  re-key (a build, audits, about 13 machine hours), so the premise is tested first with the tools as they are, in the
  manner of KP-029's study, whose scoring path is reused. By whose direction: the human's of 2026-11-29 ("not
  everything we need is paid we just need to keep looking for it"), read by the coordinator as reopening the search in
  free data, one candidate at a time. This is stage 0 (file listings) and stage 1 (plan, code, validation); stage 2
  (download, runs) is ordered by the coordinator after this plan and studies/kp030/ are committed and on the remote.
- Changed: nothing under omr/, tests/, ledger/, data/, strategies/ or studies/kp029/; new: this file and
  studies/kp030/. Read: KP-029 to KP-030; gen004 PLAN version 2 on and REPORT round 2; studies/kp029/; the playbook
  4, 4b, 5, 8b, 9, 10; LESSONS 16 to 26, 44 to 73; gen003 PLAN S10 and rounds 2 to 5; LANGUAGE.md 3 to 7, 10; code
  read-only.
- Not opened: data/ except through the kernel's loaders under dev_end; ledger/returns/, ledger/trials/;
  ledger/sandbox_log.jsonl read only by the validation, as KP-029's was. No one-minute data file was requested,
  downloaded or opened; _build/kp030_study/ does not exist. Network: the bucket LISTING endpoint (358 requests) and
  web searches for the literature.

## The rule fixed in advance (KERNEL_PROPOSALS.md, KP-030, quoted unchanged)

> The pass rule, fixed now, before any one-minute file exists here: a hypothesis passes if it meets the wide screen of
> playbook 8b with the floor before costs at 1.85, AND then holds at both corners (rule S10), AND beats its control by
> at least 0.5 of DEV Sharpe before costs, every run with its truncation test passed. The CONTROL is the same book with
> the quantity measured from the kernel's HOURLY bars in place of the one-minute measurement, on the same coins and
> weeks: the finer bars must add to what the kernel already has. At most six hypotheses, at most two of one mechanism
> class, each with its sign, features and defaults in the plan; no mirror or close relative of a logged run (a logged
> hourly form may serve as a control). At most 14 evaluations. If at least one passes: an independent audit, then the
> proposal to admit the finer bars goes to the human. If none passes: the front is closed and the dataset is not
> proposed.
>
> The data rules, fixed now, by asking what was true at the time:
> - No file of a month after 2022-06 is requested or read; rows after 2022-06-30 23:59 UTC are dropped.
> - A one-minute bar belongs to the hour that contains its open time; a value for hour t is built only from the
>   minutes of hour t, so it is known at the close of hour t, as the hourly bar is.
> - A minute without a bar inside an hour that the kernel's own table holds as traded had no trade: it adds zero volume
>   and a zero return. An hour the kernel's table does not hold as usable stays unknown.
> - The consistency guard: the one-minute bars of an hour must add up to the kernel's hourly bar (quote volume within
>   0.1%, the last close equal to the hourly close within 0.1%); an hour that does not is unknown for the minute-built
>   series. TRIPWIRE: if more than 0.5% of in-play coin-hours fail it, the files and the kernel's table disagree in
>   kind, and the runner stops before any evaluation for a report.

Nothing below is looser than these words; where this plan is stricter it says so.

## Stage 0: do the files exist? (listings only)

studies/kp030/listing_stage0.py read the bucket listing (key, size, last-modified) of
data/futures/um/monthly/klines/<SYM>/1m/ and /1h/ (output listing_stage0.json; User-Agent research-data-client/1.0,
one connection, 0.5 s between requests; no data file requested).

| contract | 1m first | 1m last | zips | 1h folder | DEV-month 1m zip, mean (range) | 1h zip |
|---|---|---|---|---|---|---|
| BTCUSDT | 2020-01 | 2026-10 | 82 | same first, last, count | 1.93 MB (1.73 to 2.09) | 38 KB |
| ETHUSDT | 2020-01 | 2026-10 | 82 | same | 1.83 MB | 37 KB |
| SOLUSDT | 2020-09 | 2026-10 | 74 | same | 1.49 MB | 31 KB |
| DOGEUSDT | 2020-07 | 2026-10 | 76 | same | 1.65 MB | 35 KB |
| LINKUSDT | 2020-01 | 2026-10 | 82 | same | 1.65 MB | 34 KB |
| LUNAUSDT (delisted) | 2021-01 | 2022-05 | 17 | same | 1.41 MB | 29 KB |
| FTTUSDT (delisted, relisted) | 2022-04 | 2026-10 | 55 | same | 1.21 MB (3 DEV files) | 27 KB |
| SRMUSDT (delisted) | 2020-09 | 2024-05 | 45 | same | 1.37 MB | 30 KB |

- All 114 perpetuals of studies/kp029/spot_symbols.json (every member of top30 or next30 on DEV): the 1m folder's
  first month, last month and file count equal the 1h folder's; no month missing inside any folder; every zip has its
  .CHECKSUM; 13 folders end before 2026-10 (delisted kept). The files start at each contract's first month: no stop.
- The study's months (KP-029's windows): 1,911 wanted, 1,908 listed; the three others (BALUSDT 2020-08, CRVUSDT
  2020-08, OMGUSDT 2020-06) lie before the contract's first month in both folders: nothing to fetch, not a hole.
  2,904,900,882 bytes (mean 1.52 MB, median 1.56 MB, largest 2.09 MB).
- Rewrites: the 1m and 1h file of a month were written within 60 s of each other in 2,338 of 2,338 DEV month pairs.
  2020-01 to 2021-01 came in a backfill of 2021-06; 2021-02 to 2021-12 within 0 to 75 days of their month;
  every 2022-01 to 2022-06 file was rewritten long after (mostly 2023-12 to 2024-08), with its hourly twin. So the
  minute files are the vintage of the hourly rows the kernel stored; the guard checks it hour by hour.

## The evaluation path and its validation

KP-029's path is reused by import, unchanged: studies/kp029/kp029_eval.py (stage1, measure, pre_cost, screen,
corner_ok, control_ok, truncation_cuts, the memory check); the numbers 1.85, 0.5 and W1 to W8 are read from it, not
restated. Programs are in the kernel's language, computed by its interpreter, block path, stage 1 and engine. New
(studies/kp030/): kp030_minute.py (file rules, hourly pieces), kp030_features.py (slots), kp030_eval.py (the
truncation test for minute slots: KP-029's is wired to its spot slots, so a general one follows it line for line),
kp030_run.py, kp030_download.py, kp030_validate.py, kp030_synthetic_tests.py. Every run logs the sha256 of the three
reused KP-029 files; `git status` shows nothing under studies/kp029/.

Validation (kp030_validate.py, validation_stage1.json): the three registered programs KP-029 validated on, scored
through the KP-030 wrapper (H-M1's slot map, an EMPTY minute store: every minute slot unknown), against the sandbox's
logged rows and the plans' printed numbers (kernel d09812fdec752a17; full stage 1, 25 cuts and 7 start cuts, OK):

| reading | W-01 high_anchor (n 42) | X-09 state_continuation (k 21, ls 56) | T-09 gain_chasing (j 3, k 42, nb 42) |
|---|---|---|---|
| DEV Sharpe; G4 / G2 | 1.557518; 1.295576 / 0.887789 = | 1.618957; 1.359318 / 1.032097 = | 1.101843; 0.862005 / 0.344343 = |
| next30 (symbols) | 0.600567 (100) = | 0.106355 (100) = | 0.554196 (100) = |
| speed r(1), r(2), r(3) | 0.129146, -0.080298, -0.032382 = | -0.071830, -0.015997, -0.060955 = | 0.274324, -0.066449, -0.083110 = |
| paired A of 10; B | 6; -0.549138 = | 2; 0.579133 = | 5; -0.187036 = |
| direction changes; rebalances | 1198; 571 = | 1433; 636 = | 980; 578 = |
| years 2020 / 2021 / 2022H1 (printed) | 3.721 / 1.831 / -2.093 = | 2.312 / 1.532 / 1.025 = | 0.743 / 2.325 / -0.926 = |

"=": all 60 logged values (20 per program) reproduced with difference 0.0; the printed numbers to their digits.
Weights, known channel and engine run are bit-identical to the kernel's own UData through the wrapper with the
two-slot map (all three) and the four-slot map (W-01, X-09; T-09 reads quote_volume, so that map changes its input by
design and is not compared). The path's only new look-ahead surface is building an hour's pieces from its minutes.

## The slots

Minute-built hourly series reach the programs through slot columns of the perpetual klines table, filled by the
kernel's UData(loader=...) argument, as in KP-029. The kernel sums a slot over days, so every slot holds an ADDITIVE
quantity of the hour, and ratios are formed in the program, slot against slot, so units cancel. Every slot is
NON-NEGATIVE by construction (squares, absolute values, counts); nothing in the kernel conditions on their sign, but
the question does not arise. More than two, cleanly: quote_volume and taker_buy_quote_volume are as unread by the
engine, activity, membership and in-play mask as volume and taker_buy_volume (ENGINE_KLINE_COLS = open, high, low,
close, trades, is_gap; the activity comes from load_udata's own first pass, unchanged). So a program may take four
slots in two pairs of one unit (V: volume, taker_buy_volume; P V: the quote pair); a ratio across pairs is not
dimensionless and the parser refuses it. Only H-M3 and its control use four. The guard reads the kernel's ORIGINAL
hourly quote volume and close before any column is overwritten. Maps: each program's head; kp030_features.SLOT_MAPS.

## The hypotheses

Base rate, plainly: none of the 49 ideas put to a wide screen passed (at a floor of 1.5; here 1.85), and none of 75
screened or scored. This project's books on higher moments and noise from HOURLY bars failed with the wrong sign in
every DEV year (Y-01 kurtosis -0.891, Y-05 noise ratio -1.051, Y-06 wick share -0.653); bets against pressure lost in
every DEV year (LESSONS 53, 56). The coordinator puts the chance of clearing the bar on held-back data under one in
ten. My expectation, recorded before any number: no hypothesis passes. Three hypotheses in three classes, not six:
every further direction was a close relative of a logged run or something its hourly control would see as well.

Shared construction (all six programs): kind portfolio, unit top30, decided weekly (a weekly series visible at the
Sunday 23:00 bar, traded at the Monday 00:00 open), rank weights, dollar and beta neutral by generation 3 round 5's
projection (bd = centred daily beta to BTC over nb days; w = z - (mean(z bd) / mean(bd bd)) bd), gross 1, n_literals
0, lookback 1,605 hours, parse OK with the constant probe. One unknown minute-built hour removes the coin from the
weekly decisions whose windows hold it (two for a one-week window; synthetic test 9b).

The controls (one rule): the same program, line for line, each slot holding the same quantity measured from the
kernel's OWN HOURLY bar (open-to-close return, quote volume, taker-buy quote volume), served only where the
hypothesis's minute slots are known (coverage matched in the slot builder; synthetic test 11): the book the kernel
can already build, so the margin measures only what the finer bars add.

Bar check (playbook 8b), the same for all three: drag 0.40 (beta-neutral weekly books cost 0.10 to 0.19 of equity
over DEV and dropped 0.23 to 0.37 under G4, LESSONS 59; W-04, H-M2's nearest relative, dropped 0.374): before costs
in VAL 1.14 for G1's line, 1.90 for decent odds; DEV floor 1.85 (W2).

### H-M1 kp030_hm1_signed_jumps (class A: asymmetry of intraday returns)
- Slots: volume = the hour's UP semivariance of one-minute log returns (sum of r^2, r > 0), taker_buy_volume = its DOWN
  semivariance. x = (up - down) / (up + down) over the last k days (relative signed jump variation). SHORT the
  largest, long the smallest. k = param(7, 5, 9), nb = param(42, 33, 51). Corners (S10): 0.8 (k 6, nb 34); 1.2 (k 8,
  nb 50).
- Mechanism: coins whose variance came from up-moves look like lotteries, are bid up by lottery seekers, give it back.
- Evidence: Bollerslev, Li and Zhao (2020, JFQA 55(3) 751-781): intraday relative signed jump variation predicts stock
  returns with a negative sign (VERIFIED: the measure; "spreads as large as 23% annually" in the 2014 draft; the
  one-week horizon RECALLED). Lee and Wang (2025, JFQA 60(4) 1859-1890), crypto (VERIFIED, 2024-01 version: Coinbase
  via Kaiko, 100 coins, 2015-10 to 2023-06, 15-minute quotes, weekly terciles): high minus low intraday variance -3.7%
  a week equal-weighted, -3.0% value-weighted; positive-jump variance -3.6% / -2.3%; in regressions the positive-jump
  and jump-robust parts predict, the negative-jump part does not; stronger in small coins; DAILY-data volatility
  insignificant. Amaya et al. (2015, JFE 118(1) 135-167): intraday realized skewness, low minus high decile 19 bps the
  next week (VERIFIED). For the thirty most liquid perpetuals the size is unknown, likely far smaller.
- Bias: both signs of DAILY-return skewness are logged: generation 2's daily book short right-skewed days lost in every
  DEV year (-1.906, LESSONS 21); generation 3's mirror H5 read 0.705 and failed. H-M1 takes the literature's sign, the
  one DEV disfavoured: no flipped reading. Remembered: 2021 memecoin pumps (short leg); LUNA's crash (long leg).
- Differs: those ranked the third moment of daily residual returns over three weeks; this the signed share of
  one-minute variance in a week, beta neutral. Control C-M1 kp030_cm1_signed_jumps_hourly: hourly open-to-close
  returns.

### H-M2 kp030_hm2_impact_shock (class B: liquidity)
- Slots: volume = the hour's sum over traded minutes of |r| / minute quote volume, taker_buy_volume = the number of
  traded minutes (the ratio of sums: Amihud's impact on one-minute bars). y = log(mean impact over the last k days /
  over the n days before them); its centred rank made neutral to the centred rank of the k-day log return (not a
  reversal book), then beta neutral. LONG the largest rise, short the largest fall. k = param(7, 5, 9),
  n = param(28, 22, 34), nb = param(42, 33, 51). Corners: 0.8 (k 6, n 22, nb 34); 1.2 (k 8, n 34, nb 50).
- Mechanism: when liquidity providers withdraw, a dollar moves the price more; the coin is marked down and holders
  are paid for the risk (Amihud 2002: illiquidity shocks lower prices now and raise expected returns). Impact per
  minute measures depth; per hour or day it measures mostly volatility per dollar.
- Evidence: Amihud (2002), equities (RECALLED). Crypto: a LEVEL effect (less liquid coins earn more; Zhang and Li
  2023, IJFE 28(1) 472-492, VERIFIED as published, size not read); Amihud's relation much weaker in later equity data
  (Harris and Amato, from a search summary). Changes of liquidity predicting a week in crypto: none found.
- Bias: W-04 (generation 3 round 3: daily impact change, net of the move, long the rise) had the wrong sign (-0.156).
  H-M2 is W-04's mechanism measured per minute; its hourly control is W-04's construction on hourly bars. A level form
  would be too slow for G6.

### H-M3 kp030_hm3_buy_bunching (class C: timing of flow within the hour; four slots)
- Slots: volume = sum over the hour's minutes of (taker-buy quote volume)^2, taker_buy_volume = (the hour's taker-buy
  quote volume)^2; quote_volume and taker_buy_quote_volume the same for taker-sell. hb = buying's concentration within
  its hours over the last k days (1/60 if even, 1 if in one minute), hs = selling's; x = log(hb / hs). SHORT the
  largest (buying in bursts relative to selling), long the smallest. k = param(7, 5, 9), nb = param(42, 33, 51).
  Corners: 0.8 (k 6, nb 34); 1.2 (k 8, nb 50).
- Mechanism: bursts of aggressive buying are impatient flow (forced short liquidations, stop runs, chasing) whose
  pressure fades; buying worked evenly through the hour is a patient parent order carrying information (Kyle 1985;
  stealth trading, Barclay and Warner 1993; RECALLED). Only minutes can see it.
- Evidence: none found, at any horizon in crypto or on weekly returns anywhere.
- Bias: a bet against pressure (LESSONS 56); X-05 (long coins bought in quiet hours) read -1.085. Known; the sign is
  the mechanism's. Differs: X-05 split the week's flow by quiet hours; no logged program read flow inside the hour.
- Control C-M3 kp030_cm3_buy_bunching_hourly: concentration among the HOURS of each day from the kernel's hourly bars
  (the day's squared sum at its 23:00 hour, 0 at the others): the finest timing hourly bars can see.

Considered, not registered: realized skewness proper (one bet with H-M1; its standardized form needs three same-unit
quantities, i.e. a signed slot); the jump share of variance (relative of Y-01: either sign is Y-01's or its mirror);
one-minute against hourly variance (relative of Y-05, Y-06: the same mirror problem); total realized variance (slow
for G6, and its hourly twin ranks nearly the same coins); one-minute lead-lag with BTC (relative of X-08, and a
cross-coin join of minutes); one-sidedness of minute flow (relative of X-06).

## The pass rule made exact (kp029_eval.py holds the numbers, kp030_run.py the order)

A hypothesis PASSES when (a), (b) and (c) all hold, every run among them with its truncation test passed (status ok).

(a) The wide screen at its default, ONE screen for all, no special item (kp029_eval.screen):

| item | threshold (all on DEV, at the default) |
|---|---|
| W1 | the kernel's stage 1 passes (no self-check fault; activity >= 20); direction changes >= 30; avg gross >= 0.5; names held >= 15; not liquidated |
| W2 | DEV Sharpe + (DEV Sharpe - G4 DEV Sharpe) >= 1.85 |
| W3 | G4 DEV Sharpe > 0 |
| W4 | G2 DEV Sharpe > 0 |
| W5 | next30 DEV Sharpe >= 0.3 (a code in place of a Sharpe fails) |
| W6 | r(1), r(2), r(3) each <= 0.40 (a reason line in place of the values fails) |
| W7 | at most 4 of 10 stale copies at least as good AND the book median over the last 365 days of DEV > 0 (a refused reading fails) |
| W8 | at least two of 2020, 2021, 2022H1 with a return above 0 |

A wrong sign fails; no sign is flipped; no default changes after a run; numbers are read unrounded from the row. W5
scores the same program on next30 with the same minute slots (the next30 coins are in the download).

(b) Its corners, rule S10 (generations/gen003/PLAN.md line 235): the 0.8 and 1.2 corner, every param at the same G5
end (integers rounded; a param unchanged by rounding moves by 1), each with DEV Sharpe > 0 AND G4 DEV Sharpe > 0.

(c) Its control: pre-cost(hypothesis) - pre-cost(control), both at their defaults, >= 0.5, pre-cost = DEV Sharpe +
(DEV Sharpe - G4 DEV Sharpe) (kp029_eval.control_ok). A control is never screened on its own.

Void: a run whose truncation test fails or whose kernel stage 1 faults has no reading; a written amendment comes before
a re-run from the reserve. A pass goes to an independent audit, then the proposal goes to the human; no pass closes
the front.

## The data rules made exact (kp030_minute.py, kp030_features.py)

- Ceiling: no URL of a month after 2022-06 or before 2019-12 can be built; a stored file of such a month stops the
  loader; minute rows after 2022-06-30 23:59 UTC are dropped on load; a row outside its file's month stops the loader;
  every zip is checked against its .CHECKSUM at download and at every read (a cached piece table is used only if every
  zip still hashes to the value it was built from).
- Hour of a minute: the hour holding its open time. The pieces of hour t (minute count, quote and taker-buy sums, first
  open, last close, up and down semivariance, Amihud sum and count, squared flows) come only from the minute rows of
  hour t, one monthly file at a time. Returns: the first present minute against its own open, each later one against
  the previous present minute's close IN THE SAME HOUR; nothing crosses an hour.
- A missing minute (no row, or a row dropped by the cleaning: non-positive price, negative volume, taker-buy above
  volume) adds zero volume and a zero return; the move across it falls to the next present minute of the hour. An hour
  the kernel does not hold as usable stays unknown (the kernel masks every klines field outside usable bars).
- Guard, against the kernel's own hourly row: |minute quote volume sum - hourly quote volume| <= 0.001 x hourly
  quote volume AND |last present minute close - hourly close| <= 0.001 x hourly close. An hour with no minute row
  passes only with zero hourly quote volume (no trade: zero pieces; no minute close to compare). An hour of a month
  without a stored file is unknown ("no file"). Failing hours are unknown for every minute series and, by coverage
  matching, for the control.
- Coverage count before the first evaluation (kp030_run.py --coverage, m1_coverage.json), per perpetual on its in-play
  hours (the kernel's top30 and next30 masks, DEV): in-play hours, hours with all 60 minutes, with missing minutes
  filled as zero, with no minute row (known, unknown), without a file, failing the guard on volume and on the close;
  the worst pairs. TRIPWIRE, stricter: more than 0.5% of in-play coin-hours unknown (guard failures PLUS hours without
  a file) writes "stop" and every evaluation is refused, for a report to the coordinator.

## Look-ahead guards

- D1 timing = the kernel's KNOWN channel by construction: a value of hour t is final at the close of hour t; weekly
  decisions use bins closing at the Sunday 23:00 bar; positions take effect at the next open.
- D2 the truncation test (kp030_eval.truncation_test), for EVERY evaluation before any reading: kp029_eval's 6 fixed
  cuts and 2 random DEV hours (seed logged). At each cut every perpetual row after it is dropped and the pieces are
  rebuilt from the minute rows opening before cut + 1 hour (the cut month from its zip's rows; earlier months from the
  verified per-month cache, equal to a full rebuild by synthetic test 5); weights, raw values and known flags up to the
  cut must equal the full run's bit for bit, else VOID. The kernel's own 25-cut self-check runs as well.
- D3 synthetic proofs (kp030_synthetic_tests.py; 15 synthetic perpetuals, hourly bars of 2021-01 to 07 split into 60
  one-minute bars adding up to them, with jumps, bursts and flat zero-volume minutes, half without a row): 34 of 34
  pass. The ceiling (and a row outside its month, a checksum mismatch); CSV; pieces by hand; the guard at +-0.09% kept
  and +-0.11% unknown, an empty hour known only with zero volume, no file unknown; the store equals a plain rebuild;
  slot isolation. FUTURE ROWS: changing every perpetual and minute row after a cut leaves every weight, raw value and
  known flag at or before it identical while later rows change (3 cuts; H-M1, and C-M3 with its day pieces).
  TRUNCATION passes honestly (H-M1, H-M2, H-M3, C-M3; 6 cuts) and FAILS on a one-hour look-ahead the guard cannot see.
  MISSING MINUTE: flat zero-volume minutes losing their rows change nothing; a minute with volume removed fails the
  guard and the coin is unknown in exactly the two weekly decisions whose windows hold it. Close 0.2% off unknown,
  0.05% kept. Controls known only where their hypotheses are; slots non-negative. Coverage and tripwire (stop at 2.9%
  failing); the runner's refusals; the pipeline with one logged row; the reused thresholds are KP-030's.

## The download (stage 2; kp030_download.py --go; written, not run)

- What: the 114 perpetuals of studies/kp029/spot_symbols.json and their windows (the month holding first member month -
  97 days to the last member month, within 2019-12 .. 2022-06): 1,911 months; 1,908 listed (three "absent" on 404).
- Size: 2,904,900,882 bytes of zips plus about 0.2 MB of checksums, into _build/kp030_study/m1/<SYMBOL>/
  (git-ignored); the piece cache _build/kp030_study/pieces/ adds about 0.17 GB. About 3.1 GB in all, of about 21 GB
  free, under the 8 GB bound.
- Time: about 3,820 requests one at a time, at least 0.25 s apart (16 minutes of pauses alone), 2.9 GB to transfer:
  about 30 to 60 minutes. One connection, User-Agent research-data-client/1.0, nothing identifying, the one-minute
  futures path only, every zip verified, resumable, nothing without --go (without it no folder is made).

## Run order and budget (kp030_run.py enforces it)

- The download, then the coverage count; neither evaluates. The first evaluation builds the piece cache (1,908 zips
  parsed once, estimate 5 to 15 minutes).
- Runs 1 to 3: the defaults H-M1, H-M2, H-M3, one at a time under the memory floor (1,000,000 KB physical, 4,000,000
  KB commit), each whatever the others read; estimate 4 to 8 minutes each.
- Then, only for a hypothesis whose default passed the screen, in run order: its control, the 0.8 corner, the 1.2
  corner, stopping at its first failure (at most 9). Reserve 2, only after a void or fault and a written amendment.
  Cap 14. Every evaluation is a row of studies/kp030/run_log.jsonl; the verdict: kp030_run.py --summary.

## Questions for the coordinator

1. Four slots for H-M3 and C-M3 (the quote pair beside KP-029's two): clean in my reading. Accept, or strike H-M3?
2. Controls coverage-matched in the slot builder, so each control's body is its hypothesis's line for line (not
   KP-029's where() in the text). Accept?
3. Are H-M1 (the logged daily-skewness books, both signs; H-M1 has the sign DEV disfavoured) and H-M2 (W-04's
   mechanism measured per minute) close relatives in your reading?
4. C-M3 measures concentration among a day's hours, the finest timing hourly bars see. Accept as H-M3's control?
5. The tripwire also counts hours without a file (stricter). Accept? 6. Three hypotheses, not six. Accept?
7. The truncation test rebuilds the cut month from its zip and takes earlier months from the verified cache (exact by
   synthetic test 5). Accept, or rebuild every month at every cut (about 9 x 1,908 parses a run)?
8. Tracked: listing_stage0.json, validation_stage1.json now; m1_coverage.json, run_log.jsonl in stage 2; minute files
   and cache stay under _build/, never committed.

## Stage-1 checks

Parse check of the six programs: six of six (constant probe included; lookback 1,605 h; n_literals 0).
kp030_validate.py: 60 of 60 logged values exact, wrapper bit-identical (above). kp030_synthetic_tests.py: 34 of 34.
kp030_download.py without --go: the plan printed, no folder made. pytest tests/test_structure.py -q: 9 passed with
studies/kp030/ in place. omr.kernel_lock verify: OK, semantic 7d923e7e2375986d, sealed (core 0.05, top30 0.1), before
and after. `git status`: only generations/gen005/ and studies/kp030/ new; nothing under studies/kp029/ changed.

Written 2026-11-29 01:31 +08:00. No one-minute data file had been requested, downloaded or opened by this session or
by anyone in this project (stage 0 read file listings only), and no study hypothesis had been evaluated.

## Coordinator's rulings before any one-minute file (version 1; 2026-11-29; appended by the coordinator, nothing above is changed)

The coordinator read the plan whole and, line by line, the two places where a timing mistake could hide: how the
minutes of an hour become its pieces (kp030_minute.hour_pieces, pieces_of_month) and how the pieces and the
hourly controls reach a program (kp030_features.series_detail, _day_pieces, inject). Every piece of hour t reads the
minute rows of hour t only; a return is taken against the minute's own open or the previous present close of the
same hour; the guard reads the kernel's original hourly quote volume and close; a control value at hour t comes from
the kernel's own row t (C-M3's day value from the rows of that day up to its 23:00 hour) and is served only where the
minute series is known; under a cut the pieces are rebuilt from the minute rows up to it. The mechanical gate: git
shows only generations/gen005/ and studies/kp030/ as new and nothing changed under studies/kp029/; the lock verifies,
sealed; the ledger chains verify; the sandbox log at 95 rows; _build/kp030_study/ does not exist; every file ASCII
with LF. No one-minute data file has been requested, downloaded or opened by anyone in this project.

1. Four slots for H-M3 and C-M3: ACCEPTED. The engine, the activity, the membership and the in-play mask read none
   of the four columns, and through the four-slot map the programs that do not read them come out bit-identical.
2. Controls matched to coverage in the slot builder, the control's text the hypothesis's line for line: ACCEPTED.
3. Close relatives: H-M1 and H-M2 stand as registered. H-M1 has the literature's sign, which is the one DEV
   disfavoured in its daily relatives, so nothing is turned toward a known reading; H-M2 has W-04's sign, not its
   mirror, and its control is W-04's form on hourly bars. Said plainly before any number: on what DEV showed of
   their relatives both are expected to fail. The study asks one thing only, whether measuring per minute changes
   that picture, and the margin over the hourly control is the test of it.
4. C-M3 (concentration among the hours of a day) as H-M3's control: ACCEPTED.
5. The tripwire counting hours without a file as well: ACCEPTED (stricter). The 0.1% and the 0.5% were fixed in
   KP-030 for two views of the same exchange's data, which should agree exactly; if the tripwire fires, the
   coordinator reads the coverage count (no return is in it) and rules before any evaluation.
6. Three hypotheses, not six: ACCEPTED. Budget: 3 defaults; for a hypothesis that passes the screen its control,
   the 0.8 corner and the 1.2 corner, stopping at the first failure (at most 9); 2 in reserve; cap 14.
7. The truncation test taking the months before the cut month from the verified cache: ACCEPTED. An hour's pieces
   come from that hour's minutes in one monthly file, so a cut cannot change an earlier month.
8. Tracked: validation_stage1.json now; m1_coverage.json and run_log.jsonl in stage 2; the minute files and the
   cache stay under _build/ and are never committed. listing_stage0.json is tracked only COMPACTED: the coordinator
   removed from it the 670 entries of single files of months after 2022-06 (their sizes and write dates; the
   held-back period's file details have no business in the repository) and kept the summaries. The downloader's
   printed plan is the same before and after (1,911 months, 1,908 listed, 2,904,900,882 bytes). No other study
   file was touched by the coordinator.
9. A note on the best outside evidence the plan found (the crypto paper on intraday variance): its largest effects
   are LEVELS of variance, a steady premium that the scorer's G6 does not credit and that hourly bars already
   measure. They are not a question for one-minute bars and are not registered here; they belong to the human's
   open question of what the scorer should credit (STATE.md, open decision 10). H-M1 tests the fast part, the
   asymmetry between up and down moves.
10. The pass rule and the data rules stand as made exact above. No default, sign, window, tolerance or rule changes
    after the first one-minute file is opened; the reserve is for void runs only. A pass is not a result for the
    human until an independent auditor has checked the study; no pass, and the front is closed and the dataset is
    not proposed. Stage 2 starts only after this plan with these rulings and studies/kp030/ are committed and on
    the remote.

## Study run log (round 1), stage 2

(Appended below the coordinator's rulings, so that the 31,254 bytes pre-registered as 772ce5b (sha256
5f1f9b3a88b5e11b...) stay an unchanged prefix. Every command was run from the project root with
`.venv\Scripts\python.exe -I`, one heavy step at a time, each started with 4.1 to 5.5 million KB of physical memory and
15.9 to 17.5 million KB of commit free. Outputs saved as ASCII in the session scratch folder gen005_r1/: download_1.txt,
coverage.txt, run_01_hm1.txt to run_03_hm3.txt, summary.txt; the tables below are read from studies/kp030/run_log.jsonl
and m1_coverage.json by a script, not copied by hand.)

Download (`kp030_download.py --go`, 2026-11-29 01:38 to 02:14 +08:00, about 36 minutes): 114 perpetuals, 1,911 months
requested, 1,908 zips kept, 3 absent (a 404 on the checksum: BALUSDT 2020-08, CRVUSDT 2020-08, OMGUSDT 2020-06, the three
stage 0 had shown to lie before their contract's first month), 0 checksum failures, 0 HTTP errors, 3,819 requests (1,911
checksums and 1,908 zips; no retry). 2,904,900,882 bytes of zips, equal to stage 0's listing, in
_build/kp030_study/m1/. Only data.binance.vision's one-minute USD-M futures kline files of 2019-12 .. 2022-06. Disk free
30.06 GB before and 30.07 GB after (other activity on the disk); _build/kp030_study/ holds 3.07 GB (the zips and a
0.17 GB piece cache).

Coverage count (`kp030_run.py --coverage`, minute data only, before any evaluation; it built the piece cache from the
verified zips; about 3 minutes):
- In-play coin-hours of the 114 perpetuals (the kernel's top30 and next30 masks, DEV): 927,748. Minute series known:
  925,033, of them 925,031 with all 60 minutes and 2 with missing minutes filled as zero; known with no minute row (zero
  hourly volume): 0. Unknown: 2,715 = 0.293% of in-play coin-hours: no file 0; failing the guard on quote volume 2,715
  (of them 2,568 with no minute row in an hour the kernel holds as traded, 147 with all 60 minutes present but a
  quote-volume sum more than 0.1% off); failing the guard on the close 0. Minute rows dropped by the cleaning: 0.
- Where (counts of hours and coins only): two file gaps, 2022-02-26 00:00 to 02-28 23:00 (72 hours, 21 coins: their
  2022-02 files end at 02-25 23:59) and 2022-04-01 00:00 to 04-02 23:00 (48 hours, 22 coins: their 2022-04 files begin
  at 04-03); and four single hours with every minute present and the sums off: 2021-01-12 06:00 (39 coins), 2021-05-15
  00:00 (60 coins), 2022-06-18 20:00 (42), 2022-06-23 19:00 (6). Worst pairs: XRPUSDT, TRXUSDT, SUSHIUSDT, SOLUSDT,
  LTCUSDT 123 unknown in-play hours each, then 122 and 121 (coins in both gaps).
- TRIPWIRE (more than 0.5% of in-play coin-hours unknown, guard failures plus hours without a file): 0.293%, not set.
  The runs went on.

Evaluations (`kp030_run.py <stem>`), the registered order, every one logged in studies/kp030/run_log.jsonl. Pre-cost =
DEV Sharpe + (DEV Sharpe - G4 DEV). Years: the number of 2020, 2021, 2022H1 with a return above 0. Costs: of equity over
DEV, C/G = costs / avg gross. Minute known: the share of in-play decision cells with the `volume` slot known.

| # | run | DEV | G4 | G2 | pre-cost | next30 | r(1), r(2), r(3) | A of 10; B | years + (SR 2020 / 2021 / 2022H1) | names held | avg gross | dir. ch. | costs (C/G) | minute known | truncation test | s |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | H-M1 signed_jumps (k 7, nb 42) | -0.514 | -0.916 | -1.232 | -0.112 | -1.401 | 0.003, -0.008, -0.018 | 3; 0.255 | 1 (-2.501 / 0.332 / 0.085) | 25.707 of 28.038 | 0.813 | 1789 | 0.150 (0.184) | 0.997 | PASS, 8 cuts | 234.1 |
| 2 | H-M2 impact_shock (k 7, n 28, nb 42) | -0.386 | -0.729 | -0.993 | -0.043 | -0.856 | -0.131, -0.067, -0.021 | 3; -0.051 | 1 (-1.378 / 0.337 / -0.567) | 22.951 of 28.038 | 0.753 | 1346 | 0.142 (0.188) | 0.997 | PASS, 8 cuts | 233.2 |
| 3 | H-M3 buy_bunching (k 7, nb 42) | -0.603 | -1.055 | -1.411 | -0.150 | -1.521 | 0.058, 0.013, -0.024 | 4; -0.334 | 0 (-1.434 / -0.017 / -1.018) | 25.707 of 28.038 | 0.812 | 1779 | 0.162 (0.200) | 0.997 | PASS, 8 cuts | 227.4 |

Every run: status ok; the kernel's stage 1 OK (25 truncation cuts, 7 start cuts, no block_overlap fault); not
liquidated; 75 symbols ever in the unit, next30 over 100 symbols; benchmark DEV Sharpe 0.619; speed-limit rows from
2020-07-20 14:00; paired decisions 2021-06-30 23:00 to 2022-06-30 22:00. The study's truncation test, every cut equal bit
for bit: the six fixed cuts (2020-08-16 23:00, 2020-12-13 22:00, 2021-04-11 23:00, 2021-08-18 13:00, 2021-12-19 23:00,
2022-05-10 07:00) and the random ones, run 1 2020-04-03 04:00 (before any known row: vacuous) and 2021-07-03 20:00, run 2
2021-11-18 10:00 and 2022-04-23 11:00, run 3 2020-08-16 09:00 and 2022-01-29 02:00. Other numbers (PSR(0); maxDD;
rebalances; funding paid / received): H-M1 0.211, 0.386, 602, 0.278 / 0.248; H-M2 0.271, 0.335, 580, 0.277 / 0.251; H-M3
0.170, 0.321, 546, 0.313 / 0.273. One year row has a return and a Sharpe of opposite signs (counted by the return, as
fixed): H-M1 2022H1 (return -0.004, Sharpe 0.085).

No default passed the screen, so no control and no corner was due (kp030_run.py's order); 3 evaluations of the cap of 14,
the reserve unused. `kp030_run.py --summary`: hypotheses passing 0 of 3. No void run, no fault, no refusal. The lock
verifies, sealed; nothing under studies/kp029/ or in any committed study file changed.

## Amendments (round 1), stage 2

none: no rule, tolerance, window, sign, default, program, screen item or file of the study was changed after the first
one-minute file existed, and the reserve was not used.

## The round's reading

| hypothesis | W1 | W2 (pre-cost >= 1.85) | W3 (G4 > 0) | W4 (G2 > 0) | W5 (next30 >= 0.3) | W6 (r <= 0.40) | W7 (A <= 4, B > 0) | W8 (years >= 2) | first failed |
|---|---|---|---|---|---|---|---|---|---|
| H-M1 signed_jumps | pass (1789; 0.813; 25.7) | FAIL (sign: -0.112) | FAIL (-0.916) | FAIL (-1.232) | FAIL (-1.401) | pass (max 0.003) | pass (3; 0.255) | FAIL (1) | W2 |
| H-M2 impact_shock | pass (1346; 0.753; 23.0) | FAIL (sign: -0.043) | FAIL (-0.729) | FAIL (-0.993) | FAIL (-0.856) | pass (max -0.021) | FAIL (3; -0.051) | FAIL (1) | W2 |
| H-M3 buy_bunching | pass (1779; 0.812; 25.7) | FAIL (sign: -0.150) | FAIL (-1.055) | FAIL (-1.411) | FAIL (-1.521) | pass (max 0.058) | FAIL (4; -0.334) | FAIL (0) | W2 |

All three failed the screen at their defaults, at W2 first, each with a negative DEV Sharpe (the wrong sign), and each
also failed W3, W4, W5 and W8. No control and no corner was reached. By the rule fixed in advance (KERNEL_PROPOSALS.md,
KP-030; PLAN version 1 and the coordinator's rulings): NO hypothesis passes, so the one-minute front is closed and the
dataset is not proposed.

## DEV observations (round 1; NOT hypotheses)

- The one-minute files agreed with the kernel's hourly bars in 99.71% of in-play coin-hours, all 60 minutes present in
  every known hour but two. The disagreements were not scattered: two gaps in the archive's rewritten 2022-02 and 2022-04
  files (21 and 22 coins, 3 and 2 days) and four single hours in which the minute sums of nearly every coin fell more
  than 0.1% short of the hourly bar.
- Those single hours cost the books whole weeks, by the rules as fixed (an unknown hour is unknown; a cross-section with
  fewer than 10 known coins is flat): counted from the known masks and the kernel's top30 in-play mask alone (no return
  read; scratch flat_weeks.py), of the 113 weekly decisions with a unit (the 17 of 2020-01 to 2020-04 have none), H-M1
  and H-M3 were flat in 6 (2021-01-17, 01-24: 9 of 30 in play with a clean window; 2021-05-16, 05-23: 0 of 30;
  2022-06-19, 06-26: 8 of 30) and H-M2, whose window is 42 days, in 14 (2021-01-17 to 02-21, 2021-05-16 to 06-20,
  2022-06-19, 06-26); the May 2021 crash weeks are among them. Their controls would have been flat in the same weeks. The readings are far from the floor (best pre-cost
  -0.043 against 1.85); the flat weeks are recorded, not offered as a reason.
- H-M1 (short up-variance coins) lost in 2020 (-2.501) and was about flat in 2021 and 2022H1; over the last 365 days of
  DEV its book on the common names had a median Sharpe of 0.255 with 3 of 10 stale copies as good: the only books of the
  round to meet W7. One sub-period of one default, next30 -1.401; recorded only.
- H-M3 (short bursty buying) lost in every DEV year, as bets against pressure have in top30 (LESSONS 56); DEV is spent
  for its mirror. H-M2 (long rising one-minute impact) read -0.386, the sign W-04 had on daily impact.
- Costs 0.142 to 0.162 of equity over DEV (C/G 0.184 to 0.200); G4 dropped 0.402, 0.343 and 0.452 against the
  registered drag of 0.40; G2 0.61 to 0.81. Each run took about 230 s.
- WEAK throughout: one DEV period, one default each, three hypotheses; nothing here is a parameter recommendation.
