import numpy as np, matplotlib.pyplot as plt, matplotlib.patches as mp
from engine import style as S
from engine import Fig, main_ax, plane, arrow, dot, cross, wrongbox, note, cells, blank_ax
from data import V, C, x, xp, A, R, FL, B, SING
from figs_common import roadmap

def grid_lines(ax, M, n=6, color="#7fa6dc", lw=1.4, z=1):
    for t in range(-n, n+1):
        p = np.array([[t, -n], [t, n]]).T; q = np.array([[-n, t], [n, t]]).T
        a, b_ = M@p, M@q
        ax.plot(a[0], a[1], color=color, lw=lw, zorder=z); ax.plot(b_[0], b_[1], color=color, lw=lw, zorder=z)

def f_linear():
    caps = ["Before: a square grid and x = (3, 4)", f"Rotate by 90°: every grid line turns together, x lands on {V['Rx']}",
            "Tempting: any smooth warp is a 'transformation' we can use here", f"The cast's A: grid lines stay straight and evenly spaced, x lands on {V['Ax']}"]
    def draw(fig, k):
        ax = main_ax(fig, (0.04, 0.08, 0.62, 0.74)); plane(ax, (-6, 6), (-1, 6), labels=False) if k < 3 else plane(ax, (-2, 13), (-1, 12), labels=False)
        M = [np.eye(2), R, np.eye(2), A][k]
        if k == 2:
            for t in range(-4, 5):
                s_ = np.linspace(-4, 4, 60)
                ax.plot(t + 0.25*np.sin(s_), s_ + 0.25*np.sin(t), color=S.TINT["red"], lw=1.5); ax.plot(s_ + 0.25*np.sin(t), t + 0.25*np.sin(s_), color=S.TINT["red"], lw=1.5)
            wrongbox(fig, 0.6, 0.55, "curved grid lines", "not linear: straight lines bend, sums break", w=0.38)
        else:
            grid_lines(ax, M, n=6 if k < 3 else 12)
        arrow(ax, (0, 0), x, S.AMBER if k != 3 else S.GRAY, lw=3 if k else 4, label="x", off=(.5, -.2), alpha=1 if k in (0, 2) else .5)
        if k == 1: arrow(ax, (0, 0), R@x, S.GREEN, label="Rx", off=(0, .6))
        if k == 3: arrow(ax, (0, 0), A@x, S.GREEN, label="Ax", lpos=.7, off=(-.8, .4))
        ax2 = blank_ax(fig, (0.66, 0.2, 0.32, 0.5), xr=(0, 6), yr=(0, 6))
        if k == 1:
            ax2.text(0, 4.6, "R =", fontsize=26, va="center"); cells(ax2, R, 1.6, 5.0, fs=26)
            ax2.text(0, 2.6, f"R x = {V['Rx']}", fontsize=24, color=S.GREEN); ax2.text(0, 1.6, f"‖Rx‖ = 5 = ‖x‖", fontsize=22, color=S.MUTED)
        if k == 3:
            ax2.text(0, 4.6, "A =", fontsize=26, va="center"); cells(ax2, A, 1.6, 5.0, fs=26)
            ax2.text(0, 2.6, f"A x = {V['Ax']}", fontsize=24, color=S.GREEN)
            ax2.text(0, 1.6, f"A(x + x′) = Ax + Ax′ = {V['Asum']}", fontsize=19, color=S.MUTED)
    return Fig("fig-p2-01-linear-map", "A linear map moves the whole grid at once", caps, draw,
               alt=f"A square grid rotated 90 degrees sends x to {V['Rx']}; a curved warp is marked not linear; matrix A shears the grid and sends x to {V['Ax']}.",
               caption="Linear maps keep grid lines straight, parallel and evenly spaced. That is what lets a matrix describe them.")

def f_matmul():
    caps = ["Two maps: first R (rotate), then A", f"Entry (2, 1) of AR: row 2 of A times column 1 of R = 1·0 + 2·1 = {V['AR21']}",
            f"All four entries: AR = {V['AR']}", f"Check on x: (AR)x = {V['ARx']}, and A(Rx) = {V['ARx']} too",
            f"Order matters: RA = {V['RA']} is a different map"]
    def draw(fig, k):
        ax = blank_ax(fig, xr=(0, 20), yr=(0, 10))
        ax.text(1.2, 8.9, "A", fontsize=26, ha="center", color=S.MUTED); ax.text(5.6, 8.9, "R", fontsize=26, ha="center", color=S.MUTED); ax.text(10.6, 8.9, "AR", fontsize=26, ha="center", color=S.MUTED)
        litA = {(1, 0), (1, 1)} if k == 1 else set(); litR = {(0, 0), (1, 0)} if k == 1 else set()
        cells(ax, A, 0.6, 7.8, cw=1.2, ch=1.1, fs=30, lit=litA); ax.text(3.3, 7.25, "·", fontsize=40, ha="center", va="center")
        cells(ax, R, 5.0, 7.8, cw=1.2, ch=1.1, fs=30, lit=litR, tint="blue"); ax.text(7.6, 7.25, "=", fontsize=34, ha="center", va="center")
        if k == 1:
            prod = [["", ""], [str(int(C['AR21'])), ""]]
            cells(ax, prod, 10.0, 7.8, cw=1.2, ch=1.1, fs=30, lit={(1, 0)}, tint="green")
            ax.text(0.2, 4.6, "row 2 of A:  [1, 2]      column 1 of R:  [0, 1]", fontsize=24)
            ax.text(0.2, 3.5, f"1·0 + 2·1 = {V['AR21']}", fontsize=30, color=S.GREEN, fontweight="bold")
        elif k >= 2:
            cells(ax, C['AR'], 10.0, 7.8, cw=1.2, ch=1.1, fs=30, lit={(1, 0)} if k == 2 else set(), tint="green")
        if k == 3:
            ax.text(0.2, 4.6, "Route A: combine first", fontsize=22, color=S.BLUE, fontweight="bold"); ax.text(0.2, 3.7, f"(AR) x = {V['AR']}·(3, 4) = {V['ARx']}", fontsize=22)
            ax.text(0.2, 2.5, "Route B: one map at a time", fontsize=22, color=S.PURPLE, fontweight="bold"); ax.text(0.2, 1.6, f"R x = {V['Rx']},  then  A(Rx) = {V['ARx']}", fontsize=22)
            ax.text(14.5, 3.0, "same answer", fontsize=26, color=S.GREEN, fontweight="bold", ha="center", bbox=dict(fc=S.TINT["green"], ec="none", boxstyle="round,pad=0.4"))
        if k == 4:
            ax.text(14.3, 8.9, "RA", fontsize=26, ha="center", color=S.MUTED); cells(ax, C['RA'], 13.8, 7.8, cw=1.2, ch=1.1, fs=30, tint="red", lit={(0, 0), (0, 1), (1, 0), (1, 1)})
            ax.text(0.2, 3.6, "AR = rotate, then apply A.   RA = apply A, then rotate.", fontsize=24)
            ax.text(0.2, 2.6, "The product is composition, so the order is the order of the steps.", fontsize=22, color=S.MUTED)
    return Fig("fig-p2-02-matrix-product", "A matrix product is one map after another", caps, draw,
               alt=f"Matrix A times R: row 2 of A and column 1 of R give entry {V['AR21']}; the product is {V['AR']}; both routes send x to {V['ARx']}.",
               caption=f"(AR)x and A(Rx) both give {V['ARx']}. Matrix multiplication is defined so that this always holds.")

def f_det():
    caps = ["The unit square: area 1", f"After A: a parallelogram with area {V['detA']} = det A",
            "Tempting: det A = 0 means 'nothing happened'", "Actually det = 0 flattens the square onto a line: area 0, information lost",
            f"A flip: det = {V['detF']}. Area kept, orientation reversed (the F reads backwards)"]
    def draw(fig, k):
        ax = main_ax(fig, (0.04, 0.08, 0.6, 0.74)); plane(ax, (-1.5, 4.5), (-1.5, 4.5), labels=False)
        M = [np.eye(2), A, SING, SING, FL][k]
        sq = np.array([[0, 1, 1, 0, 0], [0, 0, 1, 1, 0.]]); im = M@sq
        if k in (1, 4): ax.fill(sq[0], sq[1], color=S.TINT["gray"], zorder=1)
        ax.fill(im[0], im[1], color=S.TINT["amber"] if k != 3 else S.TINT["red"], zorder=2); ax.plot(im[0], im[1], color=S.AMBER if k != 3 else S.RED, lw=3, zorder=3)
        Fsh = np.array([[0.25, 0.25, 0.75], [0.15, 0.85, 0.85]]); Fm = np.array([[0.25, 0.55], [0.5, 0.5]])
        if k in (0, 4):
            ff = M@Fsh; fm = M@Fm
            ax.plot(ff[0], ff[1], color=S.INK, lw=4, zorder=4); ax.plot(fm[0], fm[1], color=S.INK, lw=4, zorder=4)
        if k == 2: wrongbox(fig, 0.62, 0.55, "\"det 0 = no change\"", "no change is the identity, det 1", w=0.36)
        ax2 = blank_ax(fig, (0.64, 0.2, 0.34, 0.5), xr=(0, 6), yr=(0, 6))
        Ms = [np.eye(2), A, SING, SING, FL][k]; nm = ["I", "A", "S", "S", "F"][k]
        ax2.text(0, 4.6, f"{nm} =", fontsize=26, va="center"); cells(ax2, Ms, 1.6, 5.0, fs=26)
        d = round(np.linalg.det(Ms)); ad = f"{Ms[0,0]:g}·{Ms[1,1]:g} − {Ms[0,1]:g}·{Ms[1,0]:g} = {d:g}".replace("-", "−")
        if k != 2: ax2.text(0, 2.5, f"ad − bc = {ad}", fontsize=22, color=S.GREEN if d > 0 else S.RED)
    return Fig("fig-p2-03-determinant", "The determinant is the area factor", caps, draw,
               alt=f"The unit square maps to a parallelogram of area {V['detA']} under A, collapses to a line under a singular matrix, and is mirrored by a flip with determinant {V['detF']}.",
               caption=f"det A = {V['detA']}: every area triples. A negative determinant also mirrors the picture.")

def f_eigen():
    angs = [10, 45, 75, 135]
    caps = ["Feed A a unit arrow and draw where it lands", "Most arrows get turned as well as stretched",
            f"At 45°, A only stretches: A(1, 1) = 3·(1, 1). Eigenvalue {V['lam1']}",
            f"At 135°, A(1, −1) = 1·(1, −1). Eigenvalue {V['lam0']}", f"x = (3, 4) is not an eigenvector: Ax = {V['Ax']} points elsewhere"]
    def draw(fig, k):
        ax = main_ax(fig, (0.04, 0.08, 0.6, 0.74)); plane(ax, (-3.5, 3.5), (-1.5, 3.5) if k < 4 else (-1.5, 3.5), labels=False)
        t = np.linspace(0, 2*np.pi, 300); ax.plot(np.cos(t), np.sin(t), color=S.GRID, lw=2)
        show = {0: [10], 1: [10, 75], 2: [10, 75, 45], 3: [10, 75, 45, 135], 4: []}[k]
        for a in show:
            v = np.array([np.cos(np.radians(a)), np.sin(np.radians(a))]); Av = A@v
            eig = a in (45, 135)
            arrow(ax, (0, 0), v, S.BLUE, lw=3)
            arrow(ax, (0, 0), Av, S.GREEN if eig else S.GRAY, lw=3 if not eig else 4, alpha=1 if eig else .7)
            if eig: ax.plot([-3.5*v[0], 3.5*v[0]], [-3.5*v[1], 3.5*v[1]], color=S.TINT["green"], lw=8, zorder=0)
        if k == 4:
            xs_ = x/5*1.2; arrow(ax, (0, 0), xs_*1, S.AMBER, label="x (scaled)", lpos=1.3, off=(-.6, .3))
            Ax_ = (A@x)/np.linalg.norm(A@x)*3.2; arrow(ax, (0, 0), Ax_, S.GREEN, label="Ax direction", lpos=.9, off=(1.2, -.2))
            ax.plot([0, 3.5*x[0]/5], [0, 3.5*x[1]/5], color=S.AMBER, lw=1.5, ls="--")
        ax2 = blank_ax(fig, (0.64, 0.2, 0.34, 0.5), xr=(0, 6), yr=(0, 6))
        if k >= 2: ax2.text(0, 4.8, f"A(1, 1) = (3, 3) = {V['lam1']}·(1, 1)", fontsize=22, color=S.GREEN)
        if k >= 3: ax2.text(0, 3.8, f"A(1, −1) = (1, −1) = {V['lam0']}·(1, −1)", fontsize=22, color=S.GREEN)
        if k >= 4: ax2.text(0, 2.5, f"Ax = {V['Ax']}:  10/3 ≠ 11/4", fontsize=22, color=S.AMBER); ax2.text(0, 1.6, "not a multiple of (3, 4)", fontsize=20, color=S.MUTED)
    return Fig("fig-p2-04-eigen", "Some arrows only stretch", caps, draw,
               alt=f"Unit arrows and their images under A. Only the directions (1, 1) and (1, −1) keep their line, scaled by {V['lam1']} and {V['lam0']}.",
               caption=f"A has eigenvalues {V['lam1']} and {V['lam0']}, along (1, 1) and (1, −1). Every other direction is turned.")

def f_svd():
    U, Sg, Vt = C['U'], C['S'], C['Vt']
    caps = [f"Take the unit circle and B = {V['B']}", "Step 1, Vᵀ: rotate (the circle looks the same; watch the two marked axes)",
            f"Step 2, Σ: stretch the axes by {V['S1']} and {V['S2']}. The circle becomes an ellipse",
            "Step 3, U: rotate the ellipse into place. This is exactly B applied to the circle",
            "A linear map can never turn a circle into a square"]
    def draw(fig, k):
        ax = main_ax(fig, (0.04, 0.08, 0.6, 0.74)); plane(ax, (-7.5, 7.5), (-7.5, 7.5), step=1, labels=False)
        t = np.linspace(0, 2*np.pi, 400); c = np.vstack([np.cos(t), np.sin(t)])
        M = [np.eye(2), Vt, np.diag(Sg)@Vt, U@np.diag(Sg)@Vt, U@np.diag(Sg)@Vt][k]
        e = M@c; ax.fill(e[0], e[1], color=S.TINT["blue"]); ax.plot(e[0], e[1], color=S.BLUE, lw=3)
        v1, v2 = Vt[0], Vt[1]
        for vv, col in ((v1, S.AMBER), (v2, S.PURPLE)):
            arrow(ax, (0, 0), M@vv, col, lw=4)
        if k == 4:
            ax.plot([-3, 3, 3, -3, -3], [-3, -3, 3, 3, -3], color=S.RED, lw=3, ls="--"); cross(ax, -3, -3, 3, 3)
            chk = B@c; ax.plot(chk[0], chk[1], color=S.GREEN, lw=1.5, ls=":")
        ax2 = blank_ax(fig, (0.64, 0.2, 0.34, 0.5), xr=(0, 6), yr=(0, 6))
        ax2.text(0, 5.2, "B = U Σ Vᵀ", fontsize=28, fontweight="bold")
        ax2.text(0, 4.1, f"singular values {V['S1']}, {V['S2']}", fontsize=22)
        ax2.text(0, 3.2, "= the ellipse's semi-axes", fontsize=20, color=S.MUTED)
        ax2.text(0, 2.0, f"area factor {V['S1']} × {V['S2']} = {V['detB']} = |det B|", fontsize=20, color=S.GREEN)
    return Fig("fig-p2-05-svd", "Every matrix is rotate, stretch, rotate", caps, draw,
               alt=f"The unit circle is rotated, stretched into an ellipse with semi-axes {V['S1']} and {V['S2']}, then rotated again; the result matches B applied to the circle. A square is crossed out.",
               caption=f"The SVD splits B into a rotation, a stretch by {V['S1']} and {V['S2']}, and a second rotation.")

FIGS = [roadmap(1), f_linear(), f_matmul(), f_det(), f_eigen(), f_svd()]
