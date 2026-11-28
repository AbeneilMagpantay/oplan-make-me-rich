"""KP-031 stage 0, A3 step 4: grouped searches (list=search; titles only, no counts) read from a JSON list of query
strings, so no quoting passes through the shell. Prints the first N hits of each.

    .venv\\Scripts\\python.exe -I studies\\kp031\\a3_searches.py <queries.json> <out.json> [N]
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import s0_client as CL  # noqa: E402


def main():
    sys.stdout.reconfigure(errors="backslashreplace")
    queries = json.loads(Path(sys.argv[1]).read_text(encoding="ascii"))
    out = Path(sys.argv[2])
    n = int(sys.argv[3]) if len(sys.argv) > 3 else 15
    res = json.loads(out.read_text(encoding="ascii")) if out.exists() else {}
    for qs in queries:
        status, headers, body, row = CL.action_api({"list": "search", "srsearch": qs, "srlimit": "50", "srnamespace": "0",
                                                    "srprop": "redirecttitle|sectiontitle"}, "a3search")
        if status != 200:
            print(f"status {status} for {qs!r}; stopping")
            break
        hits = [{"title": h["title"], "redirecttitle": h.get("redirecttitle"), "sectiontitle": h.get("sectiontitle")}
                for h in json.loads(body.decode("utf-8"))["query"]["search"]]
        res[qs] = hits
        out.write_text(json.dumps(res, indent=1, sort_keys=True) + "\n", encoding="ascii", newline="\n")
        print(f"== {qs}: {len(hits)} hits")
        for h in hits[:n]:
            extra = (f" (via redirect {h['redirecttitle']})" if h["redirecttitle"] else "") + \
                    (f" (section {h['sectiontitle']})" if h["sectiontitle"] else "")
            print(f"   {h['title']}{extra}")
    print(CL.counts())


if __name__ == "__main__":
    main()
