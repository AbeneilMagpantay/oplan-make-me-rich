"""KP-037 stage F1: a masked inventory of a folder (metadata only).

Usage: python -I f1_inventory.py <folder> <out_dir>

Opens no file in the folder; reads only names, sizes and modification times.
Prints and writes to <out_dir>/inventory_unmasked.txt (a working file, kept
out of version control):
  - per top-level entry: files, bytes, oldest and newest change day;
  - per file kind (extension): files, bytes, oldest and newest change day;
  - a tree to depth 4 (folders only) with files and bytes below each;
  - blocks that are only counted (.git, node_modules, virtual environments,
    caches): files and bytes;
  - files whose name or kind may hold a secret, by masked name and size;
  - the 40 most recently changed files outside the counted-only blocks.
"""
import collections
import datetime
import fnmatch
import os
import sys

SKIP_DIRS = {
    ".git", "node_modules", "venv", ".venv", "env", ".env", "__pycache__",
    ".mypy_cache", ".pytest_cache", ".ipynb_checkpoints", "site-packages",
    ".cache", ".tox", ".ruff_cache", ".next", ".parcel-cache", "Lib",
    ".idea", ".vscode",
}

SECRET_PATTERNS = [
    ".env", ".env.*", "*.env", "*.pem", "*.key", "*.ppk", "id_rsa*", "id_ed25519*",
    "id_ecdsa*", "id_dsa*", "known_hosts", "authorized_keys", "*credential*",
    "*secret*", "*token*", "*.session", "*.session-journal", "*.keystore", "*.jks",
    "*.pfx", "*.p12", ".netrc", "_netrc", ".pgpass", "*.kdbx", "*apikey*",
    "*api_key*", "*api-key*", "*password*", "*passwd*", "*cookie*", "*.ovpn",
    "*wallet*", "*.sqlite-wal",
]
SECRET_DIR_PARTS = {".aws", ".azure", ".gcloud", "gcloud", ".kube", ".ssh", ".docker", ".gnupg"}


def day(ns):
    return datetime.datetime.fromtimestamp(ns / 1e9, datetime.timezone.utc).strftime("%Y-%m-%d")


def is_secret(rel_parts, name):
    low = name.lower()
    for p in SECRET_PATTERNS:
        if fnmatch.fnmatchcase(low, p):
            return p
    for part in rel_parts[:-1]:
        if part.lower() in SECRET_DIR_PARTS:
            return "dir:" + part.lower()
    return None


def mask_name(name):
    if len(name) <= 2:
        return "*" * len(name)
    return name[0] + "*" * (len(name) - 1)


def main():
    if len(sys.argv) != 3:
        print("usage: f1_inventory.py <folder> <out_dir>")
        return 2
    root = os.path.abspath(sys.argv[1])
    out_dir = sys.argv[2]
    top = collections.defaultdict(lambda: [0, 0, None, None])
    ext = collections.defaultdict(lambda: [0, 0, None, None])
    tree = collections.defaultdict(lambda: [0, 0])
    skipped = collections.defaultdict(lambda: [0, 0])
    secrets = []
    recent = []

    def upd(rec, size, mt):
        rec[0] += 1
        rec[1] += size
        if rec[2] is None or mt < rec[2]:
            rec[2] = mt
        if rec[3] is None or mt > rec[3]:
            rec[3] = mt

    for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
        reldir = os.path.relpath(dirpath, root)
        parts = [] if reldir == "." else reldir.split(os.sep)
        keep = []
        for d in dirnames:
            if d in SKIP_DIRS:
                n = 0
                b = 0
                for dp2, dn2, fn2 in os.walk(os.path.join(dirpath, d), followlinks=False):
                    for f2 in fn2:
                        try:
                            st2 = os.lstat(os.path.join(dp2, f2))
                        except OSError:
                            continue
                        n += 1
                        b += st2.st_size
                        rel2 = os.path.relpath(os.path.join(dp2, f2), root).split(os.sep)
                        if d != ".git":
                            hit = is_secret(rel2, f2)
                            if hit:
                                secrets.append(("/".join(rel2[:-1]), mask_name(f2), hit, st2.st_size))
                skipped["/".join(parts + [d])] = [n, b]
            else:
                keep.append(d)
        dirnames[:] = sorted(keep)
        for name in filenames:
            full = os.path.join(dirpath, name)
            try:
                st = os.lstat(full)
            except OSError:
                continue
            relparts = parts + [name]
            topname = relparts[0] if len(relparts) > 1 else "(root files)"
            e = os.path.splitext(name)[1].lower() or "(none)"
            upd(top[topname], st.st_size, st.st_mtime_ns)
            upd(ext[e], st.st_size, st.st_mtime_ns)
            for depth in range(1, min(len(parts), 4) + 1):
                key = "/".join(parts[:depth])
                tree[key][0] += 1
                tree[key][1] += st.st_size
            hit = is_secret(relparts, name)
            if hit:
                secrets.append(("/".join(parts), mask_name(name), hit, st.st_size))
            recent.append((st.st_mtime_ns, "/".join(relparts), st.st_size))

    lines = []
    lines.append("== per top-level entry (files, bytes, oldest day, newest day) ==")
    for k in sorted(top):
        r = top[k]
        lines.append("%-40s %7d %14d %s %s" % (k, r[0], r[1], day(r[2]), day(r[3])))
    lines.append("")
    lines.append("== per extension ==")
    for k in sorted(ext, key=lambda x: -ext[x][1]):
        r = ext[k]
        lines.append("%-14s %7d %14d %s %s" % (k, r[0], r[1], day(r[2]), day(r[3])))
    lines.append("")
    lines.append("== tree to depth 4 (files, bytes below) ==")
    for k in sorted(tree):
        lines.append("%-70s %7d %14d" % (k, tree[k][0], tree[k][1]))
    lines.append("")
    lines.append("== counted-only blocks (files, bytes) ==")
    for k in sorted(skipped):
        lines.append("%-70s %7d %14d" % (k, skipped[k][0], skipped[k][1]))
    lines.append("")
    lines.append("== secret-like files (folder, masked name, rule, bytes); none opened ==")
    for s in sorted(secrets):
        lines.append("%-60s %-30s %-16s %d" % s)
    lines.append("")
    lines.append("== 40 most recently changed files (outside counted-only blocks) ==")
    recent.sort(reverse=True)
    for mt, rel, size in recent[:40]:
        lines.append("%s %12d %s" % (datetime.datetime.fromtimestamp(mt / 1e9, datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), size, rel))
    text = "\n".join(lines) + "\n"
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "inventory_unmasked.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    sys.stdout.write(text.encode("ascii", "replace").decode("ascii"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
