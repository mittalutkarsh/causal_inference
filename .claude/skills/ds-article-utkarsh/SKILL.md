---
name: ds-article-utkarsh
description: >
  Write data science and ML deep-dive articles in Utkarsh's style: every concept explained with
  concrete data flowing through a running example, code walked line-by-line with actual numbers,
  embeddings as lookup tables with explicit dimensions, and diagrams at every step. Trigger whenever
  Utkarsh asks to write, draft, or explain any ML algorithm, deep learning architecture, recommendation
  system, or pipeline as an article, tutorial, or deep dive — especially for "every line with data"
  treatment, XGBoost-style walkthroughs, or embedding explanations. Also trigger for "explain X the
  way I explain things," "break this down with real numbers," or "make a tutorial on Y." Use alongside
  medium-article-utkarsh when the article targets Medium.
---

# Skill: Data Science Article Writing — Utkarsh's Technical Style

## Overview

This skill captures the pedagogical patterns Utkarsh uses in his ML/DS technical articles.
Two reference articles define the standard:

- **"Understanding XGBoost"** — The diagram-heavy, formula-to-calculation walkthrough style
- **"The Core Insight First" (Wide & Deep)** — The "every line with data" code explanation style

The core belief: **No concept is understood until the reader has seen actual numbers flow through it.**

---

## The Five Signature Techniques

### 1. The Running Example (Anchor Dataset)

Every article establishes ONE concrete scenario in the first few paragraphs and carries it through
the ENTIRE piece. The reader should never encounter an abstraction without immediately seeing it
grounded in this example.

**How to build it:**

Pick a scenario that is specific enough to generate real numbers but general enough to represent
the problem class. Name the entities with short IDs.

**Pattern:**
```
Dataset: 20 samples (x₁ through x₂₀), 4 features, binary target
Running scenario: Customer C001 viewing Product P042 (Slim Jeans, $79) at 9pm on mobile
```

**Rules:**
- Introduce the dataset BEFORE any algorithm discussion
- Show the actual data table (feature names, values, target) — not just a description
- Every subsequent section must reference back to this data
- When a formula appears, immediately compute it using the running example
- When code appears, show what the running example produces at each step

**Anti-pattern to avoid:**
```
❌ "Consider a dataset with n samples and d features..."
✅ "We have 20 samples with 4 features: Column A, B, C, D and Target Y..."
```

### 2. Every Line With Data (Code Explanation)

When showing code, don't just annotate what each line does — show what it PRODUCES with concrete
numbers from the running example.

**The pattern for each code block:**

```
Step 1: Show the full code block (clean, runnable)
Step 2: Break into logical blocks (3-8 lines each)
Step 3: For each block:
   a) State what it is in one plain-English sentence
   b) Show the code with inline comments
   c) Show the concrete data it produces for the running example
   d) Show the shape/dimensions explicitly
   e) If relevant, explain what it CANNOT do (limitations)
```

**Example of the pattern applied:**
```
What it is: Converting string IDs to dense vectors via lookup tables.

self.embeddings = nn.ModuleDict({
    "user_id":     nn.Embedding(500_000, 64),   # table: 500K rows × 64 cols
    "item_id":     nn.Embedding(1_000_000, 64),  # table: 1M rows × 64 cols
    "category_id": nn.Embedding(500, 16),         # table: 500 rows × 16 cols
})

At inference for C001 viewing P042 in Denim:

Step A — convert string IDs to integer indices:
   "C001"  → index 1001
   "P042"  → index 4200
   "Denim" → index 1

Step B — fetch the row from each table:

user_id table row 1001:
   index → [0.8, 0.2, 0.9, 0.1, 0.3, 0.7, 0.4, 0.6, ...] ← 64 numbers

No math happens here — it is purely a row fetch, like a dictionary lookup.
```

**Key principles:**
- Show tensor shapes at every transformation: `[2048 × 10] → nn.Linear(10,1) → [2048 × 1]`
- Use the ← annotation style to label what each number/column represents
- Show ✅ and ❌ for what works vs. what fails
- When showing learned weights, give plausible numeric values and interpret them

### 3. Scale Down, Then Scale Up

When explaining a complex operation (matrix multiplication, attention, convolution), first
demonstrate it at toy scale, then scale to the real dimensions.

**The pattern:**

```
Phase 1: "Forget 154 inputs and 256 neurons for a moment."
         Show nn.Linear(3, 2) with actual weight matrix, compute both output neurons by hand.

Phase 2: "Same exact mechanic, just bigger."
         Show nn.Linear(154, 256) — same layout, real numbers, but note "...256 columns."

Phase 3: Show the output vector, then apply the next operation (ReLU, BatchNorm, etc.)
```

This technique is essential for:
- Linear layers / matrix multiplications
- Attention mechanisms
- Convolution operations
- Loss function computations
- Gradient/backprop calculations

### 4. Diagram-First Explanation (XGBoost Style)

Every major conceptual step gets a diagram BEFORE the prose explanation. The diagram earns its
place by replacing paragraphs of text.

**Diagram types to use:**

**A. Architecture Flow Diagrams**
Show the full pipeline with labeled boxes and arrows. Place a "← WE ARE HERE" marker when
walking through a specific stage.

```
STAGE 2 — RANKING ← WE ARE HERE
├── FAISS handed us 1,000 candidates
├── We are scoring EACH of the 1,000 one by one
├── Current candidate: C001 viewing P042 (Slim Jeans, $79) at 9pm on mobile
└── Goal: compute P(click) for this specific pair
```

**B. Data Flow Diagrams**
Show the actual tensor shapes and values at each transformation step:

```
154 numbers                          (raw: age, price, embeddings...)
   ↓ nn.Linear(154→256)             each of 256 neurons = weighted sum of 154
   ↓ ReLU                           zero out negatives
   ↓ BatchNorm                      stabilize scale
256 numbers                          (basic patterns: affordability, evening intent...)
```

**C. Comparison Diagrams**
Side-by-side comparison of two modes, regimes, or approaches:

```
INFERENCE batch (1,000 rows):        TRAINING batch (4,096 rows):
├── All same customer C001           ├── ~892 different customers
├── User features identical          ├── Different ages, orders, preferences
├── Only item features vary          ├── Both user AND item features vary
└── BatchNorm biased to C001         └── BatchNorm represents FULL population ✅
```

**D. Calculation Trace Diagrams**
Step-by-step numeric computations showing intermediate values:

```
Gain = ½[(G_L²)/(H_L + λ) + (G_R²)/(H_R + λ) - (G_parent²)/(H_parent + λ)] - γ
Gain = ½[(0.64²)/(0.793 + 1.0) + (-1.08²)/(1.277 + 1.0) - (-0.44²)/(2.070 + 1.0)] - 0
Gain = ½[(0.4096/1.793) + (1.1664/2.277) - (0.1936/3.070)]
Gain = ½[0.228 + 0.512 - 0.063]
Gain = 0.339
```

**E. The "What It Actually Contains" Exploded View**
When a vector or matrix is assembled from multiple sources, show every position:

```
Position  Feature Name          Value    Source
───────────────────────────────────────────────────────
[0]       age                   32       dense
[1]       avg_order_value       85       dense
...
[10]      user_embed_dim_1      0.8      user embedding
...
[153]     cat_embed_dim_16      0.4      category embedding
───────────────────────────────────────────────────────
                                                 TOTAL: 154 numbers
```

**Diagram production rules:**
- Every major section heading should be followed by a diagram before prose
- Use box-drawing characters (├── └── │) for tree structures
- Use Unicode arrows (→ ↓ ←) for flow
- Use ✅ ❌ for good/bad comparisons
- Always label dimensions and shapes
- For SVG/HTML diagrams in Medium articles, use the color scheme from the medium-article skill

### 5. The Embedding Explanation Pattern

Embeddings are central to modern ML. Utkarsh has a specific way of explaining them that
demystifies the concept completely.

**The canonical pattern:**

```
Step 1: State the problem
   "Deep network needs NUMBER inputs."
   customer_key = "C001"  → not a number, can't feed directly ❌
   Solution: convert each ID to a row of numbers via lookup table ✅

Step 2: Show the table dimensions
   nn.Embedding(500_000, 64)  # table: 500K rows × 64 cols

Step 3: Show the lookup
   "C001" → index 1001 → row 1001 → [0.8, 0.2, 0.9, ...] ← 64 numbers

Step 4: Emphasize what it IS and ISN'T
   "No math happens here — it is purely a row fetch, like a dictionary lookup."

Step 5: Show concatenation
   dense (10) + user_embed (64) + item_embed (64) + cat_embed (16) = 154 numbers

Step 6: Show the full exploded vector with position indices
```

**Extend this pattern for any embedding-like concept:**
- Token embeddings in transformers
- Position embeddings
- Graph node embeddings
- Feature hashing

---

## Article Structure

### Opening: Core Insight First

Don't start with history or background. Start with the INSIGHT — the fundamental idea that makes
the algorithm worth learning.

**Pattern:**
```
[Algorithm Name] = [one-line insight]

[Comparison to alternatives — 2-3 lines showing what each approach lacks]

[Algorithm]'s insight:
"[The key idea in one quotable sentence]"
```

**Example:**
```
Wide & Deep insight:
"Don't choose between memorization and generalization. Run both simultaneously and combine them."

Logistic Regression = pure memorization, no generalization
GBDT               = some interaction learning, breaks on sparse IDs
Neural Network     = great generalization, forgets specific patterns
```

### Body: Concept Ladder With Data

Build concepts in strict sequence. Each section:

1. **Header** that names the concept AND its role (e.g., "Step 3 — Embedding Tables (Top of Deep/Orange Side)")
2. **"What it is"** — one plain-English sentence
3. **Diagram** — architecture, data flow, or calculation trace
4. **Code** (if applicable) — with full "every line with data" treatment
5. **"What it cannot do"** — limitations that motivate the next section
6. **Bridge** — one sentence connecting to the next concept

### The Training vs. Inference Split

For any model explanation, ALWAYS include a section that contrasts training and inference:

```
TRAINING (happens offline):              INFERENCE (happens live):
├── Batch = random sample of history     ├── Batch = all candidates for one user
├── Many different customers per batch   ├── One customer, many items
├── Labels available (ground truth)      ├── No labels (predicting)
├── Weights get updated                  ├── Weights frozen
└── BatchNorm across diverse data        └── BatchNorm across single-user data
```

### Closing: Full Pipeline View

End with a complete end-to-end trace of the running example through the entire pipeline,
showing every intermediate value. This serves as both a summary and a reference.

---

## Code Style

### Runnable Code Blocks

Every article should include at least one complete, runnable code block that the reader
can copy and execute. Follow with the "every line with data" breakdown.

### Synthetic Data Pattern

When demonstrating a model, create synthetic data that encodes a known pattern:

```python
# Ground truth rule (known to us, model must discover it):
labels = ((dense[:, 0] + dense[:, 2] > 0) & (cat_ids < 250)).float()
```

Then show how the model learns this pattern, connecting back to which weights encode what.

### Shape Annotations

Always annotate tensor shapes in comments:

```python
wide_output = self.wide(dense_features)  # [B, 1]
deep_input = torch.cat([dense_features] + embed_list, dim=1)  # [B, D]
```

---

## Conceptual Explanation Patterns

### The "What Each Layer Learns" Pattern

For multi-layer networks, give each layer a conceptual interpretation:

```
Layer 1 (154 → 256): basic interactions
   "this user's avg_order × this item's price → affordability signal"

Layer 2 (256 → 128): combines basic interactions into richer patterns
   "affordability × evening intent × mobile device → evening mobile budget shopper"

Layer 3 (128 → 64): compresses to essential signals
   "this specific user-item pair at this time = high intent"
```

### The "Why This Exists" Pattern

For every component (ReLU, BatchNorm, Dropout, regularization), explain WHY:

```
WITHOUT ReLU (pure linear):
   Layer1(Layer2(x)) = W1(W2(x)) = (W1×W2)(x)
   → still just a linear model, interactions impossible   ❌

WITH ReLU:
   ReLU(W1 × ReLU(W2 × x))
   → non-linear combinations possible
   → "hour=21 AND Denim AND mobile" can be learned       ✅
```

### The Calculation Trace Pattern (XGBoost Style)

For any formula, show the full numeric derivation using the running example:

```
Given: y₃ = 1, ŷ₃ = 0.85

Gradient:  g₃ = ŷ₃ - y₃ = 0.85 - 1.0 = -0.15
           Interpretation: Negative → predicted too low, need to increase

Hessian:   h₃ = ŷ₃ · (1 - ŷ₃) = 0.85 · 0.15 = 0.1275
           Interpretation: Curvature. Higher = more confident about direction.
```

**Rules for calculation traces:**
- Show every intermediate step (don't skip arithmetic)
- Show the formula first with variable names
- Then substitute the actual numbers
- Then show the intermediate arithmetic
- Then show the final result with ← annotation
- Add an "Interpretation" line after each result

---

## Diagram Guidelines for SVG/HTML Production

When creating inline diagrams for web articles, use these specifications:

### Architecture Diagrams
- Use colored boxes for different component types
- Green (#10B981): Memorization / Wide components
- Orange (#F59E0B): Generalization / Deep components  
- Blue (#3B82F6): Data flow / embeddings
- Gray (#6B7280): Neutral / structural
- Red (#EF4444): Loss / error signals
- Purple (#8B5CF6): Combined output

### Data Table Diagrams
- Use monospace alignment with box-drawing characters
- Show feature names, values, and sources in columns
- Use horizontal rules (─────) to separate logical groups
- Include row counts and dimension totals

### Flow Diagrams
- Vertical flow (top to bottom) for sequential processes
- Show tensor shapes at each stage
- Use ↓ for data flow, → for transformations
- Annotate each arrow with the operation name

---

## Quality Checklist

Before finalizing a data science article:

- [ ] Is there a running example established in the first section?
- [ ] Does every formula get computed with actual numbers from the running example?
- [ ] Does every code block get the "every line with data" treatment?
- [ ] Is there at least one "scale down, then scale up" explanation?
- [ ] Are embeddings explained as lookup tables with explicit dimensions?
- [ ] Does every major section have a diagram BEFORE the prose?
- [ ] Is there a Training vs. Inference comparison?
- [ ] Are tensor shapes annotated at every transformation?
- [ ] Does the article end with a full pipeline trace?
- [ ] Are all ✅/❌ and ← annotations used consistently?
- [ ] Is there at least one "What it cannot do" section motivating the next concept?
- [ ] Are all calculations shown step-by-step with intermediate arithmetic visible?

---

## Reference: Article Templates

For detailed templates by article type, see the references directory:

- `references/algorithm-walkthrough.md` — XGBoost-style: formula → diagram → calculation → code
- `references/architecture-explainer.md` — Wide-and-Deep-style: code → line-by-line → data flow

When writing, read the relevant reference template FIRST, then apply these patterns.
