# studies/kp032: KP-032 stage 0 (the trade aggregator aggr, aggr.trade), facts only

A stage of facts outside any generation, ordered by KP-032 (KERNEL_PROPOSALS.md, 2026-11-29) on the human's words
"aggr trading". It checks the open-source aggregator aggr (repositories Tucsky/aggr and Tucsky/aggr-server) and its
hosted history service against CONSTITUTION 3.2 and KP-032's rules R1 to R4. It evaluates no trading rule. No price,
volume or liquidation value was requested, printed or written.

Outcome as delivered to the coordinator (the ruling is the coordinator's): documentation and source were read first
(order of work A). The software's own README asks others to run their own server for historical data, and the hosted
application tells copies that run elsewhere to "Configure aggr-server ... to use your own data". By the researcher's
reading that is a sentence of the kind rule R2 names, so NO request was sent to the history service (order of work B):
items 3 and 4 are "not requested (R2)". Items 1, 2, 5 and 6 were answered from documentation, source, and the five
venue status checks.

## Scripts, in the order they were run

All are standard-library Python, run with `-I` from the project's venv. Every scripted request goes through
`s0_client.py`.

1. `s0_client.py`: the one HTTP client. User-Agent exactly `data-research-script/1.0`; no other identifying header (no
   Origin, no Referer, no cookie, no key); allowed hosts only (docs: github.com, raw.githubusercontent.com,
   api.github.com at most 30, aggr.trade; history: api.aggr.trade at most 60, at most one per 5 s; venue: the five
   URLs of item 6, once each, body never read); no proxy; redirects never followed; certificate verification never
   disabled; 429/403 retried once after Retry-After (at most 120 s), a second refusal or any TLS failure marks the
   host refused for good. Every request is logged to `<build>/requests_log.jsonl`, where `<build>` is `$KP032_BUILD`
   or `_build/kp032_stage0` (git-ignored). Counts come from the log, so caps survive a restart. An after-DEV guard
   (`EXC_CAP`) caps the two exceptions of KP-032 at 1 and 6; they were not used.
2. `d1_repo_meta.py`: repository metadata from api.github.com. Its first request failed certificate verification, so
   api.github.com was marked refused and not used again.
3. `d0_tls_env.py`: local TLS facts, no network (Python and OpenSSL versions, size of the default trust store, the
   NAMES of any proxy or CA environment variables; none were set).
4. `d2_docs_fetch.py <batch>`: raw documentation and source by script, batches b1 to b4, plus two ad hoc fetches of
   aggr.trade (the page and its script bundle). Batch b4 (issue pages on github.com) stopped at its first request:
   github.com failed certificate verification and was marked refused. Bodies are under `_build/kp032_stage0/docs/`.
5. `d3_bundle_grep.py` and `d3b_bundle_context.py`: searches of the hosted application's saved bundle (code text: the
   API host, supported bar sizes, how markets with history are listed, notices).
6. `v1_venue_status.py`: item 6, one plain GET to each of the five venue URLs, status or error class only, body neither
   read nor saved. Writes `venue_status.json`.
7. `r1_retention.py`: retention arithmetic from the server's DEFAULT configuration, no network. Writes
   `retention_defaults.json`.
8. `s0_log_summary.py`: summary of the request log. Writes `requests_summary.json`.

## Fact files kept here

- `history_facts_dev.json`: item 4 as delivered: "not requested (R2)", with the endpoint shape, the columns of a bar,
  the bar sizes, and why the tier coverage count is not due. No values.
- `retention_defaults.json`: per bar size, the retention the default configuration would give and whether it reaches
  2020-01-01, 2020-07-01 and 2022-06-30 as of 2026-11-29.
- `venue_status.json`: the five venue hosts. Each failed certificate verification.
- `requests_summary.json`: requests by group, host and status. The history service got 0 of its 60.

## Kept out of the repository

The raw documentation and source files, the hosted application's page and bundle, the request log and the refusal
record are in the git-ignored `_build/kp032_stage0/`. The full report was delivered to the coordinator as the
researcher's final message (the session's tooling refused a report file from a subagent).

## Re-run

From the project root (no network for the last two):

    .venv\Scripts\python.exe -I studies\kp032\r1_retention.py
    .venv\Scripts\python.exe -I studies\kp032\s0_log_summary.py

The network scripts refuse to run again where the log says a host is refused or a URL was already requested (venue
URLs), and they never touch the history service. Any request to the history service would need a new order from the
coordinator, through `s0_client.py`, under the same rules.

## The certificate failures: diagnosis (added by the coordinator, 2026-11-29, evening)

Ordered after the stage, because github.com failed certificate verification in `s0_client.py` while other programs
on the machine reach it. Verification stays on throughout; nothing is fetched from any venue.

9. `t1_tls_diag.ps1` (Windows PowerShell 5.1): for a fixed list of hosts, a name lookup and one TLS 1.2 handshake
   judged by the operating system's own validator. The validation callback is compiled C#; it records the
   certificate presented and the chain, and returns the system's verdict unchanged. No request and no byte after
   the handshake. `api.aggr.trade` is not in the list and the script refuses it. The raw record (resolved
   addresses, certificates, the machine's certificate stores) is written to the git-ignored
   `_build/kp032_stage0/tls_diag/`. The copy that ran lived in that folder and wrote next to itself; this copy
   differs only in where it writes.
10. `t2_tls_facts.py`: no network. Reads the raw record and writes `tls_diag_facts.json`: per host the group, the
    class of its addresses, the system's verdict, its policy errors and chain status, and the issuer of the
    certificate presented. No address is copied.

Result: the five venues' hosts and their live feed hosts are rejected by the operating system (a block page with a
certificate issued by "blocking-page-authority"); the controls and the Binance hosts are accepted. The block is
recorded, not worked around.

    powershell -NoProfile -File studies\kp032\t1_tls_diag.ps1      (contacts the listed hosts: handshake only)
    .venv\Scripts\python.exe -I studies\kp032\t2_tls_facts.py      (no network)

## The block's own notice (added by the coordinator, 2026-11-29, about 20:41)

11. `t3_block_notice.py <name> ...`: resolves each name with the machine's own name service and, only if it
    resolves to a private address (the block-page server), sends one plain HTTP request for `/` to it; a name
    that resolves to a public address gets nothing. No request reaches an exchange. The answer (a redirect to
    the internet provider's notice page) is kept in the git-ignored `_build/kp032_stage0/block_notice/`. The
    notice says access is restricted under a directive of the national telecommunications regulator: the block
    is a government order. It is not passed (KERNEL_PROPOSALS.md, entries of 2026-11-29; KP-033 looks for
    lawful routes).
