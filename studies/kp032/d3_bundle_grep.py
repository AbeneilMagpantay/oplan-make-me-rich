"""KP-032 stage 0, D3: search the hosted application's script bundle (saved under _build by d2) for what it says of
the hosted history service: the API host, supported bar sizes, how it learns which markets have history, and any
text about limits, origins or other clients. Prints short context windows around each hit (code, not data).

    python -I studies/kp032/d3_bundle_grep.py <path to the saved bundle under _build>
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

PATTERNS = [
    r"api\.aggr\.trade", r"aggr\.trade", r"SUPPORTED_TIMEFRAMES", r"historicalMarkets", r"/products",
    r"historical", r"rate.?limit", r"too many", r"own server", r"origin", r"VITE_APP_[A-Z_]+",
    r"5,10,15,30,60", r"No more data", r"HISTORICAL", r"api\.[a-z0-9-]+\.[a-z]+",
]


def main():
    p = Path(sys.argv[1])
    s = p.read_text(encoding="utf-8", errors="replace")
    print("bundle chars", len(s))
    for pat in PATTERNS:
        hits = [m.start() for m in re.finditer(pat, s, flags=re.I)]
        print(f"\n=== {pat}: {len(hits)} hits")
        shown = 0
        for h in hits:
            if shown >= 6:
                break
            ctx = s[max(0, h - 160): h + 200].replace("\n", " ")
            print("   ...", ctx.encode("ascii", "replace").decode("ascii"), "...")
            shown += 1


if __name__ == "__main__":
    main()
