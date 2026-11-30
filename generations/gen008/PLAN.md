# Generation 8 - PLAN version 1 (round 1: the premise study of the aggregate of trades, KP-034 and KP-035, unit core), stage 1, written 2026-11-30 before any file of the study is fetched

## 1. Head

- What: a premise study on DEV, in unit core (the BTC and ETH perpetuals of Binance), of the human's idea of trading on
  the aggregate of the exchanges, at the level KP-033 could not reach: the signed flow (taker buying against taker
  selling) of BTC and ETH on two other venues, added together. The venues are those that survived KP-035's stage of
  facts: HTX, by the daily trade files of its coin-margined perpetual swaps BTC-USD and ETH-USD, and Kraken, by the
  two spot pairs XBT/USD and ETH/USD inside its whole-history archive. Outside the sandbox and the ledger, in the form
  of studies/kp033: the kernel's own interpreter, stage 1 and core engine called from outside, the venues' flow
  served through two slot columns of the kernel's own core frames. By whose decision: the human's idea and words,
  KP-034 (its paragraph "If the source survives" fixes the pass rule), KP-035 and the outcome of its stage of facts
  (KERNEL_PROPOSALS.md, last entry), ordered as generation 8, round 1. This is stage 1 (plan and code); stage 2
  (fetch, door, runs) follows only after this plan and the code are committed and on the remote.
- Changed: nothing under omr/, tests/, ledger/, data/, strategies/, other generations or other studies; no record
  file; the stage-0 files of studies/kp035 (s0_client.py, README.md and the rest) are unchanged. New: this file and,
  under studies/kp035/, g8_client.py, g8_parse.py, g8_store.py, g8_fetch.py, g8_fields.py, g8_eval.py, g8_run.py,
  g8_synthetic_tests.py, g8_harness_stage1.json and programs/ (two files).
- Read: KERNEL_PROPOSALS.md, KP-034, the outcome of KP-034, KP-035 and every entry after it to the last ("Outcome of
  KP-035's stage of facts"); notes/kp035_stage0_more_venues_2026-11-30.md; studies/kp035/README.md,
  facts_dev_only.json, requests_summary.json, s0_client.py, h2_htx_stream.py, k1_kraken_trades.py; the saved documents
  under _build/kp035_stage0/docs/ (HTX's demonstration repository description, its interface documents, the
  coordinator's browser reading of the download page) and _build/kp034_stage0/docs/kraken/ (the downloadable-history
  article; the public Trades interface page); the HEAD answers of stage 0 in its request log (status, size, date of
  change; no body); generations/gen006/PLAN.md (the screen, the eight ideas, the flow ideas C-03 and C-08) and
  generations/gen007/PLAN.md whole; the program names of ledger/sandbox_log.jsonl (ledger/returns and ledger/trials
  not opened); strategies/gen001_taker_flow_long.omr and the flow programs of generations 2 and 3; RESEARCH_PLAYBOOK
  8c, 9, 10, Never; LESSONS 87 to 90 and 100 to 116; code read only: omr/interp.py, pipeline.py, lang.py, the
  kernel's volume readers (a search of omr/ for the five volume columns).
- Not done: NO NETWORK USE OF ANY KIND in this stage: no file, listing, header or handshake of either venue, no
  interface page, no route check, no web search; the outside evidence below is cited from memory and marked so. No
  venue series opened; no registered program evaluated on any venue data; no sign, default or window chosen from a
  DEV result. Run: g8_synthetic_tests.py (made-up data only) and g8_run.py --harness-made-up (the kernel's DEV frames
  with made-up slots), after the memory floor was read. _build/kp035/ does not exist.

## 2. The rule fixed in advance (KERNEL_PROPOSALS.md, KP-034, "If the source survives"; quoted unchanged)

> If the source survives: a premise study on DEV in the form of section 9, in unit core, as generation 8, round 1.
> Its pass rule is fixed now: the screen of 8c as made exact in generations/gen006/PLAN.md and used in generation 7
> (S0 to S7: stage 1 passed and not liquidated, average exposure within 0.2 of zero, a DEV Sharpe after costs of at
> least 1.5, each of 2020, 2021 and 2022H1 positive, at least 1.0 above its control, a copy lagged 30 days under
> half, both corners, the coordinator's reading). The CONTROL is the same book with the other venues' signed flow
> replaced by Binance's own signed flow of the same kind from the kernel's bars: the other venues must add to what
> the Binance tape already says. At most three hypotheses, at most two of one mechanism class, each with its sign
> from outside evidence and not from a look at the data, its defaults, its regime exposure and its bar check in the
> plan; no mirror or close relative of a logged core run. At most 14 evaluations, the hypothesis read first and a
> control only after the bar is met. An hour of a venue enters one full hour after it closed at the earliest, and no
> earlier than the venue's own live service would have shown the same trades. The tripwire at 10% of decisions
> without input, the truncation test before every reading, the harness check before the first reading, and a
> revision check on a sample of files. The plan and the code are on the remote before the first file of the study is
> fetched. At most one counted trial could follow a survivor, by the human's decision, after an independent audit.

Added by the outcome of KP-035's stage of facts (last entry) and the order of this round: no mirror or close relative
of generation 6's flow ideas either; R3 is COUNTED AT THE DOOR for both venues before any evaluation (more than 5% of
the days of 2020-07-01 to 2022-06-30 missing, or a gap longer than 14 days, for either coin, puts that venue out, and
R6, which needs two venues, with it: the study then stops with no pass); TWO revision checks (HTX's files re-read
later and against their checksum files; Kraken's archive rows against the same trades from its public interface);
Kraken's archive read as a stream with every row dated after 2022-06-30 dropped at the door; generation 7's data rules
stand. R7 and the terms bind any live use and not the study.

The screen items as gen006 made them exact (3.2), read here from g8_eval.py: S0 stage 1 passes (at least 20 DEV
direction changes) and not liquidated; S1 |avg net| <= 0.200; S2 DEV Sharpe after costs >= 1.500; S3 the Sharpe of the
2020, 2021 and 2022 (= 2022H1) rows each > 0.000; S4 the idea's DEV Sharpe minus the control's >= 1.000; S5 the stale
copy's DEV Sharpe < 0.5 x the idea's; S6 both corners' DEV Sharpe > 0.000; S7 the coordinator's reading. Numbers at
three decimals, as the core sandbox prints them. Nothing below is looser.

## 3. The hypothesis registered, and why only one

The rule allows up to three, each with its sign from outside evidence; a construction whose sign the evidence does not
give is not registered. Two more limits shape the choice. The control of every hypothesis is fixed by KP-034 as the
same book on Binance's own signed flow from the kernel's bars, and the kernel's bars hold only taker-buy and total
size (in coin and in dollars) and a trade count: a construction that needs anything else (a split by trade size, by
order type, by venue, a count of buyer-initiated trades, Binance's spot market) has no control of the same kind. And
no mirror or close relative of a logged core run or of generation 6's flow ideas. Inside these limits one
construction has a sign the evidence gives; section 5 lists the rest with the reason.

### H1 kp035_h1_flow_follow (class F: the continuation of aggregate signed flow)

- Feature (g8_fields.py; programs/kp035_h1_flow_follow.omr). For each coin and each hour h, each venue v that covers
  the hour gives its taker-buy size b_v(h) and its total taker size x_v(h) (taker buy plus taker sell; HTX in
  contracts, Kraken in the base coin), both divided by S_v(h), the venue's own mean hourly size over the hours it
  covers among the 720 hours ending at h. The slot pair of kernel row t is the sum over the venues of hour t - 1:
  volume := sum of x_v / S_v, taker_buy_volume := sum of b_v / S_v. The program:

      s = daily(taker_buy_volume) / daily(volume)
      z = (sma(s, m) - sma(s, n)) / std(s, n)
      signal = z / k

  s is the other venues' taker-buy share of the UTC day, each venue counted in units of its own activity (request
  2); z is that share's last m days against its own n-day norm, so a standing lean of a venue (a perpetual's habitual
  share, a spot venue's) drops out. Kind single, unit core: each coin alone, weight = signal / 2, clipped at |signal|
  = 1. Defaults m = 3 [2, 4] days, n = 28 [21, 35] days, k = 2.0 [1.5, 2.5]: the round-wide defaults of generations 6
  and 7, no value chosen from data. Lookback 863 hours at the highs; no literal; parse OK with the constant probe;
  it reads volume and taker_buy_volume only.
- Mechanism. Order flow carries information and moves price; where it comes from investors who split their demand
  over days (or from information that spreads through trading), net buying is persistent and the price keeps moving
  its way after a day of net buying. The premise of KP-034 is that the other venues' flow, added together, holds part
  of that demand that the Binance tape alone does not show. The other side: whoever sells to persistent buyers at
  prices that have not yet absorbed their demand (liquidity providers who reprice slowly).
- SIGN: follow the flow (long when the other venues' taker-buy share has risen above its norm, short below). From the
  evidence, not from data (section 4): at a horizon of a day and more, lagged order flow predicts returns with a
  POSITIVE sign in the two literatures that measured it directly: equities (Chordia and Subrahmanyam 2004, daily
  imbalances of NYSE stocks) and currencies (Evans and Lyons 2005, a bank's end-user order flow forecasting exchange
  rates out of sample from a day to a month). For crypto the evidence found is contemporaneous only: the common
  component of signed volume across exchanges moves bitcoin's price (Makarov and Schoar 2020), at intervals of
  minutes and less (Silantyev 2019); it supports "added together" and says nothing about the next day. The sign is the
  continuation sign of the daily evidence. Request 7.
- What the evidence says against it: the information in flow is documented to fade within minutes in electronic
  markets, while this study decides once a day, an hour after the venue's hour at the earliest, and pays a taker's
  costs; the currency evidence rests on flow that the market could not see (one bank's customers), while both venues'
  trades are public and live; the flow ideas on the Binance tape earned nothing (LESSONS 87 to 90); and the gap
  between venues at bar level read -0.06 (LESSONS 100). The two venues are small beside Binance.
- What I remember that could bias it: buying pressure in late 2020 and spring 2021, selling through 2022H1, and
  episodes where one venue's flow was said to lead (remembered, unverified). Nothing of it is encoded: the sign is the
  daily evidence's and the windows are the round's.
- Expected exposure to DEV's two regimes (continuation in 2020 and 2021, its reversal in 2022H1): positive exposure to
  continuation in both, because net taker buying comes with rallies and net selling with sell-offs, and a shock of the
  share against its four-week norm leans with an accelerating move; it loses in V-shaped reversals (March 2020, May
  2021). The share is centred against its own norm, but LESSONS 88 says to read the average exposure, not assume it.
  The part of this exposure that Binance's own flow already carries is exactly what the control holds.
- THE CONTROL (KP-034): the same program, line for line, on the kernel's frames UNMODIFIED: Binance's own volume and
  taker_buy_volume of the perpetual (the same kind: the taker-buy share of base size). It is read only if H1 meets S0
  to S3, and H1 must beat it by 1.000 (S4). Request 3 on its timing and coverage.
- THE STALE COPY kp035_h1_flow_follow_stale: the same body with signal = lag(z / k, late), late = param(30, 24, 36)
  daily bars, on H1's slots (S5); lookback 1,727 hours. THE CORNERS (S6): 0.8 (m 2, n 22, k 1.6) and 1.2 (m 4, n 34,
  k 2.4), every param at the same end, integers rounded, all inside the declared ranges.
- Nearest logged runs, and why H1 is not one of them (request 8): gen001_taker_flow_long (core, long or flat while the
  3-day mean of Binance's taker share is above its 30-day mean) and the flow factor fz of gen006_ticket_flow (core,
  the same z of Binance's quote taker share, multiplied by a ticket-size shock). H1 reads an input no logged run has
  read, the other venues' flow; its sign is that of taker_flow_long (not a mirror; no sign of a logged reading is
  turned). Its CONTROL is, by KP-034's definition, the symmetric continuous form of taker_flow_long on Binance's own
  flow, a relative of a logged core run: it is read only as a control, after H1 meets the bar, and can never become a
  candidate. In generation 7 the same structure was accepted (H1's control A was the Binance-only relative form).
- Bar check with the finish line (RESEARCH_PLAYBOOK 8c; LESSONS 83, 84, 89). Cost drag: a daily-decided continuous
  book from a 3-day shock of a noisy daily share trades like generation 6's flow books (LESSONS 89: 0.06 to 0.35 of
  equity over DEV); my estimate of the drag is 0.2 to 0.35 in Sharpe units. Tier 1 needs a true Sharpe after costs of
  about 1.0 for even odds and 1.5 for four in five (upper bounds). End to end a true Sharpe of about 2.0 after costs
  passes about half the time and about 1.5 one time in eight (upper bounds); the live line needs an observed Sharpe
  of about 1.71 over VAL plus 60 days at M = 6 (1.76 at M = 7); a rule that passed everything would earn about 150 to
  240 USD a year on 1,000 USD at the default deploy scale, and could be traded live only through the human's tunnel
  every day, under his own decisions on the law and on HTX's unclear clause on commercial use (R7; decisions 21, 22).
- What counts against it: any screen item failing; in particular a DEV Sharpe at or under the control's plus 1.000
  (the other venues add nothing beyond Binance's own flow). My expectation, recorded before any data: it fails, most
  likely at S2. The coordinator's estimate stands: under 1 in 100 that this ends in a rule that passes.

## 4. Outside evidence (cited from memory: no text could be fetched in this stage)

- Chordia, T. and Subrahmanyam, A. (2004), "Order imbalance and individual stock returns: Theory and evidence",
  Journal of Financial Economics 72(3). NYSE stocks, 1988 to 1998, daily imbalances of trades signed by the
  Lee-Ready rule: imbalances are strongly positively autocorrelated; the previous day's imbalance predicts the day's
  return with a positive sign, and the sign turns negative once the day's own imbalance is controlled for (price
  pressure that partly reverses); a strategy on lagged imbalances earned significant returns before costs. Horizon:
  one day. Gives the sign at the daily horizon, for a venue's own flow and own price.
- Evans, M. and Lyons, R. (2005), "Meese-Rogoff Redux: Micro-Based Exchange-Rate Forecasting", American Economic
  Review 95(2), Papers and Proceedings. End-user order flow of one large bank forecasts major exchange rates out of
  sample, better than a random walk, at horizons from one day to one month; positive sign (net buying of a currency,
  then its rise). Horizon: days to a month. Gives the sign for flow that the rest of the market does not see.
- Makarov, I. and Schoar, A. (2020), "Trading and arbitrage in cryptocurrency markets", Journal of Financial
  Economics 135(2). Beside the arbitrage result quoted in generation 7 (fetched then): a common component of signed
  volume across exchanges explains most of the variation of bitcoin's returns (about 80%, as I remember).
  Contemporaneous; I do not remember a predictive result in it. Supports the aggregate, not the next day.
- Silantyev, E. (2019), "Order flow analysis of cryptocurrency markets", Digital Finance 1. On one derivative venue's
  bitcoin perpetual, trade flow imbalance explains contemporaneous price changes, better than order-book imbalance,
  at intervals of seconds to minutes. Minutes-level and contemporaneous: it does not reach a daily decision.
- Against, at the horizon of this study: order-flow imbalance predicts equity returns for about a minute or two
  (Kolm, Turiel and Westray 2023, Mathematical Finance, as I remember); wash trading inflates reported volume on
  venues outside the regulated tier (Cong, Li, Tang and Yang 2023, Management Science, as I remember), which would
  dilute any venue's signed share toward noise. LESSONS 87 to 90 and 100 in this project's own record.
- Every one of these is remembered, not re-read in this stage; the authors, years and findings are as I recall them.
  Request 7 asks whether that is enough for a sign "from outside evidence", or whether the texts are to be read first
  (that would need network use, outside this stage).

## 5. Considered, not registered (no sign from evidence, no control of the same kind, or a rule of the order)

- Each venue alone (HTX alone, Kraken alone): one bet split in two; the premise is the aggregate, and R6 asked for
  two venues.
- The other venues' flow minus Binance's own (a divergence of the tapes): its control under KP-034 would be Binance's
  flow minus itself, a constant: no control exists. Not registered.
- The venues' flow that Binance's price has not reflected (net buying unexplained by the day's move): the evidence
  gives both signs (unpriced demand that the price follows; flow absorbed by better-informed passive traders), and
  generation 2's logged absorbed_flow (top30, weekly) read one of them: either time-series form would be its relative
  or its mirror. Not registered.
- The derivative venue's flow against the spot venue's (rallies led by leverage fade, rallies led by spot last):
  practitioner lore only, and Binance's spot flow is not in the kernel's frames, so no control of the same kind. Not
  registered.
- Large trades only (the archives hold every trade's size): a close relative of gen006_ticket_flow (follow
  large-ticket flow), and the kernel's bars hold no split by size for a control. Not registered.
- Hourly decisions on the last venue hour: the evidence places flow's information at seconds to minutes, gone before
  the margin allows a trade, and an hourly book's costs at 7.5 bps a side exceed any such edge. Not registered.
- A count of buyer- against seller-initiated trades: the kernel's bars hold the trade count in total only. Not
  registered.
- H1 at a weekly horizon: the same bet twice. Not registered.

## 6. The data rules, made exact (g8_parse.py, g8_store.py, g8_fields.py)

- The instruments: HTX swap BTC-USD and ETH-USD (coin-margined perpetuals); Kraken spot XBT/USD and ETH/USD. BTCUSDT's
  frame gets the two BTC instruments, ETHUSDT's the two ETH instruments.
- HTX's rows (the repository's table; one file read in stage 0): id, ts, price, amount, [quantity,] direction; no
  header; ts in milliseconds UTC; amount in CONTRACTS ("Quantity (Cont.)" in the interface document; the repository's
  own example, 2 contracts at 45,665.58 for a quantity of 0.0043797 coin, implies BTC-USD's face value of 100 USD);
  direction "buy" or "sell", "the direction of the taker (active transaction)". The interface added the quantity
  column only from 2021-02-03, so a file may have 5 or 6 columns: the parser reads the stamp from the 2nd column, the
  size from the 4th and the side from the LAST, and never reads price or quantity. A file dated D holds 16:00 UTC of
  D - 1 to 16:00 UTC of D; a row stamped outside its own file's window is DROPPED and counted, so no hour is ever
  counted from two files. A file is read only if its zip opens, its one CSV entry passes its CRC-32, and at most 1% of
  its lines are bad (a bad line: a stamp or size not a number, a size not positive, a side not buy or sell); a file
  with more is treated as missing. No file dated after 2022-06-30 is named, not even by HEAD (the client checks the
  URL itself).
- Kraken's rows (the article): a header "timestamp,price,volume,type,order_type,misc,trade_id" (checked exactly);
  stamps in seconds with a fraction; volume in the BASE coin; type b or s, the taker's side (ruled in KP-035); rows
  ordered by stamp. The pair's file is read as a STREAM from its local header (section 8) and the reading STOPS at
  the first row stamped at or after 2022-07-01 00:00:00 UTC: no later byte is asked; the rows decoded with it in the
  last piece of text (at most 1 MiB, about 20,000 rows) are counted and dropped, never stored or printed. Rows before
  2019-11-01 00:00 are counted and not kept. Price, order type, misc and trade id are read only to form the revision
  sample's digests (section 7).
- THE HOURLY SUMS, the only thing kept (under _build/kp035/, git-ignored): per venue, instrument and hour from
  2019-11-01 00:00 to 2022-06-30 23:00 UTC (23,352 hours), taker-buy size, taker-sell size, taker-buy count,
  taker-sell count, in the venue's own unit; and a manifest (bytes, rows, first and last stamps, sha256, rows dropped
  by kind; no value). No raw file is kept: an HTX zip is held in memory, hashed, reduced and discarded; Kraken's
  stream is reduced piece by piece. No price or size value is printed or committed.
- COVERED HOURS: HTX, the 24 hours of the window of every file read (an hour of such a file with no trade is covered
  with zero flow); Kraken, the 24 hours of every UTC day with at least one kept row. Nothing else is covered.
- THE LAST HOURS OF DEV: the file dated 2022-06-30 ends at 16:00 UTC; no file dated after it is opened, so HTX's hours
  16:00 to 23:00 of 2022-06-30 are not covered and its fields there are unknown, never filled. Under the margin they
  would feed kernel rows 17:00 to 23:00 of that day (and venue hour 23:00 would feed only a row after DEV). With the
  rule proposed in request 1, Kraken alone carries those hours and the last daily decision (the 23:00 row of
  2022-06-30) keeps its input; with "both venues" that one decision is without input.
- THE SCALE: S_v(h), the mean of venue v's hourly size over the hours it covers among the 720 hours ending at h (h
  included), defined when it covers at least 168 of them; a prefix sum, reading hours <= h only. A venue contributes
  at hour h only where it covers h and S_v(h) is defined and positive (so a venue joins 7 days after its first file).
- THE AGGREGATE (request 1, proposed): V(h) and B(h) are the sums over the venues that contribute at h; unknown only
  where none does. The alternative (both venues) is one constant in g8_fields.py (REQUIRE_ALL_VENUES), fixed before
  stage 2 by ruling.
- THE MARGIN (as in generation 7, ruling C3): kernel row t reads venue hour t - 1 ONLY. With the engine's convention
  (a weight decided at the close of bar t is executed at the open of bar t + 1), venue hour h, closed at h + 1, enters
  the decision at the close of row h + 1 and first moves a trade at the open of h + 2: one full hour after it closed.
  Both venues show their trades live, so their own services had shown them by then. Proved on made-up series with the
  kernel's engine (test 9: flow leading Binance's price by one hour earns 0.57 without costs, by two hours 155.6, and
  with a deliberate one-row look-ahead the one-hour lead earns 155.6) and by a series that encodes its own hour (test
  7a: row t reads hour t - 1 exactly).
- A FLOW IS NEVER CARRIED FORWARD (request 9): an hour is a sum, and repeating it would count it twice. Generation
  7's as-of bound of 6 hours was written for a level (a price) and has nothing to apply to here: an hour no venue
  covers is UNKNOWN, never zero, never repeated, which is stricter than the 6-hour bound. An unknown hour makes its
  day's bin unknown, and the book is flat on that coin for the decisions whose windows hold it (test 12a: both venues
  out for 7 hours of one day take out exactly the 28 decisions of the norm; one venue out takes none).
- THE COUNTS AT THE DOOR (R3; g8_run.py --door, before anything else of the runner): per venue and coin, the days of
  2020-07-01 to 2022-06-30 (730) with trades: HTX, the file dates whose file was read and held at least one trade in
  its window; Kraken, the UTC days with at least one kept row. More than 5% missing (37 days or more) or a run of
  missing days longer than 14, for either coin: the venue is OUT; with fewer than two venues R6 fails, "stop" is
  written to studies/kp035/g8_door.json, every later step is refused, and the study ends with no pass and is
  reported (test 6). Kraken's count is also made at once after its stream (fetch step 4), so that a failing venue
  stops the fetch before HTX's seven hours.
- THE TRIPWIRE (KP-034; RESEARCH_PLAYBOOK 9): before any evaluation, g8_run.py --coverage runs each registered run
  through the kernel's interpreter on MASK frames (each slot 1.0 where known, NaN where not; no value enters) and
  counts the DEV daily decisions (the 912 rows at 23:00 UTC) at which either coin's signal is unknown. Above 10% for
  any run: "stop" and every evaluation is refused for a ruling (test 12b). The same file holds per coin the DEV rows
  with two venues, one, none, and per year the decisions whose daily bin had two venues on every hour, one venue on
  some hour, or no input: what S3's 2020 row reads is visible before it is read.

## 7. The look-ahead guards and the checks of the data

- D1 the margin and the scale, by construction in g8_fields.py: every quantity of row t reads venue hours <= t - 1
  only (tests 7a, 7c, 11).
- D2 the study's truncation test (g8_eval.truncation_test), for EVERY evaluation before any reading is trusted: six
  fixed cuts (2020-03-15 23:00, 2020-11-01 22:00, 2021-05-19 13:00, 2021-11-28 23:00, 2022-05-11 07:00, 2022-06-29
  23:00) and two random DEV hours (seed logged). At each cut every kernel row after it and every venue hour the margin
  keeps out (hour after cut - 1 hour) is dropped, the frames are rebuilt, the program is evaluated by the kernel's
  unit_full up to the cut, and weights, raw values and known flags of every row up to it must equal the full run's bit
  for bit; else the run is VOID. The kernel's own stage 1 runs as well. Tests 10a to 10c: it passes for H1, the
  control and the stale copy, and fails on a deliberate one-row look-ahead at a decision bar and, for an hourly
  program, at a mid-day cut.
- The harness check (generation 7's ruling C7, RESEARCH_PLAYBOOK 9): before the coverage step, the logged core
  program gen006_wick_rejection (open, high, low, close only; neither slot) is run through this study's own path on
  the kernel's DEV frames with the slots replaced by the venue slots; its DEV Sharpe, direction changes and
  rebalances must equal its row in ledger/sandbox_log.jsonl, and its average net and gross exposure, costs, funding
  and three year rows the numbers that run printed, at three decimals (costs and funding at four). Run in this stage
  with made-up slots: every reading equal (section 12).
- D3a HTX's revision check (g8_fetch.py --recheck-htx), the last step of stage 2, each sampled file at least 2 hours
  after its first read: 12 fixed days per instrument (the 15th of every second month from 2020-07-15 to 2022-05-15),
  each file and its checksum file read again (48 requests); the re-read's sha256 against the first read's, the
  checksum file against the first one, the re-read against its own checksum, and the hourly sums against the stored
  ones, exactly. At the first read every file's sha256 is compared with its checksum file and its ETag (which looks
  like the MD5 of the file) is recorded against the MD5 of the bytes read. Counts only go to
  studies/kp035/g8_revision_htx.json. Any difference: "stop", and the readings are reported with it before any is
  used.
- D3b Kraken's revision check (fetch step 5, right after the archive and BEFORE any evaluation): per pair, the public
  interface's page of 1,000 trades from each of 10 fixed times inside DEV (the 15th at 12:00 UTC of 2020-07,
  2020-10, 2021-01, 2021-04, 2021-07, 2021-10, 2022-01, 2022-03, 2022-05, 2022-06; 20 requests), each trade compared by
  trade id with the archive's digest of the same trade (id, side, order type, price, size and misc, numbers
  normalised; the stamps within 1 ms), and no archive trade inside a page's span missing from the page. Only digests
  and stamps of the archive's rows in the 2 hours from each time are kept for it, never a price or size. Counts only
  go to studies/kp035/g8_revision_kraken.json. Any difference: "stop" before anything is used (test 16).

## 8. The fetch plan (stage 2; g8_fetch.py --go; written, not run)

- Step 1, HTX's first file: HEAD on the daily file of each instrument, a binary search between 2019-11-01 (absent in
  stage 0) and 2020-07-01 (present): at most 8 requests per instrument, 16 in all.
- Step 2, Kraken's directory: ONE ranged request for the last 65,557 bytes of part 13 (the end records), then the
  ZIP64 end record and the central directory's own range only where the tail does not hold them (0 to 3 more). The
  directory is parsed in memory; the two entries are chosen by a fixed name rule (XBTUSD or its aliases, ETHUSD or
  its aliases, exactly one each, else stop and report the candidate names). MANIFEST.json is not read (it describes a
  build of 2026). Of the directory only the entry count and the two chosen entries are kept (under _build).
- Step 3, Kraken's two pairs: from each entry's local header, ranged requests of 256 MiB (split at the parts'
  boundaries), deflate decoded in pieces of 1 MiB of text, every row reduced to its hour; the reading stops at the
  first row at or after 2022-07-01, and no byte after the request in flight is asked. Every answer must be 206 with
  exactly the range asked and the part's size known from stage 0 (13 x 2,097,152,000 and 1,253,291,234); otherwise the
  connection is closed before any byte is read and the batch stops (an archive rebuilt at the quarter's end would
  show as another size: run stage 2 before the next rebuild). A request cut short by the network is resumed from its
  next byte, at most twice. Unknown until the directory is read: the two entries' names, their compression (deflate,
  bzip2 and stored are handled; anything else stops), their offsets, and so the bytes up to the ceiling. My estimate
  from the interface's trade numbering: 1 to 4 GB for the two pairs, so 4 to 20 ranged requests.
- Step 4: R3 for Kraken at once; out: stop.
- Step 5: Kraken's revision check, 20 interface requests (section 7).
- Step 6, HTX's files: day by day from each instrument's first file to the file dated 2022-06-30, both instruments,
  each zip and its checksum file: between 1,460 files (first files on 2020-07-01) and 1,944 (on 2019-11-02), as many
  checksum files. The checksum file's address is the repository's "<file>.CHECKSUM"; if the first one is absent the
  form ".zip.CHECKSUM" is tried once, and after both are absent for three files no more are asked (reported).
- Requests in all: HTX 2,984 to 3,954 (16 HEAD, the files and checksums, 48 re-read, 2 for the checksum form);
  Kraken's archive about 5 to 25; Kraken's interface 20; the route check two requests per check (about 50 checks).
- Bytes: HTX 4.7 to 6.2 GB (at the stage-0 samples' mean of 3.2 MB a file; at most about 12.7 GB at its largest
  sample); Kraken 1 to 4 GB (my estimate; bounded by the two entries, of which only the part before the ceiling is
  read).
- Time: HTX 5.2 to 6.9 hours (requests at about 5.4 s apart plus the bytes at the 1.8 MB/s measured in stage 0);
  Kraken's archive 0.2 to 0.6 hour at the same rate (its CDN's rate is unknown); in all about 6 to 8 hours, through
  the human's tunnel, which must stay on; if the route check fails the batch stops and resumes later, where it left.
- CAPS asked (every try counted, retries included): htx 4,100; kraken_archive 80 (one full re-read of both pairs
  fits); kraken_api 30; route checks 600. PACE: at least 5 seconds between the end of one request and the start of
  the next to the same host, for every kind (no faster pace is asked; the ranged reads are few).
- Client: g8_client.py, copied and adapted from studies/kp035/s0_client.py (that file not modified): the generic name
  data-research-script/1.0 and no other header (a Range header on the archive host only); no key, account, cookie,
  Origin, Referer or contact detail; no proxy; no redirect followed; verification never disabled (a failure stops;
  the stage-0 fallback to the system's own client is not kept); allowed requests only, checked from the URL itself
  (test 1a: 15 requests outside the study refused before any network call); a refusal (401, 403, 429, 451) marks the
  host and stops; a network failure retried at most twice, 30 s apart.
- THE ROUTE (written now, used in stage 2 only): before the first request of every batch and before any request once
  10 minutes have passed, (1) the tunnel client's own read-only status command, & 'C:\Program Files\Cloudflare\
  Cloudflare WARP\warp-cli.exe' status, must read "Connected"; (2) https://www.cloudflare.com/cdn-cgi/trace (its loc=
  line; its warp= line must show the tunnel on) and https://ipinfo.io/json (its country field) must both give the
  owner's OWN country, compared IN MEMORY with the two-letter code that the stage-2 worker writes by hand at run time
  into _build/kp035/own_country.txt (git-ignored; never committed, printed or logged; deleted at the end of stage 2,
  request 5). The route log keeps only "own" or "not own"; the console prints only "own" or a stop; the services'
  answers (which hold the machine's address and provider) are parsed in memory and never saved or printed. If the
  check fails, the batch does not start and nothing is tried another way. No worker switches, sets or changes the
  tunnel (test 2a).
- Where things go: under _build/kp035/ (git-ignored): the request and route logs, the hourly sums, the manifests, the
  directory record, the revision sample's digests, the expected-code file. Committed after stage 2: the code, this
  plan, g8_door.json, g8_coverage.json, g8_harness.json, g8_run_log.jsonl, g8_revision_kraken.json and
  g8_revision_htx.json (counts and readings; no value of a venue).

## 9. Run order and budget (g8_run.py enforces it; nothing is ever re-run)

| step | command (`.venv\Scripts\python.exe -I studies\kp035\...`) | when |
|---|---|---|
| 1 | g8_fetch.py --go | after this plan and the code are on the remote; the expected-code file written by hand |
| 2 | g8_run.py --door | R3 for both venues; STOP if a venue is out (R6): report, nothing evaluated |
| 3 | g8_run.py --harness | the logged run reproduced on the venue slots; STOP on any difference |
| 4 | g8_run.py --coverage | the tripwire; STOP above 10%: report, nothing evaluated |
| 5 | g8_run.py H1 | H1's default: S0 to S3 |
| 6 | g8_run.py H1-control | only if step 5 met S0 to S3: S4 |
| 7 | g8_run.py H1-stale | only if step 6 passed: S5 |
| 8 | g8_run.py H1 --label corner08 | only if step 7 passed: S6 |
| 9 | g8_run.py H1 --label corner12 | only if step 8 passed: S6 |
| 10 | g8_fetch.py --recheck-htx | always, last, at least 2 hours after the sampled files' first read; STOP on any difference |
| 11 | g8_run.py --summary | the verdict |

At most 5 evaluations of the 14 allowed; one at a time under the memory floor (1,000,000 KB physical, 4,000,000 KB
commit). A void run (truncation test failed) or a fault is reported, not mended; any amendment is written before the
first file is fetched. No sign, default, window, margin, scale or item changes once the first file is fetched. A
survivor of S0 to S6 goes to the coordinator's reading (S7); it is not a result, and the HTX sample is read once more
at least 24 hours later before anything is put to the human (as ruling C5 of generation 7). No survivor: by KP-034's
rule the study closes with no pass. Step 10 holds a fixed wait: by RESEARCH_PLAYBOOK 9 a wake-up is set for the
decisive reading itself.

## 10. Requests to the coordinator (numbered, each with a proposal)

1. (Q1) HTX's first file lies between 2019-11-02 and 2020-07-01 (by memory, unverified, the venue's coin-margined
   perpetuals began in the spring of 2020); Kraken covers all of DEV. PROPOSED: the aggregate of an hour is the sum
   over the venues that cover it, each in units of its own norm; unknown only where no venue covers it. Then until
   HTX's first file plus 7 days the book reads Kraken alone: the 2020 row of S3 reads a mixture (Kraken alone for some
   months, both after), the tripwire is not touched by HTX's start, and the coverage file shows per year how many
   decisions had both venues on every hour. The alternative, both venues required, would leave every decision
   without input from 2020-01-01 to about 35 days after HTX's first file: if that file is later than about
   2020-02-26 (more than 91 of 912 decisions), the tripwire stops the study before any reading. Fixed now: the rule
   (REQUIRE_ALL_VENUES = False), the scale (720 hours, at least 168 covered), and the counts reported. Accept?
2. (Q2) The two venues' units and sizes differ (HTX contracts of a perpetual, much larger; Kraken coin of a spot pair).
   PROPOSED, fixed in advance: each venue's taker sizes divided by its own trailing mean hourly size before they are
   added; the daily share is then a mean of the two venues' shares weighted by each one's activity against its own
   norm, about equal on average, so neither scale decides and a unit change of one venue changes nothing (test 8:
   sizes x 1000, slots unchanged to 1e-13). Accept?
3. (Q3) The control. CONFIRMED as I read KP-034: the same program on the kernel's frames UNMODIFIED, Binance's own
   volume and taker_buy_volume of the perpetual. No file of omr/engine.py, pipeline.py, stats.py, sandbox.py,
   datasets.py or evaluate.py names a volume column (searched); pipeline.Market reads open, low, high and
   funding_rate; the volume columns are read only by the interpreter through a program's fields, by the data loaders
   (data.py, indicators.py), by the top30 modules (universe.py, upipeline.py) and by the calibration scripts, none of
   them in this path; test 15a shows a program that reads neither slot gives identical weights and readings with the
   slots replaced. Two points for a ruling: (a) TIMING: the control reads Binance's bar t at row t (its own close, as
   every logged run), while H1 reads the venues' hour t - 1; the control is one hour fresher, which favours the
   control (conservative); PROPOSED: keep it. (b) COVERAGE: unmodified frames mean the control trades at any decision
   at which H1 has no input; PROPOSED: keep it literal (the count is in the coverage file; with request 1's rule it is
   expected near zero); the alternative is one line (mask the control's slots to H1's known rows).
4. (Q4) The fetch plan of section 8: HTX 2,984 to 3,954 requests, Kraken's archive about 5 to 25, Kraken's interface
   20; 6 to 11 GB; 6 to 8 hours; caps htx 4,100, kraken_archive 80, kraken_api 30, route 600; at least 5 s between
   requests to a host; the route checked before each batch and every 10 minutes. Accept the caps and the pace?
5. (Q5) Other points.
   a. HTX's files were written later than their days: stage 0's header answers show the files of 2020-07-01 with a
      date of change in mid-July 2021, and the file of 2022-06-30 changed within a day of its own day. Kraken's
      archive is rebuilt every quarter. Both revision checks compare the archives with themselves over hours, or with
      the venue's interface of today; neither can show what was shown live in 2020 to 2022. Trades are not normally
      restated, but nothing here proves it.
   b. Units established: HTX's amount is in contracts and its BTC-USD contract is worth 100 USD (implied by the
      repository's example); ETH-USD's face value is not in the saved documents (10 USD by general knowledge) and is
      not needed, since the share is a ratio inside one instrument. The interface document describes amount as "Sum
      of both buy and sell sides"; if a trade's size counts both sides, the factor of 2 cancels in the share.
   c. Differences from the brief, as the brief asked: stage 0's header requests checked 2021-01-01 for BTC-USD only
      (ETH-USD on 2020-07-01, 2021-07-01 and 2022-06-30); the file of BTC-USD for 2022-06-30 was 0.57 MB, under the
      brief's range of 1.7 to 6.5 MB a day; the repository names the checksum file "<file>.CHECKSUM" without ".zip"
      (section 8 handles both); the stage-0 client printed the two services' codes on its console, which the route
      rule of this round forbids and g8_client.py does not do.
   d. The expected-code file: written by hand by the stage-2 worker before step 1 and deleted at the end of stage 2.
   e. HTX's first file is found by a binary search that assumes the files run without a gap from the first; a gap
      before 2020-07-01 could make it land later. Days before 2020-07-01 matter only for the warm-up and the 2020 row;
      R3 is counted on 2020-07-01 to 2022-06-30 by fetching every day.
   f. Wash trading or other volume that is not demand would push a venue's share toward noise; nothing in this study
      can separate it.
   g. The stale copy needs 30 more days of warm-up than H1; with the floor at 2019-11-01 and the scale's 7 days, its
      first few DEV decisions (about five) are without input; that can only pull its Sharpe toward 0 (S5 easier).
6. One hypothesis, not three: no other construction has both an evidence-given sign and a control of the same kind
   (section 5). Accept?
7. Is H1's sign, the continuation of lagged order flow at a daily horizon in equities and currencies, with crypto's
   evidence contemporaneous only, "taken from outside evidence" in your reading, cited from memory as it is? If the
   texts are to be read first, that needs network use outside this stage.
8. The nearest logged runs (section 3): H1 reads a new input with the sign of gen001_taker_flow_long; its control is
   that idea's symmetric form on Binance's flow and holds gen006_ticket_flow's flow factor. PROPOSED: H1 is not a
   close relative (its input has never been read), and its control is read only as a control. If you rule otherwise,
   nothing is registered and the round closes at stage 1.
9. Flows are never carried forward; generation 7's 6-hour as-of bound has no level to apply to. Accept?
10. The revision checks: Kraken's before any evaluation (it compares two sources, not two times), HTX's at the end at
    least 2 hours after the first read, and a second HTX reading at least 24 hours later only if H1 survives S0 to S6.
    Accept, or a longer delay for HTX?
11. The door's definitions: an HTX day is present when its file was read and held at least one trade in its window
    (a file with more than 1% bad lines counts as missing); a Kraken day when at least one row of that UTC day was
    kept. Accept?

## 11. What stage 1 checked

- g8_synthetic_tests.py (made-up data only; the client's network function replaced by a stub): 35 of 35 checks pass.
  The fetch plan and 15 refusals before any network call; the binary search; the route check (no code file, another
  country, the tunnel not connected or off: stop, nothing asked of a venue, the logs hold only own / not own and no
  code or address); caps, a refusal, the pace (a request 1 s after the last waits 4.3 s); ranged reads not honoured
  closed unread; HTX's parser (6 and 5 columns, the window, the ceiling, bad lines, CRC damage); a made-up ZIP64
  archive in 5 parts read from its tail, both pairs streamed across parts and segments and STOPPED at the ceiling (the
  last byte asked 120,085 and 544,514 of entry ends 338,006 and 702,465; 3 and 79 rows seen past the ceiling, counted
  and dropped), a cut-short request resumed, hourly sums and days exact; the store; the door (36 in, 37 out; 14 in, 15
  out; R6); the alignment, the margin with the kernel's engine, the units, the truncation test passing and failing as
  it must, future rows, missing hours and the tripwire (an 80-day outage of both venues: 114 of 912; clean: 0), Q1's
  two rules (HTX from 2020-04-01: 125 decisions without input under "both venues", 0 under the proposed rule), the
  control on unmodified frames, the pipeline, the budget and its order, the harness and the gates, both revision
  comparisons, the programs (canonical form of H1 c4573e7a2697d405, lookback 863 hours; stale copy 1,727 hours). The
  tests made no build folder: _build/kp035/ does not exist.
- g8_run.py --harness-made-up (the kernel's DEV frames, made-up slots; memory read first: 1,275,208 KB physical,
  4,771,132 KB virtual free): gen006_wick_rejection reproduced every reading: DEV Sharpe 0.21889640994261533 against
  the sandbox log's 0.21889640994261533 (bit for bit), direction changes 358 and rebalances 1,585 against 358 and
  1,585, average net 0.338, gross 0.642, costs 0.2479, funding 0.2550, years 0.517, 0.436 and -1.007, all equal to
  the printed numbers. Written to studies/kp035/g8_harness_stage1.json.

Written 2026-11-30 (+08:00). No request was made to HTX, Kraken or any other service in this stage, no venue file was
opened, and no registered program was evaluated on venue data.

## 12. Coordinator's rulings before any run (2026-11-30, about 18:30; the plan above is unchanged)

Gate. The coordinator read this plan and H1's program (it reads the two slot fields only), ran
g8_synthetic_tests.py itself (35 of 35; _build/kp035/ did not exist before or after: nothing fetched), read the
record of the harness on made-up slots (every reading equal), and looked again at which kernel files name the two
slot columns: the language, the data loader, the indicators, the probe, the two calibration files and the top30
pipeline; no file of the core engine, pipeline, sandbox or statistics. Where section 7 says "section 12" for the
harness on made-up slots it means section 11.

- G1 (request 6): ONE hypothesis is accepted. A construction whose sign the evidence does not give stays out.
- G2 (request 7), the sign. Evidence cited from memory is outside evidence if it can be checked, and the two
  papers the sign rests on were checked by the coordinator on their published abstracts: Chordia and Subrahmanyam
  (2004), Journal of Financial Economics 72(3), 485-518, NYSE stocks 1988 to 1998: autocorrelated imbalances
  "cause a positive relation between lagged imbalances and returns, which reverses sign after controlling for
  the current imbalance", and strategies on imbalances earned significant returns; Evans and Lyons (2005),
  American Economic Review 95(2), 405-414: forecasts from order flow, out of sample, at horizons from one day to
  one month, beat a random walk. Other markets and other decades: the sign is theirs, and for crypto the evidence
  is of the same moment only. ACCEPTED: follow the flow. The sign is never turned: a loss is a loss.
- G3 (request 8): H1 is NOT a close relative of a logged run. The rule against relatives keeps what is already
  known from being read again under a new name; what is known is the Binance tape's own flow, and that is the
  control. H1's input has never been read. The control is, by KP-034's own words, the Binance form of the same
  book: it is read only after H1 has met S0 to S3, and it can never become a candidate.
- G4 (request 1), one venue's late first file: the aggregate of an hour is the sum over the venues that
  contribute at that hour (REQUIRE_ALL_VENUES stays False). An aggregate is of the venues there are; the control
  then has the same coverage, and one venue's first file does not set the tripwire. Bound: the coverage file
  shows per year and per coin the decisions that rest on one venue only, before any reading; S7 reads them; if
  more than half of 2020's decisions rest on one venue, the 2020 row is that venue's and is called so.
- G5 (request 2): each venue in units of its own trailing mean hourly size (720 hours, at least 168 covered),
  then added: accepted.
- G6 (request 3): the control is the same program on the kernel's frames unmodified. That it reads Binance one
  hour fresher than H1 reads the venues favours the control and is kept. It is not masked.
- G7 (request 4), the fetch. Checksum files are read ONLY for the 24 files of HTX's revision sample, at the
  first read and at the re-read. Every other file is verified by its zip's own CRC-32 and hashed at its first
  read; that halves the requests and the hours. Caps: htx 2,200; kraken_archive 80; kraken_api 30; route checks
  600. Pace: at least 5 seconds between the end of one request and the start of the next to a host. The order
  stands (the spot venue's archive, its count at the door and its revision check before HTX's files).
- G8 (request 5): accepted as proposed. The expected-code file is written by hand at run time under _build, is
  never committed, printed or logged, and is deleted at the end of stage 2. That HTX's files of 2020 carry a
  date of change in 2021 means neither revision check can show what was live then: it does not stop a study on
  DEV; it is a point for S7 and for CONSTITUTION 3.2 (e), should anything ever be proposed. The search for
  HTX's first file assumes no gap before 2020-07-01; the count at the door covers what R3 asks.
- G9 (request 9): a flow is never carried forward; an hour no venue covers is unknown. Accepted.
- G10 (request 10): the spot venue's revision check before any evaluation, HTX's last and at least two hours
  after the sampled files' first read. Accepted. The coordinator sets a wake-up for the decisive reading itself.
- G11 (request 11): the door's definitions of a day present are accepted.
- G12: if H1 survives S0 to S6, HTX's sample is read once more at least 24 hours later before anything is put to
  the human; then S7, an independent audit, and at most one counted trial by his decision (it would be filed as
  ledger generation 3: ruling 7 in generations/gen006/PLAN.md). Any live use is bound by R7 and by STATE.md,
  decisions 21 and 22. With no survivor no later reading is made and the study closes with no pass.
- G13: nothing else is changed. Stage 1b: the researcher makes the fetch follow G7 and appends its checks below.
  The plan and the code are committed and pushed after that and before the first request of stage 2.

## 13. Stage 1b (appended by the researcher, 2026-11-30 about 18:40 +08:00; the bytes above unchanged)

The 50,494 bytes above this section, as I found them, have sha256 8c8adbd731ace6bd43f06b39579c6270e2736f2e47f3ee39347ef35e52c5e085.
No network use, nothing fetched, no registered program evaluated.

Correction: in section 7, the words "(section 12)" after the harness on made-up slots mean section 11 (as the
coordinator noted in section 12).

What was changed, under ruling G7 (and one change under G4, said below):
- studies/kp035/g8_fetch.py: a CHECKSUM FILE IS READ ONLY FOR THE 24 FILES OF HTX'S REVISION SAMPLE (the 12 fixed days
  of RECHECK_DAYS, both instruments), at the first read (step 6) and at the re-read (--recheck-htx). Every other file
  is verified by its zip's own CRC-32 (the one CSV entry is read through zipfile, which checks it) and hashed (sha256
  and md5) at its first read; the ETag of the answer is still recorded against the md5 (no extra request). The
  probing of the checksum file's name (".CHECKSUM", else ".zip.CHECKSUM"; after both are absent for three sample
  files, no more) happens on sample files only; a checksum request for a day outside the sample is refused by the
  code itself (in_sample, _checksum). Each manifest row says whether its file is in the sample. The plan in numbers
  recounted (below), with the caps of G7. go() and recheck_htx() take an optional client, and recheck_htx() an output
  path and a wait, so that the synthetic tests can drive them with a stub (no network) and without writing the
  committed revision file; in stage 2 they are called without them.
- studies/kp035/g8_client.py: caps htx 2,200 (was 4,100), kraken_archive 80, kraken_api 30, route 600; the docstring
  says so and that the checksum file is asked only for the sample.
- studies/kp035/g8_run.py: --door reports, per HTX instrument, the files checked by CRC-32, the sample files kept,
  the checksum files equal and differing, sample files without a checksum, checksum files read outside the sample
  (must be 0), and ETags equal and differing to the md5. A checksum differing still stops the study at the door.
- studies/kp035/g8_run.py, under G4 (its bound asks the coverage file to show, per year and PER COIN, the decisions
  resting on one venue; stage 1's file counted the two coins together): --coverage now gives, per coin and per year,
  the DEV decisions whose daily bin had two venues on every hour, one venue on every hour, one venue on some hours, or
  no input on some hour, and for 2020 per coin the decisions resting on one venue, the share, whether it is more than
  half, and the venue alone in most of their hours (decisions_by_venues). A decision rests on one venue when at least
  one hour of its own daily bin had one venue only (the wider reading); the strict count (one venue on every hour) is
  beside it. Request 12 below.
- studies/kp035/g8_synthetic_tests.py: test 1a checks the new numbers and caps; new test 19 (G7: of 131 files over a
  short run of days holding two sample days, only the 4 sample files ask for a checksum file; the second name form
  costs 5 checksum requests, neither form 6 and then none; the re-read asks file and checksum per sample file and finds
  a changed file; a checksum request outside the sample is refused); new test 20 (G4: HTX from 2020-04-01 leaves 98 of
  2020's 366 decisions on Kraken alone, under half; from 2020-08-01, 220, over half, called Kraken's; a clean world
  none, per coin).
- studies/kp035/README.md: a part "Generation 8, round 1" appended after the stage-0 part (which is unchanged: its
  first 4,174 bytes are as before).
- Not changed: g8_parse.py, g8_store.py, g8_fields.py, g8_eval.py, the two programs, g8_harness_stage1.json (its
  record holds the hashes of the stage-1 files; the harness function and every file it calls are unchanged).

The fetch plan, recounted (g8_fetch.py printed without --go; no network, no folder made):
- HTX: 16 HEAD; 1,460 to 1,944 daily files; checksum files at the first read for the 24 sample files only (24, at most
  27 while the name's form is probed); the re-read 48 (24 files, 24 checksum files): 1,548 to 2,035 requests (1,506 if
  no checksum file exists at all). Bytes 4.8 to 6.3 GB (the re-read's 24 files now counted). Hours 3.1 to 4.0 at about
  5.4 s per request and the 1.8 MB/s measured in stage 0.
- Kraken's archive: about 5 to 25 ranged requests, 1 to 4 GB, 0.2 to 0.7 hour (estimates: unknown until the directory
  is read). Kraken's interface: 20 requests. Route checks: two requests each, about 30 to 40 checks.
- In all about 3.2 to 4.7 hours. CAPS: htx 2,200; kraken_archive 80; kraken_api 30; route 600. PACE unchanged: at least
  5 seconds between the end of one request and the start of the next to a host. The order of G7 stands.

The run table of section 9 is unchanged. In section 8, the words on checksum files ("each zip and its checksum
file"; "as many checksum files"; the request and hour counts) are replaced by the numbers above.

Checks of stage 1b:
- g8_synthetic_tests.py: 37 of 37 checks pass (the 35 of stage 1, test 1a with the new numbers and caps, tests 19 and
  20); _build/kp035/ does not exist before or after.
- g8_fetch.py without --go: the plan above printed; "nothing fetched, no folder made".
- Nothing else was run.

Request 12 (G4): "resting on one venue" is read here as "at least one hour of the decision's own daily bin had one
venue only"; the strict count is printed beside it. Is that the reading you mean, or should the bound count only the
strict one (or the whole window of the norm)?

Files after stage 1b (bytes, sha256): g8_client.py 20,792 5a63f8f1d94ddce10013c21bae8d960e1b698cf35a2a62639946a62a7509da1a;
g8_fetch.py 23,376 415ab1e87a18fe555d4de3d343d96d900824bc46ff26cede34d485f9d3b95e0d; g8_run.py 29,632
72bddcea6b57b6c61fccd0177f7f0b00488144cfb1a95f887d7f62b17d14649f; g8_synthetic_tests.py 67,266
1e056f905314bb425d5399e49659a1a9fcc2042ce802edaa7fb5efd64f6817a7; README.md 7,724
85ee3eb5d84e636543826a3c9111052ed7e69c97f9374a6153bd3209d9510a06; unchanged: g8_parse.py 34,457 1a613a67...,
g8_store.py 7,826 6dfb1b2c..., g8_fields.py 9,860 ced5b553..., g8_eval.py 10,841 c457293d..., g8_harness_stage1.json
2,742 cba57330..., programs/kp035_h1_flow_follow.omr 2,192 b0315c81..., programs/kp035_h1_flow_follow_stale.omr 920
b6bd0ad1....

## 14. Coordinator's ruling on request 12 and the gate of stage 1b, before any run (2026-11-30, about 18:40)

- G14 (request 12): for the bound of G4 a decision "rests on one venue" when its own daily bin had one venue only
  on EVERY hour (the strict count). The wider count (one venue on at least one hour of the bin) and the count of
  decisions whose norm window still holds one-venue days are printed beside it and are read at S7; by themselves
  they decide nothing. The coverage file's flag is computed from the wider count; where the two counts fall on
  different sides of one half, the strict count rules and the coordinator says so.
- The per-coin counts the researcher added to the coverage file are accepted: they are what G4 asked for.
- Stage 1b is gated. The coordinator ran the synthetic tests again (37 of 37; nothing fetched; _build/kp035/ absent
  before and after) and printed the fetch plan without --go (about 3.2 to 4.7 hours in all; the caps of G7).
- The plan and the code are committed and pushed as they stand. The first request of stage 2 is made only after
  that, through the human's own tunnel, switched on by him and read before each batch.

## 15. Stage 2: run log, amendments, readings (appended by the researcher; the plan above is unchanged)

(Appended below section 14 so that the 58,038 bytes pre-registered as 18ba0f0 (sha256
8bf621061ff4fb6113bd5affb3bd00ff151acf6c7833aba587d8531d9bfe1824) stay an unchanged prefix. Every step from the project
root with `.venv\Scripts\python.exe -I`, by path, in the order of section 9 as amended in section 13, each once. Times
are UTC on the day of stage 2. The numbers below are read from the study's files and logs by a script, not copied by
hand. No price or size value of a venue is written here. The expected-code file of the route check was written by
hand under _build/kp035/ before the first request; it is named here only as a file.)

Requests (_build/kp035/requests_log.jsonl, 1,799 rows; only the five hosts of section 8): htx 1,687 of its cap of
2,200 (16 HEAD, 1,647 daily files, 24 checksum files); kraken_archive 8 of 80 (all answered 206); kraken_api 20 of 30
(all 200); route 84 of 600 (42 checks of two requests each). HTX answered 200 to everything but 8 HEAD requests of the
first-file search (404, as a binary search must). No refusal by a venue, no certificate failure, no retry, no request
closed unread; 2 archive requests ended by the reader at the ceiling. Smallest gap between the end of one request and
the start of the next to the same host: www.htx.com 5.03 s, assets.kraken.com 5.30 s, api.kraken.com 5.30 s, the two
route services 7.06 s. First request 10:40:06.4, last of part A 14:16:06.9; part B's six route requests 16:07:21 to
16:29:36. Nothing dated after 2022-06-30 was named; no byte of the archive after the request in flight at the first
row after DEV was asked.

The route (_build/kp035/route_log.jsonl, 42 rows): part A, 39 checks from 10:40:07 to 14:15:29, every one "own" (the
tunnel client read Connected, the trace showed the tunnel on, both services gave the owner's own country); no resume
was needed. Part B: 3 checks, each "not own": 16:07:25 (both services unreachable: a name lookup failure of this
machine; the tunnel client read Connected), 16:18:52 and 16:29:36 (the trace answered with the tunnel on; the second
service answered HTTP 429, Too Many Requests). A fourth try scheduled for 16:40 was cancelled at 16:33, before it
started, on the coordinator's order. The worker itself was stopped by a usage limit of its model at about 13:00 and
resumed after it; the fetch ran on alone and was not touched.

Step 1, the fetch (`g8_fetch.py --go`, 10:40:04 to about 14:16:50, exit 0, one run, no resume). Its steps ran in the
order of section 8 (HTX's first-file search first, then the spot venue's archive, its count at the door and its
revision check, then HTX's files):
- HTX's first files (HEAD, 8 per instrument): BTC-USD 2020-03-25 (its first trade at 09:45 UTC that day), ETH-USD
  2020-04-03.
- Kraken's archive directory (2 ranged requests): ZIP64, 1,706 entries; the name rule found exactly one entry for each
  pair, XBTUSD.csv and ETHUSD.csv, both deflate and not encrypted; their whole-history compressed sizes 1,467,079,720
  and 967,369,135 bytes. MANIFEST.json was not read.
- Kraken's two pairs (3 ranged requests of 256 MiB each; BTC inside one part, ETH inside another; 184 s and 148 s):
  bytes read 719,978,496 and 556,859,392 (1,277,018,812 with the directory, about 52% of the two entries); each
  reading stopped at the first row stamped after 2022-06-30, and the rows decoded with it in the last piece (2,756 and
  3,303) were counted and dropped. Rows read before the ceiling 50,024,602 and 37,887,842, of which kept (from
  2019-11-01) 31,553,709 and 24,396,082, before the floor 18,470,889 and 13,491,758; bad rows 4 and 2; out of order 0
  and 0; UTC days with trades 973 of 973 for each pair.
- Kraken's count at the door (step 4): 730 of 730 days for each pair: in.
- Kraken's revision check (step 5, ended 10:49:13; studies/kp035/g8_revision_kraken.json): 20 interface pages, 19,129
  trades compared by trade id with the archive's digests (XBTUSD 10,000, ETHUSD 9,129), every one equal (digest and
  stamp within 1 ms), no archive trade missing from a page's span; 871 page rows after the archive's 2-hour windows
  were not compared. No stop. (The researcher's progress note during the run said 18,129; the count is 19,129.)
- HTX's daily files (step 6): 1,647 files read (BTC-USD 828, ETH-USD 819: every day from each first file to the file
  dated 2022-06-30), 1,645 kept (827 and 818), 2 unreadable, none answered 404; 6,817,007,499 bytes; 568,710,837 rows kept, all
  files with 6 columns and the expected entry name, no bad line, none out of order, none past the ceiling; 1,621,994
  rows lay outside their own file's window and were dropped, all in the two files dated 2020-04-16; the 24 checksum
  files (the revision sample's days, the form ".CHECKSUM") all equal to their files' sha256, none read outside the
  sample; the ETag equal to the md5 of the bytes read for 1,460 files, not of an md5 form for 185; dates of change:
  976 files in 2021-07 (the files of 2020-03 to 2021-07, written as a batch then), then month by month, and 2 files
  after DEV.
- THE CLIENT FAULT, said plainly: two files came back SHORT with status 200 and no error logged: BTC-USD 2021-03-18
  (2,097,152 bytes of the 6,787,511 its answer declared) and ETH-USD 2021-08-21 (65,128 of 2,684,329). Cause: Python's
  urllib returns empty bytes from a read of a given size when the server closes the connection early, without raising
  an error, and g8_client.py did not compare the bytes received with the Content-Length. The zip check caught both
  (no end-of-central-directory record: "not a zip"), so they were recorded as unreadable, no data from them entered,
  and the door counted those two days as missing. Nothing was mended and nothing was fetched again.

Step 2, the door (`g8_run.py --door`, 14:17:07; studies/kp035/g8_door.json):

| venue | coin | days present of 730 | missing | longest gap | verdict |
|---|---|---|---|---|---|
| HTX | BTC | 729 | 1 (2021-03-18, the short read) | 1 | in |
| HTX | ETH | 729 | 1 (2021-08-21, the short read) | 1 | in |
| Kraken | BTC | 730 | 0 | 0 | in |
| Kraken | ETH | 730 | 0 | 0 | in |

Both venues in; R6 met. No stop.

The memory floor: the harness's first start at 14:18 was refused by the runner's own floor (available commit 3,658,972
KB under its 4,000,000) before anything was loaded or written; the researcher waited, and the floor was met at 15:10:07
(4,735,096 KB physical, 10,715,260 KB commit by the runner's measure). Every later step started with at least 4.8
million KB of physical and 11.4 million KB of virtual memory free.

Step 3, the harness (`g8_run.py --harness`, venue slots, 15:10:46; studies/kp035/g8_harness.json): gen006_wick_rejection
reproduced, every reading equal: DEV Sharpe 0.21889640994261533 against the sandbox log's 0.21889640994261533 (bit for
bit); direction changes 358 and rebalances 1585 against 358 and 1585; against the printed numbers, avg net 0.338
(0.337645), avg gross 0.642 (0.642049), costs 0.2479 (0.247947), funding paid 0.2550 (0.254977), years 2020 / 2021 /
2022 0.517 / 0.436 / -1.007 (0.516524 / 0.435961 / -1.006931). No stop.

Step 4, the coverage (`g8_run.py --coverage`, 15:11:01; studies/kp035/g8_coverage.json): on the 21,888 DEV rows of
each coin the slot is known on all; BTCUSDT two venues 19,681 rows and one venue 2,207 (Kraken alone; HTX before its
first file and scale, on its two missing days and after 16:00 of the last DEV day), ETHUSDT 19,465 and 2,423; no row
without a venue. DEV decisions without input, from masks: H1 0 of 912, the control 0, the stale copy 23 (2.5%, its
30-day lag). Tripwire (10%): not set. Decisions resting on one venue (always Kraken alone), STRICT (one venue on every
hour of the decision's own daily bin) / WIDE (one venue on at least one hour):

| coin | 2020 (366) | 2021 (365) | 2022H1 (181) |
|---|---|---|---|
| BTCUSDT | 90 / 91 | 0 / 2 | 0 / 1 |
| ETHUSDT | 99 / 100 | 0 / 2 | 0 / 1 |

By G4 and G14: on the strict count 2020 rests on one venue for 24.6% (BTC) and 27.0% (ETH) of its decisions, under
half; the wide counts are on the same side; the file's flag is false. The third count named in G14 (decisions whose
norm window still holds one-venue days) is not computed by the runner (the code stood as pre-registered).

Step 5, H1's default (`g8_run.py H1`, 15:11:21, 5.4 s; one row of studies/kp035/g8_run_log.jsonl):

| run | truncation test | S0 (stage 1; chg; liq.) | DEV SR | avg gross | avg net | costs | funding paid | 2020 | 2021 | 2022H1 | item | outcome |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| H1 kp035_h1_flow_follow (m 3, n 28, k 2.0) | PASS, 8 cuts | pass (25 cuts and 6 start cuts OK; 602; False) | -0.360 | 0.219 | -0.004 | 0.1050 | 0.0153 | -0.771 | -0.679 | 0.845 | S2 | FAIL |

The truncation test's cuts, every one equal bit for bit (rows with a known value up to the cut 911 to 22,489): the six
fixed (2020-03-15 23:00, 2020-11-01 22:00, 2021-05-19 13:00, 2021-11-28 23:00, 2022-05-11 07:00, 2022-06-29 23:00) and
two random (2020-01-12 21:00, 2021-07-22 00:00). Other printed numbers: PSR(0) 0.286, total -0.207, CAGR -0.088, maxDD
0.329, Calmar -0.268, rebalances 1269, year returns -0.133 / -0.158 / +0.087, the known share of DEV hours 1.000,
|avg net| / avg gross 0.020, benchmark 0.925 (maxDD 0.766). No Sharpe before costs is printed in unit core.

Steps 6, 7, 8 and 9 NOT RUN: H1 met S0 and S1 and failed S2 (and S3), so by the order of section 9 no control, no stale
copy and no corner was due. One evaluation of the 14 allowed.

Step 10, HTX's revision check (`g8_fetch.py --recheck-htx`), NOT RUN, by the coordinator's ruling of the day: started
at 16:07, more than two hours after the sampled files' first read (the last at 14:06:02); its route check failed three
times (16:07 a name lookup failure of this machine; 16:18 and 16:29 the second route service refusing with HTTP 429)
and a fourth try was cancelled before it started; by the stop rule a refusal is reported, not mended, and the route
check is not changed after the pre-registration (no service substituted, no check dropped). No file was re-read and
studies/kp035/g8_revision_htx.json does not exist. It cannot change the verdict (there is no survivor); that is said,
not used as the reason. The second reading of G12 is not due.

Step 11 (`g8_run.py --summary`, 16:33:50): "1 evaluations logged (cap 14)"; H1: S0 to S3 not met, first failed S2; S4
to S6 not reached; survives S0 to S6: no. "no survivor: by the rule fixed in KP-034 the study closes with no pass".

After this section, B4: the expected-code file under _build/kp035/ is deleted.

## Amendments (round 1), stage 2

none to the study: no program, default, sign, window, margin, scale, rule of the aggregate, screen item or order was
changed after the first request, nothing was re-run, and in the repository no file but the five outputs named in
section 8 that exist (g8_door.json, g8_harness.json, g8_coverage.json, g8_run_log.jsonl, g8_revision_kraken.json) and
this section was written. Recorded, not mended: the client fault of the two short reads (two HTX days counted missing);
step 10 not run (the route check could not pass while one of its services refused). Recorded: the harness waited 52
minutes for the runner's memory floor; the fetch ran HTX's first-file search before the spot venue's archive, as
section 8 orders.

## The round's reading

| item | H1 kp035_h1_flow_follow |
|---|---|
| S0 (stage 1 PASS, not liquidated) | pass (602 direction changes) |
| S1 (abs avg net <= 0.200) | pass (-0.004) |
| S2 (DEV Sharpe after costs >= 1.500) | FAIL (-0.360) |
| S3 (2020, 2021, 2022H1 Sharpe > 0) | FAIL (-0.771, -0.679, 0.845) |
| S4 (at least 1.000 above the control) | not reached |
| S5 (stale copy under half), S6 (both corners) | not reached |

By the rule fixed in KP-034 and made exact in this plan: H1 fails the screen at S2; there is NO survivor of S0 to S6,
so the premise study of the aggregate of trades closes with no pass, nothing goes to the coordinator's reading or to
the human as a candidate, and no counted trial follows.

## DEV observations (round 1; NOT hypotheses)

- Following the two other venues' aggregate taker-buy share, against its own four-week norm, lost on DEV: -0.360 after
  costs, negative in 2020 (-0.771) and 2021 (-0.679), positive in 2022H1 (+0.845), at an average gross of 0.219 (the
  shock seldom reached full size) and an average net of about zero. Its costs, 0.105 of equity over DEV, are about half
  of its loss of 0.207: before costs it lost too (about 0.10 of equity over 2.5 years by simple addition; not a Sharpe
  and not a finding).
- What it says: on DEV, at a horizon of days, the other venues' net taker buying did not lead Binance's perpetuals the
  way the daily order-flow evidence of other markets would have it. What it does not say: anything about minutes or
  hours, about other venues or other instruments of these venues, about trade sizes, order types or liquidations, or
  about another construction or default; one construction, one default and one DEV period were read, and the control
  (Binance's own flow) was never due.
- Its mirror (fading the other venues' flow) would be a flipped reading of this DEV, not a discovery (G2: the sign is
  never turned); and by the same simple addition it would have earned about nothing after costs.
- The data were close to complete and clean: the spot venue had every day of DEV for both pairs and matched its own
  interface trade for trade on 19,129 trades; HTX had every day from its first files (2020-03-25, 2020-04-03) but the
  two short reads; 2020's decisions rested on the spot venue alone for 90 (BTC) and 99 (ETH) of 366 on the strict
  count; no decision of H1 lacked input. Coverage decided nothing.
- HTX's files of 2020-03 to 2021-07 carry a date of change in 2021-07: they were written as a batch more than a year
  after their first days. Neither revision check could show what was shown live then (G8); with step 10 not run, the
  re-read over hours was not made either. A point for any later use under CONSTITUTION 3.2 (e), not for this verdict.
- The harness reproduced a logged core run to the last bit with the real venue fields in the slots: the study measured
  what the core sandbox would have measured.
- WEAK: one DEV period, one default, one hypothesis; nothing here is a parameter recommendation.
