# The best move: the coordinator's opening (written and sealed before the call to the second assistant)

From: the coordinator. Written on 2026-12-07 at about 13:40, before notes/best_move_call_2026-12-07.md was
filed. Its SHA-256 (ASCII with LF) stands in that call. Filed unchanged once the second assistant's answer is
finished.

## 1. The best move, in one sentence

Stop reading the past and start scoring forward: ONE forward ledger, a small daily job that follows a frozen
list of rules on paper with no money, records the data that has no free history, and judges every rule only on
the days after the day it was written down.

## 2. Which gaps it fills (the six of the answer of 09:24)

- Gap 5 (a forward record): directly.
- Gap 2 (a scoreboard a self-improving loop can trust): forward days are the only fresh games the market
  gives. A rule frozen today cannot have been fitted to tomorrow. The loop becomes: propose, freeze with a hash
  and a date, score on later days only, keep or kill by a rule fixed in advance. Nothing in the ledger is ever
  edited; an edit is a new rule with a new first day. The count of rules ever entered is kept, and the mark for
  a yes rises with it, as the kernel's bar rises with M.
- Gap 4 (data beyond hourly prices): by recording from now on what the venue serves only for a short time
  after the fact (open interest and positioning, about a month back; to be checked in the design) and, if a
  machine of his is always on, what it serves only as it happens (forced liquidations, the best bid and offer).
  The record already holds a forward recorder of open interest, built and tested on 2026-11-19 and never
  started (LESSONS 68).
- Gap 3 (cheap trading), in part; and this corrects a sentence of mine of 09:24 ("trading with resting orders
  cannot be tested without real money"). That holds for making a market, where the place in the queue decides.
  For ENTERING A SLOW RULE'S TRADES with a resting order a cautious bound can be read from one-minute bars: the
  order counts as filled only if a later bar trades through its price, and what is not filled within a fixed
  time is crossed at the full taker cost. The ledger carries each rule in two columns: taker, as the kernel
  prices it, and resting, under this bound. A back-test of the same on 2020 to mid-2022 is possible and free,
  and I do not propose it: it would read again rules chosen for their readings on those same years.
- Not gap 1 (an advantage) and not gap 6 (the stake).

## 3. What the ledger holds at the start

- The three highest readings on file that did not pass, exactly as registered: generation 11's H2 (1.182),
  generation 12's H2 (0.967) and G3 (0.980). None is expected to hold (STATE.md, decision 32).
- Two plain yardsticks: BTC held, and the alt-coin basket held.
- Once a month each assistant may enter up to two new rules, blind to the other, in the form of the invention
  round.

## 4. What it costs

- Money: none. No account, no key, no order: public data of Binance only, the one large venue this connection
  reaches without passing a block. The venue's terms for its live public data are read first; if they do not
  allow the use, the design says so and stops there (decisions 15 and 22 stay his).
- The build: about one generation's study (plan, code, tests on made-up data, an independent reading).
- His machine: on and connected once a day for the paper columns and the month-back data; always on only for
  what is served as it happens. Which machine is his decision; nothing is set up without his word.
- An owner and a schedule, named in the design, and a monthly reading. LESSONS 68, and his old project's daily
  task that still runs for a paper book closed in September, show what happens without them.

## 5. When it can say no and when yes (numbers proposed here, to be frozen in the design)

- No: a rule below zero after costs on day 180 leaves the ledger. A rule that has not traded 20 times by then
  is carried on, unread.
- Yes: not before day 365, and then only at an observed Sharpe after costs of 2.5 or more; from day 730 at 1.7
  or more. The reason: over half a year a rule with no edge at all shows 1.5 or more about one time in seven;
  over one year 2.5 or more less than one time in a hundred; over two years 1.7 or more about one time in a
  hundred. A yes is the owner's cue to decide about the smallest stake, the venue's terms and the law; it is
  not an order.
- The recorded data: first read when 180 days exist, and then for a NO-test of rules fixed before the read,
  not for a search (generation 10: a loop on a short stretch learns the stretch, 6.273 against 0.363).

## 6. My odds, and what the record says against the move

- That the ledger ends within two years in a rule that earns a yes: 1 to 3 in 100.
- What is certain: after 180 days a forward record and a stretch of data that cannot be had after the fact;
  after a year the first reading of resting orders that used no money.
- Against it: none of the three rules is expected to hold; half a year is a short stretch; jobs that run daily
  rot without an owner; and at 1,000 USD the money a yes could earn (150 to 240 USD a year) is less than the
  assistants' time the build costs. It is worth building only if he means to add capital after a yes, or wants
  the answer for itself.

## 7. Second best, and the choice between the two

- Second best: stop, or leave the project parked. Counted in money alone, this is first.
- If he goes on: the ledger, and nothing else. It is the only continuation that buys information which is not
  already in the files. Another rule read on the same hourly history is the worst of the moves: it meets the
  same wall, and every further reading of the same years makes a lucky pass more likely than a true one.

END OF TURN
