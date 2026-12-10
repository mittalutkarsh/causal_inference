"""Turn a reference file (pdf, pptx, docx, html, md) into library/<slug>/ for research and citation.

    python scripts/extract_library.py <file> [--slug NAME]      (make library SRC=<file> [SLUG=NAME])
    python scripts/extract_library.py --selftest

Writes source.md, outline.md, links.csv, links.md, figures/ (+ index.md), meta.json, a summary.md stub
(never overwritten: Claude writes it) and original/<file>. Library material is third-party by default:
never copy its sentences or figures into an article (engine.check enforces this).
"""
import collections, csv, datetime, json, re, shutil, subprocess, sys, tempfile
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit

ROOT = Path(__file__).resolve().parent.parent

# ---------------------------------------------------------------- links: normalise + categorise
ARXIV = re.compile(r"arxiv\.org/(?:abs|pdf)/([a-z\-]+(?:\.[A-Z]{2})?/\d{7}|\d{4}\.\d{4,5})(?:v\d+)?(?:\.pdf)?", re.I)
PAPER = ("arxiv.org", "aclanthology.org", "aclweb.org", "neurips.cc", "nips.cc", "openreview.net", "proceedings.mlr.press",
         "jmlr.org", "dl.acm.org", "ieeexplore.ieee.org", "link.springer.com", "sciencedirect.com", "semanticscholar.org",
         "thecvf.com", "biorxiv.org", "medrxiv.org", "nature.com", "science.org", "ojs.aaai.org", "ijcai.org", "papers.ssrn.com")
CODE = ("github.com", "gitlab.com", "bitbucket.org", "colab.research.google.com", "kaggle.com")
VIDEO = ("youtube.com", "youtu.be", "vimeo.com")
REFERENCE = ("wikipedia.org", "wiktionary.org", "britannica.com")
DOCS = ("readthedocs.io", "readthedocs.org", "pytorch.org", "tensorflow.org", "scikit-learn.org", "keras.io", "numpy.org",
        "pandas.pydata.org", "scipy.org", "python.org", "spark.apache.org", "xgboost.ai", "catboost.ai")
ASSET = ("substackcdn.com", "codecogs.com", "imgur.com", "googleusercontent.com", "miro.medium.com", "cdn-images-1.medium.com",
         "gstatic.com", "cloudfront.net", "giphy.com", "wp.com", "pinimg.com", "twimg.com")
IMG_EXT = (".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp", ".bmp")

def _host_in(host, domains): return any(host == d or host.endswith("." + d) for d in domains)

def normalise(url):
    """https, no www., no trailing slash; arXiv pdf/abs with or without version -> https://arxiv.org/abs/<id>."""
    url = url.strip()
    m = ARXIV.search(url)
    if m: return f"https://arxiv.org/abs/{m.group(1)}"
    s = urlsplit(url if "://" in url else "https://" + url)
    host = s.netloc.lower()
    host = host[4:] if host.startswith("www.") else host
    path = s.path.rstrip("/") if s.path not in ("", "/") else ""
    return urlunsplit(("https" if s.scheme in ("http", "https", "") else s.scheme, host, path, s.query, s.fragment))

def domain(url): return urlsplit(url).netloc.lower().removeprefix("www.")

def categorise(url):
    host, path = domain(url), urlsplit(url).path.lower()
    if path.endswith(".pdf"): return "paper"   # before ASSET: a PDF on a CDN host is still a paper
    if _host_in(host, ASSET) or path.endswith(IMG_EXT): return "asset"
    if _host_in(host, PAPER): return "paper"
    if _host_in(host, CODE): return "code"
    if _host_in(host, VIDEO): return "video"
    if _host_in(host, REFERENCE): return "reference"
    if (_host_in(host, DOCS) or host.startswith(("docs.", "developer.", "developers.")) or "/docs" in path
            or (host == "huggingface.co" and path.startswith("/docs"))): return "docs"
    return "article"

CATS = ["paper", "code", "video", "reference", "docs", "article", "asset"]

# ---------------------------------------------------------------- document model
# blocks: dicts with page (int or None), top (float, position within page), kind in heading/text/link/image
def heading(page, top, level, text): return dict(page=page, top=top, kind="heading", level=level, text=text)
def para(page, top, text): return dict(page=page, top=top, kind="text", text=text)
def link(page, top, uri, anchor): return dict(page=page, top=top, kind="link", uri=uri, anchor=" ".join(anchor.split()))
def image(page, top, data, ext, w, h): return dict(page=page, top=top, kind="image", data=data, ext=ext, w=w, h=h)

# ---------------------------------------------------------------- PDF
def read_pdf(path):
    import pdfplumber, logging
    logging.getLogger("pdfminer").setLevel(logging.ERROR)
    from pdfminer.pdfdocument import PDFDocument
    from pdfminer.pdfparser import PDFParser
    blocks, meta = [], {}
    with open(path, "rb") as fh:
        doc = PDFDocument(PDFParser(fh))
        info = doc.info[0] if doc.info else {}
        dec = lambda v: v.decode("utf-8", "ignore") if isinstance(v, bytes) else (str(v) if v else None)
        meta = dict(title=dec(info.get("Title")), author=dec(info.get("Author")))
        try: outline = [(lvl, t) for lvl, t, *_ in doc.get_outlines()]
        except Exception: outline = []
    with pdfplumber.open(path) as pdf:
        meta["pages"] = len(pdf.pages)
        pages = []
        for pg in pdf.pages:
            lines = []
            for ln in pg.extract_text_lines(x_tolerance=1.5, return_chars=True):
                alnum = [c for c in ln["chars"] if c["text"].isalnum()]
                if not alnum: continue
                size = collections.Counter(round(c["size"], 1) for c in alnum).most_common(1)[0][0]
                bold = all("Bold" in c["fontname"] for c in alnum)
                lines.append(dict(text=ln["text"].strip(), top=ln["top"], bottom=ln["bottom"], size=size, bold=bold))
            pages.append((pg, lines))
        sizes = collections.Counter()
        for _, lines in pages:
            for l in lines: sizes[l["size"]] += len(l["text"])
        body = sizes.most_common(1)[0][0]
        big = sorted({l["size"] for _, ls in pages for l in ls if l["size"] >= body * 1.2}, reverse=True)
        level_of = {s: i + 1 for i, s in enumerate(big)}
        bold_level = len(big) + 1          # bold lines a bit larger than body are the next level down
        use_outline = bool(outline)        # shortcut: with an outline, headings still come from font size; the outline only replaces outline.md
        for pg, lines in pages:
            n, H = pg.page_number, float(pg.height)
            cur, last_bottom = [], None
            def flush():
                if cur: blocks.append(para(n, cur[0]["top"], " ".join(x["text"] for x in cur)))
                cur.clear()
            prev_head = None
            for l in lines:
                if re.fullmatch(r"\d{1,4}", l["text"]) and (l["top"] < H * 0.08 or l["top"] > H * 0.92): continue   # page number
                lvl = level_of.get(l["size"]) or (bold_level if l["bold"] and l["size"] > body and len(l["text"]) < 120 else None)
                if lvl:
                    flush()
                    if prev_head and prev_head["level"] == lvl and l["top"] - last_bottom < l["size"]:   # wrapped heading
                        prev_head["text"] += " " + l["text"]
                    else:
                        prev_head = heading(n, l["top"], lvl, l["text"]); blocks.append(prev_head)
                else:
                    prev_head = None
                    if cur and last_bottom is not None and l["top"] - last_bottom > (l["bottom"] - l["top"]) * 0.9: flush()
                    cur.append(l)
                last_bottom = l["bottom"]
            flush()
            prev = None   # a link that wraps onto the next line is two annotations: join them into one
            # shortcut: a link wrapping across a page break still counts twice; join across pages if that matters
            for h in sorted((h for h in pg.hyperlinks if h.get("uri")), key=lambda h: (h["top"], h["x0"])):  # no uri = internal jump (contents page)
                box = (max(h["x0"] - 1, 0), max(h["top"] - 1, 0), min(h["x1"] + 1, float(pg.width)), min(h["bottom"] + 1, H))
                try: anchor = pg.within_bbox(box).extract_text(x_tolerance=1.5) or ""
                except Exception: anchor = ""
                if prev and prev[0]["uri"] == h["uri"] and 0 <= h["top"] - prev[1] < (h["bottom"] - h["top"]) * 1.2:
                    prev[0]["anchor"] = " ".join((prev[0]["anchor"] + " " + anchor).split()); prev[1] = h["bottom"]; continue
                b = link(n, h["top"], h["uri"], anchor); blocks.append(b); prev = [b, h["bottom"]]
        meta["outline_from"] = "pdf outline" if use_outline else f"font sizes (body {body} pt; headings {big} pt + bold)"
        meta["pdf_outline"] = outline
        # images: pdfimages -list tells image vs smask; pdfplumber gives the position on the page
        lst = subprocess.run(["pdfimages", "-list", str(path)], capture_output=True, text=True, check=True).stdout.splitlines()[2:]
        rows = [r.split() for r in lst if r.strip()]
        with tempfile.TemporaryDirectory() as td:
            subprocess.run(["pdfimages", "-png", "-p", str(path), f"{td}/img"], check=True)
            files = {int(f.stem.split("-")[2]): f for f in Path(td).glob("img-*.png")}
            by_page = collections.defaultdict(list)
            for i, r in enumerate(rows):
                nxt = rows[i + 1] if i + 1 < len(rows) else None
                mask = int(nxt[1]) if nxt and nxt[2] == "smask" and nxt[10] == r[10] else None
                if r[2] == "image": by_page[int(r[0])].append(dict(num=int(r[1]), w=int(r[3]), h=int(r[4]), mask=mask))
            for p, imgs in by_page.items():
                placed = sorted(pdf.pages[p - 1].images, key=lambda i: (i["top"], i["x0"]))
                tops = [i["top"] for i in placed] if len(placed) == len(imgs) else [None] * len(imgs)
                for im, top in zip(imgs, tops):
                    f = files.get(im["num"])
                    if f: blocks.append(image(p, top if top is not None else float(pdf.pages[p - 1].height), _flatten(f, files.get(im["mask"])), "png", im["w"], im["h"]))
    return blocks, meta

def _flatten(f, mask):
    """Paint an image onto white through its soft mask; without this, black-ink equations on a transparent ground save as solid black."""
    if not mask: return f.read_bytes()
    from PIL import Image; import io
    rgb, a = Image.open(f).convert("RGB"), Image.open(mask).convert("L")
    if a.size != rgb.size: a = a.resize(rgb.size)
    out = Image.new("RGB", rgb.size, "white"); out.paste(rgb, mask=a)
    buf = io.BytesIO(); out.save(buf, "PNG"); return buf.getvalue()

# ---------------------------------------------------------------- PPTX
def read_pptx(path):
    from pptx import Presentation
    from pptx.enum.shapes import MSO_SHAPE_TYPE
    pr = Presentation(path); blocks = []
    for n, s in enumerate(pr.slides, 1):
        title = s.shapes.title.text_frame.text.strip() if s.shapes.title is not None and s.shapes.title.has_text_frame else ""
        blocks.append(heading(n, 0, 1, title or f"Slide {n}"))
        for sh in s.shapes:    # shortcut: shapes inside groups are skipped; add recursion if decks use groups
            top = float(sh.top or 0)
            if sh.has_text_frame and sh != s.shapes.title and sh.text_frame.text.strip():
                blocks.append(para(n, top, sh.text_frame.text.strip()))
            if sh.has_text_frame:
                for p in sh.text_frame.paragraphs:
                    for r in p.runs:
                        if r.hyperlink.address: blocks.append(link(n, top, r.hyperlink.address, r.text))
            try:
                if sh.click_action.hyperlink.address: blocks.append(link(n, top, sh.click_action.hyperlink.address, sh.name))
            except Exception: pass
            if sh.shape_type == MSO_SHAPE_TYPE.PICTURE:
                blocks.append(image(n, top, sh.image.blob, sh.image.ext, *sh.image.size))
        if s.has_notes_slide and s.notes_slide.notes_text_frame.text.strip():
            blocks.append(para(n, 1e9, "Speaker notes: " + s.notes_slide.notes_text_frame.text.strip()))
    return blocks, dict(title=pr.core_properties.title or None, author=pr.core_properties.author or None, pages=len(pr.slides))

# ---------------------------------------------------------------- DOCX
def read_docx(path):
    import docx
    from docx.oxml.ns import qn
    d = docx.Document(path); blocks = []; k = 0
    for p in d.paragraphs:
        k += 1; style = (p.style.name if p.style is not None else "") or ""
        m = re.match(r"Heading (\d)", style)
        text = p.text.strip()
        if text and (m or style == "Title"): blocks.append(heading(None, k, int(m.group(1)) if m else 1, text))
        elif text: blocks.append(para(None, k, text))
        for hl in p._p.iter(qn("w:hyperlink")):
            rid = hl.get(qn("r:id"))
            if rid and rid in d.part.rels and d.part.rels[rid].is_external:
                blocks.append(link(None, k, d.part.rels[rid].target_ref, "".join(t.text or "" for t in hl.iter(qn("w:t")))))
        for blip in p._p.iter(qn("a:blip")):
            part = d.part.related_parts.get(blip.get(qn("r:embed")))
            if part is not None:
                from PIL import Image; import io
                w, h = Image.open(io.BytesIO(part.blob)).size
                blocks.append(image(None, k, part.blob, part.partname.ext, w, h))
    cp = d.core_properties
    return blocks, dict(title=cp.title or None, author=cp.author or None, pages=None)

# ---------------------------------------------------------------- HTML / MD
def _local_image(src, base):
    import base64
    if src.startswith("data:image/"):
        head, _, b64 = src.partition(",")
        return base64.b64decode(b64), head.split("/")[1].split(";")[0]
    f = (base / src).resolve()
    return (f.read_bytes(), f.suffix.lstrip(".")) if "://" not in src and f.is_file() else (None, None)

def _img_block(k, data, ext):
    from PIL import Image; import io
    try: w, h = Image.open(io.BytesIO(data)).size
    except Exception: w = h = 0
    return image(None, k, data, ext, w, h)

def read_html(path):
    from bs4 import BeautifulSoup
    soup = BeautifulSoup(Path(path).read_text(encoding="utf-8", errors="ignore"), "html.parser")
    for t in soup(["script", "style", "nav", "footer"]): t.decompose()
    root = soup.find("main") or soup.find("article") or soup.body or soup
    blocks = []
    for k, el in enumerate(root.find_all(["h1", "h2", "h3", "h4", "h5", "h6", "p", "li", "pre", "blockquote", "figcaption", "img"]), 1):
        if el.name == "img":
            src = el.get("src", ""); data, ext = _local_image(src, Path(path).parent)
            blocks.append(_img_block(k, data, ext) if data else link(None, k, src, el.get("alt", "")))
            continue
        if el.find_parent(["li", "blockquote"]) and el.name == "p": pass
        text = " ".join(el.get_text(" ").split())
        if el.name[0] == "h": blocks.append(heading(None, k, int(el.name[1]), text))
        elif text: blocks.append(para(None, k, text))
        for a in el.find_all("a", href=True):
            if a["href"].startswith(("http://", "https://")): blocks.append(link(None, k, a["href"], a.get_text(" ")))
    t = soup.find("title"); a = soup.find("meta", attrs={"name": "author"})
    return blocks, dict(title=t.get_text().strip() if t else None, author=a.get("content") if a else None, pages=None)

def read_md(path):
    blocks, cur, base = [], [], Path(path).parent
    def flush(k):
        if cur: blocks.append(para(None, k, " ".join(cur))); cur.clear()
    for k, line in enumerate(Path(path).read_text(encoding="utf-8", errors="ignore").splitlines(), 1):
        m = re.match(r"(#{1,6})\s+(.*)", line)
        if m: flush(k); blocks.append(heading(None, k, len(m.group(1)), m.group(2).strip()))
        elif line.strip(): cur.append(line.strip())
        else: flush(k)
        for alt, src in re.findall(r"!\[([^\]]*)\]\(([^)\s]+)", line):
            data, ext = _local_image(src, base)
            blocks.append(_img_block(k, data, ext) if data else link(None, k, src, alt))
        for txt, url in re.findall(r"(?<!!)\[([^\]]*)\]\((https?://[^)\s]+)", line): blocks.append(link(None, k, url, txt))
        for url in re.findall(r"(?<![(\[<])\b(https?://[^\s)>\]]+)", line):
            if f"]({url}" not in line: blocks.append(link(None, k, url, url))
    flush(k + 1 if 'k' in dir() else 0)
    return blocks, dict(title=next((b["text"] for b in blocks if b["kind"] == "heading"), None), author=None, pages=None)

READERS = {".pdf": read_pdf, ".pptx": read_pptx, ".docx": read_docx, ".html": read_html, ".htm": read_html, ".md": read_md, ".markdown": read_md}

# ---------------------------------------------------------------- writers
def slugify(s): return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-") or "source"

def write_library(src, slug):
    src = Path(src).expanduser().resolve()
    reader = READERS.get(src.suffix.lower())
    if not reader: sys.exit(f"unsupported type {src.suffix}; accepted: {', '.join(sorted(READERS))}")
    out = ROOT / "library" / slug
    blocks, meta = reader(src)
    out.mkdir(parents=True, exist_ok=True)
    (out / "original").mkdir(exist_ok=True); shutil.copy2(src, out / "original" / src.name)
    figdir = out / "figures"; shutil.rmtree(figdir, ignore_errors=True); figdir.mkdir()
    blocks.sort(key=lambda b: (b["page"] or 0, b["top"] if b["top"] is not None else 0, b["kind"] != "heading"))
    unit = "slide" if src.suffix.lower() == ".pptx" else "page"
    md, outline, links, figs = [f"<!-- library/{slug}: third-party reference. Never copy into an article. -->", ""], [], [], []
    chapter = section = "(before the first heading)"; page = object()
    for b in blocks:
        if b["page"] != page and b["page"] is not None and b["kind"] in ("heading", "text", "image"):
            md += [f"<!-- {unit} {b['page']} -->", ""]; page = b["page"]
        if b["kind"] == "heading":
            md += ["#" * b["level"] + " " + b["text"], ""]
            outline.append((b["level"], b["text"], b["page"]))
            section = b["text"]
            if b["level"] == 1: chapter = b["text"]
        elif b["kind"] == "text": md += [b["text"], ""]
        elif b["kind"] == "link": links.append(dict(b, chapter=chapter, section=section))
        elif b["kind"] == "image":
            name = f"{unit[0]}{b['page']:03d}-{sum(1 for f in figs if f['page'] == b['page']) + 1:02d}.{b['ext']}" if b["page"] else f"img-{len(figs) + 1:03d}.{b['ext']}"
            (figdir / name).write_bytes(b["data"]); figs.append(dict(file=name, page=b["page"], w=b["w"], h=b["h"], heading=section, chapter=chapter))
            md += [f"*[figure: figures/{name}]*", ""]
    (out / "source.md").write_text("\n".join(md), encoding="utf-8")
    ol = [f"# Outline: {meta.get('title') or src.stem}", "", f"Headings from {meta.get('outline_from', 'document styles')}.", ""]
    ol += [f"{'  ' * (lvl - 1)}- {t}" + (f" ({unit} {p})" if p else "") for lvl, t, p in outline]
    (out / "outline.md").write_text("\n".join(ol) + "\n", encoding="utf-8")

    # links: one row per normalised URL; keep check_links.py results across re-extracts
    old = {}
    if (out / "links.csv").exists():
        old = {r["url"]: r for r in csv.DictReader(open(out / "links.csv", encoding="utf-8"))}
    uniq = {}
    for l in links:
        u = normalise(l["uri"])
        r = uniq.setdefault(u, dict(url=u, category=categorise(u), domain=domain(u), anchor=l["anchor"], chapter=l["chapter"], section=l["section"],
                                    page=l["page"] or "", pages=[], occurrences=0, original_url=l["uri"]))
        r["occurrences"] += 1
        if l["page"] and l["page"] not in r["pages"]: r["pages"].append(l["page"])
        if not r["anchor"] and l["anchor"]: r["anchor"] = l["anchor"]
    rows = list(uniq.values())
    cols = ["url", "category", "domain", "anchor", "chapter", "section", "page", "pages", "occurrences", "original_url", "status", "checked"]
    with open(out / "links.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols); w.writeheader()
        for r in rows:
            w.writerow(dict(r, pages=" ".join(map(str, r["pages"])), status=old.get(r["url"], {}).get("status", ""), checked=old.get(r["url"], {}).get("checked", "")))
    lm = [f"# Links: {meta.get('title') or src.stem}", "", f"{len(links)} links found, {len(rows)} unique after normalising. "
          "Grouped by chapter, then category. `asset` links are image or equation hosts, not references.", ""]
    by_ch = collections.defaultdict(list)
    for r in rows: by_ch[r["chapter"]].append(r)
    for ch, rs in by_ch.items():
        lm += [f"## {ch}", ""]
        for c in CATS:
            sel = [r for r in rs if r["category"] == c]
            if not sel: continue
            lm += [f"### {c}" + (" (not references)" if c == "asset" else ""), ""]
            for r in sel:
                a = (r["anchor"] or r["domain"]).replace("[", "(").replace("]", ")")
                lm.append(f"- [{a}]({r['url']}) · {unit} {r['page']}" + (f" · ×{r['occurrences']}" if r["occurrences"] > 1 else "") + f" · {r['section']}")
            lm.append("")
    sys.path.insert(0, str(Path(__file__).resolve().parent)); from check_links import mark_md
    lm[2] += " Links tagged **dead** or **blocked** failed the last `make links`; untagged links passed it or were never checked."
    (out / "links.md").write_text(mark_md("\n".join(lm), {u: r.get("status", "") for u, r in old.items()}), encoding="utf-8")

    notes_f = out / "figure-notes.json"
    notes = json.loads(notes_f.read_text()) if notes_f.exists() else {}
    fi = [f"# Figures: {meta.get('title') or src.stem}", "", "Images stay on this machine (figures/ is git-ignored); this index is committed. "
          "Descriptions come from figure-notes.json.", "", f"| file | {unit} | size | nearest heading | description |", "|---|---|---|---|---|"]
    for f in figs:
        fi.append(f"| {f['file']} | {f['page'] or ''} | {f['w']}×{f['h']} | {f['heading']} | {notes.get(f['file'], '(not described yet)')} |")
    (figdir / "index.md").write_text("\n".join(fi) + "\n", encoding="utf-8")

    if not (out / "summary.md").exists():
        chs = [t for lvl, t, _ in outline if lvl == 1] or ["(whole source)"]
        (out / "summary.md").write_text("\n".join([f"# Summary: {meta.get('title') or src.stem}", "", "Key ideas in our own words, no copied sentences.", ""]
                                                  + sum(([f"## {c}", "", "(to write)", ""] for c in chs), []) + ["## Article ideas", "", "(to write)", ""]), encoding="utf-8")
    words = len(re.sub(r"<!--.*?-->|\*\[figure:[^\]]*\]\*", " ", "\n".join(md)).split())
    m = dict(title=meta.get("title"), author=meta.get("author"), source_path=str(src), source_file=src.name, slug=slug,
             extracted=datetime.date.today().isoformat(), rights="third-party",
             use="research and citation only; never copy sentences or figures into an article; links may be cited",
             headings_from=meta.get("outline_from", "document styles"),
             counts=dict(pages=meta.get("pages"), words=words, headings=len(outline), chapters=sum(1 for o in outline if o[0] == 1),
                         links_found=len(links), links_unique=len(rows), links_by_category=dict(collections.Counter(r["category"] for r in rows)),
                         figures=len(figs), figures_described=sum(1 for f in figs if f["file"] in notes)))
    (out / "meta.json").write_text(json.dumps(m, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(m["counts"], indent=1)); print(f"-> {out.relative_to(ROOT)}/")

# ---------------------------------------------------------------- self-test
def selftest():
    n = normalise
    assert n("http://arxiv.org/pdf/1706.03762v5.pdf") == n("https://arxiv.org/abs/1706.03762") == "https://arxiv.org/abs/1706.03762"
    assert n("https://arxiv.org/pdf/hep-th/9901001v2") == "https://arxiv.org/abs/hep-th/9901001"
    assert n("http://www.github.com/dmlc/xgboost/") == "https://github.com/dmlc/xgboost"
    cases = {"https://arxiv.org/abs/1706.03762": "paper", "https://aclanthology.org/N19-1423.pdf": "paper", "https://openreview.net/forum?id=x": "paper",
             "https://proceedings.neurips.cc/paper/2017/x.html": "paper", "https://github.com/dmlc/xgboost": "code", "https://youtu.be/abc": "video",
             "https://www.youtube.com/watch?v=abc": "video", "https://en.wikipedia.org/wiki/Softmax": "reference", "https://lightgbm.readthedocs.io/en/v3": "docs",
             "https://pytorch.org/docs/stable/nn.html": "docs", "https://substackcdn.com/image/fetch/x.png": "asset", "https://latex.codecogs.com/svg.image?x": "asset",
             "https://example.com/pic.JPG": "asset", "https://jalammar.github.io/illustrated-transformer": "article", "https://towardsdatascience.com/x": "article",
             "https://static.googleusercontent.com/media/research.google.com/en//pubs/archive/a.pdf": "paper"}
    for u, c in cases.items(): assert categorise(n(u)) == c, (u, categorise(n(u)), c)
    assert slugify("AI edge.pdf") == "ai-edge-pdf"
    print("selftest ok:", len(cases) + 4, "cases")

if __name__ == "__main__":
    if "--selftest" in sys.argv: selftest(); sys.exit()
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args: sys.exit(__doc__)
    slug = sys.argv[sys.argv.index("--slug") + 1] if "--slug" in sys.argv and sys.argv[sys.argv.index("--slug") + 1:] else ""
    if slug in args: args.remove(slug)
    write_library(args[0], slugify(slug) if slug else slugify(Path(args[0]).stem))
