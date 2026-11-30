# KP-035, stage 0 (facts only): two more venues' free public histories of trades, and the open points of the venue KP-034 left undecided (2026-11-30)

Ordered by KP-035 (KERNEL_PROPOSALS.md, 2026-11-30; its rules in commit 4c95653 before any request) on the
human's words "okay check more". Run in passes through the day as the human switched his own tunnels; the route
rule was amended once, before any request under it (commit 37fadb2). The coordinator gated each pass, read the
decisive clauses and one script-built page itself, and ruled after each pass in KERNEL_PROPOSALS.md. No trading
rule was evaluated. No price or size value was printed, written or looked at. Nothing dated after 2022-06-30 was
asked for or opened.

OUTCOME: TWO VENUES SURVIVE (HTX, by its coin-margined perpetuals; Kraken, spot). One is closed (Gate). R6 is met,
with two counts left for the door of a study. Generation 8, round 1 is ordered as fixed in KP-034.

## The route, pass by pass

| pass | time | the connection came out in | what was done |
|---|---|---|---|
| 1 | 09:00 to 09:07 | his own country, no tunnel | handshakes; all three venues' sites blocked or refusing; 2 requests |
| 2 | 10:23 to 10:25, 16:05 to 16:10 | a third country (TW) | documents of the two new venues; stopped once by a network failure of the machine |
| 3 | 16:22 to 16:34 | a third country (AU) | the rest of HTX's documents |
| 4 | 17:13 to 17:33 | his own country, the tunnel that keeps it | the look from his own country; then the archives |

Nobody but the human switched a tunnel. Before every batch the state was read without changing it; from pass 2
on, the country was read from two neutral services, and they agreed every time. Three places he tried in
between were not used at all: each is on a list of a venue (KERNEL_PROPOSALS.md, the entries of the day).

## Gate: CLOSED by R1

Both of its sites present their own certificates and both answer the generic client's request for its user
agreement with an access-denied page of their edge (403): from the human's plain connection and through his
tunnel. No document of the venue could be read by the registered means; a browser is not used to get past a
server that refuses. Three requests.

## HTX: SURVIVES (coin-margined perpetuals BTC-USD and ETH-USD)

- R1. Its site and its files answer the generic client. Its download page, built by script, was read by the
  coordinator in a browser through the tunnel that keeps his country: it asks for no login, account or key, and
  shows no terms or notice of its own. From his own country its front page and terms page are byte for byte
  what a third country was served: no refusal, no notice.
- R2. "HTX Platform User Agreement", last updated 2026-09, read to the end with its appendices. His place of
  residence is on neither of its two lists (places "prohibited from using all services"; places "prohibited from
  trading in derivatives"), and it excludes no class of places: it puts the law of the place on the user ("It is
  your responsibility to abide by your local laws") and says "we may not be regulated in all jurisdictions that
  we operate in". It says nothing against automated reading; its interface documents give the public
  interface's rates and say "Public API: It is for basic information and market data. It doesn't need
  authentication"; its own repository gives commands to fetch the files by program. UNCLEAR and binding on any
  live use: "You shall not ... use any of the Intellectual Property for commercial purposes" (the term includes
  databases), beside the download page's own words "to empower your trading strategies"; and the law of the
  place, which the human has decided for himself.
- R3. By header requests on the venue's own site, the daily trade files of both instruments exist on 2020-07-01
  and on 2022-06-30 and on the three dates sampled between; the file of 2019-11-01 does not exist, so the files
  begin after that day and on or before 2020-07-01. Missing days and gaps are NOT counted yet (no listing was
  taken; the cap of 40 requests was all but used: 39). The download page says the new version holds data from
  2026-02-01 and the old version the older data: the archive goes on to today by the venue's own statement.
- R4. One daily file inside DEV read as a stream (403,484 rows): six columns, every value present; the stamp in
  milliseconds since 1970, in order; a file's day runs from 16:00 UTC of the day before to 16:00 UTC; the
  direction reads buy or sell, and the venue's interface document says "Direction refers to the active trading
  direction": the taker's side. Whether past files are rewritten is not known; each file has a checksum file
  beside it.
- R5. Sampled sizes give about 6 GB for both instruments over the whole of DEV (at most about 13 GB), an hour
  or two at the rate measured (1.8 MB a second).
- Liquidations: its public interface goes back 90 days only; the archive lists none among its kinds of data.

## Kraken: SURVIVES (spot BTC/USD and ETH/USD)

- R1. From his own country its site serves the version for his place, with no refusal or notice; its public
  interface and its archive host answer the generic client.
- R2 (terms on file from KP-034, read from his own country that night). Its list of prohibited regions does not
  include his place, and its own page says it serves every country not on that list; its general clauses on
  places turn on its own restrictions; use "only for your own benefit". Its general words against automation
  stand beside its own article, which says of the archive "use the command line" and gives the command, and
  that "the same data is available programmatically" through the public interface: for those two routes its own
  instruction governs.
- R3. Its history is one archive of every pair, in 14 parts, all present, 28.5 GB by their headers, said by the
  venue to hold its whole trade history up to the end of the last quarter. No part was read. Days are NOT
  counted yet.
- R4. Three requests to its public interface with a start inside DEV: stamps in seconds since 1970 with a
  fraction; side letters b and s; order-type letters l and m. Rows of order type m (market) exist and a resting
  order cannot be one, so the row describes the order that took: the side is the taker's. The archive is
  rebuilt each quarter; whether past rows change is not stated.
- R5. The interface alone would take some 93,000 to 338,000 requests a pair for DEV and is not a route. The
  archive is within the bound, and only the two pairs' own byte ranges need be read.
- Liquidations: none (trades only).

## What is left for the door of a study (fixed by ruling, before any file of a study is fetched)

- R3 is counted for both venues from the files themselves: more than 5% of the days of 2020-07-01 to 2022-06-30
  missing, or a gap longer than 14 days, for either coin, puts that venue out, and R6 with it.
- A revision check: a sample of HTX's files read again later against their checksums; a sample of archive rows
  of Kraken inside DEV against the same trades from its public interface.
- The whole-history archive is read as a stream and every row dated after 2022-06-30 is dropped at the door.

## Conditions on any live use (they do not stop a study on DEV)

- Both venues are blocked in the human's place of residence by a government order: their data are reached only
  through his own tunnel or from a server elsewhere (R7). A live use is his own later decision, with the law
  where he lives.
- HTX's "commercial purposes" is unclear on trading one's own account (STATE.md, decision 22).

## Requests

HTX 39 of 40, Kraken 19 of 40, Gate 3; never less than 5.7 seconds apart on a host; one file read (the daily
file above); the archive of Kraken got header requests only. Two deviations of the worker, both without effect:
one local search pattern held a fragment of the name of the human's place (written nowhere); one handshake was
retried after 20 seconds instead of 30. The coordinator's recount of the log found nothing else.
