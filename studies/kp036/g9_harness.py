"""KP-036, generation 9, round 1, stage 1: THE HARNESS CHECK (D3; generations/gen009/PLAN.md section 5).

    .venv\\Scripts\\python.exe -I studies\\kp036\\g9_harness.py

For three registered weekly top30 programs (gen003_w01_high_anchor, gen003_x09_state_continuation,
gen004_t09_gain_chasing) the weights come from the kernel's own interpreter on the kernel's own top30 unit
(omr.upipeline.load_udata("dev_end"), Blocked(ud, "top30").unit, DEV rows only, no ValHandle), and are then scored
THROUGH THE STUDY'S PATH: the study's own loader and engine arrays for the unit's symbols (g9_panel.build_store,
g9_panel.Panel.engine), the kernel's engine at the kernel's top30 rate (12.5 bps) through g9_eval.score. The logged
DEV readings (generations/gen004/PLAN.md, version 2, validation table, kernel d09812fdec752a17) must be reproduced
within 0.10 in DEV Sharpe (KP-029's tolerance); every other reading is compared and reported. Also: the study's
membership code (g9_panel.band_member_mask with band top30, the same function that builds arena B) and the kernel's
freshness and usable rules must give the kernel's in-play mask (Blocked.inplay()) exactly; and the kernel's own
Blocked.run of the same weights is recorded beside the study's run (equity compared bit for bit).

Not a sandbox run: omr.sandbox and omr.evaluate are never imported; nothing is written under ledger/ or data/.
Output: studies/kp036/g9_harness_stage1.json (DEV numbers of the three registered programs, counts, hashes).
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for p in (str(ROOT), str(HERE)):
    if p not in sys.path:
        sys.path.insert(0, p)

import numpy as np  # noqa: E402

from omr import constants as C  # noqa: E402
from omr import kernel_lock  # noqa: E402
from omr import lang as L  # noqa: E402
from omr import pipeline as PL  # noqa: E402
from omr import stats as S  # noqa: E402
from omr import universe as U  # noqa: E402
from omr import upipeline as UP  # noqa: E402

import g9_eval as EV  # noqa: E402
import g9_panel as G  # noqa: E402

OUT = HERE / "g9_harness_stage1.json"
TOL = 0.10
# Logged by the sandbox under kernel d09812fdec752a17 and reproduced to the bit by the KP-029 study
# (generations/gen004/PLAN.md, PLAN version 2, "Validation" table); years, gross and costs as the plans printed them.
LOGGED = {
    "gen003_w01_high_anchor": {"dev_sharpe": 1.557518, "direction_changes_dev": 1198, "rebalances": 571,
                               "funding_paid_gross": 0.731965, "funding_received_gross": 0.793809,
                               "years": (3.721, 1.831, -2.093), "avg_gross": 0.855, "costs": 0.3024},
    "gen003_x09_state_continuation": {"dev_sharpe": 1.618957, "direction_changes_dev": 1433, "rebalances": 636,
                                      "funding_paid_gross": 0.622642, "funding_received_gross": 0.687370,
                                      "years": (2.312, 1.532, 1.025), "avg_gross": 0.855, "costs": 0.3138},
    "gen004_t09_gain_chasing": {"dev_sharpe": 1.101843, "direction_changes_dev": 980, "rebalances": 578,
                                "funding_paid_gross": 0.482490, "funding_received_gross": 0.505771,
                                "years": (0.743, 2.325, -0.926), "avg_gross": 0.853, "costs": 0.1669},
}


def main() -> int:
    m = EV.memory_kb()
    print(f"memory: physical {m['phys_kb']} KB, commit {m['commit_kb']} KB")
    if not EV.memory_ok(m):
        print("STOP: under the heavy-step memory floor (1,000,000 KB physical, 4,000,000 KB commit); nothing run")
        return 2
    t0 = time.time()
    lock = kernel_lock.read_lock()
    progs = {stem: L.parse_file(ROOT / "strategies" / f"{stem}.omr") for stem in LOGGED}
    fields = set().union(*(UP.program_fields(p) for p in progs.values()))
    ud = UP.load_udata("dev_end", fields=fields, log=print)
    out = {"what": "KP-036 stage 1 harness check (D3): registered weekly top30 programs, weights from the kernel's "
                   "interpreter, scored through the study's path", "kernel_combined": lock["combined"],
           "tolerance_dev_sharpe": TOL, "programs": {}}
    store = None
    pan = None
    for stem, prog in progs.items():
        params = L.default_params(prog)
        fp = UP.Blocked(ud, "top30", fields=UP.program_fields(prog))
        W, _, _ = fp.unit(prog, params, raw_rows=0)
        s, e = fp.pos(C.DEV_START), fp.pos(C.DEV_END)
        run_k = fp.run(W, s, e)
        sh_k = S.sharpe(run_k.daily_returns())
        inplay_k = fp.inplay()
        if store is None:
            store = G.build_store(panel_symbols=list(fp.symbols), log=print)
            pan = G.Panel(store, list(fp.symbols))
            mem = G.membership(store)
            M, _ = G.band_member_mask(mem, "top30", pan.ns, pan.symbols)
            mine_inplay = M & pan.tradable
            P_k, _ = U.inplay_matrix(mem, "top30", pan.ns, pan.symbols, pan.tradable)
        if list(fp.symbols) != list(pan.symbols):
            raise SystemExit("panel symbols differ from the kernel's top30 panel")
        off = int(pan.grid.get_loc(G.T(C.UNIVERSE_START)))
        if not pan.grid[off:].equals(fp.grid):
            raise SystemExit("grids differ")
        Wm = np.zeros((len(pan.grid), len(pan.symbols)))
        Wm[off:] = W
        rd = EV.score(Wm, pan, EV.COST_KERNEL_TOP30)
        eng = dict(pan.engine())
        eng["index"] = pan.grid
        run_m = EV.run_engine(UP.uweights(Wm), eng, off + s, off + e, EV.COST_KERNEL_TOP30)
        lg = LOGGED[stem]
        years = {y["year"]: y["sharpe"] for y in rd["years"]}
        cmp = {
            "dev_sharpe": {"logged": lg["dev_sharpe"], "study": rd["dev_sharpe"], "kernel_blocked_run": sh_k,
                           "diff_study_minus_logged": rd["dev_sharpe"] - lg["dev_sharpe"]},
            "direction_changes_dev": {"logged": lg["direction_changes_dev"], "study": rd["direction_changes_dev"],
                                      "kernel": PL.direction_changes(W, s - 1, e - 1)},
            "rebalances": {"logged": lg["rebalances"], "study": rd["rebalances"], "kernel_blocked_run": run_k.n_rebalances},
            "funding_paid_gross": {"logged": lg["funding_paid_gross"], "study": rd["funding_paid_gross"]},
            "funding_received_gross": {"logged": lg["funding_received_gross"], "study": rd["funding_received_gross"]},
            "years_sharpe": {"printed": list(lg["years"]), "study": [round(years.get(y, float("nan")), 3)
                                                                       for y in (2020, 2021, 2022)]},
            "avg_gross": {"printed": lg["avg_gross"], "study": round(rd["avg_gross"], 3)},
            "costs": {"printed": lg["costs"], "study": round(rd["costs"], 4)},
            "avg_net": {"study": round(rd["avg_net"], 3)},
            "equity_bit_identical_to_kernel_blocked_run": bool(np.array_equal(run_m.equity, run_k.equity)),
            "equity_max_abs_diff_to_kernel_blocked_run": float(np.max(np.abs(run_m.equity - run_k.equity))),
            "equity_first_row_differing": (str(pan.grid[off + s + int(np.nonzero(run_m.equity != run_k.equity)[0][0])])
                                           if not np.array_equal(run_m.equity, run_k.equity) else None),
            "kernel_blocked_run_sharpe_minus_study": float(sh_k - rd["dev_sharpe"]),
            "inplay_equal_to_kernel": bool(np.array_equal(mine_inplay[off:], inplay_k)),
            "inplay_equal_to_kernel_inplay_matrix": bool(np.array_equal(mine_inplay, P_k)),
        }
        ok = (abs(cmp["dev_sharpe"]["diff_study_minus_logged"]) <= TOL and cmp["inplay_equal_to_kernel"]
              and cmp["inplay_equal_to_kernel_inplay_matrix"])
        cmp["pass"] = bool(ok)
        out["programs"][stem] = cmp
        print(f"{stem}: logged {lg['dev_sharpe']:.6f}  study {rd['dev_sharpe']:.6f}  kernel run {sh_k:.6f}  "
              f"diff {cmp['dev_sharpe']['diff_study_minus_logged']:+.2e}  dir.ch {rd['direction_changes_dev']} "
              f"(logged {lg['direction_changes_dev']})  rebal {rd['rebalances']} ({lg['rebalances']})  "
              f"equity==kernel {cmp['equity_bit_identical_to_kernel_blocked_run']}  inplay==kernel "
              f"{cmp['inplay_equal_to_kernel']}  -> {'PASS' if ok else 'FAIL'}")
        del fp, W, run_k, inplay_k
    out["pass"] = all(v["pass"] for v in out["programs"].values())
    out["rows_dropped_at_cut"] = store.dropped
    out["study_files_sha256"] = EV.study_hashes()
    out["versions"] = EV.versions()
    out["seconds"] = round(time.time() - t0, 1)
    out["at"] = EV.now_utc()
    OUT.write_text(json.dumps(out, indent=1, sort_keys=True) + "\n", encoding="ascii", newline="\n")
    print(f"harness {'PASS' if out['pass'] else 'FAIL'}; wrote {OUT.name} in {out['seconds']} s")
    return 0 if out["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
