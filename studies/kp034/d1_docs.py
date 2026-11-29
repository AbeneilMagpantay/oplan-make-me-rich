"""KP-034 stage 0, steps B and C: fetch documents or listings by script through the one client.
Adapted from studies/kp033/d1_docs.py. Each body is saved under <build>/docs/<venue>/ (kind doc) or
<build>/listings/<venue>/ (kind listing) and logged with its fetch time (UTC). The route is read first.

    python -I -B d1_docs.py doc|listing <url> [<url> ...]
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import s0_client as S  # noqa: E402


def main():
    kind = sys.argv[1]
    S.route_check(f"d1 {kind} x{len(sys.argv) - 2}")
    for url in sys.argv[2:]:
        tag = url.split("://", 1)[1].replace("/", "_").replace(".", "_").replace("?", "_").replace("=", "_")
        tag = tag.replace("&", "_").replace("%", "_")[-70:]
        try:
            st, h, body, row = S.get(url, tag=tag, kind=kind)
        except SystemExit as e:
            print("NOT SENT:", url, e)
            continue
        print(f"{row['n']:4d} {row['utc']} {row['client']:14s} {st} {row['bytes']:>9} {row['seconds']:>7}s {url} "
              f"{row['error'] or ''} {row['headers'].get('location', '')} {row['saved'] or ''}")


if __name__ == "__main__":
    main()
