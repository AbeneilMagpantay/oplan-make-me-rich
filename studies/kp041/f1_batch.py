"""KP-041 stage A: run f0_fetch.py over one named list of pages, in order, one at a time.

    python -I f1_batch.py <work> <list name>

The lists are fixed in this file (label, url[, "head"]). f0_fetch.py does the request, the pause per host, the
allowlist and the log; this file only loads it from its own folder and calls it for each entry.
"""
import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
RAW = "https://raw.githubusercontent.com/binance/binance-public-data/master/"
DEV = "https://developers.binance.com/docs/derivatives/usds-margined-futures/"

LISTS = {
    # A1: terms (read BEFORE any request to the archive's hosts, LESSONS 111)
    "terms": [
        ("t_repo_terms", RAW + "TERMS_AND_CONDITIONS.md"),
        ("t_repo_readme", RAW + "README.md"),
        ("t_repo_license", RAW + "LICENSE"),
        ("t_repo_terms_history", "https://github.com/binance/binance-public-data/commits/master/TERMS_AND_CONDITIONS.md.atom"),
        ("t_repo_history", "https://github.com/binance/binance-public-data/commits/master.atom"),
        ("t_api_terms", "https://developers.binance.com/docs/binance-spot-api-docs/PROD-TERMS-OF-USE"),
        ("t_binance_terms", "https://www.binance.com/en/terms"),
        ("t_landing_data", "https://www.binance.com/en/landing/data"),
        ("t_faq_ob_hist", "https://www.binance.com/en/support/faq/binance-futures-order-book-historical-data-e707685b4e0f408fa7c1b9ccd8ea7aa9"),
        ("t_faq_download_hist", "https://www.binance.com/en/support/faq/how-to-download-historical-market-data-on-binance-5810ae42176b4770b880ce1f14932262"),
    ],
    # A2.2: the public interface, from its documentation only
    "docs": [
        ("d_general", DEV + "general-info"),
        ("d_common_def", DEV + "common-definition"),
        ("d_oi", DEV + "market-data/rest-api/Open-Interest"),
        ("d_oi_stats", DEV + "market-data/rest-api/Open-Interest-Statistics"),
        ("d_top_acct", DEV + "market-data/rest-api/Top-Long-Short-Account-Ratio"),
        ("d_top_pos", DEV + "market-data/rest-api/Top-Trader-Long-Short-Ratio"),
        ("d_global_ls", DEV + "market-data/rest-api/Long-Short-Ratio"),
        ("d_taker", DEV + "market-data/rest-api/Taker-BuySell-Volume"),
        ("d_basis", DEV + "market-data/rest-api/Basis"),
        ("d_funding_hist", DEV + "market-data/rest-api/Get-Funding-Rate-History"),
        ("d_klines", DEV + "market-data/rest-api/Kline-Candlestick-Data"),
        ("d_aggtrades", DEV + "market-data/rest-api/Compressed-Aggregate-Trades-List"),
        ("d_trades", DEV + "market-data/rest-api/Recent-Trades-List"),
        ("d_old_trades", DEV + "market-data/rest-api/Old-Trades-Lookup"),
        ("d_depth", DEV + "market-data/rest-api/Order-Book"),
        ("d_force_orders", DEV + "trade/rest-api/Users-Force-Orders"),
        ("d_ws_general", DEV + "websocket-market-streams"),
        ("d_ws_liq", DEV + "websocket-market-streams/Liquidation-Order-Streams"),
        ("d_ws_liq_all", DEV + "websocket-market-streams/All-Market-Liquidation-Order-Streams"),
        ("d_ws_partial_depth", DEV + "websocket-market-streams/Partial-Book-Depth-Streams"),
        ("d_ws_diff_depth", DEV + "websocket-market-streams/Diff-Book-Depth-Streams"),
        ("d_ws_local_book", DEV + "websocket-market-streams/How-to-manage-a-local-order-book-correctly"),
        ("d_ws_agg", DEV + "websocket-market-streams/Aggregate-Trade-Streams"),
        ("d_change_log", DEV + "change-log"),
        ("d_futures_data_hist", "https://developers.binance.com/docs/derivatives/futures-data/market-data"),
    ],
    # A3: vendors' public price, product and licence pages (no account, no form, no request for a quote)
    "vendors": [
        ("v_tardis_home", "https://tardis.dev/"),
        ("v_tardis_pricing", "https://tardis.dev/pricing"),
        ("v_tardis_binfut", "https://docs.tardis.dev/historical-data-details/binance-futures"),
        ("v_tardis_faq_billing", "https://docs.tardis.dev/faq/billing-and-subscriptions"),
        ("v_tardis_terms", "https://tardis.dev/terms"),
        ("v_lake_home", "https://crypto-lake.com/"),
        ("v_lake_pricing", "https://crypto-lake.com/pricing/"),
        ("v_lake_terms", "https://crypto-lake.com/terms/"),
        ("v_coinapi_pricing_api", "https://www.coinapi.io/products/market-data-api/pricing"),
        ("v_coinapi_pricing_flat", "https://www.coinapi.io/products/flat-files/pricing"),
        ("v_coinapi_terms", "https://www.coinapi.io/legal/terms-of-service"),
        ("v_coinglass_pricing", "https://www.coinglass.com/pricing"),
        ("v_coinglass_terms", "https://www.coinglass.com/terms"),
        ("v_amberdata_pricing", "https://www.amberdata.io/pricing"),
        ("v_amberdata_terms", "https://www.amberdata.io/terms-of-service"),
        ("v_kaiko_home", "https://www.kaiko.com/"),
        ("v_kaiko_pricing", "https://www.kaiko.com/pricing"),
        ("v_hft_pricing", "https://www.cryptohftdata.com/pricing"),
        ("v_hft_liq", "https://www.cryptohftdata.com/datasets/crypto-liquidation-data"),
        ("v_hft_terms", "https://www.cryptohftdata.com/terms"),
        ("v_cdd_home", "https://www.cryptodatadownload.com/"),
        ("v_coinalyze_api", "https://api.coinalyze.net/v1/doc/"),
        ("v_velo_home", "https://velo.xyz/"),
        ("v_laevitas_pricing", "https://www.laevitas.ch/pricing"),
        ("v_coinmetrics_pricing", "https://coinmetrics.io/pricing/"),
        ("v_qc_binfut", "https://www.quantconnect.com/datasets/binance-cryptofuture-price-data"),
    ],
    "vendors2": [
        ("v_tardis_tos", "https://docs.tardis.dev/legal/terms-of-service"),
        ("v_lake_subscribe", "https://crypto-lake.com/subscribe/"),
        ("v_lake_tos", "https://crypto-lake.com/terms-of-service/"),
        ("v_coinapi_legal", "https://www.coinapi.io/legal"),
        ("v_kaiko_pricing_contracts", "https://www.kaiko.com/about-kaiko/pricing-and-contracts"),
        ("v_kaiko_terms", "https://www.kaiko.com/terms"),
        ("v_cg_docs_liq_hist", "https://docs.coinglass.com/reference/liquidation-history"),
        ("v_cg_docs_ob_hist", "https://docs.coinglass.com/reference/futures-orderbook-history"),
    ],
    "ping": [
        ("r_ping", "https://fapi.binance.com/fapi/v1/ping"),
        ("r_time", "https://fapi.binance.com/fapi/v1/time"),
    ],
}


def main(argv):
    work, name = argv[0], argv[1]
    spec = importlib.util.spec_from_file_location("f0_fetch", str(HERE / "f0_fetch.py"))
    f0 = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(f0)
    only = set(argv[2:])
    for entry in LISTS[name]:
        label, url = entry[0], entry[1]
        if only and label not in only:
            continue
        args = [work, label, url] + (["--head"] if len(entry) > 2 and entry[2] == "head" else [])
        rc = f0.main(args)
        if rc not in (0, 3):
            print(f"  exit {rc} for {label}")


if __name__ == "__main__":
    main(sys.argv[1:])
