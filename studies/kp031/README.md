# studies/kp031: KP-031 stage 0 (attention data), facts only

Generation 5, round 2. Stage 0 of KP-031 collected facts on two free attention sources before any plan:
Wikimedia page views and GDELT news counts. No count of views or news items of any coin, token, exchange or
crypto/finance subject was ever requested or looked at. Mechanics were tried only on "Volcano" / "volcano"
(and "mount etna"), on days before 2020. Scripted requests sent one generic User-Agent
("data-research-script/1.0") with no contact detail.

Outcome (coordinator's gate, 2026-11-29): both sources CLOSED at stage 0.
- Page views: they fail KP-031's coverage rule in every reading. In next30, at least 10 coins in play have a
  series at no more than 8.5% of the weekly decisions that have a unit (90% required).
- GDELT: closed under KP-031's access sentence. Within its published pace, the API refused (HTTP 429) 5 of 8
  requests from the generic client.

## Files kept here

- `s0_client.py`: the one HTTP client used by every scripted request. It enforces the allowed hosts, the pace,
  the caps and the refusal rule, and logs each request.
- `s0_log_summary.py`: summary of the request log (by host and status).
- `a2_pageviews_mechanics.py`, `a2_inspect.py`, `a2_mechanics.json`: page-view API mechanics on "Volcano",
  2019 (statuses, headers, agent classes, redirect).
- `a3_titles.py`, `a3_variants.py`, `a3_harvest.py`, `a3_searches.py`, `a3_details.py`: how the coin-to-article
  map was found from public page metadata, by identity (title checks, categories and lists, searches, one
  metadata request per article). Method record only: their inputs and outputs are kept outside the repository
  (see below), so they do not run from here. `a3_variants.py` no longer lists the later project names it also
  tried.
- `make_article_map_dev.py` and `article_map_dev.json`: the map, DEV facts only. One entry per perpetual of the
  114, with status (article / flagged / none), the reason, the page id, the titles held during DEV with their
  start dates, and the start readings L, M and T. Anything after 2022-06-30 is written "after 2022-06-30" and
  is not named. The script needs the working map from `_build/`.
- `coverage_count.py` and `coverage_stage0.json`: the coverage count on the kernel's DEV in-play masks
  (top30, next30), with the verdict of KP-031's coverage rule (counts and DEV dates only).
- `b2_gdelt_mechanics.py`, `b2_mechanics.json`: GDELT DOC API mechanics on "volcano", 2018-2019, including the
  refusals.
- `b3_query_proposal.py`, `gdelt_query_proposal.json`: the proposed, never sent, GDELT query per coin, with the
  name used and its source, and the collision classes.

## Kept out of the repository

The raw responses of all 110 scripted requests, and the working files built from today's page metadata, are in
the git-ignored `_build/kp031_stage0/` (raw responses by host; working files in `_build/kp031_stage0/work/`).
They stay out of the repository because today's metadata carry names, titles and dates from after 2022-06-30.
The working files are: the full article map, candidate titles, title resolutions, category, list and search
results, per-article details and logs, `a3_build_map.py` and `a3_checks.py`. The request log, the refusal record
and the full report as delivered are kept with them, directly under `_build/kp031_stage0/`. The report's copy for
the repository is `notes/kp031_stage0_attention_2026-11-29.md`.

## Rerun the coverage count

From the project root, with at least 1,000,000 KB of free physical memory and 4,000,000 KB of free virtual
memory:

    .venv\Scripts\python.exe -I -B studies\kp031\coverage_count.py

It reads only `article_map_dev.json` and the kernel's own tables under the DEV ceiling, makes no network request,
and rewrites `coverage_stage0.json`.
