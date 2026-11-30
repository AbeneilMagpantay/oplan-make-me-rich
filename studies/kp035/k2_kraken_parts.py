"""KP-035 stage 0, step 3b: HEAD only on the archive parts Kraken's article names (part00..part13); no GET, no part
downloaded, not even partly. Keeps only the status and the size (Content-Length) of each.
Writes facts/kraken_parts.json.

    python -I -B k2_kraken_parts.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import s0_client as S  # noqa: E402

BASE = "https://assets.kraken.com/marketing/institutions/Kraken_Trades_Full.zip.part"


def main():
    S.route_check("k2 kraken parts HEAD x14")
    out = {"parts": []}
    for i in range(14):
        url = f"{BASE}{i:02d}"
        st, h, body, row = S.get(url, tag=f"kraken_part{i:02d}_HEAD", kind="head")
        size = h.get("content-length")
        rec = {"part": f"{i:02d}", "n": row["n"], "status": st, "content_length": int(size) if size else None,
               "content_type": h.get("content-type")}
        out["parts"].append(rec)
        print(json.dumps(rec))
    sizes = [p["content_length"] for p in out["parts"] if p["status"] == 200 and p["content_length"]]
    out["parts_present"] = sum(1 for p in out["parts"] if p["status"] == 200)
    out["total_bytes"] = sum(sizes)
    (S.BUILD / "facts" / "kraken_parts.json").write_text(json.dumps(out, indent=1) + "\n", encoding="ascii")
    print("parts present:", out["parts_present"], "of 14; total bytes:", out["total_bytes"],
          f"({out['total_bytes'] / 1e9:.2f} GB)")


if __name__ == "__main__":
    main()
