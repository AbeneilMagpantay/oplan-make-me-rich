"""KP-032, the certificate failures: facts from the raw record of the TLS diagnosis (no network).

Reads the raw record written by t1_tls_diag.ps1 (kept outside the repository because it holds the machine's
resolved addresses and its certificate stores) and writes a small file of facts WITHOUT any address: per host
the group, the class of the addresses, the operating system's verdict, its policy errors, the chain status,
and the issuer of the certificate presented.

Usage: python -I t2_tls_facts.py [<raw json>] [<out json>]
Defaults: _build/kp032_stage0/tls_diag/tls_diag_result.json and tls_diag_facts.json next to this script.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RAW = ROOT / "_build" / "kp032_stage0" / "tls_diag" / "tls_diag_result.json"
OUT = HERE / "tls_diag_facts.json"


def cn(name):
    """The common name of a distinguished name, or the whole text if it has none."""
    if not name:
        return None
    for part in str(name).split(","):
        part = part.strip()
        if part.upper().startswith("CN="):
            return part[3:]
    return str(name)


def main(argv) -> int:
    raw = Path(argv[1]) if len(argv) > 1 else RAW
    out = Path(argv[2]) if len(argv) > 2 else OUT
    doc = json.loads(raw.read_text(encoding="utf-8-sig"))
    rows = []
    for r in doc["results"]:
        p = r.get("probe") or {}
        classes = sorted({a.get("class") for a in (r.get("addresses") or [])})
        chain = p.get("Chain") or []
        rows.append({
            "host": r.get("host"),
            "port": r.get("port"),
            "group": r.get("group"),
            "address_count": r.get("address_count"),
            "address_classes": classes,
            "outcome": r.get("outcome"),
            "accepted_by_system": bool(p.get("AcceptedBySystem")),
            "policy_errors": p.get("PolicyErrors"),
            "chain_status": [str(s).split(":")[0] for s in (p.get("ChainStatus") or [])],
            "chain_length": len(chain),
            "presented_subject_cn": cn(p.get("Subject")),
            "presented_issuer_cn": cn(p.get("Issuer")),
            "chain_top_cn": cn(chain[-1].get("Subject")) if chain else None,
        })
    diff = doc.get("store_snapshot_diff") or {}
    stores = {k.split(":\\")[-1]: {"before": v.get("count_before"), "after": v.get("count_after"),
                                  "added": len(v.get("added") or []), "removed": len(v.get("removed") or [])}
              for k, v in diff.items()}
    rejected = [x for x in rows if x["outcome"] == "rejected-by-system"]
    accepted = [x for x in rows if x["outcome"] == "accepted-by-system"]
    facts = {
        "made_from": "the raw record of t1_tls_diag.ps1 (outside the repository); no address is copied here",
        "made_utc": doc.get("made_utc"),
        "rule": doc.get("rule"),
        "hosts": len(rows),
        "accepted_by_system": len(accepted),
        "rejected_by_system": len(rejected),
        "other_outcomes": sorted({x["outcome"] for x in rows} - {"rejected-by-system", "accepted-by-system"}),
        "issuers_of_rejected": sorted({str(x["presented_issuer_cn"]) for x in rejected}),
        "address_classes_of_rejected": sorted({c for x in rejected for c in x["address_classes"]}),
        "address_classes_of_accepted": sorted({c for x in accepted for c in x["address_classes"]}),
        "windows_stores": stores,
        "rows": rows,
    }
    out.write_text(json.dumps(facts, indent=1, sort_keys=True) + "\n", encoding="ascii", newline="\n")
    print("hosts", len(rows), "accepted", len(accepted), "rejected", len(rejected),
          "other", facts["other_outcomes"])
    print("issuers of rejected:", facts["issuers_of_rejected"])
    print("address classes: rejected", facts["address_classes_of_rejected"], "accepted",
          facts["address_classes_of_accepted"])
    for x in rows:
        print(f'  {x["host"]}:{x["port"]} | {x["group"]} | {x["outcome"]} | {x["policy_errors"]} | '
              f'{x["chain_status"]} | issuer {x["presented_issuer_cn"]} | top {x["chain_top_cn"]} | '
              f'{x["address_classes"]}')
    print("stores:", stores)
    print("written:", out.name)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
