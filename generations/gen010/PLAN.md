# Generation 10 - PLAN version 2 (stage 1b; the coordinator's rulings applied; written before any reading) (round 1: the premise study of the human's idea that 45 days of BTC are enough because more data can be made from them, KP-038), 2026-12-06

Version 2 (stage 1b; the coordinator's rulings applied; written before any reading). Version 1 was committed in
8f43677. No score of any rule on real rows has been computed for viewing, printed, saved or reported. The only
things run on real DEV rows in stages 1 and 1b are counts (section 3.4) and the engine check, which prints
differences and counts only (section 7.6). The coordinator's rulings of stage 1b are written into the sections
where they belong and cited one line each in section 13; section 12 stays empty for the coordinator.

## 1. Purpose and order

- What: a premise study on DEV only of a METHOD. BTCUSDT perpetual hourly rows of DEV are cut into 20 consecutive
  pieces of 45 days; on each of pieces 1 to 19 a fixed loop (section 5) picks a rule of one family (section 4),
  learning on the real piece alone (arm A) or on the real piece and 20 paths made from it (arms B1, B2, and B3 if a
  method is filed, section 6); each pick is scored after costs on the real 45 days that follow; the 19 scored pieces
  joined give 855 out-of-sample days per arm, which are screened (section 9). Outside the sandbox and the ledger:
  the kernel's loader, frame functions, core engine and statistics are called from outside (section 7).
- By whose decision: the human's word "continue" (2026-12-06, about 18:20), read by the coordinator as the go-ahead
  for the one test defined for him; KERNEL_PROPOSALS.md, entry KP-038, whose rules 1 to 10 bind this plan word for
  word. This plan gives the exact formulas inside those rules and the coordinator's decisions and rulings on them; it
  changes none of the rules. Generation 10, round 1. STAGE 1 (plan, code, counts, engine check, tests on made-up
  data) was committed in 8f43677; STAGE 1b applies the coordinator's rulings 1 to 13 (section 13). STAGE 2 (the
  readings, once, in the order C, H, A, B1, B2, B3) is ordered by the coordinator after section 12 is written and the
  plan and the code are frozen with their hashes and the kernel's.
- What a pass would mean (rule 9): arm A or an arm B clears S0 to S6. "Made data helps" is said only if a B arm
  clears the first bar where A does not, or beats A by 1.000 on the same days. On a pass, applying the passing arm's
  method to his recording is put to him first, with its price. It would NOT be a rule to trade, a counted trial or
  evidence about VAL.
- What a fail would mean: if no arm clears the first bar (S0 to S3), the idea is CLOSED at the first bar and nothing
  follows. A due arm without a reading (a fault or a void) closes nothing: the outcome is then UNRESOLVED_FAULT
  (ruling 6).
- My expectation, recorded before any reading: no arm clears the first bar. Data made from a 45-day sample holds
  nothing the sample does not hold, and single-coin timing rules chosen on short windows have not held up in this
  project (LESSONS 8 to 10; generation 6). The coordinator's estimate: under 1 in 100.

## 2. What is read, and what is never read

- DEV only: hourly bars of BTCUSDT with open times 2020-01-01 00:00 to 2022-06-30 23:00 UTC (21888 rows); funding
  settlements whose visible_from bar is at or before 2022-06-30 23:00; mark bars to the same hour (for the engine's
  liquidation flag only).
- Through the kernel's own loader only: omr.datasets.load_raw(dataset, "BTCUSDT", upto="dev_end", cache=False), which
  hashes each stored file against the manifest and slices it at the DEV ceiling; then the study's own cut
  (g10_panel.load_table, copied from studies/kp036/g9_panel.py) drops any row after 2022-06-30 23:00 BEFORE anything
  else touches the frame, and in strict mode (always, on real rows) raises if one arrived. Nothing is fetched; no
  network request of any kind. The stored bars before 2020-01-01 pass through the loader and are then dropped by the
  study's table (row 0 of the study is 2020-01-01 00:00).
- Fields used: open and close (positions, the engine, the made paths); funding rate and the settlement flag (the
  engine, the made paths); high, low and the mark bars only for the engine's liquidation flag; volume is carried in
  a piece's rows for a method of making data (B3) and read by no rule.
- Never read: anything dated after 2022-06-30 23:00; ledger/returns/, ledger/trials/; the human's recording (not
  opened); notes/gen010_method_gemini.md (the second assistant's method is blind to the researcher; the coordinator
  handles it). No study file names a ceiling other than "dev_end" (a test scans the source).

## 3. The data and the pieces (studies/kp038/g10_panel.py)

### 3.1 The table

- The DEV grid 2020-01-01 00:00 .. 2022-06-30 23:00, every hour once; the build refuses any other grid. Columns:
  open, high, low, close, volume, is_gap (the store's filled rows: open = high = low = close = the previous close,
  volume 0); fr = the rate settled at the row's open where a settlement became visible at that row, else 0, and
  is_fund = that flag (omr.datasets.align_to_grid, exactly as omr.datasets.assemble_frame builds the kernel's
  funding_rate); dn, up = omr.datasets.liquidation_ratios (mark low/open and high/open of the same bar, last-price
  fallback); hour of day; carried: gap a_t = ln(O_t / C_(t-1)) (row 0: 0; row 0 is a warm-up row and is never carried
  into a made path) and body b_t = ln(C_t / O_t).

### 3.2 The pieces (rule 2)

- Rows 0..191 (2020-01-01 00:00 .. 2020-01-08 23:00) only warm the indicators.
- Piece i (i = 1..20) = rows [192 + 1080 (i - 1), 192 + 1080 i): 45 whole UTC days starting at 00:00. Piece 1 =
  2020-01-09 00:00 .. 2020-02-22 23:00; piece 2 starts 2020-02-23 00:00; piece 20 ends 2022-06-26 23:00.
- Piece i is the learning piece for piece i + 1 (i = 1..19). Piece 1 is learned on only, piece 20 is scored only.
- The joined out-of-sample account: rows of pieces 2..20, 2020-02-23 00:00 .. 2022-06-26 23:00, 20520 rows, 855
  days; by year 2020 313 days, 2021 365 days, 2022 177 days.
- The last 96 DEV rows (2022-06-27 00:00 .. 2022-06-30 23:00) are not used: 20 x 45 days do not fill DEV.

### 3.3 Two decisions taken here

1. Row 0 is DEV's first hour (rule 1: DEV only; CONSTITUTION's DEV region); the 2019 bars of the store are not used
   as warm-up.
2. A piece's carried row t needs C_(t-1): for a piece's first row that is the close of the last row before the
   piece. It is the definition of the row's gap (earlier data, so causal), and it is the only value outside a piece
   that a made path of B1 or B2 depends on (T5c tests exactly this).

### 3.4 The counts (studies/kp038/g10_counts.py, studies/kp038/g10_counts_stage1.json)

Run in stages 1 and 1b (counts and times only; the counting code unchanged in 1b): see section 14.

## 4. The rule family (studies/kp038/g10_rules.py; rule 3)

On a path of hourly rows with x_t = ln C_t (rows numbered from the path's row 0):

- W = max(L, 24).
- m_t = x_t - x_(t-L).
- s_t = (the population standard deviation of the hourly log returns x_u - x_(u-1) over u = t-W+1 .. t) x sqrt(L),
  computed as s_t = sqrt(max(0, Q_t / W - (S_t / W)^2)) x sqrt(L) with S_t = x_t - x_(t-W) and Q_t = c_t - c_(t-W),
  c_t = the running sum of squared hourly log returns from the path's row 0 (c_0 = 0). (Equal to the two-pass formula
  within 1.5e-13 on made-up rows, T0d; the running sum makes the value at row t depend only on rows up to t.)
- z_t = m_t / s_t, and z_t = 0 where s_t = 0.
- g_t = d x clip(z_t / k, -1, 1) if |z_t| >= theta, else 0.
- p_t = a g_t + (1 - a) p_(t-1), a = 2 / (e + 1); for e = 1, p_t = g_t.
- Warm: z is defined from row W on; p_t = 0 for t < W, so the smoothing starts from 0 at row W.
- Bounds: L integer 2..168; d in {+1, -1}; theta in [0, 2]; k in [0.5, 3]; e integer 1..24.
- p_t is decided at the close of row t from rows up to and including t, and is the target held from the open of row
  t + 1 (the kernel's convention: the target at row j is the weight decided at row j - 1).
- Rounding wherever "round" is written: floor(v + 0.5) (as the kernel's jitter rounds integers).

## 5. The loop (studies/kp038/g10_rules.py loop, studies/kp038/g10_eval.py run_arm; rule 4)

- Random numbers: numpy.random.default_rng([20261206, purpose, piece, round]), i.e.
  Generator(PCG64(SeedSequence([20261206, purpose, piece, round]))). Purposes: 1 starting draws (round 0);
  2 parent choice and mutation (round = the scoring after which the children are made, 1..7); 3, 4, 5 the made
  paths of B1, B2, B3 (round 0, drawn once per piece and reused in all 8 scorings); 9 the truncation test's random
  rows (piece 0, round 0). No seed depends on the arm: every arm sees the same starting draws and the same mutation
  noise; arms differ only through which parents were kept.
- Starting draws of piece i (purpose 1), 32 rules drawn field by field, in this order, each as a vector of 32:
  L = round(exp(U(ln 2, ln 168))); d = +1 if U(0, 1) < 0.5 else -1; theta = U(0, 2); k = U(0.5, 3);
  e = round(exp(U(ln 1, ln 24))) (L and e clipped to their bounds, which rounding never leaves).
- Piece 1 starts from its 32 starting draws. Piece i + 1 starts from the arm's own best 8 at the 8th scoring of
  piece i, followed by the FIRST 24 of piece i + 1's starting draws.
- Each scoring: the fitness of every rule of the population on the learning set; order by fitness, ties by the
  lower index (a stable sort of minus the fitness); keep the best 8. After scorings 1..7: 24 children, from the draws
  of purpose 2 (in this order, each a vector of 24): parent U{0..7}; N(0,1) for L; U(0,1) for the flip of d; N(0,1)
  for theta; N(0,1) for k; N(0,1) for e; child: L <- round(L exp(0.3 N)) clipped to 2..168; d flipped when the
  uniform is below 0.1; theta <- clip(theta + 0.2 N, 0, 2); k <- clip(k exp(0.2 N), 0.5, 3); e <- round(e exp(0.3 N))
  clipped to 1..24. The next population is the 8 kept (in their order) followed by the 24 children. The kept 8 keep
  the fitness of their scoring (the same rule on the same set gives the same number bit for bit; only the 24 children
  are scored again).
- 8 scorings; the PICK of the piece is the best rule at the 8th scoring (the first in the order); the best 8 at the
  8th scoring start the arm's next piece.
- FITNESS of a rule on a learning set: the mean over the paths of the set (each counting once) of the path's Sharpe
  after costs over its 1080 scored rows: the positions on the path's 1272 rows (warm on its own first 192 rows; on
  the real path these are the 192 real rows before the piece); the study's array engine (section 7.1) from the
  path's row 192, flat, equity 1 (so the entry is paid), the target at row j being p_(j-1), cost 7.5 bps per side,
  funding as the path carries it; the Sharpe of its 45 daily returns by the study's convention (section 7.3); a path
  on which the rule's net return has zero variance counts 0 (standard deviation under 1e-12, the kernel's rule).
  Arm A's set is the one real path; an arm B's set is the real path and its 20 made paths (21 paths).
- The learner of piece i receives the table CUT at the last row of piece i (g10_eval.learning_set refuses anything
  else), so no pick can depend on a later row (T4).

## 6. The made paths (studies/kp038/g10_make.py; rule 5)

- Input of a method: the piece's 1080 real rows and the 192 real rows before it (all columns of section 3.1). Output:
  20 made paths of 1272 rows (192 + 1080), each starting at 00:00 at a price level of 1.0, as arrays of shape
  (20, 1272): open, close, funding rate, settlement flag, hour of day. A made row with gap a and body b has open =
  C_prev exp(a) and close = open exp(b); C_prev of a path's first row is 1.0. Made paths carry no high or low; their
  liquidation ratios are 1 (the fitness does not read the liquidation flag).
- B1 (reshuffle): a path is 18 blocks of 72 rows (three whole UTC days), each starting at 00:00 of a day drawn
  uniformly from the piece's 45 days (purpose 3: integers U{0..44} of shape (20, 18)), the days of a block wrapping
  from the piece's last day to its first; 1296 rows cut to 1272 (53 days). A made row takes the gap, body, funding and
  hour of its source row.
- B2 (imitation), AS RULED (ruling 2, stage 1b: the formula of version 1, from the brief, had no mean reversion and
  was corrected before any reading). On the piece, r_t = a_t + b_t; mu = the mean of r; v_1 = the sample variance of
  r (ddof 1). In BOTH the piece's shocks and the made paths the variance follows
      v_t = 0.03 (r_(t-1) - mu)^2 + 0.94 v_(t-1) + 0.03 v_1      (v_1 first)
  (persistence 0.97, mean-reverting to the piece's variance). Shocks z_t = (r_t - mu) / sqrt(v_t); the pool is then
  centred, z <- z - mean(z), and scaled to unit mean square, z <- z / sqrt(mean(z^2)). A made path: v*_1 = v_1; each
  row draws z* uniformly with replacement from the 1080 shocks (purpose 4: integers U{0..1079} of shape (20, 1272));
  r*_t = mu + sqrt(v*_t) z*_t; v*_(t+1) = 0.03 (r*_t - mu)^2 + 0.94 v*_t + 0.03 v_1; the made row has gap 0 and body
  r*_t; at each hour of day at which the piece has at least one funding row, its funding is the mean rate of the
  piece's funding rows at that hour (the mean per settlement), elsewhere none. A made path whose price leaves the
  floating-point range is still refused by name (g10_make.MadePathOverflow, kept by ruling 2 as a guard); the arm's
  evaluation is then a FAULT (logged, counted, no reading; the outcome UNRESOLVED_FAULT unless an arm passes).
- B3: g10_make.make_paths_b3(piece_rows, pre_rows, n_paths, rng), same input and output; it raises "not filed"
  until the coordinator supplies a method read from the second assistant's file. While it raises, the runner logs
  arm B3 as "not_filed" (not an evaluation, not a fault).

## 7. The scoring (studies/kp038/g10_engine.py, studies/kp038/g10_eval.py; rule 7)

### 7.1 The array engine

- g10_engine: the kernel's core engine (omr/engine.py _core_impl, the engine of unit core) written again for one
  name with the same order of floating-point operations: at every row j, mark to the open (h <- h O_j / O_(j-1), not
  at the first row), funding (equity -= h x rate_j), pre-trade equity, a rebalance to the target when
  |target - h / equity| > 0.01 (cost = |target x equity - h| x 0.00075), the liquidation flag (worst intrabar equity
  at most 2.5% of the gross); flat start with equity 1; equity at or below 0 ends the run. Numba-compiled, no cache
  on disk. The band makes holdings path dependent, so the engine is a compiled loop over arrays, not a closed-form
  vector formula.

### 7.2 The joined out-of-sample account (rules 6, 7)

- Positions of a pick on piece j (j = 2..20): computed on the window of real rows [s_j - 192, e_j - 1) (the 192 real
  rows before piece j warm the indicators), placed on the decision rows s_j - 1 .. e_j - 2 (local rows 191..1270).
  The first target of piece j is decided at the close of the last row of piece j - 1 by the new pick.
- One account over the rows of pieces 2..20 (20520 rows): THE KERNEL'S CORE ENGINE, omr.engine.run, cost 7.5 bps
  per side (omr.constants.COST_RATE), band 0.01, funding as stored, liquidation ratios as in section 3.1, the target
  at row j being P[j - 1]; it starts flat with equity 1 at 2020-02-23 00:00 (the first entry is paid); at a piece
  boundary the position goes from the old pick's last target to the new pick's first and that change pays costs.
  Before costs: the same at cost 0.
- THE ENGINE SELF-CHECK IS ENFORCED (ruling 7): the study's array engine is run beside the kernel's on the same
  targets; a largest per-row difference of net returns other than 0.0, or rebalance events that differ, makes the
  evaluation VOID (status "void", the cause in the row, no reading kept; g10_eval.engine_check_void).
- Yardstick C: on piece j, the plain average of the positions of the 32 starting draws of piece j - 1 (no loop),
  summed rule by rule in their order and divided by 32. Yardstick H: position +1 on every decision row. Both over the
  same 855 days, joined the same way.

### 7.3 The Sharpe

- The convention of studies/kp036/g9_eval.py: the engine's daily returns by omr.engine.daily_returns (the
  pre-trade equity sampled at the 00:00 opens; the first day starts at the run's first row with capital 1.0; the
  last day ends at the post-trade equity of the run's last row), then omr.stats.sharpe: mean / standard deviation
  (ddof 1) x sqrt(365), 0 when the standard deviation is under 1e-12 or fewer than 2 days. Over the joined account:
  855 daily returns. The parts of 2020, 2021 and 2022: omr.stats.per_year of the same daily returns (313, 365 and
  177 days). In the fitness: g10_engine.daily_sharpe, the same two functions for a run that starts at 00:00 and spans
  45 whole days (equal to them within 8.9e-16 on made-up runs, T0c).

### 7.4 What the log row of an evaluation holds

- For every arm and yardstick: the joined Sharpe after costs and before costs; the Sharpe of the parts of 2020, 2021
  and 2022 (and before costs); total return, maximum drawdown, PSR(0); the average position (the engine's net
  exposure after trading, averaged over the 20520 rows, as the kernel's "avg net"); the count of changes of direction
  (section 7.5); the turnover (sum of the engine's traded notional over equity), costs, rebalances, funding paid, the
  liquidation flag; the Sharpe of each of the 19 scored pieces (the account's 45 daily returns of that piece); the
  truncation test; the engine self-check.
- For an arm: the 19 picks (five numbers each), each pick's fitness on its learning set, the fitness of the best 8 of
  each piece, the sha256 of every starting and mutation draw it used (equal across arms), and its S0 to S3.
- For a B arm: its Sharpe minus arm A's, and the count of pieces on which the B pick did better than the A pick on
  the scored piece.

### 7.5 Changes of direction, average position

- Changes of direction (ruling 1): over the decision rows of the account, the sign of the position going from plus
  to minus or from minus to plus; positions with |p| <= 0.01 (the kernel's DIRECTION_TOL) count as zero and are
  skipped (question 1). THIS count binds S0; the count with exact zeros skipped and the kernel's own
  direction_changes stay in the log beside it.
- Average position: the engine's average net exposure over the account's rows (section 7.4).

### 7.6 The engine check (studies/kp038/g10_harness.py, studies/kp038/g10_harness_stage1.json)

- Five fixed rules spread over the bounds: (L, d, theta, k, e) = (2, +1, 0.0, 0.5, 1), (12, -1, 0.4, 1.0, 3),
  (48, +1, 1.0, 1.75, 8), (120, -1, 1.5, 2.5, 16), (168, +1, 2.0, 3.0, 24); positions on ALL real DEV rows (one
  window from 2020-01-01 00:00). The kernel's engine called as omr.pipeline.Market({BTCUSDT: the kernel's frame from
  omr.datasets.assemble_frame}, {BTCUSDT: omr.datasets.liquidation_ratios(klines, mark)}, grid, [BTCUSDT]).run(W, 1,
  n - 1), i.e. omr.engine.run at omr.constants.COST_RATE; the study's g10_engine.run1 on the study's table with the
  same targets. A sixth comparison feeds both the joined account's target series with the five rules cycled over
  pieces 2..20. Only differences and counts are printed and written: the largest per-row differences, whether the
  events and flags are identical, the rows compared and (ruling 11) the COUNT of rebalance events compared. Target:
  below 1e-9. Result: section 14.

## 8. The DEV cut, the truncation test and the synthetic tests

- The loader: section 2. Synthetic tests feed it a reader that returns rows after the cut: they are dropped and
  counted (non-strict) or refused (strict); 2022-06-30 23:00 kept, 2022-07-01 00:00 dropped; klines, funding, mark.
- The truncation test, run in stage 2 for EVERY evaluation before its reading is trusted (g10_eval.truncation_test):
  at every piece boundary of the account (rows s_j - 1 and s_j, j = 2..20: 38 rows) and at 200 random decision rows
  of the account (purpose 9, numpy.random.default_rng([20261206, 9, 0, 0]).choice(rows, 200, replace=False)), the
  table is cut at the row, ALL positions of the evaluation are rebuilt from what is left (picks fixed; for C the 32
  starting draws), and every position up to the cut must equal the full run's bit for bit. A failure makes the
  evaluation VOID (no reading, counted against the cap, reported, not mended). Picks cannot depend on later rows by
  construction (section 5, last item), which T4 tests.
- The synthetic tests (studies/kp038/g10_synthetic_tests.py, studies/kp038/g10_synthetic_stage1.json): made-up
  worlds generated from numpy (hourly BTC-like rows with gap rows, funding at 00:00, 08:00 and 16:00 UTC, mark bars
  with holes), served through the study's own loader; "noise" (no drift; log-volatility an AR(1) with persistence
  0.999 per hour and standard deviation 0.5; Student t(5) shocks), "planted" (the expected hourly return is
  0.12 x sigma x tanh(z), z the past 24 hours' move over sigma sqrt(24)) and, for T9, "flip" (the same planted
  momentum with its sign flipped every piece of the study's grid). T0 support checks; T1 to T9:
  - T1: on the planted world arm A's joined Sharpe after costs clears S2.
  - T2 (ruling 4; THIS BAND WAS SET AFTER SEEING RESULTS ON MADE-UP WORLDS ONLY): over 20 noise worlds every arm is
    scored on all 20 (a fault fails the test); before costs each arm's mean joined Sharpe within +/-0.5 and the mean
    of (B minus A) within +/-0.5 for B1 and B2; after costs each arm's mean at most +0.5 and S2 cleared in at most 2
    of 20. (Version 1's band, the mean after costs within +/-0.5, failed for A and B1 by cost drag; section 14.)
  - T3: planted leaks caught by the truncation test; every honest builder passes.
  - T4: changing every row after piece i leaves the picks 1..i and the learning set of piece i unchanged.
  - T5: B1 rows are rows of their piece; B2 as ruled follows its recursions exactly; B2 bands (set after a scratch
    probe on other made-up pieces, seeds 601..610, where the corrected B2 read 0.57..1.69 on noise pieces, 0.42..3.25
    on crash pieces and a pooled drift of at most 0.61): EVERY path's var(r*) / var(r) within [1/4, 4] and the pooled
    mean of the 20 paths within 1.0 of the piece's standard errors (sd(r) / sqrt(1080)) of mu, on 4 made-up noise
    pieces and the same 4 pieces made into crash pieces (12 consecutive hours replaced by gap 0 and body
    8 x sd(r) x N(0,1) - 3 x sd(r), at piece-local rows 100, 500, 700, 1000); no made path uses a row outside its
    piece; B3 not filed.
  - T6: determinism (two runs, identical logs time fields aside), common random numbers, and (ruling 9) the picks of
    B1 and of B2 each differ from A's on at least one of 19 pieces on a noise world.
  - T7: the screen's functions (S4 after and before costs), the engine self-check's void, the order, the summary
    (UNRESOLVED_FAULT included) on hand-made readings.
  - T8: the gate's refusals, including (ruling 10) a wrong kernel_combined line, a decoy line
    "old_g10_eval.py <sha256>" and a section 12 of "TBD" (or 199 non-space characters; 200 pass).
  - T9 (ruling 8, the walk-forward's alignment): on the flip world, arm A's correct walk-forward reads at most -1.0
    after costs AND the same picks traded on their OWN learning piece (the planted leak; pieces 1..19, 855 days)
    read at least 1.549.
  Results: section 14.

## 9. The screen (rule 8; generations/gen006/PLAN.md lines 70 to 83, scaled to 855 days)

Functions in g10_eval (every number at three decimals, as printed):

- S0: at least 20 changes of direction (section 7.5; ruling 1).
- S1: |average position| <= 0.200.
- S2: the joined Sharpe after costs >= 1.5 x sqrt(912 / 855) = 1.549.
- S3: the Sharpe of the parts of 2020, 2021 and 2022 each > 0.000; a missing part fails.
- The first bar = S0 to S3. Computed for every arm's default; the yardsticks are not screened.
- S4 (only for an arm through the first bar; ruling 3), BOTH must hold: (a) the arm's Sharpe after costs minus C's
  Sharpe after costs >= 1.000 (the rule as written), and (b) the arm's Sharpe before costs minus C's Sharpe before
  costs >= 1.000. C's readings come from the log; a C row that is not "ok" fails S4. Never looser than the rule as
  written.
- S5: the same picks' positions traded 720 rows late (0 on the account's first 720 decision rows; ruling 5) keep a
  Sharpe below 0.5 x the arm's Sharpe.
- S6: every pick's L and e times 0.8 (rounded half up, clipped to their bounds), and again times 1.2, d, theta and k
  unchanged: both joined Sharpes > 0.000.
- S7: the coordinator's reading. Per arm the items are applied in the order S4, S5, S6 (0.8 corner, then 1.2
  corner), stopping at the first failed item (each is necessary, so a later one could not change the verdict).
- Outcome (rule 9; ruling 6), computed by the runner's summary: PASS if an arm clears S0 to S6; otherwise
  UNRESOLVED_FAULT if the default row of any arm that was due is not "ok" (a fault or a void; B3's "not_filed" is
  not a fault), never CLOSED_AT_FIRST_BAR; otherwise, once the order is complete, CLOSED_AT_FIRST_BAR if no arm
  clears S0 to S3 and CLOSED_NO_ARM_THROUGH_S0_S6 if an arm cleared the first bar but none cleared S0 to S6;
  otherwise INCOMPLETE. "Made data helps" is listed for a B arm that clears the first bar where A does not, or whose
  Sharpe is 1.000 or more above A's.

## 10. The evaluation budget and the order (g10_run.py enforces both; ruling 12: unchanged)

- At most 14 evaluations in the run log: an arm, a yardstick, a late copy and a corner each count one; a VOID or a
  FAULT counts; a "not_filed" row of B3 does not. The 15th is refused.
- Order, each once: C, H, A, B1, B2, B3. Then, for each arm in the order A, B1, B2, B3 whose default clears S0 to
  S3 and S4: its late copy, its 0.8 corner, its 1.2 corner, stopping at its first failed item. With B3 not filed the
  largest possible count is 5 + 3 x 3 = 14. If a method is filed before the freeze, the coordinator rules on the
  follow-up order then.
- Nothing is re-run; no formula, seed or item changes after the first reading. The late copies and corners read the
  arm's picks from its logged row.

## 11. Stage 2: what it runs, what it writes; the gated files; what is not tested

- From the project root, after the freeze:
      .venv\Scripts\python.exe -I studies\kp038\g10_run.py --plan-sha256 <sha256 of this file> --next
        (one evaluation at a time, in the order of section 10; or --all for the whole order, then the summary)
      .venv\Scripts\python.exe -I studies\kp038\g10_run.py --plan-sha256 <...> --summary
- THE GATE (ruling 10). Before it reads any row, every call refuses unless:
  - the sha256 of this file equals --plan-sha256;
  - section 12 holds at least 200 non-space characters (its placeholder line, if any, not counted);
  - this file holds a line "kernel_combined <64 hex>" equal to the kernel lock's combined hash now (read by the call
    the run log records it with: the "combined" field of kernel.lock; omr.kernel_lock.kernel_hash(), which computes it
    from the kernel's files, gave the same value at stage 1b);
  - the sha256 of each GATED FILE stands on a line of its own, exactly "<file> <sha256>", optionally after "- "
    (blanks around the line are ignored, so an indented line counts; a longer line that merely contains it, such as
    "old_g10_eval.py <sha256>", does not);
  - the run log's chain verifies (every row holds the sha256 of the previous row's line, the first row the plan's
    sha256).
  It refuses the 15th evaluation and anything out of order or already logged.
- THE GATED FILES (by name; the coordinator adds their hashes and the kernel line at the freeze):
  g10_panel.py, g10_rules.py, g10_make.py, g10_engine.py, g10_eval.py, g10_run.py (all in studies/kp038).
- Writes: studies/kp038/g10_run_log.jsonl (one chained row per evaluation, written and fsynced before anything is
  printed; the plan's sha256, every study file's sha256, the kernel lock's combined hash, versions, memory, time)
  and studies/kp038/g10_summary.json. Nothing under ledger/, data/ or any kernel path. It never prints a row of data.
- The test switch (stages 1 and 1b only): --test-world KIND:SEED --test-dir DIR replaces the data source by a made-up
  world and reads DIR/PLAN.md, writes DIR/g10_run_log.jsonl and DIR/g10_summary.json; DIR must lie under
  _build/kp038. Without the switch the paths are the fixed ones above.
- Memory floor: 600,000 KB physical and 600,000 KB commit available (one market; the light floor of the earlier
  studies), else nothing runs.
- Not tested: any market but BTCUSDT; any other family, loop, cost or horizon; the human's recording; VAL in any
  form; spreads or depth (the cost is the kernel's 7.5 bps per side).

## 12. The coordinator's rulings

## 13. Questions to the coordinator, with the rulings

1. Changes of direction ("zeros skipped"; the smoothed position is almost never exactly 0). RULED (ruling 1):
   |p| <= 0.01 counts as zero and that count binds S0; the exact-zero and the kernel's counts stay in the log.
2. B2's variance recursion had no mean reversion (overflow on 1 of 380 made-up pieces, worst path 1.9e7 times the
   piece's variance). RULED (ruling 2): v = 0.03 (r - mu)^2 + 0.94 v + 0.03 v_1 in both the shocks and the paths, the
   pool of shocks centred and scaled to unit mean square; the overflow guard kept; T5 bands on noise and crash pieces.
3. Yardstick C is dominated by costs, so S4 as written adds little. RULED (ruling 3): S4 needs BOTH the margin after
   costs and the margin before costs at 1.000 or more.
4. T2's band after costs failed by cost drag. RULED (ruling 4): before costs mean within +/-0.5 per arm and for
   (B minus A); after costs mean at most +0.5 and S2 in at most 2 of 20; all 20 worlds scored; set after made-up
   results.
5. The late copy's first 720 rows. RULED (ruling 5): flat, accepted as written.
6. Ruling 6: a fault or void in the default of any due arm gives the outcome UNRESOLVED_FAULT, never a close; B3's
   not_filed is not a fault.
7. Ruling 7: the engine self-check is enforced; a non-zero difference or different events make the evaluation VOID.
8. Ruling 8: synthetic test T9, the walk-forward's alignment on a world whose planted momentum flips every piece.
9. Ruling 9: T6 also needs the picks of B1 and of B2 each to differ from A's on at least one piece of a noise world.
10. Ruling 10: the gate checks a "kernel_combined" line, anchors the file lines, and needs 200 non-space characters
    in section 12; T8 extended to the three.
11. Ruling 11: the engine check records the count of rebalance events compared.
12. Ruling 12: the budget and the order stay as in section 10.
13. Ruling 13: the typo in section 7.5 of version 1 ("question 4" for question 1) is fixed.

## 14. What stages 1 and 1b ran (record)

### 14.1 Changes from version 1 (stage 1b; nothing else changed)

- g10_make.py: B2 as ruled (b2_model, make_paths_b2; constants G_ALPHA, G_BETA, G_OMEGA); docstring. (Ruling 2.)
- g10_eval.py: s4 reads both margins (ruling 3); engine_check_void and its use in evaluate, which makes an
  evaluation VOID with its cause (ruling 7); a void from the truncation test now also names its cause; docstring.
- g10_run.py: the gate (plan_gate, plan_has_line, nonspace_chars, kernel_combined, SECTION12_MIN = 200; ruling 10);
  the summary's outcome UNRESOLVED_FAULT and its list of arms with a fault or void (ruling 6); the run log takes the
  kernel hash from the same kernel_combined call; docstring. Its use of s4 is unchanged (it passes the whole logged
  readings, which hold both Sharpes).
- g10_harness.py: the count of rebalance events compared, per comparison and in total; a "stage" field (ruling 11).
- g10_counts.py: a "stage" field only (the counting code unchanged).
- g10_synthetic_tests.py: T2's reading (ruling 4); T5's B2 checks with crash pieces and the stated bands (ruling 2);
  T6's picks condition and its common random numbers over all 19 pieces (ruling 9); T7's S4, engine-void and
  UNRESOLVED_FAULT cases (rulings 3, 6, 7); T8's three gate checks and test plans that hold a kernel line and 200
  characters of rulings (ruling 10); T9 (ruling 8); a "stage" field.
- This plan: version 2; sections 1, 6, 7.2, 7.5, 7.6, 8, 9, 10, 11, 13 and 14 as the rulings say; section 12 empty.
- Not changed: g10_panel.py, g10_rules.py, g10_engine.py, README.md.

### 14.2 What was run

- Written in stage 1b: the files of 14.1 and the three result files (rewritten, names kept, each with a "stage"
  field); working files only under _build/kp038 (the runner's test directories and scratch probes on made-up pieces).
  No git command that writes; no network request.
- RUN ON REAL DEV ROWS, the complete list for stages 1 and 1b (nothing else touched a stored row):
      .venv\Scripts\python.exe -I studies\kp038\g10_counts.py      (counts and times only; stage 1 twice, stage 1b once)
      .venv\Scripts\python.exe -I studies\kp038\g10_harness.py     (differences and counts only; stage 1 twice,
                                                                    stage 1b once)
  g10_run.py was NOT run on real rows. The synthetic tests call its entry point once with this plan's sha256 (T8):
  it refuses at the gate (section 12 empty) before any row is read, with the data source disabled in that test so
  that even a broken gate could not read a stored row.
- No score of any rule on real rows (no Sharpe, return, pick or fitness, for any arm or yardstick) was computed for
  viewing, printed, saved or reported. The harness computes the five rules' positions and both engines' runs on the
  real rows only to subtract them and to count the events compared.

### 14.3 The counts (g10_counts_stage1.json; unchanged in stage 1b)

- BTCUSDT klines: 24631 stored rows up to DEV end (the first 2019-09-08 17:00); on DEV 21888 rows, 2020-01-01 00:00
  to 2022-06-30 23:00, expected 21888; repeated hours 0; missing hours 0; gap rows 0; rows after DEV end 0. Rows
  dropped at the study's cut: klines 0, funding 0, mark 0.
- Funding: 3074 settlements stored up to DEV end, 2736 visible on DEV rows, all at 00:00, 08:00 and 16:00 (912
  each), all with an interval of 8 hours, none more than 60 s off the hour. Every piece holds 135 funding rows; the
  warm-up 24.
- Mark bars: no DEV row without one.
- Pieces: as section 3.2; the account 20520 rows, 855 days (2020 313, 2021 365, 2022 177); unused tail 96 rows.

### 14.4 The engine check (g10_harness_stage1.json, stage 1b)

- PASS. The kernel's Market inputs and the study's table are identical (open, funding, dn, up: largest difference
  0.0; grid equal). Five rules over 21887 rows each and the joined account's series over 20520 rows: 129955 rows and
  62734 rebalance events compared (by comparison 17205, 18505, 11193, 4445, 1478 and 9908); largest absolute
  difference of the per-row net returns 0.0, of the pre-trade returns 0.0; rebalance events identical; liquidation
  flags identical.

### 14.5 The synthetic tests (g10_synthetic_stage1.json, stage 1b; made-up worlds only)

- 63 of 63 checks pass (stage 1: 54 of 57, the three failures being version 1's T2 band).
- T1: on the planted world arm A's joined Sharpe is 4.350 after costs (5.058 before), floor 1.549; the generating
  rule reads 5.937.
- T2 (20 noise worlds, all scored for every arm; ruling 4's band):

  | arm | mean before costs | mean after costs | range after costs | S2 cleared |
  |---|---|---|---|---|
  | A | -0.039 | -0.697 | -1.86 .. +0.76 | 0 of 20 |
  | B1 | +0.112 | -0.691 | -1.49 .. +0.22 | 0 of 20 |
  | B2 | +0.036 | -0.220 | -1.49 .. +0.82 | 0 of 20 |

  Mean of (B minus A) before costs: B1 +0.151, B2 +0.075. B2 as ruled had no fault (version 1's B2 faulted in one
  world). Yardstick C on the same worlds (informational): after costs -3.59 to -1.48 (median -2.24), before costs
  -0.88 to +0.98 (median +0.22).
- T3: every honest builder passes 238 cuts; a one-row look-ahead differs at 51 of 238 cuts, a whole-window scale at
  213. (Found in stage 1: C's first version averaged with numpy's mean along an axis, whose order of additions
  changes with the array's shape; the truncation test caught it and C sums rule by rule.)
- T5, B2 as ruled: no overflow; every path's variance ratio within [1/4, 4]: noise pieces 0.67 .. 1.46 (median 0.99),
  crash pieces 0.60 .. 2.86 (median 0.96); pooled drift between -0.27 and +0.38 piece standard errors (band 1.0).
- T6: identical logs and summaries over two runs; common random numbers on all 19 pieces; the picks of B1 and of B2
  each differ from A's on 19 of 19 pieces of noise world 402.
- T9: on the flip world arm A's walk-forward reads -5.095 after costs (-4.173 before); the same picks traded on their
  own learning pieces read +5.928 after costs (+6.540 before; 855 days); 18 of 19 picks carry the sign of their own
  piece.
- T4, T7, T8: all pass (see the file).
- Timing: a full run of the runner on a made-up world (C, H, A, B1, B2 with their truncation tests, B3 not filed,
  the summary) takes about 8 s in a warm process and 15 to 17 s in a fresh process (numba compiles once). The whole
  test file takes about 2 minutes 20 s.
