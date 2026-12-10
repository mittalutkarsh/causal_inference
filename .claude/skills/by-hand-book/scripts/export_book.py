#!/usr/bin/env python3
"""Export the book for Amazon KDP: a print-ready paperback PDF, a reflowable Kindle EPUB, and a preflight report.

The interactive chapter pages stay the companion website. This script turns them into static editions:
  - every story frame printed in order (no Back/Next), no hover/toggles/scripts;
  - equations typeset by pdflatex (vector SVG for print, 300-dpi PNG for Kindle);
  - Try-it answers moved to an "Answers" list at the end of each chapter;
  - wide by-hand rows wrapped (and, only if still too wide, scaled; the preflight flags text under 7 pt).

Usage:
  python3 export_book.py --book <root>/book --out <root>/publish \
      [--trim 7x10] [--title ...] [--subtitle ...] [--author ...] [--year 2026] \
      [--companion-url https://...] [--isbn ...] [--no-epub] [--no-pdf]

KDP rules encoded here (checked against kdp.amazon.com help pages, Oct 2026; re-check before upload):
  - PDF page size = trim size (no bleed); top/bottom/outside margins >= 0.25"; inside (gutter) by page count:
    24-150: 0.375", 151-300: 0.5", 301-500: 0.625", 501-700: 0.75", 701-828: 0.875"; minimum 24 pages; fonts embedded; >= 7 pt.
  - Kindle: no JavaScript; prefer <img> over inline <svg>; no images with transparency; body text left at defaults.
"""
import argparse, copy, hashlib, html, json, os, re, shutil, subprocess, sys, tempfile, uuid, zipfile
from datetime import datetime, timezone
from bs4 import BeautifulSoup, NavigableString
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(os.path.dirname(HERE), "assets")
GUTTER = [(150, 0.375), (300, 0.5), (500, 0.625), (700, 0.75), (828, 0.875)]
TRIMS = {"5x8": (5, 8), "5.5x8.5": (5.5, 8.5), "6x9": (6, 9), "6.14x9.21": (6.14, 9.21), "6.69x9.61": (6.69, 9.61),
         "7x10": (7, 10), "7.5x9.25": (7.5, 9.25), "8x10": (8, 10), "8.5x11": (8.5, 11)}


def gutter_min(pages):
    for lim, g in GUTTER:
        if pages <= lim:
            return g
    return 0.875


# ------------------------------------------------------------------ LaTeX equations
TEX_UNICODE = {"ε": r"\ensuremath{\varepsilon}", "λ": r"\ensuremath{\lambda}", "θ": r"\ensuremath{\theta}", "σ": r"\ensuremath{\sigma}",
               "μ": r"\ensuremath{\mu}", "π": r"\ensuremath{\pi}", "β": r"\ensuremath{\beta}", "τ": r"\ensuremath{\tau}", "η": r"\ensuremath{\eta}",
               "·": r"\ensuremath{\cdot}", "×": r"\ensuremath{\times}", "≥": r"\ensuremath{\ge}", "≤": r"\ensuremath{\le}", "−": "-", "—": "---", "–": "--"}


class Tex:
    """pdflatex standalone -> SVG (vector glyph paths) + PNG; measures height/depth so inline math sits on the baseline."""
    def __init__(self, cache):
        self.cache = os.path.abspath(cache)
        cache = self.cache
        os.makedirs(cache, exist_ok=True)
        self.done = {}

    def render(self, tex, display):
        key = hashlib.sha1((("D" if display else "I") + tex).encode()).hexdigest()[:12]
        if key in self.done:
            return self.done[key]
        base = os.path.join(self.cache, key)
        # KaTeX (web) accepts Unicode symbols; pdflatex does not. \ensuremath works inside \text{} too.
        for ch_, cmd in TEX_UNICODE.items():
            tex_ = tex.replace(ch_, cmd) if ch_ in tex else None
            if tex_ is not None: tex = tex_
        body = (r"\displaystyle " if display else "") + tex
        doc = (r"\documentclass[border=0.6pt]{standalone}" "\n" r"\usepackage{amsmath,amssymb}" "\n"
               r"\newsavebox\eqbox" "\n" r"\begin{document}" "\n"
               r"\sbox\eqbox{$" + body + r"$}\typeout{EQDIM \the\wd\eqbox\space \the\ht\eqbox\space \the\dp\eqbox}\usebox\eqbox" "\n"
               r"\end{document}" "\n")
        with tempfile.TemporaryDirectory() as td:
            with open(os.path.join(td, "e.tex"), "w") as f:
                f.write(doc)
            r = subprocess.run(["pdflatex", "-interaction=nonstopmode", "-halt-on-error", "e.tex"], cwd=td, capture_output=True,
                               text=True, encoding="latin-1", errors="replace")   # TeX logs are not always UTF-8
            if r.returncode != 0:
                raise RuntimeError(f"LaTeX failed for: {tex}\n" + r.stdout[-800:])
            m = re.search(r"EQDIM ([\d.]+)pt ([\d.]+)pt ([\d.]+)pt", r.stdout)
            w, ht, dp = (float(x) for x in m.groups())
            subprocess.run(["pdftocairo", "-svg", "e.pdf", base + ".svg"], cwd=td, check=True)
            subprocess.run(["pdftoppm", "-r", "300", "-png", "-singlefile", "e.pdf", base], cwd=td, check=True)
        im = Image.open(base + ".png").convert("RGB"); im.save(base + ".png")   # Kindle: no transparency
        out = {"key": key, "svg": base + ".svg", "png": base + ".png",
               "h_em": (ht + dp + 1.2) / 10.0, "dp_em": (dp + 0.6) / 10.0, "w_em": (w + 1.2) / 10.0, "tex": tex}
        self.done[key] = out
        return out


EMOJI_RE = re.compile("([\U0001F300-\U0001FAFF\u2600-\u27BF\U0001F000-\U0001F2FF](?:\uFE0F)?)")
EMOJI_FONT = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"


def emoji_png(ch, cache):
    """Render one emoji to a 136-px opaque PNG (about 1000 dpi at 10 pt)."""
    from PIL import ImageDraw, ImageFont
    path = os.path.join(cache, "emoji-" + "-".join(f"{ord(c):x}" for c in ch) + ".png")
    if not os.path.exists(path):
        font = ImageFont.truetype(EMOJI_FONT, 109)
        im = Image.new("RGBA", (136, 128), (255, 255, 255, 0))
        ImageDraw.Draw(im).text((0, 0), ch, font=font, embedded_color=True)
        im = im.crop(im.getbbox())
        bg = Image.new("RGB", im.size, "white"); bg.paste(im, mask=im.split()[3]); bg.save(path)
    return path


# ------------------------------------------------------------------ static transform (shared by PDF and EPUB)
def static_chapter(src_html, ch, tex, img_mode):
    """Return (soup_fragment <div class=chapter>, sections, answers, title). img_mode: 'print' (svg eqs) or 'epub' (png eqs)."""
    soup = BeautifulSoup(open(src_html, encoding="utf-8").read(), "html.parser")
    main = soup.find("main")
    pre = f"c{ch['n']}-"
    # interactive chrome out
    for sel in [".story-nav", ".story-head label", ".dots"]:
        for e in main.select(sel):
            e.decompose()
    for e in main.select(".bh-note"):
        if "Hover or tab" in e.get_text():
            e.decompose()
    for e in main.select("[tabindex]"):
        del e["tabindex"]
    for e in main.select("td[data-src]"):
        del e["data-src"]
    for e in main.select(".frame .fno"):
        k, n = e.get_text().split("/")
        e.string = f"Step {k.strip()} of {n.strip()}"
    # figures: unwrap links, point at chosen image rendition
    for a in main.select(".figlink"):
        img = a.find("img")
        orig = img.get("data-still") or img.get("data-orig") or a.get("href")   # animated GIF: the chosen still frame in print and Kindle
        img["data-orig"] = orig
        for attr in ("loading",):
            if img.has_attr(attr): del img[attr]
        wrap = soup.new_tag("div"); wrap["style"] = a.get("style", "")
        img.extract(); wrap.append(img); a.replace_with(wrap)
    # equations
    for e in main.select(".eq-raw"):
        r = tex.render(e["data-tex"], True)
        img = soup.new_tag("img", attrs={"class": "eqimg", "alt": e["data-tex"],
                                          "src": r["svg"] if img_mode == "print" else r["png"],
                                          "style": f"height:{r['h_em'] * 1.12:.3f}em"})
        e.replace_with(img)
    for e in main.select(".tx"):
        r = tex.render(e["data-tex"], False)
        img = soup.new_tag("img", attrs={"class": "txi", "alt": e["data-tex"],
                                          "src": r["svg"] if img_mode == "print" else r["png"],
                                          "style": f"height:{r['h_em']:.3f}em;vertical-align:-{r['dp_em']:.3f}em"})
        e.replace_with(img)
    # emoji -> inline images (colour emoji fonts embed as Type 3 in PDF; Kindle e-ink may lack the glyphs)
    for node in list(main.find_all(string=EMOJI_RE)):
        if node.parent.name in ("script", "style"): continue
        parts = EMOJI_RE.split(str(node))
        frag = []
        for part in parts:
            if not part: continue
            if EMOJI_RE.fullmatch(part):
                frag.append(f'<img class="emoji" alt="{part}" src="{emoji_png(part, tex.cache)}"/>')
            else:
                frag.append(html.escape(part))
        node.replace_with(BeautifulSoup("".join(frag), "html.parser"))
    # alt text for source images (accessibility; Kindle asks for it)
    for fig in main.select("figure.src-fig"):
        imgs = fig.select("img"); cap = fig.select_one("figcaption .orig")
        cap_t = cap.get_text(" ", strip=True) if cap else ""
        for k, img in enumerate(imgs, 1):
            if not img.get("alt"):
                img["alt"] = f"Image {k} of {len(imgs)}. {cap_t}"
    # try-it -> question box + chapter-end answers
    answers = []
    for k, d in enumerate(main.select("details.try"), 1):
        q = d.find("summary").decode_contents().replace("Try it: ", "", 1)
        a = d.find("p").decode_contents()
        aid = f"{pre}ans{k}"; qid = f"{pre}try{k}"
        answers.append((ch["n"], k, q, a, qid, aid))
        box = BeautifulSoup(f'<div class="try add" id="{qid}"><b>Try it {ch["n"]}.{k}.</b> {q} '
                            f'<span class="mono">(answer at the end of the chapter)</span></div>', "html.parser")
        d.replace_with(box)
    bookify(main, ch["n"])
    # ids unique across the whole book
    for e in main.select("[id]"):
        e["id"] = pre + e["id"]
    for a in main.select('a[href^="#"]'):
        a["href"] = "#" + pre + a["href"][1:]
    for e in main.find_all(True):   # SVG references (arrowhead markers etc.) must follow the renamed ids
        for k, v in list(e.attrs.items()):
            if isinstance(v, str) and "url(#" in v:
                e[k] = v.replace("url(#", "url(#" + pre)
    sections = [(h["id"], h.get_text(" ", strip=True)) for h in main.select("section > h2")]
    title = main.find("h1").get_text(" ", strip=True)
    div = BeautifulSoup('<div class="chapter"></div>', "html.parser").div
    div["id"] = f"{pre}start"
    for child in list(main.children):
        div.append(child.extract() if hasattr(child, "extract") else child)
    if answers:
        # each entry repeats its question, so the Answers list reads on its own
        lis = "".join(f'<li id="{aid}"><p class="ans-q"><b>Try it {n}.{k}.</b> {q}</p>'
                      f'<p class="ans-a"><b>Answer.</b> {a}</p></li>' for n, k, q, a, _, aid in answers)
        div.append(BeautifulSoup(f'<section class="add"><h2 id="{pre}answers">Answers</h2><ol class="answers" style="list-style:none;padding:0">{lis}</ol></section>', "html.parser"))
        sections.append((f"{pre}answers", "Answers"))
    return div, sections, answers, title


def repo_links(meta, f):
    """Where each companion file is best opened: Pages for pages, Colab and GitHub for notebooks, a direct download for
    workbooks, GitHub's file view for code, reports and text (syntax highlighting, rendered Markdown)."""
    site = (meta.get("companion_url") or "").rstrip("/"); repo = (meta.get("repo") or "").rstrip("/")
    br = meta.get("repo_branch", "main"); path = (meta.get("repo_path", "docs").strip("/") + "/") if meta.get("repo_path", "docs") else ""
    owner_repo = re.sub(r"^https?://github\.com/", "", repo).removesuffix(".git") if repo else ""
    gh = lambda kind: f"https://github.com/{owner_repo}/{kind}/{br}/{path}{f}"
    ext = os.path.splitext(f)[1]
    if ext == ".html":
        return [("Read the interactive chapter", f"{site}/{f}")]
    if not owner_repo:
        return [(f, f"{site}/{f}")]
    if ext == ".ipynb":
        return [("Run the notebook in Colab", f"https://colab.research.google.com/github/{owner_repo}/blob/{br}/{path}{f}"), ("view it on GitHub", gh("blob"))]
    if ext == ".xlsx":
        return [("Download the workbook", gh("raw"))]
    if ext == ".py":
        return [("View the code", gh("blob"))]
    if ext == ".md":
        return [("Read the speed report" if "speed-report" in f else "Read the notes", gh("blob"))]
    return [(f"Open {f}", gh("blob"))]


ORDER = {".html": 0, ".ipynb": 1, ".xlsx": 2, ".py": 3, ".md": 4, ".txt": 5}


def companion_box(div, ch, meta):
    """A compact 'Companion files' box after the chapter's outcomes: one clear action per file, linking straight to where it
    is best opened (see repo_links). Replaces the page's plain-text 'Companion files:' line, so the list appears once."""
    if not meta.get("companion_url"):
        return
    book = os.path.dirname(ch["path"]); pref = (f"ch{ch['n']:02d}-", f"ch{ch['n']:02d}_")
    files = sorted((f for f in os.listdir(book) if f.startswith(pref) and os.path.splitext(f)[1] in ORDER and os.path.isfile(os.path.join(book, f))),
                   key=lambda f: (ORDER[os.path.splitext(f)[1]], f))
    items = []
    for f in files:
        acts = repo_links(meta, f)
        main = f'<a href="{acts[0][1]}">{html.escape(acts[0][0])}</a>'
        extra = "".join(f' <span class="cb-alt">(or <a href="{u}">{html.escape(t)}</a>)</span>' for t, u in acts[1:])
        items.append(f"<li>{main}{extra}</li>")
    box = BeautifulSoup(f'<div class="companion add"><p class="cb-h">Companion files</p><ul>{"".join(items)}</ul></div>', "html.parser")
    for p in div.select("p.add"):
        if p.get_text(" ", strip=True).startswith("Companion files:"):
            p.decompose()
    (div.select_one(".outcomes") or div.select_one("h1")).insert_after(box)


def bookify(main, chn):
    """Web widgets -> book figures. Every story step and every by-hand block becomes a numbered figure
    ("Figure 1-4.") with a centred caption; source figures are numbered in the same sequence.
    "Ask yourself" prompts become short sidebars after their figure."""
    n = 0
    for el in main.select("figure.src-fig, .story, .bh, div.add"):
        cls = el.get("class") or []
        kind = "src" if "src-fig" in cls else "story" if "story" in cls else "bh" if "bh" in cls else "plain" if cls == ["add"] else None
        if kind is None:
            continue   # other added elements (outcomes, equations, notes) are not figures
        if kind == "plain":
            svg_ = el.find("svg", recursive=False)
            if svg_ is None:
                continue   # a plain added block (table, note): leave it as is
            # a standalone drawn diagram: make it a numbered book figure (rasterised for Kindle like the others)
            n += 1
            label = svg_.get("aria-label", "")
            cap = f"{label[0].upper() + label[1:]}." if label else ""
            el.replace_with(BeautifulSoup(f'<figure class="bookfig add" id="fig{chn}-{n}"><div class="pic">{svg_}</div>'
                                          f'<figcaption><span class="figno">Figure {chn}-{n}.</span> {html.escape(cap)}</figcaption></figure>', "html.parser"))
            continue
        if "src-fig" in cls:
            n += 1
            no = el.select_one(".figno")
            if no: no.string = f"Figure {chn}-{n}. "
            el["id"] = f"fig{chn}-{n}"
            continue
        if "story" in cls:
            title = el.select_one(".story-head .st").decode_contents()
            parts = [f'<h3 class="seq-title add">{title}</h3>']
            for fr in el.select(".frame"):
                n += 1
                pic = fr.select_one(".pic").decode_contents()
                cap = " ".join(p.decode_contents() for p in fr.select(".cap > p"))
                parts.append(f'<figure class="bookfig add" id="fig{chn}-{n}"><div class="pic">{pic}</div>'
                             f'<figcaption><span class="figno">Figure {chn}-{n}.</span> {cap}</figcaption></figure>')
                ask = fr.select_one(".ask")
                if ask:
                    q = ask.decode_contents().replace("<b>Ask yourself:</b>", "").strip()
                    parts.append(f'<aside class="tip add"><span class="tiplabel">Ask yourself</span> {q}</aside>')
            el.replace_with(BeautifulSoup("".join(parts), "html.parser"))
            continue
        # by-hand block
        n += 1
        title = el.select_one(".bh-title .st").decode_contents()
        rows = "".join(str(r) for r in el.select(".bh-row"))
        notes = " ".join(p.decode_contents() for p in el.select(".bh-note"))
        cap = f"<b>By hand: {title}.</b> {notes}"
        el.replace_with(BeautifulSoup(f'<figure class="bookfig bhfig add" id="fig{chn}-{n}"><div class="pic">{rows}</div>'
                                      f'<figcaption><span class="figno">Figure {chn}-{n}.</span> {cap}</figcaption></figure>', "html.parser"))
    return n


def stamp_running_heads(pdf_path, meta, toc, pages, blanks_pages, trim, inside, outside, nonum=()):
    """Running heads stamped after layout (CSS can't drop them on chapter-opening pages in Chromium).
    Verso: book title. Recto: 'Chapter N. Title'. None on front matter, chapter openers or blank pages."""
    from pypdf import PdfReader, PdfWriter
    from reportlab.pdfgen import canvas
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    import io
    pdfmetrics.registerFont(TTFont("Carlito", "/usr/share/fonts/truetype/crosextra/Carlito-Regular.ttf"))
    rd = PdfReader(pdf_path); wr = PdfWriter()
    W, H = trim[0] * 72, trim[1] * 72
    starts = sorted((pages[c["start"]], c) for c in toc if c["start"] in pages)
    for i, page in enumerate(rd.pages, 1):
        owner = None
        for sp, c in starts:
            if i >= sp: owner = (sp, c)
        stamp = owner and i != owner[0] and i not in blanks_pages
        number = i not in blanks_pages and i not in nonum
        if stamp or number:
            recto = i % 2 == 1
            left = (inside if recto else outside) * 72; right = W - (outside if recto else inside) * 72
            head = (owner[1].get("label") or f"Chapter {owner[1]['n']}. {owner[1]['title']}") if owner else ""
            text_ = (head if recto else meta["title"]) if stamp else ""
            buf = io.BytesIO(); cv = canvas.Canvas(buf, pagesize=(W, H), initialFontName="Carlito", initialFontSize=8.5)
            cv.setFont("Carlito", 8.5); cv.setFillColorRGB(0.29, 0.33, 0.41)
            if stamp:
                cv.drawCentredString((left + right) / 2, H - 0.42 * 72, text_)
                cv.setStrokeColorRGB(0.79, 0.82, 0.87); cv.setLineWidth(0.5)
                cv.line(left, H - 0.5 * 72, right, H - 0.5 * 72)
            if number:
                cv.setFont("Carlito", 9); cv.drawCentredString((left + right) / 2, 0.45 * 72, str(i))
            cv.save(); buf.seek(0)
            page.merge_page(PdfReader(buf).pages[0])
        wr.add_page(page)
    with open(pdf_path, "wb") as f:
        wr.write(f)


MATTER_CSS = """<style>.pref h2,.faqbm h2{font:700 13pt var(--sans);color:#8B1A1A;margin:1.3em 0 .4em}.pref h3{font:700 11pt var(--sans);margin:1.1em 0 .3em}
.parts{width:100%;border-collapse:collapse;font:9pt/1.35 var(--sans);margin:.5em 0}.parts td{border:.5pt solid #C9D1DE;padding:4pt 6pt;vertical-align:top}
.parts .pt{white-space:nowrap;font-weight:700;color:#8B1A1A}.parts .pc{white-space:nowrap;color:#4A5568}.parts .pq{color:#4A5568;font-style:italic}
.pfig{margin:.8em 0;break-inside:avoid}.pfig figcaption{font:italic 9pt var(--serif);color:#4A5568;margin-top:4pt}
.faqbm .fsub{font-style:italic;color:#4A5568;margin-top:-.2em}.faqbm .qa{break-inside:avoid}.faqbm h3{font:700 10.5pt var(--sans);margin:.9em 0 .2em}
.faqbm .qn{color:#2457C5}.faqbm .see{font:italic 8.5pt var(--sans);color:#4A5568;margin-top:0}
.partmap{width:100%;border-collapse:separate;border-spacing:5pt 0;table-layout:fixed;font:8.6pt/1.25 var(--sans)}.partmap td{vertical-align:top;text-align:center}
.partmap .ph{font:700 10pt/1.2 var(--sans);color:#4A5568}.partmap .pn{font-size:13pt;color:#1B2433}.partmap a{color:inherit;text-decoration:none}
.chbox{position:relative;border:1.2pt solid #1B2433;border-radius:4pt;background:#EEF1F5;padding:12pt 4pt 6pt;margin:7pt 0;break-inside:avoid}
.chbox .num{position:absolute;top:-1pt;left:-1pt;background:#1B2433;color:#fff;font:700 8pt var(--sans);border-radius:3pt 0 3pt 0;padding:1pt 3.5pt}
.partmap .ft td{border-top:1pt dashed #4A5568;padding-top:3pt}.pqq{font-style:italic;font-size:8.2pt;color:#4A5568}
.note{border:.6pt solid #C9D1DE;background:#F7F8FB;padding:2pt 10pt;margin:.7em 0;break-inside:avoid}.note .nh{text-align:center;font:700 8.5pt var(--sans);letter-spacing:.12em;color:#4A5568;margin:.4em 0 .1em}
.companion{border:.6pt solid #C9D1DE;border-left:3pt solid #2457C5;background:#F7F9FC;padding:3pt 10pt 4pt;margin:.6em 0 1em;break-inside:avoid;font:9pt/1.4 var(--sans)}
.companion .cb-h{font:700 9.5pt var(--sans);margin:.3em 0 .1em}.companion .cb-base{margin:0 0 .2em;color:#4A5568}.companion ul{margin:.1em 0 .2em 1.1em;padding:0}
.companion li{margin:.15em 0}.companion a{color:#2457C5;text-decoration:none}.companion .cb-alt{color:#4A5568}
pre.code{background:#F4F6FA;border:.5pt solid #C9D1DE;padding:5pt 8pt;font:9pt/1.45 var(--mono);white-space:pre-wrap;break-inside:avoid}pre.code code{font-size:1em}</style>"""


def front_matter(meta, chapters_toc, pages=None):
    pages = pages or {}
    def pn(key):
        return str(pages.get(key, "000"))
    toc = []
    matter = meta.get("matter") or {}
    if matter.get("preface"):
        toc.append(f'<li class="ch"><span>Preface</span><span class="dots"></span><span class="pn">{pn("preface")}</span></li>')
    for ch in chapters_toc:
        label = f'{ch["n"]:02d}&nbsp;&nbsp;{html.escape(ch["title"])}' if ch.get("n") else html.escape(ch["title"])
        toc.append(f'<li class="ch"><span>{label}</span><span class="dots"></span><span class="pn">{pn(ch["start"])}</span></li>')
        for sid, st in ch["sections"]:
            toc.append(f'<li class="sec"><span>{html.escape(st)}</span><span class="dots"></span><span class="pn">{pn(sid)}</span></li>')
    sw = lambda c, t: f'<tr><td><span class="sw" style="background:{c}"></span></td><td>{t}</td></tr>'
    rp = re.sub(r"^https?://", "", (meta.get("repo") or "").rstrip("/")).removesuffix(".git")
    comp = ((f'<p>The interactive edition, with step-through stories and matrices that trace each number to its inputs, is at '
             f'<a class="mono" href="{html.escape(meta["companion_url"])}">{html.escape(re.sub(r"^https?://", "", meta["companion_url"]).rstrip("/"))}</a>.</p>')
            + (f'<p>The workbooks, notebooks and code are in the repository <a class="mono" href="https://{html.escape(rp)}">{html.escape(rp)}</a>, '
               f'in the <span class="mono">{html.escape(meta.get("repo_path", "docs"))}</span> folder, named by chapter number (for example '
               f'<span class="mono">ch02-multi-stage.xlsx</span>). Each chapter opens with links to its files, and every notebook opens in Google Colab in one click.</p>' if rp else "")
            ) if meta.get("companion_url") else ""
    return f"""
<div class="titlepage" style="page:nonum"><div class="t">{html.escape(meta['title'])}</div>
<div class="st">{html.escape(meta.get('subtitle',''))}</div><div class="au">{html.escape(meta['author'])}</div></div>
<div class="copyright" style="page:nonum;break-before:page">
<p>{html.escape(meta['title'])}{(' — ' + html.escape(meta['subtitle'])) if meta.get('subtitle') else ''}</p>
<p>Copyright © {meta['year']} {html.escape(meta['author'])}. All rights reserved.</p>
<p>{('ISBN ' + html.escape(meta['isbn'])) if meta.get('isbn') else 'ISBN: [to be assigned]'}</p>
<p>Product names, logos and screenshots of third-party services are trademarks or works of their respective owners and are used for identification and commentary only. [Confirm permissions before publication.]</p>
<p>All numerical examples use small hand-picked toy data for teaching. They are not measurements of any real system.</p>
<p>[Placeholder: edition, publisher/imprint, disclaimer.]</p></div>
<div class="fm" style="break-before:page"><h1>Contents</h1><ol class="toc-print">{''.join(toc)}</ol></div>
{(MATTER_CSS + '<div class="fm pref" style="break-before:page"><h1>Preface</h1>' + matter['preface']['html'] + '</div>') if matter.get('preface') else ''}
<div class="fm" style="break-before:page"><h1>How to read this book</h1>
<p>Each chapter keeps the prose and adds two kinds of explanation. <b>See it</b> boxes walk through an idea one picture at a time; read the steps in order. <b>By hand</b> boxes show the actual numbers, small enough to check with a pencil, with the equation printed above every block.</p>
<p>Colours always mean the same thing:</p>
<table class="legend" style="border-collapse:collapse">{sw('#E4ECFB','user')}{sw('#FBEBD6','item')}{sw('#DDF2E6','context')}{sw('#FAE3EC','learned parameter')}{sw('#ECE8FA','score / output')}{sw('#FFE45C','the cell the text points at')}{sw('#BDEBCF','a top-k pick')}</table>
<p style="margin-top:1em">The same three listeners (Ana, Ben, Chen) and eight songs appear throughout, so later chapters can build on numbers you have already checked.</p>{comp}</div>"""


# ------------------------------------------------------------------ PRINT
FIT_JS = """() => {
  const out = [];
  document.querySelectorAll('figure.bookfig .pic, .bh-row, figure.src-fig').forEach(el => {
    const avail = el.clientWidth, need = el.scrollWidth;
    if (need > avail + 1) { const z = avail / need; el.style.zoom = z; out.push([el.closest('[id]') ? el.closest('[id]').id : '?', +z.toFixed(3)]); }
  });
  return out;
}"""


def page_css(trim, inside, outside=0.6, top=0.7, bottom=0.8):
    w, h = trim
    return f"""@page{{size:{w}in {h}in;margin:{top}in {outside}in {bottom}in {inside}in;
}}
@page :right{{margin-left:{inside}in;margin-right:{outside}in}}
@page :left{{margin-left:{outside}in;margin-right:{inside}in}}
@page nonum{{@bottom-center{{content:none}}}}"""


def build_print(chapters, meta, out_dir, trim, tex, fonts_css=""):
    """Render the front matter and each chapter as separate PDFs, then merge.

    One browser page per chapter keeps memory flat however long the book gets (a single 90-page render
    can exhaust a 4 GB machine). Every part starts on a right-hand page (a blank page is added after
    any part with an odd page count), so mirrored margins inside each part are correct globally. Page
    numbers and running heads are stamped on the merged book; contents page numbers come from the
    measured chapter PDFs in a second front-matter render."""
    from playwright.sync_api import sync_playwright
    import pdfplumber
    from pypdf import PdfReader, PdfWriter
    css = open(os.path.join(ASSETS, "print.css")).read()
    img_dir = os.path.join(out_dir, "print_assets"); os.makedirs(img_dir, exist_ok=True)
    parts_dir = os.path.join(out_dir, "parts"); os.makedirs(parts_dir, exist_ok=True)
    toc, frags = [], []
    for ch in chapters:
        div, secs, _, title = static_chapter(ch["path"], ch, tex, "print")
        companion_box(div, ch, meta)
        for img in div.select("figure.src-fig img"):
            src = os.path.join(os.path.dirname(ch["path"]), img["data-orig"])
            dst = os.path.join(img_dir, os.path.basename(os.path.dirname(os.path.dirname(src))) + "-" + os.path.basename(src))
            shutil.copy(src, dst); img["src"] = dst
        frags.append((ch, div))
        toc.append({"n": ch["n"], "title": title, "start": f"c{ch['n']}-start", "sections": secs, "marker": f"Chapter {ch['n']:02d}", "pdf": f"ch{ch['n']:02d}.pdf"})
    faq = (meta.get("matter") or {}).get("faq")
    if faq:                                               # back matter: the FAQ, after the last chapter
        toc.append({"n": None, "title": faq["title"], "label": faq["title"], "start": "faq-start", "sections": [tuple(p) for p in faq["parts"]], "pdf": "faq.pdf",
                    "body": MATTER_CSS + f'<div class="faqbm"><h1 class="fm-h1" style="font:700 22pt var(--sans);margin:.4in 0 .6em">{html.escape(faq["title"])}</h1>{faq["html"]}</div>'})
    n_est = 30 * len(chapters) + 6
    inside = max(0.75, gutter_min(n_est) + 0.125)
    fits = []

    def render(br, body, path):
        doc = (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><style>{fonts_css}{css}{page_css(trim, inside)}</style>{MATTER_CSS}'
               f'</head><body>{body}</body></html>')
        hp = path.replace(".pdf", ".html"); open(hp, "w").write(doc)
        pg = br.new_page(viewport={"width": int(trim[0] * 96), "height": int(trim[1] * 96)})
        pg.emulate_media(media="print"); pg.goto("file://" + hp); pg.wait_for_timeout(150)
        fits.extend(pg.evaluate(FIT_JS))
        pg.pdf(path=path, prefer_css_page_size=True, print_background=True)
        pg.close()
        with pdfplumber.open(path) as pdf:
            return [re.sub(r"\s+", " ", p.extract_text() or "") for p in pdf.pages]

    with sync_playwright() as pw:
        br = pw.chromium.launch(args=["--disable-dev-shm-usage"])
        ch_texts = {}
        for ch, div in frags:
            ch_texts[f"c{ch['n']}-start"] = render(br, str(div), os.path.join(parts_dir, f"ch{ch['n']:02d}.pdf"))
        for ch in toc:
            if ch.get("body"):
                ch_texts[ch["start"]] = render(br, ch["body"], os.path.join(parts_dir, ch["pdf"]))
        fm_path = os.path.join(parts_dir, "front.pdf")
        fm_texts = render(br, front_matter(meta, toc, {}), fm_path)       # pass 1: placeholder numbers
        pad = lambda n: n + (n % 2)                                      # every part starts on a right-hand page
        pages, cursor = {}, pad(len(fm_texts)) + 1
        pref = next((i for i, t in enumerate(fm_texts) if t.lstrip().startswith("Preface")), None)
        if pref is not None: pages["preface"] = pref + 1
        for ch in toc:
            t = ch_texts[ch["start"]]; pages[ch["start"]] = cursor
            k = 0
            for sid, st in ch["sections"]:
                q = next((i for i in range(k, len(t)) if st[:60] in t[i]), None)
                if q is not None: pages[sid] = cursor + q; k = q
            cursor += pad(len(t))
        fm_texts2 = render(br, front_matter(meta, toc, pages), fm_path)  # pass 2: real numbers
        assert len(fm_texts2) == len(fm_texts), "contents length changed between passes"
        br.close()
    wr = PdfWriter(); W, H = trim[0] * 72, trim[1] * 72
    blank_pages, nonum = set(), set()
    def add(path):
        rd = PdfReader(path)
        for p in rd.pages: wr.add_page(p)
        if len(rd.pages) % 2:
            wr.add_blank_page(width=W, height=H); blank_pages.add(len(wr.pages))
    add(fm_path); nonum |= {1, 2}
    for ch in toc:
        add(os.path.join(parts_dir, ch["pdf"]))
    pdf_path = os.path.join(out_dir, "paperback-interior.pdf")
    with open(pdf_path, "wb") as f: wr.write(f)
    n_pages = len(wr.pages)
    assert gutter_min(n_pages) + 0.125 <= inside, "book grew past the gutter band: raise n_est"
    stamp_running_heads(pdf_path, meta, toc, pages, blank_pages, trim, inside, 0.6, nonum=nonum)
    return pdf_path, {"pages": n_pages, "chapter_starts": {(c["n"] or c["start"]): pages.get(c["start"]) for c in toc}, "preface_page": pages.get("preface"),
                      "inside_margin_in": inside, "scaled_blocks": fits, "passes": 2, "blank_pages": sorted(blank_pages)}


def preflight_pdf(pdf_path, trim, inside_used):
    import pdfplumber
    rep = {"file": os.path.basename(pdf_path)}
    W, H = trim[0] * 72, trim[1] * 72
    with pdfplumber.open(pdf_path) as pdf:
        n = len(pdf.pages)
        rep["page_count"] = n
        rep["page_size_ok"] = all(abs(p.width - W) < 0.6 and abs(p.height - H) < 0.6 for p in pdf.pages)
        gmin = gutter_min(n) * 72; omin = 0.25 * 72
        small, viol, lowdpi, minsize = [], [], [], 99
        for i, p in enumerate(pdf.pages, 1):
            recto = i % 2 == 1
            objs = [(c["x0"], c["top"], c["x1"], c["bottom"]) for c in p.chars if c["text"].strip()]
            objs += [(im["x0"], im["top"], im["x1"], im["bottom"]) for im in p.images]
            for c in p.chars:
                if c["text"].strip():
                    # pdfplumber reports a rotated glyph's width as "size"; for 90-degree text the true em size is the box width
                    sz = c["size"] if c.get("upright", True) else (c["x1"] - c["x0"])
                    minsize = min(minsize, sz)
                    if sz < 6.95: small.append((i, round(sz, 2), c["text"]))
            if objs:
                x0 = min(o[0] for o in objs); x1 = max(o[2] for o in objs); y0 = min(o[1] for o in objs); y1 = max(o[3] for o in objs)
                left_need = gmin if recto else omin; right_need = omin if recto else gmin
                if x0 < left_need - 0.5 or W - x1 < right_need - 0.5 or y0 < omin - 0.5 or H - y1 < omin - 0.5:
                    viol.append((i, round(x0 / 72, 3), round((W - x1) / 72, 3), round(y0 / 72, 3), round((H - y1) / 72, 3)))
            for im in p.images:
                wpt = im["x1"] - im["x0"]
                if wpt > 20 and im.get("srcsize"):
                    dpi = im["srcsize"][0] / (wpt / 72)
                    if dpi < 300: lowdpi.append((i, int(dpi)))
        rep["min_font_pt"] = round(minsize, 2)
        rep["text_under_7pt"] = {"count": len(small), "examples": small[:8]}
        rep["margin_violations"] = viol
        rep["raster_images_under_300dpi"] = lowdpi
    out = subprocess.run(["pdffonts", pdf_path], capture_output=True, text=True).stdout.splitlines()[2:]
    fonts = [l.split() for l in out if l.strip()]
    rep["fonts"] = sorted({f[0].split("+")[-1] for f in fonts})
    rep["fonts_not_embedded"] = [f[0] for f in fonts if "no" in f[-5:-2]]
    rep["type3_fonts"] = sorted({f[0].split("+")[-1] for f in fonts if "Type" in f and f[f.index("Type") + 1] == "3"})
    rep["kdp_min_pages_ok"] = rep["page_count"] >= 24
    rep["gutter_required_in"] = gutter_min(rep["page_count"]); rep["gutter_used_in"] = inside_used
    rep["pass"] = (rep["page_size_ok"] and not rep["margin_violations"] and not rep["fonts_not_embedded"]
                   and not rep["text_under_7pt"]["count"] and not rep["type3_fonts"])
    return rep


# ------------------------------------------------------------------ EPUB (reflowable Kindle)
EPUB_CSS = """
h1,h2,h3,h4{text-align:left;font-family:sans-serif;font-weight:bold}
h1{margin-top:1.2em} h2{margin-top:1.6em} h3.seq-title{margin-top:1.4em}
.chapno{font-family:sans-serif;color:#4A5568}
.outcomes{margin:1em 0} .outcomes b{font-family:sans-serif}
.idea{font-style:italic;border-left:2px solid #9AA6B8;padding-left:.6em}
.eq{text-align:center;margin:1em 0;page-break-inside:avoid} .eq .eq-note{display:block;text-align:left;font-size:.85em;color:#4A5568;margin-top:.4em}
figure{margin:1.2em 0;page-break-inside:avoid;text-align:center}
figcaption{font-style:italic;font-size:.88em;text-align:center;margin:.4em 1em 0}
.figno{font-style:italic}
img{max-width:100%}
img.shot{display:block;max-width:100%;margin:0 auto}
img.fig{display:block;max-width:100%;margin:.3em auto}
img.emoji{height:1em;vertical-align:-0.15em}
aside.tip{background:#F1F4F8;border-left:3px solid #1D7A50;padding:.3em .6em;margin:.6em 0 1.2em;font-size:.92em}
.tiplabel{font-family:sans-serif;font-weight:bold;color:#1D7A50;margin-right:.3em}
.try{border:1px solid #9AA6B8;padding:.4em .6em;margin:1em 0}
.answers li{margin:0 0 1em} .ans-q{font-style:italic;margin:0 0 .2em} .ans-q b,.ans-a b{font-style:normal}
.traps dt{font-weight:bold} .bad{font-family:monospace;color:#C62828}
table.cheat{border-collapse:collapse} table.cheat td,table.cheat th{border:1px solid #C9D1DD;padding:.2em .4em;text-align:left;vertical-align:top}
.mono,code{font-family:monospace}
"""


def build_epub(chapters, meta, out_dir, tex, fonts_css=""):
    from playwright.sync_api import sync_playwright
    from lxml import etree, html as lhtml
    work = os.path.join(out_dir, "epub_build"); shutil.rmtree(work, ignore_errors=True)
    img_out = os.path.join(work, "OEBPS", "images"); os.makedirs(img_out)
    css = open(os.path.join(ASSETS, "print.css")).read()
    chap_docs, shots_total = [], 0
    with sync_playwright() as pw:
        br = pw.chromium.launch()
        for ch in chapters:
            div, secs, _, title = static_chapter(ch["path"], ch, tex, "epub")
            companion_box(div, ch, meta)
            # mark elements to rasterise: story pictures, by-hand rows, wrong boxes outside frames
            targets = div.select("figure.bookfig > .pic")
            for k, e in enumerate(targets):
                e["data-shot"] = f"c{ch['n']}s{k:03d}"
            # absolute paths for local render
            for img in div.select("img"):
                if img.get("data-orig"):
                    img["src"] = os.path.join(os.path.dirname(ch["path"]), img["data-orig"])
            page_html = f'<!doctype html><html><head><meta charset="utf-8"><style>{fonts_css}{css} body{{width:560px;padding:10px}}</style></head><body>{div}</body></html>'
            tmp = os.path.join(work, f"render{ch['n']}.html"); open(tmp, "w").write(page_html)
            pg = br.new_page(viewport={"width": 600, "height": 900}, device_scale_factor=3)
            pg.goto("file://" + tmp); pg.wait_for_timeout(150)
            for e in targets:
                sid = e["data-shot"]
                path = os.path.join(img_out, sid + ".png")
                pg.locator(f'[data-shot="{sid}"]').screenshot(path=path)
                Image.open(path).convert("RGB").save(path, optimize=True)
                shots_total += 1
            pg.close()
            # swap rasterised elements for <img>
            for e in targets:
                fc = e.find_parent("figure").select_one("figcaption")
                alt = fc.get_text(" ", strip=True) if fc else "diagram"
                new = BeautifulSoup(f'<img class="shot" src="images/{e["data-shot"]}.png" alt="{html.escape(alt)}"/>', "html.parser")
                e.replace_with(new)
            # source figures -> JPEG; equations -> PNG copies
            for img in div.select("figure.src-fig img"):
                src = img["src"]; name = f"c{ch['n']}-" + os.path.splitext(os.path.basename(src))[0] + ".jpg"
                im = Image.open(src).convert("RGB")
                if im.width > 1600: im = im.resize((1600, round(im.height * 1600 / im.width)), Image.LANCZOS)
                im.save(os.path.join(img_out, name), "JPEG", quality=85, optimize=True)
                img["src"] = f"images/{name}"; img["class"] = "fig"
                for a in ("data-orig", "width", "height", "style"):
                    if img.has_attr(a): del img[a]
            for img in div.select("img.eqimg, img.txi, img.emoji"):
                name = "eq-" + os.path.basename(img["src"])
                shutil.copy(img["src"], os.path.join(img_out, name)); img["src"] = f"images/{name}"
            for d in div.select("figure.src-fig .imgrow > div"):
                del d["style"]
            # links to local companion files (notebook, workbook) cannot live inside an EPUB:
            # point them at the companion site, or keep only the text when no site URL is set
            for a_ in div.select("a[href]"):
                h_ = a_["href"]
                if h_.startswith(("http:", "https:", "mailto:", "#")) or h_.endswith((".html", ".xhtml")):
                    continue
                if meta.get("companion_url"):
                    a_["href"] = meta["companion_url"].rstrip("/") + "/" + h_
                    if a_.has_attr("download"): del a_["download"]
                else:
                    a_.unwrap()
            # strip attributes Kindle doesn't need
            for e in div.select("[data-src],[data-shot],[aria-label],[role]"):
                for a in ("data-src", "data-shot", "aria-label", "role"):
                    if e.has_attr(a): del e[a]
            frag = lhtml.fragment_fromstring(str(div), create_parent=False)
            xhtml_body = etree.tostring(frag, method="xml", encoding="unicode")
            fname = f"ch{ch['n']:02d}.xhtml"
            doc = ('<?xml version="1.0" encoding="utf-8"?>\n<!DOCTYPE html>\n<html xmlns="http://www.w3.org/1999/xhtml" '
                   'xmlns:epub="http://www.idpf.org/2007/ops" lang="en" xml:lang="en"><head><meta charset="utf-8"/>'
                   f'<title>{html.escape(title)}</title><link rel="stylesheet" type="text/css" href="book.css"/></head>'
                   f'<body epub:type="bodymatter">{xhtml_body}</body></html>')
            open(os.path.join(work, "OEBPS", fname), "w").write(doc)
            chap_docs.append({"file": fname, "title": title, "n": ch["n"], "sections": secs})
        br.close()
    oe = os.path.join(work, "OEBPS")
    open(os.path.join(oe, "book.css"), "w").write(EPUB_CSS + ".parts{width:100%;border-collapse:collapse}.parts td{border:1px solid #ccc;padding:4px;vertical-align:top}.pq,.fsub,.see,.pqq{font-style:italic;color:#555}.qn{color:#2457C5}"
                                                     ".partmap{width:100%;border-collapse:collapse;table-layout:fixed;font-size:.8em}.partmap td{vertical-align:top;text-align:center;padding:2px}"
                                                     ".chbox{border:1px solid #333;background:#EEF1F5;padding:4px;margin:4px 0}.chbox .num{font-weight:bold;margin-right:.3em}.chbox .num:after{content:'.'}"
                                                     ".note{border:1px solid #bbb;padding:2px 8px;margin:.6em 0}.note .nh{text-align:center;font-weight:bold;letter-spacing:.1em}"
                                                     "pre.code{font-family:monospace;font-size:.85em;white-space:pre-wrap;border:1px solid #ddd;padding:4px}"
                                                     ".companion{border:1px solid #ccc;border-left:3px solid #2457C5;padding:2px 8px;margin:.6em 0 1em;font-size:.9em}.companion .cb-h{font-weight:bold;margin:.3em 0 0}.companion ul{margin:.2em 0 .3em 1.2em;padding:0}")
    rp_ = re.sub(r"^https?://", "", (meta.get("repo") or "").rstrip("/")).removesuffix(".git")
    comp = ((f'<p>Interactive edition: <a href="{html.escape(meta["companion_url"])}">{html.escape(re.sub(r"^https?://", "", meta["companion_url"]).rstrip("/"))}</a></p>')
            + (f'<p>Workbooks, notebooks and code: <a href="https://{html.escape(rp_)}">{html.escape(rp_)}</a>, in the {html.escape(meta.get("repo_path", "docs"))} folder, named by chapter number. Each chapter opens with links to its files; every notebook opens in Google Colab in one click.</p>' if rp_ else "")
            ) if meta.get("companion_url") else ""
    front = ('<?xml version="1.0" encoding="utf-8"?>\n<!DOCTYPE html>\n<html xmlns="http://www.w3.org/1999/xhtml" lang="en" xml:lang="en"><head><meta charset="utf-8"/>'
             f'<title>{html.escape(meta["title"])}</title><link rel="stylesheet" type="text/css" href="book.css"/></head><body>'
             f'<h1>{html.escape(meta["title"])}</h1><p>{html.escape(meta.get("subtitle", ""))}</p><p>{html.escape(meta["author"])}</p>'
             f'<p>Copyright © {meta["year"]} {html.escape(meta["author"])}. All rights reserved.</p>'
             '<p>Product names and screenshots of third-party services are trademarks or works of their respective owners. '
             'Numerical examples use hand-picked toy data for teaching.</p>'
             '<h2>How to read this book</h2><p><b>See it</b> boxes walk through an idea one picture at a time. <b>By hand</b> boxes show the actual numbers, with the equation above every block. '
             'Blue tint marks users, amber items, green context, rose learned parameters, violet scores; yellow is the cell the text points at and green a top-k pick.</p>'
             f'{comp}</body></html>')
    open(os.path.join(oe, "front.xhtml"), "w").write(front)
    matter = meta.get("matter") or {}
    def xdoc(title, body):
        frag = lhtml.fragment_fromstring(f"<div>{body}</div>", create_parent=False)
        xb = etree.tostring(frag, method="xml", encoding="unicode")
        return ('<?xml version="1.0" encoding="utf-8"?>\n<!DOCTYPE html>\n<html xmlns="http://www.w3.org/1999/xhtml" lang="en" xml:lang="en"><head><meta charset="utf-8"/>'
                f'<title>{html.escape(title)}</title><link rel="stylesheet" type="text/css" href="book.css"/></head><body><h1>{html.escape(title)}</h1>{xb}</body></html>')
    extra_front, extra_back = [], []
    if matter.get("preface"):
        open(os.path.join(oe, "preface.xhtml"), "w").write(xdoc("Preface", matter["preface"]["html"])); extra_front.append(("preface", "preface.xhtml", "Preface", []))
    if matter.get("faq"):
        open(os.path.join(oe, "faq.xhtml"), "w").write(xdoc(matter["faq"]["title"], matter["faq"]["html"]))
        extra_back.append(("faq", "faq.xhtml", matter["faq"]["title"], [tuple(p) for p in matter["faq"]["parts"]]))
    navli = "".join(f'<li><a href="{c["file"]}">{c["n"]}. {html.escape(c["title"])}</a><ol>' +
                    "".join(f'<li><a href="{c["file"]}#{sid}">{html.escape(st)}</a></li>' for sid, st in c["sections"]) + "</ol></li>" for c in chap_docs)
    nav = ('<?xml version="1.0" encoding="utf-8"?>\n<!DOCTYPE html>\n<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" lang="en" xml:lang="en">'
           '<head><meta charset="utf-8"/><title>Contents</title></head><body><nav epub:type="toc" id="toc"><h1>Contents</h1><ol>'
           f'<li><a href="front.xhtml">{html.escape(meta["title"])}</a></li>'
           + "".join(f'<li><a href="{f}">{html.escape(t)}</a></li>' for _, f, t, _ in extra_front) + navli
           + "".join(f'<li><a href="{f}">{html.escape(t)}</a><ol>' + "".join(f'<li><a href="{f}#{sid}">{html.escape(st)}</a></li>' for sid, st in secs) + '</ol></li>' for _, f, t, secs in extra_back)
           + '</ol></nav></body></html>')
    open(os.path.join(oe, "nav.xhtml"), "w").write(nav)
    uid = "urn:uuid:" + str(uuid.uuid5(uuid.NAMESPACE_URL, meta["title"] + meta["author"]))
    points, po = [], 1
    for _, f, t, _ in extra_front:
        po += 1; points.append(f'<navPoint id="np{po}" playOrder="{po}"><navLabel><text>{html.escape(t)}</text></navLabel><content src="{f}"/></navPoint>')
    for c in chap_docs:
        sub = ""
        for sid, st in c["sections"]:
            po += 1; sub += f'<navPoint id="np{po}" playOrder="{po}"><navLabel><text>{html.escape(st)}</text></navLabel><content src="{c["file"]}#{sid}"/></navPoint>'
        po += 1
        points.append(f'<navPoint id="np{po}" playOrder="{po}"><navLabel><text>{c["n"]}. {html.escape(c["title"])}</text></navLabel><content src="{c["file"]}"/>{sub}</navPoint>')
    for _, f, t, secs in extra_back:
        sub = ""
        for sid, st in secs:
            po += 1; sub += f'<navPoint id="np{po}" playOrder="{po}"><navLabel><text>{html.escape(st)}</text></navLabel><content src="{f}#{sid}"/></navPoint>'
        po += 1; points.append(f'<navPoint id="np{po}" playOrder="{po}"><navLabel><text>{html.escape(t)}</text></navLabel><content src="{f}"/>{sub}</navPoint>')
    ncx = (f'<?xml version="1.0" encoding="utf-8"?>\n<ncx xmlns="http://www.daisy.org/z3986/2005/ncx/" version="2005-1"><head><meta name="dtb:uid" content="{uid}"/>'
           f'<meta name="dtb:depth" content="2"/></head><docTitle><text>{html.escape(meta["title"])}</text></docTitle><navMap>'
           f'<navPoint id="np1" playOrder="1"><navLabel><text>{html.escape(meta["title"])}</text></navLabel><content src="front.xhtml"/></navPoint>{"".join(points)}</navMap></ncx>')
    open(os.path.join(oe, "toc.ncx"), "w").write(ncx)
    items = ['<item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/>',
             '<item id="ncx" href="toc.ncx" media-type="application/x-dtbncx+xml"/>',
             '<item id="css" href="book.css" media-type="text/css"/>',
             '<item id="front" href="front.xhtml" media-type="application/xhtml+xml"/>']
    items += [f'<item id="ch{c["n"]}" href="{c["file"]}" media-type="application/xhtml+xml"/>' for c in chap_docs]
    items += [f'<item id="{k}" href="{f}" media-type="application/xhtml+xml"/>' for k, f, _, _ in extra_front + extra_back]
    for k, f in enumerate(sorted(os.listdir(img_out))):
        mt = "image/png" if f.endswith(".png") else "image/jpeg"
        items.append(f'<item id="img{k}" href="images/{f}" media-type="{mt}"/>')
    spine = ('<itemref idref="front"/>' + "".join(f'<itemref idref="{k}"/>' for k, _, _, _ in extra_front)
             + "".join(f'<itemref idref="ch{c["n"]}"/>' for c in chap_docs) + "".join(f'<itemref idref="{k}"/>' for k, _, _, _ in extra_back))
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    opf = (f'<?xml version="1.0" encoding="utf-8"?>\n<package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="bookid" xml:lang="en">'
           f'<metadata xmlns:dc="http://purl.org/dc/elements/1.1/"><dc:identifier id="bookid">{uid}</dc:identifier>'
           f'<dc:title>{html.escape(meta["title"])}</dc:title><dc:creator>{html.escape(meta["author"])}</dc:creator><dc:language>en</dc:language>'
           f'<meta property="dcterms:modified">{now}</meta></metadata><manifest>{"".join(items)}</manifest>'
           f'<spine toc="ncx">{spine}</spine></package>')
    open(os.path.join(oe, "content.opf"), "w").write(opf)
    os.makedirs(os.path.join(work, "META-INF"), exist_ok=True)
    open(os.path.join(work, "META-INF", "container.xml"), "w").write(
        '<?xml version="1.0"?>\n<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">'
        '<rootfiles><rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml"/></rootfiles></container>')
    epub_path = os.path.join(out_dir, "kindle-ebook.epub")
    with zipfile.ZipFile(epub_path, "w") as z:
        z.writestr(zipfile.ZipInfo("mimetype"), "application/epub+zip", compress_type=zipfile.ZIP_STORED)
        for root, _, files in os.walk(work):
            for f in files:
                full = os.path.join(root, f); rel = os.path.relpath(full, work)
                if rel.startswith("render") or rel == "mimetype": continue
                z.write(full, rel, compress_type=zipfile.ZIP_DEFLATED)
    return epub_path, {"chapters": len(chap_docs), "rasterised_pictures": shots_total}


def preflight_epub(epub_path):
    from lxml import etree
    rep = {"file": os.path.basename(epub_path), "size_mb": round(os.path.getsize(epub_path) / 1e6, 2)}
    bad_xml, scripts, svgs, alpha, missing, no_alt = [], 0, 0, [], [], 0
    with zipfile.ZipFile(epub_path) as z:
        names = set(z.namelist())
        rep["mimetype_first_uncompressed"] = z.infolist()[0].filename == "mimetype" and z.infolist()[0].compress_type == zipfile.ZIP_STORED
        for n in names:
            if n.endswith((".xhtml", ".opf", ".ncx", ".xml")):
                data = z.read(n)
                try:
                    root = etree.fromstring(data)
                except Exception as e:
                    bad_xml.append((n, str(e)[:120])); continue
                if n.endswith(".xhtml"):
                    ns = {"x": "http://www.w3.org/1999/xhtml"}
                    scripts += len(root.findall(".//x:script", ns))
                    svgs += len(root.findall(".//{http://www.w3.org/2000/svg}svg"))
                    for img in root.findall(".//x:img", ns):
                        src = os.path.normpath(os.path.join(os.path.dirname(n), img.get("src")))
                        if src not in names: missing.append(src)
                        if not img.get("alt"): no_alt += 1
                    for a in root.findall(".//x:a", ns):
                        h = a.get("href", "")
                        if h and not h.startswith(("http", "mailto")):
                            f = os.path.normpath(os.path.join(os.path.dirname(n), h.split("#")[0])) if h.split("#")[0] else n
                            if f not in names: missing.append(h)
            if n.endswith(".png"):
                im = Image.open(z.open(n))
                if im.mode in ("RGBA", "LA", "P") and ("A" in im.mode or "transparency" in im.info): alpha.append(n)
    rep.update({"xml_errors": bad_xml, "scripts": scripts, "inline_svg": svgs, "images_with_transparency": alpha,
                "broken_refs": missing, "images_without_alt": no_alt})
    rep["pass"] = rep["mimetype_first_uncompressed"] and not bad_xml and not scripts and not svgs and not alpha and not missing
    rep["next_step"] = "Open in Kindle Previewer (free, from Amazon) before uploading; epubcheck if available."
    return rep


FALLBACK_FONTS = {   # static files that embed as CID TrueType (never Type 3)
    "BookSerif": {"400normal": "crosextra/Caladea-Regular.ttf", "700normal": "crosextra/Caladea-Bold.ttf",
                  "400italic": "crosextra/Caladea-Italic.ttf", "700italic": "crosextra/Caladea-BoldItalic.ttf"},
    "BookSans": {"400normal": "crosextra/Carlito-Regular.ttf", "700normal": "crosextra/Carlito-Bold.ttf",
                 "400italic": "crosextra/Carlito-Italic.ttf", "700italic": "crosextra/Carlito-BoldItalic.ttf"},
    "BookMono": {"400normal": "dejavu/DejaVuSansMono.ttf", "700normal": "dejavu/DejaVuSansMono-Bold.ttf",
                 "400italic": "dejavu/DejaVuSansMono-Oblique.ttf", "700italic": "dejavu/DejaVuSansMono-BoldOblique.ttf"},
}
DESIGN_FONTS = {"BookSerif": "SourceSerif4", "BookSans": "SourceSans3", "BookMono": "JetBrainsMono"}


def book_fonts_css(fonts_dir, sys_root="/usr/share/fonts/truetype"):
    """@font-face rules for the print edition's three families.
    Uses the design fonts' STATIC files from book/fonts/ when present (e.g. SourceSerif4-Bold.ttf), otherwise
    the safe fallbacks above. Never relies on whatever is installed: a system variable font (file name with
    '[wght]') would be embedded as Type 3, which print shops can reject."""
    css = []
    have = sorted(os.listdir(fonts_dir)) if os.path.isdir(fonts_dir) else []
    for fam, files in FALLBACK_FONTS.items():
        for key, fallback in files.items():
            wt, st = key[:3], key[3:]
            want = DESIGN_FONTS[fam]
            tag = {"400normal": "Regular", "700normal": "Bold", "400italic": "Italic", "700italic": "BoldItalic"}[key]
            mine = [f for f in have if f.startswith(want) and "[" not in f and os.path.splitext(f)[0].endswith("-" + tag)]
            path = os.path.join(fonts_dir, mine[0]) if mine else os.path.join(sys_root, fallback)
            css.append(f'@font-face{{font-family:"{fam}";src:url("file://{path}");font-weight:{wt};font-style:{st}}}')
    # last-resort glyph coverage (super/subscripts, arrows, math symbols): a static font, so a missing glyph never
    # falls through to a system variable font, which would embed as Type 3
    for wt, f in (("400", "dejavu/DejaVuSans.ttf"), ("700", "dejavu/DejaVuSans-Bold.ttf")):
        css.append(f'@font-face{{font-family:"BookSymbols";src:url("file://{os.path.join(sys_root, f)}");font-weight:{wt};font-style:normal}}')
    return "".join(css)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--book", required=True); ap.add_argument("--out", required=True)
    ap.add_argument("--trim", default="7x10", choices=sorted(TRIMS))
    ap.add_argument("--title"); ap.add_argument("--subtitle"); ap.add_argument("--author"); ap.add_argument("--year")
    ap.add_argument("--companion-url"); ap.add_argument("--isbn")
    ap.add_argument("--repo", default="", help="GitHub repository URL; companion links then open files on GitHub and in Colab")
    ap.add_argument("--repo-branch", default="main"); ap.add_argument("--repo-path", default="docs", help="folder of the site files inside the repository")
    ap.add_argument("--no-pdf", action="store_true"); ap.add_argument("--no-epub", action="store_true")
    a = ap.parse_args()
    a.book, a.out = os.path.abspath(a.book), os.path.abspath(a.out)
    man = json.load(open(os.path.join(a.book, "book_manifest.json")))
    m = man.get("meta", {})
    meta = {"title": a.title or m.get("title") or man["book_title"], "subtitle": a.subtitle or m.get("subtitle", ""),
            "author": a.author or m.get("author", "[Author name]"), "year": a.year or m.get("year", str(datetime.now().year)),
            "companion_url": a.companion_url or m.get("companion_url", ""), "isbn": a.isbn or m.get("isbn", "")}
    meta.update({"repo": a.repo, "repo_branch": a.repo_branch, "repo_path": a.repo_path})
    mp = os.path.join(a.book, "matter.json")       # optional preface (front) and FAQ (back), built by the book's build_matter.py
    if os.path.exists(mp): meta["matter"] = json.load(open(mp))
    os.makedirs(a.out, exist_ok=True)
    chapters = [{"n": c["n"], "path": os.path.join(a.book, c["file"])} for c in man["chapters"]]
    tex = Tex(os.path.join(a.out, "tex_cache"))
    fonts_css = book_fonts_css(os.path.join(a.book, "fonts"))
    report = {"meta": meta, "trim": a.trim}
    if not a.no_pdf:
        pdf, info = build_print(chapters, meta, a.out, TRIMS[a.trim], tex, fonts_css)
        report["print_build"] = info
        report["print_preflight"] = preflight_pdf(pdf, TRIMS[a.trim], info["inside_margin_in"])
    if not a.no_epub:
        ep, info = build_epub(chapters, meta, a.out, tex, fonts_css)
        report["epub_build"] = info
        report["epub_preflight"] = preflight_epub(ep)
    report["equations_typeset"] = len(tex.done)
    json.dump(report, open(os.path.join(a.out, "preflight.json"), "w"), indent=1, default=str)
    print(json.dumps(report, indent=1, default=str))


if __name__ == "__main__":
    main()
