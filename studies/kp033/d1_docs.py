"""KP-033 stage 0, step 2: fetch documents (terms, API documentation) by script through the one client.
Each body is saved under <build>/docs/<host>/ and logged with its fetch time (UTC).

    python -I -B d1_docs.py <url> [<url> ...]
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import s0_client as S  # noqa: E402


def main():
    for url in sys.argv[1:]:
        tag = url.split("://", 1)[1].replace("/", "_").replace(".", "_").replace("?", "_").replace("=", "_")[-70:]
        st, h, body, row = S.get(url, tag=tag)
        print(f"{row['n']:4d} {row['utc']} {row['client']:14s} {st} {row['bytes']:>8} {url} "
              f"{row['error'] or ''} {row['headers'].get('location', '')}")


if __name__ == "__main__":
    main()
