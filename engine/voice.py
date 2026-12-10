"""Sentence-level voice lint for the Medium import pages (rules adapted from ScholarForge's manuscript style §1A/§8C).

Checks what a pattern can check: sentence length (median band, no run-ons), filler openers, intensifier rates
and caption length. Tone, paragraph pattern and calibrated verbs stay with the writer (CLAUDE.md, Voice)."""
import re, statistics, sys

BAND = (11, 24)          # median words per sentence; Medium explainers run a little shorter than papers (20-24)
LONG = 40                # split longer sentences at the "which", "while" or "so that" clause
CAPTION_WORDS = 80
FILLER = [r"^Importantly,", r"^Interestingly,", r"^Notably,", r"^Crucially,", r"^It is worth noting", r"^Needless to say",
          r"^In summary,", r"^Ultimately,", r"\bdelve", r"\bcrucial role\b", r"\bin the realm of\b"]
RATES = {"significantly": 0.6, "novel": 0.3, "very": 1.5, "really": 0.6, "simply": 1.0}   # max per 1,000 words


BANNED = [r"\bby[- ]hand\b"]   # the author's rule: never in reader-facing text

def banned(paths):
    """Banned phrases in the visible text of every page and Medium file (image paths, URLs and code names excluded)."""
    from bs4 import BeautifulSoup
    bad = []
    for path in paths:
        raw = open(path, encoding="utf-8").read()
        if path.endswith(".html"):
            soup = BeautifulSoup(raw, "html.parser")
            for e in soup.select("script, style"): e.decompose()
            raw = soup.get_text(" ") + " " + " ".join(v for t in soup.find_all(True) for k, v in t.attrs.items() if k in ("alt", "aria-label", "title", "content") and isinstance(v, str))
        else: raw = re.sub(r"\]\([^)]*\)|https?://\S+", " ", raw)
        bad += [f"{path}: banned phrase {m.group(0)!r}" for p in BANNED for m in [re.search(p, raw, re.I)] if m]
    return bad


def texts(path):
    from bs4 import BeautifulSoup
    soup = BeautifulSoup(open(path, encoding="utf-8").read(), "html.parser")
    for e in soup.select("script, style, nav, table, pre, code, .katex"): e.decompose()
    prose = [re.sub(r"\s+", " ", p.get_text(" ")).strip() for p in soup.select("p, li")]
    caps = [re.sub(r"\s+", " ", c.get_text(" ")).strip() for c in soup.select("figcaption")]
    return [p for p in prose if len(p.split()) >= 4 and not p.startswith(("Go deeper", "Credit"))], caps   # citation lists are not prose


def sentences(paras):
    out = []
    for p in paras:
        p = re.sub(r"\b(e\.g|i\.e|vs|cf|approx)\.", r"\1", p)          # abbreviations are not sentence ends
        out += [s.strip() for s in re.split(r"(?<=[.!?])\s+(?=[^a-z\s])", p) if len(s.split()) >= 3]
    return out


def lint(pages):
    fails, report = [], {}
    for path in pages:
        paras, caps = texts(path); sents = sentences(paras)
        if not sents: continue
        lens = [len(s.split()) for s in sents]; words = sum(lens); med = statistics.median(lens)
        report[path] = dict(sentences=len(sents), median=med, longest=max(lens))
        if not BAND[0] <= med <= BAND[1]: fails.append(f"{path}: median sentence {med:g} words, outside {BAND[0]}-{BAND[1]}")
        fails += [f"{path}: {n}-word sentence, split it: {s[:90]}…" for s, n in zip(sents, lens) if n > LONG]
        for s in sents:
            for f in FILLER:
                if re.search(f, s, re.I if f.startswith(r"\b") else 0): fails.append(f"{path}: filler {f!r}: {s[:90]}")
        low = " ".join(sents).lower()
        for w, mx in RATES.items():
            n = len(re.findall(rf"\b{w}\b", low)); r = 1000 * n / max(words, 1)
            if r > mx and n > 1: fails.append(f"{path}: '{w}' {n}x ({r:.1f} per 1,000 words > {mx})")
        fails += [f"{path}: caption {len(c.split())} words > {CAPTION_WORDS}: {c[:70]}…" for c in caps if len(c.split()) > CAPTION_WORDS]
        print(f"{path}: {len(sents)} sentences, median {med:g} words, longest {max(lens)}")
    return fails, report


if __name__ == "__main__":
    f, _ = lint(sys.argv[1:]); print("\n".join(f)); sys.exit(1 if f else 0)
