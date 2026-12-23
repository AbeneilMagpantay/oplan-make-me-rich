# Generation 13 - PLAN version 2 (stage 1b) (round 1: the published-evidence round, KP-042), 2026-12-23

Written before any reading: no Sharpe, return, profit or score of any rule on the project's real rows has been
computed for viewing, printed, saved or reported. What ran on real DEV rows in stages 1 and 1b is listed in section
14.2: counts (positions, names, pairs, decisions, gross, net, missing history), the engine check and the pre-checks,
which show differences and counts only. Section 12 is empty for the coordinator. Version 1 (commit afe67f9) held this
side's two rules. Version 2 adds the second assistant's two (notes/gen013_published_gemini.md, filed blind at 07:22,
sha256 9b1204cf796337b4130f2c678ccb6caf86fa043e6197016bf0c206ecb92cd403), the coordinator's rulings of stage 1b and
the corrections an independent reader asked for. No rule, control, corner, span or bar of version 1 changed.

## 1. Purpose and order

- What: a round in which every rule already stands in a study, with its numbers (KERNEL_PROPOSALS.md, entry KP-042,
  whose rules 1 to 10 bind this plan word for word). This side files two rules, P1 and P2; the second assistant, blind
  to them, two, G1 and G2; its third slot, G3, stays empty. The joint list is frozen and read ONCE on DEV after costs
  against the screen of KP-040 rule 8, unchanged (section 9), at most 14 evaluations (section 10). Nothing is tuned:
  the studies' settings are used as printed; what had to be chosen is listed with its reason (5.1 to 5.4).
- THE JOINT LIST (the coordinator's ruling 1): P1, P2, G1, G2, in that order. Mechanisms: a learned ranking of the
  coins (P1); each coin's own trend (P2 and G2: two, the most allowed); two similar coins that drift apart and come
  back (G1). All four stand; none is a rule already run here, or its mirror.
- By whose decision: the human's words of about 01:30 on 2026-12-23, "i think we dont need data we just need studies
  or something that is proven or what and test or something on the internet, continue with gemini"; KP-042. The
  coordinator read the studies of P1 and P2 and wrote both rules down; the second assistant those of G1 and G2.
- Outside the sandbox and the ledger, as in generations 9 to 12: the kernel's loader, activity, freshness,
  membership, weight rule, engine and statistics are called from outside; the books are the study's own code.
- This is STAGE 1b (plan, code, counts, checks, tests on made-up worlds, for all four). An independent reader found no
  error in the code of P1 and P2 (the same names and sides at all 577 decisions compared); that of G1 and G2 goes to it
  next; then section 12, the freeze, and STAGE 2: the readings, once, by the coordinator.
- What a pass would mean (KP-042 rule 9): the best rule by DEV Sharpe is put to the human for ONE counted trial on the
  held-back years, its price told first (M to 7; the bar to about 1.76), with two plain words beside it: whether the
  study's own sample covers the first-screen years (P1: YES, the pass is partly foreseen; P2, G1, G2: no, their samples
  end in 2009, 2019 and 2018), and that the archive's terms exclude live trading on its data; for P2 also the preprint
  (5.0).
- What a fail would mean: no rule clears S0 to S6; the round is closed and nothing follows. A due row without a
  reading closes nothing (UNRESOLVED_FAULT), nor does the cap reached with a follow-up due (UNRESOLVED_BUDGET).
- My expectation, recorded before any reading: most likely none of the four clears the screen. My estimates that each
  clears S2: P1 about 1 in 8, P2 about 1 in 15 (both as in version 1), G1 about 1 in 25, G2 about 1 in 20 (reasons in
  5.1 to 5.4); that any of the four clears S0 to S6: about 1 in 12.

## 2. What is read, and what is never read

- DEV only: hourly bars with open times up to 2022-06-30 23:00 UTC (the store's first bar is 2019-09-08; bars before
  2020-01-01 are history for the averages, the volatility and the membership only); funding settlements whose
  visible_from bar is at or before 2022-06-30 23:00; mark bars to the same hour (the engine's liquidation flag only).
- Through the kernel's own loader only: omr.datasets.load_raw(dataset, symbol, upto="dev_end", cache=False), then the
  study's own cut (g13_panel.load_table, as g12_panel) drops any row after 2022-06-30 23:00 BEFORE anything else
  touches the frame and, in strict mode (always, on real rows), raises if one arrived. Nothing is fetched.
- The books read the hourly close, high, low and quote volume (P1) or the hourly close alone (all others); the
  kernel's functions read trades, is_gap, quote_volume and the funding hours (activity, ranking, freshness) and the
  bars, funding rates and mark bars (the engine). Funding, mark, index and taker-buy volume are no signal.
- Never read: anything dated after 2022-06-30 23:00; ledger/returns/, ledger/trials/. No study file names a ceiling
  other than "dev_end" (T0f). omr.sandbox and omr.evaluate are never imported or run.

## 3. The data, the arenas and their days (studies/kp042/g13_panel.py; copied from g12_panel unchanged)

### 3.1 Common rules (as generation 12)
- The grid: hourly from 2019-09-01 00:00 (a Sunday) to 2022-06-30 23:00 UTC. A row's decision is taken at its close
  and executed at the next open: the engine executes at row j the weight of row j - 1 (the kernel's Blocked.run).
- USABLE BAR (the kernel's S3), FRESH FUNDING (the kernel's R2), TRADABLE = usable and fresh; a held position whose
  bar stops being usable is closed by the kernel's engine at the frozen last close with the normal cost. A field of a
  name is read only where its bar is usable (NaN elsewhere).

### 3.2 Arena T and the two spans
- The kernel's own membership (omr.universe.membership, top30 = ranks 1 to 30, the month in force at row t is the
  month containing t + 1 hour). IN PLAY at row t: a top30 member for the month in force, usable bar, fresh funding.
  The studies of P1, P2 and G2 trade all coins, so BTCUSDT is one of the names in play for them (generation 12 left it
  out); G1's study prices the coins in BTC, so its pairs are formed among the others. The names in play are the rules'
  cross-section and the only names they may hold.
- THE ARENA'S SPAN (P2, G1, G2 and every follow-up of theirs): 2020-05-01 00:00 to 2022-06-30 23:00, 791 days; FLOOR 1.5
  x sqrt(912 / 791) = 1.611; calendar-year parts 2020 (245 days), 2021 (365), 2022 (181). First decision of P2 and G2:
  2020-04-30 23:00. G1's first formation window opens with the span, so its first trading hour is 2020-05-21 00:00: the
  20 days before it (16 and 24 at the corners) are flat and count as days without a return.
- P1's SPAN (KP-042 rule 8; P1 and every follow-up of it: C-P1, late copy, corners): from the day after its first
  decision with a full learning window. That is the 27th weekly decision (2020-11-01 23:00), so the span is
  2020-11-02 00:00 to 2022-06-30 23:00, 606 days; FLOOR 1.5 x sqrt(912 / 606) = 1.840; parts "2020+2021" (425 days:
  the 60 days of 2020 are under 120 and join their neighbour, as the code does) and 2022 (181).
- The runner holds both first days as constants (g13_run.T_SPAN_START_REAL, P1_SPAN_START_REAL) and computes them from
  the masks before every evaluation on real rows; another day is a fault, not a reading (T8q).
- Arena E (ETHUSDT with a BTCUSDT leg, 912 days, floor 1.500, 7.5 bps per side) stands in the code; no rule uses it.

### 3.3 The counts (studies/kp042/g13_counts.py -> g13_counts_stage1.json; counts and times only)
- 152 crypto perpetuals with an active bar on DEV; 75 panel names; rows after the cut that reached the loader: 0. Names
  in play per hour over arena T's span: at least 11; BTCUSDT on all 18984 hours. The 75 names' bars: 0 repeated, 0
  missing inside their stored spans, 0 gap rows on DEV, 3549 unusable hours after their first active bars.
- P1: 113 weekly decisions from 2020-05-03 23:00; 87 with a full learning window. Names in play per decision 11 to 30,
  mean 28.1 (18.2 in the first half of 2020). No week has fewer than 10 names with a return. No name in play has an
  unknown day at a decision, so the rule on known days (section 4) never bites there. History too short for an average:
  100 days at 9 of 3173 name-decisions, 200 days at 677 (mean 6.0 names a decision, 16.9 in the first half of 2020);
  only sma_200d, volsma_200d, sma_100d and volsma_100d ever lack a value.
- The books, from their own weights over their span (no return):

  | book | decisions with a book | average gross | average net | net / gross | names long, short | change of the targets a decision (sum of absolutes) | kernel's count of direction changes |
  |---|---|---|---|---|---|---|---|
  | P1 default | 87 weekly | 0.990 | 0.003 | 0.003 | 5 or 6 each | 1.485 | 1304 |
  | P1 corner 0.8 | 101 (6 days; its first of 2020-09-07 is read from 2020-11-02) | 0.984 | 0.003 | 0.003 | 4 each | 1.455 | 1225 |
  | P1 corner 1.2 | 68 (8 days, from 2021-01-07) | 0.883 | 0.002 | 0.002 | 6 or 7 each | 1.103 | 900 |
  | C-P1 | 87 weekly | 0.993 | 0.001 | 0.001 | 5 or 6 each | 0.971 | 899 |
  | P2 default | 26 monthly and one at the last row | 0.328 | 0.030 | 0.091 | 0 to 30, mean 14 each | 0.354 | 298 |
  | P2 corner 0.8 | 33 (24 days) | 0.262 | 0.013 | 0.049 | 0 to 30, mean 14 each | 0.307 | 249 |
  | P2 corner 1.2 | 22 (36 days) | 0.370 | 0.032 | 0.088 | 0 to 30, mean 14 each | 0.439 | 329 |
  | C-P2 | 26 monthly and one at the last row | 0.328 | 0.328 | 1.000 | 11 to 30 long | 0.103 | 146 |

  P2 by part, gross and net: 2020 0.399 and 0.124; 2021 0.274 and 0.057; 2022 0.339 and -0.153; its largest net is
  0.473. On these counts S1 and S0's count (20) hold for P1 and P2. No name in play is left out of P2 (at least 89 known
  daily returns each). 45% of P2's positions are at most 0.01 of equity (section 13, answer 8).
- G1: 78 blocks (corners 97 and 64); eligible coins a block 10 to 29 (mean 25.1), eligible pairs 45 to 406 (mean 310.6),
  20 pairs chosen in every block and corner; pairs opened 538 in 2020, 873 in 2021, 468 in 2022, 2 to 49 (mean 24.1) a
  block.
- G2: 792 daily decisions; crossings up and down 237 and 247 in 2020, 360 and 369 in 2021, 147 and 152 in 2022; none of
  22,209 name-days in play lacks its 26 known daily closes.

  | book | pairs opened (G1), holdings begun (G2) | mean hours held | average gross | average net | coins held when in a position | hours in a position | change of the weights a day (sum of absolutes) | kernel's count of direction changes |
  |---|---|---|---|---|---|---|---|---|
  | G1 default | 1879 | 113.9 | 0.424 | 0.000 | 10.0 | 96.8% | 0.216 | 3475 |
  | G1 corner 0.8 | 2759 | 89.5 | 0.468 | 0.000 | 10.7 | 97.5% | 0.313 | 4801 |
  | G1 corner 1.2 | 1286 | 137.5 | 0.366 | 0.000 | 9.3 | 95.4% | 0.148 | 2532 |
  | C-G1 | 1007 | 149.6 | 0.346 | 0.000 | 10.6 | 95.5% | 0.119 | 2628 |
  | G2 default | 1512 | 95.3 | 0.273 | -0.008 | 8.2 | 92.4% | 0.138 | 2400 |
  | G2 corner 0.8 | 1760 | 79.4 | 0.264 | -0.006 | 8.2 | 90.1% | 0.160 | 2921 |
  | G2 corner 1.2 | 1381 | 105.5 | 0.276 | -0.010 | 8.4 | 90.9% | 0.126 | 2108 |
  | C-G2 | 903 | 159.6 | 0.273 | 0.273 | 8.2 | 92.4% | 0.082 | 1792 |

  By part, gross and net: G1 2020 0.371, 2021 0.439, 2022 0.463, net 0.000 in each; G2 2020 0.315 and -0.010, 2021 0.270
  and 0.005, 2022 0.222 and -0.035, its largest net 0.83. On these counts S1 and S0's count hold for G1 and G2.
- NOT counted, because it would say how well something fitted: anything P1 learns on real rows (slopes, chosen
  indicators, penalties, how often no slope is above zero); how many of G1's pairs came back to zero.

## 4. The common construction of the books (studies/kp042/g13_signals.py)

- DAILY BARS, per name and UTC day, from the hourly bars: close P = the 23:00 bar's close; high H and low L = the
  highest high and lowest low of the day's usable bars; dollar volume V = the day's sum of quote volume. A day is
  known only if its 23:00 bar is usable and at most 4 of its 24 hourly bars are not.
- THE CROSS-SECTION at a decision row: the names in play there. With fewer than 10 the book is flat.
- THE HOLD (g12's whole-book hold): the target of a decision row stands until the next decision row; a name that is
  not in play any more goes to 0 from that row and stays there until the next decision.
- G1 AND G2 follow their own clocks (every hourly close; every daily close: 5.3, 5.4) instead of the two lines above; a
  name out of play holds 0 at every row.
- THE WEIGHT RULE (omr.upipeline.uweights: clip to [-1, 1], scale down to gross 1) is applied to every target.
- THE ENGINE'S BAND: the kernel's engine re-trades the whole book to its target whenever one name has drifted by more
  than 0.01 of equity: for P1 about four trades a week (made-up worlds, the decision among them), for P2 rarely. A leg
  of G1 is 0.025 of equity and a holding of G2 at least 0.033, so every opening or closing trades the whole book.
- Rounding: half up. Everything a decision reads ends at its own row. Sums run in one fixed order, so that a rebuild
  from cut data gives the same bits.

## 5. The rules

### 5.0 The evidence, item by item (KP-042 rule 3), and what could bias this side
- (a) What was read. P1: FULL TEXT and online Appendix A, P2: pages 228 to 236 of the article and a second study as an
  ABSTRACT, all by the coordinator; G1 and G2: FULL TEXT, by the second assistant. I read no paper (no network): every
  figure and quotation below is theirs unless marked REMEMBERED.
- (b) Samples: P1's ends in May 2022, P2's in December 2009, G1's on 2019-09-30, G2's on 2018-06-30. (c) Exact enough to
  code: yes; every number that had to be chosen is in 5.1 to 5.4 with its reason, none from a return of the data.
- (d) Costs. P1's study reports results after costs (below). P2's pages state none; from its own figures: the t of 4.34
  is that of the ALPHA against passive benchmarks, not of the mean; over the 25 years of 1985 to 2009 it is about 0.87 a
  year in units of the risk the benchmarks leave; at the 12% yearly volatility the study gives for its average of
  positions sized at 40% (checked in the text, page 236) that is at most about 0.9% a month. Here such positions hold
  about 0.33 of equity, whose full round trip costs 0.08%: about a tenth of the effect. G1's study reports results after
  30 bps a trade; before costs a trade earned about 159 bps, against 25 bps a round trip here. G2's reports none after
  costs; its family of rules breaks even at 78.60 bps on Ethereum (35.44 on Litecoin), 3.1 times our round trip.
- (e) The authors do not reject the rules at this speed or in large coins (G1 failed at daily bars, not at hourly ones).
  Look-ahead faults: by the quoted text P1's portfolios of a week use parameters of a past window and P2 a volatility
  known beforehand, so the printed methods hold none (the coordinator, who read the texts, adds what he found: answer
  10); both trade at the price the signal ends on, here it is the next open. G1's study kept only the 26 coins that
  traded throughout (survivors): the point-in-time top30 removes that here. G2's was picked afterwards (5.4).
- SEEN AND NOT USED: the coordinator's literature search showed a preprint (arXiv 2602.11708, on trend rules in coins)
  that claims a Sharpe ratio of 2.41 for its own rule and of 1.83 for a plain volatility-scaled time-series momentum,
  for January 2022 to December 2024, which lies mostly inside the years held back here. It says in advance that a rule
  like P2 did well there. Nothing of P2 was chosen with it (its rule was printed in 2012), but if P2 passes, the owner
  is told, and a counted trial of it would not be blind.
- REMEMBERED by me: the broad course of the coin market in these years (up from late 2020 to April 2021, the fall of
  May 2021, up again to November 2021, the fall of 2022H1). Known from the record: weekly continuation books read above
  zero in 2020 and 2021 and reversed in 2022H1 (LESSONS 160; RESEARCH_PLAYBOOK 8b). Neither rule was changed for it.
- P1's sample (April 2015 to May 2022) COVERS THIS PROJECT'S FIRST-SCREEN YEARS: a pass by P1 is partly foreseen.

### 5.1 P1 kp042_p1_t_ctrend (arena T): THE LEARNED TREND FACTOR
In one sentence: every Monday, learn from the last 26 weeks how 28 price and volume indicators ranked the next week's
winners, average the forecasts of those that help together (of all 28 if none does), and hold the top fifth of the
coins against the bottom fifth for a week.

- Source. Fieberg, Liedtke, Poddig, Walker, Zaremba (2025), "A Trend Factor for the Cross Section of Cryptocurrency
  Returns", Journal of Financial and Quantitative Analysis, pages 3116 ff., DOI 10.1017/S0022109024000747 (volume and
  issue: see the DOI). Sample April 2015 to May 2022, 3,245 coins above 1 million USD of market value (CoinMarketCap),
  weekly, 423 weeks as printed (the dates give about 374). "At the beginning of each week, we rank cryptocurrencies on
  the CTREND signal and group cryptocurrencies into five portfolios." "The model parameters are estimated using a fixed
  rolling window of 52 weeks, and these parameters are then used to predict returns for the following week."
- Printed results, all of the BASELINE (52 weeks of learning, value weights), not of the form used here: long-short
  fifths 3.87% a week (t 5.19), Sharpe 1.94 before costs; the median over the authors' 55,296 variants 1.34; its Table 6
  gives median Sharpe ratios of 1.24 with 26 weeks against 1.38 with 52, and of 1.47 with equal weights against 1.17
  with value weights; after costs of 30 bps (long) and 40 bps (short) 2.90% a week (t 3.89); in the 100 largest
  coins 2.45% a week after those costs (t 3.22); turnover 68% a week; first half 4.47%, second half (November 2018 to
  May 2022) 3.26% a week; "an inevitable decline in profitability over time is visible".
- Why it may be filed (KP-042 rule 4): a weekly rank book on price and volume is closed, with one exception: a
  published rule that combines several signals by a printed method of learning that was never run here. This is it.
- THE RULE, decided at the close of the hourly bar opened Sunday 23:00 UTC (Monday 00:00), held to the next decision:
  1. 28 indicators from the daily bars up to that Sunday. SMA(X, L) = the plain mean of the last L daily values;
     EMA(t) = a X(t) + (1 - a) EMA(t - 1), a = 1 / (1 + L), started from the first known value.
     rsi = 100 - 100 / (1 + mean gain / mean loss) over 14 days; stochRSI = (rsi - lowest rsi) / (highest - lowest rsi)
     of 14 days; stochK = (P - lowest L) / (highest H - lowest L) of 14 days; stochD = SMA(stochK, 3); cci = (X -
     SMA(X, 20)) / (0.015 x the sum over 20 days of |X - SMA(X, 20)|), X = (P + H + L) / 3; sma_Ld = SMA(P, L) / P, L =
     3, 5, 10, 20, 50, 100, 200; macd = (EMA(P, 12) - EMA(P, 26)) / EMA(P, 12); macd_diff_signal = macd - EMA(macd, 9);
     volsma_Ld = SMA(V, L) / V, the same seven L; volmacd and volmacd_diff_signal = the two macd lines on V; chaikin =
     the sum over 21 days of ((P - L) - (H - P)) / (H - L) x V, over the sum of V; boll_mid = SMA(P, 20) / P; boll_low,
     boll_high = (SMA(P, 20) -/+ 2 sd) / P, sd of the 20 closes; boll_width = (boll_high - boll_low) / boll_mid.
     sma_20d and boll_mid are the same number, as printed; both are kept. A zero denominator gives "unknown".
  2. Each indicator's values over the names in play become average ranks, mapped linearly to [-0.5, 0.5]; unknown = 0.
  3. Step 1 (the study's equations 7, 4, 5, 8). For each of the last M = 26 weeks s and each indicator j: least squares
     over the names in play at decision s - 1 of the week's simple return (close of decision s - 1 to close of decision
     s) on the rank of j at decision s - 1, with an intercept, equal weights. The 26 intercepts and slopes averaged.
     Forecast of j for name i now = mean intercept + mean slope x the rank of j now.
  4. Step 2 (equation 10). Pooled over those weeks and names: the return minus its cross-sectional mean of the week, on
     the 28 fitted forecasts (the averaged coefficients applied to the ranks at s - 1), by elastic net: minimise (1 /
     2n) |y - Xb|^2 + lambda (0.5 |b|_1 + 0.25 |b|^2), X standardised over the pool (spread by 1 / n), 100 penalties
     evenly spaced in logs from the smallest that empties the model down to 1e-4 of it; the penalty with the least n
     ln(RSS / n) + 2k + 2k(k + 1) / (n - k - 1), k = slopes that are not zero + 1. Cyclic coordinate descent; between
     sweeps an exact solve on the present support (plain sweeps crawl where two columns are the same); it stops when
     neither the solve nor the full sweep after it moves a coefficient by 1e-10.
  5. Step 3 (equation 11). The signal of a name = the plain mean of its forecasts over the indicators whose slope in
     step 2 is above zero; if there is none, over all 28 (equation 9).
  6. q = floor(n / 5) names with the highest signal at +0.5 / q each, the q lowest at -0.5 / q; ties by name.
- PRINTED: the mixing of 0.5 and the corrected AIC (the study's footnote 7), ranks in [-0.5, 0.5], "at the beginning
  of each week". OURS: 100 penalties down to 1e-4, forecasts standardised over the pool, Monday 00:00 UTC, the limit of
  4 missing hours. ITEM BY ITEM:

  | item | printed | here | reason |
  |---|---|---|---|
  | coins | all above 1 million USD | the kernel's top30 in play, BTC among them | the arena (KP-042 rule 2) |
  | daily bars | the vendor's | from hourly bars per UTC day, known-day rule | the store (KP-042 rule 5) |
  | SMA | formula A.1 with misprinted limits | the mean of the last L values | the only sense it can have |
  | EMA | alpha 1 / (1 + L) | the same | as printed (the usual 2 / (1 + L) is not used) |
  | unknown value | no treatment printed | rank 0, the middle | our choice; the mapping follows Gu, Kelly and Xiu |
  | weights in step 1 | market value (equal-weighted variants reported) | equal, also in the fifths | the store has no market value |
  | learning window | 52 weeks; also 26, 78, 104 | 26 | 52 would leave about 14 months to score; chosen on that length before any data were read |
  | a week of the window | - | at least 10 names with a return; all 26 needed | the kernel's least cross-section |
  | no slope above zero | - | the mean of all 28 | our choice: the study's equation 9 |
  | execution, costs | the close; 30 and 40 bps | the next open; 12.5 bps per side and funding | the kernel |
  | between two decisions | the weights drift | the engine re-trades the whole book to its target when one name has drifted by 0.01 of equity | the kernel's band |
- Cost drag and what it needs. The targets change by 1.485 of equity a week (counts), about 77 a year, and the
  engine's re-trades add some: about 10% of equity a year. With a yearly volatility of perhaps 20 to 25% (REMEMBERED
  sizes of coins' weekly moves) the drag is about 0.5 (made-up worlds with nothing planted: 0.59). To clear 1.840 it
  needs about 2.4 before costs; the study's own long-short portfolio has 1.94 before costs, its median variant 1.34.
- Regimes. A learner of 26 weeks follows what ranked coins lately: it should gain in the long continuation of 2020 and
  2021 and be caught on the wrong side for some weeks when the continuation turned in 2022H1, so S3's second part is
  its main risk; it may then relearn. Long and short in equal parts, it does not carry the market.
- Kernel language: it cannot be written as a program for unit top30 (no regression or learning, at most 30 statements
  and 6 parameters, a look-back limit of 90 days against 200 days and 26 weeks): it would need a kernel change.
- My estimate that it clears S2: about 1 in 8. For it: the study found the effect in these very years, also in the
  100 largest coins. Against it: the 30 most traded perpetuals are where it should be weakest; fewer names, equal
  weights and half the learning window make the learning noisier; its best printed Sharpe before costs is under what
  is needed; every weekly rank book of this record fell short (the best read 1.62 on DEV).

### 5.2 P2 kp042_p2_t_tsmom (arena T): TIME-SERIES MOMENTUM, each coin on its own trend
In one sentence: at each month's end go long every coin that rose over the month and short every coin that fell, each
sized to the same risk by its past volatility, and hold for one month.

- Source. Moskowitz, Ooi, Pedersen (2012), "Time series momentum", Journal of Financial Economics 104, 228-250: 58
  futures and forwards, January 1965 to December 2009 (strategies from 1985). "we consider whether the excess return
  over the past k months is positive or negative and go long the contract if positive and short if negative, holding the
  position for h months"; "The position size is chosen to be 40%/sigma"; equation 5: the portfolio is the plain average
  over the instruments available. Table 2, look-back 1 month and holding 1 month: t 4.34 of the alpha against passive
  benchmarks, over all assets (12 and 1: 6.61); a Sharpe above one a year for the diversified 12-month version; costs:
  none stated on the pages read. Its sample ends long before the first-screen years: they are out of sample for it.
- Beside it: Liu and Tsyvinski (2021), "Risks and Returns of Cryptocurrency", Review of Financial Studies 34(6),
  2689-2727, ABSTRACT ONLY: "strong time-series momentum effect" (sample to 2018, REMEMBERED).
- THE RULE, decided at the close of the last hourly bar of each calendar month (traded at 00:00 UTC on the 1st), held
  one calendar month, for every name in play:
  1. side = the sign of its return over the month just ended (the last close of the month before to the last close of
     this month; 0 gives 0).
  2. sigma = its yearly volatility by the study's equation 1 on daily simple returns: variance = 365 x the sum of (1 -
     d) d^i (r(t - i) - rbar)^2, d / (1 - d) = 60 days, rbar the mean under the same weights, the weights rescaled to
     sum to one over the days that exist; at least 60 known daily returns, otherwise the name is left out.
  3. weight = side x (0.40 / sigma) / S, S = the names in play with a known side and volatility.
- PRINTED AND CHOSEN: look-back and holding of 1 month are printed settings (12 months cannot be formed for most coins
  of the store); 365 instead of the study's 261 days a year because coins trade every day; the study's "excess
  return" is here the perpetual's own price change (its funding is charged by the engine, not used for the side); the
  minimum of 60 days and the rescaled weights are ours; the kernel's gross cap of 1 never binds by the counts.
- What it is in this arena: coins move together, so in some months all names are on one side (net up to 0.47 of
  equity): at times it is one bet on the whole market. Its average net is 0.030 (S1 holds).
- Cost drag and what it needs. The targets change by 0.354 of equity a month (counts), 0.5% of equity a year in costs:
  a drag of about 0.03. It needs about 1.64 before costs, from about 26 decisions on coins that share most of their
  moves; the study's figure over 58 diverse instruments is about 0.87 (5.0 (d)).
- Its relatives in this record: gen001_tsmom_long_flat (BTC and ETH, long or flat by the 28-day return, sized by
  volatility: Sharpe 1.740 on DEV, 0.830 on the held-back years) and gen000_voltarget_trend_ls (BTC and ETH, long or
  short by the side of a 50-day average, sized by volatility: 1.453 and 0.384). P2 is neither: thirty coins, long and
  short, monthly, each coin by its own month. They say what to expect of the kind: a good DEV figure halved or worse.
- Regimes. It does not use the ranking of coins, so the reversal of 2022H1 does not hurt it as such: it gains where the
  market moves one way for months (late 2020 to April 2021; the falls of 2022H1) and loses at each turn (May and July
  2021 as I remember them). S3 asks for all three calendar-year parts.
- Kernel language: the rule would need a kernel change (no calendar month; a volatility with a 60-day centre of mass
  reaches past the 90-day look-back limit); a relative (30-day return, plain volatility) could be written for top30.
- My estimate that it clears S2: about 1 in 15. For it: strong published support, almost no cost, and the months I
  remember as long one-way moves. Against it: a single reading of about 26 months of what is mostly one bet.

### 5.3 G1 kp042_g1_t_distance_pairs (arena T): PAIRS OF COINS THAT MOVED ALIKE (the second assistant's)
In one sentence: every ten days find the 20 pairs of coins whose prices ran closest together over the last twenty days,
and for ten days bet, each time one coin of a pair is ahead of the other by two of its usual gaps, that the gap closes.

- Source. Fil and Kristoufek (2020), "Pairs Trading in Cryptocurrency Markets", IEEE Access 8, 172644-172651: 26 coins
  priced in BTC on Binance, 2018-01-01 to 2019-09-30, hourly bars, 20 days of formation, 10 of trading, one hour's lag.
  "Following Gatev et al. [8], we then pick the top 20 pairs that minimize this metric, indicating that their price
  movement is the most similar." "we short the spread when its normalized value exceeds 2 and close the position once it
  crosses zero or at the end of trading."
- Printed results of this form after 30 bps a trade: 3.10% a month, Sharpe 4.1, a pair held 5.6 days, 47.67% of the
  trades won; before costs 5.60% a month, Sharpe 8.0. AGAINST IT in the study: the t of its mean is 1.5, not
  significant; pairs drawn at random earned a Sharpe of 2.4 after costs; at daily bars the rule lost.
- THE RULE (its items 3, 4, 7; ruling 2). Block b = 0, 1, ... has its first formation hour t0 at hour 240 b; hour 0 is
  the first hour of the arena's span (from the masks, 2020-05-01 00:00).
  1. Coins: the names other than BTCUSDT in play and with a close at every one of the 480 formation hours t0 .. t0 +
     479. P_i(t) = log(close_i(t) / close_i(t0)).
  2. For every two of them SSD = the sum over those hours of (P_i - P_j)^2, sigma = sqrt(SSD / 480); pairs with sigma <=
     1e-12 are skipped. The K = min(20, number of pairs) pairs with the smallest SSD, ties in the order of the names.
  3. At the close of each hour t from t0 + 480 to t0 + 718, z = (P_i(t) - P_j(t)) / sigma. A pair without a position: z
     > 2 opens short i, long j, z < -2 the mirror, only if both coins are in play then. A pair with one is closed when z
     is at or past 0 or a coin of it is out of play; it may open again at a later hour. At t0 + 719 all are closed.
  4. Weights: the plain sum of the legs, 1 / (2K) = 0.025 of equity each, traded at the next open (the study's lag).
- PRINTED: the bars, 20 and 10 days, 20 pairs, 2 and 0, the lag. ITS CHOICES (item 4): P set to 0 at t0; sigma around 0;
  a pair's stake 1 / K whether open or not; hour 0; the eligible coins; closing when a coin leaves. Closes in USDT give
  the spreads of prices in BTC exactly. OPEN IN ITS TEXT, settled here: question 13; legs are summed as whole numbers.
- What it is in this arena: long and short in equal parts at every hour, on average 10 coins and 0.42 of equity gross.
  It earns when similar coins come back together and loses, without a stop, to the block's end if not.
- Cost drag and what it needs. The weights change by 0.216 of equity a day, about 79 a year: about 10% of equity a year.
  At a yearly volatility of perhaps 8 to 12% (REMEMBERED sizes) the drag is about 1 (made-up worlds with nothing
  planted, the engine's re-trades included: 1.3). To clear 1.611 it needs about 2.7 before costs.
- Regimes. It needs coins that swing around each other; single coins running away hurt it (early 2021, May 2021 and
  2022H1, as I remember them), and S3 asks for all three years. Kernel language: it cannot be written for unit top30 (no
  pairs of names, no state per pair): it would need a kernel change.
- Relatives in this record (its item 8): gen012 G1 (coins stretched two spreads from BTC, faded for a day: -5.208) and
  gen002 resid_reversal (a weekly rank book on last week's leftover move: -1.566); neither pairs coin with coin by
  distance or holds until zero is crossed. gen001_relmom_pair (BTC against ETH) followed the stronger one.
- My estimate that it clears S2: about 1 in 25. For it: a large printed effect in this market, at this speed. Against
  it: the study's t of 1.5; the two rules of this record that bet on such gaps closing lost (above); a drag of about 1.

### 5.4 G2 kp042_g2_t_ma_crossover (arena T): FIVE DAYS AFTER TWO AVERAGES CROSS (the second assistant's)
In one sentence: when a coin's two-day average crosses above its 25-day average hold the coin for five days, when it
crosses below hold it short for five days, and hold nothing the rest of the time.

- Source. Hudson and Urquhart (2021, online 2019), "Technical trading and cryptocurrencies", Annals of Operations
  Research 297, 191-220: Bitcoin, Litecoin, Ripple and Ethereum, daily, 2010-07-18 to 2017-12-31 and, out of sample, to
  2018-06-30. "MA4: If MA_t(p) moves up at least x percent above MA_t(q) and remains so for d periods, go long for k
  periods, and then neutralize the position. If MA_t(p) moves down at least x percent below MA_t(q) and remains so for d
  periods, go short for k periods and then neutralize the position." 2/25/0/1/5 (p, q, x, d, k): Ethereum's in Table 9.
- Printed result: out of sample a Sharpe of 1.1900 before costs. AGAINST IT in the study: it is the best of 14,919 rules
  on one coin; Bitcoin's two best lost in that half year; signals to sell were weak on average.
- THE RULE (its items 3, 4, 7; ruling 4). At every daily close D (the close of the 23:00 bar), per coin, in this order:
  1. Not in play, or without 26 known daily closes (D - 25 .. D; known: section 4): dir = 0, timer = 0.
  2. Else the timer first: if it runs it goes down by one, and at 0 dir becomes 0.
  3. Then the crossover, MA(p) = the plain mean of the last p closes: MA(2) at or below MA(25) at D - 1 and above it at
     D: dir = +1, timer = 5; at or above, then below: dir = -1, timer = 5 (an opposite crossing turns the holding).
  4. The weight at every hour t from that close to the next: dir / N(t) for a name in play at t, N(t) the names in play
     (BTCUSDT among them), else 0; traded at the next open, so a crossing holds its coin for five days.
- PRINTED: 2, 25, 0, 1, 5; daily; long and short. ITS CHOICES (item 4): days end at 00:00 UTC; what a crossing is at x =
  0; an opposite crossing starts anew; equal parts over all names in play. OPEN IN ITS TEXT, settled here: "26 closes"
  is q + 1 (21 and 31 at the corners); question 15; a coin new in play uses the history it has from before.
- What it is in this arena: on average 8 coins and 0.27 of equity gross. The coins cross together: its net is -0.008 on
  average (S1 holds), but up to 0.83 of equity at times (question 16).
- Cost drag and what it needs. The weights change by 0.138 of equity a day, about 50 a year: about 6% of equity a year.
  At a yearly volatility of perhaps 15% (REMEMBERED sizes) the drag is about 0.4 (made-up worlds with nothing planted:
  0.3). To clear 1.611 it needs about 2.0 before costs.
- Regimes. Good when a crossing starts a run (late 2020, May 2021, the falls of 2022H1, as I remember them), bad in
  months that swing around the average. Kernel language: a close relative (two averages, lag, hold, weights of 1 / 30)
  could be written for unit top30.
- Relatives in this record: its list names gen006 (timing of BTC and ETH, best 0.339) and the weekly momentum ranks of
  generations 2 and 3. Nearer is gen000_sma_cross_ls (BTC and ETH, always long or short by a 20-day against a 100-day
  average; stopped for too few changes of direction, 16 where 20 were needed, and never read). G2 is not it: thirty
  coins, other windows, a holding that ends five days after the crossing (question 17).
- My estimate that it clears S2: about 1 in 20. For it: about 1,500 separate holdings, a rule that held in its one
  reading out of sample. Against it: evidence of one coin and half a year, before costs; the trend rules of this record
  that reached the held-back years lost half or more of their DEV figure there.

### 5.5 G3: the second assistant's third slot
- Empty: its list files two rules. A run of it raises NotFiled, and the runner logs it "not_filed" (it does not count).

## 6. The controls, the late copy and the corners

- CONTROLS (rule 7). C-P1: P1's decisions (those with a full learning window), names, shares, hold and span, sorted on
  the past 21-day return (the study's own momentum comparison): the learned combination taken out. C-P2: the study's
  own, "always being long (replacing sign with a 1)": P2's names and sizes, all long. C-G1 (its item 9; the study's
  "Random"): G1 with K pairs drawn from the eligible ones, listed in the order of the names, without replacement: one
  numpy default_rng(42) for the run, one call choice(number, size=K, replace=False) a block, in block order. C-G2 (its
  item 9): the same holdings, always long, |w|.
- THE LATE COPY (S5): W_late[t] = W[t - 720] where the name is in play at t, else 0 (name by name, so a late pair of G1
  may hold one leg alone: average net -0.003).
- THE CORNERS (S6), 0.8 and 1.2, whole numbers rounded half up, windows at least 2 days. P1: indicator windows 3 -> 2
  and 4, 5 -> 4 and 6, 9 -> 7 and 11, 10 -> 8 and 12, 12 -> 10 and 14, 14 -> 11 and 17, 20 -> 16 and 24, 21 -> 17 and
  25, 26 -> 21 and 31, 50 -> 40 and 60, 100 -> 80 and 120, 200 -> 160 and 240; M 21 and 31 decisions; a decision every
  6 and 8 days from the first Monday; a share of 0.16 and 0.24 a side. P2: look-back and holding of 24 and 36 days from
  the first decision, centre of mass 48 and 72 days, target 0.32 and 0.48. G1 and G2 as their text files them: 384 h of
  formation, 192 h of trading, 1.6 spreads and 576, 288, 2.4 (20 pairs at both); p, q, k of 2, 20, 4 and 2, 30, 6. The
  same weights at twice the costs are read from the rule's own row.

## 7. The engine and the scoring (studies/kp042/g13_eval.py; copied from g12_eval)

- The kernel's universe engine, omr.engine.run_block_u, called as generations 9 to 12 called it (g13_eval.run_engine),
  over grid rows DEV start .. DEV end, the target at row j being W[j - 1]; rebalance band 0.01 with the trade-all
  rule, liquidation at 2.5% of gross, the forced close of an unusable bar: the engine's, untouched. 12.5 bps per side
  on every change of every name; the same weights at twice the rate and at zero. Funding as stored.
- The readings of one evaluation: as generation 12, and at how many of P1's decisions no slope was above zero.
- The engine check of every evaluation: the independent units-and-cash computation (g13_eval.indep_engine); a largest
  per-row difference of 1e-9 or more, or other rebalance events or liquidation flags, make the evaluation VOID.
- COPIED AND CHANGED (each file's docstring says what). g13_panel: g12_panel but for the made-up worlds; g13_eval:
  g12_eval with the span by run and the decision rows among the cuts; g13_run: g12_run with this round's names, order
  and spans; g13_harness, g13_counts: ported; g13_precheck: A and B ported, C and D new; g13_signals: hold, late copy
  and rounding copied, the rest new; g13_synthetic_tests: T6 to T9 ported, the rest new.
- ADDED IN STAGE 1b, below version 1's last line. g13_signals: first_hour, _distances_impl, _pair_states_impl,
  build_pairs, _crossover_impl, build_crossover, and params_for and build, which hand P1, P2, C-P1 and C-P2 to version
  1's own; g13_eval: _hour_zero, pairs_check, crossover_check and hold_check (the same); g13_panel: four made-up worlds;
  g13_run: nothing (sha256 7063508267b5...). Version 1's functions are byte for byte the same (14.4).

## 8. The DEV cut, the truncation test, the hold check and the synthetic tests

- THE TRUNCATION TEST (every evaluation): cuts at the first and last row of every DEV month, at 22:00 and 23:00 UTC of
  its last day, at 300 random DEV rows (numpy default_rng([20261223, 13, 0])), at every entry from flat and, new, at
  EVERY DECISION ROW of the evaluated book (LESSONS 131). At each cut everything is rebuilt from the tables cut there
  (P1 learns again), and every weight up to the cut must equal the full run's bit for bit, by name. For G1 and its
  control "every decision row" is the first and last trading row of every block, for G2 and its control every seventh
  daily close from 2020-04-30 23:00 (ruling 6; the log counts these rows as their decisions): 544 cuts for G1,
  554 for C-G1, 507 for G2.
- THE ROW-LEVEL CHECK (every evaluation). P1, P2, controls: every row recomputed from the last decision's target and the
  masks up to it. G1, G2, controls: every row recomputed from the closes and the names in play alone by code written
  apart from the builders (a pair's openings and closings by searching its z series; dir in closed form from the last
  crossing), bit for bit. A failure of either check: VOID.
- THE SYNTHETIC TESTS (g13_synthetic_tests.py; made-up worlds only; its docstring holds every band, written before the
  tests ran; the sizes were set on other seeds, 14.3). T0: the indicators, the volatility, the elastic net, the
  learning, G1's pairs and G2's timer against slow versions or by hand. T1, planted effects: S2 cleared and the control
  beaten by 1.000 after AND before costs: "combo" (two indicators together set the next week, neither the 21-day return)
  and "turned" (a coin above its 20-day average falls back) for P1, "trend" (each coin drifts one way for months) for
  P2, "pairs" (what sets similar coins apart comes back) for G1, "cross" (a coin drifts on for the week after its
  averages cross) for G2. T2, twenty worlds with nothing planted: mean before costs within 0.5 of 0, mean after within
  0.5 of minus the drag the turnover implies, S2 in at most 2 of 20. T3: the truncation test passes the honest books and
  catches planted leaks. T4, the alignments (LESSONS 148): a copy that knows what it must not clears S2 in at least 4 of
  5 worlds, the correct book in at most 1: P1 learning from the RUNNING week in "flip" (six indicators, signs drawn anew
  every week); in empty worlds P2 and C-P1 held one decision EARLY, G1 with pairs chosen by the TRADING hours to come,
  G2 held one day EARLY; and P1 with the ranks of the week's END loses in "turned", where P1 wins. T5, the effect the
  other way round: P2 in "revert" (half of a month's move is undone in the next), G1 in "apart" (what sets coins apart
  grows), G2 in "fall" (a crossing is given back): below 0 in each of three worlds, mean at most -1.0; "wild" (one coin
  with ten times the volatility): its share of P2's risk between 0.5 / S and 2 / S (S names). T6 to T9: the screen,
  determinism, the gate and the order, the whole run end to end on two worlds.

## 9. The screen (KP-040 rule 8, unchanged), as functions in g13_eval

Every number at three decimals, as printed.
- S0: the kernel's count of changes of direction over DEV at least 20, and the run at the arena's cost not liquidated.
- S1: |average net over the span| <= 0.200.
- S2: the Sharpe after costs over the span >= the floor (P1 1.840; P2, G1 and G2 1.611).
- S3: every calendar-year part of the span above 0.000 (P1: 2020+2021 and 2022; the others: 2020, 2021, 2022).
- THE FIRST BAR = S0 to S3, from the rule's default row.
- S4: the rule's Sharpe minus its control's >= 1.000 AFTER costs AND BEFORE costs. S5: the late copy's Sharpe < 0.5 x
  the rule's. S6: the same weights at twice the costs, the 0.8 corner and the 1.2 corner each above 0.000. S7: the
  coordinator's reading.

## 10. The budget and the order (g13_run.py enforces both)

- First readings, each once: P1, P2, G1, G2; then G3 is logged "not_filed" and does not count.
- Follow-ups: the rules whose default clears S0 to S3, in DESCENDING order of their Sharpe after costs (ties in the
  order above), each in turn: control (S4), late copy (S5), twice the costs from its own row, corner 0.8, corner 1.2
  (S6), stopping at its first failed item. At most 14 evaluations; the 15th is refused. Nothing is re-run. Four first
  readings and two rules followed in full make 12; a third rule would meet the cap after its late copy (T8r).
- The outcome: UNRESOLVED_FAULT if any due row has no reading, even beside a rule that clears everything; else PASS if
  a rule clears S0 to S6; else UNRESOLVED_BUDGET if the cap is reached with a follow-up due; else CLOSED.

## 11. Stage 2: what it runs, what it writes; the gated files

- From the project root, after the freeze, by the coordinator, once:
      .venv\Scripts\python.exe -I studies\kp042\g13_run.py --plan-sha256 <sha256 of this file> --all
      .venv\Scripts\python.exe -I studies\kp042\g13_run.py --plan-sha256 <...> --summary
- THE GATE (as g12_run). Every call refuses unless: the sha256 of this file equals --plan-sha256; section 12 holds at
  least 200 non-space characters besides every line of the form "<token> <64 hex>"; the kernel's recomputed hash equals
  the lock's stored value and this file holds the line "kernel_combined <that hash>"; the sha256 of each gated file
  stands on a line of its own as "<file> <sha256>"; the run log's chain verifies; the truncation test has its 300
  random cuts. The gate is checked again after every evaluation.
- THE GATED FILES (the coordinator adds their hashes and the kernel line at the freeze): g13_panel.py, g13_signals.py,
  g13_eval.py, g13_run.py (all in studies/kp042).
- Writes: studies/kp042/g13_run_log.jsonl (one chained row per evaluation) and studies/kp042/g13_summary.json. No row
  of data is ever printed. Test switch (stage 1 only): --test-world KIND:SEED --test-dir DIR, DIR under the system's
  temporary folder. Memory floor: 1,000,000 KB physical and 4,000,000 KB commit. Time on real rows: 14.6.

## 12. The coordinator's rulings

Frozen at 10:12 on 2026-12-23 (local time), on version 2 of this plan. At the freeze nothing of the study had been read:
no score of any rule on real rows had been computed, printed or saved, and no run log existed. What ran on real
rows before the freeze: the list of section 14 and the independent reader's comparisons of names, sides, weights
and dates. Where this section and the text above differ, this section holds.

RULED:

1. THE JOINT LIST, in its registered order: P1, P2 (this side's), G1, G2 (the second assistant's,
   notes/gen013_published_gemini.md, filed at 07:22 on 2026-12-23, blind to this side's list, coded word for word).
   G3 is empty. Mechanisms: a learned ranking of the coins (P1); each coin's own trend (P2, G2); two like coins
   that drift apart and back (G1). At most two of one mechanism: all four stand. None is a rule already run, its
   mirror, or one of them with only its parameters changed. The relatives in this record are named: of P2,
   gen001_tsmom_long_flat (1.740 on DEV, 0.830 on the held-back years) and gen000_voltarget_trend_ls (1.453, 0.384);
   of G2 the same two and gen000_sma_cross_ls (20- and 100-day averages; too few trades, never scored), all on BTC
   and ETH alone; of G1 generation 12's G1 (-5.208). If P2 or G2 passes, the human hears the first four numbers with it.
2. THE SOURCES, with the addresses opened (rule 3 (a)). P1: www.cambridge.org/core/services/aop-cambridge-core/
   content/view/S0022109024000747 (FULL TEXT) and the article's supplementary file S0022109024000747sup001.pdf
   (Appendix A). P2: fairmodel.econ.yale.edu/ec439/jpde.pdf (pages 228 to 236); Liu and Tsyvinski (2021) at
   econpapers.repec.org, RePEc:oup:rfinst:v:34:y:2021:i:6:p:2689-2727 (ABSTRACT ONLY). G2:
   link.springer.com/article/10.1007/s10479-019-03357-1, opened by the second assistant and again for the
   coordinator: the definition of MA4, the code 2/25/0/1/5 as Ethereum's rule and its 1.1900 for January to June
   2018 (before costs, as far as the text says) are printed as filed. G1: ieeexplore.ieee.org/document/9200323,
   opened in full by the second assistant's helper, whose quotations and tables stand in its log; the page refused
   the coordinator's reader, so this side has checked the abstract only.
3. Question 1, the elastic net: as written, both points. Checked in the text (page 3128): equation 10 is printed
   without a restriction; its estimates are those "for which theta_j is not 0 or theta_j = 0", and the forecast is
   obtained "by averaging all univariate forecasts with theta_j > 0". The other reading (slopes held at or above
   zero inside the fit) would change 73 of 970 held names, none to the opposite side; it is not run.
4. A look-ahead in the studies' own tests (rule 3 (e)). P1: the study removes the 1% most extreme returns by cut-offs
   of 0.5% and 99.5%, so a coin whose next week turned out extreme leaves its test (its Table 6: median Sharpe
   ratios of 1.23 to 1.43 whatever the treatment), and trades at the price its signal ends on (with one day in
   between the median falls from 1.46 to 1.24); here no return is removed and the trade is at the next open. P2: none
   found. G1: its 26 coins had to trade through its whole sample, which favours survivors; here the thirty coins
   are those of each month. G2: its rule was picked as the best of 14,919 on the years to 2017 and then tested on
   six months of 2018.
5. What speaks against G1 in its own study, for the record: at the hourly frequency the mean return is not
   significant (t 1.5), randomly drawn pairs also earned (1.97% a month against 3.10%), and the daily version lost.
   Admissible all the same: the authors report 3.10% a month after 30 bps a trade.
6. G1's HOUR. The study trades one hour after the signal; the second assistant's exact signal (its item 7) trades at
   the next open, which is the moment of the signal's own close, and governs. A rule that fades hourly moves can
   gain from that. RULED: if G1 clears S0 to S6 it gets one further reading, outside the cap, with every weight one
   row later; if S2 or S3 fails there, the human is told that first and the coordinator advises against the trial.
7. G1's CONTROL rests on one draw of random pairs. If G1 clears S0 to S6, the control is read with nine more draws
   (default_rng(1) to default_rng(9)), outside the cap, and the mean margin is told beside S4's.
8. G2's d. The study's list of values for d runs from 1 to 5; it has no 0. So d = 1 is the day of the crossing
   itself, as coded. On real rows 182 of 1,512 crossings are undone at the next daily close.
9. ONE COIN IN ONE MONTH. The coin LUNAUSDT lost nearly all its value in the second week of May 2022, a public fact.
   P1's book holds it at 8.3% of equity then, P2's 1.0%, G2's late copy 3.45% and G1's control 2.5%; no side was
   looked at. The kernel's engine re-trades the whole book when a name drifts by 0.01 of equity, so a fall of that
   size costs a long, or pays a short, several times the position: this one coin can decide the 2022 part of S3 and
   move S2 by about 1. RULED, before anybody has looked: a rule that clears S0 to S6 gets one further reading,
   outside the cap, by the same engine and costs, with LUNAUSDT at 0 from 2022-04-30 23:00 UTC on in the rule, its
   control, its late copy and its corners. If any of S2 to S6 fails there, the human is told first that the pass
   hangs on one coin, and the coordinator advises against the trial. A rule that fails is not excused by it.
10. The further readings of rulings 6, 7 and 9 decide nothing by themselves: rule 9 of KP-042 stands, a rule that
   clears S0 to S6 is put to the human, with these words beside it. Their few lines of code are written and read
   independently only if they fall due.
11. THE LEARNED PART OF P1. Where no slope is above zero P1 is the plain mean of its 28 forecasts (the study's
   equation 9). If that is so at more than half of P1's decisions, its result, pass or fail, is told as that of the
   plain average and not of the learned factor. The runner's row carries the count.
12. SEEN, NOT USED: the preprint of section 5.0 (claims for trend rules, 2022 to 2024). If P2 or G2 clears the screen
   the human hears that first, and that a counted trial of it would not be blind.
13. THE PRICE OF A PASS. P1, P2 and G1 cannot be written in the kernel's language; of G2 only a close relative can. A
   counted trial of the rule as read would need a change of the kernel first (his approval, a re-key, new
   calibrations, an audit), then the trial itself (M to 7, the bar to about 1.76). The human is told that price with
   a pass, before he decides anything. Questions 13 to 17: 13 accepted, all three; 14 as ruling 7 says; 15
   accepted; 16 for S7 (ruling 17); 17 as ruling 1 says. The one test changed after its result (14.3: the cuts at
   which two planted leaks of G1 are looked for) is accepted: neither the band nor the code moved.
14. THE INDEPENDENT READING, in two parts, by one worker that had not written the code: no error in the code. Its own
   versions, written from the texts before it read the functions, hold the same names on the same sides at every
   decision of P1, P2, their controls and corners on real rows, and the same weights in all 1,315,249 name-hours of
   G1, G2, their controls and corners. Every price after a row changed at random (93 rows of the real store, 554
   rebuilds): no weight up to the row moved. Costs, funding sign, the delay of one row, spans, floors, parts, order,
   cap, outcomes and gate: right. Two blocking points and seven should-fix points, all settled by rulings or by
   corrections of the plan's text, with no change of a rule.
15. THE COORDINATOR'S OWN CHECK: g13_signals.py read in full, and every line in which g13_eval.py, g13_run.py and
   g13_panel.py differ from generation 12's. P1 at decision n learns from the weeks that end at decisions n - 25 to
   n, each paired with the ranks at its own start; P2 uses the month that ends at the decision; G1 chooses its pairs
   from the 480 hours before a block and moves them by the closes up to the hour; G2 uses daily closes up to the
   day; the weights of a row are traded at the next open; no weight uses a later row.
16. WHAT THIS SIDE LOOKED AT AND DROPPED. Caporale and Plastun (2020), Financial Markets and Portfolio Management 34,
   251-266 (FULL TEXT): Tables 4 and 5 count the same number of trades for the trade on the day itself and for the
   trade on the day after (49, 38, 58 and 46, 39, 57), so the day's own trades seem to be taken only on days already
   known to end far from the average, and no costs are charged. By abstracts or summaries: Grobys, Ahmed and
   Sapkota (2020), long or cash above the 20-day average (long only; the authors' second study found no average
   gain); Caporale and Plastun (2019), the Monday effect in Bitcoin (the authors: most results are not different
   from random ones). Pairs trading was first dropped by this side on its abstract alone and told to the human as
   earning at 5 minutes only; the second assistant read the full text, the hourly version earned as well, and the
   human has been told of the mistake.
17. For S7, should a rule reach it: P1's study covers the years of this screen, so a pass is partly foreseen; equal
   halves of equity do not prove that P1 carries none of the market; P2 holds every name on one side in some
   months and G2 up to 0.83 of equity at times, so a pass of either may be one or two long moves of the whole
   market; P1, P2 and G2 follow what has moved, the kind
   of rule that read above zero on DEV before and then scored -0.531 to 0.830 on the held-back years; with four
   rules read, the best of them is flattered by the choice.
18. The readings are run ONCE, by the coordinator itself, in one call for the whole order, then the summary.
   Nothing is re-run. A row without a reading decides nothing. The run log is committed at the close and the hash
   of its last row goes into the record. Nothing is changed after this line.

THE GATED FILES AT THE FREEZE (sha256), and the kernel:

g13_panel.py 9250dd55fc9e71fcb152bc29829bb8d618ef1d5c02bb32485a554e02ca869df2
g13_signals.py 2112f6c8dfc214834aebd012998b77c4d3c3cdbccde432d99ce291b3c5c3c4df
g13_eval.py 24a6c872beee10e0c54e5b0bc919fbc0bec8bded4f5a98837a1c9e5d47c5da69
g13_run.py 7063508267b5357248be5e64501d419a8361adebf4f566ca1e86107b9cc35d8d
kernel_combined d09812fdec752a17c0bab0933b9084c16d2d8bc727f1374020e6204e31dcfb07

## 13. Questions to the coordinator, each with a proposed answer

ANSWERED in stage 1b, all as proposed: 1 the elastic net as written: returns not divided by their spread, slopes free
(equation 10 is printed without a restriction); 2 cci by the decision day's own average; 3 rsi, Bollinger bands and EMA
as coded; 4 the 26 weeks just before the decision; 5 ranks over the whole range; 6 P1's family over P1's span; 7 C-P1 at
P1's decisions, 60 known returns also at the corners; 8 P2's small positions accepted, the count CORRECTED: a position
of at most 0.01 of equity whose name leaves play stays in the engine's book until its next trade if nothing larger
changes on that row: 0 times at P2's default, at most 30 and 5 at its corners (70 and 64 were all names that left play);
9 the 12% is checked; 10 you add what you found on look-ahead faults in the studies of P1 and P2; 11 for S7; 12 the
owner hears of the preprint if P2 passes.

NEW (G1 and G2):
13. G1, three readings of its text. (a) An hour that closes a pair does not open it the other way, even if z went from
    above 2 to below -2 in that hour (its chain of "elif"); it may open at the next. (b) K is counted after the pairs
    without spread are skipped, and no least number of names is asked (no block has fewer than 10 coins). (c) The late
    copy is masked name by name, like every late copy, so a pair may be held by one leg. PROPOSED: accept all three.
14. C-G1 is ONE random draw: its Sharpe carries luck of its own, and S4 rests on it. PROPOSED: keep it as filed; if S4
    is decided by little, say so under S7.
15. G2: a coin out of play for some hours between two daily closes gets its holding back when it returns; its timer is
    touched at daily closes only. PROPOSED: accept, as "0 otherwise" reads.
16. G2's net is up to 0.83 of equity on one side at times; S1's average hides that. PROPOSED: for S7, like P2's.
17. Its list does not name gen000_sma_cross_ls (5.4). PROPOSED: your ruling 1 stands; I only complete the record.

## 14. What stages 1 and 1b ran (record)

14.1 Written: this plan; studies/kp042/: eight code files, README.md and four outputs, all made on the final files.

### 14.2 Run on real DEV rows (the complete list; nothing else touched a stored row)
- Stage 1: g13_counts.py three times, g13_harness.py twice, every part of g13_precheck.py once, D_default twice. Stage
  1b: g13_counts.py and g13_harness.py twice, every part of g13_precheck.py once, all on the final files but the first
  counts; and scratch scripts: the hashes of the ten books of P1, P2 and their controls under version 1's and the
  present g13_signals.py (the present one also with one library thread); P2's small positions left standing (answer 8);
  the time of 25 cuts of G1, C-G1 and G2 with their row-level checks.
- All of it printed counts, differences, hashes, times or "equal", never a return; no git command that writes, no
  network. g13_run.py was NOT run on real rows: a test calls its entry point once with this plan (T0t), and it refuses
  at the gate before any row is read.

### 14.3 Changes made after made-up results or a count (no reading existed)
- No rule was changed after anything. The sizes of the made-up worlds were set on seeds no test uses. Stage 1: "flip"
  first turned its signs round every second week, a steady reversal that P1 rightly learned; they are now drawn anew
  every week and its drift falls on the Monday; the planted sizes became smaller where P1 won too easily and larger
  where P2 stood near its floor or lost little. Stage 1b: what sets coins apart comes back in 96 hours in "pairs" (48
  and 240 were tried), with a spread of 2% (1%), and grows by 0.4 of its pace in "apart" (0.8); a crossing carries 7%
  (6%).
- ONE TEST WAS CHANGED AFTER ITS RESULT: two of G1's planted leaks were first looked for at every fifth of its block
  rows, and 13 and 4 of 31 cuts showed them where half must: every second such row is a block's last, where the book is
  flat whatever it reads. They are now looked for at first trading rows and at 25 random trading hours: 24 of 26 and 22
  of 25 show them. The code and the band stayed. No other band or test was changed after a result; most groups also ran
  while the code was written, on the seeds and bands they now have. T7 failed once because the test file, whose hash
  stands in every row of its logs, was edited while it ran; nothing else in the two logs differed.

### 14.4 The engine check and the pre-checks (g13_harness_stage1.json, g13_precheck_stage1.json): PASS
- Engine check: ten fixed patterns (two new ones move as G1's and G2's books do), 218,880 rows, 30,340 rebalance
  events: largest difference 8.9e-16, events and liquidation flags identical. A: the kernel's own in-play matrix equals
  the study's on 1,643,400 cells, the alts on as many; the kernel's own runs of the patterns equal the study's: largest
  difference 0.0, the same events.
- B: the masks rebuilt at 1,192 cuts, every cut the truncation tests of the eight books, their late copies and corners
  will use (389 to 572 each): 6.0 billion cells, 0 differ.
- C: P1, C-P1, P2 and C-P2 rebuilt from data cut at every decision row of P1 and P2 and at 20 random rows (624
  rebuilds), their corners and late copies at every decision row of their own (454); G1, C-G1, G2 and C-G2 and the
  corners and late copies of G1 and G2 at every row that ruling 6 names, the first four also at the 20 random rows
  (1,424 rebuilds): every one the same bit for bit; the row-level checks of all of them pass on every row.
- D: slow references written apart, by the same author. P1 and P2: 270,340 indicator values, largest difference 1e-13;
  no rank differs; the same names on the same side at every decision of both rules, controls and all corners. G1, C-G1,
  G2 and C-G2 (the filed text read hour by hour in plain Python), defaults and both corners: 297,792 rows, 0 differ by
  more than 1e-12.
- P1, P2, C-P1 AND C-P2 UNTOUCHED: a script finds the 37, 39 and 37 functions of version 1's g13_signals.py, g13_eval.py
  and g13_panel.py byte for byte in the present files; their ten books built on the real store with version 1's
  g13_signals.py (sha256 eda1f9bd0b67...) and with the present one: weights, targets and decision rows bit-identical.

### 14.5 The synthetic tests (g13_synthetic_stage1.json; made-up worlds only, no number here is a reading): 124 of 124
- P1 and P2 with the numbers of version 1. T0: indicators 5e-14, volatility 6e-16, elastic net 2e-16 on its conditions,
  learning 5e-18. T1, after costs: P1 4.579 in "combo" against 0.957 for C-P1, 6.764 in "turned" against -5.865; P2
  6.419 in "trend" against 0.485. T3: every leak caught at every cut tried. T4: P1 on the running week 2.7 to 3.7
  against -0.4 to 0.3; one decision early P2 4.5 to 5.1, C-P1 14.5 to 16.0. T5: P2 -3.0, -3.1 and -2.4 in "revert".
- G1 and G2. T0: 0 rows differ from the slow reference on four worlds (in one the 20th and 21st distance are equal in 53
  of 78 blocks). T1: G1 5.259 after costs (6.756 before) in "pairs" against 1.294 (2.001); G2 2.525 after costs (2.730
  before) in "cross" against 1.231 (1.354). T3: honest books pass at 223 to 302 cuts each, every leak is caught. T4: G1
  with the pairs of the hours to come 7.2 to 8.9 against -2.3 to 0.1, G2 a day early 5.4 to 6.9 against -1.6 to 0.7. T5:
  G1 -4.5, -3.4 and -3.2 in "apart"; G2 -5.6, -5.4 and -6.3 in "fall".
- T2, twenty empty worlds, mean before and after costs: P1 -0.439 and -1.032 (drag 0.594), C-P1 0.199 and -0.265
  (0.462), P2 -0.193 and -0.230 (0.037); G1 -0.316 and -1.616 (1.300), C-G1 0.041 and -0.822 (0.864), G2 -0.100 and
  -0.420 (0.321); S2 cleared in 0 of 20 by each. P1's -0.44 and G1's -0.32 are inside their bands but 2.3 and 2.4
  standard errors below 0; 34 and 60 more such worlds gave -0.03 (+- 0.12) and -0.02 (+- 0.09): chance. T6 to T9 pass;
  end to end: "trend" CLOSED after 7 evaluations, "pairs" PASS by G1 after 8.

### 14.6 Timing, and the state of the files
- Real store: 32 to 36 s to load. One evaluation: P1 (498 cuts) about 16 minutes, C-P1 9, P2 (389 cuts) 7, G1 6.5, C-G1
  6.3, G2 4.6 (cuts x seconds a cut on real rows): none of the new ones is near 15 minutes, so no cut is dropped. The
  four first readings about 40 minutes, every follow-up of two rules at most about 90 more; start with 5 GB of commit
  free (the floor is 4; parts of stage 1b met it while other programs ran, and were run again later). With
  OPENBLAS_NUM_THREADS=1 in the environment a process takes 450 MB of commit less; most of stage 1b's parts ran so. The
  study's code calls no routine of that library (only the slow references do): the ten books of P1, P2 and their
  controls are bit-identical with one thread and with eight.
- No study file changed after the checks (the outputs hold the files' hashes; README.md aside). No file here holds a
  non-ASCII byte, a CR or a path of a user's folder; no bytecode folder appeared under omr/ or tests/.
