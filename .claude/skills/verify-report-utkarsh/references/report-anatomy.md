# Report anatomy and the manifest

One task produces one `report.html`, built from one `report.json`. Never hand-write the HTML; the builder keeps
every report looking the same, so Utkarsh learns where to look once.

## Section order (fixed)

1. **Verdict bar** (sticky top): status chip (`ready`, `needs-decision`, `blocked`), one-line verdict, and counts:
   changes verified / partial / unverified / failed, and open decisions.
2. **The ask**: Utkarsh's request, verbatim, so the report is judged against what he asked, not what was built.
3. **Overall contract**: the governing statement for the whole task, in a display block, plus one plain sentence.
4. **Change map**: a left-to-right flow of the touched components (files, tables, services), each box coloured by
   its change status. One glance shows the blast radius.
5. **One section per change**, in this order inside each:
   a. contract (display block), first, always;
   b. one-sentence idea: why this change is needed;
   c. evidence blocks (before/after, by-hand rows, terminal, video, story);
   d. files touched, with +/− counts and one line on what each file's change does;
   e. status chip.
6. **Needs your decision**: question, options with trade-offs, recommended option and why.
7. **Not verified**: every claim, path or environment not proven by evidence above.
8. **Not done**: anything from the ask that was left out, with the reason.
9. **Check your understanding** (only if teach-back ran): the three-column result (see `teach-back.md`).

## Manifest schema (`report.json`)

```json
{
  "title": "Browse-only fallback in CPM scorer",
  "repo": "cpm-two-tower", "branch": "fix/browse-only-fallback", "base": "main",
  "date": "2026-10-22",
  "ask": "verbatim request",
  "verdict": {"status": "needs-decision", "line": "Fallback works on 5/5 sample rows; one threshold needs your call."},
  "contract": {"tex": "\\text{score}(c,k)=\\ldots", "plain": "one sentence"},
  "flow": [
    {"id": "f1", "label": "feature_factory.py", "status": "verified"},
    {"id": "f2", "label": "cpm_scorer.py", "status": "partial"}
  ],
  "changes": [
    {
      "id": "c1",
      "title": "Recency fallback for browse-only customers",
      "contract": {"tex": "...", "plain": "..."},
      "idea": "Why this change is needed, one sentence.",
      "status": "verified",
      "evidence": [ ...evidence blocks, see below... ],
      "files": [{"path": "src/cpm_scorer.py", "delta": "+18 −4", "what": "adds fallback branch"}]
    }
  ],
  "decisions": [
    {"question": "...", "options": [{"label": "A: 7 days", "tradeoff": "..."}, {"label": "B: 14 days", "tradeoff": "..."}],
     "recommend": "A: 7 days", "why": "..."}
  ],
  "unverified": ["Not run on the GCP pipeline; only Databricks."],
  "not_done": [],
  "teach_back": null
}
```

Status values for changes and flow boxes: `verified`, `partial`, `unverified`, `failed`.

## Evidence blocks

Each has a `kind`, a `caption` (1-2 sentences, what to look at), and kind-specific fields.

| kind | fields | use for |
|---|---|---|
| `before_after` | `before`, `after` (image paths), optional `width` label | any visible change |
| `rows` | `title`, `tables`: list of `{label, role, cols, rows, hl}` or `{op: "→"}`; `note` | data, SQL, PySpark, ML |
| `diff_rows` | `title`, `key`, `cols`, `before`, `after` (lists of rows) | same rows, old vs new output; changed cells auto-highlight |
| `terminal` | `cmd`, `output`, `exit` | tests, CLI runs, query results |
| `video` | `src` (webm/mp4), optional `poster` | multi-step flows |
| `story` | `title`, `frames`: list of `{img or html, text, ask}` | logic that is easier as a sequence |
| `metric` | `items`: list of `{name, before, after, unit, better: "up"/"down"}` | champion/challenger, latency, cost |

`role` for `rows` tables: `in` (inputs), `param` (config, thresholds, weights), `out` (outputs), `plain`.
Add `"decimals": 2` on a `rows`, `diff_rows` or single table to print floats with fixed places (1.00, not 1.0).
`hl` is a list of `[row, col]` cells to highlight (the ones the caption talks about).

Paths are relative to the manifest. `--inline` base64-embeds images so the HTML is one file.
