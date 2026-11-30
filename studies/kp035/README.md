# studies/kp035: KP-035 (two more venues, and the open points of the undecided one), stage 0, facts only

A stage of facts ordered by KP-035 (KERNEL_PROPOSALS.md, 2026-11-30) under KP-034's rules, for two venues KP-034
did not examine (HTX; Gate) and the open points of the venue it left undecided (Kraken). It evaluates no trading
rule. No price or size value was printed, kept or looked at; no file dated after 2022-06-30 was asked or opened;
no part of Kraken's archive was read. What was established is in `facts_dev_only.json`; the coordinator's rulings
are in KERNEL_PROPOSALS.md.

## The route, as amended during the stage

- Pass 1: the machine's connection as the owner had set it (his tunnel switched off). Hosts that presented the
  block page waited for his tunnel.
- Passes 2 and 3: DOCUMENTS ONLY, through his own tunnel coming out in a third country (TW, then AU). Each venue's
  own list of places was read first; a refusal or notice seen from a third country closes nothing.
- Pass 4: THE LOOK FROM HIS OWN COUNTRY before anything was asked of any archive (one handshake per host, each
  venue's front page and terms page), then the archive facts, through his tunnel that keeps his own country.
- Before every batch the route was read and logged: the tunnel client's status, and the country given by two
  neutral services, logged as "own" or as a third country's code. Nobody but the owner switched a tunnel.

## Scripts, in the order they were first run

All Python scripts are standard library, run with `-I` from the project's venv. The copies that ran lived under the
git-ignored `_build/kp035_stage0/scripts/`; the copies here differ only in the lines that decide where files are
read and written (the base folder in `s0_client.py`, `t2_tls_summary.py` and `t1_tls_diag.ps1`), so that all reads
and writes go to `_build/kp035_stage0/`. `s0_client.py` is shown in its final state; its host list, route check
and order gates were changed between passes as the rulings came (documents only in passes 2 and 3; HEAD on archive
files and the look gate in pass 4).

1. `t1_tls_diag.ps1`: the route, then one TLS handshake per host judged by the operating system; nothing sent after.
2. `s0_client.py`: the one HTTP client (User-Agent `data-research-script/1.0`; no key, account, cookie, Origin,
   Referer or contact; allowed hosts only; 40 requests per venue in all; 5 s per host; no redirect followed;
   verification never disabled; route check before each batch; no file dated after 2022-06-30, not even by HEAD).
3. `d1_docs.py`, `d2_text.py`, `d3_links.py`: documents, their text and their links.
4. `t2_tls_summary.py`, `s1_log_summary.py`: handshake summary (no address) and request-log summary.
5. `r1_route.py`: the route check alone.
6. `d5_next_links.py`, `d6_chunk_name.py`, `d7_context.py`: links and script chunks of pages built by script.
7. `d8_compare.py`, `d9_geo_keys.py`, `d10_masked_context.py`, `d11_kraken_ssr.py`, `d13_mask_visitor_country.py`:
   the look from his own country (compare with earlier copies; restriction keys; visitor-country fields masked).
8. `d12_find.py`: excerpts of saved scripts.
9. `k1_kraken_trades.py` (three interface requests inside DEV) and `k2_kraken_parts.py` (HEAD on archive parts).
10. `h1_htx_heads.py` (HEAD on daily trade files inside DEV) and `h2_htx_stream.py` (one daily file as a stream;
    counts, stamps and the set of direction words kept; the body discarded).

## Fact files kept here (counts only; no name, size or date after 2022-06-30, no address)

- `facts_dev_only.json`: per venue what was established.
- `requests_summary.json`: requests per venue against the cap, statuses, retries, smallest gap per host.

## Kept out of the repository

Under `_build/kp035_stage0/`: the request log and the route log, the refused and added hosts, the saved documents
and listing page, the working fact files, the raw handshake records (they hold resolved addresses), and the
coordinator's browser reading under `docs/browser/`. Two saved pages of one venue carried its own detection of the
visitor's country; those fields were masked. The place of residence is named in none of the files here.

## Generation 8, round 1: the premise study of the aggregate of trades (KP-034, KP-035; generations/gen008/PLAN.md)

Written in stage 1 and stage 1b (plan and code; nothing fetched, no registered program evaluated). The stage-0 files
above are unchanged. Every file below is new; all Python is run with `-I` from the project's venv.

- `g8_client.py`: the one HTTP client of stage 2, copied and adapted from `s0_client.py` (not modified, not imported):
  the generic name, allowed requests only (checked from the URL), caps htx 2,200, kraken_archive 80, kraken_api 30,
  route 600, at least 5 s between requests to a host, the route check (the tunnel client's status "Connected" and the
  owner's own country from two neutral services, compared in memory with `_build/kp035/own_country.txt`, logged only
  as "own" or "not own").
- `g8_parse.py`: the parsers and hourly reducers (HTX daily zips; Kraken's ZIP64 archive read from its tail and each
  pair streamed from its local header, stopping at the first row at or after 2022-07-01), the revision digests, R3.
- `g8_store.py`: the hourly sums and manifests under `_build/kp035/`, and the store the study reads.
- `g8_fetch.py`: the fetch (plan print without `--go`; `--go`; `--recheck-htx`). Checksum files are read only for the
  24 files of HTX's revision sample (ruling G7).
- `g8_fields.py`: the aligned fields: the two slot columns (the venues' taker size and taker-buy size, each venue in
  units of its own trailing mean hourly size, summed over the venues that cover the hour; venue hour t - 1 at row t).
- `g8_eval.py`: the kernel's stage 1, engine and statistics called as the core sandbox does; the screen; the study's
  truncation test; the tripwire from masks.
- `g8_run.py`: the runner (the door, the harness, the coverage and tripwire, one evaluation per call in a fixed order,
  the summary).
- `g8_synthetic_tests.py`: the synthetic tests (made-up data only; the network stubbed).
- `g8_harness_stage1.json`: the harness on the kernel's DEV frames with made-up slots (stage 1).
- `programs/kp035_h1_flow_follow.omr` (H1; its control is the same file on the kernel's frames unmodified) and
  `programs/kp035_h1_flow_follow_stale.omr` (the stale copy).

Stage 2, in this order (`.venv\Scripts\python.exe -I studies\kp035\...`), after the plan and the code are on the remote
and the expected-code file is written by hand under `_build/kp035/`:
1. `g8_fetch.py --go` (HTX's first file by HEAD; Kraken's directory, its two pairs, its count at the door and its
   revision check against the public interface; then HTX's daily files)
2. `g8_run.py --door` (R3 for both venues; R6)
3. `g8_run.py --harness`
4. `g8_run.py --coverage` (the tripwire; per coin and per year the decisions resting on one venue)
5. `g8_run.py H1`, then only as the order allows `H1-control`, `H1-stale`, `H1 --label corner08`, `H1 --label corner12`
6. `g8_fetch.py --recheck-htx` (at least 2 hours after the sampled files' first read)
7. `g8_run.py --summary`; then the expected-code file is deleted.

Committed after stage 2: the code, the plan, `g8_door.json`, `g8_coverage.json`, `g8_harness.json`,
`g8_run_log.jsonl`, `g8_revision_kraken.json`, `g8_revision_htx.json` (counts and readings; no value of a venue).
Kept out of the repository, under `_build/kp035/` (git-ignored): the request and route logs, the hourly sums, the
manifests, the archive's directory record, the revision sample's digests and re-read manifest, and the expected-code
file (deleted at the end). No raw venue file is kept anywhere.
