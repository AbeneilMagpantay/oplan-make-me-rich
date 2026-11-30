"""KP-035, generation 8, round 1, STAGE 2 ONLY: the fetch, streamed and reduced to hourly sums. Written in stage 1, NOT
run then (no network use of any kind in stage 1).

    .venv\\Scripts\\python.exe -I studies\\kp035\\g8_fetch.py               (prints the plan; no network, no folder)
    .venv\\Scripts\\python.exe -I studies\\kp035\\g8_fetch.py --go          (stage 2: steps 1 to 6; resumable)
    .venv\\Scripts\\python.exe -I studies\\kp035\\g8_fetch.py --recheck-htx (stage 2, last: HTX's revision check)

--go, in this order (decisive and cheap steps first; each step skips what is already done; every request through
g8_client, which checks the route before each batch and every 10 minutes):
  1 HTX's first file, per instrument: HEAD on the daily file, a binary search between 2019-11-01 (absent in KP-035's
    stage of facts) and 2020-07-01 (present): at most 8 requests per instrument. -> _build/kp035/htx_first_day.json
  2 Kraken's archive directory: ONE ranged request for the last 65,557 bytes of part 13 (the end records), then the
    central directory's own range if the tail does not hold it (one or two requests). The two pairs' entries are
    chosen by a fixed name rule (exactly one each, else stop). MANIFEST.json is not read. -> kraken_directory.json
  3 Kraken's two pairs, each as a STREAM from its local header: ranged requests of 256 MiB (split at the parts'
    boundaries), deflate decoded in pieces of 1 MiB of text, every row reduced to its hour, and the reading STOPS at
    the first row stamped at or after 2022-07-01 00:00 UTC (no later byte is asked). -> hourly/kraken/<COIN>.csv,
    <COIN>_days.json, the revision sample's digests, manifest_kraken.jsonl
  4 R3 for Kraken, counted at once: a coin with more than 5% of 2020-07-01..2022-06-30 missing or a gap over 14 days:
    STOP (R6 cannot be met; nothing more is fetched).
  5 Kraken's revision check: per pair, the public interface's page of 1,000 trades from each of 10 fixed times inside
    DEV (20 requests), every trade compared with the archive's digest of the same trade id. -> studies/kp035/
    g8_revision_kraken.json (counts only). Any difference: STOP.
  6 HTX's daily files, from each instrument's first file to the file dated 2022-06-30, day by day, both instruments:
    the zip held in memory, hashed (sha256, md5), its one CSV entry checked by the zip's own CRC-32, reduced,
    discarded; the ETag of the answer recorded against the md5 (no extra request). A CHECKSUM FILE IS READ ONLY FOR
    THE 24 FILES OF THE REVISION SAMPLE (ruling G7: the 12 fixed days of RECHECK_DAYS, both instruments), and the
    probing of the checksum file's name is limited to them. -> hourly/htx/..., manifest_htx.jsonl
Then g8_run.py --door counts R3 for both venues from the manifests.

--recheck-htx (the last step of stage 2, after the evaluations, each sampled file at least 2 hours after its first
read): the 12 fixed days per instrument read again with their checksum files (48 requests); every re-read compared
with the first read (sha256, checksum, hourly sums). -> studies/kp035/g8_revision_htx.json (counts). Any difference:
STOP.
"""
from __future__ import annotations

import argparse
import email.utils
import json
import re
import sys
import time
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for p in (str(ROOT), str(HERE)):
    if p not in sys.path:
        sys.path.insert(0, p)

import g8_parse as P  # noqa: E402
import g8_store as ST  # noqa: E402

UTC = timezone.utc
HTX_SEARCH_LO, HTX_SEARCH_HI = date(2019, 11, 1), date(2020, 7, 1)
RECHECK_DAYS = (date(2020, 7, 15), date(2020, 9, 15), date(2020, 11, 15), date(2021, 1, 15), date(2021, 3, 15),
                date(2021, 5, 15), date(2021, 7, 15), date(2021, 9, 15), date(2021, 11, 15), date(2022, 1, 15),
                date(2022, 3, 15), date(2022, 5, 15))
RECHECK_MIN_HOURS = 2.0
ROUTE_EVERY_DAYS = 25                      # an explicit route check every 25 days of HTX files (50 files)
REV_KRAKEN = HERE / "g8_revision_kraken.json"
REV_HTX = HERE / "g8_revision_htx.json"
EST_REQ_SECONDS = 5.4
EST_RATE_MB_S = 1.8


class StopFetch(SystemExit):
    pass


def days(a: date, b: date):
    d = a
    while d <= b:
        yield d
        d += timedelta(days=1)


def htx_first_day(head, sym: str, lo: date = HTX_SEARCH_LO, hi: date = HTX_SEARCH_HI) -> tuple:
    """lo: known absent, hi: known present. HEAD probes in a binary search; returns (first day found, probes)."""
    probes = []
    while (hi - lo).days > 1:
        mid = lo + timedelta(days=(hi - lo).days // 2)
        st = head(sym, mid)
        probes.append([mid.isoformat(), st])
        if st == 200:
            hi = mid
        elif st == 404:
            lo = mid
        else:
            raise StopFetch(f"HEAD {sym} {mid}: status {st}: stop")
    return hi, probes


def htx_items(first_days: dict) -> list:
    """(day, symbol) in fetch order: day by day, both instruments, from each one's first file to 2022-06-30."""
    start = min(first_days.values())
    out = []
    for d in days(start, P.DEV_LAST_DAY):
        for sym in P.HTX_SYMBOLS.values():
            if d >= first_days[sym]:
                out.append((d, sym))
    return out


def last_modified_field(h: dict):
    v = h.get("last-modified")
    if not v:
        return None
    try:
        t = email.utils.parsedate_to_datetime(v)
    except (TypeError, ValueError):
        return "unparsed"
    if t.tzinfo is None:
        t = t.replace(tzinfo=UTC)
    return "after_dev" if t >= P.CEIL else t.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def etag_md5(h: dict):
    e = (h.get("etag") or "").strip()
    if e.startswith("W/"):
        e = e[2:]
    e = e.strip('"').lower()
    return e if re.fullmatch(r"[0-9a-f]{32}", e) else None


def plan(first_days: dict | None = None) -> dict:
    """The fetch plan in numbers (no network). Without the first days (step 1 not run), the range of the unknown."""
    if first_days:
        n_items = len(htx_items(first_days))
        lo_items = hi_items = n_items
    else:
        lo_items = 2 * ((P.DEV_LAST_DAY - HTX_SEARCH_HI).days + 1)          # first files on 2020-07-01: 1,460
        hi_items = 2 * ((P.DEV_LAST_DAY - P.HTX_FIRST_ALLOWED).days + 1)    # first files on 2019-11-02: 1,944
    heads = 2 * 8
    sample = 2 * len(RECHECK_DAYS)                                     # 24 files of the revision sample
    ck_lo, ck_hi = sample, sample + 3                                  # checksum files at the first read (G7);
    #                     at most 3 more while the name's form is probed on the first sample files
    recheck = 2 * sample                                               # the re-read: 24 files and their checksums
    htx_lo, htx_hi = heads + lo_items + ck_lo + recheck, heads + hi_items + ck_hi + recheck
    htx_min = heads + lo_items + 6 + sample                            # if no checksum file exists at all
    gb_lo, gb_hi = (lo_items + sample) * 3.21e6 / 1e9, (hi_items + sample) * 3.21e6 / 1e9
    hours_lo = (htx_lo * EST_REQ_SECONDS + gb_lo * 1e9 / (EST_RATE_MB_S * 1e6)) / 3600
    hours_hi = (htx_hi * EST_REQ_SECONDS + gb_hi * 1e9 / (EST_RATE_MB_S * 1e6)) / 3600
    kr_req, kr_gb = [5, 25], [1.0, 4.0]                                # estimates: unknown until the directory
    kr_hours = [(r * EST_REQ_SECONDS + g * 1e9 / (EST_RATE_MB_S * 1e6)) / 3600 for r, g in zip(kr_req, kr_gb)]
    api = 2 * len(P.KRAKEN_SAMPLE)
    api_hours = api * EST_REQ_SECONDS / 3600
    return {"htx": {"head_requests_at_most": heads, "daily_files": [lo_items, hi_items],
                    "checksum_files_first_read_sample_only": [ck_lo, ck_hi], "recheck_requests": recheck,
                    "requests": [htx_lo, htx_hi], "requests_if_no_checksum_file_exists": htx_min,
                    "gigabytes": [round(gb_lo, 2), round(gb_hi, 2)], "hours": [round(hours_lo, 1), round(hours_hi, 1)]},
            "kraken_archive": {"directory_requests": "1 (tail) + 0 to 1 (ZIP64 record) + 0 to 2 (central directory)",
                               "pair_requests": "bytes up to the ceiling / 256 MiB, + 1 per part boundary crossed: "
                                                "unknown until the directory is read",
                               "requests_estimate": kr_req, "gigabytes_estimate": kr_gb,
                               "hours_estimate": [round(h, 1) for h in kr_hours], "segment_bytes": P.KRAKEN_SEG},
            "kraken_api": {"requests": api, "hours": round(api_hours, 2)},
            "total_hours": [round(hours_lo + kr_hours[0] + api_hours, 1), round(hours_hi + kr_hours[1] + api_hours, 1)],
            "caps_asked": {"htx": 2200, "kraken_archive": 80, "kraken_api": 30, "route": 600}}


def print_plan() -> None:
    Lo = ST.layout()
    first = None
    if Lo["htx_first"].exists():
        d = json.loads(Lo["htx_first"].read_text(encoding="ascii"))
        first = {s: date.fromisoformat(v["first_day"]) for s, v in d.items()}
    pl = plan(first)
    print(json.dumps(pl, indent=1))


# ---------------------------------------------------------------- stage 2 steps (the client is imported only here)
def _rr(G):
    def rr(part, first, last, handler):
        return G.get_range(part, first, last, handler, tag=f"kraken_part{part:02d}")
    return rr


def step1_htx_first(G, build) -> dict:
    Lo = ST.layout(build)
    if Lo["htx_first"].exists():
        d = json.loads(Lo["htx_first"].read_text(encoding="ascii"))
        return {s: date.fromisoformat(v["first_day"]) for s, v in d.items()}
    G.route_check("step 1: HTX first file (HEAD)")
    out, first = {}, {}
    for sym in P.HTX_SYMBOLS.values():
        f, probes = htx_first_day(lambda s, d: G.get(P.htx_url(s, d), "head", f"htx_head_{s}_{d}")[0], sym)
        out[sym] = {"first_day": f.isoformat(), "probes": probes}
        first[sym] = f
    ST._atomic_write(Lo["htx_first"], json.dumps(out, indent=1, sort_keys=True) + "\n")
    print(f"HTX first files: { {s: v['first_day'] for s, v in out.items()} }")
    return first


def step2_kraken_directory(G, build) -> dict:
    Lo = ST.layout(build)
    if Lo["kraken_dir"].exists():
        return json.loads(Lo["kraken_dir"].read_text(encoding="ascii"))
    G.route_check("step 2: Kraken archive directory")
    d = P.read_directory(_rr(G))
    chosen = P.choose_entries(d["entries"])
    out = {"zip64": d["zip64"], "entries_count": len(d["entries"]), "cd_offset": d["cd_offset"],
           "chosen": {c: {"name": e["name"], "method": e["method"], "flags": e["flags"], "offset": e["offset"],
                          "csize": e["csize"], "end": P.entry_end(d["entries"], e, d["cd_offset"])}
                      for c, e in chosen.items()}}
    ST._atomic_write(Lo["kraken_dir"], json.dumps(out, indent=1, sort_keys=True) + "\n")
    print(f"Kraken directory: {out['entries_count']} entries; chosen "
          f"{ {c: (e['name'], e['method']) for c, e in out['chosen'].items()} }")
    return out


def step3_kraken_pairs(G, build, directory: dict) -> None:
    Lo = ST.layout(build)
    done = ST.last_rows(ST.read_jsonl(Lo["manifest_kraken"]), lambda r: r["coin"])
    samples = json.loads(Lo["kraken_sample"].read_text(encoding="ascii")) if Lo["kraken_sample"].exists() else {}
    for coin in ST.COINS:
        if coin in done and done[coin].get("outcome") == "kept":
            continue
        e = directory["chosen"][coin]
        G.route_check(f"step 3: Kraken stream {coin}")
        red = P.KrakenReducer()
        t0 = time.time()
        res = P.stream_entry(_rr(G), e, e["end"], red)
        ST.write_kraken_pair(build, coin, red)
        samples[coin] = {str(k): v for k, v in red.samples.items()}
        ST._atomic_write(Lo["kraken_sample"], json.dumps(samples, sort_keys=True) + "\n")
        row = dict(red.summary(), coin=coin, entry=e["name"], requests=res["requests"], resumed=res["resumed"],
                   bytes_read=res["bytes_read"], sha256_of_bytes_read=res["sha256_of_bytes_read"],
                   ranges=res["ranges"], seconds=round(time.time() - t0, 1), utc=P.iso_s(time.time()),
                   outcome="kept" if (red.header_ok and (red.reached_ceiling or red.eof)) else "incomplete")
        ST.append_jsonl(Lo["manifest_kraken"], row)
        print(f"Kraken {coin}: rows kept {row['rows_kept']}, past the ceiling seen and dropped "
              f"{row['rows_past_ceiling_seen_and_dropped']}, requests {row['requests']}, bytes {row['bytes_read']}")


def step4_kraken_door(build) -> None:
    store = ST.VenueStore(build)
    bad = []
    for coin in ST.COINS:
        d = P.door(store.days_present("kraken", coin))
        print(f"R3 Kraken {coin}: present {d['present']} of {d['days']}, longest gap {d['longest_gap_days']} -> "
              f"{'in' if d['in'] else 'OUT'}")
        if not d["in"]:
            bad.append(coin)
    if bad:
        raise StopFetch(f"Kraken is OUT by R3 at the door ({bad}): R6 cannot be met; nothing more is fetched; report")


def step5_kraken_api(G, build) -> dict:
    Lo = ST.layout(build)
    if REV_KRAKEN.exists():
        r = json.loads(REV_KRAKEN.read_text(encoding="ascii"))
        if r.get("stop"):
            raise StopFetch("Kraken's revision check found a difference earlier: report")
        return r
    samples = json.loads(Lo["kraken_sample"].read_text(encoding="ascii"))
    G.route_check("step 5: Kraken interface sample")
    res, stop = {}, False
    for coin, pair in P.KRAKEN_API_PAIRS.items():
        for w in P.KRAKEN_SAMPLE:
            url = f"https://api.kraken.com/0/public/Trades?pair={pair}&since={w}&count=1000"
            st, h, body, row = G.get(url, "data", f"kraken_api_{pair}_{w}")
            key = f"{pair}@{P.iso_s(w)}"
            if st != 200 or not body:
                res[key] = {"status": st}
                stop = True
                continue
            page = P.kraken_page(body)
            if page.get("api_error"):
                res[key] = {"api_error": page["api_error"]}
                stop = True
                continue
            c = P.compare_kraken_page(page["rows"], samples.get(coin, {}).get(str(w), {}), w)
            c["page_rows"] = len(page["rows"])
            c["page_rows_past_ceiling_dropped"] = page["past_ceiling_dropped"]
            c["archive_trades_in_window"] = len(samples.get(coin, {}).get(str(w), {}))
            res[key] = c
            stop = stop or c["differ"] > 0 or c["compared"] == 0
    out = {"at": P.iso_s(time.time()), "pages": res, "stop": bool(stop),
           "rule": "every trade of the interface's page inside the archive's 2-hour window must match the archive's "
                   "digest of the same trade id (id, side, order type, price, size, misc) with stamps within 1 ms, and "
                   "no archive trade inside the page's span may be absent from the page"}
    REV_KRAKEN.write_text(json.dumps(out, indent=1, sort_keys=True) + "\n", encoding="ascii", newline="\n")
    print("STOP: Kraken's archive differs from its interface; report" if stop else
          "Kraken's revision check: every compared trade equal")
    if stop:
        raise StopFetch("Kraken's revision check found a difference: report before anything is used")
    return out


def in_sample(d: date) -> bool:
    """Ruling G7: a checksum file is read only for the files of the revision sample (RECHECK_DAYS, both instruments)."""
    return d in RECHECK_DAYS


def _checksum(G, sym, d, state: dict, build) -> tuple:
    """(sha256 from the checksum file or None, the form used); called for files of the revision sample only. The form
    is decided once for the study on the first sample files: the repository's ".CHECKSUM", else ".zip.CHECKSUM";
    after both are absent for 3 sample files, "none" (no more checksum requests)."""
    if not in_sample(d):
        raise StopFetch(f"a checksum file outside the revision sample ({sym} {d}): ruling G7 forbids it")
    Lo = ST.layout(build)
    form = state.get("form")
    if form == "none":
        return None, None
    forms = [form] if form else ["checksum", "checksum_zip"]
    for f in forms:
        st, h, body, row = G.get(P.htx_url(sym, d, f), "checksum", f"htx_ck_{sym}_{d}")
        if st == 200:
            if not form:
                state["form"] = f
                ST._atomic_write(Lo["htx_ck_form"], json.dumps(state) + "\n")
            return P.parse_checksum(body), f
    if not form:
        state["tries"] = state.get("tries", 0) + 1
        if state["tries"] >= 3:
            state["form"] = "none"
        ST._atomic_write(Lo["htx_ck_form"], json.dumps(state) + "\n")
    return None, None


def read_htx_file(G, sym, d, state, build, tag="htx_file") -> tuple:
    """One daily file: the zip in memory, its CRC-32 checked by the reducer, hashed, reduced; the ETag of the answer
    recorded (no extra request); its checksum file read only if the day is in the revision sample (ruling G7)."""
    h = P.HtxFile(sym, d)
    st, hdr, body, row = G.get(P.htx_url(sym, d), "file", f"{tag}_{sym}_{d}", handler=h)
    rec = {"symbol": sym, "day": d.isoformat(), "status": st, "n": row["n"], "utc": row["utc"],
           "revision_sample": in_sample(d)}
    hours = []
    if st == 200:
        res = h.result()
        hours = res.pop("hours", [])
        rec.update(res)
        rec["last_modified"] = last_modified_field(hdr)
        et = etag_md5(hdr)
        rec["etag_md5_equal"] = None if et is None else (et == rec["md5"])
        ck, form = _checksum(G, sym, d, state, build) if in_sample(d) else (None, None)
        rec["checksum_form"] = form
        rec["checksum_sha256"] = ck
        rec["checksum_equal"] = None if ck is None else (ck == rec["sha256"])
    elif st == 404:
        rec["outcome"] = "missing"
    else:
        rec["outcome"] = "http_error"
    return rec, hours


def step6_htx_files(G, build, first: dict) -> None:
    Lo = ST.layout(build)
    done = ST.last_rows(ST.read_jsonl(Lo["manifest_htx"]), lambda r: (r["symbol"], r["day"]))
    state = json.loads(Lo["htx_ck_form"].read_text(encoding="ascii")) if Lo["htx_ck_form"].exists() else {}
    last_route_day = None
    for d, sym in htx_items(first):
        r = done.get((sym, d.isoformat()))
        if r is not None and r.get("outcome") in ("kept", "missing", "empty", "unreadable"):
            continue
        if last_route_day is None or (d - last_route_day).days >= ROUTE_EVERY_DAYS:
            G.route_check(f"step 6: HTX files from {d}")
            last_route_day = d
        rec, hours = read_htx_file(G, sym, d, state, build)
        if rec.get("outcome") == "kept":
            ST.write_htx_day(build, sym, d, hours)
        ST.append_jsonl(Lo["manifest_htx"], rec)
        if rec.get("checksum_equal") is False:
            print(f"NOTE: {sym} {d}: the file differs from its checksum file (counted at the door)")
    store = ST.VenueStore(build)
    for coin in ST.COINS:
        dd = P.door(store.days_present("htx", coin))
        print(f"R3 HTX {coin}: present {dd['present']} of {dd['days']}, longest gap {dd['longest_gap_days']} -> "
              f"{'in' if dd['in'] else 'OUT'} (the formal count: g8_run.py --door)")


def go(build: Path = ST.BUILD, G=None) -> None:
    if G is None:
        import g8_client as G
    first = step1_htx_first(G, build)
    directory = step2_kraken_directory(G, build)
    step3_kraken_pairs(G, build, directory)
    step4_kraken_door(build)
    step5_kraken_api(G, build)
    step6_htx_files(G, build, first)
    print("fetch done: next g8_run.py --door")


def compare_htx_recheck(first: dict, second: dict, first_hours_text: str | None, second_hours: list) -> dict:
    out = {"symbol": second["symbol"], "day": second["day"], "status_first": first.get("status"),
           "status_second": second.get("status")}
    diff = []
    if first.get("status") != second.get("status"):
        diff.append("status")
    if second.get("status") == 200 and first.get("status") == 200:
        if first.get("sha256") != second.get("sha256"):
            diff.append("sha256")
        if first.get("checksum_sha256") != second.get("checksum_sha256"):
            diff.append("checksum file")
        if second.get("checksum_equal") is False:
            diff.append("re-read differs from its checksum")
        if first_hours_text is not None:
            lines = ["hour,buy,sell,nbuy,nsell"] + [f"{P.hour_iso(h)},{b!r},{s!r},{nb},{ns}"
                                                    for h, b, s, nb, ns in second_hours]
            if "\n".join(lines) + "\n" != first_hours_text:
                diff.append("hourly sums")
    out["differences"] = diff
    return out


def recheck_htx(build: Path = ST.BUILD, G=None, out_path: Path = REV_HTX, min_hours: float | None = None) -> dict:
    """G, out_path, min_hours: only the synthetic tests pass them (a stub client, a temporary file, no wait)."""
    if G is None:
        import g8_client as G
    min_hours = RECHECK_MIN_HOURS if min_hours is None else min_hours
    Lo = ST.layout(build)
    first_rows = ST.last_rows(ST.read_jsonl(Lo["manifest_htx"]), lambda r: (r["symbol"], r["day"]))
    state = json.loads(Lo["htx_ck_form"].read_text(encoding="ascii")) if Lo["htx_ck_form"].exists() else {}
    if state.get("form") is None:
        state["form"] = "none"
    items = [(d, s) for d in RECHECK_DAYS for s in P.HTX_SYMBOLS.values()]
    nowt = datetime.now(UTC)
    for d, s in items:
        r = first_rows.get((s, d.isoformat()))
        if r is None:
            raise StopFetch(f"{s} {d} was never read: the revision check needs the first fetch done")
        t = datetime.strptime(r["utc"][:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=UTC)
        if (nowt - t).total_seconds() < min_hours * 3600:
            raise StopFetch(f"{s} {d} was first read less than {min_hours} hours ago: wait")
    G.route_check("HTX revision check")
    res, stop = [], False
    for d, s in items:
        rec, hours = read_htx_file(G, s, d, dict(state), build, tag="htx_recheck")
        ST.append_jsonl(Lo["recheck"] / "manifest_htx_recheck.jsonl", rec)
        f = Lo["hourly"] / "htx" / s / f"{s}-{d.isoformat()}.csv"
        c = compare_htx_recheck(first_rows[(s, d.isoformat())], rec, f.read_text(encoding="ascii") if f.exists() else None,
                                hours)
        res.append(c)
        stop = stop or bool(c["differences"])
    out = {"at": P.iso_s(time.time()), "files": len(res), "differing": sum(1 for c in res if c["differences"]),
           "results": res, "stop": bool(stop)}
    Path(out_path).write_text(json.dumps(out, indent=1, sort_keys=True) + "\n", encoding="ascii", newline="\n")
    print("STOP: a re-read HTX file differs from the first read; report" if stop else
          f"HTX revision check: {len(res)} files re-read, every one equal")
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(prog="g8_fetch.py")
    ap.add_argument("--go", action="store_true", help="stage 2 only")
    ap.add_argument("--recheck-htx", dest="recheck_htx", action="store_true", help="stage 2, last step")
    a = ap.parse_args(argv)
    print_plan()
    if a.go:
        go()
    elif a.recheck_htx:
        recheck_htx()
    else:
        print("no --go and no --recheck-htx: nothing fetched, no folder made")


if __name__ == "__main__":
    main()
