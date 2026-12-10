import json, importlib, os, re
from .config import SITE, SERIES, CREDIT, parts
from .trace import text as trace_text
from . import arch
byhand_text = lambda s: trace_text(s["trace"]) if s.get("trace") else s["byhand"]   # a trace section prints its tables

def main():
    from data import V
    FIGS = json.load(open("out/figs.json")); EQS = json.load(open("out/eqs.json"))
    os.makedirs("out/medium", exist_ok=True)
    fmt = lambda t: t.format_map(V)
    N = parts(); last = N[-1]

    import meta as M0
    def process(L, img):
        """The business question first, then the end-to-end process GIF (meta.CASE, meta.ARCH)."""
        C = getattr(M0, "CASE", None)
        if not C: return
        if C.get("hook"):   # the hook and the punch open every article (CLAUDE.md, Phase 1)
            L += [fmt(C["hook"]), "", fmt(C["stakes"]), "", f"**{fmt(C['punch'])}**", ""]; img("fig-question-type")
        L += ["## The business case", ""] + [x for k, lab in arch.BRIEF if C.get(k) for x in (f"**{lab}.** {fmt(C[k])}", "")]
        for t in C.get("trap", []): L += [fmt(t), ""]
        if getattr(M0, "ARCH", None): L += ["## The process, end to end", ""]; img("fig-arch-process")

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
        if i == N[0]: process(L, img)   # the business question always comes first
        img(f"fig-p{i}-00-roadmap")
        for t in P["hook"]: L += [fmt(t), ""]
        L += ["## The tiny model", ""]
        if P.get("model_fig"): img(P["model_fig"])
        for t in P["model_intro"]: L += [fmt(t), ""]
        L += [f"You can change any number below and watch the rest recompute on the companion page: [{SERIES}, part {i}]({page}).", ""]
        for s in P["sections"]:
            L += [f"## {s['title']}", "", fmt(s["opener"]), ""]
            img(f"eq-p{i}-{s['n']}-{s['id']}", "eq")
            L += [fmt(s["idea"]), ""]
            img(s["fig"])
            for t in s["body"]: L += [fmt(t), ""]
            L += ["Worked example:", "", "```", byhand_text(s), "```", ""]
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

    def build_story():
        """The whole series as ONE coherent Medium story: one opening, the sections in order with a short story text each,
        a bridge where each part begins, one ending. Every section links to its full version (body, Why ML cares,
        What it cannot do, live panel) on the companion site. Text comes from meta.STORY and each section's optional
        'story' paragraphs; without them it falls back to part 1's hook and model intro, later parts' first hook
        paragraph, each section's first body paragraph, and the last part's closing."""
        import meta as M
        PS = [importlib.import_module(f"content_p{i}").PART for i in N]
        ST = getattr(M, "STORY", {})
        title, sub = ST.get("title", M.COMBINED_TITLE), ST.get("subtitle", M.COMBINED_SUB)
        L = [f"# {title}", "", f"## {fmt(sub)}", ""]
        paste = []; fn = [0]
        def img(fid, kind="fig"):
            meta = FIGS[fid] if kind == "fig" else EQS[fid]
            alt = meta["alt"].replace("[", "(").replace("]", ")"); L.append(f"![{alt}](gifs/{fid}.gif)")
            if kind == "fig":
                fn[0] += 1; cap = f"Figure {fn[0]}. {meta['caption']}"; L.append(cap)
            else: cap = ""
            L.append(""); paste.append((f"{fid}.gif", alt, cap))
        process(L, img)   # the business question always comes first
        img(ST.get("fig", M.COMBINED_OG_FIG))
        for t in ST.get("intro", PS[0]["hook"] + PS[0]["model_intro"]): L += [fmt(t), ""]
        L += [fmt(ST.get("guide", "Each section here tells the short version and ends with a link to the full one, where you can change the numbers and watch them recompute.")) + f" The whole series lives at [{SERIES}]({SITE}).", ""]
        for k, P in enumerate(PS):
            page = f"{SITE}{P['slug']}.html"
            L += [f"## Part {P['n']}: {P['title']}", ""]
            bridge = ST.get("bridges", {}).get(P["n"], [] if k == 0 else P["hook"][:1])
            for t in ([bridge] if isinstance(bridge, str) else bridge): L += [fmt(t), ""]
            for s in P["sections"]:
                L += [f"### {s['title']}", "", fmt(s["opener"]), ""]
                img(f"eq-p{P['n']}-{s['n']}-{s['id']}", "eq")
                L += [fmt(s["idea"]), ""]
                img(s["fig"])
                for t in s.get("story", s["body"][:1]): L += [fmt(t), ""]
                L += ["Worked example:", "", "```", byhand_text(s), "```", ""]
                L += [f"The full version, with a live panel: [{s['title'].split(':')[0]}]({page}#{s['id']})", ""]
        L += ["## Where this leaves us", ""]
        for t in ST.get("closing", PS[-1]["closing"]): L += [fmt(t), ""]
        tags = ST.get("tags", PS[0]["tags"]); L += ["Tags: " + ", ".join(tags), ""]
        if CREDIT: L += ["---", "", CREDIT, ""]   # the credit is the last line, and only here
        md = "\n".join(L)
        open("out/medium/story-medium.md", "w").write(md)
        g = ["| # | File | Alt text | Caption |", "|---|---|---|---|"]
        for k, (f, a, c) in enumerate(paste, 1): g.append(f"| {k} | {f} | {a} | {c} |")
        return dict(title=title), md, paste, "\n".join(g)

    S, md, paste, g = build_story()
    words = len(re.sub(r"```.*?```", "", md, flags=re.S).split())
    guide += [f"## The whole series as one story: {S['title']}", "", f"{len(paste)} images · about {words:,} words · about {round(words/238 + len(paste)*0.12)} min read", "", g, ""]
    print(f"story: {words} words, {len(paste)} images")
    open("out/medium/paste-guide.md", "w").write("\n".join(guide))
