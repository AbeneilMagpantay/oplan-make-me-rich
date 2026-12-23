# The paper test: one rule, no money (design for the owner, 2026-12-23)

Written by the coordinator in plain words. Nothing here is set up. "Score" means return against risk after costs
(the Sharpe ratio): 0 is worthless, 1 is good, 2 is rare.

## The rule

Trend on each coin, exactly as it was locked on 2026-12-23 (generations/gen013/PLAN.md, section 5.2, P2; commit
7c00840). Once a month, at the month's end: take the 30 most traded coins on Binance futures; buy each coin that rose
over the month, short each coin that fell; put less on the wilder coins; hold for one month. Nothing in it may be
changed. A changed rule is a new rule and starts again from zero.

## Why this one, and why only on paper

It was the best of the four published rules: 0.85 on 2020 to mid-2022, above zero in every year, almost no trading
costs. It did not pass (1.61 was needed). Luck alone gives the best of four worthless rules such a score about one
time in three, and two rules like it fell from 1.7 and 1.5 to 0.8 and 0.4 on the years held back.

## How it works: nothing runs on your laptop

- The rule is already locked and dated. Every month from January 2027 on counts, whether anybody looks or not.
- The results can be worked out at any later time from the exchange's free public files. So there is no daily task,
  no account, no key, nothing that can break or be forgotten.
- What has to be written once is a small program: it reads the public daily prices and volumes, works out the 30
  coins and their sides, and writes one line a month into a log that is never edited. Before it is used it must give
  the same coins, sides and sizes as the locked rule at all 27 decisions of 2020 to 2022.
- Prices from before 2027 are used only as the rule's own input (how wild a coin is, how much it trades). No result is
  worked out for any day before 2027-01-01.
- Beside the rule the log carries two plain comparisons: the same coins always bought, and Bitcoin held.

## When it says no and when it says yes (fixed now)

| After | It is dropped if the score is | It earns a yes if the score is |
|---|---|---|
| 12 months (end of 2027) | below -1.0 | 2.5 or more |
| 24 months (end of 2028) | below 0 | 1.7 or more |
| 36 months | - | 1.4 or more |
| 60 months | - | 1.1 or more |

Looks in between are for interest only and decide nothing. How often this gives a yes (arithmetic, no data):

| If the rule is really | yes within 2 years | yes within 5 years | dropped within 2 years |
|---|---|---|---|
| worthless | 1 in 75 | 1 in 50 | about half the time |
| as good as on the test years (0.85) | 1 in 8 | 1 in 3 | 1 in 8 |

So a yes would mean something, and even a rule that really is this good would usually not have earned one in two years.

## What a yes would be worth

- It would not be a permission to trade. It would make the real exam (one test on the held-back years, for which the
  engine must first be extended) worth its price. After that come your own decision and the law where you live.
- On 1,000 USD such a rule earns about 90 to 190 USD a year, with a losing year between one time in four and two times
  in five. A fall of about 20% on the way is normal for it.
- The exchange's terms allow this paper test (personal research on its public files) and exclude live trading on what
  is built from those files. This rule needs only 30 prices and volumes once a month, so permission may be easier to
  settle for it than for any other rule here. That has not been checked.
- With 1,000 USD nearly half of its positions would be under 10 USD, close to the smallest orders an exchange takes.

## What it costs

No money. A few hours of the assistants' work, once, for the program and its check. From you: nothing, or one word
when you want to see how it stands.

## The advice

As a way to make money: no. As an honest record that costs nothing and cannot be fooled: it is the best thing left.

## Your words

- "set it up": the program is written and checked, and I show you the first month early in February 2027. After that
  "how is it doing" shows you the month's coins and the paper account.
- "stop": the project ends here.
- No answer: nothing is built. Nothing is lost either: the rule and the start date are fixed by this page, so if you
  say "set it up" in the summer, the months since January still count.

END OF TURN
