# Generation 12 - PLAN version 1 (written before any reading) (round 1: the invention round for the alt coins, KP-040), 2026-12-07

Version 1, stage 1, by the project's researcher. Written before any reading: no score of any rule on real rows has been
computed for viewing, printed, saved or reported. What ran on real DEV rows in stage 1 is listed in section 14.2:
counts (the arenas' days and names, missing bars, and how often each rule's trigger fires, from each rule's own signal
at its own hour), the engine check and the pre-checks, which print differences and counts only. Section 12 is empty
for the coordinator. The second assistant's slots G1, G2 and G3 are empty ("not filed") until the coordinator supplies
its rules (stage 1b). Its file has not been opened.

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

### 3.3 Arena E (for the second assistant's slots only)

- ETHUSDT with a BTCUSDT leg; both legs tradable at the decision and on every held row. Span: all of DEV, 912 days;
  FLOOR 1.500; parts 2020 (366), 2021 (365), 2022 (181). The code of arena E (masks, engine at 7.5 bps, the late copy
  joint) is generation 11's and is kept for the slots.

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
  alts is below that line.) No trigger falls silent in any yearly part, at the defaults or the corners. H1's events take the short side about four times as often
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

THE LIST OF THIS SIDE: H1, H2, H3, in that order; then the second assistant's G1, G2, G3. Three different mechanisms:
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

### 5.4 G1, G2, G3: the second assistant's slots

- Empty. g12_signals raises NotFiled for G1, G2, G3 and their controls C-G1, C-G2, C-G3; the runner logs such a slot
  "not_filed" (it does not count). The coordinator supplies the second assistant's file and orders its rules coded word
  for word (stage 1b), as in generations 9 to 11; arena E's code is kept for them.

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
  12.5 bps.
- THE LATE COPY (S5): W_late[t] = W[t - 720] where the name may be held at t (in play; BTCUSDT tradable), else 0.
- THE CORNERS (S6): every horizon and threshold times 0.8 and times 1.2: k times f rounded to 10 decimals; H times f
  rounded half up and clipped to 1..480; W and L times f rounded half up. H1: (k 4.0, H 19, W 576) and (6.0, 29, 864);
  H2: (k 1.6, H 58, W 576) and (2.4, 86, 864); H3: (k 2.4, L 134, H 19) and (3.6, 202, 29). The same weights at twice
  the costs are read from the hypothesis's own row.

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
  size over 24 hours, another jump reverses by half over 12 hours: H3's). Checks T0 to T8 as the file's docstring lists
  them. Results: section 14.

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

- First readings, each once: H1, H2, H3, G1, G2, G3 (a slot not filed is logged "not_filed" and not counted).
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

(written by the coordinator before stage 2)

## 13. Questions to the coordinator, with proposals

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

## 14. What stage 1 ran (record)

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
  two), an evaluation should take about 5 to 10 minutes; the three first readings of this side about 20 to 30 minutes
  (the slots G1 to G3 depend on the second assistant's rules); the worst case of 14 evaluations about 1.5 to 2.5 hours.
  A coordinator who runs stage 2 in the background with a watch, as in generation 11, should allow for that.

### 14.7 The final state of stage 1

- The counts, the engine check, the pre-checks and the synthetic tests were each run last on the files as they now
  stand, and record their hashes. No gated file was changed after them.
- No file under studies/kp040 or this plan holds a non-ASCII byte, a CR, an absolute path or the text of a user's home
  folder (ascii_check.py and a search for "Users" followed by a slash). No run log or summary exists under
  studies/kp040. tests/test_structure.py was run once, with PYTHONDONTWRITEBYTECODE set in its process so that no
  bytecode folder appears under tests/ (which would change the kernel's recomputed hash, question 9).
