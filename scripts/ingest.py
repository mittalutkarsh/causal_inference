"""Convert everything in upload_files/ to text in work/sources/, plus manifest.json."""
import json, re, subprocess, sys, shutil
from pathlib import Path
SRC, OUT = Path("upload_files"), Path("work/sources")
shutil.rmtree(OUT, ignore_errors=True)   # generated; files from an earlier run must not linger
OUT.mkdir(parents=True, exist_ok=True)
man, failed = [], []

def save(p, text, kind, extra=None):
    dst = OUT / (p.name + ".md"); dst.write_text(text, encoding="utf-8")   # notes.pptx.md: same-stem sources must not overwrite each other
    man.append(dict(file=p.name, type=kind, out=str(dst), words=len(text.split()), **(extra or {})))

def pptx(p):
    from pptx import Presentation
    pr = Presentation(p); parts = []
    for i, s in enumerate(pr.slides, 1):
        txt = [sh.text_frame.text for sh in s.shapes if sh.has_text_frame and sh.text_frame.text.strip()]
        notes = s.notes_slide.notes_text_frame.text if s.has_notes_slide else ""
        parts.append(f"## Slide {i}\n" + "\n".join(txt) + (f"\n\nSpeaker notes: {notes}" if notes.strip() else ""))
    save(p, "\n\n".join(parts), "pptx", {"slides": len(pr.slides)})

def pdf(p):
    import pdfplumber
    with pdfplumber.open(p) as d:
        pages = [f"## Page {i}\n{pg.extract_text() or ''}" for i, pg in enumerate(d.pages, 1)]
    save(p, "\n\n".join(pages), "pdf", {"pages": len(pages)})

def docx(p):
    if shutil.which("pandoc"):
        t = subprocess.run(["pandoc", str(p), "-t", "gfm"], capture_output=True, text=True, check=True).stdout
    else:
        import docx as D; t = "\n\n".join(x.text for x in D.Document(p).paragraphs)
    save(p, t, "docx")

def html(p):
    from bs4 import BeautifulSoup
    soup = BeautifulSoup(p.read_text(encoding="utf-8", errors="ignore"), "html.parser")
    for t in soup(["script", "style", "nav", "footer"]): t.decompose()
    root = soup.find("main") or soup.find("article") or soup.body or soup
    save(p, root.get_text("\n", strip=True), "html")

def transcript(p):
    t = p.read_text(encoding="utf-8", errors="ignore")
    t = re.sub(r"^WEBVTT.*?\n", "", t)
    t = re.sub(r"^\d+\s*$", "", t, flags=re.M)
    t = re.sub(r"^\d{1,2}:?\d{2}:\d{2}[.,]\d{3}\s*-->.*$", "", t, flags=re.M)
    t = re.sub(r"\n{2,}", "\n", t).strip()
    save(p, t, "transcript")

def ipynb(p):
    nb = json.loads(p.read_text(encoding="utf-8"))
    out = []
    for c in nb.get("cells", []):
        src = "".join(c.get("source", []))
        out.append(src if c.get("cell_type") == "markdown" else f"```python\n{src}\n```")
    save(p, "\n\n".join(out), "ipynb", {"cells": len(nb.get("cells", []))})

H = {".pptx": pptx, ".pdf": pdf, ".docx": docx, ".html": html, ".htm": html,
     ".vtt": transcript, ".srt": transcript, ".ipynb": ipynb}
for p in sorted(SRC.iterdir()):
    if p.name.startswith(".") or p.name == "README.md": continue
    ext = p.suffix.lower()
    try:
        if ext in H: H[ext](p)
        elif ext in (".md", ".txt"): save(p, p.read_text(encoding="utf-8", errors="ignore"), ext[1:])
        elif ext in (".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp"): man.append(dict(file=p.name, type="image", note="reference only; rebuild figures from data"))
        else: failed.append(f"{p.name}: unsupported type {ext}")
    except Exception as e:
        failed.append(f"{p.name}: {type(e).__name__}: {e}")
(OUT / "manifest.json").write_text(json.dumps(dict(files=man, failed=failed), indent=1))
for m in man: print(f"  {m['file']:40s} {m['type']:10s} {m.get('words', '')}")
for f in failed: print("  FAILED", f)
print(f"{len(man)} converted, {len(failed)} failed -> {OUT}")
sys.exit(1 if failed else 0)
