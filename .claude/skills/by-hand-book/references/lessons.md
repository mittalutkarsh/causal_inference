# Lessons from the first book (each one cost a rebuild)

Read before a large build or an export. Each item names the symptom, the cause and the fix now in the scripts.

## Building pages
- **Edits must survive rebuilds.** Anchor every `c.edit()` on the ORIGINAL source text, never on `c.get(bid)["html"]`.
  `edit()` skips edits already logged and does not re-log no-op edits. Check: rebuild twice, the edit count in
  content.json must not grow.
- **No links to files in chapter bodies.** Hosted previews resolve relative links to the preview's own domain. Name
  companion files in plain text with `rbk.companion_files()`; images carry `data-orig`, not a link. Audit check 17.
- **Figures are numbered in reading order** by the page (`number_figures`), so added figures and source figures
  share one sequence that matches print.
- **Stories need 3–9 frames**; the audit fails 2-frame stories.
- **Lint everything added**, including FAQ and preface (`lint_text.py --all` for text the book wrote). The lint also
  flags meta words (course, lecture, transcript, "teaching example", "editorial").

## Print and Kindle
- **Equations:** pdflatex rejects raw Unicode (ε, λ, ·). The exporter maps them to `\\ensuremath{...}`.
- **Fonts:** any glyph missing from the book fonts (superscript minus ⁻, arrows) used to fall back to a system variable
  font and embed as Type 3, which fails preflight. Every print font stack ends with a static fallback (DejaVu Sans).
- **Small text:** a wide flow diagram or a 5-matrix by-hand row is scaled down and can drop below 7 pt. Keep flows to
  3–4 boxes and split long by-hand rows. Find small text with `pdfplumber` chars where size < 7.3 (rotated column
  labels report a misleading size; the preflight measures them by box width).
- **Stopping an export:** `pkill -f "^python3 .*scripts/export_book.py"`. A bare `pkill -f export_book` also kills the
  shell that runs it.
- **Run long exports detached** (`setsid nohup … &`) and poll; run the PDF and EPUB separately.

## Notebooks
- **Every optional library cell skips cleanly.** Tag framework cells (`tensorflow`, `pytorch`) and wrap them with
  `guard_cells.guard()`; the notebook prints "Skipped: needs …" and continues. Verify by running every cell in an
  environment without the library.
- **Never quote saved outputs from someone else's notebook**; delete provenance cells and cells naming other people.
- **Size simulated A/B tests for the smallest worthwhile effect**, never for the offline forecast (an optimistic
  forecast gives an underpowered test and nonsense agreement statistics).
- **Read numbers from the notebook's own run** in the chapter build (exec the notebook's code), so text, notebook and
  tables cannot disagree.

## Publishing
- **The companion URL must be the real one** before the final export; placeholders end up in print.
- **GitHub Pages must publish from `/docs`.** Publishing from the root shows the README (Jekyll theme) and every
  chapter link 404s.
- **Never commit editions.** `.gitignore` blocks `*.pdf`, `*.epub`, `*.zip`; a public Release is also public, so ask
  before creating one. Large files: GitHub warns at 50 MB and rejects 100 MB.
