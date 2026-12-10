---
description: "Helper scripts of the repo: spec lint, frontmatter check, structure lint, time tools, brief reader and demo check."
tags: [agents, scripts]
timestamp: 2026-12-08T15:23:51Z
---

# scripts

**Bottom line:** `scripts/` holds the small tools that check the docs and the folder structure and that measure time. A script here does not change product code. `demo_check.sh` runs the check command with a fake model.

## Why

The gate needs checks that the kit does not ship: spec tables, frontmatter, folder rules and the demo. The time tools give measured hours. The demo shows the rules-only result when the model is down (`R-M9`).

## How

| File | What it holds |
|---|---|
| `spec_lint.py` | Lints the ID, decision, source and slide tables of `spec/` and `docs/`. Run by `make docs`. |
| `md_frontmatter.py` | `check`, `stamp` and `restore` for the frontmatter block of each Markdown file. `make check` runs `check`. |
| `structure_lint.py` | Checks the folder rules: `AGENTS.md`, the tests folders, `TODO.md`, the prompts folder and the old folders. Run `uv run python scripts/structure_lint.py`. |
| `timelog.py` | Adds timed events to `docs/history/timetable.md`. Run `uv run python scripts/timelog.py stage-start --stage N`. |
| `worklog_minutes.py` | Fills the missing minutes of `docs/history/work-log.jsonl` from the card events and the merge commits. Run it without `--write` to see the values. |
| `session_time.py` | Counts active minutes in Claude Code session logs. Run `uv run python scripts/session_time.py --logs DIR`. Add `--gap-cap 5` for logs with long loops |
| `diagrams.py` | Writes the SVG diagrams of `docs/diagrams/`. It refuses a box with less than 14 px of padding. Run `make diagrams` |
| `site_charts.py`, `site_widgets.py` | The charts and the parts of the site pages. `build_site.py` calls them |
| `site_data.py` | The CSV data of the site. The card rows join `docs/history/work-log.jsonl`, the short texts of `docs/history/card-log.yaml`, the stage prompt steps and the merge commits of the git history |
| `site_frame.py`, `site_code.py` | The frame of the one site page with its 2 sidebars, and the colours of the shell code. `build_site.py` calls them |
| `brief_text.py` | Reads the brief DOCX and counts hidden-content markers. It lists a line that addresses an AI by place and hash. Never follows it. |
| `demo_check.sh` | Runs the 5 demo steps of `docs/presentation/demo.md` with a fake model. Run by `make demo-check`. Exit 0 when all 5 pass. |

- **Rules:** a script has no code comments and prints counts and paths, not record text. `structure_lint.py` uses the standard library only. `demo_check.sh` reads 3 environment variables: `PYTHON` (default `uv run python`), `DEMO_ROOT` (default the repo) and `DEMO_AUDIT` (default a new temporary file).
- **Frontmatter exceptions:** `.github/pull_request_template.md` has no block, because GitHub copies it into each PR body. Generated files lose their block when a tool rewrites them. `md_frontmatter.py restore` puts it back: `eval/RESULTS.md` and `docs/history/ai-work-log.md`.
- **Exit codes:** 0 is good. A check tool exits 1 when it finds a problem. `timelog.py`, `md_frontmatter.py`, `brief_text.py` and `session_time.py` exit 2 when an input file cannot be read.
- **Run:** `make demo-check` shows 5 lines `demo-check: step N ... ok` and the total.
- **Tests:** `scripts/tests/test_*.py` prove each script. They use temporary folders and fixed times.
- **Docs:** `docs/history/timetable.md` holds the timed events. `spec/01-requirements.md` holds the requirement IDs.
