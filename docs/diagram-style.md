# Explainer-diagram style

The look of the figures in `library/ai-edge/figures/`, measured so `engine/edge_style.py` and `engine/diagrams.py`
can draw new diagrams in it. Page numbers are PDF pages of the source (`p8` = `p008-01.png`). The figures stay on
this machine. **Match the look; never trace, redraw or closely paraphrase a specific figure, and never use the
source's branding.** `make check` enforces the copying part (see "Originality guard"), and a person checks the
paraphrase part (see "Composition").

The set has two sub-styles that share a palette logic: **Canva-style cards** (p9, p19–p20, p23–p26, p30–p36,
p58–p66, p72) with a flat grey panel and bold sans titles, and **draw.io-style flows** (p8, p69, p75–p77, p83–p92)
with pastel boxes, thin outlines and Arial text. The preset takes the cards' panel and verdict habits and the
flows' pastel boxes, lanes and arrow vocabulary.

## Texture

| Measured | Value | Where |
|---|---|---|
| Fills | flat; no gradients in boxes, panels or arrows. Gradients appear only in 3-D surface plots (p23–p25) and photos | all |
| Background | white in all 84 (p6, p49, p78 and p79 look black only if their soft masks are dropped; no figure has more than 14% near-black pixels) | |
| Grey panel | `#f6f6f6`, rounded, **no outline** (the most common pixel in p9, p19, p23, p30, p58) | p9 p19 p23 p30 p58 |
| Corner radius | panels about 22 px on a 1456-px figure (0.016 of width, fixed); small boxes about 0.15 of box height | p9 p19 p90 |
| Outlines | 1–2 px, the box's own hue darkened (lanes: lavender `#7a7aba`); text and connectors pure black | p8 p69 p90 |
| Shadows | none (only pasted photos carry one, p19) | |
| White space | median 74% white pixels and 3% light grey; saturated colour is a median 5.5% (mean 7.5%) of pixels | all 84 |

## Palette

Measured as exact colour modes per figure over the 48 drawn figures (photos, plots, tables, screenshots and
equation images excluded), then given a role by looking at where each one appears. The values in the original
brief were a first pass; the measured ones are brighter (the brief's looked averaged with anti-aliasing).

| Token | Value | Role | Pages | Brief |
|---|---|---|---|---|
| `PANEL` | `#f6f6f6` | card and panel behind content | p9 p19 p30 p58 | |
| `TINT.ice` | `#e8fdff` | lanes, large containers | p8 p31 | `#ddedf4` |
| `TINT.peach` | `#ffe6cd` | process boxes | p19 p85 p90 | `#f2ebdf` |
| `TINT.lilac` | `#ffe0ff` | process boxes, grouped steps | p85 p90 | `#efdcf1` |
| `TINT.pink` | `#fecccb` | pipeline stages | p69 p90 | `#f1d4d1` |
| `TINT.mint` | `#dcfecb` | parameter-server style boxes | p69 p85 | `#d7e9d4` |
| `TINT.cream` / `butter` / `aqua` | `#fffecb` `#ffec9f` `#ccffff` | more stage tints | p69 p85 p90 | `#d2d9e7` |
| `FILL.yellow` | `#ffde59` | memory/transformer blocks, key boxes | p31 p35 p72 | `#f9d460` |
| `FILL.gold` / `apricot` | `#fecd71` `#ffcc99` | embeddings, secondary boxes | p8 p30 p31 | `#f6e8cc` |
| `FILL.orange` | `#ff8000` | bars in lanes, thick arrows, the chosen item | p8 p90 | `#e76c1b` |
| `FILL.salmon` | `#ff7777` | nodes (one class), attention cells | p30 p31 | `#df8286` |
| `FILL.sky` | `#38b6ff` | nodes, bars, range arrows | p9 p23 p72 | `#c0d8f4` |
| `FILL.cyan` | `#5ce1e6` | encoder/decoder shapes | p58 p60 | `#59c1df` |
| `FILL.green` | `#7ed958` | nodes (other class), good outcomes | p60 p72 | `#87b758` |
| `FILL.lime` | `#cbff38` | the output/decision box | p19 p20 | `#ddf43b` |
| `FILL.pink` / `purple` / `lavender` | `#ff65c3` `#5d16ec` `#ebb1fb` | embeddings, U-Net bodies | p58 p60 | `#6c3bdf` |
| `LINE.flow` | `#1b24ff` | solid blue flow arrows | p19 p20 p30 p58 | |
| `LINE.data` | `#cc0000` | dotted red data arrows | p8 | |
| `LINE.highlight` | `#ff3c00` | dashed highlight box, verdict text | p9 p69 | |
| `LINE.header` | `#0000e6` | blue column/section headers | p8 | `#3877a4` |
| `LINE.formula` | `#295cb0` | frame of formula boxes | p14–p16 | |
| `LINE.green` | `#33a953` | dashed green update arrows | p69 | |
| `BRAND` | `#2b5cc8` | our series name, italic, top right (anti-aliased brand text measured `#1f4fb8`–`#2a5bd7`) | p9 p30 p90 | |

## Typography

- One sans-serif in two weights. Draw.io figures use Arial (p8, p69, p88–p92); Canva figures use a geometric sans
  for titles (p19, p30). The preset uses Arial, then Helvetica, then the vendored Liberation Sans (metric-compatible
  with Arial, SIL OFL; `engine/fonts/`). CI has no Arial, so CI renders in Liberation Sans.
- Measured text ink heights over figure width: titles 0.030–0.034 (p19, p30, p9), panel headings 0.036 (p30),
  labels 0.023 (p30), box text 0.019 (p90), card sentences 0.027–0.034 (p9). On a 1400-px canvas the preset uses
  title 46 px, heading 38, label 30, small 24, and a hard floor of 22 px (the Diagram class refuses smaller text).
- Bold keywords inside sentences (p9 "**Bias** and **Variance**"): write `**word**` in any `text()` call.
- Blue headers over columns (p8); red annotations (p8, p9); maths in Computer Modern inside formula cards (p9,
  p14–p16).

## Shapes

| Shape | Primitive | Pages |
|---|---|---|
| Rounded grey card, no outline | `card()` | p9 p19 p30 |
| Rounded tinted container, thin darker outline | `container(tint)` | p8 p90 |
| Dashed grouping region, thin black dashes, large radius | `container(dashed=True)` | p8 p75 p90 |
| Circle nodes, solid with darker outline; two-colour split | `node(kind="solid"/"split")` | p4 p8 p25 p30 p69 |
| Tall lanes with a bar inside, blue header | `lane()`, `lanes()`; `horizontal=True` stacks them | p8 p72 |
| Red-orange dashed highlight rectangle with a label | `highlight_box()` | p9 p35 |
| Thick double-headed range arrow | `range_arrow()` | p9 p70 |
| Small filled process box | `box()` | p19 p60 p90 |

## Arrows

- Solid blue flow arrows with a filled head, labels beside the shaft (p19, p20, p58): `flow_arrow(kind="flow")`.
- Dotted red "data" arrows, usually elbowed (p8; red-orange in p69): `kind="data"`.
- Dashed green "update" arrows (p69): `kind="green"`. Thick orange block arrows between stages (p90, p92): `kind="thick"`.
- Thin black arrows for plain connections (p30, p32): `kind="black"`.

## Layouts

- **Side-by-side comparison**: a bold title per side and a thin vertical divider, blue in p9, grey in p4 (also p46,
  p72, p92). `comparison()` returns the two content rects.
- **Process flow inside a dashed region** (p8, p90).
- **Stacked or iterative pipelines**: rows of stages, one row per variant (p35–p36, p60, p83).
- **Formula card with an explanation**: a sentence with a bold keyword above a large formula (p9). `formula_card()`.
- **Bottom verdict card**: a grey-outlined card under everything, with an optional lead line and `=> conclusion`
  in bold red-orange (p9). `verdict()`; the Diagram class always adds it as the last frame.

## Composition: what "not a paraphrase" means here

The guard catches copies, not close redraws. Before shipping a diagram, put its final frame next to the library
figures on the same topic and check that the arrangement differs: a different orientation, different elements,
our own data. Example: the first draft of `dg-parallel-splits` used four vertical orange-bar lanes feeding a
main-thread argmax, the arrangement of p8. It now uses horizontal lanes of sorted users with no bars, which
keeps the vocabulary (tinted lanes, blue headers, dotted red arrows, lime argmax box) and drops the composition.

## Originality guard

`engine/look.py` hashes every frame of every GIF under `out/` (pHash: 32×32 DCT, low 8×8 band; dHash: 9×8
gradients; written in numpy) after cropping white margins, both for the whole frame and for the frame below the
title band. Library figures are hashed the same way and cached in `library/<slug>/figures/look-index.json`
(hash bits and colour statistics only, committed so CI can run the guard without the images).

Calibration on the 84 library figures (3,486 pairs):

| Pair | pHash | dHash |
|---|---|---|
| p48 vs p53 (the same RLHF diagram twice) | 0 | 0 |
| p23-02 vs p23-03 (two LIME figures from one template) | 10 | 15 |
| closest otherwise | 12 | 12 |
| median pair | 32 | 31 |
| a library figure pasted at 60–100% size inside a white 1400×900 frame with a title | 0–4 | 0–6 |

The build fails at **pHash ≤ 10 or dHash ≤ 8**. That catches every pasted copy tested and flags template-level
closeness (p23-02/03), while distinct library figures stay above it. The nearest our demo diagrams come is 12
(`dg-parallel-splits` early draft against a formula table, p16), so sparse white layouts have little margin: if a
legitimate diagram trips the guard, look at the printed pair before changing a threshold.

## Look-match (warning)

Same module: white, grey, saturated, tint and ink shares, edge darkness and a 12-bin hue histogram, scored 0–100
against the library set (half histogram intersection, half closeness of the scalars in standard-deviation
units). The library's own leave-one-out scores give the scale: median 52.9, 10th percentile 28.6. A diagram
below the 10th percentile gets a warning, never a failure.
