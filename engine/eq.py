"""Equation layout: mathtext pieces plus bracket matrices, rendered to GIF (Medium) and SVG (pages)."""
import io, re, matplotlib.pyplot as plt
from PIL import Image
from . import style as S
PX = S.DPI/72.0

def _ext(r, t): return t.get_window_extent(renderer=r)

def layout(fig, tokens, x0, y0, fs=34, color=S.INK):
    r = fig.canvas.get_renderer(); cx = x0; u = fs*PX
    Wp, Hp = fig.get_figwidth()*fig.dpi, fig.get_figheight()*fig.dpi
    T = fig.transFigure; fx = lambda v: v/Wp; fy = lambda v: v/Hp           # u = 1 em in pixels
    axis = y0 + 0.25*u                                           # math axis (centre of "=")
    for tok in tokens:
        if isinstance(tok, str):
            t = fig.text(fx(cx), fy(y0), tok, fontsize=fs, color=color, va="baseline", ha="left", transform=T)
            cx = _ext(r, t).x1 + 0.12*u
        else:
            kind, rows = tok
            if kind == "vec": rows = [[v] for v in rows]
            efs = fs*0.88; n = len(rows); m = len(rows[0])
            cells = [[fig.text(0, 0, f"${c}$", fontsize=efs, color=color, ha="center", va="center", transform=T) for c in row] for row in rows]
            cw = [max(_ext(r, cells[i][j]).width for i in range(n)) for j in range(m)]
            pitch = 1.3*u; gap = 0.75*u; pad = 0.28*u
            totw = sum(cw) + gap*(m-1); half = (n*pitch)/2
            lb = cx + 0.1*u; bx = lb + pad
            for i, row in enumerate(cells):
                xx = bx; yc = axis + (n-1)/2*pitch - i*pitch
                for j, c in enumerate(row):
                    c.set_position((fx(xx + cw[j]/2), fy(yc))); xx += cw[j] + gap
            rb = bx + totw + pad; yt, yb = axis + half, axis - half; tick = 0.18*u
            for xs, s in ((lb, 1), (rb, -1)):
                fig.lines.append(plt.Line2D([fx(v) for v in (xs+s*tick, xs, xs, xs+s*tick)], [fy(v) for v in (yt, yt, yb, yb)], color=color, lw=2.2, transform=T, solid_joinstyle="miter"))
            cx = rb + 0.25*u
    return cx

FH = 5.0
def render(tokens, fs=34):
    fig = plt.figure(figsize=(S.W_PX*2/S.DPI, FH), dpi=S.DPI)
    layout(fig, tokens, 40, FH*S.DPI/2, fs)
    return fig

def bbox(fig):
    r = fig.canvas.get_renderer(); xs=[]; ys=[]
    for t in fig.texts:
        e=t.get_window_extent(renderer=r); xs+= [e.x0,e.x1]; ys+=[e.y0,e.y1]
    for l in fig.lines:
        xd,yd=l.get_data(); W=fig.get_figwidth()*fig.dpi; H=fig.get_figheight()*fig.dpi; xs+=[v*W for v in xd]; ys+=[v*H for v in yd]
    return min(xs),min(ys),max(xs),max(ys)

def to_gif(tokens, path, fs=34):
    fig = render(tokens, fs)
    buf = io.BytesIO(); fig.savefig(buf, format="png", dpi=S.DPI); x0,y0,x1,y1 = bbox(fig); Hp = fig.get_figheight()*S.DPI; plt.close(fig)
    im = Image.open(buf).convert("RGB").crop((int(x0)-14, int(Hp-y1)-14, int(x1)+14, int(Hp-y0)+14))
    if im.width > S.W_PX - 60: im = im.resize((S.W_PX-60, int(im.height*(S.W_PX-60)/im.width)), Image.LANCZOS)
    H = max(im.height + 40, 180)
    canvas = Image.new("RGB", (S.W_PX, H), S.PAPER); canvas.paste(im, ((S.W_PX-im.width)//2, (H-im.height)//2))
    canvas.quantize(colors=48, method=Image.Quantize.MEDIANCUT).save(path, optimize=True)
    return canvas.size

def to_svg(tokens, fs=34):
    fig = render(tokens, fs)
    buf = io.StringIO(); fig.savefig(buf, format="svg", transparent=True); x0,y0,x1,y1 = bbox(fig); Hp = fig.get_figheight()*S.DPI; plt.close(fig)
    s = buf.getvalue(); s = s[s.index("<svg"):]
    s = s.replace(S.INK, "currentColor")
    s = re.sub(r'<metadata>.*?</metadata>', '', s, flags=re.S)
    s = re.sub(r'<style type="text/css">.*?</style>', '', s, flags=re.S)
    s = re.sub(r'\s(width|height)="[^"]*pt"', '', s, count=2)
    k = 0.72; vb = (x0*k-6, (Hp-y1)*k-8, (x1-x0)*k+12, (y1-y0)*k+16)
    s = re.sub(r'viewBox="[^"]*"', 'viewBox="%.1f %.1f %.1f %.1f"' % vb, s, count=1)
    s = s.replace("<svg ", f'<svg class="eqsvg" role="img" style="width:{vb[2]*1.15:.0f}px" ', 1)
    return s
