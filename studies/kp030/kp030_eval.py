"""KP-030 premise study (generation 5, round 1): the EVALUATOR. NOT kernel code; nothing in omr/ imports it.

It REUSES KP-029's scoring path by import, unchanged (studies/kp029/kp029_eval.py, which reproduced 60 logged
sandbox readings of three registered programs to the last bit): the kernel's stage 1 (kp029_eval.stage1 ->
omr.upipeline.stage1_u), every DEV reading (kp029_eval.measure: Blocked.run, stats, the benchmark, G2 and G4,
dev_speed_limit, dev_names_held, dev_paired_lags, next30_score), the screen W1..W8 with the floor before costs at
1.85 (kp029_eval.screen), the corner rule and the control margin of 0.5 (kp029_eval.corner_ok / control_ok), the
truncation cuts (kp029_eval.truncation_cuts: 6 fixed + 2 random) and the memory check. KP-030's rule is the same
screen (one screen for all, W2's floor 1.85, corners by S10, control beaten by at least 0.5 before costs), so no
threshold is restated here; the numbers are read from kp029_eval and checked by the synthetic tests.

What is new here: the study's truncation test for the minute slots (guard D2 of PLAN version 1), and the sha256
of KP-030's files. kp029_eval.truncation_test is not general enough (it rebuilds KP-029's spot slots); this one
takes the slot map and the minute store and otherwise follows it line for line.
"""
from __future__ import annotations

import hashlib
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
KP029 = ROOT / "studies" / "kp029"
for p in (str(ROOT), str(HERE), str(KP029)):
    if p not in sys.path:
        sys.path.insert(0, p)

from omr import pipeline as PL  # noqa: E402
from omr import upipeline as UP  # noqa: E402

import kp029_eval as EV29  # noqa: E402
import kp030_features as F  # noqa: E402

C = EV29.C
stage1 = EV29.stage1
measure = EV29.measure
pre_cost = EV29.pre_cost
screen = EV29.screen
corner_ok = EV29.corner_ok
control_ok = EV29.control_ok
truncation_cuts = EV29.truncation_cuts
memory_kb = EV29.memory_kb
memory_ok = EV29.memory_ok
versions = EV29.versions
now_utc = EV29.now_utc
FIXED_CUTS = EV29.FIXED_CUTS
RANDOM_CUTS = EV29.RANDOM_CUTS

STUDY_FILES = ("kp030_minute.py", "kp030_features.py", "kp030_eval.py", "kp030_run.py", "kp030_download.py",
               "kp030_validate.py", "kp030_synthetic_tests.py", "listing_stage0.py", "listing_stage0.json")
KP029_FILES = ("kp029_eval.py", "kp029_features.py", "kp029_spot.py")


def study_hashes() -> dict:
    out = {}
    for name in STUDY_FILES:
        p = HERE / name
        out[name] = hashlib.sha256(p.read_bytes()).hexdigest() if p.exists() else None
    for p in sorted((HERE / "programs").glob("*.omr")):
        out["programs/" + p.name] = hashlib.sha256(p.read_bytes()).hexdigest()
    for name in KP029_FILES:                                   # the reused path, byte for byte
        out["kp029/" + name] = hashlib.sha256((KP029 / name).read_bytes()).hexdigest()
    return out


def truncation_test(prog, params: dict, ud_kernel, store, slot_map: dict, s1: dict, cut_rows: list,
                    shift_hours: int = 0) -> dict:
    """For each cut T: rebuild the study's input with EVERY perpetual row after T dropped and the minute pieces
    rebuilt from the minute rows up to T (open time before T + 1 hour), evaluate the program by the kernel's block
    path up to T, and require the weights, raw signal and known channel of every row up to T to equal the full
    run's bit for bit. shift_hours: only the synthetic negative test uses it (a deliberate look-ahead)."""
    grid = s1["grid"]
    W, raw, kn = s1["W"], s1["raw"], s1["known"]
    res = []
    for c in cut_rows:
        cut = grid[c]
        if hasattr(store, "clear_cut"):
            store.clear_cut()
        udt = F.study_udata(ud_kernel, store, slot_map, cut=cut, shift_hours=shift_hours)
        fpt = UP.Blocked(udt, "top30", fields=UP.program_fields(prog))
        if list(fpt.symbols) != list(s1["symbols"]):
            res.append({"cut": str(cut), "equal": False, "why": "panel symbols differ"})
            continue
        wt, rt, kt = fpt.unit(prog, params, upto=cut)
        eq = (wt.shape == W[:c + 1].shape and bool(np.array_equal(wt, W[:c + 1]))
              and PL.same_rows(rt, raw[:c + 1]) and bool(np.array_equal(kt, kn[:c + 1])))
        res.append({"cut": str(cut), "equal": bool(eq), "known_rows_compared": int(kn[:c + 1].any(axis=1).sum())})
        del fpt, udt
    if hasattr(store, "clear_cut"):
        store.clear_cut()
    return {"pass": bool(res) and all(x["equal"] for x in res), "cuts": res}


def minute_known_share(fp, inplay: np.ndarray, s: int, e: int):
    """Share of in-play (symbol, DEV row) cells whose slot `volume` is known (finite): kp029_eval's coverage reading,
    which reads the `volume` slot; every KP-030 program has a slot there."""
    return EV29._spot_coverage(fp, inplay, s, e)
