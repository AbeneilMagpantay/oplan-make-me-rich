# Generation 9 Round 1 Hypotheses (Gemini) - KP-036
Date: 2026-12-06

Submitted under the rules of `notes/gen009_call_for_hypotheses.md` and `KERNEL_PROPOSALS.md` (`KP-036`). Two hypotheses from two distinct mechanism classes are proposed below (`<= 3` slots, all rules weekly, dollar-neutral, stored fields only, pre-2022 literature only, zero bars read in `generations/gen009/` or `studies/kp036/`).

## Hypothesis 1: Continuous-Information Momentum ("Frog in the Pan")

1. **Arena:** `B` (seasoned active contracts ranked 61 or below by the kernel's own ranking).
2. **Rule:** Decided once weekly at the close of each 168-hour week, the book holds long Arena B contracts with stronger continuous multi-week upward returns and short those with stronger continuous multi-week downward returns by ranking multi-week cumulative return, scaling by daily return-sign consistency (`0` for discrete jump-driven moves), and cross-sectionally demeaning weights (`0` if fewer than two contracts qualify) so average net exposure stays at `0.0` (within `0.2`).
3. **Signal (stored fields only):**
   - Stored field read: `close` only (hourly bars aggregated to UTC daily close `dc = tf_last(close)` on 24h intervals).
   - Daily simple return: `r_d = ret(dc, 1)`.
   - Trailing `L`-day cumulative simple return: `R_L = ret(dc, L)`.
   - Daily directional agreement over the trailing `L` days:
     `agree = (rsum(where(r_d > 0, 1, 0), L) - rsum(where(r_d < 0, 1, 0), L)) / L` (values in `[-1, 1]`).
   - Continuous-information mask (`max(0, -ID)`):
     `continuity = max2(0, sign(R_L) * agree)`.
   - Raw score:
     `raw = (cs_rank(R_L) - 0.5) * continuity`.
   - Portfolio weights (held fixed until the next weekly rebalance): if at least two Arena B contracts have valid scores and `sum(abs(cs_demean(raw))) > 0`, `w = cs_scale(cs_demean(raw))` (gross `1.0`, net `0.0`); otherwise `w = 0`.
   - **Parameters (1 parameter):**
     - `L` (formation window in days): default `28`, range `[14, 56]` (`L <= 28` has zero overlapping days with a 30-day lagged copy for `S5`, and all values stay within the 90-day lookback limit).
4. **Mechanism class and mechanism:**
   - Mechanism class: `Limited attention`.
   - Mechanism: Investors react immediately to discrete, lumpy price spikes (which grab attention and cease continuing or reverse), whereas a sequence of small, consistent daily moves in the same direction attracts little attention and diffuses slowly into prices. In smaller, neglected contracts (`ranks 61+`) where institutional coverage and arbitrage capital are thinnest, continuous cumulative winners continue rising and continuous cumulative losers continue drifting down over subsequent weeks while jump-dominated moves receive zero weight.
5. **Direction and source (`REMEMBERED`):**
   - Direction: Positive on `sign(R_L) * continuity` (`long` continuous winners, `short` continuous losers).
   - Source (`REMEMBERED`): Da, Z., Gurun, U. G., and Warachka, M. (2014), "Frog in the Pan: Continuous Information and Momentum," *Review of Financial Studies*. Measured: cross-sectional cumulative past return (`PRET`) interacted with Information Discreteness `ID = sign(PRET) * (%neg - %pos)` built from daily return signs over 2-to-12-month formation windows. Market and sample: US CRSP common stocks (NYSE, AMEX, NASDAQ), 1927 to 2007. Horizon: 1-to-12-month holding periods (continuous low-`ID` winners outperform discrete winners and continuous low-`ID` losers underperform discrete losers, with effects strongest in smaller, lower-attention stocks).
6. **Nearest relatives here and why this is not one of them:**
   - Nearest relatives (`LESSONS.md`; `generations/gen002` to `gen004`): `gen002` `resid_momentum`, `gen003` `multiweek_momentum` (3-week beta-residual return unconditional on daily path smoothness), `gen003` `week_continuation` (unconditional 1-week return), `gen003` `jump_continuation` (single maximum hourly return scaled by volatility), and `gen003` `Y-13` `noise_state_reversal` (`generations/gen003/REPORT.md:529`, rank of daily-to-hourly volatility noise ratio times rank of 1-week return).
   - Why distinct: Unlike `resid_momentum`, `multiweek_momentum`, and `week_continuation`, it suppresses discrete jump-driven moves to zero via daily return-sign consistency `max(0, sign(R_L) * agree)`; unlike `jump_continuation`, it rejects rather than chases single-bar jumps; unlike `Y-13`, it measures multi-week daily directional sign persistence (`Da, Gurun & Warachka 2014` `ID`), not a 1-week intraday variance ratio.
7. **Control:** The same rule evaluated on the kernel's seasoned `top30` unit (`ranks 1 to 30`).
8. **What result would count against it:** Failure of `KP-036`'s Arena B `S0-S6` screen: DEV Sharpe below the time-scaled `S3` floor (`1.5 * sqrt(912 / days)`), any of `2021H1`, `2021H2`, or `2022H1` non-positive (`<= 0`) after `30 bps/side` costs, non-positive DEV Sharpe (`<= 0`) under the `60 bps/side` stress reading, failure of `S5` against the 30-day lagged copy (`>= 0.5x`), failure of `S6` against the `top30` control (`margin < 1.0`), or continuous losers outperforming continuous winners.

---

## Hypothesis 2: Intraday Relative Signed Jump Asymmetry Reversal (`-RSJ`)

1. **Arena:** `A` (contracts from their 7th to their 90th day after the first active bar).
2. **Rule:** Decided once weekly at the close of each 168-hour week, the book holds long Arena A contracts whose recent intraday return variance was concentrated in negative hourly jumps and short those whose variance was concentrated in positive hourly jumps, using cross-sectionally demeaned negative Relative Signed Jump variation (`0` if fewer than two contracts qualify) so average net exposure stays at `0.0` (within `0.2`).
3. **Signal (stored fields only):**
   - Stored field read: `close` only (hourly bars from each contract's first active bar so contracts entering Arena A on day 7 have `168` bars).
   - Hourly log return: `r_h = logret(close, 1)`.
   - Exponentially weighted upside and downside hourly semivariances (`span = H` hours, `alpha = 2 / (H + 1)`):
     `rs_pos = ema(where(r_h > 0, r_h * r_h, 0), H)`
     `rs_neg = ema(where(r_h < 0, r_h * r_h, 0), H)`
     `rv = rs_pos + rs_neg`
   - Relative Signed Jump variation:
     `rsj = where(rv > 0, (rs_pos - rs_neg) / rv, 0)` (dimensionless, strictly in `[-1, 1]`).
   - Signal: `raw = -rsj`.
   - Portfolio weights (held fixed until the next weekly rebalance): if at least two Arena A contracts have valid scores and `sum(abs(cs_demean(raw))) > 0`, `w = cs_scale(cs_demean(raw))` (gross `1.0`, net `0.0`); otherwise `w = 0`.
   - **Parameters (1 parameter):**
     - `H` (EMA span in hours): default `168` (`7` days, warmed by day 7 and decaying exponentially to `< 0.1%` weight over 30 days at `H = 168` for `S5`), range `[72, 336]` (`3` to `14` days).
4. **Mechanism class and mechanism:**
   - Mechanism class: `Jump asymmetry`.
   - Mechanism: Newly listed perpetual contracts (`days 7 to 90`) have shallow spot-borrow markets and limited market-maker arbitrage inventory, so bursts of positive hourly jumps (`high RSJ`) reflect temporary buying-pressure overshoots that revert downward while bursts of negative hourly jumps (`low RSJ`) reflect temporary liquidity-demand selloffs that rebound as liquidity providers earn compensation. Normalizing `RS^+ - RS^-` by total realized variance `RV` via a bounded EMA keeps the signal dimensionless across extreme early-listing volume/volatility changes and dampens single-bar turnover shocks.
5. **Direction and source (`REMEMBERED`):**
   - Direction: Negative on `RSJ` (`-RSJ`: negative-`RSJ` contracts outperform positive-`RSJ` contracts).
   - Source (`REMEMBERED`): Bollerslev, T., Li, S. Z., and Zhao, B. (2020), "Good Volatility, Bad Volatility, and the Cross Section of Stock Returns," *Review of Financial Studies* (building on realized semivariances in Barndorff-Nielsen, Kinnebrock, and Shephard 2010). Measured: cross-sectional `RSJ = (RS^+ - RS^-) / RV` from 5-minute intraday squared returns, sorted into decile portfolios and Fama-MacBeth regressions. Market and sample: US CRSP and TAQ common stocks, 1993 to 2013. Horizon: 1-week and 1-month holding periods (`negative RSJ` predictability strongest among smaller, higher-volatility, less-liquid stocks, and independent of realized skewness).
6. **Nearest relatives here and why this is not one of them:**
   - Nearest relatives (`LESSONS.md`; `generations/gen002` to `gen004`): `gen002` `resid_skew` (third standardized moment of 1-week hourly residual returns relative to BTC in `top30`), `gen003` `jump_continuation` (single maximum hourly return scaled by volatility), and `gen003` `Y-01` `kurtosis` (`generations/gen003/REPORT.md:523-524`, fourth moment of hourly residual returns).
   - Why distinct: `resid_skew` and `Y-01` raise returns to the 3rd or 4th power relative to BTC (amplifying isolated outliers), whereas `RSJ` is a bounded `[-1, 1]` second-moment semivariance balance of raw hourly returns; `jump_continuation` measures a single maximum hourly spike rather than cumulative upside vs downside variance; and none of those rules tested Arena A (`days 7 to 90`), where early-listing illiquidity slows intraday pressure arbitrage.
7. **Control:** The same rule evaluated on the kernel's seasoned `top30` unit (`ranks 1 to 30`).
8. **What result would count against it:** Failure of `S0-S6` on Arena A: DEV Sharpe below `1.500` after `30 bps/side` costs, any DEV year (`2020`, `2021`, `2022H1`) `<= 0`, non-positive DEV Sharpe (`<= 0`) under the `60 bps/side` stress reading, failure of `S5` against the 30-day lagged copy (`>= 0.5x`), failure of `S6` against the `top30` control (`margin < 1.0`), or positive-`RSJ` contracts outperforming negative-`RSJ` contracts.

END OF TURN
