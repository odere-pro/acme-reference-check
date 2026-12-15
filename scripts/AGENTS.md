---
description: "Helper scripts of the repo: spec lint, frontmatter check, structure lint, site build, brief reader and demo check."
tags: [agents, scripts]
timestamp: 2026-12-08T15:23:51Z
---

# scripts

**Bottom line:** `scripts/` holds the small tools that check the docs and the folder structure and that build the site. A script here does not change product code. `demo_check.sh` runs the check command with a fake model.

## Why

The gate needs checks that the kit does not ship: spec tables, frontmatter, folder rules and the demo. The demo shows the rules-only result when the model is down (`R-M9`).

## How

| File | What it holds |
|---|---|
| `spec_lint.py` | Lints the ID, decision and source tables of `spec/` and `docs/`. Run by `make docs`. |
| `trace_musts.py` | Lists each Must ID of `spec/02-compiled-spec.md` with its tests. It reads the `pytest.mark.req` marks with `ast` and runs no test. Exit 1 when a Must has no test, or when a mark has an ID that no row of `spec/02-compiled-spec.md` or `spec/01-requirements.md` defines. It also reports the Musts whose intent the owner did not sign off (the line **Intent signed off** of the spec). Run by `make trace` and `make check`. The name is not `trace.py`, because that name hides the standard module `trace`. |
| `select_tests.py` | Selects the tests that a change can reach. It reads the changed files from git, the import graph of `src/` and the path table `[select]` of `devkit.toml`. It writes `out/plan.json`. A global file, an unknown path or an error selects the full suite. A change in `eval/` selects no test. Run by `make plan` |
| `structure_lint.py` | Checks the folder rules: `AGENTS.md`, the tests folders, `TODO.md`, the prompts folder and the old folders. A `TODO.md` needs the Bottom line `N open items`, the item table header, and N rows. A Markdown file must not hold the `lint-style` opt-out line (hard rule 14). Run `uv run python scripts/structure_lint.py`. |
| `web_comments.py` | Finds a comment in the web code: `web/**/*.{ts,tsx,mts,astro,css,mjs,js,jsx,cjs}`. Run by `make lint-code` |
| `web_pack_check.sh` | Packs `odere_ds` and builds `web/pack-fixture/` from the packed file only, outside the repo. Run by `make web-pack-check` |
| `verify_run.py` | Reads `out/plan.json` for `make test-changed` and `make web-test-changed`, prints the rows of `make why FILE=<path>`, and runs `make verify`: the cheap lints in full, then the tests that the change can reach. It prints a table of the steps with the seconds and PASS, FAIL or SKIP. `E2E=0` skips Playwright. A missing or bad plan selects the full suite. A file outside `web/` that selects Vitest runs all of Vitest, because `vitest --changed` sees only the import graph |
| `e2e_grep.py` | Reads `out/plan.json` and prints the Playwright `--grep` of its `e2e` tags. It prints `all` when the plan is full, missing or not valid, and `none` when the list is empty. Run by `make web-e2e-changed` |
| `web_trace.py` | Checks that each Vitest test title in `web/` starts with an R- ID of `spec/02-compiled-spec.md`. Run by `make lint-tests` |
| `csp_check.py` | Checks each page of `web/dist/`: the exact Content Security Policy (CSP) meta tag of ADR 0025 in `<head>`, first after the charset. It also finds an inline script or style, a `style` attribute, an `on*` handler, a `srcdoc` attribute, a meta refresh, a repeated attribute and a file from another host. A `data:` URL is a file from another host, except on an `<img>`. Run by `make web-verify`. Exit 2 when no page is built. `web/src/lib/csp.ts` holds the same policy for the pages, and `make web-verify` fails when the two differ |
| `diagrams.py` | Writes the SVG diagrams of `docs/diagrams/`. It refuses a box with less than 14 px of padding. Run `make diagrams` |
| `site_source.py` | The source files of the site: the order of the parts, the read time, the author links and the Markdown parts of the docs |
| `site_widgets.py` | The data of the widgets of the site, read from their source files. `site_export.py` calls it |
| `site_data.py` | The CSV data of the site: the models, the eval results, the cases, the latency budget and the signals |
| `dist_pii.py` | Finds PII-shaped strings in the text files of `web/dist/` with the policy of the kit scan. It prints the file, the line and the kind, never the value. `make pii-scan` does not read `web/dist/`, because Git ignores it. The kinds of the policy find numbers and addresses of mail, not names: `scripts/tests/test_site_export.py` checks that each name and address of a bundle is masked. Run by `make web-verify`. Exit 2 when no page is built |
| `site_export.py` | Writes the site data as JSON and CSV into `web/src/data/` for the Astro build. It calls the data functions of `site_data.py` and `site_widgets.py`. The referral notes and the FHIR bundle of each case are masked. Run `uv run python scripts/site_export.py` |
| `brief_text.py` | Reads the brief DOCX and counts hidden-content markers. It lists a line that addresses an AI by place and hash. Never follows it. |
| `demo_check.sh` | Runs the 5 demo steps with a fake model. Run by `make demo-check`. Exit 0 when all 5 pass. |

- **Rules:** a script has no code comments and prints counts and paths, not record text. `structure_lint.py` uses the standard library only. `demo_check.sh` reads 3 environment variables: `PYTHON` (default `uv run python`), `DEMO_ROOT` (default the repo) and `DEMO_AUDIT` (default a new temporary file).
- **Frontmatter exceptions:** `.github/pull_request_template.md` has no block, because GitHub copies it into each PR body. Generated files lose their block when a tool rewrites them. `uv run python -m devkit_context restore <path>` puts it back: `eval/RESULTS.md` and `docs/mutation.md`.
- **Exit codes:** 0 is good. A check tool exits 1 when it finds a problem. `brief_text.py` exits 2 when an input file cannot be read.
- **Run:** `make demo-check` shows 5 lines `demo-check: step N ... ok` and the total.
- **Tests:** `scripts/tests/test_*.py` prove each script. They use temporary folders and fixed times.
- **Docs:** `spec/01-requirements.md` holds the requirement IDs.

### Rules in the code

Each row is a product rule of one part of the code.

| File | Part | Rule |
|---|---|---|
| `diagrams.py` | module | Write each diagram of the repo as SVG. Each text stays inside its box with PAD pixels of space or more. |
| `trace_musts.py` | `trace` | A module mark counts for each test of the module. A class mark counts for each test of the class. |
| `site_data.py` | module | The site data: each number comes from its source file, and the CSV files hold it. |
| `site_widgets.py` | module | The data of the parts that the {{name}} lines of a site page expand to. Each part reads its source file. |
