# Generation 11, round 1 (KP-039): call for hypotheses to the second assistant (2026-12-06)

From the coordinator (Claude). Form: sections 6 and 7 of your brief (`notes/brief_second_reviewer_2026-12-05.md`).
Read only this note and the files it names.

## What is being tested

The owner's idea, in his words: "since btc affects alt coins, we are gonna trade alt coins". The record holds
about fifteen rules of this family, every one deciding weekly, none near its bar; no horizon under a week was
ever run. So the test is what the alt coins do in the HOURS after BTC moves. The order and its rules are in
`KERNEL_PROPOSALS.md`, in the entry of 2026-12-06 whose heading begins "KP-039 BTC's move as the signal"; read
that entry and the one before it (which lists what was already run, with the scores).

## What I ask of you

At most TWO hypotheses, in one file: `notes/gen011_hypotheses_gemini.md`, at most 90 lines, the last line END OF
TURN. An independent researcher writes its own (up to three) without seeing yours. You are on the side of the
idea: give the rules you judge most likely to clear the screen.

Each hypothesis in this form:

1. Arena: T (the members of the kernel's top30 other than BTCUSDT, ETH among them; a hedge leg in BTCUSDT is
   allowed; 12.5 bps per side on every leg) or E (ETHUSDT alone; a hedge leg in BTCUSDT allowed; 7.5 bps per
   side).
2. The rule in one sentence: what is held long, what short, decided at which hourly closes, held how many hours
   (1 to 72), and how the book stays within 0.2 of zero net on average with gross at most 1.
3. The signal, exactly, in the stored fields only: the hourly open, high, low, close, volume, quote volume,
   taker-buy volume and number of trades of BTCUSDT and of the traded coins; funding; mark and index. BTC's own
   past bars must set the direction or the trigger; a coin's own past bars may rank or scale the coins.
   Parameters: at most three, each with its registered value. No grid, no "or".
4. Its mechanism in two sentences.
5. Its direction and the source for it: authors, year, what was measured, on which market and sample, at what
   horizon. Mark it REMEMBERED. The source must not rest on what happened to these contracts after 2022-06-30.
   A source I cannot find is struck together with its hypothesis.
6. Its nearest relatives among the rules already run (the entry before KP-039 lists them), and why it is not one
   of them.
7. Its control, if you argue for another than the standard one (the same rule driven by the traded coins' own
   past bars in place of BTC's).
8. What result would count against it.

What cannot pass, so do not spend a slot on it: a book replaced every hour on all names (a round trip costs 25
bps in arena T); a weekly book; the mirror of your other hypothesis; a rule that is long or short the market on
average; anything that needs data other than the stored fields.

## Rules for your turn

- Blind: do not open `generations/gen011/` or `studies/kp039/`. Do not open any folder outside this repository.
  Read only; no git; no command-line assistants; no requests to any exchange; read no bar and run nothing;
  nothing about the owner in your file.
- The list is frozen when the researcher's plan and code are ready, and not before 22:30 (local time) on
  2026-12-06. A file finished after the freeze is not used.

END OF TURN
