"""KP-035 stage 0, HTX R3 and R5 by HEAD only (no body): the daily TRADES files of the old-version archive on the
venue's own site. The address is the one its listing script (www.htx.com/vision/assets/list.js) builds:
BUCKET_WEBSITE_URL + '/' + key, with BUCKET_WEBSITE_URL = https://www.htx.com/data and the key
data/trades/<kind>/daily/<symbol>/<symbol>-trades-YYYY-MM-DD.zip (the repository's scheme).
Only dates on or before 2022-06-30 are asked (the client refuses any later date). Keeps the status and, inside the
test period, the size (Content-Length). Appends to facts/htx_heads.json.

    python -I -B h1_htx_heads.py <kind>:<symbol>:<YYYY-MM-DD> [...]
"""
from __future__ import annotations

import json
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import s0_client as S  # noqa: E402

BASE = "https://www.htx.com/data/data/trades"


def main():
    S.route_check(f"h1 htx HEAD x{len(sys.argv) - 1}")
    out_p = S.BUILD / "facts" / "htx_heads.json"
    out = json.loads(out_p.read_text(encoding="ascii")) if out_p.exists() else []
    for spec in sys.argv[1:]:
        kind, sym, d = spec.split(":")
        day = date.fromisoformat(d)
        url = f"{BASE}/{kind}/daily/{sym}/{sym}-trades-{d}.zip"
        st, h, body, row = S.get(url, tag=f"htx_{kind}_{sym}_{d}_HEAD", kind="head", file_day=day)
        size = h.get("content-length") if day <= S.DEV_LAST_DAY else None
        rec = {"n": row["n"], "kind": kind, "symbol": sym, "date": d, "status": st,
               "content_length": int(size) if (st == 200 and size) else None,
               "content_type": h.get("content-type"), "location": h.get("location"), "error": row["error"]}
        out.append(rec)
        print(json.dumps(rec))
        if st in S.REFUSAL:
            print("REFUSAL: stop")
            break
    out_p.write_text(json.dumps(out, indent=1) + "\n", encoding="ascii")


if __name__ == "__main__":
    main()
