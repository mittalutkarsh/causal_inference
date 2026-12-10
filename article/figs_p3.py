import numpy as np
from engine import style as S
from engine import edge_style as E
from engine import Fig, main_ax, note
from engine.figs_common import roadmap
from engine.diagrams import Diagram, text, card, comparison, highlight_box, formula_card, inset
from data import V, C, U, T, DEV, DEVICES, N
from figs_common import dag

COLS = {"U": "yellow", "push": "orange", "sessions": "green", "opens": "pink"}

def f_bad_control():
    caps = ["Two models of the same users", f"Device, push and U: β = {V['b_long']}",
            "Add pushes opened: it sits on the path push → opens → sessions", f"Holding opens fixed blocks that path: β = {V['b_bad']}"]
    def draw(ax, k):
        L, R = comparison(ax, ["Controls fixed before push", "+ pushes opened"])
        for j, (x, y, w, h) in enumerate((L, R)):
            if j == 1 and k < 2: continue
            cx, cy = x + w / 2, y + 150
            edges = [("U", "push"), ("U", "sessions"), ("push", "sessions")]
            extra = None
            if j == 1:
                edges += [("push", "opens"), ("opens", "sessions")]; extra = {"opens": (cx, cy + 75 + 100)}
            pos = dag(ax, cx, cy, edges, w=380, h=150, extra=extra, colors=COLS, crossed=[("push", "opens"), ("opens", "sessions")] if j == 1 and k >= 3 else ())
            if j == 1 and k >= 3:
                ox, oy = pos["opens"]; highlight_box(ax, ox - 62, oy - 58, 124, 140, label=None)
                text(ax, ox - 150, oy + 30, "held fixed", size="small", color=E.LINE["highlight"], bold=True)
            show = (j == 0 and k >= 1) or (j == 1 and k >= 3)
            if show:
                card(ax, x + 30, y + 420, w - 60, 110)
                text(ax, x + w / 2, y + 475, f"β push = **{V['b_long'] if j == 0 else V['b_bad']}**", size="heading",
                     color=E.INK if j == 0 else E.LINE["highlight"])
    return Diagram("fig-p3-01-bad-control", "A control that eats the effect", caps, draw,
                   alt=(f"Two causal graphs. Left: U points at push and sessions, push points at sessions; controlling for U gives beta {V['b_long']}. "
                        f"Right: push also points at pushes opened, which points at sessions; holding opens fixed blocks that path and beta becomes {V['b_bad']}."),
                   caption="Pushes opened is caused by push. Controlling for it removes part of the effect being measured.",
                   verdict=f"{V['b_long']} becomes {V['b_bad']}: never control for a variable that push itself changes",
                   verdict_lead="Every no-push user opened zero pushes, so there is no like-with-like comparison left")

def f_se():
    SE = C['SE']; models = [("push only", SE["none"]), ("+ device", SE["device"]), ("+ device + U", SE["device+U"])]
    caps = ["The standard error has three ingredients", f"Push only: SE {V['se_none']}, R² {V['r2_none']}",
            f"+ device: σ̂ₑ falls, SE {V['se_dev']}, R² {V['r2_dev']}", f"+ U: R² rises to {V['r2_u']}, but sd(T̃) falls from {V['sdt_dev']} to {V['sdt_u']}: SE {V['se_u']}"]
    def draw(ax, k):
        formula_card(ax, 50, 140, 1300, 170, r"$\mathrm{SE}(\hat\beta)=\dfrac{\hat\sigma_e}{\sqrt{n}\;\mathrm{sd}(\tilde{T})}$",
                     sentence="noise left over, over **√n** × the push variation the controls **don't** explain", math_size=40)
        if k >= 1:
            a = inset(ax, 140, 360, 640, 330, (-0.6, 2.6), (0, 4.2), ylabel="SE of β push")
            a.set_xticks(range(3)); a.set_xticklabels([m[0] for m in models])
            for j, (name, m) in enumerate(models):
                if k >= j + 1:
                    a.bar(j, m["se"], width=0.55, color=E.FILL["sky"] if j < 2 else E.FILL["orange"], edgecolor=E.darker(E.FILL["sky"]), zorder=3)
                    a.text(j, m["se"] + 0.12, f"{m['se']:.2f}", ha="center", fontsize=E.SIZE["label"] * 0.72, fontweight="bold", fontfamily=E.SANS)
            rows = [("", "σₑ", "sd(T̃)", "R²")] + [(n, ("—" if j == 0 else f"{m['sig']:.3f}"), ("—" if j == 0 else f"{m['sdt']:.3f}"), f"{m['r2']:.3f}")
                                                   for j, (n, m) in enumerate(models) if k >= j + 1]
            for r, row in enumerate(rows):
                for c, cell in enumerate(row):
                    text(ax, 870 + [0, 190, 320, 440][c], 400 + r * 70, cell, size="small" if r == 0 or c == 0 else "label", ha="left",
                         color=E.MUTED if r == 0 else (E.LINE["highlight"] if (r == 3 and c == 2) else E.INK), bold=(r == 3 and c == 2))
    return Diagram("fig-p3-02-se", "Controls and the standard error", caps, draw,
                   alt=(f"Formula card: SE equals sigma e over root n times sd of T tilde. Bars of the push coefficient's standard error: {V['se_none']} with push only, "
                        f"{V['se_dev']} with device, {V['se_u']} with device and U. R squared rises {V['r2_none']}, {V['r2_dev']}, {V['r2_u']}, "
                        f"while sd of T tilde falls from {V['sdt_dev']} to {V['sdt_u']} when U is added."),
                   caption="Device cuts the noise; U also explains away push variation, so precision falls while R² rises.",
                   verdict=f"Higher R² is not a tighter estimate: adding U moves SE from {V['se_dev']} to {V['se_u']}",
                   verdict_lead="We keep U anyway: it removes bias, and bias doesn't shrink with more data")

def f_residuals():
    e = [float(v) for v in C['res_list']]
    caps = ["Residuals of sessions ~ device + push", "Against device: mean exactly 0 in every group (least squares forces it)",
            "Against U, a variable the model left out", f"Mean residual {V['res0']}, {V['res1']}, {V['res2']} at U = 0, 1, 2: it rises"]
    xs = {d: i for i, d in enumerate(DEVICES)}
    def draw(fig, k):
        a = main_ax(fig, (0.08, 0.12, 0.38, 0.66)); a.set_xlim(-0.6, 2.6); a.set_ylim(-2.2, 2.2); a.axhline(0, color=S.MUTED, lw=2)
        a.set_xticks(range(3)); a.set_xticklabels(list(DEVICES), fontsize=20); a.set_ylabel("residual (sessions)", fontsize=20); a.tick_params(labelsize=17)
        a.grid(axis="y", color=S.GRID); a.set_title("vs device (in the model)", fontsize=22)
        for i in range(N):
            a.scatter([xs[DEV[i]] + (i % 4 - 1.5) * 0.08], [e[i]], s=160, color=S.AMBER if T[i] else S.GRAY, zorder=4, edgecolor="white")
        if k >= 1:
            for d in DEVICES: a.plot([xs[d] - 0.35, xs[d] + 0.35], [0, 0], color=S.BLUE, lw=5)
        if k >= 2:
            b = main_ax(fig, (0.56, 0.12, 0.38, 0.66)); b.set_xlim(-0.5, 2.5); b.set_ylim(-2.2, 2.2); b.axhline(0, color=S.MUTED, lw=2)
            b.set_xticks([0, 1, 2]); b.set_xticklabels(["U = 0", "U = 1", "U = 2"], fontsize=20); b.tick_params(labelsize=17); b.grid(axis="y", color=S.GRID)
            b.set_title("vs U (left out)", fontsize=22)
            cnt = {0: 0, 1: 0, 2: 0}
            for i in range(N):
                u = int(U[i]); b.scatter([u + (cnt[u] - 3) * 0.06], [e[i]], s=160, color=S.AMBER if T[i] else S.GRAY, zorder=4, edgecolor="white"); cnt[u] += 1
            if k >= 3:
                m = [C['res_u'][u] for u in (0, 1, 2)]
                b.plot([0, 1, 2], m, color=S.RED, lw=4, marker="s", ms=14, zorder=5)
                for u in (0, 1, 2): b.text(u + 0.12, m[u] + 0.28, [V['res0'], V['res1'], V['res2']][u], fontsize=22, color=S.RED, fontweight="bold")
        if k >= 3: note(fig, 0.5, 0.04, "Residuals can only point at variables you have; an unlogged confounder leaves no trace here.", fs=20, ha="center", tint="amber")
    return Fig("fig-p3-03-residuals", "What residuals can and can't show", caps, draw,
               alt=(f"Residuals of the regression of sessions on device and push. Against device they average exactly 0 in every group. "
                    f"Against pre-launch heavy use U they average {V['res0']}, {V['res1']} and {V['res2']} at U = 0, 1 and 2."),
               caption="Residuals are orthogonal to every regressor in the model; plotted against a left-out variable, they can show a pattern.")

def f_interaction():
    caps = [f"One model, one push coefficient: {V['b_long']} for everyone", "Add push × iOS: each device gets its own effect",
            f"Android: β = {V['ixu_and']}", f"iOS: β + θ = {V['ixu_and']} + {V['ixu_int']} = {V['ixu_ios']}"]
    def draw(ax, k):
        L, R = comparison(ax, ["iOS (1 push user)", "Android (3 push users)"])
        for j, (x, y, w, h) in enumerate((L, R)):
            a = inset(ax, x + 110, y + 20, w - 150, h - 130, (-0.6, 0.9), (-1, 3), ylabel="push effect (sessions)")
            a.set_xticks([]); a.axhline(0, color=E.INK, lw=1.4)
            a.axhline(float(C['b_long']), color=E.LINE["flow"], lw=3, ls=(0, (5, 4)))
            a.text(0.27, float(C['b_long']) + 0.1, f"average {V['b_long']}", ha="left", fontsize=E.SIZE["small"] * 0.72, color=E.LINE["flow"], fontfamily=E.SANS)
            val = float(C['ixu_ios'] if j == 0 else C['ixu_and']); on = (j == 1 and k >= 2) or (j == 0 and k >= 3)
            if on:
                col = E.FILL["green"] if val > 0 else E.FILL["salmon"]
                a.bar(0, val, width=0.4, color=col, edgecolor=E.darker(col), zorder=3)
                a.text(0, val + (0.12 if val > 0 else -0.18), f"{val:+g}".replace("-", "−"), ha="center", va="bottom" if val > 0 else "top",
                       fontsize=E.SIZE["heading"] * 0.72, fontweight="bold", fontfamily=E.SANS)
            if k >= 1:
                text(ax, x + w / 2, y + h - 60, "β + θ" if j == 0 else "β", size="label", bold=True)
    return Diagram("fig-p3-04-interaction", "One average, two effects", caps, draw,
                   alt=(f"Two bar panels with a dashed line at the single average {V['b_long']}. With a push by iOS interaction (and U in the model), "
                        f"the push effect is {V['ixu_ios']} on iOS and {V['ixu_and']} on Android."),
                   caption="The interaction gives each device its own push effect; the single average described neither.",
                   verdict=f"{V['ixu_ios']} on iOS, {V['ixu_and']} on Android; the average {V['b_long']} hides both",
                   verdict_lead="The iOS number rests on one push user, so neither is statistically distinguishable from zero")

FIGS = [roadmap(2), f_bad_control(), f_se(), f_residuals(), f_interaction()]
