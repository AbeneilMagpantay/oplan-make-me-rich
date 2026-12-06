# Generation 10 - PLAN version 1 (round 1: the premise study of the human's idea that 45 days of BTC are enough because more data can be made from them, KP-038), stage 1, written 2026-12-06 before any reading

Version 1, written before any reading: no score of any rule on real rows has been computed for viewing, printed,
saved or reported. The only things run on real DEV rows in stage 1 are counts (section 3.4) and the engine check,
which prints differences only (section 7.6).

## 1. Purpose and order

- What: a premise study on DEV only of a METHOD. BTCUSDT perpetual hourly rows of DEV are cut into 20 consecutive
  pieces of 45 days; on each of pieces 1 to 19 a fixed loop (section 5) picks a rule of one family (section 4),
  learning on the real piece alone (arm A) or on the real piece and 20 paths made from it (arms B1, B2, and B3 if a
  method is filed, section 6); each pick is scored after costs on the real 45 days that follow; the 19 scored pieces
  joined give 855 out-of-sample days per arm, which are screened (section 9). Outside the sandbox and the ledger:
  the kernel's loader, frame functions, core engine and statistics are called from outside (section 7).
- By whose decision: the human's word "continue" (2026-12-06, about 18:20), read by the coordinator as the go-ahead
  for the one test defined for him; KERNEL_PROPOSALS.md, entry KP-038, whose rules 1 to 10 bind this plan word for
  word. This plan gives the exact formulas inside those rules and the coordinator's decisions on them; it changes
  none of them. Generation 10, round 1. This is STAGE 1 (plan, code, the count script, the engine check, tests on
  made-up data). STAGE 2 (the readings, once, in the order C, H, A, B1, B2, B3) is ordered by the coordinator after
  section 12 is written and the plan and the code are frozen with their hashes.
- What a pass would mean (rule 9): arm A or an arm B clears S0 to S6. "Made data helps" is said only if a B arm
  clears the first bar where A does not, or beats A by 1.000 on the same days. On a pass, applying the passing arm's
  method to his recording is put to him first, with its price. It would NOT be a rule to trade, a counted trial or
  evidence about VAL.
- What a fail would mean: if no arm clears the first bar (S0 to S3), the idea is CLOSED at the first bar and nothing
  follows.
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

Run in stage 1 (counts and times only): see section 14.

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
- B2 (imitation): on the piece, r_t = a_t + b_t; mu = the mean of r; v_1 = the sample variance of r (ddof 1);
  v_t = 0.97 v_(t-1) + 0.03 (r_(t-1) - mu)^2 for t = 2..1080; shocks z_t = (r_t - mu) / sqrt(v_t). A made path:
  v*_1 = v_1; each row draws z* uniformly with replacement from the 1080 shocks (purpose 4: integers U{0..1079} of
  shape (20, 1272)); r*_t = mu + sqrt(v*_t) z*_t; v*_(t+1) = 0.97 v*_t + 0.03 (r*_t - mu)^2; the made row has gap 0
  and body r*_t; at each hour of day at which the piece has at least one funding row, its funding is the mean rate
  of the piece's funding rows at that hour (the mean per settlement), elsewhere none.
  A made path whose price leaves the floating-point range is refused by name (g10_make.MadePathOverflow); the arm's
  evaluation is then a FAULT (logged, counted, no reading). The recursion is kept as written; question 2 (section 13).
- B3: g10_make.make_paths_b3(piece_rows, pre_rows, n_paths, rng), same input and output; it raises "not filed"
  until the coordinator supplies a method read from the second assistant's file. While it raises, the runner logs
  arm B3 as "not_filed" (not an evaluation).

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
  Before costs: the same at cost 0. The study's array engine is run beside it on the same targets and the largest
  per-row difference of net returns is logged with every evaluation (a self-check; it must be 0).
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
  (section 9); the turnover (sum of the engine's traded notional over equity), costs, rebalances, funding paid, the
  liquidation flag; the Sharpe of each of the 19 scored pieces (the account's 45 daily returns of that piece); the
  truncation test; the engine self-check.
- For an arm: the 19 picks (five numbers each), each pick's fitness on its learning set, the fitness of the best 8 of
  each piece, the sha256 of every starting and mutation draw it used (equal across arms), and its S0 to S3.
- For a B arm: its Sharpe minus arm A's, and the count of pieces on which the B pick did better than the A pick on
  the scored piece.

### 7.5 Changes of direction, average position

- Changes of direction: over the decision rows of the account, the sign of the position going from plus to minus
  or from minus to plus; positions with |p| <= 0.01 (the kernel's DIRECTION_TOL) count as zero and are skipped
  (question 4). The count with exact zeros skipped and the kernel's own direction_changes are logged beside it.
- Average position: the engine's average net exposure over the account's rows (section 7.4).

### 7.6 The engine check (studies/kp038/g10_harness.py, studies/kp038/g10_harness_stage1.json)

- Five fixed rules spread over the bounds: (L, d, theta, k, e) = (2, +1, 0.0, 0.5, 1), (12, -1, 0.4, 1.0, 3),
  (48, +1, 1.0, 1.75, 8), (120, -1, 1.5, 2.5, 16), (168, +1, 2.0, 3.0, 24); positions on ALL real DEV rows (one
  window from 2020-01-01 00:00). The kernel's engine called as omr.pipeline.Market({BTCUSDT: the kernel's frame from
  omr.datasets.assemble_frame}, {BTCUSDT: omr.datasets.liquidation_ratios(klines, mark)}, grid, [BTCUSDT]).run(W, 1,
  n - 1), i.e. omr.engine.run at omr.constants.COST_RATE; the study's g10_engine.run1 on the study's table with the
  same targets. A sixth comparison feeds both the joined account's target series with the five rules cycled over
  pieces 2..20. Only differences are printed and written. Target: below 1e-9. Result: section 14.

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
  0.999 per hour and standard deviation 0.5; Student t(5) shocks) and "planted" (the expected hourly return is
  0.12 x sigma x tanh(z), z the past 24 hours' move over sigma sqrt(24)). T0 support checks; T1 to T8 as the brief
  orders them. The bands written into the tests before they were run: T2 per arm, mean within +/-0.5 over 20 worlds
  and S2 cleared in at most 2; T5 B2, the pooled mean within mu +/- 4 standard errors and the median over 20 paths of
  var(r*) / var(r) within [1/3, 3]. Results: section 14.

## 9. The screen (rule 8; generations/gen006/PLAN.md lines 70 to 83, scaled to 855 days)

Functions in g10_eval (every number at three decimals, as printed):

- S0: at least 20 changes of direction (section 7.5).
- S1: |average position| <= 0.200.
- S2: the joined Sharpe after costs >= 1.5 x sqrt(912 / 855) = 1.549.
- S3: the Sharpe of the parts of 2020, 2021 and 2022 each > 0.000; a missing part fails.
- The first bar = S0 to S3. Computed for every arm's default; the yardsticks are not screened.
- S4 (only for an arm through the first bar): the arm's Sharpe minus C's Sharpe >= 1.000 (C's reading from the log;
  a C row that is not "ok" fails S4).
- S5: the same picks' positions traded 720 rows late (0 on the account's first 720 decision rows) keep a Sharpe
  below 0.5 x the arm's Sharpe.
- S6: every pick's L and e times 0.8 (rounded half up, clipped to their bounds), and again times 1.2, d, theta and k
  unchanged: both joined Sharpes > 0.000.
- S7: the coordinator's reading. Per arm the items are applied in the order S4, S5, S6 (0.8 corner, then 1.2
  corner), stopping at the first failed item (each is necessary, so a later one could not change the verdict).
- Outcome (rule 9), computed by the runner's summary: PASS if an arm clears S0 to S6; CLOSED_AT_FIRST_BAR if the
  order is complete and no arm clears S0 to S3; CLOSED_NO_ARM_THROUGH_S0_S6 if an arm cleared the first bar but none
  cleared S0 to S6; "made data helps" listed for a B arm that clears the first bar where A does not, or whose Sharpe
  is 1.000 or more above A's.

## 10. The evaluation budget and the order (g10_run.py enforces both)

- At most 14 evaluations in the run log: an arm, a yardstick, a late copy and a corner each count one; a VOID or a
  FAULT counts; a "not_filed" row of B3 does not. The 15th is refused.
- Order, each once: C, H, A, B1, B2, B3. Then, for each arm in the order A, B1, B2, B3 whose default clears S0 to
  S3 and S4: its late copy, its 0.8 corner, its 1.2 corner, stopping at its first failed item. With B3 not filed the
  largest possible count is 5 + 3 x 3 = 14; with B3 filed and all four arms through S4 the order would need 18, and
  the runner refuses at the 15th (the coordinator rules).
- Nothing is re-run; no formula, seed or item changes after the first reading. The late copies and corners read the
  arm's picks from its logged row.

## 11. Stage 2: what it runs, what it writes; the gated files; what is not tested

- From the project root, after the freeze:
      .venv\Scripts\python.exe -I studies\kp038\g10_run.py --plan-sha256 <sha256 of this file> --next
        (one evaluation at a time, in the order of section 10; or --all for the whole order, then the summary)
      .venv\Scripts\python.exe -I studies\kp038\g10_run.py --plan-sha256 <...> --summary
- Before it reads any row, every call refuses unless: the sha256 of this file equals --plan-sha256; section 12 is
  not empty; the sha256 of each GATED FILE appears in this file's text as "<file> <sha256>" (the coordinator adds
  them at the freeze); the run log's chain verifies (every row holds the sha256 of the previous row's line, the first
  row the plan's sha256). It refuses the 15th evaluation and anything out of order or already logged.
- THE GATED FILES (by name; the hashes are added by the coordinator at the freeze):
  g10_panel.py, g10_rules.py, g10_make.py, g10_engine.py, g10_eval.py, g10_run.py (all in studies/kp038).
- Writes: studies/kp038/g10_run_log.jsonl (one chained row per evaluation, written and fsynced before anything is
  printed; the plan's sha256, every study file's sha256, the kernel lock's combined hash, versions, memory, time)
  and studies/kp038/g10_summary.json. Nothing under ledger/, data/ or any kernel path. It never prints a row of data.
- The test switch (stage 1 only): --test-world KIND:SEED --test-dir DIR replaces the data source by a made-up world
  and reads DIR/PLAN.md, writes DIR/g10_run_log.jsonl and DIR/g10_summary.json; DIR must lie under _build/kp038.
  Without the switch the paths are the fixed ones above.
- Memory floor: 600,000 KB physical and 600,000 KB commit available (one market; the light floor of the earlier
  studies), else nothing runs.
- Not tested: any market but BTCUSDT; any other family, loop, cost or horizon; the human's recording; VAL in any
  form; spreads or depth (the cost is the kernel's 7.5 bps per side).

## 12. The coordinator's rulings

## 13. Questions to the coordinator (each with a proposal)

1. CHANGES OF DIRECTION (section 7.5). The brief says "zeros skipped"; the smoothed position is almost never exactly
   0, so with exact zeros a drift from +1e-9 to -1e-9 would count. PROPOSED: |p| <= 0.01 (the kernel's
   DIRECTION_TOL) counts as zero; both counts are logged.
2. B2's VARIANCE RECURSION has no mean reversion (0.97 + 0.03 = 1): whenever the mean square of the piece's shocks
   differs from 1, a made path's variance drifts geometrically. On made-up worlds (fat-tailed noise, 380 pieces) the
   worst path's variance reached 1.9e7 times the piece's and one piece in 380 overflowed the floating-point range,
   which makes the arm a FAULT as the code stands. Kept as written. PROPOSED, for the coordinator to rule before the
   freeze: v_(t+1) = 0.03 (r_t - mu)^2 + 0.94 v_t + 0.03 v_1 (the same persistence 0.97, mean-reverting to the
   piece's variance) in both the piece's shocks and the made paths. On the same made-up pieces: no overflow, worst
   path ratio 10.7, median 1.13.
3. YARDSTICK C pays the band's frequent small rebalances: the average of 32 smoothed positions moves a little every
   hour and crosses the 0.01 band often, so its Sharpe after costs is dominated by costs (20 made-up noise worlds:
   -3.59 to -1.48 after costs, median -2.24; -0.88 to +0.98 before costs, median +0.22). Then S4 (1.000 above C) is
   implied by S2 whenever C is below 0.549 and adds nothing. Kept as written.
   PROPOSED: S4 reads C's Sharpe before costs (the loop against random rules on direction alone; never looser than
   the rule as written, since C before costs is above C after costs).
4. T2's BAND after costs (section 8): on made-up noise the picks of an arm that trades more lose their costs, so its
   mean after costs can sit below -0.5 without anything having been invented. The test is kept as written and its
   result reported (section 14). PROPOSED for the reading of T2: the band +/-0.5 on the Sharpe BEFORE costs, and
   after costs the one-sided rule (mean at most +0.5, S2 cleared in at most 2 of 20).
5. THE LATE COPY'S FIRST 720 ROWS (S5): there is no earlier position of the account to lag, so they are flat.
   PROPOSED as written.

## 14. What stage 1 ran (record)

- Written: this plan (version 1); studies/kp038/ g10_panel.py, g10_rules.py, g10_make.py, g10_engine.py,
  g10_eval.py, g10_run.py, g10_counts.py, g10_harness.py, g10_synthetic_tests.py, README.md; the outputs
  g10_counts_stage1.json, g10_harness_stage1.json, g10_synthetic_stage1.json. Working files only under _build/kp038
  (the runner's test directories and three scratch probes on made-up worlds). Nothing else in the project was
  written; no git command that writes; no network request.
- RUN ON REAL DEV ROWS, the complete list (nothing else touched a stored row):
      .venv\Scripts\python.exe -I studies\kp038\g10_counts.py      (counts and times only)
      .venv\Scripts\python.exe -I studies\kp038\g10_harness.py     (differences only)
  g10_run.py was NOT run on real rows. The synthetic tests call its entry point once with this plan's sha256 (T8):
  it refuses at the gate (section 12 empty) before any row is read, with the data source disabled in that test so
  that even a broken gate could not read a stored row.
- No score of any rule on real rows (no Sharpe, return, pick or fitness, for any arm or yardstick) was computed for
  viewing, printed, saved or reported. The harness computes the five rules' positions and both engines' runs on the
  real rows only to subtract them; it prints and writes the differences.

### 14.1 The counts (g10_counts_stage1.json)

- BTCUSDT klines: 24631 stored rows up to DEV end (the first 2019-09-08 17:00); on DEV 21888 rows, 2020-01-01 00:00
  to 2022-06-30 23:00, expected 21888; repeated hours 0; missing hours 0; gap rows 0; rows after DEV end 0. Rows
  dropped at the study's cut: klines 0, funding 0, mark 0.
- Funding: 3074 settlements stored up to DEV end, 2736 visible on DEV rows, all at 00:00, 08:00 and 16:00 (912
  each), all with an interval of 8 hours, none more than 60 s off the hour. Every piece holds 135 funding rows; the
  warm-up 24.
- Mark bars: no DEV row without one.
- Pieces: as section 3.2 (piece 1 2020-01-09 .. 2020-02-22, piece 20 2022-05-13 .. 2022-06-26); the account 20520
  rows, 855 days (2020 313, 2021 365, 2022 177); unused tail 96 rows (2022-06-27 .. 2022-06-30).

### 14.2 The engine check (g10_harness_stage1.json)

- PASS. The kernel's Market inputs and the study's table are identical (open, funding, dn, up: largest difference
  0.0; grid equal). For each of the five rules over 21887 rows, and for the joined account's series over 20520
  rows (129955 rows in all): largest absolute difference of the per-row net returns 0.0, of the pre-trade returns
  0.0; rebalance events identical; liquidation flags identical. The study's engine reproduces the kernel's bit for
  bit. 2.4 s.

### 14.3 The synthetic tests (g10_synthetic_stage1.json; made-up worlds only)

- 54 of 57 checks pass. The three that fail are T2's band after costs, reported and not mended (question 4):
  over 20 made-up noise worlds the joined Sharpe AFTER costs averages -0.697 (A), -0.691 (B1) and -0.107 (B2, 19 of
  20 worlds: one world is a fault because a B2 made path overflowed, question 2); BEFORE costs -0.039, +0.112 and
  +0.145. No arm clears S2 in any noise world (0 of 20, 0 of 20, 0 of 19); best single world +0.82.
- T1: on the planted world arm A's joined Sharpe is 4.350 after costs (5.058 before; 2020 5.72, 2021 4.39, 2022
  1.18; 17 of 19 picks with d = +1), the floor 1.549; the generating rule itself reads 5.937.
- T3: every honest builder passes 238 cuts (38 boundary rows + 200 random); a one-row look-ahead differs at 51 of
  238 cuts (5 of the 38 boundary cuts), a whole-window scale at 213 of 238 (26 of 38). Found while writing: the
  first version of C averaged with numpy's mean along an axis, whose order of additions changes with the array's
  shape; the truncation test caught it (14 cuts differed) and C now sums rule by rule.
- T4, T5, T6, T7, T8: all pass (see the file). T5's B2 band: the median path ratio lies in [1/3, 3] on 4 pieces, but
  45% of single paths lie outside it (from 0.10 to 633 times the piece's variance), which is question 2's drift.
- Timing: a full run of the runner on a made-up world (C, H, A, B1, B2 with their truncation tests, B3 not filed,
  the summary) takes 7.5 to 7.6 s in a warm process (two test runs) and 15.3 s in a fresh process (numba compiles
  once). The whole test file takes about 2 minutes 15 s.
