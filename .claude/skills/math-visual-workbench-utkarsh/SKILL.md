---
name: "math-visual-workbench-utkarsh"
description: Build Utkarsh's research-first, visual, self-grading math workbench sites for his son's coursework (AwesomeMath, Beast Academy, competition math), from a problem set, lecture notes/slides and class transcript. Produces index, notes, lesson and practice HTML pages with picture-by-picture stories, step grading with nudges and hints, a teaching pen, brute-force-verified answers and leakage audits. Use this skill whenever Utkarsh uploads a problem set, lecture note, class transcript or slide captures for his kid, mentions a workbench, practice site, "the prompt guide", a new week or topic (counting, choose function, fractions, number theory, probability...), or asks to explain a problem from such a set visually, even if he doesn't name the skill.
---

# Math visual workbench

The full specification is in `references/full-prompt.md`. Read it before Phase 1 and follow it exactly,
including the Phase 1 → stop → explicit "go" → Phase 2 rule. This file is the short version of what
matters most, in priority order.

## 1. One general method first (most important)
A child can't explain a different trick for each problem; neither can the parent teaching him.
In Phase 1, before anything else is planned:
- **Start from the teacher's opening principle.** The first minutes of the transcript and the first slide
  capture usually state the rule everything rests on (for counting: "Rule of product creates order and
  treats objects as being distinct", with a recall example like A, A, A, B, C). Make it the opening frame of
  the first concept and of the plan story, and use it to explain *why* each step of the method works.
- Find **one general method** that solves every problem in the set the same way. Look for it in the
  teacher's own remarks first (transcript), and adopt the parent's own insights when he offers them.
- Map **every** problem and lecture example to it in a table; brute-force verify every row.
- Name the method's steps in **the teacher's own words** where they exist (for counting: "count with order,
  then remove the order"); show his intermediate counts as real steps, not as crossed-out wrong answers.
- Make the method's 3–5 steps the **plan**. Concepts = ways of applying the method. Every worked answer,
  concept story, hint and nudge uses the method's own pictures and words, and nudges point back to the
  plan step he missed.
- See `references/counting-example.md` for the counting version (the tag-word method) and its mapping table.

## 2. Pictures, not paragraphs
Every explanation is a step-through story, one picture per frame, generated from data by Python
primitives. Worked answers: one frame per plan step, same kinds of picture every time, a clear yes/no on
every step, a tiny case listed by hand. Concept stories: concrete first, tempting wrong answer crossed out,
organized listing, picture, numbers, pattern table with a "?" row, rule.

## 3. Correctness and no leakage
- Every answer and every number in a picture: brute force AND argument, asserted equal at build time.
- Nothing hint-like is visible before the hint: run the leakage audit (answer as numeral, comma form,
  word, or any expression that evaluates to it) over questions, nudges, hints, placeholders and the
  default-visible Concept tab / Rules card. Report hits and false positives.

## 4. Test like a user
Headless-browser passes (all correct; miss ×4 → handover; hint; reveal/navigation; pen), repeated with
`confirm`/`replaceState` throwing and inside a sandboxed srcdoc iframe. Render every frame into contact
sheets and look at them; fix cut-off, overlapping or ambiguous pictures. Audit ids and links.

## 5. Reuse the reference implementation
`assets/reference-site/` is a working generator from the counting week:
- `build.py` renders all four pages; `src/method.py` is the method + story generator; `src/tagstories.py`
  holds per-problem specs, hints and nudges; `src/visuals.py` the SVG primitives; `src/answers_bruteforce.py`
  the independent brute force; `assets/*.js|css` the checker, workbench, story, pick grid and pen;
  `tests/` the leakage audit, browser passes, structure audit and contact-sheet renderer.
Copy it to the working directory, keep the shared JS/CSS and test scripts, and replace the topic modules
(method, problem data, concepts, notes content) for the new topic. Don't rebuild the infrastructure from scratch.

## 6. Talking to Utkarsh
- If he sends more material instead of "go", fold it in and say plainly the HTML isn't built yet.
- If he asks "why X and not Y?" about a problem, answer with a tiny case he can list, then tie it to the
  method, then offer to add it to that problem's worked answer as pictures.
- If he says he doesn't understand an explanation, change the approach (a smaller case, a different
  picture), don't repeat the same one with more words.
