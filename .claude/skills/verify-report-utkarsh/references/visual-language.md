# Visual language (shared with rec-book-page-utkarsh)

The report uses the "engineer's notebook" look from Utkarsh's book pages so that both read the same way: white
paper with a faint grid, Source Serif 4 for prose, JetBrains Mono for every number, path, column name and
command, and KaTeX for contracts. `assets/report.css` holds it; the builder inlines it.

## Role colours (fixed meaning)

| Role | Ink | Tint | Used for |
|---|---|---|---|
| in | `#2457C5` | `#E4ECFB` | input rows, input columns, upstream tables |
| param | `#B23A6B` | `#FAE3EC` | config values, thresholds, weights, flags |
| out | `#5A3FC0` | `#ECE8FA` | outputs, scores, query results |
| verified | `#14603D` | `#BDEBCF` | verified status, passing tests, "after" frame label |
| partial | `#B5650B` | `#FBEBD6` | partially verified, warnings |
| failed | `#C62828` | `#FDE7E7` | failures, the "before" bug, struck-through wrong output |
| highlight | `#1B2433` text | `#FFE45C` | the cell or region the caption is talking about; open decisions |
| unverified | `#4A5568` | `#EEF2F8` | not proven |

A colour outside its role misleads; a green cell tells him "verified", so never use green for decoration.

## By-hand row tables

Borrowed from the by-hand blocks: tables laid out left to right in data-flow order (inputs → op → outputs), the
rule or equation above each block, cells tinted by role, and the cells the caption names highlighted. Keep tables
small (≤8 rows, ≤8 columns). If a real table is wider, select the columns that the change touches and say which
were dropped.

`diff_rows` puts the old output and the new output side by side for the same keys; any cell that changed is
highlighted automatically, so "what changed" needs no prose.

## Before / after

Same route, same viewport, same data. Before on the left with a red "before" tag, after on the right with a green
"after" tag; stacked on narrow screens. Each image links to the full-size file.

## Do not

- Write paragraphs where a table or picture would do.
- Use cream backgrounds, terracotta accents, all-caps eyebrow labels or rows of identical soft-shadow cards.
- Animate anything.
- Show code diffs as the main evidence. File paths and +/− counts are listed; the diff stays in git.
