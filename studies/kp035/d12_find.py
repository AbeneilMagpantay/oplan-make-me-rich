"""KP-035 stage 0: print up to K short excerpts around each regex match in a saved file (no network); two-letter
capital codes masked.

    python -I -B d12_find.py <saved file> <width> <K> <regex>
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

raw = Path(sys.argv[1]).read_text(encoding="utf-8", errors="replace")
width, kmax = int(sys.argv[2]), int(sys.argv[3])
pat = re.compile(sys.argv[4])
MASK_CODE = re.compile(r'(?<![A-Za-z])[A-Z]{2}(?![A-Za-z])')
k = 0
for m in pat.finditer(raw):
    seg = raw[max(0, m.start() - width): m.end() + width]
    print("---", MASK_CODE.sub("??", seg).encode("ascii", "replace").decode("ascii"))
    k += 1
    if k >= kmax:
        break
print("matches shown:", k)
