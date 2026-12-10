import matplotlib.pyplot as plt
from . import style as S
from .frames import Fig, blank_ax
from .config import SERIES
WORDS = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty".split()
word = lambda n: WORDS[n] if n < len(WORDS) else str(n)

def roadmap(part):
    """Series roadmap: one column per part from article meta.TOPICS, part (0-based) highlighted."""
    from meta import TOPICS as PARTS
    n_parts = len(PARTS); cw = 20 / n_parts   # shortcut: sized for up to ~5 parts; more need smaller fonts
    def draw(fig, k):
        ax = blank_ax(fig, xr=(0, 20), yr=(0, 10))
        n = 1
        for c, (pname, sub, topics) in enumerate(PARTS):
            x0 = 0.3 + c*cw; on = c == part
            ax.add_patch(plt.Rectangle((x0, 0.2), cw - 0.5, 9.4, fc=S.TINT["amber"] if on else S.TINT["gray"], ec=S.AMBER if on else "none", lw=3))
            ax.text(x0+0.3, 9.0, pname, fontsize=26, fontweight="bold", fontfamily=S.SERIF, color=S.INK if on else S.MUTED)
            ax.text(x0+0.3, 8.35, sub, fontsize=20, color=S.INK if on else S.MUTED)
            for i, t in enumerate(topics):
                y = 7.4 - i*1.15
                ax.add_patch(plt.Circle((x0+0.65, y), 0.33, color=S.AMBER if on else S.GRAY))
                ax.text(x0+0.65, y, f"{n:02d}", fontsize=15, ha="center", va="center", color="white", fontweight="bold")
                ax.text(x0+1.15, y, t, fontsize=19, va="center", color=S.INK if on else S.MUTED); n += 1
            if c < n_parts - 1: ax.annotate("", xy=(x0+cw+0.05, 5), xytext=(x0+cw-0.45, 5), arrowprops=dict(arrowstyle="-|>", color=S.MUTED, lw=2.5))
    return Fig(f"fig-p{part+1}-00-roadmap", f"{SERIES}: the roadmap", [f"You are in {PARTS[part][0]}: {PARTS[part][1].lower()}"],
               draw, alt=f"{word(n_parts).capitalize()} columns listing {word(sum(len(t) for _, _, t in PARTS))} topics across {word(n_parts)} parts; {PARTS[part][0]} is highlighted.",
               caption=f"The {word(n_parts)} parts of the series. {PARTS[part][0]} is highlighted.")
