"""Three original explainer diagrams in the edge preset. Every number comes from demo_data.py."""
from engine import edge_style as E
from engine.diagrams import (Diagram, text, card, container, box, node, lanes, highlight_box, flow_arrow,
                             range_arrow, formula_card, comparison, inset)
import demo_data as D
from demo_data import f2, f3

POS, NEG = "green", "salmon"     # renewed / did not renew


def strip(ax, x, w, y, cut=None):
    """The 8 users as nodes: colour = label, number inside = gradient g, visits below; optional cut after row `cut`."""
    step = w / D.N
    for i in range(D.N):
        cx = x + step * (i + 0.5)
        node(ax, cx, y, r=27, color=POS if D.Y[i] else NEG, label=("+" if D.G[i] > 0 else "−") + ".5", size="min")
        text(ax, cx, y + 50, str(D.VISITS[i]), size="min")
    text(ax, x - 8, y + 50, "visits", size="min", ha="right", color=E.MUTED)
    if cut:
        cx = x + step * cut
        ax.plot([cx, cx], [y - 42, y + 72], color=E.LINE["highlight"], lw=3.5, ls=(0, (4, 3)), zorder=7)


# ---------------------------------------------------------------- (a)
def f_split_scores():
    caps = ["8 users, one feature; round one, so g = p − y = ±0.5 and h = 0.25 per row",
            "Same split, two scores: plain GBM divides by the row count, XGBoost by curvature + λ",
            "Score all 7 thresholds on visits (lower is better)",
            f"GBM picks visits > {D.THRESH[D.S_GBM]:g} (one row); XGBoost picks visits > {D.THRESH[D.S_XGB]:g} ({D.S_XGB} | {D.N - D.S_XGB})"]
    sides = [("Plain GBM: divide by rows", D.GBM, D.S_GBM, r"$-\left(\dfrac{G_L^2}{n_L}+\dfrac{G_R^2}{n_R}\right)$",
              "each leaf fits the **mean residual**"),
             (f"XGBoost: curvature + λ (λ = {D.LAM:g})", D.XGB, D.S_XGB, r"$-\left(\dfrac{G_L^2}{H_L+\lambda}+\dfrac{G_R^2}{H_R+\lambda}\right)$",
              "each leaf pays **λ** on top of its curvature")]

    def draw(ax, k):
        L, R = comparison(ax, [s[0] for s in sides])
        for (x, y, w, h), (_, sc, win, math, why) in zip((L, R), sides):
            strip(ax, x + 70, w - 80, y + 40, cut=win if k >= 3 else None)
            if k >= 1: formula_card(ax, x, y + 112, w, 168, math, sentence=why, math_size=34)
            if k >= 2:   # scores are negative (lower is better), so the bars hang down from 0
                top, ch = y + 350, 150                       # chart top (the 0 line) and height, canvas units
                a = inset(ax, x + 80, top, w - 100, ch, (0.4, 7.6), (-1.32, 0))
                a.bar(D.SPLITS, [sc[s] for s in D.SPLITS], width=0.62, color=E.FILL["sky"], edgecolor=E.darker(E.FILL["sky"]), zorder=3)
                a.xaxis.tick_top(); a.spines["bottom"].set_visible(False); a.spines["top"].set_visible(True)
                a.set_xticks(D.SPLITS); a.set_yticks([-1.0, -0.5, 0]); a.set_yticklabels([f2(v) for v in (-1.0, -0.5, 0)])
                for s in D.SPLITS: a.text(s, sc[s] - 0.06, f2(sc[s]), ha="center", va="top", fontsize=E.SIZE["min"] * 0.72, fontfamily=E.SANS)
                text(ax, x + w - 10, y + 300, "score per cut after row (lower is better)", size="min", ha="right", color=E.MUTED)
                if k >= 3:
                    a.bar([win], [sc[win]], width=0.62, color=E.FILL["orange"], edgecolor=E.darker(E.FILL["orange"]), zorder=4)
                    bx = x + 80 + (w - 100) * (win - 0.4) / 7.2; end = top + ch * (-sc[win]) / 1.32
                    highlight_box(ax, bx - 34, top - 34, 68, end - top + 72, label="lowest score")

    return Diagram("dg-split-scores", "Gradient boosting vs XGBoost: how a split is scored", caps, draw,
                   alt=(f"Two panels score the same 8 users. Plain GBM divides squared gradient sums by row counts and picks the cut "
                        f"after row {D.S_GBM}, isolating one user (score {f2(D.GBM[D.S_GBM])}). XGBoost divides by curvature plus "
                        f"lambda 1 and picks the cut after row {D.S_XGB} (score {f2(D.XGB[D.S_XGB])})."),
                   caption="Same rows, same gradients; λ is what changes the choice. With λ = 0 the two rules agree.",
                   verdict=f"XGBoost keeps the {D.S_XGB} | {D.N - D.S_XGB} split; plain GBM isolates a single user",
                   verdict_lead="λ is added to every leaf's curvature, so a 1-row leaf can't win on its own")


# ---------------------------------------------------------------- (b)
def f_parallel():
    """Horizontal lanes, one per feature: users sorted left to right, a red cut at each thread's best split, gains to the right."""
    names = list(D.FEATS)
    caps = ["Each feature column is sorted once, before any tree is built",
            "One thread per column scans every cut and keeps its best gain",
            "The main thread collects the 4 best gains",
            f"argmax: {D.WINNER} > {D.LANES[D.WINNER][1]:g} wins with gain {f2(D.LANES[D.WINNER][0])}"]
    LX, LW_, LY, LH, GAP = 255, 600, 205, 470, 34

    def draw(ax, k):
        container(ax, 40, 140, 1060, 600, dashed=True)
        text(ax, 570, 168, "one tree node: every feature is searched at the same time", size="small")
        marks = [(D.LANES[n][2] / D.N) if k >= 1 else None for n in names]
        rects = lanes(ax, 4, LX, LY, LW_, LH, gap=GAP, horizontal=True, bar=0, mark=marks,
                      headers=[n.split(" (")[0] for n in names])
        text(ax, 990, LY - 18, "best gain", size="small", bold=True)
        for i, ((x, y, w, h), n) in enumerate(zip(rects, names)):
            v = sorted(zip(D.FEATS[n], D.Y), key=lambda t: t[0]); step = (w - 36) / D.N
            for j, (val, yy) in enumerate(v):
                cx = x + 18 + step * (j + 0.5)
                text(ax, cx, y + h * 0.30, f"{val:g}", size="min", z=5)
                node(ax, cx, y + h * 0.70, r=14, color=POS if yy else NEG)
            text(ax, x - 18, y + h / 2 + 34, f"thread {i + 1}", size="min", color=E.MUTED, ha="right")
            if k >= 1:
                win = k >= 3 and n == D.WINNER
                text(ax, 990, y + h / 2, f2(D.LANES[n][0]), size="label", bold=True, color=E.LINE["highlight"] if win else E.LINE["data"])
            if k >= 2:   # dotted feeds into one bus; a single arrowhead into the main thread
                ax.plot([1045, 1125], [y + h / 2] * 2, color=E.LINE["data"], lw=E.LW["data"], ls=(0, (1.2, 1.2)), zorder=5)
        if k >= 2:
            ys = [r[1] + r[3] / 2 for r in rects]
            ax.plot([1125, 1125], [ys[0], ys[-1]], color=E.LINE["data"], lw=E.LW["data"], ls=(0, (1.2, 1.2)), zorder=5)
            flow_arrow(ax, [(1125, 430), (1150, 430)], kind="data")
            card(ax, 1150, 330, 210, 200)
            text(ax, 1255, 365, "main thread", size="small", bold=True)
            box(ax, 1175, 400, 160, 50, "argmax", fill="lime", size="small", bold=True)
            if k >= 3: text(ax, 1255, 490, D.WINNER.split(" (")[0].replace(" ", "\n"), size="min", bold=True, color=E.LINE["highlight"])
        if k >= 3:
            x, y, w, h = rects[names.index(D.WINNER)]
            highlight_box(ax, x - 215, y - 8, w + 215 + 175, h + 16)

    return Diagram("dg-parallel-splits", "Searching splits in parallel", caps, draw,
                   alt=(f"Four horizontal lanes, one per feature, each listing the 8 users sorted left to right with a red cut at that "
                        f"thread's best split and its gain on the right. Dotted red arrows carry the four gains to a main-thread argmax, "
                        f"which picks {D.WINNER} with gain {f2(D.LANES[D.WINNER][0])}."),
                   caption="Boosting stays sequential; the search inside one tree node is what runs in parallel.",
                   verdict=f"{D.WINNER} wins (gain {f2(D.LANES[D.WINNER][0])}): 4 threads, one pass each, one argmax",
                   verdict_lead="Columns are sorted once; each thread only scans its own column")


# ---------------------------------------------------------------- (c)
def f_learning_rate():
    caps = [f"Same model, same start (loss {f3(D.TR_BAD[0])}), 12 gradient steps each",
            f"η = {D.LR_BAD:g}: the loss goes up on {D.UPS_BAD} of 12 steps",
            f"η = {D.LR_OK:g}: the loss falls on every step, to {f3(D.TR_OK[-1])}",
            f"The limit: η must stay below 2 / λmax = {f3(D.LR_MAX)}"]
    steps = list(range(len(D.TR_BAD)))

    def draw(ax, k):
        L, R = comparison(ax, [f"η = {D.LR_BAD:g}: bounces", f"η = {D.LR_OK:g}: settles"], h=430)
        for (x, y, w, h), tr, col, show in ((L, D.TR_BAD, E.FILL["salmon"], k >= 1), (R, D.TR_OK, E.FILL["green"], k >= 2)):
            a = inset(ax, x + 90, y + 10, w - 110, h - 90, (-0.5, 12.5), (1.15, 1.8), xlabel="step", ylabel="loss")
            a.set_xticks([0, 4, 8, 12]); a.set_yticks([1.2, 1.4, 1.6, 1.8])
            if show:
                a.plot(steps, tr, color=E.darker(col, 0.8), lw=3, zorder=3)
                a.scatter(steps, tr, s=110, color=col, edgecolor=E.darker(col, 0.55), linewidth=1.4, zorder=4)
        if k >= 1:
            i = max(range(12), key=lambda j: D.TR_BAD[j + 1] - D.TR_BAD[j])
            text(ax, L[0] + L[2] - 20, L[1] + 4, f"worst jump: +{f3(D.TR_BAD[i + 1] - D.TR_BAD[i])} at step {i + 1}",
                 size="min", color=E.LINE["data"], ha="right")
        if k >= 3:
            formula_card(ax, 50, 580, 1300, 160, r"$\eta \;<\; \dfrac{2}{\lambda_{max}} \;=\; \dfrac{2}{%s} \;=\; %s$" % (f2(D.EIG_MAX), f3(D.LR_MAX)),
                         sentence="a step is safe only below **2 / the largest curvature** of the loss", math_size=38)

    return Diagram("dg-learning-rate", f"Learning rate {D.LR_BAD:g} vs {D.LR_OK:g}", caps, draw,
                   alt=(f"Two loss curves over 12 steps from loss {f3(D.TR_BAD[0])}. With learning rate {D.LR_BAD:g} the loss zigzags "
                        f"up and down and ends at {f3(D.TR_BAD[-1])}; with {D.LR_OK:g} it falls every step to {f3(D.TR_OK[-1])}. "
                        f"A formula card shows the limit 2 over the largest eigenvalue {f2(D.EIG_MAX)}, which is {f3(D.LR_MAX)}."),
                   caption="Numbers from the Math-for-ML example: two users, Hessian largest eigenvalue from data.py.",
                   verdict=f"{D.LR_OK:g} < {f3(D.LR_MAX)} < {D.LR_BAD:g}: only the smaller rate is under the limit",
                   verdict_lead="Above the limit each step overshoots the valley floor")


FIGS = [f_split_scores(), f_parallel(), f_learning_rate()]
