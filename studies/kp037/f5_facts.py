"""KP-037 stage F5: assemble facts.json (counts only, masked) from the working files.

Usage: python -I f5_facts.py <folder> <work_dir> <out_facts_json>

Reads only this stage's own working files in <work_dir> (counts.json,
snapshot_before.json, snapshot_after.json, repo_parent.json and, for a
masking check only, market_map_unmasked.json). <folder> is used only to make
sure that no absolute path of the folder or its parent appears in the output.
The output is plain ASCII with LF line ends. Markets other than BTC and ETH
appear only as MKTnnn.
"""
import json
import os
import re
import sys

PERIOD_NOTE = ("p1 = on or before 2022-06-30; p2 = 2022-07-01 to 2025-06-30; "
               "p3 = 2025-07-01 to 2026-11-18; p4 = after 2026-11-18")

KEEP = ("files", "bytes", "rows", "first_day", "last_day", "days_present", "longest_gap_hours",
        "longest_gap_starts_day", "usual_spacing_seconds", "days_per_period",
        "days_missing_between_first_and_last", "longest_run_of_missing_days",
        "longest_missing_run_starts", "repeated_rows_same_time", "rows_with_zero_or_unusable_time",
        "unreadable_files", "unreadable_rows", "fields", "n_fields_union", "schema_variants_detail",
        "headers", "header", "n_cols", "markets", "markets_with_ge_180_days",
        "markets_with_last_day_ge_2026-12-01", "time_field", "archive_bytes", "readable_to_end",
        "non_parquet_files", "non_parquet_members", "per_market", "types_first_row")


def pick(d):
    out = {k: d[k] for k in KEEP if k in d}
    if "by_recorder_file_names" in d:
        b = dict(d["by_recorder_file_names"])
        b.pop("days_list", None)
        out["by_recorder_file_names"] = b
    return out


def main():
    folder = os.path.abspath(sys.argv[1])
    work = sys.argv[2]
    out_path = sys.argv[3]
    counts = json.load(open(os.path.join(work, "counts.json"), encoding="utf-8"))
    before = json.load(open(os.path.join(work, "snapshot_before.json"), encoding="utf-8"))
    after = json.load(open(os.path.join(work, "snapshot_after.json"), encoding="utf-8"))
    repo = json.load(open(os.path.join(work, "repo_parent.json"), encoding="utf-8"))
    mmap = json.load(open(os.path.join(work, "market_map_unmasked.json"), encoding="utf-8"))
    K = counts["kinds"]

    keys_cmp = ("files", "folders", "total_bytes", "newest_mtime_utc", "oldest_mtime_utc",
                "sha256_sorted_path_size_mtime")
    snap = {"before": before, "after": after,
            "equal": all(before[k] == after[k] for k in keys_cmp)}

    project = {
        "name_in_its_own_documents": "VEBB-AI",
        "purpose": ("a real-time trading bot for the BTC perpetual future (15-minute candles plus a "
                    "tick-level path), later turned into a passive market-data recorder (the "
                    "'observatory') and then into a series of pre-registered research tests"),
        "languages": ["Python (orchestrator, recorder, research)", "Rust (websocket ingestor into shared memory)",
                      "C++ (event engine)"],
        "recorder": {
            "chain": ("Rust ingestor (vebb-ingest/src/main.rs) keeps one in-memory state fed by four "
                      "websocket feeds; observatory.py samples that state from shared memory and writes "
                      "one parquet file (zstd) every 15 minutes to ~/observatory/YYYY-MM-DD/HH-MM.parquet "
                      "on the server, plus ~/observatory/events.jsonl"),
            "venues_and_streams": {
                "Binance USDT-margined futures, BTCUSDT": ["aggTrade", "depth20@100ms (20 levels)"],
                "Bybit linear, BTCUSDT": ["publicTrade", "orderbook.50"],
                "Coinbase spot, BTC-USD": ["ticker", "matches (trades)", "level2"],
                "OKX swap, BTC-USDT-SWAP": ["trades", "books5 (5 levels)"],
            },
            "what_is_stored": ("not the raw trades or books: a snapshot of 34 fields per row (last price per "
                               "venue, per-venue signed volume and volume, global aggregates and derived "
                               "order-flow features); no liquidations, open interest, funding or candles"),
            "markets": "1 (BTC, seen on four venues)",
            "spacing_designed": "10 snapshots per second",
            "spacing_measured_median_seconds": K["A1_observatory_extracted"].get("usual_spacing_seconds"),
            "storage_form": "parquet (zstd), one file per 15 minutes, one folder per UTC day",
        },
        "other_code_that_fetched_data": [
            "fetch_binance_archive.py: Binance free public archive (daily aggTrades, bookTicker, bookDepth of BTCUSDT) -> 30-second bars",
            "fetch_universe.py: Binance free public archive (monthly daily-klines and fundingRate) for a list of USDT perpetuals",
            "refresh_universe.py: tops up those daily klines from the same archive; run every day by a scheduled task on THIS machine",
            "fetch_klines.py: Binance free public archive, BTCUSDT 1d and 4h klines (monthly files)",
        ],
        "could_place_orders": ("yes by its code: exchange_client.py sends POST /fapi/v1/order (Binance futures) "
                               "and has cancel_all_orders/close_position; okx_client.py sends POST "
                               "/api/v5/trade/order with an optional demo header. Nothing was run."),
    }

    kinds = []

    def add(kid, venue, stream, markets, origin, d):
        e = {"kind": kid, "venue": venue, "stream": stream, "markets": markets, "origin": origin}
        e.update(pick(d))
        kinds.append(e)

    add("K1a observatory snapshots, extracted, not quarantined (data/observatory)",
        "Binance futures + Bybit linear + Coinbase spot + OKX swap (combined)",
        "34-field snapshots built from trades and order books", "1 (BTC)",
        "recorded live on the cloud server; copied back as archives and extracted here",
        K["A1_observatory_extracted"])
    add("K1b observatory snapshots, quarantined by the old project (data/observatory_BROKEN_apr04_to_apr22)",
        "same", "same", "1 (BTC)",
        "recorded live on the server; the old project's own documents call these 19 days corrupted",
        K["A2_observatory_quarantined_BROKEN"])
    for name, d in sorted(K["A3_observatory_archives"].items()):
        add("K1c observatory archive " + name, "same", "same", "1 (BTC)",
            "archive copied back from the server (read here as a stream, nothing extracted)", d)
    union = dict(K["A_union_by_recorder_day_folders"])
    kinds.append({"kind": "K1 union over K1a, K1b and K1c by the recorder's day folders",
                  "venue": "same", "stream": "same", "markets": "1 (BTC)", **union})
    for name, d in sorted(K["B_spd_events_jsonl"].items()):
        add("K2 recorder event list " + name, "Binance price inside the snapshots",
            "events of a 0.3 percent move in 10 s (derived)", "1 (BTC)", "written by the recorder", d)
    add("K3 30-second bars (data/binance_bars)", "Binance USDT-margined futures",
        "bars built from the free archive's aggTrades, bookTicker and bookDepth", "1 (BTCUSDT)",
        "downloaded from the exchange's free public archive, not recorded live", K["C_binance_archive_30s_bars_BTCUSDT"])
    add("K4 daily klines, universe (data/universe/klines)", "Binance USDT-margined perpetuals",
        "klines, 1 day", "109 (BTCUSDT, ETHUSDT and 107 others as MKTnnn)",
        "free public archive; refreshed daily on this machine by a scheduled task", K["D_universe_klines"])
    add("K5 funding, universe (data/universe/funding)", "Binance USDT-margined perpetuals",
        "funding rate", "109 (BTCUSDT, ETHUSDT and 107 others as MKTnnn)",
        "free public archive (monthly files); not refreshed", K["D_universe_funding"])
    add("K6a klines 1d (data/klines/1d)", "Binance USDT-margined perpetual", "klines, 1 day", "1 (BTCUSDT)",
        "free public archive (monthly files)", K["E_klines_BTCUSDT_1d"])
    add("K6b klines 4h (data/klines/4h)", "Binance USDT-margined perpetual", "klines, 4 hours", "1 (BTCUSDT)",
        "free public archive (monthly files)", K["E_klines_BTCUSDT_4h"])
    for name, d in sorted(K["F_bot_csv"].items()):
        add("K7 bot csv " + name, "Binance futures (by the code that wrote it)",
            "candles with derived columns", "1 (BTC)", "written by the live bot on a local run", d)
    for name, d in sorted(K["G_binance_bookdepth_probe"].items()):
        add("K8 bookDepth probe " + name, "Binance USDT-margined futures", "bookDepth (depth by percentage band)",
            "1 (BTCUSDT)", "one day from the free public archive; several rows per time by design", d)
    for name, d in sorted(K["H_derived"].items()):
        add("K9 derived " + name, "derived from K1 or K3 by the old project", "derived", "1 (BTC)",
            "built on this machine from K1 or K3", d)

    closing = {
        "C1_market_data_on_this_machine": "yes: kinds K1 to K8 above hold market data",
        "C2_kinds_with_at_least_180_days_present": {
            "K4 daily klines (union)": K["D_universe_klines"]["days_present"],
            "K4 markets with >= 180 days": K["D_universe_klines"]["markets_with_ge_180_days"],
            "K5 funding (union)": K["D_universe_funding"]["days_present"],
            "K5 markets with >= 180 days": K["D_universe_funding"]["markets_with_ge_180_days"],
            "K6a klines 1d": K["E_klines_BTCUSDT_1d"]["days_present"],
            "K6b klines 4h": K["E_klines_BTCUSDT_4h"]["days_present"],
        },
        "C2_kinds_below_180_days": {
            "K1 observatory, any source, by day folders": union["days_present_any_source"],
            "K1 observatory, not quarantined, by day folders": union["days_in_A1_not_quarantined"],
            "K1a observatory, with a usable time field": K["A1_observatory_extracted"]["days_present"],
            "K2 recorder events": list(K["B_spd_events_jsonl"].values())[0]["days_present"],
            "K3 30-second bars": K["C_binance_archive_30s_bars_BTCUSDT"]["days_present"],
            "K7 bot csv (largest)": max(v["days_present"] for v in K["F_bot_csv"].values()),
            "K8 bookDepth probe": 1,
        },
        "C3_venue_and_kind_of_each": {
            "K1": "multi-venue BTC snapshots (Binance futures, Bybit, Coinbase, OKX): not hourly klines, funding, mark or index",
            "K2": "events derived from K1",
            "K3": "Binance USDT perpetual, 30-second bars from trades, best quotes and depth: not hourly klines, funding, mark or index",
            "K4": "Binance USDT perpetuals, klines at 1-day spacing",
            "K5": "Binance USDT perpetuals, funding",
            "K6": "Binance USDT perpetual (BTCUSDT), klines at 1-day and 4-hour spacing",
            "K7": "Binance futures BTC candles with derived columns, one day",
            "K8": "Binance USDT perpetual, bookDepth, one day",
        },
    }

    secret_like = {
        "at_the_folder_root": [{"masked_name": ".***", "bytes": 732},
                               {"masked_name": ".*******", "bytes": 700},
                               {"masked_name": ".***********", "bytes": 952}],
        "inside_rust_build_output_vebb-ingest_target": 6,
        "inside_the_virtual_environment_vebb_core_venv": 29,
        "inside_vebb_core.zip_member_kind_pem": 2,
        "opened": 0,
    }

    repository = {
        "is_git_repository": repo["is_git_repository"],
        "remotes": repo["remotes"],
        "last_commit_day": "2026-05-03",
        "local_branch_ref_files": repo["local_branch_ref_files"],
    }
    parent = {"entries": repo["parent_entries"],
              "sibling_Data_5m_exists": repo["code_refers_to_sibling_Data_5m_exists"],
              "sibling_Data_15m_exists": repo["code_refers_to_sibling_Data_15m_exists"],
              "note": "listed from file metadata only; nothing in the parent was opened"}

    where = {
        "on_this_machine": "K1 to K9 as counted here",
        "stayed_on_the_server_by_code_and_documents": [
            "~/observatory/ai_trades_v2.jsonl, ai_stats_v2.json, ai_vetos_v2.jsonl (trade log of ai_trader.py)",
            "~/observatory/paper_trades.jsonl, paper_stats.json (mvs_strategy.py paper trader)",
            "~/predator_observer.jsonl (predator_observer.py, a prediction log on live data)",
            "~/observatory/analysis_results_v2.json on the server (a copy sits in data/observatory)",
            "any observatory data written after the last archive (2026-04-30 is the last day here)",
            "the server's console output and logs",
        ],
        "copied_back": {
            "archives": {k: {"archive_bytes": v["archive_bytes"],
                             "day_folders_inside": v["by_recorder_file_names"]["day_folders"],
                             "first_day": v["by_recorder_file_names"]["first_day"],
                             "last_day": v["by_recorder_file_names"]["last_day"]}
                         for k, v in K["A3_observatory_archives"].items()},
            "archive_file_change_days": {"data/observatory_prefix.tar.gz": "2026-04-06",
                                         "data/observatory_postfix.tar.gz": "2026-04-06",
                                         "data/observatory_apr22.tar.gz": "2026-04-22",
                                         "Export VPS/observatory_apr22.tar.gz": "2026-04-22 (same size as the copy in data/)",
                                         "data/observatory_apr22_apr30_BYBIT_CLEAN.tar.gz": "2026-05-03"},
            "days_only_in_archives": union["days_only_in_archives"],
        },
        "server": ("a small virtual machine of a large cloud provider (free trial per the README); the old "
                   "project's documents say the Binance futures websocket stopped serving data to that "
                   "provider's address ranges (found 2026-04-30); the last copy back holds data to 2026-04-30"),
        "server_still_running": "unknown: nothing in the folder says it was stopped or deleted",
        "local_scheduled_job": ("a Windows scheduled task on THIS machine runs the folder's run_pathe.bat daily "
                                "(refresh of K4 daily klines, a paper book, a kill check); it last ran on "
                                "2026-12-06 before this stage began and is next due the following day; it was "
                                "not run, changed or stopped by this stage"),
    }

    facts = {
        "study": "KP-037 stage of facts by counts only: the owner's old project folder",
        "period_note": PERIOD_NOTE,
        "markets_note": "markets other than BTC and ETH appear as MKTnnn only",
        "snapshots": snap,
        "project": project,
        "kinds": kinds,
        "closing_counts": closing,
        "where_data_lives": where,
        "repository": repository,
        "parent_folder": parent,
        "secret_like_files": secret_like,
        "notes_from_counting": counts.get("notes", {}),
        "venues_seen": ["Binance (USDT-margined futures, free public archive)", "Bybit (linear)",
                        "Coinbase (spot)", "OKX (swap)"],
    }
    text = json.dumps(facts, indent=1, sort_keys=False, ensure_ascii=True) + "\n"

    # Checks before writing: no absolute path, no home folder, no unmasked market symbol.
    problems = []
    for bad in (folder, os.path.dirname(folder), folder.replace("\\", "/")):
        if bad and bad.lower() in text.lower():
            problems.append("absolute path present")
    if re.search(r"[Uu]sers[\\/]", text):
        problems.append("home-like path present")
    for sym, masked in mmap.items():
        if masked == sym:
            continue
        if re.search(r"(?<![A-Za-z0-9])" + re.escape(sym) + r"(?![A-Za-z0-9])", text, re.I):
            problems.append("unmasked market symbol present: " + masked)
    # Field names: a market's base name (3+ letters) as a whole token is refused too.
    bases = {}
    for sym, masked in mmap.items():
        if masked != sym:
            b = re.sub(r"USDT$", "", sym)
            b = re.sub(r"^1000", "", b).lower()
            if len(b) >= 3:
                bases[b] = masked
    # "lead_lag_theta" names a lead-lag statistic (the Greek letter), not a market: allowed.
    allowed_fields = {"lead_lag_theta"}
    for e in kinds:
        for fld in e.get("fields") or []:
            if str(fld).split(":")[0] in allowed_fields:
                continue
            for tok in re.split(r"[_:\s\-.]+", str(fld).lower()):
                if tok in bases:
                    problems.append("market base name inside a field name: " + bases[tok])
    if problems:
        print("REFUSED: " + "; ".join(sorted(set(problems))))
        return 3
    with open(out_path, "w", encoding="ascii", newline="\n") as f:
        f.write(text)
    print("written %s (%d bytes)" % (os.path.basename(out_path), len(text)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
