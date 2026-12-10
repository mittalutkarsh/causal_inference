"""The hook, the business case and the end-to-end process, from meta.CASE and meta.ARCH.

ARCH = dict(title, h, groups, nodes, edges, scenarios, where). Coordinates are px in a 1200-wide space.
  groups     [dict(label, x, y, w, h)]                dashed containers
  nodes      [dict(id, label, sub, x, y, w=190, h=62)] x, y = top-left
  edges      [dict(a, b, label="", dash=False, via=[(x, y)], lx=0, ly=0)]
  scenarios  [dict(name, steps=[dict(on=[node ids], edges=["a>b"], note)])]
  where      {section id: [node ids]}                 the box each section lights ("You are here")
CASE = dict(question, decision, trap=[paragraphs])
Text may hold {placeholders} from data.V. Renders: the site's stepper (SVG, Step / Play all, scenario tabs),
a small map per section, and a GIF for Medium (one frame per scenario step) through frames.save."""
import html, io, json, textwrap
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle
from PIL import Image
from . import style as S

W = 1200

def _v(t):
    from data import V
    return t.format_map(V) if "{" in t else t

def _nodes(A): return {n["id"]: {"w": 190, "h": 62, "sub": "", **n} for n in A["nodes"]}

def _clip(n, p, q):
    """Point where the segment from inside box n (at p) toward q leaves the box."""
    cx, cy = p; dx, dy = q[0] - cx, q[1] - cy
    if dx == dy == 0: return p
    t = min([abs(n["w"] / 2 / dx) if dx else 9e9, abs(n["h"] / 2 / dy) if dy else 9e9])
    return (cx + dx * t, cy + dy * t)

def path(A, e):
    N = _nodes(A); a, b = N[e["a"]], N[e["b"]]
    ca, cb = (a["x"] + a["w"] / 2, a["y"] + a["h"] / 2), (b["x"] + b["w"] / 2, b["y"] + b["h"] / 2)
    via = [tuple(p) for p in e.get("via", [])]
    pts = [_clip(a, ca, via[0] if via else cb)] + via + [_clip(b, cb, via[-1] if via else ca)]
    i = len(pts) // 2; m = ((pts[i - 1][0] + pts[i][0]) / 2 + e.get("lx", 0), (pts[i - 1][1] + pts[i][1]) / 2 + e.get("ly", 0))
    return pts, m

eid = lambda e: f'{e["a"]}>{e["b"]}'
def fit(text, w, fs, mono=False):
    """Largest font size (spec px) <= fs that keeps text inside a box of width w."""
    return min(fs, (w - 18) / (max(len(text), 1) * (0.6 if mono else 0.53)))

# ---------- site ----------
def svg(A, uid, here=(), mini=False):
    N = _nodes(A); H = A["h"]; o = [f'<svg class="archsvg{" mini" if mini else ""}" viewBox="0 0 {W} {H}" role="img" aria-label="{html.escape(_v(A["title"]))}">']
    o.append("<defs>" + "".join(f'<marker id="{uid}-{k}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
                                f'<path d="M0 0L10 5L0 10z" class="mk-{k}"/></marker>' for k in ("0", "on", "done")) + "</defs>")
    for g in A.get("groups", []):
        o.append(f'<g class="ag"><rect x="{g["x"]}" y="{g["y"]}" width="{g["w"]}" height="{g["h"]}" rx="8"/>'
                 f'<text x="{g["x"] + 12}" y="{g["y"] + 20}">{html.escape(_v(g["label"]))}</text></g>')
    for e in A["edges"]:
        pts, m = path(A, e)
        d = "M" + " L".join(f"{x:.0f} {y:.0f}" for x, y in pts)
        t = _v(e.get("label", "")); tw = len(t) * 0.6 * 11.5 + 10   # a card-coloured plate under the label hides the line
        lab = "" if mini or not t else (f'<rect class="lb" x="{m[0] - tw / 2:.0f}" y="{m[1] - 12:.0f}" width="{tw:.0f}" height="17" rx="3"/>'
                                        f'<text x="{m[0]:.0f}" y="{m[1]:.0f}">{html.escape(t)}</text>')
        o.append(f'<g class="ae{" dash" if e.get("dash") else ""}" data-id="{eid(e)}"><path d="{d}" marker-end="url(#{uid}-0)"/>{lab}</g>')
    for n in N.values():
        cls = "an" + (" here" if n["id"] in here else "")
        sub = "" if mini or not n["sub"] else (f'<text class="sub" x="{n["x"] + n["w"] / 2:.0f}" y="{n["y"] + n["h"] / 2 + 17:.0f}" '
                                               f'style="font-size:{fit(_v(n["sub"]), n["w"], 11.5, True):.1f}px">{html.escape(_v(n["sub"]))}</text>')
        ly = n["y"] + n["h"] / 2 + (-4 if sub else 6)
        o.append(f'<g class="{cls}" data-id="{n["id"]}"><rect x="{n["x"]}" y="{n["y"]}" width="{n["w"]}" height="{n["h"]}" rx="7"/>'
                 f'<text x="{n["x"] + n["w"] / 2:.0f}" y="{ly:.0f}" style="font-size:{fit(_v(n["label"]), n["w"], 15):.1f}px">{html.escape(_v(n["label"]))}</text>{sub}</g>')
    return "".join(o) + "</svg>"

# The business case, in the order a decision-maker reads it; the question comes last, stated precisely.
BRIEF = [("who", "Who is asking"), ("decision", "The decision"), ("worth", "What it's worth"), ("metric", "How it is measured"),
         ("data", "What data there is"), ("question", "The question, precisely")]

def case_html(C, fmt):
    trap = "".join(f"<p>{fmt(t)}</p>" for t in C.get("trap", []))
    rows = "".join(f'<div class="br{" q" if k == "question" else ""}"><dt>{lab}</dt><dd>{fmt(C[k])}</dd></div>' for k, lab in BRIEF if C.get(k))
    return (f'<div class="case"><div class="kick">The business case</div><dl class="brief">{rows}</dl>'
            + (f'<div class="trap"><div class="kick">Why the obvious analysis fails</div>{trap}</div>' if trap else "") + "</div>")

# ---------- hook, punch and question type (CASE.hook / punch / stakes / kind / also / rung) ----------
# Our own one-line examples; the article's own question replaces the example in its lit column.
TYPES = [("predict", "Prediction", "What will happen?", "Will this order be returned?"),
         ("effect", "Effect", "What did X do, or what will it do?", "Did the redesign raise sign-ups?"),
         ("target", "Targeting", "Who responds most to X?", "Which members should get the discount?"),
         ("cause", "Root cause", "What is causing Y?", "Why did support tickets double?")]
RUNGS = [("seeing", "1 · Seeing", "what goes with what"), ("doing", "2 · Doing", "what happens if we act"),
         ("imagining", "3 · Imagining", "what would have happened")]
RUNG_SRC = "Rungs: Judea Pearl's Ladder of Causation (The Book of Why)."
HOOK_KEYS = ("hook", "stakes", "punch", "kind", "rung")

def qtypes(C):
    """[(key, name, question, text, level)] with level 2 = this article, 1 = also covered, 0 = not this article."""
    also = C.get("also", {})
    return [(k, n, q, _v(C["kind_note"]) if k == C["kind"] else _v(also[k]) if k in also else ex, 2 if k == C["kind"] else 1 if k in also else 0)
            for k, n, q, ex in TYPES]

def hook_html(C, fmt):
    cols = "".join(f'<div class="qc l{lv}"><b>{html.escape(n)}</b><span>{html.escape(q)}</span><i>{html.escape(t)}</i></div>' for _, n, q, t, lv in qtypes(C))
    rungs = "".join(f'<div class="rg{" on" if k == C["rung"] else ""}"><b>{html.escape(n)}</b><span>{html.escape(d)}</span></div>' for k, n, d in RUNGS)
    return (f'<div class="hook"><blockquote class="claim">{fmt(C["hook"])}</blockquote>'
            f'<p class="stakes">{fmt(C["stakes"])}</p><p class="punch">{fmt(C["punch"])}</p></div>'
            f'<div class="qtype"><div class="kick">What kind of question this is</div><div class="qcols">{cols}</div>'
            f'<div class="rungs">{rungs}</div><div class="qsrc">{html.escape(RUNG_SRC)}</div></div>')

def validate_openers(sections):
    """Every section opens with a short scene before its equation (CLAUDE.md, Rules)."""
    return [f"section {s['id']}: no opener" for s in sections if not s.get("opener")]

def validate_case(C):
    """The opening every article needs: hook, stakes, punch, a known question type and rung."""
    if not C: return []
    bad = [f"CASE['{k}'] missing" for k in HOOK_KEYS + tuple(k for k, _ in BRIEF) if not C.get(k)]
    keys = [t[0] for t in TYPES]
    if C.get("kind") and C["kind"] not in keys: bad.append(f"CASE['kind'] = {C['kind']!r}, not one of {keys}")
    if C.get("kind") and not C.get("kind_note"): bad.append("CASE['kind_note'] missing: the article's own question for its type")
    bad += [f"CASE['also'] key {k!r} is not a question type" for k in C.get("also", {}) if k not in keys]
    if C.get("rung") and C["rung"] not in [r[0] for r in RUNGS]: bad.append(f"CASE['rung'] = {C['rung']!r}, not one of {[r[0] for r in RUNGS]}")
    return bad

class QuestionFig:
    """The question-type card as a one-frame image for Medium (fig-question-type)."""
    def __init__(self, C, fid="fig-question-type"):
        self.C, self.fid, self.title = C, fid, "What kind of question this is"
        self.caps = [self.title]; self.hold = [4000]; self.style = "house"
        q = qtypes(C); lit = [t for t in q if t[4] == 2][0]; also = [t for t in q if t[4] == 1]
        rung = [r for r in RUNGS if r[0] == C["rung"]][0]
        self.caption = (f"Four kinds of data question. This article answers {lit[1].lower()}" + (f", with {', '.join(t[1].lower() for t in also)} on the side" if also else "")
                        + f", on the {rung[1].split(' · ')[1].lower()} rung of Pearl's Ladder of Causation.")
        self.alt = ("Four cards: " + "; ".join(f"{n}: {qq} ({t})" + (", this article" if lv == 2 else ", also covered" if lv == 1 else "") for _, n, qq, t, lv in q)
                    + ". Below, three rungs: seeing, doing, imagining; this article sits on " + rung[1].split(" · ")[1].lower() + ".")

    def render_frames(self):
        fig = plt.figure(figsize=(14, 6.6), dpi=S.DPI); FH = 660
        fig.text(40 / 1400, 1 - 42 / FH, self.title, fontsize=28, fontfamily=S.SERIF, fontweight="bold", color=S.INK, va="center")
        ax = fig.add_axes((0, 0, 1, 1)); ax.set_xlim(0, 1400); ax.set_ylim(FH, 0); ax.axis("off")
        for j, (_, n, q, t, lv) in enumerate(qtypes(self.C)):
            x = 40 + j * 335; fc, ec, ls = ((S.TINT["amber"], S.AMBER, "-") if lv == 2 else (S.PAPER, S.AMBER, (0, (5, 3))) if lv == 1 else ("white", S.GRID, "-"))
            ax.add_patch(FancyBboxPatch((x, 92), 315, 300, boxstyle="round,pad=0,rounding_size=10", fc=fc, ec=ec, lw=3 if lv else 1.6, ls=ls))
            ax.text(x + 20, 128, n, fontsize=22, fontweight="bold", color=S.INK if lv else S.MUTED, va="center")
            if lv: ax.text(x + 295, 128, "this article" if lv == 2 else "also", fontsize=14, color=S.AMBER, ha="right", va="center", fontweight="bold")
            for li, l in enumerate(textwrap.wrap(q, 22)): ax.text(x + 20, 178 + li * 30, l, fontsize=18, color=S.INK if lv else S.MUTED, va="center")
            for li, l in enumerate(textwrap.wrap(t, 30)[:4]): ax.text(x + 20, 270 + li * 28, l, fontsize=16, style="italic", color=S.INK if lv else S.MUTED, va="center")
        for j, (k, n, d) in enumerate(RUNGS):
            x = 40 + j * 447; on = k == self.C["rung"]
            ax.add_patch(FancyBboxPatch((x, 430), 427, 110, boxstyle="round,pad=0,rounding_size=10", fc=S.TINT["blue"] if on else "white", ec=S.BLUE if on else S.GRID, lw=3 if on else 1.6))
            ax.text(x + 20, 468, n, fontsize=21, fontweight="bold", color=S.INK if on else S.MUTED, va="center")
            ax.text(x + 20, 508, d, fontsize=17, color=S.INK if on else S.MUTED, va="center")
        ax.text(40, 590, RUNG_SRC, fontsize=15, color=S.MUTED, va="center")
        buf = io.BytesIO(); fig.savefig(buf, format="png", dpi=S.DPI); plt.close(fig)
        return [Image.open(buf).convert("RGB")]

def stepper(A, uid="arch"):
    sc = [dict(name=_v(s["name"]), steps=[dict(on=st.get("on", []), edges=st.get("edges", []), note=_v(st["note"])) for st in s["steps"]]) for s in A["scenarios"]]
    tabs = "".join(f'<button type="button" class="tab" aria-pressed="{"true" if i == 0 else "false"}">{html.escape(s["name"])}</button>' for i, s in enumerate(sc))
    return (f'<figure class="arch" id="{uid}" data-uid="{uid}" data-steps="{html.escape(json.dumps(sc, ensure_ascii=False))}" tabindex="0" aria-label="{html.escape(_v(A["title"]))}: step-through">'
            f'<div class="ah"><span class="kick">{html.escape(_v(A["title"]))}</span><div class="tabs">{tabs}</div></div>'
            f'<div class="asvg">{svg(A, uid)}</div><div class="anote" aria-live="polite">Press Step to walk this scenario one move at a time.</div>'
            '<div class="actl"><button type="button" class="aback">← Back</button><button type="button" class="astep">Step ▶</button>'
            '<button type="button" class="aplay">Play all</button><span class="acount"></span>'
            '<span class="alegend"><i class="lg on"></i>this step <i class="lg done"></i>already passed <i class="lg"></i>not used here</span></div></figure>')

def mini(A, sid, here):
    names = ", ".join(_v(n["label"]) for n in A["nodes"] if n["id"] in here)
    return f'<div class="amini"><div class="kick">You are here · {html.escape(names)}</div>{svg(A, f"m-{sid}", here=here, mini=True)}</div>'

# ---------- Medium GIF ----------
class ArchFig:
    """frames.save() renders objects with render_frames(); one frame per scenario step."""
    def __init__(self, A, fid="fig-arch-process"):
        self.A, self.fid = A, fid; self.title = _v(A["title"])
        self.steps = [(s, k, st) for s in A["scenarios"] for k, st in enumerate(s["steps"])]
        self.caps = [f'{_v(s["name"])} {k + 1}/{len(s["steps"])}: {_v(st["note"])}' for s, k, st in self.steps]
        last = {id(s["steps"][-1]) for s in A["scenarios"]}
        self.hold = [5000 if id(st) in last else 2600 for _, _, st in self.steps]
        self.caption = "The process, end to end. Each frame lights the step being taken; green boxes were already passed, white boxes are not on this path."
        self.alt = (f"Process diagram: {self.title}. Boxes: " + "; ".join(_v(n["label"]) + (f" ({_v(n['sub'])})" if n.get("sub") else "") for n in A["nodes"]) + ". "
                    + " ".join(f'{_v(s["name"])}: ' + " → ".join(_v(st["note"]).rstrip(".") for st in s["steps"]) + "." for s in A["scenarios"]))

    def render_frames(self):
        A = self.A; N = _nodes(A); H = A["h"]; sc = 1320 / W; top = 150; FH = int(top + H * sc + 70); out = []
        for j, (s, k, st) in enumerate(self.steps):
            done_n = {i for p in s["steps"][:k] for i in p.get("on", [])}; done_e = {i for p in s["steps"][:k] for i in p.get("edges", [])}
            on_n, on_e = set(st.get("on", [])), set(st.get("edges", []))
            fig = plt.figure(figsize=(14, FH / 100), dpi=S.DPI)
            fig.text(40 / 1400, 1 - 40 / FH, self.title, fontsize=27, fontfamily=S.SERIF, fontweight="bold", color=S.INK, va="center")
            for li, l in enumerate(textwrap.wrap(self.caps[j], 96)[:2]):
                fig.text(40 / 1400, 1 - (88 + li * 34) / FH, l, fontsize=21, color=S.INK, va="center")
            ax = fig.add_axes((40 / 1400, 70 / FH, 1320 / 1400, H * sc / FH)); ax.set_xlim(0, W); ax.set_ylim(H, 0); ax.axis("off")
            for g in A.get("groups", []):
                ax.add_patch(FancyBboxPatch((g["x"], g["y"]), g["w"], g["h"], boxstyle="round,pad=0,rounding_size=8", fc="none", ec=S.GRID, lw=1.6, ls=(0, (4, 3))))
                ax.text(g["x"] + 12, g["y"] + 18, _v(g["label"]), fontsize=12, color=S.MUTED, family="DejaVu Sans Mono", va="center")
            for e in A["edges"]:
                pts, m = path(A, e); c = S.RED if eid(e) in on_e else S.GREEN if eid(e) in done_e else S.GRAY
                xs, ys = zip(*pts); ax.plot(xs, ys, color=c, lw=2.6 if c != S.GRAY else 1.6, ls="--" if e.get("dash") else "-", zorder=2)
                ax.annotate("", xy=pts[-1], xytext=pts[-2], arrowprops=dict(arrowstyle="-|>,head_length=0.7,head_width=0.35", color=c, lw=0, shrinkA=0, shrinkB=0), zorder=3)
                if e.get("label"):
                    ax.text(m[0], m[1], _v(e["label"]), fontsize=13, color=S.INK if c != S.GRAY else S.MUTED, family="DejaVu Sans Mono", ha="center", va="center", zorder=4,
                            bbox=dict(boxstyle="round,pad=0.15", fc=S.PAPER, ec="none"))
            for n in N.values():
                on, dn = n["id"] in on_n, n["id"] in done_n
                fc, ec, lw = (S.TINT["red"], S.RED, 3) if on else (S.TINT["green"], S.GREEN, 2.4) if dn else ("white", S.GRID, 1.6)
                ax.add_patch(FancyBboxPatch((n["x"], n["y"]), n["w"], n["h"], boxstyle="round,pad=0,rounding_size=7", fc=fc, ec=ec, lw=lw, zorder=5))
                cy = n["y"] + n["h"] / 2
                pt = 1.1 * 0.72
                ax.text(n["x"] + n["w"] / 2, cy - (9 if n["sub"] else 0), _v(n["label"]), fontsize=fit(_v(n["label"]), n["w"], 21) * pt, ha="center", va="center", color=S.INK, zorder=6, fontweight="bold" if on else "normal")
                if n["sub"]: ax.text(n["x"] + n["w"] / 2, cy + 15, _v(n["sub"]), fontsize=fit(_v(n["sub"]), n["w"], 15, True) * pt, ha="center", va="center", color=S.MUTED, family="DejaVu Sans Mono", zorder=6)
            for xi, (lab, fc, ec) in enumerate((("this step", S.TINT["red"], S.RED), ("already passed", S.TINT["green"], S.GREEN), ("not used here", "white", S.GRID))):
                x0 = 40 + xi * 230
                fig.patches.append(Rectangle((x0 / 1400, 26 / FH), 22 / 1400, 22 / FH, transform=fig.transFigure, fc=fc, ec=ec, lw=2))
                fig.text((x0 + 32) / 1400, 37 / FH, lab, fontsize=17, color=S.MUTED, va="center")
            buf = io.BytesIO(); fig.savefig(buf, format="png", dpi=S.DPI); plt.close(fig)
            out.append(Image.open(buf).convert("RGB"))
        return out

def validate(A, section_ids):
    """Problems with the spec: unknown ids, sections without a box, scenario steps naming nothing."""
    N = _nodes(A); E = {eid(e) for e in A["edges"]}; bad = []
    for e in A["edges"]:
        if e["a"] not in N or e["b"] not in N: bad.append(f"edge {eid(e)}: unknown node")
    for s in A["scenarios"]:
        for st in s["steps"]:
            bad += [f"{s['name']}: unknown node {i}" for i in st.get("on", []) if i not in N]
            bad += [f"{s['name']}: unknown edge {i}" for i in st.get("edges", []) if i not in E]
    for sid in section_ids:
        if sid not in A.get("where", {}): bad.append(f"section {sid}: no box in ARCH['where']")
        else: bad += [f"section {sid}: unknown node {i}" for i in A["where"][sid] if i not in N]
    return bad or layout(A)

def layout(A):
    """Diagram layout rules (ScholarForge SF-087): boxes inside the canvas and apart, no arrow behind a box it does not join."""
    N = _nodes(A); bad = []
    inside = lambda n, x, y, pad=2: n["x"] + pad < x < n["x"] + n["w"] - pad and n["y"] + pad < y < n["y"] + n["h"] - pad
    for i, n in N.items():
        if n["x"] < 0 or n["y"] < 0 or n["x"] + n["w"] > W or n["y"] + n["h"] > A["h"]: bad.append(f"box {i} leaves the {W}x{A['h']} canvas")
    ids = list(N)
    for j, i in enumerate(ids):
        for k in ids[j + 1:]:
            a, b = N[i], N[k]
            if a["x"] < b["x"] + b["w"] and b["x"] < a["x"] + a["w"] and a["y"] < b["y"] + b["h"] and b["y"] < a["y"] + a["h"]:
                bad.append(f"boxes {i} and {k} overlap")
    for e in A["edges"]:
        pts, _ = path(A, e)
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            n_ = max(int(max(abs(x1 - x0), abs(y1 - y0)) / 2), 1)
            hit = {i for i, n in N.items() if i not in (e["a"], e["b"])
                   and any(inside(n, x0 + (x1 - x0) * t / n_, y0 + (y1 - y0) * t / n_) for t in range(n_ + 1))}
            bad += [f"edge {eid(e)} runs behind box {i}: route it with via" for i in sorted(hit)]
    return bad
