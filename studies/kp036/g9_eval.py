"""KP-036, generation 9, round 1: THE EVALUATOR. NOT kernel code; nothing in omr/ imports it.

score(W, panel, cost_rate, span_start) runs the kernel's universe engine (omr.engine.run_block_u, the numba core that
omr.upipeline.Blocked.run_targets calls block by block) once over the whole DEV span on the study's engine arrays
(g9_panel.Panel.engine: open, close, usable, liquidation ratios, funding settled at the open; as the kernel's
FullPanel builds them), with row j executing the weight decided at row j - 1 (the kernel's Blocked.run), and returns
the quantities the kernel's stage-1 line prints: DEV Sharpe after costs (omr.stats over the engine's daily returns,
over the arena's span), PSR(0), total return, max drawdown, the yearly rows (and half-years), average net and gross,
direction changes on DEV (omr.pipeline.direction_changes), rebalances, costs, funding paid net / gross paid / gross
received, liquidated. reading(...) does it at 30 and at 60 bps from the SAME weights.

Also: the screen S0 to S6 as generations/gen009/PLAN.md section 9 makes it exact, the study's truncation test
(section 7), the memory floor, and the sha256 of the study's files. omr.sandbox and omr.evaluate are never imported.
"""
from __future__ import annotations

import ctypes
import datetime as dt
import hashlib
import math
import platform
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from omr import constants as C  # noqa: E402
from omr import engine as E  # noqa: E402
from omr import pipeline as PL  # noqa: E402
from omr import stats as S  # noqa: E402
from omr import upipeline as UP  # noqa: E402

import g9_panel as G  # noqa: E402

COST_30 = 0.0030                     # 30 bps per side (KP-036)
COST_60 = 0.0060                     # the second reading, same weights
COST_KERNEL_TOP30 = C.UNIVERSE_COST_RATE   # 12.5 bps: the harness check, and the controls if so ruled (question 2)
S2_FLOOR_A = 1.5
S0_DIRECTION_CHANGES = C.MIN_DIRECTION_CHANGES_DEV
S1_NET = 0.200
S4_MARGIN = 1.000
S5_FRACTION = 0.5
FIXED_CUTS = ("2020-08-16 23:00", "2020-12-13 22:00", "2021-04-11 23:00", "2021-08-18 13:00", "2021-12-19 23:00",
              "2022-05-10 07:00")
RANDOM_CUTS = 2
STUDY_FILES = ("g9_panel.py", "g9_eval.py", "g9_signals.py", "g9_run.py", "g9_counts.py", "g9_harness.py",
               "g9_synthetic_tests.py", "README.md")
HALF_YEARS = (("2020H1", "2020-01-01", "2020-06-30"), ("2020H2", "2020-07-01", "2020-12-31"),
              ("2021H1", "2021-01-01", "2021-06-30"), ("2021H2", "2021-07-01", "2021-12-31"),
              ("2022H1", "2022-01-01", "2022-06-30"))


def _f(x):
    if x is None:
        return None
    x = float(x)
    return x if math.isfinite(x) else (None if math.isnan(x) else ("inf" if x > 0 else "-inf"))


# ---------------------------------------------------------------- memory
def memory_kb() -> dict:
    """Available physical memory and available commit (GlobalMemoryStatusEx), in KB."""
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


def memory_ok(m: dict, light: bool = False) -> bool:
    """Heavy steps (harness, evaluations): 1,000,000 KB physical and 4,000,000 KB commit (the floor of the earlier
    premise studies). Light steps (counts, synthetic tests): 600,000 KB of each."""
    p, c = (m.get("phys_kb") or 0), (m.get("commit_kb") or 0)
    return (p >= 600_000 and c >= 600_000) if light else (p >= 1_000_000 and c >= 4_000_000)


def study_hashes() -> dict:
    out = {}
    for name in STUDY_FILES:
        p = HERE / name
        out[name] = hashlib.sha256(p.read_bytes()).hexdigest() if p.exists() else None
    return out


def versions() -> dict:
    import numba
    return {"python": platform.python_version(), "numpy": np.__version__, "pandas": pd.__version__,
            "numba": numba.__version__}


def now_utc() -> str:
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


# ---------------------------------------------------------------- the engine path
def run_engine(W: np.ndarray, eng: dict, s: int, e: int, cost_rate: float, pay=1.0, recv=1.0) -> E.Run:
    """The kernel's universe engine over grid rows s..e; the target at row j is W[j - 1] (omr.upipeline Blocked.run)."""
    sl = slice(s, e + 1)
    tgt = np.ascontiguousarray(W[s - 1:e])
    out = E.run_block_u(eng["op"][sl], eng["cl"][sl], eng["av"][sl], eng["dn"][sl], eng["up"][sl], eng["fr"][sl], tgt,
                        cost_rate=cost_rate, pay_mult=pay, recv_mult=recv)
    return E.Run(eng["index"][sl], out[0], out[1], out[2], out[3], out[4], out[5], float(out[6]), int(out[7]), out[8],
                 float(out[12]), float(out[13]))


def score(W: np.ndarray, panel, cost_rate: float, span_start=C.DEV_START) -> dict:
    """Every reading of one book at one cost rate. W: weights on panel.grid x panel.symbols (row t decided at its
    close). The engine runs from DEV start to DEV end; the Sharpe, average net and gross are read over the span
    (arena A and the harness: DEV; arena B: from its first month with at least 10 members)."""
    g = panel.grid
    s, e = int(g.get_loc(G.T(C.DEV_START))), int(g.get_loc(G.T(C.DEV_END)))
    eng = dict(panel.engine())
    eng["index"] = g
    Wc = UP.uweights(W)                                   # the kernel's weight rule (a no-op on a book built at gross 1)
    rule_change = float(np.max(np.abs(Wc - np.where(np.isfinite(W), W, 0.0)))) if W.size else 0.0
    run = run_engine(Wc, eng, s, e, cost_rate)
    daily = run.daily_returns()
    sp = G.T(span_start)
    dsp = daily[daily.index >= sp.normalize()]
    rows_sp = np.asarray(run.index >= sp)
    sm = S.summary(dsp)
    years = [{"year": r["year"], "n_days": r["n_days"], "return": _f(r["return"]), "sharpe": _f(r["sharpe"]),
              "max_drawdown": _f(r["max_drawdown"])} for r in S.per_year(dsp)]
    halves = []
    for lab, a, b in HALF_YEARS:
        x = dsp[(dsp.index >= pd.Timestamp(a, tz="UTC")) & (dsp.index <= pd.Timestamp(b, tz="UTC"))]
        if len(x):
            halves.append({"half": lab, "n_days": int(len(x)), "return": _f(S.total_return(x)), "sharpe": _f(S.sharpe(x))})
    return {
        "cost_rate": cost_rate, "span_start": str(sp), "dev_sharpe": _f(sm["sharpe"]), "psr0": _f(sm["psr0"]),
        "total_return": _f(sm["total_return"]), "max_drawdown": _f(sm["max_drawdown"]), "n_days": sm["n_days"],
        "avg_net": _f(run.net[rows_sp].mean()), "avg_gross": _f(run.gross[rows_sp].mean()),
        "avg_net_dev": _f(run.net.mean()), "avg_gross_dev": _f(run.gross.mean()),
        "direction_changes_dev": PL.direction_changes(Wc, s - 1, e - 1), "rebalances": run.n_rebalances,
        "costs": _f(run.ev_cost.sum()), "turnover": _f(run.ev_turn.sum()), "funding_net": _f(run.funding_paid),
        "funding_paid_gross": _f(run.funding_paid_gross), "funding_received_gross": _f(run.funding_received_gross),
        "liquidated": bool(run.liquidated), "years": years, "halves": halves,
        "days_with_position": int(np.sum(run.gross[rows_sp] > 0) // 24), "weight_rule_max_change": rule_change,
    }


def reading(W: np.ndarray, panel, span_start=C.DEV_START, rates=(COST_30, COST_60)) -> dict:
    """One evaluation: the same weights at both cost rates."""
    return {rate_key(r): score(W, panel, r, span_start) for r in rates}


def rate_key(r: float) -> str:
    """"r30", "r60", "r12.5": the rate in bps."""
    return "r" + format(round(r * 1e4, 4), "g")


# ---------------------------------------------------------------- the screen (PLAN section 9)
def floor_for(arena: str, days_b: int | None) -> float:
    if arena == "A":
        return S2_FLOOR_A
    return 1.5 * math.sqrt(912.0 / float(days_b))


def r3(x):
    return None if not isinstance(x, float) else round(x, 3)


def screen_default(rd: dict, arena: str, days_b: int | None, trunc_pass: bool) -> dict:
    """S0 to S3 of one default reading (30 bps; the 60 bps reading enters S2). Numbers at three decimals."""
    a, b = rd["r30"], rd["r60"]
    it = {}
    it["S0"] = {"pass": bool(a["direction_changes_dev"] >= S0_DIRECTION_CHANGES and not a["liquidated"] and trunc_pass),
                "direction_changes": a["direction_changes_dev"], "liquidated": a["liquidated"], "truncation": trunc_pass}
    n = r3(a["avg_net"])
    it["S1"] = {"pass": n is not None and abs(n) <= S1_NET, "avg_net": n}
    fl = floor_for(arena, days_b)
    s30, s60 = r3(a["dev_sharpe"]), r3(b["dev_sharpe"])
    it["S2"] = {"pass": s30 is not None and s60 is not None and s30 >= round(fl, 3) and s60 > 0.0,
                "sharpe_30": s30, "floor": round(fl, 3), "sharpe_60": s60}
    if arena == "A":
        ys = {y["year"]: r3(y["sharpe"]) for y in a["years"]}
        need = [2020, 2021, 2022]
    else:
        ys = {h["half"]: r3(h["sharpe"]) for h in a["halves"]}
        need = ["2021H1", "2021H2", "2022H1"]
    it["S3"] = {"pass": all(ys.get(k) is not None and ys[k] > 0.0 for k in need), "rows": {str(k): ys.get(k) for k in need}}
    first = next((k for k in ("S0", "S1", "S2", "S3") if not it[k]["pass"]), None)
    return {"items": it, "pass": first is None, "first_failed": first}


def s4_control(rd_idea: dict, rd_ctl: dict) -> dict:
    a, b = r3(rd_idea["r30"]["dev_sharpe"]), r3(rd_ctl["dev_sharpe"])
    ok = a is not None and b is not None and round(a - b, 3) >= S4_MARGIN
    return {"pass": bool(ok), "idea": a, "control": b, "margin": None if a is None or b is None else round(a - b, 3)}


def s5_stale(rd_idea: dict, rd_stale: dict) -> dict:
    a, b = r3(rd_idea["r30"]["dev_sharpe"]), r3(rd_stale["r30"]["dev_sharpe"])
    ok = a is not None and b is not None and b < S5_FRACTION * a
    return {"pass": bool(ok), "idea": a, "stale": b}


def s6_corner(rd_corner: dict) -> dict:
    a = r3(rd_corner["r30"]["dev_sharpe"])
    return {"pass": a is not None and a > 0.0, "sharpe_30": a}


# ---------------------------------------------------------------- the study's truncation test (PLAN section 7)
def dev_decision_rows(g: pd.DatetimeIndex) -> np.ndarray:
    """The weekly decision rows whose week overlaps DEV (executed at d + 1 h <= DEV end, d + 1 h + 7 days > DEV
    start): 131 on the real grid, 2019-12-29 23:00 to 2022-06-26 23:00."""
    d = G.decision_rows(g)
    t = g[d]
    keep = (t + G.HOUR <= G.T(C.DEV_END)) & (t + G.HOUR + pd.Timedelta(days=7) > G.T(C.DEV_START))
    return d[np.asarray(keep)]


def truncation_cuts(g: pd.DatetimeIndex, rng, decisions: bool = True) -> list:
    """The 6 fixed cuts, 2 random DEV hours and (stage 1c, FIX 1) EVERY weekly decision row of DEV."""
    pos = [int(g.get_loc(G.T(c))) for c in FIXED_CUTS if G.T(c) in g]
    a, b = int(g.get_loc(G.T(C.DEV_START))), int(g.get_loc(G.T(C.DEV_END))) - 1
    pos += [int(x) for x in rng.choice(np.arange(a, b), size=RANDOM_CUTS, replace=False)]
    if decisions:
        pos += [int(x) for x in dev_decision_rows(g) if x < len(g) - 1]
    return sorted(set(pos))


def hold_check(targets: np.ndarray, rows: np.ndarray, tradable: np.ndarray, W: np.ndarray, stale_lag: int | None,
               lo: int) -> dict:
    """FIX 1, the row-level check of the weekly hold, written apart from g9_signals.hold: for every row t >= lo, the
    weight is recomputed from the target of the last decision d <= t and the tradability table CUT AT t (a name keeps
    its target only if it was tradable on every row d .. t); for a stale copy, from that weight 720 rows earlier
    times tradability at t. Every row must equal the full run's weight bit for bit."""
    Tn, K = tradable.shape
    base = np.zeros((Tn, K))
    nd = np.searchsorted(rows, np.arange(Tn), side="right") - 1          # the last decision at or before each row
    for t in range(Tn):
        n = nd[t]
        if n < 0:
            continue
        d = rows[n]
        tr_cut = tradable[:t + 1]                                          # the table cut at row t
        base[t] = targets[n] * tr_cut[d:t + 1].all(axis=0)
    if stale_lag is None:
        exp = base
    else:
        exp = np.zeros_like(base)
        exp[stale_lag:] = base[:-stale_lag]
        exp = np.where(tradable, exp, 0.0)
    bad = np.nonzero(~np.all(exp[lo:] == W[lo:], axis=1))[0]
    return {"pass": bool(len(bad) == 0), "rows_checked": int(Tn - lo), "rows_differing": int(len(bad)),
            "first_differing_row": int(lo + bad[0]) if len(bad) else None}


def truncation_test(build_weights, store, W_full: np.ndarray, symbols: list, g: pd.DatetimeIndex, cut_rows: list) -> dict:
    """build_weights(store) -> (W, symbols, grid). For each cut row c: every table of the store is cut at grid[c],
    membership, tradability, signals and weights are rebuilt from what is left, and the weights of every row up to c
    must equal the full run's bit for bit (by symbol). A failure makes the run VOID."""
    res = []
    for c in cut_rows:
        cut = g[c]
        st = store.cut(cut)
        Wt, syms_t, gt = build_weights(st)
        ok = gt[0] == g[0] and len(gt) == c + 1
        if ok:
            col_f = {s: k for k, s in enumerate(symbols)}
            for k, s in enumerate(syms_t):
                if s in col_f:
                    ok &= bool(np.array_equal(Wt[:, k], W_full[:c + 1, col_f[s]]))
                else:
                    ok &= not Wt[:, k].any()
            for s in symbols:
                if s not in syms_t:
                    ok &= not W_full[:c + 1, col_f[s]].any()
        res.append({"cut": str(cut), "equal": bool(ok)})
        del st
    return {"pass": bool(res) and all(x["equal"] for x in res), "cuts": res}
