"""KP-034 stage 0: print heading-like lines (short, starting with a capital or a digit) of an extracted text, from a line on.

    python -I -B d4_outline.py <text file> <from line> [max length]
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

lines = Path(sys.argv[1]).read_text(encoding="utf-8", errors="replace").splitlines()
start = int(sys.argv[2])
maxlen = int(sys.argv[3]) if len(sys.argv) > 3 else 90
for i, x in enumerate(lines, 1):
    if i >= start and 0 < len(x) < maxlen and re.match(r"^[0-9A-Z]", x):
        print(f"{i}: {x}".encode("ascii", "replace").decode("ascii"))
