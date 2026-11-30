"""KP-035 stage 0: print the text around a fixed substring of a saved file, split at '","' (no network).

    python -I -B d7_context.py <saved file> <substring> [chars before] [chars after]
"""
from __future__ import annotations

import sys
from pathlib import Path

raw = Path(sys.argv[1]).read_text(encoding="utf-8", errors="replace")
needle = sys.argv[2]
before = int(sys.argv[3]) if len(sys.argv) > 3 else 1500
after = int(sys.argv[4]) if len(sys.argv) > 4 else 800
i = raw.find(needle)
if i < 0:
    print("not found")
else:
    seg = raw[max(0, i - before): i + len(needle) + after]
    for part in seg.split('","'):
        print(part.encode("ascii", "replace").decode("ascii")[:300])
