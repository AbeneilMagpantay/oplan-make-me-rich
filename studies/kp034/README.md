# studies/kp034: KP-034 (the aggregate at trade level), stage 0, facts only

A stage of facts ordered by KP-034 (KERNEL_PROPOSALS.md, 2026-11-30; rules in commit 1e724cb before any request)
on the human's idea of trading on the exchanges taken together: whether the trade-by-trade record of BTC and ETH
on venues other than Binance can be read freely and lawfully from the venues' own public archives or interfaces.
Six candidates: three derivative venues with daily trade files, three spot venues with a trades interface. It
evaluates no trading rule. No price or size value was printed, written or looked at, no trade file was
downloaded, and nothing dated after 2022-06-30 was opened. The report, the outcome and the coordinator's rulings
are in `notes/kp034_stage0_trades_2026-11-30.md`.

## The route

Requests went through the human's own tunnel, switched on by him. No worker switched it on or off, changed a
setting, or used another tunnel, relay, name service or mirror. Before each batch of requests the tunnel's own
read-only status command was read; a batch would not have started unless it read "Connected" (every read did).
A venue's refusal was not retried and not worked around; a network failure was retried at most twice, 30 s apart.

## Scripts of stage 0, in the order they were run

All Python scripts are standard library, run with `-I` from the project's venv. The copies that ran lived under the
git-ignored `_build/kp034_stage0/scripts/`; the copies here differ only in three path lines (the base folder in
`s0_client.py`, `l2_bybit_listing.py` and `t1_tls_diag.ps1`), so that nothing is ever written next to them: all
reads and writes go to `_build/kp034_stage0/`.

1. `t1_tls_diag.ps1` (Windows PowerShell 5.1): reads the route first, then one TLS handshake per host, judged by
   the operating system's validator, whose verdict is kept unchanged; nothing is sent after the handshake.
2. `s0_client.py`: the one HTTP client. User-Agent exactly `data-research-script/1.0`; no key, account, cookie,
   Origin, Referer or contact detail; allowed hosts only; at most 40 requests per venue in all, at least 5 s apart
   per host; the route read before each batch; no redirect followed; certificate verification never disabled;
   data requests must end on or before 2022-06-30 (none was made).
3. `d1_docs.py`, `d2_text.py`, `d3_links.py`, `d4_outline.py`: terms and documents, saved outside the repository,
   their text, their links and their outline.
4. `d1_docs.py` in listing mode: the directory listings of one archive (file names only).
5. `l1_okx_index.py`: one venue's documented download index; for windows after 2022-06-30 only the count of files
   and the last day present were kept.
6. `l2_bybit_listing.py`: days present, missing and the longest gap per instrument from the saved listings.
7. `s1_log_summary.py`: the summary of the request log.

## Fact files kept here (counts only; no name, size or date after 2022-06-30)

- `facts_dev_only.json`: per venue what was established; for the archive with daily files, per instrument the
  first file day, the days present against the days expected, missing days and the longest gap, and only the count
  of files after 2022-06-30.
- `requests_summary.json`: requests per venue against the cap of 40, statuses, retries, the smallest gap per host.

Six listings of one archive were taken before its terms were read; the worker flagged it and the coordinator
recorded it as a deviation (listings now wait for the terms).

## Kept out of the repository

Under `_build/kp034_stage0/`: the request log, the route log, the refused and added hosts, the saved documents,
the listings, the working fact files, the raw records of the handshakes (they hold this machine's resolved
addresses), and the terms texts the coordinator saved from a browser under `docs/browser/`. The place of residence
is named in none of the files here.
