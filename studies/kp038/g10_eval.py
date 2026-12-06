"""KP-038, generation 10, round 1: THE EVALUATOR. NOT kernel code; nothing in omr/ imports it.

  learning_set(tb, piece, arm)   the real path (the 192 real rows before the piece and its 1080 rows) and, for an arm
                                 B, its 20 made paths (g10_make, purpose 3/4/5, round 0); refuses unless tb ends at the
                                 piece's last row (the learner never holds a later row).
  run_arm(tb, arm)               the loop (g10_rules.loop) on pieces 1..19, each on tb cut at the end of the piece;
                                 piece i + 1 starts from the arm's own best 8 of piece i.
  oos_positions(tb, picks)       the pick of piece j - 1 on piece j (j = 2..20), indicators warmed on the 192 real rows
                                 before piece j; one array on the grid, set on the decision rows of the joined account.
  c_positions / h_positions      the yardsticks: C = the plain average of the positions of the 32 starting rules of
                                 piece j - 1 on piece j; H = +1 throughout.
  late(P), corner(picks, f)      S5's copy traded 720 rows late (0 for its first 720 rows); S6's picks with L and e
                                 times f (rounded half up, clipped).
  score(P, tb)                   the KERNEL'S core engine (omr.engine.run, the engine of unit core, 7.5 bps per side,
                                 band 0.01, funding as stored) over the 855 scored days as one account, the target at
                                 row j being P[j - 1]; then omr.engine daily returns and omr.stats (Sharpe, years);
                                 before costs = the same at cost 0; the study's array engine is run beside it and the
                                 largest per-row difference is recorded; a difference other than 0, or different
                                 rebalance events, makes the evaluation VOID (ruling 7).
  the screen S0..S6 (S4 after AND before costs, ruling 3), the truncation test, the memory floor, file hashes.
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

import g10_engine as EN  # noqa: E402
import g10_make as MK  # noqa: E402
import g10_panel as G  # noqa: E402
import g10_rules as R  # noqa: E402

ARMS = ("A", "B1", "B2", "B3")
YARDSTICKS = ("C", "H")
N_MADE = 20
LATE = 720
FLOOR = 1.5 * math.sqrt(912.0 / 855.0)          # 1.549 at three decimals (KP-038 rule 8)
S0_MIN = 20
S1_MAX = 0.200
S4_MARGIN = 1.000
S5_FRACTION = 0.5
CORNERS = {"corner08": 0.8, "corner12": 1.2}
TRUNC_RANDOM = 200
YEARS = (2020, 2021, 2022)
STUDY_FILES = ("g10_panel.py", "g10_rules.py", "g10_make.py", "g10_engine.py", "g10_eval.py", "g10_run.py",
               "g10_counts.py", "g10_harness.py", "g10_synthetic_tests.py", "README.md")


def _f(x):
    if x is None:
        return None
    x = float(x)
    return x if math.isfinite(x) else (None if math.isnan(x) else ("inf" if x > 0 else "-inf"))


def r3(x):
    return None if not isinstance(x, float) else round(x, 3)


# ---------------------------------------------------------------- learning
def learning_set(tb: G.Table, piece: int, arm: str, keep_made: bool = False) -> dict:
    s, e = G.piece_bounds(piece)
    if len(tb) != e:
        raise ValueError(f"the learner of piece {piece} must receive the table cut at row {e - 1}, not {len(tb) - 1}")
    w0 = s - G.WARM
    X = [np.log(tb.close[w0:e])]
    OP = [np.asarray(tb.open[w0:e], dtype=np.float64)]
    FR = [np.asarray(tb.fr[w0:e], dtype=np.float64)]
    made = None
    if arm != "A":
        made = MK.make(arm, tb.rows(s, e), tb.rows(w0, s), N_MADE, R.gen(MK.PURPOSE[arm], piece, 0))
        X += list(np.log(made["close"]))
        OP += list(made["open"])
        FR += list(made["fr"])
    out = {"X": np.ascontiguousarray(np.vstack(X)), "OP": np.ascontiguousarray(np.vstack(OP)),
           "FR": np.ascontiguousarray(np.vstack(FR))}
    if keep_made:
        out["made"] = made
    return out


def run_arm(tb: G.Table, arm: str, upto: int = G.N_PIECES - 1, keep_sets: tuple = ()) -> dict:
    """The arm's loop on pieces 1..upto (19 in the study). Each piece's learner receives tb cut at its last row."""
    if arm not in ARMS:
        raise ValueError(arm)
    picks, fits, best8_fits, digests, sets = [], [], [], [], {}
    best8 = None
    for i in range(1, upto + 1):
        s, e = G.piece_bounds(i)
        ls = learning_set(tb.cut(e - 1), i, arm)
        res = R.loop(ls, i, best8)
        best8 = res["best8"]
        picks.append(res["pick"])
        fits.append(res["fitness"])
        best8_fits.append(res["best8_fitness"])
        digests.append(res["digests"])
        if i in keep_sets:
            sets[i] = ls
    return {"picks": picks, "fitness": fits, "best8_fitness": best8_fits, "digests": digests, "sets": sets}


def draws_sha256(digests: list) -> str:
    """One digest of every starting and mutation draw an arm used (equal across arms: common random numbers)."""
    h = hashlib.sha256()
    for d in digests:
        h.update(d["fresh"].encode("ascii"))
        for m in d["mutation"]:
            h.update(m.encode("ascii"))
    return h.hexdigest()


# ---------------------------------------------------------------- positions on the joined account
def piece_positions(tb: G.Table, j: int, rule: dict):
    """(first decision row, positions) of rule on piece j: decision rows s_j - 1 .. e_j - 2 that tb holds,
    indicators warmed on the 192 real rows before piece j (window rows s_j - 192 ..)."""
    s, e = G.piece_bounds(j)
    w0 = s - G.WARM
    hi = min(e - 1, len(tb))
    if hi <= s - 1:
        return None
    p = R.positions(np.log(tb.close[w0:hi]), rule)
    return s - 1, p[G.WARM - 1:]


def oos_positions(tb: G.Table, picks: list) -> np.ndarray:
    """picks[j - 2] (the pick of piece j - 1) on piece j, j = 2..20."""
    P = np.zeros(len(tb))
    for j in G.SCORED:
        r = piece_positions(tb, j, picks[j - 2])
        if r is None:
            break
        lo, v = r
        P[lo:lo + len(v)] = v
    return P


def c_positions(tb: G.Table) -> np.ndarray:
    """Yardstick C: on piece j, the plain average of the positions of the 32 starting rules of piece j - 1, summed
    rule by rule in their order and divided by 32 (an explicit sequential sum: numpy's mean along an axis changes its
    order of additions with the array's shape, which the truncation test would see)."""
    P = np.zeros(len(tb))
    for j in G.SCORED:
        rules = R.starting_draws(j - 1)
        n = R.n_rules(rules)
        acc = None
        lo = None
        for i in range(n):
            r = piece_positions(tb, j, R.rule_at(rules, i))
            if r is None:
                break
            lo, v = r
            acc = v.copy() if acc is None else acc + v
        if acc is None:
            break
        P[lo:lo + len(acc)] = acc / n
    return P


def h_positions(tb: G.Table) -> np.ndarray:
    """Yardstick H: +1 on every decision row of the joined account that tb holds."""
    P = np.zeros(len(tb))
    lo, hi = G.decision_rows()
    P[lo:min(hi, len(tb) - 1) + 1] = 1.0
    return P


def late(P: np.ndarray, lag: int = LATE) -> np.ndarray:
    """S5's copy: the same positions traded `lag` rows late; 0 on the first `lag` decision rows of the account."""
    lo, hi = G.decision_rows()
    Q = np.zeros(len(P))
    top = min(hi, len(P) - 1)
    if top >= lo + lag:
        Q[lo + lag:top + 1] = P[lo:top + 1 - lag]
    return Q


def corner(picks: list, f: float) -> list:
    """S6: every pick's L and e times f, rounded half up and clipped to their bounds; d, theta, k unchanged."""
    out = []
    for p in picks:
        L = int(min(max(math.floor(p["L"] * f + 0.5), R.L_MIN), R.L_MAX))
        e = int(min(max(math.floor(p["e"] * f + 0.5), R.E_MIN), R.E_MAX))
        out.append({"L": L, "d": int(p["d"]), "theta": float(p["theta"]), "k": float(p["k"]), "e": e})
    return out


# ---------------------------------------------------------------- counts on positions
def direction_flips(Pd: np.ndarray, tol: float = C.DIRECTION_TOL) -> int:
    """Changes of direction: the sign of the position going from plus to minus or minus to plus; positions with
    |p| <= tol (the kernel's DIRECTION_TOL, 0.01) count as zero and are skipped."""
    st = np.where(Pd > tol, 1, np.where(Pd < -tol, -1, 0))
    nz = st[st != 0]
    return int(np.sum(nz[1:] != nz[:-1])) if len(nz) > 1 else 0


# ---------------------------------------------------------------- scoring (the kernel's core engine)
def _run_kernel(tb: G.Table, tgt: np.ndarray, lo: int, hi: int, cost: float) -> E.Run:
    sl = slice(lo, hi + 1)
    return E.run(tb.times()[sl], tb.open[sl], tb.dn[sl], tb.up[sl], tb.fr[sl], tgt, cost_rate=cost)


def _years(daily: pd.Series) -> dict:
    return {str(r["year"]): {"sharpe": _f(r["sharpe"]), "n_days": int(r["n_days"]), "return": _f(r["return"])}
            for r in S.per_year(daily)}


def score(P: np.ndarray, tb: G.Table) -> dict:
    """The joined out-of-sample account of positions P (decided at each row's close) over pieces 2..20."""
    lo, hi = G.scored_rows()
    if len(tb) <= hi:
        raise ValueError("the table does not hold the scored rows")
    tgt = np.ascontiguousarray(P[lo - 1:hi])
    run = _run_kernel(tb, tgt, lo, hi, EN.COST)
    run0 = _run_kernel(tb, tgt, lo, hi, 0.0)
    daily = run.daily_returns()
    daily0 = run0.daily_returns()
    sm = S.summary(daily)
    mine = EN.run1(tb.open[lo:hi + 1], tb.fr[lo:hi + 1], tb.dn[lo:hi + 1], tb.up[lo:hi + 1], tgt)
    diff = float(np.max(np.abs(EN.net_returns(mine["equity"]) - EN.net_returns(run.equity))))
    dlo, dhi = G.decision_rows()
    Pd = P[dlo:dhi + 1]
    pieces = []
    for j in G.SCORED:
        s, e = G.piece_bounds(j)
        a = pd.Timestamp(int(tb.ns[s]), tz="UTC").normalize()
        b = pd.Timestamp(int(tb.ns[e - 1]), tz="UTC").normalize()
        x = daily[(daily.index >= a) & (daily.index <= b)]
        pieces.append(_f(S.sharpe(x)))
    return {
        "sharpe": _f(sm["sharpe"]), "sharpe_before_costs": _f(S.sharpe(daily0)), "n_days": int(sm["n_days"]),
        "years": _years(daily), "years_before_costs": _years(daily0), "total_return": _f(sm["total_return"]),
        "max_drawdown": _f(sm["max_drawdown"]), "psr0": _f(sm["psr0"]),
        "avg_position": _f(run.net.mean()), "avg_gross": _f(run.gross.mean()),
        "direction_changes": direction_flips(Pd), "direction_changes_exact_zero": direction_flips(Pd, 0.0),
        "kernel_direction_changes": PL.direction_changes(P.reshape(-1, 1), dlo, dhi),
        "turnover": _f(run.ev_turn.sum()), "costs": _f(run.ev_cost.sum()), "rebalances": run.n_rebalances,
        "funding_paid": _f(run.funding_paid), "liquidated": bool(run.liquidated), "piece_sharpe": pieces,
        "engine_check_max_abs_diff": diff, "engine_check_events_equal": bool(np.array_equal(mine["ev_idx"], run.ev_idx)),
    }


# ---------------------------------------------------------------- the screen (PLAN section 9)
def s0(rd: dict) -> dict:
    return {"pass": bool(rd["direction_changes"] >= S0_MIN), "direction_changes": rd["direction_changes"]}


def s1(rd: dict) -> dict:
    a = r3(rd["avg_position"])
    return {"pass": a is not None and abs(a) <= S1_MAX, "avg_position": a}


def s2(rd: dict) -> dict:
    s = r3(rd["sharpe"])
    return {"pass": s is not None and s >= round(FLOOR, 3), "sharpe": s, "floor": round(FLOOR, 3)}


def s3(rd: dict) -> dict:
    ys = {y: r3((rd["years"].get(str(y)) or {}).get("sharpe")) for y in YEARS}
    return {"pass": all(ys[y] is not None and ys[y] > 0.0 for y in YEARS), "years": {str(y): ys[y] for y in YEARS}}


def first_bar(rd: dict) -> dict:
    it = {"S0": s0(rd), "S1": s1(rd), "S2": s2(rd), "S3": s3(rd)}
    first = next((k for k in ("S0", "S1", "S2", "S3") if not it[k]["pass"]), None)
    return {"items": it, "pass": first is None, "first_failed": first}


def s4(rd_arm: dict, rd_c: dict | None) -> dict:
    """S4 (the coordinator's ruling 3): BOTH (a) the arm's Sharpe after costs minus C's after costs >= 1.000 and
    (b) the arm's Sharpe before costs minus C's before costs >= 1.000. A missing C reading fails."""
    a, c = r3(rd_arm.get("sharpe")), (r3(rd_c.get("sharpe")) if rd_c else None)
    a0, c0 = r3(rd_arm.get("sharpe_before_costs")), (r3(rd_c.get("sharpe_before_costs")) if rd_c else None)
    m = None if a is None or c is None else round(a - c, 3)
    m0 = None if a0 is None or c0 is None else round(a0 - c0, 3)
    ok_a = m is not None and m >= S4_MARGIN
    ok_b = m0 is not None and m0 >= S4_MARGIN
    return {"pass": bool(ok_a and ok_b), "after_costs": {"pass": bool(ok_a), "arm": a, "C": c, "margin": m},
            "before_costs": {"pass": bool(ok_b), "arm": a0, "C": c0, "margin": m0}}


def s5(rd_arm: dict, rd_late: dict) -> dict:
    a, b = r3(rd_arm["sharpe"]), r3(rd_late["sharpe"])
    return {"pass": bool(a is not None and b is not None and b < S5_FRACTION * a), "arm": a, "late": b}


def s6(rd_corner: dict) -> dict:
    a = r3(rd_corner["sharpe"])
    return {"pass": bool(a is not None and a > 0.0), "sharpe": a}


# ---------------------------------------------------------------- the truncation test (PLAN section 8)
def truncation_cuts() -> list:
    """Every piece boundary of the account (rows s_j - 1 and s_j, j = 2..20) and 200 random decision rows of the
    account (purpose 9: numpy.random.default_rng([20261206, 9, 0, 0]).choice(rows, 200, replace=False))."""
    lo, hi = G.decision_rows()
    b = []
    for j in G.SCORED:
        s, _ = G.piece_bounds(j)
        b += [s - 1, s]
    rnd = R.gen(R.P_TRUNC, 0, 0).choice(np.arange(lo, hi + 1), size=TRUNC_RANDOM, replace=False)
    return sorted(set(int(x) for x in b) | set(int(x) for x in rnd))


def truncation_test(build, tb: G.Table, P_full: np.ndarray, cuts: list) -> dict:
    """build(table) -> positions. For each cut c the positions are rebuilt from the table with every row after c
    removed, and rows 0..c must equal the full run's bit for bit. A failure makes the evaluation VOID."""
    bad = []
    for c in cuts:
        Pt = build(tb.cut(c))
        if len(Pt) != c + 1 or not np.array_equal(Pt, P_full[:c + 1]):
            bad.append(int(c))
    return {"pass": bool(cuts) and not bad, "cuts": len(cuts), "differing": len(bad),
            "first_differing_row": bad[0] if bad else None}


# ---------------------------------------------------------------- evaluations
def engine_check_void(rd: dict):
    """Ruling 7: the study's array engine beside the kernel's must agree exactly (largest per-row difference 0.0 and
    the same rebalance events); otherwise the evaluation is VOID. Returns the cause, or None."""
    d = rd.get("engine_check_max_abs_diff")
    if not isinstance(d, float) or d != 0.0:
        return "engine_check: largest per-row difference of net returns is not 0"
    if rd.get("engine_check_events_equal") is not True:
        return "engine_check: rebalance events differ"
    return None


def builder(run: str, label: str, picks: list | None):
    """The positions builder of an evaluation (used for the reading and for every cut of the truncation test)."""
    if run == "C":
        return c_positions
    if run == "H":
        return h_positions
    if label == "default":
        return lambda tb: oos_positions(tb, picks)
    if label == "late":
        return lambda tb: late(oos_positions(tb, picks))
    if label in CORNERS:
        cp = corner(picks, CORNERS[label])
        return lambda tb: oos_positions(tb, cp)
    raise ValueError(f"{run} {label}")


def evaluate(tb: G.Table, run: str, label: str, picks: list | None = None, arm_a: dict | None = None) -> dict:
    """One evaluation (no logging). For an arm's default the loop is run here; for its late copy and corners the
    picks come from the arm's logged row. Returns the row for the log (status ok / void / not_filed)."""
    row = {"run": run, "label": label}
    if run in ARMS and label == "default":
        try:
            ar = run_arm(tb, run)
        except MK.NotFiled:
            row["status"] = "not_filed"
            return row
        picks = ar["picks"]
        row.update({"picks": picks, "pick_fitness": [_f(x) for x in ar["fitness"]],
                    "best8_fitness": [[_f(x) for x in b] for b in ar["best8_fitness"]],
                    "draws_sha256": draws_sha256(ar["digests"])})
    build = builder(run, label, picks)
    P = build(tb)
    tt = truncation_test(build, tb, P, truncation_cuts())
    row["truncation"] = tt
    if not tt["pass"]:
        row["status"] = "void"
        row["void_cause"] = "truncation"
        return row
    rd = score(P, tb)
    cause = engine_check_void(rd)
    if cause is not None:                              # ruling 7: no reading is kept from a void evaluation
        row.update({"status": "void", "void_cause": cause,
                    "engine_check_max_abs_diff": rd["engine_check_max_abs_diff"],
                    "engine_check_events_equal": rd["engine_check_events_equal"]})
        return row
    row["reading"] = rd
    if run in ARMS and label == "default":
        row["first_bar"] = first_bar(rd)
        if run != "A" and arm_a is not None and arm_a.get("status") == "ok":
            pa = arm_a["reading"]["piece_sharpe"]
            pb = rd["piece_sharpe"]
            sa, sb = arm_a["reading"]["sharpe"], rd["sharpe"]
            ok_ab = isinstance(sa, float) and isinstance(sb, float)
            row["vs_A"] = {"sharpe_minus_A": _f(sb - sa) if ok_ab else None,
                           "pieces_better_than_A": int(sum(1 for a, b in zip(pa, pb)
                                                           if a is not None and b is not None and b > a)),
                           "pieces": len(pb)}
    row["status"] = "ok"
    return row


# ---------------------------------------------------------------- memory, hashes, versions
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


def memory_ok(m: dict) -> bool:
    """One market only: 600,000 KB physical and 600,000 KB commit available (the light floor of earlier studies)."""
    return (m.get("phys_kb") or 0) >= 600_000 and (m.get("commit_kb") or 0) >= 600_000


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
