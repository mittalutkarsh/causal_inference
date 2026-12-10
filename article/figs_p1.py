import numpy as np, matplotlib.pyplot as plt
from engine import style as S
from engine import edge_style as E
from engine import Fig, main_ax, wrongbox, note, blank_ax
from engine.figs_common import roadmap
from engine.diagrams import Diagram, text, card, lanes, formula_card, highlight_box, inset, box
from data import V, C, DEV, T, Y, N, DEVICES, NAMES
from meta import SPOTLIGHT
from figs_common import user, DEV_COL

ROWS = {d: [i for i in range(N) if DEV[i] == d] for d in DEVICES}

def f_users():
    caps = ["Twelve users on three devices; Ava, Eli and Kai come back in every worked example", f"Four turned push notifications on: 1 on iOS, 3 on Android",
            "The number in each circle is sessions this week", "Web users can't receive pushes, so none of them is a push user"]
    def draw(fig, k):
        ax = blank_ax(fig, (0.04, 0.06, 0.92, 0.74), xr=(0, 16), yr=(0, 8))
        for r, d in enumerate(DEVICES):
            y = 6.6 - r * 2.5
            ax.text(1.9, y, d, fontsize=28, ha="right", va="center", color=DEV_COL[d], fontweight="bold")
            for j, i in enumerate(ROWS[d]):
                user(ax, 3.0 + j * 1.25, y, i, show_y=k >= 2, push_fill=k >= 1)
                sp = NAMES[i] in SPOTLIGHT   # the three users every worked example follows
                ax.text(3.0 + j * 1.25, y - 0.72, NAMES[i], fontsize=18, ha="center", va="center", color=S.BLUE if sp else S.MUTED, fontweight="bold" if sp else "normal")
            if k >= 3 and d == "Web":
                ax.text(3.0 + 2 * 1.25 + 0.5, y, "no push possible on the web", fontsize=22, va="center", color=S.PURPLE)
        if k >= 1:
            ax.add_patch(plt.Circle((11.4, 7.3), 0.3, fc=S.TINT["amber"], ec=S.AMBER, lw=3)); ax.text(11.9, 7.3, "push on", fontsize=20, va="center")
            ax.add_patch(plt.Circle((11.4, 6.5), 0.3, fc="white", ec=S.GRAY, lw=2)); ax.text(11.9, 6.5, "push off", fontsize=20, va="center")
    return Fig("fig-p1-01-users", "Twelve users, one push launch", caps, draw,
               alt="Twelve named circles in three rows: iOS Ava, Ben, Cara, Dev; Android Eli, Fay, Gus, Hana, Ivo, Jo; web Kai, Lia. Ava on iOS and Eli, Fay and Gus on Android have pushes on. "
                   "Sessions this week: iOS 17 (push), 12, 13, 14; Android 2, 3, 4 (push), 1, 2, 3; web 9, 10.",
               caption="The whole dataset of the series. Amber circles are push users; the number is sessions this week.")

def f_naive():
    caps = ["Line up the users by push, sessions up the side", f"Push users average {V['m1']}; the rest average {V['m0']}",
            f"Tempting: pushes cost {V['naive'].lstrip('−')} sessions a week", "Colour by device: the push group is mostly Android, the lightest users"]
    pos = {0: [], 1: []}
    for i in range(N): pos[int(T[i])].append(i)
    def draw(fig, k):
        ax = main_ax(fig, (0.09, 0.09, 0.55, 0.72)); ax.set_xlim(-0.6, 1.6); ax.set_ylim(0, 19)
        ax.set_xticks([0, 1]); ax.set_xticklabels(["push on", "push off"], fontsize=22); ax.set_ylabel("sessions this week", fontsize=20)
        ax.tick_params(labelsize=18); ax.grid(axis="y", color=S.GRID)
        for t, x0 in ((1, 0), (0, 1)):
            ids = pos[t]
            for j, i in enumerate(sorted(ids, key=lambda i: Y[i])):
                col = DEV_COL[DEV[i]] if k >= 3 else (S.AMBER if t else S.GRAY)
                ax.scatter([x0 + (j % 4 - 1.5) * 0.12], [Y[i]], s=260, color=col, zorder=4, edgecolor="white", linewidth=1.5)
            if k >= 1:
                m = float(C['m1'] if t else C['m0'])
                ax.plot([x0 - 0.35, x0 + 0.35], [m, m], color=S.INK, lw=4); ax.text(x0 + 0.4, m, f"mean {m:.1f}", fontsize=22, va="center")
        if k == 2: wrongbox(fig, 0.66, 0.55, f"gap {V['m1']} − {V['m0']} = {V['naive']}", "\"pushes make people use the app less\"", w=0.32)
        if k >= 3:
            for j, d in enumerate(DEVICES):
                note(fig, 0.7, 0.62 - j * 0.07, f"● {d}", color=DEV_COL[d], fs=24)
            note(fig, 0.68, 0.3, "push on: 3 of 4 are Android\npush off: iOS and Web users", fs=21, tint="blue")
    return Fig("fig-p1-02-naive", "The naive gap", caps, draw,
               alt=f"Dot plot of sessions for push users (17, 2, 3, 4, mean {V['m1']}) and the others (12, 13, 14, 1, 2, 3, 9, 10, mean {V['m0']}). "
                   f"The gap is {V['naive']}. Coloured by device, three of the four push users are on Android.",
               caption=f"The gap of {V['naive']} compares mostly Android users with everyone else.")

def f_selection():
    bars = [("naive gap", float(C['naive']), S.RED), ("effect on\npush users", float(C['att']), S.GREEN), ("selection\nbias", float(C['selbias']), S.PURPLE)]
    caps = [f"The naive gap: {V['naive']}", f"Effect on push users: {V['m1']} − {V['y0t']} = {V['att']}",
            f"Selection bias: {V['y0t']} − {V['m0']} = {V['sel']}", f"{V['att']} + ({V['sel']}) = {V['naive']}: the gap was mostly who opted in"]
    def draw(fig, k):
        ax = main_ax(fig, (0.1, 0.1, 0.55, 0.7)); ax.set_xlim(-0.6, 2.6); ax.set_ylim(-4, 2.6)
        ax.axhline(0, color=S.MUTED, lw=2); ax.set_xticks(range(3)); ax.set_xticklabels([b[0] for b in bars], fontsize=20)
        ax.set_ylabel("sessions a week", fontsize=20); ax.tick_params(labelsize=18); ax.grid(axis="y", color=S.GRID)
        shown = [0] if k == 0 else [0, 1] if k == 1 else [0, 1, 2]
        for j in shown:
            name, v, col = bars[j]; ax.bar(j, v, width=0.6, color=col, alpha=0.85, zorder=3)
            ax.text(j, v + (0.18 if v > 0 else -0.18), f"{v:+g}".replace("-", "−"), ha="center", va="bottom" if v > 0 else "top", fontsize=24, fontweight="bold", color=col)
        if k >= 1:
            note(fig, 0.69, 0.66, f"push users without pushes\n(same-device no-push mean):\n(13 + 2 + 2 + 2) / 4 = {V['y0t']}", fs=20, tint="green")
        if k >= 3:
            note(fig, 0.69, 0.36, f"{V['att']} + ({V['sel']}) = {V['naive']}", fs=26, tint="amber")
    return Fig("fig-p1-03-selection", "The gap has two parts", caps, draw,
               alt=f"Bar chart: the naive gap {V['naive']} equals the effect on push users {V['att']} plus selection bias {V['sel']}.",
               caption=f"Pushes helped the people who got them ({V['att']}); those people were lighter users to begin with ({V['sel']}).")

def f_strata():
    caps = ["One lane per device: push users on top, the rest below", f"iOS: {V['ios1']} vs {V['ios0']}, a gap of {V['tau_ios']}",
            f"Android: {V['and1']} vs {V['and0']}, a gap of {V['tau_and']}", "Web: no push users, so no comparison (no overlap)"]
    X0, W, Y0, H = 120, 1160, 190, 450
    def draw(ax, k):
        rects = lanes(ax, 3, X0, Y0, W, H, gap=60, headers=list(DEVICES), bar=0, tint=["ice", "mint", "lilac"])
        for c, ((x, y, w, h), d) in enumerate(zip(rects, DEVICES)):
            ids = ROWS[d]; on = [i for i in ids if T[i]]; off = [i for i in ids if not T[i]]
            text(ax, x + w / 2, y + 40, "push on", size="small", color=E.MUTED)
            text(ax, x + w / 2, y + 85, ", ".join(str(Y[i]) for i in on) if on else "none", size="label", bold=bool(on), color=E.INK if on else E.MUTED)
            text(ax, x + w / 2, y + 160, "push off", size="small", color=E.MUTED)
            text(ax, x + w / 2, y + 205, ", ".join(str(Y[i]) for i in off), size="label")
            done = (d == "iOS" and k >= 1) or (d == "Android" and k >= 2) or (d == "Web" and k >= 3)
            if done and d != "Web":
                m1, m0 = C['mean_dev'][d]
                text(ax, x + w / 2, y + 290, f"means {float(m1):g} vs {float(m0):g}", size="small")
                box(ax, x + 40, y + 340, w - 80, 80, f"gap {float(C['tau'][d]):+g}", fill="green", size="label", bold=True)
            if done and d == "Web":
                text(ax, x + w / 2, y + 290, "nothing to subtract", size="small")
                box(ax, x + 40, y + 340, w - 80, 80, "no comparison", fill="#dddddd", size="label", bold=True)
    return Diagram("fig-p1-04-strata", "Compare like with like", caps, draw,
                   alt=(f"Three lanes, one per device. iOS: push user 17 against no-push 12, 13, 14 (mean 13), gap {V['tau_ios']}. "
                        f"Android: push users 2, 3, 4 (mean 3) against 1, 2, 3 (mean 2), gap {V['tau_and']}. Web: no push users, so no comparison."),
                   caption="Inside each device the gap is positive. The web lane has nothing to compare.",
                   verdict=f"+{V['tau_ios']} on iOS, +{V['tau_and']} on Android; the web users tell us nothing about pushes",
                   verdict_lead="Within a device, push users and others start from the same level")

def f_weights():
    rules = [("Simple average", r"$\dfrac{4+1}{2}$", V['simple'], "each device counts once"),
             ("By users", r"$\dfrac{4\cdot4+6\cdot1}{10}$", V['bysize'], "each user counts once"),
             ("Regression", r"$\dfrac{0.75\cdot4+1.5\cdot1}{2.25}$", V['byvar'], "weight $n\\,p\\,(1-p)$")]
    caps = [f"Device gaps {V['tau_ios']} (iOS, 4 users) and {V['tau_and']} (Android, 6 users): average them three ways",
            "Simple average and user-weighted average", f"Regression weights n·p·(1 − p): iOS {V['w_ios']}, Android {V['w_and']}",
            "p(1 − p) peaks at p = ½: balance, not size or share treated, earns weight"]
    def draw(ax, k):
        cw, gap = 400, 50
        for j, (name, math, res, why) in enumerate(rules):
            x = 50 + j * (cw + gap); show = (j < 2 and k >= 1) or (j == 2 and k >= 2)
            card(ax, x, 140, cw, 330)
            text(ax, x + cw / 2, 180, name, size="heading", bold=True)
            if show:
                ax.text(x + cw / 2, 285, math, fontsize=38 * 0.72, ha="center", va="center", zorder=6)
                text(ax, x + cw / 2, 380, f"= **{res}**", size="heading")
                text(ax, x + cw / 2, 438, why.replace("$n\\,p\\,(1-p)$", "n·p·(1 − p)"), size="small", color=E.MUTED)
            if j == 2 and k >= 2: highlight_box(ax, x - 8, 132, cw + 16, 346)
        if k >= 3:
            a = inset(ax, 260, 505, 520, 165, (0, 1), (0, 0.3), xlabel="share pushed p", ylabel="p(1 − p)")
            p = np.linspace(0, 1, 201); a.plot(p, p * (1 - p), color=E.LINE["flow"], lw=3)
            a.set_xticks([0, 0.25, 0.5, 0.75, 1]); a.set_xticklabels(["0", "¼", "½", "¾", "1"]); a.set_yticks([0, 0.25])
            for pp, d, col in ((0.25, "iOS", E.FILL["sky"]), (0.5, "Android", E.FILL["green"])):
                a.scatter([pp], [pp * (1 - pp)], s=160, color=col, edgecolor=E.INK, zorder=4)
            text(ax, 1050, 560, "iOS: 4 × ¼ × ¾ = 0.75", size="small", ha="center")
            text(ax, 1050, 610, "Android: 6 × ½ × ½ = 1.5", size="small", ha="center")
            text(ax, 1050, 670, "a 95% opt-in group would\nweigh less than either", size="small", ha="center", color=E.MUTED)
    return Diagram("fig-p1-05-weights", "Three ways to average two gaps", caps, draw,
                   alt=(f"Three cards average the device gaps {V['tau_ios']} and {V['tau_and']}: simple average {V['simple']}, user-weighted {V['bysize']}, "
                        f"and the regression weighting n times p times one minus p, giving {V['byvar']}. A curve of p(1 − p) peaks at p = one half; "
                        "iOS sits at one quarter and Android at one half."),
                   caption="Regression weights each device by n·p·(1 − p), the variance of push inside it.",
                   verdict=f"Regression gives {V['byvar']}: Android, at p = ½, counts double",
                   verdict_lead="Same two gaps, three defensible answers")

def f_regression():
    caps = ["Sessions by device, push users in amber", "Device dummies: each device gets its own level",
            f"Push adds one shared shift: β = {V['b_dev']} on every device", f"The real gaps were {V['tau_ios']} and {V['tau_and']}; β is their weighted average"]
    xs = {"iOS": 0, "Android": 1, "Web": 2}
    b = [float(v) for v in C['b_dev']]; lvl = {"iOS": b[0] + b[1], "Android": b[0] + b[2], "Web": b[0]}
    def draw(fig, k):
        ax = main_ax(fig, (0.09, 0.09, 0.6, 0.72)); ax.set_xlim(-0.6, 2.6); ax.set_ylim(0, 19)
        ax.set_xticks(range(3)); ax.set_xticklabels(list(DEVICES), fontsize=22); ax.set_ylabel("sessions this week", fontsize=20)
        ax.tick_params(labelsize=18); ax.grid(axis="y", color=S.GRID)
        for d in DEVICES:
            ids = ROWS[d]
            for j, i in enumerate(ids):
                ax.scatter([xs[d] + (j - (len(ids) - 1) / 2) * 0.09], [Y[i]], s=200, color=S.AMBER if T[i] else S.GRAY, zorder=4, edgecolor="white")
            if k >= 1:
                ax.plot([xs[d] - 0.35, xs[d] + 0.35], [lvl[d]] * 2, color=DEV_COL[d], lw=4)
                if k == 1: ax.text(xs[d] + 0.38, lvl[d], f"{lvl[d]:g}", fontsize=20, va="center", color=DEV_COL[d])
            if k >= 2 and d != "Web":
                ax.plot([xs[d] - 0.35, xs[d] + 0.35], [lvl[d] + b[3]] * 2, color=S.AMBER, lw=4, ls="--")
                ax.annotate("", xy=(xs[d] + 0.3, lvl[d] + b[3]), xytext=(xs[d] + 0.3, lvl[d]), arrowprops=dict(arrowstyle="-|>", color=S.AMBER, lw=3))
                ax.text(xs[d] + 0.38, lvl[d] + b[3] / 2, f"+{b[3]:g}", fontsize=22, va="center", color=S.AMBER, fontweight="bold")
        if k >= 1:
            note(fig, 0.72, 0.68, f"α (web) = {V['a_web']}\nδ iOS = {V['d_ios']}\nδ Android = {V['d_and']}" + (f"\nβ push = {V['b_dev']}" if k >= 2 else ""), fs=22, tint="blue")
        if k >= 3:
            note(fig, 0.72, 0.36, f"true gaps: iOS {V['tau_ios']}, Android {V['tau_and']}\n(0.75·4 + 1.5·1) / 2.25 = {V['byvar']}", fs=20, tint="amber")
    return Fig("fig-p1-06-regression", "Regression with device dummies", caps, draw,
               alt=(f"Sessions by device with fitted levels: web {V['a_web']}, iOS {V['a_web']} + {V['d_ios']}, Android {V['a_web']} {V['d_and']}. "
                    f"Push adds one shared shift of {V['b_dev']} on iOS and Android, the weighted average of the device gaps {V['tau_ios']} and {V['tau_and']}."),
               caption=f"One shared shift, β = {V['b_dev']}, is the n·p·(1 − p) average of the two device gaps.")

FIGS = [roadmap(0), f_users(), f_naive(), f_selection(), f_strata(), f_weights(), f_regression()]
