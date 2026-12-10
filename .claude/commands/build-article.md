---
description: Ingest upload_files/ and run Phase 1 (plan only), then stop for approval
---
1. Read CLAUDE.md and article.config.yaml. If target_repo or site_url still contains
   REPLACE_ME, ask me for them first.
2. Run `make ingest` and report the manifest, including any failed files.
3. Load the skills in .claude/skills/ (article-factory first, then ai-style-avoided,
   ds-article-utkarsh, medium-article-utkarsh, by-hand-book, explainer-article-utkarsh).
4. Do Phase 1 exactly as CLAUDE.md describes, including the library search, the sections marked
   for explainer diagrams and a "Go deeper" list per section. Write the plan to work/phase1-plan.md and
   summarise it here.
5. STOP. Don't create files in article/ until I reply "go".
$ARGUMENTS
