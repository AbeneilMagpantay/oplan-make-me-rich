# Generation 6 - PLAN (version 1, round 1, unit core; pre-registered 2026-11-29 before any generation-6 sandbox run)

One wide screen of symmetric (long and short) timing rules on the BTC and ETH perpetuals: the one step named in
RESEARCH_PLAYBOOK 8c, ordered by the human's word "continue" of 2026-11-29.

Researcher session for generation 6, round 1, stage 1. A fresh session: everything it knows of the project comes from
the files named below. Stage 1 writes this plan and the programs only; no sandbox run, no evaluation and no data
access of any kind happened. The coordinator commits plan and programs to the remote before ordering stage 2.

## 1. Head

- Kernel: `omr.status` OK d09812fdec752a17, semantic 7d923e7e2375986d, text b74122f3f9821056, sealed (G6 core 0.05,
  top30 0.10); `omr.kernel_lock verify` OK (40 semantic files, 39 text files). Data research_hash 28d9084a8c5c7659,
  validated, snapshot_end 2026-11-18.
- Ledger: M = 6 (generation 0: 4, 1: 1, 2: 1), N 5.90, rho 0.021, Tier 1 0, pool 0 of 5, one stage-1 rejection;
  `omr.ledger verify` OK, six chains (sandbox log 95 rows, of which 19 are core runs, all of generation 1).
- Read: RESEARCH_PLAYBOOK.md (all; 3, 4, 5, 8b and 8c with care); LANGUAGE.md (all); KERNEL_PROPOSALS.md (the last
  three entries); generations/META_REVIEW_2026-11-29.md (sections 0, 1.6, 1.7, 2.4 to 2.9, 3, 4, 5, appendices A and B,
  the coordinator's note); LESSONS.md (1 to 86; 1 to 12 and 82 to 86 with care); generations/gen000 and gen001
  (PLAN.md and REPORT.md); strategies/gen000_*.omr and gen001_*.omr (all eleven); CONSTITUTION.md sections 3 to 7
  and 13; omr/constants.py (core cost rate). Code, read only: omr/sandbox.py, omr/engine.py (what `avg net` is),
  omr/evaluate.py (check_generation), omr/lang.py (that parse_file runs the constant probe). Shapes and analogs: the
  top30 programs gen002_premium_shock, gen002_resid_skew, gen002_small_tickets, gen002_absorbed_flow,
  gen003_w04/w05/w06/w07, x03, x04, y01, y06, gen004_t01, t03, t04.
- Not opened: data/, ledger/returns/, ledger/trials/, calibration files, audits/. Run: `omr.status`,
  `omr.ledger summary`, `omr.ledger verify`, `omr.kernel_lock verify`, the coordinator's parse check (scratch
  gen002/parse_check.py: omr.lang.parse_file, which also runs the constant probe on the kernel's synthetic panel),
  one count of the sandbox log's core rows (by text search), and a line-end check of my own files.
- Numbers seen before writing: every DEV and VAL number of generations 0 and 1 (REPORTs and the generation-1 run log;
  the DEV benchmark, long BTC and ETH half each, read 0.925), the six counted trials' VAL rows, and the 68 top30 DEV
  readings of the review's appendix A (with their per-year Sharpes). No DEV or VAL number exists for any program
  below.
- Files of this version: this text and 24 programs, strategies/gen006_<idea>.omr (8 ideas), gen006_<idea>_ctl.omr (8
  controls) and gen006_<idea>_stale.omr (8 stale copies). Nothing else in the project was written.

## 2. The order (RESEARCH_PLAYBOOK 8c and KERNEL_PROPOSALS.md, entry of 2026-11-29 "continue"; unchanged)

8 to 10 symmetric timing ideas on BTC and ETH in unit core, at most two per mechanism class, none a mirror or close
relative of a logged core run; each with its sign, defaults, bar check with the finish line, regime exposure and
outside evidence; one default sandbox run each on DEV. Pass rule, fixed in the review before any idea was written:
average exposure over DEV within 0.2 of zero; a survivor needs a DEV Sharpe of at least 1.5 AND each of 2020, 2021 and
2022H1 positive AND at least 1.0 above a control with the same average exposure AND a copy of its own weights lagged 30
days earning under half its DEV Sharpe; then both G5 corners positive and the coordinator's reading; at most ONE counted
trial (M would rise to 7, the live line to about 1.76). No survivor: the arena is closed. Budget: at most 10 default
runs, then for a survivor only its control, its stale copy and its two corners; at most 24 sandbox runs in all.

I register EIGHT ideas, not ten. Section 7 lists the candidates I dropped and why; I did not find a ninth that was new,
symmetric, not a close relative of a core run, not a mirror of a top30 DEV result and not an encoding of remembered
history.

## 3. The screen made exact (with the tools as they are; fixed now, before any run)

### 3.1 What a core sandbox run prints, and where each item is read

`python -m omr.sandbox <file>` on a core program (omr/sandbox.py, read only) runs stage 1 exactly as the evaluator
(truncation self-check with 24 cuts, activity_dev), then the core engine from DEV start to DEV end at 7.5 bps per side
with funding, and prints: the stage-1 line (`direction changes (DEV) N ... -> PASS` or `-> activity_dev`); `DEV
Sharpe`, PSR(0), total, CAGR, maxDD, Calmar; `rebalances  avg gross  avg net  funding paid  costs  liquidated`; the
benchmark's DEV Sharpe; and a year table (`year days return sharpe maxDD`) with rows 2020, 2021 and 2022 (DEV ends
2022-06-30, so the 2022 row IS 2022H1). For a core program it prints no G2, G4, next30 or paired reading (those are
top30 only), and nothing about G8 (the eight extended perps).

`avg net` is `run.net.mean()` (omr/engine.py): at every DEV hourly bar, the signed sum over BTC and ETH of the
post-trade holdings over equity, averaged over all DEV bars (flat bars, the warm-up included, count as 0). For kind
single each coin carries signal / 2, so avg net is in units of equity, between -1 and 1. That IS the average exposure
over DEV; no new tool is needed.

### 3.2 The items, in the order they are applied

- S0 (stage 1, the kernel's own): the default run prints `-> PASS` (at least 20 DEV direction changes) and
  `liquidated False`. A program that fails here could never be a trial; it fails the screen.
- S1 (exposure): |avg net| <= 0.200 as printed (three decimals; 0.200 passes).
- S2 (size): `DEV Sharpe` >= 1.500 as printed.
- S3 (years): the Sharpe column of the 2020, 2021 and 2022 rows each > 0.000. A missing row fails.
  S0 to S3 are all read from the ONE default run. An idea that passes them is a "default survivor".
- S4 (control; LESSONS 11): idea's DEV Sharpe minus the control's DEV Sharpe >= 1.000. The control is
  gen006_<idea>_ctl.omr, run once with `--set e=<the idea's printed avg net>` (section 3.3).
- S5 (stale copy): the stale copy's DEV Sharpe < 0.5 x the idea's DEV Sharpe. The stale copy is
  gen006_<idea>_stale.omr, run once at its defaults (section 3.4).
- S6 (G5 corners): the idea run with every declared param at 0.8 x default, and again at 1.2 x default (section 3.5):
  both DEV Sharpes > 0.000.
- S7: the coordinator's reading (source read of RESEARCH_PLAYBOOK 5 and judgement) and decision; at most ONE counted
  trial in the round. The researcher submits nothing.

Per default survivor, S4 to S6 are run in the order control, stale copy, 0.8 corner, 1.2 corner, and that idea's runs
stop at its first failed item (each item is necessary, so a later run could not change its verdict). No survivor of
S0 to S6: the arena is closed (RESEARCH_PLAYBOOK 8c).

### 3.3 The control: a constant exposure, pre-registered as a program

Each control is the idea's own program with one more param `e = param(0.1, -0.2, 0.2)` and the last line replaced by
`signal = e + 0 * x`, where x is the idea's signal expression. The term `0 * x` carries no value (it is exactly 0 where
x is finite); it gives the control the idea's own knownness, so the control holds net exposure e (e / 2 on each coin)
on exactly the rows where the idea's signal is known and finite, and is flat during the idea's warm-up and gaps. It
passes the constant probe because e moves under jitter (the parse check printed OK). It never changes direction, so
stage 1 prints `activity_dev` by design (as gen001_diag_volsized_long did); only its DEV Sharpe is read. `e` is set at
run time to the idea's printed avg net, which S1 has already bounded to [-0.2, 0.2], inside e's declared range.

What it will read, known from the engine before any run (said now so that nobody reads it as a finding): a constant
exposure has about the benchmark's Sharpe with the sign of e, whatever its size (the DEV benchmark read 0.925 in
generation 1), and the engine trades only when a weight is more than 0.01 off target, so with |e| <= 0.02 (0.01 a
coin) it never trades and reads 0. Hence S4 asks a net-long idea (avg net > 0.02) for a DEV Sharpe of about 1.9, and
adds nothing to S2 for an idea with avg net <= 0.02. I keep the item exactly as fixed: the asymmetry protects in the
direction in which DEV's drift could carry a book. The control's printed Sharpe, not this expectation, is what S4
uses. (Request R5.)

### 3.4 The stale copy: the idea's weights 30 days late, pre-registered as a program

Every idea's signal is a DAILY series (each is built from daily bars or `tf_mean(., daily)`; rolling functions on it
count days), so the language can lag it by 30 days directly: each stale copy is the idea's program with one more
param `late = param(30, 24, 36)` and the last line `signal = lag(x, late)` (the parse check confirms the lag counts
days: each stale copy's lookback is its idea's plus 36 x 24 hours at the high). On every row it trades the weights the
idea held 30 days earlier (clipping and the weight rule commute with the lag; a NaN lags into a flat row), and it pays
its own costs. Its warm-up is 30 days longer than the idea's. One difference, from LANGUAGE.md section 6: `lag` is a
windowed function, so the stale copy is known at t only if x is known on every day from t - 30 to t; a day on which
the idea's input is unknown (an index or mark gap, for C-01 and C-02) flattens the stale copy for 30 days. That can
only pull its Sharpe toward 0, which makes S5 easier to pass; the run log records the stale copy's avg gross next to
the idea's so that the coordinator can see it. Run once at its defaults (late = 30).

### 3.5 The corners

`--set` moves declared params only. None of the eight ideas has a jitterable literal (only the literal 0 and window
literals 1 occur), so the corners move everything G5 would move. Integers are rounded to the nearest integer (no case
here is left unchanged by rounding). Every value is inside its declared range. Each value below is passed as its own
`--set name=value` on the idea's file (for example `--set m=2 --set n=22 --set k=1.6`).

| idea | 0.8 corner | 1.2 corner |
|---|---|---|
| C-01 premium_shock | m=2 n=22 k=1.6 | m=4 n=34 k=2.4 |
| C-02 mark_dislocation | m=2 n=22 k=1.6 | m=4 n=34 k=2.4 |
| C-03 ticket_flow | m=2 n=22 k=0.8 | m=4 n=34 k=1.2 |
| C-04 volume_reversal | m=4 n=22 k=0.24 | m=6 n=34 k=0.36 |
| C-05 wick_rejection | m=4 n=22 k=0.4 | m=6 n=34 k=0.6 |
| C-06 skew_fade | m=11 k=0.8 | m=17 k=1.2 |
| C-07 session_split | a=12 b=17 m=4 n=22 k=0.8 | a=18 b=25 m=6 n=34 k=1.2 |
| C-08 impact_asymmetry | m=11 n=22 k=1.6 | m=17 n=34 k=2.4 |

### 3.6 Run order and budget

1. Runs 1 to 8: the eight default runs, in registration order C-01 to C-08, each
   `.venv\Scripts\python.exe -m omr.sandbox strategies\gen006_<idea>.omr` (full stage 1, no `--quick`, no `--set`).
   All eight are run whatever the earlier results.
2. Then, for each default survivor in registration order: control (`... gen006_<idea>_ctl.omr --set e=<avg net>`),
   stale copy (`... gen006_<idea>_stale.omr`), 0.8 corner, 1.2 corner, stopping at the idea's first failed item.
3. Budget: 8 + at most 4 per default survivor, never more than 24. With five or more default survivors the 24 could
   not cover them all: I stop after the eight defaults and ask the coordinator (it would itself be a sign of a shared
   cause such as drift).
4. A `kernel_fault` (stage 1 or the run): stop and report; nothing is re-run. Nothing is re-run in any case: no other
   param value, no `--quick`, no repeat of a run.
5. Every run goes into the run log (section 9) as printed, the numbers not used by the screen included (avg gross,
   costs, rebalances, maxDD), and |avg net| / avg gross is recorded for the coordinator's reading only (R6).

### 3.7 What the screen can and cannot tell (arithmetic, before any run)

DEV holds 912 days; the null standard error of a DEV Sharpe is about 0.63 (1.0 for a full year, 1.42 for 2022H1;
review header). With no edge and a cost drag of 0.15 to 0.2, a default reaches S2 about 1 time in 220 to 280; S3 then
passes about 0.9 of such lucky draws, S4 about 0.7 (it bites only on net-long ideas), S5 about 0.9 and S6 about 0.9,
so about 1 idea in 450 to 550 survives by luck, and with eight ideas about 1 round in 55 to 70 hands a no-edge rule to
the coordinator. With a true Sharpe after costs of 1.5 that is the same in DEV, an idea survives about 0.25 to 0.3 of
the time (S2 0.5; S4 about 0.5 for a net-long idea). DEV readings have shrunk to about a third in VAL (review 1.7):
the screen kills, it does not select. The screen reads neither G8 (the eight extended perps) nor any stress (G2, G4):
a survivor meets them only in a counted trial. My estimates; the steps are treated as independent.

## 4. Numbers common to every bar check

- Cost rate in unit core: 7.5 bps per side (5.5 fee + 2 slippage, omr/constants.py); G4 doubles it.
- Cost drag in Sharpe units = 0.00075 x (equity traded a year) / (the book's annual volatility). All eight ideas set
  a continuous position from a daily statistic averaged over m days. For such a signal, with roughly independent daily
  inputs, equity traded a year is about 365 x E|daily change of the signal| and the book's volatility about 0.7 x the
  average gross (a BTC/ETH book's volatility of about 0.6 to 0.8 a year in 2020 to 2022: REMEMBERED, unverified), which
  gives a drag of about 0.55 / sqrt(m), whatever the scale k: about 0.32 for m = 3, 0.25 for m = 5, 0.15 for m = 14.
  Persistent inputs lower it, clipping at full size lowers it, signals that disagree across the two coins raise it. Each
  entry gives a range; the sandbox's `costs` line will show the cost actually paid over DEV.
- Tier 1 in unit core: G1 needs an observed VAL Sharpe of about 0.74 (PSR(0) >= 0.90 over three years); the
  calibration passes a true VAL Sharpe after costs of 1.0 in 50 to 63% of worlds and 1.5 in 81 to 91% at G6 0.05
  (LESSONS 37), UPPER BOUNDS (G5 passed automatically and G8 not run; LESSONS 83). So Tier 1 needs a true Sharpe after
  costs of about 1.0 for even odds and 1.5 for the measured four in five; before costs, add the idea's drag.
- The finish line: if this round's one counted trial is spent, M = 7 and the live gate (CONSTITUTION 11, a deflated
  Sharpe of 0.95 over VAL plus 60 days) needs an OBSERVED Sharpe after costs of about 1.76 (LESSONS 83); a true 1.5
  reaches such a line about 0.36 of the time, a true 2.0 about 0.70 (review 2.9, at M = 6).
- Money: deploy_scale = min(1, 0.20 / max drawdown over DEV+VAL) (CONSTITUTION 4); the core trials ran 0.21 to 0.52.
  It sets the account's drawdown at 20%, which puts account volatility at about 0.10 to 0.13 for a book whose drawdown
  is 1.5 to 2 times its annual volatility. On 1,000 USD that is about 150 to 200 USD a year at a true Sharpe after
  costs of 1.5, about 175 to 230 at 1.76, about 200 to 260 at 2.0 (my estimate, in line with review 3.3), with a losing
  year about 1 time in 15 at 1.5. Live fills would not follow the backtest at this size: the engine re-trades whenever
  a weight is 0.01 (10 USD) off target, and by my memory (unverified) the exchange's minimum order is about 100 USDT on
  BTCUSDT and 20 USDT on ETHUSDT; a passing rule would need a coarser live execution rule (not part of this screen).
- Each entry's bar line therefore gives only the idea's drag and the before-cost figures it implies; the rest is the
  same for all eight: the live line is 1.76 observed after costs (1.76 plus the drag before costs), and because the
  deploy scale fixes the drawdown, the money depends on the true Sharpe after costs, not on which idea earns it.

## 5. Common design rules (fixed before writing the ideas)

1. Symmetric by construction: every signal is a centred statistic (a shock against the coin's own norm, a product
   with a centred shock, a direction-neutral shape, or a difference of two equally scaled parts), so neither side is
   built in. No "long when X".
2. Not built on the coin's own past return as a direction. No signal is a monotone function of the coin's own past
   return (that would be trend, breakout, time-series momentum or RSI-type reversal). Where own returns enter (C-04,
   C-06, C-07, C-08) they enter through a product with a centred quantity, a higher moment, a vol-scaled difference
   of two parts of the day, or a ratio of price response to flow.
3. Decided once a day (daily-timeframe signals), continuous size, full size at |signal| = 1 (the weight rule clips).
   Each coin alone (kind single): weight = signal / 2.
4. Defaults chosen once for the whole round, not per idea: a four-week norm (n = 28 days), a recent window of 3 or 5
   days for shocks and 14 days for moments, a full-size scale k at one to two standard deviations of the statistic as
   its construction gives it (a z-score: 2; a skewness: 1). No param was chosen from data; none from a remembered
   episode. The windows are short enough that both coins trade from about January 2020 (ETH's data start on
   2019-11-27, a fact of the kernel, not of history).
5. No jitterable literal in any program (G5's corners then move everything G5 moves); 2 to 5 params, so that the stale
   copy and the control can each add one.

## 6. The ideas

Classes (mechanism, at most two each): L leverage (crowding and forced flow): C-01, C-02. F informed flow: C-03.
V liquidity provision conditioned on volume: C-04. W intrabar rejection: C-05. S return shape: C-06. K session
clientele: C-07. I price-impact asymmetry: C-08. The ten logged core ideas (generations 0 and 1) are: SMA cross,
Donchian breakout and vol-target trend (trend, breakout), 4h RSI bands (reversal), funding carry (funding level),
long-or-flat time-series momentum, relative momentum inside the pair, capitulation long, calm long (volatility state),
taker flow long (taker share above its norm), and the always-long control.

### C-01 gen006_premium_shock (class L; sign: short a premium shock up, long a shock down)

    p = (close - index_close) / index_close
    pd = tf_mean(p, daily)
    z = (sma(pd, m) - sma(pd, n)) / std(pd, n)
    signal = -z / k

Defaults and ranges: m = 3 [2, 4] days, n = 28 [21, 35] days, k = 2.0 [1.5, 2.5]; 0 literals; lookback 869 h at
the highs.
- Mechanism and other side: leveraged speculators bid the perpetual above spot as they pile in; a premium far above its
  own four-week norm marks crowded, funding-paying longs whose positions are fragile (funding drag, margin calls), and
  the unwind pushes price down; the mirror for crowded shorts. Other side: the late leveraged traders who pay the
  premium to get exposure now.
- Why not a core relative: gen000_funding_carry reads the funding LEVEL against fixed thresholds and stays short for
  months whenever funding is high (a bull market's normal state); this reads the index basis (an input generations 0
  and 1 never had) as a SHOCK against its own norm, centred, continuous, with no persistent side in either regime. It
  is the closest call of the round (R2): same broad contrarian-to-leverage idea as carry, and the same mechanism as the
  top30 LEV family (gen002 round 3 premium_shock read 0.82 after costs, positive in 2020, 2021 and 2022H1; the family's
  counted trial, 7eadbeeaf2adc98d, earned about nothing before costs in VAL). Not a mirror of anything.
- Bar: drag about 0.15 to 0.3 (m = 3; the daily premium is persistent); Tier 1 before costs about 1.15 to 1.3 (even
  odds) or 1.65 to 1.8 (the measured odds).
- Regime exposure: contrarian to leverage build-ups, which come with rallies (2020-21) and with sell-offs as negative
  shocks (2022H1): it is short into frothy rallies and long into capitulations, so it loses wherever a crowded move
  keeps going for weeks. Expected NEGATIVE exposure to continuation in both regimes (review P3: such ideas were
  expected to fail this DEV).
- Evidence: REMEMBERED, unverified: practitioner lore that extreme funding and basis precede squeezes; some working
  papers on perpetual funding predicting lower returns at days to weeks; nothing at a Sharpe of 1.5 after 2021. In the
  record: the top30 relative form above (DEV positive, VAL failed).
- Remembered history (KP-010): premia and funding very high in early 2021 and late 2021 (rallies that ran on for weeks),
  strongly negative in the March 2020 and May 2021 crashes and through 2022H1. Nothing of it is encoded: windows are the
  round's common defaults, and the remembered episodes cut both ways for this sign.
- Data note: when the index klines of BTC and ETH start is unknown to me (they came with the KP-015 download,
  CONSTITUTION 13); if they start after 2019-12, C-01 trades later in 2020 (R8).

### C-02 gen006_mark_dislocation (class L; sign: long after the last price sat under the mark, short above)

    dv = (close - mark_close) / mark_close
    dd = tf_mean(dv, daily)
    z = (sma(dd, m) - sma(dd, n)) / std(dd, n)
    signal = -z / k

Defaults and ranges: m = 3 [2, 4], n = 28 [21, 35], k = 2.0 [1.5, 2.5]; 0 literals; lookback 869 h.
- Mechanism and other side: the mark price is the exchange's smoothed fair price built from the spot index (by my
  memory, unverified: a median of the last price and two index-based prices, one with a minutes-long moving average of
  the basis); the last trade sits away from it when one-sided aggressive flow sweeps the book (liquidations, stop
  runs). Days on which the
  last price kept printing under the mark are days of forced selling; when the forced flow ends, price recovers; the
  mirror for squeezes. Other side: the liquidated and stopped-out traders, who must trade whatever the price.
- Why not a core relative: mark_close has never been read by any program; no price-return input; symmetric
  (capitulation_long was long-only, conditioned on a drop and on negative funding).
- Weakness said now: an hourly close is one instant, so 24 snapshots a day sample the dislocation thinly; by my memory
  (unverified) the mark is a median that often equals the last price, so dv is often exactly 0 and the statistic may be
  sparse and noisy. Bar: drag about 0.25 to 0.35 (inputs close to independent day to day); Tier 1 before costs about
  1.25 to 1.35 or 1.75 to 1.85.
- Regime exposure: short-lived contrarian on forced flow; little exposure to multi-week regimes; loses when cascades
  come in series (2022H1, May to June).
- Evidence: none at the daily horizon. REMEMBERED: liquidation cascades overshoot and revert within minutes to hours.
- Remembered history: the March 2020 and May 2021 cascades (exchange overloads). Nothing encoded.
- Data note: the mark klines are backfilled from 2019-12-23 11:00 (CONSTITUTION 3.1), so with a 28-day norm C-02
  starts trading about 2020-01-21 and its stale copy about 2020-02-20; its 2020 row covers the rest of the year.

### C-03 gen006_ticket_flow (class F; sign: follow large-ticket flow, fade small-ticket flow)

    s = daily(taker_buy_quote_volume) / daily(quote_volume)
    t = daily(quote_volume) / daily(trades)
    fz = (sma(s, m) - sma(s, n)) / std(s, n)
    tz = (sma(t, m) - sma(t, n)) / std(t, n)
    signal = fz * tz / k

Defaults and ranges: m = 3 [2, 4], n = 28 [21, 35], k = 1.0 [0.5, 1.5]; 0 literals; lookback 863 h.
- Mechanism and other side: an unusual aggressive imbalance is informed when average tickets are unusually large
  (institutions working orders; the other side: market makers who reprice late) and retail noise when tickets are
  unusually small (the other side: liquidity providers who fade it and are paid to). USD tickets, so the price level
  does not enter.
- Why not a core relative: gen001_taker_flow_long went long when the taker share was above its norm, flat otherwise.
  Here the direction is set by the ticket-size shock: with small tickets it bets AGAINST the flow, with normal tickets
  it is flat whatever the flow; it is not the symmetric form of H5 (that would be sign(fz)). Second-closest call (R3).
  A slowly rising ticket size would make tz positive for weeks and tilt the rule toward plain flow-following; said now.
- Bar: drag about 0.25 to 0.4 (a product of two shocks moves more than either); Tier 1 before costs about 1.25 to 1.4 or
  1.75 to 1.9.
- Regime exposure: neutral by design; following large-ticket flow gains in a continuation regime, fading small-ticket
  flow loses in it.
- Evidence: REMEMBERED, unverified, equities: small-trade imbalance predicts lower returns over months (Hvidkjaer 2008)
  but higher returns over the next week (Barber, Odean and Zhu 2009), so the horizon of the fade is disputed; large
  trades carry more permanent impact. Crypto: none credible that I know. In the record: top30 small_tickets (weekly,
  long rising tickets) -0.21 on DEV.
- Remembered history: corporate and fund buying in late 2020, a retail rush in spring 2021; both fit this sign, which
  is a bias risk in the choice of the idea (KP-010), not in its parameters.

### C-04 gen006_volume_reversal (class V; sign: fade heavy-volume moves, follow light-volume moves)

    d = daily(close)
    r = logret(d, 1)
    v = daily(volume)
    zr = r / std(r, n)
    vs = log(v / sma(v, n))
    signal = -sma(zr * vs, m) / k

Defaults and ranges: m = 5 [4, 6], n = 28 [21, 35], k = 0.3 [0.2, 0.4]; 0 literals; lookback 1,007 h.
- Mechanism and other side: a move made on heavy volume is mostly a liquidity shock (forced or impatient traders) that
  liquidity providers absorb and are paid to reverse; a move made on light volume is more often information, which
  continues (Campbell, Grossman and Wang 1993). Base volume, so a rising price does not inflate the shock. Other side:
  the impatient heavy-day traders.
- Why not a core relative: a move on normal volume carries no weight; heavy-volume moves are faded, light-volume moves
  followed; with the volume shock centred it is neither a reversal nor a continuation rule on average, and it has no
  bands or oscillator (RSI). R4 asks for a ruling.
- Bar: drag about 0.2 to 0.3 (m = 5); Tier 1 before costs about 1.2 to 1.3 or 1.7 to 1.8.
- Regime exposure: mixed: light-volume continuation suits 2020-21, heavy-volume fading lost wherever high-volume
  breakouts or sell-offs ran on (late 2020; 2022H1).
- Evidence: REMEMBERED, unverified: CGW 1993 (NYSE, daily, large firms); Llorente, Michaely, Saar and Wang 2002 (the
  reversal holds where information asymmetry is low, as in large liquid assets). Crypto: studies of volume and BTC
  returns without a tradable size I can recall. None at 1.5.
- Remembered history: the March 2020 crash on record volume and its V-shaped recovery (fits the sign); the May 2021
  and 2022 high-volume sell-offs that kept going (against it). Nothing encoded.

### C-05 gen006_wick_rejection (class W; sign: long after net lower wicks, short after net upper wicks)

    o = daily(open)
    h = daily(high)
    l = daily(low)
    c = daily(close)
    a = (o + c - h - l) / (h - l)
    signal = sma(a, m) / std(a, n) / k

Defaults and ranges: m = 5 [4, 6], n = 28 [21, 35], k = 0.5 [0.3, 0.7]; 0 literals; lookback 863 h.
- Mechanism and other side: (o + c - h - l) / (h - l) = (lower wick - upper wick) / range, the mean of where the open
  and the close sit in the day's range; a day that runs from its low to its high gives 0, so it does not read the
  day's direction. Long lower wicks mean selling was pushed through and absorbed (resting demand below); long upper
  wicks the mirror. Other side: the sellers (buyers) whose push failed, often stops and liquidations.
- Why not a core relative: direction-neutral input, no return; nothing like it was run in core.
- Bar: drag about 0.2 to 0.3; Tier 1 before costs about 1.2 to 1.3 or 1.7 to 1.8.
- Regime exposure: neutral by construction.
- Evidence: REMEMBERED, unverified: candlestick studies found no value in US stocks (Marshall, Young and Rose 2006) and
  some in Asian markets. Crypto: none credible. In the record, AGAINST: top30 W-07 wick_absorption (the same sign,
  hourly bars, cross-sectional, weekly) read -0.93 on DEV (-0.5 / -2.2 / +1.5). I expect this idea to fail (R10).
- Remembered history: an impression that lower wicks were bought quickly in the 2021 bull dips. Nothing encoded.

### C-06 gen006_skew_fade (class S; sign: short after right-skewed hourly returns, long after left-skewed)

    r = logret(close, 1)
    r2 = r * r
    m2 = sma(tf_mean(r2, daily), m)
    m3 = sma(tf_mean(r2 * r, daily), m)
    skew = m3 / (m2 * sqrt(m2))
    signal = -skew / k

Defaults and ranges: m = 14 [11, 17] days, k = 1.0 [0.5, 1.5]; 0 literals; lookback 432 h.
- Mechanism and other side: lottery preference overpays for assets that have just shown up-jumps and underpays after
  down-jumps; the other side: the lottery buyers after a spike and the panic sellers after a crash.
- Why not a core relative: a third moment of hourly returns, not their mean or a ratio of gains to losses (RSI); a
  fortnight of steady gains with no jump gives about 0.
- Bar: drag about 0.15 to 0.2 (two-week moments, but a large hour entering or leaving moves it); Tier 1 before costs
  about 1.15 to 1.2 or 1.65 to 1.7.
- Regime exposure: short after the up-jumps that came with 2020-21 rallies and long after the down-jumps of 2022H1:
  expected NEGATIVE exposure to continuation in both regimes (P3).
- Evidence: REMEMBERED, unverified: Amaya, Christoffersen, Jacobs and Vasquez 2015 (high realized skewness, lower next
  week, equity cross-section); crypto cross-sectional papers report the same sign; time series for BTC: none known. In
  the record, AGAINST: top30 resid_skew (the same sign, daily residual skew) -1.91 on DEV, negative in every year, and
  H-M1 signed_jumps -0.51. I expect this idea to fail (R10); its mirror would be a descended rule and is not registered.
- Remembered history: the extreme negative skew of March 2020 followed by the rebound (fits the sign). Nothing encoded.

### C-07 gen006_session_split (class K; sign: follow the US session against the other hours)

    r = logret(close, 1)
    us = (hour >= a) and (hour <= b)
    ru = tf_mean(where(us, r, 0), daily)
    ro = tf_mean(r, daily) - ru
    x = ru / sqrt(sma(ru * ru, n)) - ro / sqrt(sma(ro * ro, n))
    signal = sma(x, m) / k

Defaults and ranges: a = 15 [12, 18], b = 21 [16, 26] (decision-time hours: bars opening 14:00 to 20:00 UTC, the US
cash session), m = 5 [4, 6], n = 28 [21, 35], k = 1.0 [0.5, 1.5]; 0 literals; lookback 984 h.
- Mechanism and other side: clienteles differ by hour; moves made while US institutions trade carry information and
  persist, moves made in the thinner other hours are more often liquidity-driven and revert (the "tug of war" of
  Lou, Polk and Skouras 2019, between clienteles of different hours). Other side: the other hours' liquidity traders.
- Why not a core relative: each part of the day's return is scaled to unit RMS, so the day's total move largely
  cancels in x (the covariance of u - o with u + o is var(u) - var(o) = 0 after scaling); neither trend nor reversal.
  The hours enter only as a selector of which hourly returns enter a daily mean (params, jittered by G5).
- Bar: drag about 0.2 to 0.3; Tier 1 before costs about 1.2 to 1.3 or 1.7 to 1.8.
- Regime exposure: neutral by construction.
- Evidence: REMEMBERED, unverified: equities, overnight against intraday clienteles (Lou, Polk and Skouras 2019) and
  intraday periodicity (Heston, Korajczyk and Sadka 2010); crypto: papers on the hourly pattern of volume and
  volatility, none on this split predicting the next days. None at 1.5. In the record: top30 W-05 us_session_shift
  read the US share of VOLUME (not returns) and lost (-0.54).
- Remembered history: folklore of a period when one session bought and another sold ("Asia pumps, US dumps" and the
  reverse); US-hours dominance in the ETF era (after DEV). Nothing encoded: the sign comes from the clientele argument,
  and the hours are the US cash session.

### C-08 gen006_impact_asymmetry (class I; sign: long when buying has become unusually effective, short for selling)

    imb = (taker_buy_quote_volume + taker_buy_quote_volume - quote_volume) / quote_volume
    r = logret(close, 1)
    bu = sma(tf_mean(where(imb > 0, r, 0), daily), m) / sma(tf_mean(where(imb > 0, imb, 0), daily), m)
    se = sma(tf_mean(where(imb < 0, r, 0), daily), m) / sma(tf_mean(where(imb < 0, imb, 0), daily), m)
    a = (bu - se) / (abs(bu) + abs(se))
    signal = (a - sma(a, n)) / std(a, n) / k

Defaults and ranges: m = 14 [11, 17], n = 28 [21, 35], k = 2.0 [1.5, 2.5]; 0 literals; lookback 1,248 h.
- Mechanism and other side: when net buying moves the price more per unit than net selling, the offer side is thin
  (sellers have withdrawn) or buyers are the better informed, and the price gives way upward; the mirror for selling.
  Measured against the coin's own norm. Other side: the passive sellers (buyers) who have stepped back too late.
- Why not a core relative: price response per unit of flow; neither the flow's level (H5) nor the return's sign.
- Bar: drag about 0.15 to 0.2; Tier 1 before costs about 1.15 to 1.2 or 1.65 to 1.7.
- Regime exposure: neutral-ish by construction.
- Evidence: REMEMBERED, unverified: buys carry more permanent impact than sells in equities (Chan and Lakonishok 1993);
  as a timing signal, none. In the record, AGAINST: top30 X-03 impact_asymmetry (the same sign, net of the move) read
  -0.78 on DEV. I expect this idea to fail (R10).
- Remembered history: none specific.

### 6.9 The eight together

Falsifier for each: the screen of section 3, nothing else. Signs are registered as written in the signal lines and are
never flipped after a reading. Expected by the evidence: C-05, C-06 and C-08 have top30 analogs of the same sign that
lost on DEV; C-01 and C-06 are contrarian in both regimes (P3). The idea I find least contradicted by the record is
C-07, and the one with the most outside support C-04; neither has support at the size the bar asks.

## 7. What is NOT done

- No sandbox run, no evaluation, no data read in stage 1. No param was chosen from data.
- Not registered (candidates dropped before writing any program):
  - ETH's beta-residual strength as a signal for the direction of both coins: I remember ETH outperforming beyond
    its beta in the 2020-21 rallies and lagging in 2022H1, so choosing it would encode remembered history (KP-010).
  - A relative premium pair (short the coin with the larger premium shock, long the other): the two-coin form of
    gen002_premium_shock, a DEV-positive top30 rule, so a descended rule (playbook 8b; parent 1.70 before costs < 2.5).
  - "Follow high-volume moves" (the correlation of hourly returns with volume): nearly the opposite sign of C-04 on
    nearly the same object; registering both would pick a winner by DEV.
  - Flow informativeness (the correlation of the last hour's flow with this hour's return, times the flow): a noisy
    sibling of C-03; top30 X-04 read -0.74.
  - The maximum against the minimum hourly return, and a trade-count form of C-04: near duplicates of C-06 and C-04.
  - Calendar forms (the weekend's move or volume, the weekday, the US share of volume): each sign is informed by top30
    DEV readings (lessons 39 and 49, W-05), so either sign would be descended or already read.
  - A symmetric volatility-state rule: the long-short extension of gen001_calm_long. Intraday seasonality: it replaces
    the book daily or faster.
- No neighbours other than the two corners; no twin; no G2, G4 or G8 reading (the core sandbox prints none).
- No counted trial is proposed by me; the coordinator decides after S7.

## 8. Requests to the coordinator

- R1 (procedure, blocking for any counted trial): omr/evaluate.py check_generation allows only the trial ledger's
  highest generation (2) or that plus one (3); `--generation 6` would be REFUSED before any row. A counted trial from
  this round could only be submitted as generation 2 or 3, and the row would record that generation's PLAN.md sha256,
  not this plan's. A ruling is needed before any submission; nothing in stage 2 depends on it.
- R2: is C-01 a close relative of gen000_funding_carry, or a descended rule of the top30 LEV family (gen002 round 3)?
  My view: neither in the playbook's sense (other universe, other object, not reshaped after a DEV reading), but it
  shares that family's mechanism. If ruled either, C-01 is struck before stage 2 and seven ideas remain. Please also
  confirm that KP-017 (funding and basis programs) binds unit top30 only.
- R3: is C-03 a close relative of gen001_taker_flow_long? R4: is C-04 "RSI-type mean reversion in any form"?
- R5: S4's control, as section 3.3 says, asks about 1.9 of a net-long idea and nothing beyond S2 of one with avg net
  <= 0.02. I keep the item as fixed; a change, if you rule one, must be ruled before stage 2's first run.
- R6: S1 reads avg net in units of equity, so a low-gross book can be one-sided relative to its own gross and pass
  (gross 0.3, net 0.19). I record |avg net| / avg gross for your reading only; no item is added.
- R7: the corners move all jittered quantities here (no literals); confirm that joint corners (all params at 0.8, all
  at 1.2) are the reading you want, as in generations 2 to 4.
- R8: the start and the gaps of index_close for BTC and ETH in DEV are unknown to me (mark_close starts 2019-12-23,
  CONSTITUTION 3.1). If C-01's or C-02's input starts late or has gaps, their 2020 rows show fewer days (the `days`
  column); a year row that is missing, or has a Sharpe <= 0, fails S3. Confirm.
- R9: with five or more default survivors I stop after the defaults and ask (section 3.6).
- R10: on the evidence I expect C-05, C-06 and C-08 to fail and C-01 and C-06 to be hurt by DEV's regimes; they are
  registered because they meet the order. Strike any you judge padding before stage 2.
- R11: eight ideas, not ten; section 7 says why.
- R12: none of the eight is read on G8 or under G2 or G4 by this screen; a survivor meets them only in its counted
  trial. G8 in core runs the same program on eight other perps alone at full weight.

## 9. Run log (stage 2; empty at registration)

| # | program | params | stage 1 (chg) | gross | net | costs | DEV SR | 2020 | 2021 | 22H1 | item | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|

## Coordinator's rulings before any run (version 1; 2026-11-29; appended by the coordinator, nothing above is changed)

The coordinator read the plan whole and compared every program with it by script: each body line of the eight
ideas stands verbatim in section 6, and each control and stale copy repeats its idea's body and differs only in
its last line and one added param (C-07's two only rename a variable). The source read of RESEARCH_PLAYBOOK 5
found none of its patterns: no threshold from a same-unit ratio, no calendar average, no rounding constant; the
hour enters C-07 only as a selector whose two bounds are params. The mechanical gate: git shows only
generations/gen006/ and the 24 programs as new; all 24 parse (the kernel's parser and its constant probe); every
file ASCII with LF; the sandbox log at 95 rows; the lock verifies, sealed; the ledger chains verify. No
generation-6 program has been run by anyone.

1. R2: C-01 gen006_premium_shock is STRUCK before any run. It reads the same premium over the index as
   gen002_premium_shock (strategies/gen002_premium_shock.omr, line 17) with the same contrarian sign: the
   time-series form of a rule whose DEV reading is known (0.82 after costs, about 1.70 before), under the 2.5 the
   playbook asks of a parent, and whose family earned about nothing before costs in VAL (trial
   7eadbeeaf2adc98d). The researcher dropped the two-coin pair form of that rule for this reason (section 7); the
   reason holds for this form too. Its three files stay in the repository as registered and are NOT run. KP-017
   binds unit top30 only, as asked. SEVEN ideas remain, C-02 to C-08, one per mechanism class.
2. R3 and R4: C-03 and C-04 stand. C-03's direction is set by the product of two centred shocks, not by the
   level of the taker share (gen001_taker_flow_long). C-04 weighs a move by a centred volume shock and is neither
   an oscillator nor a reversal rule on average.
3. R5: the control stays exactly as fixed (S4). That it asks more of a book that leans long in a rising market,
   and nothing beyond S2 of a book that does not lean, is the item's purpose and is accepted as written.
4. R6: accepted; |avg net| / avg gross is recorded for the coordinator's reading and no item is added. R7:
   joint corners (every param at 0.8, every param at 1.2) confirmed. R8: confirmed; a missing year row or a year
   Sharpe at or below 0 fails S3, and a late start is the idea's own cost. R9: accepted. R11: accepted.
5. R10: nothing else is struck. The ideas the researcher expects to fail are honest registrations with their
   signs; no sign is flipped, before or after a reading.
6. R12: accepted. The screen reads neither G8 nor the stresses; the coordinator's reading (S7) weighs that
   before any submission, and no item is added now.
7. R1: no kernel change. "Generation 6" is this project's own count of rounds; the trial ledger's count follows
   the counted trials and stands at 2, so the evaluator accepts only generation 2 or 3. Fixed now, before any
   reading: if S7 ends in a decision to submit, the trial is filed as ledger generation 3, and BEFORE it the
   coordinator appends to generations/gen003/PLAN.md a section holding this plan's sha256 as pre-registered, its
   commit and the survivor's registered program text, and commits and pushes it; the trial row then records a
   plan hash that covers the registration.
8. The budget after ruling 1: 7 default runs, in the order C-02 to C-08; at most 4 further runs for each default
   survivor (control, stale copy, 0.8 corner, 1.2 corner, stopping at its first failed item); at most 24 runs in
   all; with five or more default survivors the researcher stops after the defaults and asks.
9. No default, sign, window, scale, item or order changes after the first run, and nothing is re-run. A survivor
   of S0 to S6 is a candidate for the coordinator's reading, not a result. Stage 2 starts only after this plan
   with these rulings and the 24 programs are committed and on the remote.

## Run log (round 1), stage 2

(Appended below the coordinator's rulings, so that the 42,639 bytes pre-registered as e6c8a20 (sha256
36f6f5df03c44d89...) stay an unchanged prefix. Before the first run: `git log -1` e6c8a20; the lock and the ledger
verified; ledger/sandbox_log.jsonl 95 rows; the plan 42,639 bytes with that sha256. Each run was started from the
project root with `.venv\Scripts\python.exe -m omr.sandbox strategies\gen006_<idea>.omr`, no `--set`, no `--quick`,
one at a time, after a memory check (every run started with about 6.7 million KB physical and 18.4 million KB
virtual memory free). The full printed outputs are saved as ASCII in the session scratch folder gen006_r1/,
run_01_mark_dislocation.txt to run_07_impact_asymmetry.txt; the table below is read from them by a script
(gen006_r1/append_log.py), not copied by hand. C-01 gen006_premium_shock was not run (ruling 1).)

Columns: chg = DEV direction changes (stage 1, 25 truncation cuts each, all OK); reb = rebalances; gross and net =
avg gross and avg net (equity units, over all DEV hours); n/g = |avg net| / avg gross (R6, for the reading only);
costs and funding = of equity over DEV (funding paid; negative = received); SR = DEV Sharpe after costs; the year
columns give the year's Sharpe and, in brackets, the days of its row; bench = the printed benchmark DEV Sharpe.

| # | program | params | chg | reb | gross | net | n/g | costs | funding | SR | PSR(0) | total | maxDD | 2020 (days) | 2021 (days) | 2022H1 (days) | bench | first failed |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | C-02 gen006_mark_dislocation | {'m': 3, 'n': 28, 'k': 2.0} | 372 | 1418 | 0.291 | 0.000 | 0.00 | 0.0869 | -0.0625 | -0.357 | 0.286 | -0.297 | 0.376 | -0.000 (366) | -0.958 (365) | 0.180 (181) | 0.925 | S2 |
| 2 | C-03 gen006_ticket_flow | {'m': 3, 'n': 28, 'k': 1.0} | 582 | 2472 | 0.402 | -0.197 | 0.49 | 0.1031 | -0.0447 | -1.098 | 0.039 | -0.703 | 0.825 | -1.539 (366) | -1.775 (365) | 1.880 (181) | 0.925 | S2 |
| 3 | C-04 gen006_volume_reversal | {'m': 5, 'n': 28, 'k': 0.3} | 431 | 1654 | 0.394 | 0.102 | 0.26 | 0.0662 | -0.0274 | -1.047 | 0.039 | -0.819 | 0.836 | -0.885 (366) | -0.780 (365) | -2.050 (181) | 0.925 | S2 |
| 4 | C-05 gen006_wick_rejection | {'m': 5, 'n': 28, 'k': 0.5} | 358 | 1585 | 0.642 | 0.338 | 0.53 | 0.2479 | 0.2550 | 0.219 | 0.634 | -0.157 | 0.670 | 0.517 (366) | 0.436 (365) | -1.007 (181) | 0.925 | S1 |
| 5 | C-06 gen006_skew_fade | {'m': 14, 'k': 1.0} | 198 | 1689 | 0.555 | 0.150 | 0.27 | 0.0602 | -0.0440 | -0.681 | 0.137 | -0.744 | 0.772 | -0.376 (366) | -0.753 (365) | -1.281 (181) | 0.925 | S2 |
| 6 | C-07 gen006_session_split | {'a': 15, 'b': 21, 'm': 5, 'n': 28, 'k': 1.0} | 505 | 1825 | 0.418 | -0.003 | 0.01 | 0.3542 | -0.0286 | 0.339 | 0.706 | 0.151 | 0.453 | 1.890 (366) | -0.184 (365) | -1.380 (181) | 0.925 | S2 |
| 7 | C-08 gen006_impact_asymmetry | {'m': 14, 'n': 28, 'k': 2.0} | 140 | 2594 | 0.589 | -0.013 | 0.02 | 0.0863 | 0.1143 | -0.239 | 0.352 | -0.479 | 0.605 | -0.205 (366) | -0.140 (365) | -0.569 (181) | 0.925 | S2 |

Every run: stage 1 `-> PASS`, not liquidated, exit code 0; no kernel fault, no refusal, no memory wait. CAGR and
Calmar as printed: C-02 -0.131, -0.350; C-03 -0.385, -0.467; C-04 -0.495, -0.593; C-05 -0.066, -0.098; C-06 -0.421,
-0.545; C-07 0.058, 0.128; C-08 -0.229, -0.379. Benchmark (long BTC and ETH half each) DEV Sharpe 0.925, maxDD
0.766, in every run. No default survivor of S0 to S3, so no control, stale copy or corner was due (section 3.6): 7
runs of the 24 allowed. ledger/sandbox_log.jsonl now holds 102 rows (95 + 7); the lock and the ledger chains verify
after the runs.

## Amendments (round 1), stage 2

none to the rule: no program, default, sign, window, scale, screen item or run order was changed after the first
run, nothing was re-run, and no file but this plan (appended) was written in the project. One correction of FACT to
the plan's text, no rule touched: section 3.4's remark and R8 say a late start would show as fewer days in the
`days` column. It does not: the year rows count every DEV day of the run, flat days included (every row above has
366, 365 and 181 days). A late start shows only as flat days inside the year's return and Sharpe.

## The round's reading

| idea | S0 (PASS, not liq.) | S1 (abs net <= 0.200) | S2 (SR >= 1.500) | S3 (2020, 2021, 2022H1 > 0) | S4 control | S5 stale | S6 corners | first failed | verdict |
|---|---|---|---|---|---|---|---|---|---|
| C-02 mark_dislocation | pass (372) | pass (0.000) | FAIL (-0.357) | FAIL (-0.000, -0.958, 0.180) | not run | not run | not run | S2 | fails the screen |
| C-03 ticket_flow | pass (582) | pass (-0.197) | FAIL (-1.098) | FAIL (-1.539, -1.775, 1.880) | not run | not run | not run | S2 | fails the screen |
| C-04 volume_reversal | pass (431) | pass (0.102) | FAIL (-1.047) | FAIL (-0.885, -0.780, -2.050) | not run | not run | not run | S2 | fails the screen |
| C-05 wick_rejection | pass (358) | FAIL (0.338) | FAIL (0.219) | FAIL (0.517, 0.436, -1.007) | not run | not run | not run | S1 | fails the screen |
| C-06 skew_fade | pass (198) | pass (0.150) | FAIL (-0.681) | FAIL (-0.376, -0.753, -1.281) | not run | not run | not run | S2 | fails the screen |
| C-07 session_split | pass (505) | pass (-0.003) | FAIL (0.339) | FAIL (1.890, -0.184, -1.380) | not run | not run | not run | S2 | fails the screen |
| C-08 impact_asymmetry | pass (140) | pass (-0.013) | FAIL (-0.239) | FAIL (-0.205, -0.140, -0.569) | not run | not run | not run | S2 | fails the screen |
| C-01 premium_shock | struck before any run (ruling 1) | - | - | - | - | - | - | - | not run |

Every idea passed S0. The first item failed: S1 for 1 idea (C-05, avg net 0.338), S2 for 6 (every other idea; none
came within 1.161 of the floor). S3 would have failed for all seven as well: no idea was positive in all three DEV
years. S4 to S6 were not reached. By the rule fixed in the review before any idea was written (RESEARCH_PLAYBOOK
8c) and made exact in section 3: there is NO survivor, so the arena (symmetric timing rules on BTC and ETH in unit
core, in this form) is CLOSED. No counted trial follows from this round.

## DEV observations (round 1; NOT hypotheses)

- The seven DEV Sharpes after costs run from -1.098 to 0.339, mean -0.409, standard deviation 0.569 (the null
  standard error of one DEV reading is about 0.63); 2 of 7 above 0; the best, C-07 session_split, sits 1.8 standard
  errors under the floor of 1.5. No idea was positive in all three DEV years; the most was two (C-05: 2020 and
  2021). 2022H1 was at or below 0 for 5 of 7.
- Two books built from centred or direction-neutral inputs leaned to one side over DEV: C-05 wick_rejection long
  (avg net 0.338, 0.53 of its gross 0.642; it paid 0.255 of equity in funding), C-03 ticket_flow short (avg net
  -0.197, 0.49 of its gross 0.402, just inside S1). Their year rows follow the lean (Sharpe, days): C-05 0.517
  (366), 0.436 (365), -1.007 (181); C-03 -1.539 (366), -1.775 (365), 1.880 (181). So the daily wick asymmetry's
  five-day mean was positive more often than not in DEV, and the product of the flow shock and the ticket-size
  shock negative; recorded, not explained.
- C-07 session_split earned in 2020 only (1.890 (366); then -0.184 (365), -1.380 (181)), the year that sets most
  full-DEV readings in the record (LESSONS 86). It also cost the most: 0.354 of equity over DEV, 0.85 per unit of
  average gross.
- C-04 volume_reversal, C-06 skew_fade and C-08 impact_asymmetry lost in every DEV year (C-04 -0.885, -0.780,
  -2.050; C-06 -0.376, -0.753, -1.281; C-08 -0.205, -0.140, -0.569). C-06's sign lost in top30 too (resid_skew,
  LESSONS 21), as C-08's did (X-03). DEV is spent for all three mirrors: a mirror would be a rule descended from
  these readings (playbook 8b).
- C-02 mark_dislocation: avg net 0.000, DEV -0.357; its 2020 row printed a Sharpe of -0.000 with a return of -0.046
  (failing S3 by the rule, as at or below 0).
- Costs ran 0.060 to 0.354 of equity over DEV (0.11 to 0.85 per unit of average gross). On the plan's own
  assumption (book volatility 0.7 x average gross; not a measurement: the core sandbox prints no G4 reading) the
  drags were about C-02 0.17, C-03 0.15, C-04 0.10, C-05 0.22, C-06 0.06, C-07 0.48, C-08 0.08; registered: C-02
  0.25-0.35, C-03 0.25-0.4, C-04 0.2-0.3, C-05 0.2-0.3, C-06 0.15-0.2, C-07 0.2-0.3, C-08 0.15-0.2. C-07 cost about
  twice its estimate; C-05 came in inside its range and the other five under theirs.
- Activity 140 to 582 DEV direction changes, rebalances 1418 to 2594; funding paid net: C-05 0.255, C-08 0.114; the
  other five received 0.027 to 0.062.
- WEAK throughout: one DEV period, one default each, seven ideas; nothing here is a parameter recommendation.
