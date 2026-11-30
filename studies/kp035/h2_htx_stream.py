"""KP-035 stage 0, step 4 (R4): ONE HTX daily trades file inside DEV read as a STREAM through the one client.
The zip is parsed as it arrives (first entry; local header, then deflate or stored), the CSV lines are counted in
memory and discarded. Kept ONLY: rows, first and last time stamps (and min/max), the unit of the stamp, per column
the count of values present, the set of values of the direction column (only if they are words), the header if
any, bytes and seconds of the download. No price or size value is printed, kept or looked at.
Writes facts/htx_file_facts.json.

    python -I -B h2_htx_stream.py <kind> <symbol> <YYYY-MM-DD> [<fallback YYYY-MM-DD>]
"""
from __future__ import annotations

import json
import re
import struct
import sys
import zlib
from datetime import date, datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import s0_client as S  # noqa: E402

BASE = "https://www.htx.com/data/data/trades"
WORD = re.compile(r"^[A-Za-z_]{1,12}$")
NUM = re.compile(r"^-?\d+(\.\d+)?([eE][-+]?\d+)?$")


class ZipCsvStream:
    def __init__(self):
        self.reset()

    def reset(self):
        self.buf = b""
        self.state = "header"
        self.method = None
        self.csize = None
        self.taken = 0
        self.dec = None
        self.text_tail = ""
        self.entry_name = None
        self.done = False
        self.header = None
        self.rows = 0
        self.ncols = set()
        self.present = {}
        self.ts_idx = None
        self.dir_idx = None
        self.first_ts = self.last_ts = self.min_ts = self.max_ts = None
        self.dir_values = set()
        self.dir_nonword = 0
        self.ts_out_of_order = 0

    def __call__(self, chunk: bytes):
        if self.done:
            return
        self.buf += chunk
        if self.state == "header":
            if len(self.buf) < 30:
                return
            sig, ver, flags, method, _t, _d, _crc, csize, _usize, fnlen, exlen = struct.unpack("<IHHHHHIIIHH",
                                                                                               self.buf[:30])
            if sig != 0x04034B50:
                raise SystemExit("not a zip local file header")
            if len(self.buf) < 30 + fnlen + exlen:
                return
            self.entry_name = self.buf[30:30 + fnlen].decode("utf-8", "replace")
            self.method, self.csize = method, csize
            self.flags = flags
            self.buf = self.buf[30 + fnlen + exlen:]
            if method == 8:
                self.dec = zlib.decompressobj(-15)
            elif method != 0:
                raise SystemExit(f"zip method {method} not handled")
            self.state = "data"
        if self.state == "data":
            data, self.buf = self.buf, b""
            if self.method == 8:
                out = self.dec.decompress(data)
                self._text(out)
                if self.dec.eof:
                    self._text(b"", final=True)
                    self.done = True
            else:
                need = self.csize - self.taken
                part = data[:need]
                self.taken += len(part)
                self._text(part)
                if self.taken >= self.csize:
                    self._text(b"", final=True)
                    self.done = True

    def _text(self, b: bytes, final=False):
        s = self.text_tail + b.decode("utf-8", "replace")
        lines = s.split("\n")
        self.text_tail = "" if final else lines.pop()
        for line in lines:
            line = line.strip("\r")
            if line:
                self._line(line)

    def _line(self, line: str):
        f = line.split(",")
        if self.header is None and self.rows == 0 and not NUM.match(f[0].strip()):
            self.header = [x.strip() for x in f]
            low = [x.lower() for x in self.header]
            self.ts_idx = low.index("ts") if "ts" in low else None
            self.dir_idx = low.index("direction") if "direction" in low else None
            return
        if self.ts_idx is None and self.header is None:
            self.ts_idx = 1           # the repository's column order: id, ts, ...
        if self.dir_idx is None and self.header is None:
            self.dir_idx = len(f) - 1  # ... direction last
        self.rows += 1
        self.ncols.add(len(f))
        for i, v in enumerate(f):
            if v.strip() != "":
                self.present[i] = self.present.get(i, 0) + 1
        try:
            t = int(float(f[self.ts_idx]))
        except Exception:  # noqa: BLE001
            t = None
        if t is not None:
            if self.first_ts is None:
                self.first_ts = t
            if self.last_ts is not None and t < self.last_ts:
                self.ts_out_of_order += 1
            self.last_ts = t
            self.min_ts = t if self.min_ts is None else min(self.min_ts, t)
            self.max_ts = t if self.max_ts is None else max(self.max_ts, t)
        if self.dir_idx is not None and self.dir_idx < len(f):
            d = f[self.dir_idx].strip()
            if WORD.match(d):
                if len(self.dir_values) < 10:
                    self.dir_values.add(d)
            else:
                self.dir_nonword += 1


def unit_of(t):
    if t is None:
        return None
    n = len(str(abs(t)))
    return {10: "seconds", 13: "milliseconds", 16: "microseconds", 19: "nanoseconds"}.get(n, f"{n} digits")


def iso(t, unit):
    div = {"seconds": 1, "milliseconds": 1e3, "microseconds": 1e6, "nanoseconds": 1e9}.get(unit)
    return datetime.fromtimestamp(t / div, tz=timezone.utc).isoformat() if (t is not None and div) else None


def main():
    kind, sym = sys.argv[1], sys.argv[2]
    days = sys.argv[3:]
    S.route_check(f"h2 htx stream {sym}")
    res = None
    for d in days:
        day = date.fromisoformat(d)
        url = f"{BASE}/{kind}/daily/{sym}/{sym}-trades-{d}.zip"
        h = ZipCsvStream()
        st, hdr, body, row = S.get(url, tag=f"htx_{kind}_{sym}_{d}_STREAM", kind="file", file_day=day, chunk_handler=h)
        print(f"n {row['n']} status {st} bytes {row['bytes']} seconds {row['seconds']}")
        if st != 200:
            if st in S.REFUSAL:
                print("REFUSAL: stop")
                break
            continue
        u = unit_of(h.first_ts)
        res = {"n": row["n"], "kind": kind, "symbol": sym, "date": d, "status": st, "bytes": row["bytes"],
               "seconds": row["seconds"], "rate_MB_per_s": round(row["bytes"] / 1e6 / row["seconds"], 3),
               "zip_entry": h.entry_name, "zip_method": h.method, "entry_fully_read": h.done,
               "header": h.header, "rows": h.rows, "columns_per_row": sorted(h.ncols),
               "present_per_column": {str(k): v for k, v in sorted(h.present.items())},
               "ts_column_index": h.ts_idx, "direction_column_index": h.dir_idx,
               "stamp_unit": u, "first_ts": iso(h.first_ts, u), "last_ts": iso(h.last_ts, u),
               "min_ts": iso(h.min_ts, u), "max_ts": iso(h.max_ts, u), "ts_out_of_order": h.ts_out_of_order,
               "direction_values": sorted(h.dir_values), "direction_nonword_values": h.dir_nonword}
        break
    if res:
        (S.BUILD / "facts" / "htx_file_facts.json").write_text(json.dumps(res, indent=1) + "\n", encoding="ascii")
        print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
