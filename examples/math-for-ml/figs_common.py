import numpy as np, matplotlib.pyplot as plt
from engine import style as S
from engine import Fig, blank_ax, note, cells
from engine.figs_common import roadmap  # noqa: F401  generic; topics come from meta.TOPICS
from data import V, C

def pipeline(fid="fig-p1-01-model", numbers=True):
    boxes = [("input", "x", V['x']), ("linear map", "h = Ax", V['h']), ("score", "z = w·h + b", V['z']),
             ("probability", "p = σ(z)", V['p']), ("loss", "log-loss", V["L"])]
    caps = ["Five boxes: the whole model in this series", f"The user who clicked, x = {V['x']}, gets p = {V['p']}",
            f"The user who did not, x′ = {V['xp']}, also gets p = {V['p']}. Training has to fix that"]
    def draw(fig, k):
        ax = blank_ax(fig, xr=(0, 20), yr=(0, 9))
        for i, (role, f, val) in enumerate(boxes):
            x0 = 0.3 + i*4
            ax.add_patch(plt.Rectangle((x0, 4.2), 3.3, 2.6, fc=S.TINT["blue"], ec=S.BLUE, lw=2.5))
            ax.text(x0+1.65, 6.2, role, fontsize=19, ha="center", color=S.MUTED)
            ax.text(x0+1.65, 5.2, f, fontsize=25, ha="center", color=S.INK, fontweight="bold")
            if i < 4: ax.annotate("", xy=(x0+3.95, 5.5), xytext=(x0+3.35, 5.5), arrowprops=dict(arrowstyle="-|>", color=S.INK, lw=2.5))
            if k >= 1:
                vals = [V['x'], V['h'], V['z'], V['p'], V['L']]
                ax.text(x0+1.65, 3.4, vals[i], fontsize=24, ha="center", color=S.AMBER, fontweight="bold")
            if k >= 2:
                vals2 = [V['xp'], V['h2'], V['z'], V['p'], V['L']]
                ax.text(x0+1.65, 2.4, vals2[i], fontsize=24, ha="center", color=S.PURPLE, fontweight="bold")
        if k >= 1: ax.text(0.3, 3.4, "x  ", fontsize=20, ha="right", color=S.AMBER)
        if k >= 2: ax.text(0.3, 2.4, "x′ ", fontsize=20, ha="right", color=S.PURPLE)
        ax.text(10, 8.1, f"A = {V['A']}    w = {V['w']}    b = {V['b']}", fontsize=22, ha="center", color=S.INK)
        if k >= 2: note(fig, 0.5, 0.12, f"Both users get z = {V['z']}, so the model cannot tell them apart yet.", tint="red", ha="center")
    return Fig(fid, "The tiny model this series explains", caps, draw,
               alt=f"Pipeline of five boxes: input x, h equals A x, z equals w dot h plus b, p equals sigma of z, loss equals minus log of the probability given to the true label. Both example users get p = {V['p']}.",
               caption=f"Every topic in the series explains one box of this model. Both users start at p = {V['p']}.")
