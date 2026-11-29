# Meta-review of the search, 2026-11-29 (generations 0 to 5; 78 ideas; M = 6; no Tier 1)

Independent reviewer, read-only, desk work on records and logs (main at d98831d). Read in full: STATE.md,
RESEARCH_PLAYBOOK.md, LESSONS.md, generations/META_REVIEW_2026-11-26.md, CONSTITUTION.md sections 1-8 and 11-13,
KERNEL_PROPOSALS.md from KP-025 to the end, omr/constants.py, omr/stats.py, omr/sandbox.py; read in part: the
REPORTs and PLAN run logs of generations 2 to 5, the kp031 note, omr/upipeline.py and omr/ucalibrate.py (by
search). Counted by my own scripts (scratch folder, run with -I -B): every row of ledger/sandbox_log.jsonl,
ledger/trials.jsonl, studies/kp029 and kp030 run logs, and only the verdict blocks of the two sealed calibration
artifacts. Not opened: data/, ledger/returns/, ledger/trials/. No evaluation of any program; no network. Marks:
MEASURED (counted from a log by my script), DOCUMENTED (quoted, file and line), REMEMBERED (my knowledge of the
literature or of markets, unverified), JUDGEMENT. DEV = 912 days = 2.499 years; the null standard error of an
annual Sharpe over DEV is 0.633, over a full year 1.0, over 2022H1 1.42, over VAL 0.577.

## 0. What matters most

1. The 68 top30 readings are not pure noise, but the excess is two DEV regimes that are already closed. Before
   costs they spread 1.4 times chance (MEASURED). The excess sits in 2020 (the full-DEV reading correlates 0.74
   with 2020 and 0.18 with 2022H1), in continuation books (7 of 7 positive before costs, 6 of 7 negative in
   2022H1, nil on next30) and in one funding/premium family (its counted trial earned about +0.16 before costs in
   VAL). The rest is what no edge looks like: the 16 unsigned characteristics centre on 0.00 with less spread
   than chance; the top30 and next30 readings of the same programs over the same days correlate 0.10; 2022H1
   shows chance dispersion. The four DEV-positive counted trials kept 0.11 of an average DEV Sharpe of 1.47.
2. The instrument did not cause the failure: 62 of 68 ideas failed before costs, median 0.09. It does turn some
   edges away for reasons other than size: premia and slow books (G6, by design), top30-only edges (G8 and the
   screen's W5; W5 passed 12 of 60), and mirror rules. G2's per-leg stress is a flat tax of 0.69 on neutral books
   (60 of 60 above G4's drop) and the cost rate is about twice a 1,000 USD taker's real cost (REMEMBERED fees and
   spreads); neither changed a verdict. But the record misstates the bar: the quoted Tier-1 power (0.68 to 0.82
   at a true 1.5) is an upper bound (G5 passed and G8 not run in the oracle), and the owner's own live rule (a
   deflated Sharpe of at least 0.95, CONSTITUTION 11) needs an observed Sharpe of about 1.7 over VAL plus 60 days
   at M = 6 or 7. Nobody has stated that line.
3. Is the goal reachable? NO, not as set up. Odds of about one half, end to end, need a true Sharpe after costs
   of about 2.0 that holds in both tiers from 2020 to 2025; a true 1.5 gets about 0.13. Nothing in 78 ideas, six
   trials or the literature I know suggests such a rule exists for a small account in liquid crypto perpetuals
   with free data. And a success would be worth about 150 to 240 USD a year on 1,000 USD. Crediting premia
   (decision 10) would at best earn 50 to 100 USD a year with crash half-years: about what low-risk dollar yields
   pay, plus a tail the owner says he does not want.
4. Next: stop the edge search as set up and give the owner one plain-money page; restart only on a new fact, not
   on a bare "continue". If he still wants effort spent, the least-bad search step is one wide screen of
   symmetric BTC/ETH timing in unit core, at about 1 in 100. Everything else on the list (a slower news-index
   retry, a premia study, another horizon, another top30 screen) is under 1 in 200.
5. Fix now: power quoted as odds and the missing live line (STATE.md decision 9, LESSONS 12); the chance rates of
   the tier count rule; stale parts of STATE.md; and the money test, applied to the premium (KP-028) but never to
   the search itself (section 6 has the list).

## 1. The readings together (question 1)

Base: the 68 top30 ideas at their defaults (sandbox rows 18 to 94, with the KP-018 re-reads of rows 40, 41, 93
and 94 where they exist; studies/kp029 and kp030 run logs). Per-year Sharpes are typed from the REPORT and PLAN
tables (gen002 PLAN lines 373-376, 908-910, 1512-1514, 2111-2112; gen003 PLAN 615-617; gen003 REPORT 183-185,
311-321, 427-436, 538-550; gen004 PLAN 419-430; study run logs). Pre-cost = DEV Sharpe + (DEV Sharpe - G4 DEV),
the screen's own definition, MEASURED for 60 ideas; for 8 generation-2 ideas without a G4 reading, the 2026-11-26
review's crude SR x (T + C) / T (an ESTIMATE that reads 0.05 to 0.2 high). Every sign is the registered sign. The
class is my reading of each mechanism. The ten core ideas are left out of the statistics: they are long-biased
books whose DEV Sharpe mostly measures BTC/ETH drift. Full table: appendix A.

### 1.1 The distribution (MEASURED)

| reading | n | mean | median | sd | sd / chance | > 0 |
|---|---|---|---|---|---|---|
| pre-cost DEV Sharpe | 68 | +0.16 | +0.09 | 0.89 | 1.40 | 39 |
| DEV Sharpe after costs | 68 | -0.19 | -0.23 | 0.87 | - | 26 |
| next30 DEV Sharpe after costs | 60 | -0.30 | -0.39 | 0.74 | 1.17 | 23 |
| paired book median, last 365 days of DEV | 59 | -0.32 | -0.44 | 1.10 | 1.10 | 19 |

Tails: |pre-cost| >= 1.5 in 9 ideas (1.2 expected with no edge anywhere), >= 1.85 in 4 (0.23 expected). With the
registered sign >= 1.5 in 6 (0.6 expected): the four funding/premium books of generation 2, rounds 3 and 4 (one
family), W-01 (anchoring) and X-09 (state-switched continuation). The spread is 1.4 times chance; the implied
spread of the DEV-period "true" pre-cost effects across ideas is about 0.62 (sqrt(0.886^2 - 0.633^2); ESTIMATE).
So the readings are not pure noise. Where the excess sits is what matters.

### 1.2 By class (MEASURED; year columns are mean annual Sharpe after costs)

| class | n | pre mean | pre > 0 | next30 mean | 2020 | 2021 | 2022H1 |
|---|---|---|---|---|---|---|---|
| MOM price continuation | 7 | +1.33 | 7 | +0.04 | +2.86 | +1.09 | -1.61 (6 of 7 < 0) |
| LEV funding/premium contrarian | 13 | +0.64 | 10 | +0.01 | +0.12 | +0.43 | +0.02 |
| REV price reversal, lottery | 10 | -0.27 | 4 | -0.24 | -0.87 | -0.76 | -0.30 |
| FLOW taker flow, tickets, clientele | 20 | -0.26 | 8 | -0.43 | -0.70 | -0.58 | -0.60 |
| CHAR unsigned characteristics | 16 | -0.00 | 8 | -0.50 | -0.41 | -0.43 | +0.04 |
| ENS combinations | 2 | +0.53 | 2 | -0.20 | +1.54 | -0.34 | -0.60 |

CHAR's pre-cost spread is 0.49, under chance (0.63). LEV's four best are one generation-2 family (pre-cost 1.70
to 1.92); its other nine average +0.12, and the eight registered after generation 2 average 0.00.

### 1.3 Years (MEASURED)

- 2020 decides the ranking. Across ideas the pre-cost reading correlates 0.74 with the 2020 Sharpe and 0.18 with
  the 2022H1 Sharpe. The spread of year Sharpes across ideas is 1.74 in 2020 (1.0 by chance), 1.16 in 2021 and
  1.36 in 2022H1 (1.42 by chance): the structure is in 2020, a little in 2021, and none is visible in 2022H1.
- 2020 against 2022H1 correlates -0.20 across ideas: what earned early tended to lose late. Of the 31 ideas
  positive in 2020, 12 were positive in 2022H1; of the 37 negative in 2020, 18.
- Positive years per idea (by Sharpe sign): none 15, one 21, two 26, three 6.

### 1.4 next30 (MEASURED)

The top30 and next30 readings of the same program over the same days are unrelated: correlation 0.10 (pre-cost
against next30, n = 60), the same sign in 32 of 60. The next30 mean (-0.30) is about minus the cost drag, and its
spread is 1.17 times chance: zero edge plus noise. Whatever structure the top30 readings hold did not carry to
the next thirty coins in the same period. (The coordinator's own counts check out: 42 runs before generation 4
with one next30 reading >= 1.0, 16 above 0, mean -0.265, correlation 0.244; generation 4 round 1 mean -0.106, sd
0.929, correlation -0.589.)

### 1.5 The drags (MEASURED)

G4's doubled costs took 0.33 on average (0.22 to 0.46, sd 0.06). G2's funding stress took 0.69 (0.53 to 0.86, sd
0.08), more than G4 in 60 of 60 books. The books' NET funding over DEV was about nil (mean -0.002 of equity)
against gross flows of 0.73 paid plus received, so G2's drop is a flat charge on gross flows, not a reading of
funding risk. Both drags are near-constants: they shift every after-cost reading down by about 1.0 under G2 and
say nothing about the idea.

### 1.6 What the readings say (JUDGEMENT on the numbers above)

- Two things are systematic, and both are regime-bound and already closed. (i) Continuation of recent winners in
  2020 and 2021 (MOM, and the mirror image of it in the losses of the contrarian REV and FLOW books), reversed in
  2022H1 and absent on next30. (ii) The contrarian funding/premium family of generation 2, the only class ever
  over the bar on DEV, whose one counted trial earned about +0.16 before costs in VAL
  (generations/gen002/REPORT.md, last part).
- Beyond those two the record looks like no edge at all: the 16 unsigned characteristics centre on 0.00 with less
  spread than chance; next30 is unrelated to top30; 2022H1 shows chance dispersion. No class is "consistently
  positive but under the bar" except LEV, whose best member failed in VAL.
- The researchers' sign priors were mostly contrarian (reversal, lottery, attention fade: signs from the equity
  literature) in a period that paid continuation: REV and FLOW are 30 of the 68 ideas, mean pre-cost -0.26.
  Keeping the registered sign was right; but many screens bought verdicts that the known DEV regime predicted.
- The most extreme reading in the record (X-01, -2.13 before costs, below -2.0 in every DEV year) is probably
  partly mechanical: the week's taker-buy VWAP minus taker-sell VWAP contains the bid-ask bounce, and over the
  week's range it ranks coins by spread relative to volatility (from the program text,
  strategies/gen003_x01_taker_vwap_gap.omr; not measured). Its mirror is barred anyway (a descended rule needs a
  parent of 2.5, RESEARCH_PLAYBOOK.md line 217), and its next30 reading (+0.06 after costs) puts the mirror at
  about -0.8 on next30, against G8.

### 1.7 What DEV told about VAL (MEASURED, ledger/trials.jsonl)

DEV to VAL: 1.168 to -0.531, -1.238 to -0.770, 1.453 to 0.384, -0.388 to -0.323, 1.740 to 0.830, 1.499 to -0.249.
Correlation 0.70, slope 0.34, intercept -0.35, carried by the two DEV-negative core books (which also lost) and
by the core books' long bias. The four DEV-positive trials averaged 1.47 on DEV and 0.11 in VAL. Every trial
trailed its own benchmark in VAL (long BTC/ETH 0.921; equal-weight top30 0.279). With the shrinkage of 1.1 (about
one half) and this slope, a DEV reading at the studies' floor of 1.85 before costs predicts a VAL Sharpe after
costs of about 0 to 0.3 (ESTIMATE). DEV can kill; it cannot select. LESSONS 35 says so; the numbers say it more
strongly.

## 2. The instrument (question 2)

### 2.1 The before-cost floor (W2)

1.5 in the rounds (RESEARCH_PLAYBOOK.md lines 214-216, 236-237), 1.85 in the studies (KERNEL_PROPOSALS.md lines
895, 1005, 1084). Origin: the 2026-11-26 review's bar, a TRUE VAL Sharpe of 1.5 after costs plus a weekly drag of
about 0.35 (META_REVIEW_2026-11-26.md lines 159-160); the playbook made it a floor on a DEV READING. A floor
equal to the target on a noisy reading passes about half of the edges exactly at the target: P(reading >= 1.85 |
true 1.5 after costs) = 0.49, P(>= 1.5) = 0.70; at a true 1.0 after costs, 0.21 and 0.39 (MEASURED arithmetic, SE
0.633). With no edge it passes 0.9% (1.5) or 0.2% (1.85) of ideas. Verdict: strict as a detector, RIGHT as a
filter. Readings shrink by about half and keep about a third into VAL (1.7), so a lower floor would admit noise,
not edges. Raising it to 1.85 for a new dataset is a fair price for a re-key.

### 2.2 The cost rate

Top30 and next30: 12.5 bps per side = 5.5 fee + 7 slippage (omr/constants.py line 132, "C2"); no file derives it.
REMEMBERED (unverified): the exchange's base taker fee for USD-M perpetuals is about 4.5 to 5 bps (maker about 2
bps); quoted spreads in top-30 perpetuals run about 0.1 to 3 bps; an order of 15 to 35 USD moves nothing. A 1,000
USD account placing market orders would pay about 5 to 7 bps per side, so 12.5 is about twice that and costs a
weekly book about 0.15 to 0.2 Sharpe (half of the 0.33 G4 drop). Verdicts changed: none. W2 is before costs;
every W3 failure also failed W2; the one top30 trial earned about +0.16 before costs in VAL. TOO STRICT for top30
by 0.15 to 0.2, TOO LENIENT for next30 (ranks 31 to 60 trade with wider books; REMEMBERED), immaterial both ways.
Two facts about a 1,000 USD account that no file states (REMEMBERED for the exchange rules): the engine re-trades
every name whenever any one is 0.01 of equity (10 USD) off target (CONSTITUTION 4; KP-026), and most such trades
would sit under the exchange's minimum order notional (about 5 USDT for most contracts, more for BTC); and live
gross is deploy_scale (0.49 to 0.52 in the trial rows), about 15 to 20 USD per name. Live fills would not follow
the backtest.

### 2.3 G2's funding stress, per leg

constants.py lines 39-40, applied per symbol and settlement. On DEV 0.53 to 0.86 (60 of 60 books), with net
funding about nil (1.5). A market-wide rise in funding lifts what the short leg receives as much as what the long
leg pays: for a neutral book this is a tax, not a scenario. WRONG IN FORM for neutral books (KP-025 is right),
harmless so far: no W4 failure passed W2, and in VAL G1's line of 0.74 binds before G2 does (H11's VAL drop was
0.45).

### 2.4 G6 and its speed limit

Core: 200 circular shifts of the VAL weights, sealed at p <= 0.05; shifts keep a long book's drift, so drift
earns no credit. Top30: 20 stale copies of the book's own weights at 30 days to half of VAL, on common names,
sealed at 0.10 (at most one copy as good); weights correlated above 0.5 with themselves one step (about 26 days)
back fail outright (CONSTITUTION.md lines 511-549). What it cannot credit by construction: any return the book's
month-old weights also earn (persistent premia: carry level, size, low volatility, slow momentum), books slower
than about 50 days, and positions in coins that entered the unit less than one lag before. It does not guard
against luck (LESSONS 14). Verdict: RIGHT for its purpose (skill, not exposure). That it excludes the
best-documented returns in crypto is decision 10, not a defect. On the record (MEASURED) the speed-limit
statistic never came near its limit (median 0.02, max 0.27, T-09): it turned away nothing that was tried. The DEV
paired reading (W7, at most 4 of 10) is looser than the gate (at most 1 of 20).

### 2.5 next30 (W5 >= 0.3 on DEV; G8 > 0 over DEV and VAL, CONSTITUTION.md lines 548-549)

W5 passed 12 of 60 ideas (MEASURED): next30 is centred at minus the cost drag and unrelated to top30 (1.4). An
edge that lives in the top 30 only would fail W5 about 80% of the time, and G8 (a next30 Sharpe > 0 over 5.5
years, SE 0.43, mean about -0.33) about 78% of the time (ESTIMATE). This is the one item that turns away edges
for a reason other than their size: it asks an edge to be universal across two liquidity tiers. As protection
against fitting it is defensible; as written it is STRICT (W5's 0.3 is above G8's 0) and at the same time
cost-lenient (next30 is charged the top30 rate). It is also missing from the power figures (2.8). JUDGEMENT: keep
G8; any later screen should use G8's own line (> 0), or say plainly that W5 is stricter than the gate.

### 2.6 Two of three DEV years (W8)

For a true Sharpe of 1.0 after costs it passes about 91% of the time, at 0.5 about 75% (ESTIMATE, independent
years). LENIENT. The real year problem is that 2020 sets the full-DEV reading (1.3); W7 (the last 365 days
positive) is the item that guards against it, and it did its job (W-01).

### 2.7 The 10-coin minimum of a cross-section (UNIVERSE_MIN_CS, constants.py line 122)

Not binding in top30 (about 28 coins in play). Binding for any sparse per-coin source; together with G8 it means
a source must cover about sixty coins, or the program is flat on next30 (Sharpe 0) and fails G8 by construction.
That is why page views closed (LESSONS 78, 80), and the coverage rule only made it visible early. RIGHT in
mechanics; it makes coverage-limited data unusable whatever their content.

### 2.8 Power is overstated (NEW)

The Tier-1 power of 0.68 to 0.82 at a true 1.5 in top30 (verdict_unit_only of ucalibration_7d923e7e2375986d.json,
MEASURED) is taken with G5 passed automatically and G8 not run: omr/upipeline.py line 829, "CALIBRATION ONLY:
gates for injected universe weights (noisy oracles); G5 passes, G8 not run". The core's 0.81 to 0.905 is likewise
without G8. No document says the power figures are upper bounds; STATE.md open decision 9 (line 536) and LESSONS
12 quote them as the odds. For an edge that exists in top30 only, G8 multiplies them by about 0.2.

### 2.9 The live gate is the real finish line, and nobody has stated it (NEW)

CONSTITUTION.md line 409: going live needs "DSR >= 0.95 on VAL + forward at the then-current trial count" (a rule
defined now, to be built in a later kernel; section 11's heading). With omr/stats.py as coded (V = the variance
of the counted trials' per-day VAL Sharpes, floored at 1/(n-1); N about M), the observed annual Sharpe needed
over VAL plus 60 forward days is 1.71 at M = 6, 1.76 at M = 7, 1.87 at M = 10 (MEASURED arithmetic, V from the
six trial rows). A true Sharpe of 1.5 reaches 1.71 with odds of 0.36; a true 2.0 with 0.70. This line is far
above Tier 1's G1 line (0.74), and it is the one that decides whether the owner's money is ever used.

### 2.10 Too easy anywhere?

Not materially. G6 does not guard luck, and the top30 no-skill rate of a cheap weekly book is unmeasured
(KP-020). For a cheap weekly book with no skill, G1 needs a VAL Sharpe 1.85 standard errors above its expected
-0.33, then G4, G5, G7 and G8; my estimate is well under 1% (JUDGEMENT), and the per-program null-world
measurement (RESEARCH_PLAYBOOK 4b) and the live DSR stand behind it. G1 alone (a one-sided 10% test) would be
easy; Tier 1 is not G1 alone.

### 2.11 Verdict on question 2 (JUDGEMENT)

The instrument did not cause the failure. 62 of 68 ideas failed W2 first, before costs and far from any bar
(median 0.09). Of the six over the floor, one family failed in VAL, two books were regime-bound continuation, and
none was lost to a defect. What the instrument does turn away for reasons other than size: premia and slow books
(G6, by design), top30-only edges (G8, W5), and mirror rules (the sign rule and the descended-rule limit). The
cost rate and G2's form are too strict and changed nothing. Two numbers in the record are too optimistic: the
power figures (2.8), and the implied finish line (2.9).

## 3. Is the goal reachable (question 3)

### 3.1 The bar, end to end (top30 unless said; ESTIMATE from the measured pieces)

- Screen W2 to W8: for a true Sharpe of 1.5 after costs that also lives in next30, about 0.57 (W2 0.70, W5 0.95,
  W7 0.85); if it is half as strong in next30, about 0.43; if it is absent there, about 0.1.
- Corners (G5 at 0.8 and 1.2): about 0.9.
- Tier 1: 0.68 to 0.82 at a true 1.5 (core 0.81 to 0.905 at 0.05; core 0.50 to 0.63 at 1.0), upper bounds (2.8).
- Live: an observed Sharpe of about 1.7 over VAL plus 60 days at M = 6 to 7 (2.9); given Tier 1, about 0.40 at a
  true 1.5 and 0.71 at a true 2.0.
- Product: about 0.13 for a true 1.5 that lives in both tiers; about 0.46 for a true 2.0. "Reasonable odds"
  therefore means a true Sharpe after costs of about 2.0, earned from 2020 to 2025 and on ranks 31 to 60 as well.

### 3.2 Do rules of that size exist here? (REMEMBERED literature, unverified, against the record)

- Timing in BTC/ETH (core). Trend rules' long-run Sharpe in crypto is mostly drift; the part G6 credits (timing
  net of drift) is small, and I know of no credible evidence of it at 1.5 or more after 2021 with free data.
  Record: two trend rules reached VAL 0.38 and 0.83 with G6 p 0.24 and 0.28 (drift); the two non-trend rules
  lost. NO.
- Cross-sectional timing in top30 at a weekly horizon. The published factor work (momentum and reversal at one to
  four weeks, size) used broad universes of hundreds of coins, mostly before 2021, with light cost treatment; in
  the liquid large caps after 2021 the effects are weak and regime-bound. Record: 68 ideas; what exists is
  2020-21 continuation, dead in 2022H1, and one leverage family, dead in VAL. NO.
- Steady premia. The cash-and-carry funding premium (long spot, short perpetual) is positive most of the time,
  roughly 5 to 15% a year in bull markets and low or negative in bear markets; cross-sectional momentum and
  perpetual carry are regime-bound with crash risk; low volatility and size inside the top 30 are mixed.
  Plausible Sharpe after costs over a cycle for the best of them: 0.5 to 1.0, not 2. They cannot pass G6 by
  construction. NO under this scorer; modest at best under another.
- Anything else. Market making and cross-venue arbitrage need speed, rebates, order-book data and several
  accounts; listing and delisting events need news access and fall outside the seasoned universe (90 days);
  liquidation and positioning data fail admission (desk study, LESSONS 66). Not for a 1,000 USD account with free
  data.

ANSWER: NO, not as set up. The goal needs a true Sharpe of about 2.0 after costs that holds across both tiers and
both regimes; nothing in 78 ideas, six counted trials or the literature I know suggests such a rule exists for a
small account in liquid crypto perpetuals with free public data. What would have to be different: an
informational edge (non-public or costly data, or speed) that a 1,000 USD account cannot buy economically; or a
different objective (premia), which pays too little at this size to be worth its risk (3.4); or far more capital.
A change of gates that only lowers the bar (cost rate, G2's form, W5's margin) moves no verdict on the record and
would not create an edge.

### 3.3 What a passing rule would be worth (ESTIMATE)

A market-neutral weekly book runs at about 20 to 25% volatility a year at gross 1 (H11 on DEV: total 0.875 at
Sharpe 1.49, about 0.29 a year at average gross 0.77); live gross is deploy_scale, about 0.5 (0.495 and 0.524 in
the trial rows, CONSTITUTION 11). On 1,000 USD that is about 10 to 12% account volatility: about 150 to 180 USD a
year at a true Sharpe of 1.5, about 200 to 240 USD at 2.0, with a losing year about 1 time in 15 at 1.5. That is
the "golden edge" in money. The project applied this money test to the premium (KP-028 stopped at "some tens of
dollars a year", KERNEL_PROPOSALS.md line 776) but never to the search itself; no file I found tells the owner
what a success would earn.

### 3.4 Decision 10 ("what the scorer should credit"), either way

- (A) Timing only, as now. The scorer keeps refusing what the record shows; the owner's money is never at risk
  because nothing passes. Cost: researcher time. Expected gain: about zero.
- (B) Credit premia too. A gate redesign (a guard against drift and tilt, for instance a longer forward period
  scaled to the family, KP-010), both calibrations again (about 13 machine hours) and audits. What could then
  pass: a carry, momentum or low-volatility tilt with a true Sharpe of perhaps 0.5 to 1.0. On 1,000 USD at gross
  0.5: about 50 to 100 USD a year expected, with crash half-years of about -5 to -15% (the continuation class
  lost 1.6 Sharpe units on average in 2022H1 alone, MEASURED). The cash-and-carry premium proper needs a spot leg
  the kernel does not have and earns about 20 to 60 USD a year at this size. For scale (REMEMBERED; rates move):
  low-risk dollar yields of about 4 to 5% a year in 2023-2025, about 40 to 50 USD, without the tail.
- JUDGEMENT: under the owner's own rule ("it is okay to not earn than to lose", KERNEL_PROPOSALS.md line 783),
  (B) buys a small premium with a crash tail at the cost of a rebuild. Answer (A), and say why in money.

## 4. What next (question 4)

Ranked by worth. Odds are mine: that the step ends in a rule that passes on held-back data AND the live line, and
is worth trading at 1,000 USD.

### Step 1 (recommended). Stop the edge search as set up; give the owner one plain-money page

- What: keep the kernel sealed and the search parked; put to him on one page the bar (3.1), what a success would
  earn (3.3), decision 10 in money (3.4), and that no candidate below is better than about 1 in 100. Close
  decision 10 as (A) unless he says otherwise.
- Odds: not a search. It is the step that best protects his money and time.
- Cost: about half a coordinator day; no machine time.
- Rule, written now: no round restarts on a bare "continue". A round restarts only on a new fact: a source or an
  idea of his, more capital, or a changed objective (decision 10 answered (B)).
- Inside the coordinator's delegation (desk work; parking was its own recommendation). Ending the project is the
  owner's decision.

### Step 2 (only if, having read the page, he still wants search effort spent; NOT recommended)

- What: one pre-registered wide screen of SYMMETRIC timing rules on BTC/ETH in unit core (long and short, not
  "long when X"). It is the only arena inside the kernel not searched since generation 1 in this form; it has the
  lowest costs (7.5 bps), the strongest G6 (0.05, 200 shifts), measured power at 1.0 and 1.5, and G8 there is the
  eight-coin veto, not next30. Against it: two highly correlated assets (CONSTITUTION 12), and the history of BTC
  is the best-remembered of all (KP-010), so DEV readings are optimistic.
- Odds: about 1 in 100.
- Cost: one researcher day (one usage window); under one machine hour of sandbox; at most one counted trial (M
  rises by one).
- Pass rule, fixed before any run: 8 to 10 ideas, at most two per mechanism class, each with its sign, defaults
  and the outside evidence of its size; average exposure over DEV within +-0.2 of zero, so drift cannot carry it;
  one default run each. A survivor needs DEV Sharpe >= 1.5 AND each of 2020, 2021 and 2022H1 positive AND at
  least 1.0 above a control with the same average exposure (LESSONS 11) AND a stale copy of its own weights
  lagged 30 days earning under half its DEV Sharpe; then both G5 corners positive and the coordinator's reading;
  at most one counted trial. No survivor: the arena is closed.
- Inside the delegation (a round inside the kernel as it is), but I would not order it without the owner's answer
  to the page.

### Rejected

- (a) A slower retry of the news index. The access problem is a detail: three of four retries were answered
  (kp031 note lines 299-312), and a client at one request a minute would probably be served. The value is the
  problem: 37 of 114 names are ordinary words or other subjects, item dating is undocumented, the day's total
  moves about threefold, the outside evidence is weak and of mixed sign, and a per-coin source must also cover
  next30 for G8. Odds well under 1 in 200; about one day plus a few hours of requests. REJECT.
- (b) A DEV study of steady premia in top30. The question that matters to the owner (is it worth it at 1,000 USD)
  is answered by arithmetic (3.4); 2.5 years of DEV with one bull and one crash would not change it, and nothing
  could pass without his change of the gates. REJECT now; it becomes the first step only if he answers decision
  10 with (B).
- (c) Another horizon inside the kernel. The kernel admits holding periods of about 5 to 25 days (costs below;
  the speed limit and the 90-day lookback above). Weekly is inside; two to three weeks saves perhaps 0.1 of cost
  drag (churn and drift do not fall, KP-026) and is the continuation horizon that died in 2022H1. Under 1 in 200.
  REJECT.
- (d) Unit core: Step 2.
- (e) Another top30 wide screen. Of the 47 ideas without a continuation design registered since 2026-11-27
  (generation 3 rounds 3 to 5, generation 4, the two studies), none reached the floor of 1.5 before costs (best
  1.34, T-09; MEASURED); the researcher found the space thin (LESSONS 61). Under 1 in 200. REJECT.
- (f) Stopping: Step 1.
- (g, not on the list) A counted trial for a near miss (W-01, X-09): barred by the playbook (each failed its
  screen; X-09 was DEV-informed by design), and their VAL odds are close to the no-skill rate. REJECT.
- (h, not on the list) A paper forward test of a DEV candidate, or the forward recorder: forward data come at one
  year per year, with a Sharpe standard error of 1.0 per year. Useless at this scale. REJECT.

## 5. The process (question 5)

What worked and should stay: pre-registration on the remote before any run; pass rules and data rules before
data; DEV only until a counted trial; one counted trial in generations 2 to 5; premise tests before builds;
closures by rule. The 2026-11-26 review's changes (stop list, bar check, descended-rule limit, weight on the last
year of DEV) held up: W7 stopped W-01, the stop list prevented re-runs.

What should change in the playbook:
- P1. Add the finish line to the bar check: each hypothesis states the true Sharpe it needs for Tier 1 AND for
  the live DSR at the current M (an observed 1.7 to 1.9), and what it would earn at the owner's account size.
- P2. A stopping rule agreed with the owner: after a meta-review puts every candidate under 1 in 100, the default
  is parked, and a one-word reply does not restart rounds; a new fact does (Step 1).
- P3. At registration, state each idea's expected exposure to the two DEV regimes (2020-21 continuation, 2022H1
  reversal). A contrarian idea (against a recent move, flow or attention) was expected to fail W2 in this DEV,
  orthogonalised to the move or not: REV and FLOW, mostly contrarian, are 30 of the 68 ideas, mean pre-cost
  -0.26.
- P4. Quote the power figures as upper bounds (G5 passed, G8 not run in the oracle); include the cost drag in
  every chance rate written for a next30 count rule.
- P5. Use G8's own line (> 0) for next30 in any later screen, or say that W5 is stricter than the gate.
- P6. One owner-facing page, kept current. STATE.md is 605 lines; the owner answers in one word.

What the coordinator got wrong or left unexamined:
- The live bar (2.9) and the overstated power (2.8): the bar the owner has been shown is Tier 1's, not the one
  that decides whether his money is used.
- The money test was applied to the premium (KP-028) and never to the timing search; the owner was never told
  that a success would earn about 150 to 240 USD a year (3.3).
- The count rule of the tier premise test was given a chance rate without the cost drag: "one such reading in
  about 18 ... three or more of twelve in about 3 rounds of 100" (KERNEL_PROPOSALS.md lines 828-829) and "two or
  more of twelve happen in about 14 rounds of 100" (LESSONS line 350). With next30 centred at the drag the rates
  are 1 in 26 to 1 in 56 per reading, and 2 to 8 in 100 for two or more of twelve (MEASURED arithmetic). The rule
  (k >= 3) was fixed in advance and the closure stands; the sentences are wrong.
- Standards moved: core timing ideas were withdrawn on 2026-11-26 for want of outside evidence
  (KERNEL_PROPOSALS.md lines 729-735); the next day the same requirement was waived for top30 wide screens
  (RESEARCH_PLAYBOOK.md lines 227-231). The 47 non-continuation ideas registered without it then passed W2 0
  times. The waiver bought nothing, and core was never screened in the cheaper form.
- The odds stated before the premise studies ("well under one in ten", "under one in ten", "a few chances in a
  hundred"; KERNEL_PROPOSALS.md lines 881-882, 999-1000, 1068-1069) were generous: the six study hypotheses read
  -0.89 to +0.24 before costs against 1.85. Fine as caution, but each study cost a day.

The rulings asked about:
- The reading of "continue" (KERNEL_PROPOSALS.md lines 1147-1153): SOUND as a reading (the owner's pattern is to
  delegate; the limits are stated; a review is cheap and due). But a fifth delegated step in four days should not
  be more search by default: the right use of this one is Step 1, the money page, before any round.
- KP-030's flat weeks (lines 1043-1045): SOUND. To lift a pre-cost -0.150 to 1.85, the 14 flat weeks of 113 would
  have needed about +2.2 weekly standard deviations each (ESTIMATE); every other item failed too. The new rule
  (count the decisions without a cross-section, stop above 10%) is the right fix.
- The news index's refusals (lines 1121-1127): SOUND under the rule written in advance, but the closure was
  procedural, not evidential; the decisive reasons are the value ones (4, (a)), and the record should lead with
  them. The client also sent requests 107 to 110 after a second refusal, against a stricter reading of its brief
  (kp031 note lines 323-325); flagged by the researcher, harmless.

## 6. Contradictions, stale texts and errors (for the coordinator)

1. STATE.md line 91: "Generation 3 is the research step now running (2026-11-26 ...)": stale since 2026-11-27.
2. STATE.md lines 77-87 ("How a generation runs (as done in generation 1)", "3 to 5 hypotheses") and
   RESEARCH_PLAYBOOK.md line 32 ("3 to 5 hypotheses") against section 8b (lines 232-233, ten to twelve; round 5
   registered thirteen) and the studies (at most six or three).
3. STATE.md lines 484-486, "New for a researcher: tf_last and tf_mean ...": stale (in use since generation 3,
   round 1).
4. STATE.md lines 535-537 (open decision 9) and LESSONS 12 (lines 169-172): Tier-1 power quoted as the odds; it
   is an upper bound (G5 passed, G8 not run; omr/upipeline.py line 829). Neither states the live line (2.9).
5. KERNEL_PROPOSALS.md lines 828-829 and LESSONS 62 (line 350): chance rates without the next30 cost drag
   (section 5).
6. RESEARCH_PLAYBOOK.md line 181: the full suite takes "about 45 minutes"; the three closes took 31 min 49 s, 31
   min 58 s and 28 min 52 s (STATE.md lines 357-358, 426-427, 473-474).
7. LESSONS 42 (lines 225-226): "a DEV Sharpe of about 0.7 before either stress to survive both". G2's drop is
   0.53 to 0.86 (mean 0.69, 60 books, MEASURED): 0.7 is the mean, not a line that survives. Flagged on
   2026-11-26, unchanged.
8. LESSONS 6 and 7 (lines 157-161): core no-skill rates and power at G6 0.10 from the first calibration; core has
   been sealed at 0.05 since 2026-11-26 (LESSONS 37). Labelled by artifact, but they read as current.
9. omr/constants.py line 125 ("PROVISIONAL") and CONSTITUTION.md line 473 ("NOT in force until the human
   approves"): still open as KP-027 and KP-024; they need a text re-key.
10. KERNEL_PROPOSALS.md line 1149 lists the delegated decisions of 2026-11-25, 26 and 27 and omits the first one
    of 2026-11-23 (KP-015; STATE.md lines 216-217). Trivial.
11. No contradiction found between the logged readings and the reports: every number I re-counted from
    ledger/sandbox_log.jsonl, ledger/trials.jsonl and the two study run logs agrees with the REPORT tables,
    STATE.md and the LESSONS counts (to the digits printed).

## Appendix A. The 68 top30 ideas (MEASURED from the logs; years typed from the REPORT and PLAN tables)

DEV = Sharpe after costs; pre = pre-cost (c = crude estimate); G4, G2 = DEV readings; nx30 = next30 DEV Sharpe;
sl = speed-limit maximum at 1-3 steps; A, B = paired reading (stale copies at least as good of 10; book median
over the last 365 days); SR = per-year Sharpe 2020 / 2021 / 2022H1; W fails = the wide screen recomputed by me
with W2 at 1.5 (2 = W2 ... 8 = W8; "-" readings not taken count as passed, so the "none" of three generation-2
round-3 books only means no reading was taken: they were stopped by their own cost ceiling). Rows:
generation.round and name; classes as in 1.2.

```
idea                   cls     DEV    pre     G4     G2   nx30    sl  A      B SR 20/21/22H1     W fails
g2.1 resid_reversal    REV   -1.57  -1.11   -2.02  -2.18  -1.03 -0.00  1  -0.07 -4.0/-0.6/-0.5    234578
g2.1 activity_fade     FLOW   0.17   0.48   -0.14  -0.46  -0.33  0.01  1   0.90 -1.1/0.6/1.1      2345
g2.1 small_tickets     FLOW  -0.21   0.07c      -      -      -     -  -      - 1.4/0.2/-3.5      2
g2.1 absorbed_flow     FLOW  -1.25  -0.81c      -      -      -     -  -      - -0.1/-1.8/-1.5    28
g2.2 resid_skew        REV   -1.91  -1.54c      -      -      -     -  -      - -2.5/-2.1/-1.0    28
g2.2 prior_month_rever REV    0.38   0.71    0.06  -0.30  -0.79  0.03  8  -0.66 -0.6/0.3/2.2      2457
g2.2 resid_momentum    MOM    0.95   1.43c      -      -      -     -  -      - 3.2/1.0/-2.2      2
g2.3 premium_shock     LEV    0.82   1.70c      -      -      -     -  -      - 2.0/0.2/1.2       none
g2.3 funding_shock     LEV    1.20   1.92c      -      -      -     -  -      - 1.5/2.4/-0.8      none
g2.3 unrewarded_premiu LEV    0.98   1.76c      -      -      -     -  -      - 1.1/1.2/0.4       none
g2.4 averaged_funding_ LEV    1.49   1.82    1.17   0.74   0.64  0.04  -      - 0.9/2.3/0.4       none
g2.4 averaged_unreward LEV    0.73   1.13c      -      -      -     -  -      - -0.2/1.3/0.6      2
g3.1 weekend_share     REV   -1.35  -0.94   -1.76  -2.00   0.22  0.01  8  -1.74 -0.5/-1.3/-2.5    234578
g3.1 heavy_hours       REV   -0.26   0.19   -0.70  -1.03   0.01 -0.00  9  -1.20 0.7/-0.2/-1.7     234578
g3.1 storm_share       REV    0.35   0.77   -0.07  -0.38  -0.74  0.03  6  -0.81 0.8/-0.1/0.7      23457
g3.2 multiweek_momentu MOM    0.54   0.77    0.31  -0.01  -0.10 -0.02  9  -1.43 2.0/1.2/-2.7      2457
g3.2 jump_continuation MOM    0.71   0.96    0.45   0.10  -0.82  0.02 10  -1.79 2.4/0.9/-2.3      257
g3.2 week_continuation MOM    0.84   1.17    0.50   0.31  -0.31  0.02  5  -0.76 2.9/0.4/-0.7      257
W-01 high_anchor       MOM    1.56   1.82    1.30   0.89   0.60  0.13  6  -0.55 3.7/1.8/-2.1      7
W-02 cost_basis        MOM    1.05   1.30    0.79   0.44   0.76 -0.01  9  -0.76 3.5/0.8/-2.3      27
W-03 vol_shock         FLOW  -0.28   0.06   -0.61  -0.83   0.06  0.00  0   1.33 -1.5/0.0/0.5      2345
W-04 illiquidity_shock CHAR  -0.16   0.22   -0.53  -0.87  -0.41 -0.01  1   0.91 -1.5/-0.3/1.2     23458
W-05 us_session_shift  FLOW  -0.54  -0.11   -0.96  -1.22  -1.37 -0.01  1   0.57 -0.6/-1.8/1.5     23458
W-06 weekend_tilt      FLOW  -2.34  -1.93   -2.75  -2.98  -0.51  0.02  8  -0.82 -2.8/-3.3/-0.7    234578
W-07 wick_absorption   FLOW  -0.93  -0.64   -1.22  -1.66  -0.90  0.08  7  -1.15 -0.5/-2.2/1.5     234578
W-08 decoupling        FLOW  -0.18   0.17   -0.52  -0.82  -0.50  0.03  0   0.98 -0.9/0.0/0.4      2345
W-09 volume_trend      FLOW  -0.38  -0.15   -0.60  -1.00   0.10 -0.01 10  -2.15 2.1/-0.9/-2.4     234578
W-10 basis_instability LEV   -0.19   0.19   -0.57  -0.86   0.67  0.01  9  -2.01 -0.2/-0.3/0.0     23478
W-11 ensemble          ENS    0.37   0.72    0.02  -0.28   0.03  0.02  2   0.25 1.4/-0.2/0.2      245
X-01 taker_vwap_gap    FLOW  -2.51  -2.13   -2.89  -3.23   0.06  0.03  9  -2.27 -2.7/-2.0/-3.5    234578
X-02 vwap_twap_gap     FLOW   0.22   0.60   -0.16  -0.45   0.52 -0.01  6  -0.48 0.6/0.6/-0.8      2347
X-03 impact_asymmetry  FLOW  -0.78  -0.54   -1.02  -1.45  -1.50  0.17 10  -0.18 -2.2/-0.6/0.1     234578
X-04 informed_flow     FLOW  -0.74  -0.45   -1.04  -1.50  -0.45  0.05  5  -0.44 -1.9/-0.3/-0.5    234578
X-05 stealth_flow      FLOW  -1.09  -0.63   -1.54  -1.91  -0.06  0.03 10  -1.03 -0.3/-1.9/-0.4    234578
X-06 flow_toxicity     CHAR  -0.31   0.06   -0.68  -1.01  -0.62  0.05  6  -1.18 1.7/-1.1/-1.0     234578
X-07 convexity_shift   CHAR  -0.49  -0.17   -0.81  -1.18  -2.03 -0.00  4   1.05 -0.6/-1.1/0.9     23458
X-08 price_delay       CHAR  -0.26   0.05   -0.56  -0.93   1.30  0.01  1   0.75 1.1/-1.6/0.8      234
X-09 state_continuatio MOM    1.62   1.88    1.36   1.03   0.11 -0.02  2   0.58 2.3/1.5/1.0       5
X-10 stress_reversal   REV   -0.34   0.00   -0.68  -0.91  -0.38 -0.01  8  -0.58 0.7/-1.1/-0.1     234578
Y-01 kurtosis          CHAR  -0.89  -0.57   -1.21  -1.63  -0.37  0.04 10  -3.15 -0.9/0.0/-3.2     234578
Y-02 vol_of_vol        CHAR  -0.15   0.12   -0.42  -0.82  -0.50  0.07  0   2.35 0.5/-0.6/0.4      2345
Y-03 beta_instability  CHAR   0.66   0.89    0.42   0.08  -0.78  0.10  3   0.79 0.6/0.2/1.5       25
Y-04 volume_cv         CHAR   0.14   0.40   -0.12  -0.54  -0.75  0.03  1   1.83 0.0/-0.1/1.2      2345
Y-05 noise_ratio       CHAR  -1.05  -0.73   -1.37  -1.83   0.46  0.01  8  -1.14 -2.2/-0.5/-0.5    23478
Y-06 wick_share        CHAR  -0.65  -0.36   -0.95  -1.39  -0.75  0.11  5  -0.08 -0.3/-1.3/0.5     234578
Y-07 vol_feedback      CHAR  -0.90  -0.57   -1.23  -1.58  -0.74  0.01  3   0.48 -2.7/0.4/-1.2     23458
Y-08 volume_coupling   CHAR   0.15   0.49   -0.19  -0.61  -0.35  0.02  8  -0.77 1.7/-1.0/0.8      23457
Y-09 volume_commonalit CHAR   0.59   0.84    0.34  -0.13  -0.43  0.05  2   0.89 1.4/0.3/0.4       245
Y-10 premium_commonali LEV   -0.68  -0.41   -0.95  -1.41   0.02 -0.00  7  -0.26 -1.8/-0.2/-0.4    234578
Y-11 ensemble          ENS    0.01   0.35   -0.33  -0.69  -0.43  0.02  3  -0.06 1.6/-0.5/-1.4     234578
Y-12 leverage_state_ku CHAR  -0.90  -0.52   -1.27  -1.61  -0.52  0.04  5  -0.53 -3.7/0.3/0.0      23457
Y-13 noise_state_rever REV   -0.37  -0.01   -0.73  -0.91   0.71 -0.01  2   0.00 -0.1/-1.1/0.4     2348
T-01 btc_catchup       CHAR  -0.54  -0.14   -0.95  -1.22  -0.57 -0.01  6  -0.95 -0.2/-0.6/-0.8    234578
T-02 impact_reversal   REV   -0.98  -0.63   -1.34  -1.52   1.26 -0.00  4  -0.56 -0.6/-1.7/-0.5    23478
T-03 premium_feedback  LEV    0.56   0.83    0.30  -0.14  -1.40  0.08  6  -0.27 1.3/1.3/-1.6      2457
T-04 leverage_loading  LEV   -0.41  -0.14   -0.68  -1.08   0.39  0.02  0   0.78 -0.3/-1.1/1.8     2348
T-05 premium_volume    LEV   -0.06   0.21   -0.34  -0.77  -1.08 -0.00  6  -0.10 -0.4/0.4/-0.6     234578
T-06 rally_tickets     FLOW   0.09   0.36   -0.17  -0.64   0.02  0.03  9  -1.50 0.7/1.0/-2.5      23457
T-07 move_tickets      FLOW  -0.58  -0.30   -0.87  -1.39   0.10  0.05  9  -1.77 0.8/-1.2/-1.2     234578
T-08 volume_lead       FLOW   0.22   0.51   -0.07  -0.64  -0.98  0.22  1   1.78 -1.6/0.7/2.2      2345
T-09 gain_chasing      FLOW   1.10   1.34    0.86   0.34   0.55  0.27  5  -0.19 0.7/2.3/-0.9      27
T-10 premium_tickets   LEV   -1.43  -1.13   -1.73  -2.20   1.56  0.00  6  -1.25 -1.3/-1.8/-1.1    23478
H-S1 share_shift       LEV   -0.21   0.19   -0.61  -1.03  -0.87 -0.01  0   1.25 -1.3/-0.0/0.7     23458
H-S2 spot_flow         FLOW  -1.22  -0.89   -1.54  -1.94  -1.10  0.10  6  -0.46 -2.7/-0.9/-0.4    234578
H-S4 rally_carrier     LEV   -0.04   0.24   -0.32  -0.84   0.17  0.04  8  -0.96 0.4/-0.3/-0.1     234578
H-M1 signed_jumps      REV   -0.51  -0.11   -0.92  -1.23  -1.40  0.00  3   0.26 -2.5/0.3/0.1      2345
H-M2 impact_shock      CHAR  -0.39  -0.04   -0.73  -0.99  -0.86 -0.02  3  -0.05 -1.4/0.3/-0.6     234578
H-M3 buy_bunching      FLOW  -0.60  -0.15   -1.06  -1.41  -1.52  0.06  4  -0.33 -1.4/-0.0/-1.0    234578
```

## Appendix B. How the numbers were made

Scripts in this folder, each run from the project root with `.venv\Scripts\python.exe -I -B <script>`:
- ideas.py: the 68 ideas, their log rows and the per-year Sharpes typed from the reports (sources in its
  comments).
- analyse.py: the distributions, classes, years, next30 and drag statistics of section 1 (analyse_out.txt).
- checks.py: the coordinator's next30 counts, the count-rule chance rates, the six trials' DEV-to-VAL fit, the
  live DSR line from omr/stats.py's formula, and the screen and G1 probabilities (section 2).
- verdict.py: the verdict blocks only of the two sealed calibration artifacts (verdict_out.txt).
- table.py, studies.py, trials.py, gen002_years.py, hyps.py, appendix.py: listings used above. What I could not
  check: whether the exchange's fee schedule, minimum order sizes and spreads are as I remember them (no
  network); whether the news index would serve a slower client; any VAL number beyond the trial rows; the program
  texts of all 68 ideas (I read three) and so the class of each idea is my reading of its stated mechanism.

## Coordinator's note (2026-11-29; appended by the coordinator, nothing above is changed)

- This is the independent reviewer's text as delivered, saved from the session's scratch folder. The reviewer
  changed no project file, ran no evaluation and used no network (git status was clean before and after).
- Checked by the coordinator with its own script on the summary logs, and found as stated: 60 measured
  before-cost readings (54 sandbox programs with a G4 reading and the six study defaults) with a median of 0.06
  and a mean of 0.09, three of them at 1.5 or more (X-09 1.88, W-01 1.82, the averaged funding shock 1.82),
  which with the three generation-2 books estimated crudely are the review's six of 68; G4's drop 0.32 on
  average (0.22 to 0.46); next30 at 0.3 or more in 12 of 60, mean -0.30; the six DEV and VAL pairs of the
  counted trials and their deploy scales (0.21 to 0.52); the live line, 1.71, 1.76 and 1.87 at M = 6, 7 and 10,
  by the CONSTITUTION's DSR formula (lines 171 to 173) on the six VAL Sharpes. The two texts the new findings rest on read as
  quoted: omr/upipeline.py, evaluate_weights_u ("G5 passes, G8 not run"), and CONSTITUTION 11, item 4.
- Not checked by the coordinator: the class labels and the per-year table (typed by the reviewer from the
  reports); the end-to-end product of section 3.1 (an estimate that treats its steps as independent); the fees,
  spreads and literature given from memory.
- Accepted. The answer to question 3: the goal is not reachable as set up. The two omissions of sections 2.8
  and 2.9 are the coordinator's own: the bar it showed the human was Tier 1's, quoted as odds, and never the
  line that decides whether his money is used. The money test of section 3.3 should have been made on
  2026-11-27, when it was made for the premium. The errors of section 6 are corrected in the commit that saves
  this file where they stand in the records (items 1 to 8 and 10); item 9 is kernel text and stays filed as
  KP-024 and KP-027.
- Decided. Step 1 is taken: the edge search as set up is stopped, and the human gets the bar, the money and
  decision 10 on one plain page (its content is recorded in KERNEL_PROPOSALS.md). Step 2 is not ordered. The
  playbook is amended (section 8c). W5 stays at 0.3 and is now said to be stricter than the gate it stands for.
- On the one-word reply. The review proposes that a bare "continue" should not restart rounds. The coordinator
  does not take the human's word from him; it tells him beforehand what one word will do. After this page,
  "continue" orders Step 2 and nothing else: the one screen the review ranks least bad, at about 1 in 100. After
  that screen the same word orders nothing, because nothing is left that the coordinator can name. A new fact
  (an idea or a source of his, more capital, a changed goal) is tested as before. Stopping the project, and
  what the scorer credits, stay his decisions.
