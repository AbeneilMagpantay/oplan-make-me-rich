"""KP-035 stage 0: list keys in a saved page's embedded configuration that look like geography or restriction
flags, with a short excerpt of their values (no network). Country codes found in values are masked as '??'.

    python -I -B d9_geo_keys.py <saved file>
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

raw = Path(sys.argv[1]).read_text(encoding="utf-8", errors="replace").replace('\\"', '"')
pat = re.compile(r'"([A-Za-z_]*(?:geo|Geo|country|Country|region|Region|restrict|Restrict|blocked|Blocked|'
                 r'jurisdiction|Jurisdiction|unavailable|Unavailable|allowed|Allowed)[A-Za-z_]*)"\s*:\s*'
                 r'("(?:[^"]{0,60})"|true|false|null|\[[^\]]{0,80}\]|\{[^}]{0,80}\}|-?\d+)')
seen = {}
for m in pat.finditer(raw):
    k, v = m.group(1), m.group(2)
    v = re.sub(r'(?<![A-Za-z])[A-Z]{2}(?![A-Za-z])', '??', v)
    seen.setdefault(k, set()).add(v[:90])
for k in sorted(seen):
    vals = sorted(seen[k])
    print(f"{k}: {len(vals)} distinct; e.g. {vals[:3]}".encode("ascii", "replace").decode("ascii"))
print("keys found:", len(seen))
