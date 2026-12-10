# Design system: "engineer's notebook"

One palette and two typefaces, used on every page. The CSS lives in `assets/book.css`, and `rbk` inlines it.

## Type
- **Source Serif 4**: prose, headings, captions.
- **JetBrains Mono**: every number, matrix cell, equation label, code and dim name.
- Both are loaded from Google Fonts (the only external fetch besides KaTeX).
- Equations are typeset with KaTeX from cdnjs. If KaTeX fails, the raw TeX shows in mono, so the page never breaks.

## Role colours (fixed meaning across the book, like Kimi3's peach-for-weights)

| Role | Ink | Tint | Used for |
|---|---|---|---|
| user | `#2457C5` | `#E4ECFB` | user vectors, user rows, user nodes |
| item | `#B5650B` | `#FBEBD6` | item vectors, item rows and columns, catalogue tiles |
| context | `#1D7A50` | `#DDF2E6` | context masks, filters, session signals |
| param | `#B23A6B` | `#FAE3EC` | learned weights and model parameters (W, biases) |
| score | `#5A3FC0` | `#ECE8FA` | scores, logits, probabilities, outputs |
| highlight | `#1B2433` text | `#FFE45C` | the cells the caption is talking about |
| pick | `#14603D` text | `#BDEBCF` | chosen top-k items |
| wrong | `#C62828` | — | struck-through wrong moves |

Ink `#1B2433`, paper `#FFFFFF`, rule `#D5DBE5`. The main column carries a faint notebook grid.

## Do not
- Use cream backgrounds or terracotta accents.
- Use all-caps eyebrow labels above headings.
- Use rows of identical rounded cards with soft grey shadows.
- Use animated transitions between frames.
- Use a colour outside its role. A blue item tile tells the reader it is a user.

## Components (all in rbk)
`page`, `section`, `equation`, `idea`, `orig_block`, `figure`, `story`/`frame`, `by_hand.*`, `topk`, `hub`,
`shelves`, `funnel`, `flow`, `latency_bar`, `big_number`, `wrong`, `pattern_table`, `try_it`, `traps`,
`cheat_sheet`, `glossary` (plus `write_review_notes` for the author-only notes file).

## Workbook
Arial throughout (Consolas for equation lines). Blue text marks a typed input and black marks a formula.
Yellow fill marks a control or a pointed-at cell, and green fill a top-k pick. The role tints are the same
hex values as the HTML. The title bar is ink navy. No gridlines, a uniform column width of 6.5, and rotated
headers for long item names. Print setup is landscape, one page wide.
