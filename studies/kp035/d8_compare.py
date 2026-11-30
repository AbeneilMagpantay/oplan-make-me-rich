"""KP-035 stage 0: compare a saved page with an earlier saved copy (no network): SHA-256 of both; if they differ,
a unified diff of their extracted texts (d2_text.to_text), at most N lines.

    python -I -B d8_compare.py <old file> <new file> [max diff lines]
"""
from __future__ import annotations

import difflib
import hashlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from d2_text import to_text  # noqa: E402

old, new = Path(sys.argv[1]), Path(sys.argv[2])
nmax = int(sys.argv[3]) if len(sys.argv) > 3 else 80
ho = hashlib.sha256(old.read_bytes()).hexdigest()
hn = hashlib.sha256(new.read_bytes()).hexdigest()
print("old", old.name, old.stat().st_size, ho[:16])
print("new", new.name, new.stat().st_size, hn[:16])
if ho == hn:
    print("IDENTICAL bytes")
    sys.exit(0)
to = to_text(old.read_text(encoding="utf-8", errors="replace")).splitlines()
tn = to_text(new.read_text(encoding="utf-8", errors="replace")).splitlines()
print("text lines old/new:", len(to), len(tn), "| text identical:", to == tn)
k = 0
for line in difflib.unified_diff(to, tn, "old", "new", n=0, lineterm=""):
    print(line[:300].encode("ascii", "replace").decode("ascii"))
    k += 1
    if k >= nmax:
        print("... (diff truncated)")
        break
