# article-factory

A template repo for by-hand technical articles. You drop source files into `upload_files/`.
Claude Code plans the article (Phase 1) and, after you say "go", writes it (Phase 2). The
engine then builds a Medium import page, an interactive companion site and the Medium markdown.
A GitHub Action publishes the site to a separate repo, where GitHub Pages serves it for Medium's
"Import a story".

`CLAUDE.md` holds the workflow rules; `examples/math-for-ml/` is a finished four-part article.

## One-time setup

1. **Mark this repo as a template.** On GitHub: this repo → Settings → General → tick
   **Template repository**.
2. **Create a fine-grained personal access token** that can push to your site repos (the
   repos GitHub Pages serves, not the article repos):
   - GitHub → Settings → Developer settings → Personal access tokens → Fine-grained tokens →
     **Generate new token**.
   - Resource owner: your account. Expiration: your choice (you'll renew it when it expires).
   - Repository access: **Only select repositories** → pick your site repos. You add each new
     site repo here later (step 4 of "Per article").
   - Permissions → Repository permissions: **Contents: Read and write** and **Workflows: Read and
     write**. The first publish pushes `.github/workflows/pages.yml` into the site repo, and
     GitHub refuses that push without the Workflows permission.
   - Copy the token into your password manager. GitHub shows it only once, and you'll paste it
     into each new article repo.
3. **Know where the token goes.** It's used as the Actions secret `TARGET_REPO_TOKEN`, but in
   each *article* repo, not here: GitHub doesn't copy secrets into repos created from a template.
   You add it in step 4 of "Per article". The template repo itself never publishes.

## Per article

1. **Use this template.** On this repo's page: **Use this template** → Create a new repository
   (for example `article-softmax`). It can be private.
2. **Clone it and set up Python:**
   ```bash
   git clone https://github.com/<you>/article-softmax.git
   cd article-softmax
   uv venv --seed -p 3.12 .venv     # Homebrew Python refuses pip; make uses .venv when present
   make setup
   ```
3. **Create the empty site repo.** GitHub → New repository (for example `softmax-by-hand`):
   **public** (Pages on free accounts needs a public repo, and Medium's importer needs to reach
   it), with no README, .gitignore or license. Then site repo → Settings → Pages → Source:
   **GitHub Actions**.
4. **Give the token access:**
   - Edit the token from one-time step 2 and add the new site repo under Repository access.
   - In the article repo, add the secret `TARGET_REPO_TOKEN`: Settings → Secrets and variables
     → Actions.
5. **Fill in `article.config.yaml`:**
   - `target_repo`: `<you>/softmax-by-hand`
   - `site_url`: `https://<you>.github.io/softmax-by-hand/` (it must end with `/`)
   - optionally `series_name`, `title_hint`, `parts`, `audience`, `medium_credit`
6. **Drop the source files into `upload_files/`:** pptx, pdf, docx, html, md, txt, vtt/srt
   transcripts, ipynb, or images. Only material you have the right to publish; no work or
   company data.
7. **Run `claude`, then `/build-article`.** It runs `make ingest`, reads the skills and writes
   the Phase 1 plan to `work/phase1-plan.md`, then stops.
8. **Review the plan**, answer its decisions, and reply **"go"**. Phase 2 writes `article/`
   and runs `make build check` until it passes. Look at `out/review/` (contact sheets of every
   GIF) and `out/site/` before you push.
9. **Commit and push.** The **Check** workflow rebuilds and checks the article on GitHub.
10. **Publish.** Article repo → Actions → **Publish article** → Run workflow. It builds, checks
    and pushes `out/site/` to the site repo. The site repo's **Deploy Pages** workflow then
    puts it online, usually within a minute.
11. **Import into Medium.** Open Medium's **Import a story** page (`https://medium.com/p/import`,
    also under your Stories) and paste `<site_url>medium/all-parts-v3.html`. The single parts are at
    `<site_url>medium/part-N-<topic>-v3.html` if you'd rather import them one by one.
12. **Paste the credit line.** If `medium_credit` is set, paste it as the last line of the
    Medium story. The import page leaves it out on purpose. You can copy it from the end of
    `out/medium/part-1-*-medium.md`.

**Re-importing after changes:** Medium may cache an import by URL. Bump `import_version` in
`article.config.yaml` (3 → 4), push, run **Publish article** again, and import
`all-parts-v4.html`.

## Source library

Keep reference books, decks and papers you learn from in `library/`, separate from the article's
own sources. Claude reads them while planning and cites their links, but never copies them.

```bash
make library SRC="$HOME/Downloads/Some book.pdf" SLUG=some-book   # pdf, pptx, docx, html or md
make links SLUG=some-book                                          # optional: HTTP status of every link
```

This writes `library/some-book/`: `source.md` (full text by heading, with page markers),
`outline.md`, `links.csv` and `links.md` (one row per link, with page, section and category),
`figures/` with `figures/index.md`, `summary.md` (key ideas, written by Claude in its own words)
and `meta.json`.

- The original (`original/`) and the extracted images (`figures/*.png`) are git-ignored and stay
  on your machine. The text files are committed. **`source.md` holds the full third-party text:
  if this repo is public, committing it publishes that text.** Keep the repo private, or add
  `library/*/source.md` to `.gitignore`.
- `make check` fails if a library file, or a byte-identical copy of one, lands in `out/`, or if
  any 12-word run of a `source.md` appears in the article text.
- Figure descriptions live in `library/<slug>/figure-notes.json` (`{"p004-01.png": "..."}`);
  rerun `make library` to merge them into `figures/index.md`. A rerun keeps `summary.md`, the
  notes and the link statuses.
- `make links` only records status (dead links are listed; sites that block bots show 403). It
  never fails the build.

### Explainer diagrams in the library's look

`docs/diagram-style.md` measures the library figures' style (palette, type, shapes, arrows, layouts,
with page references); `engine/edge_style.py` and `engine/diagrams.py` turn it into a preset, and
`examples/diagrams/` has three demo diagrams (`make diagrams`). The look is shared; the figures are not:
`make check` fails if any GIF is within pHash 10 / dHash 8 of a library figure, using
`library/<slug>/figures/look-index.json` (hashes only, committed so CI can run the guard).

## Adding a skill later

Copy the skill's folder into `.claude/skills/<name>/`, so its file is at
`.claude/skills/<name>/SKILL.md`, then add a line for it to `docs/SKILLS.md` and commit.
Skills you add in claude.ai don't sync to Claude Code.

Skills written for claude.ai often contain sandbox paths that don't exist here. Find them with:

```bash
grep -rnE "/mnt/skills|/mnt/user-data|/home/claude" .claude/skills/<name>
```

Replace them with repo paths (`.claude/skills/...`, `out/`, `upload_files/`).

## Commands

| Command | What it does |
|---|---|
| `make setup` | install Python packages and headless Chromium |
| `make ingest` | `upload_files/` → `work/sources/` (text) and `manifest.json` |
| `make build` | `article/` → `out/`: GIFs, equations, By-hand blocks, Medium markdown, site, import pages |
| `make check` | number audit, credit only in the markdown, import-page rules, alt text, GIF size, library material kept out, prose lint, browser tests |
| `make example` | copy `examples/math-for-ml/` into `article/` and build it. It refuses if `article/` holds a different article (`FORCE=1` overrides) |
| `make library SRC=<file> [SLUG=name]` | reference file → `library/<slug>/` (research only, never published) |
| `make links SLUG=name` | record the HTTP status of every non-asset link in `library/<slug>/links.csv` |
| `make diagrams` | render the three demo explainer diagrams (`examples/diagrams/`) to `out/diagrams/` and print look scores and the originality guard |
| `python -m engine.look [gifs]` | look score against the library's style, and the nearest library figure by pHash/dHash (`--index` rebuilds `look-index.json`) |

## Troubleshooting

- **`make setup` fails with "externally-managed-environment"**: create the venv from step 2 of
  "Per article"; `make` picks up `.venv` automatically.
- **Chromium download fails with "self-signed certificate in certificate chain"** (company
  network): either point Node at your company CA with `export NODE_EXTRA_CA_CERTS=/path/to/ca.pem`
  before `make setup`, or pin the venv's `playwright` to the version that matches a Chromium
  already in `~/Library/Caches/ms-playwright`.
- **The Publish push is rejected with "refusing to allow a Personal Access Token to create or
  update workflow"**: the token is missing the **Workflows: Read and write** permission.
- **The site doesn't update**: check the site repo's Actions tab for the **Deploy Pages** run,
  and that its Pages source is "GitHub Actions".

## Layout

```
article.config.yaml   per-article settings
upload_files/         your sources (one article)
article/              this article: data.py, content_pN.py, figs_pN.py, figs_common.py, meta.py, widgets.js
engine/               generic build and check code (python -m engine.build / engine.check)
examples/math-for-ml/ a finished article to copy patterns from
library/              reference material from `make library` (third-party; never published)
.claude/              /build-article command and skills
.github/workflows/    check.yml (every push), pages.yml (build and deploy this repo's own site on push to main)
templates/pages.yml   copied into the site repo on first publish
```
