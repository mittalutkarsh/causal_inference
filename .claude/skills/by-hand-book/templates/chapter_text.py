"""Chapter text for a chapter written for the book (no author source). Copy to build/chNN/chNN_text.py and edit.
Each section: (heading, [paragraphs]). Terse, explicit, concrete numbers; lint with lint_text.py --all."""
import json, html

TITLE = "Matrices Act on Vectors"
SECTIONS = [
    ("A matrix is a rule for mixing", [
        "A matrix takes a vector and returns a new vector. Each output number mixes the inputs with the weights in one row.",
        "With two inputs and two outputs, the whole rule fits in four numbers, small enough to check with a pencil.",
    ]),
    ("Row by row", [
        "Each output entry is the dot product of one row with the input vector: multiply matching entries, then add.",
    ]),
]


def write_content(path, chapter):
    blocks = [{"type": "heading", "level": 3, "text": TITLE, "html": html.escape(TITLE)}]
    for head, paras in SECTIONS:
        blocks.append({"type": "heading", "level": 4, "text": head, "html": html.escape(head)})
        blocks += [{"type": "para", "text": p, "html": html.escape(p, quote=False)} for p in paras]
    for i, b in enumerate(blocks, 1): b["id"] = f"b{i:02d}"
    c = {"chapter": chapter, "source": "written for the book", "title": TITLE, "words": sum(len(b["text"].split()) for b in blocks), "blocks": blocks}
    json.dump(c, open(path, "w"), indent=1, ensure_ascii=False)
