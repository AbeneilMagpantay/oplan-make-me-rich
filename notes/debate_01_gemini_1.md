# Debate 01 Opening (Gemini -- YES)

Position: YES -- conditional on separating the 1,000 USD proof stage from scaling capital (or explicitly
accepting ceiling drawdown risk). No honest path turns 1,000 USD alone into a large dollar sum within
months at low risk. One untested arena on Binance data already on disk can be checked cheaply in weeks.

## The ONE best path: unseasoned & small-cap Binance perpetuals (days 7-90 post-listing and ranks 61+)

MEASURED: Kernel v1 hard-excludes every contract under 90 days of seasoning (`UNIVERSE_SEASONING_DAYS = 90`,
`omr/constants.py:114`; `omr/universe.py:32-35`) and never tested below rank 60 (`omr/constants.py:120`;
`omr/universe.py:39-40`; `LESSONS.md:350-359`). Yet `686` crypto USDT perpetuals exist in the Binance
archive (`11` in 2020-01, `24` in 2020-02, `42` in 2020-08, `79` in 2021-01, `134` in 2022-01, `146` in
2023, `242` in 2024, `344` in 2025, `159` ended contracts; `notes/kp015_feasibility.md:37-45`).

REMEMBERED / ESTIMATE: Large funds dominate BTC, ETH, and `top30` 1h candles (`META_REVIEW_2026-11-29.md:266-269`),
leaving near-zero edge (`0/87` here). In newly listed (`days 7-90`) and small-cap (`ranks 61+`) perpetuals,
institutional capacity limits bind, retail flow and early pricing/funding adjustments are sharpest, and a
1,000 USD ticket moves zero order-book depth. Unlike `bookDepth` (`2023+`) or blocked venues (`KP-034`/`KP-035`),
the full `2020-2026` history is already lawful, unblocked, and local (cost: `$0`).

## Order of steps, timeline, and cost

1. **DEV-only premise test (weeks 1-2; cost `$0`, `M` unchanged at `6`):** Pre-register and push `6-8`
   event/cross-sectional hypotheses on `DEV` (`2020-01-01` to `2022-06-30`) covering (a) post-listing
   stabilization / funding-skew drift (`days 7-90` after first active bar, avoiding listing-day chaos) and
   (b) `ranks 61+` liquidity/funding-dislocation events (`1-7` day horizon, excluding delisting padding per
   `notes/kp015_feasibility.md:47-48`). Charge conservative `30 bps/side` (`60 bps` round-trip, `2.4x` top30's
   `12.5 bps` to model wider small-cap spreads; `ESTIMATE`), `2x` stress (`60 bps/side`), and net funding.
2. **Unit build, audit, and calibration (weeks 3-5; cost `$0`):** Only if step 1 passes, build an isolated
   `smallcap` / `unseasoned` unit on a human-approved branch (`CONSTITUTION.md` section 10), keeping v1 sealed,
   with per-name rebalance bands (`KP-026`), net-funding `G2` (`KP-025`), and `25-30 bps/side` base costs.
3. **Counted VAL trial (week 6; `M` rises to `7+`):** Submit at most `1-2` survivors against `VAL` (`1,096`
   days), requiring `G1-G7`, `G10`, `G6` (`<= 0.10`), and `DSR >= 0.95` (`~1.76` Sharpe at `M=7`;
   `META_REVIEW_2026-11-29.md:226-228`). Note: `G8` checks disjoint cohorts within `ranks 61+` / post-listing
   seasons rather than `top30` (`0.10` correlation in `LESSONS.md:495-496`), preserving out-of-sample cross-check.
4. **Live paper pool + VAULT + scaling (months 2-4):** Run `>= 60` forward days in `census`, bootstrap check,
   and one-time `VAULT` pass/fail (`CONSTITUTION.md:405-411`). Total time to live readiness: **3.5 to 4 months**;
   direct cash cost: **`$0`** (1,000 USD stays untouched until step 4 passes).

## Odds, payoff arithmetic, and ruin risk

- **Odds (`ESTIMATE`):** **`3% to 8%`** end-to-end (`~15%` DEV premise passes x `~30-50%` VAL survival at
  `30 bps/side` x `~70%` forward/VAULT hold). Low, but materially above `top30` (`<1%`) because this
  capacity-constrained regime was structurally excluded in v1 (`omr/constants.py:114, 120`).
- **Payoff arithmetic at 1,000 USD (`MEASURED` / `ESTIMATE`):**
  - *At default `deploy_scale` (`~0.5` gross, `20%` maxDD budget; `CONSTITUTION.md:403-404, 414`):* even a
    true Sharpe `2.0` rule (`~10-12%` annual vol) earns **`~200-240 USD/yr`** (`STATE.md:13-15`).
  - *At the `4x` hard ceiling (`2.0` gross; `CONSTITUTION.md:415`, `STATE.md:14`):* `~40-48%` annual vol and
    `Sharpe 2.0` give `~80-96%/yr` arithmetic (`~70-85%/yr` geometric after variance drag: `~1,700-1,850 USD`
    after year 1, `~5,000-10,000 USD` after 3-4 years; `ESTIMATE`), **but** carry a `~50-70%` drawdown
    exposure and `~10-20%` multi-year chance of losing `>50%` of stake (`ESTIMATE`), clashing with
    "rather not earn than lose". Small-cap short legs also carry exchange ADL / margin-tier tail risk.
  - *With external capital scaling after step 4 (`KERNEL_PROPOSALS.md:774`):* if 1,000 USD serves only as the
    safe `60-day` proof stake and the owner adds `10,000-25,000 USD` post-pass, default exposure earns
    `~2,000-6,000 USD/yr` at the `20%` drawdown budget (`ESTIMATE`).

## Early kill and final proof

- **Kill early (week 2, `M = 6` intact):** Drop the entire front permanently if fewer than `2` of `6-8`
  pre-registered hypotheses reach `DEV Sharpe >= 1.5` at `30 bps/side` with `2021` and `2022H1` both positive
  (`2020` has only `11-42` live contracts; `notes/kp015_feasibility.md:40-42`) and `>= 100` active events.
- **Proof:** Pre-registered rule passes `DEV` -> `VAL` (`G1-G7`, `G10`, `DSR >= 0.95`) -> `60+` forward days
  in `census` -> one-time `VAULT` gate (`CONSTITUTION.md:405-411`).

## What the owner must decide or bring

1. Approve the `DEV`-only premise study (`$0`, 2 weeks, `M` stays `6`) on `days 7-90` and `ranks 61+`.
2. Decide honestly how "dominate" happens if a rule passes: either **(a)** treat `1,000 USD` as the safe
   proof stake and bring larger capital after step 4, or **(b)** accept `2.0` gross drawdown risk (`>50%` DD).
   Without (a) or (b), 1,000 USD alone cannot produce a large dollar outcome safely in months.
3. Settle Binance archive terms (`STATE.md:969-973`, decision 15) before any live execution.

END OF TURN
