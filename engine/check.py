"""python -m engine.check : number audit, credit only at the end of the Medium markdown, import-page rules (incl. absolute image URLs), alt text, GIF size, library material kept out,
originality guard (perceptual hash vs library figures), look-match report (warning), prose lint, voice lint (engine/voice.py), browser tests.
Exits non-zero if anything fails."""
import glob, hashlib, html, json, os, re, sys
from .config import parts, ROOT, CREDIT, SITE, GIF_MAX_MB

def plain(s):
    """Visible text of markdown/HTML, whitespace collapsed, for the credit search."""
    s = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", s)        # md links -> text
    s = re.sub(r"<[^>]+>", " ", s); s = html.unescape(s)
    s = re.sub(r"[*_`]", "", s)
    s = re.sub(r"\s+([.,;:!?])", r"\1", " ".join(s.split()))   # "Learning</a>." must still match "Learning."
    return s.lower()

def check_credit(mds, htmls):
    bad = []
    if not CREDIT: return ["(skipped: medium_credit is empty)"], []
    cp = plain(CREDIT)
    for f in htmls:
        t = open(f).read()
        if CREDIT in t or html.escape(CREDIT) in t or cp in plain(t): bad.append(f"credit appears in HTML: {f}")
    for f in mds:
        lines = [l for l in open(f).read().split("\n") if l.strip()]
        if not lines or lines[-1].strip() != CREDIT: bad.append(f"credit is not the last line: {f}")
        if sum(CREDIT in l for l in lines) != 1: bad.append(f"credit appears more than once: {f}")
    return [], bad

DATA_URI = re.compile(r"data:[\w.+-]+/[\w.+-]+[;,]", re.I)
def check_import(pages):
    bad = []
    for f in pages:
        t = open(f).read()
        if re.search(r"<pre\b", t, re.I): bad.append(f"<pre> in import page: {f}")
        if re.search(r"<script\b", t, re.I): bad.append(f"<script> in import page: {f}")
        if DATA_URI.search(t): bad.append(f"data: URI in import page: {f}")
        for src in re.findall(r"""<img\b[^>]*?\bsrc\s*=\s*["']([^"']*)""", t, re.I):
            if not src.startswith(SITE): bad.append(f"image not under site_url in import page: {f}: {src[:80]}")
        for href in re.findall(r"""<a\b[^>]*?\bhref\s*=\s*["']([^"']*)""", t, re.I):   # links into the companion site must land
            if not href.startswith(SITE): continue
            path, _, anc = href[len(SITE):].partition("#"); target = os.path.join("out/site", path or "index.html")
            if not os.path.isfile(target) or (anc and f'id="{anc}"' not in open(target).read()): bad.append(f"dead site link in import page: {f}: {href}")
    return bad

ALT_HTML = re.compile(r"""<img\b[^>]*?\balt\s*=\s*(?:"([^"]*)"|'([^']*)')""", re.I)
ALT_MD = re.compile(r"!\[(.*)\]\(gifs/[^)]+\)$")
def check_alt(htmls, mds):
    bad = []
    for f in htmls:
        for m in ALT_HTML.finditer(open(f).read()):
            a = html.unescape(m.group(1) if m.group(1) is not None else m.group(2))
            if "[" in a or "]" in a: bad.append(f"[ or ] in alt text: {f}: {a[:80]!r}")
    for f in mds:
        for l in open(f).read().split("\n"):
            m = ALT_MD.match(l)
            if m and ("[" in m.group(1) or "]" in m.group(1)): bad.append(f"[ or ] in alt text: {f}: {m.group(1)[:80]!r}")
    return bad

SHINGLE = 12
def words(s):
    """Lower-case word list of visible text, URLs dropped (citing a link is allowed), curly quotes straightened."""
    s = re.sub(r"<!--.*?-->|\*\[figure:[^\]]*\]\*", " ", s, flags=re.S)
    s = re.sub(r"https?://\S+", " ", plain(s).replace("\u2019", "'").replace("\u2018", "'"))
    return re.findall(r"[a-z0-9']+", s)

def check_library(out_files, texts):
    """library/ is third-party research material: no file, image or 12-word run of its text may reach out/."""
    libs = sorted(glob.glob("library/*/"))
    if not libs: return []
    bad = [f"library path in output: {f}" for f in out_files if "library" in f.split(os.sep)]
    sha = lambda f: hashlib.sha256(open(f, "rb").read()).hexdigest()
    lib = {sha(f): f for d in ("figures", "original") for f in glob.glob(f"library/*/{d}/**/*", recursive=True) if os.path.isfile(f)}
    bad += [f"{f} is a copy of {lib[h]}" for f in out_files if (h := sha(f)) in lib]
    src = {}
    for f in glob.glob("library/*/source.md"):
        w = words(open(f, encoding="utf-8").read())
        for i in range(len(w) - SHINGLE + 1): src.setdefault(" ".join(w[i:i + SHINGLE]), f)
    for f in texts:
        w, hits = words(open(f, encoding="utf-8").read()), set()
        for i in range(len(w) - SHINGLE + 1):
            g = " ".join(w[i:i + SHINGLE])
            if g in src and not hits: bad.append(f"{f}: {SHINGLE}-word run copied from {src[g]}: \"{g}\""); hits.add(g)
    return bad

def lint_prose(pages):
    """ai-style and provenance wording in the text Medium readers get (by-hand-book's lint_text.py, --all)."""
    import importlib.util, io, contextlib
    spec = importlib.util.spec_from_file_location("lint_text", ROOT / ".claude/skills/by-hand-book/scripts/lint_text.py")
    lt = importlib.util.module_from_spec(spec); spec.loader.exec_module(lt)
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf): rc = lt.lint(pages, all_text=True)
    print(buf.getvalue(), end="")
    return [l.strip() for l in buf.getvalue().split("\n") if l.strip().startswith("FAIL")] if rc else []

def main(browser=True):
    os.chdir(ROOT)
    if not os.path.isdir("out/site"): sys.exit("out/site missing: run `make build` first")
    from .config import ARTICLE
    if not (ARTICLE / "data.py").exists(): sys.exit("article/ has no data.py: check needs the article that built out/ (run `make example` or `make build check`)")
    htmls = sorted(glob.glob("out/**/*.html", recursive=True))
    mds = sorted(glob.glob("out/medium/part-*-medium.md")) + sorted(glob.glob("out/medium/story-medium.md"))
    imports = sorted(glob.glob("out/site/medium/*.html"))
    results = {}
    from . import audit_numbers
    print("== number audit"); n = audit_numbers.main(mds)
    results["number audit"] = [f"{n} untraced numbers"] if n else []
    notes, results["credit"] = check_credit(mds, htmls)
    results["import pages"] = check_import(imports) or ([] if imports else ["no import pages in out/site/medium/"])
    results["alt text"] = check_alt(htmls, mds)
    import meta, importlib
    from . import arch
    secs = [x["id"] for i in parts() for x in importlib.import_module(f"content_p{i}").PART["sections"]]
    results["process map"] = (arch.validate(meta.ARCH, secs) if getattr(meta, "ARCH", None) else []) + \
        ([] if getattr(meta, "ARCH", None) or not getattr(meta, "CASE", None) else ["CASE without ARCH"])   # every section lights a box
    results["hook"] = arch.validate_case(getattr(meta, "CASE", None)) + \
        arch.validate_openers([x for i in parts() for x in importlib.import_module(f"content_p{i}").PART["sections"]])   # hook, stakes, punch, question type and rung open every article
    big = [(g, os.path.getsize(g) / 1e6) for g in sorted(glob.glob("out/site/gifs/*.gif"))]
    results["gif size"] = [f"{g}: {mb:.2f} MB > gif.max_mb {GIF_MAX_MB:g}" for g, mb in big if mb > GIF_MAX_MB] + ([] if big else ["no GIFs in out/site/gifs/"])
    from . import look
    gifs = sorted(set(glob.glob("out/gifs/*.gif") + glob.glob("out/diagrams/*.gif")))
    edge = [g for g in gifs if any(m.get(os.path.basename(g)[:-4], {}).get("style") == "edge"
                                   for m in (json.load(open(j)) for j in glob.glob("out/*/figs.json") + glob.glob("out/figs.json")))]
    lib = look.load_library()
    print("== originality guard"); results["originality"] = []
    if lib:
        results["originality"], near = look.originality(gifs, lib)
        if near:
            p, (a, b, k, fr) = min(near.items(), key=lambda kv: min(kv[1][:2]))
            print(f"{len(gifs)} GIFs vs {len(lib)} library figures (fail at pHash <= {look.PHASH_MAX} or dHash <= {look.DHASH_MAX}); "
                  f"closest: {os.path.basename(p)} frame {fr} vs {k}, pHash {a}, dHash {b}")
    else: print("skipped: no library figures or look-index.json")
    if edge: print("== look-match (warning only)"); look.report(edge, lib, guard=False)
    results["library"] = check_library([f for f in glob.glob("out/**/*", recursive=True) if os.path.isfile(f)], mds + htmls)
    pages = [p for p in imports if os.path.basename(p).startswith(("part-", "story-"))]
    print("== prose lint"); results["prose lint"] = lint_prose(pages)
    from . import voice
    print("== voice"); results["voice"] = voice.lint(pages)[0] + voice.banned(htmls + mds)   # sentence length, filler openers, intensifiers, caption length
    if browser:
        from . import test_site
        print("== browser tests"); results["browser"] = test_site.main()
    print("\n== engine.check summary")
    for k, v in results.items():
        print(f"{'FAIL' if v else 'PASS'}  {k}" + (f"  {notes[0]}" if k == "credit" and notes else ""))
        for e in v[:20]: print("      -", e)
    print(f"files: {len(htmls)} HTML, {len(mds)} Medium markdown, {len(imports)} import pages")
    failed = [k for k, v in results.items() if v]
    sys.exit(1 if failed else 0)

if __name__ == "__main__":
    main(browser="--no-browser" not in sys.argv)
