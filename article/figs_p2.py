import matplotlib.pyplot as plt
from engine import style as S
from engine import edge_style as E
from engine import Fig, main_ax, wrongbox, note, blank_ax
from engine.figs_common import roadmap
from engine.diagrams import Diagram, text, card, box, comparison, highlight_box
from data import V, C
from figs_common import dag

def f_experiment():
    sides = [("Opt-in (our data)", {"iOS": ("1 of 4", C['w']['iOS']), "Android": ("3 of 6", C['w']['Android'])}, V['byvar']),
             ("Coin flip", {"iOS": ("2 of 4", C['w_coin']['iOS']), "Android": ("3 of 6", C['w_coin']['Android'])}, V['b_coin'])]
    caps = [f"Same device gaps on both sides: iOS {V['tau_ios']}, Android {V['tau_and']}", "Opt-in: iOS ¼ pushed, Android ½; weights n·p·(1 − p)",
            "Coin flip: ½ pushed everywhere, so weights are proportional to users", "The two weightings give different answers"]
    def draw(ax, k):
        L, R = comparison(ax, [s[0] for s in sides])
        for j, ((x, y, w, h), (_, rows, res)) in enumerate(zip((L, R), sides)):
            if k < 1 + j: continue
            text(ax, x + 20, y + 30, "device   pushed    weight", size="small", ha="left", color=E.MUTED)
            for r, (d, gap) in enumerate((("iOS", V['tau_ios']), ("Android", V['tau_and']))):
                share, wt = rows[d]; yy = y + 95 + r * 110
                text(ax, x + 20, yy, d, size="label", ha="left", bold=True)
                text(ax, x + 190, yy, share, size="label", ha="left")
                bw = 140 * float(wt); box(ax, x + 300, yy - 28, bw, 56, fill="sky" if d == "iOS" else "green")
                text(ax, x + 310 + bw, yy, f"{float(wt):g}", size="label", ha="left")
                text(ax, x + 20, yy + 42, f"gap {gap}", size="min", ha="left", color=E.MUTED)
            if k >= 3:
                card(ax, x + 20, y + 330, w - 40, 150)
                text(ax, x + w / 2, y + 405, f"β = **{res}**" + ("  (by n·p·(1 − p))" if j == 0 else "  (= by users)"), size="heading")
        if k >= 3: highlight_box(ax, R[0] + 12, R[1] + 322, R[2] - 24, 166)
    return Diagram("fig-p2-01-experiment", "What a coin flip changes", caps, draw,
                   alt=(f"Two panels with the same device gaps {V['tau_ios']} and {V['tau_and']}. Opt-in: iOS one of four pushed, weight {V['w_ios']}; Android three of six, "
                        f"weight {V['w_and']}; beta {V['byvar']}. Coin flip: two of four and three of six pushed, weights {V['wc_ios']} and {V['wc_and']}, beta {V['b_coin']}."),
                   caption="Randomising sets p = ½ on every device, so regression's weights become proportional to users.",
                   verdict=f"{V['byvar']} vs {V['b_coin']}: the weightings agree only when the opt-in shares do",
                   verdict_lead="A coin flip also removes selection bias, which no weighting can do")

def f_graphs():
    cases = [("U moves sessions only", [("push", "sessions"), ("U", "sessions")], "no bias: U is balanced\nacross push groups"),
             ("U moves push only", [("push", "sessions"), ("U", "push")], "no bias: U never\nreaches sessions"),
             ("U moves both", [("push", "sessions"), ("U", "push"), ("U", "sessions")], "bias: back door\npush ← U → sessions")]
    caps = ["A confounder candidate U: heavy use before launch", cases[0][0], cases[1][0], cases[2][0] + ": the only case that biases β"]
    def draw(ax, k):
        cw, gap = 400, 50
        for j, (title, edges, verdict) in enumerate(cases):
            x = 50 + j * (cw + gap)
            card(ax, x, 140, cw, 600)
            text(ax, x + cw / 2, 180, title, size="label", bold=True)
            dag(ax, x + cw / 2, 380, edges if k >= j + 1 else [("push", "sessions")], w=250, h=200,
                crossed=[("U", "push")] if j == 2 else (), colors={"U": "yellow", "push": "orange", "sessions": "green"})
            if k >= j + 1:
                text(ax, x + cw / 2, 640, verdict, size="small", color=E.LINE["highlight"] if j == 2 else E.INK, bold=j == 2)
            if j == 2 and k >= 3: highlight_box(ax, x - 8, 132, cw + 16, 616)
    return Diagram("fig-p2-02-graphs", "What makes a confounder", caps, draw,
                   alt=("Three causal graphs with nodes U, push and sessions. In the first, U points only at sessions: no bias. In the second, U points only at push: "
                        "no bias. In the third, U points at both push and sessions, opening a back-door path from push through U to sessions: bias."),
                   caption="A variable biases the push coefficient only if it moves both push and sessions.",
                   verdict="Only a U that moves both push and sessions biases β",
                   verdict_lead="Heavy users opt in more (1.25 vs 0.125 months) and plausibly use the app more")

def f_ovb():
    caps = [f"Short regression (device, push): β = {V['b_short']}", f"Long regression (+ U): β = {V['b_long']}",
            f"The gap: {V['b_short']} − {V['b_long']} = {V['ovb']}", f"π = {V['pi']}: push users had one more heavy month (same device)",
            f"γ = {V['gamma']}: sessions per heavy month in the long model", f"π × γ = {V['pi']} × {V['gamma']} = {V['ovb']}: the whole gap"]
    def draw(fig, k):
        ax = main_ax(fig, (0.09, 0.1, 0.42, 0.7)); ax.set_xlim(-0.6, 1.6); ax.set_ylim(0, 2.6)
        ax.set_xticks([0, 1]); ax.set_xticklabels(["short\n(device, push)", "long\n(+ U)"], fontsize=20)
        ax.set_ylabel("push coefficient β", fontsize=20); ax.tick_params(labelsize=18); ax.grid(axis="y", color=S.GRID)
        vals = [float(C['b_short']), float(C['b_long'])]
        for j in range(2 if k >= 1 else 1):
            ax.bar(j, vals[j], width=0.55, color=[S.BLUE, S.GREEN][j], alpha=0.85, zorder=3)
            ax.text(j, vals[j] + 0.06, f"{vals[j]:.1f}", ha="center", fontsize=26, fontweight="bold")
        if k >= 2:
            ax.plot([1.35, 1.35], vals[::-1], color=S.RED, lw=4); ax.plot([1.28, 1.42], [vals[1]] * 2, color=S.RED, lw=4); ax.plot([1.28, 1.42], [vals[0]] * 2, color=S.RED, lw=4)
            ax.plot([0.28, 1.35], [vals[0]] * 2, color=S.RED, lw=1.5, ls=":")
            ax.text(1.45, sum(vals) / 2, f"{V['ovb']}", fontsize=28, color=S.RED, fontweight="bold", va="center")
        rx = blank_ax(fig, (0.56, 0.1, 0.42, 0.7), xr=(0, 10), yr=(0, 10))
        if k >= 3:
            rx.add_patch(plt.Rectangle((0.2, 6.9), 9.6, 2.4, fc=S.TINT["amber"], ec="none"))
            rx.text(0.5, 8.5, "U ~ device + push", fontsize=21, color=S.MUTED); rx.text(0.5, 7.5, f"π = {V['pi']}", fontsize=30, fontweight="bold", color=S.AMBER)
        if k >= 4:
            rx.add_patch(plt.Rectangle((0.2, 3.9), 9.6, 2.4, fc=S.TINT["blue"], ec="none"))
            rx.text(0.5, 5.5, "Y ~ device + push + U", fontsize=21, color=S.MUTED); rx.text(0.5, 4.5, f"γ = {V['gamma']}", fontsize=30, fontweight="bold", color=S.BLUE)
        if k >= 5:
            rx.add_patch(plt.Rectangle((0.2, 0.9), 9.6, 2.4, fc=S.TINT["red"], ec="none"))
            rx.text(0.5, 2.5, "π × γ", fontsize=21, color=S.MUTED); rx.text(0.5, 1.5, f"{V['pi']} × {V['gamma']} = {V['ovb']}  ✓", fontsize=30, fontweight="bold", color=S.RED)
    return Fig("fig-p2-03-ovb", "The omitted-variable formula", caps, draw,
               alt=(f"Bars for the short regression, beta {V['b_short']}, and the long regression with U, beta {V['b_long']}; the gap is {V['ovb']}. "
                    f"Boxes show pi = {V['pi']} from regressing U on device and push, gamma = {V['gamma']} from the long model, and their product {V['ovb']}."),
               caption=f"β_short − β_long = π · γ holds exactly in the sample: {V['b_short']} − {V['b_long']} = {V['pi']} × {V['gamma']}.")

def f_signs():
    cells = {(0, 0): "+", (0, 1): "−", (1, 0): "−", (1, 1): "+"}
    caps = ["An unmeasured confounder: is the app on the home screen?", "Tempting: a positive bias on a positive estimate still leaves a positive effect",
            "Home screen: more likely to opt in (π > 0), more sessions (γ > 0)", "Bias = sign(π) × sign(γ) in every case",
            f"Positive bias: our {V['b_long']} is too high; negative: too low"]
    def draw(fig, k):
        ax = blank_ax(fig, (0.05, 0.08, 0.55, 0.72), xr=(0, 10), yr=(0, 10))
        ax.text(6.25, 9.5, "γ: moves sessions", fontsize=22, ha="center", color=S.MUTED)
        ax.text(0.15, 4.5, "π: moves push", fontsize=22, ha="center", va="center", rotation=90, color=S.MUTED)
        for c, lab in enumerate(("γ > 0", "γ < 0")): ax.text(3.9 + c * 4.6, 8.6, lab, fontsize=24, ha="center")
        for r, lab in enumerate(("π > 0", "π < 0")): ax.text(1.55, 6.2 - r * 4.0, lab, fontsize=24, va="center", ha="right")
        for (r, c), sg in cells.items():
            x0, y0 = 1.7 + c * 4.6, 4.3 - r * 4.0
            show = (k == 2 and (r, c) == (0, 0)) or k >= 3
            fc = (S.TINT["red"] if sg == "+" else S.TINT["blue"]) if show else S.TINT["gray"]
            ax.add_patch(plt.Rectangle((x0, y0), 4.4, 3.8, fc=fc, ec="white", lw=4))
            if show:
                ax.text(x0 + 2.2, y0 + 2.4, f"bias {sg}", fontsize=30, ha="center", fontweight="bold", color=S.RED if sg == "+" else S.BLUE)
                if k >= 4: ax.text(x0 + 2.2, y0 + 1.1, "effect < " + V['b_long'] if sg == "+" else "effect > " + V['b_long'], fontsize=22, ha="center")
            if (r, c) == (0, 0) and k >= 2: ax.text(x0 + 2.2, y0 + 3.3, "home screen", fontsize=19, ha="center", color=S.MUTED)
        if k == 1: wrongbox(fig, 0.62, 0.5, "\"0.5 > 0, so pushes help\"", "a bias of unknown size can exceed 0.5", w=0.35)
        if k >= 3: note(fig, 0.63, 0.45, "sign(bias) = sign(π) · sign(γ)\nthe size still needs a\nsensitivity analysis", fs=22, tint="amber")
    return Fig("fig-p2-04-signs", "Signing a bias you can't measure", caps, draw,
               alt=(f"A two by two table of the signs of pi and gamma. Same signs give a positive bias, so the estimate {V['b_long']} is too high; "
                    f"opposite signs give a negative bias, so it is too low. The home-screen confounder sits in the positive, positive cell."),
               caption="The signs of π and γ fix the direction of the bias, not its size.")

FIGS = [roadmap(1), f_experiment(), f_graphs(), f_ovb(), f_signs()]
