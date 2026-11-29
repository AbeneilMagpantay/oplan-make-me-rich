# studies/kp033: KP-033 (the aggregate at bar level), stage 0, facts only

A stage of facts ordered by KP-033 (KERNEL_PROPOSALS.md, 2026-11-29; rules in commit 5e05ada before any request)
on the human's idea of trading on the exchanges taken together: which hourly bars of BTC and ETH on venues other
than Binance can be read freely and lawfully from this connection. It evaluates no trading rule. No price or
volume value was printed, written or looked at, and no body of a data service was saved. The report and the
coordinator's rulings are in `notes/kp033_stage0_other_venues_2026-11-29.md`.

Outcome: two venues survive rules R1 to R5 (a Korean spot exchange, won markets; an options and futures venue,
inverse perpetuals in dollars), each with every day of DEV for both coins; a third exchange is blocked on this
connection and the one independent publisher found is closed by R4. A premise study on DEV follows as generation
7, round 1; its plan and code are added here before any series is fetched.

## Scripts of stage 0, in the order they were run

All Python scripts are standard library, run with `-I` from the project's venv. The copies that ran lived under the
git-ignored `_build/kp033_stage0/scripts/`; the copies here differ only in three path lines, so that nothing is
ever written next to them: the request log, saved documents, raw handshake records and the working fact files go
to `_build/kp033_stage0/`.

1. `t1_tls_diag.ps1` (Windows PowerShell 5.1): one TLS handshake per candidate host, judged by the operating
   system's validator, whose verdict is returned unchanged; nothing is sent after the handshake. It refuses the
   history service of KP-032 and the blocked venues. A host that presents the block page is closed.
2. `s0_client.py`: the one HTTP client. User-Agent exactly `data-research-script/1.0`; no key, account, cookie,
   Origin, Referer or contact detail; allowed hosts only; at most 40 requests per data service, at least 5 seconds
   apart; a data request must name a window that ends inside DEV, except two count-only requests per service for
   a recent day, and whole-history files, which are read as a stream; no redirect followed; certificate
   verification never disabled.
3. `d1_docs.py`, `d2_text.py`: terms and interface documentation, saved outside the repository, and their text.
4. `p1_probe.py`: the probes. Of every answer it keeps the status, the number of rows, the first and last time
   stamps and per column the count of values present, then discards the body. Rows of a whole-history file dated
   after 2022-06-30 are dropped at the door and only counted.
5. `s1_log_summary.py`, `s2_presence_check.py`: the summary of the request log and a check of the fact files.

## Fact files kept here (copies of record; counts and time stamps only)

- `facts_upbit.json`, `facts_deribit.json`: per market the daily bars counted, the hourly windows sampled, the
  days present against the days expected, the count-only request for a recent day.
- `facts_cdd.json`: the publisher's files, every DEV hour counted, the rows after DEV only counted.
- `requests_summary.json`: requests by service against the caps.

## Kept out of the repository

Under `_build/kp033_stage0/`: the request log and the refusal record, the saved documents (including the two
terms texts the coordinator read in a browser), and the raw records of the handshakes, which hold this machine's
resolved addresses and certificate stores.
