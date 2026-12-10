"""Single source of truth: the 12-user push-notification example and every number the series uses.
Every value is computed here and asserted two ways where a second route exists: exact fractions (normal equations
solved by hand) against numpy least squares, and group-mean arithmetic against regression."""
import math
import numpy as np
from fractions import Fraction as Fr

# ---------- the cast: 12 users, one week after a push-notification launch
DEV = ["iOS"] * 4 + ["Android"] * 6 + ["Web"] * 2
NAMES = ["Ava", "Ben", "Cara", "Dev",  "Eli", "Fay", "Gus", "Hana", "Ivo", "Jo",  "Kai", "Lia"]   # invented; rows in device order
T = np.array([1, 0, 0, 0,  1, 1, 1, 0, 0, 0,  0, 0])        # push notifications on
Y = np.array([17, 12, 13, 14,  2, 3, 4, 1, 2, 3,  9, 10])   # sessions this week
U = np.array([1, 0, 0, 0,  1, 1, 2, 0, 0, 1,  0, 0])        # heavy-use months in the 2 months before launch (pre-treatment)
M = np.array([3, 0, 0, 0,  2, 4, 3, 0, 0, 0,  0, 0])        # pushes opened this week (post-treatment: caused by T)
N = len(Y)
IOS = np.array([d == "iOS" for d in DEV], int); AND = np.array([d == "Android" for d in DEV], int)
DEVICES = ("iOS", "Android", "Web")
assert N == 12 == len(NAMES) and T.sum() == 4 and set(U) == {0, 1, 2} and (M[T == 0] == 0).all()

C = {}
def put(k, v): C[k] = v; return v
mean = lambda xs: Fr(sum(int(v) for v in xs), len(xs))

# ---------- exact OLS (route 1) and numpy OLS (route 2)
def ols_exact(y, cols):
    """Solve the normal equations X'X b = X'y in fractions (Gauss-Jordan). Returns b with the constant first."""
    X = [[Fr(1)] + [Fr(int(c[i])) for c in cols] for i in range(len(y))]; k = len(X[0])
    A = [[sum(X[r][i] * X[r][j] for r in range(len(y))) for j in range(k)] + [sum(X[r][i] * int(y[r]) for r in range(len(y)))] for i in range(k)]
    for c in range(k):
        p = next(r for r in range(c, k) if A[r][c] != 0); A[c], A[p] = A[p], A[c]
        for r in range(k):
            if r != c and A[r][c] != 0:
                f = A[r][c] / A[c][c]; A[r] = [a - f * b for a, b in zip(A[r], A[c])]
    return [A[i][k] / A[i][i] for i in range(k)]

def ols(y, cols):
    """numpy least squares with classical standard errors; returns b, se, R^2, residuals."""
    X = np.column_stack([np.ones(len(y))] + [np.asarray(c, float) for c in cols]); y = np.asarray(y, float)
    b, *_ = np.linalg.lstsq(X, y, rcond=None); e = y - X @ b; k = X.shape[1]
    s2 = e @ e / (len(y) - k); se = np.sqrt(np.diag(s2 * np.linalg.inv(X.T @ X)))
    r2 = 1 - e @ e / ((y - y.mean()) @ (y - y.mean()))
    return b, se, r2, e

def both(y, cols, j):
    """Coefficient j by both routes; assert they agree; return the exact one."""
    ex = ols_exact(y, cols); nb = ols(y, cols)[0]
    assert np.allclose([float(v) for v in ex], nb, atol=1e-9), (ex, nb)
    return ex[j]

# ---------- Part 1: the naive gap and what it mixes
put('m1', mean(Y[T == 1])); put('m0', mean(Y[T == 0])); put('naive', C['m1'] - C['m0'])
assert (C['m1'], C['m0'], C['naive']) == (Fr(13, 2), 8, Fr(-3, 2))
assert sum(Y[T == 1]) == 26 and sum(Y[T == 0]) == 64
assert math.isclose(float(C['naive']), ols(Y, [T])[0][1])                     # route 2: Y ~ T
grp = {d: np.array(DEV) == d for d in DEVICES}
put('mean_dev', {d: (mean(Y[grp[d] & (T == 1)]) if (grp[d] & (T == 1)).any() else None, mean(Y[grp[d] & (T == 0)])) for d in DEVICES})
put('tau', {d: C['mean_dev'][d][0] - C['mean_dev'][d][1] for d in ("iOS", "Android")})
assert C['tau'] == {"iOS": 4, "Android": 1} and C['mean_dev']['Web'] == (None, Fr(19, 2))
put('n', {d: int(grp[d].sum()) for d in DEVICES}); put('nt', {d: int((grp[d] & (T == 1)).sum()) for d in DEVICES})
put('p', {d: Fr(C['nt'][d], C['n'][d]) for d in DEVICES}); assert C['p'] == {"iOS": Fr(1, 4), "Android": Fr(1, 2), "Web": 0}
# ATT and selection bias: the untreated outcome of a push user is estimated by the no-push mean on the same device
y0_t = sum(C['mean_dev'][DEV[i]][1] for i in range(N) if T[i]) / int(T.sum())
put('y0_treated', y0_t); put('att', C['m1'] - y0_t); put('selbias', y0_t - C['m0'])
assert C['att'] == Fr(7, 4) and C['selbias'] == Fr(-13, 4) and C['att'] + C['selbias'] == C['naive']
assert C['att'] == sum(C['tau'][DEV[i]] for i in range(N) if T[i]) / 4        # route 2: average of the push users' device gaps
# three ways to combine +4 and +1
D2 = ("iOS", "Android")
put('simple', sum(C['tau'][d] for d in D2) / 2)
put('bysize', sum(C['n'][d] * C['tau'][d] for d in D2) / sum(C['n'][d] for d in D2))
put('w', {d: C['n'][d] * C['p'][d] * (1 - C['p'][d]) for d in D2})
put('byvar', sum(C['w'][d] * C['tau'][d] for d in D2) / sum(C['w'][d] for d in D2))
assert (C['simple'], C['bysize'], C['byvar']) == (Fr(5, 2), Fr(11, 5), 2) and C['w'] == {"iOS": Fr(3, 4), "Android": Fr(3, 2)}
# regression with device dummies (web is the baseline) gives the variance-weighted average
b_dev = ols_exact(Y, [IOS, AND, T]); put('b_dev', b_dev)
assert b_dev == [Fr(19, 2), 4, -8, 2] and both(Y, [IOS, AND, T], 3) == C['byvar']
# the weight is the variance of T inside the device: p(1-p) is largest at p = 1/2
assert all(Fr(1, 2) * Fr(1, 2) >= Fr(k, 20) * (1 - Fr(k, 20)) for k in range(21))
assert C['n']['iOS'] * Fr(19, 20) * Fr(1, 20) < C['w']['iOS']                    # a 95%-opt-in iOS group would weigh less
# dropping the web users leaves the push coefficient unchanged (no overlap: they carry no comparison)
nw = ~grp["Web"]; assert both(Y[nw], [IOS[nw], T[nw]], 2) == 2

# ---------- Part 2: when is the coefficient causal?
# a coin flip gives p = 1/2 in every device, so the weights n p(1-p) are proportional to n: regression = size-weighted
TX = np.array([1, 1, 0, 0,  1, 1, 1, 0, 0, 0,  0, 0]); YX = np.array([17, 17, 12, 14,  2, 3, 4, 1, 2, 3,  9, 10])
assert mean(YX[grp["iOS"] & (TX == 1)]) - mean(YX[grp["iOS"] & (TX == 0)]) == 4
put('b_coin', both(YX, [IOS, AND, TX], 3)); assert C['b_coin'] == C['bysize'] == Fr(11, 5)
put('w_coin', {d: C['n'][d] * Fr(1, 4) for d in D2}); assert C['w_coin'] == {"iOS": 1, "Android": Fr(3, 2)}
# the omitted-variable identity, in fractions: short - long = pi * gamma
put('b_short', both(Y, [IOS, AND, T], 3))
lng = ols_exact(Y, [IOS, AND, T, U]); put('b_long', lng[3]); put('gamma', lng[4])
put('pi', both(U, [IOS, AND, T], 3))
assert (C['b_short'], C['b_long'], C['gamma'], C['pi']) == (2, Fr(1, 2), Fr(3, 2), 1)
assert C['b_short'] - C['b_long'] == C['pi'] * C['gamma']
assert both(Y, [IOS, AND, T, U], 3) == C['b_long']
# the identity holds for any U, not only ours (it is algebra, not luck)
rng = np.random.default_rng(3)
for _ in range(20):
    Ur = rng.integers(0, 4, N); s = ols_exact(Y, [IOS, AND, T])[3]; l = ols_exact(Y, [IOS, AND, T, Ur]); p_ = ols_exact(Ur, [IOS, AND, T])[3]
    assert s - l[3] == p_ * l[4]
put('ubar', {t: mean(U[T == t]) for t in (0, 1)})                                    # raw U means by T, for the confounder story
assert C['ubar'] == {0: Fr(1, 8), 1: Fr(5, 4)}

# ---------- Part 3: controls that help, controls that hurt
# a post-treatment control: pushes opened (M) is caused by T, so it blocks part of the effect we want
bad = ols_exact(Y, [IOS, AND, T, U, M]); put('b_bad', bad[3]); put('g_m', bad[5])
assert (C['b_bad'], C['g_m']) == (-1, Fr(1, 2)) and both(Y, [IOS, AND, T, U, M], 3) == -1
# standard errors: three models
FITS = {"none": [T], "device": [IOS, AND, T], "device+U": [IOS, AND, T, U]}
SE = {}
for k_, cols in FITS.items():
    b, se, r2, e = ols(Y, cols); j = 1 if k_ == "none" else 3
    tt = ols(T, [c for c in cols if c is not T])[3] if k_ != "none" else T - T.mean()      # T with the other regressors taken out
    sig = math.sqrt(e @ e / (N - (len(cols) + 1)))
    formula = sig / (math.sqrt(N) * tt.std())
    assert math.isclose(formula, se[j]), (k_, formula, se[j])
    SE[k_] = dict(b=b[j], se=se[j], r2=r2, sig=sig, sdt=tt.std(), k=len(cols) + 1)
put('SE', SE)
assert SE["device"]["se"] < SE["none"]["se"] and SE["device+U"]["se"] > SE["device"]["se"] and SE["device+U"]["r2"] > SE["device"]["r2"]
# the same 12 users copied 100 times: same coefficient, standard error about 10 times smaller
REP = 100
b100, se100, _, _ = ols(np.tile(Y, REP), [np.tile(c, REP) for c in FITS["device+U"]])
put('se100', se100[3]); put('se_ratio', SE["device+U"]["se"] / se100[3]); assert math.isclose(b100[3], 0.5)
# √100 = 10 from the sample size, the rest from degrees of freedom: 5 coefficients use 5 of 12 rows but 5 of 1,200
assert math.isclose(C['se_ratio'], 10 * math.sqrt((N * REP - 5) / (REP * (N - 5))))
# residuals of Y ~ device + T: zero on average in every device and uncorrelated with T, but they rise with U
e_dev = ols(Y, FITS["device"])[3]
assert all(abs(e_dev[grp[d]].mean()) < 1e-12 for d in DEVICES) and abs(e_dev @ (T - T.mean())) < 1e-9
put('res_u', {u: float(e_dev[U == u].mean()) for u in (0, 1, 2)}); put('n_u', {u: int((U == u).sum()) for u in (0, 1, 2)})
assert C['res_u'][0] < 0 < C['res_u'][1] < C['res_u'][2] and C['n_u'] == {0: 7, 1: 4, 2: 1}
e_long = ols(Y, FITS["device+U"])[3]; assert abs(e_long @ (U - U.mean())) < 1e-9
re_ = [Fr(int(Y[i])) - (b_dev[0] + b_dev[1] * int(IOS[i]) + b_dev[2] * int(AND[i]) + b_dev[3] * int(T[i])) for i in range(N)]
put('res_exact', {u: sum(r for r, uu in zip(re_, U) if uu == u) / C['n_u'][u] for u in (0, 1, 2)})
assert C['res_exact'] == {0: Fr(-3, 14), 1: Fr(1, 4), 2: Fr(1, 2)}
assert all(math.isclose(float(C['res_exact'][u]), C['res_u'][u]) for u in (0, 1, 2))
put('res_list', re_)
# interactions: one average hides two different effects
ix = ols_exact(Y, [IOS, AND, T, T * IOS]); put('ix_and', ix[3]); put('ix_int', ix[4])
assert (ix[3], ix[4]) == (1, 3) and ix[3] + ix[4] == C['tau']['iOS'] and ix[3] == C['tau']['Android']   # route 2: the device gaps
ixu = ols_exact(Y, [IOS, AND, T, U, T * IOS]); put('ixu_and', ixu[3]); put('ixu_int', ixu[5]); put('ixu_ios', ixu[3] + ixu[5])
assert (C['ixu_and'], C['ixu_int'], C['ixu_ios']) == (Fr(-1, 2), 3, Fr(5, 2)) and both(Y, [IOS, AND, T, U, T * IOS], 5) == 3

# ---------- formatted values for prose (V)
def s(v, d=None):
    """Display a number: fractions as short decimals, minus as U+2212."""
    v = float(v)
    t = (f"{v:.{d}f}" if d is not None else (f"{v:g}" if abs(v * 100 - round(v * 100)) < 1e-9 else f"{v:.3f}"))
    return t.replace("-", "−")
f1 = lambda v: s(v, 1); f2 = lambda v: s(v, 2)
V = dict(
  N=str(N), m1=f1(C['m1']), m0=f1(C['m0']), naive=f1(C['naive']), naive_abs=f1(-C['naive']), sum1="26", sum0="64",
  att=f2(C['att']), sel=f2(C['selbias']), y0t=f2(C['y0_treated']),
  ios1=f"{C['mean_dev']['iOS'][0]:g}", ios0=f"{float(C['mean_dev']['iOS'][1]):g}", and1=f"{float(C['mean_dev']['Android'][0]):g}",
  and0=f"{float(C['mean_dev']['Android'][1]):g}", web0=f1(C['mean_dev']['Web'][1]),
  tau_ios=f"{float(C['tau']['iOS']):g}", tau_and=f"{float(C['tau']['Android']):g}",
  simple=f1(C['simple']), bysize=f1(C['bysize']), byvar=f1(C['byvar']),
  w_ios=f2(C['w']['iOS']), w_and=f2(C['w']['Android']), wsum=f2(sum(C['w'].values())), wnum=f1(sum(C['w'][d] * C['tau'][d] for d in D2)),
  a_web=f1(b_dev[0]), d_ios=f1(b_dev[1]), d_and=f1(b_dev[2]), b_dev=f1(b_dev[3]),
  b_coin=f1(C['b_coin']), wc_ios=f"{float(C['w_coin']['iOS']):g}", wc_and=f1(C['w_coin']['Android']),
  b_short=f1(C['b_short']), b_long=f1(C['b_long']), gamma=f1(C['gamma']), pi=f1(C['pi']), ovb=f1(C['b_short'] - C['b_long']),
  u1=f2(C['ubar'][1]), u0=f"{float(C['ubar'][0]):.3f}",
  b_bad=f1(C['b_bad']), g_m=f1(C['g_m']),
  se_none=f2(SE['none']['se']), se_dev=f2(SE['device']['se']), se_u=f2(SE['device+U']['se']),
  r2_none=f"{SE['none']['r2']:.3f}", r2_dev=f"{SE['device']['r2']:.3f}", r2_u=f"{SE['device+U']['r2']:.3f}",
  sig_u=f"{SE['device+U']['sig']:.3f}", sdt_u=f"{SE['device+U']['sdt']:.3f}", sig_dev=f"{SE['device']['sig']:.3f}", sdt_dev=f"{SE['device']['sdt']:.3f}",
  sqrtn=f"{math.sqrt(N):.3f}", se100=f"{C['se100']:.3f}", se_ratio=f1(C['se_ratio']), b_none=f1(SE['none']['b']),
  res0=s(C['res_u'][0], 2), res1=f2(C['res_u'][1]), res2=f2(C['res_u'][2]), n_u0="7", n_u1="4", n_u2="1",
  ix_and=f1(C['ix_and']), ix_int=f1(C['ix_int']), ixu_and=f1(C['ixu_and']), ixu_int=f1(C['ixu_int']), ixu_ios=f1(C['ixu_ios']),
)
