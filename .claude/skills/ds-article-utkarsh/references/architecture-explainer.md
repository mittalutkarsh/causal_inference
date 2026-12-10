# Architecture Explainer Template (Wide & Deep Style)

This template is for articles that explain a model architecture by walking through code
line-by-line with concrete data. The Wide & Deep article is the gold standard.

## Structure

```
1. Core Insight First (50-100 words)
   - State the insight as a comparison table:
     Algorithm A = strength, weakness
     Algorithm B = strength, weakness
     This Algorithm's insight: "quoted one-liner"
   
   - NO background, NO history, NO "in recent years..."

2. Two-Sided Architecture Overview
   - Name each side and what it does:
     Memorization (Wide — Left/Green side):
       "Users who bought Slim Jeans also buy Chino Pants"
       → specific, known pattern → just memorize it → linear model
     
     Generalization (Deep — Right/Orange side):
       "New customer, never seen before, browsing Denim at 9pm"
       → no historical pattern → need to generalize → neural network + embeddings

3. Full Code Block (RUNNABLE)
   - Show the complete, clean, production-ready code
   - Include example instantiation at the bottom
   - Print parameter count to show scale

4. Pipeline Context ("Where We Are")
   - Before diving into code explanation, orient the reader:
     STAGE 2 — RANKING ← WE ARE HERE
     ├── FAISS handed us 1,000 candidates
     ├── We are scoring EACH one
     └── Goal: compute P(click) for this specific pair

5. Component-by-Component Walkthrough
   FOR EACH component (Wide, Embeddings, Concatenation, Deep layers, Output):
   
   a) "What it is:" — one sentence
   b) "What goes in:" — show the actual input data table
   c) Code block with inline comments
   d) "This is literally:" — show the math with actual numbers
   e) Show learned weights with plausible values and interpretations
   f) Compute the output step by step
   g) "What it cannot do:" — limitation that motivates next component

6. The Embedding Explanation (DETAILED)
   Follow the canonical embedding pattern from the main SKILL.md:
   - Problem statement (IDs aren't numbers)
   - Table dimensions
   - Lookup demonstration
   - "No math happens here" clarification
   - Concatenation with dimension accounting
   - Full exploded vector with position indices

7. Scale-Down-Scale-Up Section
   - "Forget 154 inputs. Imagine 3 inputs and 2 neurons."
   - Show full weight matrix at toy scale
   - Compute both neurons by hand
   - "Same exact mechanic, just bigger."
   - Show real-scale weight matrix (abbreviated)
   - Compute one neuron at real scale

8. Layer-by-Layer Walkthrough
   FOR EACH layer:
   - Show the layer definition (nn.Linear, ReLU, BatchNorm, Dropout)
   - Show what each neuron CONCEPTUALLY learns at that layer
   - Show actual numeric output for the running example
   - Show what ReLU does to it (before/after)
   - Show what BatchNorm does to it (before/after)

9. Training vs. Inference Section (CRITICAL)
   Side-by-side comparison showing:
   - What "batch" means in each context
   - What varies vs. what's fixed in each row
   - How BatchNorm statistics differ
   - Why training BatchNorm is better
   - Full data matrix for each with annotations:
     "Notice:
      ├── User features IDENTICAL in every row ← same customer
      └── Item features DIFFERENT every row    ← different items"

10. Synthetic Training Demo
    - Complete runnable training code
    - Synthetic data with a KNOWN rule the model must discover
    - "Every line with data" breakdown of the training loop
    - Show what each line produces for one batch
    - Show expected loss curve across epochs

11. Full Pipeline Trace (THE CLOSING)
    Show the complete end-to-end flow in one monolithic diagram:
    
    TRAINING (offline):
    ├── Sample batch → Stack → Forward → Loss → Backward → Update
    └── Repeat millions of times → Save weights
    
         ↓ deploy
    
    INFERENCE (live):
    ├── FAISS → 1,000 candidates → Stack → Forward → Scores → Top 10 → Serve
```

## The "What Goes In" Data Table Pattern

For every component, show the input data in this format:

```
dense_features for C001 viewing P042:

Feature Name        Value
──────────────────────────────
age               = 32
avg_order_value   = 85
item_avg_ctr      = 0.04
hour_of_day       = 21
item_price        = 79
...

→ 10 numbers packed into a vector: [32, 85, 0.04, 21, 79, ...]
```

## The Weight Interpretation Pattern

When showing learned weights, assign plausible values and explain each:

```
w1  (age)                = +0.02   # older users slightly more likely to click
w2  (avg_order)          = +0.10   # higher spenders click more
w3  (CTR)                = +2.10   # strong signal — popular items get clicked
w5  (price)              = -0.01   # higher price slightly reduces clicks
```

Then show the full weighted sum computation with all intermediate terms.

## The Neuron Interpretation Pattern

For MLP layers, give each neuron a conceptual "meaning":

```
Neuron #12  fires when: affordable + evening + Denim-lover
            → "this user will buy Denim tonight"

Neuron #34  fires when: high_price + budget_user + mobile
            → "price mismatch, unlikely to convert"

Neuron #67  fires when: recent_purchase + same_category
            → "already bought this, don't show again"
```

## The Inference Stack Pattern

Show exactly what the batch looks like at inference time:

```
        ← 154 features →
        [dense(10) | user_embed(64) | item_embed(64) | cat_embed(16)]

Row 1:   [32, 85, 0.04, 21, 79, ... | 0.8,0.2,...(C001) | 0.7,0.3,...(P042) | 0.5,0.1,...]
Row 2:   [32, 85, 0.04, 21, 69, ... | 0.8,0.2,...(C001) | 0.2,0.8,...(P107) | 0.3,0.7,...]
...
Row 1000:[32, 85, 0.04, 21, 45, ... | 0.8,0.2,...(C001) | 0.5,0.5,...(P999) | 0.2,0.8,...]

Notice:
├── User features (age=32, avg_order=85) IDENTICAL in every row ← same customer
├── User embedding IDENTICAL in every row                       ← same customer
└── Item features and item embedding DIFFERENT every row        ← different items

Shape: [1000 × 154]
Push through network → get:
Output: [1000 × 1]

Row 1   P042: 0.82
Row 2   P107: 0.80
...
Row 1000 P999: 0.41

Sort descending → Top 10 → serve to C001
```

## Code Annotation Standards

Use these specific annotation styles:

```python
# Shape annotations:
dense_features  # [B, 10]
embed_list      # list of [B, 64], [B, 64], [B, 16]
deep_input      # [B, 154]

# Inline explanations:
nn.ReLU()             # non-linearity — enables interaction learning
nn.BatchNorm1d(256)   # keeps numbers stable during training
nn.Dropout(0.1)       # randomly switches off 10% of neurons → prevents memorizing noise

# Dimension tracking:
total_embed_dim = sum(d for _, d in sparse_feature_dims.values())  # 64 + 64 + 16 = 144
deep_input_dim = num_dense_features + total_embed_dim               # 10 + 144 = 154
```

## The "Why This Component Exists" Pattern

For each architectural choice, show the failure mode WITHOUT it:

```
WITHOUT ReLU (pure linear):
   Layer1(Layer2(x)) = W1(W2(x)) = (W1×W2)(x)
   → still just a linear model   ❌

WITHOUT BatchNorm:
   Neuron1  =   3.2    (reasonable)
   Neuron5  = 847.3    (exploded)
   Neuron7  =   0.003  (vanishingly small)
   → wildly different scales → unstable training   ❌

WITHOUT Dropout:
   Model memorizes noise in training data
   → high train accuracy, low test accuracy   ❌
```
