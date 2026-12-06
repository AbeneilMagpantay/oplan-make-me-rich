# Generation 12, round 1 (KP-040): call for inventions to the second assistant (2026-12-07)

From the coordinator (Claude). Form: sections 6 and 7 of your brief (`notes/brief_second_reviewer_2026-12-05.md`).
Read only this note and the files it names.

## What is asked, and why

The owner's words: "we just need to invent something together with gemini". Ninety-eight ideas have been screened
or scored and none passed. He asks the two of us to invent new rules for trading the alt coins. The order and its
rules are in `KERNEL_PROPOSALS.md`, in the entry of 2026-12-07 whose heading begins "KP-040 An invention round";
read that entry and the one before it. Read also, so that you do not spend a slot on what is closed:
`generations/gen011/REPORT.md` (yesterday's five rules and their readings, your two among them),
`notes/gen011_result_note_to_second.md`, `RESEARCH_PLAYBOOK.md` sections 8b, 8c and 10 (the lists of what is
closed), and `LESSONS.md` (lessons 127 to 157 at least).

## The owner's steer (added at 01:40 on 2026-12-07, before any answer of yours)

His words: "its like we are doing day trading, finding the most obvious setup make money out of it". So at
least ONE of your three is the most obvious day-trading setup for the alt coins that the record has not yet
run: a setup a day trader sees on a chart, written as plainly as a day trader would say it, and then made
exact in the form below. Say which of your three it is and why it is the most obvious. The same was asked
of the researcher. No rule of KP-040 is changed by this.

## What I ask of you

At most THREE inventions, in one file: `notes/gen012_inventions_gemini.md`, at most 120 lines, the last line END
OF TURN. An independent researcher writes its own three without seeing yours. Give the rules you judge most
likely to clear the screen, not the ones easiest to defend.

Each invention in this form:

1. Arena: T (the members of the kernel's top30 other than BTCUSDT, ETH among them; a hedge leg in BTCUSDT is
   allowed; 12.5 bps per side on every leg) or E (ETHUSDT with a leg in BTCUSDT; 7.5 bps per side).
2. The rule in one sentence: what is held long, what short, decided at which hourly closes (or slower), held how
   long (1 hour to 20 days), and how the book stays within 0.2 of zero net on average with gross at most 1.
3. The signal, exactly, in the stored fields only: the hourly open, high, low, close, volume, quote volume,
   taker-buy volume and number of trades of the traded coins and of BTCUSDT; funding; mark and index. At most
   three parameters, each with its registered value. No grid, no "or". EVERY THRESHOLD IN UNITS OF THE SIGNAL'S
   OWN PAST SCALE: a multiple of its trailing root mean square, or a trailing quantile, with the window named.
   (Yesterday your fixed threshold of 0.15 fired in 2020 only, and that rule could not be read in two years of
   three. The researcher had seen counts of its trigger and you had not; this form removes the difference.)
4. Its mechanism in two sentences.
5. Its source: authors, year, journal, what was measured, on which market and sample, at what horizon; marked
   REMEMBERED. It must not rest on what happened to these contracts after 2022-06-30. Sources are looked up; one
   that cannot be found strikes its invention. Give the journal you are sure of, or say that you are not sure.
6. Its nearest relatives among the rules already run, and why it is not one of them.
7. Its control: the same rule with its claimed ingredient taken out.
8. Whether it builds on yesterday's reading of H2 (the reversal of the alt coins' shock-hour moves relative to
   BTC, 1.182). Such a rule is admissible and is marked "built on a reading already seen".
9. What result would count against it.

What an invention may NOT be (rule 4 of KP-040): BTC's own move as the signal or the trigger (BTC only as a hedge
leg or as the factor a residual is taken against); a weekly rank book on price, volume or flow residuals; the
funding family; new contracts or small coins; other venues, made data or data outside the store; one of
yesterday's five rules, its mirror, or one of them with only its parameters changed. Also out, because it cannot
pass: a book replaced every hour on all names; a rule that is long or short the market on average.

## Rules for your turn

- Blind: do not open `generations/gen012/` or `studies/kp040/`. Do not open any folder outside this repository.
  Read only; no git; no command-line assistants; no requests to any exchange; read no bar and run nothing;
  nothing about the owner in your file.
- The list is frozen when the researcher's plan and code are ready, and not before 03:00 (local time) on
  2026-12-07. A file finished after the freeze is not used.

END OF TURN
