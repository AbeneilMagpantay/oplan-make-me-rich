"""KP-037 follow-up: masked, digit-hidden search inside NAMED code files only.

Usage: python -I f6_grep_files.py <folder> <pattern_file> <relpath> [<relpath> ...]

Prints file:line: text for lines matching any pattern (one regular expression
per line in <pattern_file>), with the same masking as f2_text.py and every run
of digits replaced with '#', except calendar days written YYYY-MM-DD. Refuses
data, log, archive and secret-like files. Writes nothing.
"""
import os
import re
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import f2_text  # noqa: E402  (this stage's own reader; read-only)


def main():
    root = os.path.abspath(sys.argv[1])
    with open(sys.argv[2], "r", encoding="utf-8") as f:
        pats = [re.compile(p.rstrip("\n")) for p in f if p.strip()]
    for rel in sys.argv[3:]:
        why = f2_text.refused(rel)
        if why:
            print("%s: refused (%s)" % (rel, why))
            continue
        with open(os.path.join(root, rel), "r", encoding="utf-8", errors="replace") as fh:
            for i, ln in enumerate(fh, 1):
                if any(p.search(ln) for p in pats):
                    print("%s:%d: %s" % (rel, i, f2_text.hide_digits(f2_text.mask(ln.strip()))[:200]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
