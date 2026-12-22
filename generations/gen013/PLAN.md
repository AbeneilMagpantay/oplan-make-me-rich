# Generation 13 - PLAN version 1 (stage 1) (round 1: the published-evidence round, KP-042), 2026-12-23

Written before any reading: no Sharpe, return, profit or score of any rule on the project's real rows has been
computed for viewing, printed, saved or reported. What ran on real DEV rows in stage 1 is listed in section 14.2:
counts (positions, names, decisions, gross, net, missing history), the engine check and the pre-checks, which show
differences and counts only. Section 12 is empty for the coordinator. The second assistant's list was not opened.

## 1. Purpose and order

- What: a round in which every rule already stands in a study, with its numbers (KERNEL_PROPOSALS.md, entry KP-042,
  whose rules 1 to 10 bind this plan word for word). This side files two rules, P1 and P2 (section 5); the second
  assistant up to three (G1, G2, G3), blind to these. The joint list is frozen and read ONCE on DEV after costs
  against the screen of KP-040 rule 8, unchanged (section 9), at most 14 evaluations (section 10). Nothing is tuned:
  the studies' settings are used as printed; what had to be chosen is listed with its reason (5.1, 5.2).
- By whose decision: the human's words of about 01:30 on 2026-12-23, "i think we dont need data we just need studies
  or something that is proven or what and test or something on the internet, continue with gemini"; KP-042. The
  coordinator read the studies and wrote both rules down exactly; this plan carries them out and adds no third.
- Outside the sandbox and the ledger, as in generations 9 to 12: the kernel's loader, activity, freshness,
  membership, weight rule, engine and statistics are called from outside; the books are the study's own code.
- This is STAGE 1 (plan, code, counts, the engine check, the pre-checks, tests on made-up worlds). An independent
  reading of the code follows; then section 12, the freeze, and STAGE 2: the readings, once, by the coordinator.
- What a pass would mean (KP-042 rule 9): the best rule by DEV Sharpe is put to the human for ONE counted trial on
  the held-back years, its price told first (M to 7; the bar to about 1.76), with two plain words beside it: whether
  the study's own sample covers the first-screen years (P1: YES, the pass is partly foreseen; P2: no), and that the
  archive's terms exclude live trading on its data. If P2 passes he is also told of the preprint of section 5.0.
- What a fail would mean: no rule clears S0 to S6; the round is closed and nothing follows. A due row without a
  reading closes nothing (UNRESOLVED_FAULT), nor does the cap reached with a follow-up due (UNRESOLVED_BUDGET).
- My expectation, recorded before any reading: most likely neither clears the screen. My estimates that each clears
  S2: P1 about 1 in 8, P2 about 1 in 15 (reasons in 5.1 and 5.2).

## 2. What is read, and what is never read

- DEV only: hourly bars with open times up to 2022-06-30 23:00 UTC (the store's first bar is 2019-09-08; bars before
  2020-01-01 are history for the averages, the volatility and the membership only); funding settlements whose
  visible_from bar is at or before 2022-06-30 23:00; mark bars to the same hour (the engine's liquidation flag only).
- Through the kernel's own loader only: omr.datasets.load_raw(dataset, symbol, upto="dev_end", cache=False), then the
  study's own cut (g13_panel.load_table, as g12_panel) drops any row after 2022-06-30 23:00 BEFORE anything else
  touches the frame and, in strict mode (always, on real rows), raises if one arrived. Nothing is fetched.
- The books read the hourly close, high, low and quote volume (P1) or the hourly close alone (P2, both controls); the
  kernel's functions read trades, is_gap, quote_volume and the funding hours (activity, ranking, freshness) and the
  bars, funding rates and mark bars (the engine). Funding, mark, index and taker-buy volume are no signal.
- Never read: anything dated after 2022-06-30 23:00; ledger/returns/, ledger/trials/; the second assistant's list. No
  study file names a ceiling other than "dev_end" (T0f). omr.sandbox and omr.evaluate are never imported or run.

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
  Both studies trade all coins, so BTCUSDT is one of the names in play here (generation 12 left it out). The names in
  play are the rules' cross-section and the only names they may hold.
- THE ARENA'S SPAN (P2, C-P2): 2020-05-01 00:00 to 2022-06-30 23:00, 791 days; FLOOR 1.5 x sqrt(912 / 791) = 1.611;
  calendar-year parts 2020 (245 days), 2021 (365), 2022 (181). First decision 2020-04-30 23:00.
- P1's SPAN (KP-042 rule 8; P1 and every follow-up of it: C-P1, late copy, corners): from the day after its first
  decision with a full learning window. That is the 27th weekly decision (2020-11-01 23:00), so the span is
  2020-11-02 00:00 to 2022-06-30 23:00, 606 days; FLOOR 1.5 x sqrt(912 / 606) = 1.840; parts "2020+2021" (425 days:
  the 60 days of 2020 are under 120 and join their neighbour, as the code does) and 2022 (181).
- The runner holds both first days as constants (g13_run.T_SPAN_START_REAL, P1_SPAN_START_REAL) and computes them from
  the masks before every evaluation on real rows; another day is a fault, not a reading (T8q).

### 3.3 Arena E (kept for the second assistant's slots)

- ETHUSDT with a BTCUSDT leg, 912 days, floor 1.500, 7.5 bps per side: generation 12's code; no rule here uses it.

### 3.4 The counts (studies/kp042/g13_counts.py -> g13_counts_stage1.json; counts and times only)

- 152 crypto perpetuals with an active bar on DEV; 75 panel names; rows after the cut that reached the loader: 0.
  Names in play per hour over arena T's span: at least 11; BTCUSDT in play on all 18984 hours. The 75 names' bars: 0
  repeated, 0 missing inside their stored spans, 0 gap rows on DEV, 3549 unusable hours after their first active bars.
- P1: 113 weekly decisions from 2020-05-03 23:00 (Monday 2020-05-04); 87 with a full learning window. Names in play
  per decision 11 to 30, mean 28.1 (18.2 in the first half of 2020, 27.2 in the second, 30.0, 29.4 and 29.2 after). No
  week has fewer than 10 names with a return; over all weeks one name-week has none. No name in play has an unknown
  day at a decision, so the rule on known days (section 4) never bites there.
- History missing at P1's decisions (names in play without the L daily closes an average needs): 50 days: none ever;
  100 days: 9 of 3173 name-decisions (at most 3 names at one decision); 200 days: 677 of 3173, mean 6.0 names a
  decision (16.9 in the first half of 2020, then 10.1, 7.2, 1.3, 1.5), at most 13 at a decision with a book. Only
  sma_200d, volsma_200d, sma_100d and volsma_100d ever lack a value; the other 24 indicators never do.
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
  0.473 (all names on one side). On these counts S1 (an average net within 0.2) and S0's count (20) hold for P1 and
  P2. Every name in play at P2's decisions has at least 89 known daily returns and a return over the month: none is
  left out. 45% of P2's positions are at most 0.01 of equity (question 8).
- NOT counted, because it would say how well something fitted: anything P1 learns on real rows (slopes, chosen
  indicators, penalties, how often no slope is above zero).

## 4. The common construction of the books (studies/kp042/g13_signals.py)

- DAILY BARS, per name and UTC day, from the hourly bars: close P = the 23:00 bar's close; high H and low L = the
  highest high and lowest low of the day's usable bars; dollar volume V = the day's sum of quote volume. A day is
  known only if its 23:00 bar is usable and at most 4 of its 24 hourly bars are not.
- THE CROSS-SECTION at a decision row: the names in play there. With fewer than 10 the book is flat.
- THE HOLD (g12's whole-book hold): the target of a decision row stands until the next decision row; a name that is
  not in play any more goes to 0 from that row and stays there until the next decision.
- THE WEIGHT RULE (omr.upipeline.uweights: clip to [-1, 1], scale down to gross 1) is applied to every target.
- THE ENGINE'S BAND: the kernel's engine re-trades the whole book to its target whenever one name has drifted by more
  than 0.01 of equity: for P1 about four trades a week (made-up worlds, the decision among them), for P2 rarely.
- Rounding: half up. Everything a decision reads ends at its own row. Sums run in one fixed order, so that a rebuild
  from cut data gives the same bits.

## 5. The rules

### 5.0 The evidence, item by item (KP-042 rule 3), and what could bias this side

- (a) What was read. P1: FULL TEXT and online Appendix A, by the coordinator. P2: pages 228 to 236 of the article, by
  the coordinator; a second study only as an ABSTRACT. I read no paper (no network): every figure and quotation below
  is the coordinator's unless marked REMEMBERED.
- (b) Samples: P1's ends in May 2022, P2's in December 2009: both before 2022-06-30.
- (c) Exact enough to code: yes; each number that had to be chosen is in 5.1 and 5.2 with its reason, none from a
  return of the store's data.
- (d) Costs. P1's study reports results after costs (below). P2's pages state none; from its own figures: a t of 4.34
  over the 25 years of 1985 to 2009 is about 0.87 a year in Sharpe units; at the 12% yearly volatility the study
  gives for its average of positions sized at 40% (REMEMBERED; question 9) that is about 0.9% a month. Here such
  positions hold about 0.33 of equity, whose full round trip costs 0.25% x 0.33 = 0.08%: the effect per trade is about
  ten times the cost, well over twice.
- (e) The authors do not reject the rules at this speed or in large coins (P1: the 100 largest coins, below). A
  look-ahead fault: by the quoted text P1's portfolios of a week use parameters of a past window, and P2 sizes its
  positions by a volatility known beforehand, so the printed methods hold none; both studies trade at the price the
  signal ends on, here it is the next open. The coordinator, who read the texts, completes this item (question 10).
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
  weekly, 423 weeks. "At the beginning of each week, we rank cryptocurrencies on the CTREND signal and group
  cryptocurrencies into five portfolios." "The model parameters are estimated using a fixed rolling window of 52
  weeks, and these parameters are then used to predict returns for the following week."
- Printed results: long-short fifths 3.87% a week (t 5.19), Sharpe 1.94 before costs; the median over the authors'
  55,296 variants 1.34; after costs of 30 bps (long) and 40 bps (short) 2.90% a week (t 3.89); in the 100 largest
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
- PRINTED AND CHOSEN:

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
  over the past k months is positive or negative and go long the contract if positive and short if negative, holding
  the position for h months"; "The position size is chosen to be 40%/sigma"; equation 5: the portfolio is the plain
  average over the instruments available. Table 2, look-back 1 month and holding 1 month: t 4.34 over all assets (12
  and 1: 6.61); a Sharpe above one a year for the diversified 12-month version; costs: none stated on the pages read.
  Its sample ends long before the first-screen years: they are out of sample for it.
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
- Regimes. It does not use the ranking of coins, so the reversal of 2022H1 does not hurt it as such: it gains where the
  market moves one way for months (late 2020 to April 2021; the falls of 2022H1) and loses at each turn (May and July
  2021 as I remember them). S3 asks for all three calendar-year parts.
- Kernel language: the rule would need a kernel change (no calendar month; a volatility with a 60-day centre of mass
  reaches past the 90-day look-back limit); a relative (30-day return, plain volatility) could be written for top30.
- My estimate that it clears S2: about 1 in 15. For it: strong published support, almost no cost, and the months I
  remember as long one-way moves. Against it: a single reading of about 26 months of what is mostly one bet.

### 5.3 G1, G2, G3: the second assistant's slots

- Empty. A run of one raises NotFiled, and the runner logs it "not_filed" (it does not count). They are coded only
  after the coordinator says that the two lists may be read together.

## 6. The controls, the late copy and the corners

- CONTROLS (rule 7). C-P1: P1's decisions (those with a full learning window), names, shares, hold and span, sorted on
  the past 21-day return (the study's own momentum comparison): the learned combination taken out. C-P2: the study's
  own, "always being long (replacing sign with a 1)": P2's names and sizes, all long.
- THE LATE COPY (S5): W_late[t] = W[t - 720] where the name is in play at t, else 0.
- THE CORNERS (S6), 0.8 and 1.2, whole numbers rounded half up, windows at least 2 days. P1: indicator windows 3 -> 2
  and 4, 5 -> 4 and 6, 9 -> 7 and 11, 10 -> 8 and 12, 12 -> 10 and 14, 14 -> 11 and 17, 20 -> 16 and 24, 21 -> 17 and
  25, 26 -> 21 and 31, 50 -> 40 and 60, 100 -> 80 and 120, 200 -> 160 and 240; M 21 and 31 decisions; a decision every
  6 and 8 days from the first Monday; a share of 0.16 and 0.24 a side. P2: look-back and holding of 24 and 36 days from
  the first decision, centre of mass 48 and 72 days, target 0.32 and 0.48. The same weights at twice the costs are read
  from the rule's own row.

## 7. The engine and the scoring (studies/kp042/g13_eval.py; copied from g12_eval)

- The kernel's universe engine, omr.engine.run_block_u, called as generations 9 to 12 called it (g13_eval.run_engine),
  over grid rows DEV start .. DEV end, the target at row j being W[j - 1]; rebalance band 0.01 with the trade-all
  rule, liquidation at 2.5% of gross, the forced close of an unusable bar: the engine's, untouched. 12.5 bps per side
  on every change of every name; the same weights at twice the rate and at zero. Funding as stored.
- The readings of one evaluation: as generation 12. A row also says at how many of P1's decisions no slope was above
  zero (stage 2 only).
- The engine check of every evaluation: the independent units-and-cash computation (g13_eval.indep_engine); a largest
  per-row difference of 1e-9 or more, or other rebalance events or liquidation flags, make the evaluation VOID.
- WHAT WAS COPIED AND WHAT CHANGED. g13_panel: g12_panel line for line, but for the made-up worlds. g13_eval: g12_eval
  with the span by run and the decision rows among the cuts, without the checks of generation 12's event and timer
  books. g13_run: g12_run with this round's names, order, spans and test folder. g13_harness, g13_counts: ported;
  patterns and counts of this round's form. g13_precheck: checks A and B ported, C and D new. g13_signals: hold, late
  copy and rounding copied, the rest new. g13_synthetic_tests: T6 to T9 ported, the rest new.

## 8. The DEV cut, the truncation test, the hold check and the synthetic tests

- THE TRUNCATION TEST (every evaluation): cuts at the first and last row of every DEV month, at 22:00 and 23:00 UTC of
  its last day, at 300 random DEV rows (numpy default_rng([20261223, 13, 0])), at every entry from flat and, new, at
  EVERY DECISION ROW of the evaluated book (LESSONS 131). At each cut everything is rebuilt from the tables cut there
  (P1 learns again), and every weight up to the cut must equal the full run's bit for bit, by name. THE HOLD CHECK:
  every row recomputed from the last decision's target and the masks up to it. A failure of either: VOID.
- THE SYNTHETIC TESTS (g13_synthetic_tests.py, whose docstring holds every band; made-up worlds only). The bands were
  written before the tests ran; the sizes of the planted effects were set on other seeds (14.3). T0 support: the 28
  indicators and the volatility against slow direct loops (1e-9, 1e-12), the elastic net against its optimality
  conditions (2e-10) and a direct minimiser (1e-9), the learning against another algorithm. T1 planted: "combo" (two
  indicators together set the next week, neither the 21-day return) and "turned" (a coin above its 20-day average falls
  back: the usual sign turned) for P1, "trend" (each coin drifts one way for months) for P2: S2 cleared, the control
  beaten by 1.000 after AND before costs. T2 twenty worlds with nothing planted: mean before costs within 0.5 of 0, mean
  after within 0.5 of minus the drag the turnover implies, S2 in at most 2 of 20. T3 truncation and planted leaks. T4
  the alignments (LESSONS 148): "flip" (six indicators set the week with signs drawn anew every week): the copy that
  learns from the RUNNING week clears S2 in at least 4 of 5 worlds, P1 in at most 1 of 5, its mean before costs within
  1.2 of 0; P2 and C-P1 held one decision EARLY clear S2 in at least 4 of 5 empty worlds, the correct books in at most
  1; a copy that pairs a week's return with the ranks at the week's END loses in "turned" worlds, where P1 wins. T5
  "revert" (half of a month's move is undone in the next): P2 below 0 in each of three worlds, mean at most -1.0; "wild"
  (one coin with ten times the volatility): its share of P2's risk between 0.5 / S and 2 / S. T6 to T9: the screen,
  determinism, the gate and the order, the whole run end to end.

## 9. The screen (KP-040 rule 8, unchanged), as functions in g13_eval

Every number at three decimals, as printed.
- S0: the kernel's count of changes of direction over DEV at least 20, and the run at the arena's cost not liquidated.
- S1: |average net over the span| <= 0.200.
- S2: the Sharpe after costs over the span >= the floor (P1 1.840; P2 1.611).
- S3: every calendar-year part of the span above 0.000 (P1: 2020+2021 and 2022; P2: 2020, 2021, 2022).
- THE FIRST BAR = S0 to S3, from the rule's default row.
- S4: the rule's Sharpe minus its control's >= 1.000 AFTER costs AND BEFORE costs. S5: the late copy's Sharpe < 0.5 x
  the rule's. S6: the same weights at twice the costs, the 0.8 corner and the 1.2 corner each above 0.000. S7: the
  coordinator's reading.

## 10. The budget and the order (g13_run.py enforces both)

- First readings, each once: P1, P2, G1, G2, G3 (a slot that is not filed is logged "not_filed" and does not count).
- Follow-ups: the rules whose default clears S0 to S3, in DESCENDING order of their Sharpe after costs (ties in the
  order above), each in turn: control (S4), late copy (S5), twice the costs from its own row, corner 0.8, corner 1.2
  (S6), stopping at its first failed item. At most 14 evaluations; the 15th is refused. Nothing is re-run.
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

(written by the coordinator before stage 2)

## 13. Questions to the coordinator, each with a proposed answer

1. The elastic net, two points. (a) The returns enter as they are, as your text reads; some packages also divide them by
   their spread, which makes the squared part of the penalty heavier. (b) The slopes are fitted freely and those above
   zero are kept, as your text reads; descriptions of this kind of combination that I remember hold the slopes at or
   above zero inside the fit. Either way 93 to 99% of the names held stay on the same side (fifteen comparisons on
   made-up worlds). PROPOSED: as written, unless the study's equation 10 prints the restriction (then two lines change).
2. cci: the 20 deviations are taken from the decision day's own 20-day average (the usual definition); your text leaves
   the day open. PROPOSED: accept.
3. rsi: gains and losses are price differences; a mean loss of zero gives "unknown" by your rule on zero denominators
   (never at a decision on real rows). The Bollinger sd divides by n - 1. An unknown day leaves an EMA where it was, and
   no least history is asked of an EMA. PROPOSED: accept.
4. "The full 26 are needed": the 26 weeks just before the decision, each with at least 10 returns, not the last 26 good
   ones (no week fails on real rows, so nothing hangs on it). PROPOSED: accept.
5. A rank uses the whole range [-0.5, 0.5] even when few names have a value (200 days in the first half of 2020); a
   single known name gets 0; ranks without any spread give slope 0. PROPOSED: accept, as your text reads.
6. All runs of P1's family are read over P1's span. The 1.2 corner's first book is of 2021-01-07, so its first 66 days
   are flat; S6 asks only for a sign, which flat days cannot change. PROPOSED: accept.
7. C-P1 trades only at P1's decisions with a full learning window and ranks the names with a known 21-day return. P2's
   60 known returns are a rule on the data and do not move at the corners. PROPOSED: accept both.
8. 45% of P2's positions are at most 0.01 of equity, the size below which the kernel's direction count and the engine's
   band see nothing. S0's count is 298 all the same; a name that leaves play between decisions with so small a position
   stays in the engine's book until the next trade (at most 1 case at P2's default, 70 and 64 at its corners).
   PROPOSED: accept, it is the kernel's engine.
9. Rule 3 (d) for P2 rests on the study's 12% yearly volatility, which I remember. PROPOSED: you check it in the text.
10. Rule 3 (e): I cannot search for a look-ahead fault in texts I have not read. PROPOSED: you add what you found.
11. In some months P2 holds every name on one side; S1's average hides that. PROPOSED: a point for S7.
12. The preprint says in advance that a plain form of P2 did well in the held-back years. PROPOSED: if P2 clears the
    screen the owner hears that first, together with the price of the trial.

## 14. What stage 1 ran (record)

### 14.1 Written

- This plan; studies/kp042/: the eight code files of section 7, README.md and four outputs (g13_*_stage1.json: counts,
  harness, precheck, synthetic). Working files only in a scratch folder outside the project; no git command that writes;
  no network. A network drop stopped the work from 02:40 to 05:15; every output was made after it.

### 14.2 Run on real DEV rows (the complete list; nothing else touched a stored row)

- g13_counts.py three times (the second time with two more counts of positions) and g13_harness.py twice, each last on
  the final files with the same numbers; every part of g13_precheck.py once, D_default once more before (a harmless
  warning was then removed): counts and differences only. g13_run.py was NOT run on real rows: a test calls its entry
  point once with this plan (T0t), and it refuses at the gate (section 12 empty) before any row is read.

### 14.3 Changes made after made-up results or a count (no reading existed)

- Neither rule was changed after anything. The made-up worlds were, on other seeds than the tests use: "flip" first
  turned its signs round in every second week, which plants a steady one-week reversal that P1 rightly learned (2.8 at
  one seed): the signs are now drawn anew every week; its drift then went from the whole week to the Monday (spread over
  seven days it ties the days together: the correct P1 scattered from -3.2 to 4.8); the planted sizes became smaller
  where P1 won too easily and larger where P2 stood near its floor or lost little.
- All test groups but T2, the honest half of T3 and T9 were also run while the code was written, on the seeds and bands
  they now have; they passed then too. No band was changed after a result.

### 14.4 The engine check and the pre-checks (g13_harness_stage1.json, g13_precheck_stage1.json): PASS

- Engine check: eight fixed patterns, 175,104 rows, 17,308 rebalance events: largest difference 8.9e-16, events and
  liquidation flags identical; the in-play mask equals the kernel's inplay_matrix.
- A: the kernel's own in-play matrix (BTCUSDT among the names) equals the study's on 1,643,400 cells, the alts on as
  many; the kernel's own runs of the eight patterns equal the study's: largest difference 0.0, the same events.
- B: the masks rebuilt at 774 cuts, which hold every cut the truncation tests of P1, P2, their controls, late copies and
  corners will use (389 to 516 each): 3.8 billion cells, 0 differ.
- C: P1, C-P1, P2 and C-P2 rebuilt from data cut at every decision row of P1 and P2 and at 20 random rows (156 cuts, 624
  rebuilds), the corners and late copies at every decision row of their own (454): every one the same bit for bit.
- D: a slow reference of both rules written apart, by the same author (pandas, scipy, least squares, another algorithm
  for the elastic net): 270,340 indicator values, largest difference 1e-13; no rank differs; the same names on the same
  side at every decision of P1, P2, both controls and all four corners.

### 14.5 The synthetic tests (g13_synthetic_stage1.json; made-up worlds only, no number here is a reading): 87 of 87

- T0 (22): indicators 5e-14, volatility 6e-16, elastic net 2e-16 on its conditions and 2e-12 against the direct
  minimiser (240 problems), learning 5e-18. T1, after costs (before): P1 4.579 (5.215) in "combo" against 0.957 (1.398)
  for C-P1, 6.764 (7.444) in "turned" against -5.865 (-5.292); P2 6.419 (6.467) in "trend" against 0.485 (0.494).
- T2, twenty empty worlds, mean before and after costs: P1 -0.439 and -1.032 (drag 0.594), C-P1 0.199 and -0.265
  (0.462), P2 -0.193 and -0.230 (0.037); S2 cleared in 0 of 20 by each. P1's -0.44 is inside its band but 2.3 standard
  errors below 0; looked at further after the test: 34 more such worlds gave -0.03 (+- 0.12), 120 small daily worlds
  through the learner alone -0.01 (+- 0.07): chance. No slope above zero (then all 28 are used) at 979 of 1740
  decisions, 56%, in empty worlds, at none in the planted ones of T1.
- T3 (21): honest books pass at 110 to 219 cuts each; every planted leak is caught at every cut tried (17 to 26). T4:
  the running-week copy 2.7 to 3.7 against P1's -0.4 to 0.3; one decision early P2 4.5 to 5.1 against -0.6 to 0.4 and
  C-P1 14.5 to 16.0 against -0.7 to 0.7; the ranks of the week's end -4.9 to -7.2 where P1 has 4.6 to 6.3. T5: P2 -3.0,
  -3.1 and -2.4 in "revert"; the wild coin carries 3.2% of the risk of 30 names (26% at equal notional). T6 to T9 pass.

### 14.6 Timing, and the state of the files

- Real store: 32 to 36 s to load; about 2 s a cut for P1 and 1 s for P2 and the controls with other programs
  running: an evaluation of P1 (498 cuts) about 16 minutes, C-P1 9, P2 (389 cuts) 7; both first readings about 25
  minutes, all follow-ups of both rules about 90 more. The commit floor of 4 GB stopped four parts of stage 1 while
  another program ran its own tests; they were run again later. Stage 2 should start with 5 GB of commit free.
- No study file changed after the checks (the outputs hold the files' hashes; README.md aside). No file here holds a
  non-ASCII byte, a CR or a path of a user's folder; no bytecode folder appeared under omr/ or tests/.
