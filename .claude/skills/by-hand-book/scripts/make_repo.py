#!/usr/bin/env python3
"""Assemble a ready-to-push GitHub repository for a by-hand book.

  python3 make_repo.py --root ~/mybook --out ~/mybook-repo [--skill-dir /path/to/by-hand-book]

Layout: docs/ (the site, GitHub Pages root, with .nojekyll), source/build/ (build scripts and sources, without review
screenshots or caches), source/skills/ (optional), README.md from book.json, and a .gitignore that keeps every PDF,
EPUB and zip out of the repository (the editions go to KDP, not to GitHub)."""
import argparse, json, os, re, shutil

IGNORE = shutil.ignore_patterns("review", "__pycache__", ".ipynb_checkpoints", "*.pdf", "*.epub", "*.zip", "stubs")
GITIGNORE = """# Book editions and build outputs are never committed: no PDFs, EPUBs or zips anywhere in this repository.
*.pdf
*.epub
*.zip
release/
__pycache__/
.DS_Store
.ipynb_checkpoints/
"""


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--root", required=True); ap.add_argument("--out", required=True); ap.add_argument("--skill-dir", action="append", default=[])
    a = ap.parse_args(); root = os.path.abspath(os.path.expanduser(a.root)); out = os.path.abspath(os.path.expanduser(a.out))
    cfg = json.load(open(os.path.join(root, "book", "book.json")))
    if os.path.exists(out): shutil.rmtree(out)
    shutil.copytree(os.path.join(root, "book"), os.path.join(out, "docs"), ignore=IGNORE)
    open(os.path.join(out, "docs", ".nojekyll"), "w").close()
    shutil.copytree(os.path.join(root, "build"), os.path.join(out, "source", "build"), ignore=IGNORE)
    for sd in a.skill_dir:
        shutil.copytree(sd, os.path.join(out, "source", "skills", os.path.basename(sd.rstrip("/"))), ignore=IGNORE)
    open(os.path.join(out, ".gitignore"), "w").write(GITIGNORE)
    nb = sorted(f for f in os.listdir(os.path.join(out, "docs")) if f.endswith(".ipynb"))
    req = os.path.exists(os.path.join(out, "docs", "requirements.txt"))
    readme = [f"# {cfg['title']}", "", f"*{cfg['subtitle']}*, by {cfg['authors']}." if cfg.get("subtitle") else f"By {cfg['authors']}.", ""]
    if cfg.get("site_url"): readme += [f"**Read online:** {cfg['site_url']}", ""]
    readme += [cfg.get("tagline", ""), "", "## What is here", "", "| Folder | Contents |", "|---|---|",
               "| `docs/` | The website (GitHub Pages root): contents page, chapters, workbooks" + (", notebooks" if nb else "") + (", requirements files" if req else "") + " |",
               "| `source/build/` | Per-chapter build scripts, chapter sources and data, preface and FAQ sources |"]
    if a.skill_dir: readme.append("| `source/skills/` | The skills used to build the book |")
    readme += ["", "The paperback and Kindle editions are not part of this repository.", ""]
    if nb and req:
        readme += ["## Running the notebooks", "", "```", "python -m venv venv", "source venv/bin/activate", "pip install -r docs/requirements.txt", "```", ""]
    readme += ["## Publishing the site", "", f"Settings → Pages → Deploy from a branch → branch `{cfg.get('repo_branch', 'main')}`, folder `/docs`.", ""]
    open(os.path.join(out, "README.md"), "w").write("\n".join(readme))
    big = [(os.path.join(d, f), os.path.getsize(os.path.join(d, f))) for d, _, fs in os.walk(out) for f in fs if os.path.getsize(os.path.join(d, f)) > 50 * 2**20]
    n = sum(len(fs) for _, _, fs in os.walk(out))
    print(f"repository at {out}: {n} files" + (f"; WARNING files over 50 MB: {big}" if big else "; no file over 50 MB"))


if __name__ == "__main__":
    main()
