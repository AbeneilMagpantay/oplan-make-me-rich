# Generation 12 Round 1 (KP-040) Inventions (Gemini)
Date: 2026-12-07

Epistemic markings follow sections 6 and 7 of `notes/brief_second_reviewer_2026-12-05.md` (MEASURED, REMEMBERED, ESTIMATE).
Steer response: **Invention 1** is the most obvious day-trading setup here. Any chart trader pulling up an `ALT/BTC` hourly chart first looks for a Bollinger-band overextension ("a coin stretched two standard deviations past its two-day moving average against Bitcoin snaps back to the mean").

## Invention 1: ALT/BTC 48-Hour Bollinger Overextension Fade (Built on H2)

1. **Arena:** `T` (`top30` excluding `BTCUSDT`, hedged with `BTCUSDT`; `12.5 bps/side`; MEASURED: `notes/gen012_call_for_inventions.md:32-33`).
2. **Rule:** Decided at each hourly close `t >= 2 * W - 2`, whenever coin `i`'s `ALT/BTC` log-price stretches beyond `tau` times its trailing `W`-hour RMS deviation from its `W`-hour moving average, enter (and reset an `H`-hour timer for) `-sign(z_i)` in coin `i`, hedge net alt exposure with `BTCUSDT`, scale total gross across all legs to `1.0` (`0.0` if none active) so net is `0.000` on every hour (ESTIMATE).
3. **Signal (stored fields only):**
   - Stored fields read: hourly `close` of active `T` coins and `BTCUSDT`.
   - For each active `i` in `T`, set `rel_i[t] = log(close_i[t] / close_btc[t])`; for `t >= W - 1`, set `dev_i[t] = rel_i[t] - mean(rel_i[t - W + 1 : t + 1])`; for `t >= 2 * W - 2`, set `rms_i[t] = sqrt(mean(dev_i[t - W + 1 : t + 1] ** 2))` and `z_i[t] = dev_i[t] / rms_i[t]` when `rms_i[t] > 0` else `0.0`.
   - Per-coin integer timer `(rem_i, dir_i)` (initialized to `0`, reset to `0` whenever coin `i` leaves active `T`, fixed at `0` for `t < 2 * W - 2`): if `abs(z_i[t]) > tau`, set `dir_i = -sign(z_i[t])` and `rem_i = H`; else if `rem_i > 0`, decrement `rem_i` by `1` and set `dir_i = 0` when `rem_i == 0`.
   - Weights at row `t + 1` open: `raw_i = float(dir_i)` for active `i` in `T`, `raw_btc = -sum_i raw_i`, `G = sum_i abs(raw_i) + abs(raw_btc)`; when `G > 0`, `w_i = raw_i / G` and `w_btc = raw_btc / G`, else all `0.0`.
   - Registered parameters (`3`): `W = 48` (hours), `tau = 2.0` (trailing `W`-hour RMS multiple), `H = 24` (hold hours).
4. **Mechanism:** Acute idiosyncratic liquidity flushes and retail FOMO pumps push an altcoin far outside its normal `48`-hour trading band relative to `BTCUSDT`, after which arbitrageurs and liquidity providers absorb the imbalance over the next `24` hours (ESTIMATE). Hedging net alt exposure with `BTCUSDT` eliminates aggregate market direction risk while filtering out low-volatility chop with a trailing `2.0 * RMS` threshold (ESTIMATE).
5. **Source (`REMEMBERED`):** Lehmann (1990, *Quarterly Journal of Economics*, US CRSP NYSE/AMEX stocks, 1962 to 1986, weekly horizon: short-horizon idiosyncratic moves revert); Jegadeesh (1990, *Journal of Finance*, US CRSP NYSE/AMEX stocks, 1934 to 1987, short-horizon reversals); Nagel (2012, *Review of Financial Studies*, US NYSE/AMEX/NASDAQ equities, 1998 to 2010, 1-to-5 day liquidity-provision reversals) (REMEMBERED).
6. **Nearest relatives and why distinct:** `gen002` weekly residual reversal (`-1.566`; MEASURED: `KERNEL_PROPOSALS.md:3393-3394`), weekly `top30` residual rank books closed in `RESEARCH_PLAYBOOK.md:206-208` (`REMEMBERED` prior `W-02` VWAP basis), and `gen011 H2` (`1.182`, cross-sectional 1h-residual quintiles triggered only on `161` BTC shock hours; MEASURED: `generations/gen011/REPORT.md:23, 41-45`). Distinct because it triggers on each altcoin's own `48h` Bollinger stretch against `BTCUSDT` without waiting for a BTC shock, and holds an active BTC-hedged timer per coin for `24h` (ESTIMATE).
7. **Control:** Same rule (`W = 48, tau = 2.0, H = 24`) with `rel_i[t]` replaced by nominal USD `log(close_i[t])`, keeping `raw_btc = -sum_i raw_i`, testing whether fading `ALT/BTC` relative extensions beats fading nominal USD moves (ESTIMATE).
8. **Built on H2?** Built on a reading already seen (`gen011 H2`, `1.182` DEV Sharpe) (MEASURED: `notes/gen012_call_for_inventions.md:48-49`).
9. **What would count against it:** Failing `S0` to `S6` (`KERNEL_PROPOSALS.md:3652-3659`): `< 20` direction changes (`S0`), DEV Sharpe below `S2` floor (`1.611`), any calendar year `<= 0` (`S3`), `< 1.000` above control before or after costs (`S4`), `720h`-late copy `>= 0.5x` (`S5`), or any `0.8x`/`1.2x` parameter shift or `25 bps/side` twice-cost falling `<= 0` (`S6`) (ESTIMATE).

## Invention 2: ETH-to-Alts Intra-Market Bellwether Spillover

1. **Arena:** `T` (`top30` excluding `BTCUSDT`, hedged with `BTCUSDT`; `12.5 bps/side`; MEASURED: `notes/gen012_call_for_inventions.md:32-33`).
2. **Rule:** Decided at each hourly close `t >= W`, whenever `ETHUSDT`'s `1`-hour log return minus `BTCUSDT`'s `1`-hour log return exceeds `tau` times that spread's trailing `W`-hour RMS, hold for `H = 24` hours `+0.5 * dir / N_t` equally across the `N_t` remaining non-ETH `T` coins and `-0.5 * dir` in `BTCUSDT` (`dir = sign(e_eth)`), keeping `0.000` net exposure and `<= 1.0` gross (ESTIMATE).
3. **Signal (stored fields only):**
   - Stored fields read: hourly `close` of `ETHUSDT` and `BTCUSDT`, plus active `T` membership.
   - `e_eth[t] = log(close_eth[t] / close_eth[t - 1]) - log(close_btc[t] / close_btc[t - 1])`, `rms_eth[t] = sqrt(mean(e_eth[t - W + 1 : t + 1] ** 2))`, and `z_eth[t] = e_eth[t] / rms_eth[t]` when `rms_eth[t] > 0` else `0.0`.
   - Integer timer `(rem, dir)` (0 when inactive/unwarmed): if `abs(z_eth[t]) > tau`, set `dir = sign(z_eth[t])` and `rem = H`; else if `rem > 0`, decrement `rem` by `1` and set `dir = 0` when `rem == 0`.
   - Weights at row `t + 1` open over `S_t = T \ {ETHUSDT}` (`count N_t`): `w_i = +0.5 * dir / N_t` for `i` in `S_t`, `w_eth = 0.0`, `w_btc = -0.5 * dir` when `dir != 0` and `N_t > 0`, else `0.0`.
   - Registered parameters (`3`): `W = 168` (hours), `tau = 3.0` (trailing `W`-hour RMS multiple), `H = 24` (hold hours).
4. **Mechanism:** Altcoin-sector capital enters and reprices the most liquid altcoin bellwether (`ETHUSDT`) before rotating across smaller `top30` altcoins, so an abrupt `ETH/BTC` impulse predicts `24`-hour catch-up by the remaining altcoins relative to `BTCUSDT` (ESTIMATE). Triggering on `ETH`'s excess move over `BTC` isolates altcoin-specific capital rotation rather than BTC macro shocks (ESTIMATE).
5. **Source (`REMEMBERED`):** Hou (2007, *Review of Financial Studies*, US CRSP NYSE/AMEX/NASDAQ stocks, 1963 to 2001, weekly horizon: large/liquid sector leaders lead peer stocks within the same sector); Chordia and Swaminathan (2000, *Journal of Finance*, US NYSE/AMEX stocks, 1963 to 1996, daily and weekly horizons: high-volume leaders positively predict lower-volume peers controlling for peers' own past returns) (REMEMBERED).
6. **Nearest relatives and why distinct:** `gen009 H1` (weekly small-coin basket after BTC+ETH combined week, `-0.683`) and `gen011 H1` (24h basket after `BTC` shock hour, `-0.583`; MEASURED: `generations/gen011/REPORT.md:22`). Distinct because `BTC`'s own move never triggers or signs trades; `ETHUSDT`'s `1h` idiosyncratic move vs `BTC` drives non-ETH `top30` peers hedged `0.0`-net against `BTC` (ESTIMATE).
7. **Control:** Same rule (`W = 168, tau = 3.0, H = 24`) replacing `ETHUSDT` at each `t` with the active `T` coin having the minimum trailing `W`-hour `quote_volume` (trading remaining `T` peers vs `BTCUSDT`), testing whether bellwether liquidity drives spillover (ESTIMATE).
8. **Built on H2?** No (tests positive intra-altcoin leader spillover, not single-coin shock reversal) (ESTIMATE).
9. **What would count against it:** Failing `S0` to `S6` on Arena `T` (`KERNEL_PROPOSALS.md:3652-3659`): `< 20` direction changes (`S0`), DEV Sharpe below floor (`1.611`), any year `<= 0` (`S3`), `< 1.000` above control before or after costs (`S4`), `720h`-late copy `>= 0.5x` (`S5`), or any `0.8x`/`1.2x` shift or `25 bps/side` twice-cost `<= 0` (`S6`) (ESTIMATE).

## Invention 3: ETH/BTC 10-Day Support/Resistance Quantile Breakout

1. **Arena:** `E` (`ETHUSDT` with `BTCUSDT` leg; `7.5 bps/side`; MEASURED: `notes/gen012_call_for_inventions.md:33`).
2. **Rule:** Decided at each hourly close `t >= W - 1`, whenever `log(close_eth / close_btc)` breaks strictly above its trailing `W`-hour `(1 - q)` quantile (`+1`) or strictly below its trailing `W`-hour `q` quantile (`-1`), hold `+0.5 * dir` in `ETHUSDT` and `-0.5 * dir` in `BTCUSDT` on an `H = 72`-hour timer (`0.0` inside the channel) so net is `0.000` and gross `<= 1.0` (ESTIMATE).
3. **Signal (stored fields only):**
   - Stored fields read: hourly `close` of `ETHUSDT` and `BTCUSDT`.
   - `rel[t] = log(close_eth[t] / close_btc[t])`; over `rel[t - W + 1 : t + 1]`, compute `q_hi[t] = quantile(window, 1.0 - q)` and `q_lo[t] = quantile(window, q)`.
   - Integer timer `(rem, dir)` (0 before `t = W - 1`): if `rel[t] > q_hi[t]`, set `dir = 1` and `rem = H`; else if `rel[t] < q_lo[t]`, set `dir = -1` and `rem = H`; else if `rem > 0`, decrement `rem` by `1` and set `dir = 0` when `rem == 0`.
   - Weights at row `t + 1` open: `w_eth = +0.5 * dir`, `w_btc = -0.5 * dir`.
   - Registered parameters (`3`): `W = 240` (hours, 10 days), `q = 0.05` (trailing `5th`/`95th` quantile threshold), `H = 72` (hold hours, 3 days).
4. **Mechanism:** Breaking a multi-day support or resistance quantile on the `ETH/BTC` pair signals a sustained regime shift in relative demand rather than intra-day noise, driving multi-day continuation over the next `72` hours (ESTIMATE). Staying flat inside the `5%` to `95%` channel avoids range-bound whipsaw turnover while `BTCUSDT` hedging removes USD trend bias across both `2020-2021` and `2022H1` (ESTIMATE).
5. **Source (`REMEMBERED`):** Brock, Lakonishok, and LeBaron (1992, *Journal of Finance*, Dow Jones Industrial Average daily series, 1897 to 1986, 10-day post-signal horizon: trading-range breakouts above resistance and below support predict continuation); Sullivan, Timmermann, and White (1999, *Journal of Finance*, DJIA daily series, 1897 to 1996, short-horizon technical trading-range breakouts) (REMEMBERED).
6. **Nearest relatives and why distinct:** `gen001`/`gen003` weekly `BTC/ETH` and `top30` price-continuation books (`REMEMBERED` prior relative-momentum and high-anchor forms closed in `RESEARCH_PLAYBOOK.md:206-209`), `gen006` core timing rules (best `0.339` on BTC/ETH; MEASURED: `RESEARCH_PLAYBOOK.md:298-300`), and `gen011 H3`/`G1` (24h `ETH/BTC` after BTC shock; MEASURED: `generations/gen011/REPORT.md:24-25`). Distinct because it trades non-parametric `5th`/`95th` trailing channel breakouts of `ETH/BTC` itself (`zero BTC trigger`), stays flat inside the range, and holds `72h` (ESTIMATE).
7. **Control:** Same rule (`W = 240, q = 0.05, H = 72`) with `rel[t]` replaced by nominal `log(close_eth[t])`, keeping `w_eth = +0.5 * dir` and `w_btc = -0.5 * dir`, testing whether `ETH/BTC` relative breakouts outperform nominal USD breakouts (ESTIMATE).
8. **Built on H2?** No (multi-day `ETH/BTC` breakout continuation, unrelated to 1h shock reversals) (ESTIMATE).
9. **What would count against it:** Failing `S0` to `S6` on Arena `E` (`KERNEL_PROPOSALS.md:3652-3659`): `< 20` direction changes (`S0`), DEV Sharpe below `1.500` (`S2`), any year `<= 0` (`S3`), `< 1.000` above control before or after costs (`S4`), `720h`-late copy `>= 0.5x` (`S5`), or any `0.8x`/`1.2x` shift or `15 bps/side` twice-cost `<= 0` (`S6`) (ESTIMATE).

END OF TURN
