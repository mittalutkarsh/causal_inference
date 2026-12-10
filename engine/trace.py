"""The worked example as a trace: the running example's real rows, step by step.

A section may carry trace=dict(title=..., steps=[step, ...]) instead of a text byhand. Each step:
  cap     one or two sentences ({placeholders} from data.V)
  cols    header labels; rows[i][0] is the row label (a cast name)
  rows    the table, built from data in article/ code, never typed
  hl      column indexes that are new in this step (amber)
  mark    [(row, col), ...] the cells the caption is about (green)
  src     {col: [cols]}: hovering a cell of col on the site lights those cells in the same row
  result  one line under the table
Rows named in meta.SPOTLIGHT are tinted in every table, so the reader can follow them through the series.
Renders: an animated GIF for Medium (one frame per step), a step-through table story for the site, and text for
the Medium markdown."""
import html, io, re, textwrap
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse
from PIL import Image
from . import style as S

NUM = lambda t: bool(re.fullmatch(r"[−-]?[\d.,]+", t))   # numbers right-aligned, words left

def _v(t):
    from data import V
    return t.format_map(V) if "{" in t else t

def _spot():
    import meta
    return set(getattr(meta, "SPOTLIGHT", []))

def _s(x):
    t = _v(x) if isinstance(x, str) else f"{x:g}"
    if re.fullmatch(r"[-−]0(\.0*)?", t): return t[1:]   # float noise (-1e-15) must not print as −0.00
    return "−" + t[1:] if re.fullmatch(r"-[\d.,]+", t) else t   # typographic minus on negative numbers

def text(tr):
    """Plain text for the Medium markdown and the number audit."""
    out = []
    for k, st in enumerate(tr["steps"], 1):
        rows = [[_s(c) for c in r] for r in st["rows"]]
        cols = [_s(c) for c in st["cols"]]
        w = [max(len(cols[j]), *(len(r[j]) for r in rows)) for j in range(len(cols))]
        line = lambda cells: "  ".join(str(c).ljust(w[j]) if j == 0 else str(c).rjust(w[j]) for j, c in enumerate(cells)).rstrip()
        out += [f"Step {k}: {_v(st['cap'])}", line(cols)] + [line(r) for r in rows]
        if st.get("result"): out.append("→ " + _v(st["result"]))
        out.append("")
    return "\n".join(out).rstrip()

def alt(tr):
    parts = [f"Step {k}: {_v(st['cap'])}" + (f" {_v(st['result'])}." if st.get("result") else "")
             for k, st in enumerate(tr["steps"], 1)]
    names = sorted({str(r[0]) for st in tr["steps"] for r in st["rows"]} & _spot())
    who = f" Rows for {', '.join(names)} are highlighted." if names else ""
    return f"Worked example, {_v(tr['title'])}, in {len(parts)} steps.{who} " + " ".join(parts)

def gif(tr, path):
    """One frame per step, all frames the same size; layout in px at the reference 100 dpi."""
    spot = _spot(); steps = tr["steps"]
    nrow = max(len(st["rows"]) for st in steps)
    caps = [textwrap.wrap(f"{k+1} · {_v(st['cap'])}", 80)[:3] for k, st in enumerate(steps)]
    fs = 26 if nrow <= 6 else 24; rh = fs * 2.0; top = 92 + 38 * max(map(len, caps)) + 24   # Medium shows it ~700 px wide: text stays >= 12 px
    H = int(top + rh * (nrow + 1) + 110); frames = []
    for k, st in enumerate(steps):
        fig = plt.figure(figsize=(14, H / 100), dpi=S.DPI)
        y = lambda px: 1 - px / H; x = lambda px: px / 1400
        fig.text(x(40), y(38), "Worked example · " + _v(tr["title"]), fontsize=27, fontfamily=S.SERIF, fontweight="bold", color=S.INK, va="center")
        for i in range(len(steps)):
            fig.patches.append(Ellipse((x(1360 - (len(steps) - 1 - i) * 30), y(38)), 18 / 1400, 18 / H, transform=fig.transFigure,
                                       color=S.AMBER if i == k else S.GRID))
        for j, l in enumerate(caps[k]): fig.text(x(40), y(92 + j * 38), l, fontsize=24, color=S.INK, va="center")
        cols, rows = [_s(c) for c in st["cols"]], [[_s(c) for c in r] for r in st["rows"]]
        cw = [max(len(str(cols[j])) * 0.68, *(len(r[j]) * 0.62 for r in rows)) * fs + 40 for j in range(len(cols))]   # headers are bold
        sc = min(1.0, 1320 / sum(cw)); cw = [c * sc for c in cw]
        x0 = 40; hl = set(st.get("hl", [])); mark = {tuple(m) for m in st.get("mark", [])}
        def cell(px, py, w, txt, fc, bold=False, color=S.INK, ha="right"):
            fig.patches.append(plt.Rectangle((x(px), y(py + rh)), w / 1400, rh / H, transform=fig.transFigure, fc=fc, ec=S.GRID, lw=1.2))
            tx = px + (12 if ha == "left" else w - 12)
            fig.text(x(tx), y(py + rh / 2), txt, fontsize=fs * sc, ha=ha, va="center", color=color, fontweight="bold" if bold else "normal")
        px = x0
        for j, c in enumerate(cols):
            right = j > 0 and all(NUM(r[j]) for r in rows)
            cell(px, top, cw[j], str(c), S.TINT["amber"] if j in hl else S.TINT["gray"], bold=True, color=S.MUTED, ha="right" if right else "left"); px += cw[j]
        for i, r in enumerate(rows):
            px = x0; sp = str(r[0]) in spot
            for j, c in enumerate(r):
                fc = S.TINT["green"] if (i, j) in mark else S.TINT["amber"] if j in hl else S.TINT["blue"] if sp else S.PAPER
                cell(px, top + rh * (i + 1), cw[j], c, fc, bold=sp and j == 0 or (i, j) in mark,
                     color=S.BLUE if sp and j == 0 else S.INK, ha="right" if j > 0 and NUM(c) else "left"); px += cw[j]
        if st.get("result"):
            fig.text(x(40), y(top + rh * (len(rows) + 1) + 52), "→ " + _v(st["result"]), fontsize=26, fontweight="bold", color=S.INK, va="center")
        buf = io.BytesIO(); fig.savefig(buf, format="png", dpi=S.DPI, facecolor=S.PAPER); plt.close(fig)
        frames.append(Image.open(buf).convert("RGB"))
    strip = Image.new("RGB", (frames[0].width, frames[0].height * len(frames)))
    for i, f in enumerate(frames): strip.paste(f, (0, i * f.height))
    pal = strip.quantize(colors=64, method=Image.Quantize.MEDIANCUT)
    q = [f.quantize(palette=pal, dither=Image.Dither.NONE) for f in frames]
    hold = [4500] * (len(q) - 1) + [7000]   # tables need reading time; Medium loops the GIF
    q[0].save(path, save_all=True, append_images=q[1:], duration=hold, loop=0, optimize=True, disposal=1)
    return frames[0].size

def story_html(tr, fmt):
    """Site version: the same steps as a step-through of real tables; hover or focus a computed cell to light its inputs."""
    spot = _spot(); steps = tr["steps"]; fr = []
    for k, st in enumerate(steps):
        hl = set(st.get("hl", [])); mark = {tuple(m) for m in st.get("mark", [])}; src = {int(a): b for a, b in st.get("src", {}).items()}
        th = "".join(f'<th{" class=new" if j in hl else ""}>{html.escape(_s(c))}</th>' for j, c in enumerate(st["cols"]))
        trs = []
        for i, r in enumerate(st["rows"]):
            tds = []
            for j, c in enumerate(r):
                cls = [n for n, on in (("mark", (i, j) in mark), ("new", j in hl), ("t", j > 0 and not NUM(_s(c)))) if on]
                at = f' data-src="{" ".join(map(str, src[j]))}" tabindex="0"' if j in src else ""
                tag = "th scope=row" if j == 0 else "td"
                tds.append(f'<{tag}{" class=" + chr(34) + " ".join(cls) + chr(34) if cls else ""}{at}>{html.escape(_s(c))}</{tag.split()[0]}>')
            trs.append(f'<tr{" class=spot" if str(r[0]) in spot else ""}>{"".join(tds)}</tr>')
        res = f'<div class="tres">→ {fmt(st["result"])}</div>' if st.get("result") else ""
        fr.append(f'<div class="frame"><div class="cap">{k+1} · {fmt(st["cap"])}</div><div class="tw"><table><tr>{th}</tr>{"".join(trs)}</table></div>{res}</div>')
    n = len(steps); dots = "".join("<span></span>" for _ in range(n))
    ctl = (f'<div class="ctl"><button type="button" class="prev" aria-label="Previous step">← Back</button><button type="button" class="next" aria-label="Next step">Next →</button>'
           f'<div class="dots" aria-hidden="true">{dots}</div><span class="count" aria-live="polite"></span><button type="button" class="all" aria-pressed="false">Show all steps</button></div>') if n > 1 else ""
    title = html.escape(_v(tr["title"]))
    return f'<div class="lab">Worked example · {title}</div><figure class="story trace" tabindex="0" aria-label="Worked example, {title}: step-through tables">{"".join(fr)}{ctl}</figure>'
