# Generation 12 - REPORT (round 1: the invention round for the alt coins, KP-040), 2026-12-07

Written by the coordinator, which ran the readings itself (PLAN.md, section 12, ruling 7). The plan, frozen at
04:07 on 2026-12-07 (sha256 4b5c151dd8a7ed4ebe3e858aee7b16f0c7686c47e682639f07353efc2c31770d, commit ed7b751), is
the measure of everything here; nothing was changed after the freeze.

## 1. The outcome

CLOSED. No invention clears the first bar: all six fail S2. By rule 9 of KP-040 the round is closed and nothing
follows. No control, late copy or corner was due, and the further reading fixed for a rule built on a reading
already seen (section 12, ruling 16) did not fall due. No counted trial; no ledger row; M stays 6; one hundred and
four ideas screened or scored (the six rules of this round counted singly), none passing.

## 2. The readings (stage 2; 2026-12-07, 04:08:22 to 04:28:41; one call for the whole order; 6 evaluations of 14)

DEV Sharpe after costs (before costs; at twice the costs), the floor of the arena, and the yearly parts. Arena T:
the kernel's top30 other than BTC, 12.5 bps per side, 791 days from 2020-05-01. Arena E: ETH with a BTC leg, 7.5
bps per side, 912 days.

| Run | Arena | The rule | Sharpe | Floor | 2020 | 2021 | 2022H1 | First bar |
|---|---|---|---|---|---|---|---|---|
| H1 | T | a coin's own hourly shock, net of the other alts, faded 24 h (built on a reading already seen) | -0.394 (0.535; -1.363) | 1.611 | -2.633 | 0.198 | -0.872 | fails S2, S3 |
| H2 | T | the alts as a group two 72-hour moves away from BTC: held against BTC 72 h more | 0.967 (1.364; 0.566) | 1.611 | 1.537 | 0.672 | 0.787 | fails S2 |
| H3 | T | a break of the one-week range on three times the usual volume, followed 24 h | 0.616 (1.924; -0.696) | 1.611 | -0.342 | 0.635 | 1.310 | fails S2, S3 |
| G1 | T | a coin stretched 2 sd from its 48-hour mean against BTC, faded on a 24-hour timer (built on a reading already seen) | -5.208 (-2.148; -8.258) | 1.611 | -6.556 | -4.264 | -5.629 | fails S2, S3 |
| G2 | T | ETH's hourly move against BTC as the signal for the other alts, 24 h | -1.843 (-0.649; -2.956) | 1.611 | -3.173 | -0.851 | -2.492 | fails S2, S3 |
| G3 | E | ETH against BTC out of its ten-day 5-to-95 channel, a 72-hour timer | 0.980 (1.286; 0.677) | 1.500 | 1.175 | 1.435 | -0.904 | fails S2, S3 |

S0 and S1 hold for all six (average net within 0.02 of zero in every book). Other figures of the rows: hours in a
position 13,897, 5,288, 13,951, 18,473, 5,078 and 18,391; turnover 312, 118, 360, 1,986, 465 and 256; the largest
fall 28.4, 14.1, 11.9, 98.8, 60.8 and 19.4 percent; total return -18.2, +38.4, +20.3, -98.8, -60.8 and +72.2
percent.

## 3. What the readings say

- The fades failed. H1, the plain day-trading setup of the researcher (a coin dumped or pumped hard on its own
  bounces back), earned 0.535 before costs and lost after them, and lost heavily in 2020. G1, the second
  assistant's (a coin stretched from its two-day mean against BTC snaps back), lost before costs as well: over
  DEV a coin stretched against BTC went on stretching. Both were built on generation 11's reading of H2, which
  they do not carry further.
- That weakens generation 11's near miss. Its nearest relatives by mechanism do not read like it: a reversal
  after a coin's own shock is worth about a third of it before costs, and a fade of a stretch is worth less than
  nothing. Its 1.182 looks more like a property of the 161 hours of BTC shocks, or like chance, than like a
  general payment for liquidity among the alt coins.
- What read above zero follows a move. H2 (the alt coins as a group against BTC) read 0.967, positive in each
  yearly part and at twice the costs; G3 (a channel breakout of ETH against BTC) read 0.980 and lost in 2022H1;
  H3 (a break of a range on heavy volume) read 1.924 before costs and 0.616 after them. This is the family the
  record already knows: continuation earned on DEV, most in 2020 and 2021 (LESSONS 234, 244), and the counted
  trials of that kind read -0.531 to 0.830 on the held-back years.
- G2 (a lead from ETH to the other alt coins) lost before costs: as with BTC in generation 11, the other coins
  have moved by the close of the hour.
- Costs decide again: H3 loses 1.3 of its 1.9 to them; G1, re-scaled every hour, loses a further 3.1 on top of
  a book that already loses before costs.

## 4. The near readings, weighed

H2 and G3 are the highest first readings of this round and neither passes. The bar is not moved after the
reading. H2's 0.967 is below generation 11's H2 (1.182), which itself was not enough; G3's last part is
negative. Rules that follow a move have been to the held-back years four times in this project (DEV 1.17 to 1.74)
and read -0.531, 0.384, 0.830 and -0.249 there. The coordinator proposes nothing.

## 5. What made-up data had shown about the tool before any reading

Each of the six rules cleared the screen in a world where its own mechanism was planted and in none of twenty
worlds where nothing was planted; planted leaks were caught; misaligned copies won where aligned rules lost.
Before the freeze the kernel's own masks and runs were compared with the study's on real rows and the masks were
rebuilt at every cut of the truncation tests: zero differences. So the tool finds each of these effects where it
exists; on DEV the fades do not exist and the continuations are too small.

## 6. The gate

The coordinator's gate after the readings (2026-12-07, 04:28): the plan and the four gated files byte for byte
those of the freeze; the kernel lock's hash the plan's, the lock verified against the kernel's files by the
commit gate at the freeze and by the runner at every row; the run log's six rows chained from the plan's hash, in
the registered order H1, H2, H3, G1, G2, G3, each once, every status "ok"; every truncation test and hold check
passed; the independent engine within 3.2e-15 of the kernel's on every row, events identical. The runner was
started once, by the coordinator, and was not cut (1,219 seconds). Run log sha256
2796a4a1e7a4a933473f512db87ac8afa50e6f559e2c2bfa6604d32df228ec1e; its last row
929b872d7df3eac49abe6cb5e64f124e4b304012d2584805dc24bc8b9a30f9a6. The ledger is unchanged.

## 7. On the way

- The human's steer ("its like we are doing day trading, finding the most obvious setup make money out of it")
  came before either list was filed; each side named its most obvious setup (H1, G1). Both failed.
- The second assistant's three inventions were filed blind at 01:47 and coded word for word; one of its sources
  argues against the rule it was cited for. Every source of both lists exists; none was struck.
- The independent reader found no blocking defect; four should-fix items were settled by rulings. No gated file
  changed after stage 1b.
- Changes before any reading, all said in the plan: H3's values and H1's hedge after counts of the signal's own
  sides and results on made-up worlds; three made-up worlds adjusted after made-up results.

## 8. What is closed, and what the reading does not show

Closed: these six rules, and with H1 and G1 the reading of generation 11's near miss as a general reversal among
the alt coins. Not shown: the held-back years; anything inside the hour; whether the continuation that H2, H3 and
G3 read is more than the 2020 and 2021 the record already knows.

## 9. Files

generations/gen012/PLAN.md (version 2 with section 12, frozen); studies/kp040/ (g12_panel, g12_signals,
g12_eval, g12_run; the counts, the engine check, the pre-checks, the synthetic tests and their result files;
g12_run_log.jsonl, g12_summary.json; README.md); notes/gen012_call_for_inventions.md,
notes/gen012_inventions_gemini.md, notes/gen012_result_note_to_second.md; KERNEL_PROPOSALS.md (the entries of
2026-12-07 on KP-040).
