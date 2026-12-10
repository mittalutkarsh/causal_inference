---
name: "book-proposal-utkarsh"
description: Write or revise a one-page book proposal (one-sheet) for Utkarsh's technical book "Personalized Recommendation at Scale", or for any of his books, to send to a publisher such as O'Reilly, Manning, Packt, Apress or No Starch. Trigger when he asks for a book proposal, one-pager, one-sheet, pitch to a publisher or editor, proposal summary, "submit to the publisher", or uploads his own proposal draft to tighten. Uses publisher-researched structure, his own facts only, and the ai-style-avoided rules, and produces a checked one-page .docx.
---

# One-page book proposal

The output is a single-page .docx an acquisitions editor can read in two minutes and come away knowing four
things: what the book teaches, who buys it, why now, and why these authors. Two earlier attempts failed in
different ways. One described the book's mechanics (workbooks, websites) instead of making the case. The other
read like generic AI copy. The fixes are structural, and they're encoded below.

## Before writing
1. Read `references/publisher-guidelines.md`, which lists what O'Reilly, Manning and one-sheet editors ask for and
   maps each to a section. If Utkarsh names a target publisher, web-search its current proposal page and adjust
   the emphasis (O'Reilly: unique in the marketplace and three competing titles with ISBNs; Manning: why now,
   MQR and distinctive visual style).
2. Read `references/book-facts.md`, the only allowed source of facts. If he uploads a newer draft, extract its
   facts, update that file, and use them. **Never invent** credentials, employers, numbers, competitors or dates.
   If a fact is missing, leave a `[placeholder]` and list it in the reply.
3. Read `.claude/skills/ai-style-avoided/SKILL.md` (the style rules). The checker enforces the
   mechanical part of them.

## Structure (fixed order; see the mapping table in publisher-guidelines.md)
Title block → hook (one italic line, reader's gain) → The book (two short paragraphs: problem, then what the book
does) → Why now (one or two sentences) → After reading this book, readers will be able to (3–4 bullets, each
starting with a verb) → Audience (job roles and prerequisites) → What makes it different → Contents (one line
per part) → Competing titles (table: title / how this book differs) → Authors → Status.

## Writing rules (why each exists)
- **Concrete over adjectives.** Say what the reader computes, builds or deploys. "Definitive", "battle-tested",
  "cutting-edge", "deep dive", "bridges the gap" and "mastery" read as hype to editors and are AI tells. The
  checker fails them.
- **Competitors are described neutrally.** Say what each book does, then what this one adds. Never "lacking",
  "legacy" or "outdated": the editor's house may have published it.
- **One idea per sentence, plain verbs** ("is", "covers", "teaches"), at most one em dash per paragraph, and no
  bold in body text.
- **Numbers only from the facts file or the book's own chapters,** stated as approximate where they are.
- **Fit one side of Letter paper at 9.5 pt or larger.** If it overflows, cut words. Don't shrink the font below
  9 pt or the margins below 0.55 in.

## Build and check
```bash
# 1) write the content as JSON (copy assets/proposal.json and edit)
node scripts/build_onepager.js proposal.json "Book-Proposal-<Title>.docx"        # optional: --size 18
python3 scripts/check_onepager.py proposal.json "Book-Proposal-<Title>.docx"
```
The checker renders the document to PDF and requires exactly one page. It fails AI vocabulary, promotional
phrases, more than one em dash, disparaging competitor wording and fewer than three competitors. It warns on
placeholders and missing sections, and writes a PNG preview. **View the preview** and fix the layout. Read the
text aloud in your head: if a sentence could appear in any book's proposal, rewrite it with a fact from this one.

## Reply (short)
Attach the .docx. List the placeholders to fill and any facts you assumed. Raise the open items from
`book-facts.md` (permissions or credit for third-party material) once, briefly, if they are still open. Don't
lecture.
