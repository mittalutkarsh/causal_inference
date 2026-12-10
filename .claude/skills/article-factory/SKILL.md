---
name: article-factory
description: Orchestrates turning source files in upload_files/ into a by-hand technical Medium article, an interactive companion site and a Medium import page, using this repo's engine. Use whenever the user runs /build-article, says "go" after a Phase 1 plan, asks to build, check or fix an article in this repo, or asks why a Medium import looks wrong.
---
# article-factory

The workflow lives in CLAUDE.md. This skill holds the lessons learned from the first article
(examples/math-for-ml), which the workflow alone doesn't capture.

## Lessons that cost time before
1. **One running example, not one per section.** Readers (and the author) could not follow
   twenty separate examples. Choose numbers that come out clean (3-4-5 triangles, z = 0 so
   p = 0.5, a loss of ln 2 = 0.693 that recurs).
2. **Check claims you write, not only the source's.** In the reference build, three of the
   author-side drafts were wrong until computed: a "step along either axis" claim, a value read
   one step late, and a loss label (−log p) that was wrong for the y = 0 user.
3. **The tempting wrong frame first.** Every figure where a misconception exists shows it
   crossed out before the correct picture.
4. **Learning-rate style surprises are gold.** When a computation disagrees with intuition
   (lr 0.05 bounced; 2/λmax = 0.031 explained it), make it a section.
5. **Medium constraints.** No LaTeX, no HTML tables, code blocks are flattened by URL import.
   Use GIFs for equations, tables and By-hand blocks; ≥ 1192 px wide (use 1400); alt text on
   every image; captions can't be italic.
6. **Alt text must not contain [ or ].** Matrix brackets broke markdown image syntax and
   silently dropped two figures. The engine now swaps them for ( and ) and `make check` fails if
   any remain; write alt text normally.
7. **New URL for every re-import.** Medium may cache imports by URL. Bump `import_version` in
   `article.config.yaml` (pages become `*-v4.html`, `*-v5.html`, …) rather than adding a query string.
8. **Visual review is not optional.** Contact sheets caught clipped axis labels, overlapping
   leg labels, invisible transformed grids and labels overflowing columns.

## Figure rules
- 1400 × 900 px frames, a title band with a one-line caption per frame, progress dots.
- Labels ≥ 22 px at full size; one palette and two typefaces shared with the site.
- 3–8 frames, one change per frame; the last frame holds 3 s and works as a still.
- Two presets. **house** (`engine.style`, `Fig`): step-by-step stories on one object, equations,
  By-hand blocks. **edge** (`engine.diagrams`, `Diagram`): explainer diagrams for comparisons,
  parallel or grouped steps and formula punchlines; builds panel by panel and ends on a verdict
  card. `explainer-article-utkarsh` says which to pick; `docs/diagram-style.md` holds the tokens.
- After drawing an edge diagram, compare its final frame with library figures on the same topic.
  If the arrangement matches one, recompose it: the hash guard catches copies, not redraws.

## Panel rules (companion site)
- Defaults equal the running example, and the browser test asserts they match data.V.
- Use two-route panels wherever one fact has two computations.
- Keep RNGs seeded and say on the page when a panel's numbers differ from the article's.
