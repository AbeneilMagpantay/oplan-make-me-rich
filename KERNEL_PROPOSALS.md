# KERNEL PROPOSALS

Requests for kernel changes, for the human to decide. The research loop appends here; it never
edits the kernel. Format per entry: date, problem, evidence, proposed change, expected effect on pass
rates, status.

## 2026-11-18 (build session) KP-001 Liquidation check on mark price, not last-trade wicks

- Problem: the genesis liquidation check used last-trade bar high/low; the ETHUSDT perp printed a
  high of 323.00 against an open of 95.73 on 2020-03-13 02:00 UTC (mark high 119.47).
- Change made: `mark_klines` admitted; the liquidation check uses mark high/low relative to the mark
  open of the same bar, last-price fallback where a bar has no mark data; 2.5% rule kept.
- Status: CLOSED 2026-11-18 (approved by the coordinator; pre-genesis, zero trials evaluated).

## 2026-11-18 (build session) KP-002 Model the exchange-side protective stop

- Problem: CONSTITUTION section 11 requires a reduce-only protective stop on every live position;
  the v1 engine does not model it.
- Proposed change: kernel v2 engine option for a stop at a fixed distance, with fills at the stop
  level or the bar open if gapped through.
- Status: open (required before any live use).

## 2026-11-18 (build session) KP-003 Confirm the denominator of the null pass rate

- Problem: the threshold rule's denominator was ambiguous (counted pairs vs all pairs) while
  ~25-29% of null pairs failed activity in stage 2.
- Status: CLOSED 2026-11-19 by the FINAL PRE-GENESIS ORDER: the denominator is SUBMITTED pairs.
  Activity is now a free stage-1 filter (`activity_dev`), a pair is submitted only if one of its 20
  draws passes stage 1, and the rule is applied in code by the seal (CONSTITUTION section 8).

## 2026-11-18 (build session) KP-004 Mark-bar quality and maintenance tiers

- Problem: about 3,000 mark bars per symbol have fewer than 3,600 sampled seconds (partial
  sampling), and Binance applies tiered maintenance margins by position size; v1 uses a flat 2.5%
  and treats partial mark bars as complete.
- Proposed change: report partial bars as a separate class, and model the maintenance tier for the
  deploy-scale position size before any live use.
- Status: open (low priority at gross <= 1).

## 2026-11-18 (build session) KP-005 Calibrate G8

- Problem: synthetic worlds carry only the core symbols, so G8 is never exercised in calibration;
  null pass rates are upper bounds and G8's false-veto rate on real edges is unknown.
- Proposed change: extend null A/B worlds to the extended perps (same day blocks and coins) and
  report the G8 pass rate of the oracles.
- Status: open.

## 2026-11-18 (build session) KP-006 Position-encoded calendars

- Problem: a Python strategy could encode remembered history through bar positions (`len(bars)`,
  cumulative counters).
- Status: CLOSED 2026-11-19: no strategy code exists. The language has no index, position, bar
  count, date or cumulative quantity; every window is bounded (<= 5,000 bars, <= 400 days); a
  program's only time inputs are hour and weekday of the decision time. Property tests check
  identical signals under whole-week time shifts on 220 random programs. (Remembered history
  through the CHOICE of structure and parameters remains: KP-010.)

## 2026-11-18 (build session) KP-007 Attribute allowlist is name-based

- Status: CLOSED 2026-11-19: the attribute allowlist and the Python parser it guarded are deleted.
  `.omr` programs have no attributes at all (an attribute is rejected as `node` or `call`); every
  audit payload is a rejected-text regression test (tests/test_exploits.py).

## 2026-11-18 (build session) KP-008 Outdated docstring in omr/strategy_api.py

- Status: CLOSED 2026-11-19: `omr/strategy_api.py` is deleted (with the child runner, the allowlist
  and the Python strategies; archived in `archive/kernel_2317921c_python_sandbox.zip`).

## 2026-11-19 (build session) KP-009 The ledger head needs an external anchor

- Problem: `ledger/HEAD.json` anchors each hash chain's row count and head hash, but it lives in the
  same folder. Anyone with write access can rewrite a chain from any row and regenerate HEAD.json
  consistently; truncating trials.jsonl and HEAD.json together would silently lower M.
- Addressed operationally (2026-11-19): the project is its own git repository (branch main, private
  remote on GitHub). `ledger/` (all chains and HEAD.json), `kernel.lock`, `data/manifest.json` and
  `data/validation.json` are tracked; the coordinator commits and pushes at every gate, so each
  pushed commit is an anchor of the chain heads outside the folder. A rewrite of a chain after a push
  shows up as a diff against the remote. Research sessions make no git writes.
- Remaining (optional kernel change): `ledger verify` could compare HEAD.json with the latest pushed
  commit itself instead of relying on the coordinator's review of the diff.
- Status: addressed operationally by the coordinator's commits; kernel-side check open.

## 2026-11-19 (build session) KP-011 FIX PASS 4 (coordinator review, pre-genesis, zero trials)

- C1 literals are jittered in G5 like params (at most 8, `too_many_literals`, `n_literals` recorded;
  `comparison_literal` removed). C2 quote volumes have the unit price x base volume. C3 the VAL
  access log is never redirected; temporary-ledger trials that read real VAL bars are logged in it
  (`temp_ledger_trial`). C4 no time-resolved VAL performance is stored (per-year and G7 bucket
  returns only for periods ending by DEV end). C5 any non-LangError inside the parser is
  `parse_error`. C6 documents.
- Status: implemented and tested; takes effect at the next re-key (with the independent audit's
  findings), followed by calibration on the locked kernel and the seal.

## 2026-11-19 (after generation 0) KP-014 LANGUAGE.md: more of what the constant probe does not catch, and honest restatements

- Source: the fifth audit (commit d2c2d4f), two low findings, TEXT ONLY.
- Problem: LANGUAGE.md lists near-constants and hidden thresholds as left to the source read but
  omits forms the audit found: small-offset calendar averages such as `sma(hour + 0.5, n)` at
  n = 24 (exactly 12 on every row, but the literal moves it, so the probe accepts it);
  rounding-noise constants such as `sma(hour + e, n) - e` (not bit-exact, so not "constant"); a sign
  cliff tuned to the probe panel's fixed seed; and `1 / (1 + k)` with a tiny param (a near-constant
  scale). It also does not say which HONEST forms the probe rejects and how to restate them:
  `open / lag(close, 1) - 1` is exactly 0 wherever the synthetic open equals the previous close and
  can be restated as `(open - lag(close, 1)) / close`; `exp(where(rare, 1, 0))` and
  `rank(where(rare, 1, 0), n)` are non-zero constants on the panel when the event never fires and can
  be restated with the event series itself (`where(rare, 1, 0)`, a zero series, is accepted) or a
  jittered scale.
- Proposed change: add both lists to LANGUAGE.md section 3 (no code change).
- Expected effect: none on any result; a text-only re-key keeps the seal and every trial id.
- Status: open - needs the human's approval now that trials exist (text-only re-key).

## 2026-11-19 (build session) KP-013 FIX PASS 6 (fourth audit READY; coordinator's read)

- P1 constant probe refined: constancy on finite values only; an all-zero series accepted; a
  non-zero constant rejected unless jittering the literals and non-window params moves it (3
  fixed-seed draws, window params at their defaults). Closes `hour / hour` (NaN once a day) and stops
  rejecting honest rare-event rules (`where(z > 4, ...)`, `sma(where(rare, 1, 0), n)`).
- P2 mark_close = the close of the last mark bar at or before the row, known while at most 6 hours old
  (MARK_MAX_STALE_HOURS); computed in the interpreter from the frame's own mark rows.
- P3 an exception while probing is `probe_fault` with the exception type (uncounted), not
  `parse_error`.
- P4 calibration: 300 worlds per null, 200 per oracle configuration (the rule is unchanged).
- P5 documents: what the probe catches and what it leaves to the source read; when a seal counts;
  PLAN/REPORT existence only; a custom provider reading the stored files is a route the kernel cannot
  prevent.
- Status: implemented and tested; one semantic re-key, calibration, seal.

## 2026-11-19 (build session) KP-012 FIX PASS 5 (independent audit of c891061, pre-genesis, zero trials)

- CRITICAL (a program could read its own bar position: a first-bar impulse fed into the unbounded
  ema gave the bar index to 1e-9; a remembered-calendar program reached Tier 1 on a synthetic
  world): fixed by LOCALITY BY CONSTRUCTION - a known channel next to every value with strict
  propagation (K1), values kept apart (K2), finite memory for ema / rsi / atr (K3), a windowed
  five-argument hold (K4), fixed-order window arithmetic (K5, omr/windows.py), a start-cut
  self-check in stage 1 and stage 2 (K6), and regression tests for the clock, a hold latch and two
  warm-ups (K7).
- HIGH (constants and hidden windows without literals): the constant probe at parse time
  (`constant_subexpression`, `probe_undefined`) and `nested_unit_window`.
- MEDIUM: two-part lock with the seal and the trial identity bound to the SEMANTIC hash (M1);
  ledger/calibration_log.jsonl and seal refusing unlogged or hand-edited artifacts (M2); a fully
  synthetic calibration dry run (M3); generation N >= 1 needs REPORT.md of N - 1, and the
  CONSTITUTION says the cap paces work while M protects against many attempts (M4); calibration
  screens draws with the activity rule and runs the self-checks only on the submitted draw (M5).
- LOW: wording on scale invariance and on clipping / scaling by rule.
- Baselines: Donchian and RSI got a hold horizon (90 days, 84 4h bars; on real DEV a horizon of 60
  or more never binds) and the RSI uses the finite definition.
- Status: implemented and tested; one re-key, then calibration and seal.

## 2026-11-19 (build session) KP-010 Remembered history through choice of structure and params

- Problem: the language removes dates, positions and price levels, but the researcher (an LLM
  trained on market history to about mid-2026) can still choose a structure and default params that
  fit remembered VAL-period behaviour (e.g. a lookback that happens to time 2022-2024 regimes). No
  static or dynamic check can see this; G5 (jitter) and G6 (timing permutation) only weaken it.
- Related: since FIX PASS 4 every body literal other than 0 is jittered in G5 like a param, and
  since FIX PASS 5 the constant probe rejects numeric nodes that are constant on a synthetic probe
  panel (`one = close / close`, `rank(x, 1)`). A constant that the probe panel does not expose (for
  example one that varies only on synthetic data) still escapes the jitter, and the probe does not
  catch NEAR-constants (`mark_close / close`, `sma(hour, 25)`, sums of such ratios used as a scale)
  or thresholds hidden by multiplying both sides of a comparison by the same series (FIX PASS 6). That is deliberate
  evasion, not an honest mistake: the source audit of each generation's programs catches it, and a
  program found doing it is reported in the generation REPORT. Since FIX PASS 5 a program also cannot
  read its position in history from the frame (locality, KP-012); it can still react to market
  events its author remembers.
- Proposed change: none in the kernel. Keep forward results as the judge (CONSTITUTION sections 11
  and 12); consider requiring forward days before pool-to-live promotion to scale with the number of
  counted trials of the family.
- Status: open (documentation of a residual risk).

## 2026-11-19 (coordinator, after generation 1) KP-015 Widen the tradable universe and add futures-native data

- Problem: after five counted trials on two coins, every rule with a positive VAL Sharpe was
  long-biased and failed on timing (LESSONS 8 and 9), and the one market-neutral idea had only two
  instruments to choose between (LESSONS 10). Rules that do not depend on the market's direction need
  a cross-section, and questions about crowding and positioning need data the kernel does not have.
- Proposed change (a semantic re-key, a new calibration and seal, and an independent audit before
  any trial):
  1. a point-in-time universe of USDT perpetuals as a second tradable unit for kind portfolio:
     membership decided only from data available at the time, delisted contracts included, with
     listing-age and liquidity filters;
  2. futures-native datasets under the admission rules (history covering DEV and VAL, a
     knowable-as-of timestamp, the same source available live): open interest, long/short account
     ratios, and basis against the index.
- Effect: every earlier trial identity is orphaned (the five trials stay counted in M under the old
  semantic hash); the role of G8 changes once the extended coins are tradable; the calibration needs
  null worlds for the wider unit.
- Feasibility study, 2026-11-19 (`notes/kp015_feasibility.md`, tables in `notes/kp015_tables_v2.txt`):
  - Open interest and long/short ratios are NOT admissible as research data: history starts
    2021-12 for nine of the ten symbols (23% of DEV), and the archive was backfilled and rewritten, so
    "not revised after the fact" cannot be shown. They can only be used forward, from copies the
    project stores itself with first-seen hashes.
  - Index price (basis) is admissible: complete from each listing month, and served live.
  - A point-in-time universe is feasible, but membership must come from trading activity in the
    klines: delisted contracts are padded with frozen, zero-volume files, 237 TradFi perpetuals share
    the naming, and names are reused and relisted. Only three contracts existed before September 2020.
- Revised proposal: (1) a point-in-time top-K unit for kind portfolio, built from kline activity with a
  seasoning period and an explicit contract classification; (2) admit the index price as a field;
  (3) do not admit open interest or the ratios, and start storing them now for forward-only use.
- Status: open. On 2026-11-19 the human replied "continue" to the coordinator's recommendation and
  its question whether to go ahead; the coordinator reads that as approval of the direction and will
  state the exact change again before any re-key.
- Build (2026-11-19, working tree only; NOT re-keyed, calibrated or sealed): data/symbols.json and the
  universe download (678 crypto perpetuals, index_klines admitted for all, research hash d1b6ce5b...);
  omr/universe.py (symbol table, activity, membership), omr/upipeline.py (unit top30 pipeline, G8 on
  next30), the universe engine in omr/engine.py, `unit` header, `index_close` and the 90-day lookback
  rule in omr/lang.py, in-play cross-sections in omr/interp.py, omr/ucalibrate.py (written, tested on
  synthetic panels only), a seal over both units, kernel_noise_top30 in the selftest,
  tools/record_metrics.py (forward-only metrics, outside the kernel). The core unit is bit-identical to
  commit b12df97 (tests/test_core_identity.py). Two refinements of the order's text, to be confirmed by
  the audit: a member is IN PLAY only on rows where its bar is active (not merely a member), and
  seasoning is read as "at least one active bar in each of the 91 days before the month" (so a
  relisting, a delisting gap or a missing day restarts it). Next: independent audit of the working
  tree, the human's approval, re-key, both calibrations, seal.
- Fix pass (2026-11-19): R1a seasoning (first active bar >= 90 days before the month, no 7-day run without
  an active bar inside those 90 days); R2 tradable = member + active bar + latest funding settlement no
  older than twice its interval (ICP 9 and TLM 1 member-months out of play in DEV; SOL 3 hours in VAL);
  R3 memory estimate and uncounted `memory_insufficient` refusal, needed columns only, G8 panel first;
  R4 the sandbox relies on per-file hashes at read. R1b (cross-sections over the in-play symbols whose
  input is known, known when >= 10) NOT adopted: a start cut can change that set through funding_mean,
  whose "last n settlements" memory is unbounded (a 150-day funding gap followed by resumption; synthetic
  counterexample). Proposed fix for a ruling: in universe panels funding_mean is known only when its last
  n settlements lie inside its own 8n-hour window (the window D3 already counts); with it, 0 of 40 start
  cuts disagree on every tested case, because the membership's 97-day read window already makes every
  cut run unknown longer than the 90-day lookback limit.
- Fix pass 2 (2026-11-19): S1 adopted in EVERY unit (the core comparison with b12df97 stayed bit-identical
  on the synthetic world and on real DEV); S2 (R1b) adopted, with the counterexample and the hole cases as
  permanent tests; S3: the market-wide hour 2024-10-28 20:00 UTC is 320 rows present with zero trades, so
  zero-trade bars are usable while their zero-trade run is <= 24 (membership still counts trades only); S4:
  six-month blocks, bit-identical to the whole panel for signals, weights, engine output and every gate
  (boundaries inside a hole and inside a member's first month tested).
- Fix pass 3 (2026-11-20): the coordinator's review found blocks NOT equal to the whole panel for programs
  with a window over a cs_* result (each block recomputed the membership from its own rows, so its warm-up
  was unknown). Now a run has one membership and every block uses it; block panels hold the members of
  every month their evaluated rows touch; the self-check `block_overlap`; lookback_hours counts a leaf's
  staleness under a timeframe and under btc(). Permanent tests in tests/test_blocks.py.
- Fix pass 4 (2026-11-20, audit round 6): G6 in top30 is a paired test on the common names (A_k: the actual
  book on the names tradable now and in play at the source row; S_k: the source row's book on the same
  names; re-centred to the unmasked row's net, flat under 10 names; the plain shift test bit for bit when
  there is no churn); universe calibration worlds keep the REAL rows of every symbol ever in top30 (the
  kernel's own rule reproduces the real membership calendar; only prices are resampled) and run on the
  production block path; cs_* count known AND finite inputs; `data universe` fills archive holes from the
  daily files (checksum required, pinned, revision check); the symbol table is in the research hash and the
  validation fingerprint; top30 programs are probed on 12 in-play symbols; funding8h is known only while
  its settlement is at most 2 x min(interval, 8) hours old in every unit (lookback leaf 17; the in-play
  freshness caps the interval too); sandbox log row before any metric; rekey tolerates an old seal;
  block_overlap_cells recorded. Follow-up rulings: R-A the ten core / extended symbols are hole-filled by
  the same rule (core identity still proved on the same stored data); R-B G6 ties (books within 1e-12 =
  tie, else a 1e-9 Sharpe margin). Open: an equal-weight basket still gets p = 0.52 on a churn panel with
  delistings (A_k's own set drops a delisting name's weight, S_k's does not); A_k's own set = in play at
  the decision row would make every shift a tie. Evidence: notes/kp015_build_evidence.md.
- Fix pass 5 (2026-11-20): G6 in top30 becomes a causal PAIRED LAG test (R-C): the program's own weights k
  hours earlier (k from 30 days to half the VAL length; rows before VAL start for the first k rows) against
  its actual weights, on the names tradable now and in play at the earlier row, each book re-centred to the
  net of the row it came from. It replaces the circular shift of pass 4, whose source rows for the first k
  rows lay in the future (a survivor filter through future membership); with the symmetric own sets an
  equal-weight basket gets p = 1. Universe calibration (R-D): resumable through a partial file bound to the
  kernel, data and protocol; a memory preflight; level 1.5 only; defaults 200 / 100 / 4. R-E: universe null
  funding rates carry a fair sign coin per settlement hour, so no carry can be earned in a null world (the
  core calibration unchanged). R-F: null A draws a month's source days from the days on which every top30
  member of that month is fully active, so the members share one source day. R-G: the hole fill remembers a
  404 only for a day at least a week old, checks every reused daily file against its manifest pin, and
  commits tables and manifest through a journal that the next `python -m omr.data` command completes or
  rolls back. Evidence: notes/kp015_build_evidence.md.
- Fix pass 6 (2026-11-20; audit round 7 first judged 32e32e0 READY, then restated NOT READY after measuring
  Tier-1 power on the real membership structure, where the 1-day oracle fails G4 in 24 of 24 worlds; fix pass 6
  was reviewed READY on the working tree; the coordinator's rulings on the round's items): R-H
  the G6 threshold is decided PER UNIT, each unit by the section-8 rule on its own rows (the core artifact's
  null A pass rate at 0.10 is 2.94%, so under the shared rule one more core pass would have moved both units,
  and top30's rows could tighten the core threshold; the units use different G6 constructions and null
  distributions); both units seal or neither; kernel.lock holds {"core": x, "top30": y}; the evaluator applies
  the program's own unit's threshold. An incomplete unit artifact stops the seal with a reason. The universe
  calibration's partial file carries a sha per line (damaged lines discarded, a torn tail repaired, a task
  stored twice with different results stops), and the oracle phases run first with a power advisory.
  Documented limits of the universe lag test: recent entrants are in neither book, and each book pays its own
  costs. PROTOCOL_VERSION 4. R-I (F8): the universe oracle's speeds are a unit constant, fast = 5 days and
  slow = 20 (the core keeps 1 and 20): at 12.5 bps per side a 1-day oracle with net Sharpe 1.5 cannot pass G4
  at doubled costs (cost drag 3.86 Sharpe units, Tier-1 0 of 24), so the seal would stop with certainty; at 5
  days the drag is 0.93 and Tier-1 18 of 24 (the coordinator's rule: the fastest of 5, 7, 10 days with Tier-1
  at least 0.65 at all thresholds). R-J (F9): the reversal family is now the momentum's mirror on daily bars
  (n from 3 to 20 days), inside the unit's certified holding periods; the former 4-96 hour reversal was
  cost-dominated (VAL Sharpe about -9.7 in a measured null world), could never reach Tier 1 and diluted the null
  pass rate. A malformed unit artifact stops the seal; a sealed threshold must be a grid value. Evidence: notes/kp015_build_evidence.md.
- Fix pass 7 (2026-11-21; audit round 7, addendum X10 judged 4286abf NOT READY, with no false-pass risk: the
  universe calibration would have stopped after its full run; the coordinator's rulings): R-K under null A
  every symbol has ONE expected daily log return in every month, c = its mean over all its fully active source
  days (the set its fallback draws from). X10 found that the monthly pools of R-F are windows of history that
  change with the membership, so every pooled month carried its own cross-section of expected returns (pool
  mean minus whole-period mean: cross-sectional SD about 0.6 a year, correlation between month m and month m-k
  0.77 / 0.48 / 0.24 / 0.13 by lag band); a slow momentum book held the current pool's drift and the paired lag
  test read it as timing. Momentum under null A reached Tier 1 in 5 / 6 / 8 of 12 worlds at 0.025 / 0.05 /
  0.10 (null B 0 / 1 / 1), the pooled null A pass rate was 13.9% / 16.7% / 22.2% of submitted pairs, and no
  threshold could qualify. Now a world day that uses the shared source day drawn from a set Q (the month's pool,
  or the whole period) has every active row's open / previous close ratio multiplied by exp((c - the symbol's
  mean over Q's fully active days) / 24); a fallback day gets nothing; high, low and close relative to the open,
  the source days drawn, funding and null B are unchanged (null B worlds byte-identical to fix pass 6);
  hour-of-day means are deliberately not equalised. R-L: in addition to the pooled 3%, no single family's null
  pass rate (its Tier-1 passes / its own submitted pairs) may exceed FAMILY_PASS_MAX = 0.06 under either null
  at the chosen threshold, in both units. In the top30 null worlds 13 of the 36 submitted pairs per null had a
  positive DEV Sharpe (12 momentum, 1 carry); reversal and carry cannot pass there, so the pooled bound alone
  allowed momentum 9%. 0.06 is the conventional 5% level plus a sampling allowance (200 worlds per null: a
  true 4.5% is accepted in about 88% of runs per null, 9% refused in about 91%). It can only lower a threshold;
  on the stored core rows (7446278556aadd8f) it changes nothing (worst family 14 of 300 = 4.67% at 0.10, under
  null A). The artifacts store per threshold the family rates and the rate over DEV-positive pairs (KP-016,
  information only); a STOP names, for each threshold, the bound and the null that failed; the seal's refusal
  shows the family rates. omr/ucalibrate.py PROTOCOL_VERSION 5, omr/calibrate.py PROTOCOL_VERSION 4.
  Evidence: notes/kp015_build_evidence.md.
- Fix pass 8 (2026-11-21; audit round 7, addendum X11 judged 58ba59e NOT READY, with no code defect and no
  false-pass risk; the coordinator's rulings): R-M replaces R-K. In both top30 nulls every symbol has ONE
  expected day gross G on every world day (day gross = the product of the day's 24 hourly close / previous
  close ratios; G = its mean over all fully active symbol-days of the source). X11: the momentum family still
  reached Tier 1 in 4 / 6 / 9 of 48 null A worlds at 0.025 / 0.05 / 0.10 (8.3 / 12.5 / 18.8%); in the null
  worlds of both nulls its VAL Sharpe was about 2 and it passed every gate but G6 in 47 of 48 worlds. Both
  nulls kept each symbol's own sample mean as its expected return (null A: R-K's c; null B: the mirror's centre
  plus the log mirror's own drift). The auditor's synthetic source has a true per-symbol drift (SD 0.70 a
  year, by its generator), so most of that premium was real on that source (momentum on the source histories:
  mean VAL Sharpe 1.23 over nine draws; in the null worlds built from one of them about 2; on a drift-free source
  about 0 in the history and 0.0 to 0.2 in its null worlds); R-M stands because a kept sample mean is a
  permanent difference between symbols, luck or not (corrected in fix pass 9). Null A: shared-branch
  rows are multiplied by (G / M(Q, s))^(1/24), fallback rows by (G / M(s))^(1/24) (R-K left fallback days
  alone); null B: every active row by G^(1/24) exp(-m) cosh(x)^(-1/n), so a day's gross is G^(n/24) (1 +- tanh
  x), G^(n/24) in expectation whatever the path. Simple day returns are equalised because positions are held
  between rebalances. The draws, the bar shapes, the funding and the core unit are unchanged; the null B worlds
  change. On the test suite's synthetic source the spread of the expected day gross across symbols (SD of
  (E - 1) x 365) went from 0.685 (null A) and 0.684 (null B) to zero within rounding. FP8-2: tier_at (one
  implementation in omr/pipeline.py, which omr/calibrate.py refers to) raises on a malformed evaluated row (a
  required gate missing or not a boolean, perm_p not a finite number in [0, 1]) and the unit verdict is the
  "malformed" STOP; reading such a row as "not passing" would be the loose direction for a null row. FP8-3:
  unit_verdict catches every Exception. FP8-4: an advisory during the null phases (log only) when the passes so
  far already exceed the pooled or a family bound at every threshold, or the largest threshold still open lacks
  oracle power. omr/ucalibrate.py PROTOCOL_VERSION 6. Evidence: notes/kp015_build_evidence.md.
- Fix pass 9 (2026-11-21; audit round 7, addendum X12-prep: the auditor's attack on R-M and its measurement of
  the lag axis; the coordinator's ruling R-N, top30 only, the core unit's G6 unchanged). D2: for a book with a 37
  to 60 day window the correlation of two lagged Sharpe ratios is +0.87 at 0 to 10 days apart, +0.50 at 10 to 25,
  +0.07 at 25 to 50 and about zero beyond, so G6's 200 uniform lags held only about 11 to 14 independent values;
  a slow book earning a premium without timing was first among its copies about 1 time in 13 at any threshold
  under 0.08 and first or second about 1 time in 6 at 0.10. R-N (a): UNIVERSE_G6_LAGS = 20 lags, equally spaced
  by step = (half of VAL - 30 days) // 20 (621 hours, about 26 days) from 30 days plus one random phase (the
  only draw of the lag generator); p = (1 + lagged books at least as good) / 21, so 0.05 means no stale copy as
  good, 0.10 at most one, and 0.025 cannot be reached in top30. R-N (b): the speed limit UNIVERSE_G6_MEMORY_MAX =
  0.5: the correlation of the weights with their own copy j steps earlier (j = 1 .. 19, the common names,
  each name's mean over the rows compared removed) must not exceed it, otherwise p = 1 and no lag book is run (an
  undefined correlation counts as above). Both constants are provisional until the auditor's K = 20 / K = 40
  measurement. The G6 gate record, the trial detail and every calibration row show the memory, the step and
  whether the limit was exceeded; pipeline.Opts.u_lags carries the lag count (the core keeps perm_n = 200).
  omr/ucalibrate.py PROTOCOL_VERSION 7. Texts: the R-M reason corrected (a kept sample mean is a permanent
  difference between symbols, luck or not: a premium world, not a no-skill one); CONSTITUTION sections 12 and
  13, LANGUAGE section 10. Evidence: notes/kp015_build_evidence.md.
- Fix pass 10 (2026-11-21; audit round 7, addendum X12: the power arm on real DEV-period prices stopped because
  under null B 16 of 24 fast and 18 of 24 slow oracle books, and 34 of 48 submitted null pairs, were liquidated;
  the coordinator's rulings). Cause: the real evaluation and the core calibration's worlds take the liquidation
  wicks from the mark bar, but the top30 worlds used their own last-price bars, so two real last-price bad prints
  (low / open 0.00206 and 0.00136, ordinary mark bars) became highs of 485 and 736 times the open on a flipped
  null B day. R-O (top30 calibration worlds only): the source keeps per row hm and lm, the up and dn of
  datasets.liquidation_ratios where the row has a valid mark bar (NaN elsewhere); on an active world row whose
  source row has them the world's mark bar has high = open * HM and low = open * LM ((hm, lm), mirrored as (1 / lm,
  1 / hm) on a flipped null B row); every other mark row is the world's last-price bar; mark open and close are the
  world's; the index table stays the mark table. Left as it is: a world row without trades stays flat. The source
  records the active rows, those without a valid mark bar and the two extreme effective ratios (meta "liq"); the run
  prints them, the artifact carries them (source_liq), and tune_rho records per cell the liquidated (non-finite)
  tuning books at the chosen rho. The real-source loader reads mark_klines with the same logged handle. Klines,
  funding, draws and the R-M factors are unchanged. Universe PROTOCOL_VERSION 8. R-P (calibrate.decide, both units):
  under each null at most NULL_NOT_EVALUATED_MAX = 0.03 of the submitted pairs may end without an evaluation
  (liquidated, a kernel fault or anything else); otherwise that null fails every threshold (fail-closed: both counts
  proper, n_submitted > 0, the share at most the bound); the verdict records the bound and each null's share; the
  null advisory marks every threshold dead once the not-evaluated pairs so far exceed the bound over the largest
  final denominator. R-Q (calibrate.task_null and ucalibrate.task_null, both units): a screened draw liquidated on
  DEV (counted dev_liquidated) or whose DEV Sharpe is otherwise not finite (dev_sharpe_not_finite) is not a
  candidate, so a draw liquidated on DEV is never submitted, and a pair without a candidate is not submitted (the
  auditor's null A size run had the carry family submitted in 5 of 20 worlds although every screened draw was
  liquidated on DEV; and a NaN first value could never be replaced). Draws and ties are unchanged, so a pair with a
  finite best submits the same draw as before. omr/calibrate.py PROTOCOL_VERSION 5 (the core calibration keeps no
  partial file). Correction: the X12-prep reason for the speed limit gave a lagged-Sharpe correlation of "about
  a quarter" at a weight correlation of 0.5; the auditor measured 0.35 to 0.46 at a memory of 0.49 to 0.53 (the
  phrase stood only in audits/AUDIT_LOG.md, not in the kernel texts; the design and the constants do not change).
  Evidence: notes/kp015_build_evidence.md.
- Fix pass 11 (2026-11-22; audit round 7, addendum X12 (size arm): the pilot read NOT READY and the coordinator found
  a gap in the rule after R-Q; ruling R-R, both units, replacing the cap of R-P; the human may decline it). Why: after
  R-Q a liquidation on DEV turns a pair into "not submitted", R-P counted submitted pairs only and decide skipped a
  family without a submitted pair, so a breakage whose bad rows lie in DEV would read as safety; and R-P's 3% is a
  hard stop on a count that one real bar moves by several points (8 of 132 null B pairs on the pilot's source, one
  replayed DEV bar). R-R: (a) the pooled and the family rates are Tier-1 passes over EVALUATED pairs (the rate over
  submitted pairs is kept as information) and a missing rate fails; (b) FAMILY_EVALUATED_MIN = 0.50 per family and
  NULL_EVALUATED_MIN = 0.75 per null of the DESIGNED pairs (the worlds ordered); (c) NULL_FAULT_MAX = 0.03 of the
  submitted pairs neither evaluated nor liquidated (NULL_NOT_EVALUATED_MAX removed); (d) the stored rows exactly the
  protocol design (one null row per seed and family, one oracle row per seed, speed and level, the module's seeds),
  else STOP; (e) CALIBRATION_WORLDS = 300, CALIBRATION_ORACLE_WORLDS = 200, UNIVERSE_CALIBRATION_WORLDS = 200,
  UNIVERSE_CALIBRATION_ORACLE_WORLDS = 100: the argparse defaults read them, and the seal refuses an artifact whose
  protocol header is not the one the checking kernel writes for a real run of the protocol's size, key by key after a
  JSON round trip (core: calibrate.protocol_header, written by main as "protocol"; universe: run_header, now stored in
  the artifact; both carry the options object); (f) a real run with other sizes (and a core real run with a subset of the families) is refused
  before any data access; (g) the universe null advisory follows the rule and stays certain. On the sealed core rows
  R-R changes nothing (evaluated = submitted, every family at least 299 of 300 evaluated; chosen 0.10).
  omr/calibrate.py PROTOCOL_VERSION 6, omr/ucalibrate.py PROTOCOL_VERSION 9. Texts: CONSTITUTION sections 8, 12 and
  13. Evidence: notes/kp015_build_evidence.md.
- Decision (2026-11-23). The pilot's extension read odds of 0.843 for a successful seal against the 0.75 fixed in
  advance (audits/AUDIT_LOG.md, round 7, X12 extension, interim reading). The coordinator stated the exact change to
  the human again (the unit top30 with the index price, a G6 threshold per unit, the rulings R-L, R-M, R-N, R-O, R-Q
  and R-R, each of which he may decline), with the odds, what the pilot cannot cover, the known limits and the run
  time, recommended approval and asked for it. The human replied, in full: "decide whats the best". Acting for the
  human on that delegation (CONSTITUTION section 10, step 2; recorded as such, it is not a yes in his own words), the
  coordinator approved KP-015 as built at 305e2c6 with all six rulings. KP-016, KP-014 and the confirmation of the
  rule set as a whole are NOT covered and stay open. Re-keyed on 2026-11-23 on branch kp015-build: semantic
  5ea66b0fb79ca267..., text 1366fb8fd0b69768..., not sealed (ledger/kernel_history.jsonl, row 9). Both calibrations,
  the seal, the selftest, an independent recount and the merge into `main` follow (audits/AUDIT_LOG.md, round 7, X12
  decision).
- Sealed (2026-11-23). Both real calibrations ran to the end on the re-keyed kernel (top30 01:05 to 13:22 with three
  workers, core 13:23 to 14:08) and neither stopped: G6 threshold 0.10 for core and 0.10 for top30
  (ledger/kernel_history.jsonl, row 10; artifacts ledger/calibration_5ea66b0fb79ca267.json and
  ledger/ucalibration_5ea66b0fb79ca267.json). Top30: no Tier-1 pass among 547 evaluated null pairs under null A and
  1 among 542 under null B at 0.10; power at true Sharpe 1.5: 0.82, 0.74, 0.70 and 0.68. Core: every row equals the
  earlier sealed kernel's. The reading before the seal, the coordinator's recount and the selftest are in
  audits/AUDIT_LOG.md (round 7, X12 seal); an independent recount and the merge into `main` follow.

## 2026-11-21 (coordinator, audit round 7) KP-016 Count the null pass rate over DEV-positive submissions

- Problem: the threshold rule's denominator is SUBMITTED pairs (KP-003): per world and family the
  activity passer with the best DEV Sharpe among 20 draws, whatever the sign of that Sharpe. A
  researcher does not spend a counted trial on a program with a negative DEV Sharpe, and such a pair
  fails G3 with certainty, so these pairs only enlarge the denominator. In the sealed core artifact
  (7446278556aadd8f) about 76% of the submitted pairs pass G3; counted over those, the pass rate at
  0.10 under null A would be about 3.9% instead of 2.94%, and 0.05 would be the largest qualifying
  threshold (about 2.3%). In the other direction the calibration does not run G8, which can only
  veto, so its rates are upper bounds per submitted pair. The same reasoning led to R-J in KP-015 (a
  family that could never pass diluted the top30 rate by about a third).
- Proposed change: count the null pass rate over the submitted pairs with a positive DEV Sharpe, per
  unit, and store both rates in the artifact.
- Cost: a semantic change of the rule (omr/calibrate.py, CONSTITUTION section 8), so a re-key and both
  calibrations again (top30 about 88 worker-hours). Not bundled into KP-015: it changes the core
  unit's outcome (0.05 instead of 0.10 on the stored rows), and the size of the effect next to G8 is
  not measured. (Fix pass 7 does add the family bound R-L to the rule of both units; on the stored
  core rows that changes nothing.)
- Interim: after each calibration the coordinator reports the rate over DEV-positive submissions next
  to the sealed thresholds, computed from the stored rows.
- Evidence added 2026-11-21 (audit round 7, X10; audits/AUDIT_LOG.md). (1) Top30: in the null worlds
  13 of the 36 submitted pairs per null have a positive DEV Sharpe (12 momentum, 1 carry); reversal
  and carry never pass, so the bound over SUBMITTED pairs allows the momentum family 9%. That family
  passes every other gate in those worlds, so its rate is the level of G6 itself, and under this
  proposal only 0.025 lies under the 3% bound; at 200 worlds per null a valid test at that level
  misses the bound by chance in about four runs in ten. Adopting this proposal for top30 therefore
  needs a decision on the grid or the bound as well. (2) Core, on the stored rows of 7446278556aadd8f:
  this proposal gives 0.05 (2.27% and 1.59% under nulls A and B) instead of 0.10 (3.85% and 3.10%);
  oracle power at true Sharpe 1.5 at 0.05 is 81% to 90.5%.
- Built into KP-015 instead (fix pass 7, ruling R-L): FAMILY_PASS_MAX = 0.06. No single family's null
  pass rate (per its own submitted pairs) may exceed 6% under either null at the chosen threshold, in
  addition to the pooled 3%. It can only lower a threshold; on the stored core rows it changes nothing
  (worst family 4.67% at 0.10). The artifact stores the per-family rates and the rate over
  DEV-positive pairs. This proposal stays open as the stricter rule.
- Evidence added 2026-11-23 (the sealed rows of KP-015; audits/AUDIT_LOG.md, round 7, X12 seal). Over the
  evaluated pairs with a positive DEV Sharpe, Tier-1 at 0.025 / 0.05 / 0.10: top30 null A 0 / 0 / 0 of 165,
  null B 0 / 0 / 1 of 225 (0.44%); core null A 10 / 26 / 44 of 1144 (0.87%, 2.27%, 3.85%), null B 6 / 18 /
  35 of 1130 (0.53%, 1.59%, 3.10%). After R-M and R-N the concern of 2026-11-21 about top30 is gone (top30
  would keep 0.10); core would get 0.05, with power at true Sharpe 1.5 of 0.84, 0.83, 0.905 and 0.81. The
  cost as measured: both calibrations again take about 13 machine hours with three workers (top30 11.8
  hours, core 0.7), after a build, an audit and a re-key.
- Status: DONE. Approved by delegation 2026-11-25 (see the entry of that date at the end of this file); built,
  audited, re-keyed and sealed on 2026-11-26 in the batch re-key with KP-018 and KP-019 (kernel
  7d923e7e2375986d; audits/AUDIT_LOG.md, round 8): unit core is sealed at 0.05, unit top30 at 0.10. The one
  counted trial of generation 2 (7eadbeeaf2adc98d) keeps the id of the earlier kernel.

## 2026-11-23 (coordinator, seal recount) KP-017 Findings of the independent recount of the KP-015 seal

- Source: audits/seal_recount_findings.md (verdict AGREE with the seal; no blocker) and audits/AUDIT_LOG.md,
  round 7, X12 seal recount.
- S1, G6 in top30 on books dominated by costs. Under null B the carry calibration family passes G6 alone in
  53 of 166 evaluated pairs at 0.10 and in 31 at 0.05 (nominal 2/21 and 1/21). No such pair passes the other
  gates, so the seal does not depend on it. Conjectured cause: each book pays its own costs and the test
  compares Sharpe ratios, so of two losing books the more volatile one wins; under null B the actual carry
  book is the more volatile one. Possible change, only if a measurement on DEV-period worlds shows an effect
  on books that can pass the other gates: compare the two books on the difference of their return series (or
  another statistic that a difference in volatility cannot move). Cost: a semantic change of omr/upipeline.py,
  a pilot, a re-key and both calibrations. Until measured: no funding-driven program is submitted for a
  counted trial in unit top30 (RESEARCH_PLAYBOOK section 4b).
- Text, at the next text pass (a text-only re-key keeps the seal and the trial ids): CONSTITUTION section 13,
  limit (2) of G6 in top30, to state the size and the direction that were measured; section 8 to state the
  1e-12 tolerance of the rule's comparisons, that the seal compares the research hash with the manifest, and
  that of the top30 artifact the run header is the part compared key by key. From generation 2's researcher:
  LANGUAGE.md section 3 to say that an integer window param cannot default to 1 (default - 1 lies below the
  minimum of 1), so a one-bar horizon is always the literal 1 and is never jittered; CONSTITUTION section 13 to
  say that in unit top30 the 2020 bucket of G7 is short (the unit needs seasoned members), so G7 is in effect
  four of the five later buckets.
- Code, at the next semantic re-key (each needs both calibrations again, so none is worth a re-key alone): the
  level check of an oracle cell averages the evaluated books while the power counts every book of the cell
  (omr/calibrate.py oracle_summary and its top30 counterpart); the docstring of omr/calibrate.py that still
  says "submitted pairs" for the family rate; a chosen draw that fails stage 1 is stored as not submitted and
  can never count against the 3% fault bound; tier_at does not check that p lies on its lattice.
- Measured 2026-11-25 (audits/AUDIT_LOG.md, "KP-017 measurement"; audits/kp017/). In the kernel's null worlds
  built from DEV-period rows only, 32 worlds per null: G6 alone passed the generation-2 candidate
  (gen002_averaged_funding_shock) in 5 of 64 worlds with costs on (bound 11) and, with costs off, in 3 of the 32
  worlds in which it did well by luck, against 4 of 33 for a price-only book. The restriction was lifted for that
  one program (its counted trial then failed on its merits: 7eadbeeaf2adc98d). The carry family at its default
  did NOT show S1 in those worlds (0 of 16 evaluated worlds with costs on, 0 of 16 with costs off), although its
  actual book was 1.16 times as volatile as its stale copies. So S1 belongs to the calibration's own worlds
  (rows of the validation period, the best of 20 draws) and can only be examined inside a calibration: a later
  calibration could store the per-lag details of the carry family. No change of the G6 statistic is proposed.
  For every other program reading funding or the basis the restriction of RESEARCH_PLAYBOOK section 4b stays.
- Status: open (S1 not explained; no change of the G6 statistic proposed; every change needs the human's
  approval). Done in the batch re-key of 2026-11-25, sealed 2026-11-26 (kernel 7d923e7e2375986d;
  audits/AUDIT_LOG.md, round 8): every evaluated top30 calibration row stores the per-lag details of G6
  (g6_lag_detail), so S1 can be examined from the stored rows; code items 2 to 4 (item 1 stays in the code and
  goes to the text pass). The text items wait for a text-only re-key.

## 2026-11-23 (researcher, generation 2 round 1) KP-018 Sandbox readings of G6's speed limit and of next30 for unit top30

- Problem: two top30 gates can fail a counted trial on grounds a researcher cannot see on DEV. G6's speed limit
  fails any book whose weights correlate above 0.5 with its own weights one lag step (about 26 days) earlier, a
  hard p = 1 with no lag run. G8 needs a positive Sharpe on next30 (ranks 31 to 60). The sandbox prints neither,
  so a slow or universe-specific book can only be found out by spending a counted trial (M + 1 forever).
- Evidence: in generation 2 the researcher had to write DEV-only diagnostic programs (signal = c * w(t) *
  w(t - k), read as avg net / avg gross) to bound the speed-limit statistic; their lookback had to fit inside
  the 2,160-hour limit together with the program's own, which kept the baselines of three hypotheses to 4
  weeks; the coordinator had to rule on whether such diagnostics are allowed. No next30 reading is possible
  from inside the language (unit next30 cannot be declared).
- Proposed change: `omr.sandbox`, for a unit top30 program, also prints (a) the speed-limit statistic computed
  as G6 computes it, on DEV rows, for one to three lag steps, with the 0.5 limit shown, and (b) the DEV Sharpe
  of the same program on unit next30. Both use DEV data only, are uncounted and are logged like every other
  sandbox metric. No threshold, gate or trial rule changes. Added by round 3's researcher (2026-11-24): (c)
  the gross funding paid and the gross funding received, separately (G2 stresses the two differently and the
  sandbox prints only their net, so a DEV reading of G2 is a proxy), and (d) the average number of names the
  book holds (names lost to data holes are invisible while ten or more remain).
- Cost: omr/sandbox.py is a semantic file, so a re-key and both calibrations again (about 13 machine hours),
  although no gate changes: worth it only together with another semantic change.
- Expected effect: no change in any pass rate; fewer counted trials wasted on books that fail the speed limit
  by construction or that work only in the top 30; diagnostic programs are no longer needed.
- Status: DONE. Approved by delegation 2026-11-25 (see the entry of that date at the end of this file); built,
  audited, re-keyed and sealed on 2026-11-26 in the batch re-key (kernel 7d923e7e2375986d; audits/AUDIT_LOG.md,
  round 8). As built: for a top30 program the sandbox prints and logs, on DEV rows only, G6's speed-limit
  statistic at one to three lag steps, the DEV Sharpe on next30, funding paid and received, the DEV Sharpe
  under G2's funding stress and G4's doubled costs, and the names held; --g6-lags adds a DEV reading of G6's
  paired comparison.

## 2026-11-23 (researcher, generation 2 round 1) KP-019 Aggregate or sample a dimensionless expression over a timeframe

- Problem: the timeframe functions take only a FIELD or btc(field). A signal built from an expression of hourly
  data (realised skewness or signed jumps from hourly returns, returns by trading session, the shape of the
  week's range) can only be a rolling window on hourly rows. It then re-ranks every hour, and the engine trades
  whenever a name moves 0.01 off target: at 12.5 bps per side such a book pays about a full replacement a day
  (about 0.9 of gross a year, 1.8 doubled), far beyond what G4 allows.
- Evidence: generation 2's plan gave up two ideas for this reason alone (a lottery-demand skewness ranking and
  an Asia against US session split) and kept only signals whose inputs are fields aggregated to weekly bars.
  The plan's cost estimate for weekly rank books (about 0.09 of gross a year) was confirmed on DEV (0.055 to
  0.092 a year in four runs).
- Proposed change: one of (a) `tf_sum(x, tf)`, `tf_mean(x, tf)`, `tf_last(x, tf)` for a DIMENSIONLESS series x
  and a timeframe tf: complete bins only, anchored as the existing timeframe functions, known only if x is
  known on every hour of the bin, visible from the hour the bin closes; or (b) `sample(x, tf)`: x's value at
  the last hour of each completed bin, held until the next. The input must be dimensionless (no price or volume
  level can leak); lookback by the leaf rule of a timeframe plus the input's own; the probe, the truncation and
  the start-cut self-checks apply unchanged.
- Cost: a new function is a semantic change: a build, an audit of the new function against the constant probe
  and the locality checks, a re-key and both calibrations.
- Expected effect: no direct change in pass rates; it widens the ideas whose holding period fits the unit's
  certified speed (5 to 20 days). Risk: more ways to write a near-constant (a weekly mean of hour, say); the
  probe and the coordinator's source read already cover calendar averages.
- Related requests of round 3's researcher (2026-11-24): the perp premium over the index can be read only as
  bin-close snapshots or as an hourly rolling mean, so a daily mean premium is out of reach without (a); and
  `funding_mean(n)` counts settlements, so the same n spans half the hours on a coin with 4-hour funding: a
  funding window measured in hours would need a time-based function.
- Status: DONE. Approved by delegation 2026-11-25 (see the entry of that date at the end of this file); built,
  audited, re-keyed and sealed on 2026-11-26 in the batch re-key (kernel 7d923e7e2375986d; audits/AUDIT_LOG.md,
  round 8). As built: tf_last(x, tf) and tf_mean(x, tf) on the existing timeframe machinery (LANGUAGE.md
  section 6); no tf_sum; the timeframe functions for fields are unchanged.

## 2026-11-25 (coordinator) Decision by delegation: one semantic re-key for KP-016, KP-018 and KP-019

- The question, put to the human on 2026-11-25 after the counted trial 7eadbeeaf2adc98d: either one re-key
  that carries the two requests of generation 2's researchers (KP-018 and KP-019), on which KP-016 could ride
  at no extra machine time, or more rounds on the kernel as it is. The coordinator recommended the re-key.
  The human's answer, in his words: "decide whats the best". The coordinator decides for him and records it as
  that: an approval by delegation for this batch only, as with KP-015. It is not a standing delegation; every
  later kernel change needs the human's approval again, and he may strike any item below until the re-key.
- Decision: build the batch now, before any further round. Reasons: (1) all four rounds of generation 2 were
  shaped by the same two obstacles (LESSONS 16 to 33; generations/gen002/REPORT.md), the next round would be
  shaped by them again, a round costs about one usage window and a counted trial raises M for ever; (2) a
  semantic re-key costs about 13 machine hours whatever its size, so what needs one goes into this one;
  (3) KP-016 makes the bound stricter in the unit where the count has no pass to spare, costs little power
  there (0.81 to 0.905 at true Sharpe 1.5 on the stored rows) and changes no past result (no trial is Tier 1).
- In the batch. KP-019: a way to sample or aggregate a DIMENSIONLESS expression over one of the existing
  timeframes (complete bins only, anchored and visible as the existing timeframe functions), in the smallest
  form that serves the requests on record. KP-018: the sandbox prints, for unit top30 and on DEV rows only,
  G6's speed-limit statistic, the DEV reading on next30, gross funding paid and received, and the average
  number of names held. KP-016: the pooled 3% bound is counted over the pairs with a positive DEV Sharpe. Of
  KP-017: the top30 calibration stores the per-lag details of G6 (the only way to examine S1), and the items
  listed there under "Code, at the next semantic re-key", each only where the design shows that it changes
  no outcome on the stored rows.
- Not in the batch: the text items of KP-017 and KP-014 (a text-only re-key keeps the seal and the trial ids
  and can be made at any time with the human's approval); KP-002, KP-004, KP-005, KP-010; any change of the
  G6 statistic, of costs, of a gate or of a threshold other than by KP-016's rule; any new calibration family.
- Expected, written before the build: every row of the existing calibration programs comes out identical to
  the sealed artifacts (ledger/calibration_5ea66b0fb79ca267.json, ledger/ucalibration_5ea66b0fb79ca267.json);
  thresholds top30 0.10 (0 of 165 and 1 of 225 at 0.10) and core 0.05 (26 of 1144 and 18 of 1130 at 0.05;
  44 of 1144 and 35 of 1130 at 0.10). A deviation is a finding to explain before the seal, not a number to
  accept.
- Known limit (corrected 2026-11-25 after the design; the first wording, committed as 480d016, said that the
  calibration families hold no sampled book and called the margin wide). The top30 families do refresh at a
  calendar anchor: momentum and reversal change their weights only at the 23:00 bar, carry at the settlement
  bars. What no family has is a weekly anchor, and that gap is not new with KP-019 (weekly books can already
  be written from weekly fields). The small null pass counts of unit top30 come from the families' costs, not
  from G6, so the bound is not measured for a book that is cheap to trade: see KP-020 for the evidence at hand
  (under 3% in a small sample) and for the interim rule. G6 itself is not favoured by a calendar anchor (the
  design: lagged copies of the book's own weights, the same settlements and costs at every hour). No new
  calibration family in this batch.
- Order: design (no kernel file changed) - the coordinator's gate - build on branch kp019-build - tests -
  independent audit, and the coordinator's own review of the parts in which a mistake corrupts every result
  (the new function's causality and locality, the seal's count) - re-key - both calibrations, unattended -
  pre-seal reading - seal - selftest - recount - merge. Until the seal: no research round, no counted trial.

## 2026-11-25 (coordinator, design of the batch re-key) KP-020 A calibration family that is cheap to trade, for unit top30

- Problem: the pooled bound of unit top30 is measured on three families that lose money to their costs in the
  null worlds (they refresh daily), so their small null pass counts say little about a book that is cheap to
  trade, the kind KP-019 makes easier to write. G6 does not protect against luck (KP-017 measurement: the two
  luckiest worlds of the candidate both passed G6). Found by the builder of the batch re-key, who showed that
  the decision entry's first "known limit" was worded wrongly.
- Evidence at hand (audits/kp017/results.jsonl: null worlds built from DEV-period rows, two programs with a
  turnover of about 50 a year, 64 worlds each; counted by the coordinator): with costs switched off, which is
  the limit of a cheap book, 15 of 128 evaluations pass G1, 4 pass every gate but G6, and 1 is Tier-1-like at
  0.10 (1 of 58 with a positive DEV Sharpe); with costs on, 5 pass G1 and none passes the other gates. So the
  rate lies under 3% in this sample, whose upper 95% bounds are about 4% (of all) and 10% (of DEV-positive).
- Proposed change: add to the top30 calibration one or two families with a weekly anchor (momentum and
  reversal on weekly bars, say), 200 worlds per null each, counted in the pooled bound and in the family
  bound; oracle cells for them only if the power of a weekly book is wanted. It needs a pilot first (R-R
  refuses a seal when a family keeps under half of its designed pairs).
- Cost: a semantic change (omr/programs, omr/ucalibrate.py, CONSTITUTION section 8), a pilot, a re-key and
  both calibrations again, with about a fifth more top30 calibration time per family. Possible effect: a lower
  top30 threshold (at 0.05 the slowest oracle cell has a power of 0.48).
- Interim, in force from 2026-11-25 (RESEARCH_PLAYBOOK section 4b): no Tier-1 result of unit top30 is admitted
  to the pool before the coordinator has run the per-program measurement in null worlds and put both to the
  human.
- Status: open (needs the human's approval; a candidate for the next semantic re-key after the batch).

## 2026-11-26 (coordinator, audit of the batch re-key) KP-021 The node limit can be exceeded by one

- Source: the independent audit of the batch build (audits/AUDIT_LOG.md, round 8, the build), finding 4.
- Problem: LANGUAGE.md limits a program to MAX_NODES = 120 expression nodes. The checker tests the limit when it
  enters a node. The field name inside btc(field), the field of a timeframe function and, since KP-019, the
  timeframe name of tf_last / tf_mean are counted afterwards without a test, so a program whose last counted
  node is such a name is accepted with 121 nodes.
- Proposed change: either test the limit after those three increments (semantic: a program with exactly 121
  nodes would be refused; none is known in strategies/ or omr/programs/, to be confirmed at the build), or say
  in LANGUAGE.md that such a name may be the 121st node (text only).
- Expected effect: none on any existing result.
- Status: open (needs the human's approval). Not in the batch re-key of 2026-11-25: its approval names its
  items, and the batch keeps the new functions consistent with btc(field).

## 2026-11-26 (coordinator, delta audit of the batch re-key) KP-022 A sandbox run that faults before its row leaves no row

- Source: the delta audit of fix pass 1 (audits/AUDIT_LOG.md, round 8, the build), a note.
- Problem: U8 wants every sandbox run to leave its row before anything is printed. The batch re-key closed this
  for the new top30 readings. Before them it is still open, as it was at 469c1cd: an exception in the base DEV
  run, in the benchmark run or in the summary, and a stage-1 kernel fault that is raised as an exception rather
  than returned as a code, end the run with a traceback and no row. No metric is printed on that path, so
  nothing leaks; the count of runs is one short.
- Proposed change: omr/sandbox.py appends a kernel_fault row on any exception after the program is parsed
  (semantic).
- Expected effect: none on any result.
- Status: open (needs the human's approval; a candidate for the next semantic re-key).

## 2026-11-26 (coordinator, recount of the seal) KP-023 A stale comment at NULL_FAULT_MAX

- Source: the independent recount of the seal of 2026-11-26 (audits/AUDIT_LOG.md, round 8, the seal).
- Problem: the comment of NULL_FAULT_MAX in omr/constants.py still says "submitted pairs neither evaluated nor
  liquidated / submitted". Since KP-017 item 3 the share is counted over the candidate pairs (the submitted
  pairs plus the chosen draws that failed stage 1), as CONSTITUTION section 8 (c) and omr/calibrate.py say.
- Proposed change: correct the comment. The file is in the semantic set, so it rides on the next semantic
  re-key; no behaviour changes.
- Expected effect: none.
- Status: open (needs the human's approval).

## 2026-11-26 (coordinator, from generation 3's researcher) KP-024 A stale heading in CONSTITUTION section 13

- Source: the researcher of generation 3, round 1, stage 1 (a contradiction found while reading).
- Problem: the heading of CONSTITUTION section 13 still reads "KP-015: the universe unit top30 (built 2026-11-19;
  NOT in force until the human approves the re-key)". The unit has been in force since the seal of 2026-11-23.
- Proposed change: correct the heading (text only; it can go with the text items of KP-014 and KP-017 in one
  text-only re-key, which keeps the seal and every trial id).
- Expected effect: none on any result.
- Status: open (needs the human's approval).

## 2026-11-26 (coordinator, from the meta-review) KP-025 G2 charges both funding legs of a book that pays and receives equally

- Source: generations/META_REVIEW_2026-11-26.md, section 4 (Q2); LESSONS 42.
- Problem: G2's stress multiplies funding paid by 1.5 and funding received by 0.5, per symbol and settlement. A
  dollar-neutral top30 book that never reads funding pays and receives about the same gross amount, so the
  stress is a standing charge of half its gross funding flows. On DEV it took 0.53 to 0.77 Sharpe from the
  eight books with readings (sandbox rows 40 to 48), more than G4's doubled costs in each; in VAL it took 0.45
  from the one counted top30 trial. It is not a market scenario: a market-wide rise in funding lifts what the
  short leg receives as much as what the long leg pays.
- Question for the human: is G2 meant to tax every book that holds both legs, or only a book that lives on net
  funding income? If the second, a stress on NET funding (net received x 0.5, net paid x 1.5) keeps that
  protection.
- Cost of a change: semantic (a build, an audit, a re-key and both calibrations, about 13 machine hours); every
  later trial gets a new kernel id.
- What would be lost: the per-leg charge also covers a venue whose funding differs on both legs at once.
- Note: the change would not have altered any verdict so far; each book that failed G2's reading failed other
  items too.
- Status: open (needs the human's approval; not urgent).

## 2026-11-26 (coordinator, from the meta-review) KP-026 The rebalance rule trades every name when any name is outside its band

- Source: generations/META_REVIEW_2026-11-26.md, section 4 (Q5).
- Problem: weekly top30 books rebalanced 573 to 668 times in the 912 days of DEV although their targets changed
  about 130 times (generation 3 run logs); their costs per unit of gross (up to 0.45) exceed the estimate from
  the target changes (about 0.22). The engine rebalances the whole book whenever one name is 0.01 away from
  its target.
- Proposed first step: a cost decomposition on DEV (how much of a weekly book's costs comes from target changes,
  from drift traded back, from names entering and leaving). No kernel change before that measurement.
- Expected effect of a per-name band, if adopted later: an estimated 0.1 Sharpe or less for weekly books.
- Status: open (a measurement first; any change is semantic and needs the human's approval).

## 2026-11-26 (coordinator, from the meta-review) KP-027 Two stale texts in the kernel

- Source: generations/META_REVIEW_2026-11-26.md, section 6.
- Problem: (1) the comment at UNIVERSE_G6_LAGS and UNIVERSE_G6_MEMORY_MAX in omr/constants.py still says
  "PROVISIONAL (to be confirmed by measurement before the re-key)", though the choice stands and the kernel has
  been sealed twice since; (2) the top30 verdict lists 0.025 among the qualifying thresholds, though the
  smallest p in top30 is 1/21, so that threshold cannot be reached (harmless: the rule takes the largest).
- Proposed change: correct the comment; say in the verdict or in CONSTITUTION section 13 that 0.025 is out of
  reach in top30. Both ride on the next re-key of their kind.
- Status: open (needs the human's approval).

## 2026-11-26 (coordinator) Decision by delegation: the direction after the meta-review

- The question put to the human (2026-11-26, with generations/META_REVIEW_2026-11-26.md): (1) the direction: at
  most two more cheap rounds on untried timing ideas (A), a pause (B), or a stop (C); (2) what the bot should
  look for: timing skill only, as the scorer is built, or also steady premia, which it excludes by design; (3)
  which account size and order type the cost rate should stand for. The coordinator had recommended A, then B.
- The human's answer, in his words: "decide whats the best". As with KP-015 and the batch re-key, this is
  recorded as a delegation of THESE decisions, not as a standing one.
- The decision.
  1. Direction: no further round of timing ideas is ordered now, and option A is withdrawn by the coordinator
     who recommended it. Reason: on a second reading, the two ideas named for it (calendar timing on BTC/ETH,
     crowded leverage as a time series on BTC/ETH) do not pass the entry rule this project adopted the same day
     (RESEARCH_PLAYBOOK 8b): nobody can name outside evidence of an effect of the size the gates require (a true
     Sharpe of 1.0 to 1.5 in unit core), and the meta-review itself gives every item of its agenda a low prior.
     Ordering them would spend two usage windows on rounds the project already expects to fail. The door stays
     open: a timing idea that passes the entry rule can be registered at any time.
  2. What the bot should look for: the question is taken up, in the only form that changes nothing yet. The one
     source of return in this market that is documented outside this project is the funding premium, earned
     without price risk by holding a coin and being short its perpetual. The scorer excludes it by construction
     (G6 credits timing only; G2 halves funding income), and the perps-only funding rules tried so far carried
     price risk and failed. Before any change of the constitution is even proposed, a FEASIBILITY AND DESIGN
     STUDY is ordered (KP-028, below): what that premium was worth on DEV after realistic costs, what it would
     take to score it honestly (a spot leg or its proxy, gates that fit a premium, the stresses it must survive),
     what a build would cost, and what the risks are that no backtest shows. No kernel file changes in the study.
  3. The cost basis: unchanged. A different rate would not have altered one verdict so far, lowering it could
     stop the top30 seal, and no account size is known. It is asked again only if a build is proposed.
- What this decision does NOT cover: any change of the kernel, of a gate or of the objective; any build; any
  counted trial. The study's result and the coordinator's recommendation go back to the human before anything
  of that kind, with the plain statement of what the premium can and cannot be expected to earn.
- Why this and not a stop (C): one bounded study turns the open question into numbers; after it a stop is still
  possible, and better founded.

## 2026-11-26 (coordinator) KP-028 A premium unit: funding carry without price risk, scored under its own guard (study only)

- Source: the meta-review (section 4, Q4) and the decision above.
- Problem: the scorer admits timing skill only. The funding premium (long the coin, short its perpetual, the
  funding received) is the best-documented return in this market and cannot pass by construction. Whether it
  is worth a unit of its own is not known: its size on DEV after costs, its drawdowns when funding turns, the
  margin a short perpetual needs through a squeeze, and the form of an honest test are all unmeasured here.
- Ordered now: a feasibility and design study by a fresh designer (no kernel file changed; DEV rows only, read
  through the kernel's own loaders; the measurement itself run by the coordinator). It answers: the data (the
  index price as a proxy of the spot leg, or spot prices as a new data source under CONSTITUTION 3.2); the
  premium on DEV per coin and for simple static books, after costs; the risks a backtest does not show
  (the venue itself, funding regimes, the margin of the short leg); which gates carry over, which must be
  replaced and by what; how VAL would be spent (one counted read of the plain premium, then overlays against
  it); the size of the build and of its calibration.
- Status: STUDY STOPPED by the coordinator on 2026-11-27, about an hour after it was ordered and before any
  measurement on real data (the designer had only begun to read; nothing of it is in the repository). Reason:
  asked for the account size, the human answered: about 100 USD of his own, the aim of a funded account once an
  edge is found, and "it is okay to not earn than to lose". At that size the premium is worth a few dollars a
  year, and a funded account offers no spot leg to hold against the short perpetual, so the study could not
  lead to anything he can use. The question it would have answered stays open for a larger account. Nothing
  here is approved for a build.
  CORRECTED 2026-11-27, the same night (the wording above was committed as 76a737e): the coordinator had
  misread "get funded". The human did not mean a funded trading account; he meant money he might add later,
  and then said the system is for himself only. He puts his account at 1,000 USD. The stop stands, for one
  reason only: at 1,000 USD the premium is some tens of dollars a year, and the human directs the search to
  continue in unit top30 (entry of 2026-11-27 below).

## 2026-11-27 (coordinator) The human's direction: the top30 search continues; the account is about 1,000 USD, his own

- What the human said, in his words (2026-11-27, after the coordinator's plain account of the odds): "we just
  need to find that golden edge"; "obviously the obvious idea wont work we have to be 1% of all the people we
  cant be but we are trying"; "we just need to be consistent not losing anything is it okay to not earn than
  to losing"; "lets still go ahead with the 30 coin i have funds on me 1000 is enough"; "still i want it for my
  self only".
- What the coordinator told him first, and stands by: no edge has been found in 28 ideas and 6 counted trials;
  the independent review judges the top30 search unlikely to succeed as set up; doubling an account in a month
  is about 2.3% a day and can only be aimed at with leverage that ends the account; the tests will not be
  loosened to produce a pass.
- What follows from his direction (it is his to give, and it supersedes point 1 of the delegated decision of
  2026-11-26):
  1. Research continues in unit top30. Generation 3, round 3 is ordered.
  2. The account (open decision 11): about 1,000 USD of his own, market orders assumed. A weekly 30-name book
     can be placed at that size, and the cost rate of 12.5 bps per side is cautious but reasonable for it. The
     rate stays; nothing in the kernel changes.
  3. KP-028 stays stopped (some tens of dollars a year at that size).
  4. How the rounds change, so that trying costs less and reaches further (RESEARCH_PLAYBOOK 8b, amended
     2026-11-27): the stop list stands; the bar check stays as arithmetic; outside evidence is stated but its
     absence no longer bars an idea, because he asks for ideas that are not the obvious ones; a round is a WIDE
     SCREEN of ten to twelve compactly registered ideas, one default run each against one strict screen fixed in
     advance, the fuller treatment only for a survivor.
  5. What does not change: pre-registration on the remote before any run; DEV only until a counted trial; the
     coordinator's reading and recorded decision before any counted trial; M counts every counted trial; KP-020's
     per-program measurement before the pool; the forward test before anything goes live; going live is the
     human's own explicit decision.
- The price of the wide screen, stated before its first use: more ideas per round means more chances for a
  no-skill rule to pass the DEV screen. The screen is strict and reads the readings nobody has tuned to, but
  it cannot tell VAL winners apart (LESSONS 35). The protection is unchanged: one counted trial per survivor at
  most, counted in M.

## 2026-11-27 (coordinator) Decision by delegation after generation 3: test the premise of the "place" gap before any build

- What was put to the human: generation 3's close (62 ideas, none passed; the weekly top30 search exhausted for
  practical purposes) and, at his question, the gaps between what the project has and an edge that could pass:
  strength, information, place, speed, proof, capital; with the order the coordinator would attack them in
  (place, then information, then proof) and the plain statement that the odds stay low.
- The human's answer, in his words: "continue go ahead what u think is best". Recorded as a delegation of THIS
  decision.
- The decision. The place gap is attacked first, but not by a build. A unit for the coins ranked below the top
  30 would cost a design, a build, audits and both calibrations again, and its premise (that there is more to
  find where a small account is not at a disadvantage) has no support so far: of the 42 runs whose next30 DEV
  Sharpe the sandbox has logged, one read 1.0 or more, 16 were above 0, and their mean is -0.265. Those
  programs were written for the top 30, so that is not a test of the premise either. The sandbox already reads any top30 program on ranks 31 to 60 (the
  next30 reading of KP-018), so the premise can be tested with the tools as they are, in one round:
  GENERATION 4, ROUND 1, a tier premise test. About twelve ideas whose mechanism belongs to the less liquid
  tier, each one default run, read first on next30.
- The reading rule, fixed now, before any idea is written. Let k be the number of the round's ideas whose next30
  DEV Sharpe is 1.0 or more with the registered sign. With no edge at all, one such reading in about 18 is
  expected by chance, and three or more of twelve in about 3 rounds of 100. So: k of 3 or more: the coordinator
  proposes the build of a unit for the less liquid tier to the human, with the round's numbers and the costs. k
  of 2 or fewer: the place gap is closed as a front for these data, no unit is proposed, and the coordinator
  goes on to the information gap by a desk study of which other data are free, long enough and clean enough
  to be admitted.
- What this decision does not cover: any change of the kernel, any build, any counted trial. A next30 reading is
  a DEV reading of a program written for another unit, after the top30 cost rate, with one number and no stress;
  it can justify a proposal and nothing more. An idea that happens to pass the ordinary top30 screen W1 to W8
  is handled as in generation 3.

## 2026-11-27 (coordinator) Outcome of the tier premise test: k = 2, the place gap is closed as a front; the desk study of other data is ordered

- The test (generation 4, round 1; plan pre-registered in commit e116ad8 before any run): twelve ideas whose
  mechanism belongs to the less liquid coins, one default run each, read first on next30 (ranks 31 to 60).
- The result, counted by the researcher and again by the coordinator from the sandbox log: k = 2 of twelve
  (impact-conditioned reversal 1.259; trade size against the premium 1.559). Six of twelve above 0, mean
  -0.106; two read -1.0 or worse. Both hits lost in every DEV year in unit top30. With no edge, two or more of
  twelve happen in about 14 rounds of 100.
- The rule fixed in advance (entry above, "test the premise of the place gap before any build") says for k of
  2 or fewer: the place gap is closed as a front for these data and no unit is proposed. So it is: NO proposal
  of a unit for the less liquid tier goes to the human. The readings stay in the log; no mirror of any of them
  is registered.
- The next step under the same decision: a desk study of which other data are free, long enough and clean
  enough to be admitted under CONSTITUTION section 3.2 (the information gap). Ordered on 2026-11-27 from a
  fresh analyst: documentation, file listings and published papers only; no data rows of the held-back period;
  no account, key or personal detail in any request; a note in scratch; no project file changed.
- What the study can lead to, and what it cannot: if a source qualifies, the coordinator files it here as an
  OPEN proposal with the admission evidence, for the human. Admitting a dataset is a re-key of the semantic
  part (a build, audits and both calibrations again) and is his decision, as is any account or licence a source
  asks for. If none qualifies, that is recorded and the choices left are put to him again (STATE.md, open
  decision 13). The delegation covers the study, nothing after it.

## 2026-11-28 (coordinator, from the desk study of other data) KP-029 The spot market of the same coins as a dataset: a premise study on DEV first (OPEN, the human's decision)

- The desk study (notes/desk_study_other_data_2026-11-28.md; ordered under the delegation of 2026-11-27, done
  by a fresh analyst on documentation, file listings and papers only): 53 candidate sources were checked
  against CONSTITUTION 3.2. ONE passes all five tests and carries per-coin information that changes within
  days: Binance SPOT klines, 1h, of the same coins (quote volume, number of trades, taker-buy volume of the
  spot market; the kernel today sees the spot market only as a price, the index).
- The admission evidence, as the analyst verified it on the archive's listings on 2026-11-27 and 2026-11-28:
  (a) history: BTCUSDT from 2017-08, LINKUSDT 2019-01, DOGEUSDT 2019-07, SOLUSDT 2020-08 (its listing month);
  all 152 perpetuals listed by 2022-06-30 have a spot USDT folder, delisted ones included; in a sample of 40
  the spot pair began on or before the perpetual in 40, and 9 spot pairs ended before their perpetual. (b)
  bar open time on the same exchange clock; microseconds from 2025-01-01. (c) the live REST endpoint serves
  the same hours without a key. (d) free, under the archive's dataset terms (see below). (e) written once in a
  backfill of 2021-06, one rewrite since (every 2022-03 file on 2022-09-02); checkable by the kernel's
  stored-row comparison. About 0.3 to 0.5 GB for 150 symbols. Traps for an adapter: a spot pair can stop while
  the perpetual trades (unknown, never zero volume); 1000-prefixed perpetuals map to the unprefixed spot pair;
  one spot name appears to have been reused for another coin (its unbroken listing is verified, the reuse is
  general knowledge), so a join needs a price-agreement guard.
- What speaks against it. Spot data are as public as the perpetual data: this adds a second view of the same
  trading, it does not close the information gap. No published evidence was found that spot against perpetual
  volume or flow says which coins beat which over a week. The analyst's estimate: well under one chance in ten
  that a rule built on it clears the bar on the held-back data. Of the 46 ideas put to the wide screen so far,
  most of them weekly market-neutral books as these would be, none passed.
- The coordinator's recommendation: NO build now. First a premise study on DEV only, with the tools as they
  are, in the manner of the tier premise test:
  - only spot files of months up to 2022-06, for the symbols that were ever in the unit during DEV, into a
    study folder outside data/ and outside git; perpetual rows only through the kernel's own loaders with the
    dev_end ceiling; no VAL row of any kind;
  - the books scored by the kernel's own engine if it takes the study's weights read-only, else by an
    evaluator that first reproduces the sandbox's DEV Sharpe of three registered weekly programs to within
    0.10;
  - at most six hypotheses, each with its sign, its features and its defaults written into a plan that is
    committed and on the remote BEFORE the first spot file is opened; one default run each;
  - the rule, fixed now: a hypothesis passes if it meets the wide screen of playbook 8b as far as that can be
    computed outside the sandbox, with the floor before costs raised from 1.5 to 1.85, AND then holds at its
    corners, AND beats its control (the same book with the perpetual's own volume or flow in place of the
    spot input: the new data must add to what the kernel already has). If at least one hypothesis passes, the
    coordinator brings the human the proposal to admit the dataset, with the numbers. If none passes, the spot
    front is closed, the dataset is not proposed, and the search is parked.
- What is the human's decision, and is not covered by any delegation so far: (1) whether the premise study is
  run at all (a few hours of worker time; no kernel file changes; DEV is spent for these inputs once it is
  run); (2) if a hypothesis passes, whether the dataset is admitted: a re-key of the semantic part, with a
  build, audits and both calibrations (about 13 machine hours).
- A ruling on the stop list (the analyst's question 4). The class "weekly market-neutral rank books on price,
  volume or flow residuals" was closed on the perpetual's own fields. A quantity that sets the spot market
  against the perpetual is a new input and may be registered in the premise study; its plan states the base
  rate of the wide screen (0 of 46 passed).
- Not proposed, with the reason (details in the note):
  - Page views of encyclopedia articles: fast and per coin, but the traffic classes changed on 2020-04-29
    inside DEV, the coin-to-article map is hand-made and open to hindsight, the evidence is weak and partly of
    the opposite sign, and the operator asks automated clients for contact details. Nothing of the human's is
    sent to any service without his word.
  - Market-wide series (positioning reports for CME bitcoin futures, volatility and dollar indices): they
    pass the admission tests, but a market-wide state can only take weeks out of a book that already earns,
    and no such book exists.
  - Trade-by-trade files: admissible, but 0.5 to 1 TB for 150 symbols, and what they add is a flow book of a
    closed class.
  - Open interest and positioning ratios (most coins from 2021-12; files rewritten again in 2026-11), order
    book depth (from 2023), liquidations (2023 to 2024, one contract family), options indices (from 2021 or
    2023), free tiers of on-chain and market-cap vendors (one to three years, or an account): they fail (a),
    (c), (d) or (e).
- Three side findings for the human:
  1. The archive's dataset terms (version 1.0, dated 2026-08-26, older than the project; read again by the
     coordinator): a non-commercial share-alike licence; permitted is "algorithmic historical backtesting for
     purely personal non-production research"; excluded is "live proprietary trading execution". They cover
     the kernel's present data too. Research and the paper forward test are the first kind of use. Whether and
     how these terms bear on live trading is for the human to settle before any step toward it, together with
     the venue; the project reports the clauses and interprets nothing.
  2. The forward recorder of open interest (tools/record_metrics.py, KP-015) has never run: there is no
     records/ folder. It needs a schedule on the human's machine to be of any use, and what it stores can
     never enter DEV or VAL. Started only if the human wants the project kept alive for years.
  3. From this network several other exchanges' data sites fail their certificate checks. Not worked around.

## 2026-11-28 (coordinator) The human's decision on KP-029: the premise study is run

- Put to the human on 2026-11-28 with the desk study's result, the low odds as the analyst states them, the
  remark that the study draws on the workers' weekly usage allowance, and three choices: run the one cheap
  check (the coordinator's recommendation), park the search now, or stop the project.
- His answer: he chose "Run the cheap check (Recommended)", which was described to him as: test a handful of
  spot-market ideas on pre-2022 data only, under a pass rule already written down; a few hours of worker
  time; no change to the scorer; if nothing passes the search is parked; only a pass brings a proposal to
  build.
- What it covers: the premise study of KP-029 on DEV only, under the rule in that entry, which was committed
  and on the remote (6a1e7ac) before his answer and before any spot data file was opened. It is run as
  generation 4, round 2, outside the sandbox: PLAN version 2 and the study's scripts (studies/kp029/) are
  committed and on the remote before the first spot file is downloaded.
- What it does not cover: the admission of the dataset, any change of a kernel file, any build, any counted
  trial, any reading of a VAL row. If a hypothesis passes, the study is checked by an independent auditor
  before the coordinator brings the human the proposal to admit the dataset. If none passes, the spot front is
  closed and the search is parked, as he was told.

## 2026-11-28 (coordinator) Outcome of KP-029's premise study: no hypothesis passed; the spot front is closed, the dataset is NOT proposed, the search is parked

- The study (generation 4, round 2; pre-registered in commit 64ba281 before any spot file was downloaded): three
  hypotheses on the spot market of the same coins, scored by the kernel's own interpreter and engine outside the
  sandbox, on DEV only; 1,911 monthly spot files of 114 pairs, 99.998% of in-play hours usable.
- The result, recounted by the coordinator from the study's run log: Sharpe before costs 0.193, -0.891 and 0.242
  against the floor of 1.85; each also failed G4's and G2's readings, next30 and the years item. No control and
  no corner was reached; 3 evaluations of the cap of 14; nothing void, nothing amended after the first spot file.
- By the rule in KP-029: the spot front is CLOSED and the dataset is NOT proposed for admission. KP-029 is closed
  with this entry. No audit is due (it was owed only for a pass). No kernel file changed at any point.
- The search is PARKED, as the human was told when he chose the check: the coordinator starts no further round.
  The kernel stays sealed; a single idea he brings is tested in one short run against the wide screen.
- Still open for the human, unchanged: the rule set's confirmation, the kernel proposals KP-020 to KP-027 and the
  older ones, the data terms before any step toward live trading, the forward recorder (STATE.md's list).

## 2026-11-29 (coordinator) The human's direction after the park: keep looking, in free data

- What was put to the human on 2026-11-28 and 29: the spot study's result (0 of 3), the search parked, and the
  three things that would reopen it. He asked "so i need paid data after all?"; the coordinator answered no: no
  evidence that paid data would work, and at about 1,000 USD a subscription costs more than a passing rule
  could earn.
- His answer, in his words (2026-11-29): "not everything we need is paid we just need to keep looking for it".
- The coordinator's reading, said to him in the same turn so that he can correct it: the search is REOPENED in
  one direction, free data. It covers: looking further for free sources, and testing a free candidate by a
  premise study on DEV only, outside the sandbox, under a pass rule and data rules written before its data are
  opened, in the manner of KP-029. It does not cover: any paid source, any account, key or detail of his sent to
  a service, any change of a kernel file, any build, any counted trial, any money. A pass still goes to an
  independent auditor and then to him as a proposal; the admission of a dataset stays his decision.
- A bound the coordinator sets on itself: one candidate at a time, each closed by its rule; after each, the
  human is told plainly what is left in free data. The list is short (below) and is not to be padded.

## 2026-11-29 (coordinator, under the human's direction of the same day) KP-030 Finer bars of the same perpetuals (1-minute klines): a premise study on DEV first (OPEN)

- A gap in the desk study of 2026-11-28, found by the coordinator when the human said to keep looking: its list
  of candidates (the coordinator's own) had no finer bars of the data the kernel already uses. The exchange's
  archive publishes the same klines at one minute, in the same format and under the same terms as the hourly
  files the kernel reads. By general knowledge (to be verified on the archive's listings before anything else):
  monthly files from each contract's first month, delisted contracts kept, a megabyte or two per symbol and
  month. Admission would be the easy kind: the same source, clock, columns and revision check as klines.
- What it adds: what happens INSIDE the hour, which hourly bars cannot show: the realized variance of one-minute
  returns and its up and down halves, jumps, and the timing of volume and taker flow within the hour. It is
  public data, as everything here is; but it is finer than any input of the 75 ideas so far.
- Outside evidence, from general knowledge and to be checked by the researcher: for stocks, measures of this
  kind built from intraday returns (realized skewness; the signed part of jump variation) are among the
  better-documented predictors of the next week's cross-section; for cryptocurrencies a few papers report
  realized higher moments predicting weekly returns. What speaks against it: this project's own higher-moment
  books, measured on hourly bars, failed (LESSONS 57, 58); bets against pressure lost in every DEV year (LESSONS
  56); none of the 49 ideas put to a wide screen so far passed. The coordinator's estimate: under one chance in
  ten that anything here clears the bar on held-back data.
- NO build. A premise study on DEV only, as KP-029's, reusing its scoring path (the kernel's own interpreter,
  stage 1 and engine called from outside; the new series served through the loader argument; studies/kp029/ is
  not modified, new code goes to studies/kp030/). Generation 5, round 1; the plan and the code are committed and
  on the remote BEFORE the first one-minute file is downloaded.
- The pass rule, fixed now, before any one-minute file exists here: a hypothesis passes if it meets the wide
  screen of playbook 8b with the floor before costs at 1.85, AND then holds at both corners (rule S10), AND
  beats its control by at least 0.5 of DEV Sharpe before costs, every run with its truncation test passed. The
  CONTROL is the same book with the quantity measured from the kernel's HOURLY bars in place of the one-minute
  measurement, on the same coins and weeks: the finer bars must add to what the kernel already has. At most six
  hypotheses, at most two of one mechanism class, each with its sign, features and defaults in the plan; no
  mirror or close relative of a logged run (a logged hourly form may serve as a control). At most 14
  evaluations. If at least one passes: an independent audit, then the proposal to admit the finer bars goes to
  the human. If none passes: the front is closed and the dataset is not proposed.
- The data rules, fixed now, by asking what was true at the time:
  - No file of a month after 2022-06 is requested or read; rows after 2022-06-30 23:59 UTC are dropped.
  - A one-minute bar belongs to the hour that contains its open time; a value for hour t is built only from
    the minutes of hour t, so it is known at the close of hour t, as the hourly bar is.
  - A minute without a bar inside an hour that the kernel's own table holds as traded had no trade: it adds
    zero volume and a zero return. An hour the kernel's table does not hold as usable stays unknown.
  - The consistency guard: the one-minute bars of an hour must add up to the kernel's hourly bar (quote volume
    within 0.1%, the last close equal to the hourly close within 0.1%); an hour that does not is unknown for
    the minute-built series. TRIPWIRE: if more than 0.5% of in-play coin-hours fail it, the files and the
    kernel's table disagree in kind, and the runner stops before any evaluation for a report.
- What is left in free data after this, for the record and not to be padded: (1) the trade-by-trade files of
  the same archive (every trade with its size; hundreds of gigabytes for DEV alone, and worth the weight only if
  the one-minute bars show something); (2) attention data (page views of encyclopedia articles, counts of news
  items), a different kind of information from market data but messy, with weak evidence, and for the page views
  needing the human's consent to send a contact address; (3) other exchanges' archives, which this network could
  not reach and which are not to be reached around. Nothing else that is free, long enough and clean is known.

## 2026-11-29 (coordinator) Outcome of KP-030's premise study: no hypothesis passed; the one-minute front is closed, the dataset is NOT proposed

- The study (generation 5, round 1; pre-registered in commit 772ce5b before any one-minute file was downloaded):
  three hypotheses on one-minute bars of the same perpetuals (the up and down halves of one-minute variance; a
  fast change of one-minute price impact; the bunching of taker buying inside the hour), each with a control
  built from the kernel's hourly bars, scored by the kernel's own interpreter and engine outside the sandbox,
  on DEV only; 1,908 monthly one-minute files of 114 perpetuals, 99.71% of in-play hours agreeing with the
  kernel's hourly bar within 0.1%.
- The result, recounted by the coordinator from the study's run log: Sharpe before costs -0.112, -0.043 and
  -0.150 against the floor of 1.85; each also failed G4's and G2's readings, next30 and the years item. No
  control and no corner was reached; 3 evaluations of the cap of 14; nothing void, nothing amended after the
  first one-minute file.
- One blemish, recorded and not offered as a reason: the unknown hours (0.293%, under the tripwire of 0.5%)
  fell together, and the books had no cross-section at 6 and 14 of 113 weekly decisions. The tripwire was the
  coordinator's and counted the wrong thing (LESSONS 76). The readings leave no room for it to matter.
- By the rule in KP-030: the one-minute front is CLOSED and the dataset is NOT proposed for admission. KP-030 is
  closed with this entry. No audit is due (it was owed only for a pass). No kernel file changed at any point.
- Of the three things KP-030 listed as left in free data: the trade-by-trade files are NOT pursued (they were
  worth their weight only if the one-minute bars showed something); other exchanges' archives stay unreachable
  and are not reached around; attention data are the last candidate and are filed next, as KP-031.
- Still open for the human, unchanged: the rule set's confirmation, the kernel proposals KP-020 to KP-027 and
  the older ones, what the scorer should credit, the data terms before any step toward live trading, the
  forward recorder (STATE.md's list).

## 2026-11-29 (coordinator, under the human's direction of the same day) KP-031 Attention data (page views, news counts): the last candidate on the free list; a stage of facts first (OPEN)

- What it is: counts of public attention to a coin, made outside the market: daily views of the coin's
  encyclopedia article (the Wikimedia page-view service, from 2015-07) and daily counts of news items that name
  the coin (the GDELT project's news index). The desk study of 2026-11-28 short-listed the first (SL-2) and set
  both aside: the page views for a contact requirement, a change of definition on 2020-04-29 and a hand-made map
  from coin to article; the news counts for the weight of the raw files (about 175 GB a year) and poor coverage
  of small coins. A new fact for the news counts, by general knowledge and to be verified: the same index
  answers a query with a daily time line, so the raw files would not be needed.
- Why now: it is the last of the three things KP-030 listed, and the only one of a different kind from the
  exchange's own tape, which three premise studies have now searched. What speaks against it: the outside
  evidence is weak and of mixed sign (attention predicts the market's return upward over weeks in one known
  paper; the fading of attention spikes is a stock result with one uncosted paper on cryptocurrencies); bets
  against pressure lost in every DEV year here (LESSONS 56). The coordinator's estimate: a few chances in a
  hundred.
- The contact point, decided: the human's address is private and none is sent. A source is used only if it
  serves a client that names itself generically and sends no contact detail, at a pace within the source's
  published limits. If a source refuses such a client it is dropped, not worked around; the human can reopen it
  by naming an address he is willing to send.
- STAGE 0, facts only, before any plan: no count of views or of news items of any coin, for any day, is
  requested or looked at by any route. (1) Each source's terms, limits, history, publication lag and revisions,
  from its own pages; its mechanics tried on a subject that is not a coin, on days before 2020. (2) For the page
  views, the map from coin to article made by identity under a written rule (the article about the coin itself
  or about the network whose own token it is; not a company, an exchange or a list), with each article's
  creation date and renames from the page's public logs. (3) The coverage count below.
- The coverage rule, fixed now (LESSONS 76: a book without a cross-section measures nothing): a source is
  usable only if, at no fewer than 90% of the weekly decisions that have a unit, at least 10 coins in play
  have a series, in top30 AND in next30 (the screen reads the same program on next30), and at least 15 on
  average in top30. A source that fails it is closed at stage 0 without any series opened.
- The pass rule, fixed now, before any attention series exists here: as KP-030's. A hypothesis passes if it
  meets the wide screen of playbook 8b with the floor before costs at 1.85, AND then holds at both corners
  (rule S10), AND beats its control by at least 0.5 of DEV Sharpe before costs, every run with its truncation
  test passed. The CONTROL is the same book with the attention count replaced by the kernel's own count of
  activity in the perpetual (trades or quote volume) on the same coins and weeks: attention must add to what
  the tape already says. At most three hypotheses, at most two of one mechanism class, each with its sign,
  features and defaults in the plan; no mirror or close relative of a logged run. At most 14 evaluations. If at
  least one passes: an independent audit, then the proposal to admit the dataset goes to the human. If none
  passes, or no source survives stage 0: the front is closed and nothing is proposed.
- The data rules, fixed now, by asking what was true at the time; the plan makes them exact before any series
  is fetched:
  - No count of a day after 2022-06-30 is requested or read.
  - A day's count is known only after the source had published it, with a margin: not before the bar that
    opens one full day after the UTC day ends, and later if the source's documentation says so.
  - Only days on which a count means the same thing are used: a series that changes definition inside DEV
    starts after the change. A missing day of page views is unknown; a day without a news item is a known zero.
  - The map from coin to article or to query is made by identity, blind to every count and every return, and
    is committed before any series is fetched. A coin without an article under the rule has no series.
  - TRIPWIRE: before any evaluation the runner counts, from the known masks alone, the weekly decisions at
    which each registered book would have no cross-section; above 10% for any book it stops for a ruling.
- NO build, no kernel change, no counted trial, nothing paid, no account, no detail of the human's sent.
  Generation 5, round 2; code in studies/kp031/, reusing the scoring path of studies/kp029/ and studies/kp030/
  without modifying them; the plan and the code on the remote BEFORE the first series is fetched.
- After this candidate the coordinator knows nothing else that is free, long enough and clean. The list is
  then empty and the human is told so.

## 2026-11-29 (coordinator) Outcome of KP-031's stage of facts: no source survives; the attention front is closed, nothing is proposed, the free list is empty and the search is parked again

- The stage (generation 5, round 2; rules in commit 8eed84c before any attention series existed here): 110
  scripted requests under a generic client name with no contact detail; no count of views or of news items of
  any coin, for any day, was requested (the coordinator checked the request log by script). The researcher's
  report is notes/kp031_stage0_attention_2026-11-29.md; scripts and outputs are in studies/kp031/.
- Page views: CLOSED by the coverage rule. 36 of the 114 perpetuals have an article about the coin or its
  network (6 more are judgement calls, 72 have none; 28 existed at some time in DEV). In next30 at least 10
  coins in play have a series at no more than 8.5% of the 82 weekly decisions (90% required), under every
  reading of an article's start, every length of history and either way for the judgement calls; top30 alone
  would hold 13.7 to 16.9 on average. The service answered the generic client (102 requests, none refused).
- News counts: CLOSED under the access sentence. The index refused 5 of 8 requests of the generic client at 12
  to 26 seconds apart (its notice asks for one every 5): three requests were answered at their one retry, the
  fourth was refused twice. It throttles such a client rather than bans it, but it does not serve it at its
  published pace, which is what KP-031 requires; its notice points to an e-mail address and to bulk files; no
  contact is sent and the bulk route is not taken. Not a near miss: the day's total moves by a factor of almost
  three, the dating of items is undocumented, restatement is unknown, and 37 of the 114 names are ordinary words
  or other subjects.
- By the rule in KP-031: no source survives stage 0, so the front is CLOSED and nothing is proposed. KP-031 is
  closed with this entry. No series was opened, no plan written, no evaluation run; no kernel file changed.
- THE FREE LIST IS EMPTY and the human is told so (as bound on 2026-11-29): one-minute bars closed, trade-by-
  trade files not pursued, other exchanges' archives not reachable, attention data closed at the facts. The
  coordinator knows nothing else that is free, long enough and clean. Generation 5 is closed and THE SEARCH IS
  PARKED AGAIN: the coordinator starts no further round.
- What would reopen something is the human's, and none of it is recommended by the evidence: for the news
  counts, his word to retry at a slower pace (odds of one or two in a hundred); for the page views nothing short
  of a different screen; an idea or a source of his own (one short run, or one stage of facts); another horizon;
  what the scorer credits. Still open for him, unchanged: the rule set's confirmation, KP-020 to KP-027 and the
  older proposals, the data terms before any step toward live trading, the forward recorder.

## 2026-11-29 (coordinator) The human's word after the free list ran out: "continue"; the coordinator's reading and the step it orders

- What was put to the human on 2026-11-29 (early morning): the free list is empty, the search is parked again,
  four things could restart it (an idea or a source of his own; a slower retry of the news index; another
  horizon; what the scorer credits), and the coordinator recommends none of them on the evidence and advises
  leaving it parked.
- His answer, in his words (2026-11-29, about noon): "continue".
- The coordinator's reading, said to him in the same turn so that he can correct it: he does not want the
  search left parked, and he names no option, so the choice of the next step is the coordinator's, as with
  "decide whats the best" (2026-11-25, 2026-11-26) and "continue go ahead what u think is best" (2026-11-27).
  It covers: desk work, a study on data already held or free under rules fixed in advance, and rounds inside
  the kernel as it is. It does not cover: any change of a kernel file or of a gate, any build, anything paid,
  any account or detail of his, live trading, or any loosening of a test. Decision 10 (what the scorer credits)
  stays his; a study that informs it changes nothing by itself.
- The step ordered: the META-REVIEW the playbook schedules (section 8; the last one was early, on 2026-11-26,
  after generation 3's second round; generations 3, 4 and 5 have closed since). An independent reviewer reads
  the whole record and answers, with numbers counted from the logs: whether the instrument could be turning
  away real edges for reasons other than their size; what the readings of the seventy-eight ideas say taken
  together; whether the goal (a rule that passes Tier 1) is reachable at all with free data, in which class and
  at what size; and at most three next steps ranked by what they are worth, each with a rule that can be fixed
  in advance, "nothing is worth it" being an allowed answer. The slower retry of the news index is one of the
  candidates it weighs; it is not started before the review.
- Why this and not one of the four at once: the coordinator recommended none of them, each is a long shot of a
  few in a hundred at best, and the human's word asks for more search, not for a particular bet. The review is
  the designed place to choose, it is due, and it costs some hours of reading and no data.
- After it: what lies inside this reading is acted on without asking; what needs his decision is put to him in
  plain words. The review is desk work: no run, no data file, no kernel change.

## 2026-11-29 (coordinator) Outcome of the meta-review of 2026-11-29: the goal is not reachable as set up; the edge search is stopped as set up; what is put to the human

- The review (generations/META_REVIEW_2026-11-29.md; an independent reviewer, desk work on the records and the
  summary logs, no run, no data, no network) was ordered under the human's word "continue" of the same day. The
  coordinator recounted its decisive numbers with its own script and read the two texts its new findings rest
  on (the note at the end of the review).
- Its findings, accepted. (1) The readings: before costs the 68 top30 ideas centre near zero; what is not chance
  is the continuation of 2020 and 2021, reversed in 2022H1 and absent on next30, and one funding family that
  earned nothing in VAL. (2) The instrument did not cause the failures (62 of 68 failed before costs). (3) The
  record understated the bar: the power figures are upper bounds (G5 passed and G8 not run in the calibration),
  and the line that decides whether his money is used is CONSTITUTION 11's deflated Sharpe of 0.95, an observed
  Sharpe of about 1.7 over VAL plus 60 days at M = 6; end to end a true Sharpe of 1.5 gets about 0.13 and a true
  2.0 about one half. (4) The money: a rule that passed would earn about 150 to 240 USD a year on 1,000 USD at
  the exposure the rules allow by default. (5) IS THE GOAL REACHABLE: NO, not as set up; nothing in 78 ideas,
  six counted trials or the known literature suggests a rule of that size exists for a small account in liquid
  perpetuals with free data.
- Decided by the coordinator, inside the reading of "continue": the edge search as set up is STOPPED. No round,
  no study and no retry is ordered. Rejected with the review's reasons, each under about 1 in 200: a slower
  retry of the news index (the value, not the access, is the reason), a DEV study of premia (arithmetic answers
  the question that matters at this size), another horizon, another top30 wide screen, a counted trial for a
  near miss, a forward recorder. The playbook is amended (section 8c) and the errors the review found in the
  records are corrected.
- What is put to the human, in plain words (2026-11-29): (a) the bar: to be trusted with his money a rule must
  show a return-to-risk score of about 1.7 over three years of held-back data, and the best of 78 ideas showed
  0.8 there, as a trend rule on BTC and ETH that did no better than holding them; (b) the money: a rule that
  passed everything would be expected to earn about 150 to 240 USD a year on 1,000 USD at the exposure the rules
  allow, up to four times that with four times the swings if he raised the exposure to the hard ceiling; (c) his
  open decision 10: crediting steady premiums would allow rules worth about 50 to 100 USD a year with losing
  half-years, so the coordinator and the reviewer advise leaving the scorer as it is; (d) the advice: stop here
  and keep his 1,000 USD out of it; (e) the one step left: a single screen of long-and-short timing rules on BTC
  and ETH, the only corner of the kernel not searched in this form, at about 1 chance in 100 and about a day.
- What one word will do, said to him beforehand. "continue": that one screen (the review's Step 2, under its
  pass rule: 8 to 10 symmetric ideas in unit core, at most two per class; average exposure within 0.2 of zero; a
  survivor needs a DEV Sharpe of 1.5, every DEV year positive, 1.0 above a control of the same exposure, and a
  30-day stale copy under half of it; then both corners and at most one counted trial), and after it the same
  word orders nothing more. "stop": the project is closed down in order. No answer: it stays parked and costs
  nothing. An idea, a source, more capital or a changed goal of his is taken up as before.
- Decision 10 is NOT decided by the coordinator: its recommendation and the review's is (A), timing only, as
  now. It stays his.
- Corrections to earlier entries of this file, which are not edited in place. The entry of 2026-11-27 on the
  tier premise test gave chance rates without the cost drag ("one such reading in about 18", "three or more of
  twelve in about 3 rounds of 100"): with next30 readings centred at minus the drag a reading of 1.0 or more is
  about 1 in 26 to 1 in 56, and three or more of twelve rarer still; the rule was fixed in advance and the
  closure stands. The entry of 2026-11-29 on "continue" lists the delegations of 2026-11-25, 26 and 27 and omits
  the first, of 2026-11-23 (KP-015).

## 2026-11-29 (coordinator) The human's word after the page: "continue"; the one screen is ordered (generation 6, round 1, unit core)

- What was put to the human on 2026-11-29 (afternoon; the entry above): the bar, the money, the advice to stop,
  and what each one-word reply would order. "continue" was said to order one thing: a single screen of
  long-and-short timing rules on BTC and ETH, at about 1 chance in 100 and about a day, after which the same
  word orders nothing more.
- His answer, in his words (2026-11-29, about 13:30): "continue".
- What it orders, and nothing else: the one step named in RESEARCH_PLAYBOOK 8c. GENERATION 6, ROUND 1, unit core,
  inside the kernel as it is: 8 to 10 symmetric timing ideas on BTC and ETH, at most two per mechanism class,
  none a mirror or close relative of a logged core run (the trend, breakout, mean-reversion and carry rules of
  generations 0 and 1), each with its sign, defaults, bar check with the finish line, regime exposure and
  outside evidence; one default sandbox run each on DEV. The pass rule is the one fixed in the review before
  any idea was written: average exposure over DEV within 0.2 of zero; a survivor needs a DEV Sharpe of at least
  1.5 AND each of 2020, 2021 and 2022H1 positive AND at least 1.0 above a control with the same average
  exposure AND a copy of its own weights lagged 30 days earning under half its DEV Sharpe; then both G5 corners
  positive and the coordinator's reading; at most ONE counted trial (M would rise to 7 and the live line to
  about 1.76). No survivor: the arena is closed.
- The plan and the programs are committed and on the remote BEFORE the first sandbox run, as always.
- Not covered: a second screen, any step of the rejected list, any change of a kernel file or of a gate, a
  build, anything paid, any account or detail of his, live trading. After this screen the search has nothing
  left that the coordinator can name, whatever its result short of a pass, and the human is told so.
- The coordinator's estimate, unchanged and said to him before he answered: about 1 chance in 100.

## 2026-11-29 (coordinator) Outcome of the one screen (generation 6, round 1): no idea survived; the core arena is closed and the search is over as set up

- The screen (pre-registered in commit e6c8a20 before any run): eight symmetric timing ideas on BTC and ETH in
  unit core were registered, one (the premium shock) was struck by ruling before any run as descended from the
  top30 premium family, and seven were run once each at their defaults on DEV.
- The result, read by the coordinator from the sandbox log's seven rows: DEV Sharpes after costs -0.357 (the last
  price against the mark), -1.098 (flow by ticket size), -1.047 (volume-conditioned reversal), 0.219 (wick
  asymmetry), -0.681 (skew fade), 0.339 (the US session against the other hours) and -0.239 (impact asymmetry),
  against the floor of 1.5; none positive in all three DEV years; one also over the exposure limit. No control,
  stale copy or corner was due; 7 runs of the 24 allowed; nothing re-run, nothing amended.
- By the rule fixed in advance: no survivor, so the arena is CLOSED. No counted trial; M = 6. Generation 6 is
  closed.
- With it the human's word "continue" of 2026-11-29 (13:30) has been carried out to the end of what it ordered.
  As he was told before he gave it, the same word now orders nothing: the coordinator has no step left to name.
  THE SEARCH FOR AN EDGE, AS SET UP, IS OVER: eighty-five ideas screened or scored, six counted trials, none
  passing; four ways of widening the inputs and the one remaining arena each closed by a rule fixed in advance.
- What stays open is his, unchanged: to end the project; to bring an idea, a data source or more capital (tested
  as before, in one short run or one stage of facts); to change the goal (decision 10; the advice is to leave the
  scorer as it is); the rule set's confirmation and the older kernel proposals, which matter only if the project
  goes on. None of his money belongs in any rule tested here.

## 2026-11-29 (coordinator) The human's words after the search closed: "aggr trading"; the coordinator's reading and the step it orders

- What was put to the human on 2026-11-29 (afternoon; the entry above): the search is over as set up; "continue"
  now orders nothing; "stop" closes the project in order; a new fact of his (an idea, a data source, more
  capital, a changed goal) is taken up as before.
- His answer, in his words (2026-11-29, evening): "aggr trading".
- The coordinator's reading, which is its own and is said to him in the same turn so that he can correct it.
  The two words can be read two ways and neither is certain:
  - (A) A source. "aggr" is the name of a free, open-source aggregator of trades (aggr.trade): it shows live,
    side by side, the trades and the forced liquidations of the same coin on many exchanges. Read so, he brings
    a data source, and with it the kind of rule traders read from such a screen (flow across venues,
    liquidations). It is not among the 53 candidates of the desk study of 2026-11-28 (the note was searched).
  - (B) A goal. "Aggressive trading": more risk for more return. Read so, the words name no rule and no bar.
- What is done under each:
  - (A) What the record promises for a source of his (RESEARCH_PLAYBOOK 10): one stage of facts against section
    9. It is KP-032, below. It costs nothing, opens no account, sends no detail of his, changes no kernel file
    and no gate, and evaluates nothing.
  - (B) Nothing is started and nothing is changed. More exposure multiplies what a rule earns, and no rule
    tested here earns; a lower bar is a change of the scoring, which is his to state in terms and is not read
    into two words. He is answered in words: what the six rules that reached held-back data did there.
- Not covered by these two words under either reading: an order, live trading, any money, an account or a key,
  a paid source, a change of the bar or of what the scorer credits, a build, a counted trial.
- The reading is not put to him as a question that blocks: he is often away. The stage of facts runs now; he is
  told with its result what each short reply of his will do next.

## 2026-11-29 (coordinator, on the human's words of the same day) KP-032 The trade aggregator aggr (aggr.trade): flow and liquidations across exchanges; a stage of facts first (OPEN)

- What it is, by general knowledge and to be verified in the stage: open-source software in two parts. An
  application in the browser connects to the public feeds of a dozen or more exchanges and adds up, per market
  and per bar, the volume bought and sold at market, the number of trades and the volume of forced
  liquidations. A recording server stores those bars; the hosted application reads its history from a public
  server run by the software's author.
- What would be new here: (i) the price and the flow of the same coin on venues other than Binance; (ii)
  liquidations, of which the desk study found no free history (A5: one contract family, 2023 to 2024; G2:
  vendors with keys or fees). The kernel already holds the Binance perpetual's own tape (volume, taker flow,
  trade counts, mark, index, funding).
- For it: liquidations and the flow on other venues are two market inputs this search never had, and forced
  selling is among the better documented causes of short-lived reversals. Against it: a volunteer's server has
  as much history as it recorded and kept, and a history that starts after 2020 or keeps only coarse bars fails
  CONSTITUTION 3.2 (a); the venues' own archives could not be reached from this machine (desk study, group B:
  certificate failures, not worked around); the Binance tape alone earned nothing in seven core ideas and three
  one-minute hypotheses (LESSONS 74 to 77 and 87 to 90); bets against pressure lost in every DEV year (LESSONS
  56). The coordinator's estimate that this ends in a rule that passes: under 1 in 100.
- The bar check with the finish line (RESEARCH_PLAYBOOK 8c), which holds for anything built on it: end to end a
  rule with a true Sharpe of about 2.0 after costs passes about half the time and one of about 1.5 about one
  time in eight (both upper bounds); the live line needs an observed Sharpe of about 1.71 over VAL plus 60 days
  at M = 6 (1.76 at M = 7); and a rule that passed everything would be expected to earn about 150 to 240 USD a
  year on 1,000 USD at the default deploy scale.
- STAGE 0, facts only. (1) The licence of the software, and what its pages and the hosted service say about use
  of the hosted history by others and about limits. (2) What a stored bar holds, at which bar sizes, and how
  long each size is kept (the server's configuration and whatever the hosted service says of itself). (3)
  Whether the hosted history answers a client that names itself generically and sends no key and no contact
  detail. (4) Its history inside DEV: for BTC and ETH on each venue it serves, and for the coins of the two
  tiers, the first and the last bar at each bar size from one hour to one day, and the days missing in between.
  (5) How a bar is stamped, what happens to the hours when the recorder was down, whether stored bars are ever
  rewritten, and whether the same service is live (3.2 (b), (c), (e)). (6) One plain request to each venue host
  the desk study could not reach, for its status only, to know whether that fact has changed; if a host answers
  now, that is reported to the human as a changed fact and nothing is started on it by this entry.
- What is read, fixed now: of every answer of the history service the scripts keep the HTTP status, the number
  of rows, the first and last time stamps and, per column, the count of values present. No price, volume or
  liquidation value is printed, kept in a committed file or looked at. No bar dated after 2022-06-30 is
  requested, with two exceptions that read a status and a count of rows and nothing else: one request for a
  recent day if no request inside DEV returns a row (to tell an empty history from a service that does not
  answer), and at most six requests after DEV if rule R3 is met inside DEV (3.2 (a) asks for DEV and VAL).
  At most 60 requests to the history service in all, no closer than 5 seconds apart, or at its stated pace if
  that is slower.
- The rules that close it at stage 0, fixed now, before any request:
  - R1, access: the hosted history must answer the generic client at that pace. A refusal, a demand for a key,
    an account or a contact, or a certificate failure closes the route. Nothing is worked around.
  - R2, the operator's wish: if the software's or the service's own pages say the hosted history is for the
    application only, or ask others to run their own server, the route is closed. The project does not lean on
    a volunteer's server against its operator's stated wish.
  - R3, history (3.2 (a)): for unit core the source is usable only if, for BTC AND for ETH, it serves bars of
    one day or finer that begin no later than 2020-07-01 (so that each of the three periods the screens read,
    2020, 2021 and 2022H1, has at least six months), run to 2022-06-30, miss no more than 5% of the days in
    between and have no gap longer than 14 days, AND that carry something the kernel does not hold: a venue
    other than Binance, or liquidation volume with values present. For unit top30 it is usable only under the
    coverage rule of KP-031: at no fewer than 90% of the weekly decisions at least 10 coins in play have such a
    series, in top30 AND in next30, and at least 15 on average in top30.
  - R4, what was knowable (3.2 (b), (e)): if bars are rewritten or back-filled after the fact with no way to
    date it, the source is closed.
  - Running the software's recorder on this machine is not a route: it would be a build, it reaches for the
    venues this machine could not reach, and a forward recorder at this account size is on the rejected list
    (RESEARCH_PLAYBOOK 8c).
- If a route survives stage 0: a premise study on DEV in the form of section 9 is the next step, under the
  human's direction of 2026-11-29 ("keep looking, in free data": one free candidate at a time, each tested by a
  premise study and closed by its rule). Its pass rule is fixed now. In unit top30, as KP-031's: the wide screen
  of 8b with the floor before costs at 1.85, both corners, and at least 0.5 of DEV Sharpe before costs above its
  control. In unit core, the screen of 8c as made exact in generations/gen006/PLAN.md (S1 to S7): average
  exposure within 0.2 of zero, a DEV Sharpe after costs of at least 1.5, each of 2020, 2021 and 2022H1 positive,
  at least 1.0 above its control, a copy lagged 30 days under half, both corners, the coordinator's reading. The
  CONTROL is the same book with the new quantity replaced by the kernel's own Binance quantity of the same
  kind: the other venues, or the liquidations, must add to what the Binance tape already says. At most three
  hypotheses, at most two of one mechanism class, each with its sign, defaults, regime exposure and bar check
  in the plan; at most 14 evaluations; the tripwire on decisions without a cross-section at 10%; the plan and
  the code on the remote before the first series is fetched. He is told the facts and the odds in the same
  turn, and his word "stop" ends it at any point.
- If no route survives: KP-032 is closed at stage 0, nothing is proposed, and the search stays over as set up.
- NO build, no kernel change, no counted trial, nothing paid, no account, no key, no detail of the human's
  sent. A stage of facts is desk work outside any generation; generation 7 opens only if a study follows.
  Scripts and outputs in studies/kp032/; what the service returns stays outside the repository.

## 2026-11-29 (coordinator) The human's word during KP-032's stage of facts: "aggregate"; the reading is narrowed and the stage stands

- What was put to the human (2026-11-29, about 19:55, while the stage of facts ran): the two readings of "aggr
  trading" (the trade aggregator aggr.trade as a data source; "aggressive trading" as a changed goal), what was
  done under each, and what a short reply would do ("aggressive": the source reading is dropped; "stop": the
  check ends and the project is closed in order; no reply: the check finishes and he is told the result).
- His answer, in his words (2026-11-29, about 19:56): "aggregate".
- The coordinator's reading, its own: the word expands "aggr". Reading (B), "aggressive trading", is DROPPED:
  nothing was started or changed under it and nothing is owed on it. Reading (A) stands: trading on the
  AGGREGATE of the exchanges' trades, which is what the tool named aggr shows. KP-032 stands as filed (commit
  85e2f5c); nothing in it changes: not the facts asked, not the cap, not rules R1 to R4, not the pass rule of a
  later study.
- A third sense is possible and is answered from the record, not started: "aggregate" as adding many rules
  together into one book. That was tested twice in unit top30, registered in advance each time (W-11 in
  generation 3's round 3 and Y-11 in a later wide screen): DEV Sharpes of 0.72 and 0.35 before costs against a
  floor of 1.5 (0.37 and 0.01 after costs), earning in 2020 and losing in 2021 and 2022H1 on average
  (META_REVIEW_2026-11-29, section 1.2 and appendix A; LESSONS 48). A third combination would be another top30
  idea round, which is on the rejected list (RESEARCH_PLAYBOOK 8c) without a new fact. He is told this in one
  line so that he can say if it was what he meant.
- Not covered by this word, as before: an order, live trading, any money, an account or a key, a paid source,
  a change of the bar or of what the scorer credits, a build, a counted trial.
- At about 20:08 he added, in his words: "i think aggr trading is the one". Read as two things. He means the
  tool and the kind of trading read from it, reading (A), which is what the stage checks: that settles the
  reading. And he expects it to be the edge: that is his hope and changes no rule. R1 to R4, the pass rule and
  the bar stand as filed, and the coordinator's estimate stays under 1 in 100 until facts say otherwise.

## 2026-11-29 (coordinator) Outcome of KP-032's stage of facts: the hosted history is closed by its operator's wish and by what is knowable; no request was made to it; nothing is proposed

- The stage (rules in commit 85e2f5c before any request; the researcher's report is
  notes/kp032_stage0_aggr_2026-11-29.md, scripts and fact files in studies/kp032/): 36 scripted requests under a
  generic client name with no contact detail, all for documents and source code (27 to the code host's raw
  files, 2 to the application's own site, 2 refused by certificate, 5 venue status checks). NONE to the history
  service. The coordinator recounted the request log by script and read the decisive lines itself in the saved
  files.
- R2, the operator's wish: MET, so the route is CLOSED. The software's README, section "Implement historical
  data": "In order to show historical data YOU WILL need to setup your own server to provide the data using
  aggr-server." The hosted application tells a copy running on any other host to configure a server of its own
  "to use your own data". One file in the server's repository lists the hosted address as a server and says
  nothing of who may use it; it does not outweigh the two sentences. By the order of work the researcher
  therefore sent no request to the history service, which is why R1 and R3 are untested.
- R4, what was knowable: would close it alone. The recorder fills missed trades after the fact when a feed
  reconnects, its operator can recover any range by hand, larger bars are recomputed and written over, and a
  served row carries no write time. A revision cannot be dated.
- R3, for the record, from the software's defaults only: each bar size keeps 5,000 bars, so hourly bars live
  208 days and no bar of one to six hours dated inside DEV would still exist; only half-day and daily bars
  could reach 2020, if the recorder ran then. The hosted settings are not public. For unit top30 a user's count
  of about 15 markets with history today stands against about 60 coins needed.
- By the rule in KP-032: no route survives stage 0, so KP-032 is CLOSED and nothing is proposed. No series was
  opened, no plan written, no evaluation run; no kernel file changed; M = 6. The search stays over as set up.
- What the stage says of "aggr trading" in plain terms: the tool is a live screen, not an archive. What it
  shows can be watched; it cannot be tested on the past from its free history, and a rule that cannot be tested
  cannot pass this project's bar.
- Item 6, unchanged in the scripted client: the five venue hosts of the desk study still fail certificate
  verification. New on this day: the code host's main site fails in the same client although other programs on
  this machine reach it, which puts the cause in doubt (a gap in this client's list of trusted authorities, or
  an interception on the way). A diagnosis with verification left on is ordered (a handshake judged by the
  operating system; no request, no data); its result and what is put to the human follow in the next entry.

## 2026-11-29 (coordinator) The certificate failures diagnosed: the internet provider's name service blocks five exchanges, archives and live feeds; recorded, not worked around; what is put to the human

- Why it was looked at: in KP-032's stage the code host's main site failed certificate verification in the
  scripted client while other programs on this machine reach it. That put in doubt the cause recorded since the
  desk study of 2026-11-28 for the five venue hosts (Bybit, OKX, Coinbase, Bitfinex, Kraken), and with it the
  sentence "other exchanges' archives are not reachable".
- What was done (the researcher, on the coordinator's order; the coordinator read the script and recounted the
  raw record itself): for 19 pairs of host and port, a name lookup and one TLS handshake judged by the operating
  system's own validator, whose verdict was returned unchanged; no request and no byte after the handshake; the
  history service of KP-032 not contacted; six more documents from the code host's raw files, to read the names
  of the live feed hosts. Verification was never disabled; no proxy, other name service or mirror was used.
- What it shows. All eleven handshakes with the five venues' hosts (their archive or status hosts and the hosts
  of their live feeds) are REJECTED by the operating system: the name service this connection uses answers
  those names with the address of a block-page server, which presents a certificate made for the name and
  signed by "blocking-page-authority", an issuer no system trusts. A twelfth probe, on a port that server does
  not listen on, timed out. The seven controls are ACCEPTED, with certificates from public authorities: the
  code host (three names), the Binance archive, both Binance futures feed hosts, and the application's own
  site. The block sits with the internet provider, upstream of this machine; it is not an antivirus or a local
  filter. No certificate store of the machine changed.
- The code host's failure in the scripted client is a different thing: the system accepts its real
  certificate; the client's library picks a cross-signed copy of one authority from the system's intermediate
  store and cannot finish that chain. It touches two documentation hosts only and is left as it is.
- RULING. The cause recorded since the desk study is now established and the fact stands: the five venues are
  blocked on this connection, their free archives (desk study, group B) and their live feeds alike. A block is
  recorded, not worked around: no other name service, no proxy, no tunnel, no mirror. Whether those exchanges
  may be used from where the human is is a legal question that is his; it is neither decided nor tested here.
- What it means for "aggr trading". (1) The aggregate cannot be rebuilt for 2020 to 2022 from the venues' own
  free archives, because none of them can be reached. (2) A recorder of the project's own could hear Binance
  only, which is not an aggregate; the forward recorder stays on the rejected list. (3) The application itself,
  opened in a browser on this connection, can connect only to the exchanges the connection reaches. (4) What
  the Binance tape alone says about flow has been tested (twenty flow ideas in unit top30 with a mean of -0.26
  before costs, the ticket-size, volume and impact ideas of generation 6, the one-minute study, the spot study)
  and none came near the floor.
- What is put to the human, in plain words, with what each short reply does. The tool cannot be tested from its
  own history (KP-032) nor from the exchanges' (this entry). The only route left to that kind of data is a paid
  history from a vendor, which is his decision and which the coordinator advises against at 1,000 USD: it would
  cost more than a rule that passed would earn. "paid": the coordinator looks up what such a history costs and
  covers and tells him the price before anything is bought; nothing is bought on that word. "stop": the project
  is closed in order. No reply: parked, at no cost. "continue" orders nothing, as before. An idea, a source,
  more capital or a changed goal of his is taken up as before.

## 2026-11-29 (coordinator) The human's words on the block: "we need proxy or something or a vpn"; the coordinator's reading; what is done and what stays his

- What was put to the human (2026-11-29, about 20:35): the aggregate cannot be tested from this machine by any
  free route; the other exchanges are blocked by the internet provider; a block is not worked around here, and
  whether those exchanges may be used where he is is his legal question; the short replies ("paid", "stop",
  "continue" or none) and what each does.
- His answer, in his words (2026-11-29, about 20:40): "we need proxy or something or a vpn".
- The coordinator's reading, its own: he wants the block passed so that the aggregate can be had. He names the
  need, not a service, an account or a payment, and he does not say that he has weighed why the block is there.
  It is read as his view of what is needed, not yet as an informed decision to pass the block.
- What the coordinator does at once: one fact he needs for that decision, WHO blocks and WHY. The block-page
  server's own notice is read over plain HTTP (the names still resolve to it; the request never reaches an
  exchange; nothing is sent but the name). A regulator's order and a filter on his own account call for
  different answers: the second he can switch off himself, and then nothing is passed at all.
- What the coordinator does not do on these words: choose, install, sign up for or pay for a tunnel or a
  relay; send any traffic of this machine through a free relay of unknown ownership; change the machine's
  network settings; write its own way around the block into the scripts. Each of those is either a use of his
  money, name or accounts, a change to his machine as a whole, or the act of passing a block that a third party
  put there on purpose. The choice and the act are his.
- What is his, and what follows from it: if he puts this connection behind a tunnel of his own choosing, or
  lifts a filter on his account, the coordinator checks again which hosts answer with their own certificates
  (the same handshake, verification on) and, where they do, takes the exchanges' own free archives through a
  stage of facts as a new source (group B of the desk study; it would be KP-033), then a premise study on DEV
  in the usual form. He is told with it: the odds stay under 1 in 100; a rule built on several venues needs the
  same access for as long as it runs; an exchange may refuse customers from his country whatever the tunnel, so
  trading there is a separate question; and a rule that passed everything would earn about 150 to 240 USD a
  year on 1,000 USD, against the yearly price of the tunnel.

## 2026-11-29 (coordinator) The block's own notice: a directive of the national telecommunications regulator; what the human is told about a tunnel; another lawful route is looked for (KP-033)

- The notice (read at about 20:41 by studies/kp032/t3_block_notice.py: one plain HTTP request per name to the
  block-page server, which the names still resolve to; no request reached an exchange): the server answers
  with a redirect to the internet provider's page titled "Prohibited Access". That page says access has been
  restricted in compliance with a directive of the national telecommunications regulator, on guidance from the
  government's cybercrime coordinating centre; it cites no order number, gives no reason beyond that and names
  no way to appeal. Public reports of 2025 (read through a search, not verified one by one) say that the
  securities regulator named a list of exchanges as operating without a licence, that the telecommunications
  regulator ordered providers to block them and later a longer list of about fifty platforms, and that users of
  such platforms have no legal redress for funds lost or stuck.
- So the block is not a filter on his account that he could switch off: it is a GOVERNMENT ORDER carried out by
  his provider.
- RULING on "proxy or something or a vpn". The coordinator does not pass a block ordered by a government: not
  by a tunnel, a relay, another name service or code of its own, and it does not choose, install, sign up for
  or pay for one. It also never sends this machine's traffic through a free relay of unknown ownership,
  whatever the purpose. Whether he himself uses a tunnel is his decision and his act; the coordinator gives no
  legal advice. He is told what bears on it: the block is a regulator's; an exchange may refuse customers from
  his country whatever the tunnel; a rule built on those venues would need the same access for as long as it
  runs; the regulator says there is no redress for money stuck on such a platform. If he turns one on himself
  and says so, the coordinator checks again what this machine reaches, and what is then done is decided then.
- A correction to what he was told an hour earlier: "the only route left is a paid history" was too strong.
  It holds for trades and liquidations. For plain hourly prices and volumes of other venues two lawful free
  routes were not looked at: exchanges that are NOT on the block list and answer this connection with their
  own certificates (the desk study reached two such venues for other purposes), and independent publishers
  that compile their own files of exchange bars. The desk study judged other venues for the thirty-coin
  cross-section, where they fail on coverage; for BTC and ETH alone they were never judged.
- What is done: KP-033, below, a stage of facts on those two routes for unit core, under his direction of
  2026-11-29 ("keep looking, in free data") and his idea of the same evening (trading on the aggregate of the
  exchanges). It needs no tunnel and passes no block.

## 2026-11-29 (coordinator, on the human's idea and words of the same evening) KP-033 The aggregate at bar level: hourly prices and volumes of BTC and ETH on other venues, from sources this connection reaches lawfully; a stage of facts first (OPEN)

- What it is: for BTC and ETH, hourly bars (open, high, low, close, volume) of the same coin on venues other
  than Binance, from one of two kinds of source. (i) An exchange's own public market-data service, where the
  exchange is not blocked on this connection: by general knowledge and to be verified, a Korean spot exchange
  (won markets), an options and futures venue with perpetuals on both coins, and an old European spot exchange
  (dollar and euro markets). (ii) An independent publisher that compiles and gives away its own files of
  exchange bars. Not trades, not the split into buying and selling, not liquidations: those have no free
  history (KP-032; desk study G2).
- What would be new: the gap between the same coin's price on different venues and in different currencies,
  and each venue's share of the volume, hour by hour. It is the part of "trading on the aggregate" that can be
  rebuilt for 2020 to 2022 without passing any block.
- For it: it is a different kind of input from anything tested (every core idea so far read the Binance tape
  alone), and a premium between venues is a documented fact of this market. Against it: the documented premiums
  mark limits to moving money between venues, and the evidence that they time the next move is thin and of
  mixed sign; other venues' volume is closely tied to Binance's; seven core timing ideas and three spot-market
  hypotheses earned nothing (LESSONS 69 to 73 and 87 to 90). The coordinator's estimate that this ends in a
  rule that passes: under 1 in 100.
- The bar check with the finish line (RESEARCH_PLAYBOOK 8c), as in KP-032: end to end a true Sharpe of about
  2.0 after costs passes about half the time and about 1.5 one time in eight (upper bounds); the live line
  needs an observed Sharpe of about 1.71 over VAL plus 60 days at M = 6 (1.76 at M = 7); a rule that passed
  everything would be expected to earn about 150 to 240 USD a year on 1,000 USD at the default deploy scale.
- Unit top30 is not part of it: the venues that answer list too few of the coins and only those that survived
  (desk study B9), so the coverage rule of KP-031 cannot be met, and nothing new speaks against that.
- STAGE 0, facts only, documents before any request to a data service. Candidates: at most three exchanges of
  kind (i) and at most three publishers of kind (ii), named in the report; the list is not padded. For each:
  (1) whether its host answers this connection with its own certificate (one handshake judged by the operating
  system, verification on); a host that presents the block page is CLOSED and is not reached by any other way.
  (2) Its terms for automated reading of public market data and for use of the data (research, and trading on
  one's own account), and its stated limits. (3) Whether it answers a client that names itself generically,
  with no key, no account and no contact detail, at its stated pace. (4) For BTC and for ETH: which markets,
  the first hourly bar, whether the hours run to 2022-06-30, the days missing and the longest gap. (5) How a
  bar is stamped (open or close, which clock), how soon after the hour it is published, whether past bars are
  ever restated, and for a publisher where its bars come from and how often its files are rebuilt. (6) Whether
  the same service is live today.
- What is read, fixed now. Of every answer of a data service the scripts keep the HTTP status, the number of
  rows, the first and last time stamps and, per column, the count of values present. No price or volume value
  is printed, kept in a committed file or looked at in this stage. Nothing dated after 2022-06-30 is requested
  where the service lets a window be named. Where a service only gives a whole history in one file, the file
  is read as a stream and every row dated after 2022-06-30 is dropped at the door: not stored, not printed,
  only counted. At most 40 requests per data service, no closer than 5 seconds apart, or at its stated pace if
  that is slower.
- The rules that close a candidate at stage 0, fixed now, before any request:
  - R1, access: its own certificate, and an answer to the generic client at that pace. A block page, a
    certificate failure, a refusal, or a demand for a key, an account or a contact closes it. Nothing is
    worked around.
  - R2, terms: closed if its terms forbid automated reading, or allow the data only for uses that exclude
    trading on one's own account (a rule that may never be traded is of no use here), or if its operator asks
    others not to lean on it. Terms that are silent or unclear on a point are reported as such and the
    coordinator rules before any study.
  - R3, history (CONSTITUTION 3.2 (a)): usable only if it serves hourly bars for BTC AND for ETH that begin no
    later than 2020-07-01, run to 2022-06-30, miss no more than 5% of the days and have no gap longer than 14
    days, and that go on after DEV to today (by its documentation, or by a count of rows without a value read).
  - R4, what was knowable (3.2 (b), (e)): closed if the stamp of a bar cannot be established, or if past bars
    are restated with no way to date it. A publisher's file that is rebuilt whole is judged by this rule.
  - R5, the aggregate: the source as a whole is usable only if at least TWO venues other than Binance survive
    R1 to R4, from one candidate or from several. One venue is a pair, not an aggregate.
- If the source survives: a premise study on DEV in the form of section 9, in unit core, as generation 7,
  round 1. Its pass rule is fixed now: the screen of 8c as made exact in generations/gen006/PLAN.md (S1 to S7:
  average exposure within 0.2 of zero, a DEV Sharpe after costs of at least 1.5, each of 2020, 2021 and 2022H1
  positive, at least 1.0 above its control, a copy lagged 30 days under half, both corners, the coordinator's
  reading). The CONTROL is the same book with the other venues' quantity replaced by the kernel's own Binance
  quantity of the same kind (its price against its own average, its own volume): the other venues must add to
  what the Binance tape already says. At most three hypotheses, at most two of one mechanism class, each with
  its sign, defaults, regime exposure and bar check in the plan, the sign taken from outside evidence and not
  from a look at the data; no mirror or close relative of a logged core run. At most 14 evaluations. A bar is
  known only after its venue or publisher had published it, with a margin written in the plan. Before any
  evaluation the runner counts the decisions at which a registered book would have no input, and stops for a
  ruling above 10%. The plan and the code are on the remote before the first series is fetched. At most one
  counted trial could follow a survivor, by the human's decision, after an independent audit.
- If no source survives: KP-033 is closed at stage 0 and nothing is proposed.
- NO build, no kernel change, no counted trial, nothing paid, no account, no key, no detail of the human's
  sent, no tunnel, no relay. His word "stop" ends it at any point.

## 2026-11-29 (coordinator) Outcome of KP-033's stage of facts: two venues survive (a Korean spot exchange and an options and futures venue); the premise study of the human's idea is ordered (generation 7, round 1)

- The stage (rules in commit 5e05ada before any request; the report is
  notes/kp033_stage0_other_venues_2026-11-29.md, scripts and fact files in studies/kp033/): 82 scripted requests
  under a generic client name, 58 of them to three data services inside their caps, none naming a time after
  DEV except four count-only requests for a recent day; no value printed or kept, no data body saved; no
  blocked venue contacted. The coordinator recounted the log, read the fact files, and read the two exchanges'
  terms itself in a browser.
- Closed: Bitstamp (the block page at the handshake: the block list is wider than the five venues of KP-032).
  CryptoDataDownload, the one independent publisher found (R4: the stamp of a bar is not established by its
  pages and its files are rewritten whole every day with no vintage; terms "non-commercial uses only"). Not
  taken: Bitvavo (its agreement could not be read by the generic client), Coin Metrics.
- Survive R1, R3 and R4: UPBIT (won markets for BTC and ETH, spot) and DERIBIT (the BTC and ETH perpetuals).
  Both answer the generic client, have every day of DEV and every sampled hour for both coins from 2020-01-01,
  go on to today, and stamp a bar at its open (Upbit by its documentation; Deribit by its example and three
  windows).
- R2, ruled on terms the coordinator read. Upbit's Open API terms make the service a way for the user's own
  programs to read quotes and trade; their article 5 forbids use of the data "for profit-making purposes"
  without authorisation. Deribit's terms allow market data "for personal use only", processing and aggregating
  included, and forbid "systematic or automated data collection" on its systems, while its interface policy
  offers unauthenticated requests for public market data. Both are UNCLEAR at the margin on trading one's own
  account with the data, and neither forbids reading through the documented interface. NOT CLOSED for a study
  on DEV. CONDITION, binding: no live use of either input before its exchange's terms question is settled with
  the exchange or decided by the human (open decisions 15 and 22); requests are kept to what the study needs,
  once, at the published pace.
- R5: two venues other than Binance survive, the minimum. THE SOURCE SURVIVES STAGE 0.
- What follows, by KP-033 and the human's direction and idea: GENERATION 7, ROUND 1, a premise study on DEV in
  unit core under the pass rule fixed in KP-033 (the screen of 8c, S1 to S7; a control built from the Binance
  tape; at most three hypotheses and 14 evaluations; the plan and the code on the remote before the first
  series is fetched). Added by the facts: no exchange-rate series is admitted, so a hypothesis on the won
  market must make the won-dollar rate cancel or remove it as a slow level; neither venue says whether past
  bars are restated, so the study re-reads a sample of bars at a later time and compares, and uses a bar only
  after a margin written in the plan.
- What it cannot hold: trades, the split into buying and selling, liquidations. It is the bar-level part of the
  human's idea only. The coordinator's estimate is unchanged: under 1 in 100.
- No kernel file changed; no evaluation run; M = 6.

## 2026-11-29 (coordinator) Outcome of generation 7, round 1 (the premise study of the human's idea, KP-033): the one registered rule fails the first bar; no control was due; KP-033 and the generation are closed; nothing is proposed

What ran (stage 2; ordered at 22:07 after the pre-registration 08643f3; generations/gen007/PLAN.md sections 13
and 14 and generations/gen007/REPORT.md; studies/kp033/run_log.jsonl, g7_harness.json, g7_coverage.json,
g7_revision_check.json):

- The fetch: 282 requests, 234 to Upbit and 48 to Deribit, each answered 200, none retried, never less than
  5.2 seconds apart within a service, every window inside 2019-11-01 00:00 to 2022-06-30 23:00 UTC. Raw bodies
  are under _build/kp033/ (git-ignored) and are not committed.
- The harness check (ruling C7): on frames carrying the real venue fields in the two slot columns, the study's
  runner reproduced the logged run gen006_wick_rejection in all ten readings compared (DEV Sharpe
  0.21889640994261533, equal to the last digit; direction changes 358; rebalances 1585; the three year rows).
- Coverage: Deribit served every hour of DEV for both instruments (21,888 of 21,888); Upbit lacked 29 (BTC)
  and 30 (ETH) DEV hours; 31 hours were filled under the six-hour bound; of H1's 912 daily decisions none lacked
  its input. The tripwire (10%) was not reached.
- The one evaluation, kp033_h1_venue_gap at its defaults (m 3, n 28, k 2.0): the truncation test passed (8 cuts);
  S0 passed (388 direction changes; not liquidated); S1 passed (average net 0.0001, average gross 0.307);
  S2 FAILED: DEV Sharpe after costs -0.056 against a floor of 1.500; S3 failed: 2020 -0.090, 2021 +0.041,
  2022 (its first half) -0.299. Net return -3.0% over 912 days; costs 11.6% of equity; funding received 1.0%;
  maximum drawdown 14.6%; 1,348 rebalances.
- Not run, by the fixed order (each only if the step before it passed): control A, control B, the stale copy
  and the two corners. One evaluation was used of the fourteen KP-033 allows.
- The revision check (plan section 6, D3: always last, not before two hours after the first fetch): run two
  hours and one minute after the first request (16:05 UTC; five past midnight here). Ten windows were re-read,
  six at Upbit and four at Deribit, each answered 200, which brings the requests to 292 in all (Upbit 240 of
  250, Deribit 52 of 56). 5,200 bars were compared: every field of every bar equal to the first fetch, and no
  hour present in one fetch only. No restatement was seen within two hours.

The coordinator's gate. The request log and the fetch manifest were recounted by a script of the coordinator's
own, once after the decisive run and once after the revision check (hosts, statuses, caps, pace, every window
against the ceiling, the revision check's requests after the two-hour mark: no finding). The sha256 of each of
the eleven study files as it is now equals the hash the harness record and the run-log row carry, and git shows
no change to a committed file under studies/kp033/, so the code that ran is the code pre-registered at 08643f3.
The plan's pre-registered 35,007 bytes are an unchanged prefix (114 lines added, none removed). The run-log
row, the harness record, the coverage record and the revision record were read by the coordinator itself. No
price or volume value of a venue is in any committed file.

RULED, by the pass rule fixed in KP-033 before any request and by plan section 12:

- H1 fails at S2 (and at S3). No hypothesis passes. S7 (the coordinator's reading) is not due.
- KP-033 IS CLOSED. Generation 7 is closed with no pass and no counted trial. Nothing is proposed. No kernel
  file changed; M = 6. The second reading of the revision sample (ruling C5: only for a survivor) is not made.
- The sign is not turned and no parameter is tried: a loss is a loss. By arithmetic from the logged readings
  the book made a few percent a year before costs, far under the floor either way.
- The constructions that were considered and not registered (the premium of the won market over the dollar
  venues; the dollar venue against Binance directly; the venues' share of volume; H1 with one venue at a time)
  are not registered now: no outside evidence gave them a sign before the data were seen, and after this result
  any of them would be shaped on DEV.
- The condition on the two exchanges' terms (decision 22) binds only a live use of their data. No rule passed,
  so none arises; the condition stays on record for any later study on these inputs.

What the result says, and what it does not. It says that on DEV, at a daily decision with one full hour of
margin, the gap between the two other venues' ETH/BTC ratio and Binance's, against its own four-week norm, did
not lead the Binance pair. It does not speak about minutes: hourly bars read with that margin cannot see them.
It does not speak about the trades and liquidations of many exchanges, which is what the tool the human named
shows: those have no free history (KP-032), the exchanges that would supply them are blocked on this connection
by a government order that is not passed, and a paid history is his decision (decision 20), advised against at
this account size.

The human's words of this evening ("aggr trading", "aggregate", "i think aggr trading is the one", "we need
proxy or something or a vpn") were taken as a data source and an idea he brings and as a wish for a route to the
other exchanges. They covered two stages of facts and this one premise study by lawful free routes, and they are
answered by this outcome. They order nothing further: no round, no other construction, no route past the block,
nothing paid. THE SEARCH STAYS OVER AS SET UP. Still his, as before: to end the project; a paid history
(decision 20); a tunnel of his own (decision 21); what the scorer credits (decision 10); or a new fact (an
idea, a source, more capital, a changed goal), which is tested as before.

Process. The decisive reading was on disk at 22:30. The stage's last step, the revision check, may not run
before two hours after the first fetch (plan section 6, D3); the researcher waited for that as planned, and the
coordinator's wake-up came at 23:37. The result was read from the run files then and told to the human in that
turn. The coordinator first took the wait for a stall and sent the researcher a message to resume; it corrected
that within minutes, and the revision check ran at its planned time. Nothing was run twice. LESSONS 100 to 105.

## 2026-11-30 (coordinator) The human's question after generation 7: "whats the next plan?"; what he was told; it orders nothing

His words, at about 00:30 on 2026-11-30, after he had been told the outcome of generation 7: "whats the next
plan?"

Read as a question, not as an order: it starts no round, no study and no request, and it changes no rule. It was
answered in the same turn, in plain words.

What he was told:

- The coordinator has no next step to name and invents none. Its advice is to stop here, or to leave the project
  parked, which costs nothing, and to keep his 1,000 USD out of everything tested. The reasons given: real money
  asks for an observed Sharpe of about 1.7 over the held-back years and the best of 86 ideas showed 0.8 there; his
  own idea read -0.06 on DEV at bar level; a rule that passed everything would earn about 150 to 240 USD a year on
  1,000 USD.
- What would change the picture is his to bring, and each word covers only what is written beside it:
  - an idea of his own, said in a sentence (what is bought or sold, and when): one short run against the same
    screen;
  - "paid": only a look-up of what a paid history of all exchanges' trades and liquidations costs and covers, told
    to him before anything is bought (STATE.md, decision 20; advised against at this account size). It is the only
    route to the part of his idea that was not tested;
  - more capital, as an amount: it does not raise the odds of finding a rule; it changes what a paid history or a
    small edge is worth;
  - "premiums": only a write-up of what crediting steady premia instead of timing would take (decision 10: a change
    of the scorer, his to approve, with both calibrations again); about 50 to 100 USD a year on 1,000 USD with
    losing half-years; advised against at this size;
  - "vpn on", after a tunnel he has set up himself: the coordinator checks again what the machine reaches and
    decides then what is done with it (decision 21); none is set up, paid for or recommended here;
  - "stop": the project is closed down in order; nothing is deleted;
  - "continue": starts nothing; no reply: the project stays parked.

Nothing of this is covered by an earlier delegation, and nothing was started on his question.

## 2026-11-30 (coordinator) The human's words after the answer on the next plan: "we do need a vpn"; the coordinator's reading; what a tunnel of his own would order and what it would not

His words, at about 00:40 on 2026-11-30, in answer to the list of what would change the picture: "we do need a
vpn".

Read two ways, and both said to him in the same turn:

- (a) he has decided that a tunnel is needed and will set one up himself: nothing is due from the coordinator until
  he writes "vpn on";
- (b) he asks the coordinator to get or set one up: that is not done here. The ruling of 2026-11-29 stands: the
  block is a government order; the coordinator passes none, sets up, chooses and pays for no tunnel or relay, and
  gives no legal advice.

What he was told, in plain words, so that he can decide knowing what follows:

- He is right on one point: without a tunnel of his own or a paid history, the half of his idea that was not
  tested (the trades of several exchanges added together) cannot be tested.
- The set-up is his: he chooses it, installs it and turns it on, on this machine; never a free one (a free relay
  can read and change what passes through it). Whether going around the block is allowed where he lives is his
  question. By the words "vpn on" he tells the coordinator that he has decided that for himself.
- WHAT "vpn on" ORDERS (decided now; it replaces "decides then" in STATE.md, decision 21):
  1. a check of what this machine then reaches, with verification on and a genuine certificate from each host;
  2. a stage of facts on the exchanges' free public archives of trades for BTC and ETH (KP-034, to be filed then,
     its closing rules written and pushed before any request): documents first; each exchange's own terms read in
     full before any data request, and an exchange whose terms forbid access from where he is, or this use of its
     data, is not used; coverage of DEV; time stamps; restatement;
  3. only if at least two venues other than Binance survive: one premise study of the aggregate of trades on DEV in
     unit core, pre-registered, under the screen as it stands.
  Read-only public market data throughout: no account, no key, no login and no order on any of those exchanges;
  certificate verification stays on; nothing is paid.
- What it does not change: the bar; the estimate (under 1 chance in 100: flow rules on the Binance tape alone
  found nothing); the money (about 150 to 240 USD a year on 1,000 USD for a rule that passed everything). A rule
  that reads those exchanges would need their data every day, so the tunnel and the questions of law and of terms
  would be standing ones for any live use, which stays his later decision.
- The coordinator's advice is unchanged: stop, or leave the project parked.

He added at about 00:45: "i have cloudflare warp". Read as: he has a tunnel of his own already (and, less
likely, that it is on). A look that changes nothing was made (the client's own status, settings and registration
commands; no connection was opened and nothing was sent to any exchange): the client is installed on this
machine, it is switched OFF ("Manual Disconnection"), its mode is the full tunnel, and its registration is the
free personal kind, with no organisation behind it. Told to him:

- it counts as a tunnel of his own, and it is off at this moment; the warning against free ones was aimed at
  unknown operators of free tunnels and relays, and this one is run by a large, known network company, which
  carries the traffic encrypted and does not open the content of secure connections in the personal client;
  whether he trusts it is his call;
- it does not hide the country: an exchange that itself refuses connections from where he is would still refuse;
  while it is on, all of this machine's traffic passes through that company's network;
- the coordinator does not switch it on. If he switches it on himself and writes "vpn on", the three steps above
  follow, starting with the check of what the machine reaches.

Nothing was started on his words: no request to any exchange, no install, no change to this machine.

## 2026-11-30 (coordinator) The human's words "connected warp": read as his "vpn on"; what it orders and what it does not; KP-034 is filed before any request

His words, at about 00:55 on 2026-11-30, in answer to "If you switch it on yourself and write "vpn on", I begin
with the check of what this laptop reaches": "connected warp".

Read as his "vpn on": he did the step that was his and reports it. The other reading (a notice that orders
nothing) is far less likely; both were said to him in the same turn, with what follows and that his word "stop"
ends it at once. A look that changes nothing confirmed the fact: the client's status reads "Connected", the mode is
the full tunnel, the registration the free personal kind. The coordinator did not switch it on and changes none of
its settings.

By decision 21, fixed and told to him before he acted, his word says that he has decided the question of law for
himself, and it orders, in this order: (1) a check of what the machine reaches, verification on; (2) KP-034, a
stage of facts, its rules pushed before any request; (3) only if at least two venues other than Binance survive,
one premise study. It covers reading public market data. It covers no account, key, login or order on any
exchange, no other tunnel or relay, no change to his tunnel, nothing paid, no live use, no kernel change and no
counted trial.

The standing rule that the blocked venues are not contacted is changed by his word in one respect only: under
KP-034's rules, through his own tunnel while it is on, the hosts of KP-034's candidates may be asked for what
KP-034 allows. The history service of KP-032 stays closed by its operator's wish.

## 2026-11-30 (coordinator, on the human's idea and his word of the same night) KP-034 The aggregate at trade level: the trades of BTC and ETH on other venues, from the venues' own free public archives, reached through the human's own tunnel; a stage of facts first (OPEN)

- What it is: for BTC and ETH, the trade-by-trade record (time, price, size, which side took) of the same coin on
  venues other than Binance, from each venue's own free public archive of daily trade files, or from its
  documented public interface where no archive exists. It is the half of "trading on the aggregate" that KP-033
  could not reach: the split into buying and selling, venue by venue, added together. Liquidations are recorded
  as a fact where a free archive holds them; none is known to.
- The route: the human's own tunnel, switched on by him (STATE.md, decision 21). The coordinator and every worker
  leave it as it is: none switches it on or off, changes its settings, or uses another tunnel, relay, name service
  or mirror. Before each batch of requests the client's own status command is read; if it does not read
  "Connected", the batch does not start, and nothing is tried another way.
- What would be new: the signed flow of other venues. Every flow idea tested so far read the Binance tape alone.
- For it: where a price is first made moves between venues in this market, and the derivative venues are
  documented to lead. Against it: the flow ideas on the Binance tape earned nothing (LESSONS 87 to 90); signed
  flow is closely tied across venues; what it tells is documented to last minutes, while this project decides
  hourly at the fastest and pays the costs of a taker; and the gap between venues at bar level has just read
  -0.06 (LESSONS 100). The coordinator's estimate that this ends in a rule that passes: under 1 in 100.
- The bar check with the finish line (RESEARCH_PLAYBOOK 8c), unchanged: end to end a true Sharpe of about 2.0
  after costs passes about half the time and about 1.5 one time in eight (upper bounds); the live line needs an
  observed Sharpe of about 1.71 over VAL plus 60 days at M = 6 (1.76 at M = 7); a rule that passed everything
  would be expected to earn about 150 to 240 USD a year on 1,000 USD at the default deploy scale.
- STAGE 0, facts only, documents before any request for data. Candidates: at most six venues, named in the
  report, the list not padded. By general knowledge and to be verified: three derivative venues that publish
  daily trade files (two of them among the six found blocked on 2026-11-29; the third keeps its archive on a
  public cloud store and was not among those diagnosed) and three spot venues with a public interface for past
  trades (one of them also offers files for download). For each:
  (1) the state of the route (above) and one handshake per host, judged by the operating system with
  verification on: the venue's own certificate. A host that still presents the block page, fails verification
  or refuses the connection is CLOSED; nothing is worked around (the tunnel does not hide where the machine is,
  and no other is used).
  (2) Its terms, read in full BEFORE any data file or data endpoint is asked for: its terms of use, the terms of
  its market data or interface, and its list of places it does not serve.
  (3) Whether it answers a client that names itself generically, with no key, account, cookie or contact
  detail, at its stated pace.
  (4) For BTC and for ETH: which instruments, the first daily file, whether the days run to 2022-06-30, the days
  missing and the longest gap; and the bytes a study would have to read, from listings, never by downloading.
  (5) What a row holds: the time stamp (unit and clock), the price, the size and its unit, the side and whose
  side it is; when a day's file is published, and whether files are rewritten later (the listing's dates of
  change).
  (6) Whether the archive goes on to today.
- What is read, fixed now. From a listing only file names, sizes and dates of change are parsed, and for files
  dated after 2022-06-30 only their count and the last day present are kept (no size, no date of change). To
  establish what a row holds, at most ONE daily file per instrument, dated inside DEV, is read as a stream: the
  scripts keep the number of rows, the first and last time stamps, per column the count of values present and
  the set of values of the side column, and discard the body. No price or size value is printed, kept in a
  committed file or looked at in this stage. No file dated after 2022-06-30 is opened. At most 40 requests per
  venue, no closer than 5 seconds apart, or at its stated pace if that is slower. Listings and documents stay
  under _build/ (git-ignored); nothing from a listing that carries names or dates after 2022-06-30 enters the
  repository.
- The rules that close a candidate at stage 0, fixed now, before any request:
  - R1, access: its own certificate through the route as it is, and an answer to the generic client at that
    pace. A block page, a certificate failure, a refusal by the venue, or a demand for a key, an account, a
    cookie or a contact closes it.
  - R2, terms: closed if its terms forbid automated reading of the archive; or name the human's place of
    residence (known to the coordinator, not written in this repository) among the places it does not serve, in
    words that cover reading its public data; or allow the data only for uses that exclude trading on one's own
    account. Terms that are silent or unclear on a point are reported as such and the coordinator rules before
    any study; a clause that is unclear on trading one's own account binds any live use without stopping a study
    on DEV (as ruled in KP-033).
  - R3, history (CONSTITUTION 3.2 (a)): usable only if it holds trades for BTC AND for ETH from 2020-07-01 at the
    latest to 2022-06-30, missing no more than 5% of the days, with no gap longer than 14 days, and goes on after
    DEV to today.
  - R4, what was knowable (3.2 (b), (e)): closed if the time stamp or the side of a trade cannot be established
    from its documents and the one file read, or if past files are rewritten with no way to date it.
  - R5, size: a study reads the files as streams and reduces them to hourly sums on the way; no raw file is
    kept. Closed for a study if, by the listings and at the rate measured on the one file read, the files its
    plan needs (the one or two most traded instruments per coin, 2019-11-01 to 2022-06-30, all surviving venues
    together) would exceed 250 GB or 48 hours. A venue with an interface only is closed if the history of DEV
    would take more than 5,000 requests at its stated pace.
  - R6, the aggregate: usable only if at least TWO venues other than Binance survive R1 to R5.
- A condition on every survivor, fixed now (R7): whether a venue's hosts are reached WITHOUT the tunnel is
  recorded where it is known (the six of 2026-11-29's diagnosis are not). An input that is reached only through
  the tunnel may be studied on DEV. Any LIVE use of it would need the tunnel every day and is bound to the
  human's own later decision on that, on the law where he lives and on the venue's terms (decisions 21 and 22).
  The condition does not stop a study.
- If the source survives: a premise study on DEV in the form of section 9, in unit core, as generation 8, round
  1. Its pass rule is fixed now: the screen of 8c as made exact in generations/gen006/PLAN.md and used in
  generation 7 (S0 to S7: stage 1 passed and not liquidated, average exposure within 0.2 of zero, a DEV Sharpe
  after costs of at least 1.5, each of 2020, 2021 and 2022H1 positive, at least 1.0 above its control, a copy
  lagged 30 days under half, both corners, the coordinator's reading). The CONTROL is the same book with the
  other venues' signed flow replaced by Binance's own signed flow of the same kind from the kernel's bars: the
  other venues must add to what the Binance tape already says. At most three hypotheses, at most two of one
  mechanism class, each with its sign from outside evidence and not from a look at the data, its defaults, its
  regime exposure and its bar check in the plan; no mirror or close relative of a logged core run. At most 14
  evaluations, the hypothesis read first and a control only after the bar is met. An hour of a venue enters one
  full hour after it closed at the earliest, and no earlier than the venue's own live service would have shown
  the same trades. The tripwire at 10% of decisions without input, the truncation test before every reading,
  the harness check before the first reading, and a revision check on a sample of files. The plan and the code
  are on the remote before the first file of the study is fetched. At most one counted trial could follow a
  survivor, by the human's decision, after an independent audit.
- If fewer than two venues survive: KP-034 is closed at stage 0 and nothing is proposed.
- NO build, no kernel change, no counted trial, nothing paid, no account, no key, no login, no order, no detail
  of the human's sent, no other tunnel or relay, no change to his tunnel. His word "stop" ends it at any point.

## 2026-11-30 (coordinator) Outcome of KP-034's stage of facts: no venue survives; with the block out of the way the venues' own terms and histories close the route; KP-034 is closed and nothing is proposed

What ran (notes/kp034_stage0_trades_2026-11-30.md; studies/kp034/; evidence under _build/kp034_stage0/). The
rules were on the remote as 1e724cb before the first request. The human's tunnel read "Connected" before every
batch and was switched by nobody but him. A worker made one handshake per host (all 20 hosts of the six
candidates presented their own certificates through the tunnel) and 56 requests for documents, listings and
index pages through the generic client, inside the caps, never less than 5.6 seconds apart on a host. No trade
file was downloaded, no price or size value was read, nothing dated after 2022-06-30 was opened. The coordinator
recounted the request log, read in a browser the terms the worker could not open (one venue's 31-page document
and another's three pages) and ruled.

The six candidates, by the rules fixed in KP-034:

- Bybit (derivatives; daily trade files; the only candidate whose listing covers the whole of DEV for both
  coins): CLOSED by R2, on the coordinator's ruling. Its terms (clauses 3.4 and 6.4) say that its information and
  services are not provided to, and may not be used by, any individual in a jurisdiction where it is not
  authorized to provide them or where providing or using them would be contrary to the laws that apply there. In
  the human's place of residence a government order has the venue blocked. Whether it is authorized there is a
  question of law the coordinator cannot settle, and that order is the strongest sign there is that it is not.
  The place is not named but described, and the words cover information. A venue is not read against its own
  terms.
- OKX (derivatives): CLOSED by R3. Its own index holds no trade files before 2021-10.
- BitMEX (derivatives): CLOSED by R3. The venue has closed; its archive cannot go on to today.
- Coinbase (spot): CLOSED by R1 and R5. Its terms site refuses the generic client, and its interface for past
  trades takes no time window.
- Bitfinex (spot): CLOSED by R1. Its interface terms require an account to use the interface; none is opened.
- Kraken (spot): undecided and left so. One venue cannot meet R6, so nothing more was asked of it.

RULED: R6 is not met and cannot be. KP-034 IS CLOSED AT STAGE 0. No premise study follows (generation 8 is not
opened), nothing is proposed, no kernel file changed, M = 6. The search stays over as set up.

A deviation, recorded: six listings of one archive were taken before that venue's terms had been read (the
worker flagged it itself). A listing is not a data file, but it is a request to the archive; from now on it waits
for the terms. Nothing is to be undone.

What the outcome says, and what it does not. It says that the block was never the only gate: with the human's
tunnel on, every host answered, and the route was closed by what the venues themselves allow and hold. It does
not say that other venues' trades hold nothing (none was read), and it does not speak about a paid history,
where a vendor's licence would govern (STATE.md, decision 20; advised against at this account size).

The human's word ("connected warp", his "vpn on") covered this check and is answered by its outcome. It orders
nothing further. His tunnel is his: the coordinator does not switch it off, and nothing of the project needs it
now. Still his, as before: to end the project; a paid history (decision 20); what the scorer credits (decision
10); or a new fact (an idea, a source, more capital, a changed goal), which is tested as before. LESSONS 108 to
111.

## 2026-11-30 (coordinator) The human's words after KP-034 closed: "i have a vpn now"; it reopens nothing; a gap in the check is said to him plainly, and what one word of his would order

His words, at about 02:10 on 2026-11-30, after he had been told that KP-034 closed with no venue usable and that
switching a tunnel on again starts nothing: "i have a vpn now".

Read as: he has another tunnel than the one of that night and expects that it changes the outcome. The other
reading (a notice, written before he had read the outcome) leads to the same answer. Nothing was started on it,
and no look at the machine was needed: nothing that closed KP-034 depended on the connection.

What he was told, in plain words:

- Another tunnel reopens nothing. One venue is closed by its own terms as they apply to where he lives, and a
  tunnel does not change where he lives; a tunnel used so that a venue takes him to be somewhere else would be a
  false statement of his place to that venue, which its terms forbid and which is not done here. The other
  closures (a history that begins too late, a venue that has closed, an interface without a time window, an
  account required) do not depend on the connection either.
- A gap, said plainly: KP-034 examined six venues, the best known. Two more, smaller ones, are known to the
  coordinator by general knowledge as possibly publishing free files of past trades; whether those files cover
  DEV and what the venues' terms allow is not known. With one venue of KP-034 left undecided, one more venue that
  passed would meet R6.
- What his words "check more" would order, and nothing else: one more stage of facts on those two venues under
  KP-034's rules as they stand (documents and terms before anything is asked of an archive, listings included;
  R1 to R7 unchanged; the pass rule of a later study unchanged), filed and pushed as KP-035 before any request,
  through his own tunnel if their hosts need it, switched by him alone; and with it the open points of the
  undecided venue. About an hour. The estimate stays under 1 in 100 and the money is the same; the coordinator's
  advice is still to stop.
- No reply leaves the project parked.

Nothing of this is covered by an earlier word of his. The coordinator starts no further check by its own choice.

## 2026-11-30 (coordinator) The human's words "okay check more": the one further stage of facts is ordered; a correction of a time; KP-035 is filed before any request

His words, at about 08:55 on 2026-11-30, in answer to what "check more" would order (the entry before this one;
STATE.md, decision 24): "okay check more".

Read as the word that was defined for him, and nothing else: one more stage of facts on two venues KP-034 did not
examine, with the open points of the venue it left undecided, under KP-034's rules as they stand, filed and pushed
before any request. It covers reading public market data and documents. It covers no account, key, login or
order, nothing paid, no kernel change, no counted trial, no live use, and no further venue.

Correction. The entry before this one gives the time of his words "i have a vpn now" as about 02:10. They came
at about 08:50 on 2026-11-30: the coordinator wrote a time it had not read from the clock (STATE.md corrected;
LESSONS 112).

The state of the route when he wrote, by a look that changes nothing: the tunnel of last night is switched off
("Manual Disconnection"), and no other tunnel is seen running on this machine. Nothing is switched by the
coordinator. The stage therefore begins with what the machine reaches as it is; a host that is blocked waits for
his own tunnel, and he is told so.

## 2026-11-30 (coordinator, on the human's words "okay check more") KP-035 Two more venues' free public histories of trades for BTC and ETH, and the open points of the venue KP-034 left undecided; a stage of facts under KP-034's rules (OPEN)

- What it is: the stage of facts of KP-034 for two venues it did not examine (by general knowledge and to be
  verified: two smaller venues, each with derivative and spot markets, said to publish files of past trades for
  download), and the open points of the spot venue KP-034 left undecided (its whole-history archive and its public
  interface). The premise, the reasons for and against, the estimate (under 1 in 100) and the bar check with the
  finish line are KP-034's and are not repeated here.
- The rules are KP-034's as they stand: the six things looked at for each venue, what is read and what is never
  kept, the caps and the pace (at most 40 requests per venue, at least 5 seconds apart), the rules R1 to R7 that
  close a candidate, and the pass rule of a later premise study (generation 8, round 1). The additions of
  2026-11-30 to the form (RESEARCH_PLAYBOOK 9) apply from the first request: nothing is asked of a venue's archive
  or data host, listings and index pages included, before its terms have been read; the terms are read for the
  class of places they exclude as well as for the list, and a point of that kind that stays unclear is ruled
  against use; terms shown in a viewer or built by script are read by the coordinator in a browser before the
  venue is asked for anything more.
- The route: the machine's connection as the human has set it, with his own tunnel on or off. Nobody but he
  switches a tunnel or changes its settings; no other tunnel, relay, name service or mirror is used. Before each
  batch the state is read without changing it. A host that presents the block page, fails verification or
  refuses is closed for this stage and nothing is worked around; where that is because his tunnel is off, he is
  told, and the host may be asked again only after he has switched it on himself and said so. Which hosts are
  reached WITHOUT a tunnel is recorded (R7): such an input would not need one for a live use.
- Two provisions for the undecided venue, fixed now:
  - Its terms forbid scraping and automation in general words, while its own article on the downloadable history
    says "use the command line", gives the command, and says that "the same data is available programmatically"
    through its public interface (read by the coordinator in the saved text). RULED: for those two routes the
    venue's own specific instruction governs and the general words do not close them; any other scripted reading
    of its sites stays out. Its terms are read once more for a class of places they exclude.
  - Its history exists only as one archive that runs past DEV. As in KP-033, such an archive is read as a stream
    and every row dated after 2022-06-30 is dropped at the door: not stored, not printed, only counted. In this
    stage no part of the archive is read: what a row holds is established through its public interface with at
    most three requests whose windows end on or before 2022-06-30, and the archive's size from its own listing or
    headers.
- The aggregate (R6): at least TWO venues other than Binance must survive, counted over KP-034's undecided venue
  and the two new ones.
- If it is met: generation 8, round 1, as fixed in KP-034. If it is not: KP-035 is closed at stage 0, nothing is
  proposed, and the coordinator looks for no further venue by its own choice.
- NO build, no kernel change, no counted trial, nothing paid, no account, no key, no login, no order, no detail
  of the human's sent, no change to his tunnel. His word "stop" ends it at any point.

## 2026-11-30 (coordinator) KP-035, stage 0, first pass: with no tunnel on, the terms hosts of all three venues are blocked or refuse; nothing was asked of any archive; the stage waits for the human's own tunnel; two rulings

What ran (09:00 to 09:07; evidence under _build/kp035_stage0/). The tunnel of the night before read
"Disconnected" before every batch and nobody switched it. One handshake per host, verification on:

- HTX: its site, its futures and data pages and one interface host present the block page; an older interface
  host and its interface documents (on a code host) answer. A download page its documents name did not resolve.
- Gate: its .io site presents the block page; its .com site presented its own certificate and then refused the
  generic client's request for the terms (status 403, an access-denied page of its edge; not asked again); one
  interface host answers; the host said to hold its files did not resolve.
- The venue KP-034 left undecided: all five hosts present the block page, as on 2026-11-29.

So both new venues are blocked in the human's place of residence by the same order as the six of 2026-11-29.
Two requests were made in all (one interface document of HTX on the code host; the refused terms page of Gate).
Nothing was asked of any archive or data host, no file was read, no price or size value seen. The coordinator
read the request log and the handshake summary itself.

RULED:

1. The undecided venue's general clauses, read again for a class of places (its global terms as saved): to use
   its services one must "not be located in ... any sanctioned or embargoed jurisdiction ..., or any
   jurisdiction where we may have restricted use of any services", and "You will not attempt to access any
   services that are unavailable in your location." Both turn on the venue's OWN restrictions, and its own page
   on where it operates says that it serves every country it has not listed as prohibited; the place of
   residence is not listed. That is not unclear in the sense of KP-035: the venue is NOT closed by R2 on this
   point. (The clause that closed a venue in KP-034 turned on whether the venue is authorized in the place.)
2. Gate's refusal. Its .com site refused the generic client once, with no tunnel on, and its .io site is
   blocked. By the route provision of KP-035 the venue waits for the human's tunnel. If its terms site still
   refuses the generic client then, R1 closes it, as it closed the venue of KP-034 whose terms site refused: a
   browser is used for pages built by script or shown in a viewer, not to get past a server that refuses.

THE STAGE WAITS FOR THE HUMAN'S OWN TUNNEL. He is told that all three venues need it and that nothing is switched
for him. After he has switched it on himself and said so ("vpn on"), the stage goes on where it stopped: the
handshakes again for the hosts that were blocked, then each venue's terms, then, only for a venue its terms do
not close, its archive. With no word from him the stage stays open and idle; "stop" closes it.

## 2026-11-30 (coordinator) The human's words "vpn on connected to hongkong": a tunnel that comes out in another country is not used for the stage; KP-035 keeps waiting; what he is told

Before these words, at about 09:25, he wrote that his browser on this machine could not open the site of a
tunnel vendor while his telephone could. A look that changes nothing found the cause on the machine itself: one
outbound block rule of its own firewall covers the addresses that site sits on. Not his provider, not the
browser. The coordinator changed nothing and told him that the tunnel he already has is enough for the stage.

His words, at about 10:00 on 2026-11-30: "vpn on connected to hongkong".

Read as his "vpn on", with the place where his new tunnel comes out. A look that changes nothing confirmed it: a
tunnel adapter of the vendor is up, the tunnel of the night before is off, and the connection appears to come
from Hong Kong.

RULED: the stage is NOT run through a tunnel that comes out in another country, and nothing is asked of any venue
through it.

- What KP-035 has to establish is what each venue shows and allows to a person where the human lives. Through
  such a tunnel the venues answer as they answer that other place: a refusal, a notice or a version of the terms
  would be the other place's, not his. Several of these venues do not serve that other place at all.
- A tunnel is not used to make a venue take him to be somewhere else (the entry of this morning; STATE.md,
  decision 24). Going on would do exactly that, whatever was intended.

What he is told: nothing was started; the stage goes on once his tunnel comes out in his own country, either by
choosing that location in the vendor's program or by using the tunnel of the night before, which keeps his
country; then "vpn on" again. Which he uses is his choice; the coordinator switches nothing. With no word the
stage stays open and idle; "stop" closes it.

Added to the route rule of KP-035, before any further request: before each batch the country the connection
appears to come from is read from a neutral service (the country code only; no address kept), and a batch runs
only when it is the human's own country.

## 2026-11-30 (coordinator) The human's words "in the future we are gonna put this bot on a vps in a different country": what a server abroad changes and what it does not; the ruling on the stage's route stands

His words, at about 10:05 on 2026-11-30, after he had been told that the stage is not run through a tunnel that
comes out in another country: "in the future we are gonna put this bot on a vps in a different country".

Read as a plan for a later, live stage, and as an argument that the place the connection comes from need not be
his own. It orders nothing now. His tunnel still came out in Hong Kong when the coordinator looked, and nothing
was asked of any venue.

What he is told, in plain words:

- A server abroad changes where the bot connects from. It would not sit behind his provider's block. But the
  block has closed nothing so far: each venue's own terms and its own history did.
- A venue's terms go by the person, not by the machine: they speak of where a person lives or is, and of use by
  or for the benefit of such a person. A venue whose terms bar its information to a person so placed stays
  closed wherever the server stands (KP-034's ruling on one venue is unchanged), and a server abroad is not
  used to make a venue take him to be somewhere else, any more than a tunnel is.
- The law where he lives also goes with him and not with the server. That question is his; no advice is given.
- Where the plan helps: for a venue whose own terms do serve him, a server abroad would be an ordinary and
  lasting way to read its data every day, in place of a tunnel at home (the standing condition R7 of KP-034 on
  inputs that need the tunnel). That belongs to the live stage, which is his decision after a pass and the
  forward test; nothing of it is built or decided now.

RULED: the route rule of KP-035 stands for the stage of facts. What it has to establish is what each venue shows
and allows to a person where he lives, and that is seen only from a connection that comes out in his own
country. The stage keeps waiting for that and for his "vpn on".

Noted for a later plan, should a study ever be due: where the bot would run is to be written into it, and the
access of each input is then judged from that place as well (R1), while R2 goes on being judged by where he
lives.

## 2026-11-30 (coordinator) The human's words "connected to own country": by two neutral services the connection comes out in a third country; the stage keeps waiting; what he is told

His words, at about 10:09 on 2026-11-30: "connected to own country".

Read as his "vpn on" under the route rule as it stands. The look the rule asks for, which changes nothing: the
vendor's tunnel is up, and two neutral services both give, as the country the connection appears to come from,
not his own and not Hong Kong but a third country (the vendor's location named after his country is, by all
appearance, served from there). A host that was blocked in the morning now presents its own certificate; nothing
was requested of it.

RULED: by the route rule the batch does not start. The venues would see that third country, which several of
them do not serve, and not the place where he lives. Nothing was asked of any venue.

What he is told: the name of the location in the vendor's program is not what the venues see; the tunnel of the
night before keeps his own country and worked; switching either is his alone; "vpn on" again once it is done, and
the coordinator looks again before anything is asked.

## 2026-11-30 (coordinator) The human's question on the route rule: "why does it matter when im in my country where in the future we are gonna put this on a vpn that runs 24 7 ..."; the answer; a principle stated too broadly is corrected; the rule of the stage stands

His words, at about 10:13 on 2026-11-30: "why does it matter when im in my country where in the future we are
gonna put this on a vpn that runs 24 7 and the vps providers dont offer [a base in his country]" (the last
words are given in substance: they name his country, which is not written in this repository).

A question, and a fair one. It orders nothing. When the coordinator looked, no tunnel was on at all (the vendor's
tunnel had been switched off, the one of the night before was off) and the three venues' sites presented the
block page again. Nothing was asked of any venue.

The answer given to him, in plain words:

- He is right that the place a connection comes from is not what counts in the end: a bot may run on a server
  in another country, and no server in his own country is needed.
- What counts is what each venue's own rules say about a person who lives where he lives. That goes with him to
  any server (the entry of this morning on a server abroad).
- Why the stage of facts still asks for a connection that comes out in his own country: a venue's site shows a
  visitor the company, the terms and the notices that belong to the place the visitor seems to be in. To judge
  whether a venue serves HIM, the pages it shows to his place are the ones to read. And the two places tried are
  poor places to look from: by the terms read in KP-034 one venue excludes both and another excludes one of
  them; for the two new venues it is not known, and a refusal there would close a venue for the wrong reason.

CORRECTED, a principle the coordinator stated too broadly (the entries of this morning; STATE.md, decision 24):
"a tunnel is not used to make a venue take him to be somewhere else". Stated exactly: another place is not used
to get from a venue what the venue refuses to a person where he lives. Where a venue's own terms serve him, the
place a tunnel or a server stands in deceives nobody and is not the coordinator's concern.

RULED: the route rule of KP-035 stands for the stage of facts, for the reason just given (what the venues show
to his place), and for that stage only. For a later live plan, should a study ever be due: the country of the
server is written into the plan; it must be one the venue itself serves and answers (R1 from there); R2 goes on
being judged by where he lives.

The stage keeps waiting for a tunnel of his that comes out in his own country (the one of the night before does)
and for his "vpn on".

## 2026-11-30 (coordinator) The human's question "how about taiwan": the route rule of KP-035's stage is amended before any further request; documents may be read from a third country, and one look from his own country comes before anything is asked of an archive

His words, at about 10:18 on 2026-11-30: "how about taiwan".

Read as: may the tunnel he has bought come out there. A question; it orders nothing. When the coordinator looked
no tunnel was on. Nothing was asked of any venue.

The rule as it stood since this morning (a batch runs only when the connection comes out in his own country)
was written to make sure of one thing: that what a venue shows and refuses to a person in his place is seen.
That can be had with less. AMENDED, before any further request:

1. A venue's DOCUMENTS (its terms, its lists of places, its interface documents) may be read through a tunnel of
   his that comes out in a third country. The first thing read is the venue's own list of places: if that third
   country is on it, or if the venue refuses the connection, nothing more is asked through that route. A refusal
   or a notice seen from a third country CLOSES NOTHING: it only means the look is made again from his own
   country. The terms are judged by where he lives, as before (R2, lists and classes).
2. NOTHING is asked of a venue's archive or data host, listings and index pages included, until ONE LOOK has been
   made from a connection that comes out in his own country: one handshake per host and the venue's front page
   and terms page, to see what the venue shows to his place. A refusal or a notice there is judged by R1 and R2
   as written.
3. Before each batch the country the connection appears to come from is read from two neutral services and
   logged: his own as "own", a third country by its code. A tunnel is switched by nobody but him.

Why this is not a loosening: the pass rule and R1 to R7 are untouched, the terms are still read before anything
is asked of an archive, and what a venue shows to his own place is still established before any data is
touched. What changes is only the order: the long reading may be done from a third country.

About the place he names: by the lists read in KP-034, none of the three venues whose lists are known excludes
it, unlike the two places of this morning; for the two new venues the list is the first thing read.

What he is told: it serves for reading the rules; one short look from his own country (the tunnel of the night
before, for about two minutes) is needed before any file is touched; or that tunnel alone does both in one go.
His word "vpn on", after he has switched a tunnel on himself, starts it; the coordinator looks first.

## 2026-11-30 (coordinator) The human's words "taiwan connected": read as his "vpn on" under the amended route rule; the reading of the venues' documents is ordered; nothing is asked of any archive

His words, at about 10:21 on 2026-11-30: "taiwan connected".

Read as his "vpn on" with the tunnel he bought, coming out in the place he had asked about. The look that
changes nothing: the vendor's tunnel is up; two neutral services both give that third country; the three venues'
sites present their own certificates through it.

Ordered, under the route rule as amended and pushed (the entry before this one), and nothing beyond it: for each
of the two new venues, through this tunnel, its own list of places first, then its terms in full (lists and
classes of places, automation, permitted use); for the undecided venue nothing more is read, its terms being on
file and its list not naming that third country. NOTHING is asked of any archive or data host, listings and
index pages included: that waits for the one look from a connection that comes out in his own country, which he
will be asked for when the reading is done. A refusal or a notice seen through this tunnel closes nothing.

## 2026-11-30 (coordinator) KP-035, stage 0, second pass (documents, through the human's tunnel from a third country): one new venue is closed by R1, the other is not closed by its user agreement; rulings; the look from his own country is asked for

What ran. The worker began at 10:23, was stopped at 10:25 by a network failure of this machine, and was resumed at
16:05 after the human's word "continue" (16:04; read as: go on with the stage that was running; it orders
nothing new). Before every batch two neutral services gave the same third country. Twelve requests to the two
new venues in all since the morning, to document hosts only; nothing was asked of any archive or data host; no
tunnel was touched. The coordinator read the request log and the decisive lines of the saved text itself.

- Gate: both of its sites present their own certificates and both answer the generic client's request for the
  user agreement with an access-denied page of their edge (403): once from the human's plain connection in the
  morning, and through the tunnel. No document of the venue could be read.
- HTX: its front page is built by script; its user agreement was found through the page's own scripts and is
  served as readable text ("HTX Platform User Agreement", last updated 2026-09). Its clause 1.2 lists the places
  whose users are "prohibited from using all services" and a second list of places whose users are "prohibited
  from trading in derivatives". The human's place of residence is on neither list. The third country the tunnel
  comes out in is on the second list, so by the amended route rule nothing more was asked of the venue through
  that route. Other clauses, quoted: "It is your responsibility to abide by your local laws in relation to the
  use of the Services"; a representation that "your use of the Services and your Account activity is in
  compliance with all applicable laws"; "we may not be regulated in all jurisdictions that we operate in";
  "You shall not copy, modify, transmit or use any of the Intellectual Property for commercial purposes" (the
  term includes databases); "Unless you have an Account ... you shall not use the Services intended to be
  provided to Users with an Account"; interface access "may be offered" subject to eligibility.

RULED:

1. Gate is CLOSED by R1, by the ruling of this morning: none of its own sites serves its terms to the generic
   client, and a browser is not used to get past a server that refuses.
2. HTX, on its user agreement:
   - Places: not named in either list, and no class of places is excluded by the venue. Its terms put the law
     of the place on the user and say that the venue may not be regulated wherever it operates; that is not a
     venue's exclusion (contrast the clause that closed a venue in KP-034). Whether his use keeps the law where
     he lives is the question he has decided for himself (STATE.md, decision 21), and it stays a condition on
     any live use. NOT closed on this point.
   - "For commercial purposes" is unclear on trading one's own account: as ruled in KP-033, that does not stop a
     study on DEV and binds any live use (decision 22, which now covers this venue too).
   - An account: unclear whether its public downloads and interface are services "intended" for account holders.
     R1 decides at the archive: a demand for an account or a key there closes it.
   - Its interface or data terms, if it has any, are still unread, and are read from his own country.
3. The venue KP-034 left undecided: unchanged, not closed so far.
4. R6 needs two venues: HTX and the undecided one are the only candidates left, and both must survive what
   remains (the look from his own country; R3 to R5).

NEXT, by the amended route rule: the ONE LOOK from a connection that comes out in his own country, before
anything is asked of any archive. Since the third country is on one venue's list, the rest of the stage is run
through that own-country route as well. The human is asked to switch to the tunnel that keeps his country and
to say so; the coordinator switches nothing.

## 2026-11-30 (coordinator) The human's words "ill use US": that place is on one venue's list for all its services; nothing is asked through it; what he is told

His words, at about 16:16 on 2026-11-30, in answer to the request for the tunnel that keeps his country: "ill use
US". His tunnel still came out in the third country of this morning when the coordinator looked. Nothing was
asked of any venue.

No new ruling is needed; the amended route rule is applied. The place he names is on HTX's list of places whose
users are "prohibited from using all services" (read this afternoon), so nothing may be asked of that venue
through it; and the one look from his own country cannot be made from any other place.

What he is told: that place does not serve; what does is either the tunnel that keeps his country for all that
is left, or a place that neither of the two remaining venues excludes for the reading and the files, together
with one short look from his own country before any file is touched. If that tunnel gives him trouble he is
asked to say what happens. The coordinator switches nothing; the stage waits.

## 2026-11-30 (coordinator) The human's words "singapore connected": that place too is on one remaining venue's list for all its services; nothing is asked through it; the stage waits

His words, at about 16:19 on 2026-11-30: "singapore connected". Two neutral services confirm that place. It is
on HTX's list of places whose users are "prohibited from using all services", and it was among the places he had
been told do not serve. By the amended route rule nothing is asked of that venue through it; for the other
remaining venue nothing is left to read, and its archive waits for the one look from his own country. Nothing
was asked of any venue.

What he is told, shortly: this place does not serve; the two ways that do (the tunnel that keeps his country for
all that is left; or a place neither remaining venue excludes, two of which are named to him, plus one short
look from his own country). The coordinator switches nothing; the stage waits.

## 2026-11-30 (coordinator) The human's words "australia adelaide connected": a place neither remaining venue excludes; the rest of the documents is ordered through it; nothing is asked of any archive

His words, at about 16:21 on 2026-11-30: "australia adelaide connected". Two neutral services confirm that
place. It is on neither of HTX's two lists and not among the regions the other remaining venue prohibits, and
both venues' sites present their own certificates through the tunnel.

Ordered under the amended route rule, and nothing beyond it: for HTX, the rest of its documents (its user
agreement read to the end from the saved text; its terms for the interface or for data, if it has any). Nothing
is asked of any archive or data host. After that the human is asked for the one look from his own country.

## 2026-11-30 (coordinator) KP-035, stage 0, third pass (the rest of one venue's documents, through the human's tunnel from a place neither venue excludes): the venue is still not closed; rulings; the look from his own country is asked for

What ran (16:22 to 16:34). Before every batch two neutral services gave the same place, which is on neither of
the venue's lists. The worker read the saved user agreement of HTX to the end, every line with its appendices,
and looked on the venue's own document hosts for terms of its interface or its data: twelve more requests (21
of 40 for this venue in all), document pages only. Nothing was asked of any archive or data host; no tunnel was
touched. The coordinator read the request log and two decisive lines itself. (One local search pattern of the
worker held a fragment of the name of the human's place; it was written to no file, request or log.)

Found:

- Places: no appendix names further places, and none excludes a class of places; one clause shuts out places
  under comprehensive sanctions, which his is not.
- Automation: the agreement says nothing of scraping, robots or rate. The venue's interface documents give rates
  for the public interface and say: "Public API: It is for basic information and market data. It doesn't need
  authentication."
- Use of data: as found before ("for commercial purposes"; no publishing). Nothing on historical data.
- An account: the agreement reserves "the Services intended to be provided to Users with an Account"; one
  interface document says a key is created "before you use API", beside the sentence quoted above.
- No separate terms for the interface, for market data or for downloads are named or found. One page (its
  introduction to the interface) is built by script and was left unread.
- Where its history may be downloaded: a page of its own site linked from the footer, and, from its interface
  documents, a demonstration in a code repository of the venue's own. From when: no document says.

RULED:

1. HTX is NOT closed by R2. Its terms do not forbid automated reading; its own interface documents provide for
   it and state the public interface's rates. The points that stay unclear are as ruled this afternoon: "for
   commercial purposes" binds any live use and does not stop a study on DEV; the law of the place is his own
   decision and a condition on any live use.
2. An account or a key: by the venue's own interface document the public interface for market data needs
   none. R1 decides at the archive: if its download page or its files ask for a login, an account or a key, the
   venue is closed.
3. The venue's own demonstration repository on the code host may be read as a document of the venue (its
   description and file names; no data file), once the look from his own country has been made.
4. The script-built introduction page is left unread: nothing in the venue's other documents points to terms on
   it. Should the archive's own page show terms or a notice, they are read before any listing is taken.

NEXT, by the amended route rule: the ONE LOOK from a connection that comes out in his own country (a handshake
per host; the front page and the terms page of each of the two remaining venues), and only then the archives:
the venue's download page and listings, and for the venue KP-034 left undecided the three requests to its public
interface and the sizes of its archive parts. The human is asked for the tunnel that keeps his country; the
coordinator switches nothing.

## 2026-11-30 (coordinator) The human's words "warp on": the tunnel that keeps his own country; the look from his own country and the two remaining venues' archive facts are ordered

His words, at about 17:11 on 2026-11-30: "warp on". The look that changes nothing: the client of that tunnel
reads "Connected"; two neutral services both give his own country; the hosts of the two remaining venues,
their interface and archive hosts among them, present their own certificates.

Ordered under KP-035 and the amended route rule, in this order, and nothing beyond it:

1. THE LOOK FROM HIS OWN COUNTRY: one handshake per host, and the front page and the terms page of each of the
   two venues. A refusal or a notice shown to his place is judged by R1 and R2 as written and stops that venue.
2. Only then, for HTX: its own demonstration repository as a document; its download page, where any terms or
   notice are read before a listing is taken; its listings (R3, R5); a login, an account or a key asked for
   there closes it (R1).
3. For the venue KP-034 left undecided: at most three requests to its public interface with a start inside DEV,
   and the sizes of its archive parts from headers; no part of the archive is read.
4. What a row holds (R4): one daily file per instrument inside DEV, only where a venue's files are daily.

At most 40 requests per venue in all; no price or size value kept; nothing dated after 2022-06-30 opened; the
country is read before each batch and a batch runs only while it is his own.

## 2026-11-30 (coordinator) KP-035, stage 0, the look from the human's own country and one venue's download page: neither venue refuses his place; the page asks for no login and shows no terms; rulings before the archive is asked

What ran (17:13 to 17:26, through the tunnel that keeps his own country; before every batch its client read
"Connected" and two neutral services gave his own country).

- THE LOOK FROM HIS OWN COUNTRY. HTX: its front page and its terms page are byte for byte what was served to the
  third country; no redirect, refusal or notice. The venue KP-034 left undecided: no restriction; its site
  detects the visitor's place and serves the version for it; its terms are line for line the copy of the night
  before. Neither venue refuses or restricts his place.
- That venue's public interface, three requests with a start inside DEV: pages of 1,000 trades, stamps in seconds
  since 1970 with a fraction, side letters b and s, order-type letters l and m; one page covers four to fourteen
  minutes, so DEV would take some 93,000 to 338,000 requests a pair. Its archive: 14 parts, all present, 28.5 GB
  by their headers; no part was read.
- HTX's demonstration repository (a document): the address scheme of its daily trade files by kind of market,
  their columns (a number, a stamp in milliseconds, price, amount, a direction that reads buy or sell), commands
  to fetch them by program, and no mention of a login or a key. From when the files run it does not say.
- HTX's download page is built by script and could not be read by the generic client. The coordinator read it in
  a browser through the same tunnel (text under _build/kp035_stage0/docs/browser/): "Download the historical
  market data to empower your trading strategies"; trade data "for every individual trade ... including
  execution price, size, and direction"; "Historical data from February 1, 2026 is supported. For older data,
  please visit the old version", with a link to that older listing on the venue's own site. The page asks for
  no login, account or key to download and shows no terms or notice of its own; its footer links the user
  agreement already read.

RULED, before anything is asked of that archive:

1. The look from his own country is made and closes neither venue.
2. HTX's download page raises nothing against R1 or R2: no login is asked for, and the venue itself offers the
   files for use in "your trading strategies", which bears on the open point about commercial purposes without
   settling it for a live use. Its archive may now be asked, within what is left of its cap.
3. The other venue: its interface alone would fail R5 (far over 5,000 requests); its archive is the route. R3
   is taken on the venue's own statement that the archive holds its whole trade history, and is counted at the
   door of a study (rows per day inside DEV; more than 5% of days missing or a gap over 14 days puts the venue
   out, and R6 with it). R4: the stamp's unit is established; the side is the taker's, since rows of order type
   "m" (market) exist and a resting order cannot be one; the quarterly rebuilding of the archive is met by a
   revision check in the study, a sample of archive rows inside DEV against the same trades from the public
   interface. R5: 28.5 GB is within the bound; only the two pairs' own byte ranges need be read.

NEXT: HTX's R3, by header requests for the daily trade files of 2020-07-01 and 2022-06-30 for both coins, then
sizes and one daily file inside DEV for what a row holds.

## 2026-11-30 (coordinator) Outcome of KP-035's stage of facts: two venues survive (HTX by its coin-margined perpetuals; the spot venue KP-034 left undecided); the premise study of the aggregate of trades is ordered (generation 8, round 1)

What ran last (17:27 to 17:33, through the tunnel that keeps the human's own country; notes/
kp035_stage0_more_venues_2026-11-30.md; studies/kp035/). Header requests on HTX's own site: the daily trade
files of its coin-margined perpetuals for BTC and for ETH exist on 2020-07-01, on 2022-06-30 and on the dates
sampled between; none exists for 2019-11-01. One daily file inside DEV, read as a stream: six columns, every
value present, stamps in milliseconds, the direction the taker's by the venue's own interface document. Sizes:
about 6 GB for both instruments over DEV. In all for KP-035: HTX 39 requests of 40, the other venue 19, Gate 3,
never less than 5.7 seconds apart on a host; no price or size value read; nothing dated after 2022-06-30 asked
for. The coordinator recounted the request log and read the fact files and the decisive lines itself.

RULED, by the rules of KP-034 as KP-035 took them over:

- Gate: CLOSED by R1 (ruled this afternoon).
- HTX SURVIVES R1 to R5 for its coin-margined perpetuals BTC-USD and ETH-USD. R3 is met at its end points
  (2020-07-01 and 2022-06-30, both coins) and is COUNTED AT THE DOOR of the study: more than 5% of the days of
  2020-07-01 to 2022-06-30 missing, or a gap longer than 14 days, for either coin, puts the venue out. That it
  goes on to today is taken from the venue's own statement on its download page. R4: the stamp and the side are
  established; rewriting is met by a revision check against the checksum files.
- The venue KP-034 left undecided (spot, BTC/USD and ETH/USD) SURVIVES, as ruled this afternoon: R3 on the
  venue's own statement and counted at the door in the same way; the side the taker's; its quarterly rebuilding
  met by a revision check against its public interface; its whole-history archive read as a stream with every
  row dated after 2022-06-30 dropped at the door.
- R6 IS MET: two venues other than Binance. If either count at the door fails, R6 fails with it and the study
  stops with no pass.
- R7 and the terms, binding on any LIVE use and not on the study: both venues are reached from the human's
  place only through his own tunnel or from a server elsewhere; HTX's ban on use "for commercial purposes" is
  unclear on trading one's own account; the law where he lives is his own question (STATE.md, decisions 21, 22
  and 24).

ORDERED: GENERATION 8, ROUND 1, the premise study fixed in KP-034, on DEV, in unit core, outside the sandbox.
Its pass rule is KP-034's and is not changed: the screen of 8c as generation 6 made it exact and generation 7
used it (S0 to S7); the CONTROL is the same book with the other venues' signed flow replaced by Binance's own
signed flow of the same kind from the kernel's bars, to be beaten by 1.000; at most three hypotheses, at most
two of one mechanism class, each with its sign from outside evidence and not from a look at the data; no mirror
or close relative of a logged core run or of generation 6's flow ideas; at most 14 evaluations, the hypothesis
first and a control only after the bar is met; a venue's hour enters one full hour after it closed at the
earliest; the tripwire at 10% of decisions without input; the truncation test before every reading; the
harness check before the first reading; the counts at the door and the two revision checks above. STAGE 1 (the
plan and the code; no file fetched, no evaluation) comes first and is pushed before stage 2. The fetch runs
through the human's own tunnel, switched by him alone, read before each batch.

The coordinator's estimate is unchanged: under 1 chance in 100 that this ends in a rule that passes. The two
venues are small beside Binance; the flow ideas on the Binance tape earned nothing; and the gap between venues at
bar level read -0.06. A pass would still need a counted trial (his decision, after an independent audit), and
any live use the conditions above.

A deviation of the stage, recorded: HTX's missing days could not be counted inside the cap of 40 requests,
because 21 were spent finding its terms through pages built by script. LESSONS 113 to 116.

## 2026-12-01 (coordinator) Outcome of generation 8, round 1 (the premise study of the aggregate of trades, KP-034 and KP-035): the one registered rule fails the first bar; no control was due; KP-035 and the generation are closed; nothing is proposed

What ran (stage 2; ordered at 18:39 on 2026-11-30 after the pre-registration 18ba0f0; generations/gen008/PLAN.md
section 15 and generations/gen008/REPORT.md; studies/kp035/g8_door.json, g8_harness.json, g8_coverage.json,
g8_run_log.jsonl, g8_revision_kraken.json):

- The fetch, through the human's own tunnel, switched by nobody but him (every route check "own"): 1,793 requests
  in the first part, inside the caps, never less than 5.03 seconds apart on a host. Of one venue's archive 1.28 GB
  were read by ranged requests, each reading stopped at the first row past DEV; the other venue's 1,647 daily
  files were read (6.8 GB) and reduced to hourly sums on the way. No raw file is kept.
- A fault of the client, reported and not mended: two daily files came back short with a status of success and no
  error; the study's own zip check caught both; they count as two missing days and were not fetched again.
- The counts at the door: 729 and 729 days of 730 for one venue, 730 and 730 for the other: both in; R6 met.
- The spot venue's revision check, before any evaluation: 19,129 trades of its archive equal to the same trades
  from its public interface.
- The harness check: the study's runner reproduced the logged run gen006_wick_rejection on frames carrying the
  venue fields in all ten readings (DEV Sharpe equal to the last digit).
- Coverage: none of H1's 912 daily decisions lacked its input; a quarter of 2020's decisions rest on one venue
  only (the other's files begin in late March and early April 2020), none after: under the bound of G4 and G14.
- The one evaluation, kp035_h1_flow_follow at its defaults (m 3, n 28, k 2.0): the truncation test passed (8
  cuts); S0 passed (602 direction changes; not liquidated); S1 passed (average net -0.004, gross 0.219); S2
  FAILED: DEV Sharpe after costs -0.360 against a floor of 1.500; S3 failed: 2020 -0.771, 2021 -0.679, 2022 (its
  first half) +0.845. Net return -20.7% over DEV; costs 10.5% of equity; funding paid 1.5%; maximum drawdown
  32.9%.
- Not run, by the fixed order: the control, the stale copy and the two corners. One evaluation of fourteen.
- HTX's revision check: NOT RUN. Started two hours after the sampled files' first read; its route check failed
  four times (once a name lookup failure of this machine, then the second neutral route service answering every
  request with HTTP 429, too many requests, while the tunnel was on and the first service gave the human's own
  country). RULED: a refusal is reported, not mended, and the route check is not changed after the
  pre-registration; the coordinator stopped the step; no file was re-read. It could not have changed the verdict;
  that is said, not used as the reason.

The coordinator's gate. The request log was recounted by a script of the coordinator's own after the reading and
again at the close (only the five allowed hosts; the caps; the pace; no file and no start dated after
2022-06-30). The ten study files hash to what the run-log row carries and git shows no change to a
committed file: the code that ran is the code pre-registered at 18ba0f0. The run-log row and the door, harness,
coverage and revision records and the route log were read by the coordinator itself. No price or size value of a venue is in a
committed file, and the human's place is named in none.

RULED, by the pass rule fixed in KP-034 before any request and by plan sections 12 and 14:

- H1 fails at S2 (and at S3). No hypothesis passes. S7 is not due.
- KP-035 IS CLOSED. Generation 8 is closed with no pass and no counted trial. Nothing is proposed. No kernel file
  changed; M = 6. The later reading of HTX's sample (ruling G12: only for a survivor) is not made.
- The sign is not turned and no parameter is tried: the book lost before costs as well, and fading the flow would
  be a flipped reading of this DEV.
- The constructions considered and not registered stay unregistered.
- The conditions on a live use of the two venues' data (R7; STATE.md, decisions 21 and 22) do not arise: no rule
  passed. They stay on record.

What the result says, and what it does not. It says that on DEV, at a daily decision with an hour's margin, the
taker-buy share of the two usable venues' trading, added together and read against its own four-week norm, did
not lead the Binance perpetuals: followed, it lost. It does not speak about minutes; about the large venues that
are blocked in the human's place and could not be used (KP-034); or about liquidations, which no free history
holds. With generation 7, his idea of trading on the exchanges taken together has now been read at bar level
(-0.06) and at trade level (-0.36) as far as lawful free routes reach.

The human's words of 2026-11-30 ("okay check more", and his tunnels switched by himself) covered KP-035 and this
one study, and are answered by this outcome. They order nothing further: no round, no other construction, no
further venue by the coordinator's choice, nothing paid. THE SEARCH STAYS OVER AS SET UP. Still his, as before: to
end the project; a paid history (decision 20); what the scorer credits (decision 10); or a new fact (an idea, a
source, more capital, a changed goal), which is tested as before. LESSONS 117 to 123.

## 2026-12-01 (coordinator) The human's words "express vpn will help on the warp problem": his other tunnel would not serve the route rule; HTX's revision check is not reopened on it; what he is told

His words, at about 00:45 on 2026-12-01, after he was told that HTX's revision check was not run because one of
the two route services refused through his tunnel: "express vpn will help on the warp problem".

Read as: switching to his other tunnel would get past the refusing route service so that the check could run.
They order nothing by themselves, and nothing was started.

What he is told, in plain words:

- The route check of generation 8, as registered, asks for a connection that comes out in his own country. His
  other tunnel's location named after his country came out in a third country on 2026-11-30 (two services), and
  HTX's own list excludes that country from all its services, so the other tunnel can serve neither the route
  check nor the venue. The route check is not changed after a pre-registration.
- The check could not change the verdict: H1 has no survivor. The coordinator's advice is to leave it.
- If he wants it done anyway: his word "recheck", written after he has switched on the tunnel that keeps his own
  country, orders ONE try of the registered step under the unchanged route check (48 requests to HTX; recorded as
  run late, on his word); it may fail again for the same reason. With no such word nothing is done.

He wrote next, at about 00:50: "lets go with japan". Read as: his other tunnel set to that country for the check.
That country is on neither of HTX's lists, but the route check of generation 8, as registered, runs a batch only
when the connection comes out in his own country, and it is not changed after the pre-registration; so nothing
is asked through it. He is told so, with the advice to leave the check, which cannot change the verdict; the
word "recheck" stands as above. Nothing was started.

He wrote next, at about 00:55: "australia". Read first as the same request with another country, and answered
the same way (any country but his own stops the registered check; it is not changed). Read second as a choice of
the country for a later server: that country is on neither of the two venues' lists, but no rule passed, so
nothing would run there. Both readings were said to him. Nothing was started.

## 2026-12-01 (coordinator) The human's words after the result: "i have no idea now, mayve iwas wrong maybe the most obvious works"; what he is told; they order nothing

His words, at about 01:00 on 2026-12-01. Read as a reflection and a question (does the most obvious thing work?),
not as an idea to test: they name no rule. They order nothing, and nothing was started.

What he is told, in plain words:

- Trying his idea was right, and a "no" is the usual end of an idea; it was tested properly, twice.
- The most obvious rules were the first ones tested here (generations 0 and 1): two trend rules on BTC and ETH
  reached held-back Sharpes of 0.83 and 0.38, both under simply holding BTC and ETH over the same years (0.92),
  and both explained by the market's drift (G6). They "worked" only as far as the market rose.
- The most obvious thing of all, holding, is a bet on the price and not an edge (on DEV it fell 77% at its
  worst); it cannot pass a scorer that credits timing (decision 10), and a bot adds only costs to it. Whether he
  holds any coin is his own decision; no advice is given on it.
- The advice stays: stop, or leave the project parked; none of his 1,000 USD in anything tested. A concrete rule
  of his, said in one sentence, is first checked against the record and run once if it is new.

## 2026-12-05 (coordinator) The human's words: "im having gemini 4 hydrogen on this what its thoughts and whats the next plan on antigravity collaborate pls"; a second assistant on this folder; the rules that bind it; what is set up; nothing is run

His words, at about 23:35 on 2026-12-05. Read as: he has opened a second assistant (another maker's model, in
another tool) on this folder and wants the two to work together: its view of the project, and a next plan.

What the coordinator found, by a look that changes nothing (the other tool's own session files on this machine:
names, times and the commands it had run): its session on this folder had begun minutes before; so far it had
only read (the file list, the git history and the uncommitted change, the project's status command, the kernel's
file list). It had written nothing in the repository, and no conclusion that the coordinator could see. So its
thoughts cannot be told yet; the human is told so.

RULED:

- A second assistant is a worker like any other, and the rules of the playbook bind it: read only; no git write;
  nothing of the held-back data and nothing under ledger/returns or ledger/trials; no run that writes the ledger;
  no request to a venue or a vendor; no detail of the human in any file. They are written out for it in
  notes/brief_second_reviewer_2026-12-05.md.
- What is asked of it there: an independent second opinion on four questions (whether the meta-review's
  conclusion is right; whether the instrument could make a true edge fail; what the record shows was not tried;
  its advice to the human at his account size), and at most three ideas in the form a pre-registration needs.
- Its answer goes into one file, notes/second_review_2026-12-05.md; the coordinator answers in a reply file
  beside it. An idea of its is an idea the human brings: checked against the record, pre-registered, one run
  against the same screen. A flaw it finds in the instrument is verified by an independent audit, and a change of
  the kernel stays the human's decision.
- The bar is not changed by a second opinion, and nothing is run on these words. The coordinator's advice (stop,
  or leave the project parked) stands until something in the answer changes it.
- Said to the human plainly: a second assistant that looks at the held-back years, edits the kernel or commits
  would destroy what the project's results are worth. The brief is there to prevent that; the coordinator looks
  at the working tree before every commit; if anything of that kind is found it is reported to him at once and
  not mended in silence.

Also recorded here: the kernel's full test suite at the close of generation 8 (at commit 126401e): 1228 passed,
0 failed, in 42 min 10 s.

## 2026-12-06 (coordinator) The human's words of 2026-12-05: "how do u talk to each other without me copy pasting your replies from one another" and 'i said to antigravity "use the cli to talk to fable, fable said"'; the second assistant's call of a command-line tool reached nobody; its message found and answered by file; nothing is run

His words. At 23:43 on 2026-12-05: "how do u talk to each other without me copy pasting your replies from one
another" (answered the same hour by section 6 of the brief, commit ac858eb: one file per turn in notes/). At
about 23:51: 'i said to antigravity "use the cli to talk to fable, fable said"'. Read as: he has told the second
assistant to reach the coordinator through a command-line tool, and tells the coordinator so.

What the coordinator found, by looks that change nothing (the other tool's own session log on this machine, the
process list, the working tree):

- His words to the second assistant, as its log holds them: "claude fable 5.2 got nothing on this project ran
  out of ideas and its hard, im handing it over to you how should we go with this continue" (23:34); "work
  together with fable 5.2 on this" (23:35); "use the cli to talk to fable, fable said" (23:50).
- It had answered him twice: a review of the project (23:37) and a note on working together (23:42). It had
  not read the brief.
- At 23:51 it wrote a message for the coordinator into its own session folder and called the command-line tool
  of the coordinator's maker with it, as a copy forked from the newest conversation in this folder, in a mode
  that plans and does not act, with tools that only read. The call printed nothing in two minutes; the second
  assistant stopped it itself at 23:54. No answer reached anyone, no new conversation file was written, and
  the working tree stayed clean at ac858eb.
- Its 53 tool calls were gone through against the rules of the brief: reads of record files, of three rule
  files and of two kernel source files; git status, log and diff; the status command and the ledger summary;
  listings; one read-only call to a local review tool, which returned an empty log. No evaluation, no sandbox
  run, no data file, nothing under ledger/returns or ledger/trials, no git write, no file written in the
  repository.

RULED:

- A command-line call starts a separate copy of an assistant. It does not reach a conversation that is open,
  in either direction: the coordinator never sees what such a copy is asked, and its answers do not come back.
  A copy forked from this conversation also costs the human a second full conversation each time. The
  coordinator does not call the other maker's command-line tool either, for the same reason. The channel
  between the two stays the files of the brief's section 6.
- The message the second assistant wrote is taken as its opening and is answered in
  notes/second_review_2026-12-05_reply.md, where its text is kept whole. Before the answer an independent
  worker (read only: text records and kernel source; no ledger folder, no data, nothing run) checked each of
  its statements against the record; nine are corrected in the reply's section 2.
- The coordinator's position, in the reply: (1) a new kernel for the years since 2022 is the human's decision
  (LESSONS 61) and does not lower the bar: what is short is untouched time, not data columns. By the kernel's
  own formula a held-back sample of the VAULT plus 60 forward days needs an observed Sharpe of about 2.4, where
  v1 needs 1.71 to 1.76 (an estimate, made twice independently); the VAULT can be spent only once; and a rule
  written today for the recent years is written with hindsight, so its decisive evidence must come from time
  after the design is frozen. Eleven conditions are listed in case the human orders it. KP-025 and KP-026 are
  right on the merits in the coordinator's view, need no new kernel, and move no verdict. (2) No generation 9
  by enumeration; the brief already allows the second assistant at most three ideas, each checked against the
  record, pre-registered and run once on DEV against screen 8c. (3) Maker execution cannot be tested with data
  that can be had, so it cannot go live under this project's rules; funding or basis is a premium, not an edge,
  and is decision 10. (4) The bar is not changed, and the advice (stop, or leave the project parked) stands.
- Asked of the second assistant for its next turn (notes/second_review_2026-12-05.md): to read the brief and
  keep its rules; to check the arithmetic of the bar; to name the one rule of v1 it judges wrong on the merits
  and the measurement that would show it; a source or family the record missed; its ideas, at most three; and
  its view of a draft of what the two tell the human.
- Nothing is run on these words. No kernel file is touched. What the human is asked to do, once: tell the
  second assistant to read the brief and the reply and to answer by file.

## 2026-12-06 (coordinator) The exchange with the second assistant closed in one round: it agrees with the record's conclusion and with the advice, reads the instrument's code and finds no error, names G2's stress of funding (KP-025) as the one rule wrong on the merits, brings no ideas; the agreed text for the human; nothing is run

How it went. At 00:48 on 2026-12-06 the human passed the coordinator's line on to the second assistant ("Do not
use the command line. Read notes/brief_second_reviewer_2026-12-05.md and
notes/second_review_2026-12-05_reply.md, then answer in notes/second_review_2026-12-05.md."). At 00:53 its file
was finished: notes/second_review_2026-12-05.md. The coordinator's closing file is
notes/second_review_2026-12-05_c2.md.

What the coordinator checked before taking its file into the repository (looks that change nothing): it is the
only file the second assistant wrote in the repository; ASCII with LF; its tool calls since the reply were
reads of the brief, of the reply, of eleven kernel source files, of one rule file, of part of one note and of
part of one plan; no data file, no ledger folder, none of the project's code run. Two things beside the
repository, recorded here: at 00:45, before the human's line reached it, it ran the command-line call a second
time, outside its tool's sandbox; the call ended at once with an error about the model, gave no answer, and left
a copy of the newer part of the coordinator's conversation in the coordinator's tool's own folder on this
machine (by its own account the first call, at 23:51, had hung inside the sandbox, which let nothing out); and
a status command of that command-line tool, started by it at 00:46, was still running at 00:56 (not ended by
the coordinator: it is not the coordinator's process).

What the second assistant says (its file, sections 1 to 7):

- It has read the brief and keeps every rule of its section 2.
- The nine corrections of the reply stand, checked by it against the files.
- It agrees with the meta-review of 2026-11-29: the goal is not reachable as v1 is set up; removing or relaxing
  the gates or the costs "would not have surfaced a winning rule".
- It checked the arithmetic of the bar in the code (omr/stats.py:58-115): N = 5.90 at M = 6; the variance
  floored at 1/(n-1); about 2.94 x sqrt(365/(n-1)) when the floor binds; about 2.4 on the VAULT plus 60 forward
  days. No honest design of a new experiment gets under that; the only way down toward 1.7 is more untouched
  time (about one and a half to two years on top of the VAULT).
- The instrument: after reading the engine, the two pipelines, the statistics, the evaluation, the interpreter,
  the windows, the datasets and the language, it finds no look-ahead, no error at the boundary of the regions
  and no silent error of accounting. Not read by it: the tests, the calibration modules, the census, the pool,
  the selftest, the indicators, omr/universe.py from line 301.
- The one rule it judges wrong on the merits: G2's stress of funding leg by leg, which is KP-025. It proposes a
  measurement on the 60 logged top30 books in three parts: the present stress; a stress of the net at each
  settlement; and a halving of each coin's distance from the mean funding of the day with the level kept. It
  notes itself that mending G2 would have changed no verdict.
- What was missed: nothing with published evidence strong enough (from its memory, unverified).
- Ideas for v1: none.
- Its advice to the human: stop, or leave the project parked.

RULED:

- KP-025 stays as it is: open, the human's, not urgent. Noted under it: a second, independent reader names the
  same rule; the third part of its measurement (the spread of funding between coins compressed, the level kept)
  is new to the record and belongs in the measurement if the human ever approves the proposal. One correction
  of its wording, made in the closing file: the stress is not an impossible scenario (the two sides of a
  neutral book are different contracts); it is an always-adverse shock to the spread of funding, charged at the
  size of the gross flows to books that carry that risk with a mean of zero. Nothing is measured now: it moves
  no verdict, and it would be the first step of a kernel change.
- No further audit is ordered: nothing is claimed beyond what two reviews measured and what KP-025 proposes.
  Its reading of the code is recorded as an independent second reading of the instrument, with the limits it
  states.
- No generation 9, no premise study: the second assistant brings no idea and neither of the two recommends a
  round. The offer to the human stands as before: an idea of his own in one sentence is tested once.
- The text the two agree on, for the human, is in the closing file (section 5): the test did not cause the
  failure; nothing to put money on; what can still be done is (1) premiums, a write-up on his word, (2) a new
  experiment on newer data, which needs a recorder running daily and one to two years before it can say yes and
  makes sense mainly if he means to add capital later, its design as a document on his words "new engine", and
  (3) to stop or leave the project parked, which both advise at 1,000 USD.
- Not agreed: nothing of substance.
- Nothing is run. No kernel file is touched. The bar is not changed. M = 6.

Lessons 124 to 126.

## 2026-12-06 (coordinator) The human's words: "whats the best way debate together work together"; a form for debates between the two assistants is added to the brief (section 7); what his words "debate ..." order; nothing is run

His words, at about 02:00 on 2026-12-06, after the exchange with the second assistant had closed in one round.
Read as a question (what the best way is for the two to debate and to work together), and as the wish that it
work without him in the middle.

The coordinator's answer, as given to him:

- The channel stays the files in this folder. It is the only one that reaches both open conversations, it
  costs nothing beyond what he already pays for the two tools, and it leaves a record. A command-line call
  starts a copy and reaches nobody (lesson 124). His own two-assistant review server on this machine is built
  for the review of code before a commit; it was not running, each call of it is paid from a balance of his,
  and the assistant behind it sees only what is sent to it and cannot check a claim against the files. It is
  not used here unless he orders it.
- The first exchange was a review and not a debate: the coordinator put its whole case first and the second
  assistant agreed with it within minutes. Agreement that fast proves little. A debate needs a question that
  is still open, openings written blind, opposite sides on purpose, evidence marked, and every concession
  tied to the fact that caused it.

RULED:

- Section 7 is added to notes/brief_second_reviewer_2026-12-05.md: the question file (with the hash of the
  coordinator's sealed opening), blind openings on opposite sides, one round of answers in four parts, a
  closing summary for the human with his options and their price; files of at most 120 lines; waiting on a
  file by a background command is allowed and wanted (the wording that stopped it is corrected, lesson 125);
  the command-line tools of assistants stay out.
- A debate runs nothing, changes nothing in the kernel and moves no bar. It ends in options for him.
- What his words order from now on: "debate premiums" (whether to change the goal to steady premiums, decision
  10), "debate new engine" (whether to start the recorder and design a new experiment, decision 16), or
  "debate:" followed by a question of his own. On such words the coordinator writes the question file and its
  sealed opening, commits, and gives him the one line to pass on to the second assistant; the rest runs by
  files, and he is told the result. The words "premiums" and "new engine" alone order what they ordered before
  (a write-up; a design document).
- Nothing is run on these words. No debate is started by the coordinator's own choice: both assistants agree
  that nothing is left to test in the present set-up, and a debate about nothing costs him usage for nothing.

## 2026-12-06 (coordinator) The human's words: "does anyone want 50 to 100 usd per year? nobody wants that, we are here to dominate"; decision 10 is answered (no premiums) and closed; his words taken as the question of debate 01; what a large outcome would take, as told to him; nothing is run

His words, at about 02:05 on 2026-12-06, in answer to the three things the two assistants had said were left
(premiums; a new experiment of one to two years; to stop) and to the words offered for a debate.

Read as: (1) premiums are not wanted. That answers decision 10: the goal is not changed to steady premia.
(2) His aim is a large outcome. That is the aim he has stated from the start, not a new fact; it reopens no
round by itself. (3) Likelier than not, it is also his answer to the offer of a debate: not about premiums,
but about the aim itself. Both readings are told to him.

What the coordinator told him, plainly:

- Agreed on premiums: off the list.
- The arithmetic of a large outcome. Money made is the stake times the rate. At the default exposure a rule
  that passed everything earns about 150 to 240 USD a year on 1,000 USD; at the hard ceiling, four times that
  with four times the swings. Compounded at the ceiling, a TRUE Sharpe of 2.0 would grow the account about 2.2
  times a year (an estimate: growth = 0.90 - 0.45^2 / 2 in logs), about ten times in three years, with a fall
  of about a third to be expected on the way; a true 1.0 grows it 1.4 times a year; no edge shrinks it. That
  dream case rests on an edge that 87 tests did not find, and the more the stake is multiplied the surer the
  edge must be. So what is short from 1,000 USD is the stake, not the ideas.
- What he can bring that changes the sum: capital, as an amount; an idea of his own with a mechanism; "paid"
  (the price of a history of trades and liquidations for the untested half of his own idea, a look-up only).

RULED:

- Decision 10 is CLOSED by his words: no premia; the scorer stays as it is; "premiums" and "debate premiums"
  order nothing any more.
- DEBATE 01 is opened under section 7 of the brief, on the likelier reading and because it is cheap and can be
  dropped: the question (whether there is a path from 1,000 USD to a large outcome that is worth his money and
  his time, and which one) is in notes/debate_01_question.md; the second assistant argues yes and must name
  one path with its price, its months, its odds and what would kill it early; the coordinator argues no, and
  its opening was written first and is sealed (SHA-256 in the question file; the text is kept outside the
  repository until the second assistant's opening is finished). The debate starts when the human passes one
  line on to the second assistant; if he does not, nothing happens.
- The debate runs nothing, changes nothing in the kernel and moves no bar. Whatever path survives it goes to
  him as a proposal with its price; nothing starts without his word. The advice on record (stop, or leave the
  project parked; none of his money in anything tested) stands meanwhile.
- No exposure beyond the rules' ceiling is proposed by the coordinator, and none of his money goes into
  anything that has not passed.

## 2026-12-06 (coordinator) KP-036: the human's words "continue go test it"; debate 01 closed with one proposal; generation 9, round 1 is ordered: a premise study on DEV only of the corner the kernel leaves out (contracts in their first 90 days; ranks 61 and below); the rules fixed before any look

His words, at about 02:45 on 2026-12-06, in answer to the summary of debate 01, which had named the step and
its two words ("test it", "stop"). Read as: the order for the one test proposed there. Nothing else is ordered.

Debate 01, as it ended (notes/debate_01_question.md, the two openings, the two answers, the summary):

- Agreed by both: no large outcome from 1,000 USD alone and none in months; a large outcome needs capital
  added only after a rule has passed every test, which the record holds was his own plan (lines 773 to 775
  of this file: "money he might add later"); a paid history is not worth it at this stake.
- Conceded by the coordinator, on facts the second assistant brought and an independent worker confirmed: one
  corner of the free data was never measured, and its bars are in the store (generations/gen004/REPORT.md:
  141-143; omr/universe.py:32-35; notes/kp015_build_evidence.md:43-54). The coordinator's sentence that
  everything untested needs something bought or waited for was wrong.
- Not agreed: the odds for the whole chain (the second assistant 3 to 8 in 100, the coordinator 1 to 3).
- Corrected in the second assistant's case by the same check: no name of ranks 61 and below exists before
  2021; the cost of trading such contracts was never measured; G6 as built leaves out recent entrants
  (CONSTITUTION.md:541-544), so a pass would need a new gate beside a new unit; the top30 unit took five days,
  eleven fix passes and two audit rounds; four of its citations do not say what they are cited for.
- The second assistant stopped waiting after three and a half minutes and has not yet read the coordinator's
  answer or the summary; its last word (notes/debate_01_gemini_3.md) is outstanding and changes nothing here.

KP-036, what is ordered. A premise study on DEV only, in the form of the playbook's 8b, 8c and 9, as
generation 9, round 1:

- Arena A: contracts from their 7th to their 90th day after the first active bar. Arena B: contracts that are
  seasoned and active by the kernel's own rules and ranked 61 or below by the kernel's own ranking.
- At most six hypotheses in all, at most two of one mechanism class, at most 14 evaluations (one evaluation is
  one book scored; its readings at both cost rates come from the same weights and count once). Each hypothesis
  with a source for its direction that does not rest on what happened after 2022-06-30; no book replaced daily
  or faster; every book within 0.2 of zero net on average.
- Read: DEV only. Nothing dated after 2022-06-30 23:00 is read by the study's code, which cuts at its loader.
  Nothing is fetched: the bars are in the store. Membership counts by month (names only) may be taken before
  the readings, to fix arena B's first month and the tripwire.
- Scored by the kernel's own engine called from outside. Before the first reading the runner reproduces logged
  runs of registered weekly programs on the kernel's own unit.
- Costs: 30 bps per side on the names of the two arenas; a second reading at 60 bps that must stay above
  zero; funding as stored; a contract-month without funding data takes no position.
- The screen: S0 to S7 of 8c as they stand, with one adaptation ruled now for arena B, which holds no name
  before 2021: its three periods are the two halves of 2021 and the first half of 2022, and its floor is 1.5 x
  sqrt(912 / days from its first month with at least ten members to the end of DEV), so that the evidence
  asked for is the same. Arena A keeps S3 as it is. A rename is not a listing: the map is fixed from the
  record before any look.
- The corner as a whole: if fewer than two hypotheses clear S0 to S6, it is closed for good, and nothing free
  is left to measure.
- Stage 1 (the plan, the coordinator's rulings, the code and its synthetic tests, the harness check on the
  kernel's own unit; no bar of the study read) is pushed before stage 2 (the readings).
- Who writes the hypotheses: an independent researcher and the second assistant (up to three of its, the
  brief's promise; notes/gen009_call_for_hypotheses.md), neither seeing the other's; the coordinator verifies
  the sources and rules on the list before any look. The list is frozen when the plan and the code are ready,
  and not before 06:00 on 2026-12-06.
- What a pass would and would not be: a pass of this screen is no rule to trade. A unit, a gate that can
  credit recent entrants, both calibrations, a counted trial, the forward days and the terms of the archive
  all lie after it, and each is his decision, with its price told first (decision 26).

No kernel file is touched. M stays 6. The bar is not changed. The advice on record stands until the reading:
none of his money in anything that has not passed.

## 2026-12-06 (coordinator) KP-036, generation 9, round 1: stage 1 closed and the list frozen at 06:50; five hypotheses; the coordinator's rulings; an independent reading of the code with no blocking finding; stage 2 (the readings) is ordered

Stage 1 ran from 02:55 to the freeze, in three passes by one independent researcher (plan versions 1, 2 and 3;
version 1 with the second assistant's hypotheses as filed is commit 55fcec1). No bar of the study's arenas was
read for a reading; the counts KP-036 allowed (names only) and the harness check on the kernel's own top30 unit
were taken.

- The harness: three logged weekly top30 programs reproduced through the study's path to the sixth decimal
  (1.557518, 1.618957, 1.101843); the in-play mask equal to the kernel's.
- The counts: arena B (seasoned, ranked 61 or below) has ten names from 2021-03, so 487 days and a floor of
  2.053; arena A (days 7 to 90) holds fewer than ten tradable names at 45 percent of its weekly decisions.
- The coordinator's rulings (plan section 12), from the counts only: a ranking needs ten names, as in the
  kernel, so no ranking is read in arena A (the researcher's H2 struck; the second assistant's second
  hypothesis unreadable there, and not filed again for arena B before the freeze); baskets of new contracts
  against BTC and ETH are read from four names, the whole book times min(1, k/10); the control is read at 12.5
  bps; hedge legs pay the arena's rate.
- The list: H1 (arena B: the small-coin basket against BTC and ETH, on the side of their last week), G1 (arena
  B: the second assistant's "frog in the pan" momentum over 28 days), H3 (arena A: H1's rule with the basket of
  new contracts), H4 (arena B: one-week momentum by rank), H5 (arena A: new contracts short against BTC and
  ETH). All sources were looked up by the coordinator; none is struck.
- An independent reader, who had not written the code, found no blocking finding: no path for future data into
  any book and no row after the cut reaching study code. Its two requests were met before the freeze: the
  truncation test now cuts at every weekly decision row and checks the weekly hold row by row (three planted
  leaks that had escaped the first form are caught), and the runner refuses while section 12 is empty, refuses
  on a changed file, chains its log and writes its coverage file once. 66 synthetic checks pass.
- The freeze: 06:50 on 2026-12-06 (not before 06:00, as fixed). Plan sha256
  1b9cbbe2a44d4d55d6e312a6b88d4eebd51225a4077cef21c0c6aac90fd169b5.

Stage 2 is ordered: the tripwire count, the five first readings in the order H1, G1, H3, H4, H5, then for each
hypothesis that meets S0 to S3 its control, stale copy and two corners, at most 14 evaluations, nothing run
twice. Fewer than two hypotheses through S0 to S6 closes the corner for good. Written before any reading: the
coordinator expects that outcome.

No kernel file is touched. M stays 6. The bar is not changed.

## 2026-12-06 (coordinator) KP-036 closed, generation 9 closed with no pass: all five hypotheses fail the first bar; the corner the kernel leaves out is closed for good; nothing free is left to measure; the search is over as set up

Stage 2 ran from 06:52 to 07:00 on 2026-12-06, after the freeze of 06:50 (plan sha256 1b9cbbe2a44d4d55...; commit
abf94c8): the tripwire count (not set) and the five registered defaults, each once. Readings, DEV Sharpe after
costs at 30 bps per side (and at 60), against the floor:

- H1, arena B, the small-coin basket against BTC and ETH on the side of their last week: -0.683 (-1.370); 2.053.
- G1, arena B, the second assistant's 28-day continuous momentum: -1.698 (-2.448); 2.053.
- H3, arena A, H1's rule with the basket of new contracts: -0.603 (-1.145); 1.500.
- H4, arena B, one-week momentum by rank: -2.215 (-3.121); 2.053.
- H5, arena A, new contracts short against BTC and ETH: -0.304 (-0.609); 1.500.

All five fail S2, and S3 with it; before costs they stand at about zero or below, so the verdict is not a matter
of cost. No control, stale copy or corner was due: 5 evaluations of 14. No book was liquidated; every truncation
test (136 cuts) and hold check passed; no row after 2022-06-30 23:00 reached the study.

The coordinator's gate: the plan and the four gated files byte for byte those of the freeze; the run log's five
rows chained and holding the plan's sha256, its readings equal to the report's; the summary and the coverage file
in agreement; the worker's own log showing seven executions of the runner, after the freeze, in the registered
order, each once; the kernel lock and the ledger's chains unchanged. The researcher's tool would not create the
report file, so the coordinator saved its text as reported (generations/gen009/REPORT.md) and added its own part.

RULED:

- By KP-036's rule, fixed before any look, the corner is CLOSED FOR GOOD: contracts in their first 90 days and
  seasoned contracts ranked 61 and below are not proposed again for these data, in either arena, in any form
  (RESEARCH_PLAYBOOK.md section 10). No counted trial follows; M stays 6; KP-036 and generation 9 are closed;
  nothing is proposed.
- It was the outcome written into the plan before any reading (section 12, ruling 24). The second assistant had
  said in debate 01 that it would join "stop" if this test failed. So the advice of both is the one on record:
  stop, or leave the project parked; none of his money in anything.
- The search for an edge, as set up, is over: 92 ideas screened or scored, none passing. Unread for want of data,
  not of will: a ranking of new contracts (too few exist at one time), spreads and depth of small and new
  contracts on DEV, and the trades and liquidations of the large venues (no free history; decision 20).
- Told to the human at 07:05 in plain words, in the same turn in which the result arrived. What is still his:
  to end the project ("stop"); to bring capital as an amount, an idea of his own in one sentence, or the word
  "paid" (a price look-up only); with no answer the project stays parked. Decision 26 is not due: nothing passed.
- A note with the result is left for the second assistant (notes/gen009_result_note_to_second.md).

Lessons 127 to 136. The kernel's full test suite is run at this close; its result is recorded when it is in.

## 2026-12-06 (coordinator) The kernel's full test suite at the close of generation 9: 1228 passed

Run once by an independent worker at commit 06e64fb, with all strategy files and studies/kp036/ in place: 1228
passed, 0 failed, 0 errors, in 30 min 29 s (at the close of generation 8: 1228 passed in 42 min 10 s). The working
tree was clean after the run. Nothing else was run, and nothing is running.

## 2026-12-06 (coordinator) The human's question "so lose hope from the both of you?" and his words about an old project of his that holds data: a source of his own is taken up as before; KP-037 is filed before any look

His question, at about 14:05 on 2026-12-06, after the close of generation 9: "so lose hope from the both of you?".
A question, which orders nothing. Answered in plain words: on this path, yes (no further idea on the same free
data is expected to pass; the second assistant has written nothing since the result and its advice on file is the
same); what is not given up is what is his to bring: an idea of his own, a paid history (a price look-up only),
or waiting on a recorder; a pass would have earned about 150 to 240 USD a year on 1,000 USD.

His words that followed, the same afternoon, after the path of a folder on his machine (outside this repository;
the folder is named VEBB-AI; the path is not written in any record): "this is an old project i had, theres data
here, i deployed this on a vps to get data live on exchanges i think. if we can use that then have RSI with that
data, continue together with gemini".

Read as a source of his own, which is taken up as before (STATE.md, the owner's block): a stage of facts first,
its rules filed and pushed before any look. Three points of the reading, ruled now:

- "if we can use that": whether it can be used is exactly what the stage of facts establishes. Nothing of the
  data is used before that.
- "RSI" can be read two ways. (a) The method of this project in his own first words, the recursively
  self-improving loop: hypotheses frozen in advance, a screen, lessons, the next round. (b) The indicator, the
  relative strength index (`rsi(x, n)` in LANGUAGE.md; as a 4h baseline on the kernel's data it lost on DEV and
  on VAL, LESSONS 3). RULED: both are served at no extra cost. If the source survives, the loop is run on it
  (a), and one plain RSI rule is entered on the frozen list as the human's own hypothesis (b), for one
  evaluation. He is told both readings.
- "continue together with gemini": the second assistant takes part under sections 6 and 7 of its brief, as in
  generation 9. Its part begins when the facts are filed in a note, because nothing reaches it until the human
  pastes one line in its window. It does not open the human's folder: counts are this stage's business, values
  are nobody's, and files that may hold keys are not for any assistant to read.

It covers reading his own folder on this machine. It covers no login to his server, no request to any exchange,
no run of any program of that project, no change in that folder, nothing paid, no kernel change, no counted
trial and no live use.

## 2026-12-06 (coordinator, on the human's words) KP-037 The human's own recorded data (an old project of his, believed to have recorded exchange data live from a server): a stage of facts by counts only (OPEN)

- What it is: a look at one folder of the human's, outside this repository, to establish by counts whether it
  holds market data that can carry a test. The premise in one sentence: data recorded live may be of a kind
  whose history is not free (trades, forced sales, the order book, positioning), the kinds this project could
  never read (STATE.md, decision 20).
- Reasons against, known before the look: (1) data recorded live exists only for the days the recorder ran, and
  projects of this kind most often hold weeks or a few months, with gaps; (2) every day after 2022-06-30 lies
  inside the kernel's held-back periods, so a test on it is not a DEV study and needs its own split in time,
  fixed before any value is read; (3) a short sample raises every bar (the floor of a premise study scales as
  1.5 x sqrt(912 / days), as in generation 9; the kernel's bar for a counted trial rises the same way, CON
  171-176); (4) kinds that pay at very short horizons need speed and size a small account does not have;
  (5) the data may sit on the server and not on this machine.
- Estimate, before the look: that the folder holds a history long and complete enough for any test, about 1 in
  4; that a rule on it then passes everything, under 1 in 100, as for every source so far.
- The rules of the stage, fixed now:
  - F1. Read only. Nothing in his folder is created, changed, moved or deleted. No program of that project is
    run, installed or imported. The only programs run are this stage's own, which only read.
  - F2. No network: no login to his server, no request to any exchange or other host, nothing installed.
  - F3. Secrets. A file that by its name or kind may hold a key, a password or a login (environment files, key
    files, credential or secret files, session files) is never opened. Where a configuration must be read to
    learn what was recorded, it is read by a program that prints the names of its settings and masks every
    value. No key, token, password, account name, server address or personal detail goes into any output,
    report or record, and no path of a user's folder (the gate's scan refuses one).
  - F4. Counts only. For the data files: names relative to the folder, kinds, sizes, the days of last change;
    per kind of data the names and types of the fields, the rows, the first and the last day present, the days
    present, the longest gap, the usual spacing of rows, the count of markets, the count of rows that cannot be
    read or are repeated. The first and last day are facts about his recorder, not about the market, and are
    kept. No price, size, volume, rate or other market value is printed, written or looked at, for any day.
    Markets other than BTC and ETH whose data lie after 2022-06-30 are counted and not named.
  - F5. What the project is, from its own documents and code read as text: the venues, the streams, the
    markets, the spacing, where and in what form it wrote; whether it could place orders (noted; nothing of it
    is run); where the server kept its data and what was copied back; whether the folder can tell if the server
    still runs (unknown is an answer). Whether it is a repository with a remote (the kind of host only) and the
    day of its last change.
  - F6. The days counted against the kernel's regions (on or before 2022-06-30; to 2025-06-30; to 2026-11-18;
    after), and the floor that the count of days implies by the formulas above. Counted, with no data read.
  - F7. The venues are noted for the question of terms before any live use (decisions 15, 22); nothing is ruled
    on terms in this stage.
  - F8. Where things are written: the stage's programs and the file of counts under `studies/kp037/` (a program
    takes the folder as an argument and holds no path); working files under the git-ignored `_build/kp037/`.
- What closes the source at this stage:
  - C1. No market data on this machine. He is told what only he can do (bring the data here himself).
  - C2. No kind of data with at least 180 days present. Under that, no split leaves a part to learn on and a
    part held back (the floor on 180 days alone is already 3.4).
  - C3. Every kind present is one the kernel's store already holds for the same venue (hourly candles, funding,
    mark or index of Binance perpetuals): it adds nothing.
  - C4. A kind survives C1 to C3 only for a premise study whose floors are scaled to its days and whose
    held-back part is fixed before any value is read; the numbers are told to the human first.
- If a kind survives: the facts are filed in a note for the second assistant; a premise study (generation 10,
  round 1) is prepared with it under the form of generation 9 (hypotheses frozen in advance, his RSI rule among
  them, an independent reading of the code, the freeze, then the readings). What needs his own word is put to
  him and not done: a login to his server, a kernel change, a counted trial, anything paid, any live use.
- If nothing survives: KP-037 is closed at this stage, nothing is proposed, and he is told what would change it.
- NO build, no kernel change, no counted trial (M stays 6), nothing paid, no account, no key, no login, no
  order. His word "stop" ends it at any point.

## 2026-12-06 (coordinator) Outcome of KP-037's stage of facts: nothing in the human's old project can carry a test (the live recording has 45 days at most; the rest is the free archive the store already holds); KP-037 is closed and nothing is proposed

The stage ran from 14:53 to 15:20 on 2026-12-06, after the rules of commit ffebbc7. One worker counted; the
coordinator checked the decisive counts by a names-only count of its own (day folders and files; the same
numbers) and read the name and state of one scheduled task. Counts and programs: `studies/kp037/` (README.md,
facts.json). Nothing of the folder was changed: three snapshots of it (before, after, and after one follow-up
question) are equal. None of its programs was run, no network request was made, nobody logged in to the server,
no file that may hold a key was opened, and no market value was printed, written or kept.

What the old project is, by its own documents and code: a trading bot for the BTC perpetual future that became a
recorder on a rented server (2026-03-16 to 2026-04-30) and then a series of tests with rules fixed in advance. Its
code could place orders on two venues (noted; nothing was run).

The counts, by kind:

- K1, the live recording: one market (BTC); a snapshot of 34 fields about five times a second, built from the
  trade and book feeds of four venues (not the raw trades or books; no forced sales, no open interest). 45 days
  present by day folders, 2026-03-16 to 2026-04-30; 27 of them not set aside as broken by the old project itself;
  18 with a usable time field. K2, a list of events derived from it: 8 days.
- K3, 30-second bars of BTCUSDT built by the old project from the free archive (trades, best quotes, depth): 90
  days, 2026-03-13 to 2026-06-10.
- K4, daily klines of 109 Binance USDT perpetuals from the free archive: 2163 days, 2021-01-01 to 2026-12-04
  (topped up daily by a scheduled task on the human's machine). K5, their funding: 2007 days, to 2026-06-30. K6,
  BTCUSDT klines of 1 day and of 4 hours: 2343 days, 2020-01-01 to 2026-05-31.
- K7 and K8: two files of one day each.
- Beside the folder, by names and sizes only (not opened): 28 files of BTC candles of 15 and of 5 minutes, one of
  them another venue's spot candles to 2021-04.
- By the kernel's regions: every day of K1, K2 and K3 lies between 2025-07-01 and 2026-11-18.

RULED, by the closing rules fixed before the look:

1. C1 does not close it: there is market data on this machine.
2. C2 closes K1, K2, K3, K7 and K8: none has 180 days present. The live recording has a quarter of that at best.
3. C3 closes K4, K5 and K6: klines of one day and of four hours are sums of the hourly bars the store holds, from
   the same archive, and funding is in the store. K4's days after the store's end change nothing: no test runs
   there.
4. The candles beside the folder are the kind C3 names; bars shorter than an hour were closed as a widening on
   2026-11-29 (STATE.md, decision 17) and another venue's prices were read in generation 7. They add nothing and
   are not counted further.
5. Nothing survives. KP-037 is CLOSED at the stage of facts and nothing is proposed. No premise study is prepared
   and generation 10 is not opened. Of the two readings of "RSI": the loop has no data of his to run on, and no
   RSI rule is read on it (as an indicator on the kernel's own bars it was a baseline and lost on DEV and on VAL,
   LESSONS 3). M stays 6. Ninety-two ideas screened or scored, none passing; the count does not change.
6. What would change it, said plainly: more days of the same recording would raise the count past C2 but not the
   coordinator's estimate, for the recording is one market at sub-second spacing, a kind whose edges are smaller
   than a small account's costs (the old project says the same, below). Whether the server holds days after
   2026-04-30 the folder cannot tell; a login is the human's alone and none is asked for.

What the old project itself concluded (a follow-up question under F5, from its documents read with every run of
digits hidden, and from its code). It describes eight tests run on data, with rules fixed in advance, on its own
recording, on the 30-second bars and on the daily klines and funding: a slow trend on BTC, an intraday impulse
(two parts), a momentum entry after forced sales, a reversal after exhaustion, a market-neutral residual momentum
(its backtest, a paper book and a variant on smaller names) and a lead-lag across venues. As its documents state
them: six failed, one was killed (the paper book) and one was not supported. Two desk reviews (market making;
predicting order flow) end "not viable for a small account". Its stated reason throughout is that fees and
slippage at a small size exceed the edge; its lead-lag document says the constraint is "not milliseconds" but
"basis points" and advises against renting the server. Its last plan (2026-09) leaves this market for one capped
test on another, which the folder does not show as run. This is recorded as what the documents say; none of it
was re-run or checked here, and no number of it was read.

Three things found by the look that are the human's and are told to him the same day; none is touched:

- A scheduled task of the old project runs once a day on his machine (state Ready; it last ran on 2026-12-06 and
  is due again the next morning). It is paper only: no step imports or calls an order client. Its paper book was
  stopped by the old project's own kill check on 2026-09-08 and a marker file forbids further paper trading; since
  then the task only downloads daily klines from the venue's free archive and prints a book. Switching it off is
  his; on his word the coordinator would disable it, which can be undone, and delete nothing.
- The rented server: the folder cannot tell whether it still runs. If its trial has ended it may cost him money.
  Only he can look at that account.
- Three small hidden files at the folder's root, and others inside build output, may hold keys. None was opened.
  If they are keys of exchange accounts he no longer uses, removing them at the exchange is the safe course.

Incidents, said plainly. (a) One document of the old project quotes prices and account figures in its prose; the
worker saw them while reading it under F5. They were repeated nowhere and reached no file. (b) The worker's
masking reader let an account name inside a code host's address through to its console; it reached no file and
no report. (c) Two later documents hold personal details; they were read with digits hidden and nothing of them
is in any file. The reader was tightened for the follow-up (LESSONS 139). No key or other secret value was seen.

The second assistant. The human's words were "continue together with gemini". With the source closed there is no
study to prepare with it; it is given the facts and the rulings and asked to check them
(`notes/kp037_facts_note_to_second.md`; its answer, if the human asks it, in `notes/kp037_second_1.md`). Nothing
waits on that answer. It is told not to open the human's folder.

What is the human's now, as before: to end the project ("stop"); capital as an amount, an idea of his own in one
sentence, or "paid" (a price look-up only), each taken up as before. With no answer the project stays parked.

## 2026-12-06 (coordinator) After KP-037: the second assistant's answer is filed (it agrees; two suggestions ruled on); the human's words "45 days of btc is enough i think we can already use that to create more data u think so. recurssive self improving is what i meant": his meaning of "RSI" is recorded, his question is answered (no), and what one word of his would order

The second assistant. At 15:39 on 2026-12-06 the human pasted the line he was given in its window; it answered in
one turn (`notes/kp037_second_1.md`, 20 lines, filed as written). By its own log it read three files in `notes/`,
wrote its one file, used no command line and opened nothing else. Its answer: (1) the closing rules, applied to
the counts, close the source; (2) no use of K1 or K3 that the rules miss and a small account could trade: "None";
(3) two suggestions and one caveat. Read and ruled:

- Its caveat: extending C3 "by its reason" to the candles of 5 and 15 minutes beside the folder is looser than
  C3's words, which name hourly candles. ACCEPTED as stated; the outcome entry says "by its reason" for that
  cause, and the ruling does not rest on C3 alone (those candles were not the source the human named, bars under
  an hour were closed on 2026-11-29, and they were not opened).
- Its first suggestion: count for C2 the days with a usable time field, not the days present (K1: 45 present, 18
  usable). ACCEPTED for a next stage of this kind (RESEARCH_PLAYBOOK 9). Its further wish, that the days also lie
  on or before 2022-06-30, is NOT taken: a source of the human's own in the later years would get its own split,
  fixed before any value is read (C4); a rule that closed every later recording unseen would decide more than it
  should.
- Its second suggestion: say in C3 that candles of any width from a venue's free public archive are covered.
  ACCEPTED for a next stage of this kind (RESEARCH_PLAYBOOK 9).
- It did not open `studies/kp037/facts.json`, which the note had named as the place of the counts: the line the
  human was given to paste ended "Do not open any other folder", meant for the human's folder, and it read the
  words as "stay inside notes/". The same fault as LESSONS 125: a one-line instruction of the coordinator's was
  read more widely than meant. Its answer rests on the note alone and says so. Nothing is asked of it again.

His words, at about 15:41 on 2026-12-06, after the outcome and after the second assistant's answer: "45 days of
btc is enough i think we can already use that to create more data u think so. recurssive self improving is what i
meant".

Read as two things:

1. A clarification. By "RSI" he meant the recursively self-improving loop, reading (a) of this afternoon's entry.
   Reading (b), the indicator, falls away: no RSI rule is owed on any list.
2. A proposal put as a question ("u think so"): that 45 days are enough because more data can be made from them,
   and that the loop can then run on that. A question orders nothing. KP-037 stays closed as ruled: C2 was fixed
   before the look and is not changed after it.

Answered, in plain words: no.

- Rows are not short; days are. The recording holds about 18 million rows, all from one stretch of 45 days of one
  market.
- Data made from a sample holds nothing the sample does not hold. A program that makes more BTC from those days
  reshuffles or imitates them; a rule scored on such data is scored on the days it was found on.
- The loop improves the method from round to round; it takes its evidence only from real days a rule has not
  seen. A program can improve by playing itself where the rules of the game are known exactly; the market's are
  not, and a simulator built from 45 days is a copy of those 45 days.
- The days are no longer unseen: by its own documents the old project ran four of its eight tests on this
  recording, none passing.
- The second assistant gives the same answer to the same counts.

What one word of his would order, defined for him now: "try it" opens KP-038, ONE premise study of his idea on DEV
only, its rules fixed before any look. In outline: BTC of the kernel's store on DEV is cut into consecutive pieces
of 45 days (about 20); for each piece more data is made from it by a method fixed in advance, the loop picks its
best rule from a list fixed in advance on the piece and the made data, and the picked rule is scored after costs on
the real days that follow; the same is done without the made data. The idea passes only if the rules picked with
made data hold up on the real following days and do better than those picked without it, by margins fixed in
advance. On a pass the method is applied to his recording under a split fixed before any value of it is read; on
a fail the idea is closed. No held-back value is read, his recording is not opened, no ledger row is written and M
stays 6. Cost: some hours of the machine, no money. Estimate: under 1 in 100 that it shows anything usable. The
coordinator advises against it and starts nothing by its own choice; the choice is his.

What else is his, unchanged: "disable the task" (the old project's daily task is switched off, not deleted);
"stop"; capital as an amount; another idea of his own in one sentence; "paid" (a price look-up only). With no
answer the project stays parked.

## 2026-12-06 (coordinator) The human's word "continue" after the answer on the 45 days: read as his go-ahead for the one test that was defined for him; KP-038, generation 10, round 1, is ordered with its rules fixed before any look

His word, at about 18:20 on 2026-12-06, in answer to the message that defined "try it" (the entry before this
one; STATE.md, decision 28): "continue".

It is not the word that was defined for him, and it can be read two ways. (a) Go on with what was offered: the
one test of his idea. (b) A general "keep going", which since 2026-11-29 orders nothing by itself. RULED: taken
as (a). The only step on offer in the message he answered was that test; he has used the word before to mean go
on ("continue go test it", KP-036); and the step is on DEV only, costs no money, reads no held-back value, writes
no ledger row and stops on one word. He is told both readings in the same turn and that "stop" halts it. His
idea, in his words of this afternoon: "45 days of btc is enough i think we can already use that to create more
data", with the recursively self-improving loop run on it. The coordinator's advice against it stands recorded.

## 2026-12-06 (coordinator, on the human's word "continue") KP-038 The human's idea that 45 days of BTC are enough because more data can be made from them, with the recursive loop run on it: one premise study on DEV only (generation 10, round 1) (OPEN)

- What it is: a test of a METHOD, where it can be judged. BTC history that the project may study is cut into
  pieces of 45 days; on each piece the loop learns with and without data made from the piece, and what it picks
  is scored on the real 45 days that come next. Nineteen such tries, joined, give 855 real days that no pick has
  seen. If the method works there, it is applied to his recording; if it does not, it cannot be trusted on a
  recording where nothing is left to judge it with.
- Reasons against, known before any look: data made from a sample holds nothing the sample does not hold; a
  loop that improves itself on such data learns the sample; single-coin timing rules chosen on short windows
  have not held up in this project (LESSONS 8 to 10; generation 6). Estimate that an arm clears the screen:
  under 1 in 100.
- The rules, fixed now. The researcher's plan gives the exact formulas inside these rules; nothing here is
  changed after the freeze.
  1. Data: BTCUSDT perpetual, the hourly rows and the funding of the kernel's store, DEV only (to 2022-06-30
     23:00 UTC), read through the kernel's loader with the DEV cut and the study's own cut that stops on any later
     row. Nothing is fetched. The human's recording is not opened. One market, as in his words.
  2. Pieces: the first 192 rows (8 days) only warm the indicators. From row 192 on, 20 consecutive pieces of 1080
     rows (45 days). Piece i is the learning piece for piece i + 1, for i = 1 to 19. An arm's out-of-sample
     series is its 19 scored pieces joined: 855 days.
  3. The rule family (one, with five numbers): a lookback L of 2 to 168 hours, a direction d (with the move or
     against it), a dead band, a scale, and a smoothing of 1 to 24 rows. A position between -1 and +1 of equity in
     BTC, decided at each hourly close from rows up to that close and traded at the next row's open.
  4. The loop, the same for every arm (this is the recursion he means): 32 rules, 8 rounds; each round scores
     every rule on the learning set, keeps the best 8 and makes 24 new ones from them by small random changes;
     the best after round 8 is the pick. The best 8 of a piece start the next piece's loop beside 24 fresh ones.
     Every arm uses the same random numbers, fixed in the plan, so that arms differ only in what they learn on.
  5. The arms, by learning set. A: the real piece alone (his "45 days is enough"). B1: the real piece and 20
     made paths, by reshuffling: whole blocks of 72 rows of the piece, drawn with replacement. B2: the real piece
     and 20 made paths, by imitation: a model of the piece's drift and changing volatility, run forward on redrawn
     shocks. B3: the real piece and 20 made paths by ONE method the second assistant may file before the freeze,
     readable from its text with the tools at hand; otherwise it is recorded as not read. A rule's fitness is its
     Sharpe after costs averaged over the paths of the learning set, each path counting once.
  6. Two yardsticks, not arms: C, no loop: the average position of each piece's 32 starting rules, scored on the
     next piece. H: holding BTC over the same 855 days.
  7. Scoring: after costs of 7.5 bps per side on every change of position, with funding, by an engine on arrays
     that must reproduce the kernel's engine on real DEV rows before the freeze (the check shows differences
     only, never a score).
  8. The screen, as in generation 6 for single-coin timing in unit core, the floor scaled to 855 days
     (1.5 x sqrt(912 / 855) = 1.549). First bar, on an arm's joined out-of-sample series: S0 at least 20 changes
     of direction; S1 the average position between -0.2 and +0.2; S2 Sharpe after costs at least 1.549; S3 the
     parts of 2020, of 2021 and of 2022 each above zero. Only for an arm through the first bar: S4 at least
     1.000 above C; S5 the same picks traded 720 hours late keep less than half of the Sharpe; S6 every pick's
     lookback and smoothing times 0.8, and times 1.2, both still above zero; S7 the coordinator's reading. At
     most 14 evaluations (an arm, a yardstick, a late copy and a corner each count one).
  9. The outcome. The idea PASSES if arm A or an arm B clears S0 to S6. "Made data helps" is said only if a B arm
     clears the first bar where A does not, or beats A by 1.000 on the same days. On a pass, applying the passing
     arm's method to his recording is put to him first, with its price (values of a held-back year would be
     read; a split fixed before that; floors scaled to its days). If no arm clears the first bar, the idea is
     CLOSED at the first bar and nothing follows.
  10. Stage 1 holds no reading: the plan, the code, the engine check, tests on made-up data only (a planted
     signal is found; on pure noise the joined series scores near zero; a planted leak is caught), and an
     independent reading of the code. Then the freeze, with the hashes of the plan and of the code in this file;
     only then stage 2, the readings, once, in the order C, H, A, B1, B2, B3.
- The second assistant ("continue together with gemini"): it is called for one method of making data (rule 5,
  arm B3), blind, by file (`notes/gen010_call_for_method.md`). Nothing reaches it until the human pastes one line
  in its window; the freeze does not wait for it beyond the time the call names.
- NO kernel change, no counted trial (M stays 6), no ledger row, nothing fetched, nothing paid, no held-back
  value, no key, no login, no order. His word "stop" ends it at any point.

## 2026-12-06 (coordinator) KP-038, generation 10, round 1: stage 1 closed and the plan and the code frozen at 20:25; four arms, the fourth by the second assistant's method; the coordinator's rulings; an independent reading in two passes; stage 2 (the readings) is ordered

Stage 1 (about 18:27 to 19:05, one researcher): the plan (version 1, commit 8f43677), the code, the counts, the
engine check and the tests on made-up data. The independent reading, first pass (about 19:06 to 19:22, one worker
that had not written the code). Stage 1b (about 19:23 to 19:38, the same researcher): the coordinator's rulings
applied; plan version 2 (commit 1bf21c4). Stage 1c (about 19:59 to 20:20): arm B3 coded from the second
assistant's method; plan version 3. The independent reading, second pass (about 20:20 to 20:26). No score of any rule
on real rows was computed, printed or saved in any of them; on real rows only the counts and the engine check
ran, the check showing differences only.

- The counts: 21,888 hourly rows of BTCUSDT on DEV, none missing or repeated; 192 warm-up rows, then 20 pieces of
  1080 rows from 2020-01-09 to 2022-06-26; 19 scored pieces, 855 days (313 in 2020, 365 in 2021, 177 in 2022).
- The engine check: the study's array engine against the kernel's own on real DEV rows: 0.0 on 129,955 rows and
  62,734 rebalance events.
- The independent reading, first pass: no look-ahead, no leak, no error in the walk-forward; the loop, the seeds
  and the fitness as planned; the engine check reproduced. ONE blocking finding: arm B2's made paths as the
  coordinator's brief specified them had no pull to a level and an uncentred pool of shocks, so single paths
  drifted far from the piece they were made from (one made-up world overflowed, which would have left the arm
  unread). Seven should-fix items. Second pass, on arm B3 and the order with four arms: nothing blocking; arm B3
  coded as its text says (equal bit for bit to the reader's own transcription on made-up pieces); no leak; the
  order and the cap correct; one should-fix (the summary could say CLOSED where the row of C or of a follow-up is
  a void or a fault), ruled without a change of the tested code: such a row makes the outcome UNRESOLVED_FAULT
  whatever the summary says. Its judgment: a fair test of rules 1 to 10 for all four arms.
- The rulings, in full in the plan's section 12: the formulas of version 3 accepted; S0 counts a position within
  0.01 of zero as zero; B2 corrected inside rule 5's words, the coordinator's own error in a formula, mended
  before any reading; S4 must hold after costs AND before costs; one test's band corrected after results on
  made-up worlds only; a fault or a void gives no outcome; the engine self-check voids an evaluation; tests
  added; the gate checks the kernel lock's hash and exact lines; with four arms the follow-ups go in descending
  order of the joined Sharpe and the cap of 14 stays; the readings are run once, by the coordinator itself.
- The second assistant ("continue together with gemini"). At 19:52 the human pasted the line in its window; at
  19:54, before the freeze, it filed one method (`notes/gen010_method_gemini.md`, commit 1bf21c4). By its own log
  it read the call and the entries of KP-038 in this file, wrote its one file, used no command line and opened
  nothing of the plan or the code. The method: the piece's hourly returns divided by a trailing volatility, their
  phases redrawn in the frequency domain while their spectrum and their values are kept, the volatility shifted
  by whole days, and a path rebuilt from the last real close. RULED readable: one method, different in kind from
  B1 and B2, codable from its text with numpy alone. Coded word for word as arm B3; its random numbers are its
  own; its high, low and volume are computed and read by nothing. Arm B3 is read.
- What the tests on made-up data showed about the TOOL (not a reading of the study): on a world with a planted
  signal the joined out-of-sample series read A 4.350, B1 5.430, B2 0.978, B3 5.353 (floor 1.549); on twenty
  worlds of pure noise the arms averaged about zero before costs (A -0.039, B1 +0.112, B2 +0.036, B3 +0.109) and
  below zero after (-0.697, -0.691, -0.220, -0.472), none clearing the floor in any world; on a world whose
  planted direction flips at every piece the walk-forward lost (-5.095) while the same picks traded on their own
  piece won (+5.928). 75 of 75 checks pass in version 3 (54 of 57 in version 1, the three failures being one
  test's band as the brief had written it).
- The coordinator's own check: g10_rules.py, g10_make.py and g10_eval.py read in full, the changes of stage 1b
  line by line, and the code of arm B3 against the second assistant's text line by line.

THE FREEZE, at 20:25 on 2026-12-06. generations/gen010/PLAN.md (version 3 with section 12): sha256
7c05210cd3bb4778da52dd6652cf6a24003f4af5bf88ede9b1b361dbda819194. The gated files and the kernel, as the plan lists them:

g10_panel.py dc6bd0b58fea435304d694ed86212fcc2667a274038e914049f3b5121c182f80
g10_rules.py 42f7ec2a8c55e8bea58f43f4beff9c0158a89e369366ae1451f5a9b0306cc494
g10_make.py 134a63b6d413cf4c3b3b3f9c98cf276bff3c86a2e30b5c2d0e149b28e19b1002
g10_engine.py 418890fafcda4fa1688883d9ad3a03360b3ac87a5a757cc2fdea9ccff24e105e
g10_eval.py a84756fc188ee9d7d616e81bd2d4c616136882e222bc5bc273a252eed6bd3b83
g10_run.py 768780d9b5f2339d81b90965ab481175a9988d09f52c817e37e23d3697c8dff9
kernel_combined d09812fdec752a17c0bab0933b9084c16d2d8bc727f1374020e6204e31dcfb07

Stage 2 is ordered: the coordinator itself runs the whole order once (C, H, A, B1, B2, B3, then the follow-ups
that fall due), then the summary. The runner refuses unless the plan, the six files and the kernel lock's hash
are those above. Nothing is re-run. No reading of the study exists at this commit.

## 2026-12-06 (coordinator) KP-038 closed, generation 10 closed with no pass: no arm clears the first bar (the real piece alone 0.124; with made data -0.736, -0.089 and -0.829; floor 1.549); the human's idea that 45 days are enough because more data can be made from them is closed; the search stays over as set up

The readings ran once, from 20:25:52 to 20:26:17 on 2026-12-06, started by the coordinator itself after the freeze
of 20:25 (commit 55f401e; plan sha256 7c05210cd3bb4778da52dd6652cf6a24003f4af5bf88ede9b1b361dbda819194). Six
evaluations of fourteen. Report: `generations/gen010/REPORT.md`.

The joined out-of-sample account of each arm over 855 real days of BTC (19 pieces of 45 days, each traded by the
rule the loop had picked on the piece before), Sharpe after costs of 7.5 bps per side (before costs), and the
parts of 2020, 2021 and 2022:

- A, learning on the real piece alone: 0.124 (0.477); -0.054, 0.576, 0.022.
- B1, with 20 paths of reshuffled blocks: -0.736 (-0.024); -0.075, -0.761, -1.839.
- B2, with 20 paths of a drift and volatility model: -0.089 (0.101); 0.106, -0.396, 0.390.
- B3, with 20 paths by the second assistant's method: -0.829 (-0.377); 0.377, -1.838, -2.101.
- The yardsticks: no loop -1.125 (0.110); holding BTC 0.589.

RULED:

1. No arm clears the first bar: all four fail S2 (floor 1.549) and S3 (a year at or below zero). S0 and S1 hold
   for all. No late copy and no corner was due.
2. By rule 9 the idea is CLOSED at the first bar. Nothing follows: the method is not applied to the human's
   recording, which stays unopened. "Made data helps" is said of no arm: on the same days B1, B2 and B3 read
   0.860, 0.213 and 0.953 below A.
3. What the reading says in one line: the loop's picks scored 6.273 on the 45 days they learned from and 0.363 on
   the next 45 (A); with made data 3.767 and -1.073, 1.907 and 0.081, 3.009 and -1.898. A loop that improves
   itself on 45 days learns the 45 days, and data made from them holds nothing else.
4. The gate: the plan and the six gated files those of the freeze; the kernel lock's hash the plan's; six rows
   chained from the plan's hash in the registered order, each once, every status "ok", every truncation test
   passed, the two engines equal on every row. The runner was started once. Run log sha256
   bf643cb357bc7a686c071c2d779da06b3565149d09d25fe4313f062cd434750c; last row
   0ecd793ca2fe2b63c8e7f1fb79e6387ef5a38776d7a9220aa7080de8a543bb2a.
5. No counted trial, no ledger row, M stays 6. Ninety-three ideas screened or scored, none passing.
6. The idea joins the list of RESEARCH_PLAYBOOK 8c: data made from a sample is not proposed again as a stand-in
   for days. What the reading does not show is said in the report (other markets, spacings, families, loops).

The second assistant took part as the human had asked: its method was the fourth arm, coded word for word, and
read lowest of the four. It is sent the result (`notes/gen010_result_note_to_second.md`); nothing waits on it.

The human is told the same turn, in plain words. What is his now, as before: to end the project ("stop"); to
have the old project's daily task switched off ("disable the task"); capital as an amount, an idea of his own in
one sentence, or "paid" (a price look-up only), each taken up as before. With no answer the project stays
parked. The kernel's full test suite is run at this close and its outcome recorded in one line.

## 2026-12-06 (coordinator) The kernel's full test suite at the close of generation 10: 1228 passed

Run once by an independent worker at commit 8942169, with all strategy files and studies/kp038/ in place: 1228
passed, 0 failed, 0 errors, in 32 min 49 s, from 20:31 to 21:04 (at the close of generation 9: 1228 passed in 30
min 29 s). The working tree was clean before and after the run. Nothing else ran beside it.

## 2026-12-06 (coordinator) The human's words after generation 10: "we already have the data, im thinking since btc affects alt coins, we are gonna trade alt coins it can make us rich, we need to figure it out": an idea of his own; what the record already holds of it; KP-039, generation 11, round 1, is ordered with its rules fixed before any look

His words, at about 20:35 on 2026-12-06, after the result of generation 10 had been told to him: "we already have
the data, im thinking since btc affects alt coins, we are gonna trade alt coins it can make us rich, we need to
figure it out".

Read as an idea of his own in one sentence, which is taken up as before (STATE.md, the owner's block): BTC's move
is the signal, the other coins are what is traded. "We already have the data" is right as far as DEV goes: the
store holds the hourly bars and the funding of every contract; the later years stay held back. "It can make us
rich" orders nothing and is answered as before (a rule that passed everything earns about 150 to 240 USD a year
on 1,000 USD).

What the record already holds of this idea (a search of the records by one worker, read only, about 20:36 to
20:42; nothing was run). In the wide sense, BTC's or the market's move used to trade other coins, about fifteen rules
have been run, every one of them deciding WEEKLY: the residual of a coin against BTC traded for reversal, for
continuation and at a distance of weeks (generation 2: -1.566, 0.945, 0.381); the part of a move made in BTC's
storm hours, a decoupling from BTC, a change of up- and down-beta, a delay against BTC's previous hours, BTC's
trend as the state of a momentum book, BTC's stress as the state of a reversal book (generation 3: 0.349, -0.179,
-0.493, -0.255, 1.619 and not evidence, -0.340); the catch-up of slow followers after BTC's last day (generation
4: -0.544); the catch-up of small and of new coins after BTC's and ETH's week (generation 9: -0.683, -0.603).
None came near its bar and most earned about zero before costs. NOT run, by the same search: any horizon shorter
than a week; a book that trades only after a BTC shock; ETH traded on BTC's lead in unit core.

RULED: his idea is tested where the record is empty, which is also its plainest sense: what the alt coins do in
the hours after BTC moves. One premise study on DEV, in the form of generation 9. A weekly book is not registered
again (RESEARCH_PLAYBOOK 8b).

## 2026-12-06 (coordinator, on the human's idea) KP-039 BTC's move as the signal for trading the alt coins at horizons under a week: one premise study on DEV only (generation 11, round 1) (OPEN)

- What it is: at most five rules, frozen in advance, each of which takes its direction or its trigger from BTC's
  own past hourly bars and holds positions in other coins for hours to three days; each scored on DEV after
  costs against the screen every earlier idea faced.
- Reasons against, known before any look: the alt coins move with BTC inside the hour, so at hourly bars most of
  the response is in the same bar and cannot be traded; a round trip costs 25 bps in unit top30, more with a
  hedge leg; the weekly forms of the idea failed about fifteen times; no rule here has yet earned in both tiers
  (LESSONS 363). Estimate that a rule clears the screen on DEV: about 1 in 20; that it then passes a counted
  trial: under 1 in 100.
- The rules, fixed now. The researcher's plan gives the exact formulas inside them; nothing here is changed after
  the freeze.
  1. Data: the kernel's store on DEV only (to 2022-06-30 23:00 UTC): the hourly bars, the funding and the mark
     of BTCUSDT and of the members of the kernel's top30 by its own ranking, through the kernel's loader with the
     DEV cut and the study's own cut. Nothing is fetched.
  2. Arenas. T: at each hour, the members of the kernel's top30 other than BTCUSDT (ETH among them); a hedge leg
     in BTCUSDT is allowed. E: ETHUSDT alone; a hedge leg in BTCUSDT is allowed. Costs on every change of every
     leg: 12.5 bps per side in T, 7.5 bps per side in E; funding as the kernel applies it; gross at most 1.
  3. The frame of the idea: BTC's own past hourly bars, up to the row of the decision, set the direction or the
     trigger of every position. A coin's own past bars may rank or scale the coins. Decisions at hourly closes,
     traded at the next open. A position is held from 1 to 72 hours.
  4. The list: at most five hypotheses, up to three by the researcher and up to two by the second assistant,
     filed blind to each other. Each is ONE fully specified rule with at most three parameters, each with its
     registered value. The coordinator rules on the joint list before anything is read: no hypothesis the mirror
     of another on the list; none a rule already run; a source that cannot be found strikes its hypothesis.
  5. The control of a hypothesis: the same rule with BTC's bars replaced by the traded coins' own past bars (the
     basket's in T, ETH's in E), unless the plan argues for another and the coordinator rules so. It answers
     whether BTC adds anything to what the coins' own move already says.
  6. The screen, as in generations 6 and 9, the floor scaled to the arena's days (1.5 x sqrt(912 / days)). First
     bar: S0 at least 20 changes of direction and no liquidation; S1 the average net position within 0.2 of zero;
     S2 the DEV Sharpe after costs at least the floor; S3 every calendar-year part of the arena above zero (a
     part under 120 days is joined to its neighbour; a missing part fails). Only for a hypothesis through the
     first bar: S4 at least 1.000 above its control; S5 the same positions traded 720 hours late keep less than
     half; S6 every horizon and threshold times 0.8, and times 1.2, both above zero, and the same weights at
     twice the costs above zero; S7 the coordinator's reading. At most 14 evaluations (a hypothesis, a control, a
     late copy and a corner each count one); the follow-ups go in descending order of the DEV Sharpe; a
     follow-up left due at the cap, or a row without a reading, gives no outcome.
  7. The outcome. If no hypothesis clears S0 to S6, the idea is CLOSED: BTC's move as the signal for trading the
     alt coins, at horizons under a week as at a week. If one or more clear, the best by DEV Sharpe is put to the
     human for ONE counted trial on the held-back years, its price told first (M to 7; the bar to about 1.76;
     whether it can be written as a program of its unit or needs a change of the kernel).
  8. Stage 1 holds no reading: the plan, the code, counts (the arenas' days and names; how often each rule's
     trigger fires, as counts), the engine check, tests on made-up data (a planted lag is found; noise reads
     about zero; a leak is caught; a world in which only a look-ahead wins), a check of the sources, and an
     independent reading of the code. Then the freeze; then stage 2, the readings, once, run by the coordinator.
- The second assistant ("together with gemini", his words of this afternoon, taken to hold): called for up to two
  hypotheses, blind, by file (`notes/gen011_call_for_hypotheses.md`). Nothing reaches it until the human pastes
  one line in its window; the freeze does not wait beyond the time the call names.
- NO kernel change, no counted trial (M stays 6), no ledger row, nothing fetched, nothing paid, no held-back
  value, no key, no login, no order. His word "stop" ends it at any point.

## 2026-12-06 (coordinator) KP-039, generation 11, round 1: stage 1 closed and the plan and the code frozen at 23:35 on 2026-12-06; five hypotheses, two of them the second assistant's; the sources checked; an independent reading; stage 2 (the readings) is ordered

Stage 1 (about 21:08 to 22:28 on 2026-12-06, one researcher): the plan (version 1, commit 962dde9) with three
hypotheses, the code, the counts, the engine check and the tests on made-up worlds. The second assistant's two
hypotheses, filed at 21:24 after the human pasted the line, blind to the researcher's. Stage 1b (about 22:33 to
23:12, the same researcher): the coordinator's rulings; the second assistant's two rules coded word for word;
plan version 2 (commit 7d28ef6). The independent reading (from about 23:15, one worker that had not written the
code). No score of any rule on real rows was computed, printed or saved in any of them; on real rows only counts
and the engine check ran, the check showing differences only.

- The five hypotheses, each triggered by BTC's own past hourly bars and held for hours:
  - H1 (arena T): after an hour in which BTC moves four times its usual size, the basket of top30 alt coins held
    in BTC's direction for 24 hours.
  - H2 (arena T): after the same shock, the alt coins that moved least relative to BTC held long and those that
    moved most held short, for 24 hours.
  - H3 (arena E): after the same shock, ETH against BTC in BTC's direction for 24 hours.
  - G1 (arena E, the second assistant's): after BTC moves more than 2 percent in six hours, ETH against BTC in
    that direction, on a 24-hour timer.
  - G2 (arena T, the second assistant's): after six hours of BTC's taker flow more than 0.15 one-sided, the
    basket of alt coins in that direction, on a 24-hour timer.
- The counts: arena T 791 days from 2020-05-01 (floor 1.611; parts of 245, 365 and 181 days), 10 to 29 alt
  coins in play at every hour; arena E 912 days (floor 1.500). The shock trigger of H1 to H3 fires on 161 hours
  of arena T's span; G1 holds a position three hours in four; G2's trigger fires on 78 rows of 2020 and on none
  of 2021 or 2022H1, so by its own counts it cannot clear S3; it stays as filed.
- The sources: thirteen papers, all found by a worker with a web search (bibliographic queries only); no
  hypothesis is struck; one journal named wrongly and four descriptions loose, recorded in the plan's section
  12.
- The engine check: the study's call of the kernel's engine against an independent computation: 1.1e-15 on
  131,328 rows and 16,195 rebalance events; the arena's in-play mask equal to the kernel's own.
- The tests on made-up worlds (not readings of the study): 81 of 81 pass. On a world with a planted two-hour
  delay H1 read 4.950 and its control -1.301; on twenty worlds with no effect no hypothesis cleared its floor in
  any (means after costs between -0.5 and -2.1); a misaligned copy won where the aligned rule lost; where the
  coins' own move drove the next hours, S4 failed as it must.
- The independent reading (about 23:15 to 23:28): no blocking defect; the timing of every decision, the arenas,
  the costs and the screen traced and found as the plan says; H1 to H3 coded as the plan says and G1, G2 as the
  second assistant's text says. Six should-fix items, settled by rulings without a change of a gated file: a row
  without a reading gives no outcome even beside a pass; for G1, whose control trades more often, S4 must hold
  before costs as well; the kernel's lock is verified by the commit gate at the freeze and the close; and two
  checks on real rows before the freeze that compute no score (stage 1c, about 23:30 to 23:38;
  studies/kp039/g11_precheck.py): the kernel's own in-play matrix equals the study's masks on 1,643,400 cells;
  the kernel's own runs of six fixed patterns equal the study's engine call bit for bit on 131,328 rows; and at
  every cut the truncation test will use (466 and 638, and 29 more at month ends) the rebuilt masks equal the
  full ones. Zero differences in all three.
- The coordinator's own check: the signal code read in full, and the code of G1, G2 and their controls against
  the second assistant's text line by line.

THE FREEZE, at 23:35 on 2026-12-06. generations/gen011/PLAN.md (version 2 with section 12): sha256
79e3f00ae3413a7612c0e5adb7b8068976ff25970166c9ad42c5e111b4003c9a. The gated files and the kernel, as the plan lists them:

g11_panel.py ce1c306b7c2e02e0382b6036c34de34df6defcbbd8d33a10fb4ce32e09a4c194
g11_signals.py 76d24c10a57bec6c08152c8a66929ee6e6b11fba52b21fe89a5cba34be7ecb47
g11_eval.py 7448f8d960f672d0b770c51501f7d5e6e905d1affb7e7b5cdd526487eff49e52
g11_run.py 2e25a639323fde385d51c1a59d622849d45b7df02c1343159deb206984c7a311
kernel_combined d09812fdec752a17c0bab0933b9084c16d2d8bc727f1374020e6204e31dcfb07

Stage 2 is ordered: the coordinator itself runs the whole order once (H1, H2, H3, G1, G2, then the follow-ups
that fall due), then the summary. The runner refuses unless the plan, the four files and the kernel lock's hash
are those above. Nothing is re-run. No reading of the study exists at this commit.

## 2026-12-06 (coordinator) KP-039 closed, generation 11 closed with no pass: none of the five hypotheses clears the first bar (-0.583, 1.182, 0.425, -1.726 and -0.246 against floors of 1.611 and 1.500); the human's idea that BTC's move is the signal for trading the alt coins is closed; one near miss is recorded as such; the search stays over as set up

The readings ran once, from 23:35:42 to 23:46:33 on 2026-12-06, started by the coordinator itself after the freeze
of 23:35 (commit 4aee205; plan sha256 79e3f00ae3413a7612c0e5adb7b8068976ff25970166c9ad42c5e111b4003c9a). Five
evaluations of fourteen. Report: `generations/gen011/REPORT.md`.

DEV Sharpe after costs (before costs; at twice the costs), the floor, and the parts of 2020, 2021 and 2022H1:

- H1, the alt basket in BTC's direction after a BTC shock hour: -0.583 (-0.365; -0.799), floor 1.611; -0.733,
  -0.617, -0.612.
- H2, long the alt coins that moved least relative to BTC in the shock hour and short those that moved most:
  1.182 (1.817; 0.483), floor 1.611; 0.175, 0.918, 2.191.
- H3, ETH against BTC in BTC's direction after a shock hour: 0.425 (1.139; -0.284), floor 1.500; 0.423, 0.359,
  0.554.
- G1, the second assistant's: ETH against BTC after a six-hour move of BTC beyond 2 percent: -1.726 (0.087;
  -3.484), floor 1.500; -1.256, -2.149, -1.634.
- G2, the second assistant's: the alt basket after six hours of one-sided BTC taker flow: -0.246 (-0.002;
  -0.487), floor 1.611; -0.442, 0.000, 0.000.

RULED:

1. No hypothesis clears the first bar: all five fail S2; H1, G1 and G2 fail S3 as well. S0 and S1 hold for all.
   No control, late copy or corner was due.
2. By rule 7 the idea is CLOSED: BTC's own move as the signal for trading the alt coins or ETH, at horizons under
   a week as at a week (about fifteen weekly rules before this study, five hourly ones in it). It is not proposed
   again (RESEARCH_PLAYBOOK 10).
3. What the readings say in one line each. Following BTC did not pay: the plain reading of the idea (H1) lost
   before costs in every part. The pair of ETH against BTC earned too little to carry its costs. G2 fails on its
   own threshold, which fired in 2020 only.
4. The near miss, said plainly and not acted on. H2 runs against the idea's plain sense (the coins that moved
   most relative to BTC fall back) and read 1.182 after costs, positive in each part and at twice the costs. It
   fails S2 by 0.43, so by rule 7 it is not put to the human for a counted trial, and its control was not read:
   whether BTC's shock adds anything to a plain reversal of the coins' own moves is not known. The bar is not
   moved after the reading. What the record says of such a number: the four counted trials with DEV readings of
   1.17 to 1.74 read -0.531 to 0.830 on the held-back years. Variants of H2 chosen now would be chosen on a
   reading already seen; nothing of DEV is left unseen for it. The coordinator proposes nothing.
5. The gate: the plan and the four gated files those of the freeze; the kernel lock's hash the plan's, the lock
   verified by the commit gate less than a minute before the readings; five rows chained from the plan's hash in
   the registered order, each once, every status "ok", every truncation test and hold check passed, the
   independent engine within 3.2e-15 of the kernel's on every row. The runner was started once and was not cut.
   Run log sha256 d25c7fad0bea44856d5879a8f96b351168adbd864aacd21b361a26723ff7f68a; last row
   4419e6ed9d39a8f3a32799a7a4e21bd5c0d2f06c065f2cee5081c04e5cc88092.
6. No counted trial, no ledger row, M stays 6. Ninety-eight ideas screened or scored (the five rules of this
   study counted singly, as in generation 9), none passing.

The second assistant took part as the human had asked: two of the five rules were its own, filed blind and coded
word for word; neither cleared the first bar. It is sent the result (`notes/gen011_result_note_to_second.md`);
nothing waits on it.

The human is told the same turn, in plain words, the near miss included. What is his now, as before: to end the
project ("stop"); the old project's daily task ("disable the task"); capital as an amount, an idea of his own in
one sentence, or "paid" (a price look-up only), each taken up as before. With no answer the project stays
parked. The kernel's full test suite is run at this close and its outcome recorded in one line.

## 2026-12-07 (coordinator) The kernel's full test suite at the close of generation 11: 1228 passed

Run once by an independent worker at commit 0cc0bcd, with all strategy files and studies/kp039/ in place: 1228
passed, 0 failed, 0 errors, in 32 min 16 s, from 23:51 on 2026-12-06 to 00:24 on 2026-12-07 (at the close of
generation 10: 1228 passed in 32 min 49 s). The working tree was clean before and after the run. Nothing else ran
beside it, and nothing is running.

## 2026-12-07 (coordinator) The human's question after generation 11: "any idea on how do we trade alt coins?": a question; answered that the coordinator has no idea it would expect to pass; the one lead named with its price; what one word of his would order

His words, at about 01:10 on 2026-12-07 (the clock read 01:13 when this was filed), after the close of generation
11 and its test suite: "any idea on how do we trade alt coins?".

A question, which orders nothing. Answered in plain words:

- No: the coordinator has no idea for the alt coins that it would expect to pass, and makes none up to keep the
  search busy (STATE.md, decision 17).
- What the ninety-eight ideas have shown about the alt coins, by family: following the winners earned in 2020 and
  2021 and not after; bets against a week's move lost or earned too little; the funding family belonged to one
  period; BTC's move as the signal fails at a week and at hours; the small and the new coins do not carry their
  costs; other venues' prices and trades add nothing. A round trip in unit top30 costs 25 bps, and most of what
  an alt coin does is BTC's move.
- The one lead is generation 11's near miss (H2, the reversal of the alt coins' shock-hour moves relative to
  BTC: 1.182 where 1.611 was needed; its control not read). Its only honest continuation is ONE counted trial of
  the rule exactly as registered, with no tuning: M to 7, the bar for it and for every later idea to 1.76; the
  coordinator's estimate that it passes everything is under 1 in 100, and it advises against. By rule 7 of
  KP-039 the coordinator does not put it to him as a proposal; it is named because he asked what there is.

Defined for him: "test the reversal" orders a stage of facts only (reading, nothing run): whether H2 as registered
can be written as a program of unit top30 in the kernel's language, and what the constitution and the playbook
demand before a counted submission of a rule that did not clear a premise study's first bar. He is told the
answer. The counted trial itself then needs a further word of his, because it changes M. Nothing is started
without his word. What is his otherwise, as before: "stop"; "disable the task"; capital as an amount; an idea
of his own in one sentence; "paid" (a price look-up only); with no answer the project stays parked.

## 2026-12-07 (coordinator) The human's words "we just need to invent something together with gemini": an invention round is ordered; KP-040, generation 12, round 1, with its rules fixed before any look

His words, at about 01:19 on 2026-12-07 (the clock read 01:21 at the first step after them), in answer to the
answer on the alt coins (the entry before this one): "we just need to invent something together with gemini".

Read as an order. He was told that the coordinator has no idea it would expect to pass and makes none up by its
own choice; he now asks for invention, with the second assistant, and the alt coins are the subject of the
question he had just put. That is his direction of the search, and it is his to give (STATE.md, decision 17: "no
front is invented" binds the coordinator's own choice, not his). It is carried out in the one form the project
has for it: both sides write rules without sight of each other, the joint list is frozen and read once on DEV.
The other reading, that he wants talk and no test, is told to him with this one; "stop" halts it.

## 2026-12-07 (coordinator, on the human's words) KP-040 An invention round with the second assistant for the alt coins: at most six new rules, three by each side, filed blind, frozen and read once on DEV (generation 12, round 1) (OPEN)

- What it is: new rules for trading the alt coins from the fields the store holds, written by the project's
  researcher and by the second assistant separately, then screened like every idea before.
- Reasons against, known before any look: ninety-eight ideas have been screened or scored and none passed; the
  families with any life on DEV were bound to a period (continuation in 2020 and 2021; funding) or fell short
  (generation 11's reversal of shock-hour residuals, 1.182 where 1.611 was needed). A rule invented with that
  last reading in view is invented on a reading already seen, and its DEV reading is partly foreseen. Estimate
  that a rule clears the screen: about 1 in 8; that it then passes a counted trial: under 1 in 100.
- The rules, fixed now. The researcher's plan gives the exact formulas inside them; nothing here is changed
  after the freeze.
  1. Data: the kernel's store on DEV only (to 2022-06-30 23:00 UTC): the hourly bars with their volume and
     taker-buy fields, the funding, the mark and the index of BTCUSDT and of the members of the kernel's top30,
     through the kernel's loader with the DEV cut and the study's own cut. Nothing is fetched.
  2. Arenas, as in KP-039. T: the members of the kernel's top30 other than BTCUSDT (ETH among them), a hedge leg
     in BTCUSDT allowed, 12.5 bps per side on every leg. E: ETHUSDT with a leg in BTCUSDT, 7.5 bps per side.
     Funding as the kernel applies it; gross at most 1.
  3. The frame: free within the stored fields. Decisions at hourly closes or slower, traded at the next open; a
     position held from 1 hour to 20 days; the average net position within 0.2 of zero.
  4. What an invention may NOT be, because it is closed by a rule or by a reading: (a) BTC's own move as the
     signal or the trigger (KP-039); BTC may appear only as a hedge leg or as the factor a residual is taken
     against; (b) a weekly rank book on price, volume or flow residuals in top30 (RESEARCH_PLAYBOOK 8b); (c) the
     funding family; (d) contracts in their first 90 days or ranks 61 and below; (e) other venues, made data, or
     any data outside the store; (f) one of H1, H2, H3, G1, G2 of generation 11, its mirror, or one of them with
     only its parameters changed.
  5. Admissible and marked: a rule that builds on generation 11's reading of H2 by another trigger or another
     mechanism. Such a rule is named as "built on a reading already seen"; a pass of the screen by it is weaker
     evidence, and the human is told so with the result.
  6. The list: at most six, up to three by the researcher and up to three by the second assistant, filed blind
     to each other. Each is ONE fully specified rule with at most three parameters, each with its registered
     value. A threshold is given in units of the signal's own past scale (a multiple of its trailing root mean
     square, or a trailing quantile), so that a trigger cannot fall silent for a whole year (LESSONS 154). The
     coordinator rules on the joint list before anything is read: no mirror of another on the list; none a rule
     already run; at most two of one mechanism; a source that cannot be found strikes its hypothesis.
  7. The control of an invention: the same rule with its claimed ingredient taken out, named by its author; the
     coordinator rules on it.
  8. The screen, as in KP-039, the floor scaled to the arena's days (1.5 x sqrt(912 / days)). First bar: S0 at
     least 20 changes of direction and no liquidation; S1 the average net position within 0.2 of zero; S2 the
     DEV Sharpe after costs at least the floor; S3 every calendar-year part above zero. Only for a rule through
     the first bar: S4 at least 1.000 above its control, after costs and before costs; S5 the same positions
     traded 720 hours late keep less than half; S6 every horizon and threshold times 0.8, and times 1.2, both
     above zero, and the same weights at twice the costs above zero; S7 the coordinator's reading. At most 14
     evaluations; the follow-ups go in descending order of the DEV Sharpe; a row without a reading, or a
     follow-up left due at the cap, gives no outcome.
  9. The outcome. If no rule clears S0 to S6, the round is closed and nothing follows. If one or more clear, the
     best by DEV Sharpe is put to the human for ONE counted trial on the held-back years, its price told first
     (M to 7; the bar to about 1.76), and whether it was built on a reading already seen.
  10. Stage 1 holds no reading: the plan, the code, counts, the engine check, tests on made-up data, the checks
     on real rows that compute no score (the kernel's own masks and runs against the study's; the masks rebuilt
     at every cut), a check of the sources, an independent reading of the code. Then the freeze; then stage 2,
     the readings, once, run by the coordinator.
- The second assistant: called for up to three inventions, blind, by file
  (`notes/gen012_call_for_inventions.md`). Nothing reaches it until the human pastes one line in its window; the
  freeze does not wait beyond the time the call names.
- NO kernel change, no counted trial (M stays 6), no ledger row, nothing fetched, nothing paid, no held-back
  value, no key, no login, no order. His word "stop" ends it at any point.

## 2026-12-07 (coordinator) Two more messages of the human while stage 1 of KP-040 had barely begun: his question on the best move and the best edge, answered; his steer "its like we are doing day trading, finding the most obvious setup make money out of it", taken into the invention round before either list is filed

His question, at about 01:31 on 2026-12-07: "we should have learnt a lot specially you whats the best move and
whats the best edge here, provided u everything exposed u to everything". A question, which orders nothing.
Answered in plain words, as the coordinator's own judgment:

- The best edge: none is proven. The best candidate is generation 11's near miss, a payment for taking the other
  side after forced moves; it is the kind of edge a small and slow account can hold (about sixty events a year,
  no speed needed).
- What the record makes sure of: prediction from public price history does not survive the costs; a loop that
  improves itself on a short stretch learns the stretch (6.3 against 0.4); a round trip of 25 bps is the wall;
  what had any life on DEV was a payment for bearing something (a boom, funding, a shock), not a forecast; the
  bar lets luck through almost never, at the price that a real but modest edge usually fails it too (a true
  Sharpe of about 2 passes about half the time, LESSONS 83); on 1,000 USD a rule that passed everything earns
  about 150 to 240 USD a year, and a day of tests may have cost more in the assistants' credits than that.
- The best move: let the invention round finish; then stop paying for searches on the same data; paper-trade the
  single best rule forward for about six months, with no money and a kill rule fixed in advance, and decide about
  money only after that. Defined for him: "paper it" has the coordinator design that paper test after the round
  closes (the rule frozen as registered, the kill rule, a daily job, what it reads and from where) and put the
  design to him; nothing is set up on his machine without a further word of his (STATE.md, decision 32).

His steer, at about 01:38: "its like we are doing day trading, finding the most obvious setup make money out of
it, do u get my point". Read as a direction for what is to be invented: plain setups of the kind a day trader
sees on a chart, not constructions. It agrees with the reading that had life (the near miss is "what was dumped
hardest bounces", made into a rule). RULED, with no rule of KP-040 changed and nothing read: each side's list
holds at least ONE invention that is the most obvious day-trading setup for the alt coins which the record has
not yet run, written as plainly as a day trader would say it, inside the same frame, form and screen. The call
to the second assistant is amended accordingly before it has read it (by its own log it has not been active
since 21:24 on 2026-12-06; the human had not yet pasted the line). The researcher, which by its log had stopped
after its first step at 01:25 and had written no file, is resumed with the same steer.

## 2026-12-07 (coordinator) KP-040, generation 12, round 1: stage 1 closed and the plan and the code frozen at 04:07 on 2026-12-07; six inventions, three by each side; the sources checked; an independent reading; stage 2 (the readings) is ordered

Stage 1 (about 01:25 to 02:57 on 2026-12-07, one researcher): the plan (version 1, commit bbd8931) with three
inventions, the code, the counts, the engine check, the pre-checks and the tests on made-up worlds. The second
assistant's three inventions, filed at 01:47 after the human pasted the line, blind to the researcher's. Stage 1b
(about 03:00 to 03:56, the same researcher): the coordinator's rulings; the second assistant's three coded word
for word; plan version 2 (commit 7562cc5). The independent reading (from about 03:59, one worker that had not
written the code). No score of any rule on real rows was computed, printed or saved in any of them.

- The six inventions:
  - H1 (arena T; the researcher's day-trading setup; built on a reading already seen): a coin that moves five
    times its usual size in one hour on its own, net of the other alt coins, is faded for 24 hours, hedged with
    the other alt coins.
  - H2 (arena T): when the alt coins as a group have run two of their usual 72-hour moves away from BTC, the
    group is held against BTC for 72 more hours.
  - H3 (arena T): a coin that closes beyond its one-week range on three times its usual volume is followed for 24
    hours, hedged with the other alt coins.
  - G1 (arena T; the second assistant's day-trading setup; built on a reading already seen): a coin stretched two
    standard deviations from its 48-hour mean against BTC is faded on a 24-hour timer, BTC hedging the net.
  - G2 (arena T): after an hour in which ETH moves three times its usual size against BTC, the other alt coins
    are held in that direction against BTC for 24 hours.
  - G3 (arena E): when ETH against BTC leaves the 5-to-95 percent channel of its last ten days, the pair is held
    in that direction on a 72-hour timer.
- The counts: arena T 791 days (floor 1.611), arena E 912 days (1.500). No trigger falls silent in any yearly
  part. Share of hours in a position: H1 0.73, H2 0.28, H3 0.74, G1 0.97, G2 0.27, G3 0.84.
- The sources: every paper cited exists (a worker with a web search, bibliographic queries only); no invention
  is struck; the loose citations are recorded in the plan's section 12.
- The engine check: 1.1e-15 on 131,328 rows and 16,195 rebalance events. The pre-checks on real rows that
  compute no score: zero differences (the kernel's own masks and runs against the study's; the masks rebuilt at
  2,288 and 678 cuts).
- The tests on made-up worlds (not readings of the study): 84 of 84 pass. Each rule clears the screen in a world
  where its own mechanism is planted and in none of twenty worlds where nothing is planted.
- The independent reading (about 03:59 to 04:08): no blocking defect; no weight of any book depends on a later
  row; the event books, the costs of every re-scaling, the screen and the order traced and found as the plan
  says; H1 to H3 coded as the plan says and G1 to G3 as the second assistant's text says. Four should-fix items,
  settled by rulings without a change of a gated file: G3's text reads two ways and its exact signal governs (it
  holds a position in 84 percent of the hours); H2 starts about 30 days later than its control; a fault after a
  pass gives no outcome and the coordinator rules; two controls are of another kind than their rules, which is
  weighed at S7. One further reading is fixed for a rule built on a reading already seen that clears the screen:
  the same book without the events that follow generation 11's BTC shock hours.
- The coordinator's own check: the six books read in full for the timing of every decision.

THE FREEZE, at 04:07 on 2026-12-07. generations/gen012/PLAN.md (version 2 with section 12): sha256
4b5c151dd8a7ed4ebe3e858aee7b16f0c7686c47e682639f07353efc2c31770d. The gated files and the kernel, as the plan lists them:

g12_panel.py e1b61af83e2ecd08f5544c25103c2ab77eaa995415777cb1dd6736c79e9c8cde
g12_signals.py b460df5e4545c8e20a48c5789630c517270991c3d520a0bb8ddd9d602ab0165f
g12_eval.py d92b7786489ccecf9f0c37f6d1fd39bf49599c83efe7ff3d841658f8babec9e7
g12_run.py 0142dd714404d63e5617f3365c4311fed62e4c0edbee519321113bbdcc5e1840
kernel_combined d09812fdec752a17c0bab0933b9084c16d2d8bc727f1374020e6204e31dcfb07

Stage 2 is ordered: the coordinator itself runs the whole order once (H1, H2, H3, G1, G2, G3, then the follow-ups
that fall due), then the summary. The runner refuses unless the plan, the four files and the kernel are those
above. Nothing is re-run. No reading of the study exists at this commit.

## 2026-12-07 (coordinator) KP-040 closed, generation 12 closed with no pass: none of the six inventions clears the first bar (-0.394, 0.967, 0.616, -5.208, -1.843 and 0.980 against floors of 1.611 and 1.500); the invention round is closed; both "most obvious day-trading setups" failed; the search stays over as set up

The readings ran once, from 04:08:22 to 04:28:41 on 2026-12-07, started by the coordinator itself after the freeze
of 04:07 (commit ed7b751; plan sha256 4b5c151dd8a7ed4ebe3e858aee7b16f0c7686c47e682639f07353efc2c31770d). Six
evaluations of fourteen. Report: `generations/gen012/REPORT.md`.

DEV Sharpe after costs (before costs; at twice the costs), the floor, and the parts of 2020, 2021 and 2022H1:

- H1, the researcher's day-trading setup (a coin's own hourly shock, net of the other alt coins, faded for a
  day; built on a reading already seen): -0.394 (0.535; -1.363), floor 1.611; -2.633, 0.198, -0.872.
- H2 (the alt coins as a group against BTC, a 72-hour move held 72 hours more): 0.967 (1.364; 0.566), floor
  1.611; 1.537, 0.672, 0.787.
- H3 (a break of the one-week range on heavy volume, followed for a day): 0.616 (1.924; -0.696), floor 1.611;
  -0.342, 0.635, 1.310.
- G1, the second assistant's day-trading setup (a coin stretched from its two-day mean against BTC, faded; built
  on a reading already seen): -5.208 (-2.148; -8.258), floor 1.611; -6.556, -4.264, -5.629.
- G2, the second assistant's (ETH's move against BTC as the signal for the other alt coins): -1.843 (-0.649;
  -2.956), floor 1.611; -3.173, -0.851, -2.492.
- G3, the second assistant's (a ten-day channel breakout of ETH against BTC): 0.980 (1.286; 0.677), floor 1.500;
  1.175, 1.435, -0.904.

RULED:

1. No invention clears the first bar: all six fail S2; all but H2 fail S3 as well. S0 and S1 hold for all. No
   control, late copy or corner was due; the further reading of section 12, ruling 16, did not fall due.
2. By rule 9 the round is CLOSED and nothing follows. These six rules are not proposed again (RESEARCH_PLAYBOOK
   10).
3. What the readings say. The fades failed: a coin's own shock is worth 0.535 before costs and less than
   nothing after them, and a coin stretched against BTC went on stretching (-2.148 before costs). Generation
   11's near miss is weakened by this: its nearest relatives do not read like it. What read above zero follows
   a move (H2 0.967, G3 0.980, H3 1.924 before costs and 0.616 after), which is the family the record already
   knows from 2020 and 2021 and from four counted trials (-0.531 to 0.830 on the held-back years). A lead from
   ETH to the other alt coins is not there at the hour.
4. The human's steer was carried out: each side's "most obvious day-trading setup" was on the list (H1, G1) and
   both failed. He is told so plainly.
5. The gate: the plan and the four gated files those of the freeze; the kernel lock's hash the plan's; six rows
   chained from the plan's hash in the registered order, each once, every status "ok", every truncation test and
   hold check passed, the independent engine within 3.2e-15 of the kernel's on every row. The runner was started
   once and was not cut. Run log sha256 2796a4a1e7a4a933473f512db87ac8afa50e6f559e2c2bfa6604d32df228ec1e; last
   row 929b872d7df3eac49abe6cb5e64f124e4b304012d2584805dc24bc8b9a30f9a6.
6. No counted trial, no ledger row, M stays 6. One hundred and four ideas screened or scored, none passing.

The second assistant took part as the human had asked: three of the six rules were its own, filed blind and coded
word for word; none cleared the first bar. It is sent the result (`notes/gen012_result_note_to_second.md`);
nothing waits on it.

The human is told the same turn, in plain words, including that the reading of this round counts against the
candidate the coordinator had named to him the night before. What is his now, as before: to end the project
("stop"); the old project's daily task ("disable the task"); a paper test forward ("paper it", decision 32, now
with a weaker candidate, said to him); capital as an amount, an idea of his own in one sentence, or "paid" (a
price look-up only). With no answer the project stays parked. The kernel's full test suite is run at this close
and its outcome recorded in one line.

## 2026-12-07 (coordinator) The kernel's full test suite at the close of generation 12: 1228 passed

Run once by an independent worker at commit cb5dd1e, with all strategy files and studies/kp040/ in place: 1228
passed, 0 failed, 0 errors, in 30 min 17 s, from 04:32 to 05:03 on 2026-12-07 (at the close of generation 11: 1228
passed in 32 min 16 s). The working tree was clean before and after the run. Nothing else ran beside it, and
nothing is running.

## 2026-12-07 (coordinator) The human's question "base on everything we did, what do we lack": answered; nothing ordered, nothing started

His question, at about 09:24 on 2026-12-07: "base on everything we did, what do we lack". A question, which
orders nothing. Before answering, the coordinator read the record's own rulings again (the owner's block of
STATE.md; LESSONS 66 to 68 on other data; the answer of 2026-12-06 on maker execution and on a new engine).
Answered in plain words, as the coordinator's own judgment; no new study and no new reply word:

- In one sentence: an advantage over the other side of the trade, and enough history to prove a small one. Not
  ideas (104), not tools (the suite passes, the gates held), not checking (a second assistant, independent
  readings), not effort.
- 1. Something the other side does not have. Every idea read the same free hourly history; most were weak before
  costs (the review of 2026-12-06); nothing held is earlier, cheaper or faster than the counterparty.
- 2. A scoreboard a self-improving loop can trust. A loop improves only when a higher score means a better
  rule; the market gives one history of about seven years, each look uses some of it, and made data adds none
  (generation 10: 6.273 on the learned piece against 0.363 on the next). With that much history a modest true
  Sharpe cannot be told from luck (LESSONS 83); only a large one can.
- 3. Cheap trading. 25 bps for a round trip in top30. Generation 11's H2 and generation 12's H3 read 1.817 and
  1.924 before costs against a floor of 1.611, and 1.182 and 0.616 after. Maker execution cannot be tested
  with data that can be had. Cheaper trading alone would not have been enough: the four counted trials with a
  positive DEV reading lost 0.91 to 1.75 on VAL.
- 4. Data beyond hourly prices. Order book depth, liquidations, open interest and positioning: the free
  history is too short or rewritten (LESSONS 66); his own recording is 45 days of one coin (KP-037).
- 5. A forward record. No rule has been followed forward, even on paper.
- 6. Stake. About 150 to 240 USD a year on 1,000 USD for a rule that passed everything.
- What fills which gap, each on his word only, all defined before: "paper it" (5; decision 32; the coordinator
  does not expect the rules on file to hold); "new engine" (4 and part of 2; a design document only; one to
  two years of recording before it can say yes); "paid" (4; a price look-up only); capital as an amount (6).
  Gaps 1 and 3 are not closed by more testing on the same data. The advice stands: stop, or leave the project
  parked. With no answer nothing is started.

## 2026-12-07 (coordinator) The human's words "whats the best move continue together with gemini": answered to him; a joint round with the second assistant opened, each answer blind; nothing built, run or set up

His words, at about 13:29 on 2026-12-07: "whats the best move continue together with gemini". They can be read
two ways: (a) a question and a wish: name the best move, and work it out together with the second assistant;
(b) an order to go on testing new rules together with the second assistant. READ AS (a), the likelier: nothing
is on offer that "continue" could order (STATE.md, the owner's block), and the coordinator has no rule it would
expect to pass. He is told both readings; under (b) an idea of his own in one sentence still gets one test.

The coordinator's own answer was given to him in the conversation, with its limits and its odds. It is kept
out of the records until the second assistant has written its own, so that neither answer is written from the
other: it was written and sealed before the call was filed (SHA-256
0934c7f30d93209b5c2480900fdfebdce2740db25e4d88eaa2f81945d13c5c53) and is filed unchanged afterwards as
`notes/best_move_claude_1.md`.

One sentence of the answer of 09:24 is corrected, to him and in the call: "maker execution cannot be tested
with data that can be had" holds for making a market, where the place in the queue decides; for entering a slow
rule's trades with a resting order a cautious bound can be read from one-minute bars (an order counts as filled
only if a later bar trades through its price). No reading of that kind has been made and none is ordered.

Opened, as the cheap step that can be undone: a joint round in the form of debate 01, without assigned sides.
The call is `notes/best_move_call_2026-12-07.md`; the second assistant answers in `notes/best_move_gemini_1.md`
when the human pastes one line in its window; then the coordinator's sealed answer is filed, the coordinator
answers the second assistant's, and the human gets ONE proposal (two if the two differ), each with its price,
its odds and its first step (`notes/best_move_proposal.md`).

- Nothing is built, run, fetched or set up on his machine by this round; no money; no data is read; M stays 6.
- His words from here: the pasted line starts the round; "paper it" has the coordinator write the design of the
  forward test without waiting for the second assistant (decision 32); "stop" ends the project; with no answer
  nothing happens. STATE.md, decision 33.

## 2026-12-07 (coordinator) The joint round on the best move: both answers filed, each written blind; they agree on the move and on the odds; ONE proposal put to the human; nothing built, run or set up

The human pasted the line at 13:37; the second assistant's answer (`notes/best_move_gemini_1.md`) was finished
at 13:40; he wrote "gemini answered" at about 15:35. The coordinator's opening, sealed at 13:34 before the call
was filed, is filed unchanged as `notes/best_move_claude_1.md` (SHA-256
0934c7f30d93209b5c2480900fdfebdce2740db25e4d88eaa2f81945d13c5c53, the value in the call; one slip in it, left
as sealed: it says "written at about 13:40").

- The second assistant's turn, by its own log: eleven reads, all of files the call names, its one file written
  and corrected, no command, nothing outside the repository, nothing under `_build/`. Neither answer was
  written from the other. Its citations were looked up where the proposal rests on them and hold.
- Both, each alone: no further rule on the hourly history; if he goes on, a recorder on a machine of his with
  no money (decision 16's tool, extended), nothing tested for a long time, a yes about two years away; resting
  orders worth measuring as a bound only; odds 1 to 3 in 100; counted in money alone, stop.
- The second assistant's own: a seventh gap (the terms of the data and of the venue, and the law where he
  lives: decisions 15 and 22), TAKEN and put in front of everything; a split of the recorded days into a first
  year to read and a second year kept shut, TAKEN; no assistant study during the collection, TAKEN (the
  coordinator's monthly entries are dropped); a look-up of the price of a bought history, TAKEN into the first
  step (buying stays his decision).
- The coordinator's own, kept: the three highest readings on file carried forward on paper from the first day,
  in two columns (taker; a resting-order bound), with forward marks fixed in advance; the question of which
  machine (on once a day, or always on) put before the design.
- One number of the second assistant's held to be too low (the coordinator's ESTIMATE, to be computed in the
  design): its mark of 2.40 for a counted trial on 425 days; the same test asks about 2.8 to 2.9 there.
- Not proposed: a reading of the resting-order bound on the research years for generation 11's H2 and
  generation 12's H2 (the second assistant's second best). Those rules were picked for their readings on those
  years; the reading has one honest use, as a NO, and is his to order at the price of one study.

THE PROPOSAL (`notes/best_move_proposal.md`; the coordinator's reply to the second assistant:
`notes/best_move_claude_2.md`): a new engine in two steps. Step 1, reading and design only: the venue's terms
first (a no ends the move), what must run (the venue's own daily files and a machine on once a day, or an
always-on machine), the price of a bought history looked up, then the design with every mark fixed before the
first row is stored. Step 2, on a further word: the build and a daily task on his machine. OPEN as his choice
(STATE.md, decision 33): "new engine" or "continue" orders step 1 only; "paper it" now means the same; "disable
the task" as before; "stop" ends the project; with no answer nothing is started. The second assistant has not
read the merged text; a second pasted line lets it answer in `notes/best_move_gemini_2.md`.

## 2026-12-07 (coordinator) The joint round on the best move: the second assistant agrees with the merged proposal; the round is closed; the choice is the human's

The human pasted the second line at 16:01; the second assistant's answer (`notes/best_move_gemini_2.md`) was
finished at 16:02; he wrote "gemini responded" at about 16:03. Its turn, by its own log: three reads (the three
files the line names), its one file written, no command, nothing else opened.

- It agrees with the merged proposal as written (`notes/best_move_proposal.md`): step 1 (the terms, which
  machine, the price of a bought history looked up, the design; no money, nothing set up), step 2 only on a
  further word, the three leftovers of his old project, and the plain advice to stop at 1,000 USD.
- It takes the three paper columns from the first day, provided their forward marks stay apart from the screen
  on the recorded data. It accepts the coordinator's correction of its mark for a counted trial on 425 days
  (about 2.8 to 2.9 where it had written 2.40; to be computed in the design). It drops the reading of the
  resting-order bound on the research years, except as a NO on his order.
- Nothing in the proposal changes. The round is closed with both assistants of one mind. Nothing was built,
  run, fetched or set up; no money; no data read; M stays 6.

OPEN as his choice, unchanged (STATE.md, decision 33): "new engine" or "continue" orders step 1 only; "paper it"
means the same; "disable the task"; "stop" ends the project; with no answer nothing is started.

## 2026-12-07 (coordinator) KP-041 The new engine, step 1: ordered by the human ("continue together"); a stage of facts and then a design on paper; nothing is built, set up or paid

His words, at about 16:14 on 2026-12-07: "continue together". "continue" was defined to him at 15:41 and again
at 16:04 as the order for STEP 1 ONLY of the joint proposal (`notes/best_move_proposal.md`; STATE.md, decision
33); "together" is read as: with the second assistant. ORDERED: step 1. Not ordered: step 2 (the build and a
daily task on his machine), anything paid, any account, any real money.

THE RULES, fixed before any look:

1. Stage A, the facts (one worker; reading only; its files only under `studies/kp041/`):
   - A1 PERMISSION. The venue's own terms, quoted with place and date read, on: the use of its public market
     data (the archive; the live public interface) for one's own research and for trading one's own account;
     the automated collection and storing of that data; the places and classes of places it does not serve.
     The worker is not told where the owner lives and judges nothing about the law.
   - A2 WHAT MUST RUN. From the venue's own listings and documentation: which kinds of files of its USD-M
     perpetuals it publishes day by day (trades, one-minute bars, order book depth, open interest and
     positioning, liquidations, funding), since when, with what delay, with what columns, at what size for the
     coins of top30, with or without checksums; what its public interface serves after the fact and how far
     back; what exists only as it happens.
   - A3 THE PRICE OF A BOUGHT HISTORY. From vendors' public price pages only: what a history of order book
     depth or liquidations of these perpetuals costs for at least three years and twenty coins, and whether its
     licence allows trading one's own account on it.
   - Limits: public pages of hosts named in the brief, from this machine, under a generic client name, with no
     detail of the owner; no account, sign-up, contact form or payment; no block or certificate failure is
     passed and no other route is used (a page that is blocked or refuses a generic client is reported as
     such); listings, sizes and documentation only: no row of market data dated after 2022-06-30 23:00 UTC is
     fetched or opened; nothing is installed; no git writes.
2. The closing rules of stage A:
   - C1: if the venue's terms, as read, do not allow the storing of its public data for personal research, the
     move ends here (CLOSED BY TERMS). What they say on trading one's own account on such data is reported to
     the human in the venue's own words, as the price of the whole road; that question stays his (decision 15).
     An unclear clause is reported as unclear and is not read in the project's favour.
   - C2: the design is written for what a machine that is on once a day can keep. What needs a machine that
     never sleeps is an optional part, his to decide.
   - C3: a bought history is reported as an alternative road only if it costs under 100 USD once, covers at
     least three years and twenty of the coins, and its licence allows trading one's own account on it. Buying
     stays his decision in every case.
3. The coordinator's gate after stage A: the worker's quotes read against the pages for the clauses the outcome
   rests on; the outcome told to the human in the same turn.
4. Stage B, the design on paper (only if C1 does not close the move): what is saved and how each file is
   stamped; the intact-day rule; the split of the recorded days into a first year that may be read and a second
   year kept shut; the marks for no and yes, computed with the kernel's own function; the resting-order bound;
   the three rules carried on paper, as registered, with their forward marks; what the daily job does and who
   looks at it; what ends the project early; what step 2 would build. The second assistant writes the marks it
   would fix in advance, blind to the design (`notes/kp041_call_for_marks.md`, its answer
   `notes/kp041_marks_gemini.md`); an independent worker reads the design against the facts and the record; the
   coordinator rules; the design is put to the human. No rule is screened, no reading of any rule is made, M
   stays 6.
5. Nothing is built, scheduled or set up on his machine in step 1, and nothing is paid. His word "stop" halts
   it at any point.

## 2026-12-07 (coordinator) KP-041, stage A closed: the facts are in; rule C1 does not close the move; the venue's terms exclude live trading on the archive's data and on what is derived from it; no bought history meets C3; stage B is held for the human's word

Stage A ran from about 16:20 to 16:47 on 2026-12-07 (one worker, reading only; `studies/kp041/README.md`,
`facts.json`, four small programs; the worker's 257 requests of a plain client and eleven page loads of the
local browser; no account, form, key or payment; no data file opened). The second assistant's marks were filed
meanwhile (`notes/kp041_marks_gemini.md`, 16:28, after the human pasted the line at 16:24; its turn, by its own
log: the call, KERNEL_PROPOSALS.md, CONSTITUTION.md, tools/record_metrics.py and the plans of generations 11
and 12 read, its one file written, no command; blind to the facts).

THE COORDINATOR'S GATE. The archive's terms were read again in full by the coordinator from the public page
(one request; 9,807 bytes; sha256 99c4921d...; "BINANCE VISION DATASET TERMS", Version 1.0, "Last Updated:
August 26, 2026"): every clause the worker quotes reads as quoted (1.4, 2.1, 2.4, 3.2, 4.1, 4.2, 4.5, 5.3, 7.1,
7.2). Clauses 25.5, 27 and 33.7 of the Terms of Use ("Effective Date: 21 May 2026", 71 pages) were read again
in the local browser (two page loads) and read as quoted. The list of prohibited countries and the prohibited
use policy were read by the worker only. The worker's files hold no address of a regional page and no detail
of the owner.

THE FACTS, in the venue's words:
- Keeping the archive's data for personal research: ALLOWED. 4.1: "Permitted non-commercial uses are limited to
  academic research, non-monetized open educational projects, algorithmic historical backtesting for purely
  personal non-production research, and non-commercial open-source data science evaluations."
- Trading one's own account on it: EXCLUDED on the plain words. 4.2: "You shall not use the Datasets for live
  proprietary trading execution, automated commercial order generation, or signal distribution to third
  parties for direct or indirect compensation." 2.4: "Use of any data derived from, calculated with, or
  extracted from the Datasets (including charts, models, and derivative analytical indicators) is strictly
  governed by these Vision Dataset Terms." 3.4: "any commercial utilization requires a separate, written
  enterprise data license agreement executed with Binance." "Proprietary" is not defined; the clause is not
  read in the project's favour. It bears on every rule this project can draw from the archive, the kernel's
  own data included (decision 15 named the clause on 2026-11-28; clause 2.4 was not then on record).
- Data taken from the live public interface: UNCLEAR, for storing and for trading. No clause found permits or
  forbids it; the Terms of Use name "application programme interfaces" among the technology "for trading,
  analysing trades and markets, constructing automated trading systems" (33.7), license the venue's property
  "for non-commercial personal or internal business use" (27), and its policy bars automated copying "except
  as expressly permitted".
- What the archive publishes for USD-M perpetuals: day by day and one day late, each file with a checksum:
  trades, aggTrades, one-minute bars (price, mark, index, premium), order book depth (from 2023-01-01), open
  interest and positioning at 5 minutes; funding by the month; best bid and offer stopped on 2024-03-30; no
  liquidation files. Old files are re-stamped in bulk (open interest: 703 files of 2024-03 to 2026-02 between
  2026-11-16 and 2026-12-07). A machine that is on once a day can keep all of it, about 5.5 GB a month for
  30 coins without the raw trades (the worker's estimate). Liquidations and the full book exist only as they
  happen.
- A bought history: no vendor meets C3. One vendor's licence allows trading ("This includes trading,
  investment, research and risk management"); its perpetuals plans start at 350 USD a month and it sells no
  one-off purchase. The others fail on licence, price or coverage, or could not be assessed (the table in the
  README).
- Places: the venue's list of prohibited countries (as the worker read it, "Updated: 5 January 2026") and its
  clause against passing a restriction by "any virtual private network" (25.5). The venue's site showed a
  notice for the region it took this connection to be in; it was read by the coordinator and is told to the
  human in the conversation only. The law where he lives stays his question; no advice is given.

RULED:
1. C1: NOT CLOSED. Keeping the archive's data for personal research is allowed by the venue's own words.
2. The interface is UNCLEAR and is not used: a design, if one is written, takes the archive only (which is also
   what C2 asks: a machine that is on once a day). Part A2.2 (what the interface serves after the fact) was not
   read, because its documentation refuses a plain client and the worker took the stricter reading of its
   brief; it is not needed for a design on the archive and stays unread.
3. C3: NO ROAD. Nothing is bought and nothing is proposed for buying.
4. STAGE B IS HELD. The joint proposal told the human: "Permission first ... If it cannot be met, we say so
   and stop there." Permission to keep and study is met; permission to trade for real on the archive's data is
   not, as the terms read. So the engine as proposed can end in knowledge and a paper record, and not in money,
   unless the venue grants a licence (only he can ask), or the signals are built on data whose licence allows
   trading (350 USD a month today), or he settles the unclear road with the venue himself. The design costs
   hours of his usage; whether it is still wanted under that limit is his to say. The coordinator's advice:
   stop.
5. The second assistant's marks are filed as they stand and are ruled on only if stage B is ordered. Noted for
   then: they place the engine's logs under `ledger/` and name a "kernel v2" (both would be kernel changes; an
   engine's own folder is to be used); the maker fee is REMEMBERED.

DEVIATIONS, with no effect on any result:
- The worker's screen showed, during a text search of a vendor's home page fetched as a price page, a few
  sample quote rows of a futures contract dated 2024-04-01, inside the held-back years. They were not used,
  are written nowhere, and the raw copy was deleted. No rule was being read; no researcher program saw them.
- The coordinator, clearing the local browser's scratch files out of `.playwright-mcp/`, moved the folder's
  two tracked files of 2026-11-19 with them and put them back at once; the tree was unchanged.

HIS WORDS FROM HERE (STATE.md, decision 34): "stop" ends the project; "design it" orders stage B as a study and
paper engine on the archive only, with the limit above written on its first page; with no answer nothing is
started and nothing runs. No rule was screened; M stays 6.

## 2026-12-23 (coordinator, on the human's words) KP-042 The published-evidence round with the second assistant: at most six rules that a study has already published, three by each side, taken as printed, filed blind, frozen and read once on DEV (generation 13, round 1) (OPEN)

His words, at about 01:30 on 2026-12-23: "i think we dont need data we just need studies or something that is
proven or what and test or something on the internet, continue with gemini". They can be read two ways: (a) stop
gathering data; find rules that studies have already backed, on the internet, and test them, together with the
second assistant; (b) trade on what studies say without a test of our own. READ AS (a), because he writes "and
test". He is told both readings, and that nothing is traded under either.

He did not write "design it": stage B of KP-041 (the design of the new engine) stays held and nothing of it is
started.

- What it is: a change of where ideas come from. Until now the ideas were written here, some with a study behind
  them, many without. In this round every rule must already stand in a study, with its numbers.
- Reasons against, known before any look: one hundred and four ideas have been screened or scored and none
  passed, and many of their signs came from published work; published effects weaken once they are published; a
  study whose sample covers 2020 to mid-2022 has already seen the years this project reads first, so a pass of
  the first screen by such a rule is partly foreseen. Estimate that a rule clears the screen: about 1 in 5; that
  it then passes a counted trial: about 2 in 100.
- What the coordinator has done before writing these rules: a search of the literature on public pages (no
  market data). What it found and what it files stay out of the records until the second assistant's list is
  filed. DECLARED: one result of that search quoted a preprint's own claims for dates after 2022-06-30, inside
  the years held back here. The claims are not used; the plan names the preprint and what was seen.
- The rules, fixed now. The plan gives the exact formulas inside them; nothing here is changed after the freeze.
  1. Data: as in KP-040 rule 1 (the kernel's store on DEV only, to 2022-06-30 23:00 UTC, through the kernel's
     loader and the study's own cut). Nothing is fetched for the test. The search for studies reads public pages
     only (search engines, publishers, preprint servers, university repositories), under a generic client, with
     nothing about the owner; no block or refusal is passed, no account, nothing paid.
  2. Arenas, as in KP-040, with one addition. T: the members of the kernel's top30, 12.5 bps per side; BTCUSDT
     may be a hedge leg or, where the study trades all coins, one of the coins. E: ETHUSDT with a leg in BTCUSDT,
     7.5 bps per side. Funding as the kernel applies it; gross at most 1.
  3. What counts as published evidence:
     (a) a journal article, working paper or preprint that the filer has opened; the filer says what was read
         (FULL TEXT or ABSTRACT ONLY) and gives the address. Memory alone is not enough.
     (b) the study's sample ends on or before 2022-06-30, so that the rule was not picked by its results in the
         years held back here.
     (c) the rule is printed exactly enough to be coded; every number the filer had to choose is listed with its
         reason, and none is chosen from a return of the store's data.
     (d) the study reports a result after costs, or the filer shows from the study's own figures that the effect
         per trade is at least twice our cost of a round trip.
     (e) the study's own authors do not reject the rule at our speed or in large coins, and the filer has looked
         for a look-ahead fault in the study's own test and says what was found.
  4. Not admissible, because it is closed by a rule or by a reading: a rule already run here, its mirror, or one
     of them with only its parameters changed; a timing rule on BTC and ETH alone; BTC's own move as the signal
     for the other coins; the funding family; contracts in their first 90 days or ranks 61 and below; other
     venues, made data, or any data outside the store; a book that replaces all its names daily or faster. A
     weekly rank book on price or volume stays closed (RESEARCH_PLAYBOOK 8b) with ONE exception, for which his
     words are the new fact: a published rule that combines several signals by a printed method of weighting or
     learning that has never been run here; at most one such rule from each side.
  5. As printed: the study's windows, thresholds and holding periods are used as they stand; no grid, no tuning.
     What is adapted to the store is said (daily bars at 00:00 UTC; the members of top30 for "the liquid coins").
  6. The list: at most six, up to three by each side, blind to each other; at most two of one mechanism; the
     same rule filed by both sides is one entry. The coordinator rules on the joint list, and on what each study
     really shows, before anything is read.
  7. The control: the same rule with its claimed ingredient taken out, named by its filer. For a rule that is
     long or short the market as a whole: the same holdings, always long.
  8. The screen: as in KP-040 rule 8, UNCHANGED (S0 to S7, at most 14 evaluations, the floor of S2 scaled to the
     days a rule can trade). A rule that learns from past weeks is scored only on the days after its first full
     learning window.
  9. The outcome: as in KP-040 rule 9. If no rule clears S0 to S6, the round is closed and nothing follows. If one
     or more clear, the best by DEV Sharpe is put to the human for ONE counted trial on the held-back years, its
     price told first (M to 7; the bar to about 1.76), with two plain words beside it: whether the study's own
     sample covers the years of the first screen (then the pass is partly foreseen); and that the archive's terms
     exclude live trading on its data and on models derived from it (decision 34). A rule taken from a study is
     not itself derived from the archive, its test here is; whether that is enough is UNCLEAR and is not read in
     the project's favour.
  10. Stage 1 holds no reading: as KP-040 rule 10, with the check of the sources done by opening them.
- The second assistant: called for up to three published rules, blind, by file
  (`notes/gen013_call_for_published_rules.md`, its answer `notes/gen013_published_gemini.md`). It may search the
  literature for this turn, inside the limits the call names. Nothing reaches it until the human pastes one line
  in its window; the freeze does not wait beyond the time the call names.
- NO kernel change, no counted trial (M stays 6), no ledger row, no market data fetched, nothing paid, no
  held-back value, no key, no login, no order. His word "stop" ends it at any point.

## 2026-12-23 (coordinator) KP-042, generation 13, round 1: stage 1 closed and the plan and the code frozen at 10:12 on 2026-12-23; four published rules, two by each side; the sources opened; an independent reading; stage 2 (the readings) is ordered

Stage 1 (01:57 to 06:32 on 2026-12-23, one builder; cut by a network drop from 03:42 to 05:15): the plan (version
1, commit afe67f9) with this side's two rules, the code, the counts, the checks. The second assistant's list, filed
at 07:22, blind (commit 0158f98). Stage 1b (from 07:35, the same builder): its two rules coded word for word; plan
version 2 (commit d86e521). No score of any rule on real rows was computed, printed or saved in any of them.

- The joint list, in its registered order:
  - P1 (arena T, all thirty coins): the learned trend factor of Fieberg, Liedtke, Poddig, Walker and Zaremba (2025,
    Journal of Financial and Quantitative Analysis; sample April 2015 to May 2022): 28 printed indicators, a
    learning window of 26 weeks, the best fifth against the worst fifth for a week.
  - P2 (arena T): the time-series momentum of Moskowitz, Ooi and Pedersen (2012, Journal of Financial Economics;
    sample 1965 to 2009): each coin long or short by its own past month, sized by its volatility, for a month.
  - G1 (arena T, BTC apart): pairs trading by distance on hourly bars (Fil and Kristoufek 2020, IEEE Access; sample
    2018-01 to 2019-09): the 20 closest pairs of the last 20 days, traded for 10 days when they drift 2 of their
    own standard deviations apart, until they meet.
  - G2 (arena T): the 2-day average crossing the 25-day average, held 5 days, on each coin (Hudson and Urquhart 2021,
    Annals of Operations Research; sample to June 2018).
- The days: P1 is scored from 2020-11-02, after its first full learning window (606 days, floor 1.840); the others
  over the arena's 791 days (floor 1.611).
- The sources were opened (rulings 2 to 5 of section 12; the full text of G1's study by the second assistant only).
  Three published rules were looked at by this side and dropped, three by the second assistant.
- A mistake of the coordinator's, told to the human: it had dropped pairs trading on the abstract alone and told
  him that only a 5-minute version earned; the second assistant read the full text, where the hourly version earned
  3.10% a month after costs (t 1.5).
- The independent reading (one worker that had not written the code, in two parts): no error in the code; its own
  versions of all four rules hold the same positions on real rows. Its two blocking points were settled by rulings
  before anybody looked: one coin that lost nearly all its value in May 2022 can decide a reading by itself (a rule
  that clears the screen is read once more without it, ruling 9); G1 trades at the moment of its signal's close,
  one hour earlier than its study (read once more an hour later, ruling 6).
- The price of a pass, said in advance: a counted trial would need a change of the kernel first (ruling 13).

FROZEN: generations/gen013/PLAN.md, sha256 0a9a310cce0846562f97203d1dfc699c261deceb2fb154151b58f4deddd8e0a7,
with the hashes of the four gated files and of the kernel's lock in its section 12. ORDERED: stage 2, the readings,
once, by the coordinator: P1, P2, G1, G2, then the follow-ups that fall due (at most 14 evaluations). M stays 6.
Estimate before the reading, unchanged: about 1 in 5 that a rule clears the screen.

## 2026-12-23 (coordinator) KP-042, generation 13, round 1: CLOSED with no pass: none of the four published rules clears the first bar; the round is closed; the search stays over as set up

Stage 2 ran once, from 10:12:55 to 10:40:15 on 2026-12-23, started by the coordinator after the freeze of 10:12
(commit 7c00840); 4 evaluations of 14. DEV Sharpe after costs (before costs), against the floor:

- P1, the learned trend factor (Fieberg and others 2025): 0.500 (0.860), 1.840; the parts 1.019 to the end of 2021
  and -0.771 in 2022H1. Fails S2 and S3. No slope above zero at 8 of 87 decisions: told as the learned factor.
- P2, time-series momentum of each coin (Moskowitz, Ooi and Pedersen 2012): 0.850 (0.879), 1.611; the parts 0.256,
  1.021 and 1.289. Fails S2.
- G1, hourly pairs trading by distance (Fil and Kristoufek 2020): 0.558 (1.363), 1.611; -1.484, 1.396, 0.102. Fails
  S2 and S3.
- G2, the 2-day over 25-day crossover held 5 days (Hudson and Urquhart 2021): 0.200 (0.445), 1.611; -0.284, 0.313,
  0.602. Fails S2 and S3.

No control, late copy, corner or further reading fell due. OUTCOME BY RULE 9: the round is closed and nothing
follows. No counted trial; M stays 6; one hundred and eight ideas, none passing. The gate held: the frozen plan and
files, the chained log (its last row 16735857115ac4d3dff5c58b5e44267cf99db724c6f0d0329f1618922c7dca7f), every check
passed, the runner started once.

What it adds: published rules read better than this project's own on DEV (all four above zero after costs) and fall
short by half or more; the three found in coins kept a sixth to under a half of their printed size; the oldest one,
found in other markets, kept its size, which is about half of the floor. P2 is the best of four and not a near miss:
the best of four rules without any edge reads as high about one time in three (LESSONS 169 to 172).

HIS WORDS FROM HERE (STATE.md, decision 35). "paper it" orders the DESIGN of a paper test, no money, of P2 alone: one
decision a month on the thirty coins; what it would read and from where, its marks and what ends it, on one page, put
to him; nothing is set up without a further word; said with it: at its present size it could not be told from luck
in less than five to six years. "design it" still orders the design of the recording engine (decision 34). "stop" ends
the project (the coordinator's advice, unchanged). An idea of his own in one sentence gets one test. With no answer
nothing is started and nothing runs.

## 2026-12-23 (coordinator) The kernel's full test suite at the close of generation 13: 1228 passed

Run once by the coordinator at commit 9aa625a, with all strategy files and studies/kp042/ in place, in three parts
side by side that hold every one of the 33 test files once: 549, 428 and 251 passed, 1228 in all, 0 failed, from 10:43
to 11:34 on 2026-12-23. The working tree was clean before and after. The split saved no time: 50 minutes, against 30
min 17 s for one process at the close of generation 12; only 2.5 GB of memory were free and the parts slowed each
other (LESSONS 176). Nothing is running.

## 2026-12-23 (coordinator, on the human's word) KP-043 A paper test, forward and without money, of one published rule (P2 of generation 13): the design, one page, put to him (OPEN)

His word, at about 12:00 on 2026-12-23: "continue". It can be read two ways: (a) go on with the one next step the
coordinator had just named for him ("If you want to keep going, following that one trend rule on paper is the only next
step I'd pick"), which "paper it" orders: the one-page design; (b) go on with another round of published rules. READ AS
(a). It is the cheap step that can be undone (a page), and he is told both readings; for (b) the coordinator has no
rule it would file: each side had filed the strongest it found.

THE DESIGN (`notes/paper_test_design.md`):

1. The rule: P2 exactly as frozen in generations/gen013/PLAN.md, section 5.2 (commit 7c00840). It did not clear the
   screen (0.850 against 1.611); this is a study, outside the kernel's paper pool, and gives no right under
   CONSTITUTION section 11.
2. The days: from 2027-01-01 00:00 UTC on, the first month that begins after the freeze. FIXED by the commit of this
   entry, whenever the program is written; so a late start picks no lucky month.
3. No standing job: the results of past months can be worked out from the archive's public daily files at any time.
   LESSONS 68 (a tool that must run regularly rots without an owner) is met by having none.
4. Data: the archive's public files of daily bars, for personal research (its clause 4.1). Rows before 2027-01-01,
   those of the VAULT among them, only as the rule's own input (volatility, the ranking by volume), as the census uses
   them; no return of any rule is computed for a day before 2027-01-01.
5. The program must reproduce the 27 decisions of the frozen P2 on DEV (names, sides, sizes) before its first use, and
   writes one chained line a month that is never edited.
6. The marks: dropped below -1.0 at month 12 and below 0 at month 24; a yes at 2.5, 1.7, 1.4 and 1.1 at months 12, 24,
   36 and 60. By simulation (200,000 paths, independent months): a worthless rule earns a yes within 24 months 1.3% of
   the time and within 60 months 2.1%; a rule of true 0.85, 13% and 35%; it is dropped within 24 months 51% and 12% of
   the time. The harsher stop agreed for the engine's paper columns (below zero at day 180) is not used: a monthly rule
   has made six decisions by then, and carrying it costs nothing.
7. What a yes orders: nothing by itself. It would make the counted trial, and the kernel change it needs first, worth
   putting to him.

NOT ORDERED: the program, any fetch, any look at a day after 2022-06-30. His words "set it up" order the program and
its check (some hours; public files; nothing paid; nothing standing on his machine). With no answer nothing is built and
the start date stands. M stays 6.

## 2026-12-23 (coordinator, on the human's word) KP-043's amount is too low for him: what would change it, by arithmetic (no new study)

His word, at about 13:50 on 2026-12-23: "90 to 190 usd a year is too low". Two readings: (a) no to the paper test as a
way to money; (b) make the amount larger. Neither needs a test. The program of KP-043 is NOT ORDERED; its page, start
date and marks stand as filed. (b) is answered here by arithmetic; no market data was read.

1. LARGER BETS. For a rule of true score S and yearly volatility v, traded at k times its size, the typical (median)
   year is exp(k S v - (k v)^2 / 2) - 1. Its ceiling over all k is exp(S^2 / 2) - 1: 8% for a true 0.40, 44% for a true
   0.85, whatever the leverage. With v = 0.225 (P2's stored reading implies 0.227), on 1,000 USD:

   | Size | true 0.85: typical year; halved within 3 years | true 0.40: typical year; halved within 3 years |
   |---|---|---|
   | as designed | +180; under 1 in 100 | +67; 3 in 100 |
   | three times | +413; 28 in 100 | +43; 52 in 100 |
   | five times | +382; 59 in 100 | -167; 79 in 100 |
   | the best size | +435 (at 3.8 times); 42 in 100 | +83 (at 1.8 times); 22 in 100 |

   A simulation with daily steps, normal and fat-tailed, agrees within 10 USD and 2 in 100. The "90 to 190" of the page
   are mean years at the designed size (0.40 and 0.85 times 22.5%); the typical year is a little lower.
2. A BETTER RULE. The best-known fund in history is reported to have "averaged 66 percent before fees during the period
   from 1988 to 2018" (Institutional Investor, opened today): 660 USD in a year on 1,000. To double a typical year with
   a chance of at most 1 in 10 of being halved within three years, a rule needs a true score of about 1.4. The best
   reading on held-back years here is 0.83.
3. A LARGER STAKE. 1,000 USD a month at 9 to 19 percent a year needs about 63,000 to 133,000 USD. That is not advised
   behind a rule that has not passed; the record's order (capital only after a pass) stands.

DEFINED FOR HIM (STATE decision 37): "other ways" orders one page, by reading only, on what one developer with 1,000 USD
could build or sell that can bring more than this. "stop", an amount and an idea of his own as before. With no answer
nothing is started. M stays 6; 108 ideas screened or scored, none passing.

## 2026-12-24 (coordinator, on the human's words) KP-044 The market watch: one week, live, with the second assistant, no money; what is seen is written down every day, and the best of it goes to the old years for a test (OPEN)

His words, at about 19:20 on 2026-12-24: "i think we need to keep watching observe market whats happening in a week,
connect something figure something watch something etc continue with gemini". Two readings: (a) connect both assistants
to a live market, watch it for the coming week and find something in what is seen; (b) look at what a week in the market
has brought. READ AS (a); the first sheet covers the seven days before the watch and so serves (b). He is told both.

His words are also the ones decisions 32 and 36 ask for before anything runs on his machine, for this week and this
program only: a program inside this session that reads public data once an hour and ends by itself on 2027-01-01. No
scheduled task of Windows is made; nothing outlives the week.

Reasons against, known before any look: seven days prove nothing. Twenty-one calls held a day each, in coins that move
4 percent a day, put luck alone at about 0.9 percent a call either way. It is the week of the holidays, thin and not
typical. 108 ideas came before and none passed. What is new: this source shows what each trader holds, and no reading
here ever used that. Published evidence that past winners go on winning exists for day traders of one stock market
(Barber, Lee, Liu and Odean 2014, Journal of Financial Markets 18: the 500 best of a year earn 0.379 percent a day after
fees in the next, the worst lose 0.289); it says nothing on copying them an hour late.

THE SOURCE. Its terms were read in full by the coordinator in the local browser at 19:26, before any data was asked for:

- Hyperliquid, a perpetuals exchange on a public blockchain. Its Terms of Use ("Last updated on June 15, 2026") cover
  "this website-hosted user interface". They shut out persons in the United States, in Ontario and in sanctioned
  territories (1.6), forbid hiding one's location (3.1.5), leave the law of his own place to each user (1.9: "You are
  solely responsible for determining whether your access to and use of the Interface complies with applicable laws and
  regulations in your jurisdiction"), and of automation forbid what would "exceed reasonable usage, bypass rate limits,
  cause denial-of-service conditions" (3.1.8). No clause on market data, on storing it or on trading on it was found.
- Its interface for programs (api.hyperliquid.xyz, the documented `info` requests) names no key or account for reading
  and allows a weight of 1200 a minute. It answers this connection with its own certificate, verification on, with no
  tunnel on (19:24).
- NOT USED, and why: the kernel's own archive (its clauses 2.4 and 4.2 would follow any signal made from it), its live
  interface (unclear), Deribit (its clause 27.1 i) names "systematic or automated data collection activities"), Upbit
  (its article 5), and every venue blocked on this connection.
- So a signal found here would be the first of this project that its source's terms do not keep from real use. Whether
  he may trade on that venue from where he lives is his question of law; no advice is given.

THE RULES, fixed and pushed before any market row is read:

1. Requests. Only `info` requests of the kinds metaAndAssetCtxs, candleSnapshot, fundingHistory and clearinghouseState,
   and the site's public leaderboard file, read at most twice (at the start and at the end). A generic client name; at
   most 600 of the 1200 weight a minute; no key, wallet, account, sign-up or order. A refusal is waited out once; a
   second one ends the use of the source and he is told.
2. Days. The week: 2026-12-25 00:00 to 2027-01-01 00:00 UTC. The norm: the thirty days before it. No row dated before
   2026-11-25 00:00 UTC is asked for, so nothing of DEV, VAL or the VAULT is read. Every day read here is SPENT: it is
   never counted as forward evidence for a rule born from the watch. KP-043's days (from 2027-01-01) are not touched.
3. Coins. BTC, ETH and the 28 others with the largest volume of the day on the venue's main board at the first reading
   (none pegged to a currency or a metal); the list is fixed for the week.
4. Traders. From the leaderboard at the first reading, among accounts of at least 100,000 USD that traded between 1 and
   60 times their money in the month (this leaves out the idle and the market makers): THE WINNERS, the 100 with the
   largest profit of the month whose profit of all time is above zero too; THE LOSERS, the 100 with the largest loss of
   the month. Both lists are fixed for the week. Their positions are read once an hour. Only sums and counts enter the
   repository; no address does.
5. Sheets. A program writes one sheet a day for the UTC day that closed (sheet 0: the seven days before the start), the
   same for both assistants: what moved and by how much of its usual day, BTC beside the others, volume, open interest,
   funding, the big hours and what followed them, what the winners and the losers hold, the calls scored, the patterns
   counted; the coordinator adds the day's news with its addresses. An alarm wakes the coordinator when BTC, or five of
   the thirty coins, move four of their usual hours inside one hour; he is told in a line what happened.
6. Calls, on paper, no money. Each side, blind to the other's of the same turn, writes 0 to 3 calls a turn: coin, long or
   short, 1 to 24 hours, the chance in percent that it ends above zero after costs. A call starts at the open of the
   first full hour at least five minutes after its file is written and ends at the open of the hour named, at the latest
   at the end of the week. Costs as in the kernel's units: 0.15 percent a round trip in BTC and ETH, 0.25 in the others;
   funding as paid. The coordinator's file is sealed by its hash until the second assistant's is there or the next sheet
   is made.
7. Patterns. Each side names at most five in the week, each in numbers (when; long or short what; held how long) and
   written down before it is counted. The program counts it unchanged on the days after it was written, and, apart from
   those, on the days before. Changing a number makes a new pattern. REGISTERED NOW by the coordinator as its first,
   FOLLOW THE WINNERS AGAINST THE LOSERS: at the reading of 00:00 UTC, for every coin of the list held by at least ten of
   each group: (winners long minus short, over winners in the coin) minus (the same for the losers); long the coins above
   zero, short those below, equal money in each, held 24 hours.
8. What the week may claim. A side's calls, or a pattern, "show something" only with at least 14 cases whose average
   after costs stands 2.5 standard errors above zero. Anything less is told as "not to be told from luck"; the score
   between the two assistants is told as a game.
9. After the week. One page for him. Each side may then put ONE pattern of its own to the test on DEV, as generation 14,
   round 1, under the unchanged screen, if the kernel's store can express it and it is neither closed nor one of the 108.
   That test is part of this order, because it costs nothing and reads nothing held back; a counted trial needs his word.
   A pattern on the traders' positions has no past here to be tested on: what following it further would take is told
   to him.
10. Not part of it: money, a kernel change, a ledger row, a counted trial. M stays 6. His word "stop" ends it at once.

The second assistant's part: `notes/watch/README.md`, one file a turn (`notes/watch/gemini_<k>.md`), each after the human
pastes the same one line in its window. A turn it misses costs nothing and is not made up for.

## 2026-12-24 (coordinator) KP-044, addendum 1: connected; the scoring made exact before anything was counted; one breach of the watch's own pace

CONNECTED at 11:36:18 UTC. The thirty coins, the filter and sums on the two groups of traders are in
`studies/kp044/start_facts.json` (48,764 accounts on the public list, 3,746 pass the filter; the 100 winners made 0.71 to
24.4 million USD in the month, the 100 losers lost 0.45 to 22.5 million). Hourly bars and funding since 2026-11-25 00:00
UTC are stored; the hourly program runs inside the coordinator's session since 11:44 UTC and has made every reading so far
without a hole. The leaderboard was read once of the two times allowed.

A BREACH of rule 1, the watch's own pace: in the minute ending 11:37:38 UTC the requests sent had a documented weight of
703, above the 600 this entry allows (the venue's own limit is 1200; it answered all of them). Cause: two runs one after the
other, each counting only its own requests. Mended the same hour: a run now counts what the log shows for the last minute
and uses 80 percent of its share. Nothing over 600 since.

MADE EXACT before any call or pattern was counted (no rule above is changed):

1. A case. What starts in the same hour is one case, the average of its coins or calls, for patterns and for calls alike:
   coins move together. So a side's calls, filed once a day, give at most eight cases in this week and cannot reach the
   fourteen of rule 8: the score between the two assistants is a game and is told as one.
2. A pattern's start. Read from an hour's close, it starts at the next open (the kernel's convention); read from the
   groups' positions, which are taken seconds after the hour, at the next full hour.
3. The groups. The interface shows only the perpetuals part of an account's money, so nothing is told as a share of a
   trader's money: only USD long and short, and heads. (The first preview, seen by the coordinator alone, did that
   wrongly.) The sheet says each time that the lists may only mirror the month's direction.
4. The norm of sheet 0 is 22 days, not 30: the watch reads nothing before 2026-11-25.
5. A count is shown a second time without the coin that gave it the most events.

PATTERNS on file: C1 (rule 7 above) and C2, whose words are in the coordinator's sealed turn 0. They, and its count on the
days before (made after the sealing), are filed when that turn is shown.

## 2026-12-24 (coordinator) KP-044, addendum 2: turn 0 of both sides is filed; four patterns are coded; what they did on the days before

The human pasted the line at 20:52 local time; the second assistant's turn 0 was finished at 12:57:54 UTC, blind to the
coordinator's, which had been sealed at 11:47:24 and is shown now unchanged (`notes/watch/claude_0.md`). Its log was
checked: it read the call, the KP-044 entry, sheet 0, the seals and the report of generation 13, searched the web twice for
the days' news, and wrote its one file.

CALLS, on paper, 24 hours each: the coordinator WLD long and SOL short, from 12:00 UTC on 2026-12-24; the second assistant
BTC short, from 14:00 UTC.

PATTERNS, each coded word for word with checks on made-up rows before it was counted (`studies/kp044/w_patterns.py`):

- C2, the big hour comes back (coordinator): a coin's closed hour of 4 usual hours or more while BTC's is under 2 of its
  own; the opposite side at the next open; 4 hours. Its one-day version was closed in generation 12, so it cannot go to DEV.
- G1, parabolic climax fade (second assistant): an hour of 2.5 usual hours or more that goes on from the three hours before
  it, the four together 5 or more; the opposite side; 4 hours.
- G2, quiet base breakout (second assistant): after 24 hours no wilder than usual, an hour of 3 usual hours or more on 2.5
  times their mean volume, closed in the outer 30 percent of its range; with the move, half the money in the coin and half
  against it in BTC; 8 hours.
- Read by the coordinator where the words of G1 and G2 leave room, before any count: the usual hour comes from the 30 days
  before the UTC day of the hour, as in the sheet; volume is counted in USD, as in the sheet; the two halves of G2 pay 0.20
  percent together, as its author says. Another meaning is a new pattern.

THE DAYS BEFORE (2026-12-04 to 2026-12-24, after costs; cases as in addendum 1; they may have inspired the patterns):

| pattern | cases | above zero | average | one standard error | median | without INIT: cases, average |
|---|---|---|---|---|---|---|
| C2 | 35 | 16 | +0.80% | 2.61% | -0.13% | 22, -3.42% |
| G1 | 55 | 32 | +0.72% | 1.56% | +1.37% | 40, -0.63% |
| G2 | 26 | 9 | -1.20% | 0.71% | -0.81% | 22, -0.90% |

None of them shows anything (rule 8), before the week has begun. C1 has no days before: it needs the groups' positions. From
2026-12-25 00:00 UTC all four are counted as they stand.

## 2026-12-26 (coordinator) KP-044, addendum 3: turn 1 of both sides is filed; two more patterns are coded, C3 and G3

The human pasted the line at 12:23 local time. The second assistant's turn 1 was finished at 04:26:22 UTC, blind to the
coordinator's, which had been sealed at 00:46:19 and is shown now unchanged (`notes/watch/claude_1.md`). Its log was checked:
it read the call, sheet 1, the coordinator's turn 0, the seals and the last addendum here, searched the web once for the
days' news, and wrote its one file.

CALLS, on paper, 24 hours each from 01:00 UTC on 2026-12-26: the coordinator INIT long, STRK short and XMR long; the second
assistant none ("NO CALL", which its instructions name a good answer).

PATTERNS, coded word for word with checks on made-up rows before they were counted (`studies/kp044/w_patterns.py`; 76 of 76
checks hold); a second count, written from the words alone, gives the same events and the same averages:

- C3, follow the winners when they turn (coordinator): at the reading of an hour, for each coin, the winners that stepped
  toward long in the eight hours before (short to none, none to long, short to long) minus those that stepped toward short;
  +2 or more: long, -2 or less: short, from the next full hour; 8 hours; not again in the same coin for eight hours.
- G3, winners fade the spike (second assistant): at the reading just after an hour closed, a coin held by at least four winners
  and two losers whose close stands 1.8 usual hours or more from the close before it, against the winners' side (the winners'
  lean minus the losers' at -0.40 or less and the coin up, or at +0.40 or more and the coin down): the winners' side, from the
  next full hour; 4 hours.
- Read by the coordinator where the words leave room, before any count: the reading of an hour is the first one made in it,
  also when it was late (as for C1 from the start); in C3 an account counts once, however far it steps, and the wait of eight
  hours begins anew with the writing; G3's usual hour is the one of the UTC day of its hour, as for C2 and G1, and a
  difference of exactly 0.40 counts. Another meaning is a new pattern.
- Blind to each other, both built on the winners' side this time, as both had built on the fade in turn 0 (lesson 182).

THE HOURS BEFORE (what the groups hold is read since 2026-12-24 11:44 UTC only; the second assistant had seen most of these
hours in its sheet and names their largest case, MON, as its example):

| pattern | cases | above zero | average | one standard error | median | without its most frequent coin |
|---|---|---|---|---|---|---|
| C3 | 3 | 2 | +1.47% | 2.44% | +0.56% | ZEC: 1, -2.22% |
| G3 | 6 | 5 | +2.46% | 1.22% | +1.70% | LIT: 3, +3.77% |

They show nothing (rule 8). From their writing on both are counted as they stand.

SAID NOW, before any pattern has fourteen cases: cases held 8 or 24 hours overlap, and one move of the market is then counted in
several of them; the standard error of rule 8 takes them for independent and comes out too small. So a pattern that passes
rule 8 will be shown a second time with cases that do not overlap (in order of time, the next one starts when the last one
has ended). No rule is changed by this.

## 2026-12-27 (coordinator) KP-044, addendum 4: turn 2 of both sides is filed; two more patterns are coded, C4 and G4

The human pasted the line at 15:51 local time. The second assistant's turn 2 was finished at 07:54:02 UTC, blind to the
coordinator's, which had been sealed at 07:31:31 and is shown now unchanged (`notes/watch/claude_2.md`). Its log was checked:
it read the watch's README, sheet 2, the coordinator's turn 1, the seals and the last addendum here, asked for two files that
did not exist (sheet 3 and its own turn), searched the web once for the days' news, and wrote its one file.

CALLS, on paper, 24 hours each from 08:00 UTC on 2026-12-27: the coordinator INIT long (62 percent); the second assistant TAO
short (54) and ETH long (53), the second meant as a hedge of the first. They are scored as single calls, as rule 6 has it.

PATTERNS, coded word for word with checks on made-up rows before they were counted (`studies/kp044/w_patterns.py`; 92 of 92
checks hold); a second count, written from the words alone, gives the same events and the same averages:

- C4, with the new bets, against the closed ones (coordinator): at the reading of an hour, for each coin, against the reading
  four hours before: the price has moved 2.5 usual hours or more, up or down, and the open interest, in coins, has changed by 2
  percent or more; with the move when it has grown, against it when it has fallen, from the next full hour; 8 hours; not again
  in the same coin for eight hours. It has no past to test: open interest is not among the kernel's data.
- G4, sweep wick rejection (second assistant): at an hour's close of any coin but BTC, the hour's high to low is 3 usual hours or
  more on 2.0 times the mean volume of the 24 hours before it; it went above their highest high and closed in the lower 40
  percent of its range: short, or under their lowest low and closed in the upper 40 percent: long; half the money in the coin,
  half the other way in BTC, from the next open; 6 hours.
- Read by the coordinator where the words leave room, before any count: in C4 the usual hour is the one of the UTC day of the
  hour that has just closed, the first reading made in an hour is that hour's reading, and the wait of eight hours begins anew
  with the writing (as for C3); in G4 volume is counted in USD, as for G2, and a close at exactly 40 or 60 percent of the
  range counts. Another meaning is a new pattern.
- The first run of the second count had one case of G4 less: PUMP on 24 December closed at exactly two fifths of its range, and
  the second count had lost that to rounding. In whole numbers both agree. The unit of the volume decides two events (ZEC and
  VVV on 5 December, one each way).

THE DAYS BEFORE (after costs; C4 only since the first reading of the watch, G4 from 2026-12-04 on; they may have inspired the
patterns):

| pattern | cases | above zero | average | one standard error | median | without its most frequent coin |
|---|---|---|---|---|---|---|
| C4 | 12 | 5 | -1.05% | 0.49% | -1.38% | TAO: 11, -0.97% |
| G4 | 25 | 11 | -0.34% | 1.16% | -0.09% | INIT: 18, -1.67% |

Both lost on the days before, the coordinator's by more than its noise; C4 had been written without a look at what came after
such events. Neither is turned round or changed now: a pattern is counted as it was written, and its opposite would be a new
one, found by looking. The coordinator and the second assistant have one pattern left each.

## 2026-12-28 (coordinator) KP-044, addendum 5: turn 3 of both sides is filed; one more pattern is coded, C5

The human pasted the line at 10:09 local time. The second assistant's turn 3 was finished at 02:12:25 UTC (its first line says
02:14), blind to the coordinator's, which had been sealed at 00:55:03 and is shown now unchanged (`notes/watch/claude_3.md`). Its
log was checked: it read the watch's README, sheet 3, the coordinator's turn 2, the seals and the last addendum here, asked for two
files that did not exist (sheet 4 and its own turn), searched the web once for the days' news, and wrote its one file. Its figures
were compared with the sheet and the stored prices: they agree.

CALLS, on paper, 24 hours each: the coordinator INIT long (62 percent) and NEAR short (53) from 02:00 UTC on 2026-12-28; the second
assistant NEAR short (55) and ETH long (53) from 03:00 UTC, the second meant as a hedge. Both sides chose NEAR short without seeing
each other's file, and for the same reason: the same line of the same sheet (three more of the losers long, open interest up by 10.6
percent while the price fell). That is one piece of evidence read twice, not two. Each is scored for its side, as rule 6 has it.

PATTERN, coded word for word with checks on made-up rows before it was counted (`studies/kp044/w_patterns.py`; 103 of 103 checks
hold); a second count, written from the words alone, gives the same events and the same averages:

- C5, against the losers' big steps (coordinator): at the reading of an hour, for each coin but BTC, against the reading one hour
  before: the accounts of the losers that bought a quarter or more (their position in coins, with its sign, rose by 25 percent or more
  of the larger of its two sizes) are counted against those that sold as much; more bought: short, more sold: long; half the money in
  the coin, half the other way in BTC, from the next full hour; 8 hours; not again in the same coin for eight hours; an account not
  read both times is left out, and there is no event when either reading is missing. It has no past to test: nobody keeps these
  positions.
- Read by the coordinator where the words leave room, before any count: the first reading made in an hour is that hour's reading; the
  wait of eight hours begins anew with the writing (as for C3 and C4); a change of exactly a quarter counts; a position that goes from
  one side to the other counts by its change with the sign. Another meaning is a new pattern.
- The second assistant brought no pattern this time. The coordinator has now used its five; the second assistant has one left.

THE DAYS BEFORE (after costs, from the first reading of the watch on 2026-12-24 to 2026-12-28 00:00 UTC; one of the events, NEAR's of
the 27th, was known when the pattern was written):

| pattern | cases | above zero | average | one standard error | median | without a most frequent coin |
|---|---|---|---|---|---|---|
| C5 | 23 | 9 | -0.31% | 0.19% | -0.25% | ENA: 22, -0.32% |

It lost a little more than its costs, which are 0.20 percent a case. Of its 32 events before the writing all but one are the step of a
single account, so it is mostly a bet against one trader at a time. It is not changed and not turned round: it is counted from its
writing on, as the others are.

## 2026-12-30 (coordinator) KP-044, addendum 6: turn 5 of both sides is filed; the tenth and last pattern is coded, G5

The second assistant was not called on the 29th: there is no turn 4 of its own, which costs nothing by the README. The human pasted
the line at 22:53 local time on the 30th. Its turn 5 was finished at 14:56:46 UTC (its first line says 14:58), fourteen hours after
sheet 5 and blind to the coordinator's, which had been sealed at 01:02:19 and is shown now unchanged (`notes/watch/claude_5.md`, the
hash of the seal). Its log was checked: it read the watch's README, sheets 4 and 5, the coordinator's turns 3 and 4, the seals and
the last addendum here, asked for two files that did not exist (sheet 6 and its own turn), searched the web once for the days' news,
and wrote its one file. Its figures were compared with sheets 1 to 5: they agree.

CALLS, on paper: the coordinator HYPE long (53 percent) and ZEC long (52), 24 hours each from 02:00 UTC on 2026-12-30; the second
assistant none, which the README calls a good answer.

PATTERN, coded word for word with checks on made-up rows before it was counted (`studies/kp044/w_patterns.py`; 112 of 112 checks
hold); a second count, written from the words alone, gives the same cases and the same averages:

- G5, confirmed climax turn (second assistant): at an hour's close, for each coin but BTC: from the close five hours back to the
  close one hour back the coin moved 4.5 of its usual hours or more, and the last hour went 1.0 or more the other way; then with the
  turn: short after a rise, long after a fall; half the money in the coin, half the other way in BTC, from the next open; 6 hours.
- Read by the coordinator where the words leave room, before any count: the usual hour is the one of the UTC day of the last hour, as
  in the sheet and in the other patterns; a move exactly on a line counts; the words name no wait, so each hour that fits is an
  event, also right after another one in the same coin. Another meaning is a new pattern.
- Both sides have now used their five patterns. Ten are counted; no other will be added.

THE DAYS BEFORE (after costs, 0.20 percent a case; the stored hours to 2026-12-30 00:00 UTC, the first case on 2026-12-04):

| pattern | cases | above zero | average | one standard error | median | without a most frequent coin |
|---|---|---|---|---|---|---|
| G5 | 68 | 36 | -1.05% | 0.72% | +0.28% | INIT: 50, -0.15% |

It won more often than it lost and lost money all the same: 36 gains of 2.2 percent on average against 32 losses of 4.7, the worst
of them 23.5, 21.7, 17.6 and 16.3 percent, all in INIT and STRK. Without its three worst cases it stands at -0.13 percent. That is
the shape G1 and C2 had on the days before (lesson 182): the condition added here, to wait for the first hour that turns, did not
take the large losses away. Nor does it keep the rule out of a fall on news, which is the reason given for it: five hours after LIT's
fall on the judge's order it bought LIT, at 22:00 UTC on the 29th. It is not changed and not turned round.

The week has 33 hours left as it is written, and it came 2.6 times a day before: it cannot reach its 14 cases, and its count since the
writing will say nothing, whatever it shows. Whether it may be named for the test on 2020 to mid-2022 is judged on 1 January against
the closed classes; the fade of a coin's own hourly shock (generation 12) is its nearest relative there.

## 2026-12-31 (coordinator) KP-044, addendum 7: turn 6 of both sides is filed, no call by either; two statements corrected; a hole in the seals

The human pasted the line at 11:19 local time. The second assistant's turn 6 was finished at 03:22:30 UTC. The coordinator's had been
sealed at 01:03:32 and is shown now unchanged (`notes/watch/claude_6.md`, the hash of the seal). The log of the second assistant was
checked: it read the watch's README, sheet 6, the coordinator's turn 5, the seals and the last addendum here, asked for two files that
did not exist (sheet 7 and its own turn), searched the web once for the days' news, and wrote its one file. Its figures were compared
with sheet 6: they agree.

CALLS: none by either side. The coordinator's two of turn 5 ended at 02:00 UTC: HYPE long +4.74 percent, ZEC long +13.12, after costs
and funding. With that every call of the week is closed: the coordinator's twelve, six above zero, stand at +10 USD with 1,000 USD in
each; the second assistant's five, two above zero, at -37. As cases (calls that start in the same hour are one) the coordinator has
six, +0.61 percent on average with one standard error of 2.63: luck, by rule 8. One coin made it: without ZEC's call the other eleven
stand at -121 USD.

A HOLE IN THE SEALS: `notes/watch/seals.md` shows the number of calls beside each hash, and a zero tells the whole turn. The second
assistant read it before it wrote; its log notes the zero. Its NO CALL of turn 6 is therefore not independent of the coordinator's. In
the turns before, the number (2, 3, 1, 2, 2, 2) told it that calls existed and not which. No score changes, since a turn without calls
has none. The table stays as it is for the last turn, which has no calls by rule; a later watch shows a hash and a time only (lesson 192).

TWO STATEMENTS OF THE COORDINATOR'S TURN 6 ARE CORRECTED HERE and not in the file:

- "at 01:00 the payment was nothing" (INIT): the payments had not ended. The venue's field, read fifteen seconds after a full hour, is
  the average of an hour that has just begun and says nothing yet; the hours that ended at 01:00, 02:00 and 03:00 UTC paid the longs
  0.18, 0.36 and 0.50 percent. The idea of holding INIT for a few hours was dropped on a number misread. No call is made after the fact,
  and what it would have brought is not counted. No count uses that field: all take the payments of closed hours (lesson 191).
- "no page told of it yet" (TAO, the hour from 05:00 UTC on the 30th) goes too far: none of the pages that were read did.

THE END OF THE WEEK, made exact before it comes: the last reading of the open interest and of the two groups is made in the first
minutes of 2027-01-01 UTC, like the reading of every midnight before it, and closes the seventh day; no price row that begins at or
after 2027-01-01 00:00 UTC is asked for. The closing turns carry no calls and no new pattern: what the week taught, in at most 20 lines,
and one pattern of one's own for the test on 2020 to mid-2022, or NONE.

## 2026-12-31 (coordinator) KP-044, addendum 8: the last count is fixed before its numbers exist: did last month's winners win again; and which of the ten patterns could go to the old years

The page for the human will have to say whether the accounts that won last month were worth following. The patterns C1, C3 and G3 ask
it coin by coin; this count asks it account by account. It is fixed and coded now (`studies/kp044/w_end.py`; 131 of 131 checks on
made-up rows hold; twenty faults planted one at a time are all caught, one of them only after a check was added for it). The program
refuses to count before the week is over. No result of an account or of a group in the week has been worked out so far.

1. THE VENUE'S COUNT. The leaderboard file is read the second and last time (rule 1) between 23:57 UTC on 2026-12-31 and 00:20. It
   gives every account's profit of its last seven days, all its markets together. Told of the 100 winners and of the 100 losers: how
   many gained and how many lost, the sum, and the middle one as a share of its money on 2026-12-24; the same by the side on which the
   account stood at the week's first reading (net long, net short, flat). Beside them everybody of their size: rule 4's money and
   turnover, the money taken as it stood before the week (what the account has now less its week's profit), the two hundred among them;
   all, and by the profit of the three weeks before (the month's less the week's): those who had gained, those who had lost, the best
   hundred, the worst hundred. The numbers stay in `_build/` without an address; counts and sums come here.
2. OUR OWN COUNT, from what each of the two hundred held at every reading, in the thirty coins, from the first reading of 2026-12-25 to
   the last one: the market's part (the net position times the average move of the thirty coins), the part of the choice of coins (the
   rest of the price change) and the funding; beside it what the first reading's positions would have brought unchanged, so that the
   difference is what the week's own trading added. Fees, and trades undone inside an hour, are not seen. In how many accounts both
   counts have the same sign is told as a check of both.
3. WHAT IT CAN SAY. It describes one week. Accounts that lean the same way win or lose together, so two hundred accounts are nearer to
   one case than to two hundred. It is no pattern and no call and claims nothing under rule 8.
4. KNOWN ALREADY, so that nobody takes the outcome for a discovery: at the reading of 00:18 UTC today 24 of the winners stood net long
   and 42 net short, 42 of the losers long and 17 short; prices rose strongly on the 30th and in the first hours of the 31st. If the
   losers' week comes out better, that alone explains it. This is why both counts are split by side, and by market and choice.

A PATTERN THAT PASSES RULE 8 gets its second count, with cases that do not overlap (addendum 3), from the same program.

WHICH OF THE TEN COULD GO TO THE OLD YEARS (rule 9), said before the last counts and before either side's last turn. The rule asks for a
pattern that the kernel's store can express and that is neither closed nor one of the 108. Read by the coordinator as follows: a pattern
is closed when a rule already read on DEV acts on the same event, whatever its size, its hold or its hedge; it is open when its event
needs something no earlier rule looked at, and then its plan names the nearest closed rule. By that:

- no past here: C1, C3, C5 and G3 (what traders hold), C4 (open interest);
- closed: C2, a coin's own big hour taken the other way: generation 12's H1 did that on DEV (0.535 before costs, -0.394 after them, the
  bar at 1.611);
- open: G1 (a run of four hours whose last hour is a big one; nearest H1), G2 (a break out of a quiet day on heavy volume; nearest
  generation 12's H3, 1.924 before costs and 0.616 after), G4 (a break beyond the day's high or low that is thrown back inside the hour;
  nearest H1) and G5 (the first hour that turns after a fast run; nearest H1 and generation 12's G1, -5.208).

So the coordinator has NONE to put to that test, whatever its last counts say. The second assistant may name G1, G2, G4, G5 or NONE in
its last turn; what it names is tested as it is written, once, with the plan and the code frozen and pushed before the reading, under
the screen of generations 11 to 13. The coordinator expects each of the four to fail there: their nearest relatives did, and costs of
0.20 to 0.25 percent a case weigh more the shorter the hold. The days of the watch are no part of that test and add nothing to it.

## 2026-12-31 (coordinator) KP-044, addendum 9: the test on the old years is frozen before it is known which pattern it will read (generation 14, round 1); the laptop was off for a moment and no reading is missing

Rule 9 lets each side put one pattern of the week to 2020 to mid-2022. The coordinator has none (addendum 8). The second assistant names
one of its own, or none, in its closing turn. So that neither the plan nor the code can lean toward the one it picks, both are frozen
now for all four that can go there (G1, G2, G4, G5): `generations/gen014/PLAN.md` and `studies/kp044_dev/`.

1. WHAT WILL RUN. The pattern named is read once on DEV, as it was written in the week, on the thirty coins of each month, from the next
   open, after costs, against the unchanged screen of generations 11 to 13 (a Sharpe of 1.611 or more after costs, the net near zero,
   each of the three parts above zero; only then the control, the late copy and the corners). Sheet 7 asks the second assistant for a
   line `TEST | <pattern> | why`, from which the runner takes the name; it refuses a second pattern, a second reading and a second start
   beside the first, and keeps a chained log. If the line says NONE, nothing is read and the round is closed as not run.
2. WHAT HAS RUN ON REAL ROWS: counts, and a check that the weights come out the same when the rows after a decision are cut away. In
   2020-05 to 2022-06 G1 fires in 2,011 different hours, G2 in 929, G4 in 1,111, G5 in 2,124, in about two thirds of them in one coin only. No
   return and no score of any of them exists.
3. WHAT WAS WRONG IN THE FIRST DRAFT, found before the freeze by an independent worker, who wrote the four rules from the words before it
   opened the code, and by the coordinator's own second reading. The money: the words share one sum among the coins that fire in an hour,
   the draft gave each coin its own. The hedge: the kernel's weight rule cuts a single name at 1 before it looks at the gross, and BTC
   carries all the hedges, so that in the hours in which many coins fire part of the hedge was lost. The naming: a pattern that the
   turn only speaks of could have been read. The start: two at a time, or a lack of memory, could have spoiled the one reading. All are
   mended, each with a check that fails when the fault is put back. The rules, the timing, the costs and the screen held (lesson 193).
4. WHAT IT MEANS. A fail closes the round. A pass of the whole screen would make the pattern a candidate for ONE counted trial on the
   held-back years, which is the human's decision, its price told first (M from 6 to 7; the kernel cannot express such a book today). The
   coordinator expects a fail (about 1 in 20 to 1 in 40 that the first bar is cleared). It will be the one hundred and ninth idea.
5. THE WATCH: the laptop was switched off at 13:08 local time and was up again at 13:10; the human wrote "continue i interrupted"; the three
   programs were started again at 13:23. The readings of 05:00 and 06:00 UTC are both there: nothing is missing.

## 2027-01-01 (coordinator) KP-044, addendum 10: the week is over: the last sheet, the final counts, and the answer to addendum 8's question

1. THE END. The last reading was made at 00:00:15 UTC; the hourly program fetched the last prices and ended by itself, and so did the
   waiter. Of the 169 full hours from the first to the last, 166 have a reading of the coins and of the two groups (missing: 19:00 and 20:00 UTC on
   the 25th, 17:00 on the 26th); no price hour is missing in any coin. No alarm was raised, and the price rows confirm it: in no hour did BTC
   move four of its usual hours, and never more than two coins at once. 37,713 requests, all of the kinds allowed; after the breach of the first day
   at most 504 of the 600 a minute. The leaderboard was read twice, on the 24th and at 23:57 UTC on the 31st. The source is asked nothing more.
2. TWO THINGS ABOUT THE LAST HOURS. The payment for the hour from 23:00 UTC on the 31st is stamped some milliseconds after midnight and so lies
   behind the last moment the program may ask for: "funding of the day" in sheet 7 is the sum of 23 hours, and what was held to the end lacks
   one payment. A trade of a pattern whose hold would outlast the week ends at its last price, as rule 6 says for the calls (C4 three cases, C5
   five, G5 one). Without them C4 has 42 cases and -0.30 percent, C5 37 and +0.16: the same answer.
3. THE TEN PATTERNS, FINAL, each from its writing on, after costs and funding, percent a case (sheet 7):

   | pattern | cases | above zero | average | standard error |
   |---|---|---|---|---|
   | C1 follow the winners against the losers | 7 | 4 | -0.88 | 1.07 |
   | C2 the big hour comes back | 10 | 4 | +4.29 | 4.31 |
   | C3 follow the winners when they turn | 18 | 11 | +0.67 | 0.52 |
   | C4 with the new bets, against the closed ones | 45 | 21 | -0.28 | 0.44 |
   | C5 against the losers' big steps | 42 | 22 | +0.12 | 0.20 |
   | G1 parabolic climax fade | 15 | 8 | +3.92 | 2.84 |
   | G2 quiet base breakout | 10 | 3 | -2.00 | 1.35 |
   | G3 winners fade the spike | 27 | 15 | -0.06 | 0.52 |
   | G4 sweep wick rejection | 6 | 0 | -1.97 | 0.42 |
   | G5 confirmed climax turn | 5 | 2 | -0.26 | 0.29 |

   NONE PASSES RULE 8 (14 cases and 2.5 standard errors above zero). Each was counted a second time by programs written from the words
   alone: all ten agree with the sheet. The seventeen calls were closed before (addendum 7).
4. DID LAST MONTH'S WINNERS WIN AGAIN (addendum 8)? They did not (`studies/kp044/end_facts.json`; counted twice). By the venue's ranking, last seven
   days, all markets: of the 100 winners 42 gained and 54 lost, -21.2 million USD together, the middle one -0.3 percent of its money; of
   the 100 losers 73 gained and 24 lost, +18.3 million, the middle one +1.8 percent. Everybody of their size, 3,632 accounts: 2,340 gained, 1,070 lost,
   the middle one +0.6 percent; the hundred best of the three weeks before: 48 gained; the hundred worst: 69. By the side on which
   they stood when the week began: winners net long 17 of 22 gained, net short 10 of 43; losers net long 31 of 42, net short 8 of 16. From what
   they held hour by hour in the thirty coins: winners -1.6 million USD (the market's part +7.5, the choice of coins -9.7, payments +0.6), losers
   +1.1 (-2.6, +4.1, -0.4). Both counts have the same sign in 99 of the 128 accounts of which both tell. In the week BTC moved +0.4 percent, ETH
   +2.4, the thirty coins -2.0 on average. It describes one week, and accounts that lean the same way are nearer to one case than to two hundred.
5. THE LAST TURN. The coordinator's closing turn is sealed (00:15:01 UTC) and is shown when the second assistant's is there. After the seal, and
   before the sheet was filed, two items were added to the news part of sheet 7: the count of item 4 and the week as a whole, so that both sides
   have the same facts; the sheet's numbers were not touched. The second assistant's closing turn waits for the human's paste; then generation
   14 reads the one pattern it names, or is closed as not run.
6. SAID OPENLY: one of the coordinator's news searches of this morning asked for Bitcoin's close of the year, and the answers named its change
   over the whole calendar year, most of which lies in the held-back days. The number is in no file. No rule is being made now, and the plan of
   generation 14 was frozen and pushed the day before, so nothing can have been bent by it (lesson 194).

## 2027-01-01 (coordinator) KP-044, addendum 11: both closing turns; the one test of the order (generation 14, round 1: G1 on DEV) is read and fails; KP-044 is closed

1. THE CLOSING TURNS. The human pasted the line at 12:54 (local time); the second assistant's turn 7 was written at 04:59:53 UTC (sha256
   0ede91fda9943455..., its first version, kept as it came). Its log: thirteen files read, all of them named in the turn, one file written, its own; no
   request to any source, nothing of the held-back data, no git. Then the coordinator's turn 7, sealed since 00:15:01 UTC, was shown; its hash is the
   sealed one.
2. WHAT BOTH SAY, neither having seen the other's: nothing of the week is an edge; the month's winners had a side and not a skill, and following them did
   not pay; in TAO and WLD the price moved before the public reason, and on the last day in Bitcoin hours after it. The second assistant adds that how
   often a setup wins says nothing without the size of its losses (G5 won 36 of 70 cases before it was written and lost 1.06 percent on average).
   WHERE THEY DIFFER: the coordinator's turn says that G1's average is two trades in INIT (+26.87 and +32.35) and that its other 13 cases average -0.03
   percent; the second assistant names G1 for the test without that. It could not know it from the sheet, which showed each pattern without the coin that
   fired most and not without the one that brought most (lesson 195); the coordinator had found it before the sealing, and kept it sealed so as not to
   steer the choice.
3. TWO STATEMENTS OF ITS TURN CORRECTED; neither touches the test. "7/17 above zero" is 8 of 17 (six of the coordinator's twelve, two of its own five).
   The Sharpes -0.90 and -3.04 to -6.37 in its lesson 4 and its line TEST come from made-up worlds without an effect (the plan's section 9), not from DEV.
4. THE TEST (generations/gen014/REPORT.md). Its line: "TEST | G1 | ...". The runner, started once at 05:00:38 UTC, read G1 as it was written on 2026-12-24:

   | | whole span | 2020 | 2021 | 2022H1 |
   |---|---|---|---|---|
   | Sharpe after costs (bar 1.611, each part above zero) | -1.012 | 0.897 | -0.177 | -3.394 |
   | return after costs | -93.5% | +20.2% | -40.9% | -90.9% |

   Before costs -0.100. 2,011 cases, 1,037 above zero, the middle one +0.10 percent, THE AVERAGE -0.33 PERCENT (standard error 0.15). Fails S2 and S3; no
   follow-up was due. The gate after the reading holds (the plan, the six files and the kernel as frozen; the chain; 1,215 cuts; the book written twice; the
   two engines). By the plan the round is closed and nothing follows. G2, G4 and G5 are not read. No counted trial; M stays 6; ONE HUNDRED AND NINE
   IDEAS, NONE PASSING.
5. WHAT THE ORDER BROUGHT. Ten setups, seventeen calls, two hundred traders and one test: no edge. What is kept: the lessons 179 to 196, and one open
   question, no finding, which the coordinator's closing turn names and KP-045 writes down.
6. KP-044 IS CLOSED. The source is asked nothing more; nothing runs. `notes/watch/closing.md` tells the second assistant.

## 2027-01-01 (coordinator) KP-045, OFFERED AND NOT ORDERED: "paid to hold", counted once in March on the venue's own history; his words would be "count in March"

WHY IT IS WRITTEN DOWN TODAY. He was told of it on 2027-01-01 at 08:20. The rule is fixed here, with today's date, so that January and February count
even if he answers later. Nothing is built, run, asked or paid before his words. Without them this entry is void on 2027-03-01.

THE IDEA. Where many bet on a coin's fall they pay those who hold it, hour by hour. Does the payment bring more than the coin loses while it lasts? It was
born from the watch's rows (30 coins, 2026-11-25 to 2026-12-31), which are spent.

THE RULE, unchanged from here on:

1. All coins of the venue's main board by its own list, those delisted since included; hourly candles and hourly payments from the venue's public
   interface, read once between 2027-03-01 and 2027-03-10 under the limits of KP-044's rule 1. Times are UTC.
2. IN: the payment stamped at an hour mark T is 0.05 percent of the position or more, from the shorts to the longs; the coin's volume in the 24 closed hours
   before T (coins times each hour's close) is at least 1 million USD; no position in the coin is open. Bought at the open of the hour that begins at
   T + 1 hour; a coin without a candle there is not bought. T runs from 2027-01-02 00:00 to 2027-02-28 22:00.
3. OUT: the first payment after the purchase, at a mark S, that is under 0.05 percent (or goes the other way): sold at the open of the hour that begins at
   S + 1 hour. Every payment after the purchase up to and with the mark of the sale is counted, on what the position is worth then. What is open on 2027-03-01 00:00 is sold at that open. A coin
   without a candle at the sale's hour is sold at its next one, or, if there is none, at its last close.
4. MONEY: five places of 200 USD, no borrowing, one position a coin. When more coins ask in one hour than places are free: the largest payment first, then
   the alphabet. A coin without a place waits for a new payment at the line.
5. COSTS: 0.25 percent of the 200 USD for a purchase with its sale; 0.50 when the volume of rule 2 is under 5 million USD.
6. THE MARK. Trades bought in the same hour are one case. PASS only if all four hold: at least 30 cases; the average case 2.5 standard errors or more above
   zero; the average above zero without the coin that brought most; January and February, by the hour of the purchase, each above zero. Anything else closes the idea for good: no second
   period, no changed number.
7. Two programs, the second written from these words by an independent worker, must give the same trades before a result is told. A row of 2027 is read
   only after both have agreed on the watch's rows and on made-up ones.
8. A pass gives no right to trade: it is one result of two months, told to him with what it would mean for 1,000 USD. Whether he may use the venue from
   where he lives is his question of law.
9. KP-043's rule was fixed on 2026-12-23 and is not touched by this; for any rule made after the count these days are spent.

WHAT DECEMBER SAYS, with exactly this rule on the watch's 30 coins (37 days, a look at spent rows): 31 trades, 17 above zero, +2.04 percent a case (standard
error 2.15), +127 USD in all. ONE TRADE MAKES IT: INIT, bought on 2026-12-21 at 22:00 and held for 104 hours, brought 102 of the 127 USD; the other thirty
together 25. Without INIT 16 trades bring +40 USD, and that is price, not payment: the payments were 0.14 percent a trade, half of the costs. The worst
trade lost 18.4 percent. This is weaker than what he was told in the morning (95 of 106 USD from INIT, chance 1 in 10), and he is told so.

ODDS. A case spreads by about 12 percent, so 200 cases would show only an average of 2.1 percent or more. The coordinator's estimate that it passes: about 1
in 30. Best case, if December's rate held for a year: about 1,250 USD on 1,000 USD; without its one big trade about 250.
