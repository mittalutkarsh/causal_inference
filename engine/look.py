"""Look-match (warning) and originality guard (failure) for explainer diagrams against library figures.

    python -m engine.look [GIF ...]        report on the given GIFs (default: out/diagrams/*.gif)
    python -m engine.look --index          (re)build library/*/figures/look-index.json from the PNGs

Perceptual hashes (pHash: 32x32 DCT, 8x8 low band; dHash: 9x8 gradient) are implemented here with numpy.
The PNGs are git-ignored third-party images; the index (hash bits and colour statistics only) is committed,
so CI can run the guard without the images.
"""
import glob, json, os, sys
import numpy as np
from PIL import Image

PHASH_MAX = 10   # fail when a diagram frame is within this many bits (of 64) of a library figure, by pHash ...
DHASH_MAX = 8    # ... or by dHash. Calibrated on the library: see docs/diagram-style.md, "Originality guard".
INDEX = "look-index.json"


# ---------------------------------------------------------------- hashes
def _gray(im, size):
    return np.asarray(im.convert("L").resize(size, Image.LANCZOS), dtype=np.float64)

_N = 32
_DCT = np.array([[np.cos(np.pi * (2 * j + 1) * i / (2 * _N)) for j in range(_N)] for i in range(_N)])

def phash(im):
    """64-bit DCT hash: low 8x8 frequencies (DC excluded from the median), above/below median."""
    d = _DCT @ _gray(im, (_N, _N)) @ _DCT.T
    low = d[:8, :8].flatten(); med = np.median(low[1:])
    return int("".join("1" if v > med else "0" for v in low), 2)

def dhash(im):
    g = _gray(im, (9, 8)); bits = (g[:, 1:] > g[:, :-1]).flatten()
    return int("".join("1" if b else "0" for b in bits), 2)

def ham(a, b): return bin(a ^ b).count("1")

def trim(im, thr=245):
    """Crop to the bounding box of non-white pixels, so a figure pasted inside margins hashes like the figure."""
    a = np.asarray(im.convert("L")); ys, xs = np.nonzero(a < thr)
    return im if len(xs) == 0 else im.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))

def views(im, header=0.13):
    """What gets hashed for a diagram frame: the trimmed frame, and the trimmed frame below the title band."""
    w, h = im.size
    return [trim(im), trim(im.crop((0, int(h * header), w, h)))]


# ---------------------------------------------------------------- look features
def _arr(im, w=700):
    im = im.convert("RGB")
    if im.width != w: im = im.resize((w, max(1, round(im.height * w / im.width))), Image.LANCZOS)
    return np.asarray(im, dtype=np.float64) / 255

HUE_BINS = 12

def features(im):
    """White share, grey share, saturated share, tint share, ink share, edge darkness, and a hue histogram of coloured pixels."""
    a = _arr(im); mx, mn = a.max(-1), a.min(-1); s = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
    lum = a @ np.array([0.299, 0.587, 0.114])
    white = mn > 0.96; grey = ~white & (s < 0.08) & (lum > 0.8); ink = lum < 0.3
    sat = (s > 0.35) & (mx > 0.35); tint = ~white & (s >= 0.08) & (s <= 0.35) & (mx > 0.85)
    gy, gx = np.gradient(lum); edge = np.hypot(gx, gy) > 0.12
    edge_dark = float(np.minimum(lum[np.roll(edge, 1, 0) | np.roll(edge, -1, 0)], 1).mean()) if edge.any() else 1.0
    col = sat | tint; h = np.zeros(HUE_BINS)
    if col.any():
        r, g, b = a[..., 0][col], a[..., 1][col], a[..., 2][col]; M, m = mx[col], mn[col]; d = np.maximum(M - m, 1e-6)
        hue = np.where(M == r, ((g - b) / d) % 6, np.where(M == g, (b - r) / d + 2, (r - g) / d + 4)) / 6
        h = np.bincount((hue * HUE_BINS).astype(int) % HUE_BINS, minlength=HUE_BINS).astype(float); h /= h.sum()
    return dict(white=float(white.mean()), grey=float(grey.mean()), sat=float(sat.mean()), tint=float(tint.mean()),
                ink=float(ink.mean()), edge_dark=edge_dark, hue=h.tolist())

SCALARS = ["white", "grey", "sat", "tint", "ink", "edge_dark"]


# ---------------------------------------------------------------- library index
def build_index(figdir):
    out = {}
    for f in sorted(glob.glob(os.path.join(figdir, "*.png"))):
        im = Image.open(f).convert("RGB"); t = trim(im)
        out[os.path.basename(f)] = dict(phash=f"{phash(t):016x}", dhash=f"{dhash(t):016x}", **features(im))
    json.dump(out, open(os.path.join(figdir, INDEX), "w"), indent=0)
    return out

def load_library(root="library"):
    """{ 'slug/fig.png': entry } from the PNGs when present (refreshing the index), else from the committed index."""
    lib = {}
    for figdir in sorted(glob.glob(os.path.join(root, "*", "figures"))):
        slug = figdir.split(os.sep)[-2]; idx = os.path.join(figdir, INDEX)
        pngs = glob.glob(os.path.join(figdir, "*.png"))
        if pngs and (not os.path.exists(idx) or max(map(os.path.getmtime, pngs)) > os.path.getmtime(idx)): data = build_index(figdir)
        elif os.path.exists(idx): data = json.load(open(idx))
        else: continue
        for k, v in data.items(): lib[f"{slug}/{k}"] = v
    return lib


# ---------------------------------------------------------------- checks
def gif_frames(path):
    im = Image.open(path); out = []
    for i in range(getattr(im, "n_frames", 1)):
        im.seek(i); out.append(im.convert("RGB"))
    return out

def originality(paths, lib):
    """Every frame of every GIF against every library figure. Returns (failures, nearest per GIF)."""
    bad, near = [], {}
    L = [(k, int(v["phash"], 16), int(v["dhash"], 16)) for k, v in lib.items()]
    for p in paths:
        best = (65, 65, None, None)
        for i, fr in enumerate(gif_frames(p)):
            hs = [(phash(v), dhash(v)) for v in views(fr)]
            for k, lp, ld in L:
                a, b = min(ham(ph, lp) for ph, _ in hs), min(ham(dh, ld) for _, dh in hs)
                if min(a, b) < min(best[0], best[1]): best = (a, b, k, i + 1)
                if a <= PHASH_MAX or b <= DHASH_MAX:
                    bad.append(f"{p} frame {i + 1} is {a}/{b} bits (pHash/dHash) from library/{k.replace('/', '/figures/', 1)}"); break
        near[p] = best
    return bad, near

def look_score(feat, ref):
    """0-100: half hue-histogram intersection with the library mean, half closeness of the scalar features (in library std units)."""
    H = np.mean([r["hue"] for r in ref], axis=0); inter = float(np.minimum(np.array(feat["hue"]), H).sum())
    z = [abs(feat[k] - np.mean([r[k] for r in ref])) / (np.std([r[k] for r in ref]) + 1e-6) for k in SCALARS]
    return round(100 * (0.5 * inter + 0.5 * float(np.exp(-np.mean(z) / 1.5))), 1), {k: round(feat[k], 3) for k in SCALARS}

def library_score_range(lib):
    """Leave-one-out look scores of the library figures themselves, to read a diagram's score against."""
    ref = list(lib.values())
    s = sorted(look_score(r, ref[:i] + ref[i + 1:])[0] for i, r in enumerate(ref))
    return s[len(s) // 10], s[len(s) // 2]

def report(paths, lib, guard=True):
    """Print look scores (warning only) and the originality guard. Returns the list of originality failures."""
    if not lib: print("look: no library figures or look-index.json found; skipped"); return []
    ref = list(lib.values()); p10, med = library_score_range(lib)
    print(f"look-match vs {len(ref)} library figures (library itself: median {med}, 10th percentile {p10})")
    for p in paths:
        frs = gif_frames(p); sc, f = look_score(features(frs[-1]), ref)
        flag = "  WARN below the library's 10th percentile" if sc < p10 else ""
        print(f"  {sc:5.1f}  {os.path.basename(p)}  {f}{flag}")
    if not guard: return []
    bad, near = originality(paths, lib)
    print(f"originality guard: fail at pHash <= {PHASH_MAX} or dHash <= {DHASH_MAX} bits")
    for p, (a, b, k, fr) in near.items(): print(f"  nearest to {os.path.basename(p)}: {k} frame {fr}, pHash {a}, dHash {b}")
    for e in bad: print("  FAIL", e)
    return bad


def main(argv):
    if "--index" in argv:
        for d in sorted(glob.glob("library/*/figures")): print(d, len(build_index(d)), "figures indexed")
        return 0
    paths = [a for a in argv if a.endswith(".gif")] or sorted(glob.glob("out/diagrams/*.gif"))
    return 1 if report(paths, load_library()) else 0

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
