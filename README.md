# ccpahc.github.io

## About this repository

This repository contains the source files for the CCP-AHC main site, [www.ccpahc.ac.uk](https://www.ccpahc.ac.uk), which is built by Github Actions using `mkdocs` with the [Material for Mkdocs](https://squidfunk.github.io/mkdocs-material/) theme.

CCP-AHC (Collaborative Computational Project for Arts, Humanities, and Culture) is a UKRI-funded initiative. The project team is listed on the [home page](https://www.ccpahc.ac.uk/#delivery-team). Tasks and progress are tracked in [ccpahc/meta](https://github.com/ccpahc/meta).

**A push to `main` deploys the live site** (see [Workflows](#workflows)).

## Contributing

We welcome contributions to this repository, especially to the following pages:

- [CCP-AHC - Resources - Tools](./docs/resources/tools.md)
- [CCP-AHC - Resources - UK HPC User Documentation Sites](./docs/data/hpc-sites.yaml)

Please review the guide to [Contributing to CCP-AHC](CONTRIBUTING.md) before contributing. Branches are named `NN-issue-name`, and we use conventional commits where applicable.

## Developing

Run `uv run mkdocs serve` from the root of this repository. This will create a virtual environment containing the dependencies described in the metadata files in the repository.

```sh
uv run mkdocs serve             # preview at http://127.0.0.1:8000/, rebuilding on changes
uv run mkdocs build --strict    # full build; fails on warnings, as a check before pushing
uv run pre-commit install       # once: run black and the .lycheeignore sync on commit
```

- Link to other pages as `.md` files (e.g. `../resources/sites.md`). MkDocs checks these, and the link checker resolves them against the files in `docs/`.
- `pyproject.toml` declares no Python packages (`[tool.setuptools] packages = []`), because the deploy runs `pip install .`. If you add a top-level folder, check that `pip install .` still works in a Python 3.12+ environment.

## Workflows

| Workflow | File | When it runs | What it does |
|---|---|---|---|
| Build and deploy to GitHub Pages | `.github/workflows/build-and-deploy.yml` | Every push to `main` | Builds the site and publishes it to www.ccpahc.ac.uk |
| Check links with Lychee | `.github/workflows/link-checker.yml` | Tuesdays 13:00 UTC; on demand | Checks external links and reports broken ones in an issue |
| Community codes updates | (runs in `ccpahc/codemetas`) | When the CodeMeta records change | Opens a pull request here updating the Community Codes Directory |

### Build and deploy

On every push to `main`, the workflow installs the dependencies (`pip install .`) and runs `mkdocs gh-deploy --force`, which builds the site and pushes it to the `gh-pages` branch. GitHub Pages then publishes that branch (the `pages-build-deployment` run) at www.ccpahc.ac.uk (`docs/CNAME`). The site is live a minute or two after a merge. The workflow caches Material's plugin data weekly.

### Link checker

Every Tuesday, [lychee](https://github.com/lycheeverse/lychee) checks the links in `docs/resources/**/*.md` and `docs/data/hpc-sites.yaml`. It first checks that `.lycheeignore` is in sync with `hpc-sites.yaml`.

- **Reporting:** it keeps **one** open "Link Checker Report" issue (labels `report` and `automated issue`). Each run with broken links updates that issue, and a clean run closes it.
- **A green run doesn't mean there were no broken links.** The workflow sets `fail: false`, so read the summary in the log, or the issue.
- **Settings:**
  - It sends a browser User-Agent, because some sites (e.g. `www.dur.ac.uk`, behind CloudFront) return 403 to lychee's default.
  - It retries failures, accepts HTTP 429 (rate limited), and ignores GitHub `edit/` links.
- **Run it on a branch:** `gh workflow run link-checker.yml --ref <branch>`.
- **Exclusions:**
  - For an HPC site, set `link_check_exclude` in `hpc-sites.yaml`. `make_exclusions.py` turns these into `.lycheeignore`.
  - Other exclusions go in the manual section of `.lycheeignore`.
  - Before excluding a link that returns 403, check `curl -sI` for `server: CloudFront` or `cloudflare`: the site may be blocking bots rather than broken.

### Community codes updates

The [Community Codes Directory](https://www.ccpahc.ac.uk/resources/community-codes/) is built from CodeMeta records in the private [ccpahc/codemetas](https://github.com/ccpahc/codemetas) repository. When those records change, a workflow there rebuilds the directory and opens or updates a pull request here:
- branch `codemeta-sync`
- opened by the `ccpahc-codemeta-sync` GitHub App
- labelled `community-codes` and `automated issue`

**Merging that pull request publishes the update.** Before merging, check the changes (e.g. with `uv run mkdocs serve`). To change a code's description, change its record in codemetas, not the files here.

## Community Codes Directory

The directory's pages are in `docs/resources/community-codes/`:

- **Hand-written:** `index.md` (card view) and `table.md` (table view). They carry the "provisional technical demonstration" banner, the introduction and the metadata downloads.
- **Generated:** `<id>/index.md` (one stub page per code), `<id>/data.json` and `data.ttl` (per-code metadata), `data.json` and `data.ttl` (all codes), and `alpine.min.js`. The page content itself is in `codemeta/fragments/`.

`hooks/codemeta.py` inserts each fragment into its page after Markdown rendering, so Markdown can't alter it. It also swaps codemeta2html's Font Awesome icons for the ones bundled with Material, and loads Alpine.js, which drives the filters, on these pages only. `docs/stylesheets/community-codes.css` styles the pages to match the site.

## HPC documentation sites and search

`docs/data/hpc-sites.yaml` lists public user documentation for UK HPC sites. It drives:

- **The table on the sites page**, rendered by the macros plugin.
- **`.lycheeignore`:** `scripts/make_exclusions.py` regenerates it. It runs as a pre-commit hook when `hpc-sites.yaml` changes, and the link checker runs `make_exclusions.py --check` to make sure it's in sync. It also checks the YAML against the schema in `scripts/config.py`.
- **The cross-site search** on the sites page (Google Programmable Search Engine). `scripts/make_search.py` writes `Annotations.xml` and `Context.xml` (both gitignored), which are uploaded to the search engine by hand. Its scope can't be updated automatically when sites are added.

```sh
uv run python scripts/make_exclusions.py           # update .lycheeignore
uv run python scripts/make_exclusions.py --check   # check it's in sync
uv run python scripts/make_search.py               # write Annotations.xml and Context.xml
```

## Layout

- `docs/`: the site's pages, in Markdown. The folders follow the navigation: `activities/`, `blog/` (posts in `blog/posts/`, each with an excerpt), `resources/`, and so on.
- `mkdocs.yml`: site configuration, navigation, plugins, extra CSS and hooks.
- `overrides/`: Material theme overrides (e.g. the announcement bar).
- `docs/stylesheets/`: extra CSS, including `community-codes.css` for the Community Codes Directory.
- `docs/data/hpc-sites.yaml`: structured data behind the [UK HPC User Documentation Sites](https://www.ccpahc.ac.uk/resources/sites/) page (rendered by the macros plugin).
- `hooks/codemeta.py`: an MkDocs hook that inserts the Community Codes Directory (see below).
- `codemeta/fragments/`: generated HTML for the Community Codes Directory. **Don't edit by hand.**
- `scripts/`: helper scripts for the HPC sites data (`make_exclusions.py`, `make_search.py`, shared code in `config.py`).
- `pyproject.toml` and `uv.lock`: Python dependencies, managed with [uv](https://docs.astral.sh/uv/).

