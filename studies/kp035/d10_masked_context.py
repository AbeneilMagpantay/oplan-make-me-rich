"""KP-035 stage 0: print the context around each occurrence of given substrings in a saved page, with every
standalone two-letter capital code and every country name from a short list of the region masked (no network).

    python -I -B d10_masked_context.py <saved file> <chars> <substring> [<substring> ...]
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

raw = Path(sys.argv[1]).read_text(encoding="utf-8", errors="replace").replace('\\"', '"')
width = int(sys.argv[2])
MASK_CODE = re.compile(r'(?<![A-Za-z])[A-Z]{2}(?![A-Za-z])')
# Region names are masked by pattern (letters 1-3 of each word replaced), so that no country name is printed.
MASK_NAME = re.compile(r'"(name|label|country|countryName|title)"\s*:\s*"[^"]{2,40}"')
for needle in sys.argv[3:]:
    start, k = 0, 0
    while k < 3:
        i = raw.find(needle, start)
        if i < 0:
            break
        seg = raw[max(0, i - width): i + width]
        seg = MASK_NAME.sub(lambda m: '"' + m.group(1) + '":"<masked>"', seg)
        seg = MASK_CODE.sub("??", seg)
        print(f"--- {needle} #{k + 1}:", seg.encode("ascii", "replace").decode("ascii"))
        start, k = i + len(needle), k + 1
