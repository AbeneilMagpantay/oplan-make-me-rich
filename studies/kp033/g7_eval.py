"""KP-033, generation 7, round 1: the EVALUATOR for unit core. NOT kernel code; nothing in omr/ imports it.

It scores a study program exactly as the core DEV sandbox does (omr/sandbox.py, the core branch), by CALLING the
kernel's own functions in the same order; nothing of the kernel is copied, patched or replaced, and omr.sandbox and
omr.evaluate are never imported or run (no ledger row is ever written):

  data      omr.datasets.load_frames(CORE, PROGRAM_EXTRA, upto="dev_end") and load_liqs(CORE, upto="dev_end"): the
            kernel's own frames under the DEV ceiling; the study replaces two slot columns (g7_fields) and passes the
            frames to the kernel's functions, the core unit's form of the loader argument
  stage 1   omr.pipeline.stage1 (truncation self-check over 24 random cuts + DEV end, start cuts, activity_dev)
  run       omr.pipeline.Market(frames, liq, grid, CORE).run(W, DEV start, DEV end) -> omr.stats.summary,
            per_year; the benchmark long 1/2 each, as the sandbox prints it

What the core sandbox prints and the screen reads (generations/gen006/PLAN.md 3.1 and 3.2, the same items here):
DEV Sharpe after costs, avg gross, avg net (the average exposure), costs, funding, rebalances, liquidated, the year
table (2020, 2021, 2022 = 2022H1). Also here: the study's own truncation test (guard D2 of the plan) and the
tripwire (decisions with no input, from the masks alone).
"""
from __future__ import annotations

import ctypes
import datetime as dt
import hashlib
import math
import platform
import secrets
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for p in (str(ROOT), str(HERE)):
    if p not in sys.path:
        sys.path.insert(0, p)

from omr import constants as C  # noqa: E402
from omr import pipeline as PL  # noqa: E402
from omr import stats as S  # noqa: E402

import g7_fields as F  # noqa: E402

# ---------------------------------------------------------------- the screen (KP-033; generations/gen006/PLAN.md 3.2)
S1_NET = 0.200          # |avg net| <= 0.200
S2_SHARPE = 1.500       # DEV Sharpe after costs >= 1.500
S4_MARGIN = 1.000       # idea minus control >= 1.000
S5_STALE = 0.5          # stale copy < 0.5 x the idea
FIXED_CUTS = ("2020-03-15 23:00", "2020-11-01 22:00", "2021-05-19 13:00", "2021-11-28 23:00", "2022-05-11 07:00",
              "2022-06-29 23:00")
RANDOM_CUTS = 2
STUDY_FILES = ("g7_client.py", "g7_fetch.py", "g7_venues.py", "g7_fields.py", "g7_eval.py", "g7_run.py",
               "g7_synthetic_tests.py")


def T(s) -> pd.Timestamp:
    return PL.T(s) if isinstance(s, str) else pd.Timestamp(s).tz_convert("UTC").as_unit("ns")


def _f(x):
    if x is None:
        return None
    x = float(x)
    return x if math.isfinite(x) else (None if math.isnan(x) else ("inf" if x > 0 else "-inf"))


def now_utc() -> str:
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def memory_kb() -> dict:
    class MS(ctypes.Structure):
        _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong),
                    ("ullTotalPhys", ctypes.c_ulonglong), ("ullAvailPhys", ctypes.c_ulonglong),
                    ("ullTotalPageFile", ctypes.c_ulonglong), ("ullAvailPageFile", ctypes.c_ulonglong),
                    ("ullTotalVirtual", ctypes.c_ulonglong), ("ullAvailVirtual", ctypes.c_ulonglong),
                    ("ullAvailExtendedVirtual", ctypes.c_ulonglong)]
    try:
        m = MS()
        m.dwLength = ctypes.sizeof(MS)
        if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)):
            return {"phys_kb": int(m.ullAvailPhys // 1024), "commit_kb": int(m.ullAvailPageFile // 1024)}
    except Exception:
        pass
    return {"phys_kb": None, "commit_kb": None}


def study_hashes() -> dict:
    out = {}
    for name in STUDY_FILES:
        p = HERE / name
        out[name] = hashlib.sha256(p.read_bytes()).hexdigest() if p.exists() else None
    for p in sorted((HERE / "programs").glob("*.omr")):
        out["programs/" + p.name] = hashlib.sha256(p.read_bytes()).hexdigest()
    return out


def versions() -> dict:
    return {"python": platform.python_version(), "numpy": np.__version__, "pandas": pd.__version__}


def load_kernel_core():
    """The kernel's core frames and liquidation ratios, DEV ceiling (the kernel's loaders, literal ceiling)."""
    from omr import datasets as D
    frames = D.load_frames(C.CORE, D.PROGRAM_EXTRA, upto="dev_end")
    liq = D.load_liqs(C.CORE, upto="dev_end")
    return frames, liq


# ---------------------------------------------------------------- evaluation (the core sandbox's calls)
def stage1(prog, params: dict, sframes: dict, seed=None, cuts: int = C.TRUNCATION_CUTS) -> tuple:
    seed = secrets.randbits(63) if seed is None else int(seed)
    s1 = PL.stage1(prog, params, sframes, sframes[C.BTC], np.random.default_rng(seed),
                   PL.Opts(truncation_cuts=cuts))
    summ = {k: s1.get(k) for k in ("ok", "code", "fault", "cuts", "start_cuts", "direction_changes_dev")}
    return s1, summ


def measure(sframes: dict, liq: dict, s1: dict) -> dict:
    """What the core sandbox prints, by the kernel's own engine and statistics."""
    W, grid = s1["W"], s1["grid"]
    mk = PL.Market(sframes, liq, grid, C.CORE)
    s, e = mk.pos(C.DEV_START), mk.pos(C.DEV_END)
    run = mk.run(W, s, e)
    daily = run.daily_returns()
    bench = mk.run(np.full_like(W, 1.0 / len(C.CORE)), s, e).daily_returns()
    sm = S.summary(daily)
    years = [{"year": r["year"], "n_days": r["n_days"], "return": _f(r["return"]), "sharpe": _f(r["sharpe"]),
              "max_drawdown": _f(r["max_drawdown"])} for r in S.per_year(daily)]
    kn = s1["known"]
    dev = (grid >= T(C.DEV_START)) & (grid <= T(C.DEV_END))
    return {"dev_sharpe": _f(sm["sharpe"]), "psr0": _f(sm["psr0"]), "total_return": _f(sm["total_return"]),
            "cagr": _f(sm["cagr"]), "max_drawdown": _f(sm["max_drawdown"]), "calmar": _f(sm["calmar"]),
            "n_days": sm["n_days"], "rebalances": run.n_rebalances, "avg_gross": _f(run.gross.mean()),
            "avg_net": _f(run.net.mean()), "funding_paid": _f(run.funding_paid), "costs": _f(run.ev_cost.sum()),
            "liquidated": bool(run.liquidated), "per_year": years, "bench_dev_sharpe": _f(S.sharpe(bench)),
            "bench_max_drawdown": _f(S.max_drawdown(bench)),
            "known_share_dev_hours": _f(kn[dev].all(axis=1).mean()) if dev.any() else None,
            "direction_changes_dev": s1.get("direction_changes_dev")}


def screen(r: dict, st1: dict) -> dict:
    """S0 to S3 on the one default run (generations/gen006/PLAN.md 3.2)."""
    it = {}
    it["S0"] = {"pass": bool(st1.get("ok")) and st1.get("code") is None and not r.get("liquidated"),
                "direction_changes": st1.get("direction_changes_dev"), "liquidated": r.get("liquidated")}
    net = r.get("avg_net")
    it["S1"] = {"pass": isinstance(net, float) and round(abs(net), 3) <= S1_NET, "avg_net": net}
    sr = r.get("dev_sharpe")
    it["S2"] = {"pass": isinstance(sr, float) and round(sr, 3) >= S2_SHARPE, "dev_sharpe": sr}
    ys = {y["year"]: y for y in r.get("per_year") or []}
    yr = {y: (ys[y]["sharpe"] if y in ys else None) for y in (2020, 2021, 2022)}
    it["S3"] = {"pass": all(isinstance(v, float) and round(v, 3) > 0.0 for v in yr.values()), "sharpe": yr}
    first = next((k for k in ("S0", "S1", "S2", "S3") if not it[k]["pass"]), None)
    return {"items": it, "pass": first is None, "first_failed": first}


def control_ok(r_idea: dict, r_ctl: dict) -> dict:
    a, b = r_idea.get("dev_sharpe"), r_ctl.get("dev_sharpe")
    both = isinstance(a, float) and isinstance(b, float)
    ok = both and round(a - b, 3) >= S4_MARGIN
    return {"pass": bool(ok), "idea": a, "control": b, "margin": (a - b) if both else None, "required": S4_MARGIN}


def stale_ok(r_idea: dict, r_stale: dict) -> dict:
    a, b = r_idea.get("dev_sharpe"), r_stale.get("dev_sharpe")
    ok = isinstance(a, float) and isinstance(b, float) and b < S5_STALE * a
    return {"pass": bool(ok), "idea": a, "stale": b, "limit": (S5_STALE * a) if isinstance(a, float) else None}


def corner_ok(r: dict) -> bool:
    sr = r.get("dev_sharpe")
    return isinstance(sr, float) and round(sr, 3) > 0.0


# ---------------------------------------------------------------- the study's truncation test (guard D2)
def truncation_cuts(grid: pd.DatetimeIndex, rng) -> list:
    pos = [int(grid.get_loc(T(c))) for c in FIXED_CUTS if T(c) in grid]
    a, b = int(grid.get_loc(T(C.DEV_START))), int(grid.get_loc(T(C.DEV_END))) - 1
    pos += [int(x) for x in rng.choice(np.arange(a, b), size=RANDOM_CUTS, replace=False)]
    return sorted(set(pos))


def truncation_test(prog, params: dict, kframes: dict, venues, which: str, s1: dict, cut_rows: list,
                    shift_rows: int = 0) -> dict:
    """For each cut T: rebuild the study's frames with EVERY kernel row after T and every venue bar the margin keeps
    out at T (open hour after T - 1 hour) dropped, evaluate the program by the kernel's unit_full up to T, and require
    weights, raw signal and known channel of every row up to T to equal the full run's bit for bit. shift_rows: only
    the synthetic negative test uses it (a deliberate look-ahead that this test must catch)."""
    grid, W, raw, kn = s1["grid"], s1["W"], s1["raw"], s1["known"]
    res = []
    for c in cut_rows:
        cut = grid[c]
        sf = F.study_frames(kframes, venues, which, cut=cut, shift_rows=shift_rows)
        wt, rt, kt = PL.unit_full(prog, params, sf, C.CORE, sf[C.BTC], grid, upto=cut)
        eq = (wt.shape == W[:c + 1].shape and bool(np.array_equal(wt, W[:c + 1])) and PL.same_rows(rt, raw[:c + 1])
              and bool(np.array_equal(kt, kn[:c + 1])))
        res.append({"cut": str(cut), "equal": bool(eq), "known_rows_compared": int(kn[:c + 1].any(axis=1).sum())})
    return {"pass": bool(res) and all(x["equal"] for x in res), "cuts": res}


# ---------------------------------------------------------------- the tripwire (decisions with no input)
def decisions_without_input(prog, params: dict, kframes: dict, venues, which: str) -> dict:
    """From the masks alone (every slot 1.0 where known, NaN where not; no venue value enters): the kernel's
    interpreter gives the program's known channel; a DEV decision is the 23:00 UTC row (the daily bin's close, where
    a daily signal changes); a decision has no input when either coin's signal is unknown there."""
    mf = F.mask_frames(kframes, venues, which)
    grid = PL.core_grid(mf, C.CORE)
    _, _, kn = PL.unit_full(prog, params, mf, C.CORE, mf[C.BTC], grid)
    dev = (grid >= T(C.DEV_START)) & (grid <= T(C.DEV_END))
    dec = dev & (grid.hour == 23)
    no_in = dec & ~kn.all(axis=1)
    days = [str(t)[:10] for t in grid[no_in]]
    return {"decisions": int(dec.sum()), "without_input": int(no_in.sum()),
            "share": (float(no_in.sum()) / float(dec.sum())) if dec.any() else None,
            "first_known_decision": str(grid[dec & kn.all(axis=1)][0]) if (dec & kn.all(axis=1)).any() else None,
            "days_without_input": days}
