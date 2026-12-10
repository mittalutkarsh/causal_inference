"""Per-article settings from article.config.yaml, plus where the article lives."""
import re
from pathlib import Path
import yaml
ROOT = Path(__file__).resolve().parent.parent
ARTICLE = ROOT / "article"
CFG = yaml.safe_load(open(ROOT / "article.config.yaml"))
SITE = CFG["site_url"]; assert SITE.endswith("/"), "site_url must end with /"
SERIES = CFG["series_name"]
TARGET = CFG["target_repo"]
CREDIT = (CFG.get("medium_credit") or "").strip()   # Medium markdown only, never HTML
GIF_W = int(CFG["gif"]["width"])
GIF_MAX_MB = float(CFG["gif"].get("max_mb", 5))
IMPORT_V = int(CFG.get("import_version", 3))   # import pages are *-v{IMPORT_V}.html; bump before re-importing

def parts():
    """Part numbers found as article/content_pN.py, in order."""
    return sorted(int(m.group(1)) for f in ARTICLE.glob("content_p*.py") if (m := re.fullmatch(r"content_p(\d+)\.py", f.name)))
