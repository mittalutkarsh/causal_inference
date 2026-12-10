import numpy as np, matplotlib.pyplot as plt, matplotlib.patches as mp
from engine import style as S
from engine import Fig, main_ax, plane, arrow, dot, cross, wrongbox, note, cells, blank_ax
from data import V, C, x, xp, y, yp, A, w, b, fwd, loss2, LR_BAD, LR_OK, sig
from figs_common import roadmap, pipeline

def curve_ax(fig, rect=(0.08, 0.12, 0.56, 0.68)):
    ax = fig.add_axes(rect); ax.set_facecolor(S.PAPER); ax.grid(color=S.GRID, lw=1); ax.tick_params(labelsize=17); return ax

def f_deriv():
    Lb = lambda bb: fwd(x, y, b=bb)[3]
    bs = np.linspace(-2, 4, 300); hs = [1, .1, .01]
    caps = ["The loss of the clicking user as we turn one knob, the bias b", f"Secant with h = 1: slope {V['sec1']}",
            f"h = 0.1: slope {V['sec2']}; h = 0.01: slope {V['sec3']}", f"In the limit: the tangent at b = 1 has slope {V['dLdb']} = p − y"]
    def draw(fig, k):
        ax = curve_ax(fig); ax.plot(bs, [Lb(t) for t in bs], color=S.BLUE, lw=3.5); ax.set_xlabel("bias b", fontsize=20); ax.set_ylabel("loss", fontsize=20)
        ax.set_ylim(0, 3.2); dot(ax, (1, Lb(1)), S.AMBER, f"b = 1, loss {V['L']}", off=(.12, .2))
        use = {0: [], 1: [1], 2: [1, .1, .01], 3: []}[k]
        for i, hh in enumerate(use):
            s_ = (Lb(1+hh)-Lb(1))/hh; xx = np.array([-1, 3.5])
            ax.plot(xx, Lb(1)+s_*(xx-1), color=[S.GRAY, S.PURPLE, S.GREEN][i] if k == 2 else S.GRAY, lw=2, ls="--")
            ax.scatter([1+hh], [Lb(1+hh)], color=S.GRAY, s=60, zorder=5)
        if k == 3:
            xx = np.array([-1, 3.5]); ax.plot(xx, Lb(1)-0.5*(xx-1), color=S.AMBER, lw=3.5)
        ax2 = blank_ax(fig, (0.66, 0.15, 0.32, 0.62), xr=(0, 6), yr=(0, 7))
        ax2.text(0, 6.4, "h", fontsize=22, color=S.MUTED); ax2.text(2.2, 6.4, "(L(1+h) − L(1)) / h", fontsize=20, color=S.MUTED)
        rows = C['secants'] if k >= 1 else []
        for i, (hh, sl) in enumerate(rows[: (1 if k == 1 else 4)]):
            ax2.text(0, 5.4-i*0.9, f"{hh:g}", fontsize=22); ax2.text(2.2, 5.4-i*0.9, f"{sl:.4f}".replace("-", "−"), fontsize=22)
        if k == 3: ax2.text(0, 1.2, f"limit: p − y = 0.5 − 1 = {V['dLdb']}", fontsize=22, color=S.AMBER, fontweight="bold")
    return Fig("fig-p3-01-derivative", "The derivative is the slope of the tangent", caps, draw,
               alt=f"Loss as a function of the bias. Secant slopes {V['sec1']}, {V['sec2']}, {V['sec3']} approach the tangent slope {V['dLdb']}.",
               caption=f"As h shrinks, the secant slope settles at {V['dLdb']}, which is p − y.")

def f_integral():
    f = lambda t: t**2-1; ts = np.linspace(-0.2, 2.2, 300)
    caps = ["f(x) = x² − 1 on [0, 2]", "Tempting: area is always positive, so just add it up",
            f"Below the axis counts negative: from 0 to 1 the integral is {V['I01']}", f"Above counts positive: from 1 to 2 it is {V['I12']}",
            f"Total signed area {V['I02']}. Rectangles (Riemann sums) home in on it"]
    def draw(fig, k):
        ax = curve_ax(fig); ax.axhline(0, color=S.MUTED, lw=1.8); ax.plot(ts, f(ts), color=S.BLUE, lw=3.5); ax.set_ylim(-1.5, 3.4); ax.set_xlim(-0.2, 2.2)
        if k == 1:
            t1 = np.linspace(0, 2, 200); ax.fill_between(t1, 0, np.abs(f(t1)), color=S.TINT["red"]); wrongbox(fig, 0.6, 0.6, "\"area is positive\"", "an integral keeps the sign", w=0.36)
        if k >= 2: t1 = np.linspace(0, 1, 100); ax.fill_between(t1, 0, f(t1), color=S.TINT["red"]); ax.text(0.5, -0.45, V['I01'], fontsize=28, color=S.RED, ha="center")
        if k >= 3: t2 = np.linspace(1, 2, 100); ax.fill_between(t2, 0, f(t2), color=S.TINT["green"]); ax.text(1.65, 0.7, V['I12'], fontsize=28, color=S.GREEN, ha="center")
        if k == 4:
            n = 8; e = np.linspace(0, 2, n+1); m = (e[:-1]+e[1:])/2
            for a_, b_, mm in zip(e[:-1], e[1:], m): ax.add_patch(plt.Rectangle((a_, 0), b_-a_, f(mm), fill=False, ec=S.AMBER, lw=1.8))
            ax2 = blank_ax(fig, (0.66, 0.2, 0.32, 0.55), xr=(0, 6), yr=(0, 6))
            ax2.text(0, 5.3, "rectangles   sum", fontsize=21, color=S.MUTED)
            for i, (nn, v) in enumerate(C['riemann'].items()): ax2.text(0, 4.4-i*0.85, f"{nn:>4d}         {v:.4f}", fontsize=21)
            ax2.text(0, 0.8, f"exact: 8/3 − 2 = {V['I02']}", fontsize=22, color=S.AMBER, fontweight="bold")
    return Fig("fig-p3-02-integral", "The integral is signed area", caps, draw,
               alt=f"The curve x squared minus 1 between 0 and 2. The part below the axis has signed area {V['I01']}, the part above {V['I12']}, total {V['I02']}.",
               caption=f"∫₀² (x² − 1) dx = {V['I01']} + {V['I12']} = {V['I02']}.")

W1 = np.linspace(-0.5, 2.5, 90); W2 = np.linspace(-2.5, 0.5, 90)
GW1, GW2 = np.meshgrid(W1, W2)
LS = np.vectorize(lambda a, c: loss2(np.array([a, c])))(GW1, GW2)

def f_surface():
    caps = ["Total loss of both users, as a function of the two weights (b fixed at 1)",
            "Seen from above: contour lines join points of equal loss", f"The start, w = (1, −1), sits at {V['L2x']}"]
    def draw(fig, k):
        if k == 0:
            ax = fig.add_axes((0.05, 0.03, 0.62, 0.8), projection="3d"); ax.set_facecolor(S.PAPER)
            ax.plot_surface(GW1, GW2, np.minimum(LS, 8), cmap="viridis", lw=0, antialiased=True, alpha=.95, rcount=60, ccount=60)
            ax.set_xlabel("w₁", fontsize=18); ax.set_ylabel("w₂", fontsize=18); ax.set_zlabel("loss", fontsize=18); ax.view_init(28, -125); ax.tick_params(labelsize=12)
        else:
            ax = curve_ax(fig, (0.08, 0.1, 0.5, 0.7)); cs = ax.contour(GW1, GW2, LS, levels=[1.25, 1.4, 1.7, 2.2, 3, 4.5, 7], colors=[S.BLUE], linewidths=1.6)
            ax.clabel(cs, fontsize=13, fmt="%.2f"); ax.set_xlabel("w₁", fontsize=20); ax.set_ylabel("w₂", fontsize=20); ax.set_aspect("equal")
            if k == 2: dot(ax, w, S.AMBER, f"start {V['L2x']}", off=(.08, .12))
        ax2 = blank_ax(fig, (0.66, 0.2, 0.32, 0.55), xr=(0, 6), yr=(0, 6))
        ax2.text(0, 5, "L(w₁, w₂) = L(x) + L(x′)", fontsize=22); ax2.text(0, 4.0, "a long, narrow valley", fontsize=20, color=S.MUTED)
    return Fig("fig-p3-03-loss-surface", "The loss is a surface over the weights", caps, draw,
               alt="A 3-D loss surface over two weights and its contour map, a long narrow valley, with the start point marked.",
               caption="Two weights, one height. The valley is long and narrow, which matters for gradient descent.")

def f_partials():
    caps = ["Freeze w₂ = −1 and vary only w₁: a slice of the surface", f"Its slope at w₁ = 1 is ∂L/∂w₁ = {V['gw'].split(',')[0][1:]} (clicking user)",
            f"Freeze w₁ = 1 and vary w₂: slope ∂L/∂w₂ = {V['gw'].split(',')[1][1:-1]}", f"Together: the gradient ∇L = {V['gw']}"]
    def draw(fig, k):
        L1 = lambda a, c: fwd(x, y, w=np.array([a, c]))[3]
        ax = curve_ax(fig, (0.08, 0.12, 0.5, 0.68)); ts = np.linspace(0.6, 1.4, 200)
        if k < 2:
            ax.plot(ts, [L1(t, -1) for t in ts], color=S.BLUE, lw=3.5); ax.set_xlabel("w₁  (w₂ fixed at −1)", fontsize=20)
            if k == 1: tt = np.array([.85, 1.15]); ax.plot(tt, C['L'] + C['gw'][0]*(tt-1), color=S.AMBER, lw=3.5)
        else:
            ts2 = np.linspace(-1.4, -0.6, 200); ax.plot(ts2, [L1(1, t) for t in ts2], color=S.PURPLE, lw=3.5); ax.set_xlabel("w₂  (w₁ fixed at 1)", fontsize=20)
            tt = np.array([-1.15, -.85]); ax.plot(tt, C['L'] + C['gw'][1]*(tt+1), color=S.AMBER, lw=3.5)
        ax.set_ylabel("loss (clicking user)", fontsize=20)
        ax2 = blank_ax(fig, (0.62, 0.15, 0.36, 0.62), xr=(0, 6), yr=(0, 7))
        ax2.text(0, 6.2, "∂L/∂w = (p − y) · h", fontsize=24); ax2.text(0, 5.2, f"= ({V['p']} − 1) · {V['h']}", fontsize=22)
        if k >= 1: ax2.text(0, 4.0, f"∂L/∂w₁ = −0.5 · 10 = {C['gw'][0]:g}".replace("-", "−"), fontsize=22, color=S.BLUE)
        if k >= 2: ax2.text(0, 3.1, f"∂L/∂w₂ = −0.5 · 11 = {C['gw'][1]:g}".replace("-", "−"), fontsize=22, color=S.PURPLE)
        if k >= 3: ax2.text(0, 1.6, f"∇L = {V['gw']}", fontsize=28, color=S.AMBER, fontweight="bold")
    return Fig("fig-p3-04-partials", "Partial derivatives: freeze all but one", caps, draw,
               alt=f"Two slices of the loss through w = (1, −1), one along each weight, with tangent slopes making the gradient {V['gw']}.",
               caption=f"Each partial derivative is an ordinary derivative along one axis. Together they form ∇L = {V['gw']}.")

Z1 = np.linspace(0.7, 1.4, 160); Z2 = np.linspace(-1.3, -0.6, 160); ZW1, ZW2 = np.meshgrid(Z1, Z2)
ZLS = np.vectorize(lambda a, c: loss2(np.array([a, c])))(ZW1, ZW2)
def f_gd():
    trB, trG = C['trB'], C['trG']; ev, evec = np.linalg.eigh(C['H2'])
    caps = ["Start at w = (1, −1) on the contour map", "Tempting: walk along the gradient. It points uphill",
            "Step against it: −∇L points downhill", f"Learning rate {V['lrbad']}: the path zig-zags; loss {V['trB']}…",
            f"The Hessian's directions: curvature {V['eH2b']} across the valley, {V['eH2a']} along it",
            f"Stable steps need η < 2/{V['eH2b']} = {V['lrmax']}", f"η = {V['lrok']}: every step goes down, {V['trG']}… {V['Lend']} after 12",
            f"Still wrong about x′ (p = {V['p2G']}). The flat direction makes progress slow"]
    def draw(fig, k):
        ax = curve_ax(fig, (0.07, 0.1, 0.52, 0.71)); ax.text(0.72, -1.28, "contours drawn at b = 1", fontsize=15, color=S.MUTED); ax.contour(ZW1, ZW2, ZLS, levels=[1.2, 1.25, 1.3, 1.4, 1.55, 1.7, 2.0, 2.5, 3.2], colors=[S.BLUE], linewidths=1.2, alpha=.7)
        ax.set_xlim(0.7, 1.4); ax.set_ylim(-1.3, -0.6); ax.set_aspect("equal"); ax.set_xlabel("w₁", fontsize=20); ax.set_ylabel("w₂", fontsize=20)
        dot(ax, w, S.INK, None, s=90); g = C['gw'] + fwd(xp, yp)[0]*(C['p2']-yp)   # total gradient for both users
        gu = g/np.linalg.norm(g)*0.15
        if k == 1: arrow(ax, w, w+gu, S.RED, label="∇L (uphill)", lpos=1.25, off=(0, .03), fs=22)
        if k == 2: arrow(ax, w, w-gu, S.GREEN, label="−∇L", lpos=1.3, off=(0, -.02), fs=22)
        if k in (3, 4, 5):
            P = np.array([t[1] for t in trB]); ax.plot(P[:, 0], P[:, 1], "-o", color=S.RED, lw=2.5, ms=6)
        if k in (4, 5):
            for i, col in ((1, S.AMBER), (0, S.PURPLE)):
                d_ = evec[:, i]*0.22; ax.annotate("", xy=w+d_, xytext=w-d_, arrowprops=dict(arrowstyle="<->", color=col, lw=3))
            ax.text(w[0]+0.04, w[1]+0.2, f"{V['eH2b']}", color=S.AMBER, fontsize=22); ax.text(w[0]+0.17, w[1]-0.12, V['eH2a'], color=S.PURPLE, fontsize=22)
        if k >= 6:
            P = np.array([t[1] for t in trG]); ax.plot(P[:, 0], P[:, 1], "-o", color=S.GREEN, lw=2.5, ms=6)
        ax2 = blank_ax(fig, (0.62, 0.12, 0.36, 0.68), xr=(0, 6), yr=(0, 8))
        if k >= 3:
            tr = trB if k < 6 else trG; col = S.RED if k < 6 else S.GREEN
            ax2.text(0, 7.4, f"η = {LR_BAD if k < 6 else LR_OK:g}", fontsize=24, color=col, fontweight="bold")
            ls = [t[3] for t in tr]; xs_ = np.linspace(0.3, 5.6, len(ls)); ymin, ymax = 1.15, 1.8
            yy = 1.0 + (np.array(ls)-ymin)/(ymax-ymin)*5.0
            ax2.plot(xs_, yy, "-o", color=col, lw=2.5, ms=6); ax2.plot([0.3, 5.6], [1.0, 1.0], color=S.GRID)
            ax2.text(0.3, 0.4, "step 0", fontsize=16, color=S.MUTED); ax2.text(5.6, 0.4, "12", fontsize=16, color=S.MUTED, ha="right")
            ax2.text(5.5, yy[-1]-0.45, f"{ls[-1]:.3f}", fontsize=19, color=col, va="center", ha="right")
        if k == 5: ax2.text(0, 6.4, f"2 / {V['eH2b']} = {V['lrmax']}  <  {V['lrbad']}", fontsize=22, color=S.RED)
        if k == 7: ax2.text(0, 6.4, f"p(x) = {V['pG']},  p(x′) = {V['p2G']}", fontsize=22); ax2.text(0, 5.6, f"valley ratio ≈ {V['cond']} : 1", fontsize=20, color=S.MUTED)
    return Fig("fig-p3-05-gradient-descent", "Gradient descent and the size of a step", caps, draw,
               alt=f"Contour map of the loss. With learning rate {V['lrbad']} the path zig-zags and the loss bounces; with {V['lrok']}, below 2 over {V['eH2b']}, it decreases every step to {V['Lend']}.",
               caption=f"The largest curvature, {V['eH2b']}, caps the learning rate at {V['lrmax']}. The smallest, {V['eH2a']}, makes progress slow.")

def f_hessian():
    g = np.linspace(-1.5, 1.5, 50); X, Y = np.meshgrid(g, g)
    surfs = [("minimum", X**2+Y**2, "eigenvalues +2, +2"), ("maximum", -X**2-Y**2, "eigenvalues −2, −2"), ("saddle", X**2-Y**2, "eigenvalues +2, −2")]
    caps = ["Three flat spots: a bowl, a cap and a saddle", f"Tempting: det H > 0 means a minimum. The cap also has det = {V['detcap']}",
            "The eigenvalue signs decide: all positive is a minimum, mixed is a saddle",
            f"Our model with one user: det H = 0, eigenvalues {V['eH1a']} and {V['eH1b']}. Flat in one direction",
            f"With both users: det = {V['detH2']}, eigenvalues {V['eH2a']} and {V['eH2b']}. A minimum, but nearly flat"]
    def draw(fig, k):
        if k <= 2:
            for i, (nm, Z, ev) in enumerate(surfs):
                ax = fig.add_axes((0.02+i*0.32, 0.12, 0.31, 0.66), projection="3d"); ax.set_facecolor(S.PAPER)
                ax.plot_surface(X, Y, Z, cmap="viridis", lw=0, rcount=40, ccount=40); ax.set_axis_off(); ax.view_init(25, -60)
                ax.set_title(nm, fontsize=24, color=S.INK, y=0.95)
                lab = {0: "", 1: f"det = {[4, 4, -4][i]:g}".replace("-", "−"), 2: ev}[k]
                col = S.RED if (k == 1 and i == 1) else (S.GREEN if k == 2 else S.INK)
                fig.text(0.175+i*0.32, 0.2, lab, fontsize=22, ha="center", color=col)
            if k == 1: wrongbox(fig, 0.33, 0.03, "\"det > 0 → minimum\"", "the cap is a maximum with det 4", w=0.34, h=0.1)
        else:
            ax = blank_ax(fig, xr=(0, 20), yr=(0, 10))
            M = C['H1'] if k == 3 else C['H2']
            ax.text(0.3, 8.8, "H = Σ p(1 − p) · h hᵀ", fontsize=26)
            cells(ax, M, 1.4, 7.0, cw=2.3, ch=1.1, fs=28, fmt="{:g}")
            ax.text(7.5, 6.5, f"det = {0 if k == 3 else C['detH2']:g}", fontsize=28, color=S.RED if k == 3 else S.GREEN)
            e = C['eH1'] if k == 3 else C['eH2']
            labs = (V['eH1a'], V['eH1b']) if k == 3 else (V['eH2a'], V['eH2b'])
            for i, (val, col) in enumerate(zip(e, (S.PURPLE, S.AMBER))):
                hgt = max(val/66*6, 0.05)
                ax.add_patch(plt.Rectangle((13+i*3, 1), 2, hgt, color=col)); ax.text(14+i*3, 1+hgt+0.3, labs[i], fontsize=24, ha="center", color=col)
            ax.text(14.5, 0.3, "eigenvalues of H", fontsize=20, ha="center", color=S.MUTED)
            msg = "one user cannot pin down two weights" if k == 3 else f"ratio ≈ {V['cond']} : 1, a long, flat valley"
            ax.text(0.3, 3.0, msg, fontsize=24, color=S.INK)
    return Fig("fig-p3-06-hessian", "The Hessian reads the shape of a flat spot", caps, draw,
               alt=f"A bowl, a cap and a saddle with their Hessian eigenvalues; the cap has positive determinant too. Our model's Hessian has determinant 0 with one user and {V['detH2']} with two.",
               caption="The signs of the eigenvalues decide. The determinant alone can mislead.")

def f_backprop():
    caps = ["Forward pass with the numbers", f"Start at the end: ∂L/∂z = p − y = {V['gz']}", f"Back through z = w·h + b: ∂L/∂h = {V['gz']} · w = {V['gh']}",
            f"Back through h = Ax: ∂L/∂A = (∂L/∂h) xᵀ = {V['gA']}", "Check by nudging each entry of A by 10⁻⁶: the same four numbers",
            "One forward pass, one backward pass, every gradient"]
    def draw(fig, k):
        ax = blank_ax(fig, xr=(0, 20), yr=(0, 10))
        names = ["x", "h = Ax", "z", "p", "L"]; fv = [V['x'], V['h'], V['z'], V['p'], V['L']]
        bv = ["", V['gh'], V['gz'], "", "1"]
        for i in range(5):
            x0 = 0.3+i*4
            ax.add_patch(plt.Rectangle((x0, 6.2), 3.2, 1.8, fc=S.TINT["blue"], ec=S.BLUE, lw=2)); ax.text(x0+1.6, 7.1, names[i], fontsize=24, ha="center", va="center", fontweight="bold")
            ax.text(x0+1.6, 8.5, fv[i], fontsize=22, ha="center", color=S.AMBER)
            if i < 4: ax.annotate("", xy=(x0+3.85, 7.1), xytext=(x0+3.25, 7.1), arrowprops=dict(arrowstyle="-|>", color=S.INK, lw=2))
        show = {0: [], 1: [2], 2: [2, 1], 3: [2, 1], 4: [2, 1], 5: [2, 1]}[k]
        for i in show:
            x0 = 0.3+i*4; ax.text(x0+1.6, 5.5, bv[i], fontsize=22, ha="center", color=S.RED, fontweight="bold")
        if k >= 1: ax.text(0.3, 5.5, "backward:", fontsize=18, color=S.RED, ha="left") if False else None
        if k >= 3:
            ax.text(0.4, 3.9, "∂L/∂A =", fontsize=24); cells(ax, [[C['gh'][0]], [C['gh'][1]]], 4.0, 4.3, cw=1.3, ch=0.9, fs=24)
            ax.text(5.0, 3.85, "·", fontsize=34); cells(ax, [list(x)], 5.9, 3.85, cw=1.0, ch=0.9, fs=24); ax.text(7.7, 3.85, "=", fontsize=28)
            cells(ax, C['gA'], 9.0, 4.3, cw=1.4, ch=0.9, fs=24, lit={(0, 0), (0, 1), (1, 0), (1, 1)}, tint="red")
        if k >= 4:
            ax.text(13.0, 3.9, "finite differences:", fontsize=20, color=S.MUTED)
            cells(ax, np.round(C['numA'], 6), 13.4, 3.0, cw=1.4, ch=0.9, fs=22, lit={(0, 0), (0, 1), (1, 0), (1, 1)}, tint="green")
        if k == 5: ax.text(0.4, 0.8, f"Also ∂L/∂w = (p − y)·h = {V['gw']}  and  ∂L/∂x = Aᵀ(∂L/∂h) = {V['gx']}", fontsize=22)
    return Fig("fig-p3-07-backprop", "Backpropagation is the chain rule, box by box", caps, draw,
               alt=f"The model's four boxes with forward values; gradients flow back: {V['gz']} at z, {V['gh']} at h, and the outer product {V['gA']} for A, matched by finite differences.",
               caption=f"∂L/∂A = (∂L/∂h)·xᵀ = {V['gA']}, confirmed by nudging each weight.")

FIGS = [roadmap(2), f_deriv(), f_integral(), f_surface(), f_partials(), f_gd(), f_hessian(), f_backprop()]
