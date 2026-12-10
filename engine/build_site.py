import json, importlib, base64, html, os, re
from .config import SERIES, ARTICLE, IMPORT_V, parts      # NOTE: CREDIT is deliberately not imported here
from .site_assets import CSS, JS
from . import trace, arch
OUT = "out/site"
uri = lambda p: "data:image/png;base64," + base64.b64encode(open(p, "rb").read()).decode()
FONTS = '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=Fira+Sans:wght@400;600;700&family=Fira+Mono&family=Lora:ital,wght@0,400;0,600;0,700;1,400&display=swap" rel="stylesheet">'

def main():
    global V, M, FIGS, WJS, PARTS, NP, fmt
    from data import V
    import meta as M
    FIGS = json.load(open("out/figs.json")); WJS = open(ARTICLE / "widgets.js").read()
    os.makedirs(OUT, exist_ok=True)
    # markdown links [text](url) become <a>, as in the Medium markdown and import pages
    fmt = lambda t: re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", r'<a href="\2">\1</a>', html.escape(t.format_map(V), quote=False))
    PARTS = [importlib.import_module(f"content_p{i}").PART for i in parts()]; NP = len(PARTS)
    for P in PARTS: open(f'{OUT}/{P["slug"]}.html', "w").write(page(P))
    open(f"{OUT}/index.html", "w").write(index())
    for f in sorted(x for x in os.listdir(OUT) if x.endswith(".html")):
        print(f, f"{len(open(f'{OUT}/{f}').read())/1e6:.2f} MB")

def story(fid, alt):
    F = FIGS[fid]; n = len(F["caps"])
    frames = "".join(f'<div class="frame"><img src="{uri("out/frames/"+t)}" alt="{html.escape(alt)} Frame {i+1}." loading="lazy" width="1000" height="643"><div class="cap">{html.escape(c.format_map(V) if "{" in c else c)}</div></div>'
                     for i, (t, c) in enumerate(zip(F["thumbs"], F["caps"])))
    dots = "".join("<span></span>" for _ in range(n))
    ctl = (f'<div class="ctl"><button type="button" class="prev" aria-label="Previous step">← Back</button><button type="button" class="next" aria-label="Next step">Next →</button>'
           f'<div class="dots" aria-hidden="true">{dots}</div><span class="count" aria-live="polite"></span><button type="button" class="all" aria-pressed="false">Show all steps</button></div>') if n > 1 else ""
    return f'<figure class="story" tabindex="0" aria-label="{html.escape(F["title"])}: step-through story">{frames}{ctl}</figure>'

def process():
    """The business question, then the end-to-end process as a stepper (meta.CASE, meta.ARCH); empty if not set."""
    C, A = getattr(M, "CASE", None), getattr(M, "ARCH", None)
    return (arch.case_html(C, fmt) if C else "") + (arch.stepper(A) if A else "")

def hook():
    """The claim you will hear, what it would trigger, the punch, and the question-type card (meta.CASE)."""
    C = getattr(M, "CASE", None)
    return arch.hook_html(C, fmt) if C and C.get("hook") else ""

def here(sid):
    A = getattr(M, "ARCH", None)
    return arch.mini(A, sid, A["where"][sid]) if A and sid in A.get("where", {}) else ""

def head(title, desc, emoji):
    return (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">'
            f'<title>{html.escape(title)}</title><meta name="description" content="{html.escape(desc)}">'
            f'<link rel="icon" href="data:image/svg+xml,<svg xmlns=%22http://www.w3.org/2000/svg%22 viewBox=%220 0 100 100%22><text y=%22.9em%22 font-size=%2290%22>{emoji}</text></svg>">'
            f'{FONTS}<style>{CSS}</style></head><body>')

def series_nav(cur):
    items = ['<a href="index.html">Series home</a>'] + [f'<a href="{P["slug"]}.html"{" aria-current=page" if P["n"] == cur else ""}>Part {P["n"]}: {html.escape(P["title"])}</a>' for P in PARTS]
    items.append(f'<a href="medium/story-v{IMPORT_V}.html">The whole series as one story</a>')
    return '<div class="series">' + "".join(items) + "</div>"

def page(P):
    i = P["n"]; secs = P["sections"]
    toc = "".join(f'<a href="#{s["id"]}">{s["n"].lstrip("0")} · {html.escape(s["title"].split(":")[0])}</a>' for s in secs)
    o = [head(f'{P["title"]} · {SERIES}, part {i}', P["subtitle"], M.EMOJI),
         f'<div class="wrap"><nav class="toc" aria-label="Contents"><details open><summary>Contents</summary>{series_nav(i)}<div style="height:10px"></div>{'<a href="#case">The business case</a>' if i == 1 and getattr(M, "CASE", None) else ""}<a href="#model">The tiny model</a>{toc}<a href="#next">Where this leaves us</a></details></nav><main>',
         f'<header><button type="button" id="theme" class="theme" aria-pressed="false" aria-label="Toggle dark mode">◐ Theme</button><div class="kicker">{SERIES} · part {i} of {NP}</div><h1>{html.escape(P["title"])}</h1><p class="sub">{fmt(P["subtitle"])}</p></header>',
         f'<section id="case" class="first">{hook()}<h2>The business case and the process</h2>{process()}</section>' if i == 1 and getattr(M, "CASE", None) else "",
         story(f"fig-p{i}-00-roadmap", FIGS[f"fig-p{i}-00-roadmap"]["alt"])]
    o += [f"<p>{fmt(t)}</p>" for t in P["hook"]]
    o.append('<section id="model"><h2>The tiny model</h2>')
    if P.get("model_fig"): o.append(story(P["model_fig"], FIGS[P["model_fig"]]["alt"]))
    o += [f"<p>{fmt(t)}</p>" for t in P["model_intro"]]; o.append("</section>")
    for s in secs:
        svg = open(f"out/eqsvg/eq-p{i}-{s['n']}-{s['id']}.svg").read()
        pre = f"e{s['n']}-"; svg = re.sub(r'id="([^"]+)"', lambda m: f'id="{pre}{m.group(1)}"', svg)
        svg = re.sub(r'(xlink:href|href)="#([^"]+)"', lambda m: f'{m.group(1)}="#{pre}{m.group(2)}"', svg)
        svg = re.sub(r'url\(#([^)]+)\)', lambda m: f'url(#{pre}{m.group(1)})', svg)
        svg = svg.replace('role="img"', f'role="img" aria-label="{html.escape(s["eq_alt"])}"', 1)
        o.append(f'<section id="{s["id"]}"><h2>{html.escape(s["title"])}</h2><p class="opener">{fmt(s["opener"])}</p>{here(s["id"])}<div class="eqblock">{svg}</div><p class="idea">{fmt(s["idea"])}</p>')
        o.append(story(s["fig"], FIGS[s["fig"]]["alt"]))
        o += [f"<p>{fmt(t)}</p>" for t in s["body"]]
        o.append(f'<div id="w-{s["widget"]}"></div>')
        o.append(trace.story_html(s["trace"], fmt) if s.get("trace") else f'<div class="lab">Worked example</div><pre>{html.escape(s["byhand"])}</pre>')
        o.append(f'<p class="why"><b>Why ML cares.</b> {fmt(s["why"])}</p><p class="cannot"><b>What it cannot do.</b> {fmt(s["cannot"])}</p></section>')
    o.append('<section id="next"><h2>Where this leaves us</h2>')
    if P.get("closing_fig"): o.append(story(P["closing_fig"], FIGS[P["closing_fig"]]["alt"]))
    o += [f"<p>{fmt(t)}</p>" for t in P["closing"]]
    k = PARTS.index(P)
    if k < NP - 1: o.append(f'<p><a href="{PARTS[k+1]["slug"]}.html">Next: part {i+1}, {html.escape(PARTS[k+1]["title"])}</a></p>')
    else: o.append('<p><a href="index.html">Back to the series home</a></p>')
    o.append(f'</section><footer>{SERIES}. {M.FOOTER}</footer></main></div>')
    o.append(f"<script>{JS}</script><script>{WJS}</script></body></html>")
    return "".join(o)

def index():
    o = [head(SERIES, M.INDEX_DESC, M.EMOJI),
         f'<div class="wrap"><nav class="toc" aria-label="Contents"><details open><summary>Series</summary>{series_nav(0)}</details></nav><main>',
         f'<header><button type="button" id="theme" class="theme" aria-pressed="false" aria-label="Toggle dark mode">◐ Theme</button><div class="kicker">{html.escape(M.INDEX_KICKER)}</div><h1>{SERIES}</h1><p class="sub">{html.escape(M.INDEX_SUB)}</p></header>',
         hook(), process(),
         story(M.INDEX_FIG, FIGS[M.INDEX_FIG]["alt"]),
         f"<p>{fmt(M.INDEX_LEAD)}</p>"]
    for P in PARTS:
        lst = "".join(f'<li><a href="{P["slug"]}.html#{s["id"]}">{html.escape(s["title"])}</a></li>' for s in P["sections"])
        o.append(f'<section id="part-{P["n"]}"><h2><a href="{P["slug"]}.html">Part {P["n"]}: {html.escape(P["title"])}</a></h2><p>{fmt(P["subtitle"])}</p><ul>{lst}</ul></section>')
    o.append('<section id="cast"><h2>The running cast</h2><div class="panel"><table><tr><th>name</th><th>value</th></tr>'
             + "".join(f"<tr><td>{n}</td><td>{v.format_map(V)}</td></tr>" for n, v in M.CAST) + '</table></div></section>')
    title = getattr(M, "STORY", {}).get("title", M.COMBINED_TITLE)   # the one-story page from build_import, linked last
    o.append(f'<section id="one-story"><h2>Read it as one story</h2><p>The whole series on one page: each section in short, with a link back to its full version here. '
             f'<a href="medium/story-v{IMPORT_V}.html">{html.escape(title)}</a>.</p></section>')
    o.append(f"</main></div><script>{JS}</script></body></html>")
    return "".join(o)

