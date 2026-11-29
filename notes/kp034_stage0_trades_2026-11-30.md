# KP-034, stage 0 (facts only): the trades of BTC and ETH on other venues, reached through the human's own tunnel (2026-11-30)

Ordered by KP-034 (KERNEL_PROPOSALS.md, 2026-11-30; its rules in commit 1e724cb before any request) on the human's
words "connected warp", read as his "vpn on". A worker ran the stage between 01:03 and 01:28 (17:03 to 17:28 UTC on
the 29th); the coordinator recounted its request log, read the terms the worker could not open in a browser, and
ruled. No trading rule was evaluated. No price or size value was printed, written or looked at; no trade file of
any venue was downloaded; nothing dated after 2022-06-30 was opened.

OUTCOME: NO VENUE SURVIVES. R6 (at least two venues other than Binance) cannot be met. KP-034 IS CLOSED AT STAGE 0
and nothing is proposed.

## The route

The human's own tunnel, switched on by him. The worker read its status before every batch (22 readings) and the
coordinator before its own browser reading: "Connected" each time, with the client's note that the network was
unstable. Nobody but the human switched it or changed a setting; no other tunnel, relay, name service or mirror
was used.

## Access (R1)

One handshake per host, judged by the operating system with verification on, nothing sent after the handshake:
all 20 hosts of the six candidates presented their own certificates through the tunnel (issuers such as Amazon,
DigiCert, Google Trust Services, GeoTrust, Let's Encrypt, ZeroSSL), none the block page. The two control hosts
were accepted as before. One handshake and one request failed on a name not resolved and passed on the one retry
the rules allow. The raw records hold this machine's addresses and stay under _build/kp034_stage0/tls_diag/.

## The six candidates

| venue | kind | what closes it or leaves it open |
|---|---|---|
| Bybit | derivatives, daily trade files | CLOSED by R2 (the coordinator's ruling on its terms, below). R3 passes for the two inverse perpetuals on its listing. |
| OKX | derivatives, files by its own index | CLOSED by R3: no trade files before 2021-10 for the four swap families. |
| BitMEX | derivatives, archive on a public cloud store | CLOSED by R3: the venue has closed; the archive cannot go on to today. |
| Coinbase | spot, interface only | CLOSED by R1 and R5: its terms site refuses the generic client; its trades interface takes no time window. |
| Bitfinex | spot, interface only | CLOSED by R1: its interface terms require an account to use the interface. |
| Kraken | spot, one whole-history archive and an interface | UNDECIDED and left so: one venue cannot meet R6. |

## Bybit

- R1: public.bybit.com (the archive), www.bybit.com and its interface documents answer the generic client.
- R3, from the archive's listings (file names only; the listing carries no sizes and no dates of change): the
  inverse perpetuals BTCUSD and ETHUSD have a file for every day from 2019-10-01, 973 of 973 days from 2019-11-01
  to 2022-06-30; the linear BTCUSDT begins 2020-03-25 (730 of 730 days from 2020-07-01); the linear ETHUSDT begins
  2020-10-21 and fails R3 on its own. After the test period the files go on (1,609 per instrument, counted only);
  the newest file was about four days old. No folder of liquidations exists.
- R2. The page of its terms is built by script and shows a 31-page document in a viewer; the coordinator extracted
  its text in a browser (kept under _build/kp034_stage0/docs/browser/) and read the decisive clauses. "BVAPO
  Platform Terms and Conditions", last updated 2026-10-16. Quoted with plain quotation marks:
  - 1.2: "These Terms constitute a legal agreement and create a binding contract between you and Bybit. If you do
    not agree to these Terms, do not access or use the Services, Site or Platform."
  - 3.4: "You understand and agree that the information and services provided by the Platform are not provided
    to, and may not be used by or for the benefit of, any individual or entity institution in any jurisdiction
    where the provision of Bybit's services would be contrary to any Applicable Laws and Regulations, or where we
    are not authorized to provide such Platform or information and Services." It goes on to a list of "excluded
    jurisdictions"; the human's place of residence is not on that list.
  - 6.4, under "Prohibited Uses", says the same of "any individual or institution in any jurisdiction where the
    provision or use thereof would be contrary to any Applicable Laws and Regulations, or where we are not
    authorized to provide such Platform or information and services".
  - 6.3 (k) forbids a use that "uses any robot, spider, site search/retrieval application, or other manual or
    automatic device or process to download, retrieve, index, "data mine", "scrape", "harvest" or in any way
    reproduce or circumvent the navigational structure or presentation of the Platform or its contents".
  - "Applicable Laws and Regulations means the laws, regulations and rules of any Competent Authority that apply
    to Bybit and Users".
- RULED (R2): CLOSED. The venue's own terms say that its information may not be used by an individual in a
  jurisdiction where it is not authorized to provide it. In the human's place of residence a government order
  has the venue blocked; whether the venue is authorized there is a question of law the coordinator cannot
  settle, and that order is the strongest sign there is that it is not. The place is not named, but it is
  described, and the words cover information. A venue is not read against its own terms. Whether 6.3 (k) covers an
  archive the venue itself publishes for download is unclear and no longer matters.
- Not established, and not asked for after the ruling: what a row holds, sizes, the rate (R4, R5). No file read.

## OKX

- R3, from its own documented index of history files (seven index requests): for the swap families BTC-USDT,
  BTC-USD, ETH-USDT and ETH-USD there are no tick-trade files from 2019-11 to 2021-06, monthly or daily, and none
  for spot in the sampled window; files exist from 2021-10 to 2022-06 (nine monthly files per family). Its
  documents say that a backfill of history is in progress, that data are typically available two days after the
  day, and that old files will be rewritten once the backfill is done. CLOSED by R3 ("from 2020-07-01 at the
  latest"); R4 would have to be judged again if the backfill ever reaches 2020.
- R2 (moot; as quoted by the worker from its terms, interface agreement and disclosure of restricted places): the
  place of residence is not named; market data are for "your own personal, non-commercial trading and account
  management purposes" and trading for one's own account "does not constitute commercial resale"; automated
  extraction is limited to what is "reasonably necessary for your personal trading use".

## BitMEX

Its home page says that the venue has closed and that trading ceased in September 2026. An archive that cannot go
on to today fails R3 (the same source must be live at decision time). No request was made to its archive.

## Coinbase

Its terms site answered the generic client with a challenge page (status 403: a script and a cookie are demanded)
and was not asked again; its interface documents bind every user of the market data interface to terms that sit
behind that challenge. Its interface for past trades pages by trade number and takes no time window, so a page
inside the test period cannot be named without first reading pages dated after it. CLOSED by R1 and by R5 as far
as its documents go. No data request was made.

## Bitfinex

Its three terms pages are built by script; the coordinator read them in a browser (texts under
_build/kp034_stage0/docs/browser/).
- Market data terms (last updated 2026-11-25): a licence "to receive, download, store, and copy Bitfinex Market
  Data solely for your Permitted Use", which includes "personal and/or internal use" and "analysis of prices and
  markets"; redistribution, benchmarks and products are prohibited. Nothing here closes it.
- Exchange terms: the persons it does not serve are defined by a list that does not include the place of
  residence.
- Interface terms (last updated 2025-01-07): "In order to use the Bitfinex API, you must first sign up for an
  Account through the Site".
- RULED: CLOSED by R1 (a demand for an account). The public interface answers without one, but using it without
  an account is not what its terms allow, and this project opens no account. No data request was made.

## Kraken

- Terms and documents, as quoted by the worker (not re-read by the coordinator): its list of prohibited regions
  does not include the place of residence; its content may be used "only for your own benefit"; its terms forbid
  "any web scraping, web harvesting, or data extraction methods" and "scripts ... or any other forms of
  automation", while its own article on the downloadable history tells readers to "use the command line" and says
  that "the same data is available programmatically" through its public interface.
- Its history is one archive of every pair, in parts of about 2 GB (about 28 GB), running past the test period,
  rebuilt each quarter; its columns are documented (time stamp, price, volume, a side letter, an order type,
  a trade number); the unit of the time stamp and whose side the letter is are not stated.
- UNDECIDED and left so. With five candidates closed, one venue cannot meet R6, so nothing more was asked of it.

## Requests

The worker made 56 requests through the generic client (Bybit 18, OKX 13, Kraken 13, Bitfinex 6, Coinbase 4,
BitMEX 2; cap 40 per venue), never less than 5.6 seconds apart on a host; none was a data file. Statuses other
than 200: redirects within a venue's own hosts, one redirect to a host not on the list that was not followed, two
guessed addresses not found, the one refusal above, and one name not resolved (retried once). The coordinator's
recount of the log found nothing else. The coordinator's own reading in a browser: the Bybit terms page with its
document, and three Bitfinex pages. A browser is not the generic client: it sends a browser's own headers and
keeps the site's cookies for the visit. No login, no account, no form was used.

## A deviation, flagged by the worker itself

Six listings of the Bybit archive were taken before its terms had been read. KP-034 says that a venue's terms are
read in full before any data file or data endpoint is asked for. RULED: a listing is not a data file, but it is a
request to the archive, and it waits for the terms from now on (added to the form). Nothing is to be undone: the
listings hold file names only and stay under _build/.

## What must not be concluded

- That the block was the only gate. With the block out of the way, each venue's own terms and its own history
  still decided, and they closed the route.
- That these venues' trades hold nothing. Nothing was read; the question was whether they may and can be read.
- That a paid history would fail in the same way. A vendor's licence would govern there; it was not examined
  (STATE.md, decision 20; advised against at this account size).
