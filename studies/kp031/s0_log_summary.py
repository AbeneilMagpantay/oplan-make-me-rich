"""KP-031 stage 0: summary of the scripted-request log (no response content is read).

    .venv\\Scripts\\python.exe -I studies\\kp031\\s0_log_summary.py <requests_log.jsonl> [host-substring]
"""
import json
import sys
from collections import Counter
from pathlib import Path

rows = [json.loads(x) for x in Path(sys.argv[1]).read_text(encoding="ascii").splitlines() if x.strip()]
sub = sys.argv[2] if len(sys.argv) > 2 else None
print("by host:", dict(Counter(r["host"] for r in rows)))
print("by host and status:", dict(Counter(f"{r['host']} {r['status']}" for r in rows)))
for r in rows:
    if sub and sub in r["host"]:
        print(r["n"], r["utc"], r["status"], r["bytes"], r["tag"], r["path_query"][:150], r["headers"])
