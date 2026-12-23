"""KP-042, generation 13, round 1: THE EVALUATOR. NOT kernel code; nothing in omr/ imports it.

COPIED from studies/kp040/g12_eval.py (not imported). Unchanged: run_engine (the kernel's universe engine,
omr.engine.run_block_u, over grid rows DEV start .. DEV end, the target at row j being W[j - 1]), indep_engine (the
independent units-and-cash computation of every evaluation's engine check), score and reading (the arena's cost, twice
it, zero), the floors and calendar-year parts, S0 to S6, the truncation test, the hold check of a whole-book target, the
memory floor, file hashes. CHANGED for generation 13:
  - span_of goes by the run, not by the arena: P1 learns from past weeks, so P1 and every follow-up of it (its control,
    late copy and corners) are read from the first day after P1's first full learning window (KP-042 rule 8); every
    other run over its arena's span;
  - the truncation cuts gain every decision row of the evaluated book (for a late copy, 720 rows later), and a seed of
    their own; a weekly or monthly book changes there and not at its entries from flat (LESSONS 131);
  - the row-level checks of generation 12's event and timer books are left out with those books;
  - stage 1b: pairs_check and crossover_check, the row-level checks of the second assistant's books (G1, G2 and their
    controls), at the end of the file; version 1's functions are unchanged, byte for byte;
  - a row's "book" carries how many of P1's decisions had no slope above zero (stage 2 only);
  - STUDY_FILES are the g13 files.
omr.sandbox and omr.evaluate are never imported.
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
HERE = Path(__file__).resolve().parent
for p in (str(ROOT), str(HERE)):
    if p not in sys.path:
        sys.path.insert(0, p)

from omr import constants as C  # noqa: E402
from omr import engine as E  # noqa: E402
from omr import pipeline as PL  # noqa: E402
from omr import stats as S  # noqa: E402
from omr import upipeline as UP  # noqa: E402

import g13_panel as G  # noqa: E402
import g13_signals as SG  # noqa: E402

try:
    import numba
    HAVE_NUMBA = True
except Exception:  # pragma: no cover
    HAVE_NUMBA = False

COST = {"T": C.UNIVERSE_COST_RATE, "E": C.COST_RATE}     # 12.5 bps (unit top30) and 7.5 bps (unit core) per side
FLOOR_BASE, FLOOR_DAYS = 1.5, 912.0                      # floor = 1.5 x sqrt(912 / days) (KP-042 rule 8)
S0_MIN = C.MIN_DIRECTION_CHANGES_DEV                     # 20
S1_MAX = 0.200
S4_MARGIN = 1.000
S5_FRACTION = 0.5
PART_MIN_DAYS = 120
TRUNC_RANDOM = 300
TRUNC_SEED = (20261223, 13, 0)
ENGINE_TOL = 1e-9                                        # the engine check: largest per-row difference allowed
STUDY_FILES = ("g13_panel.py", "g13_signals.py", "g13_eval.py", "g13_run.py", "g13_counts.py", "g13_harness.py",
               "g13_precheck.py", "g13_synthetic_tests.py", "README.md")


def _f(x):
    if x is None:
        return None
    x = float(x)
    return x if math.isfinite(x) else (None if math.isnan(x) else ("inf" if x > 0 else "-inf"))


def r3(x):
    return None if not isinstance(x, float) else round(x, 3)


# ---------------------------------------------------------------- memory, hashes, versions (as g12_eval.py)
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
    """Heavy steps (harness, pre-checks, evaluations): 1,000,000 KB physical and 4,000,000 KB commit. Light steps
    (counts, synthetic tests): 600,000 KB of each."""
    p, c = (m.get("phys_kb") or 0), (m.get("commit_kb") or 0)
    return (p >= 600_000 and c >= 600_000) if light else (p >= 1_000_000 and c >= 4_000_000)


def study_hashes() -> dict:
    out = {}
    for name in STUDY_FILES:
        p = HERE / name
        out[name] = hashlib.sha256(p.read_bytes()).hexdigest() if p.exists() else None
    return out


def versions() -> dict:
    return {"python": platform.python_version(), "numpy": np.__version__, "pandas": pd.__version__,
            "numba": numba.__version__ if HAVE_NUMBA else None}


def now_utc() -> str:
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


# ---------------------------------------------------------------- the kernel's engine (as g12_eval.py)
def run_engine(W: np.ndarray, eng: dict, s: int, e: int, cost_rate: float) -> E.Run:
    """The kernel's universe engine over grid rows s..e; the target at row j is W[j - 1] (omr.upipeline Blocked.run)."""
    sl = slice(s, e + 1)
    tgt = np.ascontiguousarray(W[s - 1:e])
    out = E.run_block_u(eng["op"][sl], eng["cl"][sl], eng["av"][sl], eng["dn"][sl], eng["up"][sl], eng["fr"][sl], tgt,
                        cost_rate=cost_rate)
    return E.Run(eng["index"][sl], out[0], out[1], out[2], out[3], out[4], out[5], float(out[6]), int(out[7]), out[8],
                 float(out[12]), float(out[13]))


# ---------------------------------------------------------------- the independent computation (as g12_eval.py)
def _indep_impl(op, cl, av, dn, up, fr, tgt, cost, band, liq_frac):
    """Units and cash (not drifting notional): a held name whose bar is not usable is sold at its last close with the
    normal cost; values at the open; funding on the values; equity = cash + values; a rebalance of every name when any
    |target - value / equity| exceeds the band; the liquidation flag on the worst intrabar equity."""
    T, K = op.shape
    units = np.zeros(K)
    val = np.zeros(K)
    cash = 1.0
    equity = np.zeros(T)
    pre = np.zeros(T)
    ev = np.empty(T, np.int64)
    n_ev = 0
    liq = -1
    dead = False
    for t in range(T):
        if dead:
            continue
        forced = False
        for i in range(K):
            if units[i] != 0.0 and not av[t, i]:
                v = units[i] * cl[t - 1, i]
                cash += v - abs(v) * cost
                units[i] = 0.0
                forced = True
        tot = 0.0
        for i in range(K):
            val[i] = units[i] * op[t, i] if (av[t, i] and units[i] != 0.0) else 0.0
            tot += val[i]
        pay = 0.0
        for i in range(K):
            pay += val[i] * fr[t, i]
        cash -= pay
        eq = cash + tot
        if eq <= 0.0:
            dead = True
            if liq < 0:
                liq = t
            continue
        pre[t] = eq
        trade = False
        for i in range(K):
            ti = tgt[t, i] if av[t, i] else 0.0
            if abs(ti - val[i] / eq) > band:
                trade = True
                break
        if trade:
            notional = 0.0
            for i in range(K):
                ti = tgt[t, i] if av[t, i] else 0.0
                notional += abs(ti * eq - val[i])
            eq2 = eq - notional * cost
            cash = eq2
            for i in range(K):
                if av[t, i]:
                    units[i] = tgt[t, i] * eq2 / op[t, i]
                    val[i] = units[i] * op[t, i]
                    cash -= val[i]
                else:
                    units[i] = 0.0
                    val[i] = 0.0
            eq = eq2
        if trade or forced:
            ev[n_ev] = t
            n_ev += 1
        g = 0.0
        worst = eq
        for i in range(K):
            g += abs(val[i])
            if val[i] > 0.0:
                worst += val[i] * (dn[t, i] - 1.0)
            elif val[i] < 0.0:
                worst += val[i] * (up[t, i] - 1.0)
        if g > 0.0 and worst <= liq_frac * g + 1e-12 * g and liq < 0:
            liq = t
        equity[t] = eq
    return equity, pre, ev[:n_ev], liq


_indep_fast = numba.njit(cache=False, nogil=True)(_indep_impl) if HAVE_NUMBA else _indep_impl


def indep_engine(W: np.ndarray, eng: dict, s: int, e: int, cost_rate: float) -> dict:
    sl = slice(s, e + 1)
    av = np.ascontiguousarray(eng["av"][sl].astype(np.bool_))
    z = ~av
    op, cl, dn, up = (np.ascontiguousarray(np.where(z, 1.0, eng[k][sl])) for k in ("op", "cl", "dn", "up"))
    fr = np.ascontiguousarray(np.where(av, eng["fr"][sl], 0.0))
    tgt = np.ascontiguousarray(W[s - 1:e])
    eq, pre, ev, liq = _indep_fast(op, cl, av, dn, up, fr, tgt, float(cost_rate), float(C.REBALANCE_BAND),
                                   float(C.LIQUIDATION_FRAC))
    return {"equity": eq, "pre": pre, "ev_idx": ev, "liq_idx": int(liq)}


def net_returns(equity: np.ndarray) -> np.ndarray:
    prev = np.r_[1.0, equity[:-1]]
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.where(prev > 0, equity / np.where(prev > 0, prev, 1.0) - 1.0, 0.0)


def pre_returns(pre: np.ndarray, equity: np.ndarray) -> np.ndarray:
    prev = np.r_[1.0, equity[:-1]]
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.where(prev > 0, pre / np.where(prev > 0, prev, 1.0) - 1.0, 0.0)


def engine_compare(run_k: E.Run, mine: dict) -> dict:
    """Differences only: per-row net returns and pre-trade returns, rebalance events, liquidation flags."""
    nk, nm = net_returns(run_k.equity), net_returns(mine["equity"])
    pk, pm = pre_returns(run_k.pre, run_k.equity), pre_returns(mine["pre"], mine["equity"])
    return {"rows_compared": int(len(nk)), "max_abs_diff_net_returns": float(np.max(np.abs(nk - nm))),
            "max_abs_diff_pre_trade_returns": float(np.max(np.abs(pk - pm))),
            "rebalance_events_identical": bool(np.array_equal(run_k.ev_idx, mine["ev_idx"])),
            "rebalance_events_compared": int(len(run_k.ev_idx)),
            "liquidation_flags_identical": bool(run_k.liq_idx == mine["liq_idx"])}


def engine_check_ok(c: dict) -> bool:
    return (c["max_abs_diff_net_returns"] < ENGINE_TOL and c["max_abs_diff_pre_trade_returns"] < ENGINE_TOL
            and c["rebalance_events_identical"] and c["liquidation_flags_identical"])


# ---------------------------------------------------------------- spans, floors, parts (as g12_eval.py)
def span_days(span_start) -> int:
    a = G.T(span_start).normalize()
    b = G.DEV_CUT.normalize()
    return int((b - a) / pd.Timedelta(days=1)) + 1


def floor_for(days: int) -> float:
    return FLOOR_BASE * math.sqrt(FLOOR_DAYS / float(days))


def part_plan(span_start) -> list:
    """The calendar-year parts of the span as (label, n_days), a part under 120 days joined to its neighbour (the
    previous part; the next part for the first)."""
    days = pd.date_range(G.T(span_start).normalize(), G.DEV_CUT.normalize(), freq="D")
    parts = [[str(y), int((days.year == y).sum())] for y in sorted(set(days.year))]
    while len(parts) > 1:
        i = next((j for j, p in enumerate(parts) if p[1] < PART_MIN_DAYS), None)
        if i is None:
            break
        j = i + 1 if i == 0 else i - 1
        a, b = sorted((i, j))
        parts[a:b + 1] = [[parts[a][0] + "+" + parts[b][0], parts[a][1] + parts[b][1]]]
    return [(lab, n) for lab, n in parts]


def parts_of(daily: pd.Series, span_start) -> list:
    """The Sharpe of each part of part_plan over the span's daily returns."""
    out = []
    for lab, n in part_plan(span_start):
        ys = [int(x) for x in lab.split("+")]
        x = daily[np.isin(daily.index.year, ys)]
        out.append({"part": lab, "n_days": int(len(x)), "planned_days": int(n), "sharpe": _f(S.sharpe(x)),
                    "return": _f(S.total_return(x))})
    return out


def strict_flips(W: np.ndarray, lo: int, hi: int, tol: float = C.DIRECTION_TOL) -> int:
    """Per name, the sign going from plus to minus or minus to plus over rows lo..hi (|w| <= tol skipped); summed."""
    st = np.where(W[lo:hi + 1] > tol, 1, np.where(W[lo:hi + 1] < -tol, -1, 0))
    n = 0
    for k in range(st.shape[1]):
        nz = st[:, k][st[:, k] != 0]
        n += int(np.sum(nz[1:] != nz[:-1])) if len(nz) > 1 else 0
    return n


# ---------------------------------------------------------------- scoring (as g12_eval.py)
def score(W: np.ndarray, panel, cost_rate: float, span_start, check: bool = False) -> dict:
    """Every reading of one book at one cost rate. The engine runs from DEV start to DEV end; the Sharpe, the parts,
    the average net and gross are read over the span."""
    g = panel.grid
    s, e = int(g.get_loc(G.DEV_START)), int(g.get_loc(G.DEV_CUT))
    eng = dict(panel.engine())
    eng["index"] = g
    Wc = UP.uweights(W)                                   # the kernel's weight rule (a no-op on a book built by it)
    run = run_engine(Wc, eng, s, e, cost_rate)
    daily = run.daily_returns()
    sp = G.T(span_start)
    dsp = daily[daily.index >= sp.normalize()]
    rows_sp = np.asarray(run.index >= sp)
    sm = S.summary(dsp)
    out = {
        "cost_rate": cost_rate, "span_start": str(sp), "sharpe": _f(sm["sharpe"]), "psr0": _f(sm["psr0"]),
        "total_return": _f(sm["total_return"]), "max_drawdown": _f(sm["max_drawdown"]), "n_days": int(sm["n_days"]),
        "parts": parts_of(dsp, sp), "avg_net": _f(run.net[rows_sp].mean()), "avg_gross": _f(run.gross[rows_sp].mean()),
        "direction_changes": PL.direction_changes(Wc, s - 1, e - 1), "strict_flips": strict_flips(Wc, s - 1, e - 1),
        "rebalances": run.n_rebalances, "costs": _f(run.ev_cost.sum()), "turnover": _f(run.ev_turn.sum()),
        "funding_net": _f(run.funding_paid), "funding_paid_gross": _f(run.funding_paid_gross),
        "funding_received_gross": _f(run.funding_received_gross), "liquidated": bool(run.liquidated),
        "hours_with_position": int(np.sum(run.gross[rows_sp] > 0)), "span_hours": int(np.sum(rows_sp)),
        "weight_rule_max_change": float(np.max(np.abs(Wc - np.where(np.isfinite(W), W, 0.0)))) if W.size else 0.0,
    }
    if check:
        out["engine_check"] = engine_compare(run, indep_engine(Wc, eng, s, e, cost_rate))
    return out


def reading(W: np.ndarray, panel, arena: str, span_start) -> dict:
    """One evaluation: the same weights at the arena's cost, at twice it, and before costs."""
    c = COST[arena]
    return {"cost": score(W, panel, c, span_start, check=True), "cost2x": score(W, panel, 2.0 * c, span_start),
            "cost0": score(W, panel, 0.0, span_start), "arena": arena, "floor": floor_for(span_days(span_start)),
            "span_days": span_days(span_start)}


# ---------------------------------------------------------------- the screen (PLAN section 9)
def s0(rd: dict) -> dict:
    a = rd["cost"]
    return {"pass": bool(a["direction_changes"] >= S0_MIN and not a["liquidated"]),
            "direction_changes": a["direction_changes"], "liquidated": a["liquidated"]}


def s1(rd: dict) -> dict:
    n = r3(rd["cost"]["avg_net"])
    return {"pass": n is not None and abs(n) <= S1_MAX, "avg_net": n}


def s2(rd: dict) -> dict:
    s, fl = r3(rd["cost"]["sharpe"]), round(rd["floor"], 3)
    return {"pass": s is not None and s >= fl, "sharpe": s, "floor": fl}


def s3(rd: dict) -> dict:
    want = [lab for lab, _ in part_plan(rd["cost"]["span_start"])]
    got = {p["part"]: r3(p["sharpe"]) for p in rd["cost"]["parts"] if p["n_days"] == p["planned_days"]}
    rows = {lab: got.get(lab) for lab in want}
    return {"pass": bool(want) and all(v is not None and v > 0.0 for v in rows.values()), "parts": rows}


def first_bar(rd: dict) -> dict:
    it = {"S0": s0(rd), "S1": s1(rd), "S2": s2(rd), "S3": s3(rd)}
    first = next((k for k in ("S0", "S1", "S2", "S3") if not it[k]["pass"]), None)
    return {"items": it, "pass": first is None, "first_failed": first}


def s4(rd_h: dict, rd_c: dict | None) -> dict:
    """S4 (KP-040 rule 8): the hypothesis's Sharpe minus its control's Sharpe >= 1.000 AFTER costs AND BEFORE costs
    (both bind). A missing control fails."""
    a = r3(rd_h["cost"]["sharpe"])
    c = r3(rd_c["cost"]["sharpe"]) if rd_c else None
    a0 = r3(rd_h["cost0"]["sharpe"])
    c0 = r3(rd_c["cost0"]["sharpe"]) if rd_c else None
    m = None if a is None or c is None else round(a - c, 3)
    m0 = None if a0 is None or c0 is None else round(a0 - c0, 3)
    ok = bool(m is not None and m >= S4_MARGIN and m0 is not None and m0 >= S4_MARGIN)
    return {"pass": ok, "hyp": a, "control": c, "margin": m,
            "before_costs": {"hyp": a0, "control": c0, "margin": m0}}


def s5(rd_h: dict, rd_late: dict) -> dict:
    a, b = r3(rd_h["cost"]["sharpe"]), r3(rd_late["cost"]["sharpe"])
    return {"pass": bool(a is not None and b is not None and b < S5_FRACTION * a), "hyp": a, "late": b}


def s6_cost2x(rd_h: dict) -> dict:
    a = r3(rd_h["cost2x"]["sharpe"])
    return {"pass": bool(a is not None and a > 0.0), "sharpe_2x": a}


def s6_corner(rd_corner: dict) -> dict:
    a = r3(rd_corner["cost"]["sharpe"])
    return {"pass": bool(a is not None and a > 0.0), "sharpe": a}


# ---------------------------------------------------------------- the truncation test (PLAN section 8)
def entry_rows(W: np.ndarray, lo: int, hi: int) -> list:
    """Rows in lo..hi at which the book goes from flat to holding something (where it can change most)."""
    held = np.any(W != 0, axis=1)
    prev = np.r_[False, held[:-1]]
    return [int(x) for x in np.nonzero(held & ~prev)[0] if lo <= x <= hi]


def month_end_hours(g: pd.DatetimeIndex) -> list:
    """22:00 and 23:00 UTC of the last day of every DEV month (as g12_eval)."""
    s, e = int(g.get_loc(G.DEV_START)), int(g.get_loc(G.DEV_CUT))
    t = g[s:e + 1]
    last_day = (t + pd.Timedelta(days=1)).month != t.month
    return [s + int(i) for i in np.nonzero(last_day & np.isin(t.hour, (22, 23)))[0]]


def truncation_cuts(g: pd.DatetimeIndex, W: np.ndarray, n_random: int = TRUNC_RANDOM, rows=None) -> dict:
    """The first and last row of every DEV month, 22:00 and 23:00 of the last day of every DEV month, n_random random
    DEV rows (numpy default_rng(TRUNC_SEED)), every DEV row at which the book enters from flat and, new in generation
    13, every DEV row of `rows` (the rows at which the evaluated book is decided anew)."""
    s, e = int(g.get_loc(G.DEV_START)), int(g.get_loc(G.DEV_CUT))
    t = g[s:e + 1]
    mk = t.year * 12 + t.month
    first = [s + int(i) for i in np.nonzero(np.r_[True, mk[1:] != mk[:-1]])[0]]
    last = [s + int(i) for i in np.nonzero(np.r_[mk[1:] != mk[:-1], True])[0]]
    me = month_end_hours(g)
    rnd = np.random.default_rng(list(TRUNC_SEED)).choice(np.arange(s, e + 1), size=n_random, replace=False)
    ent = entry_rows(W, s, e)
    dec = [] if rows is None else [int(x) for x in rows if s <= x <= e]
    allc = sorted(set(first) | set(last) | set(me) | set(int(x) for x in rnd) | set(ent) | set(dec))
    return {"cuts": allc, "monthly": len(set(first) | set(last) | set(me)), "random": int(n_random),
            "entries": len(ent), "decisions": len(dec)}


def decision_rows(det: dict) -> np.ndarray:
    """The rows at which the evaluated book changes by decision: its decision rows, for a late copy 720 rows later."""
    return np.asarray(det.get("rows", []), dtype=np.int64) + int(det.get("late_lag") or 0)


def truncation_test(build_weights, store, W_full: np.ndarray, symbols: list, g: pd.DatetimeIndex, cuts: list) -> dict:
    """As g12_eval.truncation_test: build_weights(store) -> (W, symbols, grid). For each cut row c every table of the
    store is cut at grid[c], everything is rebuilt from what is left, and the weights of every row up to c must equal
    the full run's bit for bit (by symbol). A failure makes the evaluation VOID."""
    bad = []
    col_f = {s: k for k, s in enumerate(symbols)}
    for c in cuts:
        st = store.cut(g[c])
        Wt, syms_t, gt = build_weights(st)
        ok = gt[0] == g[0] and len(gt) == c + 1
        if ok:
            for k, s in enumerate(syms_t):
                if s in col_f:
                    ok &= bool(np.array_equal(Wt[:, k], W_full[:c + 1, col_f[s]]))
                else:
                    ok &= not Wt[:, k].any()
            for s in symbols:
                if s not in syms_t:
                    ok &= not W_full[:c + 1, col_f[s]].any()
        if not ok:
            bad.append(int(c))
        del st
    return {"pass": bool(cuts) and not bad, "cuts": len(cuts), "differing": len(bad),
            "first_differing": str(g[bad[0]]) if bad else None}


def _late_expect(base: np.ndarray, alive: np.ndarray, lag) -> np.ndarray:
    if not lag:
        return base
    exp = np.zeros_like(base)
    exp[lag:] = base[:-lag]
    for t in range(base.shape[0]):
        exp[t] = np.where(alive[t], exp[t], 0.0)
    return exp


def hold_check(det: dict, W: np.ndarray, lo: int) -> dict:
    """The row-level check of a whole-book target, as g12_eval.hold_check: every row's weight recomputed from the target
    of the last decision row d <= t (if t - d < H) and the alive table cut at t (a name keeps its target only if it may
    be held on every row d .. t); for a late copy, 720 rows later under the alive table at t."""
    if "targets" not in det:
        return {"pass": None, "note": "not applicable (no targets in the detail)"}
    targets, rows, H, alive = det["targets"], det["rows"], det["H"], det["alive"]
    Tn, K = alive.shape
    base = np.zeros((Tn, K))
    nd = np.searchsorted(rows, np.arange(Tn), side="right") - 1
    for t in range(Tn):
        n = nd[t]
        if n < 0 or t - rows[n] >= H:
            continue
        seg = alive[rows[n]:t + 1]
        base[t] = np.where(seg.all(axis=0), targets[n], 0.0)
    exp = _late_expect(base, alive, det.get("late_lag"))
    bad = np.nonzero(~np.all(exp[lo:] == W[lo:], axis=1))[0]
    return {"pass": bool(len(bad) == 0), "rows_checked": int(Tn - lo), "rows_differing": int(len(bad))}


# ---------------------------------------------------------------- one evaluation (as g12_eval.py)
def span_of(store, run: str):
    """The first day a run is read from: P1 and its follow-ups (control, late copy, corners) from the day after P1's
    first decision with a full learning window; every other run from its arena's first day."""
    if run in SG.P1_FAMILY:
        return SG.p1_span_start(store)
    return G.t_span_start(store) if (SG.arena_of(run) or store.arena) == "T" else G.DEV_START


def evaluate(store, run: str, label: str, span_start=None, n_random: int = TRUNC_RANDOM) -> dict:
    """One evaluation (no logging): the weights, the truncation test and the hold check (a failure of either: VOID),
    the readings, the engine check (a failure: VOID), the first bar for a hypothesis's default."""
    row = {"run": run, "label": label}
    try:
        W, syms, g, det = SG.build(store, run, label)
    except SG.NotFiled:
        row["status"] = "not_filed"
        return row
    arena = SG.arena_of(run) or store.arena
    span = G.T(span_start) if span_start is not None else span_of(store, run)
    if span is None:
        raise ValueError("no day to read this run from (no month with a top30 unit, or no full learning window)")
    s = int(g.get_loc(G.DEV_START))
    tc = truncation_cuts(g, W, n_random, decision_rows(det))
    tt = truncation_test(lambda st: SG.build(st, run, label)[:3], store, W, syms, g, tc["cuts"])
    tt.update({k: tc[k] for k in ("monthly", "random", "entries", "decisions")})
    hc = hold_check(det, W, s - 1)
    row.update({"truncation": tt, "hold_check": hc, "params": det.get("params"),
                "book": {"decision_rows_dev": int(np.sum(np.asarray(det.get("rows", [])) >= s - 1)),
                         "entries_dev": tc["entries"], "symbols": len(syms)}})
    if "learn" in det:
        ok = det["decided"]
        row["book"]["learning"] = {"decisions": int(ok.sum()), "no_slope_above_zero": int(det["learn"]["none"].sum()),
                                   "mean_slopes_above_zero": float(det["learn"]["n_selected"][ok].mean()) if ok.any()
                                   else None}
    if not tt["pass"]:
        row.update({"status": "void", "void_cause": "truncation"})
        return row
    if hc["pass"] is False:
        row.update({"status": "void", "void_cause": "hold_check"})
        return row
    rd = reading(W, det["panel"], arena, span)
    ec = rd["cost"]["engine_check"]
    if not engine_check_ok(ec):
        row.update({"status": "void", "void_cause": "engine_check", "engine_check": ec})
        return row
    row["reading"] = rd
    if run in SG.HYPS and label == "default":
        row["first_bar"] = first_bar(rd)
    row["status"] = "ok"
    return row


# ================================================================ stage 1b: the row-level checks of G1, G2 and controls
# (the coordinator's ruling 7; as generation 12's checks of the event and timer books). Every function above this line
# is version 1's, byte for byte; `hold_check` is bound anew at the end and hands P1, P2 and their controls to version 1's.
def _hour_zero(det: dict):
    """The row of 00:00 of the first day of the first month whose top30 unit exists (from the masks), or None."""
    g, uk = det["panel"].grid, det["play"].any(axis=1)
    first = next((t for t in g[uk] if (t + G.HOUR).day == 1 and (t + G.HOUR).hour == 0), None)
    return None if first is None else int(g.get_loc(first)) + 1


def pairs_check(det: dict, W: np.ndarray, lo: int) -> dict:
    """The row-level check of a pairs book (G1, C-G1), written apart from g13_signals.build_pairs and its compiled loops.
    From the hourly closes and the names in play alone: hour 0 from the calendar; a block's coins by counting their
    hours; the distances as column sums over the differences of log price paths; the pairs as the first K of the list
    sorted by (distance, first name, second name), or drawn by a generator of its own; a pair's openings and closings
    by searching its z series (the first hour beyond tau, then the first hour at or across 0 or with a leg out of
    play); the legs counted coin by coin; for a late copy, 720 rows later where the coin is in play. Every row must
    equal the full run's bit for bit."""
    close, play, p, names = det["close"], det["play"], det["params"], det["panel"].symbols
    Tn, K = close.shape
    n_form, n_trade, tau = int(p["L_form"]), int(p["L_trade"]), float(p["tau"])
    base, own = np.zeros((Tn, K)), np.random.default_rng(42)
    t0, blocks, opened = _hour_zero(det), 0, 0
    while t0 is not None and t0 + n_form < Tn:
        w = slice(t0, t0 + n_form)
        coins = [c for c in range(K) if int(play[w, c].sum()) == n_form and int((close[w, c] > 0).sum()) == n_form]
        path = np.log(close[w][:, coins]) - np.log(close[t0, coins])
        cand = []
        for x, c in enumerate(coins):
            far = ((path[:, x + 1:] - path[:, [x]]) ** 2).sum(axis=0)
            cand += [(float(v), names[c], names[coins[x + 1 + y]], c, coins[x + 1 + y]) for y, v in enumerate(far)]
        cand = [q for q in cand if math.sqrt(q[0] / n_form) > 1e-12]
        n = min(int(p["K"]), len(cand))
        chosen = [cand[int(m)] for m in own.choice(len(cand), size=n, replace=False)] if det["random"] and n else \
            sorted(cand)[:n]
        rows = np.arange(t0 + n_form, min(t0 + n_form + n_trade - 1, Tn))       # the hours at which a pair can be open
        count = np.zeros((len(rows), K), dtype=np.int64)
        for v, _, _, i, j in chosen:
            z = ((np.log(close[rows, i]) - np.log(close[t0, i])) - (np.log(close[rows, j]) - np.log(close[t0, j]))) \
                / math.sqrt(v / n_form)
            both = play[rows, i] & play[rows, j]
            at = 0
            while at < len(rows):
                o = np.nonzero(both[at:] & (np.abs(z[at:]) > tau))[0]
                if not len(o):
                    break
                a = at + int(o[0])
                side = -1 if z[a] > 0 else 1
                c = np.nonzero(~both[a + 1:] | (side * z[a + 1:] >= 0))[0]
                e = a + 1 + int(c[0]) if len(c) else len(rows)
                count[a:e, i] += side
                count[a:e, j] -= side
                opened += 1
                at = e + 1                                     # the hour that closes a pair does not open it
        if n:
            base[rows] = count / (2.0 * n)
        blocks += 1
        t0 += n_trade
    exp = _late_expect(UP.uweights(base), play, det.get("late_lag"))
    bad = np.nonzero(~np.all(exp[lo:] == W[lo:], axis=1))[0]
    return {"pass": bool(len(bad) == 0), "rows_checked": int(Tn - lo), "rows_differing": int(len(bad)), "blocks": blocks,
            "openings": opened}


def crossover_check(det: dict, W: np.ndarray, lo: int) -> dict:
    """The row-level check of a crossover book (G2, C-G2), written apart from g13_signals.build_crossover. From the
    hourly closes, the usable bars and the names in play alone: the daily closes and their known days by reshaping the
    hours; the averages by pandas; dir on a day in closed form: the side of the LAST crossing day c at or before it if
    fewer than k days have passed and the coin was in play with q + 1 known closes at every daily close from c on;
    each row's holding from the day of the last daily close by its time stamp, over the names in play at the row; for a
    late copy, 720 rows later where the coin is in play. Every row must equal the full run's bit for bit."""
    close, play, p, g = det["close"], det["play"], det["params"], det["panel"].grid
    Tn, K = close.shape
    nD = Tn // 24
    us = det["panel"].usable[:nD * 24].reshape(nD, 24, K)
    known = us[:, 23] & (us.sum(axis=1) >= 24 - SG.MAX_BAD_HOURS)
    P = pd.DataFrame(np.where(known, close[:nD * 24].reshape(nD, 24, K)[:, 23], np.nan))
    fast, slow = (P.rolling(int(p[k]), min_periods=int(p[k])).mean() for k in ("p", "q"))
    fine = (P.notna().rolling(int(p["q"]) + 1, min_periods=int(p["q"]) + 1).sum() == p["q"] + 1).to_numpy() \
        & play[:nD * 24].reshape(nD, 24, K)[:, 23]
    now, was = (fast - slow).to_numpy(), (fast - slow).shift(1).to_numpy()
    up, down = fine & (was <= 0) & (now > 0), fine & (was >= 0) & (now < 0)
    side = np.zeros((nD + 1, K))                               # one row more: before the first daily close
    for i in range(K):
        for d in np.nonzero(up[:, i] | down[:, i])[0]:
            e = int(d)                                         # dir stands until k days have passed, a bad close, or
            while e < nD and e < d + int(p["k"]) and fine[e, i] and (e == d or not (up[e, i] or down[e, i])):
                side[e, i] = 1.0 if up[d, i] else -1.0         # the next crossing
                e += 1
    last = (np.asarray((g + G.HOUR).asi8) - int(g[0].value)) // (24 * G.HOUR_NS) - 1
    hold_ = side[last] if nD else np.zeros((Tn, K))            # last = -1 before the first daily close: the zero row
    n = play.sum(axis=1).astype(float)
    base = np.zeros((Tn, K))
    for i in range(K):
        r = np.nonzero(play[:, i])[0]
        base[r, i] = hold_[r, i] / n[r]
    if det["long_only"]:
        base = np.where(base < 0, -base, base)
    exp = _late_expect(UP.uweights(base), play, det.get("late_lag"))
    bad = np.nonzero(~np.all(exp[lo:] == W[lo:], axis=1))[0]
    return {"pass": bool(len(bad) == 0), "rows_checked": int(Tn - lo), "rows_differing": int(len(bad)),
            "crossings": int(up.sum() + down.sum())}


hold_check_own = hold_check                            # version 1's, for the whole-book targets of P1, P2 and controls


def hold_check(det: dict, W: np.ndarray, lo: int) -> dict:  # noqa: F811
    """The row-level check of any evaluation: a pairs book by pairs_check, a crossover book by crossover_check, every
    other book by version 1's hold_check."""
    if det.get("second") == "pairs":
        return pairs_check(det, W, lo)
    if det.get("second") == "crossover":
        return crossover_check(det, W, lo)
    return hold_check_own(det, W, lo)
