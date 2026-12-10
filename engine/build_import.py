"""Static, script-free pages for Medium's 'Import a story'. Built from the Medium markdown.
Images use absolute URLs on the GitHub Pages site. The credit line is left out (it never goes in HTML);
it is added by hand in Medium after import. Only the -v{IMPORT_V} pages are written: worked-example blocks are GIFs,
because Medium's importer flattens <pre>. One page per part, plus story-v{IMPORT_V}.html: the whole series as one
coherent story whose sections link to their full versions on the companion site."""
import re, html, os, glob, shutil, json
from .config import SITE, GIF_W, IMPORT_V

OUT = "out/site"

def codeblock(lines):
    """Intermediate only: to_v3 replaces every <pre> with its worked-example GIF."""
    out = []
    for ln in lines:
        e = html.escape(ln)
        e = re.sub(r" {2,}", lambda m: "&nbsp;" * len(m.group(0)), e)
        e = re.sub(r"^ ", "&nbsp;", e)
        out.append(e)
    return "<pre>" + "<br>".join(out) + "</pre>"

def inline(t):
    t = html.escape(t, quote=False)
    t = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', t)
    t = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", t)
    return re.sub(r"\*([^*]+)\*", r"<em>\1</em>", t)

def read_md(md):
    """Markdown lines without the credit block (everything from the final '---' on, if there is one)."""
    lines = open(md).read().split("\n")
    cut = max((i for i, l in enumerate(lines) if l.strip() == "---"), default=len(lines))
    return lines[:cut]

def body_html(lines, h, skip=("Tags: ",)):
    out = []; i = 4
    while i < len(lines):
        l = lines[i]
        if l.startswith("```"):
            j = i+1; code = []
            while not lines[j].startswith("```"): code.append(lines[j]); j += 1
            out.append(codeblock(code)); i = j+1; continue
        m = re.match(r"!\[(.*)\]\(gifs/([^)]+)\)$", l)
        if m:
            cap = lines[i+1] if i+1 < len(lines) and lines[i+1].startswith("Figure") else ""
            out.append(f'<figure><img src="{SITE}gifs/{m.group(2)}" alt="{html.escape(m.group(1))}" width="{GIF_W}">' + (f"<figcaption>{inline(cap)}</figcaption>" if cap else "") + "</figure>")
            i += 2 if cap else 1; continue
        if l.startswith("### "): out.append(f"<h3>{inline(l[4:])}</h3>")
        elif l.startswith("## "): out.append(f"<{h}>{inline(l[3:])}</{h}>")
        elif l.startswith(skip): pass
        elif l.strip(): out.append(f"<p>{inline(l)}</p>")
        i += 1
    return out

def main():
    import meta as M
    os.makedirs(f"{OUT}/medium", exist_ok=True); os.makedirs(f"{OUT}/gifs", exist_ok=True)
    for g in glob.glob("out/gifs/*.gif"): shutil.copy(g, f"{OUT}/gifs/")
    BH = json.load(open("out/byhand.json"))

    def to_v3(src, part=None):
        names = [k for k in BH if part is None or k.startswith(f"byhand-p{part}-")]
        it = iter(names)
        def rep(m):
            fid = next(it); alt = html.escape(BH[fid]["alt"])
            return f'<figure><img src="{SITE}gifs/{fid}.gif" alt="{alt}" width="{GIF_W}"></figure>'
        out = re.sub(r"<pre>.*?</pre>", rep, src, flags=re.S)
        out = out.replace("<p>Worked example:</p>", "")
        assert "<pre" not in out and next(it, None) is None
        return out

    mds = sorted(glob.glob("out/medium/part-*-medium.md"), key=lambda p: int(re.search(r"part-(\d+)", p).group(1)))
    for md in mds:
        slug = os.path.basename(md).replace("-medium.md", ""); n_part = int(re.search(r"part-(\d+)", slug).group(1))
        lines = read_md(md)
        title = lines[0][2:]; sub = lines[2][3:]
        body = body_html(lines, "h2")
        url = f"{SITE}medium/{slug}-v{IMPORT_V}.html"
        page = (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
                f"<title>{html.escape(title)}</title><meta name=\"description\" content=\"{html.escape(sub)}\">"
                f'<meta property="og:title" content="{html.escape(title)}"><meta property="og:description" content="{html.escape(sub)}">'
                f'<meta property="og:type" content="article"><meta property="og:url" content="{url}"><meta property="og:image" content="{SITE}gifs/fig-p{n_part}-00-roadmap.gif">'
                '<style>body{max-width:760px;margin:40px auto;padding:0 18px;font:19px/1.6 Georgia,serif;color:#1c2740;background:#fff}'
                'img{max-width:100%;height:auto}figure{margin:24px 0}figcaption{font:15px sans-serif;color:#5b6678;text-align:center}'
                'pre{background:#eef2f8;padding:12px;overflow-x:auto;font-size:15px}h1{line-height:1.2}</style></head><body>'
                f"<article><h1>{html.escape(title)}</h1><h2>{html.escape(sub)}</h2>" + "\n".join(body) + "</article></body></html>")
        page = to_v3(page, n_part)
        open(f"{OUT}/medium/{slug}-v{IMPORT_V}.html", "w").write(page)
        print(f"{slug}-v{IMPORT_V}", f"{len(page)/1e3:.0f} kB", page.count("<figure>"), "images")

    # the whole series as one story (engine/build_medium.py build_story): the page to import into Medium
    lines = read_md("out/medium/story-medium.md"); T, S = lines[0][2:], lines[2][3:]
    url = f"{SITE}medium/story-v{IMPORT_V}.html"
    page = (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{html.escape(T)}</title>'
            f'<meta name="description" content="{html.escape(S)}"><meta property="og:title" content="{html.escape(T)}"><meta property="og:description" content="{html.escape(S)}">'
            f'<meta property="og:type" content="article"><meta property="og:url" content="{url}"><meta property="og:image" content="{SITE}gifs/{M.COMBINED_OG_FIG}.gif">'
            '<style>body{max-width:760px;margin:40px auto;padding:0 18px;font:19px/1.6 Georgia,serif;color:#1c2740;background:#fff}img{max-width:100%;height:auto}figure{margin:24px 0}'
            'figcaption{font:15px sans-serif;color:#5b6678;text-align:center}pre{background:#eef2f8;padding:12px;overflow-x:auto;font-size:15px}h1{line-height:1.2}</style></head><body>'
            f"<article><h1>{html.escape(T)}</h1><h2>{html.escape(S)}</h2>" + "\n".join(body_html(lines, "h2")) + "</article></body></html>")
    story = to_v3(page)
    open(f"{OUT}/medium/story-v{IMPORT_V}.html", "w").write(story)
    words = len(re.sub(r"<[^>]+>", " ", story).split())
    print(f"story-v{IMPORT_V}", f"{len(story)/1e3:.0f} kB", story.count("<figure>"), "images,", words, "words, ~", round(words/238 + story.count('<figure>')*0.12), "min read")
