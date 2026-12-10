#!/usr/bin/env python3
"""Before/after screenshots (and optional recordings) with Playwright.

Examples
  # before editing: dev server running on :3000
  python3 capture.py --base-url http://localhost:3000 --routes / /cart --tag before --out .verify/shots
  # after editing: same routes, same widths
  python3 capture.py --base-url http://localhost:3000 --routes / /cart --tag after  --out .verify/shots
  # a flow as a video: steps file is JSON [{"goto":"/cart"},{"click":"text=Apply"},{"fill":["#code","SAVE10"]},{"wait":800}]
  python3 capture.py --base-url http://localhost:3000 --steps flow.json --video --tag after --out .verify/shots
  # look at the finished report on a phone width
  python3 capture.py --file .verify/report.html --widths 390 --tag report --out .verify/review

Output names: <out>/<route-slug>-<width>-<tag>.png, so before and after pair up by name.
Prints a JSON list of the files written. Needs: pip install playwright && playwright install chromium
"""
import argparse, json, re, sys
from pathlib import Path


def slug(route):
    s = re.sub(r"[^a-zA-Z0-9]+", "-", route.strip("/")) or "home"
    return s.strip("-")[:60]


def run_steps(page, base, steps, shots, out, tag, width):
    for i, st in enumerate(steps, 1):
        if "goto" in st:
            page.goto(base.rstrip("/") + st["goto"], wait_until="networkidle")
        elif "click" in st:
            page.click(st["click"])
        elif "fill" in st:
            page.fill(st["fill"][0], st["fill"][1])
        elif "press" in st:
            page.keyboard.press(st["press"])
        elif "wait" in st:
            page.wait_for_timeout(int(st["wait"]))
        elif "wait_for" in st:
            page.wait_for_selector(st["wait_for"])
        if st.get("shot", True) and "wait" not in st:
            p = out / f"step{i:02d}-{width}-{tag}.png"
            page.screenshot(path=str(p), full_page=False)
            shots.append(str(p))


def main():
    ap = argparse.ArgumentParser()
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--base-url")
    src.add_argument("--file", help="local HTML file to screenshot (e.g. the report itself)")
    ap.add_argument("--routes", nargs="*", default=["/"])
    ap.add_argument("--steps", help="JSON file of interaction steps (see docstring)")
    ap.add_argument("--widths", nargs="*", type=int, default=[1280, 390])
    ap.add_argument("--tag", required=True, help="before | after | any label")
    ap.add_argument("--out", default=".verify/shots")
    ap.add_argument("--full-page", action="store_true", default=True)
    ap.add_argument("--wait-for", help="selector to wait for before each screenshot")
    ap.add_argument("--video", action="store_true", help="record a .webm per width (use with --steps)")
    a = ap.parse_args()

    from playwright.sync_api import sync_playwright
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    written, console_errors = [], []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for w in a.widths:
            h = 900 if w > 600 else 844
            kw = {"viewport": {"width": w, "height": h}}
            if a.video:
                kw["record_video_dir"] = str(out / f"video-{w}-{a.tag}")
                kw["record_video_size"] = {"width": w, "height": h}
            ctx = browser.new_context(**kw)
            page = ctx.new_page()
            page.on("console", lambda m: console_errors.append(m.text) if m.type == "error" else None)
            if a.file:
                page.goto(Path(a.file).resolve().as_uri(), wait_until="load")
                page.wait_for_timeout(600)
                pth = out / f"{slug(Path(a.file).stem)}-{w}-{a.tag}.png"
                page.screenshot(path=str(pth), full_page=True)
                written.append(str(pth))
            elif a.steps:
                run_steps(page, a.base_url, json.loads(Path(a.steps).read_text()), written, out, a.tag, w)
            else:
                for r in a.routes:
                    page.goto(a.base_url.rstrip("/") + r, wait_until="networkidle")
                    if a.wait_for:
                        page.wait_for_selector(a.wait_for)
                    pth = out / f"{slug(r)}-{w}-{a.tag}.png"
                    page.screenshot(path=str(pth), full_page=a.full_page)
                    written.append(str(pth))
            vid = page.video
            ctx.close()
            if a.video and vid:
                written.append(str(vid.path()))
        browser.close()
    print(json.dumps({"files": written, "console_errors": console_errors}, indent=2))


if __name__ == "__main__":
    sys.exit(main())
