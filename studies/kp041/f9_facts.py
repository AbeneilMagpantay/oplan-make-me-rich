"""KP-041 stage A: build facts.json from the work folder and the quotes read, and print the A2 table.

    python -I f9_facts.py <work>

Inputs (all in <work>, outside the repository): listing_summary.json (f2_listing.py), requests.jsonl (every
plain request), pages/*.meta.json (status and time of each page). The quotes below were copied from the pages
named with them (plain client: f0_fetch.py; browser pages: the local browser, see README). Output:
studies/kp041/facts.json (ASCII). Refuses to write if a home-folder path would appear.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
COINS = ("BTCUSDT", "ETHUSDT", "SOLUSDT", "DOGEUSDT")
RAW = "https://raw.githubusercontent.com/binance/binance-public-data/master/"
BROWSER = "local browser on this machine, 2026-12-07 08:23-08:31 UTC (machine clock)"

ARCHIVE_TERMS = {
    "url": RAW + "TERMS_AND_CONDITIONS.md",
    "title": "BINANCE VISION DATASET TERMS",
    "version_and_date_printed": "Version: 1.0; Last Updated: August 26, 2026",
    "changed_since_desk_study_2026_11_28": "no: same version and date; clauses 2.4, 3.1, 3.3, 3.4, 4.1, 4.2, 7.1, 7.2 read as quoted in notes/desk_study_other_data_2026-11-28.md section 1A",
    "quotes": {
        "1.2": "These Vision Dataset Terms are supplemental to, form part of and are subject to the Binance Terms of Use (as updated and amended from time to time, the \"Terms of Use\").",
        "1.4": "Binance may amend these Vision Dataset Terms in its sole and absolute discretion at any time, with or without further notice to you. Any amendment applies prospectively to Datasets made available after the amendment takes effect and does not affect your rights to Datasets already downloaded under the terms in effect at the time of download.",
        "2.1": "Binance publishes historical market data, order book metrics, trade flow logs, and related indicators (the \"Datasets\") made available through data.binance.vision and associated endpoints.",
        "2.4": "Use of any data derived from, calculated with, or extracted from the Datasets (including charts, models, and derivative analytical indicators) is strictly governed by these Vision Dataset Terms.",
        "3.1": "Datasets are provided to you under the Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International Public License (\"CC BY-NC-SA 4.0\"), incorporated herein by reference, except where specifically designated otherwise.",
        "3.2": "You agree to be fully bound by the terms of CC BY-NC-SA 4.0 and these Vision Dataset Terms upon downloading, caching, querying, or otherwise utilizing the Datasets.",
        "4.1": "Permitted non-commercial uses are limited to academic research, non-monetized open educational projects, algorithmic historical backtesting for purely personal non-production research, and non-commercial open-source data science evaluations.",
        "4.2": "You shall not use the Datasets for live proprietary trading execution, automated commercial order generation, or signal distribution to third parties for direct or indirect compensation.",
        "4.5": "You shall ensure that any redistributed derivative work based on the Datasets provides appropriate attribution to Binance Vision and remains licensed under the identical CC BY-NC-SA 4.0 terms.",
        "5.3": "Binance reserves the right to modify, redact, or discontinue access to any specific market pair, dataset, or endpoint at any time without prior notice.",
        "6.4": "You assume complete and unshared responsibility for all trading, investment, or technological decisions derived from Your use of the Datasets.",
        "7.1": "You agree to strictly abide by all posted rate limits, automated script guidelines, and download protocols established on the Binance Vision repository and API base endpoints.",
        "7.2": "You shall not deploy scraping routines, scripts, or continuous automated queries designed to circumvent rate restrictions or impair platform hosting operations.",
    },
}
REPO_README = {
    "url": RAW + "README.md",
    "date_printed": "none",
    "quotes": {
        "publication": "All symbols are supported, with new daily data becoming available the next day and new monthly data at the first monday of the month.",
        "updates": "Archived files may be updated at a later date as a result of recently discovered issues. Below is an exhaustive list of updates performed to the archive, containing the file path for reference, and CHECKSUMs of the replaced file and the replacement file:",
        "updates_listed": "two entries only: 2022-08-08 (kline updates, 'Fixed inconsistent data') and 2022-04-21 (aggregate trade updates)",
        "checksum": "Each zip file has a .CHECKSUM file together in the same folder to verify data integrity.",
        "licence": "Licence MIT (the README's own heading; the separate LICENSE file returned HTTP 404)",
    },
    "columns_documented": {
        "aggTrades (USD-M)": "Aggregate tradeId, Price, Quantity, First tradeId, Last tradeId, Timestamp, Was the buyer the maker (same as /fapi/v1/aggTrades)",
        "klines (USD-M)": "Open time, Open, High, Low, Close, Volume, Close time, Quote asset volume, Number of trades, Taker buy base asset volume, Taker buy quote asset volume, Ignore (from /fapi/v1/klines)",
        "trades (USD-M)": "trade Id, price, qty, quoteQty, time, isBuyerMaker (from /fapi/v1/trades)",
        "not documented in the README": "bookDepth, bookTicker, metrics, liquidationSnapshot, fundingRate, markPriceKlines, indexPriceKlines, premiumIndexKlines",
    },
}
COLUMNS_FROM_PROJECT_RECORD = {
    "note": "not the venue's documentation: the project's own earlier readings of sample files dated before 2022-07-01 (no file was opened in this stage)",
    "metrics": "create_time, symbol, sum_open_interest, sum_open_interest_value, count_toptrader_long_short_ratio, sum_toptrader_long_short_ratio, count_long_short_ratio, sum_taker_long_short_vol_ratio (notes/kp015_tables_v2.txt, 2026-11-19)",
    "markPriceKlines / indexPriceKlines / premiumIndexKlines": "the 12 kline fields, volume-like fields zero, count = samples per bar (notes/kp015_tables_v2.txt section 2)",
    "fundingRate": "calc_time, funding_interval_hours, last_funding_rate (omr/data.py renames them calc_time, interval_hours, rate)",
    "bookDepth, bookTicker": "columns not documented; not opened (no file inside 2020-01-01..2022-06-30: bookDepth starts 2023-01-01, bookTicker 2023-05-16)",
    "liquidationSnapshot": "no USD-M folder; COIN-M only; columns not documented; not opened",
}
TERMS_OF_USE = {
    "requested_url": "https://www.binance.com/en/about-legal/terms (the address the archive terms link to)",
    "how_read": "the page shows the terms as a PDF in a viewer; text extracted page by page in the " + BROWSER,
    "pdf": "https://bin.bnbstatic.com/static/cms/cg08ou2ak0tn7mcplvfg/file/54284e650a844e1d64c3729fc98b49082c6f7cad69737bfee59ac700e51eb158.pdf",
    "title_and_date_printed": "TERMS OF USE; Effective Date: 21 May 2026; 71 pages",
    "regional_note": "the site redirected every /en/ address to a regional locale chosen by the site for this connection; the PDF served begins with a region-specific preamble (not quoted; the region is not recorded, as the brief asks); the clauses quoted below are in the body that names the ADGM Binance Entities",
    "quotes": {
        "2.1 (e)-(f)": "(e) not be a Restricted Person; and (f) not be located, incorporated, otherwise established in, resident of, or (to the extent applicable) a citizen of or operating in a jurisdiction: (i) where it would be illegal under Applicable Law for you to access or use the Binance Services, or cause us or any third party to contravene any laws applicable to them; or (ii) listed in our List of Prohibited Countries.",
        "2.3": "Without prejudice to Clause 2.1 (Eligibility criteria), we may, from time to time, apply additional eligibility requirements for specific Binance Services and/or particular jurisdictions, and such eligibility criteria may vary by jurisdiction.",
        "23.1": "We can make changes to these Terms and any terms and conditions incorporated by reference (other than the Rulebooks), such as any Product Terms, at any time and your continued use of the Binance Services constitutes your consent to such changes.",
        "25.5": "Binance does not specifically target users in certain jurisdictions and Binance Services may be wholly or partially restricted in some countries (including but not limited to our List of Prohibited Countries). [...] You must not attempt in any way to circumvent any such restriction, including by use of any virtual private network to modify your internet protocol address.",
        "27": "We grant to you a non-exclusive licence for the duration of the Agreement, or until we suspend or terminate your access to the Binance Services, whichever is sooner, to use the Binance IP, excluding the Trade Marks, solely as necessary to allow you to receive the Binance Services for non-commercial personal or internal business use, in accordance with the Agreement.",
        "33.7": "Such technology and electronic services may include, but are not limited to, trading technology, web applications, application programme interfaces, software, software code, programmes, protocols and displays (collectively, the \"Technology\") for trading, analysing trades and markets, constructing automated trading systems and/or to assist or facilitate the provision, availability or connectivity of the Binance Platform provided or made available by Binance to you for access or use.",
        "definition Restricted Person": "a person or legal entity who is (a) named on, or owned or controlled by any person or legal entity named on the lists maintained by the United Nations Security Council, the European Union, and the United States, or any other sanctions authority as determined by Binance from time to time [...] or (b) located, incorporated, otherwise established in, or resident in any territory in the List of Prohibited Countries.",
    },
}
PROHIBITED_COUNTRIES = {
    "requested_url": "https://www.binance.com/en/legal/list-of-prohibited-countries (named in the Terms of Use definitions)",
    "pdf": "https://bin.bnbstatic.com/static/cms/cg08ou2ak0tn7mcplvfg/file/2dead3dd5d9bccb32694e2f0fe5c7f2c6b583e7a6f851296edef7088340e6df5.pdf",
    "how_read": BROWSER,
    "date_printed": "Updated: 5 January 2026",
    "quote": "The below Countries, and such other locations, as designated by Binance from time to time, form the List of Prohibited Countries as described in Binance's Terms of Use. Binance reserves the right to update this list at its discretion without prior notice.",
    "list": {
        "(i) located, incorporated, otherwise established in, resident of, a citizen of, or operating in": ["United States"],
        "(ii) located, incorporated, otherwise established in, or resident of": ["Canada", "Netherlands"],
        "(iii) located, incorporated, otherwise established in, or resident of": ["Cuba", "North Korea", "Iran", "Crimea (as defined in US Executive Order 13685)", "The so-called Donetsk People's Republic (as defined in US Executive Order 14065)", "The so-called Luhansk People's Republic (as defined in US Executive Order 14065)"],
    },
    "metadata_note": "the PDF's embedded document title begins with '[DRAFT]' (a person's name in that title is not repeated)",
}
PROHIBITED_USE = {
    "requested_url": "https://www.binance.com/en/about-legal/prohibited-use-policy",
    "pdf": "https://bin.bnbstatic.com/static/cms/cg08ou2ak0tn7mcplvfg/file/3c287bd60863eccef6a16b8580190c96d4c9414931928d7fafdb227bf967cd63.pdf",
    "how_read": BROWSER,
    "date_printed": "Last updated: 5 January 2026",
    "quote_I": "Use of any deep linking, web crawlers, bots, spiders, automated devices, programs, scripts, algorithms, or similar manual processes to access, obtain, copy, monitor, replicate, or bypass the navigational structure or presentation of Binance Services, except as expressly permitted, is prohibited.",
    "quote_I_end": "Introducing viruses, malware, or any harmful code, using anonymizing proxies or disposable emails to access services, bypassing robot exclusion protocols or any action that may cause Binance to lose services from its providers is prohibited.",
    "metadata_note": "the PDF's embedded document title reads 'Copy of [DRAFT] Binance - Prohibited Use Policy (5 Jan 2026).docx'",
}
API_TERMS = {
    "requested_url": "https://developers.binance.com/docs/binance-spot-api-docs/PROD-TERMS-OF-USE (redirects to https://developers.binance.com/en/docs/products/spot/PROD-TERMS-OF-USE)",
    "how_read": BROWSER,
    "title": "SPOT Exchange Terms of Use",
    "date_printed": "Last modified on December 4, 2026",
    "quote": "Binance products and services are subject to the Product Terms of Use. Please read it carefully before proceeding.",
    "link": "'Product Terms of Use' links to https://www.binance.com/en/terms (the general Terms of Use above); no separate API or market-data licence was found",
}
GENERAL_INFO = {
    "url": "https://developers.binance.com/en/docs/products/derivatives-trading-usds-futures/general-info",
    "how_read": BROWSER + " (read under A1(b), the limits on automated collection)",
    "date_printed": "Last modified on December 4, 2026",
    "quotes": {
        "limits": "When a 429 is received, it's your obligation as an API to back off and not spam the API. Repeatedly violating rate limits and/or failing to back off after receiving 429s will result in an automated IP ban (HTTP status 418). IP bans are tracked and scale in duration for repeat offenders, from 2 minutes to 3 days.",
        "ip_based": "The limits on the API are based on the IPs, not the API keys.",
        "weights": "Each route has a weight which determines for the number of requests each endpoint counts for. Heavier endpoints and endpoints that do operations on multiple symbols will have a heavier weight.",
        "security_types": "NONE: Endpoint can be accessed freely. [...] MARKET_DATA: Endpoint requires sending a valid API-Key.",
        "numbers": "the page refers to the rateLimits array of /fapi/v1/exchangeInfo for the actual REQUEST_WEIGHT figures; that endpoint was not called (market data)",
    },
}
VENDORS = [
    {"vendor": "Tardis.dev", "urls": ["https://tardis.dev/", "https://docs.tardis.dev/faq/billing-and-subscriptions",
                                      "https://docs.tardis.dev/historical-data-details/binance-futures", "https://docs.tardis.dev/legal/terms-of-service"],
     "covers": "Binance USD-M futures, all instruments; tick-level order book (L2 updates and snapshots), trades, liquidations, funding, open interest; history from 2019 (docs page title 'binance futures')",
     "price_published": "Perpetuals plan: Academic 350 USD/month (quarterly or yearly billing only; university e-mail required), Solo 700 USD/month, Professional 1,000 USD/month, Business 3,000 USD/month",
     "three_years": "history depends on billing: 'Yearly: 4 years', 'Quarterly: 12 months', 'Monthly (Solo, Professional and Business): 4 months' -> 3 years needs a yearly subscription: Solo about 8,400 USD (12 x 700; Academic 4,200 USD if eligible)",
     "one_off": "no: 'Do you offer one-off purchases or custom data exports? No.'",
     "free": "'Data for the first day of each month is free for every exchange and data type'",
     "licence_quote": "Permitted Use: use by Customer Users for the Customer's internal business, research, educational or personal purposes. This includes trading, investment, research and risk management for the Customer's clients.",
     "licence_reading": "ALLOWS trading (personal purposes; trading named)",
     "c3": "FAILS: price (no one-off; 3 years needs about 8,400 USD a year at Solo)"},
    {"vendor": "Crypto Lake", "urls": ["https://crypto-lake.com/", "https://crypto-lake.com/subscribe/", "https://crypto-lake.com/terms-of-service/"],
     "covers": "'depth snapshots with 20 levels of order book data on each side', tick trades, 1-minute candles, open interest, funding; '10 exchanges', '50+ tokens over several years' (coverage page not read; start dates per symbol not settled)",
     "price_published": "For individuals 80 USD/month, shown as 64 USD/month ('20% discount for the next 6 months'), '300 GB monthly download limit', 'Not allowed for companies'; companies 500 USD/month",
     "three_years": "not settled from the pages read (history per symbol and the size of 3 years x 20 coins against the 300 GB monthly limit not read)",
     "one_off": "no one-off offer seen; monthly subscription ('Upgrade, pause or cancel your subscription any time')",
     "licence_quote": "We grant the customers a non-exclusive non-transferable license to use our market data limited by restrictions in those terms. [...] You may not 'scrape' our data or attempt to download major part of it.",
     "licence_reading": "UNCLEAR: trading one's own account is not mentioned; downloading a 'major part' is barred and not defined (terms 'Last updated 14 November 2022')",
     "c3": "FAILS: licence UNCLEAR on trading own account; coverage not settled (one month at 64 USD is under 100 USD)"},
    {"vendor": "CoinAPI (API BRICKS)", "urls": ["https://www.coinapi.io/products/flat-files/pricing", "https://www.coinapi.io/products/market-data-api/pricing", "https://www.coinapi.io/legal"],
     "covers": "flat files: Order Book (L2/L3/L4), Limitbook Snapshot 50, depth bands, quotes, trades, OHLCV, metrics (open interest, funding); per-venue coverage dates not read",
     "price_published": "flat files pay as you go 1 USD/credit; Order Book: first 1 GiB/day/SKU 8.00 USD per GiB, next 9 GiB 4.00 USD, above 10 GiB 2.00 USD (Committed 1024 plan: 5.20 / 2.60 / 1.30 USD); 'A SKU is one bucket per data type and per data source'",
     "three_years": "size of 3 years x 20 coins not published; at the lowest pay-as-you-go order-book rate (2.00 USD per GiB above 10 GiB a day) 100 USD buys at most 50 GiB",
     "one_off": "yes in effect: pay as you go, 'No commitment'",
     "licence_quote": "we grant you a non-exclusive, non-transferable, revocable right to access and use the Services for your internal business purposes only.",
     "licence_reading": "UNCLEAR for a private person trading his own account (Customer Agreement, Effective Date 2025-08-18)",
     "c3": "FAILS: licence UNCLEAR; price for 3 years x 20 coins of order-book data not shown to be under 100 USD (100 USD buys at most about 50 GiB)"},
    {"vendor": "CoinGlass", "urls": ["https://www.coinglass.com/pricing", "https://docs.coinglass.com/reference/plans-and-permissions.md", "https://docs.coinglass.com/reference/liquidation-history", "https://docs.coinglass.com/reference/futures-orderbook-history", "https://docs.coinglass.com/reference/intervals.md", "https://www.coinglass.com/terms"],
     "covers": "API of aggregated series: pair liquidation history (long/short USD per interval), pair order-book depth history within a price range, open interest, funding, ratios; Binance among the futures venues",
     "price_published": "Hobbyist 29 USD/month (348 USD/year), Startup 79 USD/month, Standard 299 USD/month, Professional 699 USD/month, Enterprise on request",
     "three_years": "only at daily interval on the cheaper plans: '1 day: Full history' on every plan, but 4-hour candles 180 days on Hobbyist, 1-hour 720 days at most on Professional; 'Full history means the history actually stored for that asset or pair; starting dates can differ' (start dates for Binance pairs not published)",
     "one_off": "no one-off; monthly plan (one month of Hobbyist = 29 USD)",
     "licence_quote": "Hobbyist and Startup are for personal use only. [...] You may not: Copy, sell, or redistribute data; Use the data for commercial purposes without authorization; Scrape, crawl, or extract data in bulk without permission.",
     "licence_reading": "UNCLEAR: trading one's own account not mentioned; bulk extraction needs permission (site Terms 'Effective Date: April 20, 2022'; the separate 'CoinGlass API Terms of Use' sits in a collapsed page element and was not read)",
     "c3": "FAILS: licence UNCLEAR; coverage at daily resolution only, start dates not published (29 USD once would meet the price condition)"},
    {"vendor": "Amberdata", "urls": ["https://www.amberdata.io/pricing"],
     "covers": "no longer a separate seller: amberdata.io/pricing redirects to the news page 'Kaiko Acquires Amberdata in Landmark Digital Asset Data Consolidation'",
     "price_published": "none (see Kaiko)", "three_years": "-", "one_off": "-", "licence_quote": "-", "licence_reading": "-",
     "c3": "FAILS: no published price (merged into Kaiko)"},
    {"vendor": "Kaiko", "urls": ["https://www.kaiko.com/about-kaiko/pricing-and-contracts", "https://www.kaiko.com/terms"],
     "covers": "Level 1 and Level 2 market data, derivatives data (enterprise)",
     "price_published": "price on request: 'Kaiko creates custom data plans for our enterprise clients [...] Contact us to learn more or request a quote.'",
     "three_years": "-", "one_off": "-",
     "licence_quote": "use solely in connection with Client's internal business purposes, including the creation of derived works to be used internally by Client solely for its general business purposes",
     "licence_reading": "UNCLEAR for a private person's own account; enterprise agreement, one-year initial term",
     "c3": "FAILS: no published price (on request); no request made"},
    {"vendor": "CryptoHFTData", "urls": ["https://www.cryptohftdata.com/pricing", "https://www.cryptohftdata.com/datasets/crypto-liquidation-data", "https://www.cryptohftdata.com/terms"],
     "covers": "order books, trades, liquidations, funding, open interest; 'No history before 2025'; Binance liquidations 'since 2025-06-28'",
     "price_published": "0 USD ('CryptoHFTData has no paid plan'; 'Reviewed November 28, 2026')",
     "three_years": "no: history starts 2025 (liquidations 2025-06-28)",
     "one_off": "free",
     "licence_quote": "The data is licensed for personal use by individuals and internal use by companies only. [...] Companies may use the data internally to research markets, gather industry insights, and develop or test trading strategies for their own use.",
     "licence_reading": "UNCLEAR for an individual's live trading (the company clause names strategies 'for their own use'); terms 'Last updated: 6 October 2026'",
     "c3": "FAILS: coverage (under 3 years)"},
    {"vendor": "Coinalyze", "urls": ["https://api.coinalyze.net/v1/doc/"],
     "covers": "free API (key from an account) with liquidation, open interest and funding history",
     "price_published": "'The API is free'",
     "three_years": "intraday kept only 1500 to 2000 points ('the old data is deleted each day'); 'For daily timeframe/granularity we do not delete the old data' (start dates not read)",
     "one_off": "free, but an account and key are required",
     "licence_quote": "if you use the API/data in public places [...] please be kind and cite the data source",
     "licence_reading": "UNCLEAR: terms not read; trading not addressed on the page",
     "c3": "FAILS: licence UNCLEAR; daily resolution only; coverage not settled"},
    {"vendor": "CryptoDataDownload", "urls": ["https://www.cryptodatadownload.com/"],
     "covers": "no order-book depth or liquidation history named on the page read",
     "price_published": "Plus+ 39.99 USD/month, CDD API 79.99 USD/month, bundle 99.99 USD/month, Quant Desk 149.99 USD/month",
     "three_years": "-", "one_off": "-", "licence_quote": "not read", "licence_reading": "-",
     "c3": "FAILS: depth/liquidation history not offered on the page read"},
    {"vendor": "Laevitas", "urls": ["https://www.laevitas.ch/pricing"],
     "covers": "'historical order book snapshots for spot, perpetual futures, and dated futures'; liquidations; '5+ Years Historical Data'",
     "price_published": "no figure in the page text read (plans and 'pay-per-request with crypto' named; amounts not in the served text)",
     "three_years": "-", "one_off": "pay per request named", "licence_quote": "not read", "licence_reading": "-",
     "c3": "FAILS: no price could be read"},
    {"vendor": "Coin Metrics", "urls": ["https://coinmetrics.io/pricing/"],
     "covers": "liquidations endpoint named in its documentation (search result only)",
     "price_published": "CERTIFICATE: the page failed certificate verification from this machine; nothing of it used",
     "three_years": "-", "one_off": "-", "licence_quote": "-", "licence_reading": "-", "c3": "not assessed (CERTIFICATE)"},
    {"vendor": "QuantConnect", "urls": ["https://www.quantconnect.com/datasets/binance-cryptofuture-price-data"],
     "covers": "a Binance futures price dataset; the page's prices are built by script and were not in the served text",
     "price_published": "not readable with a plain client", "three_years": "-", "one_off": "-", "licence_quote": "-", "licence_reading": "-",
     "c3": "not assessed (page built by script; no depth or liquidation dataset named in the served text)"},
    {"vendor": "Binance itself (account holders)", "urls": ["https://www.binance.com/en/support/faq/binance-futures-order-book-historical-data-e707685b4e0f408fa7c1b9ccd8ea7aa9"],
     "covers": "a FAQ titled 'Binance Futures Order Book Historical Data' exists (search listing); the venue documents an account-only endpoint for it (search listing: GET /sapi/v1/futures/histDataLink, USER_DATA)",
     "price_published": "not read: the page returned a script challenge (HTTP 202) to the plain client and, being an A3 page, was not opened in the browser",
     "three_years": "-", "one_off": "-", "licence_quote": "-", "licence_reading": "-",
     "c3": "not assessed; needs an account and a key (USER_DATA) by the search listing - unverified on the page; no application made"},
]


def daily_table(summary):
    f = summary["folders"]
    kinds = ["trades", "aggTrades", "klines", "markPriceKlines", "indexPriceKlines", "premiumIndexKlines", "bookDepth", "metrics", "bookTicker"]
    rows = []
    for k in kinds:
        per = {}
        for c in COINS:
            v = f.get(f"daily_{k}_{c}", {})
            if v.get("n_zip"):
                per[c] = v
        if not per:
            continue
        m = {c: per[c]["mean_size_last30"] for c in per}
        est30 = None
        if all(c in m for c in COINS):
            est30 = m["BTCUSDT"] + m["ETHUSDT"] + 28 * (m["SOLUSDT"] + m["DOGEUSDT"]) / 2
        rows.append({
            "kind": k, "first": {c: per[c]["first"] for c in per}, "last": {c: per[c]["last"] for c in per},
            "delay_days": {c: per[c].get("delay_days_newest_vs_today") for c in per},
            "newest_size_bytes": {c: per[c]["newest_size"] for c in per},
            "mean_size_last30_bytes": {c: round(m[c]) for c in m},
            "checksums": {c: f"{per[c]['n_checksum']}/{per[c]['n_zip']}" for c in per},
            "missing_days": {c: per[c]["n_gaps"] for c in per},
            "est_30_coins_bytes_per_day_guess": round(est30) if est30 else None,
            "est_30_coins_GB_per_month_guess": round(est30 * 30.44 / 1e9, 2) if est30 else None})
    return rows


def rewrites(summary, since="2026-10"):
    out = {}
    for k, v in sorted(summary["folders"].items()):
        late = {m: r for m, r in v.get("late_files_by_lastmodified_month", {}).items() if m >= since}
        if late:
            out[k] = {"lastmodified_month_to_data_date_runs": late,
                      "lastmodified_dates": {m: v["late_files_lastmodified_dates"][m] for m in late}}
    return out


def main(work: Path):
    summary = json.loads((work / "listing_summary.json").read_text(encoding="ascii"))
    reqs = [json.loads(x) for x in (work / "requests.jsonl").read_text(encoding="ascii").splitlines() if x.strip()]
    per_host = {}
    for r in reqs:
        per_host[r["host"]] = per_host.get(r["host"], 0) + 1
    pages = {}
    for m in sorted((work / "pages").glob("*.meta.json")):
        d = json.loads(m.read_text(encoding="ascii"))
        if "chain" in d and d.get("label"):
            pages[d["label"]] = {"final_url": d.get("final_url"), "status": d.get("status"), "kind": d.get("kind"),
                                 "read_utc": d.get("read_utc"), "chain": [[c.get("url"), c.get("status"), c.get("kind")] for c in d["chain"]]}
    facts = {
        "study": "KP-041 stage A (facts by reading only): permission, what must run, price of a bought history",
        "read_on": "2026-12-07, 08:21-08:40 UTC (plain client; times from this machine's clock, which ran about 10 s ahead of the servers' Date headers) and 08:23-08:31 UTC (browser)",
        "no_market_data": "no data file was fetched or opened; one HEAD request on the archive host; listings only",
        "A1_permission": {
            "archive_terms": ARCHIVE_TERMS, "archive_readme": REPO_README, "terms_of_use": TERMS_OF_USE,
            "list_of_prohibited_countries": PROHIBITED_COUNTRIES, "prohibited_use_policy": PROHIBITED_USE,
            "api_terms_page": API_TERMS, "usdm_general_info": GENERAL_INFO,
            "readings": {
                "a_store_archive_data_personal_research": "ALLOWS (archive terms 3.2, 4.1; CC BY-NC-SA 4.0)",
                "b_store_interface_data_personal_research_and_automated_collection": "UNCLEAR (no clause permits or forbids storing data taken from the interface; Prohibited Use Policy I bars automated access 'except as expressly permitted'; Terms 33.7 names APIs for 'constructing automated trading systems'; posted limits are IP-based with automatic bans; whether archive terms 2.1 'associated endpoints' / 7.1 'API base endpoints' bring interface data under the archive terms is not stated)",
                "c_i_trade_own_account_on_archive_data": "FORBIDS on the plain words of 4.2 ('live proprietary trading execution') with 2.4 (derived models and indicators governed too); 'proprietary' is not defined",
                "c_ii_trade_own_account_on_interface_data": "UNCLEAR (no clause found that forbids it; Terms 33.7 contemplates trading and automated trading systems through the APIs; Terms 27 licence is 'non-commercial personal or internal business use'; the reach of the archive terms to API endpoints is not stated)",
                "d_account_or_key_needed": "archive: no (README curl examples; no key in any request of this stage); interface: endpoints of security type NONE 'can be accessed freely', MARKET_DATA needs a key; the per-endpoint types were not read (A2.2 pages not readable with the plain client); Terms 2.1 eligibility applies to registering and to using the Binance Services",
                "e_places_and_persons_not_served": "List of Prohibited Countries (5 January 2026) as listed; Terms 2.1(f)(i) any jurisdiction where access or use would be illegal under Applicable Law; Restricted Persons (sanctions lists); 25.5 restriction in some countries and no circumvention by VPN; 2.3 extra criteria per jurisdiction",
                "f_long_recording": "archive terms may change at any time (1.4), but a change applies prospectively and does not affect rights to data already downloaded; datasets may be modified or discontinued without notice (5.3); redistribution needs attribution and the same licence (4.5); Terms of Use change at any time with continued use as consent (23.1); the README calls its two-entry update list (2022) exhaustive while the listings show many later rewrites (A2)",
            },
            "not_readable_with_plain_client": [
                "https://www.binance.com/en/terms, /en/about-legal/terms, /en/landing/data, two support FAQ pages: HTTP 202 script challenge (CloudFront 'Error from cloudfront'); terms pages then read in the browser",
                "https://developers.binance.com/... (every page tried): HTTP 202 script challenge; API terms page and USD-M general-info read in the browser; endpoint pages of A2.2 not opened (see README)",
                "https://www.binance.com/en/landing/data in the browser: 'We're sorry, but something went wrong.'",
                "https://github.com/binance/binance-public-data/commits/... (history of the terms file): CERTIFICATE ('unable to get issuer certificate'), not retried by any other route",
            ],
        },
        "A2_archive_listings": {
            "listing_host": "https://s3-ap-northeast-1.amazonaws.com/data.binance.vision (as omr/universe.py)",
            "kinds_um_daily": summary["kinds"]["daily"], "kinds_um_monthly": summary["kinds"]["monthly"],
            "kinds_cm_daily": summary["kinds"]["cm_daily"],
            "liquidationSnapshot_um": "no folder under data/futures/um/ (daily or monthly); present under data/futures/cm/daily/ only",
            "fundingRate": "monthly only (no daily folder)", "metrics_bookDepth": "daily only (no monthly folder)",
            "kline_interval_folders_daily_BTCUSDT": summary["kinds"]["intervals_daily_klines_BTCUSDT"],
            "head_check": "HEAD https://data.binance.vision/data/futures/um/daily/bookDepth/BTCUSDT/BTCUSDT-bookDepth-2026-12-06.zip: 200, Content-Length 561849 (equal to the listing), Last-Modified Mon, 07 Dec 2026 07:37:15 GMT",
            "daily_table": daily_table(summary),
            "folders": summary["folders"],
            "rewrites_since_2026_10": rewrites(summary),
        },
        "A2_reachability": {"https://fapi.binance.com/fapi/v1/ping": pages.get("r_ping"), "https://fapi.binance.com/fapi/v1/time": pages.get("r_time")},
        "A3_vendors": VENDORS,
        "C3_rule": "under 100 USD once, at least three years and twenty of the coins, licence allows trading one's own account",
        "requests_per_host_plain_client": per_host,
        "browser_navigations": {"www.binance.com": 4, "bin.bnbstatic.com (the venue's PDF viewer)": 3, "developers.binance.com": 4,
                                "note": "page loads only; the browser's own sub-requests (scripts, images) are not counted"},
        "pages": pages,
    }
    text = json.dumps(facts, indent=1, sort_keys=False, ensure_ascii=True)
    low = text.lower()
    home = Path.home().name.lower()
    users = "us" + "ers"
    for bad in ("c:" + "\\\\" + users, "c:/" + users, "/c/" + users, "app" + "data", home):
        if bad and bad in low:
            raise SystemExit("refused: a home-folder path or name would appear in facts.json")
    (HERE / "facts.json").write_text(text + "\n", encoding="ascii", newline="\n")
    for r in facts["A2_archive_listings"]["daily_table"]:
        print(r["kind"], r["first"], r["delay_days"], r["mean_size_last30_bytes"], r["est_30_coins_GB_per_month_guess"], r["missing_days"])
    print(per_host)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
