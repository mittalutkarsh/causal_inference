---
name: verify-report-utkarsh
description: Make coding-agent changes reviewable without reading every line. Before non-trivial work, post a short Proposal (what Claude suggests, why, blast radius, how it will prove it) and wait for "go". After the work, build one HTML Verification Report - governing contract first, before/after screenshots or recordings, by-hand tables of real rows in and out for data, SQL, PySpark and ML code, test output, a "needs your decision" list, and what was not verified. Also grades Utkarsh's own explanation of a feature (correct / misunderstood / missing, with file:line evidence). Use at the end of ANY implementation, bug fix, refactor, pipeline, model or UI change, and before one touching more than two files, even unasked. Also trigger on "show me what you did", "screenshot report", "before and after", "prove it works", "what are you suggesting", "walk me through the change", "is my understanding correct", "check my understanding", or /verify-report-utkarsh.
---

# Verify-report: show the work, don't make him read it

Utkarsh lets agents write most of the code. Reading every line is not the review method; it is slow and it is not
where humans beat agents any more. The bottleneck is **verification**: knowing fast whether the change does what he
asked, and whether his mental model of the code is right. This skill replaces line-reading with three artifacts:

| Artifact | When | What he gets |
|---|---|---|
| **Proposal** | Before non-trivial work | What Claude is suggesting, in one screen, and a stop for "go" |
| **Verification Report** | After every change | One HTML page: contract → evidence → decisions → not verified |
| **Teach-back** | When he explains a feature back | Correct / misunderstood / missing, with file:line proof |

The look borrows from his rec-book pages (`rec-book-page-utkarsh`): governing statement first, one idea per frame,
real numbers instead of prose, fixed role colours. The idea throughout: **show, don't assert.**

## Read before building

- `references/report-anatomy.md`: section order, what each section must contain, and the manifest schema.
- `references/evidence-by-change-type.md`: which evidence proves which kind of change (UI, API, data/SQL/PySpark,
  ML model, CLI, refactor, infra). Read the row for every change type in the diff.
- `references/teach-back.md`: the understanding-check protocol and its output format.
- `references/visual-language.md`: the palette, the by-hand table rules and the "do not" list.

Scripts (Python 3, no network needed except KaTeX/fonts from cdnjs at view time):

- `scripts/capture.py`: Playwright before/after screenshots and optional screen recordings, at 1280 and 390 px.
- `scripts/build_report.py`: turns `report.json` into `report.html` (add `--inline` for one portable file).
- `scripts/audit_report.py`: fails the report if a change has no contract, no evidence, a dangling image, or a
  "works" claim with nothing behind it. Run it every time.
- `assets/example/report.json`: a complete example manifest (toy numbers, invented app). Copy its shape instead of starting blank.

## Workflow

### 1. Proposal (before coding, when the task touches >2 files, changes behaviour, or has a real choice in it)

Post it in the chat (not HTML; it must be quick to read). Keep it to one screen:

1. **Contract**: the governing statement of what will be true after the change, in a display block. For a bug:
   the invariant that is currently broken. For a feature: the input → output rule. For a refactor: "behaviour
   unchanged" written as an equality over the test inputs.
2. **What I suggest**: the approach in 2-4 sentences, plus the alternative(s) considered and why they lost.
3. **Blast radius**: files and tables that will change, and anything shared that other teams read.
4. **How I will prove it**: the exact evidence the report will contain (which screens, which rows, which tests).
5. **Decisions I need from you**, if any, each with a recommended option.

Then **stop and wait for "go"**. Correcting the approach here is cheap; correcting it after 400 lines is not.
Skip the stop only for trivial edits (typo, one-line config) or when Utkarsh says "just do it"; then fold the
proposal into the report's first section.

### 2. Capture "before" evidence before touching anything

The before state disappears once you edit. So, first:
- UI: `python3 scripts/capture.py --base-url http://localhost:PORT --routes / /cart --tag before --out .verify/shots`
  (start the dev server first; for a branch that is already edited, use `git worktree add ../base main` and run
  the base copy on another port).
- Data/SQL/PySpark/ML: pick 3-6 **real, named** example rows that exercise the change (the edge case that was
  broken, a normal case, a boundary). Save their current outputs to `.verify/before_rows.json`. Small, specific
  rows beat aggregate counts; the aggregate goes next to them, not instead of them.
- Tests: run the relevant suite and keep the output, so "it was already failing" is provable.

### 3. Do the work, then capture "after" evidence the same way

Same routes, same widths, same rows, same commands. For flows (multi-step logic, async behaviour) record a short
video with `capture.py --video` or a step-through of screenshots.

### 4. Write `report.json`, build, audit, look

```bash
python3 scripts/build_report.py .verify/report.json --out .verify/report.html --inline
python3 scripts/audit_report.py .verify/report.json .verify/report.html
```

Fix every FAIL. Then open the report with Playwright (or `capture.py --file`) at 390 px and look at it yourself:
cut-off tables, before/after images that are not the same screen, captions that don't match the picture.

### 5. Reply in chat (short)

One line verdict, the path to the report, the decisions list repeated (he must not miss these), and anything not
verified. Do not paste the report's content into the chat.

## Non-negotiables, and why

- **Contract first, in every change section.** A display-block statement of what is now true, before any prose or
  screenshot. Utkarsh asks for the governing equation first on every explainer; for code, the contract is that
  equation. A section with no contract is a changelog, not verification.
- **Evidence, not adjectives.** "Works", "fixed", "handles edge cases", "should be fine" are banned unless the
  same section has a screenshot, row table, test output or recording that shows it. The audit enforces this.
- **Real rows with real values.** For data and model code, show actual inputs flowing to actual outputs, the way a
  by-hand block shows real numbers. Symbolic descriptions of a transformation are the failure this skill prevents.
- **Same screen, same rows, before and after.** A before/after pair that compares different states proves nothing.
- **Decisions are surfaced, never buried.** Anything Claude chose that Utkarsh might choose differently goes in
  "Needs your decision" with a recommendation. If the list is empty, say so.
- **Say what was not verified.** Untested paths, environments not run (e.g. tested on Databricks, not GCP),
  assumptions about upstream data. This section is mandatory and is never "None" unless that is literally true.
- **Outputs are reasoning, not findings.** The report informs his decision; it does not sign off on its own work.
  Keep evidence inside the repo (`.verify/`); do not upload it or send it to external tools or services.
- **No profiling of people.** If a change touches employee or applicant data, show schema-level or de-identified
  rows only, never an identifiable individual's record.

## Arguments when called as a slash command

`$ARGUMENTS` holds whatever followed the command. If it starts with `plan`, do step 1 only and stop. If it starts
with `check`, run the teach-back on the rest of the text (see `references/teach-back.md`). Otherwise, build the
report for the work done so far in this session; if no "before" evidence was captured, use `git stash` or a
`git worktree` of the base branch to recreate it, and say in "Not verified" if that was not possible.

## Making it the default in Claude Code

`INSTALL.md` has the copy commands and a `CLAUDE.md` block that tells Claude to run this skill at the end of every
task. The skill also triggers by itself from its description, and can be called directly as
`/verify-report-utkarsh`, `/verify-report-utkarsh plan` (proposal only) or
`/verify-report-utkarsh check <your explanation>` (teach-back only).
