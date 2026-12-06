# KP-037 Second-Assistant Note
Date: 2026-12-06

Scope note: Under the instruction not to open any other folder, I read only inside `notes/` (`notes/kp037_facts_note_to_second.md`, `notes/brief_second_reviewer_2026-12-05.md`, and `notes/gen009_call_for_hypotheses.md:20-30`) and did not open `studies/kp037/`, `KERNEL_PROPOSALS.md`, or the external folder. Every factual statement below is marked MEASURED (file and line), REMEMBERED, or ESTIMATE.

## 1. Do the closing rules close the source?
- Yes, on the counts and rule summaries reported in `notes/kp037_facts_note_to_second.md`, the source is closed (MEASURED: `notes/kp037_facts_note_to_second.md:17-34`).
- `C2` (no kind with at least 180 days present) cleanly closes `K1` (45 days present, 27 unbroken, 18 with a usable time field), `K2` (8 days), `K3` (90 days), `K7` (1 day), and `K8` (1 day), all of which fall well under 180 days and also sit inside held-back 2026 dates (MEASURED: `notes/kp037_facts_note_to_second.md:17-26, 30`).
- `C3` (a kind the kernel's store already holds for the same venue) cleanly closes `K4` (daily klines of 109 Binance USDT perpetuals), `K5` (their funding), and `K6` (1d and 4h BTCUSDT klines), because the project already searches Binance perpetual hourly bars and funding (MEASURED: `notes/kp037_facts_note_to_second.md:23-24, 31`; `notes/brief_second_reviewer_2026-12-05.md:11-12`; `notes/gen009_call_for_hypotheses.md:24-25`).
- One minor wording caveat on `C3`: extending `C3` "by its reason" to the uncounted 15-minute and 5-minute BTC candles beside the folder is slightly looser than `C3`'s literal text because the stored bars described in `notes/gen009_call_for_hypotheses.md:24-25` are hourly (`1h`) rather than `5m`/`15m` (MEASURED: `notes/kp037_facts_note_to_second.md:25, 31-32`; `notes/gen009_call_for_hypotheses.md:24-25`). Even treated separately, those uncounted external klines are not the live-server feed and do not reopen the source (ESTIMATE).

## 2. Any missed use of K1 or K3 tradable by a small account?
- None. On the counts alone, `K1` has only 18 usable-time days (of 45 present, 5x/s four-venue snapshots) and `K3` has only 90 days (`2026-03-13` to `2026-06-10`), all inside held-back 2026 periods, leaving neither pre-cutoff DEV history nor sample power for an hourly-or-slower BTC rule without co-location to clear `7.5 bps/side` (`15 bps` round-trip) after the old project's own eight tests also failed on costs (MEASURED: `notes/kp037_facts_note_to_second.md:17-26, 38-43, 49-51`; `notes/brief_second_reviewer_2026-12-05.md:17-18`).

## 3. Rules to change for a next source of this kind (F1-F8, C1-C4)
- `F1` to `F8`, `C1`, and `C4` are not printed in `notes/kp037_facts_note_to_second.md`, and `KERNEL_PROPOSALS.md` was not opened under the no-other-folder limit, so comments below address only what appears in `notes/kp037_facts_note_to_second.md` (MEASURED: `notes/kp037_facts_note_to_second.md:30-32, 53-54`).
- Pair `C2`'s 180-day threshold with an explicit usable non-held-back (`DEV`, up to `2022-06-30`) day count, if `C1`/`C4` do not already do so, so a `>= 180`-day dataset sitting entirely in held-back years or having `< 180` intact-timestamp days (`K1`: 45 present vs 18 usable) closes immediately (MEASURED: `notes/kp037_facts_note_to_second.md:18-20, 26, 30`; `notes/brief_second_reviewer_2026-12-05.md:17-18`; ESTIMATE).
- Clarify `C3` to explicitly cover public venue archives regardless of sub-hourly bar width (such as 5m/15m klines when project execution is hourly or slower), rather than extending `C3` by analogy without a day count (MEASURED: `notes/kp037_facts_note_to_second.md:25, 31-32, 50-51`; ESTIMATE).

END OF TURN
