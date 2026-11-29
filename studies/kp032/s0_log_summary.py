"""KP-032 stage 0: summary of the request log (by group, host and status; refused hosts). No network.
Writes studies/kp032/requests_summary.json (counts, hosts, statuses, error classes; no bodies, no values)."""
from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import s0_client as S  # noqa: E402


def main():
    rows = S._log_rows()  # noqa: SLF001
    by_group = Counter(r["group"] for r in rows)
    by_host = Counter(r["host"] for r in rows)
    by_host_status = Counter(f"{r['host']} {r['status'] if r['status'] is not None else 'ERR'}" for r in rows)
    errors = Counter((r["host"], "certificate verification failed" if r["error"] and "CERTIFICATE_VERIFY_FAILED"
                      in r["error"] else (r["error"] or "")) for r in rows if r["error"])
    c = S.counts()
    out = {"total_requests": len(rows), "by_group": dict(by_group), "by_host": dict(by_host),
           "by_host_status": dict(by_host_status),
           "errors": [{"host": h, "error_class": e, "n": n} for (h, e), n in sorted(errors.items())],
           "history_service_requests": c["history"], "history_service_cap": S.CAP["history"],
           "after_dev_exceptions_used": c["exceptions"], "api_github_com_requests": c["api.github.com"],
           "refused_hosts": sorted(S.refused().keys()),
           "first_utc": rows[0]["utc"] if rows else None, "last_utc": rows[-1]["utc"] if rows else None}
    (HERE / "requests_summary.json").write_text(json.dumps(out, indent=1, sort_keys=True) + "\n", encoding="ascii",
                                                newline="\n")
    print(json.dumps(out, indent=1, sort_keys=True))


if __name__ == "__main__":
    main()
