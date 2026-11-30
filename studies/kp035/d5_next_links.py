"""KP-035 stage 0: from a saved Next.js page, list every string in its __NEXT_DATA__ JSON (and in the whole page)
that looks like a link or a path, filtered by a pattern (no network).

    python -I -B d5_next_links.py <saved file> <regex>
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path


def walk(o, path, out):
    if isinstance(o, dict):
        for k, v in o.items():
            walk(v, path + "." + str(k), out)
    elif isinstance(o, list):
        for i, v in enumerate(o):
            walk(v, path + f"[{i}]", out)
    elif isinstance(o, str):
        if re.match(r"^(https?://|/)[^\s]{2,300}$", o):
            out.append((path, o))


def main():
    raw = Path(sys.argv[1]).read_text(encoding="utf-8", errors="replace")
    pat = re.compile(sys.argv[2], re.I)
    m = re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', raw, re.S)
    out = []
    if m:
        try:
            walk(json.loads(m.group(1)), "$", out)
        except Exception as e:  # noqa: BLE001
            print("NEXT_DATA not parsed:", e)
    for p, u in out:
        if pat.search(u) or pat.search(p):
            print(f"{p[:120]} -> {u}".encode("ascii", "replace").decode("ascii"))
    print("---- whole page, quoted strings with a path:")
    seen = set()
    for mm in re.finditer(r'"((?:https?:)?(?:\\u002F|/)[^"\s]{2,200})"', raw):
        u = mm.group(1).replace("\\u002F", "/")
        if u not in seen and pat.search(u):
            seen.add(u)
            print(u.encode("ascii", "replace").decode("ascii"))


if __name__ == "__main__":
    main()
