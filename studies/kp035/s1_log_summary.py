"""KP-034 stage 0: summary of the request log (no network). Adapted from studies/kp033/s1_log_summary.py.
Per venue: requests against the cap; every non-200 row and every retry with its reason; per host the smallest gap
between two requests (start to start, and end of one to start of the next). Also the OKX in-DEV monthly sizes from
facts/okx_index_m3.json and m4.json. Writes facts/requests_summary.json."""
from __future__ import annotations

import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import s0_client as S  # noqa: E402

rows = S._log_rows()  # noqa: SLF001
by_host = defaultdict(list)
for r in rows:
    by_host[r["host"]].append(r)
gaps = {}
for h, rs in by_host.items():
    if len(rs) > 1:
        ss = [b["epoch"] - a["epoch"] for a, b in zip(rs, rs[1:])]
        es = [b["epoch"] - a["epoch_end"] for a, b in zip(rs, rs[1:])]
        gaps[h] = {"requests": len(rs), "min_start_to_start_s": round(min(ss), 2), "min_end_to_start_s": round(min(es), 2)}
    else:
        gaps[h] = {"requests": 1}
non200 = [{"n": r["n"], "venue": r["venue"], "host": r["host"], "url": r["url"], "status": r["status"],
           "error": r["error"], "location": r["headers"].get("location")} for r in rows if r["status"] != 200]
retries = [{"n": r["n"], "retry_of": r["retry_of"], "url": r["url"], "status": r["status"], "client": r["client"]}
           for r in rows if r.get("retry_of")]
okx_sizes = {}
for t in ("m3", "m4"):
    p = S.BUILD / "facts" / f"okx_index_{t}.json"
    if p.exists():
        for k, g in json.loads(p.read_text(encoding="ascii"))["groups"].items():
            for f in g.get("files", []):
                okx_sizes.setdefault(k, []).append((f["filename"], float(f["sizeMB"])))
okx_tot = {k: {"monthly_files": len(v), "total_MB": round(sum(x[1] for x in v), 1)} for k, v in okx_sizes.items()}
out = {
    "total": len(rows),
    "by_venue": dict(Counter(r["venue"] for r in rows)),
    "by_venue_kind": dict(Counter(f"{r['venue']} {r['kind']}" for r in rows)),
    "by_client": dict(Counter(r["client"] for r in rows)),
    "non_200": non200,
    "retries": retries,
    "gaps_per_host": gaps,
    "refused_hosts": S.refused(),
    "data_or_file_requests": sum(1 for r in rows if r["kind"] in ("data", "file")),
    "okx_in_dev_monthly_sizes": okx_tot,
    "first_utc": rows[0]["utc"] if rows else None,
    "last_utc": rows[-1]["utc"] if rows else None,
}
(S.BUILD / "facts" / "requests_summary.json").write_text(json.dumps(out, indent=1, sort_keys=True) + "\n",
                                                       encoding="ascii", newline="\n")
print(json.dumps(out, indent=1, sort_keys=True))
