"""Drawing helpers shared by the parts: the 12 users as circles, and small causal graphs."""
import matplotlib.pyplot as plt
from engine import style as S
from engine import edge_style as E
from engine.diagrams import node, text, flow_arrow
from data import DEV, T, Y

DEV_COL = {"iOS": S.BLUE, "Android": S.GREEN, "Web": S.PURPLE}

def user(ax, x, y, i, show_y=True, r=0.42, push_fill=True, fs=20):
    """One user circle in house style: amber fill if pushed, number inside = sessions."""
    on = bool(T[i]) and push_fill
    ax.add_patch(plt.Circle((x, y), r, fc=S.TINT["amber"] if on else "white", ec=S.AMBER if on else S.GRAY, lw=3 if on else 2, zorder=4))
    if show_y: ax.text(x, y, f"{Y[i]}", fontsize=fs, ha="center", va="center", color=S.INK, fontweight="bold", zorder=5)

def dag(ax, cx, cy, edges, w=380, h=230, labels=("U", "push", "sessions"), crossed=(), extra=None, colors=None):
    """Small causal graph in edge style: U on top, push bottom-left, sessions bottom-right. edges: pairs of names."""
    pos = {labels[0]: (cx, cy - h / 2), labels[1]: (cx - w / 2, cy + h / 2), labels[2]: (cx + w / 2, cy + h / 2)}
    if extra: pos.update(extra)
    colors = colors or {}
    for a, b in edges:
        (x0, y0), (x1, y1) = pos[a], pos[b]
        dx, dy = x1 - x0, y1 - y0; L = (dx * dx + dy * dy) ** 0.5; s0, s1 = 52 / L, 60 / L
        kind = "data" if (a, b) in crossed else "flow"
        flow_arrow(ax, [(x0 + dx * s0, y0 + dy * s0), (x1 - dx * s1, y1 - dy * s1)], kind=kind)
    for name, (x, y) in pos.items():
        node(ax, x, y, r=46, color=colors.get(name, "sky"), label=name if len(name) <= 2 else None, size="label")
        if len(name) > 2: text(ax, x, y + 74 if y >= cy else y - 72, name, size="small", bold=True)
    return pos
