"""KP-037 stage F3: counts only, per kind of data, in the old project's folder.

Usage: python -I f3_data_counts.py <folder> <out_dir>

Reads, for every data file, ONLY: the field names and types (from the file's
schema or header), the number of rows, and the TIME field. No price, size,
volume, rate, balance or other value is read into the output or printed.
Parquet column statistics are never touched. Archives (.tar.gz, .zip) are
streamed in memory; nothing is extracted to disk; nothing in the folder is
written. SQLite is not opened here.

Writes <out_dir>/counts.json (markets other than BTC and ETH masked as MKTnn)
and <out_dir>/market_map_unmasked.json (the working list; git-ignored folder).
"""
import collections
import datetime
import io
import json
import os
import re
import sys
import tarfile
import zipfile

import numpy as np
import pyarrow.parquet as pq

DAY_NS = 86400 * 10**9
PERIODS = [
    ("p1_le_2022-06-30", None, "2022-06-30"),
    ("p2_2022-07-01_2025-06-30", "2022-07-01", "2025-06-30"),
    ("p3_2025-07-01_2026-11-18", "2025-07-01", "2026-11-18"),
    ("p4_gt_2026-11-18", "2026-11-19", None),
]


def ns_to_day(ns):
    return datetime.datetime.fromtimestamp(ns / 1e9, datetime.timezone.utc).strftime("%Y-%m-%d")


def period_counts(days):
    out = {}
    for name, a, b in PERIODS:
        out[name] = sum(1 for d in days if (a is None or d >= a) and (b is None or d <= b))
    return out


def day_gap_stats(days):
    """Longest run of calendar days with no row, between first and last day."""
    if not days:
        return {"days_missing_between_first_and_last": None, "longest_run_of_missing_days": None}
    ds = sorted(datetime.date.fromisoformat(d) for d in days)
    span = (ds[-1] - ds[0]).days + 1
    longest = 0
    longest_from = None
    for x, y in zip(ds, ds[1:]):
        gap = (y - x).days - 1
        if gap > longest:
            longest = gap
            longest_from = (x + datetime.timedelta(days=1)).isoformat()
    return {"days_missing_between_first_and_last": span - len(ds),
            "longest_run_of_missing_days": longest,
            "longest_missing_run_starts": longest_from}


class Acc:
    """Accumulates time facts for one kind of data from per-file time arrays (ns)."""

    def __init__(self):
        self.files = 0
        self.bytes = 0
        self.rows = 0
        self.unreadable_files = 0
        self.unreadable_rows = 0
        self.repeated_rows = 0
        self.days = set()
        self.spans = []          # (min, max) per file
        self.inner_gap_max = 0
        self.inner_gap_at = None
        self.medians = []
        self.schemas = collections.Counter()
        self.markets = set()
        self.bad_time_rows = 0

    def add_times(self, t, size, rows=None):
        """t: usable times (ns); rows: the file's full row count when known."""
        self.files += 1
        self.bytes += size
        n = len(t)
        self.rows += n if rows is None else rows
        if rows is not None and rows > n:
            self.bad_time_rows += rows - n
        if n == 0:
            return
        t = np.sort(t.astype(np.int64))
        u = np.unique(t)
        self.repeated_rows += n - len(u)
        for d in np.unique(t // DAY_NS):
            self.days.add(ns_to_day(int(d) * DAY_NS))
        self.spans.append((int(t[0]), int(t[-1])))
        if len(u) > 1:
            dif = np.diff(u)
            self.medians.append(float(np.median(dif)))
            i = int(np.argmax(dif))
            if int(dif[i]) > self.inner_gap_max:
                self.inner_gap_max = int(dif[i])
                self.inner_gap_at = int(u[i])

    def result(self):
        gap = self.inner_gap_max
        gap_at = self.inner_gap_at
        sp = sorted(self.spans)
        end = None
        for a, b in sp:
            if end is not None and a - end > gap:
                gap = a - end
                gap_at = end
            end = b if end is None else max(end, b)
        days = sorted(self.days)
        res = {
            "files": self.files,
            "bytes": self.bytes,
            "rows": self.rows,
            "first_day": days[0] if days else None,
            "last_day": days[-1] if days else None,
            "days_present": len(days),
            "longest_gap_hours": round(gap / 3.6e12, 2) if sp else None,
            "longest_gap_starts_day": ns_to_day(gap_at) if gap_at else None,
            "usual_spacing_seconds": round(float(np.median(self.medians)) / 1e9, 3) if self.medians else None,
            "unreadable_files": self.unreadable_files,
            "unreadable_rows": self.unreadable_rows,
            "repeated_rows_same_time": self.repeated_rows,
            "rows_with_zero_or_unusable_time": self.bad_time_rows,
            "days_per_period": period_counts(days),
        }
        res.update(day_gap_stats(days))
        if self.schemas:
            res["schema_variants"] = len(self.schemas)
        return res, days


class ByName:
    """Counts from the recorder's own names: <YYYY-MM-DD>/<HH-MM>.parquet (flush time, UTC)."""

    def __init__(self):
        self.days = collections.Counter()
        self.rows_by_day = collections.Counter()
        self.stamps = []

    def add(self, folder, fname, rows):
        if not re.match(r"^\d{4}-\d{2}-\d{2}$", folder):
            return
        self.days[folder] += 1
        self.rows_by_day[folder] += rows
        m = re.match(r"^(\d{2})-(\d{2})\.parquet$", fname)
        if m:
            self.stamps.append(datetime.datetime.fromisoformat(folder + "T" + m.group(1) + ":" + m.group(2)))

    def result(self):
        days = sorted(self.days)
        st = sorted(self.stamps)
        longest = 0.0
        at = None
        for x, y in zip(st, st[1:]):
            h = (y - x).total_seconds() / 3600.0
            if h > longest:
                longest = h
                at = x.strftime("%Y-%m-%d")
        out = {
            "day_folders": len(days),
            "first_day": days[0] if days else None,
            "last_day": days[-1] if days else None,
            "files": sum(self.days.values()),
            "rows": sum(self.rows_by_day.values()),
            "folders_with_96_files_or_more": sum(1 for v in self.days.values() if v >= 96),
            "longest_interval_between_consecutive_files_hours": round(longest, 2),
            "longest_interval_starts_day": at,
            "usual_interval_between_files_minutes": round(float(np.median(np.diff(
                [s.timestamp() for s in st]))) / 60.0, 1) if len(st) > 1 else None,
            "days_per_period": period_counts(days),
            "days_list": days,
            "files_per_day": dict(sorted(self.days.items())),
        }
        out.update(day_gap_stats(days))
        return out


def parquet_schema_and_times(src, time_candidates):
    pf = pq.ParquetFile(src)
    sch = pf.schema_arrow
    fields = [(f.name, str(f.type)) for f in sch]
    names = [f[0] for f in fields]
    tcol = next((c for c in time_candidates if c in names), None)
    n = pf.metadata.num_rows
    if tcol is None:
        return fields, None, n, None
    col = pf.read(columns=[tcol]).column(0)
    arr = col.to_numpy(zero_copy_only=False)
    if arr.dtype.kind == "M":
        arr = arr.astype("datetime64[ns]").astype(np.int64)
    else:
        arr = arr.astype(np.int64)
        mx = int(arr.max()) if len(arr) else 0
        if tcol == "bar" and 0 < mx < 10**10:
            arr = arr * (30 * 10**9)  # a 30-second bar index
        elif mx < 10**11:
            arr = arr * 10**9
        elif mx < 10**14:
            arr = arr * 10**6
        elif mx < 10**17:
            arr = arr * 10**3
    arr, ok = sane(arr)
    if not ok:
        PQ_INSANE.append(tcol)
    return fields, tcol, n, arr


PQ_INSANE = []


def type_name(s):
    s = s.strip()
    if s == "":
        return "empty"
    try:
        int(s)
        return "int"
    except ValueError:
        pass
    try:
        float(s)
        return "float"
    except ValueError:
        pass
    if re.match(r"^\d{4}-\d{2}-\d{2}", s):
        return "time-like"
    return "text"


LO_NS = int(datetime.datetime(2015, 1, 1, tzinfo=datetime.timezone.utc).timestamp()) * 10**9
HI_NS = int(datetime.datetime(2027, 12, 31, tzinfo=datetime.timezone.utc).timestamp()) * 10**9


def sane(arr):
    """Keeps only time values between 2015 and 2027 (zero or other values are
    counted as rows with an unusable time). Returns (kept, ok_all)."""
    if len(arr) == 0:
        return arr, True
    keep = (arr >= LO_NS) & (arr <= HI_NS)
    nbad = int(len(arr) - int(keep.sum()))
    if nbad:
        BAD_TIME_ROWS[0] += nbad
        return arr[keep], False
    return arr, True


BAD_TIME_ROWS = [0]


def csv_times(path_or_lines, time_col=0, require_time_header=False):
    """Returns (header_names or None, n_cols, inferred types, times_ns array, unreadable).

    The time column is the header column whose name says time/date; with no
    header, column 0 is used only when require_time_header is False."""
    header = None
    ncols = None
    types = None
    times = []
    bad = 0
    first = True
    use_time = not require_time_header
    for raw in path_or_lines:
        line = raw.strip()
        if not line:
            continue
        parts = line.split(",")
        if first:
            first = False
            if type_name(parts[0]) not in ("int", "float", "time-like"):
                header = [p.strip() for p in parts]
                ncols = len(parts)
                idx = [i for i, h in enumerate(header)
                       if "time" in h.lower() or h.lower() in ("date", "datetime", "ts")]
                if idx:
                    time_col = idx[0]
                    use_time = True
                else:
                    use_time = False
                continue
            ncols = len(parts)
        if not use_time:
            if types is None:
                types = [type_name(p) for p in parts]
            if len(parts) != ncols:
                bad += 1
            else:
                CSV_ROWS_NO_TIME[0] += 1
            continue
        if types is None:
            types = [type_name(p) for p in parts]
        if len(parts) != ncols:
            bad += 1
            continue
        v = parts[time_col].strip()
        try:
            x = int(float(v))
        except ValueError:
            try:
                x = int(datetime.datetime.fromisoformat(v.replace("Z", "+00:00")).replace(
                    tzinfo=datetime.timezone.utc).timestamp() * 1000)
            except ValueError:
                bad += 1
                continue
        times.append(x)
    arr = np.array(times, dtype=np.int64)
    if len(arr):
        mx = int(arr.max())
        if mx < 10**11:
            arr = arr * 10**9
        elif mx < 10**14:
            arr = arr * 10**6
        elif mx < 10**17:
            arr = arr * 10**3
    arr, ok = sane(arr)
    if not ok:
        CSV_INSANE[0] += 1
    return header, ncols, types, arr, bad


CSV_ROWS_NO_TIME = [0]
CSV_INSANE = [0]


def rel(root, p):
    return os.path.relpath(p, root).replace(os.sep, "/")


def main():
    root = os.path.abspath(sys.argv[1])
    out_dir = sys.argv[2]
    os.makedirs(out_dir, exist_ok=True)
    kinds = {}
    notes = {}

    # ---------- A. Observatory 10 Hz snapshots, extracted folders ----------
    obs_tc = ["timestamp_ns", "ts_ns", "timestamp"]
    union_by_name = {}
    for kid, sub in (("A1_observatory_extracted", "data/observatory"),
                     ("A2_observatory_quarantined_BROKEN", "data/observatory_BROKEN_apr04_to_apr22")):
        acc = Acc()
        byname = ByName()
        fieldset = collections.OrderedDict()
        per_day_files = collections.Counter()
        other_files = []
        base = os.path.join(root, sub)
        for dp, dn, fn in os.walk(base):
            dn.sort()
            for name in sorted(fn):
                p = os.path.join(dp, name)
                size = os.path.getsize(p)
                if not name.endswith(".parquet"):
                    other_files.append((rel(root, p), size))
                    continue
                try:
                    fields, tcol, n, t = parquet_schema_and_times(p, obs_tc)
                except Exception:
                    acc.unreadable_files += 1
                    acc.files += 1
                    acc.bytes += size
                    continue
                acc.schemas[tuple(f[0] for f in fields)] += 1
                for f in fields:
                    fieldset.setdefault(f[0], f[1])
                per_day_files[os.path.basename(dp)] += 1
                byname.add(os.path.basename(dp), name, n)
                acc.add_times(t if t is not None else np.array([], dtype=np.int64), size, rows=n)
        res, days = acc.result()
        res["fields"] = [k + ":" + v for k, v in fieldset.items()]
        res["n_fields_union"] = len(fieldset)
        res["schema_variants_detail"] = sorted([[len(k), c] for k, c in acc.schemas.items()])
        res["files_per_day_folder_min_max"] = [min(per_day_files.values()), max(per_day_files.values())] if per_day_files else None
        res["day_folders_with_96_files"] = sum(1 for v in per_day_files.values() if v >= 96)
        res["non_parquet_files"] = other_files
        res["days_list_by_time_field"] = days
        res["by_recorder_file_names"] = byname.result()
        res["rows_how"] = ("exact: parquet footer row counts; time facts from the full timestamp_ns column of every "
                           "file (rows whose time is zero are counted apart); by_recorder_file_names uses the "
                           "recorder's own day folder and HH-MM flush-time file names")
        kinds[kid] = res
        union_by_name[kid] = set(byname.days)

    # ---------- A3. Observatory archives (.tar.gz), streamed ----------
    arch = []
    for sub in ("data", "Export VPS"):
        for name in sorted(os.listdir(os.path.join(root, sub))):
            if name.startswith("observatory") and name.endswith(".tar.gz"):
                arch.append(os.path.join(root, sub, name))
    archives = {}
    for p in arch:
        acc = Acc()
        byname = ByName()
        names = []
        nonpq = []
        fieldset = collections.OrderedDict()
        size_total = os.path.getsize(p)
        try:
            with tarfile.open(p, mode="r|gz") as tf:
                for m in tf:
                    if not m.isfile():
                        continue
                    if not m.name.endswith(".parquet"):
                        nonpq.append((m.name, m.size))
                        continue
                    names.append(m.name)
                    data = tf.extractfile(m).read()
                    try:
                        fields, tcol, n, t = parquet_schema_and_times(io.BytesIO(data), obs_tc)
                    except Exception:
                        acc.unreadable_files += 1
                        acc.files += 1
                        acc.bytes += m.size
                        continue
                    acc.schemas[tuple(f[0] for f in fields)] += 1
                    for f in fields:
                        fieldset.setdefault(f[0], f[1])
                    parts = m.name.split("/")
                    if len(parts) >= 2:
                        byname.add(parts[-2], parts[-1], n)
                    acc.add_times(t if t is not None else np.array([], dtype=np.int64), m.size, rows=n)
                    del data
            readable = True
        except Exception as e:
            readable = False
            notes[rel(root, p)] = "archive stream error: " + type(e).__name__
        res, days = acc.result()
        res["archive_bytes"] = size_total
        res["readable_to_end"] = readable
        res["non_parquet_members"] = nonpq
        res["n_fields_union"] = len(fieldset)
        res["schema_variants_detail"] = sorted([[len(k), c] for k, c in acc.schemas.items()])
        res["days_list_by_time_field"] = days
        res["by_recorder_file_names"] = byname.result()
        res["fields"] = [k + ":" + v for k, v in fieldset.items()]
        archives[rel(root, p)] = res
        union_by_name["A3:" + rel(root, p)] = set(byname.days)
    kinds["A3_observatory_archives"] = archives
    allu = set()
    for v in union_by_name.values():
        allu |= v
    extracted = union_by_name.get("A1_observatory_extracted", set()) | union_by_name.get(
        "A2_observatory_quarantined_BROKEN", set())
    arch_days = set()
    for k2, v in union_by_name.items():
        if k2.startswith("A3:"):
            arch_days |= v
    a1 = union_by_name.get("A1_observatory_extracted", set())
    kinds["A_union_by_recorder_day_folders"] = {
        "days_present_any_source": len(allu),
        "first_day": min(allu) if allu else None,
        "last_day": max(allu) if allu else None,
        "days_per_period": period_counts(sorted(allu)),
        "days_only_in_archives": sorted(arch_days - extracted),
        "days_only_in_extracted_folders": sorted(extracted - arch_days),
        "days_in_A1_not_quarantined": len(a1),
        "days_only_in_quarantined_folder_or_archives": len(allu - a1),
        "gap_stats": day_gap_stats(sorted(allu)),
        "gap_stats_A1_only": day_gap_stats(sorted(a1)),
    }

    # ---------- B. SPD events (jsonl) from the recorder ----------
    ev = {}
    for dp, dn, fn in os.walk(os.path.join(root, "data")):
        for name in fn:
            if name == "events.jsonl":
                p = os.path.join(dp, name)
                keys = None
                ts = []
                bad = 0
                n = 0
                with open(p, "r", encoding="utf-8", errors="replace") as f:
                    for line in f:
                        if not line.strip():
                            continue
                        n += 1
                        try:
                            o = json.loads(line)
                        except ValueError:
                            bad += 1
                            continue
                        if keys is None:
                            keys = list(o.keys())
                        v = o.get("timestamp_ns")
                        if isinstance(v, (int, float)):
                            ts.append(int(v))
                acc = Acc()
                arr, ok = sane(np.array(ts, dtype=np.int64))
                acc.add_times(arr, os.path.getsize(p), rows=n)
                acc.unreadable_rows = bad
                res, days = acc.result()
                res["fields"] = keys
                ev[rel(root, p)] = res
    kinds["B_spd_events_jsonl"] = ev

    # ---------- C. Binance archive 30 s bars (BTCUSDT) ----------
    acc = Acc()
    fieldset = collections.OrderedDict()
    base = os.path.join(root, "data", "binance_bars")
    other = []
    for dp, dn, fn in os.walk(base):
        dn.sort()
        for name in sorted(fn):
            p = os.path.join(dp, name)
            if not name.endswith(".parquet"):
                other.append((rel(root, p), os.path.getsize(p)))
                continue
            try:
                fields, tcol, n, t = parquet_schema_and_times(p, ["bar", "bar_ts", "ts", "timestamp", "open_time"])
            except Exception:
                acc.unreadable_files += 1
                continue
            acc.schemas[tuple(f[0] for f in fields)] += 1
            for f in fields:
                fieldset.setdefault(f[0], f[1])
            acc.add_times(t if t is not None else np.array([], dtype=np.int64), os.path.getsize(p), rows=n)
            acc.time_col = tcol
    res, days = acc.result()
    res["fields"] = [k + ":" + v for k, v in fieldset.items()]
    res["n_fields_union"] = len(fieldset)
    res["schema_variants_detail"] = sorted([[len(k), c] for k, c in acc.schemas.items()])
    res["non_parquet_files"] = other
    res["time_field"] = getattr(acc, "time_col", None)
    kinds["C_binance_archive_30s_bars_BTCUSDT"] = res

    # ---------- D. Binance USDT-perp universe: daily klines and funding (csv per market) ----------
    symbols = sorted(set(os.path.splitext(n)[0] for sub in ("klines", "funding")
                         for n in os.listdir(os.path.join(root, "data", "universe", sub)) if n.endswith(".csv")))
    mapping = {}
    k = 0
    for s in symbols:
        if s.startswith("BTC") or s.startswith("ETH") and not s.startswith("ETHFI"):
            mapping[s] = s
        else:
            k += 1
            mapping[s] = "MKT%03d" % k
    with open(os.path.join(out_dir, "market_map_unmasked.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(mapping, f, indent=1, sort_keys=True)
    for sub in ("klines", "funding"):
        acc = Acc()
        headers = collections.Counter()
        per_market = {}
        base = os.path.join(root, "data", "universe", sub)
        for name in sorted(os.listdir(base)):
            if not name.endswith(".csv"):
                continue
            p = os.path.join(base, name)
            with open(p, "r", encoding="utf-8", errors="replace") as f:
                header, ncols, types, t, bad = csv_times(f)
            headers[(tuple(header) if header else ("<no header>",), ncols)] += 1
            a1 = Acc()
            a1.add_times(t, os.path.getsize(p))
            a1.unreadable_rows = bad
            r1, d1 = a1.result()
            per_market[mapping[os.path.splitext(name)[0]]] = {
                k2: r1[k2] for k2 in ("rows", "first_day", "last_day", "days_present", "longest_gap_hours",
                                       "usual_spacing_seconds", "repeated_rows_same_time", "unreadable_rows",
                                       "days_missing_between_first_and_last")}
            acc.add_times(t, os.path.getsize(p))
            acc.unreadable_rows += bad
            acc.markets.add(name)
        res, days = acc.result()
        res["markets"] = len(acc.markets)
        res["headers"] = [[list(h[0]), h[1], c] for h, c in headers.items()]
        res["per_market"] = per_market
        res["longest_gap_note"] = "longest_gap_hours at kind level is across the union of markets; see per_market"
        res["markets_with_last_day_ge_2026-12-01"] = sum(1 for v in per_market.values() if v["last_day"] and v["last_day"] >= "2026-12-01")
        res["markets_with_ge_180_days"] = sum(1 for v in per_market.values() if v["days_present"] >= 180)
        kinds["D_universe_" + sub] = res

    # ---------- E. BTCUSDT monthly kline files 1d and 4h ----------
    for iv in ("1d", "4h"):
        acc = Acc()
        headers = collections.Counter()
        base = os.path.join(root, "data", "klines", iv)
        for name in sorted(os.listdir(base)):
            p = os.path.join(base, name)
            with open(p, "r", encoding="utf-8", errors="replace") as f:
                header, ncols, types, t, bad = csv_times(f)
            headers[(tuple(header) if header else ("<no header>",), ncols)] += 1
            acc.add_times(t, os.path.getsize(p))
            acc.unreadable_rows += bad
        res, days = acc.result()
        res["headers"] = [[list(h[0]), h[1], c] for h, c in headers.items()]
        res["repeated_rows_note"] = "rows repeated across monthly files are counted only within a file"
        kinds["E_klines_BTCUSDT_" + iv] = res

    # ---------- F. small csv files written by the live bot ----------
    small = {}
    for sub in ("data/live_market_data.csv", "data/historical/BTCUSDT-15m.csv"):
        p = os.path.join(root, sub)
        CSV_ROWS_NO_TIME[0] = 0
        with open(p, "r", encoding="utf-8", errors="replace") as f:
            header, ncols, types, t, bad = csv_times(f, require_time_header=True)
        acc = Acc()
        acc.add_times(t, os.path.getsize(p))
        acc.unreadable_rows = bad
        res, days = acc.result()
        if CSV_ROWS_NO_TIME[0]:
            res["rows"] = CSV_ROWS_NO_TIME[0]
            res["time_note"] = "no time field by header name; rows counted, no time read"
        res["header"] = header
        res["n_cols"] = ncols
        res["types_first_row"] = types
        small[sub] = res
    kinds["F_bot_csv"] = small

    # ---------- G. Binance bookDepth probe (zip, one day) ----------
    gz = {}
    p = os.path.join(root, "binance_bookdepth_probe")
    for name in sorted(os.listdir(p)):
        if not name.endswith(".zip"):
            continue
        zp = os.path.join(p, name)
        with zipfile.ZipFile(zp) as zf:
            for zi in zf.infolist():
                with zf.open(zi) as fh:
                    lines = io.TextIOWrapper(fh, encoding="utf-8", errors="replace")
                    header, ncols, types, t, bad = csv_times(lines)
                acc = Acc()
                acc.add_times(t, zi.file_size)
                acc.unreadable_rows = bad
                res, days = acc.result()
                res["header"] = header
                res["n_cols"] = ncols
                gz[rel(root, zp) + "::" + zi.filename] = res
    kinds["G_binance_bookdepth_probe"] = gz

    # ---------- H. derived files (built from A or C by the old project) ----------
    der = {}
    base = os.path.join(root, "data", "leadlag_extract")
    for prefix in ("primary_", "extended_"):
        acc = Acc()
        fieldset = collections.OrderedDict()
        for name in sorted(os.listdir(base)):
            if name.startswith(prefix) and name.endswith(".parquet"):
                fields, tcol, n, t = parquet_schema_and_times(os.path.join(base, name), ["timestamp_ns", "ts_ns", "ts", "bar", "timestamp"])
                for f in fields:
                    fieldset.setdefault(f[0], f[1])
                acc.add_times(t if t is not None else np.array([], dtype=np.int64), os.path.getsize(os.path.join(base, name)), rows=n)
        res, days = acc.result()
        res["fields"] = [k + ":" + v for k, v in fieldset.items()]
        der["data/leadlag_extract/" + prefix + "*.parquet"] = res
    for name in ("impulse_labels.parquet", "impulse_labels_v2.parquet"):
        p = os.path.join(root, name)
        fields, tcol, n, t = parquet_schema_and_times(p, ["timestamp_ns", "ts_ns", "bar", "ts", "timestamp", "t0"])
        acc = Acc()
        acc.add_times(t if t is not None else np.array([], dtype=np.int64), os.path.getsize(p), rows=n)
        res, days = acc.result()
        res["fields"] = [f[0] + ":" + f[1] for f in fields]
        res["time_field"] = tcol
        der[name] = res
    for name in ("predator_replay_full.jsonl", "predator_replay_v3.jsonl", "predator_replay_v4.jsonl"):
        p = os.path.join(root, name)
        keys = None
        n = 0
        bad = 0
        ts = []
        with open(p, "r", encoding="utf-8", errors="replace") as f:
            for line in f:
                if not line.strip():
                    continue
                n += 1
                try:
                    o = json.loads(line)
                except ValueError:
                    bad += 1
                    continue
                if keys is None:
                    keys = list(o.keys())
                v = o.get("timestamp_ns", o.get("ts_ns"))
                if isinstance(v, (int, float)):
                    ts.append(int(v))
                else:
                    v = o.get("ts_iso") or o.get("time_utc")
                    if isinstance(v, str):
                        try:
                            ts.append(int(datetime.datetime.fromisoformat(v.replace("Z", "+00:00")).timestamp() * 1e9))
                        except ValueError:
                            pass
        acc = Acc()
        arr, ok = sane(np.array(ts, dtype=np.int64))
        acc.add_times(arr, os.path.getsize(p), rows=n)
        acc.unreadable_rows = bad
        res, days = acc.result()
        res["fields"] = keys
        der[name] = res
    kinds["H_derived"] = der

    # ---------- I. other archives: member kinds only ----------
    other_arch = {}
    for name in sorted(os.listdir(root)):
        p = os.path.join(root, name)
        if name.endswith(".tar.gz"):
            exts = collections.Counter()
            try:
                with tarfile.open(p, mode="r|gz") as tf:
                    for m in tf:
                        if m.isfile():
                            exts[os.path.splitext(m.name)[1].lower() or "(none)"] += 1
            except Exception as e:
                exts["<error " + type(e).__name__ + ">"] += 1
            other_arch[name] = dict(exts)
        elif name.endswith(".zip"):
            exts = collections.Counter()
            with zipfile.ZipFile(p) as zf:
                for zi in zf.infolist():
                    if not zi.is_dir():
                        exts[os.path.splitext(zi.filename)[1].lower() or "(none)"] += 1
            other_arch[name] = dict(exts)
    kinds["I_other_archives_member_kinds"] = other_arch

    notes["csv_files_with_time_out_of_range"] = CSV_INSANE[0]
    notes["parquet_files_with_some_zero_or_unusable_time"] = len(PQ_INSANE)
    notes["rows_with_zero_or_unusable_time_all_kinds"] = BAD_TIME_ROWS[0]
    notes["bookdepth_repeats"] = "bookDepth holds one row per depth level per time; repeats of the same time are by design"
    out = {"kinds": kinds, "notes": notes}
    with open(os.path.join(out_dir, "counts.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(out, f, indent=1, sort_keys=True, default=str)
    print("written counts.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
