#!/usr/bin/env python3
"""Audit a built chapter page against its source content.json.

Usage: python3 audit_page.py book/ch01-x.html build/ch01/content.json
Exit code 1 if any check FAILs.
"""
import json, os, re, sys
from bs4 import BeautifulSoup

norm = lambda s: re.sub(r"\s+", " ", s or "").strip()


def main(page, content_path):
    soup = BeautifulSoup(open(page, encoding="utf-8").read(), "html.parser")
    content = json.load(open(content_path))
    base = os.path.dirname(os.path.abspath(page))
    results = []

    def check(name, ok, detail=""):
        results.append((name, ok, detail))

    # 1. source coverage, verbatim + order
    origs = soup.select(".orig")
    orig_text = {}
    order = []
    for el in origs:
        sid = el.get("data-src")
        if sid:
            orig_text[sid] = norm(el.get_text())
            order.append(sid)
    missing, mismatch = [], []
    expected = []
    dropped = [b["id"] for b in content["blocks"] if b.get("dropped")]
    leaked_drop = [d for d in dropped if d in orig_text]
    check("dropped source blocks absent", not leaked_drop, f"{len(dropped)} dropped" + (f"; still shown: {leaked_drop}" if leaked_drop else ""))
    for b in content["blocks"]:
        if b.get("dropped"):
            continue
        if b["type"] == "figure":
            if b.get("caption") and b["caption"]["text"].strip():   # a caption emptied by an edit is not expected
                expected.append((b["id"] + "-cap", b["caption"]["text"]))
            continue
        if b["type"] == "table":
            continue
        expected.append((b["id"], b["text"]))
    for bid, txt in expected:
        if bid not in orig_text:
            missing.append(bid)
        elif orig_text[bid] != norm(txt):
            mismatch.append(bid)
    check("source blocks present", not missing, f"{len(expected) - len(missing)}/{len(expected)} present" + (f"; missing {missing}" if missing else ""))
    check("source text verbatim", not mismatch, f"mismatched: {mismatch}" if mismatch else "all identical")
    pos = [order.index(bid) for bid, _ in expected if bid in order]
    check("source order preserved", pos == sorted(pos), "" if pos == sorted(pos) else "blocks out of order")

    # 2. images
    figs = [b for b in content["blocks"] if b["type"] == "figure"]
    want = [im["src"] for f in figs for im in f["images"] if not im.get("excluded")]
    excluded = [im["src"] for f in figs for im in f["images"] if im.get("excluded")]
    leaked = [x for x in excluded if any(x in (img.get("src", "") + img.get("data-orig", "")) for img in soup.find_all("img"))
              or os.path.exists(os.path.join(base, x))]
    check("excluded images absent (page + files)", not leaked, f"{len(excluded)} excluded" + (f"; still present: {leaked}" if leaked else ""))
    have = [img.get("src", "") for img in soup.find_all("img")]
    lost = [w for w in want if w not in have and not any(h.startswith("data:") for h in have)]
    bad_files = [h for h in have if not h.startswith("data:") and not os.path.exists(os.path.join(base, h))]
    check("all source images placed", not lost, f"{len(want) - len(lost)}/{len(want)}" + (f"; lost {lost}" if lost else ""))
    check("image files exist", not bad_files, f"missing files: {bad_files}" if bad_files else f"{len(have)} ok")
    bad_links = [im["data-orig"] for im in soup.select(".figlink img[data-orig]") if not os.path.exists(os.path.join(base, im["data-orig"]))]
    check("original-resolution files exist", not bad_links, str(bad_links) if bad_links else f"{len(soup.select('.figlink img[data-orig]'))} ok")
    main_ = soup.select_one("main")
    file_links = [x["href"] for x in (main_.select("a[href]") if main_ else []) if not x["href"].startswith(("#", "http:", "https:", "mailto:")) and not x["href"].endswith(".html")]
    check("no links to files in the chapter body", not file_links, str(file_links[:5]) if file_links else "none")

    # 3. equation first
    bad_eq = []
    for sec in soup.find_all("section"):
        if "add" in (sec.get("class") or []):
            continue  # end matter (traps, glossary) has no equation
        kids = [k for k in sec.children if getattr(k, "name", None)]
        if len(kids) < 2 or kids[0].name != "h2" or "eq" not in (kids[1].get("class") or []):
            bad_eq.append(kids[0].get("id") if kids else "?")
    check("governing equation opens every section", not bad_eq, f"bad: {bad_eq}" if bad_eq else f"{len(soup.find_all('section'))} sections")

    # 4. frames
    fr_bad = []
    n_frames = 0
    for st in soup.select(".story"):
        for fr in st.select(".frame"):
            n_frames += 1
            pics = fr.select(":scope > .pic")
            cap = " ".join(p.get_text() for p in fr.select(".cap > p"))
            sents = [s for s in re.split(r"(?<=[.!?])\s+(?=[A-Z0-9\"“(])", norm(cap)) if s]
            ask = fr.select_one(".ask")
            if len(pics) != 1 or not pics[0].contents:
                fr_bad.append(f"{st['id']}#{fr['data-i']}: needs exactly one picture")
            if len(sents) > 3:
                fr_bad.append(f"{st['id']}#{fr['data-i']}: {len(sents)} sentences")
            if ask and not norm(ask.get_text()).endswith("?"):
                fr_bad.append(f"{st['id']}#{fr['data-i']}: Ask box is not a question")
    n_st = len(soup.select(".story"))
    short = [st["id"] for st in soup.select(".story") if not 3 <= len(st.select(".frame")) <= 9]
    check("frames: one picture, <=3 sentences", not fr_bad, f"{n_frames} frames in {n_st} stories" + (f"; {fr_bad}" if fr_bad else ""))
    check("stories have 3-9 frames", not short, f"out of range: {short}" if short else "ok")

    # 5. additions don't carry source text (toggle integrity)
    leaks = []
    long_src = [norm(t) for _, t in expected if len(norm(t)) > 60]
    for el in soup.select(".add"):
        if el.select(".orig"):
            continue
        tx = norm(el.get_text())
        for s in long_src:
            if s[:60] in tx:
                leaks.append(s[:40])
    check("additions don't duplicate source text", not leaks, f"{leaks}" if leaks else "ok")

    # 6. ids + anchors
    ids = [e["id"] for e in soup.find_all(id=True)]
    dup = sorted({i for i in ids if ids.count(i) > 1})
    check("no duplicate ids", not dup, f"dups: {dup[:10]}" if dup else f"{len(ids)} ids")
    broken = []
    for a in soup.find_all("a", href=True):
        h = a["href"]
        if h.startswith("#") and h[1:] and h[1:] not in ids:
            broken.append(h)
        elif not re.match(r"^(https?:|mailto:|#|data:)", h):
            path = h.split("#")[0]
            if path and not os.path.exists(os.path.join(base, path)):
                broken.append(h)
    check("internal links resolve", not broken, f"broken: {broken}" if broken else "ok")
    for td in soup.select("td[data-src]"):
        for ref in td["data-src"].split():
            if ref not in ids:
                broken.append(ref)
    check("by-hand trace links resolve", not broken, f"broken: {broken[:8]}" if broken else f"{len(soup.select('td[data-src]'))} traced cells")

    # 7. sandbox safety
    js = " ".join(s.get_text() for s in soup.find_all("script"))
    banned = [w for w in ("localStorage", "sessionStorage", "alert(", "confirm(", "prompt(") if w in js]
    check("sandbox-safe JS", not banned, f"found {banned}" if banned else "ok")

    w = max(len(n) for n, _, _ in results)
    fails = 0
    for n, ok, d in results:
        print(f"{'PASS' if ok else 'FAIL'}  {n.ljust(w)}  {d}")
        fails += not ok
    print(f"\n{len(results) - fails}/{len(results)} checks passed")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2]))
