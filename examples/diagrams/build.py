"""make diagrams: render examples/diagrams/figs.py to out/diagrams/ and run the look-match and originality guard."""
import json, os, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parents[1]))
os.chdir(HERE.parents[1])
from engine import frames, look          # noqa: E402
from engine.alt import clean_alt         # noqa: E402
import figs                              # noqa: E402

OUT = Path("out/diagrams"); (OUT / "frames").mkdir(parents=True, exist_ok=True)
man = {}
for F in figs.FIGS:
    path, frs, thumbs = frames.save(F, str(OUT), str(OUT / "frames"))
    frs[-1].save(OUT / f"{F.fid}-final.png")
    man[F.fid] = dict(title=F.title, caps=F.caps, alt=clean_alt(F.alt), caption=F.caption, frames=len(frs),
                      bytes=os.path.getsize(path), style=F.style)
    print(f"{F.fid:22s} frames={len(frs)} {os.path.getsize(path) / 1e6:.2f} MB")
json.dump(man, open(OUT / "figs.json", "w"), indent=1)
sys.exit(1 if look.report(sorted(str(p) for p in OUT.glob("*.gif")), look.load_library()) else 0)
