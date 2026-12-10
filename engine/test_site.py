import os, json
from playwright.sync_api import sync_playwright

def main():
  import meta
  EXPECT = meta.PANELS   # panel id -> strings its default output must contain (from data.V)
  D = os.path.abspath("out/site")
  first = sorted(f for f in os.listdir(D) if f.startswith("part-"))[0]
  res = {"errors": [], "panels_ok": 0, "panels_bad": [], "stories": 0, "story_fail": [], "hscroll": [], "ids": {}, "links_bad": []}
  with sync_playwright() as p:
      b = p.chromium.launch()
      for f in sorted(x for x in os.listdir(D) if x.endswith(".html")):
          for vw in (1280, 380):
              pg = b.new_page(viewport={"width": vw, "height": 900}); errs = []
              pg.on("pageerror", lambda e: errs.append(str(e))); pg.on("console", lambda m: errs.append(m.text) if m.type == "error" and "fonts" not in m.text and "net::" not in m.text else None)
              pg.goto(f"file://{D}/{f}"); pg.wait_for_timeout(400)
              res["errors"] += [f"{f}@{vw}: {e}" for e in errs]
              sw = pg.evaluate("document.documentElement.scrollWidth"); 
              if sw > vw + 1: res["hscroll"].append(f"{f}@{vw}: {sw}")
              if vw == 1280:
                  for pid, exp in EXPECT.items():
                      el = pg.query_selector(f"#{pid}-out")
                      if not el: continue
                      t = el.inner_text()
                      miss = [e for e in exp if e not in t]
                      if miss: res["panels_bad"].append(f"{pid}: missing {miss} in {t[:160]!r}")
                      else: res["panels_ok"] += 1
                  for st in pg.query_selector_all(".story"):
                      n = len(st.query_selector_all(".frame")); res["stories"] += 1
                      if n > 1:
                          st.query_selector(".next").click(); on = st.eval_on_selector_all(".frame", "els=>els.findIndex(e=>e.classList.contains('on'))")
                          st.focus(); pg.keyboard.press("ArrowRight"); on2 = st.eval_on_selector_all(".frame", "els=>els.findIndex(e=>e.classList.contains('on'))")
                          if on != 1 or on2 != 2 and n > 2: res["story_fail"].append(f"{f}: {on},{on2}")
                  for fg in pg.query_selector_all(".arch")[:1]:   # process stepper: Step lights a box, Back clears it
                      fg.query_selector(".astep").click(); n1 = len(fg.query_selector_all(".an.on")); fg.query_selector(".aback").click()
                      n0 = len(fg.query_selector_all(".an.on,.an.done")); res["steppers"] = res.get("steppers", 0) + 1
                      if not n1 or n0: res["errors"].append(f"{f}: process stepper (on after Step {n1}, lit after Back {n0})")
                  for td in pg.query_selector_all(".trace .frame.on td[data-src]")[:1]:   # hover trace lights its inputs
                      td.hover(); res["traces"] = res.get("traces", 0) + 1
                      if not pg.query_selector(".trace td.lit"): res["errors"].append(f"{f}: trace hover lit nothing")
                  ids = pg.evaluate("Array.from(document.querySelectorAll('[id]')).map(e=>e.id)")
                  dup = sorted({i for i in ids if ids.count(i) > 1}); res["ids"][f] = dict(n=len(ids), dup=dup)
                  for href in pg.evaluate("Array.from(document.querySelectorAll('a[href]')).map(a=>a.getAttribute('href'))"):
                      if href.startswith("http"): continue
                      fn, _, anc = href.partition("#"); fn = fn or f
                      if not os.path.exists(f"{D}/{fn}"): res["links_bad"].append(f"{f}->{href}"); continue
                      if anc and f'id="{anc}"' not in open(f"{D}/{fn}").read(): res["links_bad"].append(f"{f}->{href}")
                  # theme toggle + print
                  pg.click("#theme"); th = pg.evaluate("document.documentElement.getAttribute('data-theme')")
                  if th not in ("dark", "light"): res["errors"].append(f"{f}: theme toggle")
                  if f == first: pg.screenshot(path="out/review/page-desktop.png", full_page=False)
              elif f == getattr(meta, "PHONE_ANCHOR", (first, ""))[0]:
                  pg.goto(f"file://{D}/{f}#{getattr(meta, 'PHONE_ANCHOR', (first, ''))[1]}"); pg.wait_for_timeout(300); pg.screenshot(path="out/review/page-phone.png")
              pg.close()
      # sandboxed srcdoc iframe (optional: meta.SANDBOX = (page, panel id, expected string))
      if getattr(meta, "SANDBOX", None):
          sp, sid, sexp = meta.SANDBOX
          pg = b.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
          src = open(f"{D}/{sp}").read()
          pg.set_content('<iframe id="f" sandbox="allow-scripts" style="width:1200px;height:800px"></iframe>')
          pg.eval_on_selector("#f", "(el,s)=>{el.srcdoc=s}", src); pg.wait_for_timeout(1500)
          fr = pg.frames[1]; t = fr.inner_text(f"#{sid}-out"); res["sandbox"] = dict(errors=errs, ok=sexp in t)
      b.close()
  print(json.dumps(res, indent=1, ensure_ascii=False))
  bad = res["errors"] + res["panels_bad"] + res["story_fail"] + res["hscroll"] + res["links_bad"]
  bad += [f"{f}: duplicate ids {v['dup']}" for f, v in res["ids"].items() if v["dup"]]
  if "sandbox" in res and (res["sandbox"]["errors"] or not res["sandbox"]["ok"]): bad.append(f"sandbox: {res['sandbox']}")
  return bad
