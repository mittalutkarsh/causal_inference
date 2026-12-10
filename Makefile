# Uses .venv when present (Homebrew Python blocks pip): uv venv --seed -p 3.12 .venv
PY ?= $(if $(wildcard .venv/bin/python),.venv/bin/python,python3)
.PHONY: setup ingest build check example clean library links diagrams
setup:            ## install Python deps and the headless browser
	$(PY) -m pip install -r requirements.txt
	$(PY) -m playwright install --with-deps chromium
ingest:           ## upload_files/ -> work/sources/
	$(PY) scripts/ingest.py
build:            ## article/ -> out/ (GIFs, equations, Medium markdown, site, import pages)
	$(PY) -m engine.build
check:            ## number audit, credit-not-in-HTML, lint, browser tests
	$(PY) -m engine.check
example:          ## build the math-for-ML example to prove the engine works (replaces article/)
	@if [ -f article/data.py ] && [ -z "$(FORCE)" ] && ! diff -rq -x __pycache__ article examples/math-for-ml >/dev/null; then \
	  echo "article/ holds your own article; 'make example' would delete it. Use FORCE=1 to replace it."; exit 1; fi
	rm -rf article && cp -r examples/math-for-ml article && $(MAKE) build check
library:          ## reference file -> library/<slug>/ (third-party: research only, never published). SRC=<file> [SLUG=name]
	@test -n "$(SRC)" || { echo 'usage: make library SRC=<file> [SLUG=name]'; exit 1; }
	$(PY) scripts/extract_library.py "$(SRC)" $(if $(SLUG),--slug "$(SLUG)")
links:            ## check every non-asset link in library/<slug>/links.csv. SLUG=name
	@test -n "$(SLUG)" || { echo 'usage: make links SLUG=name'; exit 1; }
	$(PY) scripts/check_links.py "$(SLUG)"
diagrams:         ## render the 3 demo explainer diagrams to out/diagrams/; look-match + originality guard
	$(PY) examples/diagrams/build.py
clean:
	rm -rf out work
