"""KP-033 stage 0: plain text of a saved document (HTML or markdown), written next to it as <name>.text.txt, and the
lines matching the given keywords printed with their line numbers (no network).

    python -I -B d2_text.py <saved file> <regex>
"""
from __future__ import annotations

import html
import re
import sys
from pathlib import Path

WS = re.compile("[ \t" + chr(160) + "]+")


def to_text(raw: str) -> str:
    raw = re.sub(r"(?is)<(script|style|noscript|svg)\b.*?</\1>", " ", raw)
    raw = re.sub(r"(?i)<br\s*/?>|</p>|</li>|</h[1-6]>|</div>|</tr>|</td>", "\n", raw)
    raw = re.sub(r"(?s)<[^>]+>", " ", raw)
    raw = html.unescape(raw)
    lines = [WS.sub(" ", x).strip() for x in raw.splitlines()]
    out, blank = [], 0
    for x in lines:
        if not x:
            blank += 1
            if blank > 1:
                continue
        else:
            blank = 0
        out.append(x)
    return "\n".join(out)


def main():
    p = Path(sys.argv[1])
    pat = re.compile(sys.argv[2], re.I) if len(sys.argv) > 2 else None
    t = to_text(p.read_text(encoding="utf-8", errors="replace"))
    outp = p.with_suffix(p.suffix + ".text.txt")
    outp.write_text(t, encoding="utf-8", newline="\n")
    print("text written:", outp.name, "lines", t.count("\n") + 1)
    if pat:
        for i, line in enumerate(t.splitlines(), 1):
            if pat.search(line):
                print(f"{i:5d}: {line[:600]}".encode("ascii", "replace").decode("ascii"))


if __name__ == "__main__":
    main()
