"""KP-044 rule 9, generation 14, round 1: A PRE-CHECK on the real DEV rows (stage 1). NOT kernel code.

    python -I studies/kp044_dev/g14_precheck.py [G1 ...]

For each of the four books (or the ones named): a sample of the cuts of the truncation test, and the book written a second time. It shows whether the
weights come out the same, how long it takes and how much memory it needs. No return and no result is computed or shown.
"""
from __future__ import annotations

import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import g14_book as B  # noqa: E402  (puts the kernel and generation 12's files on the path)
import g12_eval as EV  # noqa: E402
import g12_panel as G  # noqa: E402
import g14_counts as N  # noqa: E402


def main(sample=40):
    if not EV.memory_ok(EV.memory_kb(), light=True):
        sys.exit(f"too little memory free now: {EV.memory_kb()}")
    st = G.build_store("T", strict=True)
    for run in sys.argv[1:] or B.RUNS:
        W, syms, g, det = B.build(st, run)
        cuts = EV.truncation_cuts(g, W)
        some = cuts["cuts"][::max(1, len(cuts["cuts"]) // sample)]
        t0 = time.time()
        tt = EV.truncation_test(lambda s, run=run: B.build(s, run)[:3], st, W, syms, g, some)
        each = (time.time() - t0) / len(some)
        bc = B.book_check(det, W, int(g.get_loc(G.DEV_START)) - 1)
        print(f"{run}: truncation at {tt['cuts']} of {len(cuts['cuts'])} cuts {'holds' if tt['pass'] else 'FAILS'} ({each:.2f} s a cut, "
              f"{each * len(cuts['cuts']) / 60:.0f} min for all); second writing {'agrees' if bc['pass'] else 'DIFFERS'} in {bc['events']} events; "
              f"most memory committed {N.peak_mb()} MB", flush=True)


if __name__ == "__main__":
    main()
