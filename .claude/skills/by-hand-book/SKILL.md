---
name: by-hand-book
description: Build a complete technical book where every idea is worked "by hand" on small numbers, then carried into practice. Produces interactive HTML chapters (step-through visual stories, matrices that trace each number), Excel workbooks with live formulas, optional project notebooks, a preface and FAQ, an Amazon KDP paperback PDF and Kindle EPUB, and a GitHub Pages companion site. Use this skill whenever someone wants to write, build or extend a technical or quantitative book, turn chapter drafts, slides, papers or course material into book chapters, says "next chapter", "build this chapter", "add a preface/FAQ", "export to Kindle/KDP/paperback", "publish the book site", or wants visual, by-hand explanations of math, ML, statistics, finance or engineering topics at book length, even if they never say "skill".
---

# By-hand book builder

A book built with this skill explains every idea twice: first **by hand**, on a tiny running cast with numbers small
enough to check with a pencil, then in practical form. Each chapter is one HTML page with three layers:

| Layer | What it is |
|---|---|
| **Text** | The author's words kept verbatim (from their draft), or text written for the book in its own words |
| **See it** | Step-through visual stories: one idea per frame, a wrong answer shown and corrected, an "Ask yourself" prompt |
| **By hand** | Small matrices of real numbers in data-flow order, the equation above each block, every computed cell traceable to its inputs |

Every section opens with its governing equation. Every chapter ends with traps, a cheat sheet and glossary terms, and
has an Excel workbook that recomputes its by-hand numbers with live formulas. The same book folder becomes the
paperback PDF, the Kindle EPUB and the companion website.

## Start a new book (once)

```bash
export BOOK_SKILL=<this skill>/scripts
python3 $BOOK_SKILL/new_book.py --root <dir> --title "…" --authors "…" --subtitle "…" --tagline "…" \
    --site-url https://USER.github.io/REPO/ --repo https://github.com/USER/REPO
```
This writes `book/book.json` (settings), `book/universe.json` (the running cast) and `build/matter/` (preface and FAQ
sources). **Design the cast before chapter 1** with the author (`references/running-cast.md`): 3–5 named entities with
small numbers on 2–4 named dimensions, extended append-only for the rest of the book. Agree the parts of the book early;
the preface, FAQ and Figure P-1 are organised by part.

## Every chapter

1. **Read the source** with the file-reading skill. Identify the kind (`templates/README.md`): the author's draft
   (verbatim), material to write from (slides, guides, papers: the book's own words), or a project with code.
2. **Phase 1, the plan. No HTML yet.** Use `references/phase1-template.md`: a section map (equation, idea, story frames,
   by-hand matrices per section), Python output verifying every number, source issues (typos, wrong attributions,
   personal names, course framing, copyright), continuity with the cast, and for code a speed proposal
   (`references/code-speed.md`). **Stop and wait for "go".** Ask about decisions you cannot make (rights, names).
3. **Build.** Copy a template into `build/chNN/` (`templates/chapter_build.py`, or `templates/reference_chapter_build.py`
   for an author draft). Generate everything from data; never hand-type a number into HTML. Record every change to
   source text with `c.edit / c.drop / c.add_caption / c.exclude_image` anchored on the ORIGINAL text.
4. **Check, and fix every failure:**
   - `python3 $BOOK_SKILL/audit_page.py book/chNN-*.html build/chNN/content.json` (17 checks)
   - `python3 $BOOK_SKILL/lint_text.py [--all] book/chNN-*.html` (`--all` when the book wrote the text)
   - `python3 $BOOK_SKILL/render_check.py book/chNN-*.html --out build/chNN/review`, then LOOK at the screenshots
   - the workbook build asserts 0 formula errors and 0 mismatches against Python
   - rebuild the previous chapter (its "next" link changes)
5. **Report briefly:** what was built, numbers that matter, checks, source issues (also in `build/chNN/review-notes.md`),
   unverified claims, and decisions needed. Tell the author to keep `book_manifest.json` and `universe.json` if work
   continues in another conversation.

## The whole book

- **Preface and FAQ:** fill `build/matter/preface_data.py` and `faq_data.py`, run
  `python3 $BOOK_SKILL/build_matter.py book build/matter`, rebuild the first and last chapters (`references/site-and-repo.md`).
- **Editions:** `python3 $BOOK_SKILL/export_book.py --book book --out publish --trim 7x10 --title … --author … \
  --companion-url <site> --repo <repo>` (run PDF and EPUB separately, detached, for long books; `references/publishing.md`).
  Fix every preflight failure, verify the contents page numbers, and look at rendered pages.
- **Site and repository:** `make_repo.py`, then `check_site.py <repo>/docs` must print SITE OK. GitHub Pages publishes
  from `main`, `/docs`. Editions are never committed (`.gitignore` blocks PDF, EPUB, zip).
- After any content change: rebuild affected chapters, re-export both editions, re-run the site check.

## Non-negotiables, and why

- **The author's text is sacred.** Their words, images and order stay verbatim; additions go between blocks. The audit
  enforces it. Changes happen only as recorded edits the author approved, so they are visible and reversible.
- **Equation first, one idea per frame, real numbers in every by-hand block.** The two failures this skill exists to
  prevent are paragraphs posing as explanation and math shown only symbolically.
- **Every number is computed and asserted in Python**, and the workbook recomputes it. Toy numbers are labelled toy;
  real-world figures are labelled reported and attributed.
- **One cast, every chapter, append-only.** Readers should recognise a value from chapter 1 in chapter 15.
- **Rights and people** (`references/sources-and-rights.md`): third-party papers are taught in the book's own words; no
  personal names or photos of identifiable people; no course, lecture, transcript or speaker references; no
  company-internal figures; credits and the AI-content disclosure go at the end of the book.
- **No links to files inside chapter pages** (previews break them); the exported editions link files on the real site.

## Writing style

Terse and explicit: short sentences, named items, numbers ("rises from 0.52 to 0.88", not "changes significantly"), no
promotional or filler phrasing, at most one em dash per paragraph. If the author has a style skill (for example an
"AI style to avoid" list), follow it too. `lint_text.py` enforces the common rules; fix every hit.

## Folder layout

```
<root>/book/        the site: index.html, preface.html, faq.html, chNN-*.html, chNN-*.xlsx, notebooks, assets/,
                    book.json, universe.json, book_manifest.json, matter.json
<root>/build/chNN/  content.json, build_chNN.py, chNN_text.py, review-notes.md, review/ (screenshots, not shipped)
<root>/build/matter/ preface_data.py, faq_data.py
<root>/publish/     paperback-interior.pdf, kindle-ebook.epub, preflight.json
```

## Reference map (read when the step comes up)

| File | When |
|---|---|
| `page-anatomy.md` | before the first build: page structure, edits, captions, project chapters |
| `visual-story.md`, `by-hand.md`, `design-system.md` | designing stories, by-hand blocks, colours |
| `running-cast.md` | designing or extending the cast |
| `phase1-template.md` | every plan |
| `verification.md` | checks, render review, preflight details |
| `sources-and-rights.md` | any third-party source, names, slides, transcripts |
| `code-speed.md` | chapters with code to optimize |
| `publishing.md`, `site-and-repo.md` | exports, preface/FAQ, companion links, GitHub Pages |
| `lessons.md` | before large builds and exports: failures already solved |
