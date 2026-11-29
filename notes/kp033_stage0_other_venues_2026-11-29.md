# KP-033 stage 0: lawful free routes to hourly bars of BTC and ETH on venues other than Binance. Facts (2026-11-29)

Repository copy of the researcher's report of the stage of facts ordered by KP-033 (KERNEL_PROPOSALS.md, rules in
commit 5e05ada before any request), made by the coordinator from the researcher's final message, followed by the
terms the coordinator read itself and its rulings. Scripts and fact files are in `studies/kp033/`; the saved
documents, the request log, the refusal record and the raw records of the handshakes are in the git-ignored
`_build/kp033_stage0/`. No price or volume value was printed, written or looked at; no body of a data service was
saved; no blocked venue and no history service of KP-032 was contacted. Quotations from Korean pages are given
here in English; the originals are in the saved pages.

## 1. The candidates and what became of them

| candidate | kind | handshake (operating system, verification on) | outcome at stage 0 |
|---|---|---|---|
| Upbit (won markets KRW-BTC, KRW-ETH, spot) | exchange | accepted, own certificate (5 host names) | passes R1, R3, R4; R2 ruled below |
| Deribit (BTC-PERPETUAL, ETH-PERPETUAL) | exchange | accepted, own certificate (5 host names) | passes R1, R3, R4; R2 ruled below |
| Bitstamp | exchange | REJECTED: the block page | closed by R1; not reached in any other way |
| Bitvavo (the one replacement used) | exchange | accepted | its developer agreement answered 403 twice to the generic client; no data request; not taken further |
| CryptoDataDownload (files of Bitstamp, Gemini, Bitfinex bars) | publisher | accepted | closed by R4 (below); its terms are "non-commercial uses only" |
| Coin Metrics community data | publisher | not probed | not taken: the desk study's reading of its terms (personal non-production research) |

Two generic searches found no second independent publisher of free hourly bars by exchange.

## 2. Access (R1) and requests

All requests by the one scripted client (User-Agent `data-research-script/1.0`; no key, account, cookie, Origin,
Referer or contact detail), at least 5 seconds apart to a data service. Upbit: 34 of 40, all HTTP 200. Deribit: 18
of 40, all HTTP 200. CryptoDataDownload: 6 of 40 (whole files read as a stream, rows after 2022-06-30 dropped at
the door and only counted). Bitvavo: 0. Documents: 24 requests. After DEV: two count-only requests each for Upbit
and Deribit (a recent day: status and number of rows). The coordinator recounted the log: no other request
names a time after 2022-06-30 23:00 (Upbit's bound `to` is exclusive), and no data body is on disk.

Stated limits. Upbit: 10 calls a second per address in the candle group; requests carrying an Origin header get
one per 10 seconds (none is sent); the limit may change after notice. Deribit: a credit system; without credits a
request is refused and the session ended; "Unauthenticated API requests are used to access public information,
such as market data, without requiring a user account. We prefer users making authenticated requests to our
platform even for publicly available information. For this reason our policy is more strict on unauthenticated
users."; "we ask users to refrain from making excessive or redundant calls and ensure that they only request data
as needed." (docs.deribit.com, fetched 12:53:45Z).

## 3. History (R3)

| venue and market | first hourly bar found | hours to 2022-06-30 23:00 | days 2020-07-01..2022-06-30 | days in DEV | longest gap | counted / sampled | after DEV | live |
|---|---|---|---|---|---|---|---|---|
| Upbit KRW-BTC | 2020-01-01 00:00 (earliest asked; daily bars from 2019-10-05) | yes | 730 of 730 | 912 of 912 | none | daily bars counted exactly; hourly: the first week of every DEV quarter and the last week, 11 x 168 hours, all present | yes (24 of 24 rows) | yes |
| Upbit KRW-ETH | the same | yes | 730 of 730 | 912 of 912 | none | the same | yes | yes |
| Deribit BTC-PERPETUAL | 2020-01-01 00:00 (earliest asked) | yes | 730 of 730 (see note) | 912 of 912 (see note) | none | 912 consecutive daily bars counted; hourly: 7 windows of 1,000 hours covering every quarter, all present | yes | yes |
| Deribit ETH-PERPETUAL | the same | yes | the same | the same | none | the same | yes | yes |
| CryptoDataDownload, Bitstamp and Gemini files | 2018 and 2015 to 2016 | yes, every DEV hour counted | 730 of 730 | 912 of 912 | none | every hour counted | yes | yes |
| CryptoDataDownload, Bitfinex files | 2018 | yes, a few duplicated hours | 730 of 730 | 912 of 912 | none | every hour counted | NO: stopped in 2025-10 | no |

Note on Deribit: its daily bars open at 08:00 UTC. The 912 bars from 2019-12-31 08:00 to 2022-06-29 08:00 are
consecutive; the calendar date 2022-06-30 counts as absent in the fact file only because its daily bar runs past
the end of DEV and was not requested. The hourly bars run to 2022-06-30 23:00.

## 4. Stamps and restatement (R4); what a bar holds

- Upbit: the bar's time is "the start time of the candle (UTC)" by its documentation; a candle is not made for an
  interval without a trade (none was missing in what was counted). Columns: opening, high, low and last price in
  won, the won traded, the coin quantity traded, and the time the last tick was stored. Delay of publication and
  restatement of past bars: not stated.
- Deribit: the time axis is "milliseconds since UNIX epoch"; open or close is not said in words. Established as
  the OPEN by the documentation's example (the first tick equals the start asked) and by three windows (a
  window starting 2020-01-01 00:00 returned first the daily bar stamped 2019-12-31 08:00, the bar that contains
  the start; a window ending 2022-06-30 00:00 returned last the bar stamped 2022-06-29 08:00). Hourly ticks fall
  on the hour. Columns: open, high, low, close in dollars, volume in coin, cost in dollars. "Block Trades and
  Block RFQ trades are not included in chart prices or volume." Delay and restatement: not stated.
- CryptoDataDownload: "compiled from the websites of the cryptocurrency exchanges identified herein (or from the
  Cryptocompare.com API)"; "refreshed daily at 00:00 UTC" (the whole file is rewritten each day); rows carry no
  vintage; whether a row is stamped at the open or the close is not stated; units of the time column differ by
  file.
- A design fact: Upbit is quoted in won, so a gap between venues carries the won-dollar rate, which no source
  here provides.

## 5. The terms (R2)

Read by the researcher's script: Deribit's article 4.6 as published in its notice of the terms of 2021-01-29;
CryptoDataDownload's licence line ("Creative Commons Attribution-NonCommercial-ShareAlike 4.0") and terms ("for
non-commercial uses only"). Not readable by script: Upbit's Open API agreement (a page built by script in the
browser) and Deribit's current membership terms (403 to the generic client).

Read by the coordinator in a browser on 2026-11-29 (a terms page is written to be read so; the texts are saved in
`_build/kp033_stage0/docs/browser/`):

- Upbit, Open API terms in force since 2024-10-30. Article 2: the Open API service is a connection module by
  which programs the user makes or provides connect to the exchange's system to query quotes and balances, to
  place and query orders, and to deposit and withdraw. Article 5: the copyright in all data and content provided
  through the Open API service and its documentation is the operator's; the user may not use, reproduce,
  distribute or alter it without authorisation, or use it for profit-making purposes. Article 6: the user keeps
  to the law, these terms and the developer centre's guides and usage limits, and may not transfer, distribute
  or license to others for a fee a program that uses the service.
- Deribit, Exchange Membership Terms, version of 13 August 2026 ("by accessing or making use of Deribit's website
  and/or services you ... agree to be bound"). Clause 2.10: "The use of market data and/or derived data is for
  personal use only. You are not allowed to aggregate, resell, publish, forward or in any other way process
  market data and/or derived data (except for personal use) without prior written approval from us." Clause
  27.1 i): "you will not perform any (distributed) denial of service or other malicious attacks, or conduct any
  systematic or automated data collection activities (including without limitation scraping, data mining, data
  extraction and data harvesting) on our systems". Clause 2.11: "You will be able to access and use the Exchange
  using any API, algorithm, software ... that Deribit may support or provide to you."

## 6. The coordinator's rulings (2026-11-29)

- Gate: the request log recounted by script (82 rows; hosts, caps and pace as reported; the four requests after
  DEV are the count-only ones; no data body saved); the fact files read (counts and time stamps only); the raw
  records of the handshakes recounted for the venue hosts; the two terms texts read in full or by their relevant
  clauses.
- CLOSED at stage 0: Bitstamp (R1, the block page). CryptoDataDownload (R4 as written: the stamp of a bar is not
  established by its pages, and the whole file is rewritten daily with no vintage and from more than one
  provenance; R2 unclear; its Bitfinex files are also no longer live). Bitvavo and Coin Metrics are not taken.
- Upbit, R2: reading quotes with one's own program is what the service is for; article 5's "for profit-making
  purposes" is UNCLEAR as to trading one's own account elsewhere on the strength of its quotes (the service
  itself exists for trading). Not closed for a study on DEV. CONDITION: no live use of this input before the
  question is settled with the exchange or decided by the human (open decision 15).
- Deribit, R2: trading one's own account is personal use, and reading bars through the documented public
  interface within its policy is the access the operator offers; clause 27.1 i) is read as aimed at collection
  outside it. UNCLEAR at the margin. Not closed for a study on DEV. CONDITIONS: only what the study needs is
  requested, once, at the published pace; no live use before the question is settled (open decision 15).
- R4: Upbit's stamp is documented; Deribit's is established as the bar's open by its example and by three
  windows. Neither says whether past bars are restated: the study re-reads a sample of bars at a later time
  and compares (a revision check, CONSTITUTION 3.2 (e)), and uses a bar only after a margin written in the plan.
- R5: TWO venues other than Binance survive, the minimum. THE SOURCE SURVIVES STAGE 0. By KP-033 the next step is
  a premise study on DEV in unit core, generation 7, round 1, under the pass rule fixed in KP-033.
- For the plan: no exchange-rate series is admitted; a hypothesis on the won market must be built so that the
  won-dollar rate cancels or enters only as a slow level removed against a trailing average. Deribit's daily
  bars run from 08:00 to 08:00 UTC; hourly bars are used.
