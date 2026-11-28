"""KP-031 stage 0, A3 step 5: per-article public page metadata, ONE action-API request per article:
prop=info|description|redirects|revisions (rvdir=newer, rvlimit=500: creation time, the redirect/article phases,
moves recorded in the first 500 revisions) + list=logevents for the title (moves away from it, deletions, restores).
No counts of any kind. Timestamps after the DEV ceiling are written as "after 2022-06-30" (held-back rule).

    .venv\\Scripts\\python.exe -I studies\\kp031\\a3_details.py <titles.json> <out.json>
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import s0_client as CL  # noqa: E402

CEIL = "2022-06-30T23:00:00Z"
MOVE_RE = re.compile(r"moved (?:page )?\[\[([^\]]+)\]\] to \[\[([^\]]+)\]\]")


def red(ts):
    """Redact a timestamp after the DEV ceiling."""
    if ts is None:
        return None
    return ts if ts <= CEIL else "after 2022-06-30"


def one(title: str) -> dict:
    status, headers, body, row = CL.action_api({
        "titles": title, "prop": "info|description|redirects|revisions", "rvdir": "newer", "rvlimit": "500",
        "rvprop": "ids|timestamp|size|comment|tags", "rdprop": "pageid|title|fragment", "rdlimit": "max",
        "list": "logevents", "letitle": title, "lelimit": "max", "leprop": "type|title|timestamp|details|ids"},
        "a3d")
    if status != 200:
        return {"title": title, "status": status, "error": body[:300].decode("utf-8", "replace")}
    d = json.loads(body.decode("utf-8"))
    p = d["query"]["pages"][0]
    revs = p.get("revisions", [])
    out = {"title_query": title, "title": p.get("title"), "pageid": p.get("pageid"), "missing": bool(p.get("missing")),
           "description": p.get("description"), "n_revs_seen": len(revs),
           "more_revisions": "continue" in d and "rvcontinue" in d.get("continue", {}),
           "redirects": sorted(r["title"] for r in p.get("redirects", [])),
           "redirects_truncated": "continue" in d and "rdcontinue" in d.get("continue", {})}
    if revs:
        f = revs[0]
        out["first_rev"] = {"ts": red(f["timestamp"]), "size": f.get("size"), "tags": f.get("tags", []),
                            "comment": (f.get("comment") or "")[:160]}
    # redirect / article phases and big size jumps inside the first 500 revisions
    phases, moves = [], []
    prev = None
    for r in revs:
        tags = r.get("tags", [])
        c = r.get("comment") or ""
        ev = None
        if "mw-new-redirect" in tags:
            ev = "became_redirect"
        elif "mw-removed-redirect" in tags:
            ev = "redirect_removed"
        elif prev is not None and prev.get("size", 0) < 400 and r.get("size", 0) >= 1500:
            ev = "size_jump"
        if ev:
            phases.append({"ev": ev, "ts": red(r["timestamp"]), "size": r.get("size"), "comment": c[:120]})
        m = MOVE_RE.search(c)
        if m:
            moves.append({"ts": red(r["timestamp"]), "from": m.group(1), "to": m.group(2)})
        prev = r
    out["phases"] = phases[:12]
    out["moves_in_history"] = moves
    logs = []
    for e in d["query"].get("logevents", []):
        rec = {"type": e.get("type"), "action": e.get("action"), "ts": red(e.get("timestamp")), "title": e.get("title")}
        params = e.get("params") or {}
        if "target_title" in params:
            rec["target"] = params["target_title"]
        if e.get("type") in ("move", "delete"):
            logs.append(rec)
    out["log_moves_deletes"] = logs
    out["log_events_total"] = len(d["query"].get("logevents", []))
    return out


def main():
    sys.stdout.reconfigure(errors="backslashreplace")
    titles = json.loads(Path(sys.argv[1]).read_text(encoding="ascii"))
    outp = Path(sys.argv[2])
    res = json.loads(outp.read_text(encoding="ascii")) if outp.exists() else {}
    for t in titles:
        if t in res and "error" not in res[t]:
            continue
        r = one(t)
        res[t] = r
        outp.write_text(json.dumps(res, indent=1, sort_keys=True) + "\n", encoding="ascii", newline="\n")
        if "error" in r:
            print(f"!! {t}: status {r['status']}")
            if r["status"] in (429, 403):
                break
            continue
        print(f"== {r['title']} id={r['pageid']} first={r.get('first_rev', {}).get('ts')} size0="
              f"{r.get('first_rev', {}).get('size')} tags0={r.get('first_rev', {}).get('tags')} revs={r['n_revs_seen']}"
              f"{'+' if r['more_revisions'] else ''} redirects={len(r['redirects'])}")
        print(f"   first comment: {r.get('first_rev', {}).get('comment')!r}")
        for ph in r["phases"]:
            print(f"   phase {ph['ev']} {ph['ts']} size={ph['size']} {ph['comment']!r}")
        for m in r["moves_in_history"]:
            print(f"   move(hist) {m['ts']}: {m['from']} -> {m['to']}")
        for lg in r["log_moves_deletes"]:
            print(f"   log {lg['type']}/{lg['action']} {lg['ts']} {lg['title']} -> {lg.get('target')}")
    print(CL.counts())


if __name__ == "__main__":
    main()
