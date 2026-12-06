"""KP-039, generation 11, round 1: THE EVALUATOR. NOT kernel code; nothing in omr/ imports it.

  run_engine(W, eng, s, e, cost)  the kernel's universe engine (omr.engine.run_block_u, the numba core that
                                  omr.upipeline.Blocked.run_targets calls), as studies/kp036/g9_eval.py called it: over
                                  grid rows s..e (DEV start to DEV end), the target at row j being W[j - 1] (the
                                  kernel's Blocked.run). COPIED from g9_eval.run_engine.
  indep_engine(...)               a SECOND, INDEPENDENT computation of the same book (units and cash, not drifting
                                  notional; written for this study), used by the engine check of every evaluation and
                                  by the stage-1 harness.
  score(W, panel, cost, span)     one book at one cost rate: Sharpe after costs (omr.stats over the engine's daily
                                  returns, read over the arena's span), PSR(0), total return, maximum drawdown, the
                                  calendar-year parts (a part under 120 days joined to its neighbour), average net and
                                  gross over the span, changes of direction (the kernel's omr.pipeline.direction_changes
                                  over DEV, and strict sign flips), rebalances, turnover, costs, funding, liquidation.
  reading(W, panel, arena, span)  the same weights at the arena's cost (T 12.5 bps, E 7.5 bps per side), at twice it,
                                  and at zero (before costs); the engine check on the first.
  the screen S0..S6 as functions (PLAN section 9), the truncation test, the row-level hold check, evaluate(), the
  memory floor, file hashes. omr.sandbox and omr.evaluate are never imported.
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

import g11_panel as G  # noqa: E402
import g11_signals as SG  # noqa: E402

try:
    import numba
    HAVE_NUMBA = True
except Exception:  # pragma: no cover
    HAVE_NUMBA = False

COST = {"T": C.UNIVERSE_COST_RATE, "E": C.COST_RATE}     # 12.5 bps (unit top30) and 7.5 bps (unit core) per side
FLOOR_BASE, FLOOR_DAYS = 1.5, 912.0                      # floor = 1.5 x sqrt(912 / days) (KP-039 rule 6)
S0_MIN = C.MIN_DIRECTION_CHANGES_DEV                     # 20
S1_MAX = 0.200
S4_MARGIN = 1.000
S5_FRACTION = 0.5
PART_MIN_DAYS = 120
TRUNC_RANDOM = 300
TRUNC_SEED = (20261206, 11, 0)
ENGINE_TOL = 1e-9                                        # the engine check: largest per-row difference allowed
STUDY_FILES = ("g11_panel.py", "g11_signals.py", "g11_eval.py", "g11_run.py", "g11_counts.py", "g11_harness.py",
               "g11_synthetic_tests.py", "README.md")


def _f(x):
    if x is None:
        return None
    x = float(x)
    return x if math.isfinite(x) else (None if math.isnan(x) else ("inf" if x > 0 else "-inf"))


def r3(x):
    return None if not isinstance(x, float) else round(x, 3)


# ---------------------------------------------------------------- memory, hashes, versions (copied from g9_eval.py)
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
    return {"python": platform.python_version(), "numpy": np.__version__, "pandas": pd.__version__,
            "numba": numba.__version__ if HAVE_NUMBA else None}


def now_utc() -> str:
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


# ---------------------------------------------------------------- the kernel's engine (copied from g9_eval.py)
def run_engine(W: np.ndarray, eng: dict, s: int, e: int, cost_rate: float) -> E.Run:
    """The kernel's universe engine over grid rows s..e; the target at row j is W[j - 1] (omr.upipeline Blocked.run)."""
    sl = slice(s, e + 1)
    tgt = np.ascontiguousarray(W[s - 1:e])
    out = E.run_block_u(eng["op"][sl], eng["cl"][sl], eng["av"][sl], eng["dn"][sl], eng["up"][sl], eng["fr"][sl], tgt,
                        cost_rate=cost_rate)
    return E.Run(eng["index"][sl], out[0], out[1], out[2], out[3], out[4], out[5], float(out[6]), int(out[7]), out[8],
                 float(out[12]), float(out[13]))


# ---------------------------------------------------------------- the independent computation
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


# ---------------------------------------------------------------- spans, floors, parts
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


# ---------------------------------------------------------------- scoring
def score(W: np.ndarray, panel, cost_rate: float, span_start, check: bool = False) -> dict:
    """Every reading of one book at one cost rate. The engine runs from DEV start to DEV end; the Sharpe, the parts,
    the average net and gross are read over the span."""
    g = panel.grid
    s, e = int(g.get_loc(G.DEV_START)), int(g.get_loc(G.DEV_CUT))
    eng = dict(panel.engine())
    eng["index"] = g
    Wc = UP.uweights(W)                                   # the kernel's weight rule (a no-op on a book built at gross 1)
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
    """S4: the hypothesis's Sharpe after costs minus its control's Sharpe after costs >= 1.000 (the rule as written);
    the margin before costs is logged beside it (it binds only if the coordinator rules so)."""
    a = r3(rd_h["cost"]["sharpe"])
    c = r3(rd_c["cost"]["sharpe"]) if rd_c else None
    a0 = r3(rd_h["cost0"]["sharpe"])
    c0 = r3(rd_c["cost0"]["sharpe"]) if rd_c else None
    m = None if a is None or c is None else round(a - c, 3)
    m0 = None if a0 is None or c0 is None else round(a0 - c0, 3)
    return {"pass": bool(m is not None and m >= S4_MARGIN), "hyp": a, "control": c, "margin": m,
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


def truncation_cuts(g: pd.DatetimeIndex, W: np.ndarray, n_random: int = TRUNC_RANDOM) -> dict:
    """The first and last row of every DEV month, n_random random DEV rows (numpy default_rng(TRUNC_SEED)), and every
    DEV row at which the book enters from flat."""
    s, e = int(g.get_loc(G.DEV_START)), int(g.get_loc(G.DEV_CUT))
    t = g[s:e + 1]
    mk = t.year * 12 + t.month
    first = [s + int(i) for i in np.nonzero(np.r_[True, mk[1:] != mk[:-1]])[0]]
    last = [s + int(i) for i in np.nonzero(np.r_[mk[1:] != mk[:-1], True])[0]]
    rnd = np.random.default_rng(list(TRUNC_SEED)).choice(np.arange(s, e + 1), size=n_random, replace=False)
    ent = entry_rows(W, s, e)
    allc = sorted(set(first) | set(last) | set(int(x) for x in rnd) | set(ent))
    return {"cuts": allc, "monthly": len(set(first) | set(last)), "random": int(n_random), "entries": len(ent)}


def truncation_test(build_weights, store, W_full: np.ndarray, symbols: list, g: pd.DatetimeIndex, cuts: list) -> dict:
    """COPIED from g9_eval.truncation_test and adapted: build_weights(store) -> (W, symbols, grid). For each cut row c
    every table of the store is cut at grid[c], everything is rebuilt from what is left, and the weights of every row
    up to c must equal the full run's bit for bit (by symbol). A failure makes the evaluation VOID."""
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


def hold_check(det: dict, W: np.ndarray, lo: int) -> dict:
    """The row-level check of the event hold, written apart from g11_signals.hold / late_copy: for every row t >= lo
    the weight is recomputed from the target of the last decision d <= t (if t - d < H) and the alive table cut at t
    (a name keeps its target only if it may be held on every row d .. t; a joint book only if every leg with a target
    may); for a late copy, from that weight 720 rows earlier and the alive table at t. Every row must equal the full
    run's weight bit for bit."""
    if det.get("timer"):
        return timer_check(det, W, lo)
    if "targets" not in det:
        return {"pass": None, "note": "not applicable (no event targets in the detail)"}
    targets, rows, H, alive, joint = det["targets"], det["rows"], det["H"], det["alive"], det["joint"]
    Tn, K = alive.shape
    base = np.zeros((Tn, K))
    nd = np.searchsorted(rows, np.arange(Tn), side="right") - 1
    for t in range(Tn):
        n = nd[t]
        if n < 0 or t - rows[n] >= H:
            continue
        seg = alive[rows[n]:t + 1]
        if joint:
            legs = targets[n] != 0
            keep = bool(seg[:, legs].all()) if legs.any() else True
            base[t] = targets[n] if keep else 0.0
        else:
            base[t] = np.where(seg.all(axis=0), targets[n], 0.0)
    lag = det.get("late_lag")
    if lag:
        exp = np.zeros_like(base)
        exp[lag:] = base[:-lag]
        for t in range(Tn):
            if joint:
                if np.any((exp[t] != 0) & ~alive[t]):
                    exp[t] = 0.0
            else:
                exp[t] = np.where(alive[t], exp[t], 0.0)
    else:
        exp = base
    bad = np.nonzero(~np.all(exp[lo:] == W[lo:], axis=1))[0]
    return {"pass": bool(len(bad) == 0), "rows_checked": int(Tn - lo), "rows_differing": int(len(bad))}


def timer_check(det: dict, W: np.ndarray, lo: int) -> dict:
    """The row-level check of a timer book (G1, G2), written apart from g11_signals.timer: dir at row t is the sign of
    the LAST trigger row d <= t if t - d < H, else 0 (the timer's closed form); the weights are rebuilt from dir and the
    masks at each row (pair: ETH +0.5 dir, BTC -0.5 dir where both legs may be held; basket: dir / N_t on the N_t >= 10
    alts in play), through the kernel's weight rule; for a late copy, 720 rows later under the masks at t. Every row
    must equal the full run's weight bit for bit."""
    rows, side, H, alive, alts = det["rows"], det["side"], det["H"], det["alive"], det["alts"]
    Tn, K = alive.shape
    d = np.zeros(Tn)
    nd = np.searchsorted(rows, np.arange(Tn), side="right") - 1
    for t in range(Tn):
        n = nd[t]
        if n >= 0 and t - rows[n] < H:
            d[t] = side[n]
    base = np.zeros((Tn, K))
    jb, je = det["jb"], det["je"]
    for t in range(Tn):
        if d[t] == 0:
            continue
        if det["book"] == "pair":
            if alive[t, jb] and alive[t, je]:
                base[t, je], base[t, jb] = 0.5 * d[t], -0.5 * d[t]
        else:
            n_t = int(alts[t].sum())
            if n_t >= G.MIN_CS:
                base[t, alts[t]] = d[t] / n_t
    base = UP.uweights(base)
    lag = det.get("late_lag")
    if lag:
        exp = np.zeros_like(base)
        exp[lag:] = base[:-lag]
        for t in range(Tn):
            if det["joint"]:
                if np.any((exp[t] != 0) & ~alive[t]):
                    exp[t] = 0.0
            else:
                exp[t] = np.where(alive[t], exp[t], 0.0)
    else:
        exp = base
    bad = np.nonzero(~np.all(exp[lo:] == W[lo:], axis=1))[0]
    return {"pass": bool(len(bad) == 0), "rows_checked": int(Tn - lo), "rows_differing": int(len(bad))}


# ---------------------------------------------------------------- one evaluation
def span_of(store, arena: str):
    return G.t_span_start(store) if arena == "T" else G.DEV_START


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
    span = G.T(span_start) if span_start is not None else span_of(store, arena)
    if span is None:
        raise ValueError("arena T has no month with a top30 unit")
    s = int(g.get_loc(G.DEV_START))
    tc = truncation_cuts(g, W, n_random)
    tt = truncation_test(lambda st: SG.build(st, run, label)[:3], store, W, syms, g, tc["cuts"])
    tt.update({k: tc[k] for k in ("monthly", "random", "entries")})
    hc = hold_check(det, W, s - 1)
    row.update({"truncation": tt, "hold_check": hc, "params": det.get("params"),
                "book": {"decision_rows_dev": int(np.sum(np.asarray(det.get("rows", [])) >= s - 1)),
                         "entries_dev": tc["entries"], "symbols": len(syms)}})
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
