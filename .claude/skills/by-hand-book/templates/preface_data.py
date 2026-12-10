"""Preface source. [[ch:N]] becomes a link to chapter N on the site and plain 'Chapter N' in print and Kindle.
Blocks in SECTIONS, REQUIREMENTS and DATASETS may be strings, {"note": text}, {"code": text} or {"files": [(name, what)]}."""

INTRO = [
    "One paragraph on what the subject is and why it matters.",
    "One paragraph on what this book covers, naming the main topics.",
    "One sentence on the book's method: every idea by hand on small numbers, then in practice.",
]

SECTIONS = [
    ("Explained by Hand, Then Applied", [
        "How the book teaches: governing equation first, See it stories, By hand blocks, one running cast reused in every chapter ([[ch:1]]).",
        "Toy numbers illustrate the methods; reported results from studies are labelled as reported.",
    ]),
    ("Prerequisites", ["What the reader should already know."]),
]

STRUCTURE_INTRO = "The book is divided into N parts, shown in Figure P-1. Read the chapters in order the first time."

# (title "Part I: Name", chapter range "a–b", the question the part answers, [paragraphs introducing each chapter])
PARTS = [
    ("Part I: First Part", "1–2", "What question does this part answer?", ["[[ch:1]] introduces ... [[ch:2]] builds ..."]),
]
PART_SHORT_Q = {}          # optional shorter questions for Figure P-1, keyed by part number

REQUIREMENTS = []          # optional: hardware/software text, notes, code and {"files": [...]} blocks
DATASETS = []              # optional: datasets and accounts

CLOSING = ["A set of frequently asked questions at the end of the book gathers the practical questions, in the order of the chapters."]
COMPANION = "The companion site has an interactive edition of every chapter, with the workbooks."
