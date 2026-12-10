#!/usr/bin/env python3
"""Render a chapter page headlessly and produce review images.

Usage: python3 render_check.py book/ch01-x.html --out build/ch01/review
Writes: full-1280.png, full-390.png, story-<id>.png (all frames, 390px), report.json
Then LOOK at the PNGs (view tool) and fix what you see.
"""
import argparse, json, os, sys
from playwright.sync_api import sync_playwright


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("page")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    url = "file://" + os.path.abspath(a.page)
    rep = {"console_errors": [], "overflow_390": [], "stories": []}
    with sync_playwright() as pw:
        br = pw.chromium.launch()
        for width in (1280, 390):
            pg = br.new_page(viewport={"width": width, "height": 900})
            pg.on("console", lambda m: m.type == "error" and rep["console_errors"].append(m.text))
            pg.on("pageerror", lambda e: rep["console_errors"].append(str(e)))
            pg.route("**/*", lambda r: r.abort() if r.request.url.startswith("http") else r.continue_())  # offline: fonts/KaTeX fall back
            pg.goto(url)
            pg.wait_for_timeout(300)
            pg.screenshot(path=os.path.join(a.out, f"full-{width}.png"), full_page=True)
            if width == 390:
                rep["overflow_390"] = pg.evaluate("""() => Array.from(document.querySelectorAll('.bh-row,.frame .pic'))
                    .filter(e => e.scrollWidth > e.clientWidth + 2)
                    .map(e => (e.closest('[id]')||{}).id + ' ' + e.className + ' ' + e.scrollWidth + '>' + e.clientWidth)""")
                for sid in pg.evaluate("() => Array.from(document.querySelectorAll('.story')).map(s => s.id)"):
                    pg.evaluate(f"() => {{ const s=document.getElementById('{sid}'); s.querySelector('.showall').click(); }}")
                    el = pg.locator(f"#{sid}")
                    el.screenshot(path=os.path.join(a.out, f"story-{sid}.png"))
                    rep["stories"].append(sid)
            # interaction smoke test on the first story
            if width == 1280 and pg.locator(".story").count():
                s = pg.locator(".story").first
                s.locator(".next").click()
                on = s.locator(".frame.on").get_attribute("data-i")
                rep["next_button_advances"] = on == "2"
                s.focus(); pg.keyboard.press("ArrowLeft")
                rep["arrow_key_back"] = s.locator(".frame.on").get_attribute("data-i") == "1"
                vis = pg.locator(".bh td[data-src]")  # standalone by-hand blocks (story frames may be hidden)
                if vis.count():
                    vis.first.scroll_into_view_if_needed(); vis.first.hover()
                    rep["trace_lights_sources"] = pg.locator("td.src").count()
            pg.close()
        br.close()
    # the check blocks network on purpose (fonts/KaTeX); those failures are expected, not page bugs
    rep["blocked_cdn_requests"] = sum("ERR_FAILED" in e for e in rep["console_errors"])
    rep["console_errors"] = [e for e in rep["console_errors"] if "ERR_FAILED" not in e]
    rep["note"] = "overflow_390 lists rows that scroll sideways on a phone; that is allowed for wide matrices, clipping is not"
    with open(os.path.join(a.out, "report.json"), "w") as f:
        json.dump(rep, f, indent=1)
    print(json.dumps(rep, indent=1))
    return 1 if rep["console_errors"] else 0


if __name__ == "__main__":
    sys.exit(main())
