"""Working diagnostic: for a few observatory files, how the TIME field reads.
Prints only: share of rows with zero time, and the UTC day range the nonzero
time values give under each unit (s, ms, us, ns). Reads only timestamp_ns."""
import datetime
import os
import sys

import numpy as np
import pyarrow.parquet as pq

root = os.path.abspath(sys.argv[1])
base = os.path.join(root, "data", "observatory")
folders = sorted(d for d in os.listdir(base) if os.path.isdir(os.path.join(base, d)))
picks = []
for d in folders:
    files = sorted(f for f in os.listdir(os.path.join(base, d)) if f.endswith(".parquet"))
    if files:
        picks.append((d, files[0], len(files)))


def day(ns):
    try:
        return datetime.datetime.fromtimestamp(ns / 1e9, datetime.timezone.utc).strftime("%Y-%m-%d")
    except (OverflowError, OSError, ValueError):
        return "out"


for d, f, nfiles in picks:
    t = pq.read_table(os.path.join(base, d, f), columns=["timestamp_ns"]).column(0).to_numpy().astype(np.int64)
    nz = t[t != 0]
    line = "%s files=%d first_file_rows=%d zero_time_rows=%d" % (d, nfiles, len(t), int((t == 0).sum()))
    if len(nz):
        for unit, mul in (("ns", 1), ("us", 10**3), ("ms", 10**6), ("s", 10**9)):
            lo, hi = int(nz.min()) * mul, int(nz.max()) * mul
            line += " | as %s: %s..%s" % (unit, day(lo), day(hi))
        line += " | digits=%d" % len(str(int(nz.max())))
    print(line)
