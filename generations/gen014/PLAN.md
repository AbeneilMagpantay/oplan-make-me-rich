# Generation 14 - PLAN (round 1: one pattern of the market watch on the old years, KP-044 rule 9), 2026-12-31

Written before any reading and before it is known which pattern will be read: no return, score or result of any of these patterns on
the project's stored rows has been computed, shown or saved. What ran on real DEV rows is listed in section 9: counts of how often each
pattern fires, nothing more.

## 1. Purpose and order

- What: the second assistant named four patterns in the watch that the old years can test (G1, G2, G4, G5; KP-044, addendum 8, says why
  these and not the others). In its closing turn it may name ONE of them, or none. The one it names is read ONCE on DEV after costs,
  exactly as it was written down in the week, against the screen of generations 11 to 13, unchanged. The coordinator has none to put to
  the test.
- By whose decision: the human's words of 2026-12-24, "i think we need to keep watching observe market whats happening in a week,
  connect something figure something watch something etc continue with gemini", and rule 9 of the order they led to: the test is part of
  that order, because it costs nothing and reads nothing held back.
- Why all four are written down now: so that the plan and the code are fixed before anyone knows which one is chosen and before the
  week's last counts are known. The runner reads one pattern and refuses a second.
- How it is named: on a line TEST | <pattern> | why, the pattern by its id or its name, one only (sheet 7 asks for that form). If the
  line says NONE or anything that is not one of the four, nothing is read and this round is closed as not run. If there is no such
  line, the coordinator gives the runner the sentence of the turn that asks for the test, word for word; the runner looks whether it
  stands in one line of the turn, names one pattern alone and is not contradicted by another line that begins with the word TEST, and
  keeps the whole line in the log.
- A fail: the round is closed and nothing follows. A pass of the whole screen: the pattern is put to the human as a candidate for ONE
  counted trial on the held-back years, with its price (M from 6 to 7, a higher bar for everything after it) told first; nothing
  follows without his word. The kernel cannot express these books today, so a counted trial would need a kernel change as well.
- Outside the sandbox and the ledger, as in generations 9 to 13. M stays 6. This will be the one hundred and ninth idea.

## 2. What is read, and what is never read

- DEV only, through the kernel's own loader (omr.datasets.load_raw, upto="dev_end") and the study's cut: hourly bars that open by
  2022-06-30 23:00 UTC, the funding visible by then, the mark bars of the same hours. A row after the cut stops the run.
- Fields read by the patterns: high, low, close and quote volume of the hour. By the engine: open, funding and mark bars as well.
- Never: any later row, ledger/returns/, ledger/trials/, and the days of the watch, which add nothing to this test.

## 3. The arena (generation 12's arena T, studies/kp040/g12_panel.py, unchanged)

The kernel's top30 perpetuals of each month, in play when the bar is usable and the funding fresh; the span 2020-05-01 to 2022-06-30, 791
days; the parts 2020, 2021, 2022; the bar 1.5 x sqrt(912 / 791) = 1.611. BTCUSDT is held as a hedge where it is tradable.

## 4. The patterns, read at the close of hour t of a coin in play (studies/kp044_dev/g14_book.py)

m1 = log(close t / close t-1). u, the usual hour = the sample standard deviation of the coin's hourly log returns in the 720 hours before
00:00 UTC of t's day, at least 200 of them known. An unknown number is no event; a number exactly on a line counts.

- G1, parabolic climax fade (notes/watch/gemini_0.md): |m1| >= 2.5 u; m1 goes the way the three hours before it went (the product of the
  price change of the hour and of the three hours before is above zero); |log(close t / close t-4)| >= 5 u. The other side of m1 for 4
  hours. Every coin of the arena, BTC among them. No hedge.
- G2, quiet base breakout (gemini_0.md): the sample standard deviation of the 24 hourly returns before t is at most 1 u; |m1| >= 3 u;
  the hour's quote volume is at least 2.5 times the mean of the 24 hours before; the close lies in the outer 30 percent of the hour's
  range on the side of m1. With m1 for 8 hours, hedged.
- G4, sweep wick rejection (gemini_2.md): log(high / low) >= 3 u; quote volume at least 2 times the mean of the 24 hours before; the high
  above their highest high and the close in the lower 40 percent of the range: short; the low under their lowest low and the close in the
  upper 40 percent: long. 6 hours, hedged.
- G5, confirmed climax turn (gemini_5.md): log(close t-1 / close t-5) >= 4.5 u and m1 <= -1 u: short; <= -4.5 u and >= 1 u: long. 6 hours,
  hedged.

Read by the coordinator where the words leave room: the watch's thirty coins become the thirty of each month in the arena; volume is the
stored quote volume (the watch had to work it out from the price); "equal money across triggered coins" (G1) and "averaged equally if
multiple" (the others) mean one sum for each hour, shared by the coins that fire in it, which is also how the watch counts a case; every
hour that fits is a case of its own.

## 5. The book

What fires in one hour is one case. It gets a third of the equity, split equally over its coins, from the next open for H hours; when
hedged, half of each coin's part is in the coin and half the other way in BTCUSDT. Cases add up; the gross is at most 1: above it all
weights shrink alike, so that the hedge stays as large as what it hedges (the kernel's own rule would cut BTC, which carries all the
hedges, first). A part is dropped from the first hour at which its coin may not be held, its hedge with it. Costs 12.5 basis points a side
on every leg (the arena's rate; the watch charged BTC's leg 7.5), funding as stored.
THE SIZE is a choice between two limits. The kernel's engine re-trades the book, all of it, when some weight is off by more than 0.01 of
equity, and leaves smaller differences alone: with a tenth of the equity a case, an hour of G1 in which more than ten coins fire would not
have been traded at all. And above a gross of 1 every case gets less. With a third, thirty coins at once are still traded (0.011 each)
and three cases fit in full. What remains, rare by the counts of section 9: when nearly all coins fire at once and then fall by about a
tenth, G1's parts can shrink under 0.01 and stay in the book after their four hours until the next trade; an hour whose sides cancel in
many small parts may not be traded. How long the engine held a position is told beside how long the book asked for it (section 8).

## 6. Controls, late copy, corners (read only after a passed first bar)

- The control takes the claimed ingredient out: C-G1 without the run before the hour; C-G2 without the quiet day; C-G4 without the
  rejection (wherever the hour closes; no event when it went beyond both ends); C-G5 without the turn (the same four hours, to t - 1,
  moved 4.5 u: the other side, whatever hour t did). The second assistant named no controls; these are the coordinator's. They fire
  far more often and are at the cap much of their time (section 9), which lowers their Sharpe: on made-up worlds this made S4 easier by up
  to 0.8. A pass of S4 by less than 1.8 is therefore told to the human as a narrow one.
- The late copy: the same weights 720 hours later, where the name may be held.
- The corners: every threshold and every number of hours times 0.8 and times 1.2, hours rounded half up.

## 7. The engine and the checks of every evaluation (studies/kp040/g12_eval.py, unchanged)

The kernel's universe engine; an independent engine beside it (a difference of 1e-9 in any row makes the evaluation VOID); the truncation
test (every table cut at the first and last hour of each month, at 300 random hours and at every hour at which the book goes from flat to
holding something: every weight up to the cut must come out the same bit for bit); the book written a second time event by event.

## 8. The screen, unchanged, and the outcome

- S0 at least 20 changes of direction and no liquidation. S1 the average net at most 0.200 either way. S2 the Sharpe after costs at least
  1.611. S3 each of the three parts above zero. These four are THE FIRST BAR.
- Then S4, at least 1.000 above the control after costs and before costs; S5, the late copy under half the pattern's Sharpe; S6, above
  zero at twice the costs and at both corners.
- One default reading; the follow-ups only after a passed first bar; at most five evaluations. Nothing is run twice; no number and no
  item changes after the first reading. A row without a reading (void, or a fault of the code) leaves the round unresolved, nothing follows
  it, and it is told as that. An evaluation that the computer ends before there is a reading (no memory, no room for a file, a restart)
  leaves no row and is started again; only one start can be at work at a time.
- Told beside the screen, with no part in it: the pattern counted on DEV as the watch counts it (each event after 0.25 percent of costs, 0.15
  in BTC and ETH; hedged, half of the coin's and half of BTC's; events of one hour one case; funding left out): cases, how many above
  zero, average, standard error, median. It lets the human compare the old years with the week. Also the hours in which the engine held a
  position beside the hours in which the book asked for one.

## 9. What ran before the freeze

- The checks (studies/kp044_dev/g14_tests.py), on made-up worlds and on the watch's own hours: 70 of 70 hold. The events of each of the four
  patterns are the same, hour, coin and side, as those of the watch's code, which was written earlier and apart: 150, 53, 65 and 155 on
  the watch's hours to 2026-12-31 02:00 UTC and 951, 368, 140 and 916 on a made-up world of 34 months, where the cases, too, earn what the
  watch's count says. One hour's case, of one coin or of up to 28, earns through the kernel's engine the average of the watch's sums for its
  coins (within 0.03 percent of its money). Where each pattern's effect was planted (3 percent over its hold after each event) the first
  bar is cleared (Sharpe 11.08, 13.60, 9.81 and 11.45); where nothing was planted it is not (-0.90, -4.44, -3.04 and -6.37: the costs). A look-ahead of one hour
  is caught in all four. The runner refuses a wrong plan, a changed file, a pattern the closing turn does not name, a second pattern, a
  second reading and a second start beside the first. Of 19 faults planted in the code one at a time the checks catch 19, two of them only
  since a check was sharpened.
- A pre-check on the real DEV rows (studies/kp044_dev/g14_precheck.py): at 41 cuts a pattern the weights come out the same, the book
  written a second time agrees in every event; 1.6 GB of memory; the full test takes about 21 to 29 minutes a pattern.
- Counts on the real DEV rows (studies/kp044_dev/g14_counts.py, g14_counts.json):

  | pattern | events (long, short) | hours with an event (with one coin only) | events in 2020, 2021, 2022 | most coins in one hour | hours held of 18,984 | at the cap | average gross, net | events of its control (hours held, at the cap) |
  |---|---|---|---|---|---|---|---|---|
  | G1 | 5,163 (2,853, 2,310) | 2,011 (1,383) | 1,342, 2,220, 1,601 | 30 | 5,574 | 510 | 0.139, -0.062 | 16,424 (11,139, 1,527) |
  | G2 | 1,687 (927, 760) | 929 (722) | 557, 712, 418 | 26 | 5,781 | 185 | 0.124, 0.000 | 3,358 (8,600, 814) |
  | G4 | 2,707 (1,575, 1,132) | 1,111 (780) | 766, 1,361, 580 | 28 | 5,151 | 141 | 0.109, 0.000 | 12,214 (12,508, 3,243) |
  | G5 | 5,787 (3,211, 2,576) | 2,124 (1,364) | 1,649, 2,584, 1,554 | 29 | 7,617 | 687 | 0.193, 0.000 | 20,134 (11,998, 5,596) |

  75 names in the panel, no row after the cut. Cases that change no weight by more than 0.01, so that the engine lets the book stand: 27, 0,
  2 and 27; in 27, 0, 2 and 25 of them the same coin's earlier case ends in that hour and the position simply goes on.
- AN INDEPENDENT READER (another model instance, which wrote the four rules from the words before it opened the code) read and tried plan,
  code and runner on made-up worlds. The rules, the timing, the costs, the controls and the screen held. What it found was mended before
  the freeze, and with it what the coordinator found in a second reading of the words:
  1. The first draft gave every coin that fires its own 0.05 of equity; the words share one sum among the coins of an hour. Changed
     (section 5). Found by both.
  2. The kernel's rule cut the hedge when many coins fired at once. The weights now shrink alike (section 5).
  3. The runner could have read a pattern that the turn only speaks of. The naming is strict now (section 1); a second look at the repair
     found further ways through, closed as well.
  4. Two starts at a time, or a lack of memory, could have spoiled the one reading (section 8).
  5. The control of G5 entered an hour before the pattern did; it now differs by the turn alone (section 6).
  6. The case table charged ETH more than the watch does, and a volume exactly on its line could be lost to rounding.
  7. What the engine's smallest trade and the cap do to the book, and to the margin of S4, is said now (sections 5 and 6).
  None of this rests on a result: no reading existed. The counts of events stayed the same but for the control of G5.

## 10. What is expected

Most likely a fail at S2, whichever is named. The nearest relatives read on DEV failed: a coin's own hourly shock faded for a day (generation
12's H1, 0.535 before costs, -0.394 after), a stretch against BTC faded (its G1, -5.208), a break of the week's range on heavy volume followed
(its H3, 1.924 before costs, 0.616 after). The holds here are shorter, so costs weigh more: a case pays 0.25 percent of its money for four
to eight hours. The coordinator's estimates that a pattern clears S2 if it is the one named: G1 about 1 in 20 (single leg,
the shortest hold, the largest number of cases), G5 1 in 30, G2 1 in 40, G4 1 in 40.

WHAT THE WEEK SHOWED, said here so that it cannot be mixed up with this test: by sheet 6 G1 had 12 cases, 7 above zero, +5.21 percent on
average with a standard error of 3.45; G2 7 cases, -2.83; G4 5, -1.96; G5 none. Few cases, most from a few wild coins, and no evidence.

## 11. What a reading here cannot show

One reading on two years and two months of thirty coins that are mostly not the thirty of the watch, on another exchange, with other
traders. It says whether the setup would have paid there, after costs, and nothing on the days after mid-2022.

## 12. The freeze

Frozen on 2026-12-31, 14:41 (local time), before the second assistant's closing turn exists. At the freeze no return, score or result of any
of the four patterns on the project's stored rows has been computed, shown or saved, and no run log exists. Nothing in this plan, in the
files listed here or in the kernel changes after this line; the runner refuses if one of them does.

To be run by the coordinator, once, after notes/watch/gemini_7.md is filed and only for the pattern it names, from the project's root, with
2.5 GB of commit memory free: `python -I studies/kp044_dev/g14_run.py --plan-sha256 <the sha256 of this file> --run <G1, G2, G4 or G5>`.

THE GATED FILES AT THE FREEZE (sha256), and the kernel:

g14_book.py 46b269ed916a06883400f926af31b6134f54c21f0e99b2e27134d3ae2563963f
g14_run.py 19c9c79fb9154264fbd2630d8da78909b7f19020c8cff6127d9d5318f8dc939e
g12_panel.py e1b61af83e2ecd08f5544c25103c2ab77eaa995415777cb1dd6736c79e9c8cde
g12_eval.py d92b7786489ccecf9f0c37f6d1fd39bf49599c83efe7ff3d841658f8babec9e7
g12_signals.py b460df5e4545c8e20a48c5789630c517270991c3d520a0bb8ddd9d602ab0165f
g12_run.py 0142dd714404d63e5617f3365c4311fed62e4c0edbee519321113bbdcc5e1840
kernel_combined d09812fdec752a17c0bab0933b9084c16d2d8bc727f1374020e6204e31dcfb07
