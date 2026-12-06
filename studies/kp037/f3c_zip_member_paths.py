"""Working check: where do the .csv/.npy/.npz/.fits members of a zip sit (folder paths only, 3 levels)."""
import collections
import os
import sys
import zipfile

p = os.path.join(os.path.abspath(sys.argv[1]), "vebb_core.zip")
c = collections.Counter()
with zipfile.ZipFile(p) as zf:
    for zi in zf.infolist():
        ext = os.path.splitext(zi.filename)[1].lower()
        if ext in (".csv", ".npy", ".npz", ".fits"):
            parts = zi.filename.replace("\\", "/").split("/")
            c["/".join(parts[:5]) + " " + ext] += 1
for k, v in sorted(c.items()):
    print(v, k)
