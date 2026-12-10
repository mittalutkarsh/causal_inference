#!/usr/bin/env python3
"""Candidate "Go deeper" links for one topic from library/*/links.csv: alive links only, primary sources first.

    python .claude/skills/explainer-article-utkarsh/scripts/go_deeper.py xgboost "gradient boost" --max 8

Keywords match the anchor, URL or section (case ignored; any keyword). Alive = status 2xx or 3xx from `make links`.
Order: paper, code, docs, reference, video, article (assets never). Prints anchor, URL, category, source page.
You still write the one line on why each link matters; this only finds and ranks candidates.
"""
import csv, glob, sys
from pathlib import Path

ORDER = ["paper", "code", "docs", "reference", "video", "article"]
ROOT = Path(__file__).resolve().parents[4]


def alive(status): return status[:1] in ("2", "3")


def candidates(keywords, limit=8, root=ROOT):
    out, seen = [], set()
    for f in sorted(glob.glob(str(root / "library" / "*" / "links.csv"))):
        slug = Path(f).parent.name
        for r in csv.DictReader(open(f, encoding="utf-8")):
            hay = " ".join((r["anchor"], r["url"], r["section"], r["chapter"])).lower()
            if r["category"] in ORDER and alive(r["status"]) and r["url"] not in seen and any(k.lower() in hay for k in keywords):
                seen.add(r["url"]); out.append(dict(r, slug=slug))
    out.sort(key=lambda r: (ORDER.index(r["category"]), int(r["page"] or 0)))
    return out[:limit]


def main(argv):
    kws = [a for a in argv if not a.startswith("--")]
    lim = int(argv[argv.index("--max") + 1]) if "--max" in argv else 8
    if "--max" in argv: kws.remove(str(lim))
    if not kws: sys.exit(__doc__)
    rows = candidates(kws, lim)
    unchecked = sum(1 for f in glob.glob(str(ROOT / "library/*/links.csv"))
                    for r in csv.DictReader(open(f, encoding="utf-8")) if r["category"] != "asset" and not r["status"])
    for r in rows: print(f"- [{r['anchor']}]({r['url']}) · {r['category']} · {r['slug']} p{r['page']}")
    if not rows: print("no alive links match; run `make links SLUG=<slug>` if statuses are empty")
    if unchecked: print(f"({unchecked} links have no status yet and were skipped: run make links)")


if __name__ == "__main__":
    main(sys.argv[1:])
