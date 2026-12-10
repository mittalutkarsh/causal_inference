"""The worked-example traces: the twelve named users' real rows, step by step, one trace per section.
Every cell is computed here from data.py; nothing is typed. Ava (iOS, push), Eli (Android, push) and Kai (web)
are meta.SPOTLIGHT and are tinted in every table."""
import math
from fractions import Fraction as Fr
import numpy as np
from data import (NAMES, DEV, T, Y, U, M, TX, YX, N, C, V, SE, IOS, AND, grp, s, f1, f2, ols_exact, mean, e_long)

idx = lambda cond: [i for i in range(N) if cond(i)]
PUSH, NOPUSH = idx(lambda i: T[i]), idx(lambda i: not T[i])
def rows(ix, *cols): return [[NAMES[i]] + [c(i) for c in cols] for i in ix]
dev = lambda i: DEV[i]; tt = lambda i: int(T[i]); yy = lambda i: int(Y[i]); uu = lambda i: int(U[i]); mm = lambda i: int(M[i])
b = C['b_dev']                                                                   # α, δ_iOS, δ_Android, β of Y ~ device + push
fit = lambda i: b[0] + b[1] * int(IOS[i]) + b[2] * int(AND[i]) + b[3] * int(T[i])
res = C['res_list']
y0 = lambda i: C['mean_dev'][DEV[i]][1]                                            # same-device no-push mean
udiff = {d: (mean(U[grp[d] & (T == 1)]), mean(U[grp[d] & (T == 0)])) for d in ("iOS", "Android")}
assert all(a - c == C['pi'] for a, c in udiff.values())                           # π is the same on both devices here
ios_x = [i for i in range(N) if DEV[i] == "iOS"]
WHATIF = ", ".join(f"{NAMES[i]} {int(YX[i])}" for i in ios_x if YX[i] != Y[i])   # the iOS rows changed in the coin-flip what-if
CAST = [NAMES.index(n) for n in ("Ava", "Eli", "Kai")]
wdev = lambda i: f2(C['w'].get(DEV[i], 0))                                        # web: p = 0, so weight 0
u0dev = lambda i: mean(U[grp[DEV[i]] & (T == 0)])
_d = [abs(float(e_long[i])) - abs(float(res[i])) for i in range(N)]   # residual size change when U is added
_sh, _gr = [NAMES[i] for i in range(N) if _d[i] < -1e-9], [NAMES[i] for i in range(N) if _d[i] > 1e-9]
SHRINK = ", ".join(_sh[:-1]) + " and " + _sh[-1]; GROW = " and ".join(_gr)
assert (_sh, _gr) == (["Eli", "Fay", "Hana", "Jo"], ["Ivo"])
assert mean(YX[[i for i in ios_x if TX[i]]]) - mean(YX[[i for i in ios_x if not TX[i]]]) == C['tau']['iOS']

TR = {
"naive-gap": dict(title="the raw gap", steps=[
  dict(cap="The four users who turned pushes on, with their sessions this week.", cols=["user", "device", "push", "sessions"],
       rows=rows(PUSH, dev, tt, yy), hl=[3], result="mean = {sum1} / 4 = {m1}"),
  dict(cap="The eight who didn't, including both web users, who can't get pushes.", cols=["user", "device", "push", "sessions"],
       rows=rows(NOPUSH, dev, tt, yy), hl=[3], result="mean = {sum0} / 8 = {m0}"),
  dict(cap="Subtract. Most of the push group is Android, the lightest device.", cols=["group", "users", "sessions", "mean"],
       rows=[["push", 4, int(Y[T == 1].sum()), f1(C['m1'])], ["no push", 8, int(Y[T == 0].sum()), f1(C['m0'])]],
       mark=[(0, 3), (1, 3)], src={3: [1, 2]}, result="gap = {m1} − {m0} = {naive}")]),
"selection-bias": dict(title="effect plus selection", steps=[
  dict(cap="For each push user, guess the sessions without pushes: the no-push mean on the same device.",
       cols=["user", "device", "sessions", "guess without push"], rows=rows(PUSH, dev, yy, lambda i: s(y0(i))), hl=[3], src={3: [1]},
       result="mean guess = {y0t}"),
  dict(cap="The gap splits into the effect on these four and a term that is only about who opted in.",
       cols=["piece", "arithmetic", "value"],
       rows=[["effect on push users", "{m1} − {y0t}", V['att']], ["selection bias", "{y0t} − {m0}", V['sel']], ["naive gap", "{att} + ({sel})", V['naive']]],
       mark=[(0, 2), (1, 2)], result="pushes helped; the people who chose them were lighter users")]),
"like-with-like": dict(title="one device at a time", steps=[
  dict(cap="iOS: Ava is the only push user. Compare her with the three iOS users without pushes.", cols=["user", "push", "sessions"],
       rows=rows(idx(lambda i: DEV[i] == "iOS"), tt, yy), mark=[(0, 2)], result="gap = {ios1} − {ios0} = {tau_ios}"),
  dict(cap="Android: Eli, Fay and Gus have pushes; Hana, Ivo and Jo don't.", cols=["user", "push", "sessions"],
       rows=rows(idx(lambda i: DEV[i] == "Android"), tt, yy), result="gap = {and1} − {and0} = {tau_and}"),
  dict(cap="Web: Kai and Lia can't receive pushes, so there is no one to compare them with.", cols=["user", "push", "sessions"],
       rows=rows(idx(lambda i: DEV[i] == "Web"), tt, yy), result="no push user: no gap (no overlap)")]),
"three-averages": dict(title="weighting the two gaps", steps=[
  dict(cap="Each user's device decides how much their lane counts. Kai's web lane has no push user, so p = 0 and its weight is 0.",
       cols=["user", "device", "push", "lane gap", "lane weight"],
       rows=rows(CAST, dev, tt, lambda i: s(C['tau'][DEV[i]]) if DEV[i] in C['tau'] else "none", wdev), hl=[4], src={4: [1]}),
  dict(cap="One row per device that has both push and no-push users.", cols=["device", "users n", "share pushed p", "gap"],
       rows=[[d, C['n'][d], s(C['p'][d], 2), s(C['tau'][d])] for d in ("iOS", "Android")]),
  dict(cap="Regression's weight is n × p × (1 − p): largest where pushed and unpushed are evenly split.",
       cols=["device", "users n", "share pushed p", "gap", "weight"],
       rows=[[d, C['n'][d], s(C['p'][d], 2), s(C['tau'][d]), f2(C['w'][d])] for d in ("iOS", "Android")], hl=[4], src={4: [1, 2]},
       result="({w_ios} × {tau_ios} + {w_and} × {tau_and}) / {wsum} = {byvar}"),
  dict(cap="Three defensible averages of the same two gaps.", cols=["rule", "iOS : Android", "average"],
       rows=[["equal", "1 : 1", V['simple']], ["by users", "4 : 6", V['bysize']], ["regression", f"{V['w_ios']} : {V['w_and']}", V['byvar']]],
       mark=[(2, 2)])]),
"regression": dict(title="the fitted values", steps=[
  dict(cap="The regression's columns: one dummy per device (web is the baseline) and the push flag.",
       cols=["user", "iOS", "Android", "push", "sessions"], rows=rows(range(N), lambda i: int(IOS[i]), lambda i: int(AND[i]), tt, yy), hl=[3]),
  dict(cap="Each fitted value is the device's level plus β = {b_dev} if the user has pushes.",
       cols=["user", "device", "device level", "push × β", "fitted"],
       rows=rows(range(N), dev, lambda i: f1(b[0] + b[1] * int(IOS[i]) + b[2] * int(AND[i])), lambda i: f1(b[3] * int(T[i])), lambda i: f1(fit(i))),
       hl=[4], src={4: [2, 3]}, result="α = {a_web}, δ iOS = {d_ios}, δ Android = {d_and}, β = {b_dev}")]),
"experiment": dict(title="if a coin had decided", steps=[
  dict(cap=f"What-if: a coin gives pushes to Ava and Ben. Sessions are made up here ({WHATIF}) so the iOS gap stays the same.",
       cols=["user", "push (coin)", "sessions"], rows=[[NAMES[i], int(TX[i]), int(YX[i])] for i in ios_x], hl=[1],
       result="iOS gap = {tau_ios}, as before"),
  dict(cap="With half pushed on every device, each weight n × ½ × ½ is a quarter of the device's size.",
       cols=["device", "users n", "share pushed p", "gap", "weight"],
       rows=[["iOS", 4, s(Fr(1, 2), 2), V['tau_ios'], V['wc_ios']], ["Android", 6, s(Fr(1, 2), 2), V['tau_and'], V['wc_and']]], hl=[4], src={4: [1, 2]},
       result="regression = {b_coin}, the by-users average, not {b_dev}")]),
"confounders": dict(title="heavy use before launch", steps=[
  dict(cap="U counts the heavy months before launch, fixed before anyone saw the opt-in prompt.",
       cols=["user", "device", "push", "U", "sessions"], rows=rows(range(N), dev, tt, uu, yy), hl=[3],
       result="mean U: push users {u1}, others {u0}"),
  dict(cap="Inside each device, push users still had more heavy months: U moves with push.",
       cols=["device", "U, push users", "U, others", "difference"],
       rows=[[d, f2(a), f2(c), f2(a - c)] for d, (a, c) in udiff.items()], hl=[3], src={3: [1, 2]},
       result="U moves with push and with sessions: a confounder")]),
"ovb": dict(title="the omitted-variable formula", steps=[
  dict(cap="π, row by row: each push user's U against the U of the no-push users on the same device.",
       cols=["user", "device", "U", "U, same-device no push", "difference"],
       rows=rows(PUSH, dev, uu, lambda i: f2(u0dev(i)), lambda i: f2(int(U[i]) - u0dev(i))), hl=[4], src={4: [2, 3]},
       result="per device, push users average {pi} more heavy month: π = {pi}"),
  dict(cap="Add U to the regression and the push coefficient falls.", cols=["model", "push β", "U γ"],
       rows=[["device + push", V['b_short'], "–"], ["device + push + U", V['b_long'], V['gamma']]], mark=[(1, 2)]),
  dict(cap="π: how much more U push users have on the same device. γ: sessions per heavy month.",
       cols=["piece", "arithmetic", "value"],
       rows=[["short − long", "{b_short} − {b_long}", V['ovb']], ["π × γ", "{pi} × {gamma}", V['ovb']]], mark=[(0, 2), (1, 2)],
       result="the two agree exactly: {ovb}")]),
"signs": dict(title="signing an unmeasured bias", steps=[
  dict(cap="Check the rule on the confounder we did measure.", cols=["confounder", "π", "γ", "bias π × γ", "short vs long"],
       rows=[["U, heavy use", V['pi'], V['gamma'], V['ovb'], "{b_short} > {b_long}"]], mark=[(0, 3)]),
  dict(cap="For ones we never logged, the signs alone give the direction.", cols=["confounder", "π", "γ", "bias", "effect vs {b_long}"],
       rows=[["home-screen app", "+", "+", "+", "below"], ["opts in to everything", "+", "−", "−", "above"]], hl=[3],
       result="the signs give the direction, not the size")]),
"bad-control": dict(title="pushes opened", steps=[
  dict(cap="Pushes opened exists only because of pushes: every user without pushes opened 0.",
       cols=["user", "push", "U", "opened", "sessions"], rows=rows(range(N), tt, uu, mm, yy), hl=[3]),
  dict(cap="Holding opens fixed compares push users with no-push users who opened as many. There are none.",
       cols=["model", "push β", "opened"], rows=[["device + push + U", V['b_long'], "–"], ["+ pushes opened", V['b_bad'], V['g_m']]],
       mark=[(1, 1)], result="push now 'costs' a session: {b_bad}")]),
"standard-errors": dict(title="what each control does to the SE", steps=[
  dict(cap=f"The noise is what's left over. Adding U shrinks the residuals of {SHRINK}; only {GROW}'s grows; the rest don't move.",
       cols=["user", "U", "residual, device", "residual, device + U"],
       rows=rows(range(N), uu, lambda i: f1(res[i]), lambda i: s(0.0 if abs(e_long[i]) < 1e-9 else e_long[i], 2)), hl=[3], src={3: [1, 2]},
       result="noise {sig_dev} → {sig_u}"),
  dict(cap="SE = noise / (√n × push variation left after the controls).",
       cols=["model", "noise", "push variation", "R²", "SE of β"],
       rows=[[k, f"{SE[k]['sig']:.3f}", f"{SE[k]['sdt']:.3f}", f"{SE[k]['r2']:.3f}", f2(SE[k]['se'])] for k in ("none", "device", "device+U")],
       hl=[4], src={4: [1, 2]}, result="device cuts the noise; U cuts the push variation, so the SE rises"),
  dict(cap="Copy the twelve users a hundred times: same β, far smaller SE.", cols=["data", "rows", "β", "SE"],
       rows=[["12 users", N, V['b_long'], V['se_u']], ["× 100", N * 100, V['b_long'], V['se100']]], mark=[(1, 3)],
       result="{se_u} / {se100} ≈ {se_ratio}")]),
"residuals": dict(title="the leftovers", steps=[
  dict(cap="Residual = sessions − fitted, from the model with device and push.", cols=["user", "device", "sessions", "fitted", "residual"],
       rows=rows(range(N), dev, yy, lambda i: f1(fit(i)), lambda i: f1(res[i])), hl=[4], src={4: [2, 3]},
       result="they average 0 on every device, by construction"),
  dict(cap="Now sort by U, which the model left out.", cols=["user", "U", "residual"],
       rows=rows(sorted(range(N), key=lambda i: (int(U[i]), i)), uu, lambda i: f1(res[i])), hl=[2]),
  dict(cap="Average by U: the leftovers rise with heavy use.", cols=["U", "users", "mean residual"],
       rows=[[u, C['n_u'][u], V[f"res{u}"]] for u in (0, 1, 2)], mark=[(2, 2)], result="γ > 0 shows up in what's left over")]),
"interactions": dict(title="one average, two effects", steps=[
  dict(cap="The iOS push effect rests on one person: Ava.", cols=["user", "device", "push", "U", "sessions"],
       rows=rows(PUSH, dev, tt, uu, yy), mark=[(0, 1)]),
  dict(cap="Let push have its own coefficient on iOS.", cols=["model", "Android", "iOS"],
       rows=[["one push β, with U", V['b_long'], V['b_long']], ["push × iOS, with U", V['ixu_and'], V['ixu_ios']], ["push × iOS, no U", V['ix_and'], V['tau_ios']]],
       hl=[1, 2], mark=[(1, 1), (1, 2)], result="{b_long} on average: a loss on Android, a gain on iOS")]),
}

# every number in the tables, for the number audit (they are computed above, not typed)
NUMBERS = sorted({str(c) for t in TR.values() for st in t["steps"] for r in st["rows"] for c in r[1:]})
