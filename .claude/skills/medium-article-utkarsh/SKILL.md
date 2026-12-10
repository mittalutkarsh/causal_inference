---
name: medium-article-utkarsh
description: >
  Write and structure Medium articles for Utkarsh in his preferred style: analytically rigorous,
  institutionally toned, with Mark Meldrum-inspired teaching clarity — layered concepts, inline
  visual diagrams (SVG/HTML), scenario-driven tables, and economic/ML storytelling that bridges
  theory and practitioner insight. Use this skill whenever Utkarsh asks to write, draft, outline,
  or refine a Medium article, blog post, or long-form explainer — especially on macroeconomics,
  fixed income, geopolitical risk, ML systems, or data science. Also trigger when he asks for
  "the article," "a post," "a deep dive," or any piece meant for a general-but-smart audience.
---

# Skill: Medium Article Writing — Utkarsh's Style

## Overview

This skill captures the pedagogical and stylistic fingerprint of how Utkarsh writes on Medium.
It draws from Mark Meldrum's teaching philosophy — layered concept delivery, honest epistemics,
diagram-first intuition, and precise but accessible language — and adapts it for long-form
written articles with enriched detail, scenario modeling, and data narrative.

---

## Core Philosophy

### 1. Teach Before You Assert

Never open with a conclusion. Open with the *question* or *tension* that makes the conclusion
necessary. Every concept should feel *earned* by the reader, not handed to them.

Mark Meldrum's framing: **Ontology → Epistemology → Method → Implication**
- What exists (the phenomenon)
- How we can know about it (the mechanism)
- How we measure or model it (the tool)
- What it means for decisions (the so-what)

Apply this four-layer structure to every major section, even implicitly.

### 2. Probabilistic, Not Deterministic

Always frame claims probabilistically. Never say "X will happen." Say:
- "X is the higher-probability outcome given..."
- "The base case assumes..., but if Y materializes..."
- "This is a directional signal, not a deterministic one."

This is especially important in macro, markets, and ML model output sections.

### 3. Dual-Track Framing (Strategic + Tactical)

Borrow from Meldrum's FA/TA split:
- **Strategic layer**: *What* is happening and *why* (the fundamental thesis)
- **Tactical layer**: *How* it manifests, *when* to watch for signals, *what* to do

For macro articles: policy vs. market pricing.
For ML articles: model design vs. deployment heuristics.

### 4. Lean Into When FA and TA Agree

Flag moments of *convergence* — when the fundamental narrative and the observable data signal
the same direction. These are the highest-conviction moments and deserve emphasis.

---

## Article Structure

### Opening Hook (150–250 words)

Do NOT start with background. Start with:
- A paradox or contradiction ("Bond yields fell even as inflation rose…")
- A data point that violates intuition
- A short scenario: "Imagine you are a central banker in Q3 2025…"
- A "why does this matter *right now*" frame

Then in one tight paragraph: state the thesis and what the article will prove or explore.

### Concept Ladder (The Body)

Build concepts in a strict ladder — each section adds one new layer. Never introduce
two new concepts in the same section.

**Section pattern:**
1. Intuition paragraph — what is this, in plain English?
2. Mechanism paragraph — why does it work this way? (supply/demand, incentives, math)
3. Diagram or table — visualize the mechanism (see Diagram Guidelines below)
4. Implication paragraph — so what? What does this mean for investors, policymakers, models?
5. Transition sentence — bridge to the next concept

### Scenario / Scenario Matrix

Every article should include at least one scenario table or matrix. Format:

| Scenario | Trigger Condition | Expected Outcome | Probability Weight |
|----------|------------------|------------------|--------------------|
| Base Case | ... | ... | ~55% |
| Bear Case | ... | ... | ~30% |
| Tail Risk | ... | ... | ~15% |

Use directional probability language, not false precision. Weights should sum to 100%.

### The Pivot Section

Every article needs a "pivot" — the moment where the analysis turns from
*description* to *implication*. Often titled: "What This Means For…" or "The Trade-Off Ahead."

Structure the pivot as:
- Restate what we've established (1 sentence)
- Identify the key decision variable going forward
- Lay out 2–3 paths and what each requires to be true

### Closing (100–200 words)

Do NOT summarize. The reader read the article — don't repeat it.
Instead, close with:
- The *one* most important insight to carry forward
- A forward-looking question that remains open
- Optional: a call to engage ("What's your base case? Let me know in the comments.")

---

## Diagram Guidelines

### Philosophy
Diagrams should *replace* a paragraph, not decorate one. If a diagram doesn't eliminate
the need for at least 3 sentences of explanation, don't use it.

### Types to Use

**1. Concept Flow Diagram (SVG)**
Use for causal chains, feedback loops, mechanism maps.

Structure template:
```
[Trigger] → [Mechanism A] → [Mechanism B] → [Outcome]
                ↑                               |
           [Feedback]  ←───────────────────────┘
```

Color coding (consistent across all articles):
- **Orange/Amber** (#F59E0B): Primary trend or thesis signal
- **Blue** (#3B82F6): Structural/background factor
- **Red** (#EF4444): Risk or adverse path
- **Green** (#10B981): Stabilizing or bullish signal
- **Purple** (#8B5CF6): Policy or intervention node
- **Gray** (#6B7280): Neutral/definitional elements

**2. Support / Resistance Zone Table**
For any article about price levels, thresholds, or model cutoffs:

| Level | Type | Why It Matters |
|-------|------|----------------|
| X | Resistance | Prior high, options strike cluster |
| Y | Support | 200-day MA, demand zone |

**3. Dual-Axis Comparison (Inline HTML table)**
For comparing two regimes, frameworks, or models side by side:

| Dimension | Framework A | Framework B |
|-----------|-------------|-------------|
| Time Horizon | Short | Long |
| Key Assumption | ... | ... |
| Failure Mode | ... | ... |

**4. Timeline / Phase Diagram**
For multi-phase processes (bear markets, credit cycles, model rollouts):

Phase 1 → Phase 2 → Phase 3
(Describe each phase's conditions, signals, and typical duration)

**5. The "What Are There?" Taxonomy**
From Meldrum's trend section pattern. Use when categorizing types of something:

```
Primary: [definition] — [time horizon] — [who cares]
Secondary: [definition] — [time horizon] — [who cares]
Minor: [definition] — [time horizon] — [who cares]
```

### Diagram Annotations

Every diagram should have:
- A **title line** above it (bold, plain English)
- A **caption line** below it (italics, 1 sentence explaining what to see)
- Labels on all nodes/axes — never assume the reader knows what an unlabeled arrow means

---

## Tone & Voice

### Register
**Institutional analyst meets smart generalist.** Write as if publishing a sell-side
macro note that a thoughtful non-specialist could still follow.

- Confident but not arrogant
- Precise but not jargon-heavy
- Layered — rewards re-reading
- Willing to say "we don't know" when honest uncertainty exists

### Sentence Rhythm
Vary length deliberately:
- Short sentences for emphasis. One idea. Full stop.
- Longer sentences for building up the mechanism, where the nuance requires sustained attention and the reader needs to hold multiple variables in mind simultaneously.
- Never more than 3 long sentences in a row.

### Forbidden Phrases
Never use:
- "In conclusion" / "To summarize" / "As we have seen"
- "It is important to note that..."
- "Obviously" / "Clearly" / "Of course"
- Hedging stacks: "It could potentially perhaps suggest..."
- Passive voice for key assertions ("Yields rose" not "Yields were seen to be rising")

### Preferred Constructions
- Dash for elaboration — like this.
- Parenthetical for nuance (especially when defining terms mid-sentence).
- Numbered claims when making 3+ points: "Three forces are at work. First,…"
- The colon to introduce a list or a definition: Technical Analysis rests on one belief: prices trend.

---

## Detail Calibration

Utkarsh's articles go *slightly deeper* than the source material. Apply this delta consistently:

| Meldrum Note Style | Utkarsh Article Style |
|--------------------|----------------------|
| States the rule | States the rule + explains *why* the rule exists |
| Names the formula | Names formula + walks through a numeric example |
| Shows diagram | Shows diagram + explains what happens if the relationship breaks |
| Lists assumptions | Lists assumptions + notes which are empirically contested |
| Gives 1 scenario | Gives base + bear + tail scenario with probability weight |
| States the concept | States concept + shows real-world recent analog |

---

## Macro / Fixed Income Articles (Special Rules)

When writing about economics, bonds, inflation, or geopolitical risk:

### Always Anchor to a Mechanism
Every claim must trace back to either:
- Supply/demand dynamics (who is buying/selling, why, at what price)
- Incentive structures (what do actors optimize for under these conditions)
- Balance sheet constraints (what can/can't be done given existing positions)

### The Inflation / Rate Framework to Embed
When relevant, always position the current moment on:
1. The Taylor Rule implied rate vs. actual policy rate (tight/loose gap)
2. Real vs. nominal yield dynamic (TIPS spread as inflation expectation proxy)
3. Term premium direction (rising = uncertainty, falling = anchored expectations)
4. Fiscal dominance risk (when debt monetization becomes the path of least resistance)

### Geopolitical Risk Articles
Structure as:
1. The supply/demand shock vector (what gets disrupted, how quickly)
2. The second-order price mechanism (energy → input costs → CPI → rates)
3. The Fed's reaction function (can they look through supply shocks or not?)
4. The tail scenario (what makes this 2022-style sticky vs. 1973-style entrenched)

---

## ML / Data Science Articles (Special Rules)

When writing about ML systems, recommendation models, pipelines, or martech:

### Practitioner-First Framing
Lead with the *problem* the model solves, not the model architecture.
Then: architecture → training signal → evaluation → production considerations.

### Always Include a "Failure Mode" Section
Every ML article should name 2–3 ways the approach breaks down:
- Data distribution shift
- Label leakage
- Feedback loop / exposure bias
- Cold start
- Rank collapse / representation collapse

### The Meldrum Equivalents for ML
- Trend = Signal
- Support/Resistance = Decision Boundary
- Volume = Data density / training sample size
- Breakout = Distribution shift / regime change
- False breakout = Spurious correlation / overfitting

---

## Excel / Model Companion (When Applicable)

For articles paired with an Excel workbook:

The article and the model should be *complementary*, not redundant:
- Article: explains the *why* (mechanisms, intuition, scenarios)
- Model: operationalizes the *what-if* (parameters, outputs, sensitivity)

In the article, reference the model with: "The companion workbook models this dynamic
across [N] scenarios — you can stress-test the [variable] and observe [output]."

Each model tab should correspond to one article section.

---

## SEO / Medium Formatting Notes

- **Title**: Question or tension format preferred. "Why X Is Not What You Think" or
  "The Hidden Mechanism Behind X" outperforms declarative titles.
- **Subtitle**: One sentence stating the thesis explicitly.
- **Reading time target**: 8–14 minutes (≈ 2,000–3,500 words for body text)
- **Headers**: Use `##` for major sections, `###` for sub-sections. No deeper than 3 levels.
- **Pull quotes**: Italicize the 1–2 most quotable sentences per major section.
- **Tags**: Always include 3–5 tags. At minimum: the domain (Economics / Machine Learning),
  the topic (Inflation / Recommendation Systems), and the audience (Investing / Data Science).

---

## Quality Checklist (Run Before Finalizing)

- [ ] Does the opening hook create a tension or paradox without spoiling the answer?
- [ ] Is every diagram earning its space (replacing ≥3 sentences of explanation)?
- [ ] Does each section add exactly one new concept layer?
- [ ] Is there at least one scenario matrix with probability weights?
- [ ] Are all causal claims grounded in mechanism (supply/demand, incentives, or constraints)?
- [ ] Does the closing ask a forward question rather than summarize?
- [ ] Are all forbidden phrases absent?
- [ ] Does the detail go *slightly deeper* than a headline summary (Meldrum +1 layer)?
- [ ] Is probability language used everywhere a forecast or directional claim appears?
- [ ] For macro articles: are the 4 rate/inflation anchors addressed?
- [ ] For ML articles: is a failure mode section included?

---

## Example Section (Annotated)

Below is a sample section written in the target style, with annotations in `[brackets]`.

---

**The Term Premium: Why It Matters More Than the Fed Funds Rate**  
[Header: specific, not generic. Names the concept and stakes the claim.]

Most coverage of interest rates focuses on where the Fed is going next. That's the wrong lens.  
[Opening: immediately challenges common framing — creates tension.]

The policy rate controls the *short* end of the curve. But the price of a 10-year Treasury —
the rate that actually governs mortgages, corporate borrowing, and sovereign debt rollover —
is determined by something the Fed does not directly control: the **term premium**.  
[Mechanism paragraph: defines the concept with precision, embeds the "so what" inline.]

Term premium is the additional compensation investors demand for holding a long-duration bond
over rolling short-term paper. When it rises, long rates rise even if the Fed is on hold. When
it compresses — as it did through most of 2010–2021 — long rates stay low despite everything.  
[Elaboration: explains the mechanism dynamically, not just statically.]

*The implication: watching the Fed alone is like watching a conductor while the orchestra
has switched to a different score.*  
[Pull quote: italicized, quotable, carries the insight without needing the paragraph.]

[INSERT DIAGRAM: Term Premium vs. Fed Funds Rate, 2000–2024, dual-axis]

Three forces drive term premium higher. First, inflation uncertainty — when the distribution
of future CPI widens, duration risk rises and investors demand more yield. Second, fiscal supply
— as Treasury issuance accelerates, the market must absorb more duration, pushing the
compensation required upward. Third, foreign demand — when central banks in Asia and the
Middle East reduce their Treasury holdings, the domestic bid must absorb the slack at higher
yields.  
[Numbered three-part structure: clear, scannable, complete.]

---
