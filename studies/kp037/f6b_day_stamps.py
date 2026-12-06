"""KP-037 follow-up: day stamps at the START of record lines, nothing else.

Usage: python -I f6b_day_stamps.py <folder> <relpath> [<relpath> ...]

For each named record file, matches only a line that begins (after spaces and
an optional '{') with a "date" or "look_date" key holding a calendar day
YYYY-MM-DD, and prints: the count of such lines, the count of distinct days,
the first and last day, the longest run of days between two stamps, and the
file's change day. The rest of every line is never kept or printed.
"""
import datetime
import os
import re
import sys

RX = re.compile(r'^\s*\{?\s*"(date|look_date)"\s*:\s*"(\d{4}-\d{2}-\d{2})"')


def main():
    root = os.path.abspath(sys.argv[1])
    for rel in sys.argv[2:]:
        p = os.path.join(root, rel)
        n = 0
        days = set()
        keys = set()
        with open(p, "r", encoding="utf-8", errors="replace") as f:
            for line in f:
                m = RX.match(line)
                if m:
                    n += 1
                    keys.add(m.group(1))
                    days.add(m.group(2))
        ds = sorted(datetime.date.fromisoformat(d) for d in days)
        gap = max(((b - a).days for a, b in zip(ds, ds[1:])), default=0)
        ch = datetime.datetime.fromtimestamp(os.path.getmtime(p), datetime.timezone.utc).strftime("%Y-%m-%d")
        print("%s: stamped_lines=%d distinct_days=%d first=%s last=%s longest_days_between_stamps=%d "
              "keys=%s change_day=%s" % (rel, n, len(ds), ds[0] if ds else None, ds[-1] if ds else None,
                                         gap, ",".join(sorted(keys)), ch))
    return 0


if __name__ == "__main__":
    sys.exit(main())
