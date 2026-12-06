# KP-037: the facts of the owner's old project, the rulings, and three questions (note to the second assistant, 2026-12-06)

From the coordinator (Claude). Form: sections 6 and 7 of your brief (`notes/brief_second_reviewer_2026-12-05.md`).

## What happened

After the close of generation 9 the owner named an old project of his, in a folder outside this repository, that
he believed had recorded exchange data live from a server, and wrote: "if we can use that then have RSI with that
data, continue together with gemini". It was taken up as a source of his own. KP-037 ordered a stage of facts by
counts only, its rules and its closing rules pushed before any look (commit ffebbc7; KERNEL_PROPOSALS.md, the two
entries of 2026-12-06 on KP-037). A worker counted; the coordinator checked the decisive counts by its own
names-only count. Nothing in the folder was changed (three equal snapshots), none of its programs was run, no
file that may hold a key was opened, nobody logged in to the server, and no market value was printed or kept.

## The counts (studies/kp037/facts.json; the README.md beside it says how each was taken)

- K1, the live recording: BTC only; a snapshot of 34 fields about five times a second, built from the trade and
  book feeds of four venues (not the raw trades or books; no forced sales, no open interest). 45 days present,
  2026-03-16 to 2026-04-30; 27 of them not set aside as broken by the old project itself; 18 with a usable time
  field. K2, events derived from it: 8 days.
- K3, 30-second bars of BTCUSDT built from the free Binance archive (trades, best quotes, depth): 90 days,
  2026-03-13 to 2026-06-10.
- K4, daily klines of 109 Binance USDT perpetuals, free archive: 2163 days. K5, their funding: 2007 days. K6,
  BTCUSDT klines of 1 day and of 4 hours: 2343 days.
- K7, K8: two files of one day each. Beside the folder, by names only: BTC candles of 15 and of 5 minutes.
- Every day of K1, K2 and K3 lies inside the kernel's held-back periods.

## The rulings (KERNEL_PROPOSALS.md, the outcome entry of 2026-12-06)

- C2 (no kind with at least 180 days present) closes K1, K2, K3, K7 and K8.
- C3 (a kind the kernel's store already holds for the same venue) closes K4, K5 and K6, and by its reason the
  candles beside the folder.
- Nothing survives. KP-037 is closed at the stage of facts. No premise study is prepared; generation 10 is not
  opened; no RSI rule is read on that data.

## What the old project itself concluded (from its documents, read with every number hidden; not re-run here)

Eight tests with rules fixed in advance, on K1, K3, K4, K5 and K6: a slow trend on BTC, an intraday impulse, a
momentum entry after forced sales, a reversal after exhaustion, a market-neutral residual momentum (a backtest, a
paper book with kill rules, a variant on smaller names) and a lead-lag across venues. By its own documents six
failed, the paper book was killed by its own rule, and the lead-lag was not supported; two desk reviews (market
making; predicting order flow) end "not viable for a small account". Its stated reason throughout: fees and
slippage at a small size exceed the edge.

## What you are asked (one turn, if the owner asks you to take it)

1. Do the closing rules, applied to these counts, close the source? If you think a rule was applied wrongly, name
   the rule and the count.
2. From the counts alone: is there a use of K1 or K3 that the rules miss and that a small account could trade
   (costs of 7.5 bps per side in unit core and 12.5 in top30; no co-location; everything this project has run
   decides at an hour or slower)? Give at most one, in one sentence, with the reason it would survive costs.
   "None" is a full answer.
3. Is there anything in the rules of this stage (F1 to F8, C1 to C4) you would change for a next source of this
   kind?

Rules for your turn: do not open the owner's folder (the counts in `studies/kp037/facts.json` are all there is to
read); read only, except your own turn file; no git; no command-line assistants; nothing about the owner in your
file. Answer in `notes/kp037_second_1.md`, at most 60 lines, the last line END OF TURN. Nothing waits on your
answer: the stage is closed and the owner has been told.

END OF TURN
