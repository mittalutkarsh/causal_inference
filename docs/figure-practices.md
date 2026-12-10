# Figure, diagram and voice practices

Adapted from ScholarForge (`mittalutkarsh/Paper_Writing_Code`: FIGURE-ENGINEERING.md, THEORETICAL-VISUALIZATION.md,
the manuscript style contract §1A, §8A–§8C and the SF-087 diagram rules), cut down for Medium explainers. What a
check enforces is marked **[check]**; the rest is for the writer and the reviewer.

## Opening: hook, punch, question type

Every article opens with three beats before the business question (`meta.CASE`, rendered by `engine/arch.py`):

1. **Hook, as a scene**: the room where a decision is about to be made, the number on the screen, and the claim
   someone says out loud ("Monday's product review … the pushes aren't working, so let's turn them off").
2. **Stakes, in business terms**: what the room will do with that claim and what it costs if the claim is wrong,
   said to "you". Nobody in the room fits a model; they act on the slide.
3. **Punch, in plain words**: what the article's own rows show instead, with one number and no hedges. The
   uncertainty is real, and it belongs in the sections that can explain it.

Then the **business case**, in the order a decision-maker reads it: who is asking, the decision and its options,
what it is worth, how it is measured, what data exists, and last the question stated precisely (for an effect
question, "if we did X for a user, how much would Y change?").

Every section then opens the same way, with an `opener`: one to three sentences in which someone in that room asks the
question the section answers ("The growth lead asks the obvious follow-up…"). The equation and the mechanics come
after it. **[check: hook]**

Then a card names the question type (prediction, effect, targeting or root cause) and the rung of Pearl's Ladder of
Causation (seeing, doing, imagining), so a reader knows which tools apply before the first section. The end-to-end
diagram starts at the claim and ends at the punch and the decision. **[check: hook]**

## Plots

- **One message per figure.** Each frame adds one idea; the caption says what the figure shows.
- **Colour by role, the same in every figure of an article.** For example, push users amber, no-push grey, the
  estimate blue, the bias red, the true effect green. Use line style as a second cue: solid for the baseline,
  dashed for the alternative or perturbation.
- **Arrows point at computed features.** An arrow ends on a real point, intersection or curve that the code
  computed, never on a spot chosen by eye. A label names the mark on the figure ("crossing", "A", "×2"); the caption
  does not explain colours or marks.
- **No hidden jitter.** When two data points coincide, draw one mark and label it "×2" (or list the names).
- **Toy data are declared and recomputed.** Every printed number comes from `article/data.py` **[check: number
  audit]**; asserts in the figure code tie the drawn geometry to those numbers.
- **Schematic panels say so.** A drawing that is not computed carries the word "illustrative".

## 3-D plots (`engine/plot3d.py`)

- Use 3-D only when the third axis carries a quantity the result needs: a regression with two inputs, a loss over
  two weights, a vector with three coordinates. Never make a bar chart or a 1-D metric 3-D for looks.
- `ax3d` gives an orthographic, house-styled axis (equal lengths look equal anywhere in the box). Keep **one camera
  for every frame** of a figure so the reader compares like with like.
- Pair the 3-D panel with a 2-D readout: the numbers, a slice or the residuals beside it.
- `label3d` puts a callout whose arrow ends exactly on a 3-D point; pass it a computed point. `plane` draws a fitted
  surface with a light wireframe, `stems` the residuals to it, `seg` a step between two computed points.
- Worked examples: causal_inference `fig-p2-03-ovb` (the long-regression plane over push and U; the short slope is
  the walk from A to B), and the template's `fig-p3-03-loss-surface`.

## Diagrams and flowcharts (`engine/arch.py`, `engine/diagrams.py`)

- Every box names a real step, quantity or decision of the method; never draw a branch the method does not take.
  Keep control flow (what happens next) apart from data flow (what moves), and put the moving quantity on the arrow.
- Orthogonal routes with `via` points; labels sit on an opaque plate; parallel routes stay apart.
- **[check: process map]** boxes stay inside the canvas, no two boxes overlap, and no arrow runs behind a box it does
  not join.
- Complexity budget: about 9 boxes and 12 arrows on screen at once. The process stepper may hold more because it
  lights a few at a time; a static diagram larger than that is split into panels.
- Hairline borders, small corner radius, no shadows or gradients, one accent colour for the step that matters.
- Plan before drawing (boxes, arrows, accent), then look at the rendered GIF for overlaps and clipping.

Flowchart libraries: ScholarForge draws flowcharts with Graphviz (`dot`) and TikZ for PDFs. Here the outputs are a
Medium GIF and an inline SVG stepper, so `engine/arch.py` draws both from one spec; no Graphviz dependency is added.

## Voice

Natural, specific prose is a reading-quality goal. It is not a way to hide how a text was made: Medium asks
writers to disclose substantial AI assistance, and that disclosure is the author's call.

- **Rhythm.** Median sentence 11–24 words; alternate a short claim with one or two longer explanatory sentences.
  Split anything over 40 words at its "which", "while" or "so that" clause. **[check: voice]**
- **Paragraph pattern.** Claim → mechanism → concrete example from the cast → consequence. The example usually
  arrives as "For example, Ava …".
- **Subject first, active voice, "we" or "you"** for what the reader does. Verbs match the evidence: "show" for a
  computed identity, "find" for a measured result, "suggest" or "may" for interpretation.
- **Scope at the point of risk.** Say what a number is not in the sentence where a reader might over-read it.
- **No filler openers** ("Importantly,", "Interestingly,", "Notably,", "It is worth noting") and rare intensifiers
  ("very", "really", "simply", "significantly"). **[check: voice]** plus the ai-style word list **[check: prose lint]**.
- **No stacked connectives** ("However, moreover, …") and no rhetorical question where a statement will do.
- **Captions** at most 80 words **[check: voice]**; they state what the figure shows, and derivations stay in the text.
