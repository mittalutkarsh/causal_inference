#!/usr/bin/env python3
"""Check a one-page proposal: renders to PDF (exactly 1 page), then lints the JSON text.

Usage: python3 check_onepager.py proposal.json out.docx
Lint rules come from the ai-style-avoided skill plus publisher guidance (no disparaging competitors,
no promotional superlatives, no unfilled placeholders left unreported). Exit 1 on any FAIL.
"""
import json, os, re, subprocess, sys, tempfile
from pathlib import Path

HARD = ["delve", "tapestry", "landscape", "underscore", "testament", "pivotal", "vibrant", "intricate", "intricacies",
        "robust", "garner", "bolster", "meticulous", "showcase", "foster", "encompass"]
SOFT = ["align with", "crucial", "enduring", "enhance", "emphasizing", "highlighting", "interplay", "key", "valuable",
        "boasts", "additionally"]
PROMO = ["definitive", "battle-tested", "cutting-edge", "cutting edge", "state-of-the-art", "game-changer", "game changing",
         "world-class", "unparalleled", "unlock", "empower", "bridges this gap", "bridges the gap", "deep dive", "unpacks",
         "seamless", "mastery", "revolution", "comprehensive guide", "one-stop", "must-have", "ultimate"]
PHRASES = ["serves as", "stands as", "not just", "not only", "it's important to note", "in today's", "ever-evolving",
           "plays a crucial role", "a wide range of", "in conclusion"]
DISPARAGE = ["lacking", "lacks", "outdated", "legacy", "fails to", "weak", "shallow", "superficial", "fragmented",
             "disconnected", "black-box", "suffers"]


def texts(c):
    out = [("hook", c["hook"])]
    for s in c["sections"]:
        for t in s.get("paras", []): out.append((s["head"], t))
        for t in s.get("bullets", []): out.append((s["head"], t))
        for a, b in s.get("table", []): out.append((s["head"] + " (table)", b))
    return out


def main(jpath, docx):
    c = json.load(open(jpath))
    fails, warns = [], []
    # 1. render + page count
    with tempfile.TemporaryDirectory() as td:
        soffice = str(Path(__file__).resolve().parents[2] / "docx/scripts/office/soffice.py")  # repo copy of the docx skill
        cmd = [sys.executable, soffice] if os.path.exists(soffice) else ["soffice"]
        subprocess.run(cmd + ["--headless", "--convert-to", "pdf", "--outdir", td, docx], capture_output=True)
        pdf = os.path.join(td, os.path.splitext(os.path.basename(docx))[0] + ".pdf")
        info = subprocess.run(["pdfinfo", pdf], capture_output=True, text=True).stdout
        pages = int(re.search(r"Pages:\s+(\d+)", info).group(1)) if "Pages" in info else -1
        png = os.path.splitext(docx)[0] + "-preview"
        subprocess.run(["pdftoppm", "-png", "-r", "80", "-singlefile", pdf, png])
    if pages != 1:
        fails.append(f"page count is {pages}, must be 1")
    # 2. lint
    words = 0
    for where, t in texts(c):
        low = t.lower(); words += len(t.split())
        for w in HARD:
            if re.search(rf"\b{w}\w*", low): fails.append(f"[{where}] AI word '{w}'")
        soft = [w for w in SOFT if re.search(rf"\b{w}\b", low)]
        if len(soft) >= 3: fails.append(f"[{where}] {len(soft)} soft AI words: {soft}")
        elif soft: warns.append(f"[{where}] soft AI word(s): {soft}")
        for w in PROMO + PHRASES:
            if w in low: fails.append(f"[{where}] promotional/formulaic phrase '{w}'")
        if t.count("—") > 1: fails.append(f"[{where}] {t.count('—')} em dashes (max 1)")
        if "table" in where:
            for w in DISPARAGE:
                if re.search(rf"\b{w}", low): fails.append(f"[{where}] disparages a competitor: '{w}'")
    for where, t in texts(c) + [("meta", " ".join(c["meta"]))]:
        for ph in re.findall(r"\[[^\]]+\]", t): warns.append(f"[{where}] placeholder to fill: {ph}")
    # 3. structure the publishers ask for
    heads = " ".join(s["head"].lower() for s in c["sections"])
    for need in ["after reading", "audience", "compet", "author", "why now", "status"]:
        if need not in heads: warns.append(f"missing section that publishers ask for: '{need}'")
    comps = next((s.get("table", []) for s in c["sections"] if "compet" in s["head"].lower()), [])
    if len(comps) < 3: fails.append(f"only {len(comps)} competing titles (O'Reilly asks for at least 3)")
    print(f"pages: {pages}   words: {words}   preview: {png}.png")
    for w in warns: print("WARN ", w)
    for f in fails: print("FAIL ", f)
    print("PASS" if not fails else f"{len(fails)} failure(s)")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2]))
