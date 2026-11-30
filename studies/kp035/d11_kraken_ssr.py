"""KP-035 stage 0: from Kraken's saved front page, say (without printing any visitor code) whether the site's
countryCode equals the detected userCountryCode, and whether countryCode is US (no network)."""
from __future__ import annotations

import re
import sys
from pathlib import Path

raw = Path(sys.argv[1]).read_text(encoding="utf-8", errors="replace").replace('\\"', '"')
m = re.search(r'"countryCode":"([A-Za-z]{2})","userCountryCode":"([A-Za-z]{2})","userCountryDetected":(true|false)', raw)
if not m:
    print("ssrContext pattern not found")
else:
    site, user, det = m.group(1).upper(), m.group(2).upper(), m.group(3)
    print("site countryCode is US:", site == "US", "| site == detected visitor country:", site == user,
          "| userCountryDetected:", det)
