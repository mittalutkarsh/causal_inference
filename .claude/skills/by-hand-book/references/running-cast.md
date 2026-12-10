# The running cast

Every book built with this skill reuses one tiny cast of examples in every chapter: a few named entities with small,
hand-checkable numbers. Readers meet a value in chapter 1 and recognise it in chapter 15. Design the cast before chapter 1.

## Designing a cast for a new subject
- **3 to 5 named entities** the reader can picture (people, products, cities, molecules), each a short row of small
  integers or one-decimal numbers. Small numbers make every by-hand block checkable with a pencil.
- **2 to 4 dimensions** with plain names (`dims` in `universe.json`), so every matrix has readable labels.
- **Contrast built in:** entities that differ clearly, so rankings, distances and errors come out different.
- **Append only.** Later chapters add entities, logs or parameters as new keys; existing values never change. Record
  each addition in `changelog` with its chapter. The audit and the rebuilds rely on old values staying put.
- **Show it on the contents page** through `cast_tables`: a list of {title, columns, rows}. `build_index.py` renders it.

## Worked example from the reference book (recommender systems)
The rest of this file is the cast used for *Personalized Recommendation at Scale* (`templates/reference_universe_music.json`):
three listeners and nine songs on four traits, extended chapter by chapter with plays, sessions, logs and propensities.
Use it as a model of how a cast grows; do not reuse its numbers for a different subject.


Kimi3 reuses the same X, W and Q across sections so the reader only has to read what changed. This book does
the same across **chapters**. The canonical data lives in the book's `book/universe.json`. If the author uploads a newer
`universe.json`, his copy wins.

## Version 1 (chapter 1)

Dims (named for teaching): **pop, rock, 90s, chill**

| User | vec | Character |
|---|---|---|
| Ana | [2, −1, 0, 3] | Chill and pop, avoids hard rock |
| Ben | [−1, 3, 2, 0] | Rock and 90s, not into pop |
| Chen | [1, 0, 1, 3] | Mostly chill, a little of everything |

| Item | vec |
|---|---|
| Neon Nights | [3, 0, 0, 1] |
| Glass Hearts | [2, 0, 3, 0] |
| Thunder Road | [0, 3, 1, 0] |
| Grunge Days | [0, 3, 3, 0] |
| Rainy Window | [1, 0, 0, 3] |
| Slow Tide | [0, 1, 0, 3] |
| Mixtape '96 | [2, 1, 3, 1] |
| Static Riot | [0, 3, 0, 0] |

Context **"90s playlist"**: keep only items with 90s ≥ 2 (Glass Hearts, Grunge Days, Mixtape '96).

### Verified facts the pages can rely on (dot-product scores; recompute anyway)

- Ana, top-3: Rainy Window 11, Neon Nights 9, Slow Tide 8. All three rock-heavy songs score −3.
- Ben, top-3: Grunge Days 15, Thunder Road 11, Static Riot 9.
- Chen, top-3: Rainy Window 10, Slow Tide 9, Mixtape '96 8.
- Under the 90s context: Ana → Mixtape '96 6, Glass Hearts 4. Ben → Grunge Days 15, Mixtape '96 7. Context
  flips Ana's list entirely, which is the point of the context section.
- No ties inside any user's top-5, or at any k = 3 cut. Keep it that way when extending.
- Popularity is not in the vectors. When a chapter needs popularity, add a `plays` field per item. Don't fold it
  into the dims.

### Why these numbers

- Small integers, so every score can be checked mentally.
- Ana and Ben disagree sharply (the personalisation story). Ana and Chen overlap (the similar-users story, for
  collaborative filtering later).
- Mixtape '96 is the "bridge" item that scores well for everyone. It is useful for popularity bias and diversity.
- A negative user weight (Ana's rock = −1) shows "dislike", matching the source's pop-but-not-hard-rock example.

## Version 2 additions (chapter 2)

| Item | plays (0–3) | fresh | indexed |
|---|---|---|---|
| Neon Nights | 3 | 0 | yes |
| Glass Hearts | 1 | 0 | yes |
| Thunder Road | 2 | 0 | yes |
| Grunge Days | 1 | 0 | yes |
| Rainy Window | 2 | 0 | yes |
| Slow Tide | 0 | 0 | yes |
| Mixtape '96 | 3 | 0 | yes |
| Static Riot | 1 | 0 | yes |
| **First Light** (new, i9) [2, 0, 0, 2] | 0 | 1 | **no**: reaches ranking only through a "new releases" source |

History: Ana heard **Rainy Window** recently (as of chapter 2).

Chapter 2 facts: stage-1 candidates for Ana (N = 4) are Rainy Window 11, Neon Nights 9, Slow Tide 8 and Mixtape '96 6.
With ranking features [match, plays, heard, fresh] and toy weights [1, 1, −6, 1], the ranking scores are Neon
Nights 12, First Light 11, Mixtape '96 9, Slow Tide 8 and Rainy Window 7.

## Version 3 additions (chapter 3)
- **feedback:** 13 like (1) / skip (0) cells (Ana 4, Ben 5, Chen 4). Matrix factorization learns from them: Ana's
  never-heard Slow Tide scores 0.74, and Glass Hearts scores 0 for everyone because nobody has heard it.
- **playlists:** Rainy Sunday [Rainy Window, Slow Tide, Neon Nights], Garage 90s [Grunge Days, Thunder Road,
  Mixtape '96], Late Night [Slow Tide, Rainy Window, First Light]
- **contexts:** morning, night (for the tensor toy)

Chapter 4 uses toy tower weights W = [[1, 0, 0.5, 1], [0.5, 1, 1, 0]] (local to the chapter). Its in-batch
positives are (Ana, Rainy Window), (Ben, Grunge Days) and (Chen, Slow Tide).

## Version 4 additions (chapter 5)
- **heldout:** Ana's plays in the week after training are Slow Tide and First Light (for Recall@K).

Chapter 5 facts:
- End to end, the merged shortlist (6 songs) through chapter 2's ranker gives Neon Nights 12, First Light 11,
  Mixtape '96 9, Slow Tide 8, Rainy Window 7 and Thunder Road −1. The rerank produces Neon Nights, Mixtape '96,
  First Light.
- Version mismatch: using chapter 3's old (pre-flip) user vector with the new song vectors moves Mixtape '96 from
  0.52 to 0.88 and Grunge Days from −0.01 to 0.41.
- Glass Hearts scores 0 under matrix factorization and 0.66 with chapter 4's item tower.

## Extending

- **Each chapter selects its items explicitly** (`U["items"][:8]`, or by id). Appending item 9 must never change
  an earlier chapter's matrices.

- Append users, items, dims or fields. **Never edit existing values.** Old chapters must stay correct.
- A new dim needs a value for every existing item and user. Default it to 0 and say so.
- Log every change in `changelog` with the chapter number, and copy it into `book_manifest.json`.
- Production-scale numbers (400M users, 50M items, 100 ms) are the *author's* figures from chapter 1. Cite
  them as such.
- For retail chapters (Gap-like catalogues), add a second universe block `"retail"` with the same shape rather
  than repurposing the songs.
