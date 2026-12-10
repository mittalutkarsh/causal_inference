---
name: explainer-article-utkarsh
description: Plans and builds explainer sections for Utkarsh's by-hand technical articles in article-factory. It works one running example by hand through every section, adds explainer diagrams in the house look (engine/diagrams.py, docs/diagram-style.md) wherever methods are compared, steps run in parallel or a formula is the punchline, ends each diagram on a verdict card, and adds a "Go deeper" list per section from library/*/links.csv (alive links only, primary sources first). Use it alongside medium-article-utkarsh, ds-article-utkarsh and by-hand-book whenever an article, a Phase 1 plan or a section in this repo needs a diagram, a "this vs that" comparison, a parallel or grouped process, further-reading links, or a choice between a diagram, a step-by-step GIF, an equation GIF and a By-hand block. Also covers how far library figures can be followed (match the look, never reuse figures or sentences). Use it even when the request only says "explain X vs Y", "add a diagram" or "add references".
---
# explainer-article-utkarsh

This skill adds to `medium-article-utkarsh` (tone, structure), `ds-article-utkarsh` (data through every line) and
`by-hand-book` (worked numbers). It decides **which visual** each idea gets, draws explainer diagrams in the house
look, and plans the further reading. The engine's rules (CLAUDE.md, `make check`) still apply on top.

## 1. One running example, by hand, through every section

Pick one small example in Phase 1, with numbers that come out clean, and carry it through every section and
every diagram. A reader who follows one example keeps their bearings; twenty examples lose them. Every number in
prose, diagrams and panels comes from `article/data.py`, with asserts. When a diagram needs data the example
lacks (a fourth feature, a second learning rate), extend the example in `data.py` rather than inventing a side
example.

## 2. Choosing the visual

Ask what the reader must see, then pick the first row that fits:

| The reader must see... | Use | Why |
|---|---|---|
| two methods, settings or outcomes side by side | **explainer diagram**, `comparison()` | the difference is the point; side by side shows it at once |
| steps that run at the same time, or items handled in groups | **explainer diagram**, `lanes()` / `container(dashed=True)` | lanes show "at once" better than a sequence of frames |
| a formula as the conclusion of an argument | **explainer diagram**, `formula_card()` before the verdict | the formula lands as the punchline, with its one-line meaning |
| one object changing step by step (a vector moving, a loss path) | **step-by-step story GIF** (engine `Fig`) | one change per frame, the tempting wrong frame first |
| a derivation, where each line follows from the last | **equation GIF** (`make_eqs`) | the algebra is the content; Medium can't render LaTeX |
| the exact numbers of one computation (a matrix product, a gain) | **By-hand block** | every cell traced; readers check it with a pencil |

Several can apply to one section: a comparison diagram for "which wins", then a By-hand block for the winning
number. Don't draw an explainer diagram where the text needs no picture.

## 3. Explainer diagrams (the house look)

- Build with `engine/diagrams.py`: `Diagram(fid, title, caps, draw, alt, caption, verdict, verdict_lead)`; put it
  in the part's `FIGS` like any `Fig`. `draw(ax, k)` paints build step k on a 1400 × 900 canvas (y down).
- Read `docs/diagram-style.md` once per article: palette roles, shapes, arrows, layouts and page references.
- Every diagram **builds panel by panel and ends on a verdict card** (`=> conclusion` in bold red-orange). The
  Diagram class adds the verdict as the last frame; write the verdict as a claim with a number, not a topic.
- Labels ≥ 22 px (the class refuses smaller), alt text that describes the figure with its numbers, our series
  name as the optional watermark.
- Look at the final frame next to library figures on the same topic. If the arrangement matches one (same
  orientation, same elements in the same places), change the composition. `make check` catches copies, not redraws.

## 4. "Go deeper" lists

One short list per section (or per part, if sections are short), 2–5 links:

1. Find candidates: `python .claude/skills/explainer-article-utkarsh/scripts/go_deeper.py <keywords>`. It reads
   every `library/*/links.csv`, keeps only links `make links` marked alive (2xx/3xx), and ranks primary sources
   first: paper, code, docs, reference, video, article.
2. Keep the ones you'd actually send a reader to. Open any you haven't seen, if web access exists; otherwise say
   in the Phase 1 plan that they are unverified beyond the HTTP check.
3. Write one line each on **why it matters to this section**, in your own words, not the source's blurb.
4. Never list a dead, blocked (403) or unchecked link; run `make links SLUG=<slug>` first if statuses are empty.

Format in the article: `**Go deeper**` then a short list: `[Title](url): why it matters.`

## 5. Rights

- **Match the look freely**: palette, shapes, type and layout habits are a style, and the preset encodes them.
- **Never reuse figures or sentences** from `library/` sources: no tracing, no redrawing a specific figure, no
  close paraphrase, no copied sentence. `make check` fails on library files in `out/`, 12-word runs of a
  `source.md`, and diagrams within a few bits (perceptual hash) of a library figure.
- **Cite links**: papers, code and videos found through the library are cited normally.
- **Credit structural borrowing in the Medium credit line only** (`medium_credit`), for example when a series
  follows the order of topics of a source. Never put source branding in a diagram.

## Worked example 1: "Why XGBoost overfits less" (comparison + formula punchline)

Running example: 8 users, feature *visits*, label *renewed*; first round, so g = p − y = ±0.5, h = 0.25.

- Visual: two scoring rules side by side → explainer diagram with `comparison()`. Each side shows the 8 users,
  a formula card, and the 7 candidate scores; the chosen cut gets `highlight_box()`.
- Numbers (all in `data.py`): plain GBM picks the cut after row 7 (score −0.57, one user alone); XGBoost with λ = 1
  picks the cut after row 3 (score −1.14). With λ = 0 they agree, which is worth one sentence.
- Verdict card: lead "λ is added to every leaf's curvature, so a 1-row leaf can't win on its own",
  conclusion "=> XGBoost keeps the 3 | 5 split; plain GBM isolates a single user".
- By-hand block after it: the gain of the 3 | 5 cut, cell by cell.
- Go deeper (from `go_deeper.py xgboost`, alive only):
  - [XGBoost: A Scalable Tree Boosting System](https://arxiv.org/abs/1603.02754): eq. 6 is the split score this section computes.
  - [XGBoost docs](https://xgboost.readthedocs.io/en/stable): where `lambda` and `min_child_weight` are set in practice.
  - [XGBoost Part 1, StatQuest](https://youtu.be/OtD8wVaFm6E): the same similarity score worked slowly on a small table.
  - Not listed: Friedman's "Stochastic Gradient Boosting" PDF, because its link failed the check (TLS error).

Built example: `examples/diagrams/figs.py`, `dg-split-scores`.

## Worked example 2: "Learning rate 0.05 vs 0.02" (story GIF + comparison + equation)

Running example: the Math-for-ML two-user model.

- The descent path on the loss surface → **step-by-step story GIF** (one step per frame, the bouncing run first,
  crossed out).
- The two loss traces → **explainer diagram**, `comparison()` with a chart per side: η = 0.05 rises on 6 of 12
  steps; η = 0.02 falls on every step, to 1.204. Formula card: η < 2/λmax = 2/65.47 = 0.031.
- Verdict card: "=> 0.02 < 0.031 < 0.05: only the smaller rate is under the limit".
- Where 2/λmax comes from (the eigenvalue argument) → **equation GIF**, because the derivation is the content.
- Go deeper: only alive links that are about optimisation step size. If the library has none, say so in the plan
  and leave the list out rather than padding it with loosely related links.

Built example: `examples/diagrams/figs.py`, `dg-learning-rate`.
