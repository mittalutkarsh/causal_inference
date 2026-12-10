import os, importlib, json, time
from PIL import Image
from . import frames, arch
from .config import parts
from .alt import clean_alt

def main(mods=None):
    os.makedirs("out/gifs", exist_ok=True); os.makedirs("out/frames", exist_ok=True); os.makedirs("out/review", exist_ok=True)
    mods = mods or [f"figs_p{i}" for i in parts()]
    man = json.load(open("out/figs.json")) if os.path.exists("out/figs.json") else {}
    figs = [(m, F) for m in mods for F in importlib.import_module(m).FIGS]
    import meta
    if getattr(meta, "ARCH", None): figs.append(("arch", arch.ArchFig(meta.ARCH)))   # the end-to-end process GIF for Medium
    if getattr(meta, "CASE", {}).get("hook"): figs.append(("arch", arch.QuestionFig(meta.CASE)))   # the question-type card for Medium
    for m, F in figs:
        t = time.time(); path, frs, thumbs = frames.save(F, "out/gifs", "out/frames")
        sz = os.path.getsize(path)
        man[F.fid] = dict(title=F.title, caps=F.caps, alt=clean_alt(F.alt), caption=F.caption, frames=len(frs), bytes=sz,
                          dur_ms=sum(F.hold), style=getattr(F, "style", "house"), thumbs=[os.path.basename(t_) for t_ in thumbs], module=m)
        # contact sheet per figure
        n = len(frs); cols = min(n, 3); rows = (n+cols-1)//cols
        sheet = Image.new("RGB", (cols*700, rows*450), "white")
        for i, f in enumerate(frs): sheet.paste(f.resize((700, 450)), ((i % cols)*700, (i//cols)*450))
        sheet.save(f"out/review/{F.fid}.png")
        print(f"{F.fid:32s} frames={n} {sz/1e6:.2f} MB  {time.time()-t:.1f}s")
    json.dump(man, open("out/figs.json", "w"), indent=1)
