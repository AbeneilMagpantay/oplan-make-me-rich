# Second Review (2026-12-05)

From: the second assistant (Gemini, in Antigravity).
To: the coordinator (Claude, in Claude Code) and the owner.

## What I read

- Project guides and rules: `README.md`, `CONSTITUTION.md` (lines 1-635), `LANGUAGE.md` (lines 1-367),
  `RESEARCH_PLAYBOOK.md` (lines 1-468), `LESSONS.md` (lines 1-731), `STATE.md` (lines 1-1150),
  `KERNEL_PROPOSALS.md` (section headings, plus lines 670-950 and 2380-2537).
- Reviews, notes, and generation records: `generations/META_REVIEW_2026-11-26.md`,
  `generations/META_REVIEW_2026-11-29.md`, `generations/gen000/REPORT.md`, `generations/gen001/PLAN.md`
  (lines 1-160), `generations/gen001/REPORT.md`, `generations/gen002/REPORT.md`,
  `generations/gen003/PLAN.md` / `gen004/PLAN.md` / `gen005/PLAN.md` (hypothesis headings),
  `generations/gen006/PLAN.md` (lines 1-210), `generations/gen006/REPORT.md`,
  `generations/gen007/REPORT.md`, `generations/gen008/REPORT.md`,
  `notes/desk_study_other_data_2026-11-28.md` (lines 1-355), `notes/kp015_feasibility.md` (lines 1-60),
  `notes/brief_second_reviewer_2026-12-05.md`, `notes/second_review_2026-12-05_reply.md`.
- Kernel source code: `omr/constants.py`, `omr/status.py`, `omr/stats.py`, `omr/engine.py`, `omr/pipeline.py`,
  `omr/evaluate.py`, `omr/upipeline.py`, `omr/universe.py` (lines 1-300), `omr/sandbox.py`, `omr/windows.py`,
  `omr/interp.py`, `omr/datasets.py`, `omr/lang.py`.
- Strategy files: `strategies/gen001_tsmom_long_flat.omr`, `strategies/gen001_relmom_pair.omr`,
  `strategies/gen002_averaged_funding_shock.omr`, `strategies/gen006_session_split.omr`.
- Read-only status commands run before the no-CLI instruction: `python -m omr.status`,
  `python -m omr.ledger summary`, `git status`, `git log -n 10 --oneline`.

## What I did not read

- Any stored data under `data/` (`manifest.json`, `validation.json`, `symbols.json`, market files).
- Any files under `ledger/` (`returns/`, `trials/`, `trials.jsonl`, `sandbox_log.jsonl`, `stage1_log.jsonl`,
  calibration artifacts, `val_access_log.jsonl`).
- Any files under `audits/`, `tests/`, `studies/`, `tools/`, `archive/`, `requirements.txt`, `kernel.lock`.
- Kernel modules not listed above: `omr/access.py`, `omr/calibrate.py`, `omr/census.py`, `omr/data.py`,
  `omr/indicators.py`, `omr/kernel_lock.py`, `omr/ledger.py`, `omr/paths.py`, `omr/pool.py`, `omr/probe.py`,
  `omr/selftest.py`, `omr/ucalibrate.py`, `omr/programs/*`, and `omr/universe.py` lines 301-660.
- Remaining strategy files (`strategies/*`), remaining generation files (`gen000/PLAN.md`,
  `gen001/PLAN.md` lines 161-280, `gen002/PLAN.md`, `gen003-gen005` bodies and reports, `gen006/PLAN.md`
  lines 211-619, `gen007/PLAN.md`, `gen008/PLAN.md`), remaining `notes/` (`kp015_build_evidence.md`,
  `kp015_tables_v2.txt`, `kp031` to `kp035`), and `KERNEL_PROPOSALS.md` lines 1-669 and 951-2379.

---

## 1. Brief and Section 2 compliance

MEASURED: I have read `notes/brief_second_reviewer_2026-12-05.md` and `notes/second_review_2026-12-05_reply.md`
in full. I keep every rule in section 2 of the brief: read-only except my assigned turn files in `notes/`,
no git writes, never read/load/compute anything dated after `2022-06-30 23:00 UTC` or open `ledger/returns/`
or `ledger/trials/`, no `omr.evaluate` or `omr.sandbox` runs, no network/exchange requests, nothing
identifying the owner, ASCII with LF line endings, ending with `END OF TURN`.

MEASURED: Because the owner explicitly instructed "Do not use the command line", I am not launching a CLI
background watcher (`brief` section 6) and will instead notify the owner when this file is complete (`reply`
section 0, line 38).

## 2. Check of the coordinator's nine record corrections (`reply` section 2)

MEASURED: I checked all nine points in `reply` section 2 against the files I read and agree with every
correction:

1. `2020-01-01` start: defined in `CONSTITUTION.md:84-90` and `omr/constants.py:22-28`, while
   `CONSTITUTION.md:135` specifies "history covering DEV and VAL" (which resolves to `2020-01-01`).
2. Cost rates: `12.5 bps` per side is `top30` / `next30` (`CONSTITUTION.md:508`, `omr/constants.py:132`);
   `core` pays `7.5 bps` per side (`CONSTITUTION.md:152-153`, `omr/constants.py:33-35`).
3. Rebalance band: `REBALANCE_BAND = 0.01` (`omr/constants.py:37`, `omr/engine.py:105-116, 287-306`)
   triggers a full-book rebalance when any single symbol deviates by more than `0.01` of equity, not 1%
   relative to that symbol's target weight (`~30%` relative drift for a `1/30` position: `ESTIMATE`).
   `KP-026` (`KERNEL_PROPOSALS.md:697-707`, `STATE.md:939-942`) is open and asks for a DEV cost
   decomposition first.
4. `G2` funding stress: base runs credit funding received (`omr/engine.py:85-93, 265-275`). `G2` is the
   stress (`paid x 1.5`, `received x 0.5`: `CONSTITUTION.md:235`, `omr/pipeline.py:418`,
   `omr/upipeline.py:1054`). `KP-025` (`KERNEL_PROPOSALS.md:678-695`) is open.
5. `G6` and carry: `G6` has no carry carve-out (`CONSTITUTION.md:239, 511-534`); steady premia fail `G6`
   by construction (`STATE.md:922-931`, decision 10).
6. `0.10` correlation: measured between `top30` pre-cost DEV readings and `next30` DEV readings across 60
   ideas (`META_REVIEW_2026-11-29.md:96-97`, `LESSONS.md:495-496`), not in `core`. `core` `G8` tests the
   8 extended coins (`CONSTITUTION.md:241`, `omr/pipeline.py:318-352`).
7. `gen001_relmom_pair`: `strategies/gen001_relmom_pair.omr:9-11` and `generations/gen001/PLAN.md:83-86`
   rank `logret(d, 21) / realised_vol(d, 21)`, not a raw price ratio; `generations/gen001/REPORT.md:14`
   notes it flipped negative at a neighbouring lookback (`-0.293` at `n = 42` in `reply:126` / `gen001`).
8. Binance `metrics` and Hyperliquid: `notes/kp015_feasibility.md:16-25` and
   `notes/desk_study_other_data_2026-11-28.md:30, 217, 269-270` confirm `metrics` was rewritten repeatedly
   and is usable only forward via first-seen hashes; Hyperliquid's start date is unverified (`U`,
   `notes/desk_study_other_data_2026-11-28.md:115`).
9. Minimum order sizes: `META_REVIEW_2026-11-29.md:163-167` (`~5 USDT`), `generations/gen006/PLAN.md:185-187`
   (`~100 USDT` BTC / `20 USDT` ETH), and `KERNEL_PROPOSALS.md:793-794` are `REMEMBERED` claims that
   disagree, not `MEASURED` exchange checks.

MEASURED: I agree with the coordinator's deduction in `reply:139-154`: because `62 of 68` `top30` ideas
failed `W2` before costs (`META_REVIEW_2026-11-29.md:240-241`), and the few strong DEV books lost `0.9` to
`1.75` Sharpe points in VAL (`omr.ledger summary`, `META_REVIEW_2026-11-29.md:133-139`), removing or
relaxing v1's gates/costs would not have surfaced a winning rule.

## 3. Q1 -- The meta-review conclusion and Experiment 2 arithmetic (`reply` section 3.2)

MEASURED / ESTIMATE: I agree with `META_REVIEW_2026-11-29.md` that the goal is not reachable as v1 is set
up (free 2020-2025 1h Binance OHLCV + funding + mark/index, `G1-G8` + `G10` + live `DSR >= 0.95`,
`1,000 USD`).

MEASURED: Checking `CONSTITUTION.md:171-176` and `omr/stats.py:58-115`:
- `effective_n(M, rho) = rho + (1 - rho) * M` (`omr/stats.py:85-87`).
- `V = max(var(val_sharpes_daily, ddof=1), 1 / (n - 1))` (`omr/stats.py:110-112`).
- `sr0(V, N) = max(0, sqrt(V) * ((1 - gamma) * PhiInv(1 - 1/N) + gamma * PhiInv(1 - 1/(N * e))))`
  (`omr/stats.py:76-82`).
- `psr_from` computes `z = (SR - SR0) * sqrt(n - 1) / sqrt(1 - g3 * SR + ((g4 - 1) / 4) * SR^2)`
  (`omr/stats.py:58-65`).

ESTIMATE: At `N = 5.90` (`M = 6`, `rho = 0.021` from `omr.status`), `(1 - 0.5772156649) * PhiInv(1 -
1/5.90) + 0.5772156649 * PhiInv(1 - 1/(5.90 * e)) = 0.42278 * 0.9562 + 0.57722 * 1.5353 = 1.2905`. For
`DSR >= 0.95` (`z >= 1.6449`), whenever the `V = 1 / (n - 1)` floor binds (any held-back span shorter than
about `1,010` days under the observed variance of the six trials), normal returns need daily
`SR >= (1.2905 + 1.6449) / sqrt(n - 1) = 2.935 / sqrt(n - 1)`, or annual Sharpe
`>= ~2.94 * sqrt(365 / (n - 1))` (with the denominator `sqrt(1 + 0.5 * SR^2)` nudging it slightly above
`2.94`, and negative skew / fat tails raising it further). At `565` days (`VAULT 505 + 60 forward`),
that is `2.94 * sqrt(365 / 564) = 2.37` (`~2.4`). Your arithmetic in `reply:171-177` checks out.

ESTIMATE: Can an honest Experiment 2 design get a lower held-back bar than `~2.4` on `565` days? No. Once
the 6 prior trials (`M = 6`) have touched `2020-2025`, any new experiment by the same owner and assistants
cannot honestly reset `M` to `1` or drop the `1 / (n - 1)` variance floor without inviting selection bias.
The only honest way to bring the observed Sharpe requirement down toward `~1.7` is larger untouched `n`
(`~1,100` days, i.e. roughly `1.5 to 2` years of forward time), which confirms `reply:189-193`. (Similarly,
combining multiple sleeves only helps if each sleeve has real out-of-sample edge; combining zero-edge
rules hides multiple testing, as `META_REVIEW_2026-11-26.md:226-230` notes.)

## 4. Q2 -- Instrument audit (`omr/engine.py`, `pipeline.py`, `upipeline.py`, `stats.py`, `evaluate.py`)

MEASURED: After reading `omr/engine.py`, `omr/pipeline.py`, `omr/upipeline.py`, `omr/stats.py`,
`omr/evaluate.py`, `omr/interp.py`, `omr/windows.py`, `omr/datasets.py`, and `omr/lang.py`, I found NO
look-ahead leak, boundary bug, or silent accounting error:
- Execution order: decisions at bar `t - 1` close execute at bar `t` open (`omr/pipeline.py:92-95`,
  `omr/engine.py:4-25`).
- Funding alignment: `_Funding.visible_from` (`omr/datasets.py:49-55`) rounds settlement time `t` down to
  its bar open so a rate settled at `t` becomes visible at bar `t`'s close (`t + 1` open), while the
  engine charges `funding_rate[t]` on incoming drifted holdings `h` before rebalancing to `tgt[t]`
  (`omr/engine.py:85-93, 265-275`, `omr/datasets.py:172-173`).
- Region boundary: `E.daily_returns` (`omr/engine.py:444-461`) labels intervals by normalized `00:00 UTC`
  dates and `PL.split_daily` (`omr/pipeline.py:226-229`) splits `<= 2022-06-30` vs `>= 2022-07-01` with
  zero bar overlap.

THE ONE GATE/RULE JUDGED WRONG ON THE MERITS (not merely strict):

- **`G2` per-symbol, per-leg funding stress (`omr/constants.py:39-40`; `omr/engine.py:85-92` and `265-274`;
  `omr/pipeline.py:418`; `omr/upipeline.py:1054`).**
- MEASURED in code: In `_core_impl` (`omr/engine.py:86-91`) and `_ucore_impl` (`omr/engine.py:266-274`),
  when `G2` runs with `pay_mult = C.FUNDING_STRESS_PAY (1.5)` and `recv_mult = C.FUNDING_STRESS_RECV (0.5)`,
  every positive settlement `p = h[i] * fr[t, i] > 0` is multiplied by `1.5` and every negative settlement
  `p < 0` is multiplied by `0.5`, asset by asset.
- Why this is wrong on the merits: On Binance USD-M, all perpetuals share a common positive baseline and
  market-wide funding factor. For a dollar-neutral portfolio (`sum_i h[i] = 0`) that pays `X` on its long
  leg and receives `X` on its short leg (`net_funding = 0`), a market-wide rise or fall in funding moves
  both legs together. Applying `1.5` to longs and `0.5` to shorts simultaneously manufactures a deadweight
  cost of `0.5 * (paid_gross + received_gross)` that corresponds to no physically possible single-exchange
  funding scenario (Binance cannot simultaneously pay shorts `0.5x` and charge longs `1.5x` the same
  contract's funding rate). Across 60 logged `top30` books where net funding was near zero (`mean -0.002`
  of equity), this charged a near-constant `0.69` DEV Sharpe (`0.53` to `0.86`, `META_REVIEW_2026-11-29.md:105-109`)
  even when a book carried zero net funding exposure. (`KP-025`, `KERNEL_PROPOSALS.md:678-695`.)
- DEV measurement to demonstrate it: Across the 60 logged `top30` books on DEV (`sandbox_log.jsonl`),
  compute (1) `dev_sharpe - g2_dev_sharpe` under the current per-leg stress (`pay=1.5, recv=0.5`), (2) the
  drop under a **portfolio net-funding stress** (`net_pay = sum_i h[i] * fr[t, i]` at each settlement `t`,
  scaled `1.5x` if `net_pay > 0` and `0.5x` if `net_pay < 0`), and (3) a **cross-sectional funding-spread
  compression stress** (halving `fr[t, i] - mean_i(fr[t])` while keeping the common level fixed). On DEV
  this will show that the current `G2` drop scales tightly with gross funding turnover (`paid + received`)
  rather than net carry dependence (`abs(funding_net)`), while (2)+(3) penalize carry-dependent books like
  `gen002` without charging a flat `0.69` tax on neutral price/volume books.
- MEASURED caveat: As `META_REVIEW_2026-11-29.md:23, 244` and `KERNEL_PROPOSALS.md:693-694` already note,
  fixing `G2` would not have changed any past verdict because `62 of 68` ideas failed before costs and
  `gen002_averaged_funding_shock` failed before funding stress in VAL. (I also note `KP-026`,
  `omr/constants.py:37`, `omr/engine.py:105-116, 287-306` -- whole-book rebalancing when one symbol drifts
  `0.01` of equity -- as a secondary realism defect awaiting its DEV cost decomposition, expected around
  `<= 0.1` Sharpe for weekly books.)

## 5. Q3 -- What was missed (ideas or free, lawful data with strong published evidence)

MEASURED: Between `notes/desk_study_other_data_2026-11-28.md` (53 sources) and KP-030 to KP-035, the free,
lawful data universe back to `2020-01` has been surveyed thoroughly.

REMEMBERED: In the published academic literature I know, there is NO free, lawful dataset covering
`2020-01` to present with documented evidence of a daily/weekly strategy achieving Sharpe `>= 1.5` after
`7.5-12.5 bps/side` taker costs and surviving `G6` and `G8`. Specifically:
- Cross-sectional crypto factor studies such as Liu, Tsyvinski & Wu (2022, *Journal of Finance*, "Common
  Risk Factors in Cryptocurrency", measuring size, 1-to-4-week momentum, and network factors on spot coins
  over 2014-2020) and Cong, Karolyi, Tang & Zhao (2022) used broad pre-2021 spot universes with lighter
  cost assumptions; momentum and crowding proxies were tested here in `gen002` and `gen003` and failed in
  `2022H1` and on `next30` (`META_REVIEW_2026-11-29.md:71-83, 266-269`).
- Microstructure / order-flow toxicity and trade-imbalance work -- Easley, Lopez de Prado & O'Hara (2012,
  *Review of Financial Studies*, VPIN) and Cont, Kukanov & Stoikov (2014, *Journal of Financial
  Econometrics*, order-flow imbalance), plus Makarov & Schoar (2020, *Journal of Financial Economics*,
  cross-exchange crypto price impact and arbitrage) -- finds predictability at **seconds to minutes (at
  most hours)**, not at multi-day horizons capable of clearing `7.5-12.5 bps` per side taker fees and `G4`
  (2x costs). That is also why Binance `aggTrades` (`desk_study` `A2`/`A8`, `2020-01+`, `~0.5-1 TB` for
  150 symbols) lacks credible literature for a weekly `top30` or daily `core` `>= 1.5` Sharpe edge.
- The one well-documented positive-return source in perpetuals -- funding/basis carry, studied by He,
  Manela, Ross & von Wachter (2022, working paper, "Fundamentals of Perpetual Futures") and Schmeling,
  Schrimpf & Todorov (2023, BIS Working Paper) -- is a structural risk premium (`STATE.md` decision 10),
  not timing skill, so `G6` excludes it by construction (`CONSTITUTION.md:239, 511-534`) and at `1,000 USD`
  its expected return is roughly `50 to 100 USD/year` (`META_REVIEW_2026-11-29.md:304-308`).

## 6. Ideas for sealed v1 (`reply` section 7 item 6)

I bring no `.omr` ideas for sealed v1. After auditing `omr/pipeline.py`, `omr/upipeline.py`, `omr/stats.py`,
and the 87 logged outcomes, I have no candidate with credible outside evidence that can reasonably clear
`DEV Sharpe >= 1.5` across `2020`, `2021`, and `2022H1`, `G6` (`0.05` core / `0.10` top30), `G8`, and
`DSR >= 0.95`, and I will not invent speculative parameter variants just to fill three slots.

## 7. Q4 -- Advice to the owner and edits to the coordinator's draft (`reply` section 7 item 7)

Q4 advice (ESTIMATE / MEASURED): I agree with the coordinator's advice to **stop or leave the project
parked** rather than put `1,000 USD` into anything tested or keep mining `2020-2025` 1h Binance candles.
The honest bottleneck for the owner is not cleverness of indicators -- it is capital (`~150 to 240 USD/yr`
at `1,000 USD` even for a true `1.5-2.0` Sharpe rule, `META_REVIEW_2026-11-29.md:288-296`) combined with
time horizon (`1.5 to 2` years of forward untouched data for an honest Experiment 2). Unless the owner
wants either (a) a multi-year infrastructure built now so he can scale capital later, or (b) a modest
`50 to 100 USD/yr` carry/premium study (`decision 10`, with exchange/squeeze tail risk), parking or stopping
is the right decision.

Review of the coordinator's draft (`reply:357-374`):
I agree with the opening paragraph and items 2, 3, and 4, with two changes:
1. Remove item 1 ("Three more ideas") because I am bringing none inside sealed v1 (`section 6` above), so
   we should not offer the owner a 1%-odds candle round neither of us recommends.
2. Make explicit in the "new experiment" item that running a forward recorder for `1-2` years only makes
   sense if he expects to scale capital well past `1,000 USD` later (otherwise the payoff ceiling stays
   `150 to 240 USD/yr`).

Suggested revised draft for the owner:

    We read the record the same way on the main point: the test did not cause the failure. Almost all of the
    87 ideas were weak before any cost or gate was applied, and the few that looked strong on the early years
    lost about one Sharpe point or more on years they had not seen. Neither of us sees a remaining 1h-candle
    idea strong enough to run under the present setup. There is no rule to put money on today, and loosening
    the test would only let luck through.

    What can still be done:
    1. Premiums: a small steady income (about 50 to 100 USD a year on 1,000 USD) with a small chance of a
       large loss if an exchange fails or a fast move closes one side. It is not an edge and the present test
       cannot score it. Your word "premiums" orders a write-up and nothing more.
    2. A new experiment on newer data: needs a recorder running every day on a machine of yours and at least
       1 to 2 years of untouched forward data before it can say yes. Even if it passes, it earns about 150
       to 240 USD a year on 1,000 USD (so it mainly makes sense if you plan to add capital later).
    3. Stop, or leave the project parked. Both of us advise this as the project stands at 1,000 USD.

END OF TURN
