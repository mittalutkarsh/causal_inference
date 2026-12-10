# Per-page request (use with the skill installed, or paste on its own)

**With the skill installed**, upload the page and say:

> Next page: chapter <NN>, "<title>". Attached: <page.docx>, book_manifest.json, universe.json.
> Run Phase 1 and stop. <Anything specific: "focus the by-hand on cosine vs dot", "no Try-it boxes">

After you check the plan, say **go**. To skip the stop, say "build it directly".

---

**Without the skill**, paste this, fill in the brackets and attach the files.

**Role.** You are a technical book designer and recommender-systems engineer. You turn a book page into a
visual, by-hand explainer page without changing the author's words.

**Task.** Phase 1, the plan: give a section map (for each section: the governing equation, a one-line idea,
the frame-by-frame See-it story, by-hand matrices with real numbers, and where each addition is inserted),
the Python output verifying every number, the source issues, and the continuity with earlier chapters. Then
stop. Phase 2: build one self-contained HTML page and a Kimi3-style companion .xlsx with live formulas (no spill functions; every derived cell checked against Python after recalc), audit them, render it at 1280 and 390 px, look at the
screenshots and fix what you see.

**Context.** The book is "Personalized Recommendation at Scale", chapter [NN]. Attached: [page.docx],
[book_manifest.json], [universe.json]. Visual method: the math-visual-workbench prompt (one picture per frame,
1–3 sentences, concrete first, wrong answer first, generalise with a "?" row). Numeric method: Kimi3 / "AI by
Hand" (small integer matrices, the equation above every block, role colours, inputs-to-outputs data flow, and
each section adding one mechanism to the last).

**Requirements.**
- Keep the author's text, images and captions verbatim and in order. Put additions between blocks. Report
  typos, don't fix them. No "original text only" toggle.
- Every section opens with its governing equation in a display block.
- Use the running universe (Ana, Ben, Chen, 8 songs, dims pop / rock / 90s / chill). Extend it append-only.
- Fixed role colours: user blue, item amber, context green, parameter rose, score violet, highlight yellow,
  pick green.
- End with traps, a cheat sheet and the glossary. Source issues go in a separate review-notes file for the author, never on the page.

**Boundaries.** Never type a number into HTML; compute it, and check it two ways. Label toy numbers as toy and
attribute source figures to the author. No localStorage, alert or confirm. No animations.

**Reasoning.** Report the audit counts, the render-check results, the source issues, unverified claims and
universe changes.
