"""KP-037 stage F0: a read-only snapshot of a folder.

Usage: python -I f0_snapshot.py <folder> <out.json>

Walks the folder (symbolic links are not followed), takes for every file its
path relative to the folder, its size and its modification time (ns), and
writes: the count of files, the count of folders, the total bytes, the newest
and oldest modification time, and a SHA-256 over the sorted list of
"relative path | size | mtime_ns" lines. Nothing in the folder is opened;
only file metadata (stat) is read. The output file must lie outside the
folder.
"""
import datetime
import hashlib
import json
import os
import sys


def snapshot(root):
    root = os.path.abspath(root)
    lines = []
    n_files = 0
    n_dirs = 0
    total = 0
    newest = None
    oldest = None
    for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
        dirnames.sort()
        n_dirs += len(dirnames)
        for name in sorted(filenames):
            full = os.path.join(dirpath, name)
            try:
                st = os.lstat(full)
            except OSError:
                lines.append(os.path.relpath(full, root).replace(os.sep, "/") + "|ERR|ERR")
                n_files += 1
                continue
            rel = os.path.relpath(full, root).replace(os.sep, "/")
            lines.append("%s|%d|%d" % (rel, st.st_size, st.st_mtime_ns))
            n_files += 1
            total += st.st_size
            if newest is None or st.st_mtime_ns > newest:
                newest = st.st_mtime_ns
            if oldest is None or st.st_mtime_ns < oldest:
                oldest = st.st_mtime_ns
    lines.sort()
    h = hashlib.sha256()
    for ln in lines:
        h.update(ln.encode("utf-8", "surrogateescape"))
        h.update(b"\n")

    def fmt(ns):
        if ns is None:
            return None
        return datetime.datetime.fromtimestamp(ns / 1e9, datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    return {
        "files": n_files,
        "folders": n_dirs,
        "total_bytes": total,
        "newest_mtime_utc": fmt(newest),
        "oldest_mtime_utc": fmt(oldest),
        "sha256_sorted_path_size_mtime": h.hexdigest(),
    }


def main():
    if len(sys.argv) != 3:
        print("usage: f0_snapshot.py <folder> <out.json>")
        return 2
    root, out = sys.argv[1], sys.argv[2]
    if os.path.abspath(out).lower().startswith(os.path.abspath(root).lower() + os.sep):
        print("refused: output inside the folder")
        return 2
    snap = snapshot(root)
    snap["taken_utc"] = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    with open(out, "w", encoding="ascii", newline="\n") as f:
        json.dump(snap, f, indent=2, sort_keys=True)
        f.write("\n")
    print(json.dumps(snap, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
