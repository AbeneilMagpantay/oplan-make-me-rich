"""KP-031 stage 0, A2 detail: what the "automated" and "spider" series of the NON-crypto article Volcano hold for
2019-01 (pre-2020 mechanics only). Reads the saved responses named in the request log."""
import json
import sys
from pathlib import Path

LOG = Path(sys.argv[1])
for line in LOG.read_text(encoding="ascii").splitlines():
    r = json.loads(line)
    if r["tag"] in ("a2_automated_jan", "a2_spider_jan", "a2_user_jan"):
        items = json.loads(Path(r["saved"]).read_text(encoding="utf-8"))["items"]
        v = [i["views"] for i in items]
        print(r["tag"], "agent field:", sorted({i["agent"] for i in items}), "granularity:",
              sorted({i["granularity"] for i in items}), "min", min(v), "max", max(v), "sum", sum(v),
              "zeros", sum(1 for x in v if x == 0), "first item", items[0])
