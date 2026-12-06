"""KP-038, generation 10, round 1: THE RULE FAMILY AND THE LOOP. NOT kernel code; nothing in omr/ imports it.

The family (generations/gen010/PLAN.md, section 4), five numbers L, d, theta, k, e, on a path of hourly rows with
x_t = ln C_t (path-local rows 0..n-1):
  W = max(L, 24); m_t = x_t - x_(t-L); S_t = x_t - x_(t-W); Q_t = sum of (x_u - x_(u-1))^2 for u = t-W+1 .. t, as a
  difference of running sums started at the path's row 0; s_t = sqrt(max(0, Q_t / W - (S_t / W)^2)) x sqrt(L) (the
  population standard deviation of the last W hourly log returns times sqrt(L)); z_t = m_t / s_t, 0 where s_t = 0;
  g_t = d x clip(z_t / k, -1, 1) if |z_t| >= theta, else 0; p_t = a g_t + (1 - a) p_(t-1), a = 2 / (e + 1) (e = 1:
  p_t = g_t); p_t = 0 for t < W (before the indicators are warm), so the smoothing starts from 0 at row W.
  p_t is decided at the close of row t and is the target held from the open of row t + 1.
Bounds: L integer 2..168; d +1 or -1; theta [0, 2]; k [0.5, 3]; e integer 1..24.

The loop (section 5), identical for every arm, on a learning set of paths (each 192 + 1080 rows): 32 rules, 8
scorings; each scoring orders the population by fitness (ties by the lower index), keeps the best 8 and (after
scorings 1..7) makes 24 children; the pick is the best rule at the 8th scoring; the best 8 at the 8th scoring
start the arm's next piece beside 24 fresh starting draws.
Fitness: the mean over the paths of the set of the path's Sharpe after costs over its 1080 scored rows (engine from
the path's row 192, flat, equity 1; the target at row j is p_(j-1); g10_engine.daily_sharpe over 45 days).
Random numbers: numpy.random.default_rng([20261206, purpose, piece, round]) (PCG64 seeded by a SeedSequence);
purposes 1 starting draws, 2 parent choice and mutation (3, 4, 5 made paths of B1, B2, B3: g10_make; 9 the
truncation test's random rows: g10_eval). No seed depends on the arm.
"""
from __future__ import annotations

import hashlib
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import g10_engine as EN  # noqa: E402

SEED = 20261206
P_START, P_MUT, P_B1, P_B2, P_B3, P_TRUNC = 1, 2, 3, 4, 5, 9
POP, KEEP, CHILDREN, SCORINGS = 32, 8, 24, 8
FRESH = 24                                       # fresh starting draws at pieces 2..19
L_MIN, L_MAX, TH_MIN, TH_MAX, K_MIN, K_MAX, E_MIN, E_MAX = 2, 168, 0.0, 2.0, 0.5, 3.0, 1, 24
W_MIN = 24
WARM = 192
N_DAYS = 45
FIELDS = ("L", "d", "theta", "k", "e")


def gen(purpose: int, piece: int, rnd: int) -> np.random.Generator:
    """numpy.random.Generator(PCG64(SeedSequence([20261206, purpose, piece, round])))."""
    return np.random.default_rng([SEED, int(purpose), int(piece), int(rnd)])


def rnd_half_up(v):
    """round(v) = floor(v + 0.5) (as the kernel's jitter rounds integers)."""
    return np.floor(np.asarray(v, dtype=np.float64) + 0.5)


# ---------------------------------------------------------------- rules as arrays
def make_rules(L, d, theta, k, e) -> dict:
    return {"L": np.asarray(L, dtype=np.int64), "d": np.asarray(d, dtype=np.int64),
            "theta": np.asarray(theta, dtype=np.float64), "k": np.asarray(k, dtype=np.float64),
            "e": np.asarray(e, dtype=np.int64)}


def take(rules: dict, idx) -> dict:
    idx = np.asarray(idx, dtype=np.int64)
    return {f: np.array(rules[f][idx]) for f in FIELDS}


def concat(a: dict, b: dict) -> dict:
    return {f: np.concatenate([a[f], b[f]]) for f in FIELDS}


def n_rules(rules: dict) -> int:
    return int(len(rules["L"]))


def rule_at(rules: dict, i: int) -> dict:
    """One rule as plain numbers (the form logged and read back)."""
    return {"L": int(rules["L"][i]), "d": int(rules["d"][i]), "theta": float(rules["theta"][i]),
            "k": float(rules["k"][i]), "e": int(rules["e"][i])}


def from_list(lst: list) -> dict:
    return make_rules([r["L"] for r in lst], [r["d"] for r in lst], [r["theta"] for r in lst],
                      [r["k"] for r in lst], [r["e"] for r in lst])


def in_bounds(rules: dict) -> bool:
    L, d, th, k, e = (rules[f] for f in FIELDS)
    return bool(np.all((L >= L_MIN) & (L <= L_MAX)) and np.all(np.isin(d, (-1, 1)))
                and np.all((th >= TH_MIN) & (th <= TH_MAX)) and np.all((k >= K_MIN) & (k <= K_MAX))
                and np.all((e >= E_MIN) & (e <= E_MAX)))


def rules_digest(rules: dict) -> str:
    h = hashlib.sha256()
    for f in FIELDS:
        h.update(np.ascontiguousarray(rules[f]).tobytes())
    return h.hexdigest()


def starting_draws(piece: int, n: int = POP) -> dict:
    """The starting draws of a piece (purpose 1, round 0), drawn field by field in this order:
    L = round(exp(U(ln 2, ln 168))); d = +1 if U(0, 1) < 0.5 else -1; theta = U(0, 2); k = U(0.5, 3);
    e = round(exp(U(ln 1, ln 24))). Piece 1 uses all 32; pieces 2..19 use the first 24 (after the arm's best 8);
    the yardstick C uses all 32 of every piece."""
    g = gen(P_START, piece, 0)
    uL = g.uniform(math.log(2.0), math.log(168.0), n)
    ud = g.random(n)
    th = g.uniform(0.0, 2.0, n)
    k = g.uniform(0.5, 3.0, n)
    ue = g.uniform(0.0, math.log(24.0), n)
    L = np.clip(rnd_half_up(np.exp(uL)), L_MIN, L_MAX).astype(np.int64)
    d = np.where(ud < 0.5, 1, -1).astype(np.int64)
    e = np.clip(rnd_half_up(np.exp(ue)), E_MIN, E_MAX).astype(np.int64)
    return make_rules(L, d, th, k, e)


def mutation_draws(piece: int, rnd: int) -> dict:
    """The draws for the 24 children after scoring `rnd` (1..7) of a piece (purpose 2), in this order: parents
    U{0..7} (24), N(0,1) for L (24), U(0,1) for the flip of d (24), N(0,1) for theta (24), N(0,1) for k (24),
    N(0,1) for e (24)."""
    g = gen(P_MUT, piece, rnd)
    return {"parent": g.integers(0, KEEP, size=CHILDREN), "nL": g.standard_normal(CHILDREN),
            "flip": g.random(CHILDREN), "nth": g.standard_normal(CHILDREN), "nk": g.standard_normal(CHILDREN),
            "ne": g.standard_normal(CHILDREN)}


def mutate(kept: dict, dr: dict) -> dict:
    """24 children of the 8 kept rules: L <- round(L exp(0.3 N)) clipped; d flipped with probability 0.1;
    theta <- clip(theta + 0.2 N); k <- clip(k exp(0.2 N)); e <- round(e exp(0.3 N)) clipped."""
    par = dr["parent"]
    L = np.clip(rnd_half_up(kept["L"][par] * np.exp(0.3 * dr["nL"])), L_MIN, L_MAX).astype(np.int64)
    d = np.where(dr["flip"] < 0.1, -kept["d"][par], kept["d"][par]).astype(np.int64)
    th = np.clip(kept["theta"][par] + 0.2 * dr["nth"], TH_MIN, TH_MAX)
    k = np.clip(kept["k"][par] * np.exp(0.2 * dr["nk"]), K_MIN, K_MAX)
    e = np.clip(rnd_half_up(kept["e"][par] * np.exp(0.3 * dr["ne"])), E_MIN, E_MAX).astype(np.int64)
    return make_rules(L, d, th, k, e)


def draws_digest(dr: dict) -> str:
    h = hashlib.sha256()
    for key in ("parent", "nL", "flip", "nth", "nk", "ne"):
        h.update(np.ascontiguousarray(dr[key]).tobytes())
    return h.hexdigest()


# ---------------------------------------------------------------- positions
def _positions_impl(x, L, d, theta, k, e):
    n = x.shape[0]
    W = L if L > W_MIN else W_MIN
    p = np.zeros(n)
    c2 = np.zeros(n)
    for u in range(1, n):
        r = x[u] - x[u - 1]
        c2[u] = c2[u - 1] + r * r
    a = 2.0 / (e + 1.0)
    sL = math.sqrt(L)
    prev = 0.0
    for t in range(W, n):
        mean = (x[t] - x[t - W]) / W
        var = (c2[t] - c2[t - W]) / W - mean * mean
        if var < 0.0:
            var = 0.0
        s = math.sqrt(var) * sL
        if s > 0.0:
            z = (x[t] - x[t - L]) / s
        else:
            z = 0.0
        if abs(z) >= theta:
            q = z / k
            if q > 1.0:
                q = 1.0
            elif q < -1.0:
                q = -1.0
            g = d * q
        else:
            g = 0.0
        if e == 1:
            cur = g
        else:
            cur = a * g + (1.0 - a) * prev
        p[t] = cur
        prev = cur
    return p


_positions = EN._njit(_positions_impl)


def positions(x: np.ndarray, rule: dict) -> np.ndarray:
    """p_t on every row of the path whose log closes are x (rows decided at their close)."""
    return _positions(np.ascontiguousarray(np.asarray(x, dtype=np.float64)), int(rule["L"]), float(rule["d"]),
                      float(rule["theta"]), float(rule["k"]), int(rule["e"]))


# ---------------------------------------------------------------- fitness
def _fitness_impl(X, OP, FR, Ls, ds, ths, ks, es, warm, n_days, cost_rate, band, liq_frac, out):
    P = X.shape[0]
    R = Ls.shape[0]
    ns = n_days * 24
    ones = np.ones(ns)
    tgt = np.empty(ns)
    for r in range(R):
        tot = 0.0
        for j in range(P):
            p = _positions(X[j], Ls[r], ds[r], ths[r], ks[r], es[r])
            for i in range(ns):
                tgt[i] = p[warm + i - 1]
            res = EN._core1(OP[j, warm:warm + ns], FR[j, warm:warm + ns], ones, ones, tgt, cost_rate, band, liq_frac)
            tot += EN.daily_sharpe(res[1], res[0], n_days)
        out[r] = tot / P
    return out


_fitness = EN._njit(_fitness_impl)


def fitness(rules: dict, ls: dict) -> np.ndarray:
    """Fitness of each rule on the learning set ls = {"X": log closes, "OP": opens, "FR": funding} (paths x 1272)."""
    out = np.zeros(n_rules(rules))
    _fitness(ls["X"], ls["OP"], ls["FR"], rules["L"], rules["d"].astype(np.float64), rules["theta"], rules["k"],
             rules["e"], WARM, N_DAYS, EN.COST, EN.BAND, EN.LIQ, out)
    return out


def path_sharpe(x, op, fr, rule) -> float:
    """One rule's Sharpe after costs on one path (the quantity the fitness averages), through run1."""
    p = positions(x, rule)
    ns = N_DAYS * 24
    tgt = p[WARM - 1:WARM - 1 + ns]
    one = np.ones(ns)
    run = EN.run1(op[WARM:WARM + ns], fr[WARM:WARM + ns], one, one, tgt)
    return float(EN.daily_sharpe(run["pre"], run["equity"], N_DAYS))


# ---------------------------------------------------------------- the loop on one learning set
def loop(ls: dict, piece: int, carry8: dict | None) -> dict:
    """The loop of one piece. carry8: the arm's best 8 at the 8th scoring of the previous piece (None at piece 1).
    Returns the pick, its fitness, the best 8, and the digests of the draws used (common random numbers)."""
    start = starting_draws(piece)
    if carry8 is None:
        pop = start
        fresh = start
    else:
        fresh = take(start, np.arange(FRESH))
        pop = concat(carry8, fresh)
    digests = {"fresh": rules_digest(fresh), "mutation": []}
    known = None
    order = None
    f = None
    for s in range(1, SCORINGS + 1):
        if known is None:
            f = fitness(pop, ls)
        else:
            f = np.empty(POP)
            f[:KEEP] = known
            f[KEEP:] = fitness(take(pop, np.arange(KEEP, POP)), ls)
        order = np.argsort(-f, kind="stable")
        if s == SCORINGS:
            break
        kept = take(pop, order[:KEEP])
        known = f[order[:KEEP]].copy()
        dr = mutation_draws(piece, s)
        digests["mutation"].append(draws_digest(dr))
        pop = concat(kept, mutate(kept, dr))
    best8 = take(pop, order[:KEEP])
    return {"pick": rule_at(pop, int(order[0])), "fitness": float(f[order[0]]), "best8": best8,
            "best8_fitness": [float(v) for v in f[order[:KEEP]]], "digests": digests,
            "pop_digest_final": rules_digest(pop)}
