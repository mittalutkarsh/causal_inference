# Templates

| File | Use |
|---|---|
| `chapter_build.py` + `chapter_text.py` | A complete, working chapter written for the book: equation-first sections, a See it story, a By hand block, a Try it, traps, cheat sheet, glossary and a verified workbook. Copy both to `build/chNN/`, rename `chapter_text` to `chNN_text`, set `CH` and `SLUG`. |
| `preface_data.py`, `faq_data.py` | Preface and FAQ sources (copied into `build/matter/` by `new_book.py`). |
| `reference_chapter_build.py` | The reference book's chapter 1 build (author source, 3 stories, 3 by-hand blocks): the richest example of the component library in use. |
| `reference_universe_music.json` | The reference book's cast, as a model of how a cast grows across 22 chapters. |

## The three kinds of chapter

**1. From the author's document (.docx, .md, .pdf).** Extract first:
```bash
python3 scripts/extract_docx.py <file>.docx --chapter N --out <book root>
```
Then build from `content.json` instead of `write_content`: keep every block verbatim with `rbk.orig(...)`, add stories
and by-hand blocks between blocks, and record every change with `c.edit(bid, original_text, new_text, reason)`,
`c.drop(bid, reason)`, `c.add_caption(bid, text)` or `c.exclude_image(bid, k, reason, book_dir)` so rebuilds re-apply
them. See `reference_chapter_build.py` and references/page-anatomy.md.

**2. Written for the book** (from slides, a guide, a paper or a brief): use `chapter_build.py` and `chapter_text.py`.
Papers are taught in the book's own words (references/sources-and-rights.md).

**3. Project chapter with code.** Like kind 2, plus a notebook built by a `make_notebook.py` script: prose cells in the
book's voice, code cells from the supplied notebook (optimized per references/code-speed.md), framework cells tagged
and wrapped with `scripts/guard_cells.py`, and the chapter's numbers read from the notebook's own run. Name companion
files in the page with `rbk.companion_files([...])` and copy them into `book/` so the export links them.
