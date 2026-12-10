#!/usr/bin/env python3
"""Check a by-hand book site before publishing: every link and anchor resolves, the reading order is complete
(preface -> chapters -> FAQ, with prev/next both ways), the contents page links every chapter and workbook,
filenames are safe for GitHub Pages, and every page and asset loads over HTTP under the site's real subpath.

  python3 check_site.py BOOK_DIR [--subpath /REPO_NAME/]   (subpath defaults to the path of book.json's site_url)
Exits non-zero if anything fails."""
import argparse, functools, http.server, json, os, re, socketserver, sys, tempfile, threading, urllib.request
from urllib.parse import urldefrag, unquote, urljoin, urlparse
from bs4 import BeautifulSoup


def soup(path): return BeautifulSoup(open(path, encoding="utf-8").read(), "html.parser")


def crawl(root):
    seen, queue, broken, anchors, ids = set(), ["index.html"], [], [], {}
    while queue:
        p = queue.pop()
        if p in seen: continue
        seen.add(p); s = soup(os.path.join(root, p))
        for e in s.find_all(True):
            for attr in ("href", "src", "data-orig", "data-still"):
                v = e.get(attr)
                if not v or v.startswith(("http:", "https:", "mailto:", "data:", "javascript:")): continue
                url, frag = urldefrag(v); tgt = os.path.normpath(os.path.join(os.path.dirname(p), unquote(url))) if url else p
                if url and not os.path.exists(os.path.join(root, tgt)): broken.append((p, v)); continue
                if tgt.endswith(".html"):
                    if tgt not in ids: ids[tgt] = {x["id"] for x in soup(os.path.join(root, tgt)).select("[id]")}
                    if frag and frag not in ids[tgt]: anchors.append((p, v))
                    queue.append(tgt)
                else: seen.add(tgt)
    return seen, broken, anchors


def reading_order(root):
    man = json.load(open(os.path.join(root, "book_manifest.json"))); files = [c["file"] for c in man["chapters"]]
    order = ([f for f in ["preface.html"] if os.path.exists(os.path.join(root, f))] + files + [f for f in ["faq.html"] if os.path.exists(os.path.join(root, f))])
    bad = []
    for i, p in enumerate(order):
        bar = soup(os.path.join(root, p)).select_one("header") or soup(os.path.join(root, p))
        prev = next((a["href"] for a in bar.select("a[href]") if "prev" in a.get_text()), None)
        nxt = next((a["href"] for a in bar.select("a[href]") if "next" in a.get_text()), None)
        if prev != (order[i - 1] if i else None) or nxt != (order[i + 1] if i + 1 < len(order) else None): bad.append((p, prev, nxt))
    idx = {a["href"].split("#")[0] for a in soup(os.path.join(root, "index.html")).select("a[href]")}
    missing = [f for f in files + [f.replace(".html", ".xlsx") for f in files if os.path.exists(os.path.join(root, f.replace(".html", ".xlsx")))] if f not in idx]
    return order, bad, missing


def http_check(root, subpath):
    tmp = tempfile.mkdtemp(); link = os.path.join(tmp, subpath.strip("/")) if subpath.strip("/") else tmp
    if subpath.strip("/"): os.makedirs(os.path.dirname(link), exist_ok=True); os.symlink(root, link)
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *args): pass
    handler = functools.partial(Quiet, directory=tmp if subpath.strip("/") else root)
    srv = socketserver.TCPServer(("127.0.0.1", 0), handler); port = srv.server_address[1]
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{port}/{subpath.strip('/') + '/' if subpath.strip('/') else ''}"
    seen, queue, fails = set(), [base], []
    while queue:
        u = queue.pop()
        if u in seen: continue
        seen.add(u)
        try: body = urllib.request.urlopen(u).read()
        except Exception as e: fails.append((u, str(e))); continue
        if not (u.endswith(".html") or u.endswith("/")): continue
        for e in BeautifulSoup(body, "html.parser").find_all(True):
            for attr in ("href", "src"):
                v = e.get(attr)
                if not v or v.startswith(("http:", "https:", "mailto:", "data:", "javascript:", "#")): continue
                t = urldefrag(urljoin(u, v))[0]
                if t.endswith(".html"): queue.append(t)
                elif t not in seen:
                    seen.add(t)
                    try: urllib.request.urlopen(t).read(1)
                    except Exception as ex: fails.append((t, str(ex)))
    srv.shutdown()
    return len(seen), fails


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("book"); ap.add_argument("--subpath", default=None); a = ap.parse_args()
    root = os.path.abspath(a.book); cfg = json.load(open(os.path.join(root, "book.json"))) if os.path.exists(os.path.join(root, "book.json")) else {}
    sub = a.subpath if a.subpath is not None else urlparse(cfg.get("site_url", "")).path or "/"
    seen, broken, anchors = crawl(root)
    pages = sorted(x for x in seen if x.endswith(".html"))
    allf = {os.path.relpath(os.path.join(d, f), root) for d, _, fs in os.walk(root) for f in fs}
    unref = sorted(f for f in allf - seen if not f.startswith(".") and "/" not in f)
    order, bad_order, idx_missing = reading_order(root)
    unsafe = [f for f in os.listdir(root) if " " in f or (re.search("[A-Z]", f) and not f.startswith("README"))]
    n_http, http_fails = http_check(root, sub)
    print(f"pages reachable from index.html: {len(pages)} | broken links: {len(broken)} | broken anchors: {len(anchors)}")
    print(f"reading order ({len(order)} pages) problems: {bad_order or 'none'} | contents page missing links: {idx_missing or 'none'}")
    print(f"unsafe filenames: {unsafe or 'none'} | HTTP under '{sub}': {n_http} requests, {len(http_fails)} failures")
    print(f"top-level files nothing links to (fine if named in text, e.g. notebooks): {unref}")
    for x in (broken[:10] + anchors[:10] + http_fails[:10]): print("  FAIL", x)
    ok = not (broken or anchors or bad_order or idx_missing or unsafe or http_fails)
    print("SITE OK" if ok else "SITE HAS PROBLEMS"); sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
