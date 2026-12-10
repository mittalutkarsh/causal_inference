import os, json, importlib, warnings
warnings.filterwarnings("ignore")
from . import eq
from .config import parts
from .alt import clean_alt

def main():
    os.makedirs("out/gifs", exist_ok=True); os.makedirs("out/eqsvg", exist_ok=True)
    man = {}
    for i in parts():
        P = importlib.import_module(f"content_p{i}").PART
        for s in P["sections"]:
            fid = f"eq-p{i}-{s['n']}-{s['id']}"
            size = eq.to_gif(s["eq"], f"out/gifs/{fid}.gif")
            svg = eq.to_svg(s["eq"]); open(f"out/eqsvg/{fid}.svg", "w").write(svg)
            man[fid] = dict(alt=clean_alt(s["eq_alt"]), size=size, bytes=os.path.getsize(f"out/gifs/{fid}.gif"), part=i, sec=s["id"])
            print(fid, size, man[fid]["bytes"])
    json.dump(man, open("out/eqs.json", "w"), indent=1)
