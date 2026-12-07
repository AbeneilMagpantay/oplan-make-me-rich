# KP-041 stage A: the facts (permission, what must run, the price of a bought history)

Reading only, 2026-12-07, about 08:20 to 08:55 UTC. No data file was fetched or opened (one HEAD request
on the archive host; the archive's listings; documentation, terms and price pages). Nothing was built, no
account, form, key or payment was used. All facts with their source and time: `facts.json`. The raw pages
stayed in a scratch folder outside the repository; only short quotes are here.

Programs (run with the project's Python, `-I`, from this folder's parent root; `<work>` is the scratch folder):
`f0_fetch.py <work> <label> <url> [--head]` (one request: generic User-Agent `research-facts/1.0`,
certificates verified, at least 1.1 s per host, host allowlist, no GET of an archive data file, every request
logged), `f1_batch.py <work> terms|docs|vendors|vendors2|ping` (lists of pages), `f2_listing.py <work>
kinds|folders|summary 2026-12-07` (the archive's bucket listing, as `omr/universe.py` reads it),
`f9_facts.py <work>` (writes `facts.json`). The `docs` list of `f1_batch.py` was not run (see A2.2).
Pages the plain client could not read were read, for A1 only, in the local browser (see "Browser").

## A1 Permission (the venue's own words)

Sources read (date printed on the page; time read 2026-12-07 UTC):
- Archive terms, `TERMS_AND_CONDITIONS.md` of `binance/binance-public-data` (raw.githubusercontent.com):
  "BINANCE VISION DATASET TERMS", Version 1.0, "Last Updated: August 26, 2026"; read 08:21. UNCHANGED since
  the desk study of 2026-11-28 (same version and date; the clauses it quoted read the same).
- Repository README (no date); LICENSE: HTTP 404 (the README's own heading says "Licence MIT").
- Terms of Use: https://www.binance.com/en/about-legal/terms (the address the archive terms link to), shown
  as a PDF in a viewer; "TERMS OF USE, Effective Date: 21 May 2026", 71 pages; browser 08:24. The site
  redirected every `/en/` address to a regional locale it chose for this connection; the PDF served opens with
  a region-specific preamble that is not quoted here (the region is not recorded). The clauses below are in
  the body naming the ADGM Binance Entities.
- List of Prohibited Countries ("Updated: 5 January 2026") and Prohibited Use Policy ("Last updated:
  5 January 2026"), both PDFs; browser 08:28-08:29. The embedded document titles of both PDFs begin with
  "[DRAFT]" (a person's name in one of them is not repeated).
- API terms page (developers.binance.com, "SPOT Exchange Terms of Use", "Last modified on December 4, 2026"):
  "Binance products and services are subject to the Product Terms of Use. Please read it carefully before
  proceeding." The link goes to https://www.binance.com/en/terms. No separate API or market-data licence found.
- USD-M "General Info" (developers.binance.com, "Last modified on December 4, 2026"), read for A1(b) limits.

(a) Storing archive data on one's own machine for personal research: ALLOWS.
  3.2 "You agree to be fully bound by the terms of CC BY-NC-SA 4.0 and these Vision Dataset Terms upon
  downloading, caching, querying, or otherwise utilizing the Datasets." 4.1 "Permitted non-commercial uses are
  limited to academic research, non-monetized open educational projects, algorithmic historical backtesting
  for purely personal non-production research, and non-commercial open-source data science evaluations."

(b) Storing data taken from the live interface; automated, scheduled collection: UNCLEAR.
  No clause found that permits or forbids storing interface data. Prohibited Use Policy, I: "Use of any deep
  linking, web crawlers, bots, spiders, automated devices, programs, scripts, algorithms, or similar manual
  processes to access, obtain, copy, monitor, replicate, or bypass the navigational structure or presentation
  of Binance Services, except as expressly permitted, is prohibited." Terms 33.7 names "application programme
  interfaces" among the Technology "for trading, analysing trades and markets, constructing automated trading
  systems". Limits (General Info): "Repeatedly violating rate limits and/or failing to back off after
  receiving 429s will result in an automated IP ban (HTTP status 418). IP bans are tracked and scale in
  duration for repeat offenders, from 2 minutes to 3 days." "The limits on the API are based on the IPs, not
  the API keys." The figures sit in `/fapi/v1/exchangeInfo` (not called). Archive terms 7.1/7.2 bind "posted
  rate limits, automated script guidelines, and download protocols established on the Binance Vision
  repository and API base endpoints" and bar scripts "designed to circumvent rate restrictions". Whether
  archive terms 2.1 ("data.binance.vision and associated endpoints") reach interface data is not stated.

(c) Trading one's own account on signals computed from the data (quoted, not resolved):
  (i) archive data: FORBIDS on the plain words. 4.2 "You shall not use the Datasets for live proprietary
  trading execution, automated commercial order generation, or signal distribution to third parties for
  direct or indirect compensation." 2.4 "Use of any data derived from, calculated with, or extracted from the
  Datasets (including charts, models, and derivative analytical indicators) is strictly governed by these
  Vision Dataset Terms." The terms do not define "proprietary".
  (ii) interface data: UNCLEAR. No clause found that forbids it; 33.7 as above; Terms 27: licence of Binance
  IP "solely as necessary to allow you to receive the Binance Services for non-commercial personal or
  internal business use"; the reach of the archive terms to "API base endpoints" (7.1) is not stated.

(d) Account or key needed? Archive: no (the README's own examples use plain curl; no key was sent in this
  stage). Interface: "NONE: Endpoint can be accessed freely. [...] MARKET_DATA: Endpoint requires sending a
  valid API-Key." Which endpoints are NONE was not read (A2.2 pages, see below). The Terms' eligibility rule
  (2.1) covers registering "and use the Binance Services", not only account holders.

(e) Places and persons not served (the venue's wording only): Terms 2.1 "(e) not be a Restricted Person;
  and (f) not be located, incorporated, otherwise established in, resident of, or (to the extent applicable)
  a citizen of or operating in a jurisdiction: (i) where it would be illegal under Applicable Law for you to
  access or use the Binance Services, or cause us or any third party to contravene any laws applicable to
  them; or (ii) listed in our List of Prohibited Countries." The list: (i) United States (also citizens and
  persons operating in); (ii) Canada, Netherlands; (iii) Cuba, North Korea, Iran, Crimea, the so-called
  Donetsk and Luhansk People's Republics; "Binance reserves the right to update this list at its discretion
  without prior notice." 25.5: "Binance Services may be wholly or partially restricted in some countries
  [...] You must not attempt in any way to circumvent any such restriction, including by use of any virtual
  private network to modify your internet protocol address." 2.3: extra criteria "may vary by jurisdiction".
  Restricted Person = on UN, EU, US or other sanctions lists, or resident in a listed territory.

(f) A recorder kept for one to two years: archive terms 1.4 "Binance may amend these Vision Dataset Terms in
  its sole and absolute discretion at any time, with or without further notice to you. Any amendment applies
  prospectively to Datasets made available after the amendment takes effect and does not affect your rights
  to Datasets already downloaded under the terms in effect at the time of download." 5.3 datasets may be
  modified, redacted or discontinued "at any time without prior notice". 4.5 redistributed derivative work
  needs attribution and the same licence. Terms of Use 23.1: changes "at any time and your continued use of
  the Binance Services constitutes your consent". README: "Archived files may be updated at a later date [...]
  Below is an exhaustive list of updates performed to the archive" lists two updates (2022-04-21,
  2022-08-08), while the listings show many later rewrites (A2.1).

Not readable with the plain client: www.binance.com (terms, landing/data, two FAQ pages) and every
developers.binance.com page returned HTTP 202 with a script challenge ("Error from cloudfront"); the GitHub
commit history of the terms file: CERTIFICATE ("unable to get issuer certificate"), not tried another way;
https://www.binance.com/en/landing/data in the browser showed "We're sorry, but something went wrong."

## A2 What must run

### A2.1 The archive (listings of 2026-12-07 08:25-08:33 UTC; 201 listing pages)

Kinds under `data/futures/um/daily/`: aggTrades, bookDepth, bookTicker, indexPriceKlines, klines,
markPriceKlines, metrics, premiumIndexKlines, trades. Under `monthly/`: aggTrades, bookTicker, fundingRate,
indexPriceKlines, klines, markPriceKlines, premiumIndexKlines, trades. No `liquidationSnapshot` under USD-M
(only under `data/futures/cm/daily/`). fundingRate: monthly only. metrics and bookDepth: daily only.
Every listed zip has a `.CHECKSUM` (daily aggTrades SOLUSDT and monthly aggTrades BTCUSDT list one checksum
more than zips).
HEAD of BTCUSDT bookDepth 2026-12-06: 561,849 bytes (as listed), Last-Modified 2026-12-07 07:37:15 GMT.

Daily kinds, first day / newest day 2026-12-06 for all live kinds (delay 1 day; files stamped 2026-12-07);
mean size of the last 30 daily zips (BTC / ETH / SOL / DOGE); a GUESS for 30 coins (BTC + ETH + 28 x the
SOL/DOGE mean):

| kind | first day (BTC, ETH, SOL, DOGE) | MB/day BTC/ETH/SOL/DOGE | missing days | 30 coins GB/month (guess) |
|---|---|---|---|---|
| trades | 2019-09-08, 2019-11-27, 2020-09-14, 2020-07-10 | 54.6 / 66.0 / 18.0 / 9.8 | 0 | 15.5 |
| aggTrades | 2019-12-31, 2019-12-31, 2020-09-14, 2020-07-10 | 36.9 / 27.1 / 4.4 / 2.3 | 0 | 4.8 |
| klines 1m | as aggTrades | 0.063 / 0.064 / 0.057 / 0.056 | 0 | 0.05 |
| markPriceKlines 1m | 2019-12-23, 2019-12-23, 2020-09-13, 2020-07-10 | about 0.03 | 56/33/56/27 | 0.02 |
| indexPriceKlines 1m | 2019-12-23, 2019-12-23, 2021-01-01, 2020-07-21 | about 0.03 | 57/400/53/211 | 0.03 |
| premiumIndexKlines 1m | 2019-12-24, 2019-12-24, 2020-09-14, 2020-07-10 | about 0.03 | 6/37/30/42 | 0.03 |
| bookDepth | 2023-01-01 (all four) | 0.56 / 0.60 / 0.56 / 0.58 | 4/3/6/4 | 0.52 |
| metrics (OI, ratios, 5 min) | 2020-09-01, 2021-12-01, 2021-12-01, 2021-12-01 | 0.012 each | 0 | 0.01 |
| bookTicker | 2023-05-16 to 2024-03-30 only (stopped) | 221 / 177 / 130 / 124 (last 30 days) | 0 | (120 if it ran) |

Monthly: fundingRate from 2020-01 (BTC, ETH), 2020-09 (SOL), 2020-07 (DOGE) to 2026-11, under 1 KB a month;
monthly files of 2026-11 stamped 2026-12-01/02. bookDepth missing days include 2023-02-08/09 and 2026-10-08.

Columns: aggTrades, klines, trades are documented in the README (see `facts.json`). Not documented by the
venue: bookDepth, bookTicker, metrics, fundingRate, mark/index/premium klines. From the project's own earlier
readings (not the venue's documentation): metrics (`notes/kp015_tables_v2.txt`), fundingRate (`omr/data.py`),
mark/index/premium as the 12 kline fields. bookDepth and bookTicker: columns not documented; not opened (no
file inside 2020-01-01..2022-06-30). No file was opened in this stage.

Rewriting (old dates with recent LastModified), the same for all four coins:
- metrics: data days 2024-03-04..2025-06-24 (461 files) re-stamped 2026-11-16..30; 2025-03-15..2026-02-12
  (242 files) re-stamped 2026-12-01..07, i.e. during this week; earlier: 2026-02-13..2026-06-20 re-stamped
  2026-08; BTCUSDT 2020-09-01..2021-11-30 first stamped 2026-03-18.
- trades (daily): 2025-08-24 and 2025-09-01..14 re-stamped 2026-10-02..05. Monthly trades BTCUSDT: 2021-02,
  2022-02, 2022-04, 2022-09..11, 2023-02..03, 2023-11 re-stamped 2026-10-07..09.
- aggTrades monthly 2023-05 (all four; BTC also 2023-10) re-stamped 2026-10-07; daily 2023-05..06 and
  2022-09-13 re-stamped 2026-04-16.
- klines daily ETHUSDT 2020-02-02..2021-01 (167 files) re-stamped 2026-04-12..16.
The listing shows only the latest write; whether contents changed cannot be told from it.

### A2.2 The public interface (documentation): NOT READ in this stage

Every developers.binance.com page returned a script challenge to the plain client. The brief allows the
browser for A1 pages only, so the endpoint pages were not opened (the stricter reading). Read: the General
Info page (A1(b)), quoted above. Their current addresses follow the pattern
`https://developers.binance.com/en/docs/products/derivatives-trading-usds-futures/<page>` (the old
`/docs/derivatives/usds-margined-futures/...` addresses redirect there; the old host binance-docs.github.io
returned 404). Known only from the project's own record (not re-read): open interest statistics, long/short
ratios and taker volume refused a 2021 start time (code -1130, desk study S2, 2026-11-27) and "keep 30
days" (KP-015); klines and funding history are served back to 2020 (the kernel's REST backfill in
`omr/data.py`). Liquidations: no archive folder for USD-M; whether a public REST history exists and how
the stream is throttled is NOT SETTLED here.
Reachability: `/fapi/v1/ping` 200 `{}` and `/fapi/v1/time` 200, once each (08:37 UTC).

### A2.3 Conclusion (from the listings; interface lookback unsettled)

| kind | archive day by day | interface after the fact | only as it happens |
|---|---|---|---|
| trades, aggTrades | yes, since 2019/2020, 1 day late | not read | - |
| klines 1m, mark/index/premium 1m | yes, 1 day late | project record: back to 2020 | - |
| funding | monthly files (first Monday) | project record: back to 2020 | - |
| open interest and ratios (5 min) | yes (metrics), 1 day late, rewritten | project record: 30 days | - |
| order book depth | bookDepth since 2023-01-01, 1 day late | current snapshot only (not read) | full depth (streams) |
| best bid/ask | stopped 2024-03-30 | not read | yes |
| liquidations | none for USD-M | not settled | yes (not settled) |

Machine ON ONCE A DAY keeps without a gap: every live daily kind above plus monthly funding, because each
day's file stays in the archive (listed back to 2019/2020); it may miss any number of days and fetch them
later, as long as the archive keeps them (terms 5.3: no promise). Its first-seen copies then date from the
day it fetches. Disk for 30 coins (guess from the table): about 5.5 GB a month without `trades`
(aggTrades + bookDepth + metrics + 1m klines of four kinds), about 21 GB with `trades`.
Machine that NEVER SLEEPS is needed for: liquidations (no USD-M archive), the order book beyond bookDepth,
best bid/ask (archive stopped). Disk: not estimated from documentation; as an anchor, the archive's own
bookTicker files ran 124-221 MB zipped per coin per day for these four coins in early 2024 (a guess of about
120 GB a month for 30 coins for top of book alone); liquidations would be far smaller (not estimated).

## A3 The price of a bought history (public pages only; no request, form or account)

| vendor | price as published | cheapest way to 3 years x 20 coins | trading own account | C3 |
|---|---|---|---|---|
| Tardis.dev | Perpetuals: Academic 350, Solo 700, Professional 1,000, Business 3,000 USD/month | yearly billing only gives 4 years ("Quarterly: 12 months"); Solo about 8,400 USD/yr; no one-off ("Do you offer one-off purchases [...]? No.") | ALLOWS: "This includes trading, investment, research and risk management" | fails: price |
| Crypto Lake | individuals 80 USD/month (64 with a 6-month discount), 300 GB/month limit; companies 500 | not settled (coverage page not read) | UNCLEAR (not mentioned; "may not [...] download major part of it") | fails: licence unclear |
| CoinAPI | order book 8 / 4 / 2 USD per GiB (tiers per day per SKU), pay as you go | size not published; 100 USD buys at most about 50 GiB | UNCLEAR ("internal business purposes only") | fails: licence unclear, price not shown under 100 |
| CoinGlass | Hobbyist 29, Startup 79, Standard 299, Professional 699 USD/month | daily interval only ("1 day: Full history"; 4h: 180 days on Hobbyist); start dates not published | UNCLEAR ("personal use only"; bulk extraction needs permission) | fails: licence unclear, daily only |
| Amberdata | pricing page now redirects to "Kaiko Acquires Amberdata" | - | - | fails: no price |
| Kaiko | on request | - | UNCLEAR ("internal business purposes") | fails: no price |
| CryptoHFTData | free | history from 2025 (Binance liquidations since 2025-06-28) | UNCLEAR for individuals | fails: coverage |
| Coinalyze | free with account and key | intraday kept 1500-2000 points; daily kept | UNCLEAR (terms not read) | fails: licence unclear |
| CryptoDataDownload | 39.99-149.99 USD/month | no depth or liquidation history named | - | fails: not offered |
| Laevitas | no figure in the served text | - | - | fails: no price read |
| Coin Metrics | CERTIFICATE failure; nothing used | - | - | not assessed |
| QuantConnect | page built by script | - | - | not assessed |
| Binance (account holders) | FAQ "Binance Futures Order Book Historical Data" exists (search listing); page not readable with the plain client; account-only endpoint by the search listing | - | - | not assessed; no application |

No vendor meets C3. The cheapest road that fails only on price is Tardis.dev (licence allows trading).

## Requests (plain client; per host)

s3-ap-northeast-1.amazonaws.com 201 (listings), www.kaiko.com 6 (incl. 2 redirects from amberdata.io),
crypto-lake.com 5, docs.coinglass.com 5, www.binance.com 4, developers.binance.com 4, www.coinapi.io 4,
raw.githubusercontent.com 3, tardis.dev 3, docs.tardis.dev 3, www.cryptohftdata.com 3, github.com 2,
fapi.binance.com 2, www.coinglass.com 2, www.amberdata.io 2, data.binance.vision 1 (HEAD), and one each:
binance-docs.github.io, api.coinalyze.net, velo.xyz, www.laevitas.ch, coinmetrics.io, www.quantconnect.com,
www.cryptodatadownload.com. Total 257. Browser page loads: www.binance.com 4, bin.bnbstatic.com 3 (the
venue's PDF viewer), developers.binance.com 4 (one of them a guessed address for the stream rules that
returned "Page not found"; sub-requests not counted).

## Browser

Used for A1 pages only, from this machine: the Terms of Use, the List of Prohibited Countries, the
Prohibited Use Policy (each a PDF in the venue's viewer; text taken page by page), the API terms page, the
USD-M General Info page, the landing/data page (error). No login, form, cookie choice or acceptance; the
browser was closed. Its scratch files, written into the repository's `.playwright-mcp/` folder, were moved
out to the scratch folder.

## Deviation

The vendor home page https://tardis.dev/ (fetched as a price page) carries embedded sample rows of market
data, among them a few quote rows of a Binance futures contract dated 2024-04-01; some passed through a text
search on screen while the prices were being found. They were not used, are not written anywhere, and the
raw copies of that page and of two other vendor pages that show samples were deleted from the scratch folder.

## Not settled

The interface's per-endpoint lookback, keys, weights and the liquidation stream (A2.2); the region-specific
standing of the venue (not this stage's question); vendors' start dates (Crypto Lake, CoinGlass, Coinalyze);
Laevitas and QuantConnect prices; Coin Metrics (certificate); Binance's own order-book history offer.
