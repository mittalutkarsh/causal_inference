#!/usr/bin/env python3
"""Audit a verification report. Exit code 1 if any check FAILs.

Usage: python3 audit_report.py .verify/report.json [.verify/report.html]
"""
import json, re, sys
from pathlib import Path

# Claims that must be backed by evidence in the same change section.
CLAIM_WORDS = re.compile(r"\b(works|working|fixed|resolved|handles|verified|passes|no regressions?|should be fine|robust)\b", re.I)
EVIDENCE_KINDS = {"before_after", "rows", "diff_rows", "terminal", "video", "metric", "story"}
STATUS = {"verified", "partial", "unverified", "failed"}

results = []


def check(name, ok, detail=""):
    results.append((name, ok, detail))


def main():
    mp = Path(sys.argv[1])
    m = json.loads(mp.read_text())
    base = mp.parent
    changes = m.get("changes", [])

    check("verdict present", bool(m.get("verdict", {}).get("line")) and m["verdict"].get("status") in {"ready", "needs-decision", "blocked"},
          "verdict.status must be ready | needs-decision | blocked, with a line")
    check("ask is recorded", bool(m.get("ask", "").strip()))
    check("overall contract first", bool(m.get("contract", {}).get("tex") or m.get("contract", {}).get("plain")))
    check("at least one change", len(changes) > 0)

    no_contract = [c.get("title") for c in changes if not (c.get("contract", {}).get("tex") or c.get("contract", {}).get("plain"))]
    check("every change opens with a contract", not no_contract, ", ".join(map(str, no_contract)))

    no_ev = [c.get("title") for c in changes if not any(ev.get("kind") in EVIDENCE_KINDS for ev in c.get("evidence", []))]
    check("every change has evidence", not no_ev, ", ".join(map(str, no_ev)))

    bad_status = [c.get("title") for c in changes if c.get("status") not in STATUS]
    check("every change has a status", not bad_status, ", ".join(map(str, bad_status)))

    over = [c.get("title") for c in changes
            if c.get("status") == "verified" and all(ev.get("kind") in {"story"} for ev in c.get("evidence", []))]
    check("'verified' backed by more than a story", not over, ", ".join(map(str, over)))

    # Adjective claims in prose fields of a change without strong evidence
    weak = []
    for c in changes:
        prose = " ".join([c.get("idea", "")] + [ev.get("caption", "") for ev in c.get("evidence", [])])
        strong = any(ev.get("kind") in EVIDENCE_KINDS - {"story"} for ev in c.get("evidence", []))
        if CLAIM_WORDS.search(prose) and not strong:
            weak.append(c.get("title"))
    check("no 'works/fixed' claims without hard evidence", not weak, ", ".join(map(str, weak)))

    missing = []
    for c in changes:
        for ev in c.get("evidence", []):
            paths = [ev.get(k) for k in ("before", "after", "src", "poster") if isinstance(ev.get(k), str)]
            paths += [f.get("img") for f in ev.get("frames", []) if f.get("img")]
            missing += [p for p in paths if not (base / p).exists()]
    check("all media files exist", not missing, ", ".join(missing[:5]))

    ba_bad = []
    for c in changes:
        for ev in c.get("evidence", []):
            if ev.get("kind") == "before_after":
                b, a = Path(ev["before"]).name, Path(ev["after"]).name
                if b.replace("before", "") != a.replace("after", ""):
                    ba_bad.append(f"{b} vs {a}")
    check("before/after pairs are the same screen (by filename)", not ba_bad, "; ".join(ba_bad))

    rows_bad = []
    for c in changes:
        for ev in c.get("evidence", []):
            if ev.get("kind") == "rows":
                for t in ev.get("tables", []):
                    if "rows" in t and (len(t["rows"]) > 8 or any(len(r) > 8 for r in t["rows"])):
                        rows_bad.append(f'{c.get("title")}: {t.get("label")}')
                    if "rows" in t and t.get("cols") and any(len(r) != len(t["cols"]) for r in t["rows"]):
                        rows_bad.append(f'{c.get("title")}: {t.get("label")} (row/col mismatch)')
    check("by-hand tables small and well-formed (≤8×8)", not rows_bad, "; ".join(rows_bad))

    for d in m.get("decisions", []):
        if not d.get("recommend") or d["recommend"] not in [o["label"] for o in d.get("options", [])]:
            check("decisions have a recommended option", False, d.get("question", ""))
            break
    else:
        check("decisions have a recommended option", True)

    check("'Not verified' section filled or justified", "unverified" in m,
          "add 'unverified': [...] (an empty list means you claim everything is proven)")

    if m.get("verdict", {}).get("status") == "ready" and m.get("decisions"):
        check("verdict consistent with open decisions", False, "status is 'ready' but decisions are open")
    else:
        check("verdict consistent with open decisions", True)

    if len(sys.argv) > 2:
        h = Path(sys.argv[2]).read_text()
        bad_js = [w for w in ("localStorage", "sessionStorage", "alert(", "confirm(") if w in h]
        check("html: no browser storage or modal dialogs", not bad_js, ", ".join(bad_js))
        n_sec, n_eq = h.count('class="change"'), len(re.findall(r'class="change"><div class="sec-head">.*?</div><div class="eq contract">', h))
        check("html: every change section's first block is the contract", n_sec == n_eq, f"{n_eq}/{n_sec}")

    width = max(len(r[0]) for r in results)
    fails = 0
    for name, ok, detail in results:
        fails += (not ok)
        print(f'{"PASS" if ok else "FAIL"}  {name.ljust(width)}  {detail if not ok else ""}')
    print(f"\n{len(results) - fails}/{len(results)} checks passed")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
