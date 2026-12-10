# Front matter, back matter, the site and the repository

## Preface and FAQ (`build/matter/`)
- `preface_data.py`: INTRO, SECTIONS, STRUCTURE_INTRO, PARTS (title, chapter range, question, paragraphs that introduce
  every chapter), optional REQUIREMENTS / DATASETS (blocks: text, {"note"}, {"code"}, {"files"}), CLOSING, COMPANION.
  `[[ch:N]]` becomes a link on the site and "Chapter N" in print and Kindle. Write it in the book's own words; a
  reference book's preface may guide the layout, never the text.
- `faq_data.py`: questions gathered from all Q&A material, deduplicated (merge overlapping questions into one answer),
  progressive (book order, later answers build on earlier ones), each with chapter pointers. Re-check for repeats
  whenever questions are added.
- `python3 scripts/build_matter.py book/ build/matter/` writes preface.html, faq.html and matter.json. Then rebuild the
  first and last chapters (their prev/next links point to the preface and FAQ) and export.
- The exporter puts the preface after the contents (with Figure P-1, the part/chapter map) and the FAQ as back matter
  starting on a right-hand page with its own running head; both appear in the contents and in the Kindle spine.

## Companion links in print and Kindle
With `--companion-url` and `--repo` set, each chapter opens with a "Companion files" box of short actions:
interactive chapter (GitHub Pages), notebook (Run in Colab, or view on GitHub), workbook (direct download), code and
reports (GitHub file view). Files are found by name (`chNN-*`, `chNN_*`). Confirm the repository's branch first
(`--repo-branch`, default main); links assume the site lives in `docs/`.

## Repository and site
1. `python3 scripts/make_repo.py --root <book root> --out <repo dir> [--skill-dir <skill>]` assembles docs/ (+ .nojekyll),
   source/, README.md (from book.json) and a .gitignore that blocks *.pdf, *.epub, *.zip.
2. `python3 scripts/check_site.py <repo dir>/docs` must print SITE OK: links, anchors, reading order, contents links,
   filenames, and HTTP under the site's real subpath.
3. Push; then Settings → Pages → Deploy from a branch → main, `/docs`. Hard-refresh after the first deployment.
4. Editions go to KDP, not GitHub. A public full-text site may conflict with KDP Select exclusivity; tell the author.
