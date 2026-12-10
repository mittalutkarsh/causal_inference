import json, importlib, os, re
from .config import SITE, SERIES, CREDIT, parts

def main():
    from data import V
    FIGS = json.load(open("out/figs.json")); EQS = json.load(open("out/eqs.json"))
    os.makedirs("out/medium", exist_ok=True)
    fmt = lambda t: t.format_map(V)
    N = parts(); last = N[-1]

    def build(i):
        P = importlib.import_module(f"content_p{i}").PART; page = f"{SITE}{P['slug']}.html"
        L = [f"# {P['title']}", "", f"## {fmt(P['subtitle'])}", ""]
        paste = []; fn = [0]
        def img(fid, kind="fig"):
            meta = FIGS[fid] if kind == "fig" else EQS[fid]
            alt = meta["alt"].replace("[", "(").replace("]", ")"); L.append(f"![{alt}](gifs/{fid}.gif)")
            if kind == "fig":
                fn[0] += 1; cap = f"Figure {i}.{fn[0]}. {meta['caption']}"; L.append(cap)
            else: cap = ""
            L.append(""); paste.append((f"{fid}.gif", alt, cap))
        img(f"fig-p{i}-00-roadmap")
        for t in P["hook"]: L += [fmt(t), ""]
        L += ["## The tiny model", ""]
        if P.get("model_fig"): img(P["model_fig"])
        for t in P["model_intro"]: L += [fmt(t), ""]
        L += [f"Every number below can be changed and recomputed on the companion page: [{SERIES}, part {i}]({page}).", ""]
        for s in P["sections"]:
            L += [f"## {s['title']}", ""]
            img(f"eq-p{i}-{s['n']}-{s['id']}", "eq")
            L += [fmt(s["idea"]), ""]
            img(s["fig"])
            for t in s["body"]: L += [fmt(t), ""]
            L += ["By hand:", "", "```", s["byhand"], "```", ""]
            L += ["Why ML cares: " + fmt(s["why"]), "", "What it cannot do: " + fmt(s["cannot"]), ""]
            L += [f"Try it: [{s['title'].split(':')[0]} on the companion page]({page}#{s['id']})", ""]
        L += ["## Where this leaves us", ""]
        if P.get("closing_fig"): img(P["closing_fig"])
        for t in P["closing"]: L += [fmt(t), ""]
        if i < last:
            nxt = importlib.import_module(f"content_p{i+1}").PART
            L += [f"Next: part {i+1}, \"{nxt['title']}\"", ""]
        L += ["Tags: " + ", ".join(P["tags"]), ""]
        if CREDIT: L += ["---", "", CREDIT, ""]   # the credit is the last line, and only here
        md = "\n".join(L)
        open(f"out/medium/{P['slug']}-medium.md", "w").write(md)
        g = ["| # | File | Alt text | Caption |", "|---|---|---|---|"]
        for k, (f, a, c) in enumerate(paste, 1): g.append(f"| {k} | {f} | {a} | {c} |")
        return P, md, paste, "\n".join(g)

    guide = ["# Paste guide for Medium", "",
     "Medium does not render LaTeX or HTML tables, so every equation and figure is a GIF. Upload them in the order below.",
     "After each upload: select the image, click Alt text, paste the alt text; then type the caption under it (Medium captions do not support italics).",
     "Code blocks: type three backticks on an empty line, then paste the block.", ""]
    for i in N:
        P, md, paste, g = build(i)
        words = len(re.sub(r"```.*?```", "", md, flags=re.S).split())
        guide += [f"## Part {i}: {P['title']}", "", f"{len(paste)} images · about {words:,} words · about {round(words/238 + len(paste)*0.12)} min read", "", g, ""]
        print(f"part {i}: {words} words, {len(paste)} images")
    open("out/medium/paste-guide.md", "w").write("\n".join(guide))
