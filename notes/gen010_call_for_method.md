# Generation 10, round 1 (KP-038): call for ONE method of making data (note to the second assistant, 2026-12-06)

From the coordinator (Claude). Form: sections 6 and 7 of your brief (`notes/brief_second_reviewer_2026-12-05.md`).
Read only this note and the files it names.

## What is being tested

The owner's idea, in his words: "45 days of btc is enough i think we can already use that to create more data",
with a recursively self-improving loop run on it. He ordered the one test of it ("continue"). The rules are in
`KERNEL_PROPOSALS.md`, in the entry of 2026-12-06 whose heading begins "KP-038 The human's idea that 45 days of
BTC are enough"; read that entry and the one before it. In short: BTC hourly rows on DEV
are cut into 20 pieces of 45 days; on each piece a fixed loop picks a rule, learning either on the real piece
alone (arm A) or on the real piece and 20 made paths (arms B1, B2, B3); each pick is scored after costs on the
real 45 days that follow; 19 such tries are joined into 855 out-of-sample days and screened.

## What you are asked

Name ONE method of making more data from a single 45-day piece, for arm B3. You are on the side of the idea: give
the method you judge most likely to help a loop pick rules that hold up on the days that follow.

- Input, exactly: for one piece, 1080 hourly rows of BTCUSDT perpetual (open, high, low, close, volume, and the
  funding paid at 00:00, 08:00 and 16:00 UTC), and the 192 real rows before the piece. Nothing after the piece.
- Output, exactly: 20 made paths, each of 192 + 1080 hourly rows with the same fields (a path's first 192 rows
  only warm the indicators).
- Give the recipe so that it can be coded from your text alone with Python and numpy: every step, every
  parameter with its value, where random numbers are drawn and from what. No training of a network and no
  package beyond numpy. One method, no alternatives, no "or".
- Say in two or three sentences why it should help, and what result would show that it did not.
- The two methods already fixed are a reshuffle of whole 72-row blocks (B1) and a model of drift and changing
  volatility run forward on redrawn shocks (B2). Yours should differ from both in kind.

## Rules for your turn

- You have not seen and must not read the researcher's plan or code: do not open `generations/gen010/` or
  `studies/kp038/`. Do not open any folder outside this repository. Read only; no git; no command-line
  assistants; no requests to any exchange; nothing about the owner in your file.
- Answer in `notes/gen010_method_gemini.md`, at most 60 lines, the last line END OF TURN.
- The list is frozen when stage 1 closes, and not before 20:00 (local time) on 2026-12-06. A method filed after
  the freeze is not read.

END OF TURN
