"""KP-031 stage 0, A3 step 1: resolve candidate titles (existence, redirects with section fragments, short
description, disambiguation flag) with the MediaWiki action API, 50 titles per request. Page metadata only.

    .venv\\Scripts\\python.exe -I studies\\kp031\\a3_titles.py <candidates.json> <out.json> [extra titles json]

Prints one line per perpetual: candidate -> final title [redirect, #fragment] | description | flags.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import s0_client as CL  # noqa: E402

ROOT = HERE.parents[1]


def resolve(titles: list, tag: str) -> dict:
    out = {}
    for k in range(0, len(titles), 50):
        chunk = titles[k:k + 50]
        status, headers, body, row = CL.action_api({"titles": "|".join(chunk), "prop": "info|description|pageprops",
                                                    "ppprop": "disambiguation", "redirects": "1"}, f"{tag}{k // 50}")
        if status != 200:
            raise SystemExit(f"status {status} at batch {k // 50}: {body[:400]!r}")
        q = json.loads(body.decode("utf-8")).get("query", {})
        norm = {x["from"]: x["to"] for x in q.get("normalized", [])}
        redir = {x["from"]: (x["to"], x.get("tofragment")) for x in q.get("redirects", [])}
        pages = {p["title"]: p for p in q.get("pages", [])}
        for t in chunk:
            t1 = norm.get(t, t)
            rto, frag = redir.get(t1, (None, None))
            final = rto or t1
            p = pages.get(final, {})
            out[t] = {"normalized": t1 if t1 != t else None, "redirect_to": rto, "fragment": frag, "final": final,
                      "exists": bool(p) and not p.get("missing") and not p.get("invalid"),
                      "pageid": p.get("pageid"), "description": p.get("description"),
                      "disambiguation": "disambiguation" in (p.get("pageprops") or {}), "length": p.get("length")}
    return out


def main():
    sys.stdout.reconfigure(errors="backslashreplace")
    cand = json.loads(Path(sys.argv[1]).read_text(encoding="ascii"))["names"]
    plan = json.loads((ROOT / "studies" / "kp029" / "spot_symbols.json").read_text(encoding="ascii"))
    perps = sorted(r["perp"] for r in plan["symbols"])
    assert sorted(cand) == perps, (set(cand) ^ set(perps))
    titles = sorted({t for v in cand.values() for t in v[1]})
    print(f"{len(perps)} perpetuals, {len(titles)} candidate titles, {(len(titles) + 49) // 50} requests")
    res = resolve(titles, "a3t")
    Path(sys.argv[2]).write_text(json.dumps({"titles": res}, indent=1, sort_keys=True) + "\n", encoding="ascii",
                                 newline="\n")
    for s in perps:
        print(f"== {s} ({cand[s][0]})")
        for t in cand[s][1]:
            r = res[t]
            if not r["exists"]:
                print(f"   {t}: -")
                continue
            via = f" [redirect -> {r['final']}{'#' + r['fragment'] if r['fragment'] else ''}]" if r["redirect_to"] else ""
            dis = " DISAMBIG" if r["disambiguation"] else ""
            print(f"   {t}{via} id={r['pageid']} | {r['description']}{dis}")
    print(CL.counts())


if __name__ == "__main__":
    main()
