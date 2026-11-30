"""KP-035 stage 0, amended route: the route check alone (warp status read, the two neutral services asked).
Exit 0 only if BOTH services give TW. Writes no country code but TW.

    python -I -B r1_route.py <batch label>
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import s0_client as S  # noqa: E402

if __name__ == "__main__":
    S.route_check(sys.argv[1] if len(sys.argv) > 1 else "route check")
    print("route check passed on its automatic criteria (logged 'own'); the two codes above are compared by eye")
