#!/usr/bin/env python3
"""Build book/index.html: chapter cards, an A-Z concept index and the running cast.

Everything comes from book_manifest.json, universe.json and the built chapter pages (outcomes, sections,
glossary terms and definitions, companion downloads), so the page stays in sync on every rebuild.
Usage: python3 build_index.py <book_dir>      (also called by rbk.Page.write)
"""
import html, json, os, re, sys
from bs4 import BeautifulSoup

esc = lambda s: html.escape(str(s), quote=True)
END_MATTER = {"Traps", "Cheat sheet", "Glossary", "Answers"}


def chapter_facts(book_dir, ch):
    soup = BeautifulSoup(open(os.path.join(book_dir, ch["file"]), encoding="utf-8").read(), "html.parser")
    outcomes = [li.decode_contents() for li in soup.select(".outcomes li")]
    gloss = [(dt.get_text(" ", strip=True), dd.decode_contents()) for dt, dd in zip(soup.select("dl.gloss dt"), soup.select("dl.gloss dd"))]
    files = []
    for a in soup.select("header.bookbar a[download], main a[download]"):
        h = a["href"]
        if h not in [f for f, _ in files]:
            files.append((h, "Workbook (.xlsx)" if h.endswith(".xlsx") else ("Notebook (.ipynb)" if h.endswith(".ipynb") else h)))
    sections = [(s["id"], s["title"]) for s in ch["sections"] if s["title"] not in END_MATTER]
    return outcomes, gloss, files, sections


def build_index(book_dir):
    man = json.load(open(os.path.join(book_dir, "book_manifest.json")))
    U = json.load(open(os.path.join(book_dir, "universe.json")))
    title = man.get("book_title", "Book")
    cards, concepts = [], {}
    for ch in man["chapters"]:
        outcomes, gloss, files, sections = chapter_facts(book_dir, ch)
        for term, definition in gloss:
            key = re.sub(r"\s+", " ", term).strip()
            concepts.setdefault(key.lower(), {"term": key, "def": definition, "chapters": []})["chapters"].append(ch)
        secs = "".join(f'<li><a href="{esc(ch["file"])}#{esc(sid)}">{esc(t)}</a></li>' for sid, t in sections)
        outs = "".join(f"<li>{o}</li>" for o in outcomes)
        dl = "".join(f'<a class="file" href="{esc(f)}" download>{esc(lbl)}</a>' for f, lbl in files)
        terms = "".join(f'<a class="chip" href="#c-{esc(re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-"))}">{esc(t)}</a>' for t, _ in gloss)
        cards.append(f'''<article class="card" id="ch{ch["n"]:02d}">
  <div class="num">Chapter {ch["n"]:02d}</div>
  <h2><a href="{esc(ch["file"])}">{esc(ch["title"])}</a></h2>
  <h3>You will learn to</h3><ul class="outs">{outs}</ul>
  <details><summary>Sections ({len(sections)})</summary><ol class="secs">{secs}</ol></details>
  <h3>Concepts</h3><div class="chips">{terms}</div>
  <div class="files"><a class="file primary" href="{esc(ch["file"])}">Read the chapter</a>{dl}</div>
</article>''')
    # A-Z concept index
    by_letter = {}
    for k in sorted(concepts):
        c = concepts[k]; by_letter.setdefault(c["term"][0].upper(), []).append(c)
    letters = "".join(f'<a href="#az-{L}">{L}</a>' for L in sorted(by_letter))
    az = []
    for L in sorted(by_letter):
        items = []
        for c in by_letter[L]:
            cid = "c-" + re.sub(r"[^a-z0-9]+", "-", c["term"].lower()).strip("-")
            where = " ".join(f'<a class="ch" href="{esc(ch["file"])}#s-gloss">Ch {ch["n"]}</a>' for ch in c["chapters"])
            items.append(f'<div class="concept" id="{cid}" data-text="{esc((c["term"] + " " + re.sub("<[^>]+>", "", c["def"])).lower())}">'
                         f'<dt>{esc(c["term"])} <span class="where">{where}</span></dt><dd>{c["def"]}</dd></div>')
        az.append(f'<section class="az" id="az-{L}"><h3>{L}</h3><dl>{"".join(items)}</dl></section>')
    # running cast
    dims = U["dims"]
    users = "".join(f'<tr><td>{esc(u["name"])}</td><td class="m">[{", ".join(str(x) for x in u["vec"])}]</td><td>{esc(u.get("story", ""))}</td></tr>' for u in U["users"])
    songs = "".join(f'<tr><td>{esc(i["name"])}</td><td class="m">[{", ".join(str(x) for x in i["vec"])}]</td>'
                    f'<td class="m">{i.get("plays", "")}</td><td>{"new release, not indexed" if not i.get("indexed", True) else ""}</td></tr>' for i in U["items"])
    retail = ""
    if "retail" in U:
        R = U["retail"]
        retail = ("<h3>Retail cast (chapter 6)</h3><table><tr><th>article</th><th>group</th><th>price</th></tr>" +
                  "".join(f'<tr><td>{esc(a["id"])} {esc(a["name"])}</td><td>{esc(a["group"])}</td><td class="m">${a["price"]}</td></tr>' for a in R["articles"]) +
                  "</table><p class=\"note\">Customers: " + ", ".join(f'{esc(c["id"])} ({c["age"]})' for c in R["customers"]) +
                  ". Noor is new: no purchases before the test window.</p>")
    n_ch = len(man["chapters"]); n_terms = len(concepts)
    page = f'''<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}: contents</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;600&family=Source+Serif+4:ital,opsz,wght@0,8..60,400;0,8..60,700;1,8..60,400&display=swap" rel="stylesheet">
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/KaTeX/0.16.9/katex.min.css">
<script defer src="https://cdnjs.cloudflare.com/ajax/libs/KaTeX/0.16.9/katex.min.js"></script>
<style>
:root{{--ink:#1B2433;--ink2:#4A5568;--paper:#fff;--rule:#D5DBE5;--grid:#EEF2F8;--user:#2457C5;--user-t:#E4ECFB;--item:#B5650B;--item-t:#FBEBD6;
--score:#5A3FC0;--score-t:#ECE8FA;--hl:#FFE45C;--serif:"Source Serif 4",Georgia,serif;--mono:"JetBrains Mono",ui-monospace,Menlo,monospace}}
*{{box-sizing:border-box}} body{{margin:0;background:var(--paper);color:var(--ink);font:17px/1.6 var(--serif)}}
a{{color:var(--user)}} .bar{{position:sticky;top:0;z-index:5;display:flex;gap:18px;align-items:center;flex-wrap:wrap;padding:8px 20px;background:var(--ink);color:#fff;font-size:14px}}
.bar a{{color:#fff;opacity:.85;text-decoration:none}} .bar a:hover{{opacity:1;text-decoration:underline}} .bar b{{margin-right:auto}}
.wrap{{max-width:1160px;margin:0 auto;padding:0 20px 80px}}
header.hero{{padding:36px 0 10px;border-bottom:2px solid var(--ink)}} header.hero h1{{font-size:2.3rem;line-height:1.15;margin:0 0 .3em}}
.sub{{color:var(--ink2);font-size:1.1rem;margin:0 0 .8em}} .stats{{font:13px var(--mono);color:var(--ink2)}}
.how{{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:12px;margin:22px 0}}
.how div{{border-left:4px solid var(--rule);padding:4px 12px;font-size:15px}} .how b{{display:block}}
.how .s{{border-color:var(--ink)}} .how .h{{border-color:var(--hl)}} .how .w{{border-color:var(--score)}}
h2.part{{font-size:1.5rem;margin:1.6em 0 .6em}}
.cards{{display:grid;grid-template-columns:repeat(auto-fill,minmax(330px,1fr));gap:18px}}
.card{{border:1.5px solid var(--ink);padding:14px 16px;background:#fff;display:flex;flex-direction:column}}
.card .num{{font:600 12px var(--mono);color:var(--ink2)}} .card h2{{font-size:1.25rem;line-height:1.25;margin:.2em 0 .4em}} .card h2 a{{color:var(--ink);text-decoration:none}}
.card h2 a:hover{{text-decoration:underline}} .card h3{{font:700 12px var(--mono);color:var(--ink2);margin:.8em 0 .3em;letter-spacing:.02em}}
.outs{{margin:0;padding-left:1.1em;font-size:15px}} .outs li{{margin:0 0 .25em}}
details{{margin:.6em 0 0;font-size:15px}} summary{{cursor:pointer;color:var(--ink2)}} .secs{{margin:.4em 0 0;padding-left:1.3em}} .secs li{{margin:.15em 0}}
.chips{{display:flex;flex-wrap:wrap;gap:6px}} .chip{{font-size:13px;padding:2px 8px;border:1px solid var(--rule);text-decoration:none;color:var(--ink);background:var(--grid)}}
.chip:hover{{border-color:var(--ink)}} .files{{display:flex;flex-wrap:wrap;gap:8px;margin-top:auto;padding-top:12px}}
.file{{font:600 13px var(--mono);padding:5px 10px;border:1.5px solid var(--ink);text-decoration:none;color:var(--ink)}} .file.primary{{background:var(--ink);color:#fff}}
.search{{display:flex;gap:10px;align-items:center;flex-wrap:wrap;margin:.4em 0 .8em}} .search input{{font:16px var(--serif);padding:6px 10px;border:1.5px solid var(--ink);min-width:260px}}
.letters{{display:flex;flex-wrap:wrap;gap:4px;font:600 14px var(--mono)}} .letters a{{padding:2px 7px;border:1px solid var(--rule);text-decoration:none}}
.azgrid{{columns:2 420px;column-gap:36px}} .az{{break-inside:avoid;margin:0 0 10px}} .az h3{{font:700 18px var(--mono);margin:.4em 0 .2em;border-bottom:1px solid var(--rule)}}
.az dl{{margin:0}} .concept{{break-inside:avoid;margin:0 0 .6em}} .concept dt{{font-weight:700}} .concept dd{{margin:0 0 0 1em;font-size:15px;color:var(--ink2)}}
.where a.ch{{font:600 11px var(--mono);padding:1px 6px;margin-left:4px;background:var(--score-t);color:var(--score);text-decoration:none}}
.matter{{font-size:16px;margin:0 0 1.2em}} .concept:target{{background:var(--hl)}} .hidden{{display:none}}
table{{border-collapse:collapse;font-size:14px;margin:.4em 0 1em}} td,th{{border:1px solid var(--rule);padding:3px 9px;text-align:left}} th{{background:var(--grid)}}
td.m{{font-family:var(--mono)}} .cast{{display:grid;grid-template-columns:repeat(auto-fit,minmax(340px,1fr));gap:24px}} .note{{font-size:14px;color:var(--ink2)}}
@media print{{.bar,.search,.letters{{display:none}} .card{{break-inside:avoid}}}}
</style></head><body>
<nav class="bar" aria-label="Book"><b>{esc(title)}</b>{'<a href="preface.html">Preface</a>' if os.path.exists(os.path.join(book_dir, "preface.html")) else ''}<a href="#chapters">Chapters</a><a href="#concepts">Concepts A–Z</a><a href="#cast">Running cast</a>{'<a href="faq.html">FAQ</a>' if os.path.exists(os.path.join(book_dir, "faq.html")) else ''}</nav>
<div class="wrap">
<header class="hero"><h1>{esc(title)}</h1><p class="sub">Recommender systems explained by hand: every method worked through with small numbers, then carried into production.</p>
<div class="stats">{n_ch} chapters · {n_terms} concepts · one running cast of users and songs</div></header>
<div class="how"><div class="s"><b>See it</b>Step-through figures, one idea per step. Use Next or the arrow keys.</div>
<div class="h"><b>By hand</b>Small matrices with the equation above each one. Hover a computed cell to see its inputs.</div>
<div class="w"><b>Workbooks</b>Each chapter's numbers as live Excel formulas. Change an input and the results update.</div></div>
{('<p class="matter">' + ' · '.join(x for x in [('<a href="preface.html">Preface</a>' if os.path.exists(os.path.join(book_dir, "preface.html")) else ''), ('<a href="faq.html">Frequently Asked Questions</a>' if os.path.exists(os.path.join(book_dir, "faq.html")) else '')] if x) + '</p>') if os.path.exists(os.path.join(book_dir, "preface.html")) or os.path.exists(os.path.join(book_dir, "faq.html")) else ''}
<h2 class="part" id="chapters">Chapters</h2>
<div class="cards">{"".join(cards)}</div>
<h2 class="part" id="concepts">Concepts A–Z</h2>
<div class="search"><input id="q" type="search" placeholder="Filter concepts, e.g. recall" aria-label="Filter concepts"><span id="count" class="stats"></span></div>
<div class="letters">{letters}</div>
<div class="azgrid">{"".join(az)}</div>
<h2 class="part" id="cast">Running cast</h2>
<p class="note">The same toy numbers appear in every chapter, so each one builds on values you have already checked. Dimensions: {", ".join(esc(d) for d in dims)}.</p>
<div class="cast"><div><h3>Listeners</h3><table><tr><th>user</th><th>taste vector</th><th>profile</th></tr>{users}</table></div>
<div><h3>Songs</h3><table><tr><th>song</th><th>traits</th><th>plays</th><th></th></tr>{songs}</table></div>
<div>{retail}</div></div>
</div>
<script>
(function(){{
  var q=document.getElementById("q"), items=[].slice.call(document.querySelectorAll(".concept")), secs=[].slice.call(document.querySelectorAll(".az")), cnt=document.getElementById("count");
  function run(){{ var t=(q.value||"").toLowerCase().trim(), n=0;
    items.forEach(function(e){{ var on=!t||e.getAttribute("data-text").indexOf(t)>=0; e.classList.toggle("hidden",!on); if(on) n++; }});
    secs.forEach(function(s){{ s.classList.toggle("hidden", !s.querySelector(".concept:not(.hidden)")); }});
    cnt.textContent = t ? n+" of "+items.length : items.length+" concepts"; }}
  q.addEventListener("input", run); run();
  function tex(){{ if(!window.katex) return; document.querySelectorAll(".tx").forEach(function(el){{
    try{{ var sp=document.createElement("span"); window.katex.render(el.getAttribute("data-tex")||el.textContent, sp, {{throwOnError:true}}); el.replaceWith(sp); }}catch(e){{}} }}); }}
  if(window.katex) tex(); else window.addEventListener("load", tex);
}})();
</script></body></html>'''
    with open(os.path.join(book_dir, "index.html"), "w", encoding="utf-8") as f:
        f.write(page)
    return os.path.join(book_dir, "index.html"), n_ch, n_terms


if __name__ == "__main__":
    print(build_index(sys.argv[1]))
