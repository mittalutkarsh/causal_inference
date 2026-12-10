"""python -m engine.build : article/ -> out/ (GIFs, equations, worked-example GIFs, Medium markdown, site, import pages)."""
import os, shutil, sys
from .config import ROOT, ARTICLE, parts

def main():
    os.chdir(ROOT)
    if not (ARTICLE / "data.py").exists() or not parts():
        sys.exit("article/ has no data.py or content_pN.py. Run `make example` or write the article first.")
    shutil.rmtree("out", ignore_errors=True)   # generated only; stale GIFs must never be published
    from . import make_eqs, make_figs, make_byhand, build_medium, build_site, build_import
    for step in (make_eqs, make_figs, make_byhand, build_medium, build_site, build_import):
        print(f"== {step.__name__.split('.')[-1]}", flush=True); step.main()
    print("build: done")

if __name__ == "__main__":
    main()
