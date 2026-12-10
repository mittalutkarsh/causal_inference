"""3-D panels in the house style (practices from ScholarForge's figure engineering, §8A).

Use 3-D only when the third axis carries a quantity the result needs (a regression with two inputs, a loss over two
weights, a vector with three coordinates). Keep one camera for every frame of a figure, so a reader compares like with
like; pair the 3-D panel with a 2-D readout of the numbers; and point labels only at computed points."""
import numpy as np
from mpl_toolkits.mplot3d import proj3d
from . import style as S

def ax3d(fig, rect, xlabel, ylabel, zlabel, elev=20, azim=-60, box=(1, 1, 0.8), ortho=True, fs=18):
    """A styled 3-D axis. Orthographic by default: equal lengths look equal anywhere in the box."""
    ax = fig.add_axes(rect, projection="3d"); ax.set_facecolor(S.PAPER); ax.view_init(elev=elev, azim=azim)
    if ortho: ax.set_proj_type("ortho")
    ax.set_box_aspect(box)
    for a in (ax.xaxis, ax.yaxis, ax.zaxis):
        a.pane.set_facecolor(S.PAPER); a.pane.set_edgecolor(S.GRID); a._axinfo["grid"].update(color=S.GRID, linewidth=0.8)
    ax.set_xlabel(xlabel, fontsize=fs, labelpad=10); ax.set_ylabel(ylabel, fontsize=fs, labelpad=10); ax.set_zlabel(zlabel, fontsize=fs, labelpad=8)
    ax.tick_params(labelsize=fs - 5, colors=S.MUTED)
    return ax

def label3d(ax, xyz, text, off=(40, 30), color=S.INK, fs=18, arrow=True, box=True):
    """A callout whose arrow ends exactly on the 3-D point xyz (pass a computed point, never a placement by eye).
    Call after the axis limits and camera are final."""
    ax.figure.canvas.draw()
    x2, y2, _ = proj3d.proj_transform(*xyz, ax.get_proj())
    return ax.annotate(text, xy=(x2, y2), xytext=off, textcoords="offset points", fontsize=fs, color=color,
                       bbox=dict(boxstyle="round,pad=0.25", fc=S.PAPER, ec=color, lw=1) if box else None, zorder=20,
                       arrowprops=dict(arrowstyle="-|>", color=color, lw=1.6, shrinkA=2, shrinkB=4) if arrow else None)

def plane(ax, f, xr, yr, color=S.BLUE, alpha=0.18, n=12):
    """The surface z = f(x, y) over xr x yr, with a light wireframe so the slope reads in both directions."""
    X, Y = np.meshgrid(np.linspace(*xr, n), np.linspace(*yr, n)); Z = f(X, Y)
    ax.plot_surface(X, Y, Z, color=color, alpha=alpha, linewidth=0, shade=False)
    ax.plot_wireframe(X, Y, Z, color=color, alpha=0.35, linewidth=0.6, rstride=max(n // 4, 1), cstride=max(n // 4, 1))
    return Z

def stems(ax, x, y, z, zfit, color=S.MUTED, lw=1.6):
    """Residual stems from each point to the fitted surface."""
    for a, b, c, d in zip(x, y, z, zfit): ax.plot([a, a], [b, b], [c, d], color=color, lw=lw, ls=":")

def seg(ax, p, q, color, lw=4, ls="-", head=True):
    """A straight 3-D step from p to q; head=True draws an arrowhead at q."""
    if head: ax.quiver(*p, *np.subtract(q, p), color=color, lw=lw, linestyle=ls, arrow_length_ratio=0.18)
    else: ax.plot(*zip(p, q), color=color, lw=lw, ls=ls, zorder=10)
