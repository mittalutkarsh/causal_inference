# Optimizing supplied code (project chapters)

When a chapter comes with code to make faster, follow the author's speed-check method if a skill for it is installed
(e.g. `tsai-pr-speed-check`); otherwise follow these steps.

1. **Measure first:** time every cell or function of the original (median of 3+ runs) on synthetic data.
2. **Propose before editing** (in the Phase 1 plan): each slow pattern with file:line, the replacement, and whether it is
   exactly equivalent. Wait for "go".
3. **Keep results identical.** Keep loops whose order defines random draws (or reproduce the draws exactly: e.g.
   `Generator.choice(p=…)` uses one uniform per call, so `random(n)` plus a per-row cumulative search matches it bit for
   bit). Keep loops with data-dependent sizes. Leave out changes that alter rounding or tie order, and any change that
   slows the common case.
4. **Prove equivalence:** a harness runs old and new code on 3 seeds and compares every output exactly (or reports the
   maximum difference, e.g. 4e-16 from a different summation order).
5. **Report:** a speed report (before/after table, changes with locations, equivalence results, not-verified list).
   Read the chapter's speed figures from the timing files so the text always matches the report.
6. **Missing libraries:** test the logic with minimal stand-ins (e.g. for FastAPI or pydantic) and mark the rest NOT VERIFIED.
