"""KP-032 stage 0, D3b: wider context in the hosted application's bundle around given literal strings (code text).

    python -I studies/kp032/d3b_bundle_context.py <bundle path> <before chars> <after chars> <literal> [<literal> ...]
"""
from __future__ import annotations

import sys
from pathlib import Path


def main():
    s = Path(sys.argv[1]).read_text(encoding="utf-8", errors="replace")
    before, after = int(sys.argv[2]), int(sys.argv[3])
    for lit in sys.argv[4:]:
        i = s.find(lit)
        print(f"\n=== {lit!r} at {i}")
        if i >= 0:
            print(s[max(0, i - before): i + after].encode("ascii", "replace").decode("ascii"))


if __name__ == "__main__":
    main()
