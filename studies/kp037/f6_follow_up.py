"""KP-037 follow-up: add the section "follow_up" to facts.json.

Usage: python -I f6_follow_up.py <folder> <work_dir> <facts_json>

The answers below were written from the old project's code (read as masked
text) and documents (read only through f2_text.py showd/grepd, every run of
digits hidden except calendar days), and from day stamps at the start of
record lines (f6b_day_stamps.py). Before writing, the program refuses if any
text holds a digit outside a calendar day YYYY-MM-DD or a kind label K1..K9,
an absolute path, a home-folder path, or an unmasked market symbol.
Only counts of days or files appear as numbers.
"""
import json
import os
import re
import sys

FOLLOW_UP = {
    "how_answered": (
        "code read as masked text; documents read only through the reader's digit-hiding mode; the paper "
        "book's record files touched only by a program that keeps the day stamp at the start of a record "
        "line and nothing else; nothing of the old project was run; no network"),
    "q1_daily_job": {
        "what_runs_it": (
            "a Windows scheduled task on this machine runs run_pathe.bat once a day; the task's daily trigger "
            "starts on 2026-07-03"),
        "steps": [
            "writes a date and time header line into the job's own log file",
            ("refresh_universe.py: for every market file in data/universe/klines, downloads the missing "
             "daily kline files up to yesterday from the venue's free public archive and appends them (kind K4)"),
            ("pathe_bot.py: computes today's target book from the local daily klines and prints it; if the "
             "marker file PATHE_KILLED exists it stops there; otherwise it marks the paper positions to the "
             "latest closes and, once a week, rebalances the paper book, writing pathe_paper_state.json"),
            ("pathe_kill_check.py: evaluates its frozen kill rules (Rule A and Rule B) on the paper record, appends a look line "
             "to pathe_validation_looks.jsonl on every run, and on a first kill flattens the paper positions "
             "and writes the marker PATHE_KILLED"),
        ],
        "paper_book_rule": (
            "Market-neutral cross-sectional residual momentum on Binance USDT perpetuals from a pre-registered "
            "list (names added to the list later are kept out). At each rebalance it takes the most traded "
            "eligible names by recent dollar volume, ranks them by their past returns net of the market factor "
            "over a lookback that skips the most recent days, goes long the top quintile and short the bottom "
            "quintile with weights inverse to each name's volatility (dollar-neutral), and adds a BTC position "
            "that makes the book beta-neutral to BTC. It marks the book every day and rebalances weekly; "
            "positions are fractions of a paper equity whose starting size the code sets equal to the owner's "
            "real capital, and a fee-and-slippage charge is taken on turnover."),
        "paper_only": (
            "yes: no step imports or calls an order client; pathe_bot.py imports only its own engine "
            "(pathe_statarb.py, which reads local files) and the symbol list of fetch_universe.py; "
            "pathe_kill_check.py imports the same two; neither the exchange client nor the OKX client of the "
            "old project is imported, and no order endpoint appears in any of the four programs; the bot's "
            "own text says live execution is a stub that needs keys and a separate decision"),
        "kill_check": (
            "Rule A: the paper book's return since its clean start, at its age in days, below a low percentile "
            "of a bootstrap distribution of same-length returns of the frozen backtest; Rule B: its drawdown "
            "from the high-water mark at or above the backtest's own largest drawdown. Either rule means KILL: "
            "the paper positions are flattened (a turnover cost is charged on paper), a kill entry is added to "
            "the record and the marker PATHE_KILLED is written, after which the bot refuses to paper-trade; "
            "removing the marker requires a new registered protocol. A fixed endpoint day of 2026-11-08 with "
            "pass, fail and inconclusive rules was also written down."),
        "record": {
            "file": "pathe_paper_state.json",
            "first_day_stamp": "2026-05-31",
            "last_day_stamp": "2026-09-07",
            "days_with_a_stamp": 51,
            "longest_days_between_two_stamps": 18,
            "file_change_day": "2026-09-08",
            "kill_marker": "PATHE_KILLED exists, change day 2026-09-08 (not opened)",
            "kill_check_looks_file": (
                "pathe_validation_looks.jsonl: look day stamps from 2026-09-01 to 2026-09-07; the kill check "
                "still appends a line every day, always with the last record day, and the file last changed "
                "on 2026-12-06"),
            "kill_check_look_days_with_a_stamp": 6,
            "on_this_machine": "yes; the files were not opened beyond the day stamps",
            "state_since_the_kill": (
                "since 2026-09-08 the job still refreshes the daily klines and the bot still prints a target "
                "book, but no paper position is held or marked; the record ends on 2026-09-07"),
        },
        "network": (
            "yes, a single step: refresh_universe.py downloads daily kline files from the venue's free public "
            "archive, without a key; the bot and the kill check make no network request"),
    },
    "q2_research_tests": {
        "count_with_a_data_test": 8,
        "count_planned_without_a_result_in_the_folder": 1,
        "count_research_reviews_without_a_data_test": 2,
        "tests": [
            {"name": "Path-C, slow-horizon BTC trend (time-series momentum)", "kinds": "K6",
             "outcome": "failed (its gate failed; the document calls it dead)"},
            {"name": "intraday impulse, parts A and B", "kinds": "K1 (part A) and K3 (part B), by the code",
             "outcome": "failed (pre-registered fail; unprofitable after fees)"},
            {"name": "offensive-taker liquidation-cascade momentum (the Predator filter as an entry signal)",
             "kinds": "K1", "outcome": "failed (dead on fees and slippage; kept only as a defensive veto)"},
            {"name": "Path-D, maker exhaustion-reversal after cascades", "kinds": "K1 (events derived from it)",
             "outcome": "failed (necessary condition fails; closed; its pre-registration was never locked)"},
            {"name": "Path-E, cross-sectional residual momentum, research backtest", "kinds": "K4 and K5",
             "outcome": "failed its research gate (the document calls the edge real but sub-threshold)"},
            {"name": "Path-E forward paper test with kill rules (the daily job)", "kinds": "K4",
             "outcome": "killed (stopped by its own rule)"},
            {"name": "Path-E small-cap (long-tail) variant", "kinds": "K4 (widened universe)",
             "outcome": "failed (weaker signal, higher costs)"},
            {"name": "cross-exchange lead-lag", "kinds": "K1",
             "outcome": "not supported"},
            {"name": "US-equities residual momentum, long-only (a planned capped test)",
             "kinds": "none of K1 to K6 (stock data not in the folder)",
             "outcome": "no result in the folder; specified and locked, not yet run as of the last plan"},
        ],
        "research_reviews_without_a_data_test": "market-making and order-flow prediction: not viable for a small account",
        "stop_reasons": [
            ("Every crypto line was closed because fees and slippage at retail size exceeded the edge; the "
             "lead-lag document states that the constraint is not milliseconds but basis points and advises "
             "against renting the server."),
            ("No document says in so many words that the recorder was switched off; the copies back end on "
             "2026-04-30, when the documents record that the Binance futures feed was found blocked from the "
             "cloud provider's address ranges, after which the work pivoted to OKX in demo mode and then to "
             "tests on downloaded data."),
        ],
    },
    "q3_intended_next": (
        "The last plan and request (2026-09-03 and a revision later that month) leave crypto, expecting the "
        "paper test to end inconclusive or failed, and turn to a single capped, pre-registered US-equities test on "
        "a bought data subscription with a dated written report of pass, fail or inconclusive; only a pass "
        "would lead to about half a year of paper observation, with the owner's capital kept intact in an "
        "index fund meanwhile."),
}


def check_text(o, path, problems):
    if isinstance(o, dict):
        for k, v in o.items():
            check_text(v, path + "/" + k, problems)
    elif isinstance(o, list):
        for x in o:
            check_text(x, path, problems)
    elif isinstance(o, str):
        s = re.sub(r"(?<!\d)\d{4}-\d{2}-\d{2}(?!\d)", "", o)
        s = re.sub(r"\bK[1-9]\b", "", s)
        if re.search(r"\d", s):
            problems.append("digit outside a day or kind label at " + path)


def main():
    folder = os.path.abspath(sys.argv[1])
    work = sys.argv[2]
    facts_path = sys.argv[3]
    facts = json.load(open(facts_path, encoding="ascii"))
    mmap = json.load(open(os.path.join(work, "market_map_unmasked.json"), encoding="utf-8"))
    problems = []
    check_text(FOLLOW_UP, "follow_up", problems)
    text_fu = json.dumps(FOLLOW_UP, ensure_ascii=True)
    for bad in (folder, os.path.dirname(folder), folder.replace("\\", "/")):
        if bad.lower() in text_fu.lower():
            problems.append("absolute path present")
    if re.search(r"[Uu]sers[\\/]", text_fu):
        problems.append("home-like path present")
    # Ordinary words that equal a market's base name are removed before the check:
    # the file extension in "run_pathe.bat" and the phrase "order-flow".
    text_chk = text_fu.replace("run_pathe.bat", "").replace("order-flow", "")
    for sym, masked in mmap.items():
        if masked == sym:
            continue
        base = re.sub(r"^1000", "", re.sub(r"USDT$", "", sym))
        for token in {sym, base}:
            if len(token) >= 3 and re.search(r"(?<![A-Za-z0-9])" + re.escape(token) + r"(?![A-Za-z0-9])",
                                             text_chk, re.I):
                problems.append("market name present: " + masked)
    if problems:
        print("REFUSED: " + "; ".join(sorted(set(problems))))
        return 3
    facts["follow_up"] = FOLLOW_UP
    text = json.dumps(facts, indent=1, sort_keys=False, ensure_ascii=True) + "\n"
    with open(facts_path, "w", encoding="ascii", newline="\n") as f:
        f.write(text)
    print("follow_up written into %s (%d bytes)" % (os.path.basename(facts_path), len(text)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
