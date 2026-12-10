# See it: visual stories

## The component (`rbk.story`)

- Each frame is **one picture** plus **1–3 short sentences**, with an optional **Ask yourself** box.
- Controls: Back / Next step, progress dots, a **Show all steps** toggle, and ←/→ keys when the story has focus.
  When printing, every frame shows.
- **One new idea per frame.** If a caption needs "and also", split it into two frames.
- Pictures come from data (`rbk` primitives, or by-hand grids used as pictures). Never hand-draw an SVG for one
  frame when a primitive with parameters would do.

## The arc (adapted from the workbench prompt)

Use the stages that fit, in this order:

1. **Concrete first.** Show the actual things: Ana, three songs, a phone home screen with shelves.
2. **The tempting wrong answer, crossed out**, saying what it really computes. ("Recommend the most-played
   songs" gives everyone the same list. It measures popularity, not taste.)
3. **Organised listing.** Hold one thing fixed and vary the other (one user against every item), so the
   structure becomes visible. That structure is *why* the next step works.
4. **The picture**: the signature visual for the concept.
5. **The numbers**: a by-hand block, or the key arithmetic.
6. **Where it breaks**: the case where the simple method fails (two users with the same top list, a context
   that should change the ranking, the scale blow-up).
7. **Generalise**: a pattern or scaling table with one row left as "?", then the general rule or equation.

Story examples use universe items, but they **must not pre-empt a "Try it" question** on the same screen.

## Signature visuals for recommendation concepts

| Concept | Signature visual | rbk primitive |
|---|---|---|
| Users, items and features | Embedding table (rows = entities, columns = named dims) | `by_hand.mat` |
| Similarity / scoring | Element-wise products and their sum; then cosine | `by_hand` row: `u ⊙ v → Σ` |
| All scores at once | Matrix product, user × itemsᵀ = score matrix | `by_hand.matmul` |
| Picking top-k | Ranked list with bars and a cut line at k | `topk` |
| Context | The same list re-ranked or filtered, with the moved items highlighted | `topk(..., moved=...)` |
| Aspects of a recommender | A hub with seven spokes, the current spoke lit | `hub` |
| Many models per app | A home-screen mock with one model tag per shelf | `shelves` |
| Scale | Count blocks and a latency budget bar | `big_number`, `latency_bar` |
| Retrieval → ranking | Funnel, with counts per stage | `funnel` |
| System or data flow | Boxes and arrows, left to right | `flow` |
| Wrong move | Crossed-out box with what it really measures | `wrong` |
| Generalisation | Table with a highlighted "?" row | `pattern_table` |

When a chapter needs a new primitive (two-tower, negative sampling, ANN graph), add it as a function in the
chapter's build module, driven by data with role colours. If it will recur, note it in the report so it can be
promoted into `rbk.py`.

## Picture hygiene (from the render check)

- No label cut off at a 380 px-wide frame. The primitives wrap or shrink long labels. Check anyway.
- No two leaves or tiles with the same visible label unless they are the same thing.
- Counts inside boxes must not read as names ("12" on a team box). Add the unit.
- Colours carry role meaning (see `design-system.md`). Never use the user-blue for an item.
