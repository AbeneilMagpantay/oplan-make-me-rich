# Generation 11 - REPORT (round 1: the premise study of the human's idea that BTC's move is the signal for trading the alt coins, at horizons under a week, KP-039), 2026-12-06

Written by the coordinator, which ran the readings itself (PLAN.md, section 12, ruling 6). The plan, frozen at
23:35 on 2026-12-06 (sha256 79e3f00ae3413a7612c0e5adb7b8068976ff25970166c9ad42c5e111b4003c9a, commit 4aee205), is
the measure of everything here; nothing was changed after the freeze.

## 1. The outcome

CLOSED. No hypothesis clears the first bar: all five fail S2. By rule 7 of KP-039 the idea is closed: BTC's move
as the signal for trading the alt coins, at horizons under a week as at a week. No control, late copy or corner
was due. No counted trial; no ledger row; M stays 6; ninety-eight ideas screened or scored (the five rules of
this study counted singly, as in generation 9), none passing.

## 2. The readings (stage 2; 2026-12-06, 23:35:42 to 23:46:33; one call for the whole order; 5 evaluations of 14)

DEV Sharpe after costs (before costs; at twice the costs), the floor of the arena, and the yearly parts. Arena T:
the kernel's top30 other than BTC, 12.5 bps per side, 791 days from 2020-05-01. Arena E: ETH with a BTC leg, 7.5
bps per side, 912 days.

| Run | Arena | The rule | Sharpe | Floor | 2020 | 2021 | 2022H1 | First bar |
|---|---|---|---|---|---|---|---|---|
| H1 | T | after a BTC shock hour, the alt basket in BTC's direction, 24 h | -0.583 (-0.365; -0.799) | 1.611 | -0.733 | -0.617 | -0.612 | fails S2, S3 |
| H2 | T | after a BTC shock hour, long the lowest fifth of residuals to BTC, short the highest, 24 h | 1.182 (1.817; 0.483) | 1.611 | 0.175 | 0.918 | 2.191 | fails S2 |
| H3 | E | after a BTC shock hour, ETH against BTC in BTC's direction, 24 h | 0.425 (1.139; -0.284) | 1.500 | 0.423 | 0.359 | 0.554 | fails S2 |
| G1 | E | after a 6-hour BTC move beyond 2 percent, ETH against BTC, 24-hour timer | -1.726 (0.087; -3.484) | 1.500 | -1.256 | -2.149 | -1.634 | fails S2, S3 |
| G2 | T | after 6 hours of BTC taker flow beyond 0.15 one-sided, the alt basket, 24-hour timer | -0.246 (-0.002; -0.487) | 1.611 | -0.442 | 0.000 | 0.000 | fails S2, S3 |

S0 and S1 hold for all five (average net within 0.01 of zero in every book). Other figures of the rows: hours in
a position 2,649 (H1, H2), 3,138 (H3), 16,458 (G1), 767 (G2); turnover 259, 304, 311, 1,579 and 52; the largest
fall 82.0, 8.9, 15.3, 73.3 and 15.3 percent; total return -76.0, +77.4, +12.5, -70.3 and -7.9 percent.

## 3. What the readings say

- Following BTC did not pay. H1, the plain reading of the idea, lost before costs as well as after, in every
  yearly part. G2, the same basket driven by BTC's taker flow, earned nothing before costs in the one year its
  trigger fired. By the close of the hour in which BTC moves, the alt coins have moved with it; what is left for
  the next day is not in BTC's direction.
- The pair of ETH against BTC earned a little before costs after a shock hour (H3: 1.139) and nothing after an
  ordinary six-hour move (G1: 0.087); costs took most of the first and far more than all of the second, which is
  in a position three hours in four and turned over five times as much.
- The one positive reading runs AGAINST the idea's plain sense. H2 does not follow BTC; it bets that the alt
  coins that moved most relative to BTC in the shock hour fall back and those that moved least catch up. It read
  1.182 after costs and 1.817 before, positive in each yearly part and rising, and stayed positive at twice the
  costs (0.483). It fails S2 by 0.43; its control, late copy and corners were therefore not read, so nothing is
  known of whether BTC's shock adds anything to a plain reversal of the coins' own moves (S4).
- G2 by its own threshold: its trigger fired on 78 rows of 2020 and on none later (the counts of stage 1b), so
  its two later parts read exactly zero and S3 could not hold. It fails as filed, on its threshold, not on a
  finding about taker flow in 2021 or 2022.

## 4. The near miss, weighed

H2's 1.182 is the highest first reading of a registered rule in generations 6 to 11 (the others' best: 0.34,
-0.06, -0.36, -0.30, 0.12). It does not pass, and the bar is not moved after the reading. What the record says
about such a number: of the six counted trials, the four whose DEV Sharpe lay between 1.17 and 1.74 read -0.531,
0.384, 0.830 and -0.249 on the held-back years, where an observed 1.71 is needed (1.76 for a seventh trial). A rule chosen now from variants of H2 would carry this
reading's luck with it. The coordinator advises against a counted trial of H2 and against a round of variants;
both would be the human's own order, and each is defined for him in STATE.md, decision 29.

## 5. What made-up data had shown about the tool before any reading

On a world with a planted two-hour delay H1 read 4.950 and its control -1.301; on twenty worlds with no effect
no hypothesis cleared its floor in any; a misaligned copy won where the aligned rule lost; where the coins' own
move drove the next hours, S4 failed as it must. Before the freeze the kernel's own in-play matrix and its own
runs of six fixed books were compared with the study's on real rows, and the masks were rebuilt at every cut of
the truncation test: zero differences. So the tool finds a lagged response where one exists and is aligned with
the kernel; on DEV the alt coins' response to BTC had no lag that pays.

## 6. The gate

The coordinator's gate after the readings (2026-12-06, 23:46): the plan and the four gated files byte for byte
those of the freeze; the kernel lock's hash the plan's, the lock verified against the kernel's files by the
commit gate at the freeze, less than a minute before the readings began; the run log's five rows chained from the
plan's hash, in the registered order H1, H2, H3, G1, G2, each once, every status "ok"; every truncation test and
hold check passed; the independent engine within 3.2e-15 of the kernel's on every row, events identical. The
runner was started once, by the coordinator, and was not cut. Run log sha256
d25c7fad0bea44856d5879a8f96b351168adbd864aacd21b361a26723ff7f68a; its last row
4419e6ed9d39a8f3a32799a7a4e21bd5c0d2f06c065f2cee5081c04e5cc88092. The ledger is unchanged.

## 7. On the way

- The second assistant's two hypotheses were filed blind at 21:24 and coded word for word. One of its four
  sources named the wrong journal and one misdescribed its paper's mechanism; of the researcher's nine, four
  were described loosely. All thirteen papers exist; none was struck.
- The independent reader found no blocking defect and six should-fix items, settled by rulings and by two checks
  on real rows that compute no score. No gated file changed after stage 1b.
- The researcher changed one made-up world after a made-up result and said so (the plan's question 19).

## 8. What is closed, and what the reading does not show

Closed: BTC's own move (its hourly shock, its six-hour move, its taker flow) as the signal for trading the alt
coins or ETH over the following hours to days, joining the fifteen weekly rules of the family. It is not
proposed again. Not shown: anything inside the hour (the store has hourly bars only); other signals of BTC; and,
for H2, whether its reading belongs to BTC's shock or to the coins' own reversal, since its control was not due.

## 9. Files

generations/gen011/PLAN.md (version 2 with section 12, frozen); studies/kp039/ (g11_panel, g11_signals,
g11_eval, g11_run; the counts, the engine check, the pre-checks, the synthetic tests and their result files;
g11_run_log.jsonl, g11_summary.json; README.md); notes/gen011_call_for_hypotheses.md,
notes/gen011_hypotheses_gemini.md, notes/gen011_result_note_to_second.md; KERNEL_PROPOSALS.md (the entries of
2026-12-06 on KP-039).
