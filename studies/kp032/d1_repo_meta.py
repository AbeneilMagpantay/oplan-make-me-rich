"""KP-032 stage 0, D1: repository metadata and file trees (api.github.com, unauthenticated, 4 requests).

Prints, per repository: licence key/name as GitHub detects it, default branch, homepage, archived flag, pushed_at,
and the paths in the file tree that look like documentation or configuration. Bodies saved under _build only.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import s0_client as S  # noqa: E402

REPOS = ("Tucsky/aggr", "Tucsky/aggr-server")


def main():
    for repo in REPOS:
        st, h, body, row = S.get(f"https://api.github.com/repos/{repo}", tag="repo_" + repo.replace("/", "_"))
        print(repo, "status", st, "ratelimit-remaining", h.get("x-ratelimit-remaining"))
        if st != 200:
            continue
        d = json.loads(body)
        lic = d.get("license") or {}
        print("  license:", lic.get("key"), "|", lic.get("name"), "| spdx", lic.get("spdx_id"))
        for k in ("default_branch", "homepage", "archived", "disabled", "pushed_at", "created_at", "updated_at",
                  "has_issues", "has_wiki", "has_discussions", "open_issues_count", "description"):
            print(f"  {k}: {d.get(k)}")
        br = d.get("default_branch")
        st2, h2, body2, row2 = S.get(f"https://api.github.com/repos/{repo}/git/trees/{br}?recursive=1",
                                     tag="tree_" + repo.replace("/", "_"))
        print("  tree status", st2)
        if st2 != 200:
            continue
        t = json.loads(body2)
        paths = [e["path"] for e in t.get("tree", []) if e.get("type") == "blob"]
        print("  files:", len(paths), "truncated:", t.get("truncated"))
        keys = ("readme", "license", "config", ".env", "docs/", "doc/", "contributing", "src/services/api",
                "src/storage", "src/server", "index.js", "package.json", "docker", "faq", "help", "about",
                "src/api", "historical", "src/utils/constants", "settings")
        for p in paths:
            pl = p.lower()
            if any(k in pl for k in keys) and "node_modules" not in pl and not pl.endswith((".png", ".svg", ".ico")):
                print("   ", p)


if __name__ == "__main__":
    main()
