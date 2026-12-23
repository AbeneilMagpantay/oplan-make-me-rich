# Generation 13 - REPORT (round 1: the published-evidence round, KP-042), 2026-12-23

Written by the coordinator, which ran the readings itself (PLAN.md, section 12, ruling 18). The plan, frozen at
10:12 on 2026-12-23 (sha256 0a9a310cce0846562f97203d1dfc699c261deceb2fb154151b58f4deddd8e0a7, commit 7c00840), is
the measure of everything here; nothing was changed after the freeze.

## 1. The outcome

CLOSED. No published rule clears the first bar: all four fail S2. By rule 9 of KP-042 the round is closed and
nothing follows. No control, late copy or corner was due, and the further readings fixed in advance (section 12,
rulings 6, 7 and 9) did not fall due. No counted trial; no ledger row; M stays 6; one hundred and eight ideas
screened or scored, none passing.

## 2. The readings (stage 2; 2026-12-23, 10:12:55 to 10:40:15; one call for the whole order; 4 evaluations of 14)

DEV Sharpe after costs (before costs; at twice the costs), the floor, and the yearly parts. Arena T, 12.5 bps per
side; P1 over 606 days from 2020-11-02 (after its first full learning window), the others over 791 days from
2020-05-01.

| Run | The rule and its study | Sharpe | Floor | 2020 | 2021 | 2022H1 | First bar |
|---|---|---|---|---|---|---|---|
| P1 | the learned trend factor (Fieberg and others 2025): 28 indicators, relearned every week from 26 weeks, best fifth against worst fifth | 0.500 (0.860; 0.141) | 1.840 | 1.019 with 2021 | 1.019 | -0.771 | fails S2, S3 |
| P2 | time-series momentum (Moskowitz, Ooi, Pedersen 2012): each coin long or short by its own past month, sized by its volatility, for a month | 0.850 (0.879; 0.821) | 1.611 | 0.256 | 1.021 | 1.289 | fails S2 |
| G1 | hourly pairs trading by distance (Fil and Kristoufek 2020) | 0.558 (1.363; -0.257) | 1.611 | -1.484 | 1.396 | 0.102 | fails S2, S3 |
| G2 | the 2-day average crossing the 25-day average, held 5 days (Hudson and Urquhart 2021) | 0.200 (0.445; -0.045) | 1.611 | -0.284 | 0.313 | 0.602 | fails S2, S3 |

S0 and S1 hold for all four (average net 0.003, 0.037, 0.000 and -0.008). Other figures of the rows: average gross
0.987, 0.320, 0.423 and 0.274; turnover 174, 12, 192 and 117; the largest fall 36.6, 18.2, 10.1 and 15.8 percent;
total return +21.0, +43.7, +15.6 and +3.8 percent. P1 had no slope above zero at 8 of its 87 decisions, so its result
is that of the learned factor (ruling 11).

## 3. What the readings say

- The studies' numbers against ours. P1: 1.94 before costs in its study (1.34 for the median of its variants), 0.860
  here. G1: 8.0 before and 4.1 after costs in its study, 1.363 and 0.558 here. G2: 1.19 before costs on one coin in
  half a year, 0.445 here on thirty. P2: about 0.87 in its study at this look-back and holding (5.0 (d)), 0.879
  here. The three rules that were found in coins kept between a sixth and under a half of their printed size; the
  one found in 58 other markets, before coins existed, kept all of it. That size is about half of the floor.
- P2 is the first trend rule this project ran on each of the thirty coins. It is above zero in every yearly part,
  it hardly feels costs (0.03 of Sharpe; one decision a month), and unlike every ranking of the coins it did not
  lose in 2022H1, because it can be short everything. It fails by a wide margin all the same.
- P1 is the nearest thing in this record to a rule that improves itself on fresh data, from a study with costs and
  robustness checks. It earned in the first part and lost in 2022H1 like every weekly ranking before it: it relearned
  every week and was still on the wrong side when the continuation turned.
- G1 gives six tenths of what it earns to costs and lost heavily in 2020. G2 is close to nothing.

## 4. The near reading, weighed

P2's 0.850 is the best of the round and is not a near miss: the floor is 1.611. A rule with no edge at all shows a
Sharpe of 0.85 or more over 791 days about one time in ten, and the best of four such rules shows it about one time in
three. Its relatives in this record read 1.740 and 1.453 on DEV and 0.830 and 0.384 on the held-back years. If
0.85 were its true size, it would take between five and six years of new days to tell it from luck. The bar is not
moved after the reading, and the coordinator proposes nothing.

## 5. The gate

The coordinator's gate after the readings (2026-12-23, 10:40): the plan and the four gated files byte for byte
those of the freeze; the kernel lock's hash the plan's; the run log's five rows (four evaluations and the empty slot
G3) chained from the plan's hash, in the registered order, each once, every status "ok" or "not_filed"; every
truncation test and row-level check passed; the independent engine within 2.2e-15 of the kernel's on every row,
events identical. The runner was started once, by the coordinator, and was not cut (1,620 seconds). Run log sha256
de30482f99fb2478ea58ba7904963b400aa64663d4537a42132535163fbd0b73; its last row
16735857115ac4d3dff5c58b5e44267cf99db724c6f0d0329f1618922c7dca7f. The ledger is unchanged.

## 6. On the way

- The order came from the human's words "i think we dont need data we just need studies or something that is proven
  or what and test or something on the internet, continue with gemini". Each side searched the literature by itself.
- Six published rules were looked at and dropped before the freeze, three by each side, with the reason (section
  12, ruling 16; the second assistant's file).
- Two mistakes of the coordinator's, both told to the human or corrected here. It dropped pairs trading on the
  abstract alone and told him that only a 5-minute version earned; the second assistant read the full text. And it
  wrote twice that the line to the second assistant had not been pasted, when the assistant had been at work on it
  since 02:00; the freeze was stopped by its own check of the tree, minutes before that list would have been lost.
- The independent reader wrote its own versions of all four rules from the texts and found the same positions; its two
  blocking points (one coin's collapse in May 2022; G1's hour of lag) were settled by rulings before any reading.
- A network drop cut the builder from 03:42 to 05:15; nothing was lost.

## 7. What is closed, and what the reading does not show

Closed: these four rules, with their parameters changed or not. Not shown: the held-back years; whether P2 differs from
the same sizes held always long (its control was not due); published rules that need other data, faster trading or a
longer history than the store has (a 12-month look-back above all).

## 8. Files

generations/gen013/PLAN.md (version 2 with section 12, frozen); studies/kp042/ (g13_panel, g13_signals, g13_eval,
g13_run; the counts, the engine check, the pre-checks, the made-up worlds and their result files; g13_run_log.jsonl,
g13_summary.json; README.md); notes/gen013_call_for_published_rules.md, notes/gen013_published_gemini.md,
notes/gen013_result_note_to_second.md; KERNEL_PROPOSALS.md (the entries of 2026-12-23 on KP-042).
