# Which evidence proves which change

Ask of every change: *could Utkarsh verify this from a picture, a table or a recording, without opening the app
or the code?* If yes, produce that. If no, say why in "Not verified" and give him the one command to run.

| Change type | Contract looks like | Minimum evidence | Strong evidence |
|---|---|---|---|
| **UI / design** | "On /cart at ≤390 px, the promo banner sits above the item list and never overlaps it" | `before_after` at 1280 and 390 px, same route, same data | plus a `video` of the interaction (hover, open, submit) |
| **Frontend logic** | "Clicking Apply with an expired code shows the error and keeps the total unchanged" | `story` of screenshots, one per step | `video`, plus the test that asserts it (`terminal`) |
| **API / service** | "GET /recs?cust=X returns ≤k items, none already purchased in last 30 d" | `terminal` with the request and the real response, trimmed | `rows` of 3-5 customers: input history → returned items, violations highlighted (none) |
| **SQL / PySpark / feature pipeline** | the row-level rule: "for each customer, `last_browse_ts` = max event_ts where event='browse'" | `diff_rows`: the same named rows, old vs new output | plus a `metric` of row counts, null rates and distinct keys before vs after, and a duplicate-key check |
| **SCD-2 / slowly changing tables** | "Exactly one row per key has `is_current = 1`; intervals do not overlap" | `rows` of one key's full history before and after | the invariant query as `terminal`, returning 0 violations |
| **ML model / scoring** | the scoring or loss equation, with what changed in it | `rows`: 3-6 customers' inputs → scores → top-k, before vs after | `metric` champion vs challenger on the agreed slice (e.g. browse-only), with the slice size shown |
| **Training / data loading** | the shape and masking rule: "batch [B, L], pad positions masked from loss" | `rows` of one tiny batch: tokens, mask, loss contribution per position | a `terminal` run of a 1-step overfit or a shape assertion |
| **CLI / scripts** | "`run.py --dry-run` prints the plan and writes nothing" | `terminal` transcript | plus `ls`/hash of the output dir before and after |
| **Refactor** | "behaviour unchanged": f_old(x) = f_new(x) for all test inputs x | `terminal`: same test suite passing on base and branch | `diff_rows` on a sample of real inputs showing zero changed cells |
| **Config / infra** | "Job runs on cluster X with Y; nothing else changes" | rendered config diff as a `rows` table (key, old, new) | dry-run or plan output as `terminal` |

## Rules for good evidence

- **Name the rows.** "Customer A (browse-only, 3 sessions, 0 purchases)" beats "row 1". Use synthetic or
  de-identified ids; never show an identifiable person's data, and never real credentials or PII.
- **Pick the rows that could fail.** The edge case the bug was about, a boundary (exactly k items, empty history,
  a null), and one ordinary case. If all rows are the easy case, the table proves nothing.
- **Highlight what the caption mentions.** Use `hl` so the eye lands on the changed cell.
- **Trim, don't paraphrase, terminal output.** Keep the command, the key lines and the exit code. Cut the noise
  with an explicit `…` line, never by rewriting what the tool printed.
- **Aggregates sit beside rows, not instead of them.** "Null rate 4.1% → 0.0%" is good; it becomes convincing next
  to three rows that used to be null and now are not.
- **Champion/challenger metrics show the slice and the n.** A lift on 40 customers and a lift on 4 million are
  different claims. If the run was on a sample, say so in the caption.
- **Environment matters.** If the evidence came from one environment (local, Databricks, GCP) and the change ships to
  another, list the gap in "Not verified".
