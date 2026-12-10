"""Frame engine: a figure is a title, a list of captions and draw(fig, k). Renders GIF + PNG frames."""
import io, os, numpy as np, matplotlib.pyplot as plt
from PIL import Image
from . import style as S
FW, FH = 14, 9            # inches; 1400 x 900 px at gif.width 1400

class Fig:
    def __init__(self, fid, title, caps, draw, alt, caption, hold=None):
        self.fid, self.title, self.caps, self.draw, self.alt, self.caption = fid, title, caps, draw, alt, caption
        self.hold = hold or [1700]*(len(caps)-1) + [3200]

def header(fig, title, cap, k, n):
    fig.text(0.04, 0.945, title, fontsize=30, fontfamily=S.SERIF, fontweight="bold", color=S.INK, va="center")
    fig.text(0.04, 0.885, cap, fontsize=23, color=S.INK, va="center")
    if n > 1:
        for i in range(n):
            fig.patches.append(plt.Circle((0.96 - (n-1-i)*0.022, 0.945), 0.0065, transform=fig.transFigure,
                               color=S.AMBER if i == k else S.GRID, zorder=5))
    fig.lines.append(plt.Line2D([0.04, 0.96], [0.845, 0.845], transform=fig.transFigure, color=S.GRID, lw=1.5))

def render_frames(F):
    frames = []
    for k, cap in enumerate(F.caps):
        fig = plt.figure(figsize=(FW, FH), dpi=S.DPI)
        header(fig, F.title, f"{k+1} · {cap}" if len(F.caps) > 1 else cap, k, len(F.caps))
        F.draw(fig, k)
        buf = io.BytesIO(); fig.savefig(buf, format="png", dpi=S.DPI); plt.close(fig)
        frames.append(Image.open(buf).convert("RGB"))
    return frames

def save(F, outdir, thumbdir):
    frames = F.render_frames() if hasattr(F, "render_frames") else render_frames(F)   # diagrams.Diagram draws its own canvas
    # shared palette across frames keeps colours stable and files small
    strip = Image.new("RGB", (frames[0].width, frames[0].height*len(frames)))
    for i, f in enumerate(frames): strip.paste(f, (0, i*f.height))
    pal = strip.quantize(colors=96, method=Image.Quantize.MEDIANCUT)
    q = [f.quantize(palette=pal, dither=Image.Dither.NONE) for f in frames]
    path = os.path.join(outdir, f"{F.fid}.gif")
    q[0].save(path, save_all=True, append_images=q[1:], duration=F.hold, loop=0, optimize=True, disposal=1)
    thumbs = []
    for i, f in enumerate(frames):
        tp = os.path.join(thumbdir, f"{F.fid}-{i+1}.png")
        f.resize((1000, 643), Image.LANCZOS).quantize(colors=96, method=Image.Quantize.MEDIANCUT).save(tp, optimize=True)
        thumbs.append(tp)
    return path, frames, thumbs

# ---------- drawing helpers ----------
def main_ax(fig, rect=(0.07, 0.07, 0.86, 0.73), **kw):
    ax = fig.add_axes(rect, **kw); ax.set_facecolor(S.PAPER); return ax

def plane(ax, xr, yr, step=1, labels=True):
    ax.set_xlim(*xr); ax.set_ylim(*yr); ax.set_aspect("equal")
    for v in np.arange(np.ceil(xr[0]), xr[1]+1e-9, step): ax.axvline(v, color=S.GRID, lw=1, zorder=0)
    for v in np.arange(np.ceil(yr[0]), yr[1]+1e-9, step): ax.axhline(v, color=S.GRID, lw=1, zorder=0)
    ax.axhline(0, color=S.MUTED, lw=1.8, zorder=1); ax.axvline(0, color=S.MUTED, lw=1.8, zorder=1)
    for s in ax.spines.values(): s.set_visible(False)
    ax.tick_params(labelsize=17, length=0)
    if not labels: ax.set_xticks([]); ax.set_yticks([])

def arrow(ax, a, b, color, lw=4, label=None, lpos=0.55, off=(0, 0), fs=28, z=4, ls="-", alpha=1):
    a, b = np.asarray(a, float), np.asarray(b, float)
    ax.annotate("", xy=b, xytext=a, arrowprops=dict(arrowstyle="-|>,head_length=0.9,head_width=0.45", lw=lw,
                color=color, shrinkA=0, shrinkB=0, linestyle=ls, alpha=alpha), zorder=z)
    if label:
        m = a + lpos*(b-a)
        ax.text(m[0]+off[0], m[1]+off[1], label, color=color, fontsize=fs, ha="center", va="center", zorder=z+1,
                bbox=dict(boxstyle="round,pad=0.15", fc=S.PAPER, ec="none", alpha=0.85))

def dot(ax, p, color, label=None, off=(0.25, 0.25), fs=26, s=110, ha="left"):
    ax.scatter([p[0]], [p[1]], s=s, color=color, zorder=6)
    if label: ax.text(p[0]+off[0], p[1]+off[1], label, color=color, fontsize=fs, ha=ha, va="center", zorder=7)

def cross(ax, x0, y0, x1, y1, color=S.RED, lw=5):
    ax.plot([x0, x1], [y0, y1], color=color, lw=lw, zorder=9, solid_capstyle="round")
    ax.plot([x0, x1], [y1, y0], color=color, lw=lw, zorder=9, solid_capstyle="round")

def wrongbox(fig, x, y, text, sub=None, w=0.36, h=0.11):
    ax = fig.add_axes((x, y, w, h)); ax.axis("off"); ax.set_xlim(0, 1); ax.set_ylim(0, 1)
    ax.add_patch(plt.Rectangle((0, 0), 1, 1, fc=S.TINT["red"], ec=S.RED, lw=2))
    ax.text(0.05, 0.62 if sub else 0.5, text, fontsize=22, color=S.RED, va="center", fontweight="bold")
    if sub: ax.text(0.05, 0.25, sub, fontsize=18, color=S.INK, va="center")
    ax.plot([0.02, 0.98], [0.62 if sub else 0.5]*2, color=S.RED, lw=2.5)
    return ax

def note(fig, x, y, text, color=S.INK, fs=22, tint=None, ha="left", w=None):
    kw = dict(fontsize=fs, color=color, ha=ha, va="center", transform=fig.transFigure)
    if tint: kw["bbox"] = dict(boxstyle="round,pad=0.45", fc=S.TINT[tint], ec="none")
    fig.text(x, y, text, **kw)

def cells(ax, M, x, y, cw=0.9, ch=0.7, lit=None, fmt="{:g}", color=S.INK, fs=22, tint="amber", label=None, litcolor=None):
    """Draw a matrix/vector as a bracketed grid of cells in data coords. lit = set of (i,j)."""
    M = np.atleast_2d(np.asarray(M, dtype=object)); n, m = M.shape; lit = lit or set()
    for i in range(n):
        for j in range(m):
            cx, cy = x + j*cw, y - i*ch
            if (i, j) in lit:
                ax.add_patch(plt.Rectangle((cx-cw/2+0.04, cy-ch/2+0.04), cw-0.08, ch-0.08, fc=S.TINT[tint], ec="none", zorder=2))
            v = M[i, j]; s = v if isinstance(v, str) else fmt.format(v).replace("-", "−")
            ax.text(cx, cy, s, fontsize=fs, ha="center", va="center", color=litcolor if (i, j) in lit and litcolor else color, zorder=3)
    l, r_, t, b_ = x-cw/2, x+(m-.5)*cw, y+ch/2, y-(n-.5)*ch
    for xs, s in ((l, 1), (r_, -1)):
        ax.plot([xs+s*.12, xs, xs, xs+s*.12], [t, t, b_, b_], color=color, lw=2.2, zorder=3)
    if label: ax.text((l+r_)/2, t+0.35, label, fontsize=20, ha="center", color=S.MUTED)
    return (l, r_, t, b_)

def blank_ax(fig, rect=(0.04, 0.05, 0.92, 0.76), xr=(0, 16), yr=(0, 8)):
    ax = fig.add_axes(rect); ax.axis("off"); ax.set_xlim(*xr); ax.set_ylim(*yr); return ax
