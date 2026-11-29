"""KP-032 stage 0, D2: fetch raw documentation and source files by script (raw.githubusercontent.com, github.com,
aggr.trade). Each body is saved under _build/kp032_stage0/docs/<host>/ and logged with its fetch time (UTC).

    python -I studies/kp032/d2_docs_fetch.py <batch>

Batches are lists of raw paths below; nothing here touches the history service.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import s0_client as S  # noqa: E402

RAW = "https://raw.githubusercontent.com/"
BATCHES = {
    "b1": [
        "Tucsky/aggr/master/README.md",
        "Tucsky/aggr/master/LICENSE",
        "Tucsky/aggr/master/.env",
        "Tucsky/aggr/master/.env.production",
        "Tucsky/aggr/master/.env.github",
        "Tucsky/aggr/master/package.json",
        "Tucsky/aggr-server/master/README.md",
        "Tucsky/aggr-server/master/LICENSE",
        "Tucsky/aggr-server/master/package.json",
        "Tucsky/aggr-server/master/src/config.js",
        "Tucsky/aggr-server/master/config.json.example",
        "Tucsky/aggr-server/master/.env",
        "Tucsky/aggr-server/master/index.js",
    ],
    "b2": [
        "Tucsky/aggr-server/master/src/server.js",
        "Tucsky/aggr-server/master/src/storage/influx.js",
        "Tucsky/aggr-server/master/src/storage/files.js",
        "Tucsky/aggr-server/master/src/helper.js",
        "Tucsky/aggr-server/master/docs/schema.yaml",
        "Tucsky/aggr/master/CHANGELOG.md",
        "wiki/Tucsky/aggr/Home.md",
        "wiki/Tucsky/aggr-server/Home.md",
    ],
    "b3": [
        "Tucsky/aggr-server/master/src/services/connections.js",
        "Tucsky/aggr-server/master/src/exchange.js",
        "Tucsky/aggr/master/src/services/historicalService.ts",
        "Tucsky/aggr/master/docker/docker-compose.dev.yml",
        "Tucsky/aggr-server/master/.env.local",
        "Tucsky/aggr-server/master/ecosystem.config.js",
    ],
    "b4": [
        "https://github.com/Tucsky/aggr/issues/447",
        "https://github.com/Tucsky/aggr/issues/446",
        "https://github.com/Tucsky/aggr/issues/334",
        "https://github.com/Tucsky/aggr/issues/290",
        "https://github.com/Tucsky/aggr/issues/275",
        "https://github.com/Tucsky/aggr/issues/206",
        "https://github.com/Tucsky/aggr/issues/234",
        "https://github.com/Tucsky/aggr-server/issues/48",
        "https://github.com/Tucsky/aggr-server/issues/20",
        "https://github.com/Tucsky/aggr-server/issues/10",
    ],
}


def main():
    batch = sys.argv[1]
    paths = BATCHES[batch] if batch in BATCHES else sys.argv[2:]
    for p in paths:
        url = p if p.startswith("https://") else RAW + p
        tag = p.replace("https://", "").replace("/", "_").replace(".", "_")[-80:]
        st, h, body, row = S.get(url, tag=tag)
        print(f"{row['n']:4d} {row['utc']} {st} {row['bytes']:>8} {url} {row['error'] or ''}")


if __name__ == "__main__":
    main()
