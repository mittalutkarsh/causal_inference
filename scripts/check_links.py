#!/usr/bin/env python3
"""Check every non-asset link in library/<slug>/links.csv and record its HTTP status.

    python scripts/check_links.py <slug> [--delay 1] [--timeout 10]

Uses curl (it trusts the system keychain, so it works behind a TLS-inspecting proxy).
HEAD first; sites that refuse HEAD (403/405/501) get a 1-byte GET. Writes `status` and
`checked` back into links.csv, prints the dead links, and always exits 0: a dead
reference link is information, not a build failure.
"""
import csv, datetime, re, subprocess, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
UA = "Mozilla/5.0 (compatible; link-checker)"  # generic: no name or contact details


def probe(url, timeout):
    def curl(*extra):
        r = subprocess.run(["curl", "-s", "-o", "/dev/null", "-w", "%{http_code}", "-L", "--max-redirs", "5",
                            "-m", str(timeout), "-A", UA, *extra, url], capture_output=True, text=True)
        return r.stdout.strip() if r.stdout.strip() not in ("", "000") else f"error (curl {r.returncode})"
    code = curl("-I")
    if code in ("403", "405", "501") or code.startswith("error"):
        code = curl("-r", "0-0")
    return code


def dead(status): return not status.startswith(("2", "3"))  # 206 from the ranged GET counts as alive


def mark(status):
    """The tag links.md shows after a link: nothing when alive or unchecked."""
    if not status or not dead(status): return ""
    return f" · **blocked ({status})**" if status in ("401", "403", "429") else f" · **dead ({status})**"


def mark_md(md, status):
    """Re-tag every `- [anchor](url)` line of links.md from {url: status}; idempotent."""
    out = []
    for line in md.splitlines():
        m = re.match(r"- \[.*?\]\((\S+?)\)", line)
        if m:
            line = re.sub(r" · \*\*(dead|blocked) \(.*\)\*\*$", "", line) + mark(status.get(m.group(1), ""))
        out.append(line)
    return "\n".join(out) + ("\n" if md.endswith("\n") else "")


def main():
    args = sys.argv[1:]
    if not args or args[0].startswith("-"): sys.exit("usage: check_links.py <slug> [--delay 1] [--timeout 10]")
    slug = args[0]
    opt = dict(zip(args[1::2], args[2::2]))
    delay, timeout = float(opt.get("--delay", 1)), int(opt.get("--timeout", 10))
    path = ROOT / "library" / slug / "links.csv"
    if not path.exists(): sys.exit(f"{path} not found: run 'make library SRC=<file> SLUG={slug}' first")
    rows = list(csv.DictReader(path.open(encoding="utf-8")))
    fields = list(rows[0].keys()) if rows else []
    todo = [r for r in rows if r["category"] != "asset"]
    print(f"checking {len(todo)} links ({len(rows) - len(todo)} assets skipped), {delay}s apart, {timeout}s timeout")
    for i, r in enumerate(todo, 1):
        r["status"] = probe(r["url"], timeout)
        r["checked"] = datetime.date.today().isoformat()
        if i % 25 == 0: print(f"  {i}/{len(todo)}", flush=True)
        time.sleep(delay)
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields); w.writeheader(); w.writerows(rows)
    md = path.with_name("links.md")
    if md.exists(): md.write_text(mark_md(md.read_text(encoding="utf-8"), {r["url"]: r["status"] for r in rows}), encoding="utf-8")
    blocked = [r for r in todo if r["status"] in ("401", "403", "429")]  # bot walls: the page may well be alive
    bad = [r for r in todo if dead(r["status"]) and r not in blocked]
    counts = {}
    for r in todo: counts[r["status"]] = counts.get(r["status"], 0) + 1
    print("status counts:", dict(sorted(counts.items())))
    print(f"{len(bad)} dead or unreachable:" if bad else "no dead links")
    for r in bad: print(f"  {r['status']:>16}  p{r['page']:<3} {r['url']}")
    if blocked: print(f"{len(blocked)} refused the checker (401/403/429; open these by hand):")
    for r in blocked: print(f"  {r['status']:>16}  p{r['page']:<3} {r['url']}")
    print(f"-> {path.relative_to(ROOT)} and links.md (dead and blocked links tagged)")


def selftest():
    md = "x\n- [a](https://a.org) · page 1 · S\n- [b](https://b.org) · page 2 · S\n- [c](https://c.org) · page 3 · S\n- [d](https://d.org) · page 4 · S"
    st = {"https://a.org": "404", "https://b.org": "403", "https://c.org": "200", "https://d.org": "error (curl 6)"}
    once = mark_md(md, st)
    assert once.splitlines()[1].endswith("**dead (404)**") and once.splitlines()[2].endswith("**blocked (403)**")
    assert once.splitlines()[4].endswith("**dead (error (curl 6))**")
    assert once.splitlines()[3].endswith("· S") and mark_md(once, st) == once                 # alive untagged; idempotent
    assert mark_md(md + "\n", st).endswith("\n") and not once.endswith("\n")
    assert mark_md(once, {"https://a.org": "200"}).splitlines()[1].endswith("· S")            # fixed link loses its tag
    print("check_links selftest: ok")


if __name__ == "__main__":
    selftest() if sys.argv[1:] == ["--selftest"] else main()
