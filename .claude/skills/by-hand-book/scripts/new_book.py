#!/usr/bin/env python3
"""Start a new by-hand book: folders, book.json, a universe template, and preface/FAQ sources.

  python3 new_book.py --root ~/mybook --title "Linear Algebra by Hand" --authors "A. Author" \
      --subtitle "..." --tagline "..." --site-url https://USER.github.io/REPO/ --repo https://github.com/USER/REPO
"""
import argparse, json, os, shutil

HERE = os.path.dirname(os.path.abspath(__file__)); TEMPLATES = os.path.join(HERE, "..", "templates")

UNIVERSE = {"version": 1, "note": "The running cast: tiny, hand-checkable numbers reused in every chapter. Append only; never change existing values.",
            "dims": ["dim1", "dim2", "dim3"],
            "cast_tables": [{"title": "Cast", "columns": ["name", "values", "role"], "rows": [["A", "[1, 0, 2]", "first example"], ["B", "[0, 3, 1]", "second example"]]}],
            "changelog": [{"chapter": 0, "change": "Initial cast."}]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True); ap.add_argument("--title", required=True); ap.add_argument("--authors", required=True)
    ap.add_argument("--subtitle", default=""); ap.add_argument("--tagline", default="Every method worked through by hand with small numbers, then carried into practice.")
    ap.add_argument("--site-url", default=""); ap.add_argument("--repo", default=""); ap.add_argument("--repo-branch", default="main")
    a = ap.parse_args()
    root = os.path.abspath(os.path.expanduser(a.root))
    for d in ("book", "build", "build/matter", "publish", "preview"):
        os.makedirs(os.path.join(root, d), exist_ok=True)
    cfg = {"title": a.title, "subtitle": a.subtitle, "authors": a.authors, "tagline": a.tagline, "site_url": a.site_url, "repo": a.repo,
           "repo_branch": a.repo_branch, "repo_path": "docs", "trim": "7x10"}
    json.dump(cfg, open(os.path.join(root, "book", "book.json"), "w"), indent=1)
    up = os.path.join(root, "book", "universe.json")
    if not os.path.exists(up):
        json.dump(UNIVERSE, open(up, "w"), indent=1)
    for f in ("preface_data.py", "faq_data.py"):
        dst = os.path.join(root, "build", "matter", f)
        if not os.path.exists(dst):
            shutil.copy(os.path.join(TEMPLATES, f), dst)
    print(f"New book at {root}\n  book/book.json       settings (title, authors, site and repository addresses)\n"
          f"  book/universe.json   running cast: design it before chapter 1 (see references/running-cast.md)\n"
          f"  build/matter/        preface_data.py and faq_data.py templates\n"
          f"Next: plan chapter 1 (references/phase1-template.md), then copy a chapter template from templates/.")


if __name__ == "__main__":
    main()
