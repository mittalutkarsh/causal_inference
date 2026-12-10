#!/usr/bin/env python3
"""Build the book's front and back matter from one source each (usage: build_matter.py BOOK_DIR MATTER_DIR):
  MATTER_DIR/preface_data.py -> BOOK_DIR/preface.html (site) + matter.json['preface'] (print, Kindle)
  MATTER_DIR/faq_data.py     -> BOOK_DIR/faq.html (site) + matter.json['faq'] (print, Kindle)
Settings (title, site and repository addresses) come from BOOK_DIR/book.json.
[[ch:N]] becomes a link to the chapter on the site and plain 'Chapter N' in print and Kindle."""
import html, json, os, re, sys
BOOK = os.path.abspath(sys.argv[1]); MATTER = os.path.abspath(sys.argv[2])
sys.path.insert(0, MATTER)
import preface_data as P
from faq_data import PARTS as FAQ_PARTS
CFG = json.load(open(os.path.join(BOOK, "book.json")))
TITLE = CFG["title"]
SITE_URL = CFG.get("site_url", "").rstrip("/")
_rp = re.sub(r"^https?://github\.com/", "", CFG.get("repo", "")).rstrip("/").removesuffix(".git")
REPO_BLOB = f"https://github.com/{_rp}/blob/{CFG.get('repo_branch', 'main')}/{CFG.get('repo_path', 'docs')}" if _rp else SITE_URL
MAN = json.load(open(os.path.join(BOOK, "book_manifest.json")))
FILE = {c["n"]: c["file"] for c in MAN["chapters"]}
esc = html.escape


def refs(text, site):
    def rep(m):
        n = int(m.group(1))
        return f'<a href="{FILE[n]}">Chapter {n}</a>' if site and n in FILE else f"Chapter {n}"   # chapters not built yet stay plain text
    return re.sub(r"\[\[ch:(\d+)\]\]", rep, text)


def block(x, site):
    if isinstance(x, dict) and "note" in x:
        return f'<div class="note"><p class="nh">NOTE</p><p>{refs(x["note"], site)}</p></div>'
    if isinstance(x, dict) and "files" in x:
        base = "" if site else REPO_BLOB + "/"
        return '<ul class="files">' + "".join(f'<li><a href="{base}{f}">{esc(f)}</a>: {esc(what)}</li>' for f, what in x["files"]) + "</ul>"
    if isinstance(x, dict) and "code" in x:
        return f'<pre class="code"><code>{esc(x["code"])}</code></pre>'
    return f"<p>{refs(x, site)}</p>"




def figure_p1(site):
    """Figure P-1: one column per part, a numbered box per chapter, the part's question underneath (an HTML table, so it
    renders the same on the site, in print and on Kindle)."""
    titles = {c["n"]: c["title"] for c in MAN["chapters"]}
    cols = []
    for k, (t, r, q, _) in enumerate(P.PARTS, 1):
        lo, hi = (int(x) for x in r.split("–"))
        boxes = "".join(f'<div class="chbox"><span class="num">{n}</span>' + (f'<a href="{FILE[n]}">{esc(titles[n])}</a>' if site else esc(titles[n])) + "</div>"
                        for n in range(lo, hi + 1) if n in FILE)                     # only chapters built so far
        cols.append((f'<div class="ph"><span class="pn">Part {k}</span><br/>{esc(t.split(": ", 1)[1])}</div>', boxes, f'<div class="pqq">{esc(getattr(P, "PART_SHORT_Q", {}).get(k, q))}</div>'))
    head = "".join(f"<td>{h}</td>" for h, _, _ in cols); body = "".join(f'<td class="col">{b}</td>' for _, b, _ in cols); foot = "".join(f"<td>{q}</td>" for _, _, q in cols)
    return (f'<figure class="pfig" id="figure-p1"><table class="partmap"><tr class="hd">{head}</tr><tr>{body}</tr><tr class="ft">{foot}</tr></table>'
            f'<figcaption><b>Figure P-1.</b> All parts and chapters of the book. Each part ends with a project chapter, and each answers the question beneath it.</figcaption></figure>')


def figure_p1_old(site):
    rows = "".join(f'<tr><td class="pt">{esc(t.split(":")[0])}</td><td><b>{esc(t.split(": ", 1)[1])}</b><br/><span class="pq">{esc(q)}</span></td><td class="pc">Chapters {esc(r)}</td></tr>'
                   for t, r, q, _ in P.PARTS)
    return (f'<figure class="pfig" id="figure-p1"><table class="parts">{rows}</table>'
            f'<figcaption><b>Figure P-1.</b> The four parts of the book and the question each one answers. Each part ends with a project chapter.</figcaption></figure>')


def preface_body(site):
    out = [f"<p>{refs(p, site)}</p>" for p in P.INTRO]
    for head, paras in P.SECTIONS:
        out.append(f'<h2>{esc(head)}</h2>'); out += [block(p, site) for p in paras]
    out.append('<h2>Book Structure</h2>'); out.append(f"<p>{refs(P.STRUCTURE_INTRO, site)}</p>"); out.append(figure_p1(site))
    for t, r, q, paras in P.PARTS:
        out.append(f'<h3>{esc(t)}</h3>'); out += [f"<p>{refs(p, site)}</p>" for p in paras]
    if getattr(P, "REQUIREMENTS", None):
        out.append('<h2>Hardware and Software Requirements</h2>'); out += [block(p, site) for p in P.REQUIREMENTS]
    if getattr(P, "DATASETS", None):
        out.append('<h2>Datasets and Accounts</h2>'); out += [block(p, site) for p in P.DATASETS]
    out.append('<h2>Frequently Asked Questions</h2>'); out += [f"<p>{refs(p, site)}</p>" for p in P.CLOSING]
    if getattr(P, "COMPANION", ""):
        out.append('<h2>Companion Materials</h2>'); out.append(f"<p>{esc(P.COMPANION)}</p>")
    return "".join(out)


def ch_list(cs, site):
    names = [(f'<a href="{FILE[c]}">{c}</a>' if site and c in FILE else str(c)) for c in cs]
    word = "Chapter" if len(cs) == 1 else "Chapters"
    return f"{word} {names[0]}" if len(cs) == 1 else f"{word} {', '.join(names[:-1])} and {names[-1]}"


def faq_body(site):
    intro = getattr(sys.modules.get("faq_data"), "INTRO", "These questions follow the order of the book. Later answers build on earlier ones; each points to the chapters that explain it in full.")
    n = 0; out = [f'<p>{esc(intro)}</p>']
    for pi, (title, sub, qs) in enumerate(FAQ_PARTS, 1):
        out.append(f'<h2 id="faq-part{pi}">Part {pi}. {esc(title)}</h2><p class="fsub">{esc(sub)}</p>')
        for q, a, cs in qs:
            n += 1
            out.append(f'<div class="qa" id="q{n}"><h3><span class="qn">Q{n}.</span> {esc(q)}</h3><p>{esc(a)}</p><p class="see">See {ch_list(cs, site)}.</p></div>')
    return "".join(out), n


SITE_CSS = """:root{--ink:#1B2433;--ink2:#4A5568;--rule:#D5DBE5;--user:#2457C5;--accent:#8B1A1A;--serif:"Source Serif 4",Georgia,serif;--sans:system-ui,-apple-system,"Segoe UI",sans-serif}
*{box-sizing:border-box}body{margin:0;color:var(--ink);font:17px/1.62 var(--serif);background:#fff}a{color:var(--user)}
.bookbar{position:sticky;top:0;z-index:20;display:flex;gap:16px;align-items:center;padding:8px 20px;background:var(--ink);color:#fff;font:14px/1.3 var(--serif)}
.bookbar a{color:#fff;text-decoration:none;opacity:.85}.bookbar a:hover{opacity:1;text-decoration:underline}.bookbar .bt{font-weight:700}.bookbar .sp{flex:1}
main{max-width:760px;margin:0 auto;padding:36px 20px 120px}
h1{font:700 2.1rem/1.15 var(--sans);margin:.3em 0 .6em;padding-bottom:.35em;border-bottom:1.5px solid var(--ink)}
h2{font:700 1.35rem/1.25 var(--sans);color:var(--accent);margin:1.8em 0 .5em}
h3{font:700 1.05rem/1.3 var(--sans);margin:1.4em 0 .35em}
.parts{width:100%;border-collapse:collapse;font:15px/1.4 var(--sans);margin:.6em 0}.parts td{border:1px solid var(--rule);padding:8px 10px;vertical-align:top}
.parts .pt{white-space:nowrap;font-weight:700;color:var(--accent)}.parts .pc{white-space:nowrap;color:var(--ink2)}.parts .pq{color:var(--ink2);font-style:italic}
figure{margin:1.2em 0}figcaption{font-size:.9rem;color:var(--ink2)}
.fsub{color:var(--ink2);font-style:italic;margin-top:-.3em}.qa h3{color:var(--ink)}.qn{color:var(--user)}.see{font:italic .88rem var(--sans);color:var(--ink2);margin-top:-.4em}
.partmap{width:100%;border-collapse:separate;border-spacing:10px 0;table-layout:fixed;font:14px/1.3 var(--sans)}.partmap td{vertical-align:top;text-align:center}
.partmap .ph{font:700 15px/1.25 var(--sans);color:var(--ink2)}.partmap .pn{font-size:20px;color:var(--ink)}.chbox{position:relative;border:2px solid var(--ink);border-radius:6px;background:#EEF1F5;padding:20px 8px 10px;margin:10px 0;font-size:13.5px}
.chbox a{color:var(--ink);text-decoration:none}.chbox a:hover{text-decoration:underline}.chbox .num{position:absolute;top:-2px;left:-2px;background:var(--ink);color:#fff;font:700 12px var(--sans);border-radius:5px 0 5px 0;padding:2px 6px}
.partmap .ft td{border-top:2px dashed var(--ink2);padding-top:6px}.pqq{font-style:italic;font-size:13px;color:var(--ink2)}
.note{border:1px solid var(--rule);background:#F7F8FB;padding:4px 18px;margin:1em 0}.note .nh{text-align:center;font:700 13px var(--sans);letter-spacing:.12em;color:var(--ink2);margin:.6em 0 .2em}
pre.code{background:#F4F6FA;border:1px solid var(--rule);padding:10px 14px;overflow-x:auto;font:13.5px/1.5 ui-monospace,Menlo,monospace}
.qnav{font:14px var(--sans);background:#F4F6FA;border:1px solid var(--rule);padding:10px 14px;border-radius:6px}"""


def site_page(title, body, prev_link, next_link, extra=""):
    nav = (f'<a href="{prev_link}">← prev</a> ' if prev_link else "") + '<a href="index.html">contents</a>' + (f' <a href="{next_link}">next →</a>' if next_link else "")
    return (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>{esc(title)} · {TITLE}</title><link href="https://fonts.googleapis.com/css2?family=Source+Serif+4:ital,opsz,wght@0,8..60,400;0,8..60,700;1,8..60,400&display=swap" rel="stylesheet">'
            f'<style>{SITE_CSS}</style></head><body><header class="bookbar"><span class="bt">{TITLE}</span><span class="sp"></span>{nav}</header>'
            f'<main><h1>{esc(title)}</h1>{extra}{body}</main></body></html>')


def main():
    if not FILE:
        sys.exit("build at least one chapter before the preface and FAQ")
    first, last = FILE[min(FILE)], FILE[max(FILE)]
    open(os.path.join(BOOK, "preface.html"), "w").write(site_page("Preface", preface_body(True), None, first))
    fb_site, n = faq_body(True)
    qnav = '<p class="qnav">' + " · ".join(f'<a href="#faq-part{i}">Part {i}. {esc(t)}</a>' for i, (t, _, _) in enumerate(FAQ_PARTS, 1)) + "</p>"
    open(os.path.join(BOOK, "faq.html"), "w").write(site_page("Frequently Asked Questions", fb_site, last, None, qnav))
    fb_print, _ = faq_body(False)
    matter = {"preface": {"title": "Preface", "html": preface_body(False)},
              "faq": {"title": "Frequently Asked Questions", "html": fb_print, "questions": n,
                      "parts": [(f"faq-part{i}", f"Part {i}. {t}") for i, (t, _, _) in enumerate(FAQ_PARTS, 1)]}}
    json.dump(matter, open(os.path.join(BOOK, "matter.json"), "w"), indent=1, ensure_ascii=False)
    print("wrote preface.html, faq.html, matter.json;", n, "questions")


if __name__ == "__main__":
    main()
