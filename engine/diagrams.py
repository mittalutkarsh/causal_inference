"""Explainer diagrams in the edge preset (tokens in edge_style.py, rules in docs/diagram-style.md).

A Diagram is a drop-in for engine.Fig: same fid/title/caps/alt/caption, so make_figs and frames.save turn it into a
GIF. draw(ax, k) paints build step k on a 1400 x 900 canvas (x right, y DOWN, units = px at 1400 wide). The verdict
card is added automatically as the last frame, so every diagram ends on its conclusion.

    from engine.diagrams import Diagram, card, container, node, lanes, flow_arrow, formula_card, comparison
"""
import io, re
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Circle, Wedge, FancyArrow, FancyArrowPatch, Polygon
from matplotlib.text import Text
from PIL import Image
from . import edge_style as E
from .config import GIF_W, SERIES

PX = GIF_W / E.CANVAS_W                       # real pixels per canvas unit
MIN_UNITS = E.SIZE["min"] / PX                # smallest allowed font size in canvas units (22 real px)
PT = 72 / 100                                 # canvas units -> points (the figure is 14 in wide = 1400 units)


def _size(size):
    s = E.SIZE[size] if isinstance(size, str) else size
    if s < MIN_UNITS - 1e-9: raise ValueError(f"text size {s} px is below the {E.SIZE['min']} px minimum")
    return s


def _round(x, y, w, h, r):
    return FancyBboxPatch((x + r, y + r), max(w - 2 * r, 0.01), max(h - 2 * r, 0.01), boxstyle=f"round,pad={r}")


# ---------------------------------------------------------------- text
def text(ax, x, y, s, size="label", color=E.INK, ha="center", va="center", bold=False, italic=False, z=6):
    """Text with **bold** keywords inside a sentence and \\n line breaks; maths via $...$ (Computer Modern)."""
    fs = _size(size); lines = s.split("\n"); lh = fs * 1.28
    y0 = y - (len(lines) - 1) * lh / 2 if va == "center" else y
    for i, line in enumerate(lines):
        _rich_line(ax, x, y0 + i * lh, line, fs, color, ha, va if len(lines) == 1 else "center", bold, italic, z)


def _rich_line(ax, x, y, line, fs, color, ha, va, bold, italic, z):
    parts = [p for p in re.split(r"(\*\*[^*]+\*\*)", line) if p]
    style = "italic" if italic else "normal"
    if len(parts) == 1:
        p = parts[0]; b = bold or p.startswith("**")
        ax.text(x, y, p.strip("*") if p.startswith("**") else p, fontsize=fs * PT, color=color, ha=ha, va=va,
                fontweight="bold" if b else "normal", fontstyle=style, fontfamily=E.SANS, zorder=z)
        return
    r = ax.figure.canvas.get_renderer(); arts = []
    for p in parts:
        b = bold or p.startswith("**")
        t = ax.text(0, y, p.strip("*") if p.startswith("**") else p, fontsize=fs * PT, color=color, ha="left", va=va,
                    fontweight="bold" if b else "normal", fontstyle=style, fontfamily=E.SANS, zorder=z)
        arts.append((t, t.get_window_extent(r).width / PX))
    total = sum(w for _, w in arts); cx = x - {"left": 0, "center": total / 2, "right": total}[ha]
    for t, w in arts: t.set_x(cx); cx += w


# ---------------------------------------------------------------- shapes
def card(ax, x, y, w, h, fill=E.PANEL, edge=None, r=E.R_PANEL, lw=E.LW["outline"], z=1):
    """Flat rounded panel, no outline by default (the grey card of p9, p19, p30)."""
    p = _round(x, y, w, h, r); p.set(fc=fill, ec=edge or "none", lw=lw, zorder=z); ax.add_patch(p); return (x, y, w, h)


def container(ax, x, y, w, h, tint="ice", dashed=False, title=None, title_color=E.INK, r=None, z=1):
    """Rounded tinted container with a thin darker outline; dashed=True draws a black dashed grouping region (p8, p90)."""
    if dashed:
        p = _round(x, y, w, h, r if r is not None else 40)
        p.set(fc="none", ec=E.LINE["group"], lw=E.LW["group"], ls=(0, (5, 4)), zorder=z)
    else:
        fc = E.TINT.get(tint, tint)
        p = _round(x, y, w, h, r if r is not None else min(E.R_BOX * h, 24))
        p.set(fc=fc, ec=E.darker(fc, 0.62), lw=E.LW["outline"], zorder=z)
    ax.add_patch(p)
    if title: text(ax, x + w / 2, y + 30, title, size="small", color=title_color, z=z + 1)
    return (x, y, w, h)


def box(ax, x, y, w, h, label=None, fill="yellow", size="label", z=3, bold=False):
    """Small rounded process box (filled, thin darker outline) with a centred label."""
    fc = E.FILL.get(fill, E.TINT.get(fill, fill))
    p = _round(x, y, w, h, E.R_BOX * h); p.set(fc=fc, ec=E.darker(fc, 0.6), lw=E.LW["outline"], zorder=z); ax.add_patch(p)
    if label: text(ax, x + w / 2, y + h / 2, label, size=size, z=z + 1, bold=bold)
    return (x, y, w, h)


def node(ax, cx, cy, r=26, color="sky", kind="solid", color2="pink", label=None, size="small", label_color=E.INK, z=4):
    """Circle node: solid, split (left/right halves, two colours) or ring; thin darker outline."""
    c1 = E.FILL.get(color, color); c2 = E.FILL.get(color2, color2)
    if kind == "split":
        ax.add_patch(Wedge((cx, cy), r, 90, 270, fc=c1, ec="none", zorder=z))
        ax.add_patch(Wedge((cx, cy), r, 270, 90, fc=c2, ec="none", zorder=z))
        ax.add_patch(Circle((cx, cy), r, fc="none", ec=E.darker(c1, 0.55), lw=E.LW["outline"], zorder=z + 0.1))
    else:
        ax.add_patch(Circle((cx, cy), r, fc=(E.WHITE if kind == "ring" else c1), ec=E.darker(c1, 0.55) if kind != "ring" else c1,
                            lw=E.LW["outline"] if kind != "ring" else 5, zorder=z))
    if label is not None: text(ax, cx, cy, str(label), size=size, color=label_color, bold=True, z=z + 1)


def lane(ax, x, y, w, h, header=None, bar=1.0, bar_color="orange", tint="ice", mark=None, mark_label=None, bar_w=0.34,
         horizontal=False):
    """Lane: tinted, thin lavender outline (p8). Vertical: blue header above, narrow bar inside, split mark measured from the top.
    horizontal=True: header to the left, bar along the lane (bar=0 for none), split mark measured from the left. Marks are 0..1."""
    p = _round(x, y, w, h, min(22, min(w, h) * 0.18)); p.set(fc=E.TINT.get(tint, tint), ec=E.LINE["lane"], lw=E.LW["lane"], zorder=1)
    ax.add_patch(p); fc = E.FILL.get(bar_color, bar_color)
    if horizontal:
        if header: text(ax, x - 18, y + h / 2, header, size="small", color=E.LINE["header"], ha="right")
        if bar:
            bh = h * bar_w; ax.add_patch(plt.Rectangle((x + 18, y + (h - bh) / 2), (w - 36) * bar, bh, fc=fc, ec="none", zorder=2))
        if mark is not None:
            mx = x + 18 + (w - 36) * mark; ax.plot([mx, mx], [y + 6, y + h - 6], color=E.LINE["data"], lw=3.5, zorder=3)
            if mark_label: text(ax, mx, y - 22, mark_label, size="small", color=E.LINE["data"], bold=True, z=4)
        return (x, y, w, h)
    if header: text(ax, x + w / 2, y - 26, header, size="label", color=E.LINE["header"])
    if bar:
        bw = w * bar_w; top = y + 18 + (h - 36) * (1 - bar)
        ax.add_patch(plt.Rectangle((x + (w - bw) / 2, top), bw, y + h - 18 - top, fc=fc, ec="none", zorder=2))
    if mark is not None:
        my = y + 18 + (h - 36) * mark
        ax.plot([x + 8, x + w - 8], [my, my], color=E.LINE["data"], lw=3.5, zorder=3)
        if mark_label: text(ax, x + w / 2, my + 30, mark_label, size="small", color=E.LINE["data"], bold=True, z=4)
    return (x, y, w, h)


def lanes(ax, n, x, y, w, h, gap=40, headers=None, horizontal=False, **kw):
    """n equal lanes inside (x, y, w, h): side by side, or stacked when horizontal=True. Per-lane lists allowed (mark=[...])."""
    out = []
    size = ((h if horizontal else w) - gap * (n - 1)) / n
    for i in range(n):
        one = {k: (v[i] if isinstance(v, (list, tuple)) else v) for k, v in kw.items()}
        rect = (x, y + i * (size + gap), w, size) if horizontal else (x + i * (size + gap), y, size, h)
        out.append(lane(ax, *rect, header=headers[i] if headers else None, horizontal=horizontal, **one))
    return out


def highlight_box(ax, x, y, w, h, label=None, label_pos="below"):
    """Red-orange dashed rectangle that marks the chosen thing (p9 'chosen split'), label in bold red-orange."""
    ax.add_patch(plt.Rectangle((x, y), w, h, fc="none", ec=E.LINE["highlight"], lw=E.LW["highlight"], ls=(0, (5, 3)), zorder=7))
    if label: text(ax, x + w / 2, y + h + 26 if label_pos == "below" else y - 26, label, size="small", color=E.LINE["highlight"], bold=True, z=8)


def flow_arrow(ax, pts, kind="flow", label=None, label_at=0.5, label_offset=(0, -22), size="small"):
    """Polyline arrow through pts, head at the end. kind: flow (solid blue), data (dotted red), black, green (dashed), thick (orange block)."""
    if kind == "thick":
        (x0, y0), (x1, y1) = pts[0], pts[-1]
        ax.add_patch(FancyArrow(x0, y0, x1 - x0, y1 - y0, width=E.LW["thick"], head_width=E.LW["thick"] * 2.6,
                                head_length=26, length_includes_head=True, fc=E.LINE["thick"], ec="none", zorder=5))
        color = E.LINE["thick"]
    else:
        color, ls, lw = {"flow": (E.LINE["flow"], "-", E.LW["flow"]), "data": (E.LINE["data"], (0, (1.2, 1.2)), E.LW["data"]),
                         "black": (E.INK, "-", 2.4), "green": (E.LINE["green"], (0, (4, 3)), 3.2)}[kind]
        xs, ys = zip(*pts)
        if len(pts) > 2: ax.plot(xs[:-1], ys[:-1], color=color, lw=lw, ls=ls, zorder=5, solid_capstyle="butt")
        ax.add_patch(FancyArrowPatch(pts[-2], pts[-1], arrowstyle="-|>,head_length=10,head_width=6", color=color, lw=lw,
                                     linestyle=ls, zorder=5, shrinkA=0, shrinkB=0))
    if label:
        i = min(int(label_at * (len(pts) - 1)), len(pts) - 2)
        mx = (pts[i][0] + pts[i + 1][0]) / 2 + label_offset[0]; my = (pts[i][1] + pts[i + 1][1]) / 2 + label_offset[1]
        text(ax, mx, my, label, size=size, color=E.INK if kind in ("flow", "black", "thick") else color)


def range_arrow(ax, x, y0, y1, color=None):
    """Thick double-headed vertical arrow showing a range or a change (p9)."""
    c = color or E.LINE["range"]
    ax.add_patch(FancyArrowPatch((x, y0), (x, y1), arrowstyle="<|-|>,head_length=14,head_width=9", color=c,
                                 lw=E.LW["range"] * 0.6, zorder=5, shrinkA=0, shrinkB=0))


def formula_card(ax, x, y, w, h, math, sentence=None, title=None, framed=False, math_size=40):
    """Grey card: optional sentence (with **bold**), then the formula large in Computer Modern (p9); framed adds the blue frame (p14)."""
    card(ax, x, y, w, h, edge=E.LINE["formula"] if framed else None, lw=2.2)
    if title: text(ax, x + w / 2, y + 30, title, size="small", bold=True)
    my = y + h / 2 + (h * 0.18 if sentence else 0)
    if sentence: text(ax, x + w / 2, y + h * 0.30 + (12 if title else 0), sentence, size="label")
    ax.text(x + w / 2, my, math, fontsize=_size(math_size) * PT, ha="center", va="center", zorder=6, color=E.INK)


def comparison(ax, titles, x=50, y=128, w=1300, h=612, divider=True, gap=70):
    """Side-by-side layout: a bold title per side and a thin vertical divider. Returns the two content rects."""
    half = (w - gap) / 2
    for i, t in enumerate(titles):
        text(ax, x + i * (half + gap) + 8, y + 22, t, size="heading", bold=True, ha="left")
    if divider:
        ax.plot([x + half + gap / 2] * 2, [y, y + h], color=E.DIVIDER, lw=E.LW["divider"], zorder=1)
    return (x, y + 60, half, h - 60), (x + half + gap, y + 60, half, h - 60)


def verdict(ax, conclusion, lead=None, x=50, y=760, w=1300, h=118):
    """Bottom verdict card: grey outline, an optional lead line in black, then '=> conclusion' in bold red-orange (p9)."""
    p = _round(x, y, w, h, 14); p.set(fc=E.WHITE, ec=E.VERDICT_EDGE, lw=2, zorder=8); ax.add_patch(p)
    if lead:
        text(ax, x + w / 2, y + h * 0.31, lead, size="label", z=9)
        text(ax, x + w / 2, y + h * 0.71, "=> " + conclusion, size="label", color=E.LINE["highlight"], bold=True, z=9)
    else:
        text(ax, x + w / 2, y + h / 2, "=> " + conclusion, size="heading", color=E.LINE["highlight"], bold=True, z=9)


def inset(ax, x, y, w, h, xlim, ylim, xlabel=None, ylabel=None):
    """Flat chart area placed in canvas units: no top/right spines, black axes, ticks at the 22-px minimum."""
    W, H = E.CANVAS_W, E.CANVAS_H
    a = ax.figure.add_axes((x / W, 1 - (y + h) / H, w / W, h / H)); a.set_xlim(*xlim); a.set_ylim(*ylim)
    for k in ("top", "right"): a.spines[k].set_visible(False)
    for k in ("left", "bottom"): a.spines[k].set_color(E.INK); a.spines[k].set_linewidth(1.4)
    a.set_facecolor("none"); a.tick_params(labelsize=_size("min") * PT, colors=E.INK, length=4)
    for lab in a.get_xticklabels() + a.get_yticklabels(): lab.set_fontfamily(E.SANS)
    if xlabel: a.set_xlabel(xlabel, fontsize=_size("small") * PT, fontfamily=E.SANS)
    if ylabel: a.set_ylabel(ylabel, fontsize=_size("small") * PT, fontfamily=E.SANS)
    return a


def watermark(ax, label=None):
    """Series name in brand-blue italic, top right. Our own series name only."""
    if label: text(ax, E.CANVAS_W - 40, 24, label, size="small", color=E.BRAND, italic=True, ha="right")


# ---------------------------------------------------------------- the figure
class Diagram:
    """Fig-compatible explainer diagram. caps: one caption per build step; the verdict frame is appended."""
    style = "edge"

    def __init__(self, fid, title, caps, draw, alt, caption, verdict, verdict_lead=None, hold=None, watermark=True):
        if not alt or len(alt.strip()) < 30: raise ValueError(f"{fid}: alt text is required (30+ characters describing the figure)")
        if not verdict: raise ValueError(f"{fid}: every explainer diagram ends with a verdict card")
        self.fid, self.title, self.draw, self.alt, self.caption = fid, title, draw, alt, caption
        self.build_caps = list(caps); self.caps = list(caps) + ["Verdict"]
        self.verdict, self.verdict_lead, self.mark = verdict, verdict_lead, watermark
        self.hold = hold or [1800] * len(caps) + [3800]

    def canvas(self):
        fig = plt.figure(figsize=(14, E.CANVAS_H / 100), dpi=GIF_W / 14, facecolor=E.WHITE)
        ax = fig.add_axes((0, 0, 1, 1)); ax.set_xlim(0, E.CANVAS_W); ax.set_ylim(E.CANVAS_H, 0); ax.axis("off")
        return fig, ax

    def render_frames(self):
        frames = []
        for k in range(len(self.caps)):
            fig, ax = self.canvas()
            text(ax, 50, 58, self.title, size="title", bold=True, ha="left")     # watermark sits above, on its own line
            n = len(self.caps)
            text(ax, 52, 104, f"{k + 1}/{n} · {self.caps[k]}", size="small", color=E.MUTED, ha="left")
            if self.mark: watermark(ax, SERIES)
            self.draw(ax, min(k, len(self.build_caps) - 1))
            if k == n - 1: verdict(ax, self.verdict, self.verdict_lead)
            self._check_text(fig)
            buf = io.BytesIO(); fig.savefig(buf, format="png", dpi=GIF_W / 14, facecolor=E.WHITE); plt.close(fig)
            frames.append(Image.open(buf).convert("RGB"))
        return frames

    def _check_text(self, fig):
        small = [(t.get_text()[:30], round(t.get_fontsize() / PT * PX, 1)) for t in fig.findobj(Text)
                 if t.get_text().strip() and t.get_fontsize() / PT * PX < E.SIZE["min"] - 0.01]
        if small: raise ValueError(f"{self.fid}: labels under {E.SIZE['min']} px: {small}")
