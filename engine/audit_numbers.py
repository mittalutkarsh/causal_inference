"""Every number in the prose must come from data.V, the cast, or a short whitelist of structural numbers."""
import re
num = re.compile(r"(?<![\w.])−?\d[\d,]*(?:\.\d+)?")

def main(files):
    import data, meta
    allowed = set()
    def add(s):
        for m in num.findall(str(s)): allowed.add(m.replace("−", "-").replace(",", ""))
    for v in data.V.values(): add(v)
    for arr in meta.AUDIT_ARRAYS: add(" ".join(f"{t:g}" for t in arr))
    # structural: part/section numbers and small counts; the article adds quoted constants and years
    for k in range(0, 21): allowed.add(str(k))
    for s in meta.AUDIT_ALLOW: add(s)
    bad = {}
    for f in files:
        t = open(f).read()
        t = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", t); t = re.sub(r"\(https?://[^)]*\)", "", t)
        t = re.sub(r"\b(fig|eq)-p\d+-[\w-]+", "", t); t = re.sub(r"part-\d+", "", t); t = re.sub(r"Figure \d+(?:\.\d+)?", "", t); t = re.sub(r"\(0, ?1\)|\(1, ?0\)", "", t)   # unit basis vectors, with or without the space
        for m in num.findall(t):
            k = m.replace("−", "-").replace(",", "")
            if k not in allowed and k.lstrip("-") not in allowed: bad.setdefault(f, set()).add(m)
    for f, s in bad.items(): print(f, sorted(s))
    n = sum(len(s) for s in bad.values()); print("UNTRACED:", n)
    return n
