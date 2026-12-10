import numpy as np, matplotlib.pyplot as plt
from engine import style as S
from engine import Fig, main_ax, plane, arrow, dot, cross, wrongbox, note, cells, blank_ax
from data import V, C, x, xp, x3, q1, q2
from figs_common import roadmap, pipeline

def f_vectors():
    caps = ["A grid with two axes: pages viewed and minutes", f"One user: 3 pages, 4 minutes, a dot at {V['x']}",
            "The arrow from the origin to the dot is the vector x", f"A second user x′ = {V['xp']}: another arrow"]
    def draw(fig, k):
        ax = main_ax(fig, (0.06, 0.1, 0.6, 0.72)); plane(ax, (-0.5, 5.5), (-0.5, 5.5))
        ax.set_xlabel("pages viewed", fontsize=19); ax.set_ylabel("minutes on site", fontsize=19)
        if k >= 1: dot(ax, x, S.AMBER, f"{V['x']}" if k == 1 else None)
        if k >= 2:
            arrow(ax, (0, 0), x, S.AMBER, label="x", lpos=.55, off=(-.35, .2))
            ax2 = blank_ax(fig, (0.68, 0.25, 0.28, 0.45), xr=(0, 4), yr=(0, 4))
            cells(ax2, [[3], [4]], 1.3, 2.6, cw=1, ch=1.1, fs=30, color=S.AMBER)
            ax2.text(0.2, 2.1, "x =", fontsize=30, color=S.AMBER, ha="center", va="center")
            ax2.text(2.0, 2.6, "pages", fontsize=18, color=S.MUTED, va="center"); ax2.text(2.0, 1.5, "minutes", fontsize=18, color=S.MUTED, va="center")
            if k >= 3:
                cells(ax2, [[1], [2]], 1.3, 0.1+0.2, cw=1, ch=0.0001, fs=1, color=S.PAPER)
        if k >= 3:
            arrow(ax, (0, 0), xp, S.PURPLE, label="x′", lpos=.6, off=(-.35, .25))
            note(fig, 0.82, 0.18, f"x′ = {V['xp']}", color=S.PURPLE, fs=28, ha="center")
    return Fig("fig-p1-02-vectors", "A data point is an arrow", caps, draw,
               alt=f"Grid with a dot at {V['x']}, then an arrow from the origin to it labelled x, then a second arrow to {V['xp']} labelled x prime.",
               caption="The list of numbers and the arrow are the same object.")

def f_add():
    caps = [f"x = {V['x']} and x′ = {V['xp']}", "Slide x′ so its tail sits on the tip of x",
            f"The new tip is x + x′ = {V['sum']}: add position by position", f"2x = {V['two_x']}: same direction, twice as long"]
    def draw(fig, k):
        ax = main_ax(fig, (0.06, 0.1, 0.62, 0.72)); plane(ax, (-0.5, 8.5), (-0.5, 8.5))
        if k < 3:
            arrow(ax, (0, 0), x, S.AMBER, label="x", off=(-.4, .2))
            arrow(ax, (0, 0) if k == 0 else x, xp if k == 0 else x+xp, S.PURPLE, label="x′", off=(.4, -.1))
        if k == 2: arrow(ax, (0, 0), x+xp, S.GREEN, label="x + x′", lpos=.75, off=(.9, -.2))
        if k == 3:
            arrow(ax, (0, 0), 2*x, S.GREEN, lw=4, label="2x", lpos=.8, off=(-.5, .2))
            arrow(ax, (0, 0), x, S.AMBER, lw=6, label="x", lpos=.5, off=(.5, -.3))
        if k >= 2:
            ax2 = blank_ax(fig, (0.68, 0.2, 0.3, 0.5), xr=(0, 6), yr=(0, 5))
            if k == 2:
                cells(ax2, [[3], [4]], 0.6, 3, fs=28, color=S.AMBER); ax2.text(1.3, 2.65, "+", fontsize=30, ha="center", va="center")
                cells(ax2, [[1], [2]], 2.0, 3, fs=28, color=S.PURPLE); ax2.text(2.7, 2.65, "=", fontsize=30, ha="center", va="center")
                cells(ax2, [[4], [6]], 3.4, 3, fs=28, color=S.GREEN)
            else:
                ax2.text(0.3, 2.65, "2 ×", fontsize=30, ha="center", va="center")
                cells(ax2, [[3], [4]], 1.4, 3, fs=28, color=S.AMBER); ax2.text(2.1, 2.65, "=", fontsize=30, ha="center", va="center")
                cells(ax2, [[6], [8]], 2.8, 3, fs=28, color=S.GREEN)
    return Fig("fig-p1-03-add-scale", "Adding and scaling vectors", caps, draw,
               alt=f"Tip-to-tail addition of {V['x']} and {V['xp']} gives {V['sum']}; doubling {V['x']} gives {V['two_x']}.",
               caption="Addition is tip to tail; scaling stretches without turning.")

def f_norm2():
    caps = ["How long is x?", "Tempting: add the coordinates, 3 + 4 = 7", "x is the long side of a right triangle with legs 3 and 4",
            "Squares on the legs: 9 + 16 = 25", f"Length ‖x‖ = √25 = {V['n2']}"]
    def draw(fig, k):
        ax = main_ax(fig, (0.06, 0.1, 0.62, 0.72)); plane(ax, (-0.5, 7.5), (-3.5, 5.0))
        arrow(ax, (0, 0), x, S.AMBER, label="x" if k < 4 else f"‖x‖ = {V['n2']}", lpos=.5, off=(-.7, .45) if k < 4 else (-.2, 1.35))
        if k == 1:
            ax.plot([0, 3], [-.25, -.25], color=S.RED, lw=4); ax.plot([3.25, 3.25], [0, 4], color=S.RED, lw=4)
            wrongbox(fig, 0.6, 0.55, "3 + 4 = 7", "counts grid steps, not the arrow's length", w=0.38)
        if k >= 2:
            ax.plot([0, 3, 3], [0, 0, 4], color=S.BLUE, lw=3); ax.plot([2.7, 2.7, 3], [0, .3, .3], color=S.BLUE, lw=1.5)
            ax.text(1.9, .35, "3", fontsize=28, ha="center", color=S.BLUE); ax.text(2.6, 2.6, "4", fontsize=28, color=S.BLUE, va="center")
        if k >= 3:
            ax.add_patch(plt.Rectangle((0, -3), 3, 3, fc=S.TINT["blue"], ec=S.BLUE, lw=2, zorder=1)); ax.text(1.5, -1.5, "9", fontsize=30, ha="center", va="center", color=S.BLUE)
            ax.add_patch(plt.Rectangle((3, 0), 4, 4, fc=S.TINT["blue"], ec=S.BLUE, lw=2, zorder=1)); ax.text(5, 2, "16", fontsize=30, ha="center", va="center", color=S.BLUE)
            note(fig, 0.78, 0.5, "9 + 16 = 25", fs=34, ha="center", tint="blue")
        if k >= 4: note(fig, 0.78, 0.33, f"√25 = {V['n2']}", fs=34, ha="center", tint="amber")
    return Fig("fig-p1-04-norm-2d", "Length is Pythagoras", caps, draw,
               alt=f"The arrow {V['x']} as the long side of a right triangle with legs 3 and 4; squares of area 9 and 16 add to 25; the length is {V['n2']}.",
               caption=f"‖x‖ = √(3² + 4²) = {V['n2']}. Adding the coordinates gives 7, which is a different quantity.")

def f_norm3():
    caps = [f"Add a third feature: scroll depth. x = {V['x3']}", f"Along the floor: the 2-D length is {V['n2']}",
            "Straight up: the third coordinate is 12", f"Pythagoras again: √(5² + 12²) = {V['n3']}"]
    def draw(fig, k):
        ax = fig.add_axes((0.02, 0.02, 0.62, 0.8), projection="3d"); ax.set_facecolor(S.PAPER)
        ax.set_xlim(0, 5); ax.set_ylim(0, 5); ax.set_zlim(0, 13); ax.view_init(elev=18, azim=-58)
        ax.set_box_aspect((1, 1, 1.5)); ax.xaxis.pane.set_facecolor(S.PAPER); ax.yaxis.pane.set_facecolor(S.PAPER); ax.zaxis.pane.set_facecolor(S.PAPER)
        ax.set_xlabel("pages", fontsize=16); ax.set_ylabel("minutes", fontsize=16); ax.set_zlabel("scroll", fontsize=16); ax.tick_params(labelsize=13)
        ax.quiver(0, 0, 0, 3, 4, 12, color=S.AMBER, lw=4, arrow_length_ratio=0.06)
        ax.text(1.2, 1.6, 7.5, "x", fontsize=26, color=S.AMBER)
        if k >= 1: ax.plot([0, 3, 3], [0, 0, 4], [0, 0, 0], color=S.BLUE, lw=2); ax.plot([0, 3], [0, 4], [0, 0], color=S.GREEN, lw=4); ax.text(1.0, 2.6, 0, "5", fontsize=24, color=S.GREEN)
        if k >= 2: ax.plot([3, 3], [4, 4], [0, 12], color=S.PURPLE, lw=4); ax.text(3.2, 4.2, 6, "12", fontsize=24, color=S.PURPLE)
        ax2 = blank_ax(fig, (0.64, 0.15, 0.34, 0.6), xr=(0, 6), yr=(0, 6))
        if k >= 1:
            ax2.plot([0.5, 4.5], [1, 1], color=S.GREEN, lw=4); ax2.text(2.5, 0.55, "5", fontsize=24, color=S.GREEN, ha="center")
        if k >= 2:
            ax2.plot([4.5, 4.5], [1, 5], color=S.PURPLE, lw=4); ax2.text(4.75, 3, "12", fontsize=24, color=S.PURPLE, va="center")
        if k >= 3:
            ax2.plot([0.5, 4.5], [1, 5], color=S.AMBER, lw=4); ax2.text(2.1, 3.5, f"{V['n3']}", fontsize=30, color=S.AMBER, ha="center", fontweight="bold")
            ax2.text(3, 5.7, f"√(25 + 144) = √169 = {V['n3']}", fontsize=22, ha="center")
    return Fig("fig-p1-05-norm-3d", "Length in 3-D is Pythagoras twice", caps, draw,
               alt=f"A 3-D arrow to {V['x3']}: the floor diagonal has length {V['n2']}, the vertical leg 12, so the arrow has length {V['n3']}.",
               caption=f"‖(3, 4, 12)‖ = √(5² + 12²) = {V['n3']}. Each extra coordinate adds one more right triangle.")

def f_l1l2():
    caps = [f"How far apart are x = {V['x']} and x′ = {V['xp']}?", f"Straight line (L2): {V['dL2']}",
            f"Along the grid (L1): 2 + 2 = {V['dL1']}", "Tempting: the staircase is longer, so it must be wrong",
            "Both are distances. Each norm has its own 'circle' of points at distance 1"]
    def draw(fig, k):
        if k < 4:
            ax = main_ax(fig, (0.06, 0.1, 0.6, 0.72)); plane(ax, (-0.5, 5.5), (-0.5, 5.5))
            dot(ax, x, S.AMBER, "x", off=(.2, .2)); dot(ax, xp, S.PURPLE, "x′", off=(-.5, .2))
            if k >= 1: ax.plot([1, 3], [2, 4], color=S.GREEN, lw=4); ax.text(1.6, 3.3, f"L2 = {V['dL2']}", fontsize=24, color=S.GREEN, ha="center", bbox=dict(fc=S.PAPER, ec="none"))
            if k >= 2: ax.plot([1, 3, 3], [2, 2, 4], color=S.BLUE, lw=4, ls=(0, (2, 1))); ax.text(2.1, 1.5, f"L1 = {V['dL1']}", fontsize=24, color=S.BLUE, ha="center")
            if k == 3: wrongbox(fig, 0.6, 0.5, "\"L1 is the wrong distance\"", "a taxi on a street grid drives exactly 4", w=0.38)
        else:
            t = np.linspace(0, 2*np.pi, 721); u = np.vstack([np.cos(t), np.sin(t)])
            for i, (p, name, col) in enumerate([(1, "L1: diamond", S.BLUE), (2, "L2: circle", S.GREEN), (np.inf, "L∞: square", S.PURPLE), (0.5, "p = 0.5: not a norm", S.RED)]):
                ax = fig.add_axes((0.04 + i*0.24, 0.12, 0.21, 0.6)); plane(ax, (-1.4, 1.4), (-1.4, 1.4), step=0.5, labels=False)
                nrm = np.max(np.abs(u), 0) if p == np.inf else (np.abs(u)**p).sum(0)**(1/p)
                ax.fill(u[0]/nrm, u[1]/nrm, color=S.TINT["red" if p == .5 else "blue"], zorder=1); ax.plot(u[0]/nrm, u[1]/nrm, color=col, lw=3)
                ax.set_title(name, fontsize=20, color=col)
            note(fig, 0.5, 0.06, f"p = 0.5 breaks the triangle rule: ‖e₁ + e₂‖ = {V['p05s']} but ‖e₁‖ + ‖e₂‖ = {V['p05p']}", fs=20, ha="center", tint="red")
    return Fig("fig-p1-06-l2-vs-l1", "Distance depends on the norm", caps, draw,
               alt=f"Two points {V['xp']} and {V['x']}: the straight-line distance is {V['dL2']} and the grid distance is {V['dL1']}. Then the unit balls for L1, L2, L-infinity and p = 0.5.",
               caption=f"L2 = {V['dL2']} and L1 = {V['dL1']} measure the same gap with different rules. Below p = 1 the rule stops being a norm.")

def f_inner():
    caps = [f"Multiply position by position and add: 3·1 + 4·2 = {V['ip']}",
            f"Large and positive: x and x′ point almost the same way (cos θ = {V['cos']})",
            f"Turn x by 90° to (−4, 3): the products are −4 and 12... wait, with x itself: 3·(−4) + 4·3 = 0",
            f"Point against x, like (−1, 0): the inner product is {V['ip_neg']}"]
    caps[2] = "x and (−4, 3): 3·(−4) + 4·3 = 0, the arrows are at a right angle"
    def draw(fig, k):
        ax = main_ax(fig, (0.06, 0.1, 0.55, 0.72)); plane(ax, (-4.5, 4.5), (-1.5, 5.5))
        arrow(ax, (0, 0), x, S.AMBER, label="x", off=(.4, -.2))
        other = [xp, xp, np.array([-4., 3.]), np.array([-1., 0.])][k]; col = [S.PURPLE, S.PURPLE, S.BLUE, S.RED][k]
        arrow(ax, (0, 0), other, col, label=["x′", "x′", "(−4, 3)", "(−1, 0)"][k], lpos=[.75, .75, .55, .5][k], off=[(-.5, .35), (-.5, .35), (.1, .6), (0, .45)][k])
        if k == 1:
            import matplotlib.patches as mp
            a1, a2 = np.degrees(np.arctan2(4, 3)), np.degrees(np.arctan2(2, 1))
            ax.add_patch(mp.Arc((0, 0), 2.4, 2.4, theta1=a1, theta2=a2, color=S.GREEN, lw=3))
            ax.text(0.95, 1.5, f"θ = {V['ang']}°", fontsize=24, color=S.GREEN, ha="left")
        if k == 2: ax.plot([-0.24, -0.06, 0.18], [0.18, 0.42, 0.24], color=S.INK, lw=1.5)
        ax2 = blank_ax(fig, (0.62, 0.15, 0.36, 0.6), xr=(0, 6), yr=(0, 6))
        o = other
        ax2.text(0.2, 5, "x", fontsize=24, color=S.AMBER, va="center"); ax2.text(0.2, 4, "v", fontsize=24, color=col, va="center")
        ax2.text(0.2, 3, "x·v", fontsize=24, color=S.GREEN, va="center")
        for j in range(2):
            ax2.text(1.8+j*1.4, 5, f"{x[j]:g}", fontsize=26, ha="center", va="center"); ax2.text(1.8+j*1.4, 4, f"{o[j]:g}".replace("-", "−"), fontsize=26, ha="center", va="center")
            ax2.text(1.8+j*1.4, 3, f"{x[j]*o[j]:g}".replace("-", "−"), fontsize=26, ha="center", va="center", color=S.GREEN)
        ax2.text(4.3, 3, f"→ {x@o:g}".replace("-", "−"), fontsize=30, va="center", color=S.AMBER, fontweight="bold")
        ax2.plot([1, 5.5], [3.5, 3.5], color=S.GRID, lw=2)
    return Fig("fig-p1-07-inner-product", "The inner product measures agreement", caps, draw,
               alt=f"The inner product of x with three vectors: {V['ip']} with x prime, 0 with (−4, 3), and {V['ip_neg']} with (−1, 0).",
               caption="Positive for agreement, zero at a right angle, negative for opposition.")

def f_basis():
    caps = ["The standard basis: e₁ = (1, 0), e₂ = (0, 1)", "x = 3e₁ + 4e₂: the coordinates are the weights",
            "A tilted orthonormal basis q₁, q₂ (the same lengths, still at 90°)",
            f"New coordinates are inner products: ⟨x, q₁⟩ = {V['c1']}, ⟨x, q₂⟩ = {V['c2']}",
            f"Rebuild: {V['c1']}·q₁ + ({V['c2']})·q₂ lands back on x"]
    def draw(fig, k):
        ax = main_ax(fig, (0.06, 0.1, 0.6, 0.72)); plane(ax, (-1.5, 5.5), (-1.5, 5.5))
        if k <= 1:
            arrow(ax, (0, 0), (1, 0), S.BLUE, label="e₁", lpos=1.25, off=(0, -.35)); arrow(ax, (0, 0), (0, 1), S.BLUE, label="e₂", lpos=1.3, off=(-.35, 0))
        if k == 1:
            arrow(ax, (0, 0), (3, 0), S.BLUE, lw=2, alpha=.6); arrow(ax, (3, 0), (3, 4), S.BLUE, lw=2, alpha=.6)
            ax.text(2.2, -.5, "3e₁", fontsize=24, ha="center", color=S.BLUE); ax.text(3.3, 2, "4e₂", fontsize=22, color=S.BLUE)
        if k >= 2:
            for t in np.arange(-8, 9): 
                ax.plot([t*q1[0]-8*q2[0], t*q1[0]+8*q2[0]], [t*q1[1]-8*q2[1], t*q1[1]+8*q2[1]], color=S.TINT["purple"], lw=1.2, zorder=0)
                ax.plot([t*q2[0]-8*q1[0], t*q2[0]+8*q1[0]], [t*q2[1]-8*q1[1], t*q2[1]+8*q1[1]], color=S.TINT["purple"], lw=1.2, zorder=0)
            arrow(ax, (0, 0), q1, S.PURPLE, label="q₁", lpos=.5, off=(-.55, .25)); arrow(ax, (0, 0), q2, S.PURPLE, label="q₂", lpos=1.4, off=(.1, -.1))
        if k >= 3:
            ax.plot([0, C['c1']*q1[0]], [0, C['c1']*q1[1]], color=S.GREEN, lw=5); ax.plot([C['c1']*q1[0], 3], [C['c1']*q1[1], 4], color=S.GRAY, lw=1.5, ls="--")
            ax.text(2.0, 2.9, V['c1'], fontsize=22, color=S.GREEN, ha="right")
        if k >= 4: arrow(ax, (C['c1']*q1[0], C['c1']*q1[1]), x, S.GREEN, lw=3)
        arrow(ax, (0, 0), x, S.AMBER, label="x", lpos=.8, off=(-.45, .3))
        if k >= 3:
            ax2 = blank_ax(fig, (0.66, 0.22, 0.32, 0.5), xr=(0, 6), yr=(0, 6))
            ax2.text(0, 4.6, f"⟨x, q₁⟩ = (3 + 4)/√2 = {V['c1']}", fontsize=21); ax2.text(0, 3.4, f"⟨x, q₂⟩ = (3 − 4)/√2 = {V['c2']}", fontsize=21)
            if k >= 4: ax2.text(0, 2.0, "no matrix inverse needed:\nthe basis is orthonormal", fontsize=19, color=S.MUTED)
    return Fig("fig-p1-08-basis", "Coordinates are inner products with a basis", caps, draw,
               alt=f"x = (3, 4) in the standard basis and in a basis tilted by 45 degrees, where its coordinates are {V['c1']} and {V['c2']}.",
               caption=f"In the tilted basis, x has coordinates ({V['c1']}, {V['c2']}). Same arrow, different measuring sticks.")

FIGS = [roadmap(0), pipeline(), f_vectors(), f_add(), f_norm2(), f_norm3(), f_l1l2(), f_inner(), f_basis()]
