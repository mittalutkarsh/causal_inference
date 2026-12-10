# article-factory: how to work in this repo

This repo turns source files in `upload_files/` into a worked-example technical article: a Medium
article (GIF figures, GIF equations, GIF worked-example blocks), an interactive companion site, and a
static Medium import page. `article.config.yaml` holds the per-article settings.

## Layout
- `engine/`: generic build code. Don't put article-specific content here.
- `article/`: this article only: `data.py` (every number, with asserts), `content_pN.py`
  (prose with `{placeholders}` from data.V), `figs_pN.py` (GIF frame stories), `figs_common.py`
  (figures shared across parts), `meta.py` (series-level text and test expectations), `widgets.js`
  (interactive panels).
- `examples/math-for-ml/`: a finished article. Copy its patterns.
- `library/<slug>/`: reference books and decks from `make library` (third-party; research only,
  never published): `summary.md`, `outline.md`, `source.md`, `links.md`, `figures/index.md`.
- `.claude/skills/`: style and method rules. Read them before writing.

## What the engine needs from article/
Copy the shapes in `examples/math-for-ml/`; `make build` fails on anything missing.
- `data.py`: `V`, a dict of display strings for `{placeholders}`, plus the raw arrays; asserts run on import.
- `content_pN.py`: `PART` with `n`, `slug` (must start `part-N-`), `title`, `subtitle`, `tags`, `hook`,
  `model_intro`, `closing`, `sections`. Each section: `id`, `n`, `title`, `eq`, `eq_alt`, `idea`,
  `fig`, `body`, `byhand`, `why`, `cannot`, `widget`. Optional on PART: `model_fig`, `closing_fig`.
- The worked example is a `trace` (preferred) or a text `byhand`. A trace is `dict(title, steps)`; each step has `cap`,
  `cols`, `rows` (row 0 of each row is a cast name), and optional `hl` (new columns), `mark` (cells the caption
  is about), `src` ({col: [cols]} for the site's hover trace) and `result`. Build the rows in article code from
  `data.py`, never type them; add their values to `AUDIT_ALLOW`. Medium gets an animated GIF (one frame per step),
  the site a step-through table story (`engine/trace.py`).
- `figs_pN.py`: `FIGS`, a list that includes `roadmap(N-1)` and every figure a section names.
- `meta.py`: `TOPICS` (roadmap), `COMBINED_TITLE`, `COMBINED_SUB`, `COMBINED_OG_FIG`, `INDEX_*`,
  `CAST`, `FOOTER`, `EMOJI`, `PANELS` (browser-test expectations), `AUDIT_ARRAYS`, `AUDIT_ALLOW`, `SPOTLIGHT`
  (cast names tinted in every trace table);
- `meta.CASE` (business question, decision at stake, why the obvious analysis fails) and `meta.ARCH` (the end-to-end
  process: groups, boxes, labelled arrows, 1-2 scenarios of steps, and `where`, the box each section lights).
  `engine/arch.py` puts the case and a Step / Play-all diagram on the home page and part 1, a "You are here" map in
  every section, and a GIF of the scenarios in the Medium pages. `make check` fails if a section has no box.
  optional `SANDBOX`, `PHONE_ANCHOR`, and `STORY` (the one-story Medium import, `medium/story-vN.html`):
  `title`, `subtitle`, `fig`, `intro` (paragraphs), `bridges` ({part n: [paragraphs]} opening each
  part), `closing`, `tags`. Each falls back to the combined title or part 1/last part's text.
- Required per section: `opener`, the one-to-three-sentence scene that starts it (site, Medium part, story).
- Optional per section: `story`, 1-2 paragraphs for the one-story import (default: the first body
  paragraph). Write them so the sections read as one argument; the story links each section to
  `part-N-*.html#<id>` for the full version.
- `widgets.js`: one panel per section `widget` id.
- The engine writes these headings itself: "The tiny model", "Why ML cares", "What it cannot do",
  "Where this leaves us". Plan sections to fit them.

## Workflow: two phases, with a stop between them
Run `/build-article` to start.

**Phase 1: plan (no files in article/ yet).**
1. `make ingest`, then read every file in `work/sources/` and `manifest.json`. If `library/` has a
   source on the topic, read its `summary.md` and `outline.md` and use `links.md` for papers to cite.
   Search all of `library/` (`grep -ril <topic> library/*/summary.md library/*/outline.md`), and say
   which sources were found and which were not.
2. Rights audit: say whether the material is the author's own or third-party. If third-party,
   plan the article in the author's own words; never reuse its sentences, paragraph order or
   figures. Propose a credit line for `medium_credit`.
3. List every error, ambiguity and duplication in the sources, each with a correction checked in
   Python.
4. Research how the topics are best taught (textbooks, education research, good visual
   explainers), with citations, and say where each principle shows up. If web search is
   unavailable, say so and mark every citation unverified.
5. Open with the hook and the punch (`CASE.hook`, `stakes`, `punch`), told as a scene, not a statistic.
   The hook puts the reader in the room where a decision is about to be made (a review, a dashboard, a
   message), names the number on screen and the claim someone says out loud. The stakes say, in business
   terms and to "you", what happens if the room acts on that claim. The punch says plainly what the
   article's own numbers show instead, with one number (a `{placeholder}` from data.V) and no hedges;
   the hedges belong in the sections. Then the business case (`who`, `decision`, `worth`, `metric`,
   `data`, `question`), with the question last and stated precisely. Name the question type (`kind`: predict, effect, target or cause, with `kind_note` the
   article's own question and `also` for types it touches) and the rung on Pearl's ladder (`rung`: seeing,
   doing or imagining). Then the business use case: the question a team asks, the decision it drives, and
   why the obvious analysis fails. Never use internal company material (meeting notes, slides, colleagues'
   examples) in the hook; write it from the article's own example. Draw the end-to-end process from question to decision (`ARCH`), with a naive and a careful
   scenario, and map every section to one box.
6. Choose ONE running example that every section computes on (in the reference, a 2-feature
   model σ(Ax + b)). Give its rows invented names and pick 2-3 to follow (`SPOTLIGHT`), so a reader can
   track one row from the first section to the last. Tabulate which example values each section uses and
   the number it produces, and sketch each section's worked-example trace (2-4 steps of real rows).
7. Recommend the split (one article or N parts, 8–14 minutes each on Medium). Respect `parts`,
   `title_hint` and `audience` in `article.config.yaml` unless you argue for a change.
8. Plan every section: governing equation, one-sentence idea, worked-example numbers, GIF frames
   (one change per frame, the tempting wrong frame first where one exists), interactive panel
   controls, and a "what it cannot do" bridge to the next section. Mark which sections get an
   explainer diagram (comparison, parallel/grouped steps, formula punchline; see
   `explainer-article-utkarsh`) and plan each section's "Go deeper" list from
   `explainer-article-utkarsh/scripts/go_deeper.py` (alive links only, primary sources first).
9. Write 3 sample sections in full: one easy, one where intuition fails, one heavy.
10. Verify every number in Python, then STOP and wait for "go".

**Phase 2: build (only after "go").**
1. Write `article/` following `examples/math-for-ml/`.
2. `make build check`. Fix until everything passes.
3. Look at every image in `out/review/` yourself and fix clipped labels, overlaps, labels that
   disagree with captions, and frames that add two ideas at once.
4. Report: word counts, image counts and sizes, check results, anything not verified.

## Rules that never bend
- Every number in prose, figures and panels comes from `article/data.py`. Asserts check it two
  ways where possible (brute force, finite differences, exact fractions). The number audit must
  pass.
- Every section opens with a short scene (`opener`, one to three sentences): someone in the room asks
  the question this section answers, in plain words and to "you". Then comes its governing equation.
  `make check` fails on a section without one.
- Never write "by hand" or "by-hand" in anything a reader sees (titles, series name, captions, alt
  text, labels). Say "worked example", "on paper" or "row by row". `make check` fails on it.
- `medium_credit` appears only as the last line of the Medium markdown, never in any HTML. A
  check enforces this.
- The Medium import page has no `<pre>`, no scripts and no data: URIs; images use absolute URLs
  under `site_url`. Medium's importer flattens code blocks, so worked-example blocks are GIFs. A check
  enforces all four, plus GIFs under `gif.max_mb`.
- Prose follows `.claude/skills/ai-style-avoided`, `ds-article-utkarsh` and
  `medium-article-utkarsh`. No significance inflation, no "not just X but Y", at most one em
  dash per paragraph, numbers over adjectives. From `medium-article-utkarsh` take tone and
  structure; use its scenario tables only when the topic has real scenarios. `make check` lints
  the import pages for these words and phrases.
- Library material is for research and citation. Never copy its sentences or figures into an
  article; its links may be cited. A check fails on any library file in `out/` or any 12-word run
  of a `library/*/source.md` in the article text.
- Figures, 3-D plots, diagrams and voice follow `docs/figure-practices.md`: colour by role, arrows
  only at computed points, no hidden jitter, 3-D only when the third axis carries a quantity (use
  `engine/plot3d.py`, one camera per figure, paired with a 2-D readout), every box a real step,
  sentences that alternate short and long (median 11–24 words, none over 40). `make check` runs the
  voice lint and the diagram layout rules.
- Explainer diagrams use `engine/diagrams.py` and `docs/diagram-style.md`: match the library's look
  freely, never trace, redraw or closely paraphrase a specific figure, no source branding. `make check`
  fails on any GIF within the perceptual-hash limit of a library figure (`engine/look.py`).
- Never put work or company data, credentials or personal data into an article.
- Don't change GitHub settings yourself. This repo is also the site: pushing to `main` deploys it
  (`.github/workflows/pages.yml`), so commit and push only when asked.

## Commands
`make setup` · `make ingest` · `make build` · `make check` · `make example` ·
`make library SRC=<file> [SLUG=name]` · `make links SLUG=name` · `make diagrams` ·
`python -m engine.look <gifs>` (look score and nearest library figure)

`make example` replaces `article/` with the example. It refuses when `article/` holds a different
article; never pass `FORCE=1` without asking. Before a re-import into Medium, bump `import_version`
in `article.config.yaml` (Medium caches imports by URL).
