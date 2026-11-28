"""KP-030 premise study, stage 1: VALIDATION of the study's evaluation path through the KP-030 wrapper, on perpetual
data only and with NO one-minute data present.

    .venv\\Scripts\\python.exe -I studies\\kp030\\kp030_validate.py [program stems ...]

For the three registered weekly top30 programs KP-029 validated on (gen003_w01_high_anchor,
gen003_x09_state_continuation, gen004_t09_gain_chasing) it builds the KP-030 study UData (kp030_features.study_udata
with H-M1's two-slot map and an EMPTY minute store: every minute slot unknown), obtains the weights from the kernel's
interpreter and full stage 1 on it, scores them through the reused KP-029 path (kp029_eval.measure, via kp030_eval)
and compares every reading with the row the sandbox logged for the same program, parameters and kernel hash in
ledger/sandbox_log.jsonl (read only; kp029's validate_evaluator.logged_row and compare, by import) and with the
numbers the plans printed. It then checks bit-identity of weights, known channel and engine run between the kernel's
own UData and the wrapper with the two-slot map, and with the four-slot map of H-M3 for the programs that read none
of the four slot columns (T-09 reads quote_volume, so the four-slot map changes its input by design: reported, not
compared).

Not a sandbox run: omr.sandbox and omr.evaluate are not imported; no ledger row is written; nothing is written under
ledger/ or data/; no one-minute file exists or is read. DEV rows only (load_udata("dev_end")). Output:
studies/kp030/validation_stage1.json (DEV numbers already logged, and counts) and a printed table.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
KP029 = ROOT / "studies" / "kp029"
for p in (str(ROOT), str(HERE), str(KP029)):
    if p not in sys.path:
        sys.path.insert(0, p)

import numpy as np  # noqa: E402

from omr import kernel_lock  # noqa: E402
from omr import lang as L  # noqa: E402
from omr import upipeline as UP  # noqa: E402

import kp030_eval as EV  # noqa: E402
import kp030_features as F  # noqa: E402
import kp030_minute as M  # noqa: E402
import validate_evaluator as V29  # noqa: E402   (KP-029's logged_row, compare, PRINTED; read-only reuse)

DEFAULT = V29.DEFAULT
MAP2 = F.slot_map_of("kp030_hm1_signed_jumps")
MAP4 = F.slot_map_of("kp030_hm3_buy_bunching")


def identity(prog, params: dict, ud, W_ref, kn_ref, slot_map: dict) -> dict:
    """Weights, known channel and engine run through the wrapper (empty minute store) against the kernel's own."""
    sud = F.study_udata(ud, M.DictMinute({}), slot_map)
    fpw = UP.Blocked(sud, "top30", fields=UP.program_fields(prog))
    Ww, _, kw = fpw.unit(prog, params)
    s, e = fpw.pos(EV.C.DEV_START), fpw.pos(EV.C.DEV_END)
    run_w = fpw.run(Ww, s, e)
    del fpw
    fpk = UP.Blocked(ud, "top30", fields=UP.program_fields(prog))
    run_k = fpk.run(W_ref, s, e)
    del fpk
    return {"weights_identical": bool(np.array_equal(Ww, W_ref)) and bool(np.array_equal(kw, kn_ref)),
            "engine_identical": bool(np.array_equal(run_w.equity, run_k.equity))
            and bool(np.array_equal(run_w.gross, run_k.gross))}


def main(argv=None):
    stems = (argv if argv is not None else sys.argv[1:]) or list(DEFAULT)
    kh = kernel_lock.require_kernel()["combined"]
    report = {"at": EV.now_utc(), "kernel_hash": kh, "study_hashes": EV.study_hashes(), "versions": EV.versions(),
              "minute_files_present": M.M1_ROOT.exists(), "slot_map_2": MAP2, "slot_map_4": MAP4, "programs": {}}
    out_path = HERE / "validation_stage1.json"
    for stem in stems:
        mem = EV.memory_kb()
        if not EV.memory_ok(mem):
            raise SystemExit(f"memory below the coordinator's floor: {mem}")
        prog = L.parse_file(ROOT / "strategies" / f"{stem}.omr")
        params = L.default_params(prog)
        log = V29.logged_row(stem, params, kh)
        t0 = time.time()
        ud = UP.load_udata("dev_end", fields=UP.program_fields(prog))
        sud = F.study_udata(ud, M.DictMinute({}), MAP2)              # the KP-030 wrapper, no minute data
        s1, st1 = EV.stage1(prog, params, sud)
        if st1.get("code") is not None:
            raise SystemExit(f"{stem}: stage 1 {st1}")
        rep = EV.measure(prog, params, sud, s1, g6_lags=True)
        fpk = UP.Blocked(ud, "top30", fields=UP.program_fields(prog))
        Wk, _, kk = fpk.unit(prog, params)
        del fpk
        wid = {"map2_vs_kernel_weights": bool(np.array_equal(Wk, s1["W"])) and bool(np.array_equal(kk, s1["known"]))}
        wid["map2"] = identity(prog, params, ud, Wk, kk, MAP2)
        reads4 = sorted(UP.program_fields(prog) & set(F.SLOT_COLUMNS))
        wid["fields_in_slot_columns"] = reads4
        wid["map4"] = identity(prog, params, ud, Wk, kk, MAP4) if not reads4 else "not compared: reads " + ",".join(reads4)
        rows = V29.compare(stem, rep, log)
        report["programs"][stem] = {"params": params, "logged_row_at": log.get("at"), "memory_kb": mem,
                                    "stage1": st1, "readings": rep, "wrapper": wid, "seconds": round(time.time() - t0, 1),
                                    "compare": [{"reading": a, "logged": b, "reproduced": c, "diff": d}
                                                for a, b, c, d in rows]}
        out_path.write_text(json.dumps(report, indent=1, sort_keys=True) + "\n", encoding="ascii", newline="\n")
        print(f"== {stem} {params}  stage 1 {st1}  wrapper {wid}  {report['programs'][stem]['seconds']} s")
        for a, b, c, d in rows:
            dd = "n/a" if d is None else f"{d:+.2e}"
            print(f"   {a:36s} logged {b!s:>24s}  reproduced {c!s:>24s}  diff {dd}")
        del ud, sud, s1
    worst, n_cmp = 0.0, 0
    for v in report["programs"].values():
        for row in v["compare"]:
            if row["diff"] is not None and not row["reading"].endswith("(printed)"):
                worst = max(worst, abs(row["diff"]))
                n_cmp += 1
    report["max_abs_diff_vs_log"] = worst
    report["logged_values_compared"] = n_cmp
    out_path.write_text(json.dumps(report, indent=1, sort_keys=True) + "\n", encoding="ascii", newline="\n")
    print(f"max |reproduced - logged| over {n_cmp} logged readings: {worst:.3e}")


if __name__ == "__main__":
    main()
