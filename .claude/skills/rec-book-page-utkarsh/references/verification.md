# Verification, audit and render check

## Numbers
- Every number shown on the page is produced by Python in the build script. Never type one into HTML.
- **Check it two ways.** Compute with numpy, then again with a plain loop (or a second method: cosine via
  normalised vectors vs. dot / (‖u‖‖v‖)), and `assert` that they agree. Put these checks in
  `verify_chNN()` inside the build script. It runs before any HTML is written.
- Rankings: assert there are no ties at the k cut, or show the tie-break rule explicitly.
- Scale arithmetic (users × items, FLOPs, latency): use exact integers and print scientific notation from them.
  When you say "about", give the exact value in a tooltip or footnote.
- The source's own figures are not "verified". They are the author's. Label them, don't check them against
  memory.

## Audit (`scripts/audit_page.py page.html content.json`)
It checks:
1. **Source coverage.** Every `content.json` text block appears verbatim (whitespace-normalised) inside an
   `.orig` element, in order.
2. **Images.** Every source image is referenced, every `src` file exists, and every caption is present.
3. **Equation first.** Every `section` has `.eq` as its first child after the `h2`.
4. **Frames.** Each `.frame` has exactly one `.pic` and at most 3 sentences in `.cap p`. The "Ask yourself"
   box ends with "?".
5. **Additions marked.** No element outside `.orig` contains source text, so the toggle works.
6. **Ids and links.** No duplicate ids, and every `#anchor` and relative link resolves.
7. **Sandbox safety.** No `localStorage`, `sessionStorage`, `alert(`, `confirm(` or `prompt(`. Uses of `location.hash` or
   `history.` are inside try/catch.

It prints PASS/FAIL per check, with counts. Fix every FAIL. For anything you judge a false positive, list it
in the report with the reason, and don't silently rewrite the page around it.

## Render check (`scripts/render_check.py page.html --out review/`)
It uses Playwright (Chromium) to:
- load the page at 1280 px and at 390 px, and record console errors (there must be none);
- screenshot the full page at both widths;
- turn on "Show all steps" and screenshot every story at 390 px, as a contact sheet per story;
- report the `.bh-row` blocks that overflow their container at 390 px (they should scroll, not clip).

**Look at every contact sheet yourself.** Fix:
- cut-off or overlapping labels;
- equations wrapping mid-expression;
- a frame whose picture doesn't match its caption;
- two ideas in one frame;
- colour used outside its role.

## Companion workbook
- `recalc_and_verify()` must report `status: success`, `total_errors: 0` and `mismatch_count: 0`.
- Render to PDF with LibreOffice and look at it. Check for `###` (a column too narrow), labels colliding with the
  next block, rotated headers that are cut off, and green top-k picks that don't match the HTML.
- Change one control in your head (k = 2) and confirm that the conditional-format formulas reference the named
  control, not a constant.

## Lessons from chapter 2 (now handled in code)
- Captions whose source link is italic are detected (`extract_docx.py`). If a figure still reports `<NO CAPTION>`,
  check the paragraph after it.
- `rbk.num` prints NumPy integers without decimals. Still convert scores with `.tolist()` or `int()` when passing them around.
- Chapter pages get prev/next links from the manifest, so rebuild the previous chapter after adding a new one.
- The print preflight's `raster_images_under_300dpi` is a warning, not a failure. Report it in the review notes with options
  (original vector figure, or a vector redraw the author approves).

## Lessons from chapters 3–4 (now handled in code)
- **Animated GIFs** are kept animated on the web page. Print and Kindle use the frame with the most ink,
  chosen automatically and saved as `original/imgNN-still.png`. Many GIFs start on a blank frame. Look at the
  chosen still.
- **A matrix may be rendered once.** `Mat.html()` raises if the same matrix object is shown twice, because the
  duplicate cell ids break tracing. Use a small factory (`def Um(g): return mat(g, …)`) and give each
  appearance its own id.
- **Consistent decimals:** if any cell in a matrix has a decimal, every number in it is shown with `dp` places
  (1.00, not 1).
- **2-D maps** (`rbk.scatter`) put labels in a column with leader lines, so clustered points stay readable. Pass
  `highlight=` for the songs the caption talks about, `lines=` for cell boundaries and `query=` for the user.
- **Long exports:** a multi-chapter `export_book.py` run can exceed one command's time limit. Run it with `nohup … &`
  and poll `preflight.json`.

## Lessons from chapters 8–11 (now handled in code)
- The exporter reads LaTeX logs as Latin-1, so a failing equation reports its real error instead of crashing.
- Unicode symbols in equations (ε, λ, θ, σ, μ, π, β, τ, η, ·, ×, ≥, ≤, −, —, –) are mapped to `\ensuremath{…}`
  commands before pdflatex runs. They work in math and inside `\text{}`. KaTeX on the web accepts them as typed.
- Every story needs at least 3 frames; the audit fails 2-frame stories.
- To test every equation in the book without a full export, loop `Tex.render` over each page's `.eq-raw` and
  `.tx` elements (257 equations as of chapter 11).
- Flow diagrams: keep to 3–4 boxes with short labels. A 5-box row of long labels gets scaled down and can drop
  printed text to about 7 pt (chapter 13). To find the smallest text, scan `pdfplumber` chars for `size < 7.3`.
- To stop a running export, use `pkill -f "^python3 rec-book-page-utkarsh/scripts/export_book.py"`. A bare
  `pkill -f export_book` also matches, and kills, the shell command that runs it.
- Quoted abstracts or long passages from papers: replace them with a short summary in the book's words unless
  the author has cleared them (copyright), and log the edit so it can be reverted.
- Unicode symbols in body text (superscript minus ⁻, sub- and superscript digits, arrows) may be missing from the
  book fonts. The print styles end every font stack with "BookSymbols" (static DejaVu Sans), so such glyphs
  never fall back to a system variable font, which would embed as Type 3 (chapter 21's "⁻").
