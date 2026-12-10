"""article-factory engine. Article modules (data, content_pN, figs_pN, meta) are imported from article/."""
import sys
from .config import ARTICLE
if str(ARTICLE) not in sys.path: sys.path.insert(0, str(ARTICLE))
from .frames import Fig, main_ax, plane, arrow, dot, cross, wrongbox, note, cells, blank_ax  # noqa: E402,F401  figs_pN import these
