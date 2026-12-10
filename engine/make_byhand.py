"""Render every worked-example block as a GIF for the Medium import page: a trace (one frame per step) or a single text frame."""
import importlib, io, json, os, warnings
warnings.filterwarnings("ignore")
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image
from . import style as S
from .config import parts
from .alt import clean_alt
from . import trace
MONO = ["DejaVu Sans Mono", "DejaVu Sans"]

def main():
    os.makedirs("out/gifs", exist_ok=True); man = {}
    for i in parts():
        P = importlib.import_module(f"content_p{i}").PART
        for s in P["sections"]:
            if s.get("trace"):
                fid = f"byhand-p{i}-{s['n']}-{s['id']}"; size = trace.gif(s["trace"], f"out/gifs/{fid}.gif")
                man[fid] = dict(steps=len(s["trace"]["steps"]), size=size, bytes=os.path.getsize(f"out/gifs/{fid}.gif"), fs="trace",
                                alt=clean_alt(trace.alt(s["trace"])))
                continue
            # layout is in px at the reference 100 dpi; saving at S.DPI scales it to gif.width
            lines = s["byhand"].split("\n"); longest = max(len(l) for l in lines)
            fs = min(21, 1240 / (longest * 0.62) * 72 / 100)          # fit the longest line in ~1240 px
            lh = fs * 100 / 72 * 1.55; H = int(len(lines) * lh + 84)
            fig = plt.figure(figsize=(14, H / 100), dpi=S.DPI); fig.patch.set_facecolor("#eef2f8")
            fig.text(0.026, 1 - 18/H, "Worked example", fontsize=15, color=S.MUTED, family=["Fira Sans", "DejaVu Sans"], fontweight="bold", va="top")
            for k, l in enumerate(lines):
                fig.text(0.026, 1 - (60 + k*lh)/H, l, fontsize=fs, family=MONO, color=S.INK, va="top")
            buf = io.BytesIO(); fig.savefig(buf, format="png", dpi=S.DPI, facecolor="#eef2f8"); plt.close(fig)
            im = Image.open(buf).convert("RGB")
            fid = f"byhand-p{i}-{s['n']}-{s['id']}"
            im.quantize(colors=32, method=Image.Quantize.MEDIANCUT).save(f"out/gifs/{fid}.gif", optimize=True)
            man[fid] = dict(lines=len(lines), size=im.size, bytes=os.path.getsize(f"out/gifs/{fid}.gif"), fs=round(fs, 1),
                            alt=clean_alt("Worked example: " + " ; ".join(l.strip() for l in lines)))
    json.dump(man, open("out/byhand.json", "w"), indent=1, ensure_ascii=False)
    print(len(man), "blocks;", "largest", max(v["bytes"] for v in man.values()), "bytes; font sizes", sorted({str(v["fs"]) for v in man.values()}))
