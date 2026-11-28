# KP-031 stage 0 (attention data): facts only - researcher's report (generation 5, round 2)

Started 2026-11-29. Written as the work goes; sections marked PENDING are not done yet.
Rules followed: no count of views or news items of any coin or crypto/finance subject requested or seen; mechanics
only on "Volcano" / "volcano", days before 2020-01-01; generic client "data-research-script/1.0", no contact detail.

## 0. Status

- A1 docs (Wikimedia): DONE (section A1)
- A2 mechanics (Wikimedia): DONE (section A2)
- A3 article map: DONE (section A3)
- A4 coverage count: DONE (section A4): FAIL in every reading
- B1 docs (GDELT): DONE (section B1)
- B2 mechanics (GDELT): DONE (section B2): the host refused the client (429) and was dropped
- B3 query rule (GDELT): DONE (section B3)
- B4 fairness (GDELT): DONE (section B4)

All fetch dates below are 2026-11-28 UTC (the session's local date is 2026-11-29; the servers' Date header read
2026-11-28 ~19:00 GMT). Quotes were taken with the web-fetch tool, which returns quoted sentences through a summarizer;
quotes marked "(summary)" are the tool's paraphrase where it would not quote a long sentence in full.

## A1. Wikimedia page views: facts from the source's own pages

User-Agent policy - https://foundation.wikimedia.org/wiki/Policy:Wikimedia_Foundation_User-Agent_Policy
("This page was last edited on 27 March 2026, at 17:17.")
- "As of February 15, 2010, Wikimedia sites require a HTTP User-Agent header for all requests."
- "Scripts should use an informative User-Agent string with contact information, or they may be blocked without
  notice."
- "The contact information should be given as an email address, a website, or a wiki user ..."
- "User-Agent strings that begin with non-descriptive default values, such as python-requests/x, may also be blocked"
- "Do not use generic agents such as "curl", "lwp", "Python-urllib", and so on."
- "Do not copy a browser's user agent for your bot, as bot-like behavior with a browser's user agent will be assumed
  malicious."
- "As of 2015, Wikimedia sites do not reject all page views and API requests from clients that do not set a
  User-Agent header." ... "the requirement is not automatically enforced."

Rate limits - https://www.mediawiki.org/wiki/Wikimedia_APIs/Rate_limits ("last edited on 8 November 2026, at 20:04")
- Table (req/min): "Requests with no identifying characteristics other than IP address" 10; "Unauthenticated bot
  requests with a compliant User-Agent" 200; browser requests by unauthenticated users 200.
- Clients should "include a meaningful User-Agent header that includes contact information such as an email or full
  URL." The page does NOT define "compliant"; whether a no-contact UA falls in the 10/min class is not stated.
- "When a client exceeds its rate limit, the gateway responds with HTTP status code 429 (Too Many Requests)."; 429
  and 503 "typically also have the Retry-After header set"; without it wait at least five seconds (summary).
- It covers "requests to the Action API and REST APIs"; the analytics (page-view) API is not named.

Robot policy - https://wikitech.wikimedia.org/wiki/Robot_policy ("last edited on 16 March 2026, at 14:19")
- "Always identify your bot clearly via its User-Agent HTTP header by following the Wikimedia Foundation User-Agent
  Policy."
- Action API unauthenticated: "keep the concurrency of your requests to 1 at a time, and below 5 requests per second
  overall." REST API unauthenticated: "keep the concurrency of your requests to 3 at a time, and below 5 requests per
  second overall."
- "Bots that don't follow these guidelines may be rate-limited and informed of the reason."; "When we reply with a
  429 Too Many Requests status code respect the delay specified by the Retry-After header."

Analytics API access policy -
https://doc.wikimedia.org/generated-data-platform/aqs/analytics-api/documentation/access-policy.html
- "Rate limits are dependent on the client's identity and level of access." (no numbers; refers to the page above)
- "The API requires an HTTP User-Agent header for all requests." "Clients making requests without a User-Agent header
  may be blocked without notice." Preferred form "<client name>/<version> (<contact information>) <library/framework
  name>/<version>".
- "Your client may be blocked if you endanger the stability of the service." / "wait for each request to finish
  before sending another request."
- LICENCE: "Data provided by the API is available under the CC0 1.0 license." Use implies the Terms of Use and
  Privacy Policy. (The documentation site's own text is CC BY-SA 4.0; that is the docs, not the data.)
- REST root spec https://wikimedia.org/api/rest_v1/?spec : "Limit your clients to no more than 200 requests/s to this
  API." "Set a unique User-Agent or Api-User-Agent header that allows us to contact you quickly."

Endpoints and history - https://doc.wikimedia.org/generated-data-platform/aqs/analytics-api/reference/page-views.html
and .../examples/page-metrics.html
- "These endpoints serve data starting on July 1, 2015."
- Per-article form (example): https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/{project}/{access}/
  {agent}/{article}/daily/{YYYYMMDD}/{YYYYMMDD}; access all-access|desktop|mobile-app|mobile-web; agent
  user|spider|automated|all-agents (values VERIFIED by the A2 requests; the reference page itself shows no
  parameter text through the fetch tool).

Agent classes - .../concepts/page-views.html and .../changelog.html, and
https://wikitech.wikimedia.org/wiki/Data_Platform/Data_Lake/Traffic/Pageview_hourly ("last edited on 4 November
2026, at 15:33")
- "Page views associated with user agents that self-identify as bots receive the spider category." "Other automated
  traffic, identified as such based on a set of heuristics, receives the automated category instead."
- Changelog 2020-04-29: "Add the automated agent type for page views identified as bots based on a set of
  heuristics" ... "as opposed to the spider agent type that identifies bots based on user agent." No changelog entry
  on reclassifying or backfilling earlier data.
- Pageview_hourly, 2020-04-29 (T238357, record version 0.0.7): "Add the automated agent-type." The schema:
  "Agent accessing the pages, can be spider, user or automated."
- VERIFIED (A2): for Volcano, 2019-01, agent=automated returns 31 daily rows all equal to 0, and all-agents = user +
  spider exactly on every day: earlier traffic was NOT reclassified; before 2020-04-29 the heuristic bots sit inside
  "user".
- Other definition changes inside DEV (Pageview_hourly, summary of entries): 2020-04-21 title validation (emoji
  titles); 2020-06-25 aggregation moved to pageview_actor; 2020-07-01 "Update definition to count new android mobile
  content consumption"; 2020-08-24 "Mobile pageview definition is corrected to count only pageviews with pageview=1 in
  the header".
- DATA LOSS INSIDE DEV (2022-01-26 entry, T300164): "Data loss has been incurred from June 4th 2021 to January 26th
  2022"; "Between 2021-06-04 and 2021-11-03 we have lost on average 2.80% of webrequest-text" and "Between 2021-11-04
  and 2022-01-27 we have lost on average 4.34% of webrequest-text" (pageviews affected; eqiad, later eqiad and
  ulsfo). Not backfilled as far as the page says.
- NEW RECLASSIFICATION (post-DEV, but shows the API's past values ARE restated):
  https://wikitech.wikimedia.org/wiki/Data_Platform/Data_Lake/Traffic/BotDetection (redirects to the current bot
  detection page): "KAPOW" classification, launch planned 2026-10-26; backfill to "retroactively apply the KAPOW
  classification ... from June 20th until October 26th" (2026), daily backfill from 2026-11-12, ending 2026-11-23;
  for public datasets "changes will show on Superset, AQS, Wikistats, Pageviews tool, etc." So per-article values for
  mid-2026 were rewritten after publication. Nothing says DEV-era values were rewritten (only 2015-08-31's backfill of
  2015 data is recorded).

Redirects - .../concepts/page-views.html: "Redirects, particularly redirects based on alternate spellings of a page
title, aren't counted as views of the actual page." VERIFIED (A2): the redirect title "Volcanoes" has its own series
(about 1.1% of the target's views in 2019-01), distinct from "Volcano". Per-article counts are by TITLE: a rename
splits a series.

Publication lag - .../documentation/troubleshooting.html:
- "Data is loaded at the end of the time span in question." "Data for 2015-12-01 was loaded on 2015-12-02 00:00:00
  UTC." "This process is usually done within a few hours, but can take 24 hours or more if there are problems."
- 404 may mean zero views or not yet loaded; "Because of the same caveat (404 means zero or not loaded), zero values
  are omitted from API responses." "... there may be gaps in the time series in the response." (A zero day and a
  missing day are therefore indistinguishable in the response.)
- 429: "This will happen if the storage can't keep up with the request ratio from a given IP." Throttling is at the
  storage layer; cached answers are not throttled (summary).

Revisions - no vintages are offered; stability-policy page covers only API versioning. Evidence of restatement: 2015
backfill; the 2026 KAPOW backfill (above). DEV-era values: no recorded rewrite (DOCUMENTED absence, not proof).

## A2. Page-view mechanics with the generic client (Volcano, 2019; script studies/kp031/a2_pageviews_mechanics.py)

- 8 requests to wikimedia.org, 6 s apart, User-Agent "data-research-script/1.0": ALL 8 answered 200. No 429, no
  403, no rate-limit header (no Retry-After, no x-ratelimit-*). Headers: cache-control "s-maxage=14400,
  max-age=14400"; the 8th (repeat) was a cache hit (x-cache "hit/1", age 43).
- user Jan/Feb/Mar 2019: 31/28/31 daily rows; all-agents, spider, automated Jan 2019: 31 rows each.
- automated 2019-01: 31 rows, every value 0; all-agents - user - spider = 0 on every day (not reclassified).
- Redirect title "Volcanoes": separate series (1.1% of the target's level).
- Repeat of request 1 identical (but served from cache, so it proves nothing about recomputation).
- Compared with the desk study (S23: HTTP 429 after about 12 requests on 2026-11-27/28): at 6 s spacing and 8
  requests there was no refusal. Whether a longer run (about 120 requests, one per article) would stay unthrottled
  is UNVERIFIED.
- The action API on en.wikipedia.org (A3, 94 requests at 6 s spacing with the same client) also answered 200 every
  time: no refusal, no throttling.

## A3. The map from coin to article (studies/kp031/article_map_dev.json)

Method (blind to counts): candidate titles from my own knowledge (275 titles, batched 50 per request, redirects
resolved with section fragments, short descriptions, disambiguation flags), title variants (446 more), the members
of Category:Cryptocurrencies, Category:Blockchains, Category:Ethereum tokens, Category:Decentralized finance,
Category:Decentralized cryptocurrency exchanges and Category:Blockchain games, the links of "List of
cryptocurrencies" and "List of blockchains", and 21 grouped searches (list=search; titles only). No pageviews module,
no mostviewed, no tool that shows counts. Then one request per article: first 500 revisions (creation, redirect
phases, moves recorded in the history), redirects, and the title's own move/delete log; and 3 logs of former titles
plus 2 DEV-era lead sections where a history exceeded 500 revisions or the subject was in doubt.

Result: 36 perpetuals map to an article under R1 (status "article"), 6 are judgement calls ("flagged"), 72 have no
article. Of the 36, only 28 stood in the article namespace AS AN ARTICLE at any time inside DEV (8 were created, or
left draft, after 2022-06-30: the articles of AAVE, ATOM, BNB, CHZ, GRT, MATIC and NEAR, and that of HNT, a draft
from 2022-03-06).

KEY FACT: page views are counted per exact TITLE, and 10 of the 28 DEV articles held a different title during DEV
than today (plus flagged Hedera), 8 of them renamed INSIDE DEV (Monero 2020-12-16; Polkadot 2021-01-04; Cardano 2021-04-28; Shiba Inu
2021-05-26; Tron 2021-06-19 (a case change); Chainlink 2021-07-05; Algorand 2021-10-09; Avalanche 2021-07-23 and
2021-12-19). The current title of Polkadot, Chainlink, Tron, NEO, XRP and Hedera did not hold the article at all in
DEV (renamed after 2022-06-30). A series per coin therefore needs a dated title list, spliced at each rename; the
old title becomes a redirect whose later views are not the article's views (A1).

Table (article namespace start = when the page first stood as an article from which it stayed through DEV end;
"first rev" = the brief's prop=revisions rvdir=newer rvlimit=1 creation time, any namespace):

| perp | status | article now (page id) | first rev | article start | title(s) during DEV |
|---|---|---|---|---|---|
| BTCUSDT | article | Bitcoin (28249265) | 2009-03-08 | 2010-12-14 | Bitcoin |
| ETHUSDT | article | Ethereum (41754003) | 2014-01-27 | 2014-04-09 | Ethereum |
| LTCUSDT | article | Litecoin (37395085) | 2012-10-20 | 2013-04-18 | Litecoin |
| DOGEUSDT | article | Dogecoin (41360413) | 2013-12-14 | 2013-12-14 | Dogecoin |
| XRPUSDT | article | (current title taken after 2022-06-30) (37194754) | 2005-08-06 | 2005-08-06 | Ripple (payment protocol) |
| XLMUSDT | article | Stellar (payment network) (43737395) | 2014-09-04 | 2014-09-04 | Stellar (payment network) |
| DASHUSDT | article | Dash (cryptocurrency) (42935766) | 2014-06-01 | 2014-06-01 | Dash (cryptocurrency) |
| XMRUSDT | article | Monero (45714713) | 2015-03-19 | 2015-03-19 | Monero (cryptocurrency); Monero from 2020-12-16 |
| ZECUSDT | article | Zcash (51849458) | 2016-10-03 | 2016-10-03 | Zcash |
| BCHUSDT | article | Bitcoin Cash (54679407) | 2017-07-28 | 2017-07-28 | Bitcoin Cash |
| ETCUSDT | article | Ethereum Classic (51159152) | 2016-07-25 (redirect) | 2017-04-26 | Ethereum Classic |
| FILUSDT | article | Filecoin (54859253) | 2017-08-11 | 2017-08-11 | Filecoin |
| EOSUSDT | article | EOS.IO (55930375) | 2017-11-30 | 2017-12-26 | EOS.IO |
| DOTUSDT | article | (current title taken after 2022-06-30) (56086757) | 2017-12-19 | 2017-12-19 | Polkadot (project); Polkadot (cryptocurrency) from 2021-01-04 |
| NEOUSDT | article | (current title taken after 2022-06-30) (56146044) | 2017-12-27 | 2017-12-27 | NEO (cryptocurrency) |
| XTZUSDT | article | Tezos (61225478) | 2019-07-06 | 2019-07-06 | Tezos |
| TRXUSDT | article | (current title taken after 2022-06-30) (61565140) | 2019-08-20 (draft) | 2020-01-05 | TRON (cryptocurrency); Tron (cryptocurrency) from 2021-06-19 |
| IOTAUSDT | article | IOTA (technology) (56694947) | 2017-07-05 | 2020-05-03 (deleted 2018-04-23, back from draft) | IOTA (technology) |
| ADAUSDT | article | Cardano (blockchain platform) (52920286) | 2017-01-19 (unrelated sandbox) | 2020-10-23 | Cardano (cryptocurrency platform); Cardano (blockchain platform) from 2021-04-28 |
| LINKUSDT | article | (current title taken after 2022-06-30) (67444790) | 2021-04-19 | 2021-04-19 | Chainlink (cryptocurrency); Chainlink (blockchain) from 2021-07-05 |
| AVAXUSDT | article | Avalanche (blockchain platform) (64064664) | 2020-05-25 (draft) | 2021-05-07 | Avalanche (Consensus Protocol); (protocol) from 2021-07-23; (blockchain platform) from 2021-12-19 |
| 1000SHIBUSDT | article | Shiba Inu (cryptocurrency) (67654959) | 2021-05-13 | 2021-05-13 | Shiba Inu coin; Shiba Inu (cryptocurrency) from 2021-05-26 |
| MANAUSDT | article | Decentraland (58406152) | 2018-09-05 (redirect) | 2021-06-10 | Decentraland |
| ALGOUSDT | article | Algorand (67291815) | 2021-04-03 (draft) | 2021-06-19 | Algorand (cryptocurrency platform); Algorand from 2021-10-09 |
| AXSUSDT | article | Axie Infinity (68186473) | 2021-07-08 | 2021-07-08 | Axie Infinity |
| SOLUSDT | article | Solana (blockchain platform) (68695418) | 2021-09-10 | 2021-09-10 | Solana (blockchain platform) |
| ICXUSDT | article | ICON (blockchain platform) (69792725) | 2022-01-16 (draft) | 2022-01-23 | ICON (blockchain platform) |
| LUNAUSDT | article | Terra (blockchain) (70802298) | 2022-05-16 | 2022-05-17 (after the collapse) | Terra (blockchain) |
| HNTUSDT | article | (title taken after 2022-06-30; a draft in DEV) (70242990) | 2022-03-06 (draft) | after 2022-06-30 | - (draft only) |
| AAVE, ATOM, BNB, CHZ, GRT, MATIC, NEAR | article | (seven articles created after 2022-06-30) | after 2022-06-30 | after 2022-06-30 | - |
| HBARUSDT | FLAGGED | (current title taken after 2022-06-30) (56941030) | 2018-03-25 | 2018-03-25 | Hashgraph (subject in DEV: the technology) |
| UNIUSDT | FLAGGED | Uniswap (65962534) | 2020-11-28 | 2020-11-28 | Uniswap ("Decentralized cryptocurrency exchange") |
| PEOPLEUSDT | FLAGGED | ConstitutionDAO (69324622) | 2021-11-21 | 2021-11-21 | ConstitutionDAO (an organization) |
| BATUSDT | FLAGGED | Brave (web browser) (49173931) | 2016-01-21 | 2016-01-21 | Brave (web browser); BAT itself redirects to a section |
| SANDUSDT | FLAGGED (likely no) | The Sandbox (2012 video game) (43997175) | 2014-10-01 | 2014-10-01 | The Sandbox (video game) (the 2012 mobile game) |
| MKRUSDT | FLAGGED (likely no) | Dai (cryptocurrency) (65842451) | 2020-11-14 | 2020-11-14 | MakerDAO; Dai (cryptocurrency) from 2020-12-24 (a different coin) |

No article (72): 1INCH ALICE ALPHA ANKR ANT APE AR AUDIO BAKE BAL BAND BLZ BTT BZRX C98 CELO CELR CHR COMP COTI CRV
DENT DODO DYDX EGLD ENJ ENS FLM FTM GALA GMT GTC HOT ICP IMX IOST IOTX KAVA KNC KSM LINA LRC MTL OCEAN OGN OMG ONE ONT
QTUM REEF REN RLC ROSE RSR RUNE SNX SRM STORJ SUSHI SXP THETA TLM TOMO TRB UNFI VET WAVES YFII YFI ZEN ZIL ZRX
(reasons per coin in article_map_dev.json: no page; a redirect to a SECTION (Arweave -> Odysee, BNB -> Binance,
BAT -> Brave); a company article only (IMX, BTT, CHR, SAND); an unrelated subject under the name (ENJ, HOT,
Audius -> Audianism, Horizen -> Horizon, Oasis Network -> a radio station)).

R3 (two qualifying articles): only CHZ (two candidate articles), both created after DEV, so it does not move any count.

## A4. Coverage count and KP-031's coverage rule (studies/kp031/coverage_count.py -> coverage_stage0.json)

Masks: the kernel's own, under the DEV ceiling, as kp030_run.py gets them (load_udata("dev_end"); Blocked top30
with UNIVERSE_BLOCK_MONTHS, next30 with UNIVERSE_BLOCK_MONTHS_G8; .inplay()); decisions = DEV rows at Sunday 23:00.
"Has a unit" = at least one coin of the band in play. top30: 130 DEV decisions, 113 with a unit (first 2020-05-03),
in play 28.1 on average. next30: 130, 82 with a unit (first 2020-12-06), in play 28.6 on average. Last known day at a
decision = the Friday (KP-031's lag: a day is known from the bar opening one full day after it ends). Series start =
later of 2020-05-01 and the article's start, read as L (the brief's literal first revision, any namespace), M (in
the article namespace as an article) or T (M, and the title holding it unchanged for the H days); strict = status
"article" only, broad = also the 6 flagged. U = upper bound (any article today, dates ignored), not a reading.

| band | H | reading | mean with a series | share >= 10 | share >= 15 | max at any decision |
|---|---|---|---|---|---|---|
| top30 | 7 | L strict / broad | 15.58 / 16.92 | 0.991 / 0.991 | 0.920 / 0.965 | 19 / 20 |
| top30 | 7 | M strict / broad | 15.21 / 16.55 | 0.965 / 0.965 | 0.752 / 0.965 | 19 / 20 |
| top30 | 28 | L strict / broad | 15.25 / 16.57 | 0.965 / 0.965 | 0.894 / 0.965 | 19 / 20 |
| top30 | 28 | M strict / broad | 14.86 / 16.18 | 0.965 / 0.965 | 0.690 / 0.938 | 19 / 20 |
| top30 | 28 | T strict / broad | 14.62 / 15.93 | 0.965 / 0.965 | 0.637 / 0.858 | 19 / 20 |
| top30 | 56 | L strict / broad | 14.61 / 15.84 | 0.929 / 0.929 | 0.841 / 0.929 | 19 / 20 |
| top30 | 56 | M strict / broad | 14.19 / 15.42 | 0.929 / 0.929 | 0.602 / 0.832 | 19 / 20 |
| top30 | 56 | T strict / broad | 13.70 / 14.90 | 0.929 / 0.929 | 0.487 / 0.708 | 19 / 20 |
| next30 | 7 | L strict / broad | 5.63 / 6.87 | 0.000 / 0.085 | 0 / 0 | 9 / 10 |
| next30 | 7 | M strict / broad | 5.45 / 6.68 | 0.000 / 0.061 | 0 / 0 | 8 / 10 |
| next30 | 28 | L strict / broad | 5.56 / 6.79 | 0.000 / 0.049 | 0 / 0 | 8 / 10 |
| next30 | 28 | M strict / broad | 5.38 / 6.61 | 0.000 / 0.049 | 0 / 0 | 8 / 10 |
| next30 | 56 | L, M, T strict / broad | 5.21-5.46 / 6.39-6.67 | 0.000 / 0.000 | 0 / 0 | 8 / 9 |
| next30 | any | U strict / broad (upper bound) | 8.29 / 9.52 | 0.256 / 0.585 | 0 / 0 | 12 / 13 |

(The top30 minimum is 0 at the first decisions after 2020-05-01, before H days have passed since the floor.)

VERDICT for page views under KP-031's coverage rule: FAIL, in every reading (L, M, T), every H (7, 28, 56) and both
ways of counting the flagged cases. The decisive item is next30: at most 10 coins in play have a series at any
weekly decision, and at least 10 at no more than 8.5% of the 82 decisions that have a unit (90% required). It does
not depend on H or on the rulings: even the upper bound (every coin with any article today, dates ignored) reaches
at least 10 at only 25.6% (strict) / 58.5% (broad). top30 alone would meet the ">= 10 at 90%" item in every reading
(0.929 to 0.991) and the "mean >= 15" item only in some (strict: L at H7 and H28, M and T at H7; broad: all but
T at H56); it is next30 that closes it. By KP-031: "A source that fails it is closed at stage 0 without any series
opened."

## B1. GDELT news counts: facts from the source's own pages

DOC 2.0 API - https://blog.gdeltproject.org/gdelt-doc-2-0-api-debuts/ (post of 2017-06-20; no update notes)
- TimelineVol: "the API does not return a raw count of matched articles" ... "the timeline reports volume as a
  percentage of all global coverage monitored by GDELT."
- TimelineVolRaw: "it returns the actual number of distinct articles that matched your query"; "an additional
  "norm" field is returned that records the total number of all articles GDELT monitored"; "NOTE that this norm
  field is NOT smoothed when smoothing is enabled." (Also TimelineVolInfo, TimelineTone, TimelineLang,
  TimelineSourceCountry.)
- Resolution: "For time spans of less than 72 hours, the timeline uses a time step of 15 minutes"; "for time spans
  from 72 hours to one week it uses an hourly resolution"; "for time spans of greater than a week it uses a daily
  resolution." TIMELINESMOOTH "up to a maximum of 30" steps.
- Reach (as launched): "By default the DOC API searches the last 3 months"; STARTDATETIME/ENDDATETIME "must be
  within the last 3 months" (2017 text, superseded below).
- Syntax: "Anything found inside of quote marks is treated as an exact phrase search."; OR lists in parentheses,
  "Boolean OR blocks cannot be nested at this time."; minus sign excludes; "near" (words within N words; "Phrase
  matching is not supported"); "repeat" (a word at least N times); sourcelang, domain, theme operators. Matching is
  "anywhere in the article" (full text). Searches cover the "65 machine translated languages" only (GDELT
  "machine translates all of the coverage it sees in 65 of those languages into English").
- Date stamp: the page speaks of "articles published" in a window (STARTDATETIME: "only articles published after
  this date/time stamp will be considered") and never of a first-seen time. Whether a count is stamped by the
  publication time or by the time GDELT crawled the article is NOT stated (UNVERIFIED).
Reach since 2018 - https://blog.gdeltproject.org/doc-2-0-updates-1-5-year-searching-and-updated-mobile-interface/
(post of 2018-05-18): "the DOC 2.0 API will now search from January 1, 2017 to present"; "The rolling window cutoff
we formerly used to limit the DOC 2.0 API to the past year of coverage has been permanently replaced with this new
fixed starting date"; and "we've now limited the other output modes to just consider the last 3 months of the
specified search window" (article lists: only the last 3 months of a window).
Rate limits - https://blog.gdeltproject.org/ukraine-api-rate-limiting-web-ngrams-3-0/ (2022-02-28): "Our APIs are
rate limited to protect the underlying ElasticSearch clusters" ... "given the enormous volume of requests we
receive during peak events."; high-volume users "should use the Web NGrams 3.0 dataset". No number, no status code
and no etiquette (contact, User-Agent) stated on any page read.
GDELT 2.0 - https://blog.gdeltproject.org/gdelt-2-0-our-global-world-in-realtime/ (2015-02-19): data streams
"stretch back to late morning February 19, 2015"; updates "every 15 minutes"; 65 languages "translated in realtime";
the source list's expansion is "a perpetual task". Nothing on revising past data.
Terms - https://www.gdeltproject.org/about.html (Terms of Use section): "all datasets released by the GDELT Project
are available for unlimited and unrestricted use for any academic, commercial, or governmental use of any kind
without fee."; "You may redistribute, rehost, republish, and mirror any of the GDELT datasets in any form. However,
any use or redistribution of the data must include a citation to the GDELT Project and a link to this website". No
named licence. Whether the API's derived counts are a "dataset" under these terms is not stated (they are presumably
covered; UNVERIFIED).
Revisions - no page read says whether timeline counts for a past day can change (e.g. when sources are added,
deduplicated or reprocessed). B2 repeats one request after 10 minutes; that cannot detect slower restatement.

## B2. GDELT mechanics with the generic client (studies/kp031/b2_gdelt_mechanics.py -> b2_mechanics.json)

8 requests to api.gdeltproject.org (cap 12), "volcano" and "mount etna" only, windows before 2020, each new query at
least 10 s after the previous request (in fact 12 to 26 s), User-Agent "data-research-script/1.0":
| n | UTC | query / window | status |
|---|---|---|---|
| 103 | 19:33:43 | volcano, TimelineVolRaw, 2018-01-01..2019-12-31 (the client's FIRST GDELT request) | 429 |
| 104 | 19:34:09 | same, single retry | 200 |
| 105 | 19:34:22 | volcano, TimelineVol, same window | 429 |
| 106 | 19:34:49 | same, single retry | 200 |
| 107 | 19:35:01 | volcano, TimelineVolRaw, 2016-12-01..2017-01-31 | 429 |
| 108 | 19:35:23 | same, single retry | 200 ("Invalid query start date.") |
| 109 | 19:35:35 | "mount etna" eruption, TimelineVolRaw, 2018-2019 | 429 |
| 110 | 19:35:58 | same, single retry | 429 -> host dropped |
- The 429 body (all five identical, 444 bytes): "Please limit requests to one every 5 seconds or contact <a GDELT
  e-mail address> for larger queries. All high-traffic users should switch to our ngrams dataset: ... For trend
  analysis, please see our daily newsletter briefings: ...". Headers: date, server "GDELT Server", connection close,
  content-length; NO Retry-After, no rate-limit header. The client waited 10 s (its default without Retry-After) and
  then retried once. The refusal came at 12 s or more after the previous request, so it does not match the stated
  "one every 5 seconds" for this client alone: the limit is likely per IP address or global under load (UNVERIFIED).
- After the second consecutive refusal (109, 110) the host was marked refused and no further request was sent; the
  identical repeat 10 minutes later (the revision check) was therefore NOT done.
- What the answered requests show (VERIFIED): a two-year window before 2020 returns a DAILY time line (730 points,
  2018-01-01 .. 2019-12-31, dates stamped "YYYYMMDDT000000Z", step 24 h); TimelineVolRaw gives "value" (raw count of
  matching articles) and "norm" (all articles monitored that day); TimelineVol's value equals value/norm x 100 (first
  5 days: 0.12854 vs 0.1285, 0.12557 vs 0.1256, ...). A window starting 2016-12-01 is rejected ("Invalid query start
  date."), consistent with the documented start of 2017-01-01. The answer carries "cache-control: public,
  max-age=900", so a repeat within 15 minutes may be served from a cache anyway.
- The index total moves a lot: the daily norm ranged from 249,511 to 729,864 articles in 2018-2019; its mean was
  526,261 in January 2018 and 409,670 in December 2019 (a fall of 22% in two years).
- Under a STRICTER reading of the brief ("if it refuses again, stop"), the client should have stopped after the
  second 429 (request 105) instead of after the second consecutive one; requests 107 to 110 would then not have been
  sent. Flagged for the coordinator; every request stayed within the cap and the pace.

## B3. Proposed query form per coin (NOT sent) - studies/kp031/gdelt_query_proposal.json (b3_query_proposal.py)

Rule: Q(coin) = "<N>" (cryptocurrency OR crypto OR token OR blockchain), N = the coin's own project name during DEV,
an exact phrase; never the ticker. If the project changed its name inside DEV: ("<old>" OR "<new>") plus the same
context block (two OR blocks in one query: syntax not verified; the docs only forbid nesting). Names come from the
A3 article as it stood in DEV (32 coins, "wikipedia_title") or from my knowledge (82 coins, "researcher_knowledge", UNVERIFIED: the
projects' own pages are not on the allowed hosts). Renames inside DEV that need two names (dates UNVERIFIED): MATIC
(Matic Network -> Polygon), OMG (OmiseGO -> OMG Network), BNB (Binance Coin -> BNB), ICP (Internet Computer /
DFINITY); the later renames of ALPHA and SXP (dates UNVERIFIED, possibly inside DEV) are not used.

Collision classes: A coined word (44), B rare word or a name with other uses (33), C ordinary word or a major other
subject (37). Class C (the context block may not separate them): 1000SHIB (Shiba Inu, the dog breed), AAVE (the
dialect), ALPHA, ANT (Aragon, the region), ATOM (Cosmos), AVAX (Avalanche), BAL (Balancer), BNB (bed and breakfast),
COMP (Compound), DASH, DENT, DODO, EGLD (Elrond), EOS (cameras), GALA, GRT (The Graph), HNT (Helium), ICP (Internet
Computer), ICX (ICON), IOTA, KAVA, KSM (Kusama, the artist), LUNA (Terra Luna), MATIC (Polygon), NEO, OMG, ONE
(Harmony), ONT (Ontology), SAND (The Sandbox), SRM (Serum), SXP (Swipe), TLM (Alien Worlds), TRX (TRON, the films),
UNFI (UniFi; also a grocery distributor's ticker), WAVES, XLM (Stellar), ZRX (0x). Class B: 1INCH ADA AUDIO BAND BTT
BZRX CELO CELR CHR COTI CRV DOT ENJ FLM FTM GMT HBAR HOT IMX KNC LINA LINK MTL NEAR OCEAN OGN REEF REN ROSE RSR SOL
THETA ZEN. Even with the context block, a crypto article that mentions "dash" or "stellar" or "the graph" in passing
counts for the coin: precision cannot be measured without listing articles (possible only through 3-month windows).

## B4. What could make news counts uninformative or unfair to test (facts, with sources where I have them)

- Growth and change of the index: the source list is a "perpetual task" (GDELT 2.0 post); the "norm" total moves
  with it, so raw counts must be divided by norm (TimelineVol does this; the norm is not smoothed). B2 shows how much
  the norm moved over 2018-2019 for the whole index (see B2).
- The normalising total is ALL monitored articles, not crypto articles: a market-wide wave of crypto news raises
  every coin's share; a cross-sectional book would rank shares, so the common part cancels only if each coin's
  ambiguity noise is small.
- Ambiguity: 37 of 114 names are class C (B3); their counts mix other subjects, and the mix differs by coin, which is
  unfair across the cross-section (e.g. Avalanche during an ice-hockey season, Dash during a DoorDash story).
- Small counts: the desk study (row D3) judged small coins "rarely in the news" (UNVERIFIED here: no coin count was
  looked at). A daily count of 0, 1 or 2 makes a weekly change of attention mostly noise.
- Syndication: the raw count is of "distinct articles" (URLs); the same wire story on many sites counts many times
  (documented definition; the deduplication rule is not stated).
- Translation: matching runs on machine translations of 65 languages; a coined name may be translated or
  transliterated inconsistently (UNVERIFIED).
- Time stamps: whether a day's count is by publication or crawl time is not documented (B1); the API's dates are
  UTC ("Z"); a margin of one full day (KP-031's data rule) would cover crawl lags of hours.
- Revisions and availability: no documented vintages; rate limiting "during peak events" (2022 post) is exactly
  when a live recorder would need it.

## C1. Each source against the admission points

| point | Wikimedia page views (per article, daily) | GDELT DOC 2.0 news counts (daily time line) |
|---|---|---|
| (a) history over DEV and held-back years | VERIFIED: daily per-article data from 2015-07-01 (doc) and returned for 2019 (A2); covers DEV and after. BUT definition change 2020-04-29 (automated class, not reclassified: VERIFIED on Volcano), further definition changes 2020-07-01 and 2020-08-24, and a documented 2.80%/4.34% traffic loss 2021-06-04..2022-01-27 (DOCUMENTED); series are per TITLE and 8 of the 28 DEV articles were renamed inside DEV (VERIFIED from logs) | VERIFIED: queries reach back to 2017-01-01 (doc; a window from 2016-12-01 is rejected) and 2018-2019 returned 730 daily points; covers DEV and after |
| (b) knowable stamps, lag to assume | DOCUMENTED: UTC days; "Data for 2015-12-01 was loaded on 2015-12-02 00:00:00 UTC"; "usually done within a few hours, but can take 24 hours or more". Lag: KP-031's (known from the bar opening one full day after the day ends) fits the normal case; the historical load times of DEV days are UNVERIFIED (no vintages); a zero day and a not-yet-loaded day both answer 404 | PARTLY: daily bins stamped in UTC (VERIFIED); whether an article is dated by publication or crawl time is NOT documented (UNVERIFIED); 15-minute update cycle (DOCUMENTED, 2015) |
| (c) same source live | VERIFIED: the live API answered the no-contact client (8 page-view and 94 action-API requests, all 200). DOCUMENTED risk: scripts without contact details "may be blocked without notice" | REFUSED for this client: 429 on 5 of 8 requests at 12-26 s spacing, twice in a row on the 4th query (VERIFIED) |
| (d) free, terms | VERIFIED free, no key; DOCUMENTED: data "available under the CC0 1.0 license"; Terms of Use apply | VERIFIED free, no key (3 answers); DOCUMENTED: "unlimited and unrestricted use ... without fee", citation and link required; no named licence |
| (e) revisions | DOCUMENTED: no vintages; a 2015 backfill; the 2026 bot reclassification ("KAPOW") restated mid-2026 values in the public API; no DEV-era restatement recorded (absence of a record, not proof) | UNVERIFIED: nothing documented; the 10-minute repeat could not be sent (host dropped) |

## C2. What happened with the no-contact client on each host

- wikimedia.org (page-view API): 8 requests, all 200, no limit header, last one a cache hit. No refusal.
- en.wikipedia.org (action API): 94 requests, all 200. No refusal, no throttling.
- api.gdeltproject.org: 8 requests: 429, 200, 429, 200, 429, 200, 429, 429 (B2). Dropped after the two consecutive
  refusals; not reached again by any route. No 403 anywhere; no TLS failure anywhere.
- Documentation pages read with the web-fetch tool (not scripted): foundation.wikimedia.org, www.mediawiki.org,
  wikitech.wikimedia.org, meta.wikimedia.org, doc.wikimedia.org, wikimedia.org (REST spec), blog.gdeltproject.org
  (including its own site search, twice), www.gdeltproject.org. No search engine was used.

## C3. Judgement calls and open questions for the coordinator

1. Map rulings needed (none moves the verdict): UNIUSDT Uniswap (a protocol under R1, or "an exchange" under R2?);
   PEOPLEUSDT ConstitutionDAO (an organization: R2?); HBARUSDT (during DEV the page was "Hashgraph", about the
   technology); BATUSDT (BAT redirects to a section of "Brave (web browser)"; is BAT the browser's own token?);
   SANDUSDT (the article is the 2012 mobile game; likely not R1); MKRUSDT ("Dai (cryptocurrency)", a different coin;
   likely not R1). R3: CHZ (two candidate articles), both after DEV.
2. "Creation time": the brief's literal first revision (L) counts drafts, user sandboxes (Cardano's first revision
   is an unrelated 2017 sandbox) and redirect phases; I also counted the stricter M and T readings and flagged the
   difference. The verdict is FAIL under all three.
3. "Has a unit": read as at least one coin of the band in play (next30 has one at 82 of 130 DEV decisions, from
   2020-12-06). The verdict does not depend on it.
4. Held-back exposure (stricter reading of the brief): (i) the action API returns today's metadata, so I necessarily
   received post-DEV creation and rename dates; all are written "after 2022-06-30" in every output and were not
   printed, but the raw responses in _build/kp031_stage0/ hold them; (ii) today's titles and redirects reflect
   post-DEV events (e.g. six current titles were taken after 2022-06-30); (iii) the category members, list links and
   search results I read and saved (now under _build/kp031_stage0/work/) are today's lists and include coins and
   events after 2022-06-30; (iv) my own candidate titles included five post-DEV project names from general knowledge
   (not named here; now only in the working files under _build/kp031_stage0/work/, and removed from
   a3_variants.py), used only to confirm no such page exists (all missing).
   No count, price or market row of any period was seen. At the coordinator's gate, (iii) and (iv) were moved out of
   the repository folder to _build/kp031_stage0/work/.
5. GDELT refusal: I applied "retry once, stop after a second refusal" per request; the stricter reading (stop after
   the second 429 overall) would have stopped at request 105. KP-031: a source that refuses a generic client is
   dropped, not worked around; GDELT's text points to a contact e-mail and to its Web NGrams files, which would be a
   different route needing a ruling (not taken).
6. The desk study's 429 on Wikimedia after about 12 requests (S23) did not recur at 6 s spacing; the cause is unknown.

## C4. Sober judgement

- Page views: NOT usable. Closed at stage 0 by KP-031's own coverage rule: next30 never has more than 10 coins with a
  series (at least 10 at no more than 8.5% of decisions; 90% required), and even an upper bound ignoring all dates
  reaches only 26% (strict) / 59% (broad). 72 of the 114 coins have no article at all. Even top30 alone would not
  give a fair study: the series start in May 2020 at the earliest, eight articles change title inside DEV (each a
  break or a splice), some articles appear during or right after the events a study would try to predict (Terra the
  day after its collapse of May 2022; Shiba Inu during its rally of May 2021), the 2021-06..2022-01 traffic loss is
  uneven by data centre, and which coins have articles at all is itself known with hindsight.
- News counts: NOT usable as things stand. The API refused this client (429, twice in a row at 12+ s spacing) and
  was dropped under KP-031's rule. Had it answered, coverage would be complete by construction, but 37 of 114 names
  are ordinary words or major other subjects, the daily index total moved by a factor of almost 3 within 2018-2019,
  the dating basis (publication or crawl) is undocumented, and nothing is known about revisions. A fair premise study
  on it looks doubtful even with access; I would not put it above the coordinator's "few chances in a hundred".
- Net: no source survives stage 0 on the facts gathered here.

## C5. Files written (final layout after the coordinator's gate)

- studies/kp031/ (ASCII, LF; nothing committed): README.md; s0_client.py (the one HTTP client), s0_log_summary.py;
  a2_pageviews_mechanics.py, a2_inspect.py, a2_mechanics.json; a3_titles.py, a3_variants.py (later project names
  removed), a3_harvest.py, a3_searches.py, a3_details.py (the method record of the map; their inputs and outputs are
  under _build, so they do not run from here); make_article_map_dev.py, article_map_dev.json (the map, DEV facts
  only); coverage_count.py, coverage_stage0.json; b2_gdelt_mechanics.py, b2_mechanics.json; b3_query_proposal.py,
  gdelt_query_proposal.json.
- _build/kp031_stage0/ (git-ignored): the raw responses of all 110 scripted requests, by host; and work/: the working
  files built from today's page metadata (article_map.json, a3_candidates.json, a3_resolved.json,
  a3_variants_resolved.json, a3_harvest.json, a3_search_results.json, a3_queries.json, a3_article_titles.json,
  a3_details.json, a3_checks.json, a3_build_map.py, a3_checks.py), kept out of the repository because today's
  metadata carry names, titles and dates from after 2022-06-30.
- Scratch gen005_r2/: stage0_report.md (the full report), stage0_report_for_repo.md (this copy), requests_log.jsonl
  (every scripted request: UTC, host, path and query, status, bytes, limit headers), refused_hosts.json (GDELT's
  refusal: status, headers, body), coverage_stage0_prev.json (the first coverage output, for the equality check), and
  helper scripts.
- No git write; no write under omr, tests, ledger, data, strategies, studies/kp029, studies/kp030, generations,
  tools, notes, audits, or any root .md; nothing under ledger/returns or ledger/trials opened.

## C6. Scripted requests sent per host

wikimedia.org 8; en.wikipedia.org 94 (Wikimedia total 102 of the cap of 150); api.gdeltproject.org 8 (of 12).
Total 110.

## Coordinator's note (2026-11-29; appended by the coordinator)

- This is the researcher's report of KP-031's stage of facts in its copy for the repository: the researcher
  replaced the names, titles and dates from after 2022-06-30 that today's page metadata had put into the working
  text by neutral phrases and updated the file list; nothing else differs from the report as delivered. Facts
  about the sources themselves (their own later announcements, the fetch dates) stand.
- The coordinator's gate: the request log, gone through by script, holds 110 requests: 8 page-view requests, all
  for articles on volcanoes and days of 2019; 94 requests for page metadata, searches and category lists, none
  using the page-views property; 8 news-index requests on two subjects that are not coins, windows before 2020.
  No count of any coin was requested. The coverage numbers quoted in the records were read from
  studies/kp031/coverage_stage0.json.
- Rulings. (1) Page views: closed by KP-031's coverage rule; the six judgement calls of the map are moot.
  (2) News counts: closed under KP-031's access sentence as written. The log shows a throttle, not a ban (three
  of four distinct requests were answered at the one retry about 25 seconds later; the fourth was refused
  twice), and a slower client might be served. KP-031 set the published pace as the test before the facts, and
  the rule is applied as written, not re-read after the outcome; the e-mail and bulk-file routes are not taken.
  The human can reopen it with a word. (3) The researcher's reading of "retry once" (per request, stopping at
  two refusals in a row) is accepted: every request stayed within the cap and the pace.
- Held-back care: page metadata are today's, so they carry creation dates, renames and list members from after
  2022-06-30. None of it is market data, and none of it is committed: the working files stay under _build/, and
  studies/kp031/article_map_dev.json holds the DEV facts only.
