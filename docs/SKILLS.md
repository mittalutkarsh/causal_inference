# Skills for article work

Claude Code finds skills at `.claude/skills/<name>/SKILL.md`, so copy each folder in flat,
not inside group folders.

## Your skills (all of them)
| Skill | Role in article work |
|---|---|
| medium-article-utkarsh | Medium structure and voice: layered concepts, scenario tables, the Mark Meldrum-style teaching clarity |
| explainer-article-utkarsh | Which visual each idea gets, explainer diagrams in the edge preset ending on a verdict, "Go deeper" lists from `library/*/links.csv` |
| ds-article-utkarsh | Every concept on a running example with real numbers; code walked line by line |
| ai-style-avoided | Prose rules: AI-writing patterns to avoid |
| by-hand-book | By-hand blocks, visual stories, lint_text.py, sources-and-rights rules, Phase 1 template |
| rec-book-page-utkarsh | Kimi / "AI by Hand" numeric walkthroughs and section scaffolding (equation first) |
| math-visual-workbench-utkarsh | Picture-by-picture stories, brute-force verification and leakage audits |
| ml-pipeline-diagram-utkarsh | Economist-style architecture diagrams for ML pipelines |
| verify-report-utkarsh | Proposal before work, verification report after: makes Claude Code's changes reviewable |
| harness-review | Independent review that runs the code (use it in a fresh Claude Code session) |
| prompt-scorer-utkarsh | Scores and improves prompts; picks persona and tier |
| book-proposal-utkarsh | Publisher one-sheets (for when an article series becomes a book) |

## Anthropic skills (Apache 2.0; each folder has its LICENSE.txt)
| Skill | Why it helps |
|---|---|
| skill-creator | Create and improve skills, e.g. to refine article-factory after each article |
| slack-gif-creator | GIF optimisation techniques (frame count, palette, size) |
| frontend-design | Design direction for the companion pages |
| pptx / pdf / docx | Read source decks and documents, or export an article to Word or PDF |

These were written for claude.ai's file layout (paths like /mnt/skills/...). In Claude Code,
ask it to adjust any hard-coded paths the first time a skill is used.

## Not included
- deep-research: no license file, and it relies on claude.ai's research tools. In Claude
  Code, ask for web research directly instead.
- pdf-reading, file-reading: Anthropic's license for these doesn't allow redistribution.
  Claude Code reads PDFs and files natively.
