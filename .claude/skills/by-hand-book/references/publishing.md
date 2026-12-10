# Publishing on Amazon KDP

The book ships in three forms, all built from the same chapter pages:

| Edition | File | Built by | Notes |
|---|---|---|---|
| Paperback (and hardcover) | `paperback-interior.pdf` | `export_book.py` | Every frame printed, in colour, at the chosen trim |
| Kindle eBook | `kindle-ebook.epub` | `export_book.py` | Reflowable. Pictures are images and captions are live text |
| Companion website | `book/` folder (the interactive pages and workbooks) | the chapter builds | Host on GitHub Pages. Both editions print its URL |

Kindle runs no JavaScript, so the interactive pages can't be uploaded as they are. The interactivity lives on the
companion site, and the book points readers to it.

## Run

```bash
python3 scripts/export_book.py --book <root>/book --out <root>/publish --trim 7x10 \
  --title "Personalized Recommendation at Scale" --subtitle "..." --author "..." --year 2026 \
  --companion-url https://<user>.github.io/<repo>/ [--isbn ...]
```
The values can also live in `book_manifest.json` under `"meta"`, so every rebuild uses them. The command writes
`paperback-interior.pdf`, `kindle-ebook.epub` and `preflight.json`.

## Book typesetting (how the editions differ from the web page)
The web page is interactive. The book editions follow technical-book conventions:
- **Numbered figures.** Every story step and every by-hand block becomes "Figure N-k." with a centred italic
  caption (the frame text). Source figures join the same sequence, so the author's Figure 1 becomes Figure 1-1.
  The story title becomes a small sans heading above its figures. "Ask yourself" becomes a slim sidebar after its
  figure.
- **Type:** serif body, ragged right, 10.5 pt / 1.55. Bold sans headings. Condensed sans for every label inside a
  diagram or matrix. Equations are centred and unboxed, with their "where…" note in small text below.
- **Running heads** are stamped after layout: the book title on left pages, "Chapter N. Title" on right pages,
  and none on front matter, chapter openers or blank pages.
- **Kindle:** figures are rendered at 3× resolution, with captions kept as real text underneath.
- When writing new additions, refer to figures by number where it helps ("as Figure 1-6 shows"). The numbers
  are assigned in document order at export time, so check them in the exported PDF.

## What the exporter does
- **Front matter:** title page, copyright page (placeholders in brackets), a contents page with real page numbers
  (two-pass render) and "How to read this book" (the colour key and the companion URL).
- **Chapters** start on a right-hand page; the exporter inserts a blank page where needed.
- **Equations** are typeset by pdflatex: vector SVG for print, 300-dpi opaque PNG for Kindle.
- **Stories** print every frame in order, and "Step k of n" replaces Back/Next. **Try it** answers move to a
  per-chapter Answers list.
- **Emoji** in the author's text become inline images, because colour-emoji fonts embed as Type 3 in PDF.
- Wide by-hand rows wrap. If one is still too wide it is scaled, and the preflight then flags any text under 7 pt.
- Margins are mirrored: inside 0.75" (raised automatically if the page count needs more), outside 0.6", top 0.7",
  bottom 0.8". There is no bleed, so the PDF page size equals the trim.

## Preflight (preflight.json). Fix every failure before upload
Print: page size equals trim, text ≥ 7 pt (rotated labels measured correctly), every glyph and image inside the
margins (KDP's gutter-by-page-count table), fonts embedded with no Type 3, raster images ≥ 300 dpi, and ≥ 24 pages.
EPUB: mimetype first and uncompressed, well-formed XHTML, no scripts, no inline SVG, no transparent PNGs, every
reference resolving, and alt text on every image.
Then: open the EPUB in **Kindle Previewer** and the PDF in **KDP's Print Previewer** on upload, and order a
**proof copy** before release.

## Decisions for the author (ask once, record in the manifest `meta`)
- **Trim:** 7×10 (the default) suits matrices and frames. 6×9 is cheaper but gives a narrower column, so more
  rows wrap. 8×10 and above is roomier.
- **Ink:** the role colours carry meaning, so the default is **premium colour**. Black-and-white would need a
  grayscale-safe redesign (patterns or labels instead of tints). Check KDP's printing-cost calculator, because
  colour costs much more per copy.
- **Fonts:** put static TTFs of Source Serif 4 and JetBrains Mono (both OFL) in `book/fonts/` to use the
  design fonts. Otherwise the exporter falls back to Caladea and DejaVu Sans Mono. Never use variable fonts in
  print, because Chromium embeds them as Type 3.

## Before upload: not technical, but blocking
- **Rights to the text.** KDP requires that you hold the rights. If any chapter text comes from course material
  or a co-written source, get written permission.
- **Third-party screenshots** (Spotify, Netflix and so on) need permission, or a decision you have taken
  advice on. Trademark notices are on the copyright page.
- **AI disclosure.** KDP asks at upload whether the book contains AI-generated text or images. The See-it
  captions, the By-hand notes, the traps, the glossary and the diagrams in these pages were drafted with Claude,
  so answer that question accordingly. Rewriting them in your own words does not change the answer under KDP's
  definition.
- **Employer policy.** Check your company's outside-activities and IP policy for a book in your work domain.
- **Cover:** KDP needs a separate full-wrap cover PDF. The spine width depends on the final page count and the
  paper, so make the cover last.

## Front and back matter (preface, FAQ)

The book's `build/matter/build_matter.py` turns `preface_data.py` and `build/faq/faq_data.py` into:
- `book/preface.html` and `book/faq.html` (site pages; `[[ch:N]]` becomes a chapter link);
- `book/matter.json`, which `export_book.py` reads when present.

In print, the preface follows the contents inside the front matter, and its page number is found by text in
pass 1. The FAQ is back matter: it starts on a right-hand page, has its own running head, and its part
headings are contents entries. In the Kindle edition it is `preface.xhtml` after the title page and
`faq.xhtml` after the last chapter, both in the spine, nav and NCX. Chapter 1's "prev" link and the last
chapter's "next" link point to the preface and the FAQ, and the contents page links to both.
After editing either source: run `build_matter.py`, rebuild the first and last chapters, then export.

## Companion-file links in print and Kindle

With `--companion-url` set to the real site, `export_book.py` adds a "Companion files for this chapter" box after each
chapter's outcomes. It holds absolute links to every file in the site folder named `chNN-*` or `chNN_*`: the
interactive page, workbook, notebook, code and reports, with the file names printed for paper readers. It replaces the
page's plain-text "Companion files:" line. The preface links the requirements files the same way.
Chapter pages on the site keep the no-file-links rule; these links exist only in the exported editions.
- With `--repo` (and `--repo-branch`, default `main`; `--repo-path`, default `docs`) each file links to where it opens
  best: pages to GitHub Pages; notebooks to Google Colab (plus GitHub's view); workbooks to a direct GitHub download;
  code, reports and text to GitHub's file view. The box shows short action labels only; the front matter prints the
  site and repository addresses once for paper readers.
