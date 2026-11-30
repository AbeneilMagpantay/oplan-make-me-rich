"""KP-035 stage 0: print the webpack chunk-name map context and the public path in a saved script (no network).

    python -I -B d6_chunk_name.py <saved js> <chunk id>
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

raw = Path(sys.argv[1]).read_text(encoding="utf-8", errors="replace")
cid = sys.argv[2]
for m in re.finditer(r"\{[^{}]*\b" + re.escape(cid) + r':"[^"]+"[^{}]*\}', raw):
    s = m.group(0)
    i = s.find(cid + ':"')
    print("map:", s[max(0, i - 40): i + 60])
for m in re.finditer(r'\.p\s*=\s*"[^"]*"|publicPath[^,;]{0,120}|"/v4/fed-www/uniframe/[^"]*"', raw):
    print("path:", m.group(0)[:200])
for m in re.finditer(r'.{0,120}\+"\.js".{0,40}', raw):
    print("js-name:", m.group(0)[:200])
