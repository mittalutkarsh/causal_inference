import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from pathlib import Path
# Vendored OFL fonts (engine/fonts/), so local and CI builds render the same typefaces.
for _f in sorted((Path(__file__).parent / "fonts").glob("*.ttf")): fm.fontManager.addfont(str(_f))
# One palette, two typefaces (Lora for titles, Source Sans 3 for labels), Computer Modern for math.
PAPER="#f7f9fc"; GRID="#dbe3ee"; INK="#1c2740"; MUTED="#5b6678"
AMBER="#c97a00"; BLUE="#2563b8"; RED="#c8382e"; GREEN="#1f8a5b"; PURPLE="#6d4fb8"; GRAY="#8a94a6"
TINT={"amber":"#fbe9c8","blue":"#d9e6f8","red":"#f6d9d6","green":"#d3efe2","purple":"#e5def6","gray":"#e7ebf1"}
SANS="Fira Sans"; SERIF="Lora"
plt.rcParams.update({
 "font.family": [SANS, "DejaVu Sans"], "font.size": 22, "mathtext.fontset": "cm", "axes.edgecolor": MUTED,
 "axes.labelcolor": INK, "xtick.color": MUTED, "ytick.color": MUTED, "text.color": INK,
 "figure.facecolor": PAPER, "axes.facecolor": PAPER, "savefig.facecolor": PAPER,
 "axes.spines.top": False, "axes.spines.right": False, "svg.fonttype": "path", "lines.linewidth": 3,
 "axes.titlesize": 26, "axes.titleweight": "semibold",
})
from .config import GIF_W
# Frames are 14 x 9 inches; DPI scales them to gif.width (1400 px -> DPI 100, the reference size).
W_PX = GIF_W; DPI = W_PX / 14
