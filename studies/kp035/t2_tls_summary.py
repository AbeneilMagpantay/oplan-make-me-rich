"""KP-035 stage 0: summary of the handshake records WITHOUT any address (no network).
Reads tls_diag/tls_diag_result_*.json; writes facts/tls_summary.json with host, run, resolved, outcome, policy
errors, subject and issuer only."""
from __future__ import annotations

import json
from pathlib import Path

BUILD = Path(__file__).resolve().parents[2] / "_build" / "kp035_stage0"
if BUILD.name != "kp035_stage0":
    raise SystemExit("base folder is not _build/kp035_stage0")
out = []
for p in sorted((BUILD / "tls_diag").glob("tls_diag_result_*.json")):
    d = json.loads(p.read_text(encoding="utf-8-sig"))
    res = d["results"]
    if isinstance(res, dict):
        res = [res]
    for r in res:
        pr = r.get("probe") or {}
        out.append({"run": p.stem.replace("tls_diag_result_", ""), "route_status": d.get("route_status"),
                    "host": r["host"], "group": r.get("group"), "resolved": bool(r.get("address_count")),
                    "outcome": r.get("outcome"), "policy_errors": pr.get("PolicyErrors"),
                    "subject": pr.get("Subject"), "issuer": pr.get("Issuer")})
(BUILD / "facts" / "tls_summary.json").write_text(json.dumps(out, indent=1) + "\n", encoding="ascii", newline="\n")
for x in out:
    print(f"{x['run']:14s} {x['host']:28s} resolved={x['resolved']!s:5s} {x['outcome']:22s} issuer={x['issuer']}")
