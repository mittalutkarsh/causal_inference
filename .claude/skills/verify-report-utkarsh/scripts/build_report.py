#!/usr/bin/env python3
"""Build a Verification Report HTML page from report.json.

Usage:
  python3 build_report.py .verify/report.json --out .verify/report.html [--inline]

--inline base64-embeds images and videos so the HTML is a single portable file.
"""
import argparse, base64, html, json, mimetypes, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ASSETS = HERE.parent / "assets"
STATUSES = ("verified", "partial", "unverified", "failed")
KATEX = "https://cdnjs.cloudflare.com/ajax/libs/KaTeX/0.16.9"
FONTS = ("https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;600;700"
         "&family=Source+Serif+4:ital,wght@0,400;0,700;1,400&display=swap")

e = lambda s: html.escape(str(s if s is not None else ""), quote=True)


class Ctx:
    def __init__(self, base: Path, inline: bool):
        self.base, self.inline = base, inline

    def media(self, rel):
        p = (self.base / rel)
        if self.inline and p.exists():
            mt = mimetypes.guess_type(p.name)[0] or "application/octet-stream"
            return f"data:{mt};base64," + base64.b64encode(p.read_bytes()).decode()
        return rel


def contract(c):
    if not c:
        return ""
    tex = c.get("tex", "")
    plain = c.get("plain", "")
    raw = f'<span class="eq-raw" data-tex="{e(tex)}">{e(tex)}</span>' if tex else f'<span class="eq-raw-plain mono">{e(plain)}</span>'
    note = f'<span class="eq-note">{e(plain)}</span>' if (tex and plain) else ""
    return f'<div class="eq contract">{raw}{note}</div>'


def chip(status):
    return f'<span class="chip {e(status)}">{e(status)}</span>'


def fmt(v, decimals):
    if decimals is not None and isinstance(v, float):
        return f"{v:.{decimals}f}"
    return v


def mx_table(t):
    role = t.get("role", "plain")
    dec = t.get("decimals")
    cols, rows = t.get("cols", []), t.get("rows", [])
    hl = {tuple(x) for x in t.get("hl", [])}
    keycol = t.get("key_col", 0 if t.get("key") else None)
    head = "<tr>" + "".join(f"<th>{e(c)}</th>" for c in cols) + "</tr>" if cols else ""
    body = []
    for r, row in enumerate(rows):
        cells = []
        for c, v in enumerate(row):
            cls = []
            if (r, c) in hl:
                cls.append("hl")
            if keycol is not None and c == keycol:
                cls.append("key")
            cells.append(f'<td class="{" ".join(cls)}">{e(fmt(v, dec))}</td>')
        body.append("<tr>" + "".join(cells) + "</tr>")
    label = f'<figcaption>{e(t.get("label",""))}</figcaption>' if t.get("label") else ""
    return f'<figure class="bh-block">{label}<table class="mx {e(role)}">{head}{"".join(body)}</table></figure>'


def ev_rows(ev, ctx):
    parts = []
    for t in ev.get("tables", []):
        if "op" in t:
            parts.append(f'<span class="bh-op">{e(t["op"])}</span>')
        else:
            parts.append(mx_table({"decimals": ev.get("decimals"), **t}))
    rule = contract(ev["rule"]) if ev.get("rule") else ""
    note = f'<p class="bh-note">{e(ev["note"])}</p>' if ev.get("note") else ""
    return rule + f'<div class="bh-row">{"".join(parts)}</div>' + note


def ev_diff_rows(ev, ctx):
    cols = ev["cols"]
    key = ev.get("key", cols[0])
    ki = cols.index(key)
    before = {str(r[ki]): r for r in ev["before"]}
    after_rows = ev["after"]
    hl_new, hl_old = [], []
    for r, row in enumerate(after_rows):
        old = before.get(str(row[ki]))
        for c, v in enumerate(row):
            if c != ki and (old is None or str(old[c]) != str(v)):
                hl_new.append([r, c])
    after_keys = [str(r[ki]) for r in after_rows]
    old_rows = [before[k] for k in after_keys if k in before] + [r for k, r in before.items() if k not in after_keys]
    for r, row in enumerate(old_rows):
        k = str(row[ki])
        new = next((x for x in after_rows if str(x[ki]) == k), None)
        for c, v in enumerate(row):
            if c != ki and (new is None or str(new[c]) != str(v)):
                hl_old.append([r, c])
    t_old = {"label": ev.get("before_label", "before (old output)"), "role": "plain", "cols": cols, "rows": old_rows, "key": True, "key_col": ki, "decimals": ev.get("decimals")}
    t_new = {"label": ev.get("after_label", "after (new output)"), "role": "out", "cols": cols, "rows": after_rows, "hl": hl_new, "key": True, "key_col": ki, "decimals": ev.get("decimals")}
    old_html = _strike(mx_table(t_old), hl_old)
    n = len(hl_new)
    note = ev.get("note") or f"{n} changed cell{'s' if n != 1 else ''} highlighted; old values struck through."
    return (f'<div class="bh-row">{old_html}<span class="bh-op">→</span>{mx_table(t_new)}</div>'
            f'<p class="bh-note">{e(note)}</p>')


def ev_before_after(ev, ctx):
    w = f' · {e(ev["width"])}' if ev.get("width") else ""
    b, a = ctx.media(ev["before"]), ctx.media(ev["after"])
    return (f'<div class="ba"><figure class="before"><figcaption>before{w}</figcaption>'
            f'<a href="{e(b)}" target="_blank" rel="noopener"><img src="{e(b)}" alt="before: {e(ev.get("caption",""))}"></a></figure>'
            f'<figure class="after"><figcaption>after{w}</figcaption>'
            f'<a href="{e(a)}" target="_blank" rel="noopener"><img src="{e(a)}" alt="after: {e(ev.get("caption",""))}"></a></figure></div>')


def ev_terminal(ev, ctx):
    code = ev.get("exit")
    ex = ""
    if code is not None:
        ex = f'<div class="exit {"ok" if code == 0 else "bad"}">exit {e(code)}</div>'
    return f'<pre class="term"><span class="cmd">$ {e(ev["cmd"])}</span>\n{e(ev.get("output",""))}</pre>{ex}'


def ev_video(ev, ctx):
    poster = f' poster="{e(ctx.media(ev["poster"]))}"' if ev.get("poster") else ""
    return f'<video controls preload="metadata" src="{e(ctx.media(ev["src"]))}"{poster}></video>'


def ev_metric(ev, ctx):
    rows = []
    for m in ev["items"]:
        b, a = m.get("before"), m.get("after")
        cls = ""
        try:
            if m.get("better") in ("up", "down") and float(a) != float(b):
                up = float(a) > float(b)
                cls = "better" if up == (m["better"] == "up") else "worse"
        except (TypeError, ValueError):
            pass
        u = e(m.get("unit", ""))
        rows.append(f'<tr><td class="name">{e(m["name"])}</td><td>{e(b)}{u}</td><td class="{cls}">{e(a)}{u}</td></tr>')
    hb, ha = e(ev.get("before_label", "before")), e(ev.get("after_label", "after"))
    return f'<table class="metric"><tr><th>metric</th><th>{hb}</th><th>{ha}</th></tr>{"".join(rows)}</table>'


def ev_story(ev, ctx):
    frames = []
    for i, f in enumerate(ev["frames"], 1):
        pic = f'<img src="{e(ctx.media(f["img"]))}" alt="">' if f.get("img") else f.get("html", "")
        ask = f'<div class="askq"><b>Ask yourself:</b> {e(f["ask"])}</div>' if f.get("ask") else ""
        frames.append(f'<li class="frame"><div class="fno">step {i}/{len(ev["frames"])}</div>'
                      f'<div class="pic">{pic}</div><p>{e(f.get("text",""))}</p>{ask}</li>')
    return (f'<div class="story" tabindex="0"><div class="story-head"><span class="kind">See it</span>'
            f'<b>{e(ev.get("title",""))}</b><label><input type="checkbox" class="showall"> Show all steps</label></div>'
            f'<ol class="frames">{"".join(frames)}</ol>'
            f'<div class="story-nav"><button type="button" class="prev">Back</button><div class="dots"></div>'
            f'<button type="button" class="next">Next step</button></div></div>')


KINDS = {"before_after": ("Before / after", ev_before_after), "rows": ("By hand", ev_rows),
         "diff_rows": ("Same rows, old vs new", ev_diff_rows), "terminal": ("Ran it", ev_terminal),
         "video": ("Recording", ev_video), "metric": ("Metrics", ev_metric), "story": ("Step through", ev_story)}


def evidence(ev, ctx):
    kind = ev["kind"]
    label, fn = KINDS[kind]
    title = f'<span class="st">{e(ev["title"])}</span>' if ev.get("title") and kind != "story" else ""
    cap = f'<p class="cap">{e(ev["caption"])}</p>' if ev.get("caption") else ""
    return (f'<div class="ev ev-wide ev-{kind}"><div class="ev-head"><span class="kind">{label}</span>{title}</div>'
            f'{fn(ev, ctx)}{cap}</div>')


def files_table(files):
    if not files:
        return ""
    rows = "".join(f'<tr><td class="p">{e(f["path"])}</td><td class="d">{e(f.get("delta",""))}</td><td>{e(f.get("what",""))}</td></tr>' for f in files)
    return f'<h3>Files touched</h3><div class="scroll"><table class="files">{rows}</table></div>'


def build(m, ctx):
    changes = m.get("changes", [])
    counts = {s: sum(1 for c in changes if c.get("status") == s) for s in STATUSES}
    ndec = len(m.get("decisions", []))
    v = m.get("verdict", {})
    count_str = " · ".join(f"{counts[s]} {s}" for s in STATUSES if counts[s]) + f" · {ndec} decision{'s' if ndec != 1 else ''}"

    out = []
    out.append(f'<div class="vbar">{chip(v.get("status","unverified"))}<span class="line">{e(v.get("line",""))}</span>'
               f'<span class="counts">{e(count_str)}</span></div><main>')
    meta = " · ".join(x for x in [m.get("repo"), (m.get("branch", "") + (f' ← {m["base"]}' if m.get("base") else "")), m.get("date")] if x)
    out.append(f'<p class="meta">{e(meta)}</p><h1>{e(m.get("title","Verification report"))}</h1>')
    out.append(f'<h3>The ask</h3><div class="ask-box">{e(m.get("ask",""))}</div>')
    out.append('<section id="contract"><h2>What is now true</h2>' + contract(m.get("contract")))
    if m.get("flow"):
        boxes = '<span class="arr">→</span>'.join(f'<span class="box {e(b.get("status","unverified"))}">{e(b["label"])}</span>' for b in m["flow"])
        out.append(f'<h3>Change map</h3><div class="flow">{boxes}</div><p class="cap">Box colour = status of that part.</p>')
    out.append("</section>")

    for i, c in enumerate(changes, 1):
        out.append(f'<section id="{e(c.get("id", f"c{i}"))}" class="change"><div class="sec-head"><h2>{i}. {e(c["title"])}</h2>{chip(c.get("status","unverified"))}</div>')
        out.append(contract(c.get("contract")))
        if c.get("idea"):
            out.append(f'<p class="idea">{e(c["idea"])}</p>')
        out.extend(evidence(ev, ctx) for ev in c.get("evidence", []))
        out.append(files_table(c.get("files")))
        out.append("</section>")

    out.append('<section id="decisions"><h2>Needs your decision</h2>')
    if m.get("decisions"):
        for d in m["decisions"]:
            opts = "".join(f'<li class="{"rec" if o["label"] == d.get("recommend") else ""}"><b>{e(o["label"])}</b>: {e(o.get("tradeoff",""))}'
                           f'{" ← recommended" if o["label"] == d.get("recommend") else ""}</li>' for o in d.get("options", []))
            out.append(f'<div class="decision"><div class="q">{e(d["question"])}</div><ul>{opts}</ul><div class="why">{e(d.get("why",""))}</div></div>')
    else:
        out.append('<p class="empty">Nothing needs your decision.</p>')
    out.append("</section>")

    out.append('<section id="unverified"><h2>Not verified</h2>')
    out.append('<ul class="unv">' + "".join(f"<li>{e(x)}</li>" for x in m.get("unverified", [])) + "</ul>"
               if m.get("unverified") else '<p class="empty">Everything above is backed by the evidence shown.</p>')
    out.append("</section>")
    if m.get("not_done"):
        out.append('<section id="not-done"><h2>Not done</h2><ul class="unv">' + "".join(f"<li>{e(x)}</li>" for x in m["not_done"]) + "</ul></section>")

    tb = m.get("teach_back")
    if tb:
        names = {"correct": "✓ correct", "partly": "◐ partly right", "misunderstood": "✗ misunderstood", "missing": "+ missing"}
        rows = "".join(f'<tr><td>{e(x.get("claim") or "—")}</td><td class="tbv">{e(names.get(x["verdict"], x["verdict"]))}</td>'
                       f'<td>{e(x.get("actually",""))}</td><td class="ev">{e(x.get("evidence",""))}</td></tr>' for x in tb["claims"])
        out.append(f'<section id="teach-back"><h2>Check your understanding</h2><div class="ask-box">{e(tb.get("explanation",""))}</div>'
                   f'<div class="scroll"><table class="tb"><tr><th>Your claim</th><th>Verdict</th><th>What the code does</th><th>Evidence</th></tr>{rows}</table></div>'
                   f'<p class="idea">{e(tb.get("verdict",""))}</p></section>')
    out.append("</main>")
    return "".join(out)


def render(m, ctx):
    css = (ASSETS / "report.css").read_text()
    js = (ASSETS / "report.js").read_text()
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(m.get("title","Verification report"))}</title>
<link rel="stylesheet" href="{FONTS}">
<link rel="stylesheet" href="{KATEX}/katex.min.css">
<script defer src="{KATEX}/katex.min.js"></script>
<style>{css}</style></head><body>{build(m, ctx)}<script>{js}</script></body></html>"""


def _strike(table_html, cells):
    """Add class 'old' (struck through) to the given [row, col] cells of an mx table."""
    if not cells:
        return table_html
    import re
    want = {tuple(x) for x in cells}
    rows = re.split(r"(?=<tr>)", table_html)
    out, r = [], -1
    for chunk in rows:
        if chunk.startswith("<tr>") and "<td" in chunk:
            r += 1
            c = -1
            def sub(mo):
                nonlocal c
                c += 1
                cls = mo.group(1)
                if (r, c) in want:
                    cls = (cls + " old").strip()
                return f'<td class="{cls}">'
            chunk = re.sub(r'<td class="([^"]*)">', sub, chunk)
        out.append(chunk)
    return "".join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("manifest")
    ap.add_argument("--out", default=None)
    ap.add_argument("--inline", action="store_true")
    a = ap.parse_args()
    mp = Path(a.manifest)
    m = json.loads(mp.read_text())
    out = Path(a.out) if a.out else mp.with_suffix(".html")
    out.write_text(render(m, Ctx(mp.parent, a.inline)))
    print(f"wrote {out} ({out.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    sys.exit(main())
