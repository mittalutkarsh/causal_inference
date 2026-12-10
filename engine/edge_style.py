"""Design tokens for the explainer-diagram preset (the look of library/ai-edge/figures, measured in docs/diagram-style.md).
Sizes are pixels on a 1400-px-wide canvas (canvas units); diagrams.py converts them to the real gif.width."""
from matplotlib import font_manager as fm
from . import style as _house  # registers the vendored fonts (Liberation Sans is the fallback below)

# Canvas
CANVAS_W, CANVAS_H = 1400, 900
WHITE = "#ffffff"
PANEL = "#f6f6f6"        # the flat light-grey rounded panel behind most Canva-style figures (p19, p23, p30, p58)
INK = "#000000"          # all text and thin outlines are pure black
MUTED = "#5f5f5f"        # step captions only
DIVIDER = "#38b6ff"      # thin vertical divider between compared sides (p9); p4 uses grey
VERDICT_EDGE = "#c9c9c9" # grey outline of the bottom verdict card (p9)

# Container tints: low-saturation, no outline or a thin darker one (draw.io pastels, p8 p69 p85 p88 p90)
TINT = dict(ice="#e8fdff", peach="#ffe6cd", lilac="#ffe0ff", pink="#fecccb", mint="#dcfecb",
            cream="#fffecb", aqua="#ccffff", butter="#ffec9f")
# Main fills: boxes, bars, node circles (Canva-style figures p19 p30 p31 p60 p72)
FILL = dict(yellow="#ffde59", gold="#fecd71", apricot="#ffcc99", orange="#ff8000", salmon="#ff7777",
            pink="#ff65c3", lavender="#ebb1fb", cyan="#5ce1e6", sky="#38b6ff", green="#7ed958",
            lime="#cbff38", purple="#5d16ec")
# Lines and accent text
LINE = dict(flow="#1b24ff",       # solid blue flow arrows (p19 p20 p58)
            data="#cc0000",       # dotted red "data" arrows (p8); p69 uses red-orange
            highlight="#ff3c00",  # red-orange: dashed highlight boxes, verdict text (p9)
            lane="#7a7aba",       # thin lavender outline of tall lanes (p8)
            header="#0000e6",     # blue column/section headers (p8)
            formula="#295cb0",    # blue frame of formula boxes (p14-p16)
            group=INK,            # thin black dashed grouping regions (p8 p90)
            green="#33a953",      # dashed green "update" arrows (p69)
            thick="#ff8000",      # fat orange process arrows (p90 p92)
            range="#38b6ff")      # thick double-headed range arrows (p9)
BRAND = "#2b5cc8"        # watermark blue (italic, top right); our series name, never another brand

# Type: Arial/Helvetica-like sans, regular and bold; maths in Computer Modern
def _first_font(*names):
    have = {f.name for f in fm.fontManager.ttflist}
    return next(n for n in names if n in have)
SANS = _first_font("Arial", "Helvetica", "Liberation Sans")
SIZE = dict(title=46, heading=38, label=30, small=24, min=22)   # px on a 1400-px canvas (text ink ~0.024-0.034 of width)

# Shape
R_PANEL = 22             # panel/card corner radius in px (≈0.016 of width, fixed, as Canva draws it)
R_BOX = 0.15             # small boxes: corner radius as a fraction of box height (draw.io rounded=1)
LW = dict(outline=1.6, flow=3.5, data=4.0, group=1.8, lane=1.6, highlight=3.0, divider=2.0, thick=14, range=7)
SHADOW = False           # flat: no drop shadows anywhere


def darker(hexcol, f=0.55):
    """Outline colour for a tinted box: the same hue, darker (p8 lanes, p90 boxes)."""
    r, g, b = (int(hexcol[i:i + 2], 16) for i in (1, 3, 5))
    return "#%02x%02x%02x" % (int(r * f), int(g * f), int(b * f))
