"""KP-035 stage 0: mask, by key, the visitor-country fields a venue embedded in a saved page (no network).
The values of countryCode, userCountryCode and country_code (and their escaped forms) become "??". The code itself
is never named here.

    python -I -B d13_mask_visitor_country.py <saved file>
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

p = Path(sys.argv[1])
raw = p.read_text(encoding="utf-8", errors="replace")
pat = re.compile(r'((?:\\?")(?:countryCode|userCountryCode|country_code)(?:\\?")\s*:\s*(?:\\?"))([A-Za-z]{2})((?:\\?"))')
new, n = pat.subn(lambda m: m.group(1) + "??" + m.group(3), raw)
p.write_text(new, encoding="utf-8", newline="")
print("fields masked:", n)
