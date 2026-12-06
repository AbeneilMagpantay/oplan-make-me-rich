"""KP-037 stage F1b: list the files directly inside chosen subfolders (metadata only).

Usage: python -I f1b_list.py <folder> <subpath> [<subpath> ...]
       (use "." for the folder itself)

For each subpath prints the subfolder names with their file counts and bytes
(recursive), then each file directly inside with size and change day. Names
that may point to a secret are masked. No file is opened.
"""
import datetime
import fnmatch
import os
import sys

SECRET = [".env", ".env.*", "*.env", "*.pem", "*.key", "*.ppk", "id_rsa*", "id_ed25519*",
          "known_hosts", "authorized_keys", "*credential*", "*secret*", "*token*", "*.session",
          "*.keystore", "*.pfx", "*.p12", ".netrc", "*apikey*", "*api_key*", "*password*",
          "*passwd*", "*cookie*", "*wallet*"]


def masked(name):
    low = name.lower()
    for p in SECRET:
        if fnmatch.fnmatchcase(low, p):
            return name[0] + "*" * (len(name) - 1) + "  [secret-like, not opened]"
    return name


def tree_size(path):
    n = 0
    b = 0
    for dp, dn, fn in os.walk(path, followlinks=False):
        for f in fn:
            try:
                st = os.lstat(os.path.join(dp, f))
            except OSError:
                continue
            n += 1
            b += st.st_size
    return n, b


def main():
    root = os.path.abspath(sys.argv[1])
    for sub in sys.argv[2:]:
        base = os.path.join(root, sub)
        print("== %s ==" % sub)
        entries = sorted(os.listdir(base))
        for e in entries:
            full = os.path.join(base, e)
            if os.path.isdir(full) and not os.path.islink(full):
                n, b = tree_size(full)
                print("  [dir] %-50s files=%d bytes=%d" % (e, n, b))
        for e in entries:
            full = os.path.join(base, e)
            if os.path.isfile(full):
                st = os.lstat(full)
                d = datetime.datetime.fromtimestamp(st.st_mtime, datetime.timezone.utc).strftime("%Y-%m-%d")
                print("  %-60s %12d %s" % (masked(e), st.st_size, d))
    return 0


if __name__ == "__main__":
    sys.exit(main())
