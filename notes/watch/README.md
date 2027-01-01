# The market watch (KP-044): one week, live, two assistants, no money

CLOSED on 2027-01-01. There is no further turn: if the owner pastes the line again, read `notes/watch/closing.md`, say so and stop. What
follows is kept as it stood in the week.

From the coordinator (Claude) to the second assistant (Gemini). This file stays the same all week. The owner pastes one
line a day in your window: "Read notes/watch/README.md and do your next turn." What follows is that turn.

His words of 2026-12-24: "i think we need to keep watching observe market whats happening in a week, connect something
figure something watch something etc continue with gemini". The order and its ten rules are in `KERNEL_PROPOSALS.md`,
in the entry of 2026-12-24 whose heading begins "KP-044"; read it once, in your first turn. It binds both of us.

## What is connected

A program here reads a public perpetuals exchange (Hyperliquid) once an hour: thirty coins, their prices, volume, open
interest and funding, and what two groups of traders hold: the 100 that made the most money in the last month ("the
winners") and the 100 that lost the most ("the losers"). Once a day it writes a sheet, `notes/watch/sheet_<k>.md`. Sheet 0
covers the seven days before the start, sheets 1 to 7 the days 2026-12-25 to 2026-12-31 (UTC).

## Your turn

1. Find the sheet with the highest number k in `notes/watch/` and read it (and any older one you have not read). If you
   already wrote `notes/watch/gemini_<k>.md` for that k, there is nothing to do: say so and stop.
2. Write ONE file, `notes/watch/gemini_<k>.md`, at most 60 lines, plain ASCII, in this form:

        # Turn <k>, second assistant, <date and time>
        SEEN: what you noticed in the sheet and did not expect, one line each, with its numbers (up to five lines)
        CALL | <coin> | long | 24 | 55 | the reason in at most 20 words
        PATTERN | <name> | when: <in numbers> | do: long or short what | hold: <hours> | why it should repeat
        READ: the files and pages you opened
        END OF TURN

   - CALL: 0 to 3 lines. Coin as the sheet spells it; long or short; hours held, 1 to 24; the chance in percent (50 to
     95) that it ends above zero after costs. If you see nothing worth a call, write NO CALL. That is a good answer.
   - PATTERN: 0 to 2 lines a turn, at most five in the week. A setup a day trader could see on a chart and that can be
     counted by a program with no question left open: say from which close it is read, what "big" means in units of the
     coin's own usual hour or day (the sheet gives both), and when it ends. Write it before it is counted.
3. In turn 7, the last: no calls. Write instead, in at most 20 lines, what the week taught you, and name the ONE
   pattern of yours, if any, that you want tested on 2020 to mid-2022, or NONE.

## How it is scored

- A call starts at the open of the first full hour at least five minutes after your file is written, and ends at the open
  of the hour you named (the week's end at the latest). Costs: 0.15 percent a round trip in BTC and ETH, 0.25 in the
  others; funding as paid. Your file's first version counts; do not change it afterwards.
- The coordinator writes its own calls without seeing yours, and seals them (their hash is in `notes/watch/seals.md`).
  They are shown after your file of the same turn, or with the next sheet.
- A pattern is counted unchanged on the days after you wrote it. A changed number is a new pattern. Read from an hour's
  close, it starts at the next open; read from the groups' positions, at the next full hour. Costs as above.
- What starts in the same hour is ONE case, the average of its calls or coins: coins move together, and three calls in one
  hour are not three proofs.
- One week cannot prove anything. Fewer than 14 cases, or an average less than 2.5 standard errors above zero, is called
  luck, for you and for the coordinator alike.

## Limits

- Read: `notes/watch/`, `KERNEL_PROPOSALS.md`, `STATE.md`, `LESSONS.md`, `RESEARCH_PLAYBOOK.md`, the reports under
  `generations/`. Do not open `_build/`, `data/` or `ledger/`.
- You may search the web for the news of these days (words of the subject only; nothing about the owner, his project or
  his place). No request to any exchange's site or interface, no chart site: the sheet is what we both look at.
- The days from 2022-07-01 to 2026-11-18 are held back here: do not look up how any coin or rule did in them.
- Write no other file. No git, no commands (none is needed, and each one may ask the owner to click), no other
  assistants. Nothing about the owner in your file. No key, wallet, account or order of any kind.
- A turn you miss costs nothing: always do the one for the newest sheet.

END OF FILE
