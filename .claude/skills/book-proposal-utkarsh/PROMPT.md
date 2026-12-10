# Prompt for next time

## With the skill installed (short)
> Update my one-page book proposal for *Personalized Recommendation at Scale*. Target publisher: [O'Reilly /
> Manning / any]. Attached: [my latest draft, if any]. Changes since last time: [chapters finished, new
> co-author, new title…]. Use /ai-style-avoided. Give me the checked one-page .docx.

## Without the skill (full prompt, paste as is)

**Role:** You are an acquisitions-savvy technical editor helping me write a one-page book proposal (one-sheet) for
a technical publisher.

**Task:** Produce a single-page .docx proposal for my book, then check it fits one page.

**Context:**
- The book: *Personalized Recommendation at Scale: Recommender Systems Explained by Hand and Deployed in
  Production*.
- Authors: Utkarsh Mittal and Mogana Kumaran S.
- Length: 250–300 pages. Five parts and ten chapters, from problem formulation to deployment.
- Method: by-hand matrix walk-throughs on one running example, then production code (two-tower, MMoE, bandits,
  feature store, KServe). Each chapter has a companion site and Excel workbooks.
- Status: chapters 1–2 typeset (36-page sample), chapter 3 drafted.
- Competing titles: Ricci et al. *Handbook* (Springer 2022), Leskovec et al. *MMDS* (Cambridge 2020), Falk
  (Manning 2019), Bischof & Yee (O'Reilly 2023).
- My draft is attached. Use its facts only.

**Requirements (sections in this order):**
1. Title block
2. Hook (one line on what the reader gains)
3. The book (two short paragraphs: the problem, then what the book does)
4. Why now
5. "After reading this book, readers will be able to" (3–4 verb bullets)
6. Audience (job roles and prerequisites)
7. What makes it different
8. Contents (one line per part)
9. Competing titles (table: title / how this book differs)
10. Authors (why us)
11. Status

Search O'Reilly's and Manning's current proposal guidance and follow it.

**Boundaries:**
- Don't invent credentials, employers, numbers or dates. Use [placeholders] and list them.
- Describe competitors neutrally, never as lacking or outdated.
- No hype words (definitive, battle-tested, cutting-edge, deep dive, bridges the gap, mastery).
- Apply /ai-style-avoided: no AI vocabulary, at most one em dash per paragraph, no bold in body text.
- One side of Letter at 9.5 pt or larger.

**Reasoning:** Before writing, list what an editor must learn in two minutes (what, who, why now, why us) and
check that every section answers one of those. After writing, render to PDF, confirm one page, and view it.
