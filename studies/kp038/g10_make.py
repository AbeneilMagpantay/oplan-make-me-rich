"""KP-038, generation 10, round 1: MADE PATHS. NOT kernel code; nothing in omr/ imports it.

Input of every method (generations/gen010/PLAN.md, section 6): piece_rows = the piece's 1080 real rows and pre_rows =
the 192 real rows before it, each a dict of arrays (g10_panel.Table.rows: ns, open, high, low, close, volume,
is_gap, fr, is_fund, dn, up, hour, gap, body); a row t is carried as gap a_t = ln(O_t / C_(t-1)), body
b_t = ln(C_t / O_t), its funding (fr, is_fund) and its hour of day. Output: n_paths made paths of 1272 rows
(192 + 1080), each starting at 00:00 at price level 1.0: {"open", "close", "fr", "is_fund", "hour"} arrays of shape
(n_paths, 1272); a made row with gap a and body b has open = C_prev exp(a) and close = open exp(b), C_prev of the
first row = 1.0. Neither B1 nor B2 reads pre_rows; B3's method may (the call names them as its input).

  B1 (reshuffle)   18 blocks of 72 rows (three whole UTC days), each starting at 00:00 of a day drawn uniformly from
                   the piece's 45 days, the days wrapping from the piece's last day to its first; cut to 1272 rows; a
                   made row takes the gap, body, funding and hour of its source row. Draws (purpose 3, round 0):
                   integers U{0..44} of shape (n_paths, 18).
  B2 (imitation)   (the coordinator's ruling 2, stage 1b) r_t = a_t + b_t on the piece; mu = mean(r); v_1 = sample
                   variance of r (ddof 1); v_1 first, then v_t = 0.03 (r_(t-1) - mu)^2 + 0.94 v_(t-1) + 0.03 v_1;
                   z_t = (r_t - mu) / sqrt(v_t); the pool of shocks centred (z <- z - mean(z)) and scaled to unit mean
                   square (z <- z / sqrt(mean(z^2))). A path: v*_1 = v_1; each row draws z* uniformly with replacement
                   from the 1080 shocks; r*_t = mu + sqrt(v*_t) z*_t; v*_(t+1) = 0.03 (r*_t - mu)^2 + 0.94 v*_t +
                   0.03 v_1; gap 0, body r*_t; at each hour of day at which the piece has a funding row, the funding
                   is the mean rate of the piece's funding rows at that hour, elsewhere none. Draws (purpose 4, round
                   0): integers U{0..1079} of shape (n_paths, 1272).
  B3               make_paths_b3: raises NotFiled until the coordinator supplies a method (purpose 5, round 0).
make() checks the output's form and refuses, by name (MadePathOverflow), made paths whose prices leave the
floating-point range (kept by ruling 2 as a guard); the arm's evaluation is then a fault.
"""
from __future__ import annotations

import numpy as np

N_PIECE = 1080
N_PATH = 1272
DAYS = 45
BLOCK_DAYS = 3
N_BLOCKS = 18
G_ALPHA = 0.03               # B2 (ruling 2): weight of the last squared deviation
G_BETA = 0.94                # weight of the last variance
G_OMEGA = 0.03               # weight of the piece's variance v_1 (persistence 0.97, mean-reverting to v_1)


class NotFiled(RuntimeError):
    pass


class MadePathOverflow(ValueError):
    """A made path whose price left the floating-point range (a guard; refused by name, the evaluation a fault)."""


def _check_piece(piece_rows: dict) -> None:
    if len(piece_rows["gap"]) != N_PIECE:
        raise ValueError(f"a piece has {N_PIECE} rows, not {len(piece_rows['gap'])}")
    if int(piece_rows["hour"][0]) != 0:
        raise ValueError("a piece starts at 00:00")


def paths_from(gap: np.ndarray, body: np.ndarray, fr: np.ndarray, is_fund: np.ndarray, hour: np.ndarray) -> dict:
    """Made paths from carried rows (n_paths x 1272): open and close chained from a previous close of 1.0."""
    x = np.cumsum(gap + body, axis=1)
    xprev = np.concatenate([np.zeros((x.shape[0], 1)), x[:, :-1]], axis=1)
    with np.errstate(over="ignore", invalid="ignore"):         # an overflow is refused by make() below, by name
        op, cl = np.exp(xprev + gap), np.exp(x)
    return {"open": op, "close": cl, "fr": np.asarray(fr, dtype=np.float64),
            "is_fund": np.asarray(is_fund, dtype=bool), "hour": np.asarray(hour, dtype=np.int64)}


def b1_sources(days: np.ndarray) -> np.ndarray:
    """Piece-local source rows of every made row, from the drawn block-start days (n_paths x 18)."""
    n_paths = days.shape[0]
    src = np.empty((n_paths, N_BLOCKS * BLOCK_DAYS * 24), dtype=np.int64)
    hrs = np.arange(24)
    for i in range(n_paths):
        for b in range(N_BLOCKS):
            for j in range(BLOCK_DAYS):
                day = (int(days[i, b]) + j) % DAYS
                a = (b * BLOCK_DAYS + j) * 24
                src[i, a:a + 24] = day * 24 + hrs
    return src[:, :N_PATH]


def make_paths_b1(piece_rows: dict, pre_rows: dict, n_paths: int, rng) -> dict:
    _check_piece(piece_rows)
    days = rng.integers(0, DAYS, size=(n_paths, N_BLOCKS))
    src = b1_sources(days)
    out = paths_from(piece_rows["gap"][src], piece_rows["body"][src], piece_rows["fr"][src],
                     piece_rows["is_fund"][src], piece_rows["hour"][src])
    out["src"] = src
    return out


def b2_model(piece_rows: dict) -> tuple:
    """(mu, v_1, shocks z) of B2 on the piece (ruling 2): the mean-reverting variance, the shocks centred and scaled
    to unit mean square."""
    r = np.asarray(piece_rows["gap"], dtype=np.float64) + np.asarray(piece_rows["body"], dtype=np.float64)
    mu = float(r.mean())
    v1 = float(r.var(ddof=1))
    if not v1 > 0.0:
        raise ValueError("B2 needs a piece with positive variance")
    v = np.empty(len(r))
    v[0] = v1
    for t in range(1, len(r)):
        v[t] = G_ALPHA * (r[t - 1] - mu) ** 2 + G_BETA * v[t - 1] + G_OMEGA * v1
    z = (r - mu) / np.sqrt(v)
    z = z - z.mean()
    z = z / np.sqrt(np.mean(z * z))
    return mu, v1, z


def b2_funding(piece_rows: dict) -> dict:
    """{hour of day: mean rate of the piece's funding rows at that hour} for every hour that has one."""
    hr = np.asarray(piece_rows["hour"])
    isf = np.asarray(piece_rows["is_fund"], dtype=bool)
    fr = np.asarray(piece_rows["fr"], dtype=np.float64)
    return {int(h): float(fr[isf & (hr == h)].mean()) for h in sorted(set(hr[isf].tolist()))}


def make_paths_b2(piece_rows: dict, pre_rows: dict, n_paths: int, rng) -> dict:
    _check_piece(piece_rows)
    mu, v1, z = b2_model(piece_rows)
    idx = rng.integers(0, N_PIECE, size=(n_paths, N_PATH))
    zs = z[idx]
    rs = np.empty((n_paths, N_PATH))
    vs = np.full(n_paths, v1)
    for t in range(N_PATH):
        rs[:, t] = mu + np.sqrt(vs) * zs[:, t]
        vs = G_ALPHA * (rs[:, t] - mu) ** 2 + G_BETA * vs + G_OMEGA * v1
    hour = np.tile(np.arange(N_PATH) % 24, (n_paths, 1))
    fmean = b2_funding(piece_rows)
    rate_by_hour = np.zeros(24)
    is_f_hour = np.zeros(24, dtype=bool)
    for h, m in fmean.items():
        rate_by_hour[h] = m
        is_f_hour[h] = True
    out = paths_from(np.zeros((n_paths, N_PATH)), rs, rate_by_hour[hour], is_f_hour[hour], hour)
    out["shock_idx"] = idx
    return out


def make_paths_b3(piece_rows: dict, pre_rows: dict, n_paths: int, rng) -> dict:
    """The second assistant's method, when the coordinator supplies it (KP-038 rule 5). Until then: not filed."""
    raise NotFiled("not filed")


MAKERS = {"B1": make_paths_b1, "B2": make_paths_b2, "B3": make_paths_b3}
PURPOSE = {"B1": 3, "B2": 4, "B3": 5}


def make(arm: str, piece_rows: dict, pre_rows: dict, n_paths: int, rng) -> dict:
    out = MAKERS[arm](piece_rows, pre_rows, n_paths, rng)
    for key in ("open", "close", "fr", "is_fund"):
        if key not in out or np.shape(out[key]) != (n_paths, N_PATH):
            raise ValueError(f"{arm}: made paths need {key} of shape ({n_paths}, {N_PATH})")
    bad = ~(np.isfinite(out["open"]) & (out["open"] > 0) & np.isfinite(out["close"]) & (out["close"] > 0))
    if bad.any():
        raise MadePathOverflow(f"{arm}: {int(bad.any(axis=1).sum())} of {n_paths} made paths left the floating-point "
                               f"range of prices (overflow or underflow); the method is kept as written, and the "
                               f"evaluation is a fault")
    if not np.all(np.isfinite(out["fr"])):
        raise ValueError(f"{arm}: made paths need finite funding")
    return out
