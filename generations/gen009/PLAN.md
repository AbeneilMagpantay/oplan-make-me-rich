# Generation 9 - PLAN version 3 (round 1: the premise study of the corner the kernel leaves out, KP-036), stage 1c, written 2026-12-06 before any bar of the study's arenas is read for a reading (version 1: commit 55fcec1)

## 1. Purpose and order

- What: a premise study on DEV only of the one corner of the stored Binance USD-M data the kernel leaves out by
  construction: ARENA A, contracts from their 7th to their 90th day after their first active bar (the kernel seasons
  a contract for 90 days before it can be a member of any unit), and ARENA B, contracts seasoned and active by the
  kernel's own rules and ranked 61 or below by the kernel's own ranking (the kernel's units stop at rank 60). Outside
  the sandbox and the ledger: the kernel's own activity, membership, funding-freshness, weight and engine functions
  called from outside (section 4); the books' signals are the study's own code (section 4, why).
- By whose decision: the human's words "continue go test it" (2026-12-06, about 02:45), read by the coordinator as
  the order for the one test that debate 01 proposed; KERNEL_PROPOSALS.md, the last entry (KP-036), whose rules bind
  this plan and are not loosened anywhere below. Generation 9, round 1. This is STAGE 1 (plan, code, synthetic tests,
  the harness check on the kernel's own top30 unit, and the count-only membership script of R2). STAGE 2 (the
  readings) is ordered by the coordinator after this plan, the coordinator's rulings (section 12) and the code are
  committed and on the remote.
- What a pass would mean: at least two hypotheses clear S0 to S6 (section 9) and the coordinator's reading (S7)
  finds them worth the next step. That would be a reason to put a proposal to the human, with its price: a new unit,
  a gate that can credit recent entrants (G6 as built leaves out names that entered less than k hours before,
  CONSTITUTION.md 541-544), both calibrations, a counted trial, the forward days and the terms of the archive. Each
  is his decision (decision 26). It would NOT be a rule to trade, a counted trial, or evidence about VAL.
- What a fail would mean: fewer than two hypotheses clear S0 to S6, and the corner is CLOSED FOR GOOD (KP-036); with
  it nothing free is left to measure in these data.
- The base rate, plainly: 87 ideas were screened or scored in this project and none passed; ranks 31 to 60 read a
  mean of -0.106 over twelve weekly rules at 12.5 bps (generations/gen004/PLAN.md, round 1). The cost rate here is
  30 bps per side, and at that rate the turnover of a weekly book takes most of what earlier books showed before
  costs (section 8, bar check). My expectation, recorded before any reading: no hypothesis clears S0 to S6.

## 2. What is read, and what is never read

- DEV only: bar open times 2019-09-08 (the store's first bar) to 2022-06-30 23:00 UTC; funding settlements whose
  visible_from bar (the settlement hour) is at or before 2022-06-30 23:00; mark bars to the same hour. Bars before
  2020-01-01 are warm-up and membership input only.
- The store only (data/klines, data/funding, data/mark_klines through the kernel's own loader
  omr.datasets.load_raw(..., upto="dev_end"), which hashes each stored file against the manifest and slices it at the
  DEV ceiling before it returns; the study's loader (g9_panel.load_table) then cuts again at the same bar, counts any
  row after it, and refuses (raises) if the kernel's loader ever returned one: section 7). data/symbols.json is read
  only through the kernel's omr.universe.load_symbols (hash-pinned) for the class of each name and its `until`.
  Nothing is fetched; no network request of any kind.
- Fields the books read: hourly close and open (returns and the engine), high and low (the engine's liquidation
  fallback), trades (activity), quote_volume (the kernel's membership score only), funding rate and interval (the
  engine and the freshness rule), mark open/high/low (the engine's liquidation check). No book reads volume,
  taker-buy volume, index or mark close as a signal.
- Never read: anything dated after 2022-06-30 23:00 UTC; ledger/returns/, ledger/trials/; no call that could write
  to ledger/val_access_log.jsonl (no ceiling other than "dev_end" is named in any study file; a test checks the
  source text); notes/gen009_hypotheses_gemini.md (the second assistant's hypotheses are written blind; so are mine)
  was not read in stage 1; I read it in stage 1b, on the coordinator's word, after my own list was committed
  (55fcec1), to implement its hypothesis 1 as G1.
- In stage 1 no return, price or signal value of an arena contract was computed, printed or kept. The membership
  code read every crypto perpetual's activity (trades > 0, quote volume) under the DEV ceiling, through the kernel's
  omr.universe.activity_of, for membership and its counts only (R2's exception); the harness check read the DEV bars
  of the kernel's own top30 unit (R3).

## 3. The two arenas, exactly (studies/kp036/g9_panel.py)

### 3.1 Common rules

- The grid: hourly bars from 2019-09-01 00:00 (before the store's first bar, 2019-09-08; g9_panel.GRID_START) to
  2022-06-30 23:00 UTC. A row's decision is taken at its close and executed at the next open (the kernel's engine).
  The kernel's membership (arena B, top30) is still computed from 2019-12-31 00:00 (UNIVERSE_START), exactly as the
  kernel's base run, so no month before 2020-04 is known and those books are flat before then. The earlier grid
  start only gives arena A its contracts' first weeks (decision rows exist from 2019-09-01 23:00) and gives the stale
  copy (W[t - 720 h]) rows to read 30 days before DEV. In practice the stale copy's first month is flat: what it
  reads, the books of December 2019, is flat (arena B and top30 have no known month; arena A had at most 2 names in
  2019H2, under its minimum of 4).
- FIRST ACTIVE BAR: the kernel's own definition (omr.universe.activity_of): the first stored bar of the name that is
  present (not a gap row) and has trades > 0, after the kernel's `until` cut for reused names (none applies in DEV).
- USABLE BAR (the kernel's S3, omr.universe.usable_of): active, or present with zero trades while the run of
  non-active bars ending there is at most 24. Delisting padding therefore drops out after 24 zero-trade bars; a
  position held into a bar that is not usable is closed by the kernel's engine at the frozen last close with the
  normal cost (engine rule C1). Nothing of this is reimplemented.
- FRESH FUNDING (the kernel's R2, omr.universe.funding_fresh): the latest settlement visible at the row is at most
  2 x min(its interval, 8) hours old. A contract-month without funding data therefore takes no position: from at
  most 16 hours after its last settlement it is out of play at every row until a new settlement is visible. ICPUSDT,
  whose DEV settlements sit in a folder the kernel does not read (notes/kp015_build_evidence.md 91-92), is never in
  play; TLMUSDT is out in 2022-03.
- TRADABLE at row t: usable bar at t AND fresh funding at t (the kernel's in-play rule without its unit membership).
- THE WEEKLY DECISION: every Sunday 23:00 UTC row d from 2019-12-29 23:00 to 2022-06-26 23:00 (131 decisions whose
  week overlaps DEV). The engine starts FLAT at 2020-01-01 00:00 with equity 1 and executes there the weight of the
  row before, 2019-12-31 23:00, which holds the 2019-12-29 decision's target; so the first entry and its cost fall
  inside DEV (the kernel's own convention: Blocked.run executes W[s - 1] at s = DEV start). This is the
  kernel's own weekly schedule (a weekly series visible at the bar that opens Sunday 23:00, traded at the Monday
  00:00 open; LANGUAGE.md section 10).
- MEMBERSHIP IS FIXED AT THE DECISION: a name is in a book's cross-section for the week that follows decision d if it
  is a member of the arena at d (3.2, 3.3), tradable at d, and its signal inputs are known at d (section 8). Its target
  weight is set at d and held until the next decision. A name that stops being tradable during the week gets weight 0
  from that row and stays at 0 until the next decision (no re-entry inside the week; the kernel's engine closes it at
  its next usable open, or at the frozen last close when its bar stops being usable). Nobody else's weight is changed
  when a name drops: the gross falls below 1 for the rest of the week (question 5).
- MINIMUM CROSS-SECTION (version 2, the coordinator's ruling 1). RANK books (H4, G1 and the rank controls) need at
  least 10 names in the cross-section in every arena (the kernel's UNIVERSE_MIN_CS): this study is not looser than
  the kernel on what a cross-section is. BASKET books need at least 4 names in arena A (H3, H5) and 10 elsewhere (H1,
  the basket controls). Below its minimum the whole book (hedge legs included) is FLAT for that week. Four is the
  largest minimum under which arena A's basket books stay under the 10% tripwire (13 of 131 decisions; five would
  give 15, 11.5%); it was taken from the membership count of section 3.4 and not from any return.
- THE CONCENTRATION FACTOR (ruling 1b): every basket book, built at gross 1 and passed through the kernel's weight
  rule, is then multiplied WHOLE (basket legs and hedge legs) by min(1, k / 10), k = the number of arena names in its
  cross-section at the decision. No contract ever carries more than it would in a basket of ten (0.05 of equity), and
  a thin week is a small book, not a concentrated one. In arena B and in the controls k is always at least 10, so the
  factor is 1 there.
- No liquidity floor beyond the kernel's ACTIVE rule (active on at least 95% of the 720 hours before the month, which
  arena B inherits; arena A has none, since a new contract cannot meet a 30-day rule). Reasons: the account is about
  1,000 USD, so capacity does not bind; cost is answered by the second reading at 60 bps; a floor set now would be
  set without data and one set later would be set on data (question 9).

### 3.2 Arena A: contracts in their 7th to 90th day

- A name is in arena A at decision row d when it is a crypto perpetual of the kernel's symbol table and
  168 <= (d - F) / 1 hour < 2160, where F is its arena-A first active bar (below): at least 7 days and less than 90
  days of history at the decision, and so, with a lookback of 168 hours, every input bar of the signal lies at or
  after F.
- F is the kernel's first active bar of the name, with two corrections from the record, fixed now:
  - RENAMES (a rename is not a listing; KP-036). The fixed list, taken from notes/kp015_tables_v2.txt lines 107-112
    (name-change successions verified by folders and dates), the entries that fall inside DEV:
      LENDUSDT (last active 2020-10)  ->  AAVEUSDT (first active 2020-10)
      BTTUSDT  (last active 2022-01)  ->  1000BTTCUSDT (first active 2022-01)
    A successor's F is its predecessor's F (so AAVEUSDT and 1000BTTCUSDT are not new listings), and a name is in
    arena A only at rows at or after its OWN first active bar: a successor holds at most what is left of its
    predecessor's 90 days (1000BTTCUSDT: nothing; AAVEUSDT: the last days of LENDUSDT's 90, section 3.4). The list's later
    entries (from 2022-09 on) are outside DEV and are not used. The successor is its own series for the engine and
    for arena B (the kernel's own rule: "Renamed contracts are NOT merged", omr/universe.py line 18).
  - RELISTINGS. A name whose activity returns after 7 or more consecutive days without an active bar (the kernel's
    B4 gap) is NOT a new listing for arena A: F stays its first active bar (proposed; question 4). The record names
    the relisted names (CTK, CVC, CVX, ICP, LIT, MAVIA, MDT, SLP, TLM; notes/kp015_tables_v2.txt 101-103) but not
    whether any relisting falls inside DEV; the rule needs no list.
- 1000-PREFIXED names inside DEV (1000SHIBUSDT, 1000XECUSDT, 1000BTTCUSDT): a prefix is a price multiplier and
  changes no return or ratio the books read. 1000BTTCUSDT is a rename (above); 1000SHIBUSDT and 1000XECUSDT have no
  predecessor in the record's list and are listings.
- Reused names (NU, ANT, MDT by TradFi perpetuals) and index contracts: the kernel's symbol table classes them; only
  crypto_perpetual names can be members; no reuse falls inside DEV.

### 3.3 Arena B: seasoned and active, ranked 61 or below

- The kernel's own membership, computed once by omr.universe.membership over the activity of every crypto perpetual
  restricted to bars from 2019-12-31 00:00 to 2022-06-30 23:00 (exactly the membership of the kernel's base run on
  DEV; omr/upipeline.py Blocked.__init__). For each month start m: eligible = crypto_perpetual, seasoned (first
  active bar at least 90 days before m, no run of 7 or more days without an active bar in the 90 days before m) and
  active (95% of the 720 hours before m); ranked by the median daily quote volume over the 90 days before m.
- Arena B in month m = ranks 61 and below of that ranking (ranked[60:]). The month exists for arena B when it has
  at least 10 such names (the kernel's UNIVERSE_MIN_MEMBERS); otherwise the book is flat that month.
- The membership in force at row t is that of the month containing t + 1 hour (the kernel's rule).
- Arena B's SPAN: from 00:00 of the first day of its first month with at least 10 members (from the count of R2,
  section 3.4) to 2022-06-30 23:00. Its Sharpe, average net and yearly items are read over the span (section 9).

### 3.4 The membership counts (R2's exception; studies/kp036/g9_counts.py, studies/kp036/g9_counts_stage1.json)

Run in stage 1 (`.venv\Scripts\python.exe -I studies\kp036\g9_counts.py`, 13 to 24 s): 152 crypto perpetuals with an
active bar on DEV; rows after the cut that reached the loader: 0 (klines and funding). Of the klines only trades,
is_gap and quote_volume were kept, of the funding only settlement hours and intervals.

- ARENA B. Eligible names and ranks 61 and below by month: 2021-02 69 / 9; 2021-03 76 / 16; 2021-06 91 / 31; 2021-12
  121 / 61; 2022-06 131 / 71 (none before 2021-02). FIRST MONTH WITH AT LEAST 10 MEMBERS: 2021-03. Its span: 2021-03-01
  00:00 to 2022-06-30 23:00, 487 days. ITS FLOOR: 1.5 x sqrt(912 / 487) = 2.053. 70 weekly decisions fall in the
  span (2021-02-28 23:00, executed 2021-03-01 00:00, to 2022-06-26 23:00); tradable members per decision: mean 50.7,
  min 16, max 71; NONE under 10. Distinct arena-B names: 2021H1 53, 2021H2 84, 2022H1 89.
- ARENA A. Distinct names in arena A (by first active bar; renames and relistings as 3.2): 2019H2 2, 2020H1 27,
  2020H2 55, 2021H1 54, 2021H2 28, 2022H1 23. 1000SHIBUSDT (2021H1, H2) and 1000XECUSDT (2021H2) enter as listings;
  1000BTTCUSDT never enters (rename of BTTUSDT); AAVEUSDT enters only for the last days of LENDUSDT's 90 (its age is
  LENDUSDT's). Tradable arena-A names per weekly decision (131 DEV decisions, 2019-12-29 23:00 to 2022-06-26 23:00):
  2020 mean 15.8 (min 0, max 32), 2021 mean 12.9 (min 3, max 28), 2022H1 mean 7.3 (min 5, max 10).
  DECISIONS WITH FEWER THAN 10: 59 of 131 (45.0%; 2019 1, 2020 17, 2021 16, 2022 25 of 26). Fewer than 8: 41 (31.3%);
  7: 26 (19.8%); 6: 21 (16.0%); 5: 15 (11.5%); 4: 13 (9.9%); 3: 9 (6.9%). A clean window of 134, 168 or 202 hours
  removes no further decision (every arena-A name is at least 168 hours old by definition).
- TOP30 (the controls). Under 10 names (top30 except BTC and ETH) at 22 of 131 decisions, all before 2020-05-31 (the
  kernel's first top30 unit is 2020-05): the controls are flat in DEV's first five months.
- BTC and ETH: tradable with a clean 168-hour window at all 131 decisions.

What follows from it: under the plan's minimum of 10, EVERY arena-A book trips the tripwire (45% against 10%), and S3's
2022 row would rest on one decision of 26. This is put to the coordinator before any reading (question 1).

## 4. The evaluator (studies/kp036/g9_eval.py)

- THE ENGINE: the kernel's universe engine, called as omr.engine.run_block_u (the function behind run_u and
  run_arrays_u, with the gross funding paid and received; the same numba core the kernel's
  Blocked.run_targets calls block by block), called from outside on whole-span arrays built by the study for the
  book's names: open, close, usable flag av (the kernel's S3 through omr.universe.activity_of), the liquidation
  ratios (omr.datasets.liquidation_ratios: mark low/open and high/open, last-price fallback), and funding_rate (the
  rate settled at that bar's open, else 0, from omr.datasets.align_to_grid; exactly the kernel's FullPanel column).
  Targets: row j executes the weight decided at row j - 1 (the kernel's Blocked.run). Rebalance band 0.01, trade-all
  rule, liquidation at 2.5% of gross, forced close of unusable bars: the engine's, untouched.
- THE WEIGHT RULE: the kernel's omr.upipeline.uweights (unknown -> 0, clip to [-1, 1], scale down to gross 1).
- COSTS: 30 bps per side (0.0030) on every name of a book; the second reading at 60 bps (0.0060) from the same
  weights, in a second engine run. The engine takes ONE rate per run, so the hedge legs in BTC and ETH pay the arena
  rate too (proposed; conservative; question 3). Controls on the kernel's top30 unit: question 2.
- FUNDING: as stored, paid and received through the engine at every settlement; no stress.
- GROSS at most 1 (every book is built at gross 1 at the decision); every book is dollar-neutral at the decision, and
  S1 reads its average net.
- WHAT IT RETURNS (the quantities the kernel's stage-1 line prints), at 30 and at 60 bps: DEV Sharpe after costs
  (omr.stats.sharpe of the engine's daily returns over the arena's span), PSR(0), total return, max drawdown, the
  yearly rows (omr.stats.per_year), the half-year rows for arena B, average net and average gross (run.net and
  run.gross over the span), direction changes on DEV (omr.pipeline.direction_changes, the kernel's activity count),
  rebalances, costs (sum of the engine's event costs), funding paid net, gross paid and gross received, liquidated.
- WHY THE SIGNALS ARE NOT KERNEL PROGRAMS: arena A's membership is set per row by a contract's age, which the
  kernel's monthly membership cannot express, and arena B's band (ranks 61 and below) is not one of the kernel's
  BANDS; feeding either through the kernel's interpreter would need a subclass that overrides the kernel's in-play
  computation, i.e. a patch in all but name. The study's signals are a few lines each (section 8), read only bars at
  or before the decision row, and are checked by the study's truncation test (section 7). Everything that turns
  weights into money is the kernel's.

## 5. The harness check (D3; studies/kp036/g9_harness.py, studies/kp036/g9_harness_stage1.json)

- Three registered weekly top30 programs of different construction, whose DEV readings were reproduced to the bit
  by the KP-029 study under the same kernel (combined d09812fdec752a17; generations/gen004/PLAN.md, version 2,
  validation table): gen003_w01_high_anchor, logged DEV Sharpe 1.557518; gen003_x09_state_continuation, 1.618957;
  gen004_t09_gain_chasing, 1.101843 (direction changes 1198, 1433, 980; rebalances 571, 636, 578; costs 0.3024,
  0.3138, 0.1669 as printed; years as printed).
- Path: the weights from the kernel's own interpreter on the kernel's own top30 unit (omr.upipeline.load_udata
  ("dev_end"), Blocked(ud, "top30").unit), then scored THROUGH THE STUDY'S PATH: the study's own loader and engine
  arrays for the unit's symbols (g9_panel, g9_eval), the kernel's engine at the kernel's top30 rate (12.5 bps), the
  study's readings. Also: the study's membership code (the same function that builds arena B, with band ranks 1 to
  30) must give the kernel's in-play mask exactly (fp.inplay()), and the kernel's own Blocked.run of the same weights
  is recorded beside it.
- Tolerance: the study's DEV Sharpe within 0.10 of the logged value for each program (KP-029's requirement); every
  difference is reported. Fixed now: any program outside 0.10, or an in-play mask that differs, and the study stops
  before stage 2 for a ruling.
- RESULT, stage 1 (`.venv\Scripts\python.exe -I studies\kp036\g9_harness.py`, about 80 s; memory read first: 4.1 to
  4.5 million KB physical, 10.1 million KB commit free; written to studies/kp036/g9_harness_stage1.json): PASS.

  | program | logged DEV Sharpe | study | study - logged | direction changes | rebalances | years (study = printed) |
  |---|---|---|---|---|---|---|
  | gen003_w01_high_anchor | 1.557518 | 1.5575183 | +3.1e-07 | 1198 = 1198 | 571 = 571 | 3.721 / 1.831 / -2.093 |
  | gen003_x09_state_continuation | 1.618957 | 1.6189569 | -7.9e-08 | 1433 = 1433 | 636 = 636 | 2.312 / 1.532 / 1.025 |
  | gen004_t09_gain_chasing | 1.101843 | 1.1018434 | +4.4e-07 | 980 = 980 | 578 = 578 | 0.743 / 2.325 / -0.926 |

  The differences are the rounding of the logged six decimals. Average gross (0.855, 0.855, 0.853) and costs (0.3024,
  0.3138, 0.1669) equal the printed numbers; gross funding paid and received equal the logged values to six decimals.
  The study's top30 in-play mask (the same code that builds arena B) equals the kernel's Blocked.inplay() and the
  kernel's inplay_matrix on every row and column. The study's whole-span engine run is bit-identical to the kernel's
  own block-by-block Blocked.run for the first two programs; for gain_chasing its equity differs by at most 2.9e-15
  from 2021-02-22 13:00 on (DEV Sharpe by 1.1e-15): the order of floating-point additions when a block carries a
  residual position, nothing else.

## 6. The tripwire

- Before any evaluation, g9_run.py --coverage counts, for every registered book at its default, the weekly decisions
  of its arena's span at which the book would have no cross-section (fewer names than the book's minimum of 3.1 that
  are arena members, tradable and with known inputs at the decision: 10 for rank books, 4 for arena A's basket books,
  10 for the other basket books), from masks only (membership, usable, funding fresh, the window of known bars; no
  value). Above 10% of the span's decisions for any registered default: STOP, every evaluation is
  refused, and the counts go to the coordinator for a ruling (RESEARCH_PLAYBOOK 9; KP-036).
- Arena A's span is all of DEV (131 decisions, S3 as it stands); arena B's span starts at its first month with at
  least 10 members (section 3.4).
- A decision counts as without a cross-section when fewer than the arena's minimum of names are members, tradable and
  (rank books) have a clean window at the decision, or (basket books) BTC or ETH is not tradable or (H1, H3) has no
  clean window. Controls are not registered books and do not set the tripwire.
- Forecast from the count of section 3.4 (version 1, the same masks): arena-B books (H1, H4) 0 of 70; arena-A books
  (H2, H3, H5) 59 of 131 at a minimum of 10, so as first written the tripwire would STOP the study. Question 1.
- FORECAST UNDER THE RULED MINIMUMS (version 2; g9_counts.py, by the runner's own count g9_signals.coverage, masks
  only; studies/kp036/g9_counts_stage1.json, "tripwire_registered_defaults_stage1b"):

  | registered default | arena | minimum | decisions of the span | without a cross-section | share | names mean / min |
  |---|---|---|---|---|---|---|
  | H1 b_tier_catchup | B | 10 | 70 | 0 | 0.000 | 50.7 / 16 |
  | G1 b_frog_in_the_pan | B | 10 | 70 | 0 | 0.000 | 50.7 / 16 |
  | H3 a_listing_catchup | A | 4 | 131 | 13 | 0.099 | 12.8 / 0 |
  | H4 b_momentum | B | 10 | 70 | 0 | 0.000 | 50.7 / 16 |
  | H5 a_listing_short | A | 4 | 131 | 13 | 0.099 | 12.8 / 0 |

  Every registered default is under 10%; the tripwire is expected not to stop the study (stage 2's --coverage makes
  the binding count).

## 7. The DEV cut and the tests that prove it

- g9_panel.load_table(dataset, symbol): calls the kernel's load_raw(dataset, symbol, upto="dev_end", cache=False);
  then, before anything else touches the frame, drops every row whose visible_from bar is after 2022-06-30 23:00 and
  counts it; a count above 0 from the store raises (the kernel's loader must already have cut). Synthetic tests feed
  it a reader that returns rows after the cut: they are dropped (2022-06-30 23:00 kept, 2022-07-01 00:00 dropped,
  for klines, funding and mark), and strict mode raises.
- No study file names any ceiling but "dev_end" (a test reads the source text of every g9_*.py file for "val_end",
  "latest", "ValHandle", "omr.sandbox", "omr.evaluate", "val_access"; none may appear outside comments that forbid
  them).
- No look-ahead in membership: arena A and arena B membership and tradability at row t are unchanged when every row
  after t is altered or removed (synthetic, three cuts).
- The study's truncation test, run in stage 2 for EVERY evaluation before its reading is trusted (g9_eval.truncation
  _test): at six fixed cuts (decision rows 2020-08-16 23:00, 2021-04-11 23:00, 2021-12-19 23:00; 2020-12-13 22:00, an
  hour before one; mid-week 2021-08-18 13:00 and 2022-05-10 07:00), two random DEV hours (seed logged) and (version
  3, stage 1c) EVERY weekly decision row of DEV (131), every table is cut at the cut, membership, tradability,
  signals and weights are rebuilt, and the weights of every row up to the cut must equal the full run's bit for bit.
  Beside it, for every evaluation, THE ROW-LEVEL CHECK OF THE WEEKLY HOLD (g9_eval.hold_check, written apart from the
  books' code): the weight of every row is recomputed from the last decision's target and the tradability table cut
  at that row (and, for a stale copy, from that weight 720 rows earlier times tradability at the row), and must equal
  the full run's. A failure of either makes the run VOID (no reading, reported, not mended). The full form is used:
  on the made-up world (107 names) it took 50 to 58 s per evaluation (135 cuts, about 0.4 s each; the hold check
  0.2 s); on the real store the parts of a rebuild that read no price (the cut, the kernel's membership, the
  tradability masks of 152 names) took 0.15 to 0.41 s per cut, so a whole evaluation's test is estimated at about
  1.5 to 3 minutes, far under the 15 minutes at which the reduced form would have been used.
- The first DEV decision row (2019-12-29 23:00) lies before the kernel's UNIVERSE_START; a store cut there has no
  known month (as the full run has none before 2020-04): g9_panel.membership returns an empty membership for it.
- The synthetic tests (studies/kp036/g9_synthetic_tests.py; made-up worlds of 109 hourly series from 2019-09-08 to
  2022-07-05, rows after the cut included on purpose, served through the loader's reader argument; no stored table
  read): 66 of 66 checks pass at version 3 (47 at version 1, 57 at version 2; section 14 lists them).

## 8. The hypotheses

THE LIST (version 2, the coordinator's rulings): H1 (B, L), G1 (B, M), H3 (A, L), H4 (B, M), H5 (A, S), in that order
for the first readings and the follow-ups; G2 (B, its own class) only if the second assistant files it (below). H2 is
STRUCK. At most two per class: L holds H1 and H3, M holds G1 and H4, S holds H5.

Version 1's text (my five, ranked by my judgement): Classes: L (lead-lag of the less covered behind the most
covered: H1, H3), M (cross-sectional continuation from slow diffusion: H2, H4), S (short-sale constraints lifted by a
listing: H5). Every source below is REMEMBERED: no text was read in this stage (no network); the coordinator verifies
each and strikes what cannot be found. No sign, default or window was chosen from data; the lookback of every one of
my books is one week, the kernel's own weekly decision interval. G1 is the second assistant's, written blind and
admitted by the coordinator; its window is its own (28 days).

Shared construction. Decision weekly at the Sunday 23:00 row d (3.1). r_i(L) = ln(close_i[d] / close_i[d - L]), L in
hours, known only when every bar d - L .. d of the name is usable (the kernel's rule that a window must be clean).
Rank books: among the k names of the cross-section, z_i = rank_i - (k + 1) / 2 (ranks 1..k, ties by name order),
w_i = z_i / sum |z|: dollar-neutral, gross 1. Basket books: w = +/- 0.5 / k on each of the k arena names and -/+ 0.25 on
each of BTCUSDT and ETHUSDT (both must be tradable at d; if either is not, the book is flat that week): net 0, gross
1. Weights pass the kernel's uweights; then (version 2, ruling 1b) every basket book is multiplied whole by
min(1, k / 10); minimums as 3.1 (rank 10; basket 4 in arena A, 10 elsewhere). The STALE COPY of every book: W_stale[t] = W[t - 720 hours] on the same names,
set to 0 where the name is not tradable at t (S5). The two G5 CORNERS: every declared param at 0.8 x and at 1.2 x its
default (integers rounded), all inside the declared range (S6).

Bar check (RESEARCH_PLAYBOOK 8b, 8c). At the kernel's 12.5 bps, weekly top30 rank books cost 0.30 to 0.37 of equity
per unit of gross over DEV, about 0.13 a year (LESSONS 50, 54, 59); turnover is mostly the weekly re-ranking plus the
band rule's trade-all rebalances. At 30 bps the same turnover costs about 0.32 a year, at 60 bps about 0.64; arena
names are more volatile, so drift rebalances are more frequent (my estimate: up to 0.45 a year at 30 bps). On a
dollar-neutral rank book of such names with a volatility of 40 to 60% a year that is a drag of about 0.6 to 1.1 in
Sharpe units at 30 bps and twice that at 60 bps. Basket books turn over less (a full flip about half the weeks for
H1 and H3, entries and exits only for H5): drag about 0.4 to 0.8 at 30 bps for H1 and H3, 0.2 to 0.4 for H5. So a
book needs, before costs, about 1.5 + drag (arena A) or arena B's floor + drag, i.e. roughly 2.0 to 3.1 on DEV, and a
Sharpe before costs above about twice its drag for the 60 bps reading to stay above zero. Tier 1 and the live line
lie beyond: a true Sharpe after costs of about 2.0 passes end to end about half the time (LESSONS 83, upper bounds);
the live line needs an observed Sharpe of about 1.71 over VAL plus 60 days at M = 6. At the default deploy scale a
rule that passed everything would earn about 150 to 240 USD a year on 1,000 USD (LESSONS 84).

### H1 kp036_h1_b_tier_catchup (arena B; class L)

1. Arena B.
2. Rule: after a week in which BTC and ETH rose, long the arena-B basket and short BTC and ETH; after a week in which
   they fell, the reverse; decided weekly; net zero by construction (basket weights).
3. Signal: m = (r_BTC(L) + r_ETH(L)) / 2; side s = sign(m) (s = 0, flat, if m = 0 or either is unknown). Weights: arena
   names + s x 0.5 / k, BTCUSDT and ETHUSDT - s x 0.25. One param: L = 168 hours [134, 202].
4. Class L. Mechanism: news that moves the whole market is priced first in the most covered, most traded contracts
   and reaches the less covered ones with a delay, so a week's move of the large coins is partly still to come in
   the small ones the next week. The other side: holders and quoters of small contracts who reprice late; it
   persists where coverage and arbitrage capital per contract are thin, which is ranks 61 and below.
5. Direction and source (REMEMBERED): Lo, A. and MacKinlay, A.C. (1990), "When are contrarian profits due to stock
   market overreaction?", Review of Financial Studies 3(2): US stocks (NYSE-AMEX), 1962-1987, weekly returns of
   size-sorted portfolios: the returns of large-firm portfolios lead those of small-firm portfolios (the
   cross-autocorrelation of small on lagged large exceeds the reverse and the large portfolio's own); horizon one
   week. Chordia, T. and Swaminathan, B. (2000), "Trading volume and cross-autocorrelations in stock returns",
   Journal of Finance 55(2): US stocks 1963-1996, daily and weekly, high-volume portfolios lead low-volume ones. Hou,
   K. (2007), "Industry information diffusion and the lead-lag effect in stock returns", Review of Financial Studies
   20(4): big firms lead small firms within industries, weekly. For crypto I remember reports that bitcoin's moves
   lead other coins' at intraday horizons but cannot name a paper with certainty: none is cited. Colouring: I know
   DEV's alt seasons (early and late 2021) and the 2022H1 fall, in which small coins fell more; and I know that after
   DEV the small coins lagged bitcoin for long stretches without catching up (2023 and 2024), which colours against
   this sign. The sign is the equity papers'.
6. Nearest relatives: gen004_t01_btc_catchup (next30 -0.568, top30 -0.544: cross-sectional INSIDE ranks 31-60, long
   the slowest followers after BTC's last-day rise); gen003_x08_price_delay (next30 1.302; a level of delay, family
   seen). Not one of them: H1 is the tier against the market, a basket against BTC and ETH, which no logged run could
   build (generations/gen004/PLAN.md, version 1: "a lead from the top 30 to ranks 31 to 60 ... the tools cannot test
   it"). It is also a time-series rule on the sign of the market's week, close to the symmetric timing of generation
   6 in unit core (closed); the difference is that the bet is the spread of the small tier over BTC and ETH, not the
   market.
7. Control: the same rule on the kernel's top30 unit: the top30 members tradable at d except BTCUSDT and ETHUSDT as
   the basket, BTC and ETH as the hedge (shared with H3's control: one evaluation).
8. Against it: any screen item failing; in particular H1 minus its control under 1.000 (S4: the small tier lags no
   more than the large alts do), or a stale copy at half or more (S5). Regime exposure: the book is net long the
   small tier's excess beta after up-weeks and net short it after down-weeks, so it carries part of the time-series
   momentum of the market at a weekly horizon (2020-21 continuation: helps; 2022H1: helps while the fall lasts) and
   loses in V-shaped turns (one week down, the next week the small coins rebound hardest). Expected: fails, at S2.

### H2 kp036_h2_a_listing_momentum (arena A; class M) - STRUCK (version 2, ruling 1a)

STRUCK before any reading: a ranking needs at least 10 names (the kernel's UNIVERSE_MIN_CS), and arena A has fewer at
59 of 131 decisions (45%) and at all but one decision of 2022H1 (section 3.4): no ranking can be read in arena A. Its
code stays in g9_signals.py (the synthetic tests use it to show a rank book is flat below 10); the runner refuses it.
Its text, as registered:

1. Arena A.
2. Rule: among contracts in their 7th to 90th day, long the past week's winners and short its losers by rank;
   decided weekly; dollar-neutral rank weights.
3. Signal: r_i(L), ranked across arena A's cross-section. One param: L = 168 hours [134, 202].
4. Class M. Mechanism: a newly listed contract has no trading history, few followers and an investor base that is
   still forming; information about it diffuses slowly, so prices underreact and a week's move continues into the
   next. The other side: early holders and market makers who reprice late; it persists while coverage is thin, which
   is the first weeks after a listing.
5. Direction and source (REMEMBERED): Liu, Y., Tsyvinski, A. and Wu, X. (2022), "Common risk factors in
   cryptocurrency", Journal of Finance 77(2): coins of CoinMarketCap with market capitalisation above about 1 million
   USD, 2014 to 2018 (later versions to 2020), weekly: a cross-sectional momentum factor on past one- to four-week
   returns earns significant positive returns (continuation; horizon one week). Hong, H., Lim, T. and Stein, J.
   (2000), "Bad news travels slowly: size, analyst coverage, and the profitability of momentum strategies", Journal
   of Finance 55(1): US stocks 1976-1996: momentum is stronger where analyst coverage is low, controlling for size.
   Colouring: I know the next30 reading of week_continuation (-0.314, generations/gen004/PLAN.md) and that
   continuation books earned in 2020 and 2021 and lost in 2022H1 (LESSONS 82); after DEV, new listings were often
   said to pump and then fade (remembered, unverified), which colours toward reversal. The sign is the papers'.
6. Nearest relatives: gen003_week_continuation (top30 0.836, next30 -0.314), gen003_multiweek_momentum, gen002
   resid_momentum (top30). Not one of them: no logged run ever held a contract younger than 90 days; the mechanism
   (no history, no coverage) is the arena's own.
7. Control: the same rule on the kernel's top30 unit (shared with H4's control: one evaluation). It is a relative of
   week_continuation and is read only as a control.
8. Against it: any screen item failing; S4 (no better than the same rule on top30); S3's 2022H1 row (continuation
   books lost in 2022H1 in this project's record). Expected: fails, at S2 or S3.

### H3 kp036_h3_a_listing_catchup (arena A; class L)

1. Arena A.
2. Rule: H1's rule with arena A's basket: after BTC and ETH rose over the week, long the new contracts and short BTC
   and ETH; after they fell, the reverse; weekly; net zero.
3. Signal: as H1 (m, s), basket = arena A's cross-section. One param: L = 168 hours [134, 202].
4. Class L. Mechanism: as H1; the delay should be longest where a contract has the least history and the fewest
   arbitrageurs, which is a contract's first weeks.
5. Direction and source (REMEMBERED): as H1 (Lo and MacKinlay 1990; Chordia and Swaminathan 2000; Hou 2007), and
   Hou, K. and Moskowitz, T. (2005), "Market frictions, price delay, and the cross-section of expected returns",
   Review of Financial Studies 18(3): US stocks 1964-2001; the delay with which prices respond to market news is
   largest for small, neglected, less visible firms. No source measures new listings as such. Colouring as H1; in
   addition I remember new listings of 2021 that rallied far beyond the market (remembered, unverified).
6. Nearest relatives: as H1. Not one of them: as H1, and no logged run held a contract younger than 90 days.
7. Control: H1's control (the same rule on top30; one evaluation for both).
8. Against it: as H1. Expected: fails, at S2.

### H4 kp036_h4_b_momentum (arena B; class M)

1. Arena B.
2. Rule: H2's rule in arena B: long the past week's winners and short its losers among ranks 61 and below; weekly;
   dollar-neutral rank weights.
3. Signal: r_i(L), ranked across arena B's cross-section. One param: L = 168 hours [134, 202].
4. Class M. Mechanism: as H2; the less traded the contract, the thinner the coverage and the slower the diffusion.
5. Direction and source (REMEMBERED): Liu, Tsyvinski and Wu (2022), above: their universe is dominated by small coins,
   which is where ranks 61 and below sit. Against: Zaremba, A., Bilgin, M., Long, H., Mercik, A. and Szczygielski,
   J. (2021), "Up or down? Short-term reversal, momentum, and liquidity effects in cryptocurrency markets",
   International Review of Financial Analysis 78: at a DAILY horizon, short-term reversal among small and illiquid
   coins; my horizon is a week, where LTW report continuation. Colouring as H2, and more: ranks 31-60 read -0.314 for
   week continuation (known), and arena B lies next to them.
6. Nearest relatives: as H2; gen003_week_continuation's next30 reading is the nearest measured number. Not one of
   them: ranks 61 and below were never read.
7. Control: H2's control (one evaluation).
8. Against it: any screen item failing; S4; 2022H1. Expected: fails, at S2 or S3.

### H5 kp036_h5_a_listing_short (arena A; class S)

1. Arena A.
2. Rule: short every contract in its 7th to 90th day, equally, and hold BTC and ETH long against it; decided weekly
   (the basket changes as contracts enter and leave the arena); net zero at the default.
3. Signal: none beyond membership (event time). Weights: arena names - 0.5 / k each, BTCUSDT and ETHUSDT + h x 0.25
   each, then the kernel's uweights (gross scaled to 1 when h > 1). One param: h, the hedge ratio, h = 1.0 [0.8, 1.2]
   (net -0.10 and +0.09 at the corners, inside S1).
4. Class S. Mechanism: before a contract is listed, the coin is hard to short for most traders, so its price
   reflects the optimists; the perpetual lets pessimists sell, and the price falls toward the average opinion as
   they enter over the following weeks. The other side: the optimists and the early holders; it should end once
   short capital has arrived, which is why the arena stops at 90 days and why the stale copy (short contracts aged
   37 to 120 days) should earn less.
5. Direction and source (REMEMBERED): Miller, E. (1977), "Risk, uncertainty, and divergence of opinion", Journal of
   Finance 32(4) (theory: with short-sale constraints prices reflect the optimists). Danielsen, B. and Sorescu, S.
   (2001), "Why do option introductions depress stock prices? A study of diminishing short sale constraints",
   Journal of Financial and Quantitative Analysis 36(4): US stocks, option listings 1981-1995, negative abnormal
   returns after the listing, larger where short-sale constraints had bound more; horizon days to weeks. Hale, G.,
   Krishnamurthy, A., Kudlyak, M. and Shultz, P. (2018), "How futures trading changed bitcoin prices", Federal
   Reserve Bank of San Francisco Economic Letter 2018-12: bitcoin's price peaked on the day CME futures began (2017-12)
   and fell after, consistent with pessimists entering. Colouring: I remember DEV listings of 2021 that rose for
   months after listing, and post-DEV listings that fell steadily after listing (both remembered, unverified).
6. Nearest relatives: none logged (no run held a contract younger than 90 days). It is a near relative of a steady
   drift, which S5 is built to refuse; it is registered because the mechanism predicts the fall in the first weeks.
7. Control: the same rule on the kernel's top30 unit: short the top30 members tradable at d except BTC and ETH,
   equally, long BTC and ETH (the plain spread of seasoned alts against BTC and ETH).
8. Against it: any screen item failing; S5 above all (a drift that a copy lagged 30 days earns as well). Regime
   exposure: short the alts' excess beta in every week: loses in alt seasons (2021H1), earns in 2022H1. Expected:
   fails, at S2 or S3.

### G1 kp036_g1_b_frog_in_the_pan (arena B; class M) - the second assistant's hypothesis 1 (version 2)

Registered exactly as written in notes/gen009_hypotheses_gemini.md, "Hypothesis 1: Continuous-Information Momentum
('Frog in the Pan')" (committed in 55fcec1): its rule, signal, direction, default, source (Da, Gurun and Warachka 2014,
Review of Financial Studies; found by the coordinator), relatives, control and falsifier are that file's, and that
file is the registration. Admitted by the coordinator as G1, with two changes he ruled: the minimum is 10 names
(ruling 1a), not the file's "fewer than two"; corners L = 22 and L = 34 days. Code: g9_signals.frog_weights.

- Arena B; decided weekly at the Sunday 23:00 row d; held until the next decision under 3.1's rules; one param L = 28
  days, range [14, 56] (the file's); corners 22 and 34 days (0.8 and 1.2 x 28, rounded); stale copy W[t - 720 h];
  control C-G1, the same rule on the kernel's top30 unit (all top30 members, BTC and ETH included, as in C-M).
- My implementation choices where the file leaves one (the meaning of LANGUAGE.md taken each time):
  1. THE DAILY BAR. dc = the daily close of LANGUAGE.md's `daily` timeframe: UTC days 00:00 to 23:00, the close of the
     23:00 bar, known only when the day's bin is complete with every hour known (usable), visible from the 23:00 bar.
     The file writes `tf_last(close)`; LANGUAGE.md's tf_last takes a dimensionless series only, so its plain meaning,
     the daily close, is used. The decision at Sunday 23:00 therefore sees that Sunday's daily bar.
  2. VALID. A name has a valid score at d when it is an arena-B member at d, tradable at d, and all 24 (L + 1) hours of
     the decision's day and the L days before it are usable (R_L = ret(dc, L) needs dc on rows t - L .. t, and r_d on
     the same rows: LANGUAGE.md's window rule). At the default the window covers 696 hours (rows d - 695 .. d; 695
     is the parameter passed to the clean-window test).
  3. RETURNS. r_d = dc_t / dc_(t-1) - 1 and R_L = dc_t / dc_(t-L) - 1 (LANGUAGE.md's `ret`, simple returns); agree =
     (number of r_d > 0 minus number of r_d < 0) / L over the last L daily returns (a zero return counts in neither);
     continuity = max(0, sign(R_L) x agree); sign(0) = 0.
  4. WHAT cs_rank RETURNS. The file's `(cs_rank(R_L) - 0.5)` is a centred rank on a [0, 1] scale. LANGUAGE.md's
     cs_rank is the average rank mapped onto [-1, 1] (omr/interp.py: 2 (r - 1) / (k - 1) - 1), which is twice that
     centred rank. I implement raw = 0.5 x cs_rank(R_L) x continuity = (u - 0.5) x continuity, u = (r - 1) / (k - 1);
     after cs_scale the factor 0.5 changes nothing. Read literally, LANGUAGE.md's cs_rank minus 0.5 would give a
     continuous winner below the 75th percentile a negative raw score, against the file's stated direction ("long
     continuous winners, short continuous losers"); that reading is not used.
  5. TIES. Average ranks (LANGUAGE.md's "average rank"; pandas method "average", as the kernel).
  6. cs_demean and cs_scale over the valid names only (the kernel's in-play cross-section), with the kernel's
     sequential sums in name order. As the file's formula says, a valid name whose continuity is 0 still gets the
     weight -mean(raw) / sum |demeaned| after the demeaning; it is not forced to 0.
  7. The book is flat when fewer than 10 names are valid (ruling 1a) or when sum |cs_demean(raw)| = 0 (the file's
     own condition); the weights then pass the kernel's uweights (gross 1, net 0 at the decision).
- A note from the synthetic tests (stage 1b, made-up data only): a 28-day window also picks up a name's own average
  drift where drift persists for months (a level premium); in made-up worlds whose null kept each name's mean, G1 read
  5.9 and 7.5. On DEV that is what S5's stale copy is there to catch.

### G2 (the second assistant's hypothesis 2, re-filed for arena B) - DOES NOT EXIST

Its hypothesis 2 (a ranking in arena A) is unreadable by ruling 1a; the coordinator allowed it to re-file the same
signal, direction and default for arena B in notes/gen009_hypotheses_gemini_2.md before the freeze. Checked ONCE, as
ordered, at the end of stage 1b (2026-12-06 04:24 +08:00): the file did not exist. So G2 does not exist; nothing was
waited for, and the list is H1, G1, H3, H4, H5.

### Considered, not registered

- Funding or premium books in either arena (the crowded side pays; the perpetual's premium over its index): the
  top30 funding and premium contrarian forms are closed (LESSONS 27, 34), KP-017 binds funding books, and a carry book
  is a premium the human rejected (decision 10) and a steady drift S5 refuses.
- Liquidity-provision reversal conditioned on price impact or volume (Campbell, Grossman and Wang 1993; Nagel 2012):
  the family of gen004_t02_impact_reversal (next30 1.259, known: "family seen"); its mirror readings are known too.
- High-volume return premium or attention (Gervais, Kaniel and Mingelgrin 2001; Barber and Odean 2008): the two
  sources give opposite signs at this horizon, and gen002_activity_fade's next30 reading (-0.332) is known.
- MAX or lottery demand: the crypto evidence I remember gives both signs; jump_continuation's next30 reading (-0.820)
  is known.
- Taker-flow books: closed in top30 and failed in generation 8; DEV's top30 flow readings (-2.514) are known.
- Level characteristics (illiquidity, idiosyncratic volatility, size): persistent, so a copy lagged 30 days holds the
  same tilt (S5).

## 9. The screen (KP-036; S0 to S7 of generations/gen006/PLAN.md lines 70 to 83, verbatim, then the adaptations)

Verbatim:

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

As applied here (KP-036; nothing looser):
- S0: the book's weights have at least 20 direction changes on DEV (omr.pipeline.direction_changes, the kernel's
  count) and the 30 bps run is not liquidated; the study's truncation test and the row-level hold check (section 7)
  pass (the kernel's stage-1 self-checks cannot run on a book that is not a kernel program; these are their
  stand-in; a run that fails either is VOID and has no reading).
- S1: |avg net| <= 0.200 over the arena's span (arena A: DEV; arena B: its span), at 30 bps.
- S2: the 30 bps DEV Sharpe >= 1.500 (arena A) or >= arena B's floor 1.5 x sqrt(912 / days of its span) (computed
  from the count, section 3.4), AND the 60 bps Sharpe of the same weights > 0.000. Both at three decimals.
- S3: arena A: the Sharpe of the 2020, 2021 and 2022 (= 2022H1) rows each > 0.000 at 30 bps. Arena B: the Sharpe of
  2021H1, 2021H2 and 2022H1 each > 0.000 at 30 bps. A missing row fails.
- S4: the idea's 30 bps Sharpe minus its control's Sharpe >= 1.000; the control is the same rule on the kernel's
  top30 unit (section 8), read over the same span as the idea (arena B: B's span), at the cost rate the coordinator
  rules (question 2).
- S5: the stale copy's 30 bps Sharpe < 0.5 x the idea's 30 bps Sharpe.
- S6: both corners' 30 bps Sharpes > 0.000.
- S7: the coordinator's reading.
- The corner as a whole: if fewer than two hypotheses clear S0 to S6, the corner is closed for good.

Corners and stale copies, per hypothesis:

| hypothesis | 0.8 corner | 1.2 corner | stale copy |
|---|---|---|---|
| H1 b_tier_catchup | L = 134 h | L = 202 h | W[t - 720 h] |
| G1 b_frog_in_the_pan | L = 22 days | L = 34 days | W[t - 720 h] |
| H3 a_listing_catchup | L = 134 h | L = 202 h | W[t - 720 h] |
| H4 b_momentum | L = 134 h | L = 202 h | W[t - 720 h] |
| H5 a_listing_short | h = 0.8 | h = 1.2 | W[t - 720 h] |
| (H2 a_listing_momentum, STRUCK) | (L = 134 h) | (L = 202 h) | - |

Controls (version 2): C-L for H1 and H3, C-G1 for G1, C-M for H4, C-S for H5; S4 reads the control at 12.5 bps
(ruling 2), over the idea's span. The stale copy of every book is set to 0 where a name is not tradable at t; the
factor min(1, k / 10) of a basket book is part of its weights and so of its stale copy and corners.

At L = 202 a contract in arena A needs 202 hours of history, so arena A's youngest names (7 to 8.4 days) drop out of
the corner's cross-section; that is the corner's own cost and is accepted now. (Version 3: this holds only for a
ranking in arena A, i.e. the struck H2. For H3, a basket book, L sets only the window of BTC's and ETH's returns;
its arena names need no window, and its corners do not change its cross-section.)

LIQUIDATION (version 3, said plainly): S0's "not liquidated" is read on the default's 30 bps run only, as S0 is
written; the 60 bps run, the stale copy, the corners and the controls report their liquidation flag in the log, and
it decides nothing.

## 10. The evaluation budget (at most 14; g9_run.py enforces it)

- Readings 1 to 5 (version 2): the five defaults in the order H1, G1, H3, H4, H5 (then G2's, if it exists), each
  scored at 30 and 60 bps from the same weights (one evaluation each). Every default runs, whatever the earlier ones
  read. H2 is struck and refused by the runner.
- Then, only for a hypothesis that met S0 to S3 (S2 and S3 as made exact above), in the same order: its control, its
  stale copy, its 0.8 corner, its 1.2 corner, stopping at its first failed item. The control C-L shared by H1 and H3
  is evaluated once and counted once; G1 (C-G1), H4 (C-M) and H5 (C-S) each have their own. S4 reads the control at
  12.5 bps (ruling 2).
- In numbers: 5 defaults (6 with G2); at most 4 more per default survivor (3 for H3 once C-L exists).
- At most 14 evaluations; if the order would need more, g9_run.py stops and the coordinator rules before any further
  evaluation. Nothing is re-run; a sign is never turned; no default, window, rule or item changes after the first
  reading. A void run (truncation test failed) or a fault is reported, not mended, and counts against the cap.

## 11. Stage 2: what it runs, what it writes, what the report holds; what is NOT tested

- In order, from the project root, one at a time, each under the memory floor (section 13):
      .venv\Scripts\python.exe -I studies\kp036\g9_run.py --plan-sha256 <sha256 of this file> --coverage
        (the tripwire of section 6; STOP above 10%)
      .venv\Scripts\python.exe -I studies\kp036\g9_run.py --plan-sha256 <...> H1   (then G1, H3, H4, H5)
      then for each default survivor in that order: <its control: C-L, C-G1, C-M or C-S>, <hyp> --label stale,
      <hyp> --label corner08, <hyp> --label corner12, stopping at its first failure (the runner refuses anything out
      of order, H2, a repeat, or a 15th evaluation)
      .venv\Scripts\python.exe -I studies\kp036\g9_run.py --plan-sha256 <...> --summary
- Writes: studies/kp036/g9_coverage.json (written once; the runner refuses to overwrite it), studies/kp036/
  g9_run_log.jsonl (one row per evaluation, written and fsynced before anything is printed: every reading at both
  rates, for a DEFAULT its S0 to S3, the truncation cuts and the hold check with their results and times, the sha256
  of this plan and of every study file, the kernel lock's combined hash, versions; each row holds the sha256 of the
  previous row's line, the first row the plan's sha256), studies/kp036/g9_summary.json. Nothing under ledger/,
  data/ or any kernel file. ONLY the defaults' S0 to S3 are written into the log; S4 (control), S5 (stale copy) and
  S6 (corners) are computed from the logged readings, by the runner's order check and by --summary, and are never
  stored as a verdict.
- Version 3 (stage 1c): before it does anything every call refuses unless the plan's sha256 equals --plan-sha256,
  section 12 no longer holds its placeholder line, the sha256 of g9_panel.py, g9_signals.py, g9_eval.py and g9_run.py
  each appears in this plan's text as "<file> <sha256>" (the coordinator lists them in section 12 at the freeze), and
  the run log's chain verifies; --summary verifies the chain again and prints the number of rows. A broken chain or a
  changed file is a refusal, reported, not mended.
- The report (generations/gen009/REPORT.md): the coverage counts; per evaluation the readings at 30 and 60 bps, the
  screen items and the first failed one; the verdict per hypothesis and for the corner (closed for good, or the
  survivors for S7); costs and turnover at both rates as the first measurement of what trading these contracts costs
  on the engine's rule; what is remembered that could colour each verdict.
- Not tested: spreads or depth of the arena contracts (no such data on DEV: the 30 and 60 bps rates are assumptions,
  not measurements); any decision interval other than a week (G1 forms its signal over 28 days and is decided
  weekly); any book replaced daily or faster; any ranking in arena A (ruling 1a: no cross-section of 10); any input
  other than the stored klines, funding and mark bars; G6 (as built it leaves out recent entrants), G8, G2's and G4's
  stresses, the paired reading; VAL, in any form.

## 12. The coordinator's rulings

Written by the coordinator on 2026-12-06, between the commit of version 1 (55fcec1, 04:11) and the freeze, before any
reading of any book of the study. Read for these rulings: this plan (versions 1, 2 and 3), the count file
studies/kp036/g9_counts_stage1.json (names and counts only), the harness file, studies/kp036/g9_signals.py and the
loader and engine parts of g9_panel.py and g9_eval.py (read by the coordinator line by line), the second assistant's
file notes/gen009_hypotheses_gemini.md, the independent reader's report (ruling 20), and KERNEL_PROPOSALS.md, entry
KP-036.

1. ARENA A IS THIN (question 1). The count shows fewer than ten tradable names at 59 of arena A's 131 weekly decisions
   (45 percent) and at 25 of the 26 decisions of 2022.
   a. A ranking needs at least ten names. That is the kernel's own minimum for a cross-section (UNIVERSE_MIN_CS), and
      this study is not looser than the kernel on what a cross-section is. So no ranking can be read in arena A. H2 is
      STRUCK as unreadable, and so is the second assistant's second hypothesis as it was written for arena A (ruling
      10).
   b. A basket of the new contracts against BTC and ETH is not a ranking. It is read from FOUR names, and the whole
      book (basket and hedge) is multiplied by min(1, k / 10), k being the number of arena names in it at the
      decision: no contract carries more than it would among ten, and a thin week is a small book, not a concentrated
      one. With fewer than four names the book is flat. Said plainly: four is the largest minimum under which these
      books stay under the tripwire (13 of 131 decisions flat, 9.9 percent; five would give 11.5), and it is taken from
      the count of names, which KP-036 allowed for this purpose, and from no return. What this costs is written here
      so that it cannot be forgotten later: arena A is read through two basket books only, on a set that is often
      small; a pass there is weaker evidence than a pass in arena B, and S7 reads it so.
   c. The tripwire is counted on the registered defaults under these minimums. Forecast from masks: H1, G1 and H4 0 of
      70 decisions; H3 and H5 13 of 131 (9.9 percent).
2. THE CONTROL'S COST RATE in S4 is the control's own unit's rate, 12.5 bps: the stricter reading.
3. HEDGE LEGS pay the arena's rate (30 and 60 bps). Conservative; accepted.
4. A RELISTING is not a listing for arena A. Accepted.
5. MEMBERSHIP IS FIXED AT THE DECISION, as proposed. Accepted.
6. FUNDING: the kernel's own freshness rule, row by row. Accepted: it is causal, and stricter than a rule by calendar
   month.
7. Ten names at least for basket books in arena B and for the controls. Accepted.
8. ARENA B: its span (2021-03-01 00:00 to the end of DEV, 487 days), its floor 2.053 and its three half-year rows.
   Accepted; the floor is KP-036's formula on the count.
9. NO LIQUIDITY FLOOR. Accepted for the reasons given; the reading at 60 bps answers for cost.
10. THE LIST, frozen with this plan: H1 (arena B, class L), G1 (B, M), H3 (A, L), H4 (B, M), H5 (A, S). Five, not six.
    H2 is struck (1a). The second assistant filed two hypotheses at 03:47 without sight of this plan, and the
    researcher's list was committed (55fcec1) before the researcher read them. Its first is G1. Its second, a ranking
    in arena A, cannot be read (1a); it was told so at 04:11 and offered to file it again for arena B before the
    freeze (notes/gen009_note_to_second_2.md). No such file was there at the freeze, so nothing takes its place. Order of the first readings and of the follow-ups: H1, G1,
    H3, H4, H5.
11. SHARED CONTROLS are evaluated and counted once. Accepted.
12. THE TRUNCATION TEST stands in for the kernel's stage-1 self-checks under S0. Accepted in its form of version 3
    (every weekly decision row a cut, and the row-level check of the weekly hold).
13. THE SIGNALS ARE THE STUDY'S CODE; everything that turns weights into money is the kernel's. Accepted on the
    strength of the harness check: three logged weekly programs reproduced to the sixth decimal, and the in-play mask
    equal to the kernel's.
14. SOURCES, each looked up by the coordinator on 2026-12-06 (found: the paper, where it appeared and what it measured,
    on the publisher's page, an index's page or an author's own): Lo and MacKinlay 1990 (Review of Financial Studies
    3(2), 175-205); Chordia and Swaminathan 2000 (Journal of Finance 55(2), 913-935); Hou and Moskowitz 2005 (Review
    of Financial Studies 18(3), 981-1020); Liu, Tsyvinski and Wu 2022 (Journal of Finance 77(2), 1133-1177);
    Danielsen and Sorescu 2001 (Journal of Financial and Quantitative Analysis 36(4), 451-484); Hale, Krishnamurthy,
    Kudlyak and Shultz 2018 (FRBSF Economic Letter 2018-12); Miller 1977 (Journal of Finance 32, 1151-1168; by
    citation only); Da, Gurun and Warachka, "Frog in the Pan" (found through secondary pages; the journal and the
    year are as remembered). Not looked up: Hou 2007 (one of three sources for H1 and H3) and Zaremba and others 2021
    (cited against H4). No source is struck.
15. H5 IS KEPT; S5 decides whether it is a drift.
16. MEMORY FLOORS as proposed. The kernel's own preflight is never forced.
17. G1 AS IMPLEMENTED. The seven choices listed in section 8 are accepted. They take LANGUAGE.md's meaning where the
    second assistant's text left a choice, and none changes its rule, its direction or its default. Its "fewer than
    two names" is replaced by the kernel's ten (1a).
18. THE BUDGET: at most 14 evaluations; one evaluation is one book scored, and its readings at both cost rates count
    once (KP-036).
19. NOT CHANGED BY ANY OF THIS: KP-036's rules; the screen S0 to S7; the costs; the rule that fewer than two hypotheses
    through S0 to S6 close the corner for good.
20. THE INDEPENDENT READING OF THE CODE before the freeze. A reader who had not written it read every study file and
    the kernel functions it calls, ran the synthetic tests and its own probes on made-up data, and ran nothing on the
    arenas. Verdict: no blocking finding. No path for future data into any book; no row after 2022-06-30 23:00 can
    reach study code; a weight decided at row d first trades at d + 1, as in the kernel; costs on every trade, funding
    paid and received as stored, the Sharpe by the kernel's function over the right span; G1 true to its source text.
    Two things it asked for were done in stage 1c: the truncation test was too weak for its role (three planted leaks
    escaped its eight cuts), so every weekly decision row is now a cut and the weekly hold is checked row by row, and
    each planted leak is caught in the synthetic tests; and the runner now refuses while this section is empty, refuses
    unless the four files below are the ones listed here, chains its log and writes its coverage file once. Its notes
    on places where the plan's text and the code differed were mended in the text. What it did not check: any run on
    real data, the store's completeness, the rename list against the record, the literature.
21. THE COORDINATOR'S OWN CHECKS before the freeze: the loader's cut (g9_panel.load_table: the kernel's loader at
    "dev_end", then the study's own cut, then a refusal if a later row arrived); the hand-off to the engine
    (g9_eval.run_engine: the target at row j is the weight of row j - 1); the screen's thresholds in
    g9_eval.screen_default and its three companions against section 9; every book's construction in g9_signals.py
    against section 8; the count and harness files (names and counts; no price); that no run log, coverage file or
    summary exists; the ledger's chains and the kernel lock unchanged (the gate at each commit).
22. THE FILES THE RUNNER CHECKS, as they stand at the freeze:
    g9_panel.py 441bf57109e08923e6f5cde690ff22d0c6323eec0565cce6dabb97533f5c2852
    g9_signals.py a3d35bdb05da9a4bdddab84e50da81dfe5c6dc9e6a64f44940542d125f61ab47
    g9_eval.py 5ffa522c41e7a01860bac824549956137e6a92f408fab71b599a14af0f245cd1
    g9_run.py 034e3becad438fbde60a664583d54cb3b76f644a80d515a286ca77bf667d395f
23. THE FREEZE. The list and this plan are frozen at 06:50 on 2026-12-06 (KP-036: not before 06:00). The
    sha256 of this file as committed is the value every call of stage 2 must pass. After it nothing in this plan or in
    the four files changes; a fault found later is reported, not mended.
24. WHAT THE COORDINATOR EXPECTS, written before any reading: that fewer than two hypotheses clear S0 to S6 and the
    corner closes. The odds given to the human for the whole chain were 1 to 3 in 100 (the second assistant: 3 to 8).

## 13. Questions to the coordinator (each with a proposal)

1. ARENA A IS THIN (decisive; section 3.4). Tradable arena-A names per weekly decision: 2020 mean 15.8, 2021 mean
   12.9, 2022H1 mean 7.3 (at most 10). At the minimum of 10, 59 of 131 decisions have no cross-section (45%), 25 of
   26 in 2022H1: every arena-A book trips the tripwire and S3's 2022 row would be empty. Options, each fixed before
   any reading:
   (a) keep 10 everywhere; H2, H3 and H5 are struck as unreadable, and the corner is judged on arena B alone (H1,
       H4): if fewer than two of them clear S0 to S6 the corner closes for good;
   (b) arena A's BASKET books (H3, H5) take a minimum of 4 names (13 of 131 decisions flat, 9.9%, under the
       tripwire), and H2 is struck, because a ranking of fewer than 10 names is not a cross-section by the kernel's
       own rule (UNIVERSE_MIN_CS);
   (c) a minimum of 4 for all three arena-A books.
   PROPOSED: (b). A basket of new contracts against BTC and ETH is an event portfolio, not a ranking, and its
   thinness is the arena's own; a ranking of four to nine names is noise by the kernel's standard. Said plainly: 4
   is the largest minimum under which the arena-A basket books stay under the 10% tripwire (5 would give 11.5%); it
   is chosen from the membership count that R2 allowed for this purpose, not from any return. At 4 names each
   contract carries 12.5% of the book's gross, so one listing's jump moves the book by several per cent; that risk
   is the arena's and the screen reads it. If (b) or (c) is ruled, g9_signals.MIN_CS["A"] is set to 4 (and
   g9_run.STRUCK to ("H2",) under (b)) in stage 1b, before any reading; nothing else changes.
   RULED: rank books need 10 names in every arena, so H2 is struck; arena A's basket books (H3, H5) need 4, and every
   basket book is multiplied whole by min(1, k / 10); the tripwire is counted on the registered defaults under these
   minimums (3.1, 6).
2. THE CONTROL'S COST RATE (S4). PROPOSED: the control is charged its own unit's rate, 12.5 bps (S4 then asks
   whether the corner at 30 bps beats what the kernel's unit already offers at its rate: the stricter reading).
   Alternative: 30 bps, the same rate as the idea, so S4 measures the arena and not the cost difference. The runner
   computes the control at 30, 60 and 12.5 bps in its one evaluation; g9_run.S4_CONTROL_RATE takes the ruling.
   RULED: 12.5 bps (the stricter reading).
3. THE HEDGE LEGS' COST RATE. The engine takes one rate per run. PROPOSED: BTC and ETH legs pay the arena rate (30
   bps; 60 at the second reading): conservative by 17.5 bps per side on half the gross of the basket books. An exact
   12.5 bps on the hedge legs would need a per-name rate the kernel's engine does not take.
   RULED: accepted (hedge legs pay the arena rate).
4. RELISTINGS. PROPOSED: a relisting (activity back after 7 or more days without an active bar) is NOT a listing for
   arena A (the first life's first active bar stays F), as a rename is not; arena B follows the kernel's B4 rule (the
   seasoning restarts). Alternative: arena A's clock restarts at a relisting, as the kernel's seasoning does.
   RULED: accepted (relistings are not listings for arena A).
5. MEMBERSHIP FIXED AT THE DECISION. PROPOSED: a name in the cross-section at decision d keeps its target for the
   week even if it turns 90 days old or leaves the band during the week; a name that stops being tradable goes to 0
   from that row and does not come back before the next decision; nobody else's weight changes. Alternative: exit
   at the row a name leaves its arena (more trading, closer to the kernel's row-level in-play rule).
   RULED: accepted as proposed (membership fixed at the decision).
6. FUNDING. PROPOSED: the kernel's own R2 freshness, at the decision and at every row of the week, is the rule for
   "a contract-month without funding data takes no position" (a contract without a settlement in the last 16 hours
   is out, causally); a whole-month exclusion would look ahead inside the month.
   RULED: accepted (the kernel's own freshness rule, row by row).
7. THE MINIMUM FOR BASKET BOOKS IN ARENA B AND THE CONTROLS: 10, as written (arena B never falls under 10 in its
   span). Accept.
   RULED: accepted as proposed.
8. ARENA B'S SPAN AND ITEMS: the span 2021-03-01 to DEV end (487 days), the floor 2.053, S1's average net over the
   span, S3 on 2021H1 (from 2021-03-01), 2021H2 and 2022H1; the control read over the same span. Accept.
   RULED: accepted as proposed (arena B's span, floor 2.053 and half-year rows).
9. NO LIQUIDITY FLOOR beyond the kernel's ACTIVE rule (section 3.1). Accept, or name a floor now (in the kernel's
   own score, the 90-day median daily quote volume) before any reading.
   RULED: accepted as proposed (no liquidity floor).
10. FIVE HYPOTHESES, NOT SIX. I found no sixth mechanism with a published sign at a weekly horizon that is not a
    closed class, a level (refused by S5), a premium (decision 10) or a mirror of a known reading (section 8,
    "Considered, not registered"). Accept five. Under question 1 (a) or (b) the list shrinks to two or four.
    RULED (by the list): H1, G1, H3, H4, H5, and G2 only if the second assistant files it for arena B; H2 struck; at
    most six, at most two of one mechanism class.
11. SHARED CONTROLS (C-L for H1 and H3, C-M for H2 and H4) are evaluated once and counted once; their readings are
    kept over both spans. The top30 controls are flat until the kernel's first top30 unit (22 of 131 decisions, to
    2020-05-24); their flat weeks count as zero returns in S4's DEV Sharpe, as the kernel's own unit would. Accept.
    RULED: accepted as proposed (shared controls counted once; with H2 struck, C-L is the one shared control).
12. S0'S STAND-IN: the kernel's stage-1 self-checks cannot run on a book that is not a kernel program; the study's
    truncation test (8 cuts, bit for bit, every evaluation) stands in for them, with the kernel's own count of
    direction changes (at least 20) and "not liquidated". Accept.
    RULED: accepted as proposed.
13. THE SIGNALS ARE THE STUDY'S CODE, NOT KERNEL PROGRAMS (section 4: arena A's row-level age and arena B's band
    cannot be expressed in the kernel's membership without subclassing it). The engine, the weight rule, activity,
    usable, freshness and membership are the kernel's functions, and the harness shows the path reproduces the
    kernel's top30 runs. Accept.
    RULED: accepted as proposed.
14. THE SOURCES are remembered, not read (no network in this stage). If you strike a source, the hypothesis it carries
    is struck with it; nothing is put in its place after the list is frozen.
    RULED: the coordinator verifies them; proceed as if none is struck; a strike would be told before the freeze.
15. H5 sits next to a steady drift ("What cannot pass"). PROPOSED: keep it, because its mechanism puts the fall in the
    first weeks after a listing and S5 decides; strike it if you read it as a drift.
    RULED: H5 is kept; S5 decides.
16. MEMORY FLOOR: heavy steps 1,000,000 KB physical and 4,000,000 KB commit (as the earlier studies), light steps
    600,000 KB of each. Accept.
    RULED: accepted as proposed.
17. STAGE 1B: after your rulings only the three constants named in studies/kp036/README.md are set (MIN_CS["A"],
    STRUCK, S4_CONTROL_RATE), the synthetic tests are run again, and the sha256 of this plan with your rulings is the
    value every stage-2 call must pass. Any other change is an amendment, written and gated before any reading.
    RULED (by the order of stage 1b, 2026-12-06): the minimums and the factor, STRUCK = ("H2",), S4 at 12.5 bps,
    G1 (and G2 if filed) with control, corners and stale copy, the runner's order and budget, new synthetic tests,
    the harness again, the tripwire count, and this version 2; section 12 is the coordinator's.

## 14. What stage 1 ran (record)

- Written: this plan; studies/kp036/ g9_panel.py, g9_signals.py, g9_eval.py, g9_run.py, g9_counts.py, g9_harness.py,
  g9_synthetic_tests.py, README.md; outputs g9_counts_stage1.json and g9_harness_stage1.json. Nothing else in the
  project was written (no kernel file, ledger/, data/, STATE.md, LESSONS.md, RESEARCH_PLAYBOOK.md, KERNEL_PROPOSALS.md,
  notes/; no git command that writes; no network request).
- Run: g9_synthetic_tests.py (47 of 47), g9_counts.py (count-only, section 3.4), g9_harness.py (PASS, section 5).
  g9_run.py was NOT run. Memory was read before each run (physical 4.1 to 4.6 million KB, commit about 10 million KB
  free; at about 03:00 the coordinator had seen about 1 GB).
- Read of the arenas' bars: only the activity fields (trades, is_gap, quote_volume) of every crypto perpetual and the
  settlement hours and intervals of their funding, under the DEV cut, by g9_counts.py (R2's exception) and inside the
  kernel's load_udata and the study's store in g9_harness.py (membership of the kernel's top30 unit needs every
  contract's activity). The harness also loaded the engine columns (open, high, low, close, funding, mark) of the 75
  symbols ever in the kernel's top30 unit on DEV, over all of DEV (R3; the kernel's own Blocked loads the same). The
  same contracts are arena names in other months: 39 of the 75 were in arena B in some month and 74 in arena A at some
  time (151 of the 152 contracts were in their first 90 days at some time in DEV; counted by a scratch script, names
  only). Those series entered only the engine runs of the three registered top30 programs, with the programs' own
  weights (zero outside top30 membership). No return, price, funding rate or signal of an arena book was computed,
  printed or written.
- The synthetic tests (made-up data only), as they print: T1a-f the loader and the source scan; T2 the made-up world;
  T2a no look-ahead in membership and tradability at three cuts; T2b the truncation test passes for H2 and H1's
  stale copy; T2c it fails for a one-row look-ahead; T3a-d renames, relistings, arena A's hours, disjoint arenas;
  T4a-e padding, stale funding, the weekly hold, the forced close at the frozen last close; T5 the cost of a known
  turnover at 30 and 60 bps, exact (129 full flips of a gross-1 book cost 0.541 of equity at 30 bps and 0.791 at 60:
  a yardstick for the bar check); T6 planted cross-sectional momentum in arena B read 50.2 by H4 and -2.0 shuffled,
  a planted lead of BTC over arena B read 11.2 by H1 and 0.39 shuffled (both shuffled under the floor 2.053); T7a-g
  the books; T8a-j the runner (plan hash, order, shared control, cap, summary, coverage gate, tripwire); T9a-d the
  whole stage-2 path on the made-up world into temporary files (a hypothesis and a control evaluated with their
  truncation tests and readings, --coverage writing stop, the entry point refusing a wrong plan hash); no run log or
  coverage file was written under studies/kp036/.

### Stage 1b (version 2, 2026-12-06, after the coordinator's rulings; the paragraphs above are stage 1's record)

- Read: the coordinator's rulings; notes/gen009_hypotheses_gemini.md (permitted once my list was committed);
  LANGUAGE.md sections 6, 7 and 10 and omr/interp.py's cs_* for G1's meanings. notes/gen009_hypotheses_gemini_2.md
  checked once at the end (04:24 +08:00): absent, so no G2.
- Changed: studies/kp036/g9_signals.py (the minimums of ruling 1: rank 10, basket 4 in arena A and 10 elsewhere; the
  factor min(1, k / 10) on every basket book, applied after the kernel's weight rule; H2 kept in code and listed as
  struck; G1 = g9_signals.frog_weights with the kernel's cs_rank and sequential cs_demean / cs_scale; the control
  C-G1; the tripwire count with each book's minimum and G1's window of 24 (L + 1) - 1 hours); studies/kp036/g9_run.py
  (DEFAULTS = H1, G1, H3, H4, H5; STRUCK = ("H2",); S4 at 12.5 bps, already "r12.5"); studies/kp036/g9_counts.py (the
  tripwire forecast per registered default, by the runner's own count, masks only); studies/kp036/
  g9_synthetic_tests.py (new checks T8b2, T8e2, T10a-d, T11a-c; T2b now on G1, H3 and H1's stale copy; T7c and T7f
  for the factor and G1's corners; T8 for the new order); studies/kp036/README.md; this plan (sections 3.1, 6, 8, 9,
  10, 11, 13 and 14 only; title version 2). g9_panel.py, g9_eval.py and g9_harness.py are unchanged.
- One change of a TEST after a synthetic result, said plainly (made-up data only; no DEV number exists): the first
  null of the shuffled worlds permuted each name's weeks separately, which keeps each name's own average drift; in a
  persistent made-up world G1 read 5.9 and 7.5 on it (H4 -0.16 and 0.70; G1 -1.46 on a plain random world). That
  "null" held a level premium, so every shuffled world now permutes all (week, name) cells of the non-BTC/ETH names
  jointly. Under it: H4 -2.431, H1 0.176, G1 0.979 (all under arena B's floor 2.053); planted: H4 50.2, H1 11.2,
  G1 63.4.
- Run: g9_synthetic_tests.py (57 of 57; command and tail in the report); g9_counts.py (the tripwire forecast of
  section 6: H1, G1, H4 0 of 70; H3, H5 13 of 131, 9.9%; rows after the cut 0); g9_harness.py again (PASS, every
  number as in section 5: 1.5575183, 1.6189569, 1.1018434 against the logged 1.557518, 1.618957, 1.101843; in-play
  masks equal; memory 5.2 million KB physical, 10.2 million KB commit free). g9_run.py was NOT run, not even
  --coverage. No arena book was read.

### Stage 1c (version 3, 2026-12-06, after the independent reader's review; the paragraphs above stay as written)

- The reader found no blocking finding and asked for two fixes and for the plan's text to be made true to the code.
- FIX 1 (g9_eval.py, g9_run.py, g9_signals.py): the truncation test now cuts at EVERY weekly decision row of DEV
  besides the 6 fixed cuts and 2 random hours (136 cuts on the made-up world), each a full rebuild with all weights up
  to the cut compared bit for bit; and every evaluation runs the row-level check of the weekly hold
  (g9_eval.hold_check, apart from the books' code). Either failing makes the run void. Measured on the made-up world
  (107 names): 50 to 58 s per evaluation; estimated on the real store from the price-free parts of a rebuild (0.15 to
  0.41 s per cut for 152 names): about 1.5 to 3 minutes. The FULL form is used (the reduced form was for more than 15
  minutes). A store cut at the first DEV decision row (2019-12-29 23:00, before UNIVERSE_START) made the kernel's
  membership fail; g9_panel.membership now returns an empty membership there (no month is known before 2020-04 in
  the full run either).
- FIX 2 (g9_run.py): refusals while section 12 holds its placeholder, unless the plan lists the sha256 of
  g9_panel.py, g9_signals.py, g9_eval.py and g9_run.py, and unless the run log's chain verifies (each row holds the
  sha256 of the previous row's line, the first the plan's sha256; --summary verifies it and prints the number of
  rows); --coverage writes its file once and refuses to overwrite it; the plan gate is checked again just before a
  row is appended.
- Synthetic tests (made-up data only): 66 of 66 pass. New: T2a2 (the cuts hold every DEV decision row); T2b now with
  the full cuts and the hold check (G1, H3, H1's stale copy); the reader's three planted leaks, each caught: T2d H1's
  side from a bar 24 h after the decision (2 of 136 cuts differ, both decision rows), T2e next month's members a day
  early (3 of 136, decision rows 2020-08-30, 2020-11-29 and 2021-05-30 23:00), T2f a name dropped one row before it
  stops being tradable (caught by the hold check; the honest book passes); T8k, T8l, T8m, T9e for FIX 2 a to d; T9f.
  The made-up world gained one listing (TUEUSDT, 2021-02-15, seasoned for the month that starts on Tuesday
  2021-06-01) so that a "day early" membership leak has a month start where it bites; the planted and shuffled
  readings of T6 and T11c moved with it (all planted far above, all shuffled below arena B's floor 2.053).
- Plan text made true to the code (sections 2, 3.1, 4, 7, 9, 11, G1's choice 2, this section; title version 3).
- Run: g9_synthetic_tests.py (66 of 66), timing scripts in the session's scratch folder (made-up world; on the real
  store only the cut, the membership and the masks, no price), g9_harness.py again. g9_run.py was NOT run. No arena
  book was read.
