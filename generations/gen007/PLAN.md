# Generation 7 - PLAN version 1 (round 1: the premise study of trading on the exchanges taken together, KP-033, unit core), stage 1, written 2026-11-29 before any venue series is fetched

## 1. Head

- What: a premise study on DEV, in unit core (the BTC and ETH perpetuals of Binance), of the human's idea of trading on
  the exchanges taken together, at the level KP-033's stage of facts left open: hourly bars of BTC and ETH on two
  other venues, Upbit (won markets KRW-BTC, KRW-ETH, spot) and Deribit (BTC-PERPETUAL, ETH-PERPETUAL, inverse, in
  dollars). Outside the sandbox and the ledger, in the form of studies/kp029 and studies/kp030: the kernel's own
  interpreter, stage 1 and core engine called from outside, the venue fields served through two slot columns of the
  kernel's own core frames. By whose decision: the human's idea and words of 2026-11-29, KP-033 and the outcome of its
  stage of facts (KERNEL_PROPOSALS.md, last entry), ordered by the coordinator as generation 7, round 1. This is stage
  1 (plan and code); stage 2 (fetch, runs) follows only after this plan and the code are committed and on the remote.
- Changed: nothing under omr/, tests/, ledger/, data/, strategies/, other generations or other studies; no record
  file. New: this file and, under studies/kp033/, g7_client.py, g7_fetch.py, g7_venues.py, g7_fields.py, g7_eval.py,
  g7_run.py, g7_synthetic_tests.py, programs/ (three files), and an appended section of README.md. The stage-0 files
  are unchanged.
- Read: KP-033 and the last entry of KERNEL_PROPOSALS.md; notes/kp033_stage0_other_venues_2026-11-29.md; studies/kp033
  (s0_client.py, p1_probe.py, README.md); generations/gen006/PLAN.md whole (the screen S0 to S7, controls, stale copies,
  budget, rulings, run log); generations/gen001/PLAN.md (the core ideas); RESEARCH_PLAYBOOK 3, 4, 8c, 9, 10, Never;
  LESSONS 56, 62, 69 to 77, 82 to 99; code read only: omr/sandbox.py, pipeline.py, datasets.py, interp.py, engine.py,
  stats.py, constants.py; my own studies/kp029 and kp030.
- Not done: no request to Upbit, Deribit or any data service; no real venue series opened; no evaluation of any
  program on real data; no sign, default or window chosen from a DEV result. Web: generic searches and three fetched
  texts for the evidence (section 4). Run: a parse check, the synthetic tests (section 9), the fetch script without
  --go, tests/test_structure.py, omr.kernel_lock verify.

## 2. The rule fixed in advance (KERNEL_PROPOSALS.md, KP-033; quoted unchanged)

> Its pass rule is fixed now: the screen of 8c as made exact in generations/gen006/PLAN.md (S1 to S7: average exposure
> within 0.2 of zero, a DEV Sharpe after costs of at least 1.5, each of 2020, 2021 and 2022H1 positive, at least 1.0
> above its control, a copy lagged 30 days under half, both corners, the coordinator's reading). The CONTROL is the
> same book with the other venues' quantity replaced by the kernel's own Binance quantity of the same kind (its price
> against its own average, its own volume): the other venues must add to what the Binance tape already says. At most
> three hypotheses, at most two of one mechanism class, each with its sign, defaults, regime exposure and bar check in
> the plan, the sign taken from outside evidence and not from a look at the data; no mirror or close relative of a
> logged core run. At most 14 evaluations. A bar is known only after its venue or publisher had published it, with a
> margin written in the plan. Before any evaluation the runner counts the decisions at which a registered book would
> have no input, and stops for a ruling above 10%. The plan and the code are on the remote before the first series is
> fetched. At most one counted trial could follow a survivor, by the human's decision, after an independent audit.

Added by the stage of facts (last entry): no exchange-rate series is admitted; neither venue says whether past bars
are restated, so a sample is re-read later and compared; a bar is used only after a margin written in the plan; no
live use of either input before its exchange's terms question is settled (open decisions 15 and 22).

The screen items as gen006 made them exact (3.2), read here from g7_eval.py: S0 stage 1 passes (at least 20 DEV
direction changes) and not liquidated; S1 |avg net| <= 0.200; S2 DEV Sharpe after costs >= 1.500; S3 the Sharpe of the
2020, 2021 and 2022 (= 2022H1) rows each > 0.000; S4 the idea's DEV Sharpe minus the control's >= 1.000; S5 the stale
copy's DEV Sharpe < 0.5 x the idea's; S6 both corners' DEV Sharpe > 0.000; S7 the coordinator's reading. Numbers at
three decimals, as the core sandbox prints them. Nothing below is looser.

## 3. The hypothesis registered, and why only one

The order allows up to three, each with a sign taken from outside evidence; a hypothesis whose sign the evidence does
not give is not registered. I searched for each class the order names. Only one construction has a sign the evidence
gives; the others are listed in section 5 with the reason. Fewer hypotheses, fewer chances for noise to pass.

### H1 kp033_h1_venue_gap (class R: the relative price of ETH to BTC across venues; the aggregate)

- Feature (g7_fields.py, programs/kp033_h1_venue_gap.omr). At each hour h where both coins have a bar: Upbit's ratio
  Ru = KRW-ETH close / KRW-BTC close (both in won: the won-dollar rate cancels exactly), Deribit's ratio Rd =
  ETH-PERPETUAL close / BTC-PERPETUAL close (both in dollars), Binance's ratio Rb = ETHUSDT close / BTCUSDT close (the
  kernel's own closes) at the SAME hour. The aggregate gap g = log(sqrt(Ru Rd) / Rb): how much richer the other venues
  taken together price ETH against BTC than Binance does. Served to the program as the slot pair volume := sqrt(Ru Rd),
  taker_buy_volume := Rb (for BTCUSDT both inverted, so its gap is exactly -g). The program:

      g = log(volume / taker_buy_volume)
      gd = tf_mean(g, daily)
      z = (sma(gd, m) - sma(gd, n)) / std(gd, n)
      signal = z / k

  Kind single, unit core: ETH weight z / (2k), BTC weight -z / (2k), clipped at |signal| = 1: a pair on Binance, net
  zero by construction (synthetic test 8; held exposure drifts only between rebalances). Defaults m = 3 [2, 4] days,
  n = 28 [21, 35] days, k = 2.0 [1.5, 2.5], the round-wide defaults of generation 6 (no value chosen from data);
  lookback 863 h; 0 literals; parse OK with the constant probe. The norm removes any standing offset between venues
  (Deribit's inverse contracts and their own funding; a standing Korean premium of one coin over the other).
- Mechanism. The same asset trades on several venues; arbitrage keeps its prices together but slowly, so a gap is a
  temporary deviation that closes. In the error-correction description of one asset's prices across venues (the
  structure behind price-discovery shares), each venue's price moves TOWARD the others' or not at all; none moves away
  from the gap. So when the other venues price ETH against BTC above Binance, Binance's ETH/BTC is expected to move up,
  and the other way. The other side: whoever trades on Binance at the relative price the other venues have already
  left behind (slow liquidity, or flow that has not yet been carried across by arbitrageurs).
- SIGN: long the coin the other venues price richer against the other coin, short the other, on Binance. From the
  evidence, not from data: Makarov and Schoar, "Trading and Arbitrage in Cryptocurrency Markets" (LSE FMG discussion
  paper 782, December 2018; JFE 2020), fetched and read: "We document large, recurrent arbitrage opportunities in
  cryptocurrency prices relative to fiat currencies across exchanges, which often persist for weeks. Price deviations
  are much larger across than within countries, and smaller between cryptocurrencies." and "price deviations occur
  during periods of a particularly quick appreciation of Bitcoin prices". Deviations persist and close; the direction
  of a venue's correction is toward the gap. What the same evidence says about SIZE is against the idea: deviations
  "between cryptocurrencies" are the smallest kind, and by the authors' later price-discovery work (seen only as a
  search summary, not fetched, so not quoted) the most exuberant markets, Korea among them, move the global price
  little: Binance, the largest venue, should do most of the leading and little of the following.
- What I remember that could bias it: ETH gaining on BTC through 2021 and losing in 2022H1 (remembered, unverified);
  episodes of a Korean premium in spring 2021. Nothing of it is encoded: the sign is the error-correction's and the
  windows are generation 6's.
- Expected exposure to DEV's two regimes: none to the market's direction (a pair, net zero). If the other venues LAG
  Binance (as the evidence on leadership suggests), g is mostly minus Binance's own recent relative move, and the book
  is contrarian on ETH against BTC: it would lose in a relative trend (2021, as remembered) and win in relative
  reversals. That part is exactly what the control holds (below), so S4 asks for what is left.
- The CONTROL kp033_h1_venue_gap_ctl (KP-033: the other venues' quantity replaced by the kernel's own Binance quantity
  of the same kind, its price against its own average): the same program line for line, with volume := Binance's own
  ETH/BTC ratio, geometric mean over the 672 hours (28 days, n's default) ending at the hour the margin allows (at
  least 600 present), taker_buy_volume := Rb as in H1; served only where H1's slots are known. It is a relative
  reversal of ETH against BTC on Binance alone. H1 must beat it by 1.0 (S4).
- The STALE COPY kp033_h1_venue_gap_stale: the same body with signal = lag(z / k, late), late = param(30, 24, 36)
  daily bars, the slots of H1 (S5). The CORNERS (S6): 0.8 (m 2, n 22, k 1.6) and 1.2 (m 4, n 34, k 2.4), every param
  at the same end, integers rounded.
- Nearest logged core runs, and why H1 is not one of them: gen001_relmom_pair (long the stronger coin of the pair on
  its 21-day risk-adjusted return): H1 reads no Binance return as a direction; its input is the gap to other venues, a
  quantity no core or top30 run has read; its control is the Binance-only relative form. gen006_mark_dislocation (the
  same z construction on the last price against the mark): the same shape of statistic on another input, as every
  generation-6 idea had; not a mirror (no sign of a logged reading is turned). gen006_premium_shock (struck as a
  descendant of the top30 premium family): H1 reads no premium over an index and no funding.
- Bar check with the finish line (RESEARCH_PLAYBOOK 8c; LESSONS 83 and 84). Cost drag: a daily-decided pair from a
  3-day shock trades about like generation 6's books (LESSONS 89: 0.11 to 0.85 of equity per unit of gross over DEV);
  the ETH-BTC spread is less volatile than either coin (my estimate 0.4 to 0.5 a year against 0.6 to 0.8), so the drag
  in Sharpe units is larger: about 0.3 to 0.5. Tier 1 needs a true Sharpe after costs of about 1.0 for even odds and
  1.5 for four in five (upper bounds). End to end a true Sharpe of about 2.0 after costs passes about half the time and
  about 1.5 one time in eight (upper bounds); the live line needs an observed Sharpe of about 1.71 over VAL plus 60
  days at M = 6 and 1.76 at M = 7; a rule that passed everything would earn about 150 to 240 USD a year on 1,000 USD at
  the default deploy scale, and could not be traded live before the terms question of both exchanges is settled.
- What counts against it: any screen item failing; in particular a DEV Sharpe at or under its control's plus 1.0 (the
  other venues add nothing beyond Binance's own relative reversal), or years that follow ETH/BTC's relative trend.
  My expectation, recorded before any data: it fails, most likely at S2.

## 4. Outside evidence actually read (fetched texts only)

- Makarov and Schoar (2018), as quoted above: the PDF of LSE FMG discussion paper 782 (abstract and pages 1 to 2).
- Da, Engelberg and Gao, "In Search of Attention", draft of May 2009 (NBER conference copy), abstract: SVI tracks
  trading by less sophisticated individuals; "stronger price momentum among stocks with higher level of SVI"; the
  attention-driven IPO "long-run underperformance". Read for the venue-share class (section 5); it gives no sign at
  the horizon of a daily book.
- Search summaries only (not quoted as evidence): a study of the Korean premium's determinants (premium related to
  volatility; capital controls); a finance letter calling the premium a speculative bubble and its replication finding
  that not robust; practitioner backtests of the premium's turns on 2025 data (INSIDE VAL: never a source of a sign
  here); Griffin and Shams (2020) on Tether flows after downturns; a paper on stablecoin inflows forecasting returns.

## 5. Considered, not registered (no sign from evidence, or a rule of the order)

- The Korean premium of BTC or ETH (Upbit's won price against the dollar price): it needs the won-dollar rate, which
  is not admitted; as a slow level removed against a trailing average it would leave the rate's weekly moves in the
  feature. Above all, the evidence relates the premium to CONTEMPORANEOUS appreciation and buying pressure (Makarov
  and Schoar) and calls the Korean market the least influential on the global price; the only predictive claims found
  are practitioner backtests on 2025 data (inside VAL) and anecdotes of both signs. No sign: not registered.
- Deribit's dollar price against Binance's USDT price: the ratio is mostly the value of USDT in dollars plus a
  difference of perpetual premia. The evidence found gives no clean sign (flows into USDT after downturns raising
  prices; a premium that follows crashes). Not registered.
- A venue's share of the volume (Upbit's or Deribit's coin volume against Binance's): unsigned; the attention evidence
  read (equities, search volume) gives momentum and long-run reversal, not a sign for a daily book on two coins; the
  two-week result I remember is in a version I did not fetch. Its signed forms would be close relatives of logged
  core runs (gen006_volume_reversal, gen001_taker_flow_long). Not registered.
- H1 split by venue (Upbit alone, Deribit alone): one bet twice; the aggregate is the human's idea and the minimum of
  two venues that KP-033's rule R5 asked for.

## 6. The data rules, made exact (g7_venues.py, g7_fields.py)

- Fields READ: the close of each venue bar (Upbit trade_price; Deribit close) and the kernel's own Binance closes.
  Every other column is stored raw and parsed but not read by any program. Upbit's won traded and Deribit's cost are
  never read (they would carry the rate or the contract's unit). Deribit's bars leave out block trades: its close is
  the last non-block trade of the hour, accepted as the venue's price.
- A bar's hour is its OPEN hour, UTC (Upbit: candle_date_time_utc, the candle's start; Deribit: the tick, established
  as the open in stage 0). Every kept bar opens on the hour; a duplicated hour with different values stops the store;
  a non-finite or non-positive close is a missing hour; nothing outside 2019-11-01 00:00 .. 2022-06-30 23:00 is kept.
- THE MARGIN. Neither venue states how soon a bar is published. The slot of kernel row t (the bar opening at t) uses
  venue hours h <= t - 1 only. With the engine's own convention (pipeline.Market.run: a weight decided at the close of
  bar t is the target executed at the open of bar t + 1), a venue bar h (closed at h + 1) can enter at the earliest the
  decision at the close of row h + 1, that is at time h + 2, ONE FULL HOUR after it closed, and the first trade it moves
  is at the open of the bar opening at h + 2: the coordinator's starting point, exactly. Binance's ratio in the same
  slot is taken at the venue bar's own hour, also <= t - 1. Proved on synthetic series with the kernel's engine (test
  5): a venue that leads Binance's ETH/BTC by one hour earns nothing (DEV Sharpe -0.15 without costs), by two hours it
  earns (79.5), and with a deliberate one-row look-ahead the one-hour lead earns (114.7); and by a series that encodes
  its own hour (test 3a: row t reads hour t - 1 exactly).
- A MISSING venue hour (Upbit makes no candle for an hour without a trade; outages): the venue's last hour with both
  coins' bars, if at most 6 hours older than t - 1 (the kernel's own staleness bound for mark_close and index_close),
  with Binance's ratio at that same hour; older: UNKNOWN, never zero, never filled. Both venues must be known for the
  aggregate. An unknown hour makes its day's bin unknown, and the book is flat on both coins for the decisions whose
  windows hold it (n = 28 days for the norm; test 9a: a 7-hour outage takes out exactly 28 daily decisions, one missing
  hour none).
- THE TRIPWIRE (KP-033; RESEARCH_PLAYBOOK 9): before any evaluation, `g7_run.py --coverage` runs each registered
  program through the kernel's interpreter on MASK frames (each slot 1.0 where known, NaN where not: no venue value
  enters) and counts the DEV daily decisions (the 912 rows at 23:00 UTC, where a daily signal changes) at which either
  coin's signal is unknown. Above 10% for any of the three programs: "stop" is written and every evaluation is refused
  for a ruling (test 9b: an 80-day outage, 108 of 912, stops; the clean synthetic world, 0 of 912, does not). The same
  file holds per venue and market the bars kept, the DEV hours without a bar, the rows filled as of, and the rows known.

## 7. The look-ahead guards

- D1 the margin and the as-of bound above, by construction in g7_fields.py; every quantity of row t reads venue bars
  of hours <= t - 1 and kernel rows <= t - 1 (the control's 28-day reference too; test 10).
- D2 the study's truncation test (g7_eval.truncation_test), for EVERY evaluation before any reading is trusted: six
  fixed cuts (2020-03-15 23:00, 2020-11-01 22:00, 2021-05-19 13:00, 2021-11-28 23:00, 2022-05-11 07:00, 2022-06-29
  23:00: four at or an hour before a daily decision, two mid-day) and two random DEV hours (seed logged). At each cut
  every kernel row after it and every venue bar the margin keeps out (open hour after cut - 1 hour) is dropped, the
  frames are rebuilt, the program is evaluated by the kernel's unit_full up to the cut, and weights, raw values and
  known flags of every row up to it must equal the full run's bit for bit; else the run is VOID (no reading). The
  kernel's own stage 1 (24 random cuts and DEV end, start cuts) runs as well. A daily program shows a one-hour leak
  only through the bin that closes at the cut, hence the cuts at decision bars (tests 6a to 6c: passes for H1, its
  control and its stale copy; fails on a deliberate one-row look-ahead at a decision bar, and at a mid-day cut for an
  hourly program).
- D3 the revision check (CONSTITUTION 3.2 (e)), the last step of stage 2: `g7_fetch.py --recheck` fetches a FIXED
  sample a second time (Upbit: per market the 200 hours before 2020-07-01, 2021-07-01 and 2022-07-01 00:00; Deribit:
  per instrument the 1,000 hours from 2020-07-01 00:00 and the 1,000 hours ending 2022-06-30 23:00; 10 requests, about
  3,200 bars per coin pair) and compares every field of every bar with the first fetch's bar of the same hour, exactly.
  Counts only (bars compared, bars and fields differing, hours in one fetch only) go to studies/kp033/
  g7_revision_check.json. Any difference: "stop", and the readings are reported to the coordinator with it before any
  is used. It runs after the evaluations, at least two hours after the first fetch (ruling R4).

## 8. The fetch plan (stage 2; g7_fetch.py --go; written, not run)

- Upbit: https://api.upbit.com/v1/candles/minutes/60, market KRW-BTC and KRW-ETH, count 200, `to` exclusive from
  2022-07-01T00:00:00Z backwards, each request ending where the previous began, down to 2019-11-01 00:00 (the last one
  fewer than 200): 117 requests per market, 234 in all, 23,352 hours each. Deribit:
  https://www.deribit.com/api/v2/public/get_tradingview_chart_data, BTC-PERPETUAL and ETH-PERPETUAL, resolution 60,
  windows of 1,000 hours [a, a + 999 h] from 2019-11-01 00:00, the last ending 2022-06-30 23:00: 24 per instrument, 48
  in all. Revision check: 6 Upbit and 4 Deribit requests. Nothing after 2022-06-30 23:00 UTC is ever named (the plan
  builder and the client refuse it; test 1). The two months before DEV are the programs' warm-up (if a venue has no
  bars there, the first weeks of DEV are without input and count in the tripwire).
- CAPS asked: Upbit 250 and Deribit 56 requests for all of stage 2, the revision check and any retry included. PACE:
  at least 5 seconds between two requests to a host (about 25 minutes in all). Each window once; a window already
  stored is not asked again; a 429 or 403 is waited out once, then the host is marked refused and the study stops for a
  report. Client: g7_client.py, which imports the stage-0 client unchanged (generic name data-research-script/1.0, no
  key, account, cookie, Origin, Referer or contact detail, no proxy, no redirect, verification never disabled) and only
  points its log at _build/kp033/ and sets this study's caps and two endpoints.
- Where things go: raw bodies exactly as received in _build/kp033/raw/<venue>/<market>/ and the re-read sample in
  _build/kp033/recheck/ (git-ignored, never in the repository); the request log and a manifest (status, bytes, sha256,
  rows, first and last hour; no value) in _build/kp033/. Committed after stage 2: the code, this plan, run_log.jsonl
  (readings), g7_coverage.json and g7_revision_check.json (counts). No data.

## 9. Run order and budget (g7_run.py enforces it; nothing is ever re-run)

| step | command (`.venv\Scripts\python.exe -I studies\kp033\...`) | when |
|---|---|---|
| 1 | g7_fetch.py --go | after this plan and the code are on the remote |
| 2 | g7_run.py --coverage | before any evaluation; STOP above 10%: report, nothing evaluated |
| 3 | g7_run.py kp033_h1_venue_gap | H1's default: S0 to S3 |
| 4 | g7_run.py kp033_h1_venue_gap_ctl | only if step 3 met S0 to S3: S4 |
| 5 | g7_run.py kp033_h1_venue_gap_stale | only if step 4 passed: S5 |
| 6 | g7_run.py kp033_h1_venue_gap --label corner08 | only if step 5 passed: S6 |
| 7 | g7_run.py kp033_h1_venue_gap --label corner12 | only if step 6 passed: S6 |
| 8 | g7_fetch.py --recheck | always, last; STOP on any difference |
| 9 | g7_run.py --summary | the verdict |

At most 5 evaluations of the 14 allowed; one at a time under the memory floor (1,000,000 KB physical, 4,000,000 KB
commit). A void run (truncation test failed) or a fault is reported, not mended; any amendment is written before the
first run. No sign, default, window, margin or item changes once the first series is fetched. A survivor of S0 to S6
goes to the coordinator's reading (S7); it is not a result. No survivor: by KP-033's rule the study closes with no pass.

## 10. Requests to the coordinator

- R1: one hypothesis, not three: the evidence gave a sign for no other construction (section 5). Accept?
- R2: is H1's sign, from the error-correction of one asset's prices across venues with Makarov and Schoar as the
  documented fact, "taken from outside evidence" in your reading? The same evidence says its size is small.
- R3: the margin: venue hour h usable from kernel row h + 1 (first trade at the open of h + 2, one full hour after the
  bar closed), as you proposed. And the as-of bound of 6 hours borrowed from the kernel's mark and index rule. Accept?
- R4: the revision check at the end of stage 2 (about two hours after the first fetch), 10 windows, exact equality,
  any difference stops. Do you want a longer delay (a later day) before it?
- R5: the control: Binance's own ETH/BTC ratio against its 28-day average, in the place of the venues' ratio
  (coverage matched). Accept as KP-033's "its price against its own average"?
- R6: the fetch caps (Upbit 250, Deribit 56) and the warm-up of two months before DEV. Accept?
- R7: Deribit's terms ask for no redundant calls: every window is asked once and the revision check re-reads 4 of its
  48 windows. Acceptable, or should the Deribit part of the revision check be dropped?

## 11. Stage-1 checks

Parse check: three of three (constant probe included; H1 and its control canonical 8d80f969e2855195, lookback 863 h;
the stale copy 1,727 h). g7_synthetic_tests.py: 21 of 21 checks pass (fetch plan and refusals; parsing; alignment and
the as-of bound; the won rate cancelling; the margin with the kernel's engine; the truncation test passing and failing
as it must; future rows; the pair; missing hours and the tripwire; the control's coverage and reference; the pipeline
and the budget). g7_fetch.py without --go: the plan printed, no folder made (_build/kp033/ does not exist).
tests/test_structure.py: 9 passed. omr.kernel_lock verify: OK, semantic 7d923e7e2375986d, sealed (core 0.05, top30
0.1).

Written 2026-11-29 21:50 +08:00. No request was made to Upbit, Deribit or any other data service in this stage, no
venue series was opened, and no program was evaluated on real data.

## 12. Coordinator's rulings before any run (2026-11-29, about 22:00; the plan above is unchanged)

Gate: the coordinator read this plan and the programs, checked that no file of the kernel's engine, pipeline,
sandbox or statistics reads the two slot columns, and ran g7_synthetic_tests.py itself (21 of 21; _build/kp033/
did not exist: nothing fetched).

- C1 (R1): ONE hypothesis is accepted. KP-033 allows up to three; a construction whose sign the evidence does
  not give stays out.
- C2 (R2): the sign is accepted as taken from outside evidence: gaps between venues are documented to persist
  and to close, and a venue's price moves toward the others' or not at all. The evidence does not say that
  Binance is the side that moves; that is what the run tests. The sign is never turned: a loss is a loss, not a
  finding for the opposite book.
- C3 (R3): the margin (venue hour h from kernel row h + 1; the first trade it moves is at the open of h + 2) and
  the as-of bound of 6 hours are accepted.
- C4 (R5), the controls: TWO, and H1 must beat EACH by 1.000 (S4 is read on the smaller difference).
  - Control A, as written: kp033_h1_venue_gap_ctl, Binance's own ratio against its 28-day average.
  - Control B, added: kp033_h1_venue_gap_ctlx, the same program line for line, with volume := Binance's own
    INDEX ratio (ETH index_close / BTC index_close) at the same hour as H1's slot, under the same margin and
    as-of bound, and taker_buy_volume := Rb as in H1 (for BTCUSDT both inverted); served only where H1's slots
    are known. Why: the gap between the other venues and Binance's perpetual contains the perpetuals' own
    premium over their index, ETH's less BTC's, which the kernel already holds, and a book on premium is a
    family this project has seen earn on DEV and fail on VAL. KP-033 asks that the other venues add to what
    the Binance tape already says; the index is part of that tape. Control B holds that part; what H1 earns
    above it is what the other venues bring.
  - Order: step 4 control A, then step 4b control B, each only if the step before passed; then the stale copy
    and the corners as written. At most 6 evaluations of the 14 allowed.
- C5 (R4, R7): the revision check at the end of stage 2 stands, Deribit's four requests included. Added: if H1
  survives S0 to S6, the same sample is read a second time at least 24 hours later, and nothing is put to the
  human before it agrees. With no survivor no later reading is made.
- C6 (R6): the caps (Upbit 250, Deribit 56) and the warm-up from 2019-11-01 are accepted. Bars before 2020 are
  not held back.
- C7, a check of the harness, added: before the coverage step, one logged core program of generation 6 that
  reads neither slot column is run through this study's runner on frames with the slots replaced, and its DEV
  Sharpe after costs, its average net exposure and its three year rows must equal its row in the sandbox log
  to three decimals. A difference stops the study. It evaluates no registered program and reads nothing new,
  so it is not one of the 14.
- C8: nothing else is changed. The pass rule is KP-033's; S7, if it comes to that, weighs what the two controls
  show and the history of the premium family.
- Stage 1b: the researcher writes control B (its program, its slots, its synthetic checks: coverage matched,
  rows before the row only, the truncation test passing) and the harness check, and appends its checks below.
  The plan and the code are committed and pushed after that and before the first request of stage 2.

## 13. Stage 1b (appended by the researcher, 2026-11-29 22:05 +08:00; the 28,676 bytes above, sha256 2da387d6c9b5c070..., are unchanged)

What was written, under rulings C4 and C7 (nothing fetched, nothing registered evaluated):
- studies/kp033/programs/kp033_h1_venue_gap_ctlx.omr, CONTROL B: H1's program line for line (the same family, kind,
  params and body; canonical form 8d80f969e2855195, the same as H1's and control A's; parse OK with the constant probe).
- g7_fields.py: the slot map "control_index": volume := Binance's own INDEX ratio, ETH index_close / BTC index_close,
  of the SAME as-of hour(s) h' as H1's slot (venue hours <= t - 1, at most 6 hours back), geometric mean over the two
  venues' hours like H1's; taker_buy_volume := Binance's perpetual ratio exactly as in H1; for BTCUSDT both inverted;
  served only where H1's slots are known. The index bar of hour h' itself must exist for both coins (the frame's
  index_klines.new at h'); the as-of filled index column is never used across hours: a missing index bar makes control
  B unknown at that row, never filled.
- g7_run.py: control B registered; the order of C4 enforced (control A only after S0 to S3; control B only if H1 beat
  control A by 1.000; the stale copy only if H1 beat control B by 1.000; then the corners); S4 in --summary is the
  smaller of the two differences; --coverage counts the tripwire for control B too, the DEV rows at which H1 is known
  and control B's index is not, and control B's DEV decisions lost to index gaps (from masks, as for the tripwire).
  --harness (stage 2, the real venue slots) and --harness-made-up (stage 1b only) for ruling C7; --coverage and every
  evaluation are refused until g7_harness.json shows the harness passed on the venue slots.
- g7_synthetic_tests.py: five new checks; README section updated.

The harness (C7). Program chosen: strategies/gen006_wick_rejection.omr (C-05). It reads open, high, low and close only:
neither slot column, and no mark, index or funding input. It is the generation-6 core book whose average exposure is
far from zero (0.338; C-02's was 0.000, which would make that comparison empty), its three year rows have both signs,
and C-04 (volume) cannot be used. The sandbox log's row of that run holds the DEV Sharpe, the direction changes and the
rebalances only; the average net and gross exposure, costs, funding and year rows are those the same run printed,
tabled in generations/gen006/PLAN.md (run log, row 4). Run once in stage 1b on the kernel's real DEV frames with
made-up slot values (log-normal, 5% unknown; no venue data), through g7_eval (the kernel's stage 1 with 24 cuts, the
core engine) (g7_harness_stage1b.json):

| reading | logged / printed | reproduced | equal |
|---|---|---|---|
| DEV Sharpe (sandbox log) | 0.21889640994261533 | 0.21889640994261533 | yes, bit for bit |
| direction changes; rebalances (sandbox log) | 358; 1585 | 358; 1585 | yes |
| avg net; avg gross (printed) | 0.338; 0.642 | 0.337645; 0.642049 | yes, 3 decimals |
| costs; funding paid (printed) | 0.2479; 0.2550 | 0.247947; 0.254977 | yes, 4 decimals |
| years 2020 / 2021 / 2022 Sharpe (printed) | 0.517 / 0.436 / -1.007 | 0.516524 / 0.435961 / -1.006931 | yes, 3 decimals |

So with slots replaced the study's path reproduces the logged core run. In stage 2 the same command runs on the real
venue slots before the coverage step; a difference stops the study.

The amended run table (C4, C5, C7; g7_run.py enforces steps 2 to 7):

| step | command (`.venv\Scripts\python.exe -I studies\kp033\...`) | when |
|---|---|---|
| 1 | g7_fetch.py --go | after this plan and the code are on the remote |
| 1b | g7_run.py --harness | before the coverage step; any difference: STOP, report |
| 2 | g7_run.py --coverage | tripwire for H1, control A, control B and the stale copy; STOP above 10% |
| 3 | g7_run.py kp033_h1_venue_gap | H1's default: S0 to S3 |
| 4 | g7_run.py kp033_h1_venue_gap_ctl | only if step 3 met S0 to S3: control A |
| 4b | g7_run.py kp033_h1_venue_gap_ctlx | only if H1 beat control A by 1.000: control B (S4 = the smaller difference) |
| 5 | g7_run.py kp033_h1_venue_gap_stale | only if H1 beat control B by 1.000: S5 |
| 6 | g7_run.py kp033_h1_venue_gap --label corner08 | only if step 5 passed: S6 |
| 7 | g7_run.py kp033_h1_venue_gap --label corner12 | only if step 6 passed: S6 |
| 8 | g7_fetch.py --recheck | always, last; STOP on any difference |
| 8b | g7_fetch.py --recheck again, at least 24 hours later | only if H1 survives S0 to S6 (C5) |
| 9 | g7_run.py --summary | the verdict |

At most 6 evaluations of the 14 allowed; the harness check is not one of them and writes no ledger row. (Step 8b
writes its counts over the first re-read's file; that file and the first reading are kept in the run's report.)

Checks: parse four of four. g7_synthetic_tests.py 26 of 26 (the 21 of stage 1 and five new: the truncation test
passing on control B; control B known only where H1 is and reading index and perpetual rows before the row only; a
missing index bar at H1's hour making control B unknown, never filled; the budget's order of control A, control B,
stale copy, corners; the harness program identical with the slots replaced, made-up and venue, and the gate refusing
without a passed harness). The harness on real DEV frames with made-up slots: every reading equal (above).
tests/test_structure.py: 9 passed. omr.kernel_lock verify: OK, sealed. g7_fetch.py without --go: nothing fetched,
_build/kp033/ does not exist.

Nothing was fetched: no request to Upbit, Deribit or any other data service was made in stage 1b, no venue series was
opened, and no registered program was evaluated.

Correction to step 8b above (written before any request; no rule changed): the second reading is
`g7_fetch.py --recheck --second`, which fetches the same 10 windows into its own folder _build/kp033/recheck2/ and
writes its own counts to studies/kp033/g7_revision_check_2.json; the first reading's file is kept, not overwritten (as
first written, a plain second --recheck would have found the windows already stored and asked nothing). Its 10
requests fit the caps of C6 only if stage 2 needs no retry at Deribit (48 + 4 + 4 = 56 of 56; Upbit 234 + 6 + 6 = 246
of 250); if retries were spent, the second reading waits for the coordinator's word on the cap.

## 14. Stage 2: run log, amendments, readings (appended by the researcher; the plan above is unchanged)

(Appended below section 13 so that the 35,007 bytes pre-registered as 08643f3 (sha256 61167d210fec4917...) stay an
unchanged prefix. Before the first request: `git log --oneline -1` and `git rev-parse origin/main` both 08643f3. Every
step from the project root with `.venv\Scripts\python.exe -I`, in the order of section 13's table, each once; every
python step started with at least 4.1 million KB of physical and 12.3 million KB of virtual memory free. Times are
UTC on the day of stage 2. Outputs saved as ASCII in the session scratch folder gen007_r1/ (fetch_go.txt,
step1b_harness.txt, step2_coverage.txt, step3_h1.txt, step8_recheck.txt, step9_summary.txt); the numbers below are
read from the study's files by a script, not copied by hand. No price or volume value of a venue is written here.)

Requests (the request log, _build/kp033/requests_log.jsonl, 292 rows): Upbit 240 of its cap of 250 (234 for the fetch,
6 for the revision check; api.upbit.com only), Deribit 52 of 56 (48 and 4; www.deribit.com only); every answer HTTP
200; every request by the stage-0 client unchanged (python urllib; no curl fallback, no retry, no refusal, no
certificate failure, no refusal record written); the smallest gap between two requests to the same host 5.2 s; first
request 14:04:38.9, last 16:06:08.0. No window ending after 2022-06-30 23:00 UTC was named, and no bar after it came
back.

Step 1, the fetch (`g7_fetch.py --go`, 14:04:38 to 14:28:56): 282 bodies kept, none bad (0 dropped at the ceiling, 0
before the floor, 0 bad closes). Bars kept, 2019-11-01 00:00 .. 2022-06-30 23:00:

| market | bars | DEV hours without a bar (of 21,888) |
|---|---|---|
| Upbit KRW-BTC | 23,323 | 29 |
| Upbit KRW-ETH | 23,321 | 30 |
| Deribit BTC-PERPETUAL | 23,352 | 0 |
| Deribit ETH-PERPETUAL | 23,352 | 0 |

(Upbit's 117 windows of 200 candles overlap where hours have no candle; the overlapping candles were identical and
are kept once.)

Step 1b, the harness (`g7_run.py --harness`, venue slots; studies/kp033/g7_harness.json): gen006_wick_rejection
reproduced, every reading equal: DEV Sharpe 0.21889640994261533 against the sandbox log's 0.21889640994261533 (bit
for bit); direction changes 358 and rebalances 1585 against 358 and 1585; against the printed numbers, avg net 0.338
(0.337645), avg gross 0.642 (0.642049), costs 0.2479 (0.247947), funding paid 0.2550 (0.254977), years 2020 / 2021 /
2022 0.517 / 0.436 / -1.007 (0.516524 / 0.435961 / -1.006931). No stop.

Step 2, the coverage count (`g7_run.py --coverage`; studies/kp033/g7_coverage.json): on the 21,888 DEV rows the
aggregate venue ratio is known on all 21,888 (Upbit's ratio filled as of on 31 rows, never more than 6 hours back;
Deribit's on none); Binance's index bar exists at every DEV hour (0 rows at which H1 is known and control B's index is
not). DEV daily decisions without input, from masks: H1 0 of 912 (0.0%); control A 18 (2.0%: 2020-01-01 to 01-18,
its 28-day Binance reference and the norm after it start with the kernel's ETH frame, which begins 2019-11-27);
control B 19 (2.1%: 2020-01-01 to 01-19; the kernel's index bars begin 2019-12-23 11:00, so control B's norm is
complete from 2020-01-20; the coverage file counts these 19 as "lost to index gaps"; no index hour is missing inside
DEV); the stale copy 23 (2.5%, its 30-day lag). Tripwire (10%): not set.

Step 3, H1's default (`g7_run.py kp033_h1_venue_gap`, from 14:30:33, 6.7 s; one row of studies/kp033/run_log.jsonl):

| run | truncation test | S0 (stage 1; chg; liq.) | DEV SR | avg gross | avg net | costs | funding paid | 2020 | 2021 | 2022H1 | item | outcome |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| H1 kp033_h1_venue_gap (m 3, n 28, k 2.0) | PASS, 8 cuts | pass (25 cuts and 6 start cuts OK; 388; False) | -0.056 | 0.307 | 0.000 | 0.1156 | -0.0097 | -0.090 | 0.041 | -0.299 | S2 | FAIL |

The truncation test's cuts, every one equal bit for bit (rows with a known value up to the cut 1,945 to 22,009): the
six fixed (2020-03-15 23:00, 2020-11-01 22:00, 2021-05-19 13:00, 2021-11-28 23:00, 2022-05-11 07:00, 2022-06-29 23:00)
and two random (2020-07-06 11:00, 2020-08-29 00:00). Other printed numbers: PSR(0) 0.465, total -0.030, CAGR -0.012,
maxDD 0.146, Calmar -0.082, rebalances 1348, year returns -0.018 / -0.002 / -0.010 (the 2021 row has a return of
-0.002 and a Sharpe of +0.041; S3 reads the Sharpe column), the known share of DEV hours 1.000, benchmark 0.925 (maxDD
0.766). No Sharpe before costs is printed in unit core (the core path has no G4 reading).

Steps 4, 4b, 5, 6 and 7 NOT RUN: H1 met S0 and S1 and failed S2 (and S3), so by the order of section 13 no control
(A or B), no stale copy and no corner was due. One evaluation of the 14 allowed.

Step 8, the revision check (`g7_fetch.py --recheck`, 16:05:23 to 16:06:09, two hours and one minute after the first
request, as section 7 fixed; studies/kp033/g7_revision_check.json): 10 windows re-read, all HTTP 200, every field of
every bar equal to the first fetch's bar of the same hour, no hour in one fetch only:

| market | windows (end of window) | rows re-read | rows compared | bars differing | fields differing | equal |
|---|---|---|---|---|---|---|
| Upbit KRW-BTC | 3 (2020-06-30 23:00, 2021-06-30 23:00, 2022-06-30 23:00), 200 each | 600 | 600 | 0 | 0 of 7 | yes |
| Upbit KRW-ETH | the same | 600 | 600 | 0 | 0 of 7 | yes |
| Deribit BTC-PERPETUAL | 2 (2020-07-01 00:00 .. 08-11 15:00; 2022-05-20 08:00 .. 06-30 23:00), 1,000 each | 2,000 | 2,000 | 0 | 0 of 6 | yes |
| Deribit ETH-PERPETUAL | the same | 2,000 | 2,000 | 0 | 0 of 6 | yes |

No stop. The second reading (C5) is not due: there is no survivor.

Step 9 (`g7_run.py --summary`): 1 evaluation logged (cap 14); H1: S0 to S3 not met, first failed S2; S4 to S6 not
reached; survives S0 to S6: no. "no survivor: by the rule fixed in KP-033 the study closes with no pass".

## Amendments (round 1), stage 2

none: no program, default, sign, window, margin, bound, screen item or order was changed after the first request,
nothing was re-run, and in the repository no file but the four outputs named in section 8 and this section was
written.

## The round's reading

| item | H1 kp033_h1_venue_gap |
|---|---|
| S0 (stage 1 PASS, not liquidated) | pass (388 direction changes) |
| S1 (abs avg net <= 0.200) | pass (0.000) |
| S2 (DEV Sharpe after costs >= 1.500) | FAIL (-0.056) |
| S3 (2020, 2021, 2022H1 Sharpe > 0) | FAIL (-0.090, 0.041, -0.299) |
| S4 (at least 1.000 above control A and above control B) | not reached |
| S5 (stale copy under half), S6 (both corners) | not reached |

By the rule fixed in KP-033 and made exact in this plan: H1 fails the screen at S2; there is NO survivor of S0 to S6,
so the premise study of trading on the exchanges taken together closes with no pass, nothing goes to the
coordinator's reading or to the human as a candidate, and no counted trial follows.

## DEV observations (round 1; NOT hypotheses)

- The other venues' relative price of ETH against BTC, taken against its own four-week norm, did not time Binance's
  ETH/BTC on DEV: -0.056 after costs, close to zero in every year, at an average gross of only 0.307 (the shock seldom
  reached full size). Its costs, 0.116 of equity over DEV, exceed the book's loss of 0.030: before costs it was
  slightly positive (about +0.09 of equity over 2.5 years by simple addition; not a Sharpe and not a finding).
- What it does not say: lead-lag at minutes, trades, the split into buying and selling and liquidations were not in
  the data; one construction, one default and one DEV period were read. Its mirror (betting that Binance moves away
  from the other venues) would be a flipped reading of this DEV, not a discovery (C2).
- The data were clean: both venues answered every request at their published pace; Deribit had every hour; Upbit's
  won markets lacked 29 and 30 DEV hours, none in a run long enough to leave the 6-hour bound; Binance's index had
  every DEV hour; the 10 re-read windows matched field for field two hours later. Coverage decided nothing.
- The harness reproduced a logged core run to the last bit with the real venue fields in the slots: the study measured
  what the core sandbox would have measured.
- WEAK: one DEV period, one default, one hypothesis; nothing here is a parameter recommendation.
