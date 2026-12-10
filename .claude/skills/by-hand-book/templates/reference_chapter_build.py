#!/usr/bin/env python3
"""Reference build: Chapter 1, "Recommendation Problem Formulation".

Copy this pattern for new chapters:  verify -> pictures from data -> sections (equation first) -> end matter.
Usage:
  python3 extract_docx.py <page.docx> --chapter 1 --out <book root>
  python3 reference_chapter_build.py --root <book root> [--preview-dir <dir>]
"""
import argparse, os, sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rbk
from rbk import frame, mat, matmul, transpose, hadamard, rowsum, t

BOOK = "Personalized Recommendation at Scale"
K = 3
D_ASSUMED = 128  # assumed embedding width for the scale arithmetic (labelled as an assumption on the page)

U = rbk.load_universe()
dims = U["dims"]
users = U["users"]; items = U["items"][:8]   # chapter 1 uses the original 8 songs (indices are stable: append-only)
un = [u["name"] for u in users]; inames = [i["name"] for i in items]
Um = np.array([u["vec"] for u in users]); Vm = np.array([i["vec"] for i in items])
S = Um @ Vm.T
ana, ben, chen = 0, 1, 2
ctx90 = [i for i, it in enumerate(items) if it["vec"][dims.index("90s")] >= 2]
SC = U["scale_from_source"]


def rank(scores, allowed=None):
    idx = [i for i in range(len(scores)) if allowed is None or i in allowed]
    return sorted(idx, key=lambda i: (-scores[i], i))


def verify():
    """Every number on the page, two ways. Runs before any HTML is written."""
    loop = [[sum(a * b for a, b in zip(u["vec"], it["vec"])) for it in items] for u in users]
    assert (np.array(loop) == S).all()
    for r in range(len(users)):
        o = rank(S[r]); assert S[r][o[K - 1]] != S[r][o[K]], f"tie at cut for {un[r]}"
        o2 = rank(S[r], ctx90); assert len(set(S[r][o2])) == len(o2), "tie in context list"
    # item-item similarity (More like Rainy Window)
    rw = inames.index("Rainy Window")
    ii = Vm @ Vm[rw]
    o = [i for i in rank(ii) if i != rw]
    assert ii[o[K - 1]] != ii[o[K]]
    pairs = SC["users"] * SC["items"]
    assert pairs == 2 * 10 ** 16
    per_req = SC["items"] * D_ASSUMED
    assert per_req == 64 * 10 ** 8
    out = {
        "S": S.tolist(),
        "top3": {un[r]: [(inames[i], int(S[r][i])) for i in rank(S[r])[:K]] for r in range(3)},
        "ctx90": {un[r]: [(inames[i], int(S[r][i])) for i in rank(S[r], ctx90)] for r in range(3)},
        "more_like_rainy": [(inames[i], int(ii[i])) for i in o[:K]],
        "pairs": pairs, "mult_adds_per_request": per_req,
        "ana_rainy_products": [a * b for a, b in zip(users[ana]["vec"], items[rw]["vec"])],
    }
    for k, v in out.items():
        print(f"{k}: {v}")
    return out, ii, rw


def build(root, preview_dir=None):
    V, ii, rw = verify()
    c = rbk.Content(os.path.join(root, "build", "ch01", "content.json"))
    # author-requested edits: no course framing or personal references in the book text
    c.edit("b15", "This week, we’ll discuss", "In this book, we’ll discuss", "course framing")
    book_dir = os.path.join(root, "book")
    # Author's request: the Instagram profile screenshot (Figure 1, image 4) must not appear in the book.
    c.exclude_image("b03", 4, "Removed at the author's request (identifiable personal profile).", book_dir)
    pg = rbk.Page(BOOK, 1, "problem-formulation", c.get("b01")["text"], book_dir, title_src="b01")
    pg.intro(rbk.outcomes([
        "Write a recommender as a scoring function $f(u, c, i)$ followed by a top-$k$ pick.",
        "Score a user against a catalogue by hand with a dot product, and read the ranking.",
        "Name the seven aspects every production recommender has to answer for.",
        "See why one app needs many models: same user, different premise, different list.",
    ]))

    # ---------------- §1 intro: scoring by similarity
    a_vec = mat("s1-ana", [users[ana]["vec"]], "user", ["Ana"], dims, "u (Ana)")
    rwm = mat("s1-rw", [[x] for x in items[rw]["vec"]], "item", dims, ["Rainy Window"], "v (Rainy Window)")
    prod = hadamard(a_vec, rwm, "s1-prod", eq="u ⊙ v", cols=dims, hl={(0, 3)})
    tot = rowsum(prod, "s1-sum", eq="s = Σ", rows=["Ana"], cols=["score"])
    a2 = mat("s1-ana2", [users[ana]["vec"]], "user", ["Ana"], dims, "u")
    VT = transpose(mat("s1-V", Vm.tolist(), "item", inames, dims, "V"), "s1-VT", eq="Vᵀ")
    sa = matmul(a2, VT, "s1-sa", eq="s = u Vᵀ", top={(0, i) for i in rank(S[ana])[:K]})
    ben_list = rbk.topk(inames, S[ben].tolist(), K, title="Ben's ranking")
    story1 = rbk.story("story-score", "Scoring by similarity", [
        frame(rbk.bh_inline([[mat("s1-cast-u", Um.tolist(), "user", un, dims, "users U"),
                              mat("s1-cast-v", Vm[:3].tolist(), "item", inames[:3], dims, "items (first 3 of 8)")]]),
              ["Three listeners and a catalogue of songs, each a row of numbers on the same four traits.",
               "These are toy numbers. Learned embeddings have no names for their dims."]),
        frame(rbk.wrong("Recommend the most-played songs", "Everyone gets the same list. That measures popularity, not taste."),
              "The tempting first answer ignores the user completely.",
              ask="What would Ana and Ben have to have in common for one list to suit both?"),
        frame(rbk.bh_inline([[a_vec, "⊙", rwm, "→", prod, "→", tot]]),
              ["Hold Ana fixed and take one song. Multiply trait by trait, then add.",
               "Chill does most of the work here."],
              ask="Which single trait would you change to make this song score lower for Ana?"),
        frame(rbk.bh_inline([[a2, "×", VT, "=", sa]]),
              "Do the same for every song at once. One row times the item matrix gives one score per song."),
        frame(rbk.topk(inames, S[ana].tolist(), K, title="Ana's ranking"),
              "Sort and cut at k = 3. The rock-heavy songs go negative because Ana's rock weight is −1."),
        frame(ben_list, "Same catalogue, same rule, a different user. Ben's top 3 shares nothing with Ana's.",
              ask="Why does Mixtape '96 sit in the middle of both lists?"),
        frame(rbk.pattern_table(["users", "items", "scores to compute"],
                                [[1, 8, 8], [3, 8, 24], ["400M", "50M", "?"]], q_row=2),
              "Scores grow as users × items. Fill in the last row before the Scale section does it for you."),
    ])
    Uall = mat("bh1-U", Um.tolist(), "user", un, dims, "U")
    VT2 = transpose(mat("bh1-V", Vm.tolist(), "item", inames, dims, "V"), "bh1-VT", eq="Vᵀ")
    tops = {(r, i) for r in range(3) for i in rank(S[r])[:K]}
    Sm = matmul(Uall, VT2, "bh1-S", eq="S = U Vᵀ", top=tops)
    bh1 = rbk.by_hand("bh-scores", "Every user against every song",
                      [[Uall, "×", VT2, "=", Sm]],
                      note="Green cells are each user's top 3. Each score is one row of U dotted with one column of Vᵀ.")
    pg.section("s-intro", "What a recommender computes",
               rbk.equation(r"s(u,i) \;=\; \mathbf{u}^{\top}\mathbf{v}_i \;=\; \sum_{d} u_d\, v_{i,d}",
                            "Score of item $i$ for user $u$: multiply matching traits and add. $\\mathbf{u}$ is the user's vector, $\\mathbf{v}_i$ the item's."),
               rbk.idea("Recommending means scoring every candidate for this user and showing the best few."),
               rbk.orig(c.span("b02", "b05")),
               story1, bh1,
               rbk.try_it("What is Chen's score for Neon Nights?",
                          f"Chen = {users[chen]['vec']}, Neon Nights = {items[0]['vec']}. "
                          f"Products {[a*b for a,b in zip(users[chen]['vec'], items[0]['vec'])]}, sum = {int(S[chen][0])}."),
               toc_title="What a recommender computes")

    # ---------------- §2 aspects
    aspects = ["Content space", "User", "Context", "Recommendation", "Evaluation", "User interactions", "Scale"]
    ana_ctx = rbk.topk(inames, S[ana].tolist(), 2, title="Ana, 90s playlist",
                       struck=[n for i, n in enumerate(inames) if i not in ctx90])
    story2 = rbk.story("story-aspects", "Seven questions around one function", [
        frame(rbk.hub("f(u, c, i)", aspects),
              "Each aspect in the list is a question about one part of the same function.",
              ask="Which of the seven can you answer before a single user arrives?"),
        frame(rbk.bh_inline([[mat("s2-V", Vm.tolist(), "item", inames, dims, "content: V")]]),
              "Content space: what we know about each item. Here that is four traits per song."),
        frame(rbk.bh_inline([[mat("s2-u", [users[ana]["vec"]], "user", ["Ana"], dims, "user: u")]]),
              "User: what we know about the person. A negative weight records a dislike."),
        frame(rbk.side_by_side(rbk.topk(inames, S[ana].tolist(), K, title="Ana, no context"), ana_ctx),
              "Context: on a 90s playlist only 90s songs qualify. Ana's whole list changes, and her taste still orders what is left."),
        frame(rbk.flow([("score all candidates", "score"), ("sort", "score"), ("keep top k", "ctx")], title="Recommendation"),
              "Recommendation: turn scores into the k items actually shown."),
        frame(rbk.flow([("show list", "item"), ("clicks, skips, watch time", "user"), ("metric", "score"), ("update f", "param")],
                       title="Evaluation and interactions"),
              "Evaluation asks whether the list was good. Interactions are the evidence, and they flow back into the model.",
              ask="Is a skipped song a negative signal, or just a not-now?"),
        frame(rbk.big_number([("users (author's figure)", SC["users"], "user"), "×",
                              ("items (author's figure)", SC["items"], "item"), "=",
                              ("user–item pairs", SC["users"] * SC["items"], "score")]),
              f"Scale: scoring every pair is {rbk.sci(SC['users'] * SC['items'])} dot products, and each request has a {SC['latency_ms']} ms budget."),
    ])
    sa_ctx = mat("bh2-s", [S[ana].tolist()], "score", ["Ana"], inames, "s = u Vᵀ")
    mask = mat("bh2-m", [[1 if i in ctx90 else 0 for i in range(len(items))]], "ctx", ["90s ≥ 2"], inames, "context mask c")
    bh2 = rbk.by_hand("bh-context", "Context filters, taste orders",
                      [[sa_ctx], [mask, "→", ana_ctx]],
                      note="The mask decides which songs are eligible. Ana's scores decide their order. Use a filter, not a multiply. "
                           "Multiplying by the mask sets ineligible songs to 0, and 0 outranks Grunge Days' −3, an eligible 90s song.")
    per_req = SC["items"] * D_ASSUMED
    bh3 = rbk.by_hand("bh-scale", "The cost of scoring everything",
                      [[rbk.big_number([("items per request", SC["items"], "item"), "×", (f"dims (assumed d = {D_ASSUMED})", D_ASSUMED, "param"),
                                        "=", ("multiply-adds per request", per_req, "score")])]],
                      note=f"{rbk.sci(per_req)} multiply-adds for one user, before sorting, inside {SC['latency_ms']} ms. "
                           "The 400M / 50M / 100 ms figures are the chapter's illustrative numbers. d = 128 is an assumption for this sketch. "
                           "This is why production systems retrieve a few hundred candidates first and rank only those.")
    h2 = c.get("b06")
    pg.section("s-aspects", h2["text"],
               rbk.equation(r"R_k(u,c) \;=\; \operatorname*{top\text{-}k}_{\,i\,\in\,\mathcal{I}(c)} \; f_\theta(u,\, c,\, i)",
                            "Content space → $\\mathcal{I}$ and item features. User → $u$. Context → $c$ (it can shrink $\\mathcal{I}$). "
                            "Recommendation → top-$k$. Evaluation → a metric on $R_k$. Interactions → data that updates $\\theta$. "
                            "Scale → computing this for every request within the latency budget."),
               rbk.idea("Every aspect in the list is a question about one term of the same equation."),
               rbk.orig(c.span("b07", "b10")), bh2,
               rbk.orig(c.span("b11", "b14")), story2, bh3,
               rbk.orig([c.get("b15")]),
               src_heading=h2)

    # ---------------- §3 many models
    more_like = [i for i in rank(ii) if i != rw]
    def T(i): return inames[i]
    home = rbk.shelves([
        ("Made for you", "taste + freshness", [T(i) for i in rank(S[ana])[:5]]),
        ("Jump back in", "replay history", ["Rainy Window", "Slow Tide", "Neon Nights"]),
        ("Based on your recent listening", "session similarity", [T(i) for i in rank(Vm @ Vm[inames.index("Slow Tide")]) if i != inames.index("Slow Tide")][:5]),
        ("More like Rainy Window", "item–item", [T(i) for i in more_like[:5]]),
    ], title="Ana's home screen (toy)")
    ii_list = rbk.topk([n for i, n in enumerate(inames) if i != rw], [int(ii[i]) for i in range(len(items)) if i != rw], K,
                       title="More like Rainy Window")
    ana_list = rbk.topk(inames, S[ana].tolist(), K, title="Made for Ana")
    ben_ctx = rbk.topk(inames, S[ben].tolist(), 2, title="Ben, 90s playlist", struck=[n for i, n in enumerate(inames) if i not in ctx90])
    ana_ctx2 = rbk.topk(inames, S[ana].tolist(), 2, title="Ana, 90s playlist", struck=[n for i, n in enumerate(inames) if i not in ctx90])
    story3 = rbk.story("story-models", "One app, many models", [
        frame(home, "One screen, four shelves. Each shelf answers a different question, so each has its own model."),
        frame(rbk.wrong("one app = one ranking", "A single list can't be both 'what you already love' and 'what is new to you'."),
              "One global score can't serve every shelf.",
              ask="Which two shelves on this screen want opposite things?"),
        frame(rbk.side_by_side(ana_list, ii_list),
              ["Same user, different premise. 'Made for Ana' scores songs against Ana.",
               "'More like Rainy Window' scores songs against a song."]),
        frame(rbk.side_by_side(ana_ctx2, ben_ctx),
              "Same premise, different users. The 90s playlist has one candidate set but two orders.",
              ask="What would have to be true for these two lists to come out identical?"),
        frame(rbk.pattern_table(["shelf", "candidates", "scored against"],
                                [["Made for you", "whole catalogue", "user taste u"],
                                 ["More like X", "whole catalogue", "item X"],
                                 ["90s playlist", "items with 90s ≥ 2", "user taste u"],
                                 ["Release radar", "?", "?"]], q_row=3),
              "Every premise is a pair: which candidates, and scored against what. Fill in the last row."),
    ])
    h3 = c.get("b16")
    pg.section("s-models", h3["text"],
               rbk.equation(r"\text{Home}(u) \;=\; \big[\, R^{(m)}_k(u,\, c_m) \,\big]_{m\,\in\,\text{shelves}},\qquad R^{(m)}_k = \operatorname*{top\text{-}k}_{i\in\mathcal{I}_m} f^{(m)}(u, c_m, i)",
                            "Each shelf $m$ has its own candidate set $\\mathcal{I}_m$, its own context $c_m$ and its own scoring model $f^{(m)}$."),
               rbk.idea("A premise is a choice of candidates plus a choice of what to score them against, and each premise needs its own model."),
               rbk.orig(c.span("b17", "b24")), story3,
               rbk.orig(c.span("b25", "b28")),
               rbk.try_it("Fill in the Release radar row.",
                          "Candidates: tracks released recently (by artists the user follows or might like). Scored against: the user's taste u. "
                          "It is like 'Made for you' with a freshness filter on the candidates."),
               src_heading=h3)

    # ---------------- end matter
    pg.end_matter("s-traps", "Traps", rbk.traps([
        ("Popularity as personalisation", "rank by total plays", "It is easy and often looks good offline.", "Everyone gets the same list, and niche tastes are never served."),
        ("Multiplying a context mask", "score × mask", "It looks like one tidy matrix operation.", "Ineligible items become 0 and can outrank eligible items with negative scores."),
        ("Forgetting dislikes", "only positive weights", "Interaction logs are mostly positive.", "Ana's −1 on rock is what pushes rock songs to the bottom."),
        ("One model for the whole app", "a single global ranker", "It is simpler to build and monitor.", "Shelves with opposite premises (replay vs. discover) fight each other."),
        ("Brute-force scoring at scale", "score all 5×10⁷ items per request", "It is exact and simple.", f"About {rbk.sci(per_req)} multiply-adds per request, before sorting, in a 100 ms budget."),
        ("Ties at the cut", "sort and take k", "Toy data rarely has ties.", "Without a tie-break, the shown list is nondeterministic."),
    ]))
    pg.end_matter("s-cheat", "Cheat sheet", rbk.cheat_sheet([
        ("Need a score for one user and one item", "Dot product $\\mathbf{u}^\\top\\mathbf{v}_i$"),
        ("Need scores for all items", "$\\mathbf{s} = \\mathbf{u} V^\\top$, then top-$k$"),
        ("Context restricts what is allowed", "Filter the candidate set, then rank by taste"),
        ("'More like X'", "Score items against item X's vector, excluding X"),
        ("New shelf or premise", "Decide the candidates and what they are scored against. Expect a new model."),
        ("Catalogue × users is huge", "Retrieve candidates first, then rank (later chapters)"),
    ]))
    gl = [("Embedding / vector", "A list of numbers describing a user or item. Toy dims have names, learned ones do not."),
          ("Score", "A number $f(u,c,i)$ saying how good item $i$ is for user $u$ in context $c$."),
          ("Top-k", "The k highest-scoring eligible items, in order."),
          ("Context", "Facts about the current situation (playlist, time, device) that change what is eligible or how it ranks."),
          ("Premise", "What a shelf or playlist is for: its candidate set plus what candidates are scored against."),
          ("Item–item similarity", "Scoring items against another item instead of a user.")]
    pg.end_matter("s-gloss", "Glossary", rbk.glossary(gl))
    notes = [
        "**Figure 1** now shows three screenshots (Spotify, Netflix, Uber Eats). The Instagram profile image was removed at your request. The caption still names Pinterest, which no longer matches any image. It is reproduced exactly as written.",
        "**Spacing**: double spaces in 'Netflix to  social media' (intro) and 'can we use  this information' (User interactions). Left as written.",
        "**Brand spelling**: the text writes 'UberEats'. The brand styles it 'Uber Eats'.",
        "**Spotify shelves** ('Made for you', 'Jump back in', 'Based on your recent listening', 'More like X') are the author's description and have not been checked against the current app.",
        "**Scale figures** (400 million users, 50 million items, 100 ms) are the author's illustrative numbers. d = 128 in the scale sketch is an assumption.",
        "**Screenshots** of Spotify, Netflix and Uber Eats: confirm reuse rights before publication.",
        "**Toy universe** (Ana, Ben, Chen, 8 songs, 4 named dims) is hand-picked for teaching, not learned. The same cast is used across the book.",
    ]
    # Author-facing notes stay off the page: written to the build folder and reported in chat.
    rbk.write_review_notes(os.path.join(root, "build", "ch01", "review-notes.md"), 1, notes)
    pg.meta["glossary"] = [g[0] for g in gl]
    pg.meta["traps"] = ["Popularity as personalisation", "Multiplying a context mask", "Forgetting dislikes",
                        "One model for the whole app", "Brute-force scoring at scale", "Ties at the cut"]
    pg.meta["universe_changes"] = U["changelog"]
    xlsx_name = pg.filename.replace(".html", ".xlsx")
    build_xlsx(os.path.join(book_dir, xlsx_name), html_page=pg.filename)
    pg.companion = xlsx_name
    paths = pg.write(inline_copy_dir=preview_dir)
    print("wrote", *paths, sep="\n  ")


def build_xlsx(path, html_page=None):
    """Companion workbook: the same by-hand blocks as live formulas (Kimi3 layout)."""
    from rbk_xlsx import XBook
    _, ii, rw = verify()
    xb = XBook(BOOK, 1, "Recommendation Problem Formulation")
    xb.control("k", K, "How many items each list shows. Change it and the green picks move.")
    xb.control("ctx_min", 2, "90s playlist rule: an item is eligible if its 90s value is at least this.")
    xb.control("n_users", SC["users"], "Author's illustrative figure (chapter 1 text).", "0.0E+00")
    xb.control("n_items", SC["items"], "Author's illustrative figure (chapter 1 text).", "0.0E+00")
    xb.control("d", D_ASSUMED, "Assumed embedding width for the scale sketch (not from the source).")

    xb.section("The cast", "U: users × dims      V: items × dims",
               "Toy numbers with readable dims. Edit any blue cell and every block below recomputes.")
    Ub = xb.matrix("U", Um.tolist(), "user", un, dims, eq="U")
    xb.op(" ")
    Vb = xb.matrix("V", Vm.tolist(), "item", inames, dims, eq="V")

    xb.section("Scoring by similarity: one user, one song", "s(u,i) = u · v_i = Σ_d u_d · v_id",
               "Hold Ana fixed, take Rainy Window: multiply trait by trait, then add.")
    a = xb.ref_row(Ub, ana, "u_ana", eq="u (Ana)")
    xb.op("⊙")
    v = xb.ref_row(Vb, rw, "v_rw", eq="v (Rainy Window)", as_col=True)
    xb.op("→")
    prods = [x * y for x, y in zip(users[ana]["vec"], items[rw]["vec"])]
    pr = xb.hadamard(a, v, "prod", eq="u ⊙ v", expected=prods, hl={(0, 3)})
    xb.op("→")
    xb.rowsum(pr, "s_ana_rw", eq="s = Σ", expected=[int(S[ana][rw])], rows=["Ana"])

    xb.section("Every user against every song", "S = U Vᵀ      (each cell: one row of U · one column of Vᵀ)",
               "Green = inside each user's top-k. Change k in the controls to move the cut.")
    Uc = xb.linked(Ub, "U_link", eq="U (linked)")
    xb.op("×")
    VT = xb.transpose(Vb, eq="Vᵀ")
    xb.op("=")
    Sb = xb.matmul(Uc, VT, "S", eq="S = U Vᵀ", expected=S.tolist(), top_k="k")

    xb.section("Context filters, taste orders", "eligible(i) = [v_i,90s ≥ ctx_min];   rank among eligible by s(u,i)",
               "The mask decides which songs may appear. The user's scores decide their order.")
    m = xb.mask(Vb, dims.index("90s"), "ctx_min", "mask", eq="context mask c",
                expected=[1 if i in ctx90 else 0 for i in range(len(items))])
    for r in (ana, ben):
        xb.newline()
        exp = [(sum(1 for q in ctx90 if S[r][q] > S[r][j]) + 1) if j in ctx90 else None for j in range(len(items))]
        xb.ranks(Sb, f"rank_ctx_{r}", eq=f"rank under 90s context ({un[r]})", mask=m, row=r, top_k="k", expected=exp)
    xb.note("A multiplied mask would set ineligible songs to 0, and 0 outranks Grunge Days' −3. Filter, don't multiply.")

    xb.section("More like Rainy Window (item–item)", "sim(i, X) = v_i · v_X",
               "Same machinery, but the songs are scored against a song instead of a user. Rainy Window scores itself highest, so exclude it.")
    Vr = xb.linked(Vb, "V_link", eq="V (linked)")
    xb.op("×")
    v2 = xb.ref_row(Vb, rw, "v_rw2", eq="v_X (Rainy Window)", as_col=True)
    xb.op("=")
    sim = xb.matmul(Vr, v2, "sim", eq="sim = V v_X", expected=[[int(x)] for x in ii], cols=["sim"])

    xb.section("The cost of scoring everything", "pairs = n_users × n_items;   multiply-adds per request = n_items × d",
               "Scale figures are the author's illustrative numbers; d is an assumption. Edit them in the controls.")
    xb.scalar("users", "=n_users", "user", "0.0E+00")
    xb.op("×")
    xb.scalar("items", "=n_items", "item", "0.0E+00")
    xb.op("=")
    xb.scalar("user–item pairs", "=n_users*n_items", "score", "0.0E+00", expected=SC["users"] * SC["items"], width=4)
    xb.newline()
    xb.scalar("items", "=n_items", "item", "0.0E+00")
    xb.op("×")
    xb.scalar("d (assumed)", "=d", "param", "0")
    xb.op("=")
    xb.scalar("multiply-adds / request", "=n_items*d", "score", "0.0E+00", expected=SC["items"] * D_ASSUMED, width=4)
    xb.save(path, html_page)
    rep = xb.recalc_and_verify(path)
    print("xlsx:", {k: rep.get(k) for k in ("status", "total_formulas", "total_errors", "verified_cells", "mismatch_count", "mismatches")})
    assert rep.get("total_errors", 1) == 0 and rep["mismatch_count"] == 0, rep
    return path


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True)
    ap.add_argument("--preview-dir", default=None)
    a = ap.parse_args()
    build(a.root, a.preview_dir)
