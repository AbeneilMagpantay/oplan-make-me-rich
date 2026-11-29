"""KP-033 stage 0: summary of the request log by service, client and status (no network). Writes
facts/requests_summary.json."""
from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import s0_client as S  # noqa: E402

rows = S._log_rows()  # noqa: SLF001
out = {
    "total": len(rows),
    "by_service": dict(Counter(r["service"] for r in rows)),
    "by_service_client": dict(Counter(f"{r['service']} {r['client']}" for r in rows)),
    "by_host_status": dict(Counter(f"{r['host']} {r['status']}" for r in rows)),
    "exceptions": dict(Counter(f"{r['service']}:{r['exception']}" for r in rows if r.get("exception"))),
    "data_bodies_saved": sum(1 for r in rows if r["group"] == "data" and r.get("body_saved")),
    "refused_hosts": sorted(S.refused().keys()),
    "first_utc": rows[0]["utc"] if rows else None,
    "last_utc": rows[-1]["utc"] if rows else None,
}
(S.BUILD / "facts" / "requests_summary.json").write_text(json.dumps(out, indent=1, sort_keys=True) + "\n",
                                                       encoding="ascii", newline="\n")
print(json.dumps(out, indent=1, sort_keys=True))
