#!/usr/bin/env python3
"""Chapter build template: copy to build/chNN/build_chNN.py, set CH/SLUG, replace the toy numbers and sections.
Every number shown is computed here and asserted; the workbook mirrors the by-hand block with live formulas.
For a chapter with an author's .docx, run extract_docx.py first and skip write_content (see templates/README.md)."""
import argparse, json, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.environ.get("BOOK_SKILL")             # path to the skill's scripts folder
sys.path.insert(0, SKILL); sys.path.insert(0, HERE)
import rbk
from rbk import frame, mat
import chapter_text as T                          # rename to chNN_text after copying

CH, SLUG = 1, "matrices-act-on-vectors"
A = [[2, 1], [0, 3]]; X = [1, 2]                  # toy numbers: small integers, checkable by hand (move into universe.json)


def verify():
    y = (np.array(A) @ np.array(X)).tolist()
    assert y == [4, 6], y                         # pin every number the page shows
    print("y =", y)
    return dict(y=y)


def build(root, preview_dir=None):
    book = json.load(open(os.path.join(root, "book", "book.json")))["title"]
    cpath = os.path.join(root, "build", f"ch{CH:02d}", "content.json"); T.write_content(cpath, CH)
    D = verify(); c = rbk.Content(cpath); book_dir = os.path.join(root, "book")
    pg = rbk.Page(book, CH, SLUG, c.get("b01")["text"], book_dir, title_src="b01")
    pg.intro(rbk.outcomes(["Read a matrix as a rule that mixes the entries of a vector.", "Compute a matrix-vector product by hand, row by row."]))
    secs = [b for b in c.blocks if b["type"] == "heading" and b["level"] == 4]
    body = lambda h: [b for b in c.blocks[c.blocks.index(h) + 1:] if b["type"] != "heading"][:len([s for s in T.SECTIONS if s[0] == h["text"]][0][1])]

    h = secs[0]
    st = rbk.story("story-mix", "A rule for mixing", [
        frame(rbk.pattern_table(["input", "value"], [["x₁", X[0]], ["x₂", X[1]]]), "Start with a vector of two numbers."),
        frame(rbk.pattern_table(["output", "mix"], [["y₁", "2·x₁ + 1·x₂"], ["y₂", "0·x₁ + 3·x₂"]]), "Each output mixes the inputs with one row's weights."),
        frame(rbk.wrong("multiply entry by entry", "That ignores the mixing: each output uses every input."), "A matrix mixes inputs; scaling each entry alone is a special case.", ask="Which entry of A controls how much x₂ reaches y₁?"),
    ])
    pg.section("s-mix", h["text"], rbk.equation(r"\mathbf y=A\mathbf x", "A matrix $A$ maps an input vector $\\mathbf x$ to an output $\\mathbf y$."),
               rbk.idea("A matrix is a rule that mixes inputs into outputs."), rbk.orig(body(h)), st, src_heading=h)

    h = secs[1]
    Am = mat("bh-A", A, "param", ["row 1", "row 2"], ["x₁", "x₂"], "A")
    Xm = mat("bh-x", [[v] for v in X], "user", ["x₁", "x₂"], ["x"], "x")
    Ym = rbk.matmul(Am, Xm, "bh-y", eq="y = A x", cols=["y"], top={(1, 0)})
    bh = rbk.by_hand("bh-product", "A matrix-vector product by hand", [[Am, "×", Xm, "=", Ym]], note="Row 1: 2·1 + 1·2 = 4. Row 2: 0·1 + 3·2 = 6.")
    pg.section("s-rows", h["text"], rbk.equation(r"y_i=\sum_j A_{ij}x_j", "Each output is a dot product of one row with the input."),
               rbk.idea("Multiply matching entries, then add: once per row."), rbk.orig(body(h)), bh,
               rbk.try_it("Change x to [2, 0]. What is y?", "Row 1: 2·2 + 1·0 = 4. Row 2: 0·2 + 3·0 = 0. So y = [4, 0]."), src_heading=h)

    traps = [("Entry-wise product", "multiply A and x entry by entry", "Shapes look compatible.", "Each output must mix every input.")]
    pg.end_matter("s-traps", "Traps", rbk.traps(traps))
    pg.end_matter("s-cheat", "Cheat sheet", rbk.cheat_sheet([("Apply a matrix", "One dot product per row")]))
    gl = [("Matrix", "A rectangular array of numbers that maps vectors to vectors."), ("Dot product", "The sum of products of matching entries.")]
    pg.end_matter("s-gloss", "Glossary", rbk.glossary(gl))
    rbk.write_review_notes(os.path.join(root, "build", f"ch{CH:02d}", "review-notes.md"), CH, ["**Toy values:** A and x are hand-picked."])
    pg.meta["glossary"] = [g[0] for g in gl]; pg.meta["traps"] = [t[0] for t in traps]
    xname = pg.filename.replace(".html", ".xlsx"); build_xlsx(os.path.join(book_dir, xname), D, book, pg.filename); pg.companion = xname
    print("wrote", *pg.write(inline_copy_dir=preview_dir), sep="\n  ")


def build_xlsx(path, D, book, html_page):
    from rbk_xlsx import XBook
    xb = XBook(book, CH, T.TITLE); ws = xb.ws
    xb.section("Matrix-vector product", "y = A x", "Edit A or x; y updates.")
    Ab = xb.matrix("A", A, "param", ["row 1", "row 2"], ["x1", "x2"], eq="A")
    xb.op("×")
    Xb = xb.matrix("x", [[v] for v in X], "user", ["x1", "x2"], ["x"], eq="x")
    xb.op("=")
    Yb = xb.matrix("y", [[0], [0]], "score", ["y1", "y2"], ["y"], eq="y")
    for i in range(2):
        r = Yb.ref(i, 0); ws[r] = f"={Ab.ref(i, 0)}*{Xb.ref(0, 0)}+{Ab.ref(i, 1)}*{Xb.ref(1, 0)}"
        xb._style(ws[r], "score", False, "0"); xb.expected[r] = D["y"][i]
    xb.save(path, html_page)
    rep = xb.recalc_and_verify(path)
    print("xlsx:", {k: rep.get(k) for k in ("status", "total_formulas", "total_errors", "mismatch_count")})
    assert rep.get("total_errors", 1) == 0 and rep["mismatch_count"] == 0, rep


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--root", required=True); ap.add_argument("--preview-dir", default=None)
    a = ap.parse_args(); build(os.path.abspath(a.root), a.preview_dir)
