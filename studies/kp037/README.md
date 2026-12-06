# KP-037: facts by counts only on the owner's old project folder

This stage looked at an old project folder the owner pointed to (its own
documents call the project VEBB-AI). It establishes, by counts only, what
market data the folder holds on this machine. No trading rule was evaluated
and no market value was looked at in any data file. The path of the folder
is not written here; every program takes it as its first argument, written
below as `<folder>`. Working files went to the git-ignored `_build/kp037/`
folder of this project, written below as `<work>`.

## Programs, in the order they ran

All ran with the project's Python in isolated mode (`python -I <script> ...`),
from this project's root, one at a time.

1. `f0_snapshot.py <folder> <work>/snapshot_before.json`
   Walks the folder (file metadata only) and records the count of files and
   folders, total bytes, newest and oldest change time, and a SHA-256 over the
   sorted list of relative path, size and change time.
2. `f1_inventory.py <folder> <work>`
   File metadata only: per top-level entry and per extension the count of
   files, bytes and change days; a folder tree; blocks counted but not walked
   (`.git`, the virtual environment, caches); files whose name may point to a
   secret, by masked name and size; the most recently changed files.
3. Two read-only checks of this machine's process list and task scheduler
   (working PowerShell scripts in `<work>`; they did not touch the folder).
   They found no running process tied to the folder and one scheduled task
   of the old project that runs a batch file of the folder once a day; it had
   last run earlier the same day, before this stage began, which explains the
   folder's newest change time. It was not run, changed or stopped.
4. `f1b_list.py <folder> . data "Export VPS" ...`
   File metadata only: the files directly inside chosen subfolders.
5. `f2_text.py show|grep|keys <folder> ...`
   Reads documents and source code as text, masking anything that looks like
   an address, a host, an e-mail, a credential or a token, and the home
   folder. `keys` prints only the names of settings of a configuration file.
   It refuses data files, logs, archives, databases and secret-like names.
   Read this way: README.md, DEPLOYMENT.md, .gitignore, LIVE_RECORD_AUDIT.md,
   observatory.py, parts of vebb-ingest/src/main.rs, fetch_binance_archive.py
   (parts), predator_observer.py (head), run_pathe.bat, deploy.sh,
   setup_cron.sh, refresh_universe.py, fetch_universe.py, fetch_klines.py;
   names of settings only: run_pathe.bat, deploy.sh, setup_cron.sh,
   vebb-ingest/Cargo.toml, Equities/pytest.ini. Searched (masked matching
   lines only): websocket streams in the Rust code; order-placing calls by
   name; data writers and data sources; server notes in the documents.
6. `f3_data_counts.py <folder> <work>` (run twice; the second run counts rows
   whose time field is zero apart instead of dropping whole files)
   For every data file: field names and types from the schema or header, the
   row count, and the time field only. Parquet row counts come from the file
   footer (exact); the time facts come from the whole time column of every
   file. Archives (.tar.gz, .zip) are read as streams in memory; nothing is
   extracted to disk. Parquet column statistics are never touched. CSV time
   columns are found by header name. Markets other than BTC and ETH are
   numbered MKT001 to MKT107 (alphabetical order of symbol); the unmasked
   list stays in `<work>`.
7. `f3b_time_field_check.py <folder>`
   For the first file of each recorder day folder: the share of rows whose
   time is zero and the day range of the others. It showed that the recorder
   wrote a zero time until 2026-03-26, so those days are counted by the
   recorder's own day folders and file names.
8. `f4_repo_and_parent.py <folder> <work>`
   The kind of the repository's remote host (from `.git/config`, read inside
   the program; the address is never printed), and the entries of the
   folder's parent by name and size from file metadata only.
9. `git -C <folder> --no-optional-locks log -1 --format=%cs` (the day of the
   last commit), the only git command run against the folder.
10. `f3c_zip_member_paths.py <folder>`
    Folder paths of the data-like members of `vebb_core.zip` (all are test
    files of a numerical library inside a packed virtual environment).
11. `f0_snapshot.py <folder> <work>/snapshot_after.json` (taken once after
    step 9 and again, as the final snapshot, after step 10; both equal the
    before-snapshot)
12. `f5_facts.py <folder> <work> facts.json`
    Builds `facts.json` from the working files and refuses to write if an
    absolute path, a home-folder path or an unmasked market symbol (also a
    market's base name inside a field name) would appear.

## Result of the snapshots

Before and after are equal: the same count of files (18627) and folders
(2127), the same total bytes (8475303226), the same newest and oldest change
time and the same hash. Nothing in the folder was created, changed, moved or
deleted.

## What was never opened

- The three secret-like files at the folder root (masked `.***`, `.*******`,
  `.***********`), and every secret-like name inside the build output and the
  virtual environment (counts in `facts.json`). Nothing of `.git` was opened
  except `.git/config`, read inside `f4_repo_and_parent.py` only.
- No data file was opened by a viewer or an editor; data files were touched
  only by the programs above, which read schemas, headers, row counts and
  time fields.
- No log file was read (not even its timestamps), no JSON state or result file
  of the old project (paper book, trading state, model files, result files),
  no SQLite file, no notebook, no `.docx`, nothing in `Deep Research`,
  `Deep Research Prompts`, `_collab`, `.agent`, `Equities` (beyond names and
  sizes) and nothing in the parent folder (names and sizes only).
- No program of the old project was run, imported or installed; no network
  was used.

## Notes on what the documents showed

- `LIVE_RECORD_AUDIT.md` (an earlier audit document inside the folder) quotes
  in its prose a few prices and account figures of the old project; they are
  not repeated in any file of this stage.
- `R*****.md` in the folder holds a personal detail (an account name inside a
  code-host address); it is not repeated in any file of this stage.

## Follow-up (coordinator's questions on the daily job, the research tests and the next intent)

- Documents were read only through `f2_text.py showd|grepd` (every run of digits shown as `#`, except days written YYYY-MM-DD); code through `f2_text.py showd` and `f6_grep_files.py` (masked, digits hidden).
- `f6b_day_stamps.py <folder> pathe_paper_state.json pathe_validation_looks.jsonl` kept only the day stamp at the start of record lines; no other part of those files was read, and no log, result file or marker file was opened.
- `f6_follow_up.py <folder> <work> facts.json` (run after `f5_facts.py`) added the section `follow_up` to `facts.json`, refusing any digit outside a day or a kind label, any path and any market name; the final snapshot of the folder was taken again afterwards.

## Files

- `facts.json`: the counts (the one file of counts of this stage).
- `f0_snapshot.py`, `f1_inventory.py`, `f1b_list.py`, `f2_text.py`,
  `f3_data_counts.py`, `f3b_time_field_check.py`, `f3c_zip_member_paths.py`,
  `f4_repo_and_parent.py`, `f5_facts.py`: the programs.
