"""KP-034 stage 0: list the link targets (href / src / quoted URLs) in a saved page that match a pattern (no network).

    python -I -B d3_links.py <saved file> <regex>
"""
from __future__ import annotations

import html
import re
import sys
from pathlib import Path


def main():
    raw = Path(sys.argv[1]).read_text(encoding="utf-8", errors="replace")
    pat = re.compile(sys.argv[2], re.I)
    found = set()
    for m in re.finditer(r"""(?:href|src)\s*=\s*["']([^"']+)["']""", raw, re.I):
        found.add(html.unescape(m.group(1)))
    for m in re.finditer(r"""["'](https?:\\?/\\?/[^"'\s<>]+)["']""", raw):
        found.add(m.group(1).replace("\\/", "/"))
    for m in re.finditer(r"""["'](/[a-zA-Z0-9_\-./?=&]{3,200})["']""", raw):
        found.add(m.group(1))
    for u in sorted(found):
        if pat.search(u):
            print(u.encode("ascii", "replace").decode("ascii"))


if __name__ == "__main__":
    main()
