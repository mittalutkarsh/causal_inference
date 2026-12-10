#!/usr/bin/env python3
"""Lint reader-facing text in chapter pages and notebooks.

Fails on two kinds of problem:
  1. Provenance / meta wording that must never reach readers: where the material came from, who taught it,
     how it was edited, citations before the end-of-book references ("supplied notebook", "editorial repair",
     "instructor", "voiceover", "transcript", "timestamp", "lecture", "course", "week 2", "not reproduced", ...).
  2. ai-style-avoided vocabulary and phrasing (hard-avoid words, promotional phrases, "serves as", "not only",
     more than one em dash per paragraph).
Usage: python3 lint_text.py book/ch06-*.html build/ch06/*.ipynb      (exit 1 on any FAIL)
Pages: only text Claude added is checked (.orig author text is skipped, except in chapters Claude wrote,
where source="written for the book" in content.json; pass --all to check everything).
"""
import json, re, sys

META = [r"supplied", r"editorial", r"instructor", r"voice ?-?over", r"transcript", r"\bASR\b", r"timestamp(?!\()", r"lecture",
        r"source notebook", r"original notebook", r"provided exercise", r"\bTODO\b", r"\bQ&A\b", r"spoken", r"teaching example",
        r"\bcourse\b", r"\bslack\b", r"\bweek \d(?![\d×x])", r"this week'?s lecture", r"earlier (full-data )?run", r"not reproduced",
        r"code repair", r"intended exact code", r"\buplimit\b", r"rishabh", r"mehrotra", r"\[\d{1,2}:\d{2}"]
HARD = ["delve", "tapestry", "landscape", "underscore", "testament", "pivotal", "vibrant", "intricate", "robust", "garner",
        "bolster", "meticulous", "showcase", "foster", "encompass"]
PHRASES = ["serves as", "stands as", "not only", "not just", "it's important to note", "in today's", "ever-evolving",
           "plays a crucial role", "a wide range of", "in conclusion", "delve into", "cutting-edge", "game-changer", "seamless"]
SOFT = ["crucial", "enhance", "valuable", "additionally", "interplay", "boasts", "align with"]


def paragraphs_from_html(path, all_text):
    from bs4 import BeautifulSoup
    soup = BeautifulSoup(open(path, encoding="utf-8").read(), "html.parser")
    for e in soup.select("table.mx, svg, script, style, .eq-raw, .tx, header.bookbar, nav, ol.secs"):   # ol.secs: source headings listed on the contents page
        e.decompose()
    if not all_text:
        for e in soup.select(".orig"):
            e.decompose()
    return [re.sub(r"\s+", " ", p.get_text(" ")).strip() for p in soup.select("p, li, dd, dt, figcaption, td, th, h2, h3, summary")]


def paragraphs_from_ipynb(path):
    nb = json.load(open(path))
    out = []
    for c in nb["cells"]:
        src = c["source"] if isinstance(c["source"], str) else "".join(c["source"])
        if c["cell_type"] == "markdown":
            out += [p.strip() for p in re.split(r"\n\s*\n", src) if p.strip()]
        else:   # comments and printed strings in code are reader-facing too
            out += [l.split("#", 1)[1].strip() for l in src.splitlines() if "#" in l and not l.strip().startswith("#!")]
    return out


def lint(paths, all_text=False):
    fails = 0
    for path in paths:
        paras = paragraphs_from_ipynb(path) if path.endswith(".ipynb") else paragraphs_from_html(path, all_text)
        issues = []
        for p in paras:
            low = p.lower()
            for pat in META:
                m = re.search(pat, p, re.I)
                if m and not re.search(r"pd\.Timestamp|timestamped \(t_dat\)", p):
                    issues.append(("meta", m.group(0), p[:110]))
            for w in HARD:
                if re.search(rf"\b{w}\w*", low): issues.append(("ai-word", w, p[:110]))
            for w in PHRASES:
                if w in low: issues.append(("ai-phrase", w, p[:110]))
            soft = [w for w in SOFT if re.search(rf"\b{w}\b", low)]
            if len(soft) >= 2: issues.append(("ai-soft", soft, p[:110]))
            if p.count("—") > 1: issues.append(("em-dash", p.count("—"), p[:110]))
        print(f"{path}: {'PASS' if not issues else f'{len(issues)} issue(s)'}")
        for kind, what, ctx in issues:
            print(f"   FAIL {kind}: {what!r} :: {ctx}")
        fails += len(issues)
    return 1 if fails else 0


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    sys.exit(lint(args, "--all" in sys.argv))
