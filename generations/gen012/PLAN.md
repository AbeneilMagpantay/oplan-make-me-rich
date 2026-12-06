# Generation 12 - PLAN version 2 (stage 1b: the coordinator's rulings; the second assistant's three inventions coded; written before any reading) (round 1: the invention round for the alt coins, KP-040), 2026-12-07

Version 2, stage 1b. Version 1 (stage 1, committed in bbd8931) is accepted as first written; the coordinator's
rulings on its questions are written into section 13.0, one line each; the second assistant's three inventions
(notes/gen012_inventions_gemini.md, sha256 d53c60a7e50c8d132db2ec6af1595508e11edc93831fee05a6ad6d10b5ca1655, 11414
bytes, commit bbd8931, ruled readable in stage 1b and read only then) are coded word for word as G1, G2, G3 (section
5.4), and the points of its text that needed a reading are listed in section 13.2. The changes from version 1 are
listed in section 14.0. Written before any reading: no score of any rule on real rows has been computed for viewing,
printed, saved or reported. What ran on real DEV rows in stages 1 and 1b is listed in sections 14.2 and 14.7: counts
(the arenas' days and names, missing bars, and how often each rule's trigger fires, from each rule's own signal at its
own hour), the engine check and the pre-checks, which print differences and counts only. Section 12 is empty for the
coordinator.

## 1. Purpose and order

- What: an invention round for trading the alt coins (KERNEL_PROPOSALS.md, entry KP-040, whose rules 1 to 10 bind this
  plan word for word). The researcher files three NEW rules (H1, H2, H3, section 5), the second assistant up to three
  (G1, G2, G3), blind to each other; the joint list (six at most) is frozen and read ONCE on DEV after costs against
  the screen of KP-040 rule 8 (section 9), at most 14 evaluations (section 10). Arena T: the members of the kernel's
  top30 other than BTCUSDT, 12.5 bps per side on every leg, a BTCUSDT hedge leg allowed. Arena E: ETHUSDT with a BTCUSDT
  leg, 7.5 bps per side. Decisions at hourly closes or slower, traded at the next open; positions held 1 hour to 20
  days; the average net within 0.2 of zero; gross at most 1. Outside the sandbox and the ledger, as in generations 9 to
  11: the kernel's loader, activity, freshness, membership, weight rule, engine and statistics are called from outside;
  the books are the study's own code.
- By whose decision: the human's words of about 01:19 on 2026-12-07, "we just need to invent something together with
  gemini"; KP-040. The owner's addition, given before anything was filed (commit b554619; it changes no rule of
  KP-040): "its like we are doing day trading, finding the most obvious setup make money out of it": at least one of
  the three inventions is the most obvious day-trading setup for the alt coins that the record has not yet run. That
  is H1 (section 5.1, and 5.0 for why it is the most obvious one left).
- This is STAGE 1 (plan, inventions, code, counts, the engine check and the pre-checks, tests on made-up worlds).
  STAGE 2 (the readings, once, run by the coordinator) is ordered after section 12 is written and the plan, the gated
  files and the kernel line are frozen.
- What a pass would mean (rule 9): one or more rules clear S0 to S6; the best by DEV Sharpe is put to the human for ONE
  counted trial on the held-back years, its price told first (M to 7; the bar to about 1.76), and whether it was built
  on a reading already seen (H1 is). It would NOT be a rule to trade or evidence about VAL.
- What a fail would mean: no rule clears S0 to S6; the round is closed and nothing follows. A due row without a reading
  (a void or a fault) closes nothing (UNRESOLVED_FAULT), and neither does a cap reached with a follow-up due and nothing
  passed (UNRESOLVED_BUDGET).
- My expectation, recorded before any reading: most likely none of my three clears S0 to S6. My own estimates that each
  clears S2 (section 5): H1 about 1 in 8 (it is built on generation 11's near miss, and its costs are heavy), H2 about
  1 in 30, H3 about 1 in 40.

## 2. What is read, and what is never read

- DEV only: hourly bars with open times up to 2022-06-30 23:00 UTC (the store's first bar is 2019-09-08; bars before
  2020-01-01 are warm-up, membership and scale input only); funding settlements whose visible_from bar is at or before
  2022-06-30 23:00 (the engine only); mark bars to the same hour (the engine's liquidation flag only).
- Through the kernel's own loader only: omr.datasets.load_raw(dataset, symbol, upto="dev_end", cache=False), then the
  study's own cut (g12_panel.load_table, copied from g11_panel) drops any row after 2022-06-30 23:00 BEFORE anything else
  touches the frame and, in strict mode (always, on real rows), raises if one arrived. Nothing is fetched.
- Fields the books read: the hourly close (all three), the hourly quote volume (H3), BTCUSDT's close (H2, only as the
  factor taken out and the hedge leg). Through the kernel's functions: trades, is_gap, quote_volume (activity, the
  top30 ranking), the funding settlement hours and intervals (freshness); open, close, high, low, funding rate and mark
  bars (the engine). No book reads funding, the mark, the index or taker-buy volume as a signal.
- Never read: anything dated after 2022-06-30 23:00; ledger/returns/, ledger/trials/; notes/gen012_inventions_gemini.md
  (the two lists are blind to each other; not opened). No study file names a ceiling other than "dev_end" (T0f).
  omr.sandbox and omr.evaluate are never imported or run.

## 3. The data, the arenas and their days (studies/kp040/g12_panel.py; copied from g11_panel unchanged)

### 3.1 Common rules (as generation 11)

- The grid: hourly from 2019-09-01 00:00 to 2022-06-30 23:00 UTC. A row's decision is taken at its close and executed at
  the next open: the engine executes at row j the weight of row j - 1 (the kernel's Blocked.run).
- USABLE BAR (the kernel's S3), FRESH FUNDING (the kernel's R2), TRADABLE = usable and fresh; a held position whose bar
  stops being usable is closed by the kernel's engine at the frozen last close with the normal cost.
- The close of a name is read only where its bar is usable (NaN elsewhere); an hourly log return r(t) =
  ln(close(t) / close(t - 1)) is known only where both bars are usable.

### 3.2 Arena T (all three of my rules)

- The kernel's own membership (omr.universe.membership over every crypto perpetual from UNIVERSE_START, ranked by the
  median daily quote volume over the 90 days before each month; top30 = ranks 1 to 30; the month in force at row t is
  the month containing t + 1 hour). IN PLAY at row t: a top30 member for the month in force, usable bar, fresh funding.
  The ALTS at row t: the names in play other than BTCUSDT (ETHUSDT among them). A BTCUSDT leg may be held where BTCUSDT
  is tradable (H2 only).
- ARENA T's SPAN: 2020-05-01 00:00 to 2022-06-30 23:00, 791 days; FLOOR 1.5 x sqrt(912 / 791) = 1.611. CALENDAR-YEAR
  PARTS: 2020 (245 days), 2021 (365), 2022 (181); none joined. The runner checks on real rows that the span starts at
  2020-05-01 00:00 (g12_run.T_SPAN_START_REAL); otherwise the evaluation is a fault.

### 3.3 Arena E (the second assistant's G3)

- ETHUSDT with a BTCUSDT leg; both legs tradable at the decision and on every held row. Span: all of DEV, 912 days;
  FLOOR 1.500; parts 2020 (366), 2021 (365), 2022 (181). The code of arena E (masks, engine at 7.5 bps, the late copy
  joint) is generation 11's; G3 and C-G3 trade in it.

### 3.4 The counts (studies/kp040/g12_counts.py -> g12_counts_stage1.json)

Counts and times only. The books' trigger rows and weights are built from each rule's signal at its own hour (the
coin's residual or return in the trigger hour; the alt factor's last 72 hours; the break and the hour's volume); no
return of any position and no return after any decision is computed.

- Arena T: 152 crypto perpetuals with an active bar on DEV; 75 panel names; rows after the cut that reached the loader:
  0 (klines, funding, mark). Top30 unit from 2020-05; span 791 days, floor 1.611, parts 245 / 365 / 181 days. Alts in
  play per hour over the span: minimum 10, median 28, maximum 29, no hour under 10. Names replaced at the 26 monthly
  reconstitutions inside the span: 0 to 6 (6, 0, 0, 0, 3, 4, 5, 5, 3, 6, 4, 4, 2, 2, 3, 4, 3, 3, 3, 6, 2, 0, 1, 5, 2, 3).
- Arena E: both legs tradable on all 21888 DEV hours; 912 days, floor 1.500.
- Bars: BTCUSDT and ETHUSDT 21888 DEV rows each, 0 repeated, 0 missing, 0 gap rows, 0 unusable hours; the 75 panel names
  together: 0 repeated hours, 0 missing hours inside their stored spans, 0 gap rows on DEV, 3549 unusable hours on DEV
  after their first active bars, 0 repeated funding settlements.
- The books (2020 from May; 2022 to June):

  | book | trigger rows (2020 / 2021 / 2022) | entries of the book from flat | share of span hours with a position | names held when held | average gross | longest stretch held (h) |
  |---|---|---|---|---|---|---|
  | H1 default (k 5, H 24, W 720) | 611 / 1163 / 675 (long 112 / 179 / 179; short 499 / 984 / 496) | 55 / 83 / 48 | 0.732 | 3.73 | 0.168 | 508 |
  | H1 corner 0.8 (k 4, H 19, W 576) | 1176 / 2246 / 1190 | 57 / 84 / 47 | 0.835 | 5.15 | 0.226 | 683 |
  | H1 corner 1.2 (k 6, H 29, W 864) | 362 / 670 / 425 | 54 / 76 / 44 | 0.628 | 3.11 | 0.127 | 504 |
  | C-H1 (raw return, k 5; long 257 / 334 / 263, short 257 / 354 / 191) | 514 / 688 / 454 | 61 / 86 / 49 | 0.453 | 4.53 | 0.100 | 291 |
  | H2 default (k 2, H 72, W 720) | 395 / 494 / 332 (up 128 / 233 / 72; down 267 / 261 / 260) | 11 / 23 / 12 | 0.279 | 28.9 | 0.278 | 227 |
  | H2 corner 0.8 (k 1.6, H 58, W 576) | 649 / 1037 / 563 | 19 / 35 / 13 | 0.412 | 28.8 | 0.412 | 376 |
  | H2 corner 1.2 (k 2.4, H 86, W 864) | 192 / 233 / 180 | 8 / 11 / 4 | 0.154 | 29.0 | 0.154 | 236 |
  | C-H2 (raw basket) | 350 / 504 / 337 | 12 / 22 / 8 | 0.288 | 28.7 | 0.287 | 281 |
  | H3 default (k 3, L 168, H 24) | 1258 / 2220 / 821 (long 987 / 1789 / 437; short 271 / 431 / 384) | 42 / 64 / 47 | 0.735 | 8.46 | 0.228 | 568 |
  | H3 corner 0.8 (k 2.4, L 134, H 19) | 2126 / 3591 / 1458 | 50 / 76 / 53 | 0.780 | 9.98 | 0.268 | 564 |
  | H3 corner 1.2 (k 3.6, L 202, H 29) | 837 / 1446 / 512 | 40 / 64 / 36 | 0.672 | 7.42 | 0.191 | 557 |
  | C-H3 (no volume condition) | 7609 / 14409 / 7869 | 14 / 21 / 8 | 0.915 | 15.97 | 0.442 | 1762 |

  ("Names held" counts the names with a weight above 0.01 in hours with a position: a hedge leg spread over about 28
  alts is below that line.)
- Stage 1b, the second assistant's books, from their own signals (G1, G2 in arena T from 2020-05; G3 in arena E, all
  DEV):

  | book | trigger rows (2020 / 2021 / 2022) | entries of the book from flat | share of span hours with a position | longest stretch held (h) |
  |---|---|---|---|---|
  | G1 default (W 48, tau 2.0, H 24) | 3457 / 5968 / 2602 (coin triggers 10220 / 17204 / 8606) | 15 / 12 / 10 | 0.973 | 2047 |
  | G1 corner 0.8 (W 38, tau 1.6, H 19) | 4692 / 7721 / 3656 (coin triggers 20973 / 36186 / 17798) | 6 / 1 / 3 | 0.995 | 5927 |
  | G1 corner 1.2 (W 58, tau 2.4, H 29) | 2108 / 3823 / 1639 (coin triggers 4738 / 7840 / 4205) | 27 / 28 / 20 | 0.934 | 1209 |
  | C-G1 (USD price) | 3000 / 4760 / 1702 (coin triggers 10782 / 17737 / 8975) | 24 / 32 / 32 | 0.934 | 1385 |
  | G2 default (W 168, tau 3.0, H 24) | 105 / 126 / 82 (up 59 / 85 / 37; down 46 / 41 / 45) | 46 / 76 / 39 | 0.268 | 93 |
  | G2 corner 0.8 (W 134, tau 2.4, H 19) | 225 / 282 / 148 | 76 / 128 / 67 | 0.403 | 113 |
  | G2 corner 1.2 (W 202, tau 3.6, H 29) | 56 / 68 / 52 | 30 / 46 / 28 | 0.195 | 86 |
  | C-G2 (minimum-volume leader) | 115 / 135 / 98 | 45 / 75 / 46 | 0.281 | 87 |
  | G3 default (W 240, q 0.05, H 72) | 2374 / 2668 / 1127 (up 1188 / 1541 / 438; down 1186 / 1127 / 689) | 25 / 24 / 16 | 0.840 | 1017 |
  | G3 corner 0.8 (W 192, q 0.04, H 58) | 2182 / 2353 / 1005 | 40 / 34 / 20 | 0.804 | 784 |
  | G3 corner 1.2 (W 288, q 0.06, H 86) | 2701 / 3179 / 1320 | 19 / 14 / 10 | 0.877 | 1757 |
  | C-G3 (ETH's USD price) | 2100 / 2511 / 1259 | 32 / 29 / 16 | 0.820 | 837 |

  G1 (ruling 6): coins in a position per hour, median 9 over the span's hours (10 over the hours held), maximum 29;
  hours at full gross 18474 of the span's 18984 (the book holds gross 1 whenever any coin holds a direction; corner 0.8:
  median 15, 18891 hours; corner 1.2: median 5, 17732 hours). G2 holds the about 28 other alts against BTC 27% of the
  hours; G3 holds the pair 84% of the hours. No trigger falls silent in any yearly part. No trigger falls silent in any yearly part, at the defaults or the corners. H1's events take the short side about four times as often
  as the long side (residual pumps outnumber residual dumps): a count of the sign of the trigger, no return.
- Time: the store about 15 s; a build of one book 0.3 to 1.5 s; the price-free parts of a rebuild at a cut 0.23 to
  0.46 s (the pre-checks' 1626 cuts of arena T took 592 s, 0.36 s a cut).

## 4. The common construction of the books (studies/kp040/g12_signals.py)

- THE EVENT BOOK (H1, H3, C-H1, C-H3): per alt and per hour, a TRIGGER on the alt's own hour. An event (alt i, decision
  row d, side s) holds s x 0.05 of equity in i and -s x 0.05 x beta / m in each of the m other alts in play at d (H1 and
  C-H1: beta = the coin's beta to the basket of the other alts, from the W hours before d; H3 and C-H3: beta = 1, a
  dollar hedge), on rows d .. e - 1 of the weight series, e = min(d + H, the next decision row of the same alt): it is
  held from the open of d + 1 for H hours unless a new trigger of the same alt replaces it (with its own side, beta and
  hedge set). The whole event goes to 0 from the first row at which i may not be held (not in play), a hedge name from
  the first row at which it may not be held; both stay 0 for that event. A decision with fewer than 10 other alts in
  play is flat (it still replaces the earlier event of its alt). Events of different alts add up; the kernel's weight
  rule (omr.upipeline.uweights: clip to [-1, 1], scale down to gross 1) is applied to the sum.
- THE EVENT SIZE 0.05 = 0.5 / 10 (the kernel's minimum cross-section): ten events at full size hold 0.5 of equity in
  their own coins and about as much in hedges. It is a sizing constant, not a parameter (question 3): a Sharpe does not
  depend on it except where the weight rule scales a crowded hour down to gross 1.
- THE WHOLE-BOOK HOLD (H2, C-H2): copied from generation 11: every trigger row is a decision row; the target of decision
  row d stands on rows d .. min(d + H, the next decision row) - 1; a name is set to 0 from the first row at which it may
  not be held; a later trigger always replaces the earlier target.
- THE LEAVE-ONE-OUT BASKET (H1): for alt i at hour t, B_i(t) = the mean of r_j(t) over the OTHER alts j in play at
  t - 1 whose return at t is known (summed sequentially in name order), unknown with fewer than 10 such names.
- THE ALT BASKET (H2): b(t) = the mean of r_j(t) over the alts in play at t - 1 whose return at t is known (generation
  11's basket_return), unknown with fewer than 10.
- Scales and betas from running sums that start at the grid's first row, so a value at t depends on rows up to t - 1
  only (the window t - W .. t - 1), known only when every input of the window is known.
- Rounding wherever "round" is written: half up (floor(v + 0.5)).

## 5. The inventions

THE JOINT LIST (the coordinator's ruling 5, stage 1b): H1, H2, H3, G1, G2, G3, in that order. The coordinator's
mechanisms (ruling 1): reversal after a coin's own stretch (H1, G1); breakout continuation of one instrument (H3, G3);
rotation of the group against BTC (H2); a lead from ETH to the other alt coins (G2). At most two of one mechanism: all
six stand. G1, G2, G3 are the second assistant's, coded word for word (section 5.4).

THE LIST OF THIS SIDE: H1, H2, H3, in that order. Three different mechanisms:
H1 liquidity provision (a coin's own overshoot taken the other side of, per coin, a day); H2 style rotation (the alts
as a group against BTC, followed, a time series, three days); H3 a break of a well-watched range with stop orders and
new information behind it (per coin, followed, a day). H2 and H3 both follow a move; they differ in what moves (the
alt complex against BTC; one coin against the other alts), in why (money moving between two styles over days; orders
resting beyond a range and information behind a heavy-volume break) and in their sources; whether the coordinator
counts them as one mechanism is question 1. None is the mirror of another: H1's mirror would follow a coin's residual
shock; H3 follows a break of a range confirmed by volume, not a residual of a given size; the two can fire on the same
coin and hour with opposite sides (a break on heavy volume that is also a residual of five times its scale), and do
so by design; it is for S7 should both pass. Every source below is REMEMBERED: no text was read (no network); where I
am unsure, I say so. None rests on these contracts after 2022-06-30. No sign, threshold, window or horizon was chosen
from a return of the data; the values were fixed from the sources, from the record and from cost arithmetic (5.0),
before the counts, except as section 14.3 says (two changes made after made-up results or a count of trigger signs,
never after a return).

### 5.0 Why H1 is the most obvious day-trading setup left untested; the bar check

- A day trader's first setup on a chart of a single coin is the bounce: a coin dumps hard in an hour, far more than
  the rest of the market, and he buys it for the bounce; a coin pumps hard on its own and he shorts the pullback. It is
  first on any list of intraday setups because it is visible on any chart and needs nothing but the last candle and the
  rest of the market. The record has run a bounce only in other shapes: weekly rank books of a week's residual
  (generation 2: -1.566), a daily fade of heavy-volume moves of BTC and ETH in unit core (generation 6: -1.047), an
  RSI reversion of BTC and ETH on 4-hour bars (generation 0: lost), and the reversal of the alts' residuals in the hour
  BTC itself shocks (generation 11's H2: 1.182, a near miss). A coin's OWN dump or pump against the other alts, decided
  at the hourly close and held for a day, in the alt coins, was never run. Of the other setups the owner named, a break
  of a range on heavy volume is H3 (the record ran a channel breakout only on BTC and ETH in unit core, generation 0's
  donchian rule, a counted trial); a pullback inside a trend needs a trend rule that the record's weekly continuation
  books already read on DEV (continuation in 2020 and 2021, its reversal in 2022H1), so it would be built on readings
  already seen of a family that failed in 2022H1.
- THE BAR CHECK (RESEARCH_PLAYBOOK 8b, 8c). Costs per round trip of one unit of a coin: 25 bps; of a hedged event: 25
  bps on the coin and 25 x beta bps on the hedge, about 50 bps.
  - H1: about 900 to 1,300 events a year (counts); each costs about 0.05 x 50 bps = 2.5 bps of equity in and out,
    about 0.22 to 0.33 of equity a year. A coin's daily move net of the other alts is perhaps 4 to 5 percent
    (REMEMBERED, unverified), so an event's 24-hour risk is about 0.05 x 4.5% = 0.23% of equity; with about 1,000
    roughly independent events the book's yearly volatility is about 7 percent, and the cost drag about 3 to 4 in
    Sharpe units (made-up worlds with nothing planted: 3.6 with the hedge leg, T2; 1.3 without it, a first smoke
    test). It needs about 5 before costs: an event must earn about 1.1 percent of the coin's price net of the hedge,
    about a quarter of a five-times move. Generation 11's H2
    implied, by arithmetic from its logged readings, about a quarter to a third of the shock-hour residual reversed
    over the next day after BTC's shocks (0.8% of equity a trigger before costs at gross 1); whether coin-specific
    shocks in quiet hours reverse as much is what H1 asks. That is why it is registered despite its drag: it is the
    plain setup, and the one reading of the record that points to it is the near miss.
  - H2: about 15 to 25 entries a year and re-forms; about 25 bps of equity a round trip at gross 1, about 0.05 to 0.07
    of equity a year; the alts' daily move net of BTC perhaps 2 to 3 percent (REMEMBERED), times about 0.45 of the
    alts held, about 1.1% a day when held, held 28% of the hours: yearly volatility about 11%, drag about 0.5 to 0.7
    (made-up worlds: 0.7, T2). It needs about 2.2 before costs from ONE series: a time-series rule on one spread
    rarely reads that high (the sources show weekly and monthly continuation of portfolios, of a size I cannot state).
  - H3: about 2,000 triggers a year, most of them extending a break already held; new events perhaps 500 to 1,000 a
    year at about 2.5 bps each, 0.13 to 0.25 of equity; the book's volatility like H1's or higher (more coins held
    when held: 8.5); drag about 2 to 3 (made-up worlds: 4.1, T2). It needs a continuation after a break on heavy volume
    of roughly a fifth of the hour's move within a day, net of the other alts.
  - The finish line beyond the screen: a counted trial raises M to 7 and the live line to an observed Sharpe of about
    1.76 over VAL plus 60 days; a true Sharpe after costs of about 2.0 passes end to end about half the time (LESSONS
    83, upper bounds); at the default deploy scale a rule that passed everything earns about 150 to 240 USD a year on
    1,000 USD (LESSONS 84).
- Regime exposure (8c). H1 is direction free and hedged: it gains where coin-specific moves revert, loses where they
  run on (a coin's collapse bought at every dump; a coin's rally shorted at every pump); generation 11's H2, its
  relative, read highest in 2022H1. H2 follows the alts against BTC: it gains in the long rotations DEV holds (the alt
  rallies of 2020 and 2021 and the alts' fall against BTC in 2022H1, which I remember) and loses where the rotation
  turns every few days. H3 follows breaks: like the weekly continuation books it may earn in 2020 and 2021 and lose in
  2022H1, which is its main risk at S3.

### 5.1 H1 kp040_h1_t_dump_bounce (arena T): THE DAY-TRADING SETUP

In a day trader's words: "When a coin gets dumped hard in one hour while the rest of the market doesn't, buy it for
the bounce and hold it for a day; when a coin gets pumped hard on its own, short it for the pullback."

1. Arena T.
2. The rule: at the close of every hour t, for every alt i in play whose return in hour t net of the other alts (its
   residual to the equal-weight basket of the other alts in play, at its beta over the 720 hours before) is at least 5
   times that residual's RMS over the 720 hours before, take the OTHER side of that hour: -sign(residual) x 0.05 of
   equity in i, hedged with beta x 0.05 of the other alts in play (equally, the opposite side), from the open of t + 1
   for 24 hours (a new trigger of the same coin replaces its event); events of different coins add up; gross at most 1
   by the kernel's weight rule. Each event is about neutral (the coin against beta times as much of the other alts,
   beta near 1), so the average net is about the mean of 0.05 x (1 - beta) over the events held: near zero.
3. The signal, in the stored fields only (the hourly close): r_i(t) = ln(C_i(t) / C_i(t - 1)); B_i(t) the
   leave-one-out basket (section 4); over u = t - W .. t - 1: beta_i(t) = sum r_i B_i / sum B_i^2 and s_i(t) =
   sqrt((sum r_i^2 - beta_i(t) sum r_i B_i) / W), the RMS of the window's residuals at beta_i(t); e_i(t) = r_i(t) -
   beta_i(t) B_i(t). Trigger: |e_i(t)| >= k s_i(t), with i in play at t and every r_i, B_i of the window known. Side
   taken: -sign(e_i(t)). Parameters: k = 5.0 (times 0.8: 4.0; times 1.2: 6.0), a multiple of the residual's own
   trailing RMS; H = 24 hours (19; 29); W = 720 hours (576; 864), the window of the beta and the RMS.
4. Mechanism: an hour in which one coin moves far more than its usual size against the other alts is mostly impatient
   or forced flow in that one contract (a liquidation cascade, a stop run, a market order into a thin book, a pump),
   which market makers and patient traders absorb and are paid to see partly reversed over the next hours. The other
   side: the forced and impatient traders of that hour; the effect should be largest where liquidity is thin.
5. Sources (REMEMBERED). Avellaneda, M. and Lee, J.-H. (2010), "Statistical arbitrage in the US equities market",
   Quantitative Finance 10(7), 761-782: US equities, daily, roughly 1997-2007: a stock's return net of its sector
   (ETF or principal-component) factor behaves as a mean-reverting residual, and trading its standardized deviation
   earned before costs, less in the later years (I do not remember the figures). Nagel, S. (2012), "Evaporating
   liquidity", Review of Financial Studies 25(7), 2005-2039: US stocks 1998-2010, daily and weekly reversal returns as
   the price of liquidity provision, highest when market volatility is high. Campbell, J.Y., Grossman, S.J. and Wang,
   J. (1993), "Trading volume and serial correlation in stock returns", Quarterly Journal of Economics 108(4), 905-939:
   US indices and large stocks, daily: price changes on high-volume days tend to reverse. Lehmann, B. (1990), "Fads,
   martingales, and market efficiency", Quarterly Journal of Economics 105(1), 1-28: US stocks, weekly: last week's
   relative losers beat its winners. For crypto I know of no hourly measurement I am sure of; Zaremba, A., Bilgin,
   M.H., Long, H., Mercik, A. and Szczygielski, J.J. (2021), International Review of Financial Analysis 78, report a
   daily cross-sectional short-term reversal in cryptocurrencies; I do not remember whether it held among the largest
   coins. None measures a coin's hourly shock against the other alts.
6. Nearest relatives: generation 11's H2 (after a BTC shock hour, the extreme fifths of the alts' residuals to BTC,
   reversed, a day: 1.182); generation 2's weekly residual reversal (-1.566); generation 6's C-04 (BTC and ETH, fade
   heavy-volume moves, daily: -1.047); generation 0's RSI reversion (BTC and ETH, 4-hour bars: lost); generation 3's
   W-03 (weekly, short residual-variance shocks: -0.276). Not one of them: the trigger is the coin's own hour against
   the other alts in units of its own scale, whatever BTC does (no BTC trigger; BTC is not in the book); per coin, as
   events, held a day; the record has never run a per-coin event book in top30.
7. Control C-H1: the same rule triggered and signed by the coin's RAW hourly return in units of its own RMS over the
   W hours before (|r_i(t)| >= k x sqrt(sum r_i^2 / W)), with the same hedge and hold: "net of the other alts" taken
   out.
8. BUILT ON A READING ALREADY SEEN: generation 11's H2 (the reversal of the alts' shock-hour residuals to BTC: 1.182
   after costs, 1.817 before, positive in each yearly part; its control not read). What of H1's DEV reading is
   foreseen: at BTC's shock hours (about 55 a year) the coins with the largest residuals are among H1's triggers, and the
   sign and rough size of their reversal over the next day are known from that reading (about a quarter to a third of
   the residual, at gross 1 about 0.8 percent of equity a trigger before costs). Not foreseen: the bulk of H1's events,
   the coin-specific hours when BTC was quiet (about 900 events a year against about 55 shock hours). A pass by H1 is
   weaker evidence, and the human is told so with the result.
9. Against it: S2 above all (a drag of about 3: the reversal of coin-specific hours too small to carry two legs of
   costs); S4 (the raw moves reverse as well, so taking out the other alts adds nothing); S3 (a part in which coins'
   own moves ran on: a collapse bought at every dump, a rally shorted at every pump); S5. Expected: fails, at S2.
   My estimate that it clears S2: about 1 in 8.

### 5.2 H2 kp040_h2_t_style_momentum (arena T)

In plain words: "When the alt coins as a group have run away from BTC over the last three days, ride the alts against
BTC for three more days; when they have fallen behind BTC, ride BTC against them."

1. Arena T.
2. The rule: at the close of every hour t, F(t) = the alts' common move net of BTC over the last 72 hours (below); if
   |F(t)| is at least 2 times F's RMS over the 720 hours before, hold every alt in play at t equally (a / n each) and
   BTCUSDT at -a x beta_f, a = 1 / (1 + |beta_f|) (gross 1), in the direction of F, from the open of t + 1 for 72 hours
   (a later trigger re-forms and replaces the book); flat otherwise. Net when held: a (1 - beta_f) with the sign of the
   trade, about 0.1 in size, and the sign alternates with the alts' moves: inside 0.2 on average.
3. The signal (closes only): b(t) the alt basket (section 4); x(t) = BTCUSDT's hourly log return; beta_f(t) = sum b x
   / sum x^2 over u = t - W .. t - 1; f(t) = b(t) - beta_f(t) x(t); F(t) = sum of f(u) over u = t - H + 1 .. t; sF(t) =
   sqrt(mean of F(u)^2 over u = t - W .. t - 1). Trigger |F(t)| >= k sF(t); side = sign(F(t)). Parameters: k = 2.0
   (1.6; 2.4), a multiple of F's own trailing RMS; H = 72 hours (58; 86), the length of the move measured and of the
   hold; W = 720 hours (576; 864), the window of beta_f and of sF. BTC's own move is not a signal: it is the factor
   taken out of the alts' move and the hedge leg (KP-040 rule 4(a)).
4. Mechanism: investors treat BTC and the alts as two styles and move money toward the one that has done better
   lately (rotation into alt seasons and back to BTC); because that money arrives over days, a large move of the alts
   against BTC continues for days. The other side: holders who rebalance late and the slow end of the rotation.
5. Sources (REMEMBERED). Barberis, N. and Shleifer, A. (2003), "Style investing", Journal of Financial Economics
   68(2), 161-199: a model in which investors allocate across styles by their past returns; it predicts style
   momentum at short horizons and comovement within a style (theory, no sample). Lo, A. and MacKinlay, A.C. (1988),
   "Stock market prices do not follow random walks: evidence from a simple specification test", Review of Financial
   Studies 1(1), 41-66: US weekly returns 1962-1985: equal-weighted portfolios are positively autocorrelated while
   single stocks are not (or slightly negatively). Moskowitz, T. and Grinblatt, M. (1999), "Do industries explain
   momentum?", Journal of Finance 54(4), 1249-1290: US industry portfolios 1963-1995, monthly: industry momentum,
   present I believe even at the one-month horizon where single stocks reverse (that detail I am less sure of). Liu,
   Y. and Tsyvinski, A. (2021), "Risks and returns of cryptocurrency", Review of Financial Studies 34(6), 2689-2727:
   weekly returns of BTC, ETH and XRP to about 2018: time-series momentum at horizons of one to several weeks. None
   measures the alts against BTC.
6. Nearest relatives: generation 11's control C-H1 (the alt basket's own raw hourly shock followed for a day, without
   a hedge: not read); generation 3's X-09 (BTC's 8-week trend as the state of a weekly cross-sectional book: 1.619,
   not evidence); generation 1's relative momentum of ETH against BTC (a pair, which flipped sign at a neighbouring
   lookback); generation 11's G1 (BTC's 6-hour move, ETH against BTC). Not one of them: the alts' common move net of
   BTC as ONE time series, measured over three days in its own scale and followed for three days, the alts held
   against BTC; no BTC trigger.
7. Control C-H2: the same rule with F taken from the RAW alt basket's 72-hour return (BTC's part not taken out), the
   same hedged position: "against BTC" taken out of the signal.
8. Not built on a reading already seen (generation 11's H2 is the dispersion of the alts, not their common move).
9. Against it: S2 (one series rarely reads 1.6 after costs); S3 (a year in which the rotation turned every few days);
   S4 (the raw basket's move says as much); S5 (a slow drift that a copy 30 days late also catches: then it is a
   premium, not timing). Colouring: I remember the alt rallies of mid-2020 and early 2021, the alts' lag in late 2020
   and their fall against BTC in 2022H1, which colours toward continuation; nothing about this rule was measured. My
   estimate that it clears S2: about 1 in 30.

### 5.3 H3 kp040_h3_t_volume_breakout (arena T)

In a day trader's words: "When a coin breaks out of its one-week range on heavy volume, ride the breakout for a day;
when it breaks down on heavy volume, short it", here against the other alts.

1. Arena T.
2. The rule: at the close of every hour t, for every alt i in play whose close is above the highest close of the 168
   hours before (or below the lowest) on a quote volume at least 3 times that volume's RMS over the same 168 hours,
   follow the break: sign x 0.05 of equity in i, hedged with as much of the other alts in play (equally, the opposite
   side), from the open of t + 1 for 24 hours (a new break of the same coin replaces its event, so a break that keeps
   going stays held); events add up; gross at most 1. Each event is dollar neutral: net zero.
3. The signal (close and quote volume only): hi_i(t) = max C_i(u), lo_i(t) = min C_i(u) over u = t - L .. t - 1;
   V_i(t) the hour's quote volume; v_i(t) = sqrt(mean of V_i(u)^2 over u = t - L .. t - 1). Trigger: (C_i(t) > hi_i(t)
   or C_i(t) < lo_i(t)) and V_i(t) >= k v_i(t), every close and volume of the window known, i in play at t. Side: +1
   above, -1 below. Parameters: k = 3.0 (2.4; 3.6), a multiple of the volume's own trailing RMS; L = 168 hours (134;
   202), the range's length and the volume's window; H = 24 hours (19; 29).
4. Mechanism: a break of a range that many traders watch sets off the stop orders resting beyond it and draws in
   breakout traders, and heavy volume marks a break with new information or a large player behind it rather than
   noise; the price runs on while those orders and late followers are filled. The other side: the traders who sold
   the top of the range (or bought its bottom) and are stopped out, and those who fade breaks.
5. Sources (REMEMBERED). Osler, C. (2003), "Currency orders and exchange rate dynamics: an explanation for the
   predictive success of technical analysis", Journal of Finance 58(5), 1791-1819: in a bank's order book for major
   currencies, stop-loss orders cluster just beyond round numbers and take-profit orders at them, so trends tend to
   reverse at those levels and to accelerate once through them. Osler, C. (2005), "Stop-loss orders and price
   cascades in currency markets", Journal of International Money and Finance 24(2), 219-241: intraday currency data:
   price cascades when clustered stop-loss orders are triggered. Brock, W., Lakonishok, J. and LeBaron, B. (1992),
   "Simple technical trading rules and the stochastic properties of stock returns", Journal of Finance 47(5),
   1731-1764: the Dow Jones index 1897-1986, daily: buying breaks above the high of the past 50, 150 or 200 days
   earned more than holding, before costs. Gervais, S., Kaniel, R. and Mingelgrin, D. (2001), "The high-volume return
   premium", Journal of Finance 56(3), 877-919: NYSE stocks, daily and weekly: unusually high volume is followed by
   higher returns over the next month. Llorente, G., Michaely, R., Saar, G. and Wang, J. (2002), "Dynamic volume-return
   relation of individual stocks", Review of Financial Studies 15(4), 1005-1047: daily: returns on high volume continue
   where trading is informed and reverse where it is for liquidity. None measures crypto at hours.
6. Nearest relatives: generation 0's donchian rule (a channel breakout on BTC and ETH in unit core, daily, directional;
   a counted trial: DEV 1.168, VAL -0.531); generation 3's W-01 (weekly distance below the 6-week high: 1.558, failed
   its paired reading) and W-09 (weekly volume growth: -0.375); generation 4's T-08 (volume lead). Not one of them:
   per coin among the alts, decided at the hourly close on the coin's own week-long range and the hour's volume in its
   own scale, held a day against the other alts.
7. Control C-H3: the same rule without the volume condition (every break of the 168-hour range): "heavy volume" taken
   out.
8. Not built on a reading already seen. It is a continuation of a coin's move against the other alts, a relative of the
   weekly continuation books whose DEV readings are known (positive in 2020 and 2021, negative in 2022H1); it is not
   descended from them (it was written as the day trader's second setup), and its exposure to 2022H1 is its main risk.
9. Against it: S2 (costs: a hedged event per new break, and breaks that fail); S3 (2022H1); S4 (breaks on light volume
   do as well: the volume adds nothing). My estimate that it clears S2: about 1 in 40.

### 5.4 G1, G2, G3: the second assistant's three inventions (stage 1b, coded word for word)

- The registration is its file notes/gen012_inventions_gemini.md (sha256
  d53c60a7e50c8d132db2ec6af1595508e11edc93831fee05a6ad6d10b5ca1655, 11414 bytes, commit bbd8931), written blind to
  this plan and ruled readable by the coordinator in stage 1b; its nine points (arena, rule, signal, mechanism, sources,
  relatives, control, built on H2, what counts against) are that file's and are not repeated here. Coded in
  g12_signals.py (g_timer, band_z, spread_z, quantile_signal, g_signal, g_weights, build_gtimer); the row-level check is
  g12_eval.timer_check_g, written apart (dir from the last trigger within H rows while the timer was active; the weights
  rebuilt row by row by its formulas). The coordinator's readings of its text (ruling 5): "active T" is the arena's
  in-play set; every arena-T book needs at least 10 names in play, else it is flat; an unknown bar is no trigger and a
  timer keeps counting down; thresholds are strict (>); the weights are computed on every row from the timers'
  directions by its formulas; windows written as including the current hour include it; quantiles by numpy's default
  (linear) method. The points that still needed a reading are listed in section 13.2, each coded in its most literal
  form.
- THE TIMER of its text (its lines 14, 31, 48), per column: rem and dir start at 0; if |z| > tau: dir = sign (G1: minus
  the sign of z), rem = H; else if rem > 0: rem -= 1, and dir = 0 when rem reaches 0. A trigger's dir stands on H
  consecutive rows; a later trigger resets the timer with its own sign. G1's per-coin timer is reset to 0 at every row
  at which the coin is not in play (its line 14); G2's at every row at which ETHUSDT is not in play (its line 31: "0 when
  inactive"); C-G2's at every row with no eligible leader.
- G1 kp040_g1_t_altbtc_band_fade (arena T; its Invention 1; built on a reading already seen, generation 11's H2, as its
  line 21 says; the second assistant marks it as its most obvious day-trading setup, line 5). Per coin i: rel_i(t) =
  log(close_i(t) / close_BTC(t)); dev_i(t) = rel_i(t) - mean of rel_i over t - W + 1 .. t; rms_i(t) = sqrt(mean of
  dev_i^2 over t - W + 1 .. t); z_i = dev_i / rms_i where rms_i > 0, else 0. The timer with dir = -sign(z_i) on |z_i| >
  tau. Weights of every row: raw_i = dir_i on the in-play alts, raw_BTC = -sum raw_i, all divided by G = sum |raw_i| +
  |raw_BTC| (gross 1 whenever any coin holds a direction; net 0 on every hour). W = 48, tau = 2.0, H = 24; corners (W
  38, tau 1.6, H 19) and (W 58, tau 2.4, H 29). Control C-G1 (its line 20): the same with rel_i replaced by
  log(close_i), the BTC leg kept. Sources as filed: Lehmann 1990; Jegadeesh 1990; Nagel 2012.
- G2 kp040_g2_t_eth_bellwether (arena T; its Invention 2; not built on H2, line 38). e(t) = log return of ETHUSDT minus
  log return of BTCUSDT in hour t; rms(t) = sqrt(mean of e^2 over t - W + 1 .. t); z = e / rms where rms > 0, else 0.
  The timer with dir = sign(z) on |z| > tau. Weights of every row: +0.5 dir / N_t on each of the N_t in-play alts other
  than ETHUSDT, ETHUSDT 0, BTCUSDT -0.5 dir (gross 1, net 0); flat when N_t < 10. W = 168, tau = 3.0, H = 24; corners
  (W 134, tau 2.4, H 19) and (W 202, tau 3.6, H 29). Control C-G2 (its line 37): ETHUSDT replaced at each hour by the
  in-play alt with the minimum trailing W-hour quote volume (section 13.2, point 8), the remaining in-play alts traded
  against BTCUSDT. Sources as filed: Hou 2007; Chordia and Swaminathan 2000.
- G3 kp040_g3_e_ethbtc_quantile_breakout (arena E; its Invention 3; not built on H2, line 55). rel(t) = log(close_ETH(t)
  / close_BTC(t)); over rel(t - W + 1 .. t): q_hi = quantile(1 - q), q_lo = quantile(q). The timer with dir = +1 when
  rel(t) > q_hi, -1 when rel(t) < q_lo. Weights of every row: ETHUSDT +0.5 dir, BTCUSDT -0.5 dir where both legs may
  be held (the arena's rule). W = 240, q = 0.05, H = 72; corners (W 192, q 0.04, H 58) and (W 288, q 0.06, H 86).
  Control C-G3 (its line 54): rel replaced by log(close_ETH), the same pair. Sources as filed: Brock, Lakonishok and
  LeBaron 1992; Sullivan, Timmermann and White 1999.
- The late copy, the twice-costs reading, the engine check and the truncation test are the same machinery as for H1
  to H3; the late copies of G1 and G2 are masked name by name (in play at t), that of G3 as a whole where a leg may not
  be held.

### 5.5 Considered, not registered

- A pullback inside a trend (buy the dip of a coin that is in an uptrend): built on the weekly continuation readings,
  which failed 2022H1; and its trend part would be a continuation filter of H1's dumps.
- The dump bounce without the hedge (the plainest form): the count of trigger sides showed pumps outnumbering dumps
  about four to one, so the book would sit about 70 percent net short the alts (section 14.3).
- The dump bounce on ETH against BTC (arena E): the same mechanism as H1 on one pair, far fewer events.
- A pairs book of close alts (distance to the pair's norm): a reversal of relative prices over days, the same family as
  H1 and against the weekly continuation of residuals that DEV showed.
- Calendar setups (weekend, the hour of the day): a round trip a day or a week costs more than any calendar effect I
  can source.

## 6. The controls, the late copy and the corners

- CONTROLS (rule 7): C-H1 (the raw hourly return instead of the residual), C-H2 (the raw basket's move instead of the
  move net of BTC), C-H3 (no volume condition); each with its hypothesis's parameters, read over arena T's span at
  12.5 bps. C-G1 (the coin's USD price instead of its price against BTC), C-G2 (the minimum-volume coin in ETH's place),
  C-G3 (ETH's USD price instead of ETH against BTC): the controls the second assistant's text names (section 5.4), at
  their arena's rate.
- THE LATE COPY (S5): W_late[t] = W[t - 720] where the name may be held at t (in play; BTCUSDT tradable), else 0; in
  arena E (G3) the whole pair 0 where a leg may not be held.
- THE CORNERS (S6): every horizon and threshold times 0.8 and times 1.2: k times f rounded to 10 decimals; H times f
  rounded half up and clipped to 1..480; W and L times f rounded half up. H1: (k 4.0, H 19, W 576) and (6.0, 29, 864);
  H2: (k 1.6, H 58, W 576) and (2.4, 86, 864); H3: (k 2.4, L 134, H 19) and (3.6, 202, 29). The second assistant's (the
  coordinator's ruling 5): W and H by the same rounding, tau and q times f exactly: G1 (W 38, tau 1.6, H 19) and (58,
  2.4, 29); G2 (W 134, tau 2.4, H 19) and (202, 3.6, 29); G3 (W 192, q 0.04, H 58) and (288, 0.06, 86). The same weights
  at twice the costs are read from the hypothesis's own row.

## 7. The engine and the scoring (studies/kp040/g12_eval.py; copied from g11_eval)

- The kernel's universe engine, omr.engine.run_block_u, called as generations 9 to 11 called it (g12_eval.run_engine),
  over grid rows DEV start .. DEV end, the target at row j being W[j - 1]; rebalance band 0.01 with the trade-all rule,
  liquidation at 2.5% of gross, the forced close of an unusable bar: the engine's, untouched. Costs on every change of
  every leg: 12.5 bps per side (T), 7.5 bps (E); the same weights at twice the rate and at zero. Funding as stored.
- The readings of one evaluation: as generation 11 (Sharpe over the span's daily returns by omr.stats, PSR(0), total
  return, maximum drawdown, the calendar-year parts, the average net and gross over the span's hours, the kernel's
  count of direction changes over DEV and the strict flips, rebalances, turnover, costs, funding, the liquidation flag,
  hours with a position), at the arena's cost, twice it and zero.
- The engine check of every evaluation: the independent units-and-cash computation (g12_eval.indep_engine) at the
  arena's cost; a largest per-row difference of 1e-9 or more, or different rebalance events or liquidation flags, make
  the evaluation VOID.
- The stage-1 engine check on real rows (g12_harness.py): six fixed weight series that are not hypotheses (T-A, T-B,
  T-C, E-A, E-B, E-C, as generation 11) and the in-play mask against the kernel's; the pre-checks (g12_precheck.py):
  the kernel's own in-play matrix, the kernel's own runs of the fixed patterns, the masks at every cut. Results: section
  14.

## 8. The DEV cut, the truncation test, the hold check and the synthetic tests

- The cut: as generation 11 (8.1 there).
- THE TRUNCATION TEST (every evaluation): cuts at the first and the last row of every DEV month, at 22:00 and 23:00 UTC
  of the last day of every DEV month (new in generation 12; 23:00 is the month's last row), at 300 random DEV rows
  (numpy default_rng([20261207, 12, 0]).choice, without replacement) and at every DEV row at which the evaluated book
  goes from flat to holding something. At each cut c every table is cut at grid[c], the kernel's activity and
  membership, the masks, the signals and the weights are rebuilt, and every weight up to c must equal the full run's bit
  for bit, by name. A failure makes the evaluation VOID.
- THE HOLD CHECK: for H2 and C-H2 generation 11's check (every row from the last decision's target and the alive table
  cut at t); for the event books g12_eval.event_check, written apart from g12_signals.event_book: each event's span from
  a reverse scan of the events, whether a name may be held on every row since the event's row from running counts of
  the rows at which it may not be held, the hedge on the other alts in play at the event's row, the events added in
  their order, the kernel's weight rule; for a late copy, 720 rows later under the alive table at t. A failure makes
  the evaluation VOID.
- THE SYNTHETIC TESTS (g12_synthetic_tests.py -> g12_synthetic_stage1.json): made-up worlds (g12_panel.synthetic_tables,
  generated from numpy only) with a made-up BTC (fat tails, changing volatility), an alt factor, ETH and 33 more coins
  with every stored field, idiosyncratic jumps (0.4% of coin-hours, 6 to 10 times the coin's idiosyncratic hourly
  scale), half of them "news" with six times the volume; quote-volume levels that rise and fall over 150 to 400 days so
  that the kernel's top30 CHANGES from month to month (27 distinct sets in 27 months on the world of the first smoke
  test); one coin listed in September 2020 and one delisted in September 2021; rows after the DEV cut on purpose. Kinds:
  "same" (nothing planted), "idio" (every jump reverses by 60% of its size over 12 hours: H1's mechanism), "style" (the
  alt factor drifts by 0.6 times its mean of the last 72 hours: H2's), "breakout" (a news jump drifts on by 160% of its
  size over 24 hours, another jump reverses by half over 12 hours: H3's); stage 1b: "band" (every coin's own price
  level is pulled back, an AR(1) level with persistence 1 - 1/24 an hour: G1's mechanism), "ethlead" (every coin but ETH
  follows ETH's own move over the next 6 hours: G2's), "ethtrend" (ETH's own move drifts by 0.6 times its mean of the
  last 72 hours, ETH's beta to BTC 1 and BTC moving 2.5 times as much: G3's), "ethsame" (the other coins move with half
  of ETH's own move in the same hour, nothing later: the world in which only a misaligned copy of G2 can win). Checks T0
  to T9 as the file's docstring lists them. Results: section 14.

## 9. The screen (KP-040 rule 8), as functions in g12_eval

Every number at three decimals, as printed.
- S0: the kernel's count of changes of direction over DEV at least 20, and the run at the arena's cost not liquidated.
- S1: |average net over the span| <= 0.200.
- S2: the Sharpe after costs over the span >= the arena's floor at three decimals (T 1.611, E 1.500).
- S3: every calendar-year part of the arena's span above 0.000 (a part under 120 days joined to its neighbour; a part
  whose days are not all present, or a missing part, fails).
- THE FIRST BAR = S0 to S3, from the hypothesis's default row.
- S4: the hypothesis's Sharpe minus its control's Sharpe >= 1.000 AFTER costs AND >= 1.000 BEFORE costs (both bind, in
  the code). A control row that is not "ok" fails S4.
- S5: the late copy's Sharpe after costs < 0.5 x the hypothesis's.
- S6: the same weights at twice the costs > 0.000 (from the hypothesis's own row), and the 0.8 corner and the 1.2
  corner > 0.000 after costs.
- S7: the coordinator's reading.

## 10. The budget and the order (g12_run.py enforces both)

- First readings, each once: H1, H2, H3, G1, G2, G3 (all six filed and coded in stage 1b; the runner would log a slot
  that is not filed "not_filed" and not count it).
- Follow-ups: the hypotheses whose default clears S0 to S3, in DESCENDING order of their Sharpe after costs (three
  decimals; ties in the order H1, H2, H3, G1, G2, G3), each in turn: its control (S4), its late copy (S5), the reading
  at twice the costs from its own row (S6, no evaluation), its 0.8 corner, its 1.2 corner (S6), stopping at its first
  failed item, before the next hypothesis begins. With six first readings at most two hypotheses can be followed in
  full under the cap (6 + 4 + 4 = 14).
- At most 14 evaluations (a hypothesis, a control, a late copy, a corner each count one; a void or a fault counts); the
  15th is refused; at the cap with an evaluation due the runner stops.
- The outcome (g12_run.summary; KP-040 rule 8 and generation 11's ruling 11): UNRESOLVED_FAULT if ANY row that was due
  has no reading (a void or a fault), even beside a hypothesis that clears everything; else PASS if a hypothesis clears
  S0 to S6 (the best by Sharpe is named); else UNRESOLVED_BUDGET if the cap is reached with a follow-up due; else
  CLOSED once the order is complete; else INCOMPLETE.
- Nothing is re-run; no formula, seed or item changes after the first reading.

## 11. Stage 2: what it runs, what it writes; the gated files

- From the project root, after the freeze, by the coordinator, once:
      .venv\Scripts\python.exe -I studies\kp040\g12_run.py --plan-sha256 <sha256 of this file> --all
      .venv\Scripts\python.exe -I studies\kp040\g12_run.py --plan-sha256 <...> --summary
- THE GATE (copied from g11_run, two items stricter). Before it reads any row every call refuses unless: the sha256 of
  this file equals --plan-sha256; section 12 holds at least 200 non-space characters BESIDES every line of the form
  "<token> <64 hex>" (optionally after "- "), all of which count as hash lines; the kernel's own recomputed hash
  (omr.kernel_lock.kernel_hash of the project root) equals the combined hash stored in kernel.lock, and this file holds
  a line "kernel_combined <that hash>"; the sha256 of each gated file stands on a line of its own, exactly
  "<file> <sha256>" (optionally after "- "); the run log's chain verifies. On real rows it also refuses unless the
  truncation test has its registered form (300 random cuts). The gate is checked again after every evaluation.
- THE GATED FILES (the coordinator adds their hashes and the kernel line at the freeze): g12_panel.py, g12_signals.py,
  g12_eval.py, g12_run.py (all in studies/kp040).
- Writes: studies/kp040/g12_run_log.jsonl (one chained row per evaluation, flushed and fsynced before anything is
  printed; a fault's traceback scrubbed of absolute paths) and studies/kp040/g12_summary.json. Nothing under ledger/,
  data/ or any kernel path; no row of data is ever printed.
- The test switch (stage 1 only): --test-world KIND:SEED --test-dir DIR; DIR must lie under _build/kp040.
- Memory floor: 1,000,000 KB physical and 4,000,000 KB commit available for an evaluation; 600,000 KB for counts and
  tests.
- Time on real rows: section 14.6.
- Not tested: anything inside the hour; spreads or depth (the costs are the kernel's rates); any input other than the
  stored klines, funding and mark bars; VAL in any form.

## 12. The coordinator's rulings

Frozen at 04:07 on 2026-12-07 (local time), on version 2 of this plan. At the freeze nothing of the study had been read:
no score of any rule on real rows had been computed, printed or saved, and no run log existed. What ran on real
rows before the freeze: counts from the signal side (how often each rule's trigger fires and how long it holds;
no return of any position), the engine check and the pre-checks, which show differences and counts only.

RULED:

1. The joint list, in its registered order: H1, H2, H3 (the researcher's) and G1, G2, G3 (the second assistant's,
   `notes/gen012_inventions_gemini.md`, filed at 01:47 on 2026-12-07 after the human pasted the line, blind to
   the researcher's, and coded word for word, section 5). Four mechanisms: a reversal after a coin's own stretch
   (H1, G1); a breakout followed (H3, G3); the rotation of the alt coins as a group against BTC (H2); a lead from
   ETH to the other alt coins (G2). At most two of one mechanism: all six stand. None is the mirror of another;
   none is a rule already run.
2. The human's steer ("its like we are doing day trading, finding the most obvious setup make money out of it")
   was given before either list was filed. Each side named its most obvious day-trading setup: the researcher
   H1 (a coin dumped or pumped hard in one hour on its own is faded for a day), the second assistant G1 (a coin
   stretched two standard deviations from its two-day mean against BTC is faded for a day).
3. Built on a reading already seen: H1 and G1, both of the reversal class, both written with generation 11's
   reading of H2 in view (1.182 after costs; its control not read). They are admissible by rule 5 and are marked.
   A pass of the screen by either is weaker evidence than a pass by a rule written blind, and the human is told
   so with the result. H2, H3, G2 and G3 are not built on that reading.
4. The sources. Every paper cited by the two lists exists (looked up by a worker with a web search, with
   bibliographic queries only). No invention is struck. Wrong or loose, and recorded: Avellaneda and Lee (2010)
   report their returns after costs, not before; Sullivan, Timmermann and White (1999), cited for G3, find that
   the best technical rules do not survive later data, so it argues against the rule it is cited for (G3's
   other source, Brock, Lakonishok and LeBaron, supports it); Hou (2007) sorts by size, not by liquidity, and
   finds the lead mainly after bad news; Zaremba and others (2021), cited for H1, find the reversal among small
   illiquid coins and momentum among the largest. None rests on these contracts after 2022-06-30.
5. The rulings of stage 1b stand as section 13 states them: H2 and H3 are not one mechanism; the hedged H1 and
   H3's values, changed after counts of the signal's own sides and after results on made-up worlds and after no
   return; the event size 0.05 a constant; H1 and H3 may fire on the same coin and hour with opposite sides
   (they are separate books; noted for S7).
6. The points on the second assistant's text (section 13.2) are ruled as coded: an unknown value is no trigger;
   its thresholds are strict; its windows include the current hour where its text writes them so; its timers
   reset when a coin is not in play; its weights are computed on every row from the timers' directions; every
   arena-T book is flat with fewer than ten names in play. The control of G2, which its text left open, is
   ruled as coded: each hour the in-play coin with the lowest sum of quote volume over the 168 hours to that
   hour stands in ETH's place, its own spread history scales its move, the timer does not reset when that coin
   changes, and the other in-play alt coins, ETH among them, are held.
7. The readings are run ONCE, by the coordinator itself, in one call for the whole order, then the summary.
   Nothing is re-run. The run log is committed at the close and the hash of its last row goes into the record.
8. A row without a reading decides nothing (the summary's UNRESOLVED_FAULT, in the code this time). With six
   first readings the cap of 14 lets at most two rules be followed in full, in descending order of the DEV
   Sharpe; a follow-up left due at the cap gives no outcome, and the coordinator rules then.
9. The independent reading (one worker that had not written the code): no blocking defect. Traced by it and
   found right: no weight of any book depends on a later row (betas, every window, ranges, quantiles, timers,
   hedge sets, the scaling to gross 1, the masks); the event books (a new trigger on a coin replaces its event,
   events on different coins add up, gross at most 1, the event size 0.05); nothing is shared between books at
   run time; every re-scaling of every leg of G1 pays costs; S4 binds after and before costs; a row without a
   reading gives no outcome; the gate. H1 to H3 coded as the plan says; G1 to G3 coded as the second assistant's
   text says. Four should-fix items, settled by rulings 13 to 16 with no change of a gated file. Its judgment
   after them: a fair test of rules 1 to 10 for all six.
10. The coordinator's own check: the six books of g12_signals.py read in full. A trigger at the close of hour t
   uses bars up to and including t; betas, scales, ranges and volume norms come from the hours before t, except
   where the second assistant's text writes a window that includes the current hour; the weights of row t are
   traded at the open of t + 1; no weight uses a later row.
11. The checks on real rows that compute no score (studies/kp040/g12_precheck.py): the kernel's own in-play
   matrix equals the study's masks on 1,643,400 cells; the kernel's own runs of six fixed books equal the
   study's call of the engine on 131,328 rows and 16,195 rebalance events; at every cut the truncation tests of
   all thirty books can use (2,288 in arena T, 678 in arena E) the rebuilt masks equal the full ones. Zero
   differences in all three.
12. What the reading can show. Whether one of these six rules, on DEV and after the kernel's costs, clears the
   screen every idea faced. Nothing about the held-back years. For S7, should a rule reach it: G1 holds a
   position in 97 percent of the hours and is re-scaled every hour, so its costs are its main reading; the flat
   cost rate likely understates the cost of trading right after a coin's own shock (H1, H3); H1 and G1 are two
   forms of one mechanism, so a pass of both would be one finding. The outcome follows rule 9 of KP-040 and the
   screen as they stand.
13. G3's text can be read two ways. Its one-sentence rule says "on an H = 72-hour timer (0.0 inside the channel)"
   and its mechanism speaks of "staying flat inside" the channel; its exact signal (its line 48) keeps the
   position while the timer runs, also in hours back inside the channel. RULED: the exact signal governs, as the
   call asked for the signal "exactly"; the code follows it, and G3 holds a position in 84 percent of the hours.
   The other reading is not run.
14. H2 starts about 30 days later than its control (its scale needs a further window). Accepted as its own
   formula's cost; it counts against H2 at S2 and S3 and is said with its reading.
15. A fault in a lower-ranked rule's follow-up after another rule has cleared S0 to S6 gives UNRESOLVED_FAULT.
   The conservative behaviour stands; the coordinator then rules with the log in hand, and a rule that has
   cleared S0 to S6 has cleared them.
16. For S7. The control of H3 trades about thirty times as often as H3, which the margin before costs answers;
   the control of G1 (bands on the USD price) is a different kind of book, so G1's S4 margin does not isolate
   "relative to BTC" and says little about what is new in it. For a rule built on a reading already seen (H1,
   G1) that clears S0 to S6, ONE further reading is fixed now, outside the cap, deciding nothing by itself and
   told with the result: the same book with every event or timer removed that starts within 24 hours after a
   trigger hour of generation 11's H2 (an hourly move of BTC of at least 4.0 times its trailing 720-hour root
   mean square). Its code is written and read independently only if it falls due. Nothing is changed after this
   line.

THE GATED FILES AT THE FREEZE (sha256), and the kernel:

g12_panel.py e1b61af83e2ecd08f5544c25103c2ab77eaa995415777cb1dd6736c79e9c8cde
g12_signals.py b460df5e4545c8e20a48c5789630c517270991c3d520a0bb8ddd9d602ab0165f
g12_eval.py d92b7786489ccecf9f0c37f6d1fd39bf49599c83efe7ff3d841658f8babec9e7
g12_run.py 0142dd714404d63e5617f3365c4311fed62e4c0edbee519321113bbdcc5e1840
kernel_combined d09812fdec752a17c0bab0933b9084c16d2d8bc727f1374020e6204e31dcfb07

## 13. Questions to the coordinator, the rulings, and the points of the second assistant's text

### 13.0 The coordinator's rulings on version 1 (stage 1b), one line each

- R1 (Q1): mechanisms on the joint list: reversal after a coin's own stretch (H1, G1); breakout continuation of one
  instrument (H3, G3); rotation of the group against BTC (H2); a lead from ETH to the other alt coins (G2); all six
  stand; H2 and H3 are not one mechanism.
- R2 (Q4, Q5, Q3): the hedged H1 and H3's values (k 3, L 168) accepted (changed after counts of the signal's own sides
  and made-up results, after no return); the event size 0.05 is a constant, not a parameter.
- R3 (Q2): H1 and H3 may fire on the same coin and hour with opposite sides: admissible; noted for S7.
- R4 (Q9): the check for a __pycache__ folder under omr/ and tests/ is the coordinator's before the freeze.
- R5: THE JOINT LIST is H1, H2, H3, G1, G2, G3 in that order; the second assistant's file is ruled readable and coded
  word for word (section 5.4), with the coordinator's readings of its text (in-play set; at least 10 names; unknown bar
  no trigger, timer counting down; strict thresholds; weights every row by its formulas; windows including the hour as
  written; numpy's linear quantile; corners W, H by this plan's rounding, tau and q times 0.8 and 1.2 exactly); points
  of its text that need a reading are coded literally and listed in 13.2.
- R6: counts for G1, G2, G3, their controls and corners from their own signals (section 3.4).
- R7: pre-check B re-run over every cut the truncation tests of ALL books of the joint list can use, and A as before
  (section 14.7).
- R8: tests on made-up worlds extended to G1, G2, G3 (planted worlds, twenty null worlds, a leak, a misaligned copy,
  determinism, the order and the cap with six filed); the whole file run once at the end (section 14.7).
- R9: this version 2 with section 12 empty.

### 13.1 The questions of version 1, as written (answered in 13.0)

1. H2 and H3 both follow a move (section 5). PROPOSED: two mechanisms (style rotation of the alt complex against BTC
   over days; stop orders and information behind one coin's heavy-volume break). If you count them as one, and the
   second assistant files a follower too, strike H3 first (my lowest estimate).
2. H1 and H3 can fire on the same coin and hour with opposite sides. PROPOSED: admissible (neither is the mirror of the
   other; their triggers differ); noted for S7.
3. The event size 0.05 (0.5 / the kernel's minimum cross-section of 10) is a sizing constant, not one of the three
   parameters, and has no corner. PROPOSED: accept. It changes a Sharpe only through the weight rule's scaling of
   crowded hours (gross above 1), which by the counts is rare (average gross 0.1 to 0.25).
4. H1's hedge (beta times the other alts) was restored after a count of trigger sides showed residual pumps
   outnumbering dumps about four to one (section 14.3); without it H1 would sit about 70 percent net short the alts
   (S1 would still hold at gross 0.1, but the book would be a bet on the alts' direction). The count is of the sign
   of the trigger only, no return. PROPOSED: accept the hedged form as registered; the cost drag roughly doubles.
5. H3's values were changed from (k 2.0, L 72) to (k 3.0, L 168) after a made-up world showed the first values firing
   on most large hours (made-up data only), before any count on real rows (section 14.3). PROPOSED: accept.
6. H1's and H3's late copies, corners and controls are event books like their hypotheses; the late copy of an event
   book is masked name by name (in play at t). PROPOSED: accept.
7. KP-040 rule 3 bounds "a position held from 1 hour to 20 days". H1 and H3 hold an event 24 hours; a coin's events can
   chain (a new trigger replaces and extends); H2's book can be re-formed by triggers on consecutive hours. As ruled in
   generation 11 (R3): the bound applies to one decision's hold. PROPOSED: accept.
8. The truncation test of C-H3 (about 30,000 trigger rows a year) is slow only in its row-level check (about 15 s on a
   made-up world); its rebuild per cut is like the others. PROPOSED: nothing to rule; noted for the timing.
9. The gate's kernel check now recomputes the kernel's hash from its files (omr.kernel_lock.kernel_hash) and refuses
   if it differs from the lock's stored value. Any file that appears under omr/ or tests/ (a __pycache__ folder, for
   instance) changes the recomputed hash and makes the runner refuse. Every entry script of the study sets
   sys.dont_write_bytecode before importing the kernel; the structure test was run with PYTHONDONTWRITEBYTECODE set
   in its own process. PROPOSED: the coordinator runs stage 2 the same way and checks for such folders before the
   freeze.
10. The sources (section 5) are remembered; least sure: Moskowitz and Grinblatt's one-month result (H2), Zaremba and
   others' coins (H1), Osler 2005's journal and pages (H3), Avellaneda and Lee's figures (H1). PROPOSED: you check them;
   a hypothesis whose sign-giving sources are all struck is struck (H1: Avellaneda and Lee, Nagel, Campbell, Grossman
   and Wang, Lehmann; H2: Barberis and Shleifer, Lo and MacKinlay, Moskowitz and Grinblatt, Liu and Tsyvinski; H3:
   Osler 2003 and 2005, Brock, Lakonishok and LeBaron, Gervais, Kaniel and Mingelgrin, Llorente and others).
11. The six slots and the cap: with H1 to H3 filed and G1 to G3 filed, at most two hypotheses are followed in full
   (T8n). PROPOSED: as KP-040 rule 8 states.

### 13.2 Points of the second assistant's text (notes/gen012_inventions_gemini.md, by its line numbers), each coded in its most literal reading; for the coordinator

1. G1, lines 10, 13, 14 ("t >= W - 1", "t >= 2 * W - 2", "fixed at 0 for t < 2 * W - 2"): read per coin: dev needs W
   known values of rel, rms needs W known values of dev, so z is known only after 2W - 1 consecutive known hours of the
   coin's own closes (and BTC's); an unknown z is no trigger. On the grid this is never before row 2W - 2.
2. G1, line 13 ("For each active i in T, set rel_i[t] = ..."): rel is computed from the coin's own usable closes at
   every hour, so the windows look back over hours before the coin entered the arena; only a coin in play at t can
   trigger or hold (its timer is reset at every hour it is not in play, line 14). The other reading (rel defined only
   while the coin is in play, so that a coin needs 2W - 1 hours in the arena before its first trigger) is not coded.
3. G1, line 14 ("reset to 0 whenever coin i leaves active T"): coded as rem = dir = 0 at every row at which the coin is
   not in play (the arena's in-play set: a member with a usable bar and fresh funding), so an hour with an unusable bar
   also resets it.
4. G1, line 15: gross 1 whenever ANY coin holds a direction: a single coin with a direction holds 0.5 of equity and
   BTC -0.5. The book is flat with fewer than 10 alts in play or BTCUSDT not tradable (ruling 5). Its net is 0 on every
   hour, as line 10 says.
5. G1, line 13: the two means are computed from running sums from row 0 (deterministic under the truncation test);
   they equal a direct mean to about 1e-12 (T0r), so only a z within that distance of tau could differ from a direct
   computation.
6. G2, line 30: the RMS window includes e[t] itself, as written, so |z| <= sqrt(W) (12.96 at W = 168) and a spike damps
   its own z; coded literally.
7. G2, lines 27, 31, 32: "0 when inactive" coded as a reset at every row at which ETHUSDT is not in play; S_t = the
   in-play alts other than ETHUSDT; flat when N_t < 10 (ruling 5) or BTCUSDT not tradable; ETHUSDT itself holds 0.
8. C-G2, line 37 ("replacing ETHUSDT at each t with the active T coin having the minimum trailing W-hour quote_volume
   (trading remaining T peers vs BTCUSDT)"), coded: at each hour t, among the alts in play at t whose quote volume is
   known on every hour t - W + 1 .. t (the window including the hour, as its other windows), the one with the smallest
   SUM of quote volume (ties by name order); e_c(t) = its hourly log return minus BTC's; z = e_c(t) over the RMS of THAT
   coin's spread over t - W + 1 .. t; the timer runs on this series of z and does not reset when the leader changes (it
   resets only at an hour with no eligible coin); the peers of hour t are the in-play alts other than that hour's
   leader, ETHUSDT among them. Not settled by the text: a sum or a mean (the same ranking); whether the window includes
   the hour; whether the RMS is of the chosen coin's own history (coded) or of the series of the leaders' spreads;
   whether the timer resets when the leader changes (not coded); whether ETHUSDT is excluded from the control's peers
   (not coded). The leader can change from hour to hour, so the control's traded basket changes with it.
9. G3, lines 44, 47, 48: the quantile window includes rel[t], as written, so rel[t] > q_hi means that rel[t] is in the
   top 5% of a window that contains it; known only where all W values are known (none before row W - 1).
10. G3, line 49: the pair is held where both legs may be held (the arena's rule), else 0.
11. G1, G2, G3 thresholds strict (>), as written and ruled. G1's control keeps the BTC leg (line 20), so it trades the
   same structure on a USD band; G3's control keeps the pair (line 54).
12. Sources (lines 18, 35, 52), as filed: Lehmann 1990, Jegadeesh 1990, Nagel 2012 (G1); Hou 2007, Chordia and
   Swaminathan 2000 (G2; the Journal of Finance, as generation 11's check found); Brock, Lakonishok and LeBaron 1992,
   Sullivan, Timmermann and White 1999 (G3). As I remember Sullivan, Timmermann and White, they found that the best
   technical rules' significance does not survive a correction for data snooping in the later data; whether it gives
   G3 a sign is for your check.
13. Relatives: G1 and H1 both fade a coin's own stretch (against BTC over 48 hours; against the other alts in one hour):
   two of one mechanism (ruling 1). G3 is a channel breakout of ETH against BTC; generation 1's relative momentum of the
   pair ("flipped sign at a neighbouring lookback", LESSONS 10) and generation 0's donchian rule (BTC and ETH, unit core)
   are its nearest relatives in the record; their exact forms are not in what I read. G2's signal subtracts BTC's hourly
   return from ETH's (a residual at beta 1), which rule 4(a) allows ("the factor a residual is taken against").

## 14. What stages 1 and 1b ran (record)

### 14.0 Changes from version 1 (stage 1b; nothing else changed)

- g12_signals.py: G1, G2, G3 and C-G1, C-G2, C-G3 coded word for word from the second assistant's file (HYPS,
  CONTROLS, g_timer, band_z, spread_z, quantile_signal, g_signal, g_weights, build_gtimer); params_for moves tau and q
  as thresholds; context handles arena E; docstring. The books H1, H2, H3 and their controls are unchanged.
- g12_eval.py: timer_check_g (the row-level check of the second assistant's timers, written apart), called by
  hold_check; docstring.
- g12_panel.py: four made-up kinds ("ethlead", "ethtrend", "band", "ethsame"; appended, so that no earlier world
  changes); docstrings.
- g12_counts.py: G1, G2 (arena T) and G3 (arena E) counted with their controls and corners; G1's coins in a position
  and hours at full gross; a "stage" field. g12_precheck.py: the books of G1, G2 (arena T) and G3 (arena E) added to the
  cuts of check B; a "stage" field. g12_synthetic_tests.py: the checks of R8 (T0o, T0r new; G1 to G3 in T1 to T4, T7,
  T9). README.md: the second assistant's three.
- g12_run.py and g12_harness.py: unchanged (the order already held G1 to G3).
- This plan: version 2; the preamble; sections 3.3, 3.4, 5 (the joint list and 5.4), 6, 8, 10, 13 (13.0 and 13.2) and
  14 (14.0, 14.7 and 14.8); section 12 empty.

### 14.1 Written

- This plan; studies/kp040/ g12_panel.py, g12_signals.py, g12_eval.py, g12_run.py, g12_counts.py, g12_harness.py,
  g12_precheck.py, g12_synthetic_tests.py, README.md; the outputs g12_counts_stage1.json, g12_harness_stage1.json,
  g12_precheck_stage1.json and g12_synthetic_stage1.json. Copied from studies/kp039 (not imported) and changed only where
  generation 12 asks: g12_panel (the made-up worlds), g12_signals (the hypotheses, controls, the event book, the slots,
  the 480-hour clip), g12_eval (S4 after and before costs; the month-end cuts; event_check; the file list), g12_run (the
  order of six; the "<token> <64 hex>" rule; the kernel's recomputed hash; the outcome with a fault before a pass),
  g12_counts and g12_precheck (the books of this list), g12_harness (names only). Working files only under _build/kp040
  (the runner's test directories, the run outputs and four scratch scripts on made-up worlds: smoke1.py, show_counts.py,
  khash.py, the logs). Nothing else in the project was written; no git command that writes; no network.

### 14.2 Run on real DEV rows (the complete list; nothing else touched a stored row)

      .venv\Scripts\python.exe -I studies\kp040\g12_counts.py      (twice: the second after H1's hedge was restored and
                                                                  two outputs were added to H2's signal, so that the file
                                                                  records the final code; the same trigger counts, entries
                                                                  and hours held; counts and times only)
      .venv\Scripts\python.exe -I studies\kp040\g12_harness.py     (twice: the second at the end of stage 1, so that its
                                                                  file records the final code; differences and counts
                                                                  only, the same each time)
      .venv\Scripts\python.exe -I studies\kp040\g12_precheck.py    (twice, for the same reason; the first ran with H1
                                                                  unhedged and cut arena T at 1628 rows, the second, on
                                                                  the final code, at 1626 (H1's late copy, masked name by
                                                                  name, can hold a hedge leg alone, which moves two of its
                                                                  entries); both passed with 0 cells differing;
                                                                  differences and counts only)
      .venv\Scripts\python.exe -I _build\kp040\show_counts.py      (prints fields of g12_counts_stage1.json; reads no row)
      .venv\Scripts\python.exe -I _build\kp040\khash.py            (the kernel's recomputed hash against the lock; reads
                                                                  no row)
  g12_run.py was NOT run on real rows: the synthetic tests call its entry point once with the real plan (T0m), and it
  refuses at the gate (section 12 empty) before any row is read, with the data source disabled in that test. No score
  of any rule on real rows (no Sharpe, return, average response, correlation) was computed for viewing, printed, saved
  or reported; the harness's and the pre-checks' fixed patterns are not rules of the study and only their differences
  are kept; the counts build the books' weights from each rule's own signal at its own hour and report trigger rows,
  entries, hours held and gross, nothing that depends on a return after a decision.

### 14.3 Changes made after made-up results or a count (no return of the real data was ever computed)

- H3's values, from (k 2.0, L 72) to (k 3.0, L 168), after the first smoke test on made-up worlds showed the first
  values firing on most large hours (8,314 triggers in a world with nothing planted; costs took about 7 in Sharpe
  units); chosen by cost arithmetic, before any count on real rows.
- H1 and C-H1 were briefly given no hedge leg (to halve their costs; a day trader buys the dumped coin outright), and
  the hedge was restored after the first count on real rows showed the triggers' sides: about four short (pump) events
  for every long (dump) event, so an unhedged H1 would sit about 70 percent net short the alts. A count of the sign of
  the trigger only (question 4).
- The made-up "breakout" world: its news drift raised from 0.8 to 1.6 of the jump (H3 read -0.57 after costs on the
  first version, 4.0 on the second, made-up seed 5); then, after T1's first run showed H3's control within 0.66 of H3
  before costs, the volume of a jump that is not news was made ordinary (in the first version every large move traded
  a large volume, so heavy volume could not mark news in any world). T4's misaligned copy of H2 was shifted by its 72
  hours (a one-row shift of a 72-hour hold moved it from -0.54 to 0.57 only). Made-up data only; said plainly.

### 14.4 The engine check and the pre-checks (g12_harness_stage1.json, g12_precheck_stage1.json)

- Engine check: PASS. Six comparisons over 21888 rows each: 131328 rows and 16195 rebalance events compared; largest
  absolute difference of the per-row net returns and of the pre-trade returns 1.1e-15; rebalance events and
  liquidation flags identical in all six; the study's arena-T in-play mask equals the kernel's inplay_matrix. 18 s.
- Pre-checks: PASS. A1: the kernel's own in-play matrix of unit top30 (omr.upipeline.load_udata("dev_end"),
  Blocked(..., "top30").inplay()) against the study's masks: 1,643,400 cells of the in-play matrix and as many of the
  alts, and 18,985 of BTCUSDT's column on the unit's rows: 0 differ. A2: the kernel's own runs of the six fixed
  patterns (Blocked.run in T, the unit-core Market in E) against the study's engine call: largest difference 0.0 on
  131,328 rows, 16,195 rebalance events identical. B: the masks rebuilt at every cut the registered truncation tests of
  the fifteen books of the order can use (arena T: 1626 distinct cuts = 60 monthly first and last rows, 30 more
  month-end 22:00 rows, 300 random rows, and the union of the books' entries; arena E: 389 registered cuts): 0 cells
  differ. 642 s (check B in arena T 592 s). The first run (1628 cuts, 652 s) gave the same.

### 14.5 The synthetic tests (g12_synthetic_stage1.json; made-up worlds only, none of these numbers is a reading)

The whole file was run ONCE, at the end of stage 1 (single groups were run while the code was written: T0, T6 and T8;
T0, T1 and T4 twice; T2 once; their failures and changes are in 14.3 and below).
- T0 (17 checks), all pass: the loader's cut (120 later kline rows of the made-up source dropped; strict mode refuses);
  the source scan; the corners of H1, H2, H3 and their controls; H clipped to 1..480; the event book on hand-made
  arrays (a leg for H rows, a later event of the same coin replaces it, a coin that drops stays 0, a hedge name drops
  alone; ends 3, 7, 8 as computed by hand) and event_check agreeing with it and catching one changed row; the late copy;
  H1's leave-one-out basket, beta and residual RMS against a direct computation (largest difference 1.1e-16); the
  made-up arena T (span from 2020-05-01; 27 distinct top30 sets in 27 months; the coin listed late in the top30 from
  2021-01-01, after its seasoning; the delisted coin last in 2021-07-01); the runner's refusal on this plan (section 12
  empty); the traceback scrub; the slots "not filed"; H3's break on a hand-made series (a break on heavy volume fires;
  one on light volume fires only for C-H3; heavy volume without a break, or a hole in the window, does not); H2's
  factor signal and its scale against an independent computation with pandas rolling sums (largest relative difference
  1.4e-13 at 20 trigger rows).
- T1, all pass (planted worlds; S2 floor 1.611): H1 in the "idio" world (seed 11): 10.387 after costs, 12.397 before;
  C-H1 4.025 and 5.443; S4 margins 6.362 after and 6.954 before. H2 in the "style" world (seed 12): 3.355 and 3.768;
  C-H2 0.637 and 1.197; margins 2.718 and 2.571. H3 in the "breakout" world (seed 13): 5.722 and 8.468; C-H3 -0.031 and
  5.572; margins 5.753 and 2.896.
- T2, all pass (20 worlds with nothing planted, seeds 201 to 220): H1 mean before costs -0.129 (sd 0.682), after
  -3.742 (from -4.946 to -2.626), S2 in 0 of 20; H2 0.015 (sd 0.607), after -0.699 (from -2.378 to 0.206), 0 of 20; H3
  -0.011 (sd 0.531), after -4.082 (from -5.055 to -3.272), 0 of 20.
- T3, all pass (seed 31; 20 random cuts in this process): the truncation test and the hold check pass for H1 (267
  cuts: 90 monthly and month-end, 20 random, 159 entries; 77 s), H1's late copy (262), C-H1 (260), H2 (145), C-H2's 0.8
  corner (176), H3 (369; 112 s), H3's 1.2 corner (349); the planted leaks are caught on the first 60 cuts: every close
  read one row ahead for H1 (27 of 60 cuts differ), H2 (11 of 60), H3 (35 of 60); H1 with the in-play mask a month
  early (44 of 60).
- T4, both pass (seed 41, nothing planted): H3's misaligned copy (one row early) 6.365 against the aligned -3.235; H2's
  (72 rows early) 6.064 against -0.653; H1's misaligned copy -16.68 against the aligned -4.291 (a book that takes the
  other side of the hour's move loses when it holds that hour).
- T6 (13 checks), all pass: floors; parts and their joining; S0 to S6 at their boundaries, S4 failing at 0.999 after
  costs and at 0.999 before costs; the kernel's and the strict counts of direction changes; the 60 month-end 22:00 and
  23:00 rows among the cuts.
- T7 passes: two runs of the runner on one made-up world (seed 71; the first 12 cuts only, in this process) give
  identical logs of 6 rows (H1, H2, H3 ok; G1, G2, G3 not_filed), time fields aside.
- T8 (16 checks), all pass: every refusal of the gate (a wrong plan hash; a section 12 with only hash lines; 199
  characters refused and 200 passed; eight lines "note_k <64 hex>" not counted toward the 200; a kernel line that is not
  the lock's; a lock value that the kernel's files do not reproduce; a changed file; a decoy line; a broken chain); the
  follow-ups in descending order of Sharpe, each stopping at its first failed item; S4 ending a hypothesis whose control
  is 1.1 below after costs but 0.8 below before; twice the costs ending a hypothesis before its corners; six hypotheses
  through the first bar: two followed in full, 14 evaluations, the 15th refused, UNRESOLVED_BUDGET (PASS where one
  cleared); the four outcomes, with UNRESOLVED_FAULT where a fault stands beside a hypothesis that clears S0 to S6;
  out of order and a repeat refused.
- T9 passes: the whole order end to end through the runner on the made-up "idio" world (seed 3) with the truncation
  test in its registered form (300 random cuts): H1 11.067 (544 cuts, 153 s), H2 -1.671 (427 cuts, 85 s), H3 -8.383
  (626 cuts, 181 s), G1, G2, G3 not_filed; then H1's follow-ups: C-H1 4.530 (535 cuts), H1's late copy -3.780 (541),
  its 0.8 corner 11.804 (585), its 1.2 corner 9.681 (509); 7 evaluations, every row the one the order names, the chain
  verified, outcome PASS (H1, on that made-up world); 1048 s.
- In all: 67 of 67 checks pass, 1692 s for the whole file.

### 14.6 Timing

- On made-up worlds (35 names; truncation test in its registered form, 300 random cuts; T9): 1048 s for 7
  evaluations; an H1 evaluation 147 to 171 s (509 to 585 cuts), H2 85 s (427 cuts), H3 181 s (626 cuts): about 0.2 to
  0.3 s a cut.
- On the real store the price-free parts of a rebuild took 0.36 s a cut (the pre-checks: 1626 cuts in 592 s), and a
  whole build of a book 0.6 to 1.5 s (the counts), so a cut of a real evaluation should take about 0.6 to 1.0 s. With
  about 570 cuts for H1 (90 monthly and month-end rows, 300 random rows, about 186 entries), 440 for H2 (46 entries),
  540 for H3 (153 entries) and 430 for C-H3 (43 entries; its row-level check of about 30,000 events adds a minute or
  two), an evaluation should take about 5 to 10 minutes. Stage 1b, with six hypotheses: G1 about 430 cuts (37 entries)
  at about 1 s a cut (its build 1.1 s on the whole store), about 7 minutes; G2 about 550 cuts (161 entries), about 5 to
  6 minutes; G3 in arena E about 455 cuts at about 0.1 s, about a minute. The six first readings about 35 to 45
  minutes; the worst case of 14 evaluations (six first readings and two hypotheses followed in full) about 1.5 to 2.5
  hours.
  A coordinator who runs stage 2 in the background with a watch, as in generation 11, should allow for that.

### 14.7 Stage 1b: what ran and what it gave

- Read in stage 1b, by the coordinator's ruling 5: notes/gen012_inventions_gemini.md (that file only; its sha256
  checked equal to the ruled d53c60a7...1ca1655 before it was opened).
- On real DEV rows, the complete list (counts, differences and counts only; no score):
      .venv\Scripts\python.exe -I studies\kp040\g12_counts.py      (once: G1, G2, G3, their controls and corners added;
                                                                  every earlier count unchanged; section 3.4)
      .venv\Scripts\python.exe -I studies\kp040\g12_precheck.py    (once: check B over the books of the whole joint list)
      .venv\Scripts\python.exe -I studies\kp040\g12_harness.py     (once, at the end, so that its file records the final
                                                                  code; unchanged code, the same differences)
      .venv\Scripts\python.exe -I _build\kp040\show_counts2.py     (prints fields of g12_counts_stage1.json; reads no row)
- The pre-checks: PASS. A1 and A2 as before (1,643,400 cells, 0 differ; largest difference 0.0 on 131,328 rows, 16,195
  events identical). B over every cut the registered truncation tests of the thirty books of the joint list can use
  (the six hypotheses, their controls, late copies and corners): arena T 2288 distinct cuts (the 390 registered rows
  and the union of the entries of the twenty arena-T books), arena E 678 (the 390 registered rows and the entries of
  G3's five books): 0 cells differ. 899 s (check B in arena T 850 s).
- The synthetic tests (made-up worlds only; none of these numbers is a reading): the whole file was run ONCE at the end
  of stage 1b: 84 of 84 checks pass, 1642 s. Single groups were run while the code was written (T0, T1, T4, T8; T4
  again; T2), and three made-up worlds were changed after made-up results, said plainly: "ethlead" (the coins first
  followed 0.6 of ETH's own move: G2 read 1.698 against the floor 1.611 at a first seed; then 1.0); "ethtrend" (G3's
  control read as well as G3 at a first seed, because ETH's USD price carried the same trend: ETH's beta to BTC set to
  1 and BTC made 2.5 times as large, so that ETH's own price is mostly BTC's; the drift tried at 0.4 and kept at 0.6);
  T4's world for G2 ("ethsame", added after G2's misaligned copy read 1.211 in the world with nothing planted, where
  the coins do not move with ETH's own move in its hour). H1 to H3's checks read as in stage 1 (section 14.5).
  - T0o, T0r pass: the second assistant's books filed (arenas T, T, E) with their corners (G1 W 38 / 58, tau 1.6 / 2.4,
    H 19 / 29; G2 W 134 / 202, tau 2.4 / 3.6, H 19 / 29; G3 W 192 / 288, q 0.04 / 0.06, H 58 / 86); its timer on a
    hand-made series (strict; a fade signs -z; an unknown z keeps counting down; a coin leaving the arena resets its
    timer), the 48-hour band z, the spread z and the quantile channel equal direct computations.
  - T1 pass: G1 in the "band" world (seed 14): 9.263 after costs, 14.983 before; C-G1 4.304 and 9.384; S4 margins 4.959
    and 5.599. G2 in the "ethlead" world (seed 15): 4.634 and 5.433; C-G2 -0.178 and 1.115; margins 4.812 and 4.318. G3
    in the "ethtrend" world (seed 16): 4.054 and 4.347 (floor 1.500); C-G3 2.960 and 3.288; margins 1.094 and 1.059 (the
    narrowest of the six; at two other seeds tried while the world was made, 4.11 and 1.31).
  - T2 pass (20 worlds with nothing planted): G1 mean before costs -0.133 (sd 0.769), after -7.163 (from -9.316 to
    -5.648), S2 in 0 of 20; G2 -0.034 (sd 0.877), after -2.208 (from -3.852 to -0.661), 0 of 20; G3 -0.114 (sd 0.727),
    after -0.391 (from -1.746 to 0.785), 0 of 20.
  - T3 pass (seed 31; 20 random cuts): the truncation test and the timer check pass for G1 (121 cuts: 90 monthly and
    month-end, 20 random, 12 entries), its late copy (122), G2 (247), C-G2 (243), G3 (177), its late copy (178), C-G3's
    0.8 corner (191); the planted leaks are caught on the first 60 cuts: every close read one row ahead for G1 (15 of 60
    cuts differ), G2 (24 of 60), G3 (23 of 60).
  - T4 pass: G3's misaligned copy (one row early) 2.019 against the aligned 1.213 (floor 1.500), in the world with
    nothing planted; G2's 4.512 against -0.310 in the "ethsame" world; G1's misaligned copy -20.189 against the aligned
    -6.066 (a book that takes the other side of a move loses when it holds the hour of the move).
  - T7 passes: two runs of the runner, six rows each (H1, H2, H3, G1, G2, G3, all ok), identical.
  - T8 passes as in stage 1 (the order and the cap with six filed: two followed in full, 14 evaluations, the 15th
    refused).
  - T9 passes: end to end through the runner on the made-up "ethtrend" world (seed 3) with the registered 300 random
    cuts: H1 -3.829 (522 cuts, 152 s), H2 -1.313 (428, 84 s), H3 -2.768 (604, 173 s), G1 -6.288 (404, 102 s), G2 -1.713
    (531, 104 s), G3 3.446 (439, 34 s; through the first bar), then G3's control C-G3 3.107 (443, 34 s): S4 fails, so
    the order is complete; 7 evaluations, every row the one the order names, the chain verified, outcome CLOSED; 683 s.
- Timing with six hypotheses (made-up worlds, registered form): arena-T evaluations 84 to 173 s, arena-E evaluations 34
  s. On real rows: section 14.6.

### 14.8 The final state of stages 1 and 1b

- The counts, the engine check, the pre-checks and the synthetic tests were each run last (stage 1b) on the files as
  they now stand, and record their hashes. No study file was changed after them.
- No file under studies/kp040 or this plan holds a non-ASCII byte, a CR, an absolute path or the text of a user's home
  folder (ascii_check.py and a search for "Users" followed by a slash). No run log or summary exists under
  studies/kp040. tests/test_structure.py was run once in each stage, with PYTHONDONTWRITEBYTECODE set in its process so
  that no bytecode folder appears under tests/ (which would change the kernel's recomputed hash, question 9).
