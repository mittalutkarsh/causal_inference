# By hand: the Kimi3 method for recommendation math

## What Kimi3.xlsx does, and why it teaches well

The workbook (Tom Yeh, "Kimi 3 by hand") explains attention variants one section at a time:
Attention → Quadratic → KV cache → Local → Linear → DeltaNet → KDA → ShortConv → Dynamic gating → Chunk-wise.
Its moves:

1. **Every operation is a block of real numbers.** X, W_q, Q, Kᵀ, D = KᵀQ, S = D/√d_k, A = softmax(S), O = VA.
   Each is a small grid you can recompute with a pencil.
2. **The equation is printed directly above its block**, so symbol and numbers are never apart.
3. **Spatial data flow.** Blocks are laid out where the data goes: inputs on the left, weights beside the
   product they feed, and outputs to the right. The reader follows the computation with their eyes.
4. **Role colours.** Weights are peach, highlighted cells are yellow or green. A colour means the same thing
   on every sheet.
5. **Index labels on every row and column** (positions 1…n, x1…xn, q1…qn, k1…kn). Nothing is anonymous.
6. **Progressive sections.** Each section reuses the previous layout and adds *one* mechanism (a mask, a
   cache, a gate, a decay), and only the new part is new on the page. The reader reads the diff.
7. **Live formulas.** The cells are formulas, so the numbers really are the result of the operation.

## Translation rules for this book

- **Small integers.** Use values in roughly −2…3 so dot products can be done in your head. Use decimals only
  where the operation produces them (cosine, softmax, normalisation), shown to 2 decimals.
- **Name the dims.** Recommendation embeddings are opaque in production. In the toy they get readable names
  (pop, rock, 90s, chill), so the reader can *see* why a score is high. Say once, in the page, that learned
  embeddings do not come with names.
- **Equation above every block**, written with the book's symbols (`u`, `v_i`, `s_ui`, `U`, `V`, `S = U Vᵀ`).
- **Label every row and column** with the universe names (Ana, Ben, Chen / song titles / dim names).
- **Link outputs to inputs.** `rbk.by_hand.matmul` tags each output cell with its source row and column.
  Hovering or focusing an output cell lights them, which is the spreadsheet "trace precedents" move.
- **Highlight the point.** Use `hl=` for the cells the caption talks about (yellow). Use `top=` for the
  top-k picks (green).
- **Progressive across sections and chapters.** If chapter 1 shows `S = U Vᵀ`, chapter 3's matrix
  factorisation block should start from the same U, V and add the one new thing (learned values, a bias
  column, a loss row).
- **Keep it to one row of blocks.** Use about 3–5 blocks with operators between them (`⊙`, `·`, `×`, `=`, `→`).
  Wrap to a second row only for a genuinely second step.

## Common block recipes

| Recipe | Blocks |
|---|---|
| Dot-product score | `u` (1×d, user) · `v_i` (d×1, item) → element-wise products row → `s_ui` (1×1, score) |
| Score every item | `u` (1×d) × `Vᵀ` (d×n) = `s_u` (1×n), then the top-k list |
| Score everyone | `U` (m×d) × `Vᵀ` (d×n) = `S` (m×n), with each user's top-k in green |
| Cosine | `u·v` and `‖u‖ ‖v‖` → `cos`, side by side with the raw dot, to show the ranking change |
| Context filter / boost | `s_u` + context mask or bonus row = `s_u|c` → re-ranked list |
| Cost of scale | (#users × #items) and × d multiply-adds as scientific-notation blocks, then a latency bar |

## Companion workbook (default on): `rbk_xlsx.XBook`

This is the literal Kimi3 format: one `chNN` sheet plus a `Read me` sheet, generated from the same Python data as
the HTML.

- **Controls row** (yellow cells, blue text). These are named cells (`k`, `ctx_min`, `n_users`, `d` and so on),
  so formulas read `=n_items*d` and the green top-k rules use `k`. Each control has a comment saying where the
  number comes from (the author's figure, an assumption, or a teaching choice).
- **Cast first.** U and V are typed once in "# The cast". Every later block points back at them with
  `ref_row`, `linked` or `transpose`. Edit Ana's rock weight once and the whole sheet moves.
- **Blocks:** `matrix` (inputs), `linked`, `ref_row` (a row as 1×d, or as d×1 with `as_col=True`), `transpose`,
  `matmul` (each cell an explicit sum of products), `hadamard`, `rowsum`, `mask` (context from an item dim and
  a control), `ranks` (with an optional mask: rank among eligible items), `scalar` (scale arithmetic),
  `op` (× ⊙ = →), `section` (# title, equation, idea), `note`, and `newline`.
- **Formula policy:** no `SEQUENCE`, `RANDARRAY`, `ANCHORARRAY`, `FILTER`, `SORT` or other spill functions.
  LibreOffice can't evaluate them, and openpyxl writes no spill metadata. Kimi3's random inputs become
  hand-picked universe values, which suits a book better anyway.
- **Verification:** pass `expected=` (Python values) to every derived block. `recalc_and_verify()` runs the
  xlsx skill's `recalc.py` and compares every expected cell. The build asserts 0 errors and 0 mismatches.
- **Mirror the HTML.** The workbook has one section per by-hand block on the page, in the same order, with
  the same equation text. Story-only pictures (hub, shelves, funnel) stay in the HTML.
