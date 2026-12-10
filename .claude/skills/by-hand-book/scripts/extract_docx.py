#!/usr/bin/env python3
"""Extract a book page (.docx) into ordered blocks + images, preserving the author's text verbatim.

Usage:
  python3 extract_docx.py page.docx --chapter 1 --out <book root>

Writes:
  <out>/build/chNN/content.json
  <out>/book/assets/chNN/imgKK.webp           (web copy, max 1400px wide)
  <out>/book/assets/chNN/original/imgKK.<ext>  (untouched original bytes)

Block types: heading(level), para, li(list, level), figure(images[], caption), table(rows).
Consecutive image-only paragraphs form ONE figure. An italic paragraph (or one styled Caption)
directly after a figure becomes that figure's caption.
"""
import argparse, html, json, os, re, sys
from io import BytesIO

import docx
from docx.oxml.ns import qn
from PIL import Image

W_MAX = 1400
PLACEHOLDER = re.compile(r"^(here is a sample image caption\.?|insert (a )?caption( here)?\.?|caption goes here\.?|lorem ipsum.*|sample caption\.?)$", re.I)


def run_html(r):
    t = "".join(
        (n.text or "") if n.tag == qn("w:t") else ("\n" if n.tag in (qn("w:br"), qn("w:cr")) else ("\t" if n.tag == qn("w:tab") else ""))
        for n in r.iter() if n.tag in (qn("w:t"), qn("w:br"), qn("w:cr"), qn("w:tab"))
    )
    if not t:
        return "", ""
    rpr = r.find(qn("w:rPr"))
    def on(tag):
        if rpr is None:
            return False
        e = rpr.find(qn(tag))
        return e is not None and e.get(qn("w:val")) not in ("0", "false")
    h = html.escape(t)
    if on("w:b"):
        h = f"<strong>{h}</strong>"
    if on("w:i"):
        h = f"<em>{h}</em>"
    return t, h


def para_parts(p, rels):
    """Return (text, html, image_rids, all_italic) for a w:p element."""
    text, out, rids, ital = [], [], [], []
    for child in p:
        if child.tag == qn("w:r"):
            t, h = run_html(child)
            if t:
                text.append(t); out.append(h)
                ital.append("<em>" in h or not t.strip())
            for blip in child.iter(qn("a:blip")):
                rids.append(blip.get(qn("r:embed")))
        elif child.tag == qn("w:hyperlink"):
            rid = child.get(qn("r:id"))
            href = rels[rid].target_ref if rid in rels else "#"
            seg_t, seg_h, seg_i = [], [], []
            for r in child.iter(qn("w:r")):
                t, h = run_html(r)
                if t:
                    seg_t.append(t); seg_h.append(h); seg_i.append("<em>" in h or not t.strip())
            t = "".join(seg_t)
            if t:
                text.append(t); ital.append(all(seg_i))   # italic links count as italic (captions with source links)
                out.append(f'<a href="{html.escape(href)}">{"".join(seg_h)}</a>')
    # merge adjacent identical tags produced run-by-run
    h = "".join(out)
    for tag in ("strong", "em"):
        h = h.replace(f"</{tag}><{tag}>", "")
    return "".join(text), h, rids, (bool(ital) and all(ital))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("docx")
    ap.add_argument("--chapter", type=int, required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()

    ch = f"ch{a.chapter:02d}"
    build_dir = os.path.join(a.out, "build", ch)
    asset_dir = os.path.join(a.out, "book", "assets", ch)
    orig_dir = os.path.join(asset_dir, "original")
    for d in (build_dir, orig_dir):
        os.makedirs(d, exist_ok=True)

    d = docx.Document(a.docx)
    rels = d.part.rels
    blocks, n_img = [], 0
    placeholders = []
    pending_fig = None

    def flush_fig():
        nonlocal pending_fig
        if pending_fig:
            blocks.append(pending_fig)
            pending_fig = None

    for el in d.element.body:
        if el.tag == qn("w:tbl"):
            flush_fig()
            rows = [["".join(t.text or "" for t in c.iter(qn("w:t"))) for c in r.iter(qn("w:tc"))] for r in el.iter(qn("w:tr"))]
            blocks.append({"type": "table", "rows": rows})
            continue
        if el.tag != qn("w:p"):
            continue
        ppr = el.find(qn("w:pPr"))
        style = ""
        is_list, level = False, 0
        if ppr is not None:
            ps = ppr.find(qn("w:pStyle"))
            style = ps.get(qn("w:val")) if ps is not None else ""
            num = ppr.find(qn("w:numPr"))
            if num is not None:
                is_list = True
                il = num.find(qn("w:ilvl"))
                level = int(il.get(qn("w:val"))) if il is not None else 0
        text, h, rids, all_ital = para_parts(el, rels)

        if rids:
            for rid in rids:
                part = rels[rid].target_part
                n_img += 1
                ext = os.path.splitext(part.partname)[1] or ".png"
                stem = f"img{n_img:02d}"
                with open(os.path.join(orig_dir, stem + ext), "wb") as f:
                    f.write(part.blob)
                im = Image.open(BytesIO(part.blob))
                w, hgt = im.size
                animated = getattr(im, "n_frames", 1) > 1
                still_rel = None
                if animated:
                    # web keeps the animation; print/Kindle get the most complete frame (the first is often blank)
                    with open(os.path.join(asset_dir, stem + ext), "wb") as f:
                        f.write(part.blob)
                    best, best_ink = 0, -1
                    for k in range(im.n_frames):
                        im.seek(k)
                        g = im.convert("L")
                        ink = int((__import__("numpy").asarray(g) < 235).sum())
                        if ink > best_ink:
                            best, best_ink = k, ink
                    im.seek(best)
                    still = im.convert("RGB")
                    still.save(os.path.join(orig_dir, stem + "-still.png"))
                    still_rel = f"assets/{ch}/original/{stem}-still.png"
                    print(f"  animated image {stem}{ext}: {im.n_frames} frames; still = frame {best}")
                    im = still
                if w > W_MAX:
                    im = im.resize((W_MAX, round(hgt * W_MAX / w)), Image.LANCZOS)
                if im.mode not in ("RGB", "RGBA"):
                    im = im.convert("RGBA")
                if not animated:
                    im.save(os.path.join(asset_dir, stem + ".webp"), "WEBP", quality=82, method=6)
                if pending_fig is None:
                    pending_fig = {"type": "figure", "images": [], "caption": None}
                pending_fig["images"].append({
                    **({"animated": True, "still": still_rel} if animated else {}),
                    "src": f"assets/{ch}/{stem}{ext}" if animated else f"assets/{ch}/{stem}.webp",
                    "original": f"assets/{ch}/original/{stem}{ext}",
                    "width": w, "height": hgt,
                    "web_width": im.size[0], "web_height": im.size[1],
                })
            if not text.strip():
                continue

        if not text.strip():
            continue  # empty paragraph between images keeps the figure open
        if PLACEHOLDER.match(text.strip()):
            placeholders.append(text.strip())
            continue  # template noise (e.g. "Here is a sample image caption."): skipped, figure stays open

        if pending_fig is not None:
            if all_ital or style.lower().startswith("caption"):
                pending_fig["caption"] = {"text": text, "html": h}
                flush_fig()
                continue
            flush_fig()

        m = re.match(r"Heading(\d)", style) or re.match(r"Title", style)
        if m:
            lvl = int(m.group(1)) if m.re.pattern.startswith("Heading") else 1
            blocks.append({"type": "heading", "level": lvl, "text": text, "html": re.sub(r"</?strong>", "", h)})
        elif is_list:
            blocks.append({"type": "li", "level": level, "text": text, "html": h})
        else:
            blocks.append({"type": "para", "text": text, "html": h})
    flush_fig()

    for i, b in enumerate(blocks, 1):
        b["id"] = f"b{i:02d}"
    fig_n = 0
    for b in blocks:
        if b["type"] == "figure":
            fig_n += 1
            b["fig"] = fig_n

    headings = [b for b in blocks if b["type"] == "heading"]
    content = {
        "chapter": a.chapter,
        "source": os.path.basename(a.docx),
        "title": headings[0]["text"] if headings else "",
        "words": sum(len(b.get("text", "").split()) for b in blocks) + sum(len((b.get("caption") or {}).get("text", "").split()) for b in blocks if b["type"] == "figure"),
        "blocks": blocks,
    }
    path = os.path.join(build_dir, "content.json")
    with open(path, "w") as f:
        json.dump(content, f, indent=1, ensure_ascii=False)

    # human summary
    print(f"wrote {path}")
    print(f"title: {content['title']}  words: {content['words']}  blocks: {len(blocks)}  images: {n_img}")
    for b in blocks:
        if b["type"] == "figure":
            cap = (b["caption"] or {}).get("text", "<NO CAPTION>")
            print(f"  {b['id']} FIGURE {b['fig']}: {len(b['images'])} image(s) | {cap[:70]}")
        elif b["type"] == "heading":
            print(f"  {b['id']} H{b['level']} {b['text']}")
        else:
            print(f"  {b['id']} {b['type']:7s} {b.get('text','')[:70]}")
    for ph in placeholders:
        print(f"  note: skipped template placeholder: {ph!r}")
    # whitespace oddities worth reporting (not fixed)
    for b in blocks:
        t = b.get("text") or (b.get("caption") or {}).get("text", "")
        if re.search(r"\S  +\S", t or ""):
            print(f"  note: double space in {b['id']}: ...{re.search(r'.{0,20}  +.{0,20}', t).group(0)}...")


if __name__ == "__main__":
    main()
