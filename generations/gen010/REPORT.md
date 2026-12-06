# Generation 10 - REPORT (round 1: the premise study of the human's idea that 45 days of BTC are enough because more data can be made from them, KP-038), 2026-12-06

Written by the coordinator, which ran the readings itself (PLAN.md, section 12, ruling 12). The plan, frozen at
20:25 (sha256 7c05210cd3bb4778da52dd6652cf6a24003f4af5bf88ede9b1b361dbda819194, commit 55f401e), is the measure
of everything here; nothing was changed after the freeze.

## 1. The outcome

CLOSED AT THE FIRST BAR. No arm clears S2 or S3. The human's idea, that 45 days of BTC are enough because more
data can be made from them, with a recursively self-improving loop run on it, does not hold where it could be
judged: on 855 real days that no pick had seen, the loop's picks are worth nothing after costs, and data made
from the piece makes them worse, not better. By rule 9 the idea is closed and is not applied to his recording.
No counted trial; no ledger row; M stays 6; ninety-three ideas screened or scored, none passing.

## 2. The readings (stage 2; 2026-12-06, 20:25:52 to 20:26:17; one call for the whole order; 6 evaluations of 14)

Joined out-of-sample account over 19 scored pieces, 855 days (313 in 2020, 365 in 2021, 177 in 2022), scored by
the kernel's own engine at 7.5 bps per side with funding. Sharpe after costs (before costs); the parts by year;
the average position; changes of direction. Floor of S2: 1.549.

| Run | Learning set | Sharpe | 2020 | 2021 | 2022 | Avg position | Changes | First bar |
|---|---|---|---|---|---|---|---|---|
| A | the real piece alone | 0.124 (0.477) | -0.054 | 0.576 | 0.022 | -0.013 | 130 | fails S2, S3 |
| B1 | + 20 paths of reshuffled 72-row blocks | -0.736 (-0.024) | -0.075 | -0.761 | -1.839 | 0.020 | 311 | fails S2, S3 |
| B2 | + 20 paths of a drift and volatility model | -0.089 (0.101) | 0.106 | -0.396 | 0.390 | -0.004 | 88 | fails S2, S3 |
| B3 | + 20 paths by the second assistant's method | -0.829 (-0.377) | 0.377 | -1.838 | -2.101 | -0.041 | 535 | fails S2, S3 |
| C | yardstick: no loop, the average of the 32 starting rules | -1.125 (0.110) | -0.290 | -3.212 | -1.805 | -0.006 | 1969 | not screened |
| H | yardstick: holding BTC | 0.589 (0.590) | 1.874 | 0.601 | -1.944 | 1.004 | 0 | not screened |

S0 (at least 20 changes of direction) and S1 (average position within 0.2 of zero) hold for all four arms. No
late copy and no corner was due. Total return of the account over the 855 days: A -6.5 percent, B1 -42.6, B2
-30.9, B3 -76.9; holding BTC +39.4 with a largest fall of 74.4 percent on the way.

## 3. What the loop's picks did

The mean, over the 19 picks, of the pick's Sharpe on the 45 days it learned from (its fitness: on the real piece
for A, averaged over the real piece and the 20 made paths for a B arm), and of its Sharpe on the next 45 real
days; and on how many of the 19 next pieces that Sharpe was above zero.

| Arm | On what it learned | On the next 45 days | Next piece above zero |
|---|---|---|---|
| A | 6.273 | 0.363 | 9 of 19 |
| B1 | 3.767 | -1.073 | 7 of 19 |
| B2 | 1.907 | 0.081 | 9 of 19 |
| B3 | 3.009 | -1.898 | 6 of 19 |

The loop chose among some 200 rules on each piece. What it chose looked excellent on the piece and ordinary or
worse on the days that followed: the gap between the two columns is the price of choosing on 45 days, and no
kind of made data closed it. The picks changed character from piece to piece (lookbacks from 2 to 168 hours;
with the move on 5 to 11 pieces of 19).

## 4. Made data against the real piece alone

On the same 855 days: B1 reads 0.860 below A (better than A on 8 of 19 pieces), B2 0.213 below (9 of 19), B3
0.953 below (7 of 19). "Made data helps" is said of no arm. Before costs A reads 0.477 and the yardstick with no
loop 0.110: on the real piece alone the loop's choice was worth a little before costs and nothing after; with
reshuffled data and with the second assistant's surrogates it was worth nothing before costs either, and those
arms traded more (turnover 604 and 813 against 422). B2, whose paths carry only the piece's drift and volatility,
picked slow rules, traded least (287) and read about zero.

## 5. What made-up data had shown about the tool before any reading

On a world with a planted lasting signal the same loop found it and two kinds of made data read above the real
piece alone (A 4.350, B1 5.430, B2 0.978, B3 5.353). On twenty worlds of pure noise every arm averaged about zero
before costs and below zero after, clearing the floor in none. On a world whose planted direction flips at every
piece the walk-forward lost (-5.095) and the same picks traded on their own piece won (+5.928). So the tool
finds what lasts, invents nothing, and is aligned; on the real rows of 2020 to mid-2022 it found nothing that
lasts from one 45 days to the next.

## 6. The gate

The coordinator's gate after the readings (2026-12-06, 20:27): the plan and the six gated files byte for byte
those of the freeze; the kernel lock's hash the plan's; the run log's six rows chained from the plan's hash, in
the registered order C, H, A, B1, B2, B3, each once, every status "ok"; every truncation test passed; the study's
array engine and the kernel's equal on every row (difference 0.0, events equal); 855 days in every row. The
runner was started once, by the coordinator. Run log sha256
bf643cb357bc7a686c071c2d779da06b3565149d09d25fe4313f062cd434750c; its last row
0ecd793ca2fe2b63c8e7f1fb79e6387ef5a38776d7a9220aa7080de8a543bb2a. The kernel's lock and the ledger's chains are
verified by the commit gate; the ledger is unchanged.

## 7. What went wrong on the way, and was mended before any reading

- Arm B2's made paths as the coordinator's brief specified them (a variance recursion with no pull to a level;
  an uncentred pool of shocks) drifted from the piece they were made from, and one made-up world overflowed. The
  independent reader found it; corrected inside rule 5's words (ruling 3).
- One test's band on made-up noise (the coordinator's) asked the impossible: an arm that trades loses its costs
  on noise. Corrected after results on made-up worlds only (ruling 5).
- S4 as written compared an arm with a yardstick that is mostly its own costs. Tightened to hold before costs as
  well (ruling 4). It never became due.
- The summary could have said CLOSED on a row without a reading; ruled by procedure (ruling 16). Every row had a
  reading.

## 8. What is closed, and what the reading does not show

Closed: making data from a short sample to stand in for days, with a self-improving loop on it, as a way to a
rule for BTC. It joins the list of RESEARCH_PLAYBOOK 8c and is not proposed again. Not shown: other markets,
other spacings, other families of rules or other loops; the human's recording was not opened and nothing here is
a statement about its 45 days in particular, only about the method that would have been applied to them.

## 9. Files

generations/gen010/PLAN.md (version 3, frozen); studies/kp038/ (g10_panel, g10_rules, g10_make, g10_engine,
g10_eval, g10_run; the counts, the engine check, the synthetic tests and their result files; g10_run_log.jsonl,
g10_summary.json; README.md); notes/gen010_call_for_method.md, notes/gen010_method_gemini.md,
notes/gen010_result_note_to_second.md; KERNEL_PROPOSALS.md (the entries of 2026-12-06 on KP-038).
