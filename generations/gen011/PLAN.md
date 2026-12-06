# Generation 11 - PLAN version 2 (stage 1b: the coordinator's rulings; the second assistant's two hypotheses coded; written before any reading) (round 1: the premise study of the human's idea that BTC's move is the signal for trading the alt coins, at horizons under a week, KP-039), 2026-12-06

Version 2, stage 1b: the coordinator's rulings on version 1 (committed in 962dde9) are written into section 13, one
line each, and the second assistant's two hypotheses are coded word for word as G1 and G2 (section 5.4); the changes
from version 1 are listed in section 14.0. Written before any reading: no score of any rule on real rows has been
computed for viewing, printed, saved or reported. The only things run on real DEV rows in stages 1 and 1b are counts
(section 3.4: the arenas' days and names, missing or repeated bars, and how often each rule's trigger fires, from
BTCUSDT's own bars only) and the engine check, which prints differences and counts only (section 7.4). Section 12 is
empty for the coordinator.

## 1. Purpose and order

- What: a premise study on DEV only of the human's idea "since btc affects alt coins, we are gonna trade alt coins",
  where the record is empty: what the alt coins do in the HOURS after BTC moves. At most five rules frozen in advance
  (H1 to H3 mine; G1 and G2 the second assistant's, blind to mine), each an EVENT book whose trigger and, where it has
  one, direction come from BTC's own past hourly bars, holding positions in other coins for 24 hours (1 to 72 allowed),
  in arena T (the kernel's top30 other than BTCUSDT; 12.5 bps per side on every leg) or arena E (ETHUSDT, with a
  BTCUSDT leg; 7.5 bps per side); scored on DEV after costs against the screen S0 to S6 (section 9); at most 14
  evaluations (section 10). Outside the sandbox and the ledger: the kernel's loader, activity, freshness, membership,
  weight rule, engine and statistics are called from outside (sections 3 and 7); the books' signals are the study's
  own code (section 4), because an event hold with a basket fixed at the decision is not a program of the kernel's
  units as they stand (section 13, question 15).
- By whose decision: the human's words of about 20:35 on 2026-12-06; KERNEL_PROPOSALS.md, entry KP-039, whose rules 1
  to 8 bind this plan word for word. This plan gives the exact formulas inside those rules and changes none of them;
  where a formula of the brief or of KP-039 is ambiguous it is kept as written and put to the coordinator (section 13).
  Generation 11, round 1. This is STAGE 1 (plan, my hypotheses, code, counts, the engine check, tests on made-up
  worlds). STAGE 2 (the readings, once, run by the coordinator) is ordered after section 12 is written and the plan,
  the gated files and the kernel line are frozen.
- What a pass would mean (rule 7): one or more hypotheses clear S0 to S6; the best by DEV Sharpe is put to the human
  for ONE counted trial on the held-back years, its price told first (M to 7; the live bar to about 1.76 observed;
  whether it can be written as a program of its unit or needs a change of the kernel). It would NOT be a rule to
  trade or evidence about VAL.
- What a fail would mean: no hypothesis clears S0 to S6, and the idea is CLOSED: BTC's move as the signal for trading
  the alt coins, at horizons under a week as at a week. A due row without a reading (a fault or a void) closes
  nothing (UNRESOLVED_FAULT), and neither does a cap reached with a follow-up due (UNRESOLVED_BUDGET).
- My expectation, recorded before any reading: no hypothesis clears S0 to S6. Alt contracts on the same exchange
  reprice to BTC within the hour, so most of the response is in the shock hour itself and cannot be traded at the
  next open; the weekly forms of the idea failed about fifteen times; the cost of a round trip (25 bps in T, 15 in E)
  is large against any delay that survives an hour. The coordinator's estimate: about 1 in 20 that a rule clears the
  screen on DEV, under 1 in 100 that it then passes a counted trial.

## 2. What is read, and what is never read

- DEV only: hourly bars with open times up to 2022-06-30 23:00 UTC (the store's first bar is 2019-09-08; bars before
  2020-01-01 are warm-up, membership and scale input only); funding settlements whose visible_from bar is at or
  before 2022-06-30 23:00; mark bars to the same hour (the engine's liquidation flag only).
- Through the kernel's own loader only: omr.datasets.load_raw(dataset, symbol, upto="dev_end", cache=False), which
  hashes each stored file against the manifest and slices it at the DEV ceiling; then the study's own cut
  (g11_panel.load_table, copied from studies/kp036/g9_panel.py) drops any row after 2022-06-30 23:00 BEFORE anything
  else touches the frame and, in strict mode (always, on real rows), raises if one arrived. data/symbols.json only
  through omr.universe.load_symbols. Nothing is fetched; no network request of any kind.
- Fields the books read: the hourly close (returns), and through the kernel's functions trades, is_gap and
  quote_volume (activity and the top30 ranking), the funding settlement hours and intervals (freshness), open, close,
  high, low, funding rate and the mark bars (the engine). No book of mine reads volume, taker-buy volume, number of
  trades, funding or index as a signal. The store also keeps volume, quote volume, taker-buy volume and trades of the
  panel names so that a slot G1 or G2 could read them (section 5.4).
- Never read: anything dated after 2022-06-30 23:00; ledger/returns/, ledger/trials/; notes/gen011_hypotheses_gemini.md
  (the two lists are blind to each other; not opened in stage 1). No study file names a ceiling other than "dev_end"
  (a test scans the source, T0f). omr.sandbox and omr.evaluate are never imported or run.

## 3. The data, the arenas and their days (studies/kp039/g11_panel.py)

### 3.1 Common rules

- The grid: hourly from 2019-09-01 00:00 (before the store's first bar) to 2022-06-30 23:00 UTC. A row's decision is
  taken at its close and executed at the next open: the engine executes at row j the weight of row j - 1 (the
  kernel's Blocked.run).
- USABLE BAR (the kernel's S3, omr.universe.activity_of / usable_of): active (present, not a gap row, trades > 0), or
  present with zero trades while the run of non-active bars ending there is at most 24. FRESH FUNDING (the kernel's
  R2, omr.universe.funding_fresh): the latest settlement visible at the row is at most 2 x min(its interval, 8) hours
  old. TRADABLE = usable and fresh. A held position whose bar stops being usable is closed by the kernel's engine at
  the frozen last close with the normal cost.
- The close of a name is read only where its bar is usable (NaN elsewhere); an hourly log return r(t) =
  ln(close(t) / close(t - 1)) is known only where both bars are usable.

### 3.2 Arena T

- The kernel's own membership, computed by omr.universe.membership over the activity of every crypto perpetual with
  bars from 2019-12-31 00:00 (UNIVERSE_START) to the store's end (exactly the kernel's base run on DEV), ranked by the
  median daily quote volume over the 90 days before each month; top30 = ranks 1 to 30, a unit only with at least 10
  eligible names; the month in force at row t is the month containing t + 1 hour.
- IN PLAY at row t (the kernel's inplay_matrix): a top30 member for the month in force, usable bar, fresh funding.
  The ALTS at row t: the names in play other than BTCUSDT (ETHUSDT among them). A BTCUSDT leg (none of my books has
  one) may be held where BTCUSDT is tradable.
- ARENA T's SPAN: from 00:00 of the first day of the first month at which the top30 unit exists, to 2022-06-30 23:00:
  2020-05-01 00:00 to 2022-06-30 23:00, 791 days (count, 3.4). FLOOR 1.5 x sqrt(912 / 791) = 1.611 (three decimals).
  CALENDAR-YEAR PARTS (rule 6): 2020 (245 days), 2021 (365), 2022 (181); none under 120 days, so none is joined.
- The runner checks on real rows that the span it computes starts at 2020-05-01 00:00 (g11_run.T_SPAN_START_REAL);
  otherwise the evaluation is a fault.

### 3.3 Arena E

- ETHUSDT with a BTCUSDT leg; both legs tradable (usable and fresh) at the decision and on every held row.
- ARENA E's SPAN: all of DEV, 2020-01-01 00:00 to 2022-06-30 23:00, 912 days. FLOOR 1.5 x sqrt(912 / 912) = 1.500.
  PARTS: 2020 (366 days), 2021 (365), 2022 (181).

### 3.4 The counts (studies/kp039/g11_counts.py -> g11_counts_stage1.json)

Counts and times only; the only return computed is BTCUSDT's own hourly series for its triggers (rule 8 allows a
count of BTC's own moves beyond a threshold); no return of any other coin and no return of any book.

- Store, arena T: 152 crypto perpetuals with an active bar on DEV; 75 panel names (every name ever in top30 on DEV,
  BTCUSDT and ETHUSDT among them); rows after the cut that reached the loader: 0 (klines, funding, mark).
- Arena T: top30 unit in 27 months (2020-05 to the month after DEV's last row); span 2020-05-01 to 2022-06-30, 791
  days; alts in play per hour over the span: minimum 10, median 28, maximum 29, no hour under 10; by month the minimum
  and median are in the file.
- Arena E: both legs tradable on all 21888 DEV hours.
- Bars: BTCUSDT and ETHUSDT: 21888 DEV rows each, 0 repeated hours, 0 missing hours inside the stored span, 0 gap rows,
  0 unusable hours; funding every 8 hours (BTCUSDT 3074 settlements stored to DEV end, ETHUSDT 2840), none repeated.
  The 75 panel names together: 0 repeated hours, 0 missing hours inside their stored spans, 0 gap rows on DEV, 3549
  unusable hours on DEV after their first active bars (outages, delisting padding), 0 repeated settlements.
- Triggers, from BTCUSDT's closes only (k = 4.0, W = 720; corners k 3.2 / 4.8 with W 576 / 864 and H 19 / 29):

  | book | hours that fire (2020 / 2021 / 2022H1) | of which up / down | positions opened from flat (per year) | share of span hours in a position | longest continuous hours in a position |
  |---|---|---|---|---|---|
  | H1, H2 default (T span from 2020-05-01) | 53 / 57 / 51 | 74 / 87 | 29 / 38 / 21 | 0.140 | 103 |
  | H1, H2 corner 0.8 | 98 / 123 / 97 | 152 / 166 | 51 / 65 / 40 | 0.207 | 98 |
  | H1, H2 corner 1.2 | 29 / 27 / 19 | 29 / 46 | 17 / 21 / 11 | 0.087 | 69 |
  | H3 default (E, all DEV) | 85 / 57 / 51 | 87 / 106 | 45 / 38 / 21 | 0.143 | 103 |
  | H3 corner 0.8 | 151 / 123 / 97 | 181 / 190 | 75 / 65 / 40 | 0.207 | 98 |
  | H3 corner 1.2 | 52 / 27 / 19 | 38 / 60 | 30 / 21 / 11 | 0.095 | 69 |

  So each default trades about 30 to 45 times a year from flat, and holds something about 14% of the hours.
- Stage 1b, the second assistant's G1 and G2 under their timer, from BTCUSDT's own bars only (G1 its closes, G2 its
  taker-buy volume and volume), the masks only for the legs (E) or the cross-section of at least 10 (T):

  | book | trigger rows (2020 / 2021 / 2022H1) | of which up / down | positions opened from flat (per year) | share of span hours in a position | longest continuous hours in a position |
  |---|---|---|---|---|---|
  | G1 default (E; K 6, tau 0.020, H 24) | 1213 / 2294 / 876 | 2268 / 2115 | 87 / 65 / 39 | 0.752 | 1152 |
  | G1 corner 0.8 (K 5, tau 0.016, H 19) | 1500 / 2700 / 1037 | 2714 / 2523 | 110 / 76 / 55 | 0.778 | 1136 |
  | G1 corner 1.2 (K 7, tau 0.024, H 29) | 993 / 1986 / 727 | 1891 / 1815 | 71 / 68 / 42 | 0.719 | 897 |
  | G2 default (T span; K 6, tau 0.15, H 24) | 78 / 0 / 0 | 44 / 34 | 20 / 0 / 0 | 0.040 | 96 |
  | G2 corner 0.8 (K 5, tau 0.12, H 19) | 412 / 6 / 4 | 197 / 225 | 61 / 5 / 4 | 0.127 | 189 |
  | G2 corner 1.2 (K 7, tau 0.18, H 29) | 9 / 0 / 0 | 5 / 4 | 6 / 0 / 0 | 0.011 | 56 |

  G1 is in a position three hours in four and flips with the sign of the latest 6-hour move beyond 2%; G2's default
  fires only in 2020 (none of BTC's 6-hour imbalances reaches 0.15 in 2021 or 2022H1), so it holds nothing in two of
  arena T's three calendar-year parts (section 13.2, point 10). The hypotheses stay as filed.
- Time of the price-free parts of a rebuild on the real store (cut, the kernel's membership, the masks of 75 names):
  0.22 to 0.63 s per cut over four runs, growing with the cut's date (sections 8.2 and 14.6).

## 4. The common construction of the books (studies/kp039/g11_signals.py)

- THE DRIVER x(t): BTCUSDT's hourly log return (my hypotheses); the controls replace it (section 6).
- THE SCALE s(t) = sqrt((1 / W) x sum of x(u)^2 over u = t - W .. t - 1), known only when every x in that window is
  known; computed from running sums that start at the grid's first row, so the value at t depends on rows up to t - 1
  only.
- THE TRIGGER at the close of hour t: x(t) known, s(t) known and positive, and |x(t)| >= k x s(t). Every trigger row is
  a DECISION row; side(t) = sign(x(t)).
- THE HOLD: the target of decision row d stands on rows d .. min(d + H, the next decision row) - 1 of the weight
  series (so it is held from the open of d + 1 for H hours unless a later trigger replaces it first; the engine
  executes each row's weight one row later). A later trigger always replaces the earlier target (its basket and its
  sign). A name is set to 0 from the first row of the span at which it may not be held (arena T: not in play; arena E:
  not tradable) and stays 0 until the next decision; in arena E the pair goes flat as a whole when either leg drops.
  A decision whose target is flat (cross-section too small, a leg not tradable) also replaces the earlier target.
- MINIMUM CROSS-SECTION: 10 names (the kernel's UNIVERSE_MIN_CS) for every book in arena T; below it the decision's
  target is flat. (By the count, arena T never has fewer than 10 alts in play inside its span.)
- THE KERNEL'S WEIGHT RULE (omr.upipeline.uweights: unknown -> 0, clip to [-1, 1], scale down to gross 1 with a
  sequential sum) is applied to every target at its decision and again before the engine (a no-op on these books).
- Gross at most 1 always; every book is either symmetric in BTC's sign (H1) or dollar neutral at the decision (H2,
  H3), so its average net stays near zero (section 5, point 2 of each).
- Rounding wherever "round" is written: half up (floor(v + 0.5)).

## 5. The hypotheses

THE JOINT LIST (the coordinator's ruling, stage 1b): H1, H2, H3, G1, G2, in that order. H1 (T), H2 (T), H3 (E) are
mine, written before any reading, different in kind (H1 time series: the
alts' direction after a BTC shock; H2 cross section: the dispersion of the alts' responses, direction free; H3
relative: the follower against the leader), none the mirror of another (H1's mirror would be a directional reversal of
the alts after BTC shocks, H2's a continuation of the shock-hour residual, H3's ETH's overshoot reverting against BTC:
none is registered), none a rule already run (each point 6). G1 and G2 are the second assistant's, coded word for word (5.4).
Every source below is REMEMBERED: no text was read in this stage (no network). No sign, threshold, window or horizon
was chosen from data: all three share k = 4.0, H = 24 hours and W = 720 hours (5.0, why).

### 5.0 Shared parameters, and the bar check

- k = 4.0 (corners 3.2 and 4.8): a SHOCK, i.e. a rare hour. Chosen from arithmetic before the counts: a book that
  trades on every 3-standard-deviation hour of a fat-tailed series (a unit-variance Student t with 4 degrees of
  freedom, a usual description of hourly crypto returns, exceeds 3 on about 1.3% of hours and 4 on about 0.5%) would
  open about 100 positions a year and pay its round trip each time; at 4 the a-priori rate is about 40 a year. The
  counts that followed (3.4) show 51 to 57 trigger hours a year in whole years and about 35 openings from flat. On
  made-up worlds with no effect, version 1's first draft (k = 3 and the house's linear rank weights for H2) lost about
  4.4 in Sharpe units to costs in H2; that number is from made-up data only and is said plainly (section 14).
- H = 24 hours (corners 19 and 29): one day, the horizon of the crypto evidence on the day after an abnormal move,
  long enough to carry a delayed response and short enough to be "the hours after BTC moves".
- W = 720 hours (corners 576 and 864): thirty days, the kernel's own window for activity; a monthly norm for the size
  of an hour. W is a horizon, so the corners move it with k and H ("every horizon and threshold", rule 6).
- THE BAR CHECK (RESEARCH_PLAYBOOK 8b, 8c). Costs per round trip: 25 bps of gross in T, 15 in E. From the counts:
  about 30 to 45 openings a year plus flips and re-sorts.
  - H1: costs about 0.10 to 0.15 of equity a year; an equal-weight alt basket moves about 5% a day (REMEMBERED,
    unverified) and the book holds 14% of the hours, so its yearly volatility is about 0.3 to 0.4 and the drag about
    0.3 to 0.4 in Sharpe units (made-up worlds: 0.19 to 0.39). It needs about 1.95 to 2.0 before costs on DEV.
  - H2: a dollar-neutral book of two fifths (about 5 names a side) has a daily volatility of about 1% (residual
    moves of about 3 to 4% a day per alt, REMEMBERED) and every trigger re-sorts it, so the drag is about 2 to 3
    (made-up worlds: 1.8 to 2.0). It needs about 3.5 to 4.5 before costs: an effect of a size no source shows. It is
    registered because it is the plain cross-sectional reading of "BTC affects alts" (the laggards catch up, the
    overshooters fall back) and because its mechanism predicts the effect where it is largest, after the rare shocks.
  - H3: costs about 0.06 to 0.08 of equity a year; half the ETH/BTC spread moves about 1.5% a day (REMEMBERED), so
    the drag is about 0.6 (made-up worlds: 0.15 to 0.6). It needs about 2.1 before costs.
  - The finish line beyond the screen: a counted trial raises M to 7 and the live line to an observed Sharpe of about
    1.76 over VAL plus 60 days; a true Sharpe after costs of about 2.0 passes end to end about half the time (LESSONS
    83, upper bounds); at the default deploy scale a rule that passed everything earns about 150 to 240 USD a year on
    1,000 USD (LESSONS 84).
- Regime exposure (8c): H1 is long the alts after up shocks and short after down shocks: it gains where a shock's
  direction runs on for a day (cascades, breakouts) and loses in V-shaped turns inside the day. H2 is direction free:
  it gains where the alts' extreme responses revert and loses where the extremes run on (single-coin news, alt
  seasons). H3 is nearly market neutral: it gains where ETH's move relative to BTC continues BTC's direction.

### 5.1 H1 kp039_h1_t_follow_through (arena T)

1. Arena T.
2. The rule: at the close of every hour t at which BTC's hourly log return is at least 4 times its RMS over the 720
   hours before, hold every alt in play at t equally (1/k each), long if BTC's hour was up and short if it was down,
   from the open of t + 1 for 24 hours (a later trigger replaces the book); gross 1 when held, flat otherwise. Its
   average net over the span is about (hours long - hours short) / hours: with 14% of hours in a position and up and
   down triggers about equal (74 and 87 in the span), about 0.02 in size, inside 0.2.
3. The signal: x(t) = ln(C_BTC(t) / C_BTC(t - 1)); s(t) as section 4; trigger |x(t)| >= k s(t); side = sign(x(t)).
   Target at decision t: +side / k on each of the k alts in play at t (k >= 10, else flat). Parameters: k = 4.0
   (0.8: 3.2; 1.2: 4.8), H = 24 hours (19; 29), W = 720 hours (576; 864).
4. Mechanism: news that moves the market is priced first in BTC, the most traded and most watched contract, and
   reaches the other contracts with a delay, while a large hour also sets off late flows (stops, liquidations of
   leveraged positions, trend followers) that keep pushing in its direction for some hours. The other side: slower
   holders and quoters of the alt contracts who reprice late, where attention and arbitrage capital per contract are
   thinner than in BTC.
5. Direction and source (REMEMBERED): continuation in the direction of BTC's shock hour. Lo, A. and MacKinlay, A.C.
   (1990), "When are contrarian profits due to stock market overreaction?", Review of Financial Studies 3(2), 175-205:
   NYSE-AMEX stocks 1962-1987, weekly: large-firm portfolio returns lead small-firm portfolio returns. Chordia, T.,
   Sarkar, A. and Subrahmanyam, A. (2011), "Liquidity dynamics and cross-autocorrelations", Journal of Financial and
   Quantitative Analysis 46(3), 709-736: NYSE stocks, intraday intervals of about half an hour, a sample from the late
   1980s to the early 2000s as I remember it: large-cap returns lead small-cap returns within the day, the lead tied to
   order flow and liquidity (the sample and interval are uncertain in my memory). Gao, L., Han, Y., Li, S.Z. and Zhou,
   G. (2018), "Market intraday momentum", Journal of Financial Economics 129(2), 394-414: the S&P 500 ETF, 1993-2013,
   the first half-hour's return predicts the last half-hour's. Caporale, G.M. and Plastun, A. (2020), "Momentum effects
   in the cryptocurrency market after one-day abnormal returns", Financial Markets and Portfolio Management 34,
   251-266: daily BTC, ETH, LTC and XRP over a sample ending about 2019: after a day of abnormal return, prices tend to
   move in the same direction the next day (I am less sure of the sample's exact span and of which coins showed it
   most). None measures alt perpetuals after BTC's hourly shocks; none rests on these contracts after 2022-06-30.
   Colouring: I know DEV's large BTC hours (the March 2020 crash and its rebound, the swings of January and May 2021,
   the falls of May and June 2022) and that some cascades ran on for hours while others turned inside the day; I know
   of no measurement of this rule.
6. Nearest relatives: generation 9's tier catch-up books (weekly, the small tier against BTC and ETH by the sign of
   their week: -0.683, -0.603); gen003 state continuation (BTC's trend as the state of a weekly cross-sectional
   momentum book: 1.619, not evidence); generation 6's symmetric timing in unit core (closed; daily statistics of BTC
   and ETH's own bars, no lead). Not one of them: decided hourly and only after a BTC shock (KP-039's entry: no such
   book was ever run), it holds the alts themselves for a day and takes nothing but the sign of BTC's last hour.
7. Control C-H1 (rule 5): the same rule driven by the basket's own bars: x_b(t) = the mean of r_i(t) over the alts in
   play at t - 1 whose return at t is known (a sequential sum in name order, at least 10 names, else unknown), its RMS
   over the W hours before, the same trigger, the same book in the direction of the basket's own hour.
8. Against it: any screen item failing; in particular H1 minus C-H1 under 1.000 (the alts' own shocks say as much),
   a late copy keeping half or more (S5), or a calendar-year part at or below zero (S3). Expected: fails, at S2, near
   zero before costs.

### 5.2 H2 kp039_h2_t_shock_residual_rev (arena T)

1. Arena T.
2. The rule: at every BTC trigger (as H1), among the alts in play at t with a clean window, long the fifth whose
   shock-hour return was lowest against its beta to BTC and short the fifth whose return was highest, 0.5 / q a name
   on each side, from the open of t + 1 for 24 hours (a later trigger re-sorts); dollar neutral at the decision, so its
   net is about 0 (only drift moves it), gross 1.
3. The signal: x(t) and the trigger as H1. For each alt i in play at t whose r_i(t) and every r_i(u), u = t - W ..
   t - 1, are known: beta_i(t) = sum of r_i(u) x(u) / sum of x(u)^2 over u = t - W .. t - 1 (a regression through the
   origin on the W hours before); e_i(t) = r_i(t) - beta_i(t) x(t). With k >= 10 such names, q = floor(k / 5); the q
   names with the LOWEST e get +0.5 / q each, the q with the HIGHEST e get -0.5 / q each (a stable sort, ties by name
   order). Parameters: k = 4.0, H = 24, W = 720 (W also sets the betas' window; corners as H1).
4. Mechanism: a shock hour moves every alt by its beta to BTC plus a part its beta does not explain; where that part
   is large it is mostly forced and impatient flow (liquidations, stops, market orders into thin books), which
   liquidity providers absorb and are paid to see reversed, and where it is small the alt under-reacted and catches up;
   both predict that the residual reverses. The other side: the forced and impatient traders of the shock hour; the
   effect should be largest after the largest market moves, which is where the book trades.
5. Direction and source (REMEMBERED): reversal of the shock-hour residual. Lehmann, B. (1990), "Fads, martingales, and
   market efficiency", Quarterly Journal of Economics 105(1), 1-28: US stocks 1962-1986, weekly: portfolios that buy
   the past week's relative losers and sell its winners earn. Campbell, J.Y., Grossman, S.J. and Wang, J. (1993),
   "Trading volume and serial correlation in stock returns", Quarterly Journal of Economics 108(4), 905-939: US stock
   indices and large stocks 1962-1988, daily: price changes on high-volume days tend to reverse. Nagel, S. (2012),
   "Evaporating liquidity", Review of Financial Studies 25(7), 2005-2039: US stocks 1998-2010, daily and weekly
   reversal strategies earn most when market volatility (VIX) is high: reversal profits as the price of liquidity.
   Zaremba, A., Bilgin, M.H., Long, H., Mercik, A. and Szczygielski, J.J. (2021), "Up or down? Short-term reversal,
   momentum, and liquidity effects in cryptocurrency markets", International Review of Financial Analysis 78: daily
   cross-sectional reversal among small and illiquid coins (generation 9's check did not look it up; less sure). None
   measures alts after BTC's hourly shocks; none rests on these contracts after 2022-06-30. Colouring: I know that in
   DEV's crashes the smaller alts fell most and often rebounded hardest, which colours toward this sign; nothing
   measured.
6. Nearest relatives: gen002's residual books against BTC (weekly, unconditional: reversal -1.566, continuation
   0.945, a distance of weeks 0.381); gen004 btc_catchup (weekly, ranks 31 to 60, long the slowest followers after
   BTC's last day: -0.544); gen003 price delay (weekly: -0.255). Not one of them: the residual of ONE shock hour,
   traded only after a BTC shock and held a day; the weekly forms measured a week's residual with no trigger.
7. Control C-H2 (rule 5): the same rule driven by the basket's own bars: the trigger from x_b (as C-H1) and the
   residual to the basket, e_i(t) = r_i(t) - beta_i^b(t) x_b(t), beta_i^b over the W hours before.
8. Against it: S2 above all (its drag of about 2 to 3); S4 (the basket's own shocks do as well: BTC adds nothing);
   S3 (a year in which the extremes ran on). Expected: fails, at S2, after costs.

### 5.3 H3 kp039_h3_e_eth_catchup (arena E)

1. Arena E.
2. The rule: at every BTC trigger (as H1), ETHUSDT +0.5 and BTCUSDT -0.5 if BTC's hour was up, the reverse if it was
   down, from the open of t + 1 for 24 hours (a later trigger replaces); both legs tradable at t, the pair flat as a
   whole when either leg drops; net 0, gross 1.
3. The signal: x(t), s(t) and the trigger as H1; target ETH +0.5 x side, BTC -0.5 x side. Parameters: k = 4.0,
   H = 24, W = 720 (corners as H1).
4. Mechanism: a lead-lag between the most traded contract and the second: market-wide news reaches BTC's price first
   and ETH's with a delay, so ETH's move relative to BTC continues in BTC's direction for some hours after a shock.
   The other side: holders and quoters of ETH who reprice to BTC late; visible, if at all, after large BTC hours,
   when the news is market wide.
5. Direction and source (REMEMBERED): the follower catches up. Lo and MacKinlay (1990), above. Chordia, T. and
   Swaminathan, B. (2000), "Trading volume and cross-autocorrelations in stock returns", Journal of Finance 55(2),
   913-935: US stocks 1963-1996, daily and weekly: high-volume portfolios lead low-volume ones. Brennan, M.J.,
   Jegadeesh, N. and Swaminathan, B. (1993), "Investment analysis and the adjustment of stock prices to common
   information", Review of Financial Studies 6(4), 799-824: US stocks, daily and weekly: firms followed by many
   analysts lead firms followed by few. For crypto: Sifat, I.M., Mohamad, A. and Mohamed Shariff, M.S. (2019),
   "Lead-lag relationship between Bitcoin and Ethereum: Evidence from hourly and daily data", Research in
   International Business and Finance 50, 306-321: BTC and ETH, hourly and daily data, a sample ending about 2018: a
   measured lead-lag between the two at the hourly frequency; I do not remember with certainty which way it ran, so it
   is cited for the existence of a measurable hourly cross-relation only, not for the sign; the sign is the equity
   papers'. None rests on these contracts after 2022-06-30. Colouring: I know that ETH outran BTC over much of 2021
   and fell harder in 2022H1; the pair is net zero, and nothing about this rule was measured.
6. Nearest relatives: the core idea "relative momentum inside the pair" of generations 0 and 1 (the stronger of BTC
   and ETH long, the weaker short, on daily statistics); gen004 btc_catchup (weekly, ranks 31 to 60); generation 6
   (core, own statistics, closed). Not one of them: the direction comes only from BTC's shock hour, not from which coin
   is stronger; hourly and triggered; KP-039's entry names "ETH traded on BTC's lead in unit core" as never run.
7. Control C-H3 (rule 5): driven by ETH's own bars: the trigger and the direction from ETH's hourly log return and its
   RMS over the W hours before; the same pair in the direction of ETH's own hour.
8. Against it: S2 (its drag of about 0.6), S4 (ETH's own shock says as much), S5. Expected: fails, at S2.

### 5.4 G1 and G2: the second assistant's two hypotheses (stage 1b, coded word for word)

- The registration is its file notes/gen011_hypotheses_gemini.md (sha256
  9511b06862a20acfd075a81560ea44bbc326334a402836c0f56d9cb4f63b97e1, 8009 bytes, commit 962dde9), written blind to
  this plan and ruled readable by the coordinator in stage 1b; its eight points (rule, signal, parameters, mechanism,
  direction and sources, relatives, control, falsifier) are that file's. Coded in g11_signals.py (k_return,
  k_imbalance, basket_imbalance, timer, timer_weights, build_timer); the row-level check of the timer is
  g11_eval.timer_check (written apart: dir from the last trigger within H rows, the timer's closed form).
- THE TIMER, as its lines 13 and 29 write it: rem and dir start at 0 and stay 0 before row K (G1) or K - 1 (G2); at
  each hourly close, if |signal| > tau (strict): dir = sign(signal), rem = H; else if rem > 0: rem -= 1, and dir = 0
  when rem reaches 0. So a trigger's dir stands on H consecutive rows (the coordinator's ruling), and a later trigger
  resets the timer with its own sign. The weights are computed on EVERY row from dir and traded at the next open.
- G1 kp039_g1_e_btc_shock_spread (arena E): signal r_btc(t) = log(close_btc(t) / close_btc(t - K)); weights ETH
  +0.5 dir, BTC -0.5 dir on every row where both legs may be held (the arena's rule), else 0; K = 6, tau = 0.020,
  H = 24; corners (K 5, tau 0.016, H 19) and (K 7, tau 0.024, H 29). Control C-G1: the same rule on ETH's own closes.
  Sources as filed: Lo and MacKinlay 1990; Chordia and Swaminathan 2000; Gatev, Goetzmann and Rouwenhorst 2006.
- G2 kp039_g2_t_btc_taker_flow (arena T): signal oib_K(t) = 2 T_K / V_K - 1 when V_K > 0, else 0.0, with T_K and V_K
  the sums of BTCUSDT's hourly taker-buy volume and volume over rows t - K + 1 .. t; weights dir / N_t on the N_t alts
  in play at that row (the arena's in-play set by this plan's rule, at least 10 names, else 0: the coordinator's
  rulings); K = 6, tau = 0.15, H = 24; corners (K 5, tau 0.12, H 19) and (K 7, tau 0.18, H 29). Control C-G2: the same
  rule on the basket's equal-weighted K-hour imbalance, the mean of each in-play alt's own 2 T_K / V_K - 1. Source as
  filed: Chordia and Subrahmanyam 2004.
- The late copy, the twice-costs reading, the engine check and the truncation test are the same machinery as for H1
  to H3 (sections 6 to 8); the late copy of G1 is zeroed as a whole where a leg may not be held, that of G2 name by
  name where a name is not in play.
- The points of its text that needed a reading are listed in section 13.2 for the coordinator, each coded in its most
  literal form. The store holds the panel names' open, high, low, close, volume, quote volume, taker-buy volume,
  trades, funding and mark bars (taker-buy volume and volume were already in the stage-1 store); index bars are not
  loaded (no hypothesis reads them).

### 5.5 Considered, not registered

- A directional REVERSAL of the alts after BTC shocks (the mirror of H1; only one side of a sign can be on the list,
  and the owner's idea is the follow-through).
- A beta tilt after shocks (long the high-beta alts in BTC's direction against the low-beta): a leveraged bet on the
  market's direction, the same kind as H1.
- ETH alone in BTC's direction (arena E, directional): the same kind as H1.
- Responses of taker flow, funding or volume (closed classes: LESSONS 27, 34, generation 8; KP-017 binds funding
  books); weekly forms (8b).

## 6. The controls, the late copy and the corners

- CONTROLS (rule 5): C-H1, C-H2 (the basket's own bars) and C-H3 (ETH's own bars), as 5.1 to 5.3, point 7; same k,
  H, W; C-G1 (ETH's own closes) and C-G2 (the basket's mean of each alt's own K-hour imbalance) as 5.4; each read over
  its hypothesis's span at its hypothesis's cost (the arena's own rate: ruling 5). The basket exists only inside arena T's span, so
  C-H1 and C-H2 need 720 hours of the basket before their first trigger: they are flat in about the first 30 days of
  the span (section 13, question 6).
- THE LATE COPY (S5): W_late[t] = W[t - 720] where the name may be held at t (arena T: in play; arena E: both legs
  tradable, else the whole pair 0), else 0.
- THE CORNERS (S6): every horizon and threshold times 0.8, and times 1.2: k x f (rounded to 10 decimals), H x f
  rounded half up and clipped to 1..72, W x f rounded half up. For H1 to H3: corner 0.8 = (k 3.2, H 19, W 576),
  corner 1.2 = (k 4.8, H 29, W 864). For G1 and G2 (the coordinator's ruling): K and H by the same rounding, tau times
  f exactly (to 10 decimals): G1 (K 5, tau 0.016, H 19) and (K 7, tau 0.024, H 29); G2 (K 5, tau 0.12, H 19) and
  (K 7, tau 0.18, H 29). The same weights at twice the costs are read from the hypothesis's own row.

## 7. The engine and the scoring (studies/kp039/g11_eval.py)

### 7.1 The engine

- The kernel's universe engine, omr.engine.run_block_u, called as studies/kp036/g9_eval.py called it
  (g11_eval.run_engine, copied): over grid rows s = 2020-01-01 00:00 .. e = 2022-06-30 23:00, on the study's arrays of
  the book's panel (open, close, usable, the liquidation ratios of omr.datasets.liquidation_ratios, the funding rate
  settled at the row's open from omr.datasets.align_to_grid; as the kernel's FullPanel builds them), the target at row
  j being W[j - 1]. Rebalance band 0.01 with the trade-all rule, liquidation at 2.5% of gross, the forced close of an
  unusable bar: the engine's, untouched. It starts flat with equity 1 at DEV start.
- COSTS: one rate per run, on every change of every leg: arena T 12.5 bps per side (C.UNIVERSE_COST_RATE), arena E
  7.5 bps (C.COST_RATE). The same weights again at twice the rate (25 and 15 bps) and at zero (before costs).
- FUNDING: as stored, paid and received by the engine at every settlement; no stress.

### 7.2 The readings of one evaluation (g11_eval.score, reading)

- From the engine's daily returns (omr.engine daily returns: the pre-trade equity at the 00:00 opens) read over the
  arena's span: the Sharpe (omr.stats.sharpe: mean / std with ddof 1 x sqrt(365)), PSR(0), total return, maximum
  drawdown; the calendar-year parts (section 9, S3), each part's Sharpe by the same function; the average net and
  average gross (the engine's post-trade exposure averaged over the span's hours, flat hours included); the changes of
  direction over DEV (omr.pipeline.direction_changes, the kernel's count: per name, every change of the state sign(w)
  with |w| > 0.01, entries and exits included, summed; and beside it the strict flips, plus to minus or minus to plus,
  per name, summed); rebalances, turnover, costs, funding net, paid and received; the liquidation flag; the hours with
  a position. At the arena's cost, at twice it, and at zero.

### 7.3 The engine check of every evaluation

- A SECOND, INDEPENDENT computation of the same book (g11_eval.indep_engine: units and cash rather than drifting
  notional, written for this study, numba-compiled) runs beside the kernel's on the same arrays at the arena's cost; a
  largest per-row difference of the net returns or of the pre-trade returns of 1e-9 or more, or rebalance events or
  liquidation flags that differ, make the evaluation VOID (no reading kept).

### 7.4 The stage-1 engine check on real rows (g11_harness.py -> g11_harness_stage1.json)

- Six fixed weight series that are not hypotheses and read no price: T-A (+1/k on every alt in play), T-B (the alts in
  play in name order, +1/k and -1/k alternating, the sign flipped every 24 rows), T-C (((column + floor(row / 6)) mod
  3 - 1) / k on every alt in play), E-A (ETH +0.5, BTC -0.5), E-B (E-A with the sign flipped every 24 rows), E-C (ETH +1
  for 12 rows, then BTC -1 for 12 rows); on every DEV row, the kernel's engine through g11_eval.run_engine against
  g11_eval.indep_engine. Also the study's arena-T in-play mask against the kernel's omr.universe.inplay_matrix.
  Result: section 14.

## 8. The DEV cut, the truncation test, the hold check and the synthetic tests

### 8.1 The cut

- g11_panel.load_table: the kernel's load_raw at "dev_end", then the study's cut before anything else; on real rows a
  row after 2022-06-30 23:00 raises. Made-up worlds that hold rows after the cut have them dropped and counted (T0a to
  T0e).

### 8.2 The truncation test (every evaluation, before its reading is trusted)

- Cuts: the first and the last row of every month of DEV (60 rows), 300 random DEV rows (numpy default_rng([20261206,
  11, 0]).choice of the DEV rows, without replacement) and, my addition (LESSONS 131: cut where the book can change),
  every DEV row at which the evaluated book goes from flat to holding something (about 90 for a default). At each cut
  c every table of the store is cut at grid[c] (bars by open time, funding by visible_from), the kernel's activity and
  membership, the masks, the signals and the weights are rebuilt from what is left, and every weight up to c must equal
  the full run's bit for bit, by name. A failure makes the evaluation VOID.
- Beside it, THE HOLD CHECK (g11_eval.hold_check, written apart from the books' code): every row's weight is
  recomputed from the target of the last decision row d <= t (if t - d < H) and the mask cut at t (a name keeps its
  target only if it could be held on every row d .. t; a joint book only if every leg could), for a late copy from
  that weight 720 rows earlier and the mask at t; every row must equal the full run's. A failure makes it VOID.
- Time: on a made-up world of 31 names about 0.18 s a cut (70 to 91 s for an arena-T evaluation of about 450 cuts);
  on the real store the price-free parts alone took 0.22 to 0.63 s a cut (3.4), so a whole arena-T evaluation is
  estimated at 3 to 7 minutes, and an arena-E evaluation at under a minute (14.6).

### 8.3 The synthetic tests (g11_synthetic_tests.py -> g11_synthetic_stage1.json)

Made-up worlds (g11_panel.synthetic_tables; generated from numpy only, never from a stored row): a made-up BTC whose
hourly log returns have fat tails (Student t with 4 degrees of freedom) and a slowly changing volatility, ETHUSDT and
29 more made-up coins (beta 1.3 for ETH, 0.8 to 1.5 for the rest) with every stored field, constant quote-volume levels
(so the kernel's ranking puts BTC, ETH, C01 .. C28 in top30 and C29 at rank 31), funding every 8 hours, three outage
hours on one coin, rows after the DEV cut on purpose; "same" (the coins move with BTC inside the hour, nothing
delayed), "delay" (the coins follow BTC two hours late), "own" (the coins' own past common move, whatever caused it,
drives the next hours). Checks:
- T0 support: the loader's cut (T0a to T0e); the source scan (T0f); the corners and their clipping (T0g, T0h); the
  hold and the late copy on hand-made arrays (T0i, T0j); the trigger on a hand-made series (T0k); the made-up arena T
  (T0l); the runner refuses on this plan before any row is read (T0m: section 12 empty; the data source disabled in
  that test).
- T1 (delay world): H1 clears S2, and its control C-H1 does not explain it (S4).
- T2 (20 same worlds): each of H1, H2 and H3 averages within 0.5 of zero before costs and at most zero after, and
  clears S2 in at most 2 of 20.
- T3: the truncation test passes for honest books (H1, its late copy, H2's 1.2 corner, C-H1, H3, its late copy,
  C-H3's 0.8 corner) and the hold check with them; it catches planted leaks (H1 and H3 with BTC's return read one row
  ahead; C-H3 with ETH's; H1 with the in-play mask a month early).
- T4 (a same world): a deliberately misaligned copy of H1 (the decision of hour t held during hour t, i.e. the
  weights one row early) clears S2 and the correctly aligned H1 does not.
- T5 (own worlds): wherever a hypothesis clears S2, S4 fails because its control does as well; and at least one
  hypothesis clears S2 there, so the test bites.
- T6: the screen's functions on hand-made readings: floors, the parts and their joining, S0 to S6 at their
  boundaries, the kernel's and the strict counts of changes of direction.
- T7: two runs of the runner on one made-up world give identical logs (time fields aside).
- T8: the gate's refusals (wrong plan hash; a section 12 that holds only the hash lines; 199 non-space characters of
  rulings refused, 200 pass, the hash lines not counted; a wrong kernel line; a changed file; a decoy line
  "old_g11_eval.py <sha256>"; a broken chain; the 15th evaluation; out of order; a repeat); the follow-up order on hand-made logs (descending Sharpe, each stopping at its first failed item,
  the free reading at twice the costs before the corners); the four outcomes; and the whole order end to end through
  the runner on a made-up delay world with the truncation test in its registered form (also the timing of a full run).
- Some checks run the truncation test with 20 or 50 random cuts instead of 300 (set in that process only); the runner
  refuses that form on real rows.
- Stage 1b (ruling R14): the made-up worlds carry varying volume and taker-buy volume (g11_panel.flow_of: the volume
  rises with the square of the standardised hour, the hourly imbalance 0.3 tanh(z / 1.5) plus a persistent flow of the
  name's own), drawn on separate random streams so that no return of the stage-1 worlds changes; a "flow" world in
  which the coins drift by 10 x sigma x BTC's last six-hour imbalance, one hour later. Added checks: T0o to T0q (the
  timer as written, the K-hour imbalance and return on hand-made series, G1's and G2's corners); G1 and G2 in T2 and in
  T3 (honest books: G1, its late copy, C-G1's 0.8 corner, G2, its 1.2 corner, C-G2; leaks: G1 and G2 with their signal
  read one row ahead); T4b (the same-hour world: G2's misaligned copy clears S2, the aligned G2 does not); T9 (the flow
  world: G2 clears S2); T7 and T8 with five first readings; T8o (five hypotheses through the first bar: two followed in
  full, the third's control the 14th evaluation, then UNRESOLVED_BUDGET, or PASS if one cleared); G1 and G2 on the
  delay world for information (T1).
Results: section 14.

## 9. The screen (rule 6), as functions in g11_eval

Every number at three decimals, as printed.
- S0: the kernel's count of changes of direction over DEV (7.2) at least 20, and the run at the arena's cost not
  liquidated. (The truncation test, the hold check and the engine check stand in for the kernel's stage-1
  self-checks; a failure of any is a VOID, which has no reading.)
- S1: |average net over the span| <= 0.200.
- S2: the Sharpe after costs over the span >= the arena's floor at three decimals (T 1.611, E 1.500).
- S3: every calendar-year part of the arena's span above 0.000. A part under 120 days is joined to its neighbour
  (the previous part; the next part for the first); a part whose days are not all present, or a missing part, fails.
  Arena T: 2020 (from 2020-05-01, 245 days), 2021, 2022 (181 days); arena E: 2020, 2021, 2022.
- The FIRST BAR = S0 to S3, read from the hypothesis's default row.
- S4: the hypothesis's Sharpe after costs minus its control's Sharpe after costs >= 1.000 (the rule as written; the
  margin before costs is logged beside it). A control row that is not "ok" fails S4.
- S5: the late copy's Sharpe after costs < 0.5 x the hypothesis's.
- S6: the same weights at twice the costs > 0.000 (from the hypothesis's own row), and the 0.8 corner and the 1.2
  corner > 0.000 after costs.
- S7: the coordinator's reading.

## 10. The budget and the order (g11_run.py enforces both)

- First readings, each once: H1, H2, H3, G1, G2 (all five filed and coded; a slot not filed would be logged
  "not_filed" and not counted). With five first readings, at most two hypotheses can be followed in full under the cap
  (5 + 4 + 4 = 13; a third gets only its control), T8o.
- Follow-ups: the hypotheses whose default clears S0 to S3, in DESCENDING order of their Sharpe after costs (three
  decimals; ties in the order H1, H2, H3, G1, G2), each in turn: its control (S4), its late copy (S5), the reading at
  twice the costs from its own row (S6, no evaluation), its 0.8 corner, its 1.2 corner (S6), stopping at its first
  failed item, before the next hypothesis begins.
- At most 14 evaluations (a hypothesis, a control, a late copy, a corner each count one; a void or a fault counts);
  the 15th is refused; at the cap with an evaluation due the runner stops.
- The outcome (g11_run.summary): PASS if a hypothesis clears S0 to S6 (the best by Sharpe is named); else
  UNRESOLVED_FAULT if any row (every logged row is a due row) is a void or a fault; else UNRESOLVED_BUDGET if the cap is
  reached with an evaluation due; else CLOSED once the order is complete; else INCOMPLETE.
- Nothing is re-run; no formula, seed or item changes after the first reading.

## 11. Stage 2: what it runs, what it writes; the gated files

- From the project root, after the freeze, by the coordinator, once:
      .venv\Scripts\python.exe -I studies\kp039\g11_run.py --plan-sha256 <sha256 of this file> --all
      .venv\Scripts\python.exe -I studies\kp039\g11_run.py --plan-sha256 <...> --summary
- THE GATE (copied from studies/kp038/g10_run.py, one item made stricter). Before it reads any row every call refuses
  unless: the sha256 of this file equals --plan-sha256; section 12 holds at least 200 non-space characters BESIDES its
  hash lines (the gated files' lines and the kernel line, which alone hold more than 200, do not count; question 20);
  this file holds a line
  "kernel_combined <64 hex>" equal to the kernel lock's combined hash now; the sha256 of each gated file stands on a
  line of its own, exactly "<file> <sha256>" (optionally after "- "); the run log's chain verifies. On real rows it
  also refuses unless the truncation test has its registered form (300 random cuts).
- THE GATED FILES (the coordinator adds their hashes and the kernel line at the freeze): g11_panel.py,
  g11_signals.py, g11_eval.py, g11_run.py (all in studies/kp039).
- Writes: studies/kp039/g11_run_log.jsonl (one chained row per evaluation, flushed and fsynced before anything is
  printed: the readings at the three rates, the first bar of a default, the truncation test and hold check with their
  counts, the plan's sha256, every study file's sha256, the kernel lock's combined hash, versions, memory, time; a
  fault's traceback with every absolute path replaced by <root>, <path> or <home>, question 21) and
  studies/kp039/g11_summary.json. Nothing under ledger/, data/ or any kernel path; no row of data is ever printed.
- The test switch (stage 1 only): --test-world KIND:SEED --test-dir DIR replaces the data source by a made-up world
  and reads DIR/PLAN.md, writes DIR/g11_run_log.jsonl and DIR/g11_summary.json; DIR must lie under _build/kp039.
- Memory floor: 1,000,000 KB physical and 4,000,000 KB commit available for an evaluation (the floor of the earlier
  premise studies), 600,000 KB of each for the counts and tests.
- Time on real rows (estimate, sections 8.2 and 14.6; version 2 with five hypotheses): an arena-T evaluation 3 to 7
  minutes, an arena-E evaluation under a minute (G1's book enters from flat about 190 times, so its test has about
  550 cuts, each a rebuild of two names); the five first readings (three in T: H1, H2, G2; two in E: H3, G1) about 10
  to 22 minutes; the worst case of 14 evaluations about an hour to an hour and a half.
- Not tested: any horizon above 72 hours; any trigger other than a single hour's move; spreads or depth (the costs are
  the kernel's rates); any input other than the stored klines, funding and mark bars; VAL in any form.

## 12. The coordinator's rulings

Frozen at 23:35 on 2026-12-06 (local time), on version 2 of this plan. At the freeze nothing of the study had
been read: no score of any rule on real rows had been computed, printed or saved, and no run log existed. What ran
on real rows before the freeze: counts (the arenas' days and names, and how often each rule's trigger fires, from
BTC's own bars) and the engine check, which shows differences only.

RULED:

1. The joint list, in its registered order: H1, H2, H3 (the researcher's) and G1, G2 (the second assistant's,
   `notes/gen011_hypotheses_gemini.md`, filed at 21:24 on 2026-12-06 after the human pasted the line, blind to the
   researcher's, and coded word for word, section 5.4). Five hypotheses, none the mirror of another, none a rule
   already run. G1 holds the same pair in the same direction as H3 and differs in its trigger: two statements of
   one mechanism, written without sight of each other; both are kept.
2. The sources. All thirteen papers cited by the two lists exist (checked by a worker with a web search, with
   bibliographic queries only). No hypothesis is struck. Wrong or loose in the citations, and recorded: Chordia
   and Swaminathan (2000) is in the Journal of Finance, not the Journal of Financial Economics; in Chordia and
   Subrahmanyam (2004) the orders are split by uninformed traders and the positive link fades once the same
   day's imbalance is held fixed; Chordia, Sarkar and Subrahmanyam (2011) work at a daily horizon, not within
   the day; Caporale and Plastun (2020) cover BTC, ETH and LTC, and find two cases that go the other way; Sifat
   and others (2019) find no steady leader between BTC and ETH and little to exploit. None rests on these
   contracts after 2022-06-30 (the three crypto samples end in 2018, 2019 and 2021).
3. The rulings of stage 1b on the researcher's questions stand as section 13.1 states them: k = 4.0; a later
   trigger replaces the earlier target; "held 1 to 72 hours" bounds one decision; the kernel's count of
   direction changes binds S0; S4 is read after costs; the controls' flat first days; H3 and event books are
   admissible because rules 2 and 3 of KP-039 are the human's order for this study; the truncation cuts at
   entries; the engine check enforced; the reading at twice the costs before the corners; the late copy masked
   by the arena's rule; extreme fifths for H2; the yearly parts; the stricter gate; the scrubbed tracebacks.
4. The points on the second assistant's text (section 13.2) are ruled as coded: an unknown bar is no trigger;
   its threshold is strict; its weights are computed on every row from the timer's direction; the control of G2
   is the mean of the alt coins' own imbalances over at least ten names.
5. G2 by its own counts. Its trigger fires on 78 rows of 2020 and on none of 2021 or of the first half of 2022
   (counts from BTC's own bars). It can hold no position in two of the three yearly parts and so cannot clear
   S3. It stays on the list as filed and is read. Its registered threshold is not changed: a threshold moved
   after the counts would be a choice made on the data, no longer the hypothesis that was filed.
6. The readings are run ONCE, by the coordinator itself, in one call for the whole order, then the summary.
   Nothing is re-run. The run log is committed at the close and the hash of its last row goes into the record.
7. A row without a reading decides nothing: the outcome is then UNRESOLVED_FAULT and the coordinator rules. A
   follow-up left due at the cap of 14 gives no outcome either.
8. The independent reading (one worker that had not written the code): no blocking defect. Traced by it and
   found right: every decision uses bars up to its own hour, and scales, betas and windows from the hours
   before; the month in force is the kernel's; the weights of row t are traded at the open of t + 1; the arenas,
   their days and floors; the costs on every leg and the reading at twice the costs from the same weights; the
   screen as rule 6 states it (a yearly part without a position reads 0.000 and fails S3; it is no fault); H1 to
   H3 coded as the plan says; G1 and G2 coded as the second assistant's text says. Six should-fix items, settled
   by rulings 11 to 14 and by two checks before the freeze (ruling 15), with no change of a gated file. Its
   judgment: a fair test of the idea as rules 1 to 8 state it.
9. The coordinator's own check: g11_signals.py read in full at version 1, and the code of G1, G2 and their
   controls against the second assistant's text line by line. A trigger at the close of hour t uses bars up to
   and including t and scales from the hours before t; its weights stand in the weight series from row t and
   are traded at the open of t + 1; a timer's direction stands on H consecutive rows; no weight uses a later
   row.
10. What the reading can show. Whether BTC's hourly move, as these five rules read it, is followed by a move of
   the alt coins that pays after the kernel's costs, on DEV. Nothing about other signals of BTC, other markets
   or other costs. The outcome follows rule 7 of KP-039 and the screen as they stand; on a pass the best rule is
   put to the human for ONE counted trial, its price told first.
11. A row without a reading gives no outcome, even beside a hypothesis that clears everything (rule 6). The
   runner's summary would say PASS there. RULED: the outcome is then UNRESOLVED_FAULT whatever the summary
   says. The coordinator reads the status of every row at its gate.
12. G1's control fires more often than G1 (a fixed 2 percent threshold on ETH, which moves more than BTC), pays
   more costs, and so makes S4 after costs easier for G1. RULED: for G1, S4 must hold before costs as well (a
   margin of at least 1.000 between the logged readings before costs). Never looser than the rule as written.
13. The gate. This section holds far more than 200 characters of rulings without any hash line. The kernel's
   lock is verified against the kernel's own files by the project's commit gate at the freeze, immediately
   before the readings, and again at the close.
14. For S7, should a hypothesis reach it: the flat cost rate likely understates the cost of trading in the hour
   after a shock; G1 is in a position three hours in four and its corners are nearly the same book, so S6 is a
   weak check for it; H3's positions lie largely inside G1's, so a pass of both would be one finding, not two;
   the pair of arena E carries a small exposure to BTC's direction through ETH's larger moves.
15. Two checks on real rows before the freeze, asked for by the independent reader, computing no score
   (studies/kp039/g11_precheck.py and its result file). The kernel's own in-play matrix for unit top30 equals
   the study's masks on 1,643,400 cells (0 differ). The kernel's own runs of the six fixed patterns of the
   engine check, three in each arena, equal the study's call of the engine bit for bit on 131,328 rows and
   16,195 rebalance events. At every cut the truncation test will use (466 in arena T, 638 in arena E) and at 29
   more on the last hours of each month, the masks rebuilt from the cut store equal the full store's (0 cells
   differ). Nothing is changed after this line.

THE GATED FILES AT THE FREEZE (sha256), and the kernel:

g11_panel.py ce1c306b7c2e02e0382b6036c34de34df6defcbbd8d33a10fb4ce32e09a4c194
g11_signals.py 76d24c10a57bec6c08152c8a66929ee6e6b11fba52b21fe89a5cba34be7ecb47
g11_eval.py 7448f8d960f672d0b770c51501f7d5e6e905d1affb7e7b5cdd526487eff49e52
g11_run.py 2e25a639323fde385d51c1a59d622849d45b7df02c1343159deb206984c7a311
kernel_combined d09812fdec752a17c0bab0933b9084c16d2d8bc727f1374020e6204e31dcfb07

## 13. Questions to the coordinator, the rulings, and the points of the second assistant's text

### 13.1 The coordinator's rulings on version 1 (stage 1b), one line each

- R1 (Q1): k = 4.0 accepted (chosen from arithmetic and from counts of BTC's own moves, not from any traded coin's return).
- R2 (Q2): a later trigger replaces the earlier target; accepted.
- R3 (Q3): "held 1 to 72 hours" bounds the hold of ONE decision; a new trigger is a new decision; for all five hypotheses.
- R4 (Q4): the kernel's count of direction changes binds S0; strict sign flips are logged beside it.
- R5 (Q5): S4 is read after costs, hypothesis and control at the arena's own rate.
- R6 (Q6): the controls' flat first days are accepted as stated.
- R7 (Q7, Q8): H3 and event books are admissible; KP-039 rules 2 and 3 govern over the playbook's stop items here.
- R8 (Q9 to Q12): accepted: the extra cuts at entries; the engine check enforced (1e-9 or more is a VOID); the
  twice-costs check before the corners; the late copy masked by the arena's rule.
- R9 (Q13, Q14): accepted (H2's extreme fifths; the joining of a short yearly part).
- R10 (Q15): not checked now; told to the human with the price if a rule passes.
- R11 (Q18, Q20, Q21): accepted as proposed (memory floor; the stricter gate; scrubbed tracebacks); Q19 noted, recorded.
- R12 (Q16, Q17): THE JOINT LIST is H1, H2, H3, G1, G2 in that order; the second assistant's file is ruled readable
  and coded word for word (5.4), with the coordinator's decisions: its "active top30 coins excluding BTCUSDT" is this
  plan's in-play set, the book needs at least 10 names; the timer exactly as written (a trigger's target decided on H
  consecutive rows); corners K and H by this plan's rounding, tau times 0.8 and 1.2 exactly.
- R13: counts for G1 and G2 from BTC's own bars only (3.4), reported even where a trigger almost never fires; the
  hypotheses stay as filed.
- R14: tests on made-up worlds extended to G1 and G2 (8.3); R15: this version 2 with section 12 empty.

### 13.2 Points of the second assistant's text (notes/gen011_hypotheses_gemini.md, by its line numbers), each coded in its most literal reading; for the coordinator

1. Lines 12 and 28 do not say what an unknown bar does: r_btc is unknown where close(t) or close(t - K) is not usable,
   oib_K where any of its K bars is not; an unknown signal is not a trigger and the timer still counts down. Moot on
   DEV for BTCUSDT and ETHUSDT (no unusable hour; 3.4).
2. Lines 13 and 29 ("t >= K", "t >= K - 1"): read as row indices on the study's grid (from 2019-09-01); before BTC's
   first bar the signal is unknown anyway. Moot.
3. The threshold is strict, |signal| > tau, as written (my rules use >=).
4. Lines 14 and 30: the weights are computed on EVERY row from dir, as written. So G2's basket is the in-play set of
   the CURRENT row (N_t at hour t), not the set at the trigger, and G1's pair is held on every row where both legs may
   be held (else 0 at that row; both legs are tradable on every DEV hour, so moot). My H1 to H3 fix the basket at the
   decision; the two constructions differ because the texts differ.
5. The minimum of 10 names (your ruling) applies to G2's book; for C-G2's signal (line 35) I read the basket's mean
   over the in-play alts whose own K-hour imbalance is known, unknown (no trigger) with fewer than 10, an alt with
   V_K = 0 counting 0 (the text's rule for BTC, line 28), summed in name order.
6. The kernel's weight rule (uweights) is applied to the per-row weights (a no-op at gross 1).
7. Sources (line 17): Chordia and Swaminathan 2000 is filed as Journal of Financial Economics; generation 9's check
   found it in the Journal of Finance 55(2), 913-935. Gatev, Goetzmann and Rouwenhorst 2006 (pairs trading) is about
   trading a spread, not about a sign of lead-lag. Line 33, Chordia and Subrahmanyam 2004 (Journal of Financial
   Economics 72(3), "Order imbalance and individual stock returns"): I remember that lagged imbalance predicts the
   next day's return positively and that the sign turns once the same day's imbalance is controlled for; the sign as
   filed is for you to check.
8. G1 and H3 hold the same book in arena E (ETH +0.5, BTC -0.5 in BTC's direction), with the same mechanism and
   direction; only the trigger differs (BTC's 6-hour return beyond 2% under the timer, against a one-hour move beyond 4
   times its RMS). Not mirrors, but close relatives: their readings will be correlated, and a pass of both is less than
   two passes (for S7).
9. G2 reads BTC's taker flow; taker-flow books are a class the record closed in top30 (weekly) and generation 8's
   aggregate of trades failed; admitted by the joint list; noted for S7.
10. By the counts (3.4; BTC's own bars only): G2's default fires only in 2020 and holds nothing in 2021 and 2022H1, so
    its 2021 and 2022 parts read 0.000 and S3 fails by construction, whatever 2020 reads; G1 is in a position 75% of
    the hours, the longest continuous stretch 1152 hours, because its trigger (any 6-hour move beyond 2%) keeps
    resetting the timer (ruling 3: each trigger is a new decision). Both stay as filed.

### 13.3 The questions of version 1, as written (answered in 13.1)

1. k = 4.0 rather than 3 (5.0). Chosen from the cost arithmetic and a fat-tail prior before the counts; the counts
   then showed 51 to 57 trigger hours a year. PROPOSED: accept k = 4.0, H = 24, W = 720 for all three.
2. A later trigger replaces the earlier target, its basket and its sign, in all three books (section 4). The
   alternative, events that do not overlap (a trigger inside a hold ignored), trades less but holds against the
   latest shock. PROPOSED: replace, as written.
3. Rule 3 says "a position is held from 1 to 72 hours". Each decision's target is held H = 24 hours (19 to 29 at the
   corners) unless replaced; successive triggers can keep a book in the market longer: by the count the longest
   continuous stretch is 103 hours (69 to 98 at the corners). PROPOSED: rule 3 bounds each decision's hold, not the
   book's time in the market. The alternative (no position older than 72 hours since the first trigger of a stretch)
   adds a rule the KP-039 text does not state.
4. S0's count of changes of direction: the kernel's direction_changes (entries, exits and flips per name, summed), as
   generation 9's S0 used for books of several names; the strict flips are logged beside it. PROPOSED: the kernel's
   count binds.
5. S4 compares Sharpes after costs (the rule as written); the margin before costs is logged. Generation 10 ruled both
   because its yardstick was mostly its own costs; here the control trades like its hypothesis. PROPOSED: after costs
   binds; you may rule both.
6. C-H1 and C-H2 are flat until the basket's own scale is known (the basket exists only from 2020-05-01, its scale
   needs 720 hours): about the first 30 days of arena T's span. PROPOSED: accept; both are read over the same span.
   The alternative (score H1, H2 and their controls from 2020-05-31) would change the span and the floor of the
   hypotheses for the sake of the controls.
7. Arena E and the stop list (RESEARCH_PLAYBOOK 8c: "symmetric timing on BTC and ETH in unit core" is closed). H3 is a
   pair with net zero whose direction comes from BTC's shock hour; generation 6's ideas used each coin's own daily
   statistics. PROPOSED: H3 is admissible under KP-039 rule 2 and its entry ("ETH traded on BTC's lead in unit core"
   never run).
8. RESEARCH_PLAYBOOK 8b stops "anything that replaces its book daily or faster". These are event books: about 30 to 45
   openings a year from flat, fewer trades than the weekly rank books. PROPOSED: admissible; KP-039 orders the hours.
9. The truncation test's cuts: besides the brief's monthly rows and 300 random rows I add every row at which the book
   enters from flat (LESSONS 131). PROPOSED: accept; it adds about 90 cuts to an evaluation.
10. The engine check is enforced in every evaluation (7.3: a difference of 1e-9 or more, or different events, makes it
    VOID). PROPOSED: accept.
11. The order of S6's items: the reading at twice the costs (free) is taken after S5 and before the corners, so a
    hypothesis that fails it spends no corner. PROPOSED: accept.
12. The late copy is zeroed where a name may not be held at t under the arena's own rule (T: in play; E: both legs),
    where generation 9 used "tradable". PROPOSED: accept.
13. H2 uses extreme fifths, not the house's linear rank weights: about twice the volatility per unit of gross for the
    same turnover, the reversal literature's usual sort; the first draft's rank weights lost about 4.4 to costs on a
    made-up world with no effect (made-up data only). PROPOSED: accept.
14. "A part under 120 days is joined to its neighbour": the previous part, or the next one for the first part. On DEV no
    part of either arena is under 120 days, so the rule does not act. PROPOSED: accept.
15. Rule 7's question "a program of its unit or a change of the kernel": LANGUAGE.md has btc(), lag, rsum, sma, where,
    cs_rank and a windowed hold(...), so an event hold in BTC's direction looks expressible in unit top30 and unit
    core; the basket fixed at the decision (a name that drops stays out until the next trigger) and the extreme fifths
    may not be. I have NOT checked it. PROPOSED: the coordinator checks it only if a hypothesis passes.
16. The second assistant's slots (5.4): coded word for word in a stage 1b by the coordinator's order, as in generations
    9 and 10. PROPOSED: as before.
17. The sources (5.1 to 5.3) are remembered. Least sure: Caporale and Plastun 2020 (the sample), Chordia, Sarkar and
    Subrahmanyam 2011 (the sample and interval), Zaremba and others 2021 (not looked up in generation 9), Sifat and
    others 2019 (cited for existence only, not for a sign). PROPOSED: you check them; a hypothesis whose only sign-giving
    source is struck is struck with it (H1 keeps Lo and MacKinlay 1990 and Gao and others 2018; H2 Lehmann 1990, CGW
    1993 and Nagel 2012; H3 Lo and MacKinlay 1990, Chordia and Swaminathan 2000 and BJS 1993).
18. The memory floor (section 11). PROPOSED: accept.
19. A made-up world was changed after a made-up result, said plainly (section 14.3): the first "own" world had small
    normal own shocks, in which BTC's fat-tailed shocks were the better detector of the coins' own large moves and H1
    beat its control by 1.04 at one seed; the coins' own common shocks were made as large and fat tailed as BTC's, so
    that the world is one in which the coins' own move drives. No DEV number exists. PROPOSED: accept.
20. The gate's "section 12 of at least 200 non-space characters" (the brief; generation 10's gate) is met by the hash
    lines alone (four file lines and the kernel line hold about 400). The first run of the tests found it (T8c and
    T8d failed: a section 12 with no rulings passed). g11_run now leaves the hash lines out of the count: stricter, never
    looser. PROPOSED: accept.
21. A fault's traceback is written into the run log, which lives under studies/kp039 and is committed: absolute paths
    (and so the user's home folder) are replaced by <root>, <path> or <home> before the row is written (T0n).
    PROPOSED: accept.

## 14. What stages 1 and 1b ran (record)

### 14.0 Changes from version 1 (stage 1b; nothing else changed)

- g11_signals.py: G1, G2, C-G1 and C-G2 coded word for word from the second assistant's file (HYPS, CONTROLS,
  k_return, k_imbalance, basket_imbalance, timer, timer_weights, build_timer); params_for handles K and tau; the
  empty-slot mechanism (SLOT_BUILDERS) removed; docstring.
- g11_eval.py: timer_check (the row-level check of a timer book, written apart from the timer), called by hold_check.
- g11_panel.py: the made-up worlds' volume and taker-buy volume (flow_of, oib_k) and the "flow" kind; docstrings.
- g11_counts.py: G1 and G2 counted from BTC's own bars (timer_counts); a "stage" field. g11_harness.py: a "stage"
  field only. g11_synthetic_tests.py: the checks of 8.3's stage-1b item; a "stage" field. README.md: G1 and G2.
- g11_run.py: unchanged (its order already held G1 and G2).
- This plan: version 2; the preamble; sections 3.4, 5 (the joint list and 5.4), 6, 8.3, 10, 11, 13 and 14; section 12
  empty.

### 14.1 Written

- This plan; studies/kp039/ g11_panel.py, g11_signals.py, g11_eval.py, g11_run.py, g11_counts.py, g11_harness.py,
  g11_synthetic_tests.py, README.md; the outputs g11_counts_stage1.json, g11_harness_stage1.json and
  g11_synthetic_stage1.json. Working files only under _build/kp039 (the runner's test directories and three scratch
  scripts on made-up worlds). Nothing else in the project was written; no git command that writes; no network.

### 14.2 Run on real DEV rows (the complete list; nothing else touched a stored row)

      .venv\Scripts\python.exe -I studies\kp039\g11_counts.py      (four times: the second added one count, the
                                                                  longest continuous stretch in a position; the third
                                                                  and fourth, at the end of stage 1, record the final
                                                                  files' hashes; counts and times only, the same
                                                                  counts each time)
      .venv\Scripts\python.exe -I studies\kp039\g11_harness.py     (three times: the second and third at the end of
                                                                  stage 1, for the same reason; differences and counts
                                                                  only, the same each time)
  Stage 1b, the complete list:
      .venv\Scripts\python.exe -I studies\kp039\g11_counts.py      (once: the counts of 3.4 with G1 and G2 added, from
                                                                  BTC's own bars only; the earlier counts unchanged)
      .venv\Scripts\python.exe -I studies\kp039\g11_harness.py     (once; differences and counts only, unchanged)
  g11_run.py was NOT run on real rows. The synthetic tests call its entry point once with this plan's sha256 as it
  stood at that moment (T0m): it refuses at the gate (section 12 empty) before any row is read, with the data source
  disabled in that test. No score of any rule on real rows (no Sharpe, return, average response of the alts after BTC
  moves, correlation) was computed for viewing, printed, saved or reported; the harness's six fixed patterns are not
  rules of the study and only their differences are kept; the counts compute BTCUSDT's own hourly returns for its
  triggers and nothing else that is a return.

### 14.3 Changes made after made-up results (made-up data only; no DEV number exists)

- Before the counts, on made-up worlds with no effect: k = 3 with linear rank weights in H2 lost about 4.4 in Sharpe
  units to costs (0.22 before, -4.25 after, one world); k became 4.0 for all three and H2's weights the extreme
  fifths (H2 then -0.05 before, -1.96 after on the same kind of world).
- T5's "own" world (question 19).

### 14.4 The engine check (g11_harness_stage1.json)

- PASS. Six comparisons over 21888 rows each: 131328 rows and 16195 rebalance events compared (T-A 270, T-B 959, T-C
  3213, E-A 2499, E-B 3573, E-C 5681); largest absolute difference of the per-row net returns 1.1e-15 (T-A), of the
  pre-trade returns 1.1e-15; rebalance events and liquidation flags identical in all six; the study's arena-T in-play
  mask equals the kernel's inplay_matrix on every row and column. The kernel's engine was called as
  g11_eval.run_engine: omr.engine.run_block_u(op, cl, av, dn, up, fr, W[s - 1 : e], cost_rate) over grid rows s = DEV
  start .. e = DEV end, at 12.5 bps (T) and 7.5 bps (E).

### 14.5 The synthetic tests (g11_synthetic_stage1.json; made-up worlds only, none of these numbers is a reading)

- 65 of 65 checks pass (the second run, 929 s; a third run after one string of the test file was rebuilt so that the
  file holds no literal home-folder path, with the same results: section 14.7). The first run read 60 of 64: T0l's expectation was wrong (the kernel's
  month in force at 2020-04-30 23:00 is May, so that hour already has 29 alts in play; the check was corrected, the
  code was right); T8c and T8d found that the hash lines alone satisfied the gate's 200 characters (question 20; the
  gate was made stricter); T8n was refused in the middle of its run because I edited g11_run.py while it ran (the
  gate re-checks the files after every evaluation: the refusal was the gate working) and its traceback carried
  absolute paths into the output (question 21; the scrub and T0n were added). Nothing else changed between the runs.
- T0 (14 checks): the loader's cut (120 later kline rows of the made-up source dropped; strict mode refuses), the source
  scan, the corners (k 3.2 / 4.8, H 19 / 29, W 576 / 864; H clipped to 1..72), the hold and the late copy on hand-made
  arrays, the trigger on a hand-made series, the made-up arena T (span from 2020-05-01, 29 alts), the runner's refusal
  on this plan (section 12 empty), the traceback scrub: all pass.
- T1 (delay world, seed 11): H1 4.950 after costs against the floor 1.611 (clears S2 and the first bar); C-H1 -1.301;
  S4 margin 6.251. For information: H3 4.820, C-H3 -0.551 (margin 5.371); H2 -1.518.
- T2 (20 same worlds, seeds 201 to 220): H1 mean before costs -0.118 (sd 0.879), after -0.508, S2 in 0 of 20; H2 -0.186
  (sd 0.644), after -2.096, 0 of 20; H3 -0.001 (sd 0.614), after -0.682, 0 of 20. All within the bands.
- T3 (same world, seed 31; 50 random cuts in this process): the truncation test and the hold check pass for H1 (210
  cuts: 60 monthly, 50 random, 100 entries), H1 late (204), H2 1.2 corner (164), C-H1 (204), H3 (221), H3 late (220),
  C-H3 0.8 corner (277); the planted leaks are caught: H1 with BTC read one row ahead (100 of 210 cuts differ), H3 (111
  of 221), C-H3 with ETH read one row ahead (83 of 193), H1 with the in-play mask a month early (193 of 206).
- T4 (same world, seed 41): the misaligned copy of H1 4.246 (clears S2), the aligned H1 -0.467 (does not); for
  information H3 1.564 misaligned, -1.111 aligned.
- T5 (own worlds, seeds 51, 52): H1 2.322 (control 1.952, margin 0.370) and 1.755 (1.991, -0.236); H3 2.785 (2.720,
  0.065) and 2.651 (2.018, 0.633): each clears S2 and fails S4; H2 clears S2 in neither (-1.554, -2.675). The test
  bites (4 clear S2).
- T6 (12 checks): floors 1.500 / 1.611 / 2.053; the parts (a 108-day 2020 joined to 2021; a single part); S0 to S6 at
  their boundaries; the kernel's count of changes of direction and the strict flips: all pass.
- T7: two runs of the runner on the same made-up world (seed 71; 20 random cuts) give identical logs of 5 rows (H1, H2,
  H3 ok; G1, G2 not_filed), time fields aside.
- T8 (14 checks): every refusal of the gate and the budget as listed in 8.3; the follow-ups on a hand-made log in the
  order C-H2, H2 late, H2 0.8 corner (fails), C-H1, H1 late, H1 0.8 corner, H1 1.2 corner, C-H3 (fails): PASS with 11
  evaluations; twice the costs at or below zero ends a hypothesis before its corners; the cap gives UNRESOLVED_BUDGET
  with H3's 1.2 corner due and refuses the 15th; CLOSED, UNRESOLVED_FAULT (a default void; a control fault),
  UNRESOLVED_BUDGET and PASS each on hand-made logs. End to end through the runner on the made-up delay world (seed
  3) with the registered 300 random cuts: H1 5.092, H2 -1.961, H3 5.491, G1 and G2 not_filed, then H3 (higher) before
  H1: C-H3 -0.000, H3 late -2.114, H3 0.8 corner 6.382, 1.2 corner 4.484, C-H1 -0.328, H1 late -1.156, H1 0.8 corner
  6.932, 1.2 corner 3.866; 11 evaluations, every row the one the order names, the chain verified, outcome PASS (H1
  and H3 on that made-up world).

### 14.6 Timing

- A full run of the registered order on a made-up world (31 names; truncation test in its registered form, 414 to 532
  cuts an evaluation): 515 s for 11 evaluations; an arena-T evaluation 70 to 91 s, an arena-E evaluation 4 to 7 s.
- On the real store the price-free parts of a rebuild took 0.22 to 0.63 s a cut over four runs of the counts (75
  panel names, 152 names for the membership), against about 0.18 s a whole rebuild on the made-up world; so a real
  arena-T evaluation should take about 3 to 7 minutes, an arena-E evaluation under a minute, the three first readings
  about 10 to 15 minutes, and the worst case of 14 evaluations about an hour to an hour and a half.

### 14.7 The final state of stage 1

- After the second run of the tests one string of g11_synthetic_tests.py (T0n's made-up traceback) was rebuilt by
  concatenation so that the file holds no literal home-folder path; the third run then read 65 of 65 with every number
  as in 14.5 (922 s; the end-to-end run 514 s), and the counts and the engine check were run a last time so that every
  output records the hashes of the files as they now stand (the same counts, PASS with the same differences).
- No file under studies/kp039 or this plan holds a non-ASCII byte, a CR, an absolute path or the text of a user's
  home folder. No run log, coverage or summary file exists under studies/kp039.

### 14.8 Stage 1b: what ran and what it gave (made-up worlds unless said; none of these numbers is a reading)

- The synthetic test file was run ONCE to completion: 81 of 81 checks pass (1768 s). A first start was stopped after
  three minutes when T0p failed on its own expectation (with K = 2 the value at row 4 is log(133.1 / 121) = log 1.1,
  not log 1.21; the code was right); the expectation was corrected and the file started again.
- G1 and G2: T0o to T0q pass (the timer as written; the imbalance and the K-hour return on hand-made series; the
  corners). T1, delay world (information): G1 8.638, C-G1 -2.113; G2 9.441, C-G2 -0.506. T2, 20 same worlds: G1 mean
  -0.044 before costs (sd 0.719), -1.720 after, S2 in 0 of 20; G2 -0.124 (sd 0.496), -1.045 after, 0 of 20. T3: the
  truncation test and the timer check pass for G1 (313 cuts), its late copy (316), C-G1's 0.8 corner (216), G2 (332),
  its 1.2 corner (317), C-G2 (345); the planted leaks are caught (G1 205 of 313 cuts differ, G2 222 of 330). T4b, a
  same world: G2's misaligned copy 6.456 clears S2, the aligned G2 -1.417 does not. T9, the flow world: G2 14.592
  clears S2 (C-G2 15.192, G1 12.164: in that world BTC's flow also moves with its own price and the coins' own flow).
  H1 to H3's checks read as in 14.5.
- T7: two runs of the runner, five rows each (H1, H2, H3, G1, G2, all ok), identical. T8o: with five hypotheses
  through the first bar, two are followed in full (13 evaluations) and the third's control is the 14th, then
  UNRESOLVED_BUDGET (or PASS where one cleared). T8n, end to end on the made-up delay world with the registered 300
  random cuts: H1 5.092, H2 -1.961, H3 5.491, G1 10.077, G2 7.551; follow-ups in the order G1, G2, H3, H1: C-G1 -1.593,
  G1 late -2.046, corners 12.238 and 8.357, C-G2 -1.384, G2 late -0.843, corners 12.895 and 5.458, C-H3 -0.000 (the
  14th); the runner stopped at the cap with H3's late copy due; outcome PASS (G1 and G2 on that made-up world); every
  row the one the order names; 839 s.
- Timing with five hypotheses (made-up world, registered form): arena-T evaluations 77 to 145 s (G2 and C-G2, whose
  books enter from flat far more often on the made-up world than on DEV, 110 to 145 s), arena-E evaluations 5 to 9 s.
  Stage 2 on real rows, estimated: H1, H2 and G2 3 to 7 minutes each (G2's real book enters from flat about 20 times,
  so its test is about 380 cuts), H3 and G1 under a minute each; the five first readings about 10 to 22 minutes; the
  worst case of 14 evaluations about an hour to an hour and a half.
- On real rows in stage 1b: the counts once (3.4: G1 and G2 added; every earlier count unchanged) and the engine check
  once (PASS, the same 131328 rows and 16195 events, largest difference 1.1e-15). Both record the hashes of the four
  gated files as they now stand; the hashes of README.md, g11_harness.py and g11_synthetic_tests.py in them are those
  of the moment each ran (those three files were edited afterwards, before the test run: the README's text on G1 and
  G2, a "stage" field, the stage-1b checks).
