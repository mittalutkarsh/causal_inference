# Installing verify-report-utkarsh in Claude Code

## 1. Copy the skill

Personal (every project on this machine):

```bash
mkdir -p ~/.claude/skills
cp -r verify-report-utkarsh ~/.claude/skills/
```

Or per repo (the team gets it too, committed with the code):

```bash
mkdir -p .claude/skills
cp -r verify-report-utkarsh .claude/skills/
```

The folder name becomes the slash command: `/verify-report-utkarsh`.

One-time dependency for screenshots:

```bash
pip install playwright && playwright install chromium
```

## 2. Make it the default (paste into `~/.claude/CLAUDE.md` or the repo's `CLAUDE.md`)

```markdown
## How I review your work
I don't read every line. I review evidence. For every task:
- Before non-trivial work (touches >2 files, changes behaviour, or involves a choice): post a Proposal
  using the verify-report-utkarsh skill (contract, what you suggest and what you rejected, blast radius,
  how you'll prove it, decisions for me). Wait for "go".
- Capture "before" evidence (screenshots, named sample rows, test output) before editing.
- When done: build and audit `.verify/report.html` with verify-report-utkarsh. Reply with the verdict,
  the report path, the open decisions and what you did not verify. Don't paste the report into chat.
- When I explain a feature back to you, grade it (correct / partly / misunderstood / missing, with
  file:line evidence). Don't re-explain unless I ask.
- Keep `.verify/` local. Add it to .gitignore unless I say otherwise.
```

## 3. Using it

| You type | What happens |
|---|---|
| any normal task | Proposal → "go" → work → report (the skill triggers from its description and CLAUDE.md) |
| `/verify-report-utkarsh` | build the report for the work done so far in this session |
| `/verify-report-utkarsh plan <task>` | proposal only, then stop |
| `/verify-report-utkarsh check <your explanation>` | teach-back only |
| "Is my understanding of X correct? …" | teach-back |

Open `.verify/report.html` in a browser. `--inline` makes it a single file with images embedded.

## 4. Updating

Edit the files in `~/.claude/skills/verify-report-utkarsh/`; Claude Code picks up changes in the session.
