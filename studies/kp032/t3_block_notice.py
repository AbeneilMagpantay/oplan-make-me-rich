"""KP-032, the block: read the block-page server's own notice (who blocks, and why). Plain HTTP, no TLS.

For each name given: resolve it with the machine's own name service. ONLY if every IPv4 address it resolves to
is in a private range (that is where the block-page server answers; an exchange's own host is never private),
send one plain "GET /" with that Host name to port 80 of that address. If the name resolves to a public address
the block is not in place for it and NOTHING is sent. Redirects are not followed; a Location header is reported.
The body is saved outside the repository (it may name the internet provider) and its visible text is printed.

Usage: python -I t3_block_notice.py <name> [<name> ...]
"""
from __future__ import annotations

import http.client
import ipaddress
import json
import socket
import sys
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "_build" / "kp032_stage0" / "block_notice"
UA = "data-research-script/1.0"


class _Text(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.parts: list = []
        self.skip = 0

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style"):
            self.skip += 1

    def handle_endtag(self, tag):
        if tag in ("script", "style") and self.skip:
            self.skip -= 1

    def handle_data(self, data):
        if not self.skip and data.strip():
            self.parts.append(" ".join(data.split()))


def visible(body: bytes) -> str:
    p = _Text()
    try:
        p.feed(body.decode("utf-8", "replace"))
    except Exception:  # noqa: BLE001
        pass
    return " | ".join(p.parts)


def probe(name: str) -> dict:
    rec = {"name": name, "utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}
    try:
        infos = socket.getaddrinfo(name, 80, socket.AF_INET, socket.SOCK_STREAM)
    except OSError as e:
        rec["outcome"] = "no IPv4 address"
        rec["error"] = repr(e)
        return rec
    addrs = sorted({i[4][0] for i in infos})
    rec["address_count"] = len(addrs)
    rec["all_private"] = bool(addrs) and all(ipaddress.ip_address(a).is_private for a in addrs)
    if not rec["all_private"]:
        rec["outcome"] = "resolves to a public address: nothing sent"
        return rec
    conn = http.client.HTTPConnection(addrs[0], 80, timeout=20)
    try:
        conn.request("GET", "/", headers={"Host": name, "User-Agent": UA, "Accept": "*/*", "Connection": "close"})
        r = conn.getresponse()
        body = r.read(200000)
        rec["status"] = r.status
        rec["reason"] = r.reason
        rec["headers"] = {k.lower(): v for k, v in r.getheaders()}
        rec["bytes"] = len(body)
        OUT.mkdir(parents=True, exist_ok=True)
        (OUT / (name.replace(":", "_") + ".body")).write_bytes(body)
        rec["text"] = visible(body)[:3000]
        rec["outcome"] = "answered"
    except Exception as e:  # noqa: BLE001
        rec["outcome"] = "no answer on port 80"
        rec["error"] = f"{type(e).__name__}: {e}"
    finally:
        conn.close()
    return rec


def main(argv) -> int:
    if len(argv) < 2:
        print(__doc__)
        return 2
    recs = [probe(n) for n in argv[1:]]
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "block_notice.json").write_text(json.dumps(recs, indent=1, sort_keys=True) + "\n", encoding="ascii",
                                           newline="\n")
    for r in recs:
        print(json.dumps(r, indent=1, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
