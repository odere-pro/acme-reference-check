---
description: "Structured prompt of stage 4: build the uv project, the kit gate, the structure gates, the time logger and the continuous integration (CI) jobs."
tags: [stage-prompt]
timestamp: 2026-12-08T15:19:44Z
---

# Stage 4: repo, harness and CI

**Bottom line:** build the one gate that each later card passes, on the laptop and in CI.

## Goal

The repo has the uv project, the kit gate, the hard rules, the structure gates, the time logger and CI. From stage 5 on, each card goes through `make check` and one pull request (PR).

## Context

- **Stages 1 to 3 output:** the local repo with `spec/`, `scripts/spec_lint.py`, `scripts/brief_text.py`, `models.yaml` and `docs/history/timetable.md`.
- **Stage 0 output:** `.claude/settings.json` with the kit marketplace, the 7 plugins and the deny rules. Keep it.
- **Pack:** `PACK/stages/04-repo-harness-ci.md` (pins and targets) and `PACK/stages/github.md` (CI, PR template, merge rules).
- **Kit:** `agentic-dev-kit` at tag `v0.3.0`. The "Settings" table of its README gives the keys of `devkit.toml`.
- **Final decisions:** Python 3.12 and uv. The gate calls the kit lints, never a copy. Each feature is a top-level package in `src/`.

## Task

1. Write `pyproject.toml` with the pins of the stage spec and the kit from Git at tag `v0.3.0` (card S4-repo).
2. Add the command `refgap = "cli.main:main"`. Each later feature card adds its folder to the `packages` list of the wheel.
3. Write `devkit.toml`: `apps = ["."]`, `ste_level = 1` with a glossary, and `[slice]` with `lines = 300` and `ids = 1`.
4. Write the `Makefile` with the targets of the stage spec, plus `test-hash`.
5. Make `check` run lint, lint-code, lint-tests, lint-style, type, test, pii-scan, secrets, docs and `regcheck REG=all`.
6. Write the root `AGENTS.md` with the 14 hard rules, `README.md` with the intended purpose, and `.gitignore`.
7. Build `scripts/timelog.py` test first with `stage-start`, `stage-end` and `card-end` (card S4-time).
8. Write `.github/workflows/ci.yml` with the jobs `check` and `privacy`, and the PR template (card S4-ci).
9. Build `scripts/md_frontmatter.py` and `scripts/structure_lint.py` test first (card S4-gates). Add the frontmatter check to `docs` and the target `lint-structure` to `check`.
10. Write a short `AGENTS.md` in each folder that the structure lint asks for: `src/`, `data/`, `eval/`, `spec/`, `docs/`, `docs/history/`, `scripts/`.
11. Run `make route` and compare its result with `spec/regulations.yaml`. Report each difference.
12. Create the GitHub repo, push `main` and write the commands and exit codes in `docs/github-setup.md` (card S4-protect).

## Constraints

- If a flag of a kit module is unknown, run the module with `--help`. Do not invent a flag.
- Use the kit key `lines` in `[slice]`, not the `max_lines` of the stage spec.
- Set `stage: scaffold` in `spec/regulations.yaml` until the code exists. Stage 6 sets it back to `build`.
- Copy the stage 1 to 3 times from `PROGRESS.md` into the timetable. Code takes each time from the system clock.
- Keep the user settings unchanged. Compare the hash of `~/.claude/settings.json` with the hash of stage 0.
- Put no secret and no model call in CI. Pin each action to a full commit SHA.
- Give `.github/pull_request_template.md` no frontmatter. GitHub copies it into each PR body.
- A private repo on a free plan refuses the branch rule with status 403. Record it and obey the merge rule of `CONTRIBUTING.md` by hand.
- If S4-gates passes 300 lines, split the folder files into their own card with `house-rules:slice-plan`.

## Roles and agents

| Step | Role, kit agent | Model |
|---|---|---|
| 1 to 6, 11 | Developer, `team-build:developer` | Opus: the gate design carries risk |
| 7 | Developer, `team-build:developer` | Sonnet |
| 8 | Developer, `team-build:developer` | Sonnet |
| 9, 10 | Developer and document author | Sonnet |
| 12 | Developer, `team-build:developer`: runs the `gh` commands | Haiku |
| End | Engineering manager, `team-build:engineering-manager`: checks the gate and the file split | Sonnet |
| Each card | QA, `team-build:qa`: runs the acceptance commands | Haiku |

- **Parallel:** S4-repo runs first. Then S4-time and S4-ci run at the same time. S4-gates and S4-protect run last, in this order.
- **Review:** `house-rules:reviewer` gives one verdict on each local diff.
- **Regulations:** `reg-check:compliance-officer` checks the S4-repo diff: the root rules, the README and `spec/regulations.yaml`.
- **Handover:** at 40 % of its context, an agent commits, saves its branch and returns `handover` with a note.

## Output

| File | Card |
|---|---|
| `pyproject.toml`, `uv.lock`, `Makefile`, `devkit.toml`, `.gitignore`, `AGENTS.md`, `README.md`, `.claude/settings.json` | S4-repo |
| `scripts/timelog.py`, `scripts/tests/test_timelog.py`, `docs/history/timetable.md` | S4-time |
| `.github/workflows/ci.yml`, `.github/pull_request_template.md` | S4-ci |
| `scripts/md_frontmatter.py`, `scripts/tests/test_md_frontmatter.py`, `Makefile` | S4-gates |
| `scripts/structure_lint.py`, `scripts/tests/test_structure_lint.py` | S4-gates |
| `src/AGENTS.md`, `data/AGENTS.md`, `eval/AGENTS.md`, `spec/AGENTS.md`, `docs/AGENTS.md`, `docs/history/AGENTS.md`, `scripts/AGENTS.md` | S4-gates |
| `docs/github-setup.md` | S4-protect |

## Acceptance commands

```bash
make check
make route
uv run python scripts/timelog.py --help
uv run python scripts/structure_lint.py
test -f .github/workflows/ci.yml && test -f docs/github-setup.md
test "$(git ls-files | grep -ciE '\.docx$|(^|/)\.env$')" = 0
```
