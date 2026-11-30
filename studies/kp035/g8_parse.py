"""KP-035, generation 8, round 1: the PARSERS and HOURLY REDUCERS of the two venues' trade files. NOT kernel code.

No network here. Every function takes bytes, or a byte-range reader given by the caller (g8_fetch with the client in
stage 2; made-up bytes in the synthetic tests). What comes out is hourly sums (per venue, instrument and hour: taker
buy size, taker sell size, taker buy count, taker sell count), counts and stamps. The caller writes the hourly sums
under _build/kp035/ (git-ignored) and never prints them; no price or size value is printed by this module.

The two venues (PLAN version 1, "The data rules"):
- HTX, coin-margined perpetual swaps BTC-USD and ETH-USD: one zip per day, one CSV inside, no header, columns
  id, ts, price, amount, [quantity,] direction (the repository's table; the quantity column was added to the
  venue's interface on 2021-02-03, so a file may have 5 or 6 columns: the stamp is read from the 2nd, the size from
  the 4th, the side from the LAST). ts in milliseconds UTC; amount in CONTRACTS; direction "buy" or "sell" = the
  taker's side. The file dated D holds 16:00 UTC of D - 1 to 16:00 UTC of D; a row outside its own file's window is
  dropped and counted (so that no hour is ever counted from two files).
- Kraken, spot XBT/USD and ETH/USD: one CSV per pair inside ONE whole-history zip split into 14 raw parts; a header
  row "timestamp,price,volume,type,order_type,misc,trade_id"; stamps in seconds since 1970 with a fraction; volume
  in the BASE coin; type "b" or "s" = the taker's side; rows ordered by stamp. The pair's file is read as a stream
  from its local header and the reading STOPS at the first row stamped at or after 2022-07-01 00:00 UTC: rows past
  the ceiling are never kept, only the ones decoded in the last piece (at most one piece of text) are counted.
"""
from __future__ import annotations

import bz2
import hashlib
import io
import json
import re
import struct
import zipfile
import zlib
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation

import numpy as np
import pandas as pd

UTC = timezone.utc
FLOOR = datetime(2019, 11, 1, tzinfo=UTC)            # nothing before it is kept (the two months before DEV: warm-up)
CEIL = datetime(2022, 7, 1, tzinfo=UTC)              # EXCLUSIVE: a row stamped at or after it is dropped at the door
FLOOR_MS = int(FLOOR.timestamp() * 1000)
CEIL_MS = int(CEIL.timestamp() * 1000)
FLOOR_S = FLOOR_MS // 1000
CEIL_S = CEIL_MS // 1000
HOUR_MS = 3_600_000
N_HOURS = (CEIL_MS - FLOOR_MS) // HOUR_MS            # 23,352 hours: 2019-11-01 00:00 .. 2022-06-30 23:00
N_DAYS = N_HOURS // 24                               # 973 days
DEV_LAST_DAY = date(2022, 6, 30)
HTX_FIRST_ALLOWED = date(2019, 11, 2)                # its window starts 2019-11-01 16:00, at or after the floor
DOOR_FIRST, DOOR_LAST = date(2020, 7, 1), date(2022, 6, 30)   # R3, counted at the door (730 days)
DOOR_MAX_MISSING_SHARE = 0.05
DOOR_MAX_GAP_DAYS = 14

HTX_SYMBOLS = {"BTC": "BTC-USD", "ETH": "ETH-USD"}
HTX_BASE = "https://www.htx.com/data/data/trades/swap/daily"
HTX_SUFFIX = {"zip": ".zip", "checksum": ".CHECKSUM", "checksum_zip": ".zip.CHECKSUM"}
HTX_MAX_ZIP = 64 * 1024 * 1024
HTX_MAX_CSV = 512 * 1024 * 1024
BAD_SHARE_MAX = 0.01                                 # a file with more than 1% bad lines is treated as missing

KRAKEN_URL = "https://assets.kraken.com/marketing/institutions/Kraken_Trades_Full.zip.part{:02d}"
KRAKEN_PART_SIZES = (2_097_152_000,) * 13 + (1_253_291_234,)   # by their headers in KP-035's stage of facts
KRAKEN_TAIL = 65_557                                 # the largest end-of-central-directory record with its comment
KRAKEN_SEG = 268_435_456                             # bytes per ranged request of a pair's file (256 MiB)
KRAKEN_PIECE = 1 << 20                               # bytes of decoded text handed to the reducer at a time
KRAKEN_COLS = ("timestamp", "price", "volume", "type", "order_type", "misc", "trade_id")
KRAKEN_NAMES = {"BTC": ("XBTUSD", "XXBTZUSD", "BTCUSD", "XBT_USD", "BTC_USD", "XBT-USD", "BTC-USD"),
                "ETH": ("ETHUSD", "XETHZUSD", "ETH_USD", "ETH-USD")}
KRAKEN_API_PAIRS = {"BTC": "XBTUSD", "ETH": "ETHUSD"}
# the revision check's sample (fixed now): per pair, the interface's page of 1,000 trades from each of these times,
# against the archive's rows of the 2 hours from the same time
KRAKEN_SAMPLE = tuple(int(datetime(y, m, 15, 12, tzinfo=UTC).timestamp()) for y, m in
                      ((2020, 7), (2020, 10), (2021, 1), (2021, 4), (2021, 7), (2021, 10), (2022, 1), (2022, 3),
                       (2022, 5), (2022, 6)))
KRAKEN_SAMPLE_SPAN = 7200
TIME_TOL_US = 1000                                   # stamps of the same trade from the two routes: within 1 ms

EOCD_SIG, Z64_LOC_SIG, Z64_EOCD_SIG = 0x06054B50, 0x07064B50, 0x06064B50
CDH_SIG, LFH_SIG = 0x02014B50, 0x04034B50


class CeilingError(ValueError):
    """A request or a file that the ceiling (2022-06-30) forbids."""


class Stop(Exception):
    """Raised by a stream handler to end a request at once (the client closes the connection)."""
    stop_stream = True


def iso_ms(t) -> str | None:
    if t is None:
        return None
    return datetime.fromtimestamp(int(t) / 1000.0, tz=UTC).strftime("%Y-%m-%dT%H:%M:%S.%fZ")


def iso_s(t) -> str | None:
    if t is None:
        return None
    return datetime.fromtimestamp(float(t), tz=UTC).strftime("%Y-%m-%dT%H:%M:%S.%fZ")


def hour_iso(i: int) -> str:
    return (FLOOR + timedelta(hours=int(i))).strftime("%Y-%m-%dT%H:00:00Z")


def day_of_index(i: int) -> date:
    return (FLOOR + timedelta(days=int(i))).date()


# ---------------------------------------------------------------- HTX
def htx_window_ms(day: date) -> tuple:
    """The file dated `day` holds 16:00 UTC of day - 1 to 16:00 UTC of day (a day of UTC+8)."""
    end = datetime(day.year, day.month, day.day, 16, tzinfo=UTC)
    return int((end - timedelta(days=1)).timestamp() * 1000), int(end.timestamp() * 1000)


def htx_url(sym: str, day: date, what: str = "zip") -> str:
    if sym not in HTX_SYMBOLS.values():
        raise ValueError(f"not an instrument of this study: {sym}")
    if day > DEV_LAST_DAY:
        raise CeilingError(f"an HTX file dated after 2022-06-30: {day}")
    if day < HTX_FIRST_ALLOWED:
        raise ValueError(f"an HTX file dated before 2019-11-02: {day}")
    return f"{HTX_BASE}/{sym}/{sym}-trades-{day.isoformat()}{HTX_SUFFIX[what]}"


HEX64 = re.compile(rb"(?<![0-9a-fA-F])([0-9a-fA-F]{64})(?![0-9a-fA-F])")


def parse_checksum(body: bytes | None) -> str | None:
    """The sha256 in a checksum file ("<hex>  <name>"), lower case; None when there is none."""
    if not body:
        return None
    m = HEX64.search(body)
    return m.group(1).decode("ascii").lower() if m else None


def _nonblank_lines(text: bytes) -> int:
    return sum(1 for ln in text.split(b"\n") if ln.strip())


def _isnum(b: bytes) -> bool:
    try:
        float(b.strip())
        return True
    except ValueError:
        return False


class HtxFile:
    """Chunk handler of one HTX daily zip: the bytes are hashed as they arrive and held IN MEMORY only (never written
    to disk), then reduced by result() and discarded."""

    def __init__(self, sym: str, day: date):
        self.sym, self.day = sym, day
        self.reset()

    def reset(self):
        self.buf = io.BytesIO()
        self.sha = hashlib.sha256()
        self.md5 = hashlib.md5()
        self.n = 0

    def __call__(self, chunk: bytes):
        self.n += len(chunk)
        if self.n > HTX_MAX_ZIP:
            raise ValueError("an HTX daily file larger than 64 MB")
        self.sha.update(chunk)
        self.md5.update(chunk)
        self.buf.write(chunk)

    def result(self) -> dict:
        data = self.buf.getvalue()
        self.buf = io.BytesIO()
        out = reduce_htx_zip(data, self.sym, self.day)
        out.update(bytes=self.n, sha256=self.sha.hexdigest(), md5=self.md5.hexdigest())
        return out


def reduce_htx_zip(data: bytes, sym: str, day: date) -> dict:
    out = {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest(), "md5": hashlib.md5(data).hexdigest()}
    try:
        zf = zipfile.ZipFile(io.BytesIO(data))
        names = zf.namelist()
    except (zipfile.BadZipFile, OSError, ValueError) as e:
        return dict(out, outcome="unreadable", why=f"not a zip: {type(e).__name__}")
    csvs = [n for n in names if n.lower().endswith(".csv")]
    if len(csvs) != 1:
        return dict(out, outcome="unreadable", why=f"{len(csvs)} csv entries among {len(names)}")
    name = csvs[0]
    info = zf.getinfo(name)
    if info.file_size > HTX_MAX_CSV:
        return dict(out, outcome="unreadable", why="csv larger than 512 MB")
    try:
        text = zf.read(name)                      # zipfile checks the entry's CRC-32 at its end
    except (zipfile.BadZipFile, zlib.error, OSError, EOFError, NotImplementedError) as e:
        return dict(out, outcome="unreadable", why=f"entry unreadable or CRC mismatch: {type(e).__name__}")
    out["entry"] = name
    out["entry_name_expected"] = name.replace("\\", "/").split("/")[-1] == f"{sym}-trades-{day.isoformat()}.csv"
    out.update(reduce_htx_csv(text, day))
    return out


def reduce_htx_csv(text: bytes, day: date) -> dict:
    """Hourly sums of one HTX daily CSV (rows inside the file's own window and before the ceiling only)."""
    nonblank = _nonblank_lines(text)
    if nonblank == 0:
        return {"outcome": "empty", "rows": 0, "rows_kept": 0, "hours": []}
    first = text.lstrip(b"\r\n").split(b"\n", 1)[0].strip(b"\r")
    ncol = first.count(b",") + 1
    header = not _isnum(first.split(b",")[0])
    if ncol not in (5, 6):
        return {"outcome": "unreadable", "why": f"{ncol} columns", "rows": nonblank, "rows_kept": 0, "hours": []}
    df = pd.read_csv(io.BytesIO(text), header=None, names=list(range(ncol)), usecols=[1, 3, ncol - 1], dtype=str,
                     skiprows=1 if header else 0, keep_default_na=False, on_bad_lines="skip", engine="c")
    rows = int(len(df))
    skipped = nonblank - (1 if header else 0) - rows
    ts = pd.to_numeric(df[1], errors="coerce").to_numpy(dtype=np.float64)
    amt = pd.to_numeric(df[3], errors="coerce").to_numpy(dtype=np.float64)
    side = df[ncol - 1].astype(str).str.strip().str.lower().to_numpy()
    isb, iss = side == "buy", side == "sell"
    valid = np.isfinite(ts) & np.isfinite(amt) & (amt > 0) & (isb | iss) & (ts == np.floor(ts))
    t = np.where(valid, ts, 0.0).astype(np.int64)
    lo, hi = htx_window_ms(day)
    past = valid & (t >= CEIL_MS)
    inside = valid & ~past & (t >= lo) & (t < hi) & (t >= FLOOR_MS)
    outside = valid & ~past & ~inside
    bad = rows - int(valid.sum())
    bad_share = (bad + max(skipped, 0)) / float(max(nonblank, 1))
    k = inside
    h0 = (max(lo, FLOOR_MS) - FLOOR_MS) // HOUR_MS
    h1 = (min(hi, CEIL_MS) - FLOOR_MS) // HOUR_MS
    hours = []
    if k.any():
        hk = (t[k] - FLOOR_MS) // HOUR_MS - h0
        n = int(h1 - h0)
        a = amt[k]
        bb, ss = isb[k], iss[k]
        buy = np.bincount(hk, weights=np.where(bb, a, 0.0), minlength=n)
        sell = np.bincount(hk, weights=np.where(ss, a, 0.0), minlength=n)
        nbuy = np.bincount(hk, weights=bb.astype(np.float64), minlength=n).astype(np.int64)
        nsell = np.bincount(hk, weights=ss.astype(np.float64), minlength=n).astype(np.int64)
        hours = [(int(h0 + j), float(buy[j]), float(sell[j]), int(nbuy[j]), int(nsell[j])) for j in range(n)]
    tv = t[valid]
    res = {"rows": rows, "rows_kept": int(k.sum()), "bad_rows": bad, "skipped_lines": int(max(skipped, 0)),
           "outside_window": int(outside.sum()), "past_ceiling": int(past.sum()),
           "out_of_order": int((np.diff(tv) < 0).sum()) if len(tv) > 1 else 0, "ncol": ncol, "header": bool(header),
           "first": iso_ms(t[k].min()) if k.any() else None, "last": iso_ms(t[k].max()) if k.any() else None,
           "hours": hours, "window_hours": [int(h0), int(h1)]}
    if bad_share > BAD_SHARE_MAX:
        res["outcome"] = "unreadable"
        res["why"] = f"bad lines {bad_share:.4f} of the file"
    elif not k.any():
        res["outcome"] = "empty"
    else:
        res["outcome"] = "kept"
    return res


# ---------------------------------------------------------------- Kraken: the whole-history archive
def part_starts(sizes=KRAKEN_PART_SIZES) -> list:
    out, s = [], 0
    for z in sizes:
        out.append(s)
        s += z
    return out


def archive_size(sizes=KRAKEN_PART_SIZES) -> int:
    return int(sum(sizes))


def split_range(first: int, last: int, sizes=KRAKEN_PART_SIZES) -> list:
    """A range of the joined archive [first, last] as (part, local first, local last) pieces, in order."""
    if first < 0 or last < first or last >= archive_size(sizes):
        raise ValueError(f"range outside the archive: {first}..{last}")
    out = []
    starts = part_starts(sizes)
    for p, (s, z) in enumerate(zip(starts, sizes)):
        a, b = max(first, s), min(last, s + z - 1)
        if a <= b:
            out.append((p, a - s, b - s))
    return out


def read_global(read_range, first: int, n: int, sizes=KRAKEN_PART_SIZES) -> bytes:
    """n bytes of the joined archive from `first` (small reads only: directory records)."""
    buf = bytearray()
    for p, a, b in split_range(first, first + n - 1, sizes):
        got = bytearray()
        st = read_range(p, a, b, got.extend)
        if st.get("status") != 206 or len(got) != b - a + 1:
            raise ValueError(f"a directory read failed: part {p} {a}..{b}: {st}")
        buf += got
    return bytes(buf)


def find_eocd(tail: bytes) -> int:
    for i in range(len(tail) - 22, -1, -1):
        if struct.unpack_from("<I", tail, i)[0] == EOCD_SIG:
            clen = struct.unpack_from("<H", tail, i + 20)[0]
            if i + 22 + clen == len(tail):
                return i
    raise ValueError("no end-of-central-directory record in the tail")


def directory_location(read_range, sizes=KRAKEN_PART_SIZES) -> dict:
    """Reads the archive's tail (one ranged request on the last part) and, if it is a ZIP64 archive, its ZIP64
    records: where the central directory is and how many entries it holds."""
    last = len(sizes) - 1
    n = min(KRAKEN_TAIL, sizes[last])
    tail_first_local = sizes[last] - n
    got = bytearray()
    st = read_range(last, tail_first_local, sizes[last] - 1, got.extend)
    if st.get("status") != 206 or len(got) != n:
        raise ValueError(f"the tail read failed: {st}")
    tail = bytes(got)
    tail_first = part_starts(sizes)[last] + tail_first_local
    i = find_eocd(tail)
    _, disk, cd_disk, n_disk, n_total, cd_size, cd_off, _ = struct.unpack_from("<IHHHHIIH", tail, i)
    zip64 = n_total == 0xFFFF or cd_size == 0xFFFFFFFF or cd_off == 0xFFFFFFFF or n_disk == 0xFFFF
    if zip64:
        j = i - 20
        loc = tail[j:j + 20] if j >= 0 else read_global(read_range, tail_first + j, 20, sizes)
        sig, z64_disk, z64_off, ndisks = struct.unpack("<IIQI", loc)
        if sig != Z64_LOC_SIG or ndisks not in (0, 1) or z64_disk != 0:
            raise ValueError("a ZIP64 locator that is missing or names other disks")
        k = z64_off - tail_first
        rec = tail[k:k + 56] if 0 <= k and k + 56 <= len(tail) else read_global(read_range, z64_off, 56, sizes)
        sig, _, _, _, d1, d2, n_disk, n_total, cd_size, cd_off = struct.unpack("<IQHHIIQQQQ", rec)
        if sig != Z64_EOCD_SIG or d1 != 0 or d2 != 0:
            raise ValueError("a ZIP64 end record that is missing or names other disks")
    elif disk != 0 or cd_disk != 0:
        raise ValueError("an archive that names other disks")
    return {"zip64": bool(zip64), "entries": int(n_total), "cd_offset": int(cd_off), "cd_size": int(cd_size),
            "tail_first": int(tail_first), "tail": tail}


def parse_central_directory(cd: bytes, n_expected: int) -> list:
    """Entry records: name, flags, method, local header offset, compressed size (in memory only; the caller keeps
    the names count and the two chosen entries)."""
    out, p = [], 0
    while p + 46 <= len(cd) and struct.unpack_from("<I", cd, p)[0] == CDH_SIG:
        (_, _, _, flags, method, _, _, _, csize, usize, fnlen, exlen, cmlen, disk, _, _,
         off) = struct.unpack_from("<IHHHHHHIIIHHHHHII", cd, p)
        name_b = cd[p + 46:p + 46 + fnlen]
        extra = cd[p + 46 + fnlen:p + 46 + fnlen + exlen]
        name = name_b.decode("utf-8" if flags & 0x800 else "cp437")
        q = 0
        while q + 4 <= len(extra):
            hid, hsz = struct.unpack_from("<HH", extra, q)
            body = extra[q + 4:q + 4 + hsz]
            if hid == 0x0001:
                r = 0
                if usize == 0xFFFFFFFF:
                    usize = struct.unpack_from("<Q", body, r)[0]
                    r += 8
                if csize == 0xFFFFFFFF:
                    csize = struct.unpack_from("<Q", body, r)[0]
                    r += 8
                if off == 0xFFFFFFFF:
                    off = struct.unpack_from("<Q", body, r)[0]
                    r += 8
                if disk == 0xFFFF:
                    disk = struct.unpack_from("<I", body, r)[0]
            q += 4 + hsz
        out.append({"name": name, "flags": int(flags), "method": int(method), "offset": int(off),
                    "csize": int(csize), "disk": int(disk)})
        p += 46 + fnlen + exlen + cmlen
    if len(out) != n_expected:
        raise ValueError(f"central directory: {len(out)} entries read, {n_expected} announced")
    if any(e["disk"] != 0 for e in out):
        raise ValueError("an entry on another disk")
    return out


def read_directory(read_range, sizes=KRAKEN_PART_SIZES) -> dict:
    loc = directory_location(read_range, sizes)
    k = loc["cd_offset"] - loc["tail_first"]
    if 0 <= k and k + loc["cd_size"] <= len(loc["tail"]):
        cd = loc["tail"][k:k + loc["cd_size"]]                       # already in the tail: no further request
    else:
        cd = read_global(read_range, loc["cd_offset"], loc["cd_size"], sizes)
    entries = parse_central_directory(cd, loc["entries"])
    return {"zip64": loc["zip64"], "entries": entries, "cd_offset": loc["cd_offset"], "cd_size": loc["cd_size"]}


class EntryChoiceError(ValueError):
    pass


def _base(name: str) -> str | None:
    b = name.replace("\\", "/").split("/")[-1]
    return b[:-4].upper() if b.lower().endswith(".csv") else None


def choose_entries(entries: list) -> dict:
    """{coin: entry} by the fixed name rule; exactly one entry per coin, else EntryChoiceError naming the candidates
    (names that hold the coin's token and USD; names only)."""
    out = {}
    for coin, names in KRAKEN_NAMES.items():
        hits = [e for e in entries if _base(e["name"]) in names]
        if len(hits) != 1:
            tok = ("XBT", "BTC") if coin == "BTC" else ("ETH",)
            cand = sorted(e["name"] for e in entries if _base(e["name"]) and "USD" in _base(e["name"])
                          and any(t in _base(e["name"]) for t in tok))
            raise EntryChoiceError(f"{coin}: {len(hits)} entries match the name rule; candidates {cand[:40]}")
        out[coin] = hits[0]
    return out


def entry_end(entries: list, entry: dict, cd_offset: int) -> int:
    """The first byte after the entry's data: the next entry's local header, or the central directory."""
    nxt = [e["offset"] for e in entries if e["offset"] > entry["offset"]]
    return min(nxt + [cd_offset])


class EntryStream:
    """The bytes of one archive entry from its local header on (fed across ranged requests): the header is checked
    against the directory, the data decompressed in pieces of at most `piece` bytes of text, complete lines handed to
    the reducer. Raises Stop as soon as the reducer has met the ceiling; at the end of the compressed data the last
    partial line is handed over and the reducer told."""

    def __init__(self, entry: dict, reducer, piece: int = KRAKEN_PIECE):
        self.entry, self.red, self.piece = entry, reducer, piece
        self.state, self.hdr = "header", b""
        self.dec, self.tail, self.done, self.stopped = None, b"", False, False
        self.taken = 0
        self.bytes_fed = 0

    def feed(self, chunk: bytes):
        if self.done:
            raise Stop()
        self.bytes_fed += len(chunk)
        if self.state == "header":
            self.hdr += chunk
            if len(self.hdr) < 30:
                return
            sig, _, flags, method, _, _, _, _, _, fnlen, exlen = struct.unpack_from("<IHHHHHIIIHH", self.hdr, 0)
            if len(self.hdr) < 30 + fnlen + exlen:
                return
            if sig != LFH_SIG:
                raise ValueError("no local file header at the entry's offset")
            name = self.hdr[30:30 + fnlen].decode("utf-8" if flags & 0x800 else "cp437")
            if name != self.entry["name"] or method != self.entry["method"]:
                raise ValueError("the local header does not match the central directory")
            if flags & 0x1:
                raise ValueError("an encrypted entry")
            if method == 8:
                self.dec = zlib.decompressobj(-15)
            elif method == 12:
                self.dec = bz2.BZ2Decompressor()
            elif method != 0:
                raise ValueError(f"compression method {method} is not handled (8, 12 and 0 are)")
            chunk = self.hdr[30 + fnlen + exlen:]
            self.hdr = b""
            self.state = "data"
        if chunk:
            self._data(chunk)
        if self.stopped:
            self.done = True
            raise Stop()

    def _data(self, data: bytes):
        m = self.entry["method"]
        if m == 8:
            inp = data
            while True:
                out = self.dec.decompress(inp, self.piece)
                if out:
                    self._text(out)
                inp = self.dec.unconsumed_tail
                if self.stopped or self.dec.eof:
                    break
                if not inp and len(out) < self.piece:
                    break
            if self.dec.eof and not self.stopped:
                self._end()
        elif m == 12:
            out = self.dec.decompress(data, self.piece)
            while True:
                if out:
                    self._text(out)
                if self.stopped or self.dec.eof or self.dec.needs_input:
                    break
                out = self.dec.decompress(b"", self.piece)
            if self.dec.eof and not self.stopped:
                self._end()
        else:
            need = self.entry["csize"] - self.taken
            part = data[:need]
            self.taken += len(part)
            for i in range(0, len(part), self.piece):
                self._text(part[i:i + self.piece])
                if self.stopped:
                    break
            if self.taken >= self.entry["csize"] and not self.stopped:
                self._end()

    def _text(self, b: bytes):
        s = self.tail + b
        j = s.rfind(b"\n")
        if j < 0:
            self.tail = s
            return
        self.tail = s[j + 1:]
        if self.red.lines(s[:j + 1]) == "stop":
            self.stopped = True

    def _end(self):
        if self.tail.strip():
            if self.red.lines(self.tail + b"\n") == "stop":
                self.stopped = True
        self.tail = b""
        self.red.end_of_file()
        self.done = True


def stream_entry(read_range, entry: dict, end: int, reducer, seg: int = KRAKEN_SEG, sizes=KRAKEN_PART_SIZES,
                 retries: int = 2, piece: int = KRAKEN_PIECE) -> dict:
    """Ranged requests of at most `seg` bytes from the entry's local header on, never past `end`, each split at the
    parts' boundaries; a request cut short by a network failure is resumed from the next byte (at most `retries`
    times per piece); the stream ends at the ceiling (the reducer) or at the end of the compressed data."""
    es = EntryStream(entry, reducer, piece)
    pos, requests, resumed, sha = entry["offset"], 0, 0, hashlib.sha256()
    ranges = []

    def handler(b):
        sha.update(b)
        es.feed(b)

    while pos < end and not es.done:
        last = min(pos + seg, end) - 1
        for p, a, b in split_range(pos, last, sizes):
            got_total, tries = 0, 0
            while True:
                st = read_range(p, a + got_total, b, handler)
                requests += 1
                ranges.append((p, a + got_total, b))
                got_total += int(st.get("bytes") or 0)
                if st.get("stopped") or es.done:
                    break
                if st.get("status") == 206 and a + got_total > b:
                    break
                if st.get("status") not in (206, None) or tries >= retries:
                    raise ValueError(f"a ranged read failed: part {p} {a}..{b}: {st}")
                tries += 1
                resumed += 1
            if es.done:
                break
        pos = last + 1
    if not es.done:
        raise ValueError("the entry ended before the ceiling or the end of its compressed data was seen")
    return {"requests": requests, "resumed": resumed, "bytes_read": es.bytes_fed, "sha256_of_bytes_read": sha.hexdigest(),
            "ranges": ranges}


def _norm_dec(x) -> str:
    try:
        return str(Decimal(str(x).strip()).normalize())
    except (InvalidOperation, ValueError):
        return "?"


def kraken_hash(trade_id, side, otype, price, volume, misc) -> str:
    """A 16-hex digest of one trade (id, side, order type, price, size, misc), the numbers normalised: the revision
    check compares digests, so no price or size value is ever kept."""
    s = f"{int(str(trade_id).strip())}|{str(side).strip()}|{str(otype).strip()}|{_norm_dec(price)}|{_norm_dec(volume)}|" \
        f"{str(misc).strip()}"
    return hashlib.sha256(s.encode("utf-8")).hexdigest()[:16]


class KrakenReducer:
    """Hourly sums of one Kraken pair's CSV, fed with blocks of complete lines in order. Stops at the first row
    stamped at or after the ceiling; counts rows before the floor (not kept), bad rows, rows out of order; marks the
    UTC days with at least one kept row; keeps the revision sample's digests."""

    def __init__(self, sample_starts=KRAKEN_SAMPLE, span=KRAKEN_SAMPLE_SPAN):
        self.header_ok = None
        self.rows_read = self.kept = self.before_floor = self.past_ceiling_seen = self.bad = self.out_of_order = 0
        self.last_ts = -np.inf
        self.first = self.last = None
        self.buy = np.zeros(N_HOURS)
        self.sell = np.zeros(N_HOURS)
        self.nbuy = np.zeros(N_HOURS, dtype=np.int64)
        self.nsell = np.zeros(N_HOURS, dtype=np.int64)
        self.days = np.zeros(N_DAYS, dtype=bool)
        self.reached_ceiling = False
        self.eof = False
        self.order_types = {}
        self.span = span
        self.samples = {int(w): {} for w in sample_starts}

    def lines(self, block: bytes):
        if self.reached_ceiling:
            return "stop"
        if self.header_ok is None:
            block = block.lstrip(b"\r\n")
            first, _, rest = block.partition(b"\n")
            h = tuple(x.strip().lower() for x in first.decode("ascii", "replace").strip("\r").split(","))
            if h != KRAKEN_COLS:
                raise ValueError(f"unexpected header: {h}")
            self.header_ok = True
            block = rest
        if not block.strip():
            return None
        nonblank = _nonblank_lines(block)
        df = pd.read_csv(io.BytesIO(block), header=None, names=list(KRAKEN_COLS), dtype=str, keep_default_na=False,
                         on_bad_lines="skip", engine="c")
        skipped = max(nonblank - len(df), 0)
        ts = pd.to_numeric(df["timestamp"], errors="coerce").to_numpy(dtype=np.float64)
        vol = pd.to_numeric(df["volume"], errors="coerce").to_numpy(dtype=np.float64)
        typ = df["type"].astype(str).str.strip().to_numpy()
        isb, iss = typ == "b", typ == "s"
        valid = np.isfinite(ts) & np.isfinite(vol) & (vol > 0) & (isb | iss)
        pc = np.nonzero(valid & (ts >= CEIL_S))[0]
        stop = int(pc[0]) if len(pc) else len(df)
        if len(pc):
            self.past_ceiling_seen += len(df) - stop
            self.reached_ceiling = True
            skipped = 0                                  # lines after the ceiling row are not looked at
        self.bad += skipped
        v, t, w = valid[:stop], ts[:stop], vol[:stop]
        self.rows_read += stop
        self.bad += int((~v).sum())
        tv = t[v]
        if len(tv):
            self.out_of_order += int((np.diff(np.r_[self.last_ts, tv]) < 0).sum())
            self.last_ts = float(tv[-1])
        self.before_floor += int((v & (t < FLOOR_S)).sum())
        k = v & (t >= FLOOR_S)
        if k.any():
            tk = t[k]
            h = ((tk - FLOOR_S) // 3600).astype(np.int64)
            bk, sk = isb[:stop][k], iss[:stop][k]
            wk = w[k]
            self.buy += np.bincount(h, weights=np.where(bk, wk, 0.0), minlength=N_HOURS)
            self.sell += np.bincount(h, weights=np.where(sk, wk, 0.0), minlength=N_HOURS)
            self.nbuy += np.bincount(h, weights=bk.astype(np.float64), minlength=N_HOURS).astype(np.int64)
            self.nsell += np.bincount(h, weights=sk.astype(np.float64), minlength=N_HOURS).astype(np.int64)
            self.days[((tk - FLOOR_S) // 86400).astype(np.int64)] = True
            self.kept += int(k.sum())
            lo, hi = float(tk.min()), float(tk.max())
            self.first = lo if self.first is None else min(self.first, lo)
            self.last = hi if self.last is None else max(self.last, hi)
            ot = df["order_type"].astype(str).str.strip().to_numpy()[:stop][k]
            for key, cnt in zip(*np.unique(ot, return_counts=True)):
                self.order_types[str(key)] = self.order_types.get(str(key), 0) + int(cnt)
            for w0, store in self.samples.items():
                m = k & (t >= w0) & (t < w0 + self.span)
                if m.any():
                    sub = df.iloc[:stop][m]
                    for row in sub.itertuples(index=False):
                        try:
                            store[int(row.trade_id)] = [int(round(float(row.timestamp) * 1e6)),
                                                        kraken_hash(row.trade_id, row.type, row.order_type, row.price,
                                                                    row.volume, row.misc)]
                        except ValueError:
                            store.setdefault(-1, [0, "bad trade id"])
        return "stop" if self.reached_ceiling else None

    def end_of_file(self):
        self.eof = True

    def summary(self) -> dict:
        return {"header_ok": bool(self.header_ok), "rows_read_before_ceiling": int(self.rows_read),
                "rows_kept": int(self.kept), "rows_before_floor": int(self.before_floor),
                "rows_past_ceiling_seen_and_dropped": int(self.past_ceiling_seen), "bad_rows": int(self.bad),
                "out_of_order": int(self.out_of_order), "first": iso_s(self.first), "last": iso_s(self.last),
                "reached_ceiling": bool(self.reached_ceiling), "end_of_file_before_ceiling": bool(self.eof),
                "order_type_counts": dict(sorted(self.order_types.items())),
                "days_with_trades": int(self.days.sum()),
                "sample_trades": {str(k): len(v) for k, v in self.samples.items()}}


def kraken_page(body: bytes) -> dict:
    """One page of Kraken's public Trades interface: (trade id, stamp in microseconds, digest) of every row before
    the ceiling; rows at or after it are dropped and counted. No price or size value is kept."""
    d = json.loads(body.decode("utf-8"))
    if d.get("error"):
        return {"api_error": [str(x)[:100] for x in d["error"]], "rows": []}
    res = d.get("result") or {}
    keys = [k for k in res if k != "last"]
    rows = res[keys[0]] if keys else []
    out, past = [], 0
    for r in rows:
        t = float(r[2])
        if t >= CEIL_S:
            past += 1
            continue
        out.append((int(r[6]), int(round(t * 1e6)), kraken_hash(r[6], r[3], r[4], r[0], r[1], r[5])))
    return {"rows": out, "past_ceiling_dropped": past, "pair_key": keys[0] if keys else None}


def compare_kraken_page(page_rows: list, window: dict, w0: int, span: int = KRAKEN_SAMPLE_SPAN) -> dict:
    """The interface's rows against the archive's digests of the same window (by trade id): equal, digest differs,
    stamp differs by more than 1 ms, absent from the archive; and archive trades inside the page's span absent from
    the page. Rows of the page after the window's end are counted apart (not compared)."""
    arch = {int(k): v for k, v in window.items()}
    eq = hdiff = tdiff = absent = beyond = 0
    ids = set()
    ts = []
    for tid, tus, hsh in page_rows:
        if tus >= (w0 + span) * 1_000_000:
            beyond += 1
            continue
        ids.add(tid)
        ts.append(tus)
        a = arch.get(tid)
        if a is None:
            absent += 1
        elif a[1] != hsh:
            hdiff += 1
        elif abs(a[0] - tus) > TIME_TOL_US:
            tdiff += 1
        else:
            eq += 1
    arch_only = 0
    if ts:
        lo, hi = min(ts), max(ts)
        arch_only = sum(1 for tid, v in arch.items() if lo <= v[0] < hi and tid not in ids)
    differ = hdiff + tdiff + absent + arch_only
    return {"compared": eq + hdiff + tdiff + absent, "equal": eq, "digest_differs": hdiff, "stamp_differs": tdiff,
            "absent_from_archive": absent, "archive_only_inside_page_span": arch_only, "page_rows_after_window": beyond,
            "differ": differ}


# ---------------------------------------------------------------- R3, counted at the door
def door(days_present, first: date = DOOR_FIRST, last: date = DOOR_LAST) -> dict:
    n = (last - first).days + 1
    present = set(days_present)
    miss = [first + timedelta(days=i) not in present for i in range(n)]
    longest = run = 0
    for m in miss:
        run = run + 1 if m else 0
        longest = max(longest, run)
    nm = int(sum(miss))
    share = nm / float(n)
    return {"days": n, "present": n - nm, "missing": nm, "missing_share": share, "longest_gap_days": int(longest),
            "in": bool(share <= DOOR_MAX_MISSING_SHARE and longest <= DOOR_MAX_GAP_DAYS)}
