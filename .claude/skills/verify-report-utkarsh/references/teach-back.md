# Teach-back: "Is my understanding of feature X correct?"

Reading an explanation produces the feeling of understanding. Explaining it back, and being corrected, produces the
real thing. So when Utkarsh explains a feature, Claude does not re-explain it. Claude grades his explanation.

## Trigger

Any of: "is my understanding correct", "check my understanding", "let me explain it back", "here's how I think X
works", `/verify-report-utkarsh check ...`, or Utkarsh describing how some code works and asking if that is right.

If he asks Claude to *explain* a feature instead, give the explanation, then end with one line inviting the
teach-back: "Explain it back in your own words and I'll mark what's right and what's off."

## Procedure

1. **Split his explanation into atomic claims.** One claim = one checkable statement ("the fallback triggers when
   purchases = 0", "scores are cached per day"). Keep his wording for each claim.
2. **Check each claim against the code, not against memory.** Open the file, find the line, run a tiny example if
   the claim is about behaviour. Every verdict carries `file:line` evidence or a command output.
3. **Classify:**
   - **Correct**: the code does exactly this.
   - **Misunderstood**: the code does something different. Give what it actually does, in one sentence, plus the
     smallest example that shows the difference (a real row in → out beats a sentence).
   - **Partly right**: true in the common case, wrong at an edge. Name the edge.
   - **Missing**: something important he did not mention that changes how the feature behaves (a config flag, a
     second code path, a cache, an ordering dependency). Only list things that would change his decisions.
4. **Verdict**: "You've got it", or "Close: fix N points", or "Re-explain after reading these two files".
5. **Iterate.** Invite him to re-explain only the misunderstood and missing points. Repeat until the verdict is
   "You've got it". Do not soften a misunderstood point into "partly right" to be agreeable.

## Output

In chat: a short table (claim | verdict | what the code does | evidence) followed by the verdict line. If a report
is being built in the same task, also put it in `teach_back` in the manifest:

```json
"teach_back": {
  "explanation": "his words, verbatim",
  "claims": [
    {"claim": "fallback triggers when purchases = 0", "verdict": "correct", "evidence": "src/cpm_scorer.py:142"},
    {"claim": "recency window is 30 days", "verdict": "misunderstood",
     "actually": "window is 7 days, read from cfg.recency_days", "evidence": "conf/cpm.yaml:18"},
    {"claim": "", "verdict": "missing",
     "actually": "fallback is skipped when the customer has an Athleta-only history", "evidence": "src/cpm_scorer.py:150"}
  ],
  "verdict": "Close: fix 2 points"
}
```

Verdict values: `correct`, `partly`, `misunderstood`, `missing`.
