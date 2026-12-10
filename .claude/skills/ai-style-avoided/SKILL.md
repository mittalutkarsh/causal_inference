---
name: ai-style-avoided
description: >
  Reference guide for AI writing patterns to actively avoid when drafting articles, reports,
  Medium posts, LinkedIn content, technical documentation, professional emails, or any written output.
  Use this skill whenever writing or editing content where human, authoritative, or natural prose
  is the goal — especially for Medium articles, BCS/IEEE communications, leadership reports,
  data science writeups, or any professional document. Trigger even when the user says things like
  "make this sound less robotic", "edit for tone", "does this read as AI?", "clean up the language",
  "write this naturally", or "avoid AI-isms". This skill encodes the full taxonomy of AI writing
  tells drawn from the Wikipedia Signs of AI Writing guide, converted into actionable avoidance rules.
---

# AI Writing Style: Patterns to Avoid

This skill encodes the full taxonomy of AI-generated writing patterns — sourced from the Wikipedia
*Signs of AI Writing* guide — as concrete avoidance rules. Apply whenever writing or editing
any professional content where a natural, human, authoritative voice is required.

---

## 1. Vocabulary Red Flags ("AI Words")

These words appear with statistical abnormality in LLM output. Avoid them unless truly apt — and
even then, prefer a plainer synonym.

### Hard Avoids (strongest AI signal)
| Word/Phrase | Replace With |
|---|---|
| `delve` | explore, examine, look at |
| `tapestry` (abstract) | mix, range, combination |
| `landscape` (abstract) | field, space, area, context |
| `underscore` (as verb) | show, highlight, confirm |
| `testament` | proof, evidence, sign |
| `pivotal` | key, critical, major, decisive |
| `vibrant` | active, lively, busy |
| `intricate/intricacies` | complex, detailed, nuanced |
| `robust` | strong, reliable, solid |
| `garner` | earn, get, attract, build |
| `bolstered` | supported, strengthened, backed |
| `meticulous/meticulously` | careful, thorough, precise |
| `showcase` (as verb) | show, demonstrate, display |
| `foster` | build, support, develop, grow |
| `encompass` | include, cover, span |

### Softer Avoids (high frequency in AI prose)
`align with` · `crucial` · `enduring` · `enhance` · `emphasizing` · `highlighting` ·
`interplay` · `key` (overused as adj.) · `valuable` · `boasts` (meaning "has") ·
`additionally` (especially sentence-opener)

**Rule:** One of these is a coincidence. Three or more in a paragraph is a problem. Rewrite.

---

## 2. Significance Inflation

LLMs habitually puff up importance with formulaic legacy/trend language. Cut ruthlessly.

### Phrases to eliminate
- `stands as` / `serves as` a testament/reminder/symbol
- `marks a pivotal moment` / `marks a shift`
- `reflects broader trends`
- `contributing to the [field/landscape/ecosystem]`
- `setting the stage for`
- `shaping the [adjective] landscape`
- `indelible mark` / `deeply rooted`
- `evolving landscape`
- `underscores its importance/significance`
- `symbolizing its ongoing/enduring legacy`

### What this sounds like (avoid)
> "This work represents a significant shift toward regional independence, enabling a system
> tailored to its unique socio-economic context."

### What it should sound like (prefer)
> "The office now sets its own statistical standards, separate from the national body."

**Rule:** If a sentence's only job is to tell the reader something is important, delete it.
Let specifics carry the weight.

---

## 3. Superficial Analysis ("The -ing Tail")

LLMs attach present-participle phrases to sentences to fake analytical depth. These usually
add nothing.

### Pattern to avoid
`[Fact], [present participle] [vague significance claim].`

**Example to avoid:**
> "The station has 8 tracks and 6 platforms, contributing to the socio-economic development
> of the region."

**Fixed:**
> "The station has 8 tracks and 6 platforms."

### Other superficial tail phrases
- `...highlighting its historical and pedagogical significance`
- `...reflecting its continued relevance`
- `...demonstrating the ongoing relevance of his research`
- `...ensuring its role as a regional hub`
- `...cultivating a sense of community`

**Rule:** If the clause after the comma doesn't add a new fact or claim, delete it.

---

## 4. Copula Avoidance ("serves as" disease)

LLMs replace simple `is/has/are` with elevated verb phrases. This sounds stilted.

| AI version | Human version |
|---|---|
| serves as LAAA's exhibition space | is LAAA's exhibition space |
| holds the distinction of being | is |
| ventured into politics as a candidate | was a candidate |
| began his career as | was |
| features four separate spaces | has four separate spaces |
| maintains a strong digital presence | is active on Instagram |
| offers dependable experiences | gives reliable service |

**Rule:** When you see `serves as`, `stands as`, `marks the`, `represents a`, or `boasts`,
ask whether `is` or `has` would do the job. It usually does.

---

## 5. Weasel Attributions

LLMs attribute claims to vague authority to sound credible.

### Phrases to cut or replace with named sources
- `Experts argue...`
- `Observers have cited...`
- `Industry reports suggest...`
- `Several sources note...`
- `Some critics argue...`
- `Researchers have found...` (without a citation)

**Rule:** Name the source or cut the claim. Don't dress up assertion as attribution.

---

## 6. The "Not Just X, But Y" Parallelism

LLMs over-use contrasting parallel structures to sound nuanced. In reality they're filler.

### Patterns to avoid
- `Not only [A] but also [B]`
- `It's not just [A], it's [B]`
- `This isn't [A] — it's [B]`
- `No [A], no [B], just [C]`

**Example to avoid:**
> "This choice of language is not only dismissive but also unnecessarily harsh and confrontational."

**Fixed:**
> "The language is harsh and shuts down dialogue."

---

## 7. The Rule of Three (Overuse)

LLMs default to triadic lists to create an illusion of comprehensiveness.

**Watch for:** `adj, adj, and adj` · `phrase, phrase, and phrase` repeated throughout a piece.

**Example to avoid:**
> "The initiative was bold, visionary, and transformative."

**Fixed:**
> "The initiative was transformative." (or give a specific example of why)

**Rule:** Use a list of three when three truly distinct things exist. Don't pad to three for rhythm.

---

## 8. Formulaic "Challenges" Section

The pattern: `Despite its [positive trait], [subject] faces challenges including [list].
Despite these challenges, [subject] continues to [vague positive outcome].`

This construction is a near-certain AI marker. Avoid it in any writing.

**Reframe:** Either name a specific, real challenge with evidence, or don't frame it as
"challenges" at all — discuss tradeoffs, constraints, or open questions.

---

## 9. Promotional / Travel-Guide Tone

LLMs struggle to maintain neutral tone and drift toward advertisement language.

### Phrases that trigger this
- `nestled in the heart of`
- `breathtaking` / `stunning` / `scenic`
- `rich cultural heritage`
- `diverse array of`
- `commitment to excellence`
- `seamlessly connecting`
- `value-driven experiences`

### People/company version
- `aligns with [company]'s goals of...`
- `emphasizing [person]'s commitment to...`
- `a testament to the brand's dedication`

**Rule:** Describe what something is and does. Don't tell readers how they should feel about it.

---

## 10. Emphasis on Social Media Presence

Avoid: `maintains an active social media presence` or any variant.
This phrasing is disproportionately common in AI text and almost never informative.
If social media matters, say which platform and what for.

---

## 11. Knowledge-Gap Hedges

LLMs produce these when they lack information. They're usually filler and can read as confabulation.

### Patterns to cut
- `While specific details are limited in available sources...`
- `Though not widely documented...`
- `Based on available information...`
- `The subject likely...` (when you don't actually know)
- `maintains a low profile` / `keeps personal details private` (as a hedge)

**Rule:** If you don't know something, say you don't know it, or leave it out entirely.
Don't speculate dressed as hedging.

---

## 12. Em Dash Overuse

Em dashes are fine — but LLMs use them like a tic, especially to "punch up" clauses.

**Watch for:** Multiple em dashes per paragraph in non-literary prose; em dashes where a
comma or period would serve better.

**Rule:** Max one em dash per paragraph in professional/technical writing. Use it for genuine
parenthetical emphasis, not as a comma substitute.

---

## 13. Boldface Overuse

LLMs bold words for emphasis in a mechanical, "key takeaways" pattern — often every instance
of a chosen word.

**Rule in professional writing:** Bold only proper nouns, section anchors, or single terms
being defined. Don't bold for emphasis within flowing prose.

---

## 14. Collaborative Closing Phrases

These appear when AI generates responses to feedback or declines. Avoid in professional writing:

- `I hope this helps`
- `Would you like me to...`
- `Let me know if you need anything else`
- `If you have any concerns or suggestions...`
- `I am open to any additional feedback`
- `I am committed to...`

---

## 15. Summary/Conclusion Restatement

Older LLM text summarizes at the end of every section:
> "In summary, this section has shown that X, Y, and Z are important factors..."

**Rule:** Don't summarize what you just wrote. If the section was clear, readers don't need a recap.
End on a forward-looking implication or simply stop.

---

## Quick Self-Check Before Finalizing Any Draft

Run through this checklist mentally before sending or publishing:

- [ ] Count AI vocabulary words. More than 2–3 in a paragraph? Rewrite.
- [ ] Any sentence whose only purpose is to announce importance? Delete it.
- [ ] Any `-ing` tail phrase that doesn't add a fact? Cut it.
- [ ] Any `serves as` / `stands as` where `is` would work? Simplify.
- [ ] Any "not only X but also Y"? Flatten it.
- [ ] Any vague attribution (`experts say`, `observers note`) without a name? Name it or cut it.
- [ ] Any "despite its strengths, challenges include..." arc? Reframe or cut.
- [ ] Em dash count per paragraph > 1? Trim.
- [ ] Excessive boldface? Strip most of it.

---

## Writing Patterns That Sound Human (Prefer These)

From empirical analysis of human vs. AI Wikipedia text:

- Simple `is/has/are` phrases: `there is a`, `it has a`
- Direct verbs: `wrote` (not `authored`), `moved` (not `relocated`), `used` (not `utilized`),
  `died` (not `perished`)
- Superlatives with specificity: `one of the earliest`, `the only known example`
- Hedging qualifiers: `very`, `perhaps`, `tends to`, `roughly`
- Wordy-but-natural constructions: `as a result of`, `in order to`, `the fact that`
  (these feel verbose but read as human)

---

## Reference: AI Vocabulary by Era (for editing older content)

| Era | Common words |
|---|---|
| 2023–mid 2024 | Additionally, boasts, bolstered, crucial, delve, emphasizing, enduring, garner, intricate, interplay, meticulous, pivotal, tapestry, testament, underscore, valuable, vibrant |
| Mid 2024–mid 2025 | align with, bolstered, crucial, emphasizing, enhance, enduring, fostering, highlighting, pivotal, showcasing, underscore, vibrant |
| Mid 2025+ | emphasizing, enhance, highlighting, showcasing (plus heavy notability/attribution language) |

*Source: Wikipedia:Signs of AI Writing (June 2026)*
