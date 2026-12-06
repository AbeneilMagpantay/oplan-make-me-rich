# Generation 10 Round 1 (KP-038) Arm B3 Data Method (Gemini)
Date: 2026-12-06

Epistemic markings follow sections 6 and 7 of `notes/brief_second_reviewer_2026-12-05.md` (MEASURED, REMEMBERED, ESTIMATE).

## 1. Method: Volatility-Normalized IAAFT Surrogate with UTC-Matched Bars
- Uses Python and `numpy` only, with zero neural networks and zero free alternatives (MEASURED: `notes/gen010_call_for_method.md:21-27`). Spectral IAAFT phase randomization originates in Schreiber and Schmitz (1996, *Physical Review Letters*) (REMEMBERED).
- **Fixed parameters and RNG (ESTIMATE):** warmup rows `N_w = 192`, piece rows `N_p = 1080`, made paths `M = 20`, causal volatility window `W = 24`, volatility floor `eps = 1e-12`, IAAFT iterations `K_iter = 15`, full UTC day length `D_hrs = 24`, days per piece `D_days = 45`. Initialize one `rng = np.random.default_rng(38000)` per piece before generating paths `p = 0, ..., 19`.
- **Precomputation on the `1272`-row input `(open, high, low, close, volume, funding)` (ESTIMATE):**
  1. Compute log close returns `r_all = np.log(close[1:] / close[:-1])` (`length 1271`) and extract the piece return vector `r_piece = r_all[191:1271]` (`length 1080`).
  2. Allocate `sigma = np.empty(N_p, dtype=float)` and for each `k = 0, ..., 1079` set `sigma[k] = np.sqrt(np.mean(r_all[167 + k : 191 + k] ** 2) + eps)`.
  3. Standardize returns `z = r_piece / sigma`, compute sorted target quantiles `z_sorted = np.sort(z)`, and compute target spectral magnitudes `amp = np.abs(np.fft.rfft(z))`.
  4. Compute non-negative wick log-factors `b_hi = np.maximum(open[192:1272], close[192:1272])`, `b_lo = np.minimum(open[192:1272], close[192:1272])`, `wick_up = np.log(np.maximum(high[192:1272], b_hi) / b_hi)`, and `wick_dn = np.log(b_lo / np.minimum(low[192:1272], b_lo))`.
- **Path generation for `p = 0, ..., 19` (ESTIMATE):**
  1. Draw one discrete uniform integer `d_shift = int(rng.integers(0, D_days))` (`0` to `44`), set `s = D_hrs * d_shift`, and circularly shift `sigma_s = np.roll(sigma, s)` and `fund_syn = np.roll(funding[192:1272], s)` so UTC diurnal hours and 8-hour funding ticks remain aligned.
  2. Draw a random permutation `x = rng.permutation(z)` (`uniform without replacement over z`), then run `K_iter = 15` IAAFT updates:
     - `F = np.fft.rfft(x)`; `abs_F = np.abs(F)`; `phase = np.where(abs_F > 0.0, F / np.where(abs_F > 0.0, abs_F, 1.0), 1.0 + 0j)`;
     - `y = np.fft.irfft(amp * phase, n=N_p)`;
     - `x = z_sorted[np.argsort(np.argsort(y))]`.
  3. Reconstruct `r_syn = x * sigma_s`, `close_syn = close[191] * np.exp(np.cumsum(r_syn))`, allocate `open_syn = np.empty(N_p, dtype=float)`, `vol_syn = np.empty(N_p, dtype=float)`, `high_syn = np.empty(N_p, dtype=float)`, `low_syn = np.empty(N_p, dtype=float)`, then set `open_syn[0] = close[191]` and `open_syn[1:N_p] = close_syn[:-1]`.
  4. For each `k = 0, ..., 1079`, restrict to indices `idx = np.arange(k % D_hrs, N_p, D_hrs)`, pick `j = idx[np.argmin(np.abs(z[idx] - x[k]))]`, and set `vol_syn[k] = volume[192 + j]`, `high_syn[k] = np.maximum(open_syn[k], close_syn[k]) * np.exp(wick_up[j])`, and `low_syn[k] = np.minimum(open_syn[k], close_syn[k]) * np.exp(-wick_dn[j])`.
  5. Prepend the unchanged input warmup rows `0:192` ahead of `(open_syn, high_syn, low_syn, close_syn, vol_syn, fund_syn)` to output all `1272` rows for path `p`.

## 2. How B3 differs from B1 and B2, why it should help, and falsification
- **Difference in kind:** `B1` reshuffles `72`-row time blocks with hard seams and `B2` simulates a forward parametric drift-volatility recursion, whereas `B3` generates global frequency-domain phase surrogates via `rfft`/`irfft` plus non-parametric empirical quantile matching and UTC-hour geometry lookup (MEASURED: `notes/gen010_call_for_method.md:29-30`; `KERNEL_PROPOSALS.md:3235-3239`).
- **Why it should help (ESTIMATE):** By preserving the empirical power spectrum across all lookbacks (`2` to `168` hours), exact standardized return tails, UTC diurnal volatility-volume pairing, and `8`-hour funding alignment while randomizing Fourier phases and shifting volatility episodes by whole days, `B3` suppresses rules whose piece Sharpe came from single historical timestamp accidents while keeping any true multi-hour autocorrelation structure intact without `72`-hour block seams.
- **What would show it did not help (MEASURED / ESTIMATE):** Under `KP-038` (`KERNEL_PROPOSALS.md:3246-3257`), the method fails when `B3` misses `S0` to `S6` on the joined `855` out-of-sample days (for instance Sharpe after `7.5 bps/side` costs below `1.549`, any DEV year `<= 0`, failing `S4` to `S6`), when `B3` clears the first bar without beating arm `A` by `1.000` Sharpe on those `855` days, and when `B3` scores below `A`.

END OF TURN
