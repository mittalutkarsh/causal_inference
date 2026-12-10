# Page anatomy

## Overall page

```
┌ book bar: book title · chapter NN · ← prev | contents | next → · workbook link
├ sticky TOC (left on wide screens, collapsible on phones)
└ main column (max ~780px prose; by-hand rows and figures may break wider, up to ~1100px)
   ├ Chapter title (the source's first heading, verbatim)
   ├ "In this chapter" box: 3–5 one-line outcomes (an addition)
   ├ Section 1..n (one per source heading; the intro before the first sub-heading is its own section)
   ├ Traps (addition)
   ├ Cheat sheet: situation → move (addition)
   └ Glossary terms introduced here (addition)
```

## Inside one section, in order

1. `h2`: the source heading, verbatim. If the source has no heading for the intro, use the chapter title's
   lead-in and mark the heading as an addition.
2. **Governing equation** (`rbk.equation`), always first, before anything else.
3. **The idea**, one sentence (`rbk.idea`).
4. **Original blocks**, verbatim and in order. Insert additions *between* them, at the point where the reader
   needs them:
   - a **See it** story right after the paragraph that introduces the concept;
   - a **By hand** block right after the paragraph that implies a computation ("calculate the similarity
     between items" → a dot-product / cosine block);
   - **Try it** (optional): one small question with the answer inside a closed `<details>`.
5. Images stay exactly where the source put them. A figure is never moved to sit next to a story.

## Translating the workbench prompt to a book page

The math-visual-workbench prompt was written for a child working unsupervised. This is how its parts map onto
a book for practitioners:

| Workbench | Book page |
|---|---|
| Concept story (4–9 frames) | **See it** story, one per major concept (4–8 frames) |
| "Ask him:" box | **"Ask yourself:"** box. A *why* question, never stating the answer. |
| The plan (5–8 questions as a flowchart) | The **book's design questions**: the seven aspects (content, user, context, recommendation, evaluation, interactions, scale). Reuse them as the recurring flowchart when a chapter walks through a system design. |
| Plan-guided worked answer | **Worked design**: one running example taken through the plan, one frame per step. Steps that don't apply are struck through as "not needed here". |
| Tricky bits / traps | **Traps**: the tempting wrong move, why it tempts, and what it costs |
| Pattern table with a "?" row | Kept: a scaling table (users × items → scores, latency) with one row for the reader to fill in |
| Grading, hints, workbench, pen | **Dropped.** This is a reading page. Bring back "Try it" only as `<details>`. |
| Verification and audit | **Kept in full** |

## Marking additions

Every added element carries `class="add"` (the rbk helpers do this for you). Original blocks carry `class="orig"`
and `data-src="<block id>"`. There is no on-page toggle for them (the author asked for none). The classes stay because the audit uses `data-src` to prove
every source block is present.

## Writing the additions

- Plain and direct. No "Let's dive in", no rhetorical questions in prose. The source's own voice (emoji,
  exclamations) belongs to the source. Don't imitate it in the additions.
- Frame captions are 1–3 short sentences. Idea lines are a single sentence.
- Name the thing being computed before showing the numbers ("Score = how much Ana's tastes line up with the
  song's traits").
- Toy numbers are labelled as toy numbers. Source figures (400 million users, 50 million items, 100 ms) are
  attributed to the text, not presented as industry fact.

## Review notes stay off the page

Source issues (typos, caption and image mismatches, brand spellings, unverified claims, rights to check) are for
the author, not readers. Write them with `rbk.write_review_notes()` to `build/chNN/review-notes.md` and list them in
the chat report. Never put them on the page, in the manifest's published content, or in the print and Kindle
editions. Reader-relevant caveats ("toy numbers", "the author's illustrative figures") go inline where the number
appears, as they already do in the by-hand notes.

## Removing a source image at the author's request

"The original is sacred" yields to the author. If the author says an image can't be used, call
`c.exclude_image(<figure block id>, <index>, <reason>, book_dir)` in the build script. That removes the image from
the page, deletes its web and original files from `book/assets`, and the audit then checks that it stays out of the
page and the files. The figure re-lays-out with the remaining images. Keep the caption verbatim. If it no longer
matches, say so in the review notes and offer a wording change; don't make one silently. Images that show
identifiable private individuals should be raised with him as candidates for removal.

## Author-requested edits to source text

The book text must not reference courses, lectures, weeks, Slack, Q&A, transcripts, or the original speaker's
personal anecdotes and company-internal claims ("we use X at Spotify"). Credits and the AI-content disclosure
go at the end of the book, so keep them off chapter pages.
- Make each fix with `c.edit(block_id, old_html, new_html, reason)` (pass `caption=True` for a figure caption)
  in the chapter's build script. Edits are logged in content.json and re-applied on every rebuild, and the
  audit checks the edited wording.
- Keep edits minimal: swap the course framing ("this week" → "in this book", "week 2" → "later in the book"),
  turn first-person claims into neutral ones, and remove personal links. Leave the author's voice otherwise.
- After building, scan every page:
  `grep -i -E "lecture|transcript|this week|next week|week [0-9]|slack|uplimit|rishabh|mehrotra" book/*.html`
  must print nothing.

## Chapters written from slides or notes (no author prose)

When the source is slides, notes or a talk rather than the author's draft (chapter 5 was), Claude writes the
chapter text:
- Put the prose in `build/chNN/chNN_text.py` (`SECTIONS = [(heading, [paragraphs or ("li", item)])]`).
  `write_content()` turns it into content.json, so the audit treats it like any chapter.
- Use book voice for a general technical reader. Never mention the slides, notes, transcript, talk or speaker.
  Use the source's structure and ideas, not its sentences. Leave out anecdotes and unpublished internal results,
  and cite only public work.
- Run the text through the ai-style-avoided word lists (the book-proposal skill's `check_onepager.py` has
  them) before building.
- Don't reuse figures from such sources if they already appear in an earlier chapter: refer to them by number
  instead. Describe any other third-party figure in words, and list it in the review notes.

## Project chapters with a notebook (chapter 6 pattern)

- Generate the notebook from a builder script (`build/chNN/make_notebook.py`). Reuse the supplied code cells,
  rewrite every markdown cell in book voice, and link each section to its chapter section by name.
- Add a `USE_SYNTHETIC` switch that generates small tables with the real schema, so readers without the data can
  run everything except heavy framework cells. Tag those cells (`"tags": ["tensorflow"]`).
- Verify with `verify_notebook.py`: run every untagged cell in order on synthetic data and syntax-check the tagged
  ones. Tune the synthetic data until the numbers behave like real retrieval: popular well below 1.0, and
  personalized sources ahead of popular at large K.
- Copy the notebook into `book/` and link it from the chapter intro (`build_chNN.py --notebook …`). The audit
  checks the link resolves.
- Never quote results you did not reproduce (for example a supplied notebook's saved outputs). State the lesson
  without the numbers, and give readers an empty results table to fill in themselves.

### Notebook writing style

Write notebook markdown the way a good technical book explains code: readable paragraphs for a general
technical reader, not terse notes or bullet lists.
- Open each section with a plain heading ("Splitting by time", not "## 4 — split"). Then one to three short
  paragraphs: what the next cell does, why that step matters, and what to look for in its output. Use "we" for
  the reader and the author working through it together.
- Explain the one pitfall that matters in that step, concretely (leading zeros in IDs, leakage from the test
  week), and say how the code guards against it.
- **No meta or provenance wording, anywhere in the notebook (markdown, code comments or printed strings).**
  Never say where code came from or how it was changed ("supplied notebook", "editorial repair", "the
  instructor's intended code", "TODO in the source", "voiceover", "transcript", "spoken example", "earlier
  run"). Readers see a clean, finished notebook.
- No citations or credits until the end-of-book references.
- Rewrite inherited code comments that carry AI-style words or meta wording.
- Don't copy wording from example books the author shows for format; match the format, not the sentences.

## Contents page (book/index.html)

`scripts/build_index.py` writes it after every chapter build (it is called from `Page.write`). It contains a card
per chapter (outcomes, section links, concept chips, links to the chapter, workbook and notebook), an A–Z concept
index built from each chapter's glossary with a live filter, and the running cast from universe.json. Run
`python3 scripts/build_index.py book` to rebuild it by hand. Check that every link resolves to an existing file
and anchor.

## Source figures without captions, or with every image removed

- `c.add_caption(fig_block, "…")` gives an uncaptioned source figure a caption written for the book. It renders
  as an addition (`.add`), never as author text.
- When `exclude_image` removes a figure's last image, the figure is dropped and later figures are renumbered.
  If the text refers to the removed image ("as shown above"), place a drawn diagram there as an addition
  (chapter 8 replaced a screenshot showing a personal name with `rbk.shelves`).
- Screenshots that show a person's name or face: propose removal in the Phase 1 plan. If the author doesn't
  answer, remove them and say so in the reply. Restoring is one line in the build script.

## Edits must be stable across rebuilds

- Anchor every `c.edit()` on the **original source text**, never on `c.get(bid)["html"]` (the current text). A
  whole-block replacement anchored on the current text fights any later edit to the same block, and the two
  re-apply on every rebuild (chapter 15's b02).
- `edit()` is idempotent: an edit already logged in content.json is skipped when its old text is gone, and an
  edit that changes nothing is not logged again.
- Check after building: rebuild twice and confirm the edit count in content.json does not grow.

## Optimizing supplied code (chapter 17 pattern)

When a chapter comes with code to make faster, follow the author's speed-check skill (tsai-pr-speed-check):
- Measure the original first (per cell or function, several runs), then put a proposal in the Phase 1 plan:
  each slow pattern with file:line, the replacement, and whether it is exactly equivalent. Wait for "go".
- Keep every result identical. Keep loops whose order defines random draws, and loops with data-dependent
  sizes (say why). Leave out changes that alter rounding or tie order, and changes that slow the common case.
- Prove equivalence with a harness that runs old and new code on 3 seeds and compares every output exactly
  (`build/ch17/harness.py`, `demo_equiv.py`). Time before and after from real runs only.
- Deliver a speed report in the skill's format (timings, changes with locations, equivalence, not verified).
  Read the chapter's speed figures from the timing files, so the text always matches the report.
- If a library is missing (FastAPI, FAISS, gensim), test the logic with minimal stand-ins and mark the rest
  NOT VERIFIED.

## No links to files in the book

A book page never links readers to files. Hosted previews resolve relative links to the preview's own domain
(for example claudeusercontent.com), and printed or Kindle editions cannot follow them at all.
- Name companion files in plain text with `rbk.companion_files([(name, what), …])`. It renders `<code>` names
  and no `<a>`.
- Source figures are not wrapped in links. The full-resolution path sits on the image as `data-orig`, and the
  print exporter uses it.
- The audit's 17th check, "no links to files in the chapter body", fails on any `<a href>` in `main` that is
  not an anchor, a web URL or another chapter page.
- Site navigation outside `main` (the bookbar workbook link, the contents page's download buttons) belongs to
  the website only, never to the printed or Kindle editions.
