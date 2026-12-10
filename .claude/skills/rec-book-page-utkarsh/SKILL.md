---
name: "rec-book-page-utkarsh"
description: Turn a chapter page of Utkarsh's book "Personalized Recommendation at Scale" into a visual, by-hand explainer page. The author's original text and images are kept verbatim. Three layers are added on top. Step-through visual stories, one picture per frame, in the math-visual-workbench style. "By hand" numeric walkthroughs in the Kimi3 / Tom Yeh "AI by Hand" style, where every operation is a small matrix of real numbers with its equation above it. Section scaffolding opens each section with its governing equation. Use this skill whenever Utkarsh uploads a book page, chapter draft or section (.docx, .md, .pdf, pasted text). Also use it when he says "next page", "next chapter", "do the same for this", "build this page", "make the visual version", or mentions the recommendation book, recsys chapter, Kimi-style or by-hand explanation of a recommendation concept, or wants to publish the book on Amazon KDP (paperback, Kindle, print PDF, EPUB). Use it even if he does not name the skill.
---

# Rec-book page builder

Each page of the book becomes one self-contained HTML chapter page. On that page the **author's words and
images are kept exactly as written**. Visual stories and by-hand numeric walkthroughs are woven
in around them, and every section opens with its governing equation. The book will have many pages, so
consistency across pages matters as much as quality within one. The same tiny running universe
(users, items, numbers), the same role colours and the same components are reused everywhere.

## The three layers, and where each comes from

| Layer | Source of the style | What it looks like |
|---|---|---|
| **Original** | The author's .docx | His prose, bullets, headings, images and captions, verbatim. Nothing deleted, nothing reworded. |
| **See it** (visual story) | `prompt-math-visual-workbench` | A step-through explainer: one picture per frame, 1–3 sentences, an optional "Ask yourself" box. Concrete first, wrong answer first, it builds to the general rule. |
| **By hand** (numeric walkthrough) | Kimi3.xlsx, Tom Yeh's "AI by Hand" | Small matrices of real numbers laid out left-to-right in data-flow order. The equation sits above each block, cells are colour-coded by role, and hovering an output cell lights the inputs that made it. |

Plus the **scaffolding** every section gets: the governing equation in a display block (always first), a
one-sentence idea, and at the end of the page the traps, a cheat sheet and glossary terms.

## Read before building

Read these from `references/` before writing any build code. They hold the rules, and the reasons for them.

- `page-anatomy.md`: page structure, section order and how the layers interleave with the original text.
- `visual-story.md`: frame rules, the story arc and the primitive catalogue.
- `by-hand.md`: the Kimi3 method translated to recommendation math.
- `running-universe.md`: the book-wide cast of users and items and the numbers. Load `assets/universe.json`.
- `design-system.md`: palette, role colours, type and the "do not" list.
- `verification.md`: number verification, the audit and the render check.
- `publishing.md`: KDP paperback and Kindle export, the preflight rules, and the decisions and rights to settle.

`scripts/rbk.py` is the component library: page shell, stories, by-hand grids and SVG primitives.
`scripts/rbk_xlsx.py` builds the Kimi3-style companion workbook from the same data.
`scripts/example_build.py` is the complete chapter 1 build (3 stories, 3 by-hand blocks, end matter). Copy its pattern instead of starting from a blank file.

`PROMPT.md` has the short per-page request Utkarsh can paste, and a standalone version for use without the skill.

## Workflow

### Step 1: extract

```bash
python3 scripts/extract_docx.py <page>.docx --chapter <NN> --out book
```

This writes `build/chNN/content.json` with ordered blocks (headings, paragraphs with inline bold and italic,
list items, image groups with their captions). It also writes the images to `assets/chNN/`, both as web-sized
copies and as untouched originals. Read `content.json` and look at every image yourself. A caption that does
not match its image is a source issue to report.

For .md or pasted text, build `content.json` by hand in the same schema. For PDF, use the pdf-reading skill
to get the text and images out, then do the same.

If Utkarsh uploads an updated `universe.json` or `book_manifest.json`, use his copies. They hold the decisions
made in earlier chapters.

### Step 2: Phase 1, the plan (no HTML)

Use `references/phase1-template.md`. In short:
1. A **section map**. For each source section give its governing equation, the one-sentence idea, the
   signature visual, the story's frame list (picture + sentence for each) and any by-hand block, with its
   matrices written out.
2. The **Python output** that verifies every number the page will show.
3. **Source issues**: typos, caption and image mismatches, unverified factual claims (company figures,
   product names), and anything ambiguous. List them and do not fix them silently.
4. **Continuity**: which universe items, users and components are reused, and what is new.

Then **stop and wait for "go"**. Fixing the approach at the plan stage is cheap. Fixing 30 frames later is not.
If Utkarsh says up front "just build it", skip the stop, but still put the plan's contents in the final report.

### Step 3: Phase 2, build

1. Write `build/chNN/build_chNN.py` that imports `rbk`. All pictures and grids are generated from data.
   Never hand-type a number into HTML.
2. Run it. It writes `chNN-<slug>.html` and updates `index.html` and `book_manifest.json`.
3. Run `python3 scripts/audit_page.py <page.html> build/chNN/content.json` and fix every failure.
4. Run `python3 scripts/render_check.py <page.html> --out build/chNN/review`, then **view the contact
   sheets yourself**. Fix cut-off labels, overlaps, wrapped equations and frames that carry two ideas.
5. **Excel companion (on by default).** In the same build script, write `build_xlsx()` with `scripts/rbk_xlsx.py`.
   Mirror every by-hand block as live formulas. Then set `pg.companion` so the page links to the workbook. The
   build must call `recalc_and_verify()` and assert 0 formula errors and 0 mismatches against the Python numbers.
   Render it to PDF (`soffice --headless --convert-to pdf`) and look at the pages. Read the xlsx skill (`anthropic-skills:xlsx`)
   first. Skip the workbook only if Utkarsh says so.
6. Package: zip the `book/` folder (pages and `assets/`) to `out/` and present it, along
   with a single-file preview built with `--inline` (images base64-embedded) so it opens anywhere.

### Step 4: report (short)

- Audit counts, render-check results, and the workbook's recalc and verify counts (formulas, errors, verified cells).
- Source issues, with each one's location (also written to `build/chNN/review-notes.md`; never shown on the page).
- Claims that were not verified. The source's company figures stay as the author's claims. Say so, rather than
  presenting them as fact.
- New glossary terms, traps and universe changes added to the manifest.

## Publishing (Amazon KDP)

When Utkarsh asks to publish, or to produce the paperback, Kindle or print edition, read `references/publishing.md`
and run `scripts/export_book.py` over the whole `book/` folder. It builds the paperback PDF and the Kindle EPUB
from every chapter in the manifest, and writes `preflight.json`. Fix every preflight failure. Render the PDF
pages and look at them. Remind him of the blocking non-technical items: rights to the text and screenshots, KDP's
AI-content disclosure, employer policy, and the cover. The interactive `book/` folder becomes the companion
website (GitHub Pages), and both editions print its URL.

## Writing style for everything Claude adds (and for chat replies)

Utkarsh asked for terse, explicit writing that follows `/ai-style-avoided`
(`.claude/skills/ai-style-avoided/SKILL.md`). This applies to captions, idea lines, by-hand notes, traps,
the glossary, Claude-written chapters and chat replies:
- Short sentences, concrete nouns and numbers. Name the item, the value and the chapter: "Mixtape '96 rises
  from 0.52 to 0.88", not "the ranking changes significantly".
- No hard-avoid words, no promotional phrases, no "serves as" or "stands as", at most one em dash per
  paragraph, and no filler openers or closers.
- Before delivering, run `python3 scripts/lint_text.py book/chNN-*.html build/chNN/*.ipynb` (add `--all` for
  chapters Claude wrote). It fails on provenance or meta wording (supplied, editorial, instructor, voiceover,
  transcript, timestamps, lecture, course, week N, not reproduced, ...) and on ai-style vocabulary, in pages,
  notebook markdown and code comments. Fix every hit.
- Also lint the added text. Strip `.orig`, matrices and SVG from each page and run the
  book-proposal checker's word lists (`HARD`, `SOFT`, `PROMO`, `PHRASES`) over what remains. Fix every hit.

## Non-negotiables, and why

- **The original is sacred.** Every source paragraph, bullet, heading, image and caption appears verbatim
  and in its original order. The audit checks this. Additions go *between* original blocks, never inside a
  sentence. Typos are reported, not corrected, unless Utkarsh asks. There is no "original text only" toggle on the pages; Utkarsh asked for none.
- **Every image is kept**, at the position where it appeared. A group of images that share one caption
  becomes one figure grid with that caption. Each image links to its full-resolution original.
- **Governing equation first** in every section, before any prose or grid. Utkarsh has asked for this on
  every explainer. For a narrative section with no math, write the formal statement it implies. "Aspects of
  recommendation" becomes the top-k objective over user, context and catalogue.
- **One idea per frame, and real numbers in every by-hand block.** The two failure modes this skill exists to
  prevent are paragraphs posing as explanation, and math shown only symbolically.
- **Every number is computed in Python** and checked two ways (see `verification.md`). Hand-computable
  numbers (small integers) beat realistic decimals for by-hand blocks.
- **Same universe, same colours, every page.** A reader who met Ana's vector in chapter 1 should recognise it
  in chapter 9. Extend the universe if you need to (new items, new dimensions), but never change existing
  values. Record every extension in the manifest.
- **Additions are reasoning, not fact.** Illustrative numbers are labelled as toy numbers. Real-world figures
  are attributed to the source or to a cited reference.

## Folder conventions (the book grows page by page)

```
book/
  index.html                 # table of contents, built from book_manifest.json
  ch01-problem-formulation.html
  ch01-problem-formulation.xlsx   # by-hand companion, live formulas
  ch02-....html
  assets/ch01/img01.webp ... original/img01.png
  book_manifest.json         # chapters, sections, glossary, traps, universe changelog
  universe.json              # the running cast (copied from assets/ on chapter 1)
build/ch01/                  # content.json, build_ch01.py, review/ (not shipped)
```

At the end of each chapter, tell Utkarsh to keep `book_manifest.json` and `universe.json`, and to re-upload
them with the next page. The skill folder is read-only, so this is how continuity carries across conversations.
