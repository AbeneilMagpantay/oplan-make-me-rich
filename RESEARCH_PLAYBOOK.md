# RESEARCH PLAYBOOK

The protocol a researcher session follows. This file is GENOME: the meta-review (step 8) may edit
it. The kernel (`omr/`, `tests/`, `CONSTITUTION.md`, `LANGUAGE.md`, `requirements.txt`) is never
edited by a researcher session.

All commands run from the project root with the venv Python (`.venv\Scripts\python.exe`).

## 1. Status

    python -m omr.status
    python -m omr.ledger verify
    python -m omr.kernel_lock verify

If the kernel lock (or its seal) or a ledger chain fails, stop and report to the human. Do not
"fix" it.

## 2. Read

- `LESSONS.md` (what the evidence supports so far)
- the last two `generations/genNNN/REPORT.md`
- `python -m omr.ledger summary` (every counted trial) and `ledger/stage1_log.jsonl` (rejections)
- `STATE.md`

Read trial ROWS (`ledger summary`, `status`) only. Never open `ledger/returns/` or the detail files in
`ledger/trials/`: VAL performance is stored only in aggregate on purpose, so that later generations
cannot fit VAL's period-by-period history (CONSTITUTION section 9).

## 3. Pre-register: write `generations/genNNN/PLAN.md` BEFORE any evaluation

The evaluator refuses generation N without `generations/genNNN/PLAN.md`, and records the PLAN's
sha256 in every counted trial (so editing the plan after a result is visible). 3 to 5 hypotheses (ten to
twelve in a wide screen, section 8b; at most six in a premise study, section 9).
For each:
- the rule as the exact program text (or its signal line), params with declared ranges;
- mechanism: why would this edge exist and persist, and who is on the other side of the trade;
- falsifier: which result would make you drop it;
- relation to earlier trials (new idea, variation of trial X, answer to a lesson).

A hypothesis written after looking at VAL numbers is not a hypothesis.

## 4. Write the program and explore on DEV only

- One file per hypothesis: `strategies/genNNN_<idea>.omr`, `name = "genNNN_<idea>"` (= the file
  stem). The language is in LANGUAGE.md; copy the shape of the gen-0 files. Shape:

      name = "gen001_example"
      family = "trend"
      kind = "single"
      hypothesis = "..."
      n = param(20, 10, 40)
      d = daily(close)
      signal = sign(d - sma(d, n))

- Rules that bite: at most 6 params (no zero default; the range must contain 0.8 to 1.2 times the
  default; integer params also default +/- 1); windows and lags are integer params or the literal
  1; body numbers are integers -10..10 or +-0.5 (anything else is a param); units must match
  (`close > 0` is rejected, `ret(close, 1) > 0` is fine; quote volume / volume is a price);
  `signal` must be dimensionless. A rejected file names the rule, line and column.
- Literals are parameters too: every body literal except 0 (and except window arguments) is
  jittered by G5 exactly like a declared param, at most 8 per program. Constants built without
  literals (`x / x`, `rank(x, 1)`, a `where` whose condition never changes) are rejected by the
  constant probe (`constant_subexpression`); anything that dodges the probe is evasion, and the
  source audit reports it. `lag(lag(x, 1), 1)` is rejected (`nested_unit_window`): use an integer
  param for a longer lag.
- Honest forms the probe rejects, and how to restate them: `open / lag(close, 1) - 1` (exactly 0
  where the open equals the previous close) -> `(open - lag(close, 1)) / close`;
  `exp(where(rare, 1, 0))` or `rank(where(rare, 1, 0), n)` (a non-zero constant when the event never
  fires on the probe panel) -> use the event series `where(rare, 1, 0)` itself (a zero series is
  accepted) or scale it by a param.
- Locality: every value is computed from a bounded trailing window; a program is flat until ALL of
  its parts have their history (one uniform warm-up), so the longest window decides when it starts
  trading. `ema` remembers 5n rows, `rsi` and `atr` 10n; `hold(..., h)` rebuilds its state from flat
  over the last h bars - choose h long enough that positions re-synchronise within it (the sandbox
  shows when the program is known). Nothing can tell where it is in history; do not try.
- Your own series over a timeframe (kernel of 2026-11-26, KP-019): `tf_last(x, tf)` and `tf_mean(x, tf)` take
  a dimensionless series x and a bare timeframe name (`h2 h3 h4 h6 h8 h12 daily weekly`) and give x at the
  last hour of each complete bin, or its mean over the bin's hours (tf_mean needs an hourly x). The result is
  a series of that timeframe: it changes once per bin, is visible from the bin's last hourly bar, and rolling
  functions on it count bins (`sma(tf_last(x, daily), n)` averages n daily samples). A `cs_*` inside x ranks
  on every hour; a `cs_*` around the result ranks once per bin (LANGUAGE.md sections 6 and 10). The lookback
  is 2h - 2 hours for a bin of h hours, plus x's own. A funding window measured in hours is
  `sma(funding8h, n)`.
- The program cannot see dates, bar positions or price levels; only hour and weekday of the
  decision time. Do not try to encode remembered history through the choice of structure and
  parameters either (KP-010): forward results will judge it.
- kind single: the program runs on each core perp alone, weight = signal / 2. kind portfolio: one
  panel, cross-sectional functions `cs_*` allowed, weights scaled to gross <= 1.
- Activity: at least 20 direction changes in DEV (stage 1, `activity_dev`, free) and at least 12 in
  VAL (gate G10). A direction change = a symbol's state sign(w) (0 when |w| <= 0.01) changes from
  one decision bar to the next. The sandbox prints the DEV count.
- Explore freely with the sandbox (DEV only, uncounted, the same stage-1 checks):

      python -m omr.sandbox strategies/genNNN_idea.omr --set n=30

- Do not try to see VAL any other way. Do not write scripts that read `data/` (the quarantine is
  procedural for session code; CONSTITUTION section 2).

## 4b. Unit top30 (added 2026-11-23 by the coordinator, when the KP-015 kernel was sealed)

`unit = "top30"` trades the point-in-time top 30 USDT perpetuals by volume. Read LANGUAGE.md section 10
before writing a top30 program. What decides whether a top30 idea can pass at all:

- Holding period. Costs are 12.5 bps per side on every symbol: a book that replaces itself every day pays
  about 0.9 of its gross per year, and 1.8 at the doubled costs of G4. Design for holding periods of days
  to weeks. The timing gate G6 is calibrated in this unit for books that turn over in about 5 to 20 days,
  and it fails a program whose weights are still correlated above 0.5 with its own weights about 26 days
  earlier, so a signal that is one slow average over most of the lookback is too slow.
- Lookback: the program's total lookback must not exceed 90 days (`lookback_exceeds_seasoning`).
- Cross-sections: a `cs_*` needs at least 10 in-play symbols with a known input; a symbol with a hole in
  its window drops out until the window is clean.
- G8 runs the same program on the next 30 symbols (ranks 31 to 60).
- The sealed G6 threshold is 0.10 in unit top30 and, since the kernel of 2026-11-26, 0.05 in unit core (the
  no-skill pass rate is now counted over the pairs with a positive DEV Sharpe; LESSONS 37). G6 tests timing,
  not luck: a book that earns a premium without timing passes it about 1 time in 10.
- What the sandbox prints for a top30 program since the kernel of 2026-11-26 (KP-018; DEV rows only, logged
  with the run): G6's speed-limit statistic at one, two and three lag steps of 621 hours (the limit is 0.5; on
  VAL G6 takes the largest over 19 steps, and an undefined correlation counts as over); the DEV Sharpe of the
  same program on next30 (G8's unit); funding paid and funding received, and the DEV Sharpe under G2's funding
  stress and under G4's doubled costs; the average number of names held. `--g6-lags` adds a DEV reading of
  G6's paired comparison (10 stale copies over the last 365 days of DEV). These replace the diagnostic
  programs generation 2 wrote by hand for the speed limit and the stale copy; twins and plain controls stay a
  researcher's tool. They are readings on DEV, not the gates: a program that read well on DEV failed six gates
  on VAL (LESSONS 34 and 35), so a reading can drop a hypothesis but is never the reason to submit one.
- Memory: the evaluator refuses a top30 run, uncounted, when the machine is short of free memory (about
  1.5 GiB for a small program).
- Not yet (KERNEL_PROPOSALS KP-017, from the recount of the seal): no program driven by funding
  (`funding8h`, `funding_mean`) or by the perp-index basis (`mark_close`, `index_close`) is submitted for a
  counted trial in unit top30 until the coordinator has run the KP-017 measurement and lifted this. In one
  kind of no-skill world the timing gate passed a losing funding-carry book far too often; until that is
  measured, such a pass could not be trusted. Such programs may be pre-registered and screened on DEV
  (ruling of 2026-11-24, generation 2 round 3); a plan then recommends them "subject to the KP-017
  measurement". Keep them cheap to trade: the finding concerns books dominated by their costs. The
  measurement is made per program (audits/AUDIT_LOG.md, 2026-11-24 and 25): it was run for
  gen002_averaged_funding_shock, which was then scored and failed on its merits; it lifts nothing for any
  other program.
- What generation 2 taught about screens (LESSONS 34 and 35): a DEV screen reads DEV only. A rule reshaped
  after a DEV result has DEV numbers that are not evidence; say so in the plan, and say what, beyond those
  numbers, makes it worth a counted trial.
- Before the pool (coordinator's rule of 2026-11-25; KERNEL_PROPOSALS KP-020): a Tier-1 result in unit top30
  is not admitted to the pool before the coordinator has run the per-program measurement in null worlds (the
  design of the KP-017 measurement, audits/AUDIT_LOG.md) and put both results to the human. The unit's 3%
  bound is measured on families that are expensive to trade, and G6 tests timing, not luck.

## 5. Submit: at most 5 counted submissions per generation (enforced by the evaluator)

Before ANY counted submission the coordinator reads the program text for the patterns the constant
probe cannot see: a threshold or scale built from same-unit field ratios (`mark_close / close`,
`taker_buy_volume / volume` used as a constant), from calendar fields averaged over a cycle
(`sma(hour, 25)`, small-offset averages such as `sma(hour + 0.5, n)` at n = 24) or over a bin
(`tf_mean(0.5 * hour, daily)`, `tf_mean(hour + funding8h, daily)`: the probe rejects only the bare
`tf_mean(hour, daily)`; `tf_last` of hour or weekday at a bin's end is a constant 0 or a clock), rounding-noise
constants (`sma(hour + e, n) - e`), a sign cliff tuned to the probe panel's fixed seed, a scale such
as `1 / (1 + k)` with a tiny param, or by algebra across a comparison (both sides multiplied by the
same series). A program using them is not submitted. The researcher's inputs are trial rows and `status` only.

    python -m omr.evaluate strategies/genNNN_idea.omr --generation NNN

- The generation must be the ledger's highest or the next one; the 6th counted trial of a generation
  is refused before any row is written.
- A submission that passes stage 1 becomes one counted trial forever the moment its pending row is
  written, whatever happens in stage 2, and raises M for every later DSR. Submit only what PLAN.md
  pre-registered, at its declared defaults (the evaluator always uses the defaults).
- A stage-1 rejection (parse rule, `activity_dev`) is logged in `ledger/stage1_log.jsonl` and not
  counted: fix it in the sandbox. `kernel_fault` (stage 1 or 2) is a KERNEL bug: stop and report it.
  A `liquidated` final status IS counted and reveals no metric. Do not retry variations of a program
  that failed on its merits.
- Identity is the canonical program (names, layout and comments do not matter) + the SEMANTIC
  kernel hash + research_hash: re-submitting the same logic under the same semantic kernel returns
  the existing row; any change of logic or defaults is a new trial.

## 6. Report: write `generations/genNNN/REPORT.md`, update `LESSONS.md` and `STATE.md`

The evaluator refuses generation N + 1 until `generations/genNNN/REPORT.md` exists. The cap of 5 paces
the work; it is not a budget: every counted trial raises M in every later DSR.

- Results table straight from the ledger rows (gates P/F, PSR(0), DSR, M, N, n_literals, g5_vacuous).
  No per-period VAL numbers (none are stored for the researcher).
- A verdict per hypothesis against its pre-registered falsifier.
- LESSONS.md takes only what the evidence supports, with trial ids. Mark anything suggestive but
  unproven as such.
- When a generation closes, the coordinator has the kernel's full test suite run (about 30 minutes; LESSONS
  36: a kernel test broke on a new generation's files and nobody saw it until the next kernel build).

## 7. Pool decisions

    python -m omr.pool list
    python -m omr.pool admit <trial_id> --reason "..." [--replace <member>]
    python -m omr.census

Only Tier-1 trials of the current semantic kernel hash. At most 5 members; replacing one must be
explicit and justified. Run the census after pool changes.

## 8. Every 5th generation: meta-review

Review the whole ledger: which families and ideas pass or fail at which gates, how forward results
compare with backtests, and what the stage-1 log says. Then:
- edit this playbook (level-2 improvement), with a dated note of what changed and why;
- file kernel change requests in `KERNEL_PROPOSALS.md` for the human (problem, evidence, proposed
  change, expected effect on pass rates) - including new fields or functions for the language.

## 8b. Meta-review of 2026-11-26 (early, after generation 3's round 2; generations/META_REVIEW_2026-11-26.md)

What changed in this playbook and why (coordinator, on the independent analyst's review of generations 0 to 3):

- Stopped, because the evidence closes them: weekly market-neutral rank books on price, volume or flow
  residuals in unit top30 (15 of the 18 top30 ideas; none reached even the in-sample bar, and continuation died
  on readings nobody had seen); top30 funding or premium contrarian forms (LESSONS 27 and 34); "long when X"
  switches in unit core (LESSONS 8 and 9); anything that replaces its book daily or faster (the cost rate alone
  takes more than any edge shown). No plan registers one of these.
- The bar check at registration (binding from now on). For every hypothesis the plan states, before any run: its
  estimated cost drag in Sharpe units; the Sharpe before costs it therefore needs in VAL (0.74 plus the drag to
  sit on G1's line, 1.5 plus the drag for the odds the calibration measured: about 1.85 for a weekly top30
  book); and the outside evidence that an effect of that size exists in liquid crypto after 2021. An effect
  documented below the bar is not registered. In the DEV screen the liveness item is no longer "DEV Sharpe at
  least 0.6": it is "DEV Sharpe before costs (the DEV Sharpe plus the drop under G4's reading) at least 1.5,
  AND the paired reading's book median over the last 365 days of DEV positive".
- Rules descended from a DEV result: registered only if the parent's DEV Sharpe before costs was at least 2.5
  (room for the decay seen between DEV and VAL), and said to be descended, as before.
- The last 12 months of DEV weigh as much as the whole period: an edge that sits in 2020 is not an edge.
- What a DEV screen is for: killing cheaply. It has not told VAL winners apart (LESSONS 35), so a survivor is
  still only a candidate.
- The direction after this review. Decided by delegation on 2026-11-26: no round of timing ideas until an idea
  passes the bar check, and a study of a premium unit (KP-028) first. SUPERSEDED on 2026-11-27 by the human's
  own direction ("lets still go ahead with the 30 coin"; account about 1,000 USD; KERNEL_PROPOSALS.md, entry
  of 2026-11-27): the search continues in unit top30, the study is stopped, and the rules above are amended
  as follows.
- Amended 2026-11-27. The stop list stands: nothing from a closed class is registered again. The bar check
  stands as arithmetic: every hypothesis states its cost drag and the Sharpe before costs it needs. Outside
  evidence is asked for and stated ("none" is an answer), but its absence no longer bars an idea: the human
  wants ideas that are not the obvious ones, and such ideas have no literature. What bars an idea is the
  screen.
- The wide screen (the form of a round from 2026-11-27). One plan registers ten to twelve ideas compactly: for
  each, the program, the mechanism in a few lines, why it is not one of the classes already closed, its cost
  drag and bar, what is remembered that could bias it. At most two ideas per mechanism class. ONE screen for
  all, fixed before any run: stage 1 passes with at least 30 direction changes, average gross at least 0.5,
  at least 15 names held, not liquidated; DEV Sharpe before costs (DEV Sharpe plus the drop under G4's
  reading) at least 1.5; G4's and G2's DEV readings positive; next30 DEV Sharpe at least 0.3; the speed-limit
  statistic at most 0.40 at one to three steps; in the paired reading at most 4 of 10 stale copies at least as
  good as the book AND the book's median Sharpe over the last 365 days of DEV positive; at least two of the
  three DEV years positive. One default run per idea, with --g6-lags. Only a survivor gets corners and a
  control, then the coordinator's reading and decision. A wide screen will let noise through more often than
  three ideas did: a survivor is a candidate for ONE counted trial, nothing more, and every counted trial
  raises M.

- The tier premise test (generation 4, round 1; decided by delegation on 2026-11-27, KERNEL_PROPOSALS.md entry
  of that date). A wide screen of about twelve ideas whose mechanism belongs to the less liquid coins. Each is
  written as a top30 program (the only universe unit there is) and gets one default run; its FIRST reading is
  the sandbox's next30 DEV Sharpe (ranks 31 to 60), its top30 screen W1 to W8 is read as well. No form whose
  next30 reading is already logged is registered again. The round's result is the count k of ideas with a
  next30 DEV Sharpe of 1.0 or more with the registered sign: three or more and the coordinator proposes a unit
  for the less liquid tier to the human; two or fewer and that front is closed. A next30 reading is one DEV
  number after the top30 cost rate, with no stress: it can justify a proposal, never a submission.
- Outcome of the tier premise test (2026-11-27; generations/gen004/REPORT.md, LESSONS 62 to 65): k = 2 of
  twelve, so the front is closed. No plan proposes a unit for ranks 31 to 60 on the strength of next30
  readings, and no mirror or close relative of that round's readings is registered (flipped, the strongly
  negative ones would be flipped readings, not discoveries). The next30 reading keeps its place as item five of
  the wide screen. The form is worth keeping: when a front would need a build, test its premise first with the
  tools as they are, under a count rule written before the ideas.

## 8c. Meta-review of 2026-11-29 (after generation 5; generations/META_REVIEW_2026-11-29.md)

What changed in this playbook and why (coordinator, on the independent reviewer's review of generations 0 to 5,
ordered under the human's word "continue"; LESSONS 82 to 86):

- The search for an edge as set up is STOPPED. The review's answer to "is the goal reachable" is no: end to end
  a rule needs a true Sharpe after costs of about 2.0, in both tiers, from 2020 to 2025, and nothing in 78 ideas,
  six counted trials or the known literature suggests one exists for a small account with free data. No round,
  study or retry is ordered by the coordinator's own choice.
- The finish line is part of the bar check from now on. A hypothesis states, before any run: the true Sharpe it
  needs for Tier 1; the observed Sharpe the live line needs at the current M (a deflated Sharpe of 0.95 over VAL
  plus 60 days: about 1.71 at M = 6, 1.76 at 7, 1.87 at 10); and what it would earn in a year at the owner's
  account size and the deploy scale.
- Power figures are quoted as upper bounds (the calibration's test books pass G5 automatically and G8 is not
  run). A chance rate written for a count rule on next30 readings includes the cost drag.
- The next30 item of the wide screen (0.3) stays, and is said for what it is: stricter than the gate it stands
  for (G8 asks for more than 0), and charged at the top30 cost rate.
- At registration every idea states its expected exposure to the two regimes DEV holds (continuation in 2020 and
  2021, its reversal in 2022H1). A contrarian idea was expected to fail the floor in this DEV whatever its merit.
- The stopping rule. When a review puts every remaining step under about 1 in 100, the search is parked; the
  owner is told on one page what the bar is, what a success would earn and what each one-word reply will order;
  and a round restarts only on a new fact (an idea or a source of his, more capital, a changed goal) or on his
  word for a step named to him beforehand.
- The one step named (2026-11-29): a single wide screen of symmetric (long and short) timing rules on BTC and
  ETH in unit core, the only arena of the kernel not searched in this form; about 1 chance in 100. Its pass
  rule, fixed in the review before any idea is written: 8 to 10 ideas, at most two per mechanism class, each
  with its sign, defaults and outside evidence; average exposure over DEV within 0.2 of zero; one default run
  each; a survivor needs a DEV Sharpe of at least 1.5 AND each of 2020, 2021 and 2022H1 positive AND at least
  1.0 above a control with the same average exposure AND a copy of its own weights lagged 30 days earning under
  half its DEV Sharpe; then both G5 corners positive and the coordinator's reading; at most one counted trial.
  No survivor: the arena is closed. It is ordered only on the human's word after he has been told the odds.
- Rejected, each under about 1 in 200, and not to be proposed again without a new fact: a slower retry of the
  news index; a DEV study of steady premia (it becomes the first step only if the human answers decision 10
  with "credit premia"); another horizon inside the kernel; another top30 wide screen; a counted trial for a
  near miss; a forward recorder at this account size.
- One block for the owner at the top of STATE.md, in plain words, kept current: where it stands, what a success
  would earn, what is his to decide.
- Outcome of the one step (2026-11-29; generations/gen006/REPORT.md, LESSONS 87 to 90): ordered by the human's
  word and run as generation 6, round 1. Eight ideas registered, one struck before any run, seven run: none
  survived (best DEV Sharpe 0.339 against 1.5). Symmetric timing on BTC and ETH in unit core joins the stop list.
  The search is over as set up: no step is left for the coordinator to name, and none is ordered on a one-word
  reply.

## 9. New data sources

Propose them in `KERNEL_PROPOSALS.md` with the data-admission evidence (CONSTITUTION section 3.2).
Never wire a source in yourself.

The desk study of 2026-11-28 (`notes/desk_study_other_data_2026-11-28.md`, LESSONS 66 to 68) checked 53
candidate sources against section 3.2. Read its table before proposing a source, and do not propose again
one it rejected without a new fact (a longer history, a changed licence, an archive of vintages). The one
source that passed, the spot market of the same coins, is filed as KP-029; nothing is built on it and no
study of it is run before the human's decision. Read a source's terms of use when it is proposed.

Outcome (2026-11-28; generations/gen004/REPORT.md round 2, LESSONS 69 to 73): by the human's decision the
premise of KP-029 was tested on DEV, outside the sandbox, by `studies/kp029/` (the kernel's own interpreter
and engine called from outside, the new data served through the loader argument, the plan and the code on the
remote before the first file was fetched). None of its three hypotheses passed; the spot front is closed and
the dataset is not proposed. The form is kept for any later source: a premise study before a build, its pass
rule and its data rules (what a missing hour means, what a guard is for) written before the data are opened.

Outcome of the second study (2026-11-29; generations/gen005/REPORT.md round 1, LESSONS 74 to 77): KP-030,
one-minute bars of the same perpetuals, by `studies/kp030/` in the same form. None of its three hypotheses
passed; the one-minute front is closed and the dataset is not proposed. Added to the form by its lesson: a
tripwire on the share of unknown values is not enough. Before any evaluation, count from the known masks the
weekly decisions at which each registered book would have no cross-section, and stop for a ruling above a share
fixed in advance (10%).

Outcome of the third (2026-11-29; generations/gen005/REPORT.md round 2, LESSONS 78 to 81): KP-031, attention
data, was closed at a stage of facts before any plan: page views by a coverage rule written in advance (the
screen reads every program on next30 too, so a per-coin source must cover about sixty coins), the news index
under the access rule (no contact detail is sent; a source that does not serve a generic client at its published
pace is dropped). Added to the form: a stage of facts first whenever coverage or access can close a source
without its data; and nothing built from a source's metadata of today is committed if it carries names or dates
from after 2022-06-30.

Outcome of the fourth (2026-11-29; KP-032; notes/kp032_stage0_aggr_2026-11-29.md, LESSONS 91 to 93): the trade
aggregator aggr (aggr.trade), brought by the human, was closed at a stage of facts with no request to its
history service: its own pages send everyone else to their own recorder for history, and its stored bars are
filled in and rewritten after the fact with no write time. Added to the form: documents and code first, and a
request only for what they cannot settle; a source whose operator asks others to host their own copy is closed
without a request; a live aggregator's history is only as long as its recorder's retention and only as clean as
its repairs.

The certificate failures of the desk study's group B (other venues) were diagnosed the same evening (LESSONS 94
and 95; studies/kp032/tls_diag_facts.json): the internet provider's name service blocks those exchanges on this
connection, their archives and their live feeds alike. Group B stays closed and a block is not worked around.
Added to the form: before a certificate failure is recorded as a cause, the issuer of the certificate presented
is looked at with verification left on, against a control host that is known to work.

Outcome of the fifth (2026-11-30; KP-034; notes/kp034_stage0_trades_2026-11-30.md, LESSONS 108 to 111): other
venues' free public histories of trades, reached through the human's own tunnel, were closed at a stage of facts
with no data file read: one venue by its own terms (its information may not be used where it is not authorized,
and a government order blocks it in the human's place), the others by their histories (begun too late; the venue
closed) or by their access (a refusal of the generic client; an account required); one was left undecided because
a single venue is not an aggregate. Added to the form: a venue's terms are read for the class of places they
exclude as well as for the list, and an unclear point of that kind is ruled against use; nothing is asked of a
venue's archive or data host, listings included, before its terms have been read; terms shown in a viewer or
built by script are read by the coordinator in a browser; a tunnel of the human's changes what is reached, not
what a venue allows.

Outcome of the sixth (2026-11-30; KP-035; notes/kp035_stage0_more_venues_2026-11-30.md, LESSONS 113 to 116): two
more venues and the one KP-034 left undecided, on the human's word after he was told that the first list had
been the coordinator's own. Two survive, one by daily files of trades and one by a whole-history archive; one
is closed because none of its sites serves its terms to the generic client. Added to the form: when a stage
closes on a list drawn from general knowledge, the outcome names what was left off the list; a route rule is
written from its purpose (a venue is not asked through a place its own list excludes, and what it shows to the
human's own place is seen before any of its data is touched), with the country read from two neutral services
before each batch; a stage's requests are budgeted by step, decisive tests first; a count that does not fit the
cap is moved to the door of the study by a ruling made before any file is fetched.

Additions of 2026-12-06 to the form of a stage of facts (from KP-037, a folder of the human's own, and the second
assistant's reading of it). A source on the human's own machine is read only, by counts only, with no program of
its project run, no network, no login, and no file opened that may hold a key; its documents are read through a
reader that hides every run of digits except calendar days. The rule on length counts days with a usable time
field, not days present. The rule on what the store already holds covers candles of any width from a venue's free
public archive. A recording that lies in the later years is not closed for that alone: it would get its own split,
fixed before any value is read. What the source's owner already concluded from it is asked for before any test is
planned on it.

## 10. The search is parked (2026-11-28)

After generation 4 the coordinator starts no round. Seventy-five ideas were screened or scored and none
passed; the less liquid coins and the spot-market data were each closed by a premise study. A researcher
session is ordered only when the human brings an idea of his own or decides to change what is searched or what
the scorer credits. A single idea of his is registered and run as one default run against the wide screen of
section 8b, with the stop list and the bar check as they stand.

Reopened on 2026-11-29 in one direction, by the human's words "not everything we need is paid we just need to
keep looking for it": FREE data, one candidate at a time, each tested by a premise study in the form section 9
describes and closed by its rule, and after each the human is told what is left. KP-030 (one-minute bars of
the same perpetuals) was the first and closed on 2026-11-29 with no pass. The trade-by-trade files are not
pursued and other exchanges' archives are not reachable; attention data (KP-031) are the last candidate on the
list and start with a stage of facts only. When the list is empty the human is told so: no front is invented
and no test is loosened. Nothing paid, no account, no build and no counted trial follows from any of it without
his decision.

The free list is empty (2026-11-29): KP-031 closed at its stage of facts, generation 5 is closed, and the search
is parked again on the terms of this section's first paragraph. A source the human brings is first put through a
stage of facts against section 9; an idea of his is one short run against the wide screen.

By the human's word "continue" of 2026-11-29 the search is not left parked. The meta-review of section 8 is run
first, by an independent reviewer; a round or a study follows only from its agenda and only inside the limits
recorded with his word in KERNEL_PROPOSALS.md (no kernel or gate change, no build, nothing paid, no loosened
test).

The search is over as set up (2026-11-29, afternoon): the meta-review answered that the goal is not reachable
as set up, the one step it named was run on the human's word and closed with no survivor (section 8c), and the
coordinator has no step left to name. A researcher session is ordered only for a new fact of the human's: an
idea (one short run against the screen of its unit), a data source (one stage of facts against section 9), more
capital, or a changed goal.

The first such fact came the same evening: the human's words "aggr trading" (the trade aggregator aggr.trade).
One stage of facts, KP-032, closed with no route (section 9). The search stays over as set up.

On his idea of that evening (trading on the aggregate of the exchanges) and his words about the block ("we need
proxy or something or a vpn"), KP-033 looks for other venues' hourly bars of BTC and ETH by lawful free routes:
exchanges that are not blocked on this connection, and independent publishers. A stage of facts first; a
premise study in unit core only if at least two venues other than Binance survive it. The block itself is a
government order and is not passed.

Outcome of KP-033's stage of facts (2026-11-29; notes/kp033_stage0_other_venues_2026-11-29.md, LESSONS 96 to
99): two venues survive, a Korean spot exchange and an options and futures venue, and generation 7, round 1 is
the premise study of his idea on DEV in unit core. Added to the form of section 9: a source is judged for each
unit separately; an exchange's terms are read in full before a study, and a clause that is unclear on trading
one's own account binds any live use without stopping the study; where a source does not say whether past
values are restated, the study re-reads a sample later and compares.

Outcome of generation 7, round 1 (2026-11-30; generations/gen007/REPORT.md, LESSONS 100 to 105): the one
registered rule failed the first bar (a DEV Sharpe of -0.06 after costs against 1.5), no control was due, and
KP-033 and the generation are closed with nothing proposed. The search stays over as set up, on the terms of the
paragraph above that begins "The search is over as set up". Added to the form of section 9, for a premise study
that builds its own runner: before the first reading the runner reproduces one logged run on the study's own
frames; the hypothesis is read first and a control only after the bar is met; when a stage holds a fixed wait, a
wake-up is set for the decisive reading itself, and at any wake-up the run files are read first.

After generation 7 the human asked for the next plan and named a tunnel of his own (2026-11-30;
KERNEL_PROPOSALS.md, the two entries of that date; STATE.md, decisions 21 and 23). Nothing is started on it. The
first line under "Never" stands for the coordinator and for every worker: none of them opens, switches on or
routes through a tunnel. If the human switches his own on and writes "vpn on", the steps are those of decision
21, in that order, and a request to a venue that was blocked is made only under a stage of facts filed and pushed
for it (KP-034), with that venue's own terms read first.

On his word of 2026-11-30 ("connected warp": his tunnel, switched on by himself) KP-034 is open: a stage of facts
on other venues' free public archives of trades for BTC and ETH, reached through his tunnel as it is, in the
form of section 9 (documents and each venue's own terms before any data; listings before any file; one file per
instrument inside DEV for what a row holds). A premise study follows only if at least two venues other than
Binance survive.

Outcome of KP-034 (2026-11-30): closed at its stage of facts with no venue surviving (section 9, the fifth
outcome). The search stays over as set up. His tunnel is his to switch off; nothing of the project needs it.

On his words "okay check more" of the same day KP-035 looked at two more venues and at the one left undecided
(section 9, the sixth outcome): two survive, and GENERATION 8, ROUND 1 is the premise study of the aggregate of
trades on DEV in unit core, under the pass rule fixed in KP-034. It is the one line of work open; nothing else
is started by the coordinator.

Outcome of generation 8, round 1 (2026-11-30 to 2026-12-01; generations/gen008/REPORT.md, LESSONS 117 to 123):
the one registered rule failed the first bar (a DEV Sharpe of -0.36 after costs against 1.5), no control was
due, and KP-035 and the generation are closed with nothing proposed. The human's idea has been read at bar level
and at trade level as far as lawful free routes reach. The search stays over as set up, on the terms of the
paragraph above that begins "The search is over as set up"; no further venue is looked for by the coordinator's
choice. Added to the form of section 9, for a study that fetches files: the client compares every body with its
announced length and treats a short one as a network failure under the retry rule; a long fetch runs as a
process that does not need its worker, logs what a coordinator can read, and resumes where it left; a stage with
a fixed wait is ordered in two parts, the first ending with the decisive reading; when a step waits for
something only the human can give, he is told at once what is missing; a route check names in advance a third
service to be asked when one of its two refuses, and how many refusals end a step.

Generation 9, round 1 (KP-036; 2026-12-06), on the human's words "continue go test it" after a debate with a second
assistant: the corner the kernel leaves out by construction (contracts in their 7th to 90th day; seasoned contracts
ranked 61 and below; the bars were in the store) was measured on DEV with five hypotheses frozen in advance, at 30
bps per side with a second reading at 60, under the screen of 8c with a floor of 2.053 for the arena that has no
2020. All five failed S2 (-2.215 to -0.304; about zero or negative before costs); 5 evaluations of 14. By the rule
fixed in advance the corner is CLOSED FOR GOOD and joins the list of 8c: it is not proposed again for these data, in
either arena, in any form. What its form adds to section 9: a count of names (no price) before the plan is final; a
truncation test that cuts at every decision row; a runner that refuses unless the plan carries its rulings and the
files' hashes and that chains its log; an independent reading of the code before the freeze. The search stays parked.

Generation 10, round 1 (KP-038; 2026-12-06). The human's idea that a short sample is enough because more data can be
made from it, with a self-improving loop run on it, was tested on DEV as a method: 20 pieces of 45 days of BTC
hourly rows; one loop; the real piece alone and three kinds of made data, one of them the second assistant's;
every pick scored on the real 45 days that follow. Closed at the first bar: 0.124, -0.736, -0.089 and -0.829
against a floor of 1.549, the made data below the real piece alone in all three kinds. It joins the list of
section 8c: data made from a sample is not proposed again as a stand-in for days. Additions to the form: a
formula the coordinator writes into a brief is on the independent reader's list; for every alignment a study
depends on, one made-up world in which the wrong alignment wins; a row without a reading decides nothing; where
the readings take seconds the coordinator runs them itself, once.

Generation 11, round 1 (KP-039; 2026-12-06). The human's idea that BTC's move is the signal for trading the alt
coins was tested where the record was empty, at horizons under a week: five rules frozen in advance (three by the
researcher, two by the second assistant, blind), each triggered by BTC's own past hourly bars and held for hours,
in the kernel's top30 other than BTC and in ETH against BTC. Closed at the first bar: -0.583, 1.182, 0.425,
-1.726 and -0.246 against floors of 1.611 and 1.500. With the fifteen weekly rules of generations 2 to 9 the
family joins the list of section 8c: BTC's own move (its shock, its six-hour move, its taker flow) is not
proposed again as a signal for the other coins. One reading against the idea's sense, a reversal of the coins'
shock-hour residuals, came to 1.182 and is recorded as a near miss, not as a lead. Additions to the form: both
filers of hypotheses get the same counts of a signal's own moves before the freeze, or thresholds are asked for in
units of the signal's own scale; a study whose names change over time has its masks compared with the kernel's
own and rebuilt at every cut on real rows before the freeze.

Generation 12, round 1 (KP-040; 2026-12-07). An invention round ordered by the human ("we just need to invent
something together with gemini"), with his steer toward the most obvious day-trading setup: six new rules for the
alt coins, three by the researcher and three by the second assistant, blind, the closed families excluded.
Closed at the first bar: -0.394, 0.967, 0.616, -5.208, -1.843 and 0.980 against floors of 1.611 and 1.500. Both
"obvious setups" were fades (of a coin's own hourly shock; of a stretch from the two-day mean against BTC) and
both failed, which also weakens generation 11's near miss; the readings above zero follow a move, as the record
knew. These six rules join the list of section 8c. Additions to the form: a near miss is called a candidate only
after its nearest relatives or its control have been read; the independent reader compares each filed rule's
one-sentence summary with its exact formula; thresholds in units of the signal's own scale.

Generation 13, round 1 (KP-042; 2026-12-23). The published-evidence round, on the human's words "we just need
studies or something that is proven": four rules that studies had already published, two by each side, blind, taken
as printed (a learned ranking on 28 indicators; time-series momentum of each coin; hourly pairs trading by distance; a
2-day over 25-day crossover held five days). Closed at the first bar: 0.500, 0.850, 0.558 and 0.200 against floors
of 1.840 and 1.611, all above zero after costs, none near. These four rules join the list of section 8c, with trend
taken coin by coin in top30. Additions to the form: a source counts only when it has been opened, and its tables
read, before it is filed, dropped or quoted; its sample must end before the held-back years; what a study prints and
what the filer chose are listed apart; a public event that can decide a reading is ruled on from positions alone
before the reading; the second assistant's log is looked at before saying that it has not begun.

Generation 14, round 1 (KP-044 rule 9; 2027-01-01). One pattern out of a week's live watch, named by the second assistant after the plan and the code
had been frozen for all four that the old years can test: the fade of an overdone run of a few hours, held 4 hours, a third of the equity
a case. Closed at the first bar: -1.012 after costs, -0.100 before, against 1.611; 52 percent of 2,011 cases above zero and -0.33 percent on average. After
generation 12's two fades it closes the fade of a coin's own fast move on hourly bars; it joins the list of section 8c. Additions to the
form: a table of few cases is shown without the coin that brought most, not the one that fired most; a win rate is never told without the average
beside it; the words that say how the money is shared are quoted in the plan before the book is coded; where a choice among candidates is
somebody else's, all of them are frozen before it is made.

## Never

- Never pass a network block or a certificate failure: no tunnel, relay, other name service, mirror or
  unverified connection. Record it, find out who blocks and why with verification left on, and look for a
  lawful route. A tunnel is the human's own decision and act.
- Never edit the kernel or anything under `ledger/` or `data/`.
- Never compute vault performance or any post-VAL performance outside the census.
- Never tune a program on VAL results and resubmit it as if it were new.
