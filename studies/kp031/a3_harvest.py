"""KP-031 stage 0, A3 step 2: discovery of candidate article titles by IDENTITY (categories, list links, search),
page metadata only (no counts of any kind).

    .venv\\Scripts\\python.exe -I studies\\kp031\\a3_harvest.py cats <out.json> <title>|<title>|...
    .venv\\Scripts\\python.exe -I studies\\kp031\\a3_harvest.py members <out.json> <Category:Name> [<Category:Name> ...]
    .venv\\Scripts\\python.exe -I studies\\kp031\\a3_harvest.py links <out.json> <title>
    .venv\\Scripts\\python.exe -I studies\\kp031\\a3_harvest.py search <out.json> <query>
"""
from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import s0_client as CL  # noqa: E402


def q(params, tag):
    status, headers, body, row = CL.action_api(params, tag)
    if status != 200:
        raise SystemExit(f"status {status}: {body[:300]!r}")
    return json.loads(body.decode("utf-8"))


def main():
    sys.stdout.reconfigure(errors="backslashreplace")
    mode, out = sys.argv[1], Path(sys.argv[2])
    res = json.loads(out.read_text(encoding="ascii")) if out.exists() else {}
    if mode == "cats":
        d = q({"titles": sys.argv[3], "prop": "categories", "cllimit": "max", "clshow": "!hidden"}, "a3cats")
        cnt = Counter()
        for p in d["query"]["pages"]:
            for c in p.get("categories", []):
                cnt[c["title"]] += 1
        res["cats"] = dict(cnt)
        for c, n in cnt.most_common():
            print(n, c)
    elif mode == "members":
        mem = res.setdefault("members", {})
        for cat in sys.argv[3:]:
            d = q({"list": "categorymembers", "cmtitle": cat, "cmlimit": "max", "cmtype": "page|subcat",
                   "cmnamespace": "0|14"}, "a3mem")
            mem[cat] = [m["title"] for m in d["query"]["categorymembers"]]
            more = "continue" in d
            print(f"== {cat}: {len(mem[cat])} members{' (MORE: truncated)' if more else ''}")
            print("   " + " | ".join(mem[cat]))
    elif mode == "links":
        d = q({"titles": sys.argv[3], "prop": "links", "pllimit": "max", "plnamespace": "0"}, "a3links")
        links = [x["title"] for p in d["query"]["pages"] for x in p.get("links", [])]
        res.setdefault("links", {})[sys.argv[3]] = links
        print(f"{len(links)} links{' (MORE: truncated)' if 'continue' in d else ''}")
        print(" | ".join(links))
    elif mode == "search":
        d = q({"list": "search", "srsearch": sys.argv[3], "srlimit": "50", "srnamespace": "0",
               "srprop": "redirecttitle|sectiontitle|snippet"}, "a3search")
        hits = [{"title": h["title"], "redirecttitle": h.get("redirecttitle"), "sectiontitle": h.get("sectiontitle")}
                for h in d["query"]["search"]]
        res.setdefault("search", {})[sys.argv[3]] = hits
        print(f"== search {sys.argv[3]!r}: {len(hits)} hits")
        for h in hits:
            extra = (f" (via redirect {h['redirecttitle']})" if h["redirecttitle"] else "") + \
                    (f" (section {h['sectiontitle']})" if h["sectiontitle"] else "")
            print(f"   {h['title']}{extra}")
    out.write_text(json.dumps(res, indent=1, sort_keys=True) + "\n", encoding="ascii", newline="\n")
    print(CL.counts())


if __name__ == "__main__":
    main()
