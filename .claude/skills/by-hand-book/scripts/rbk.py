"""rbk: components for the "Personalized Recommendation at Scale" book pages.

Import from a chapter build script:
    import sys; sys.path.insert(0, ".claude/skills/by-hand-book/scripts")  # path from the repo root
    import rbk

Everything returns HTML strings, except Page (assembles + writes) and Mat (by-hand matrices).
Numbers come in as Python data; never type numbers into HTML by hand.
Inline text helpers accept a tiny markup: **bold**, `code`, $tex$ (inline KaTeX).
"""
from __future__ import annotations
import base64, html, json, math, os, re, shutil
from dataclasses import dataclass, field

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(os.path.dirname(HERE), "assets")
ROLES = ("user", "item", "ctx", "param", "score", "plain")
ROLE_INK = {"user": "#2457C5", "item": "#B5650B", "ctx": "#1D7A50", "param": "#B23A6B", "score": "#5A3FC0", "plain": "#1B2433"}
ROLE_TINT = {"user": "#E4ECFB", "item": "#FBEBD6", "ctx": "#DDF2E6", "param": "#FAE3EC", "score": "#ECE8FA", "plain": "#FFFFFF"}
INK, INK2, RULE, HL, PICK, PICK_INK, WRONG = "#1B2433", "#4A5568", "#D5DBE5", "#FFE45C", "#BDEBCF", "#14603D", "#C62828"
SERIF = "Source Serif 4, Georgia, serif"
MONO = "JetBrains Mono, Menlo, monospace"

esc = lambda s: html.escape(str(s), quote=True)


def load_universe(path=None):
    path = path or os.path.join(ASSETS, "universe.json")
    with open(path) as f:
        return json.load(f)


def t(s: str) -> str:
    """Escape plain text, then apply **bold**, `code`, $tex$."""
    s = esc(s)
    s = re.sub(r"\$(.+?)\$", lambda m: f'<span class="tx" data-tex="{m.group(1)}">{m.group(1)}</span>', s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"`(.+?)`", r"<code>\1</code>", s)
    return s


def num(x, dp=2):
    """Integers (Python or NumPy) print without decimals; 12.0 prints as 12; other floats to dp places."""
    import numbers
    if isinstance(x, numbers.Integral) or (isinstance(x, numbers.Real) and float(x).is_integer() and abs(x) < 1e15):
        return f"{int(x)}"
    out = f"{float(x):.{dp}f}"
    return out[1:] if out.startswith("-") and float(out) == 0 else out


def sci(n: int | float) -> str:
    """400000000 -> '4 × 10⁸'. Exact for clean powers, 2 sig figs otherwise."""
    if n == 0:
        return "0"
    e = int(math.floor(math.log10(abs(n))))
    m = n / 10 ** e
    sup = str(e).translate(str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹"))
    ms = f"{m:.0f}" if abs(m - round(m)) < 1e-9 else f"{m:.2g}"
    return f"{ms} × 10{sup}" if e >= 4 else f"{n:,}"


# ------------------------------------------------------------------ text-width helpers (SVG)
def tw(s, fs, mono=False):
    return len(str(s)) * fs * (0.61 if mono else 0.53)


def wrap(s, max_w, fs, mono=False):
    words, lines, cur = str(s).split(), [], ""
    for w in words:
        cand = (cur + " " + w).strip()
        if tw(cand, fs, mono) <= max_w or not cur:
            cur = cand
        else:
            lines.append(cur); cur = w
    if cur:
        lines.append(cur)
    return lines


def svg(w, h, body, label=""):
    return (f'<svg viewBox="0 0 {w:.0f} {h:.0f}" width="{w:.0f}" role="img" aria-label="{esc(label)}" '
            f'xmlns="http://www.w3.org/2000/svg" font-family="{SERIF}">{body}</svg>')


def text(x, y, s, fs=14, anchor="middle", fill=INK, weight=400, mono=False, extra=""):
    fam = f' font-family="{MONO}"' if mono else ""
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{fs}" text-anchor="{anchor}" fill="{fill}" '
            f'font-weight="{weight}"{fam} {extra}>{esc(s)}</text>')


def mtext(x, y, lines, fs=14, lh=1.25, **kw):
    out, y0 = [], y - (len(lines) - 1) * fs * lh / 2
    for i, ln in enumerate(lines):
        out.append(text(x, y0 + i * fs * lh, ln, fs=fs, **kw))
    return "".join(out)


_marker_n = [0]


def arrow_def():
    """Returns (defs_html, marker_id). Ids are unique per SVG so pages never get duplicate ids."""
    _marker_n[0] += 1
    mid = f"ah{_marker_n[0]}"
    return (f'<defs><marker id="{mid}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
            f'orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{INK}"/></marker></defs>'), mid


# ------------------------------------------------------------------ page-level blocks
def equation(tex: str, note: str = "") -> str:
    n = f'<span class="eq-note">{t(note)}</span>' if note else ""
    return f'<div class="eq add" role="math"><span class="eq-raw" data-tex="{esc(tex)}">{esc(tex)}</span>{n}</div>'


def idea(s: str) -> str:
    return f'<p class="idea add">{t(s)}</p>'


def p(s: str) -> str:
    """An added prose paragraph (short!)."""
    return f'<p class="add">{t(s)}</p>'


def outcomes(items) -> str:
    li = "".join(f"<li>{t(x)}</li>" for x in items)
    return f'<div class="outcomes add"><b>In this chapter</b><ul>{li}</ul></div>'


def orig(blocks) -> str:
    """Render source blocks verbatim. Consecutive list items become one <ul>."""
    blocks = [b for b in blocks if not b.get("dropped")]
    out, i = [], 0
    while i < len(blocks):
        b = blocks[i]
        if b["type"] == "li":
            items = []
            while i < len(blocks) and blocks[i]["type"] == "li":
                bb = blocks[i]
                items.append(f'<li class="orig" data-src="{bb["id"]}">{bb["html"]}</li>')
                i += 1
            out.append(f'<ul class="orig-list">{"".join(items)}</ul>')
            continue
        if b["type"] == "para":
            out.append(f'<p class="orig" data-src="{b["id"]}">{b["html"]}</p>')
        elif b["type"] == "heading":
            out.append(f'<h3 class="orig" data-src="{b["id"]}">{b["html"]}</h3>')
        elif b["type"] == "figure":
            out.append(figure(b))
        elif b["type"] == "table":
            rows = "".join("<tr>" + "".join(f"<td>{esc(c)}</td>" for c in r) + "</tr>" for r in b["rows"])
            out.append(f'<table class="orig cheat" data-src="{b["id"]}">{rows}</table>')
        i += 1
    return "".join(out)


def figure(b, alts=None) -> str:
    imgs = [im for im in b["images"] if not im.get("excluded")]
    alts = alts or [""] * len(imgs)
    # justified rows: every image in a row gets the same height (flex-grow = aspect ratio)
    n_img = len(imgs)
    per_row = 2 if n_img == 4 else (n_img if n_img <= 3 else 3)
    rows_html = []
    for r0 in range(0, n_img, per_row):
        row = []
        for im, a in list(zip(imgs, alts))[r0:r0 + per_row]:
            ar = im["web_width"] / im["web_height"]
            still = f' data-still="{esc(im["still"])}"' if im.get("still") else ""
            # no link to the image file: a book page does not point readers at files; the print exporter reads data-orig
            row.append(f'<span class="figlink" style="flex:{ar:.3f} 1 0">'
                       f'<img src="{esc(im["src"])}" data-orig="{esc(im["original"])}" width="{im["web_width"]}" height="{im["web_height"]}" loading="lazy" alt="{esc(a)}"{still}></span>')
        rows_html.append(f'<div class="imgrow">{"".join(row)}</div>')
    cells = "".join(rows_html)
    cap = b.get("caption")
    if cap and cap.get("text", "").strip():
        capt = (f'<figcaption><span class="figno add">Figure {b.get("fig", "")}.</span>'
                f'<span class="orig" data-src="{b["id"]}-cap">{cap["html"]}</span></figcaption>')
    elif b.get("added_caption"):
        capt = f'<figcaption><span class="figno add">Figure {b.get("fig", "")}.</span> <span class="add">{t(b["added_caption"])}</span></figcaption>'
    else:
        capt = ""
    n = "n1" if len(imgs) == 1 else "nm"
    return f'<figure class="src-fig {n}" data-src="{b["id"]}" id="fig{b.get("fig", "")}">' \
           f'<div class="imgs">{cells}</div>{capt}</figure>'


# ------------------------------------------------------------------ stories
@dataclass
class Frame:
    pic: str
    text: str | list
    ask: str | None = None


def frame(pic, text_, ask=None) -> Frame:
    return Frame(pic, text_, ask)


def story(sid: str, title: str, frames: list[Frame]) -> str:
    assert 1 <= len(frames) <= 10, "stories are 4-9 frames (1-10 hard limit)"
    lis = []
    for k, f in enumerate(frames, 1):
        sents = f.text if isinstance(f.text, list) else [f.text]
        ps = "".join(f"<p>{t(s)}</p>" for s in sents)
        ask = f'<aside class="ask"><b>Ask yourself:</b> {t(f.ask)}</aside>' if f.ask else ""
        lis.append(f'<li class="frame" data-i="{k}"><div class="fno">{k} / {len(frames)}</div>'
                   f'<div class="pic">{f.pic}</div><div class="cap">{ps}{ask}</div></li>')
    return (f'<div class="story add" id="{sid}" tabindex="0" aria-label="Step-through: {esc(title)}">'
            f'<div class="story-head"><span class="kind">See it</span><span class="st">{t(title)}</span>'
            f'<label><input type="checkbox" class="showall"> Show all steps</label></div>'
            f'<ol class="frames">{"".join(lis)}</ol>'
            f'<div class="story-nav"><button type="button" class="prev">← Back</button><span class="dots"></span>'
            f'<button type="button" class="next">Next step →</button></div></div>')


# ------------------------------------------------------------------ by hand
_used_gids: set = set()


@dataclass
class Mat:
    gid: str
    data: list            # list of rows
    role: str = "plain"
    rows: list | None = None
    cols: list | None = None
    eq: str = ""          # label above, e.g. "u (Ana)" or "s = u Vᵀ"
    hl: set = field(default_factory=set)    # {(r,c)}
    top: set = field(default_factory=set)
    src: dict = field(default_factory=dict) # {(r,c): [cell ids]}
    dp: int = 2

    def __post_init__(self):
        assert self.role in ROLES, self.role
        assert self.gid not in _used_gids, f"duplicate matrix id {self.gid}"
        _used_gids.add(self.gid)
        self.data = [list(r) for r in self.data]

    @property
    def shape(self):
        return len(self.data), len(self.data[0])

    def cid(self, r, c):
        return f"{self.gid}-{r}-{c}"

    def html(self) -> str:
        # A Mat may appear on the page once: reusing it duplicates its cell ids (breaks tracing and the audit).
        # Make a fresh copy with a new gid (e.g. a small factory function) for every additional appearance.
        assert not getattr(self, "_rendered", False), f"matrix '{self.gid}' rendered twice; create a copy with a new gid"
        self._rendered = True
        m, n = self.shape
        head = ""
        if self.cols:
            vert = n > 4 and max(len(str(c)) for c in self.cols) > 6   # long labels on wide matrices: rotate
            cls = ' class="vert"' if vert else ""
            head = "<tr>" + ("<th></th>" if self.rows else "") + "".join(f"<th{cls}><span>{esc(c)}</span></th>" for c in self.cols) + "</tr>"
        import numbers
        nums = [x for row in self.data for x in row if isinstance(x, numbers.Real) and not isinstance(x, bool)]
        mixed = any(not float(x).is_integer() for x in nums)   # any decimal -> every number shown with dp places
        body = []
        for r in range(m):
            tds = [f'<th class="rl">{esc(self.rows[r])}</th>'] if self.rows else []
            for c in range(n):
                v = self.data[r][c]
                cls = []
                if (r, c) in self.hl: cls.append("hl")
                if (r, c) in self.top: cls.append("top")
                if isinstance(v, (int, float)) and v < 0 and abs(v) >= 0.5 * 10 ** -self.dp: cls.append("neg")
                ds = f' data-src="{" ".join(self.src[(r, c)])}"' if (r, c) in self.src else ""
                vv = (f"{float(v):.{self.dp}f}" if mixed else num(v, self.dp)) if isinstance(v, (int, float)) else esc(v)
                if isinstance(v, (int, float)) and vv.startswith("-") and float(vv) == 0:
                    vv = vv[1:]                      # rounding can produce "-0.0"; show it as "0.0"
                tds.append(f'<td id="{self.cid(r, c)}" class="{" ".join(cls)}"{ds}>{vv}</td>')
            body.append("<tr>" + "".join(tds) + "</tr>")
        cap = f'<figcaption>{t(self.eq)} <span class="shape">{m}×{n}</span></figcaption>'
        dense = " dense" if self.cols and n > 4 and max(len(str(c)) for c in self.cols) > 6 else ""
        return f'<figure class="bh-block">{cap}<table class="mx {self.role}{dense}">{head}{"".join(body)}</table></figure>'


def mat(gid, data, role="plain", rows=None, cols=None, eq="", hl=(), top=(), dp=2) -> Mat:
    return Mat(gid, data, role, rows, cols, eq, set(hl), set(top), dp=dp)


def transpose(A: Mat, gid, eq="", role=None, trace=False) -> Mat:
    """trace=True links each cell back to A, so only use it when A is also shown on the page."""
    m, n = A.shape
    T = mat(gid, [[A.data[r][c] for r in range(m)] for c in range(n)], role or A.role, A.cols, A.rows, eq or f"{A.eq}ᵀ", dp=A.dp)
    if trace:
        for r in range(n):
            for c in range(m):
                T.src[(r, c)] = [A.cid(c, r)]
    return T


def matmul(A: Mat, B: Mat, gid, role="score", eq="", rows=None, cols=None, hl=(), top=()) -> Mat:
    m, k = A.shape; k2, n = B.shape
    assert k == k2, f"shape mismatch {A.shape} × {B.shape}"
    data = [[sum(A.data[i][x] * B.data[x][j] for x in range(k)) for j in range(n)] for i in range(m)]
    C = mat(gid, data, role, rows or A.rows, cols or B.cols, eq, hl, top, dp=max(A.dp, B.dp))
    for i in range(m):
        for j in range(n):
            C.src[(i, j)] = [A.cid(i, x) for x in range(k)] + [B.cid(x, j) for x in range(k)]
    return C


def hadamard(a: Mat, b: Mat, gid, role="plain", eq="", **kw) -> Mat:
    """Element-wise product; b may be a column (d×1) matched to row a (1×d)."""
    av = [x for r in a.data for x in r]; bv = [x for r in b.data for x in r]
    assert len(av) == len(bv)
    acells = [a.cid(r, c) for r in range(a.shape[0]) for c in range(a.shape[1])]
    bcells = [b.cid(r, c) for r in range(b.shape[0]) for c in range(b.shape[1])]
    P = mat(gid, [[x * y for x, y in zip(av, bv)]], role, kw.get("rows"), kw.get("cols", a.cols), eq, kw.get("hl", ()), dp=max(a.dp, b.dp))
    for j in range(len(av)):
        P.src[(0, j)] = [acells[j], bcells[j]]
    return P


def rowsum(A: Mat, gid, role="score", eq="Σ", **kw) -> Mat:
    S = mat(gid, [[sum(r)] for r in A.data], role, kw.get("rows", A.rows), kw.get("cols", ["Σ"]), eq, kw.get("hl", ()), kw.get("top", ()), dp=A.dp)
    for r in range(A.shape[0]):
        S.src[(r, 0)] = [A.cid(r, c) for c in range(A.shape[1])]
    return S


def by_hand(bid, title, rows, note="") -> str:
    """rows: list of rows; each row is a list of Mat | operator string ('×', '=', '⊙', '→', '+')."""
    out = []
    for row in rows:
        cells = [_cell(x) for x in row]
        out.append(f'<div class="bh-row">{"".join(cells)}</div>')
    nt = f'<p class="bh-note">{t(note)}</p>' if note else ""
    traced = any(isinstance(x, Mat) and x.src for row in rows for x in row)
    hint = '<p class="bh-note">Hover or tab to a computed cell to light the cells it came from.</p>' if traced else ""
    return (f'<div class="bh add" id="{bid}"><div class="bh-title"><span class="kind">By hand</span>'
            f'<span class="st">{t(title)}</span></div>{"".join(out)}{nt}{hint}</div>')


def _cell(x):
    """Mat -> grid; '<...' -> raw HTML/SVG block (e.g. a topk list); other str -> operator glyph."""
    if isinstance(x, Mat):
        return x.html()
    if isinstance(x, str) and x.lstrip().startswith("<"):
        return f'<div class="bh-block">{x}</div>'
    return f'<span class="bh-op" aria-hidden="true">{esc(x)}</span>'


def bh_inline(rows) -> str:
    """By-hand row(s) for use *inside* a story frame (no title box)."""
    return "".join('<div class="bh-row">' + "".join(_cell(x) for x in row) + "</div>" for row in rows)


def side_by_side(*blocks) -> str:
    """Two or more pictures in one frame (use only when the frame's idea IS the comparison)."""
    return '<div class="bh-row" style="align-items:flex-start;gap:24px">' + "".join(f'<div class="bh-block">{b}</div>' for b in blocks) + "</div>"


# ------------------------------------------------------------------ SVG / HTML primitives
def topk(items, scores, k=3, title="", picked=None, struck=(), note_cut=True, w=440) -> str:
    """Ranked list with score bars and a cut line after k. Ranks by score desc, ties by input order.
    struck: names filtered out (shown greyed + struck, not ranked)."""
    order = sorted(range(len(items)), key=lambda i: (items[i] in struck, -scores[i], i))
    live = [i for i in order if items[i] not in struck]
    if len(live) > k:
        assert scores[live[k - 1]] != scores[live[k]], "tie at the top-k cut; choose other numbers or show a tie-break"
    picked = set(picked) if picked is not None else {items[i] for i in live[:k]}
    fs, rh, top_pad = 15, 30, 34 if title else 10
    name_w = max(tw(f"{len(items)}. {n}", fs) for n in items) + 18   # room for the rank prefix
    smax = max(abs(s) for s in scores) or 1
    neg = any(s < 0 for s in scores)
    bar_w = w - name_w - 70
    zero = name_w + (bar_w * 0.25 if neg else 0)
    scale = (bar_w * (0.75 if neg else 1.0)) / smax
    h = top_pad + rh * len(items) + 16
    b = []
    if title:
        b.append(text(10, 22, title, fs=15, anchor="start", weight=700))
    rank = 0
    for row, i in enumerate(order):
        y = top_pad + row * rh
        s = scores[i]; name = items[i]
        is_struck = name in struck
        if not is_struck:
            rank += 1
        fill = "#E6E9EF" if is_struck else (PICK if name in picked else ROLE_TINT["score"])
        x0 = zero if s >= 0 else zero + s * scale
        b.append(f'<rect x="{x0:.1f}" y="{y + 5}" width="{max(abs(s) * scale, 2):.1f}" height="{rh - 10}" fill="{fill}" stroke="{INK2 if is_struck else ROLE_INK["score"]}" stroke-width="1"/>')
        lab = f"{rank}. {name}" if not is_struck else name
        b.append(text(name_w - 8, y + rh / 2 + 5, lab, fs=fs, anchor="end", fill=INK2 if is_struck else (PICK_INK if name in picked else INK), weight=700 if name in picked else 400))
        if is_struck:
            b.append(f'<line x1="{name_w - 8 - tw(lab, fs):.1f}" x2="{name_w - 8}" y1="{y + rh / 2}" y2="{y + rh / 2}" stroke="{INK2}" stroke-width="1.5"/>')
        tx = (zero + s * scale + 6) if s >= 0 else (zero + 6)
        b.append(text(tx, y + rh / 2 + 5, num(s), fs=13, anchor="start", mono=True, fill=WRONG if s < 0 else INK))
        if note_cut and not is_struck and rank == k and len(live) > k:
            yc = y + rh
            b.append(f'<line x1="4" x2="{w - 4}" y1="{yc}" y2="{yc}" stroke="{INK}" stroke-width="1.5" stroke-dasharray="6 4"/>')
            b.append(text(w - 6, yc - 4, f"top-{k} cut", fs=12, anchor="end", mono=True, fill=INK2))
    if neg:
        b.append(f'<line x1="{zero}" x2="{zero}" y1="{top_pad}" y2="{top_pad + rh * len(items)}" stroke="{INK2}" stroke-width="1"/>')
    return svg(w, h, "".join(b), title or "ranked list")


def hub(center, spokes, lit=None, w=480, h=400, sub=None) -> str:
    """Radial diagram: center node + spokes. lit = index (or set) of spokes to highlight."""
    lit = {lit} if isinstance(lit, int) else set(lit or ())
    cx, cy, R = w / 2, h / 2, min(w, h) / 2 - 52
    b = []
    n = len(spokes)
    pos = []
    for k in range(n):
        a = -math.pi / 2 + 2 * math.pi * k / n
        pos.append((cx + R * math.cos(a) * (w / h) ** 0.5, cy + R * math.sin(a)))
    for k, (x, y) in enumerate(pos):
        b.append(f'<line x1="{cx}" y1="{cy}" x2="{x:.1f}" y2="{y:.1f}" stroke="{INK if k in lit else RULE}" stroke-width="{2.5 if k in lit else 1.5}"/>')
    cl = wrap(center, 120, 15)
    b.append(f'<circle cx="{cx}" cy="{cy}" r="58" fill="{ROLE_TINT["score"]}" stroke="{ROLE_INK["score"]}" stroke-width="2"/>')
    b.append(mtext(cx, cy + 5, cl, fs=15, weight=700))
    for k, (x, y) in enumerate(pos):
        lab = spokes[k]
        lines = wrap(lab, 110, 14)
        bw = max(tw(l, 14) for l in lines) + 22; bh = 20 + 17 * len(lines)
        on = k in lit
        b.append(f'<rect x="{x - bw / 2:.1f}" y="{y - bh / 2:.1f}" width="{bw:.1f}" height="{bh}" rx="3" '
                 f'fill="{HL if on else "#fff"}" stroke="{INK}" stroke-width="{2 if on else 1}"/>')
        b.append(mtext(x, y + 5, lines, fs=14, weight=700 if on else 400))
        if sub and sub.get(k):
            b.append(text(x, y + bh / 2 + 14, sub[k], fs=12, fill=INK2))
    return svg(w, h, "".join(b), center)


def shelves(rows, w=520, title="Home", tile_w=104, lit=None) -> str:
    """Home-screen mock. rows: [(shelf_title, model_tag, [tile names])]. lit: shelf index to highlight."""
    rh, pad, top = 92, 14, 40
    h = top + rh * len(rows) + 10
    b = [f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="10" fill="#fff" stroke="{INK}" stroke-width="1.5"/>',
         text(pad, 26, title, fs=16, anchor="start", weight=700)]
    for r, (st, tag, tiles) in enumerate(rows):
        y = top + r * rh
        on = lit == r
        if on:
            b.append(f'<rect x="6" y="{y - 4}" width="{w - 12}" height="{rh - 2}" fill="{HL}" opacity=".45"/>')
        b.append(text(pad, y + 14, st, fs=14, anchor="start", weight=700))
        tg = f"model: {tag}"
        tgw = tw(tg, 11, True) + 14
        b.append(f'<rect x="{w - pad - tgw:.1f}" y="{y + 1}" width="{tgw:.1f}" height="18" rx="9" fill="{ROLE_TINT["param"]}" stroke="{ROLE_INK["param"]}"/>')
        b.append(text(w - pad - tgw / 2, y + 14, tg, fs=11, mono=True, fill=ROLE_INK["param"]))
        x = pad
        for name in tiles:
            if x + tile_w > w - pad:
                break
            b.append(f'<rect x="{x}" y="{y + 24}" width="{tile_w - 8}" height="56" rx="4" fill="{ROLE_TINT["item"]}" stroke="{ROLE_INK["item"]}"/>')
            b.append(mtext(x + (tile_w - 8) / 2, y + 54, wrap(name, tile_w - 16, 13)[:3], fs=13))
            x += tile_w
    return svg(w, h, "".join(b), title)


def funnel(stages, w=560, title="") -> str:
    """stages: [(label, count)] widest first. Width ∝ log10(count)."""
    rh, top = 46, 30 if title else 6
    stages = [(lab, c if isinstance(c, tuple) else (c, sci(c))) for lab, c in stages]   # (value, display)
    mx = math.log10(max(c[0] for _, c in stages) + 1)
    h = top + rh * len(stages) + 6
    b = [text(w / 2, 20, title, fs=15, weight=700)] if title else []
    for k, (lab, (c, shown)) in enumerate(stages):
        frac = 0.25 + 0.75 * math.log10(c + 1) / mx
        bw = (w - 200) * frac; x = (w - 200 - bw) / 2; y = top + k * rh
        b.append(f'<rect x="{x:.1f}" y="{y}" width="{bw:.1f}" height="{rh - 8}" fill="{ROLE_TINT["item"]}" stroke="{ROLE_INK["item"]}"/>')
        b.append(text(x + bw / 2, y + rh / 2 + 1, shown, fs=14, mono=True, weight=700))
        b.append(text(w - 190, y + rh / 2 + 1, lab, fs=14, anchor="start"))
    return svg(w, h, "".join(b), title or "funnel")


def flow(nodes, w=None, title="", lit=None, dashed=()) -> str:
    """Left-to-right boxes. nodes: [(label, role)] or [(label, role, sublabel)]."""
    fs, gap, pad = 14, 42, 10
    boxes = []
    for nd in nodes:
        lab, role = nd[0], nd[1]
        lines = wrap(lab, 120, fs)
        bw = max(tw(l, fs) for l in lines) + 24
        boxes.append((lines, role, nd[2] if len(nd) > 2 else "", bw))
    W = w or sum(b[3] for b in boxes) + gap * (len(boxes) - 1) + 2 * pad
    top = 30 if title else 8
    bh = 26 + 18 * max(len(b[0]) for b in boxes)
    H = top + bh + 30
    defs, mid = arrow_def()
    out = [defs]
    if title:
        out.append(text(pad, 20, title, fs=15, anchor="start", weight=700))
    x = pad
    for k, (lines, role, sub, bw) in enumerate(boxes):
        on = lit == k
        out.append(f'<rect x="{x:.1f}" y="{top}" width="{bw:.1f}" height="{bh}" rx="3" fill="{HL if on else ROLE_TINT[role]}" '
                   f'stroke="{ROLE_INK[role]}" stroke-width="{2.2 if on else 1.4}"/>')
        out.append(mtext(x + bw / 2, top + bh / 2 + 5, lines, fs=fs, weight=700 if on else 400))
        if sub:
            out.append(text(x + bw / 2, top + bh + 18, sub, fs=12, mono=True, fill=INK2))
        if k < len(boxes) - 1:
            da = ' stroke-dasharray="5 4"' if k in dashed else ""
            out.append(f'<line x1="{x + bw + 3:.1f}" y1="{top + bh / 2}" x2="{x + bw + gap - 4:.1f}" y2="{top + bh / 2}" '
                       f'stroke="{INK}" stroke-width="1.6" marker-end="url(#{mid})"{da}/>')
        x += bw + gap
    return svg(W, H, "".join(out), title or "flow")


def latency_bar(segments, budget_ms, w=600, title="") -> str:
    """segments: [(label, ms, role)]. Shows a budget line; overflow is red."""
    top = 30 if title else 8
    total = sum(s[1] for s in segments)
    span = max(total, budget_ms) * 1.08
    sc = (w - 20) / span
    out = [text(10, 20, title, fs=15, anchor="start", weight=700)] if title else []
    x = 10
    for lab, ms, role in segments:
        bw = ms * sc
        out.append(f'<rect x="{x:.1f}" y="{top}" width="{bw:.1f}" height="34" fill="{ROLE_TINT[role]}" stroke="{ROLE_INK[role]}"/>')
        if bw > tw(lab, 12) + 8:
            out.append(text(x + bw / 2, top + 15, lab, fs=12))
            out.append(text(x + bw / 2, top + 29, f"{num(ms)} ms", fs=11, mono=True, fill=INK2))
        x += bw
    bx = 10 + budget_ms * sc
    out.append(f'<line x1="{bx:.1f}" x2="{bx:.1f}" y1="{top - 6}" y2="{top + 44}" stroke="{WRONG if total > budget_ms else INK}" stroke-width="2.2"/>')
    out.append(text(bx, top + 60, f"budget {num(budget_ms)} ms", fs=12, mono=True, fill=WRONG if total > budget_ms else INK))
    return svg(w, top + 70, "".join(out), title or "latency")


def big_number(terms, w=None, title="") -> str:
    """terms: list of (label, value, role) or operator strings. Renders boxes with sci-notation."""
    fs = 18; pad = 10; top = 30 if title else 8
    parts, x = [], pad
    geo = []
    for tm in terms:
        if isinstance(tm, str):
            geo.append(("op", tm, x, 30)); x += 30
        else:
            lab, val, role = tm
            vs = sci(val) if isinstance(val, (int, float)) else str(val)
            bw = max(tw(vs, fs, True), tw(lab, 12)) + 26
            geo.append(("box", (lab, vs, role), x, bw)); x += bw + 6
    W = w or x + pad
    out = [text(pad, 20, title, fs=15, anchor="start", weight=700)] if title else []
    for kind, v, gx, gw in geo:
        if kind == "op":
            out.append(text(gx + 12, top + 32, v, fs=22, weight=700, fill=INK2))
        else:
            lab, vs, role = v
            out.append(f'<rect x="{gx:.1f}" y="{top}" width="{gw:.1f}" height="50" fill="{ROLE_TINT[role]}" stroke="{ROLE_INK[role]}" stroke-width="1.5"/>')
            out.append(text(gx + gw / 2, top + 27, vs, fs=fs, mono=True, weight=700))
            out.append(text(gx + gw / 2, top + 44, lab, fs=12, fill=INK2))
    return svg(W, top + 60, "".join(out), title or "scale")


def wrong(expr, why) -> str:
    return f'<div class="wrongbox"><s>{t(expr)}</s><span class="why">{t(why)}</span></div>'


def pattern_table(headers, rows, q_row=None) -> str:
    """rows: list of lists; use '?' where the reader fills in. q_row: index to highlight."""
    th = "".join(f"<th>{t(h)}</th>" for h in headers)
    trs = "".join(f'<tr class="{"q" if k == q_row else ""}">' + "".join(f"<td>{t(str(c))}</td>" for c in r) + "</tr>"
                  for k, r in enumerate(rows))
    return f'<table class="pattern"><tr>{th}</tr>{trs}</table>'


def try_it(q, a) -> str:
    return f'<details class="try add"><summary>Try it: {t(q)}</summary><p>{t(a)}</p></details>'


def traps(items) -> str:
    """items: [(name, wrong_move, why_tempting, cost)]"""
    dl = "".join(f'<dt>{t(n)}</dt><dd><span class="bad">{t(wm)}</span><br>{t(why)} {t(cost)}</dd>' for n, wm, why, cost in items)
    return f'<dl class="traps add">{dl}</dl>'


def cheat_sheet(rows) -> str:
    tr = "".join(f"<tr><td>{t(a)}</td><td>{t(b)}</td></tr>" for a, b in rows)
    return f'<table class="cheat add"><tr><th>Situation</th><th>Move</th></tr>{tr}</table>'


def glossary(items) -> str:
    dl = "".join(f"<dt>{t(k)}</dt><dd>{t(v)}</dd>" for k, v in items)
    return f'<dl class="gloss add">{dl}</dl>'


def write_review_notes(path, chapter, items):
    """Source issues and unverified claims for the AUTHOR. Never rendered on the page or in the print/Kindle editions."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        f.write(f"# Chapter {chapter}: review notes (not published)\n\n")
        for x in items:
            f.write(f"- {x}\n")
    return path


def source_notes(items) -> str:
    """Deprecated for book pages: use write_review_notes. Kept only for non-book drafts."""
    li = "".join(f"<li>{t(x)}</li>" for x in items)
    return f'<ul class="srcnotes add">{li}</ul>'


def scatter(points, w=460, h=300, title="", lines=(), highlight=(), query=None, xlabel="", ylabel=""):
    """2-D map. points: [(label, x, y, role)]. lines: [((x0,y0),(x1,y1))] dashed guides (e.g. cell boundaries).
    highlight: labels to ring in yellow. query: (label, x, y) drawn as a user-coloured star."""
    pad_l, pad_r, top, pad_b = 30, 130, 34 if title else 12, 30
    allx = [p[1] for p in points] + ([query[1]] if query else []) + [0]
    ally = [p[2] for p in points] + ([query[2]] if query else []) + [0]
    x0, x1 = min(allx), max(allx); y0, y1 = min(ally), max(ally)
    sx = lambda x: pad_l + (x - x0) / ((x1 - x0) or 1) * (w - pad_l - pad_r)
    sy = lambda y: h - pad_b - (y - y0) / ((y1 - y0) or 1) * (h - top - pad_b)
    b = [text(10, 22, title, fs=15, anchor="start", weight=700)] if title else []
    b.append(f'<line x1="{sx(x0):.1f}" y1="{sy(0):.1f}" x2="{sx(x1):.1f}" y2="{sy(0):.1f}" stroke="{RULE}"/>')
    b.append(f'<line x1="{sx(0):.1f}" y1="{sy(y0):.1f}" x2="{sx(0):.1f}" y2="{sy(y1):.1f}" stroke="{RULE}"/>')
    if xlabel: b.append(text(sx(x1), sy(0) + 16, xlabel, fs=11, anchor="end", fill=INK2))
    if ylabel: b.append(text(sx(0) + 4, sy(y1) + 4, ylabel, fs=11, anchor="start", fill=INK2))
    for (a0, a1) in lines:
        b.append(f'<line x1="{sx(a0[0]):.1f}" y1="{sy(a0[1]):.1f}" x2="{sx(a1[0]):.1f}" y2="{sy(a1[1]):.1f}" stroke="{INK2}" stroke-width="1.5" stroke-dasharray="6 4"/>')
    # labels in a column right of the plot, ordered by height, joined to their points by leader lines (never overlap)
    col_x = w - pad_r + 18
    order = sorted(points, key=lambda p_: -p_[2])
    gap = 15
    ys = []
    for lab, x, y, role in order:
        want = sy(y) + 4
        ys.append(max(want, (ys[-1] + gap) if ys else top + 8))
    over = (ys[-1] - (h - 8)) if ys else 0
    if over > 0:
        ys = [y_ - over for y_ in ys]
    for (lab, x, y, role), ly in zip(order, ys):
        px, py = sx(x), sy(y)
        on = lab in highlight
        b.append(f'<line x1="{px + 6:.1f}" y1="{py:.1f}" x2="{col_x - 4:.1f}" y2="{ly - 4:.1f}" stroke="{INK if on else RULE}" stroke-width="{1.2 if on else 0.8}"/>')
    for lab, x, y, role in points:
        px, py = sx(x), sy(y)
        if lab in highlight:
            b.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="11" fill="{HL}" stroke="{INK}" stroke-width="1"/>')
        b.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="6" fill="{ROLE_TINT[role]}" stroke="{ROLE_INK[role]}" stroke-width="2"/>')
    for (lab, x, y, role), ly in zip(order, ys):
        on = lab in highlight
        if on:
            b.append(f'<rect x="{col_x - 2:.1f}" y="{ly - 12:.1f}" width="{tw(lab, 12) + 6:.1f}" height="16" fill="{HL}"/>')
        b.append(text(col_x, ly, lab, fs=12, anchor="start", weight=700 if on else 400))
    if query:
        lab, x, y = query; px, py = sx(x), sy(y)
        b.append(f'<line x1="{sx(0):.1f}" y1="{sy(0):.1f}" x2="{px:.1f}" y2="{py:.1f}" stroke="{ROLE_INK["user"]}" stroke-width="2"/>')
        b.append(f'<rect x="{px - 6:.1f}" y="{py - 6:.1f}" width="12" height="12" fill="{ROLE_INK["user"]}"/>')
        b.append(text(px + 10, py - 8, lab, fs=12, anchor="start", fill=ROLE_INK["user"], weight=700))
    return svg(w, h, "".join(b), title or "map")


def add_block(html_):
    """Wrap any primitive placed directly in a section (not inside a story) so the original-only toggle hides it."""
    return f'<div class="add" style="margin:1em 0">{html_}</div>'


# ------------------------------------------------------------------ page assembly
class Content:
    def __init__(self, path):
        self.path = path
        with open(path) as f:
            self.d = json.load(f)
        self.blocks = self.d["blocks"]
        self.by_id = {b["id"]: b for b in self.blocks}

    def span(self, first, last):
        ids = [b["id"] for b in self.blocks]
        i, j = ids.index(first), ids.index(last)
        return self.blocks[i:j + 1]

    def get(self, bid):
        return self.by_id[bid]

    def add_caption(self, fig_block_id, text_):
        """Give an uncaptioned source figure a caption written for the book. Rendered as an addition (class add),
        never as author text, so the audit and the original-text rules stay intact."""
        fig = self.by_id[fig_block_id]
        cap = fig.get("caption")
        assert fig["type"] == "figure" and not (cap and cap.get("text", "").strip()), "figure already has a source caption"
        fig["added_caption"] = text_

    def drop(self, bid, reason):
        """Remove a source block at the author's request (duplicate title, course logistics, template noise).
        Logged in content.json; orig() skips it and the audit expects it to be absent."""
        b = self.by_id[bid]
        if not b.get("dropped"):
            b["dropped"] = True; b["drop_reason"] = reason
            self.d.setdefault("edits", []).append({"block": bid, "dropped": True, "reason": reason})
            with open(self.path, "w") as f:
                json.dump(self.d, f, indent=1, ensure_ascii=False)

    def edit(self, bid, old, new, reason, caption=False):
        """Author-requested change to source text (e.g. remove course framing or personal references).
        Works on the block's HTML (or its figure caption with caption=True), re-derives the plain text,
        logs the edit in content.json and saves, so the audit checks the edited wording.
        Idempotent: if `old` is gone and `new` is present, it is a no-op. Call from the build script so a
        fresh extract gets the same edits."""
        import html as _h
        b = self.by_id[bid]
        tgt = b["caption"] if caption else b
        if old not in tgt["html"]:
            done = any(e.get("block") == bid and e.get("old") == old and e.get("new") == new and bool(e.get("caption")) == bool(caption)
                       for e in self.d.get("edits", []))
            # already applied: its result is either still present, or a later logged edit changed it further
            assert done or new in tgt["html"] or new == "", f"{bid}: edit text not found: {old[:60]}"
            return
        if tgt["html"].replace(old, new) == tgt["html"]:
            return                               # no change (e.g. a whole-block replacement already applied): do not log again
        tgt["html"] = tgt["html"].replace(old, new)
        txt = re.sub(r"<[^>]+>", "", tgt["html"])
        tgt["text"] = _h.unescape(txt)
        self.d.setdefault("edits", []).append({"block": bid, "caption": caption, "old": old, "new": new, "reason": reason})
        with open(self.path, "w") as f:
            json.dump(self.d, f, indent=1, ensure_ascii=False)

    def exclude_image(self, fig_block_id, index, reason, book_dir=None):
        """Drop image `index` (1-based) from a source figure, at the author's request.
        Marks it excluded in content.json (the audit then expects it absent) and deletes its files from book/assets,
        so it can't ship in the companion site, the paperback or the Kindle edition. Call it from the build script,
        because re-running extract_docx.py restores the image."""
        fig = self.by_id[fig_block_id]
        im = fig["images"][index - 1]
        im["excluded"] = True; im["exclude_reason"] = reason
        if all(x.get("excluded") for x in fig["images"]) and not fig.get("dropped"):
            # nothing left to show: drop the figure and renumber the figures after it
            fig["dropped"] = True; fig["drop_reason"] = "all images excluded"
            for b in self.blocks:
                if b["type"] == "figure" and b.get("fig", 0) > fig.get("fig", 0) and not b.get("renumbered_after", {}).get(fig_block_id):
                    b["fig"] -= 1; b.setdefault("renumbered_after", {})[fig_block_id] = True
        with open(self.path, "w") as f:
            json.dump(self.d, f, indent=1, ensure_ascii=False)
        if book_dir:
            for key in ("src", "original"):
                p = os.path.join(book_dir, im[key])
                if os.path.exists(p):
                    os.remove(p)
        return im


def slide_figure(fid, number, web_src, print_src, caption, alt, width=1200, height=675):
    # rendered as an ordinary figure: "Figure N." is assigned by Page.render in reading order
    """A slide from a supplied deck, placed next to the text it explains. Rendered as a source-style figure
    (class src-fig, so print and Kindle number and convert it like other figures) but marked as an addition,
    with a caption written for the book. No link to the image file."""
    return (f'<figure class="src-fig slidefig add" id="{esc(fid)}"><div class="imgrow"><span class="figlink" style="flex:{width / height:.3f} 1 0">'
            f'<img src="{esc(web_src)}" data-orig="{esc(print_src)}" width="{width}" height="{height}" loading="lazy" alt="{esc(alt)}"></span></div>'
            f'<figcaption><span class="figno add">Figure {number}.</span> <span class="add">{t(caption)}</span></figcaption></figure>')


def number_figures(page_html):
    """Number every figure (source and added) 1, 2, 3 ... in reading order, so web numbers match print."""
    n = [0]
    def rep(m):
        n[0] += 1
        return f'{m.group(1)}Figure {n[0]}.</span>'
    return re.sub(r'(<figure class="src-fig[^"]*"[^>]*>.*?<span class="figno add">)Figure [^<]*</span>', rep, page_html, flags=re.S)


def companion_files(files, label="Companion files"):
    """Name the chapter's companion files in plain text. No links: a book must not point readers at hosted files."""
    items = ", ".join(f"<code>{esc(name)}</code> ({esc(what)})" for name, what in files)
    return f'<p class="add"><b>{esc(label)}:</b> {items}. They are part of the book\'s companion materials.</p>'


class Page:
    def __init__(self, book_title, chapter, slug, title, book_dir, title_src=None):
        """title_src: the content block id of the source's chapter heading (so the audit sees it as original)."""
        self.book_title, self.chapter, self.slug, self.title = book_title, chapter, slug, title
        self.title_src = title_src
        self.companion = None   # filename of the .xlsx companion, linked from the book bar
        self.book_dir = book_dir
        self.sections = []   # (id, title, html, from_source_block_id or None)
        self.head_html = ""
        self.meta = {"glossary": [], "traps": [], "universe_changes": []}

    @property
    def filename(self):
        return f"ch{self.chapter:02d}-{self.slug}.html"

    def intro(self, html_):
        self.head_html += html_

    def section(self, sid, title, eq_html, *body, src_heading=None, toc_title=None):
        assert eq_html.startswith('<div class="eq'), f"section {sid}: governing equation must come first"
        if src_heading:
            h = f'<h2 id="{sid}" class="orig" data-src="{src_heading["id"]}">{src_heading["html"]}</h2>'
        else:
            h = f'<h2 id="{sid}"><span class="add">{t(title)}</span></h2>'
        self.sections.append((sid, toc_title or title, f'<section aria-labelledby="{sid}">{h}{eq_html}{"".join(body)}</section>'))

    def end_matter(self, sid, title, *body):
        self.sections.append((sid, title, f'<section class="add" aria-labelledby="{sid}"><h2 id="{sid}">{t(title)}</h2>{"".join(body)}</section>'))

    def render(self, inline=False, prev_link=None, next_link=None) -> str:
        css = open(os.path.join(ASSETS, "book.css")).read()
        js = open(os.path.join(ASSETS, "book.js")).read()
        toc = "".join(f'<li><a href="#{sid}">{t(ttl)}</a></li>' for sid, ttl, _ in self.sections)
        body = "".join(h for _, _, h in self.sections)
        nav = (f'<a href="{prev_link}">← prev</a>' if prev_link else "") + ' <a href="index.html">contents</a> ' + \
              (f'<a href="{next_link}">next →</a>' if next_link else "")
        h1attr = f' class="orig" data-src="{self.title_src}"' if self.title_src else ""
        comp = f'<a href="{esc(self.companion)}" download>By-hand workbook (.xlsx)</a>' if self.companion and not inline else ""
        doc = f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(self.title)} · {esc(self.book_title)}</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;600;700&family=Source+Serif+4:ital,opsz,wght@0,8..60,400;0,8..60,700;1,8..60,400&display=swap" rel="stylesheet">
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/KaTeX/0.16.9/katex.min.css">
<script defer src="https://cdnjs.cloudflare.com/ajax/libs/KaTeX/0.16.9/katex.min.js"></script>
<style>{css}</style></head><body>
<header class="bookbar"><span class="bt">{esc(self.book_title)}</span><span>Chapter {self.chapter}</span><span class="sp"></span>{nav}
{comp}</header>
<div class="wrap"><nav class="toc" aria-label="Contents"><details open><summary><b>On this page</b></summary><ol>{toc}</ol></details></nav>
<main><div class="chapno">Chapter {self.chapter:02d}</div><h1{h1attr}>{esc(self.title)}</h1>{self.head_html}{body}</main></div>
<script>{js}</script></body></html>"""
        if inline:
            def rep(m):
                path = os.path.join(self.book_dir, m.group(1))
                ext = os.path.splitext(path)[1].lstrip(".").replace("jpg", "jpeg")
                with open(path, "rb") as f:
                    return f'src="data:image/{ext};base64,{base64.b64encode(f.read()).decode()}"'
            doc = re.sub(r'src="(assets/[^"]+)"', rep, doc)
        return doc

    def write(self, inline_copy_dir=None, prev_link=None, next_link=None):
        os.makedirs(self.book_dir, exist_ok=True)
        man = self._manifest()
        files = [c["file"] for c in man["chapters"]]
        k = files.index(self.filename)
        prev_link = prev_link or (files[k - 1] if k > 0 else None)
        next_link = next_link or (files[k + 1] if k + 1 < len(files) else None)
        # front and back matter (built by the book's build_matter.py) bracket the chapters
        if prev_link is None and os.path.exists(os.path.join(self.book_dir, "preface.html")): prev_link = "preface.html"
        if next_link is None and os.path.exists(os.path.join(self.book_dir, "faq.html")): next_link = "faq.html"
        out = os.path.join(self.book_dir, self.filename)
        with open(out, "w") as f:
            f.write(number_figures(self.render(prev_link=prev_link, next_link=next_link)))
        paths = [out]
        if inline_copy_dir:
            os.makedirs(inline_copy_dir, exist_ok=True)
            p2 = os.path.join(inline_copy_dir, self.filename.replace(".html", "-preview.html"))
            with open(p2, "w") as f:
                f.write(number_figures(self.render(inline=True, prev_link=prev_link, next_link=next_link)))
            paths.append(p2)
        uni_dst = os.path.join(self.book_dir, "universe.json")
        if not os.path.exists(uni_dst):
            (shutil.copy(os.path.join(ASSETS, "universe.json"), uni_dst) if os.path.exists(os.path.join(ASSETS, "universe.json")) else None)
        # contents page: chapter cards, concept index A-Z, running cast (needs the chapter pages on disk)
        import build_index
        missing = [c["file"] for c in man["chapters"] if not os.path.exists(os.path.join(self.book_dir, c["file"]))]
        if not missing:
            build_index.build_index(self.book_dir)
        return paths

    def _manifest(self):
        mp = os.path.join(self.book_dir, "book_manifest.json")
        man = json.load(open(mp)) if os.path.exists(mp) else {"book_title": self.book_title, "chapters": []}
        man["chapters"] = [c for c in man["chapters"] if c["n"] != self.chapter]
        man["chapters"].append({"n": self.chapter, "slug": self.slug, "title": self.title, "file": self.filename,
                                "sections": [{"id": s, "title": ttl} for s, ttl, _ in self.sections], **self.meta})
        man["chapters"].sort(key=lambda c: c["n"])
        json.dump(man, open(mp, "w"), indent=1, ensure_ascii=False)
        return man
