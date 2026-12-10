# Algorithm Walkthrough Template (XGBoost Style)

This template is for articles that explain an ML algorithm from mathematical foundations
through practical implementation. The XGBoost article is the gold standard.

## Structure

```
1. Introduction (100-200 words)
   - What the algorithm does in one sentence
   - Why it matters (competitions, production, etc.)
   - Prerequisites stated explicitly
   - Promise: "We'll walk through step-by-step with visual examples and a concrete dataset"

2. Tutorial Dataset (ESTABLISH EARLY)
   - Show the actual data table with ALL values visible
   - Name the features, target, and sample IDs
   - State the problem type (binary classification, regression, etc.)
   - Initial observations: "When Column B = 1, Target Y tends to be 1"
   - Closing hook: "Let's see how [algorithm] learns these patterns!"

3. Foundation Concept (e.g., "How Decision Trees Learn")
   - Start from the simplest building block
   - Walk through the first split decision with actual sample IDs
   - Show which samples go left vs. right with their target values
   - Show the tree diagram using ASCII art:
     Root: All 20 samples
                    |
          [Column B < 1?]
          /                \
       YES                  NO
        /                    \
    Left Leaf:          Right Leaf:
    Predict Y = 0       Predict Y = 1
   
   - Add the "realistic scenario" variation:
     "What if the data wasn't perfect? Suppose x₁₉ had Y = 1 instead..."
     This motivates the next concept.

4. Core Mechanism (e.g., "Sequential Ensemble Building")
   - Introduce the sequential correction idea
   - Show predictions from Tree 1 with actual numbers
   - Show residuals with actual numbers
   - Show how Tree 2's job is to predict those residuals
   - Use the accumulation pattern:
     Tree₁ predicts: 0.9
     Tree₂ predicts: 0.08
     Tree₃ predicts: 0.015
     Final = 0.9 + 0.08 + 0.015 + ... ≈ 1.0

5. Mathematical Framework (e.g., "The Loss Function")
   - State the formula with named components
   - Break into Component 1 (bias) and Component 2 (variance)
   - For EACH component:
     a) Formula
     b) What each symbol means
     c) Intuitive interpretation
     d) Concrete calculation with running example data

6. Formula Derivation Sections (e.g., "Taylor Approximation")
   - State the mathematical challenge: "This is hard to optimize because..."
   - State the trick: "XGBoost uses [technique] to simplify..."
   - Show the approximated formula
   - Compute gradients and Hessians for EVERY sample in the dataset
   - Show the full table of computed values
   - Interpret patterns: "Class 0 samples have positive gradients (over-predicted)"

7. The Key Insight Section (e.g., "Regrouping by Leaves")
   - This is where the algorithm's cleverness becomes clear
   - Show the mathematical rearrangement
   - Explain why it matters: "transforms from 'How should each sample contribute?'
     to 'What should each leaf predict?'"

8. Practical Algorithm (e.g., "Finding the Best Split")
   - Step-by-step split search with actual numbers
   - For each candidate split:
     a) Which samples go left, which go right (list them)
     b) Compute G_L, H_L, G_R, H_R (show the sums)
     c) Plug into gain formula
     d) Show full arithmetic
     e) State the gain value
   - Compare multiple splits in a summary table
   - Declare the winner

9. Advanced Topics (e.g., "Missing Values", "Parallelization")
   - Each gets its own section with diagrams
   - For missing values: show both directions tried, with computed gains
   - For parallelization: show the thread distribution diagram
   - For optimizations: explain what it does, why it matters, the trade-off

10. Closing
    - No summary — instead, show the complete algorithm in one flow diagram
    - Real-world performance numbers if available
    - Forward-looking: what this enables
```

## Diagram Frequency

The XGBoost article has 29 diagrams across ~14 parts. Target: **2 diagrams per major section**.

Every diagram should be preceded by a reference marker:
```
[DIAGRAM: Description of what this diagram shows]
```

When producing the actual article, these become SVG/HTML inline diagrams or images.

## Calculation Standards

When computing gain, loss, weights, or any formula:

```
ALWAYS show:
1. The formula with variable names
2. The formula with numbers substituted
3. Each intermediate division/multiplication
4. The final result with interpretation

NEVER:
- Skip arithmetic steps
- Say "after some computation" or "it can be shown that"
- Round intermediate values (round only the final result)
- Show a formula without immediately computing it for the running example
```

## Table Format for Sample-Level Computations

When showing gradients, Hessians, residuals, or predictions for all samples:

```
Sample  True Y  Pred    Gradient    Hessian     Interpretation
x₁      0      0.10    +0.10       0.090       Slightly over-predicted
x₂      0      0.12    +0.12       0.106       Slightly over-predicted
x₃      1      0.85    -0.15       0.128       Under-predicted
...
```

Always include the "Interpretation" column — it grounds the numbers in meaning.

## The "Patterns Observed" Block

After showing a table of computed values, always add a "Patterns Observed" block:

```
Patterns Observed:
- Class 0 samples (Y=0): Positive gradients (we over-predicted, need to decrease)
- Class 1 samples (Y=1): Negative gradients (we under-predicted, need to increase)
- Hessians all positive, representing curvature of loss function
```

## Section Transition Pattern

End each section with either:
- A limitation that motivates the next section
- A question that the next section answers
- A "Key Question" callout:

```
Key Question: How do we build Tree 2 optimally? We need to know:
1. What errors did Tree 1 make?
2. How should we split the data to best correct these errors?
3. What should each leaf predict?
This is where the loss function and XGBoost's mathematical framework come in!
```
