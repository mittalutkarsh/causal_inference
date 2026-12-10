---
name: ml-pipeline-diagram-utkarsh
description: "Generate ML pipeline architecture diagrams as SVG  (ECONOMIST STYLE) XML files that Utkarsh can open in diagrams.net to edit, restyle, and export to PNG/SVG for Medium articles. Style: bounded super-regions with light tinted backgrounds, sub-region cards with header badges, proper 3D cylinders (cylinder3 shape) for data tables, rhombus diamonds for decisions, rounded rects with unicode icon prefixes for processes, orthogonal-edge solid arrows for primary flow with dashed arrows for conditional/skip paths, edge labels with matching-tint background, and side-panel callouts (running example, warning) sitting outside the super-regions. Trigger whenever Utkarsh asks for an architecture diagram, pipeline diagram, blueprint, \"draw this,\" or \"diagram the architecture\" for ML systems, data pipelines, recommendation stacks, or training/inference flows. Output is ALWAYS a SVG file saved to out/diagrams/, never hand-coded SVG or Mermaid. Use alongside ds-article-utkarsh when the diagram is for a Medium article."
---

# Skill: ML Pipeline Architecture Diagrams — SVG OR PNG Blueprint Style

## The Output Format

**Always produce a `SVG` XML file**, saved to `out/diagrams/<name>.drawio`. Utkarsh opens it at https://app.diagrams.net (or in the desktop app), edits as needed, then exports to PNG or SVG for Medium articles. Never produce hand-coded SVG, Mermaid, or HTML for this style — they don't match the aesthetic and aren't editable in the same workflow.

The reference image (eraser.io output) lives at `references/reference-image.png`. The canonical reproduction (draw.io XML) lives at `references/catalog-prep-template.drawio`. Match those.

## File Skeleton

```xml
<mxfile host="app.diagrams.net" agent="Claude" version="24.0.0">
  <diagram name="<Diagram Name>" id="<slug>">
    <mxGraphModel dx="2000" dy="1400" grid="1" gridSize="10" guides="1"
                  tooltips="1" connect="1" arrows="1" fold="1"
                  page="1" pageScale="1" pageWidth="1600" pageHeight="1200"
                  math="0" shadow="0">
      <root>
        <mxCell id="0" />
        <mxCell id="1" parent="0" />
        <!-- All cells go here -->
      </root>
    </mxGraphModel>
  </diagram>
</mxfile>
```

The two structural cells (`id="0"` and `id="1"`) are mandatory. Every other cell has `parent="1"`.

## The Shape Library (Exact Styles)

Every shape in the style uses ONE of these style strings. Copy verbatim.

### Super-region (outer stage container)

Light tinted background, bold header in top-left:

```
rounded=1;whiteSpace=wrap;html=1;fillColor=#EAF2FB;strokeColor=#4A90D9;
strokeWidth=1;verticalAlign=top;align=left;spacingLeft=16;spacingTop=10;
fontSize=13;fontStyle=1;fontColor=#1F4E79;arcSize=4;
```

Color variants:
- Blue (Catalog/Stage 1): `fillColor=#EAF2FB;strokeColor=#4A90D9;fontColor=#1F4E79`
- Green (Downstream): `fillColor=#F1F8E4;strokeColor=#5C8C2D;fontColor=#27500A`

Width: 1320px. Height: as needed. Inner cells positioned absolutely within.

### Sub-region card (Catalog Build, Embeddings Aggregation, etc.)

Mid-tinted background, NO header inside the cell — header goes as a separate badge cell on top:

```
rounded=1;whiteSpace=wrap;html=1;fillColor=#FDF6E8;strokeColor=#BA7517;
strokeWidth=1;verticalAlign=top;align=left;arcSize=6;
```

Color variants (pick distinct ramps for adjacent sub-regions):
- Amber (Catalog Build): `fillColor=#FDF6E8;strokeColor=#BA7517`
- Purple (Embeddings Aggregation): `fillColor=#F5F2FE;strokeColor=#534AB7`
- Teal (alt): `fillColor=#E1F5EE;strokeColor=#0F6E56`
- Pink (alt): `fillColor=#FBEAF0;strokeColor=#993556`

### Sub-region header badge (small pill in top-left of sub-region)

```
rounded=1;whiteSpace=wrap;html=1;fillColor=#F5DBA3;strokeColor=#BA7517;
strokeWidth=1;fontSize=12;fontColor=#7A4A0E;align=center;verticalAlign=middle;arcSize=12;
```

`fillColor` is the sub-region's mid-tone (one stop darker than the card fill). Width: ~160-220px. Height: 28px. Positioned 14px down and 16px right from the sub-region's top-left corner.

### Cylinder (data table — sources AND outputs)

USE `shape=cylinder3` (NOT `cylinder` or `mxgraph.flowchart.database`). cylinder3 renders the proper modern 3D cylinder with visible top ellipse:

```
shape=cylinder3;whiteSpace=wrap;html=1;boundedLbl=1;backgroundOutline=1;
size=12;fillColor=#FFFFFF;strokeColor=#4A90D9;strokeWidth=1.5;
fontSize=11;align=center;verticalAlign=middle;
```

Stroke color matches the parent region's accent. Width: 200-220px. Height: 100px.

### Decision diamond (rhombus)

```
rhombus;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#BA7517;
strokeWidth=1.5;fontSize=11;align=center;verticalAlign=middle;
```

Stroke matches parent sub-region's accent. Width: 140px. Height: 100px.

### Process box (rounded rect with unicode icon prefix in label)

```
rounded=1;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#BA7517;
strokeWidth=1.5;fontSize=11;align=center;verticalAlign=middle;arcSize=12;
```

Width: 220px. Height: 50px (one-line title + one-line subtitle). Stroke matches parent sub-region.

### Stage card (downstream pipeline cards — bullet-list-heavy)

```
rounded=1;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#5C8C2D;
strokeWidth=1.5;fontSize=11;align=center;verticalAlign=top;arcSize=8;spacingTop=10;
```

Width: 200-230px. Height: 220px. Title is bold and centered; bullet list inside a left-aligned `<div>` with smaller font.

### Warning callout (red-bordered card)

```
rounded=1;whiteSpace=wrap;html=1;fillColor=#FCEBEB;strokeColor=#A32D2D;
strokeWidth=1.5;fontSize=11;align=center;verticalAlign=top;arcSize=8;spacingTop=10;
```

Goes at the right end of the downstream pipeline row, OR as a standalone callout.

### Running example (text-only, with colored left bar)

Two cells: a thin rect for the colored bar, and a transparent text cell next to it.

Bar:
```
rounded=0;whiteSpace=wrap;html=1;fillColor=#D85A30;strokeColor=#D85A30;strokeWidth=0;
```
Width: 4px. Height: ~200px.

Text cell next to it:
```
text;html=1;strokeColor=none;fillColor=none;align=left;verticalAlign=top;
fontSize=11;fontColor=#333333;spacing=8;
```

## Label Formatting (HTML)

Every label uses HTML formatting via `html=1` in the style. The pattern for a titled box with a subtitle:

```html
<b>🏷 attach stable_id</b><br>
<font color='#6B6B6B' style='font-size:10px'>div_dept_cat</font>
```

For bullet lists in stage cards:

```html
<b>👥 Data Prep (File 2)</b><br><br>
<div align='left' style='line-height:1.5;font-size:10px;color:#444444'>
• transaction features<br>
• browse features (90d)<br>
• email engagement<br>
</div>
```

**XML-escape special characters in labels**: `&` → `&amp;`, `<` (when literal) → `&lt;`, `>` → `&gt;`, `"` → `&quot;`. HTML tags inside labels (`<b>`, `<br>`, `<div>`) stay as-is — only escape characters that would break the XML parse.

## Icons (Unicode in Labels)

draw.io doesn't have native Tabler icon support. Use unicode symbols inline in labels:

| Concept | Unicode |
|---|---|
| Stage / package | 🏠 or ⬛ |
| Sub-region: data org | 🗂 |
| Sub-region: ML/embeddings | ✨ |
| Sub-region: downstream | 🌿 |
| Data table | (handled by cylinder3 shape — no icon needed in label) |
| Calendar / time | 📅 |
| Filter | ⊟ |
| Tag / attach ID | 🏷 |
| Save / write | 💾 |
| Download / pull | ⬇ |
| Join / link | 🔗 |
| Aggregate / sum | Σ |
| Model / brain | 🧠 |
| Target / inference | 🎯 |
| Users | 👥 |
| Warning | ⚠ |

These render in the diagram and survive PNG/SVG export. They're not as crisp as Tabler outline icons but they work in the file format. If Utkarsh wants Tabler icons specifically, he can replace them in diagrams.net by importing an icon library and dragging icons onto the boxes.

## Edges

### Default solid edge (primary flow)

```
edgeStyle=orthogonalEdgeStyle;rounded=0;html=1;
exitX=1;exitY=0.5;exitDx=0;exitDy=0;
entryX=0;entryY=0.5;entryDx=0;entryDy=0;
strokeColor=#444444;strokeWidth=1.5;endArrow=classic;endFill=1;
```

`exitX`/`exitY` are the source-side connection point (0,0 = top-left, 1,1 = bottom-right, 0.5,0.5 = center). `entryX`/`entryY` are the target side. Match these to the geometry so edges enter/leave cleanly.

Add `value="edge label"` and `fontSize=10;fontColor=...;labelBackgroundColor=...;` for labeled edges — the label background must match the parent super-region's fill so it lifts cleanly over any line it crosses.

### Dashed edge (conditional, skip, optional path)

Same as solid + `dashed=1`. Use a lighter `strokeColor=#888888` and `strokeWidth=1` (slightly thinner than primary flow).

### Routed edge with waypoints (when straight orthogonal won't work)

Add `<Array as="points">` inside `<mxGeometry>`:

```xml
<mxGeometry relative="1" as="geometry">
  <Array as="points">
    <mxPoint x="450" y="150" />
    <mxPoint x="900" y="150" />
  </Array>
</mxGeometry>
```

Each `mxPoint` is an intermediate kink point in the path. Use this for edges that need to bypass other shapes (like the "skip" arrow that bypasses the catalog build process boxes).

## Layout Algorithm

Match the reference image's structure:

```
viewBox / page: 1600 × 1200
Margin: 40px around the outside

┌─────────────────────────────────────────────────────────────┐  Side panel
│ STAGE 1 SUPER-REGION (blue, 1320×720, at x=40, y=40)        │  (right of
│                                                             │  super-regions,
│  Sources   ┌─ Sub-region A (amber) ──┐   Output cylinder    │  starting at
│  column    │                         │                      │  x=1400)
│  (x=80)    │  Decision diamond       │   x=930              │
│            │  + 3 process boxes      │                      │  Running
│  3 cells:  │                         │                      │  example
│  src1      └─────────────────────────┘                      │  callout
│  src2      ┌─ Sub-region B (purple) ─┐   Output cylinder    │
│  src3      │                         │                      │
│  (note)    │  2x2 grid of processes  │   x=930              │  Optional:
│            │  + write Delta below    │                      │  Warning
│            └─────────────────────────┘                      │  callout
│                                                             │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│ DOWNSTREAM SUPER-REGION (green, 1320×320, at x=40, y=800)   │
│                                                             │
│  ┌Data Prep┐  ┌Training┐  ┌Save Emb┐  ┌Inference┐  ┌Warn┐  │
│  │ x=80    │  │ x=320  │  │ x=560  │  │ x=830   │  │1070│  │
│  │ w=200   │  │ w=200  │  │ w=230  │  │ w=200   │  │w=180│ │
│  └─────────┘  └────────┘  └────────┘  └─────────┘  └────┘  │
└─────────────────────────────────────────────────────────────┘
```

Key dimensions:
- Super-region width: 1320px
- Page width: 1600px (leaving 240px on the right for the side panel)
- Sources column: x=80, width=200
- Sub-region A: x=340, width=540, y=100, height=280
- Sub-region B: x=340, width=540, y=410, height=290
- Output cylinders: x=930, width=220, aligned to their sub-region's vertical center
- Downstream cards: y=860 inside the y=800 super-region; row of 5 cards spanning x=80 to x=1250

## Workflow

### Step 1: Inventory

Extract from the prose / code description:

- Super-region 1 name + icon + color (default: blue for "the stage being detailed")
- Sources: list of cylinder data tables + any note shapes (configs, dates)
- Sub-region A: name, icon, color (default: amber), decision (if any), process boxes
- Sub-region B: name, icon, color (default: purple), process boxes (grid or stack)
- Outputs: cylinder per sub-region
- Edges: source→destination + label + dashed/solid
- Downstream: list of stage cards (typically 4: data prep, training, save, inference)
- Warning callout: text + where it lives
- Running example: traced concrete instance with numbers

### Step 2: Map to coordinates

Use the layout algorithm above. Place cells in absolute coordinates inside the page. Don't try to use draw.io's auto-layout (it's not great); manual placement matches the reference better.

### Step 3: Write the XML

Open `references/catalog-prep-template.drawio` and substitute. Keep the structure identical; change the labels, swap shape colors per sub-region, add/remove process boxes as needed.

### Step 4: Save and present

Save to `out/diagrams/<descriptive-name>.drawio`. Tell Utkarsh to open at https://app.diagrams.net (drag-and-drop the file) or in the diagrams.net desktop app.

## Anti-Patterns

- **Don't use `shape=cylinder` (old)** — looks flat and dated. Always `shape=cylinder3`.
- **Don't use `cylinder3` AND a database emoji in the label** — the shape IS the database indicator; don't double up.
- **Don't put header text inside a sub-region's main cell** — use a separate badge cell positioned on top.
- **Don't skip the `arcSize` attribute** — boxes look ugly without rounded corners. Use `arcSize=8` for stage cards, `arcSize=12` for process boxes, `arcSize=4` for super-regions.
- **Don't use rainbow palettes** — pick 3-5 ramps total: blue (sources/outer), amber + purple (sub-regions), green (downstream), red (warning). Optionally coral for the running example bar.
- **Don't forget to XML-escape `&` in labels** — `&` must be `&amp;` even inside HTML labels, or the file won't parse.
- **Don't make the page too narrow** — page width 1600 is the minimum that holds everything plus the side panel. If the pipeline has more sub-regions, widen the page rather than squeezing.

## Reference Files

- `references/reference-image.png` — the eraser.io original. Match its proportions and density.
- `references/catalog-prep-template.drawio` — canonical reproduction in draw.io format. Open in diagrams.net to inspect, copy cells for new diagrams.
- `references/icon-mapping.md` — unicode icon recommendations for common ML pipeline concepts.