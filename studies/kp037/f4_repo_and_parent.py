"""KP-037 stage F4: repository facts and what sits beside the folder (metadata only).

Usage: python -I f4_repo_and_parent.py <folder> <out_dir>

- Reads <folder>/.git/config as text inside this program only and prints the
  KIND of each remote's host (never the address itself), plus the count of
  local branches and whether a remote-tracking ref exists.
- Lists the entries of the folder's parent: name and size (folders: file
  count, bytes, file kinds by extension, oldest and newest change day), from
  file metadata only; nothing in the parent is opened. Names that may point
  to a secret are masked, and any market symbol other than BTC or ETH inside a
  name is replaced by MKT? (the parent is not part of the numbered list).
Writes <out_dir>/repo_parent.json.
"""
import collections
import datetime
import fnmatch
import json
import os
import re
import sys

SECRET = [".env", ".env.*", "*.env", "*.pem", "*.key", "*.ppk", "id_rsa*", "id_ed25519*",
          "known_hosts", "authorized_keys", "*credential*", "*secret*", "*token*", "*.session",
          "*.keystore", "*.pfx", "*.p12", ".netrc", "*apikey*", "*api_key*", "*password*",
          "*passwd*", "*cookie*", "*wallet*"]
RX_SYM = re.compile(r"(?<![A-Za-z0-9])([A-Za-z0-9]{2,15})(USDT|USDC|BUSD|USD|PERP)(?![a-z])", re.I)


def mask_name(name):
    low = name.lower()
    for p in SECRET:
        if fnmatch.fnmatchcase(low, p):
            return name[0] + "*" * (len(name) - 1) + " [secret-like]"

    def sub(m):
        base = m.group(1).upper()
        if base in ("BTC", "ETH", "XBT") or base.startswith("BTC") and len(base) == 3:
            return m.group(0)
        return "MKT?" + m.group(2)
    return RX_SYM.sub(sub, name)


def host_kind(url):
    u = url.strip().lower()
    if "github.com" in u:
        return "a public code host (GitHub)"
    if "gitlab" in u:
        return "a public code host (GitLab)"
    if "bitbucket" in u:
        return "a public code host (Bitbucket)"
    if u.startswith(("/", ".", "file:")) or re.match(r"^[a-z]:[\\/]", u):
        return "a local path"
    return "another host"


def day(ts):
    return datetime.datetime.fromtimestamp(ts, datetime.timezone.utc).strftime("%Y-%m-%d")


def main():
    root = os.path.abspath(sys.argv[1])
    out_dir = sys.argv[2]
    res = {}
    gitdir = os.path.join(root, ".git")
    res["is_git_repository"] = os.path.isdir(gitdir)
    remotes = []
    if os.path.isfile(os.path.join(gitdir, "config")):
        cur = None
        with open(os.path.join(gitdir, "config"), "r", encoding="utf-8", errors="replace") as f:
            for line in f:
                s = line.strip()
                m = re.match(r'^\[remote\s+"([^"]+)"\]', s)
                if m:
                    cur = {"remote_name_is_origin": m.group(1) == "origin", "host_kind": None}
                    remotes.append(cur)
                    continue
                if s.startswith("["):
                    cur = None
                    continue
                if cur is not None and re.match(r"^url\s*=", s):
                    cur["host_kind"] = host_kind(s.split("=", 1)[1])
                    cur["url_embeds_credentials"] = "@" in s.split("=", 1)[1] and "://" in s and \
                        s.split("://", 1)[1].split("/", 1)[0].count("@") > 0
    res["remotes"] = remotes
    heads = os.path.join(gitdir, "refs", "heads")
    n_heads = 0
    if os.path.isdir(heads):
        for dp, dn, fn in os.walk(heads):
            n_heads += len(fn)
    res["local_branch_ref_files"] = n_heads
    res["remote_tracking_refs_present"] = os.path.isdir(os.path.join(gitdir, "refs", "remotes"))

    parent = os.path.dirname(root)
    entries = []
    for name in sorted(os.listdir(parent)):
        p = os.path.join(parent, name)
        if os.path.abspath(p) == root:
            entries.append({"name": "(the old project folder itself)", "kind": "folder"})
            continue
        if os.path.isdir(p) and not os.path.islink(p):
            n = 0
            b = 0
            exts = collections.Counter()
            lo = None
            hi = None
            for dp, dn, fn in os.walk(p, followlinks=False):
                for f in fn:
                    try:
                        st = os.lstat(os.path.join(dp, f))
                    except OSError:
                        continue
                    n += 1
                    b += st.st_size
                    exts[os.path.splitext(f)[1].lower() or "(none)"] += 1
                    lo = st.st_mtime if lo is None or st.st_mtime < lo else lo
                    hi = st.st_mtime if hi is None or st.st_mtime > hi else hi
            entries.append({"name": mask_name(name), "kind": "folder", "files": n, "bytes": b,
                            "file_kinds": dict(exts.most_common(12)),
                            "oldest_change_day": day(lo) if lo else None,
                            "newest_change_day": day(hi) if hi else None})
        else:
            st = os.lstat(p)
            entries.append({"name": mask_name(name), "kind": "file", "bytes": st.st_size,
                            "change_day": day(st.st_mtime)})
    res["parent_entries"] = entries
    res["code_refers_to_sibling_Data_5m_exists"] = os.path.isdir(os.path.join(parent, "Data", "5m"))
    res["code_refers_to_sibling_Data_15m_exists"] = os.path.isdir(os.path.join(parent, "Data", "15m"))
    with open(os.path.join(out_dir, "repo_parent.json"), "w", encoding="ascii", newline="\n") as f:
        json.dump(res, f, indent=1, sort_keys=True)
        f.write("\n")
    print(json.dumps(res, indent=1, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
