---
description: "How one change flows: one branch and one PR, test first, the folder docs, the gates of make check and the kit parts."
tags: [contributing, root]
timestamp: 2026-12-08T15:31:13Z
---

# Contributing

**Bottom line:** one card is one branch and one PR. Write the test first. Run `make check` before each push. Merge with a squash only after green CI and a reviewer verdict of `approve`.

| Field | Value |
|---|---|
| Repo | `oleksandrderechei-ai/acme-reference-check`, private |
| Hard rules | [AGENTS.md](AGENTS.md) |
| Feature map | [src/AGENTS.md](src/AGENTS.md) |
| Design | [docs/system-design.md](docs/system-design.md) |
| Patterns: where each one is in the code and how to extend it | [docs/patterns.md](docs/patterns.md) |
| Tests | [docs/test-plan.md](docs/test-plan.md) |
| GitHub setup | [docs/github-setup.md](docs/github-setup.md) |

## How a change flows

1. Name the requirement ID or the doc that the change serves.
2. Make one branch from `main`. Name it with the card ID in lower case, for example `s6-mask`.
3. Read the `AGENTS.md` of each folder that the change touches.
4. Write the failing outcome test first. Mark it with `@pytest.mark.req("R-Mn")`. Run it and see it fail.
5. Write the smallest code that makes the test pass. Write no comments in code.
6. Update the folder docs in the same change. See the next part.
7. Keep the PR at 300 changed production lines or less, and at 1 requirement ID or 1 doc. Run `make slice-check BASE=main REPORT=1`.
8. Run `make check`. It must exit 0 before the push.
9. Push the branch and open the PR. Fill the PR template.
10. Wait for the CI jobs `check` and `privacy`, the reviewer verdict and the compliance check.
11. Merge with `gh pr merge <n> --squash --delete-branch`.

A card that is too big goes back to its author. The `house-rules:slice-plan` skill splits it into 2 or more cards.

## Where a file goes

- **Code:** in the folder of its feature, `src/<feature>/`. A new feature follows the steps in [src/AGENTS.md](src/AGENTS.md).
- **Tests:** in `tests/test_*.py` beside the code, for example `src/merge/tests/`. A tests folder holds only `test_*.py` files and data files. Each test file has its own fakes.
- **Assets:** in the feature that reads them. The prompt is in `src/extract/prompts/` and the checklist is in `src/rules/checklists/`.
- **`AGENTS.md`:** update it when the change makes it false, for example a new file, a new rule or a new command.
- **`TODO.md`:** add an item when the change leaves open work. Give the evidence: a command, or a file and a line. Remove the item when it is done. Delete the file when it has no item.
- **New Markdown file:** start it with the frontmatter block. Run `uv run python -m devkit_context stamp <path> --description "<one sentence>." --tags <kind>,<scope>`. Take the kind and the scopes from `[frontmatter]` in `devkit.toml`. Do not change the timestamp later.

## The gates of make check

| Target | What it checks |
|---|---|
| `lint` | `ruff check` and `ruff format --check` |
| `lint-code` | No comments in Python code and web code, and no comment lines in tracked shell files |
| `lint-tests` | Test determinism and the requirement ID of each test, also of each web test |
| `lint-style` | STE in each Markdown file |
| `lint-structure` | An `AGENTS.md` in each folder that needs one, the tests folders, `TODO.md` beside an `AGENTS.md`, one prompts folder and no old folders |
| `type` | `mypy` in strict mode |
| `test` | The offline tests, with a coverage gate of 85 percent |
| `web-lint` | ESLint, Stylelint, the Prettier check and `astro check` of `web/` |
| `web-test` | The Vitest tests of `web/`, with a coverage gate of 85 percent |
| `web-verify` | The site build, no PII-shaped strings in `web/dist`, the Content Security Policy (CSP) tag and no inline code on each page |
| `pii-scan` | No PII-shaped strings outside synthetic data |
| `secrets` | `gitleaks` over the working tree |
| `docs` | The spec linter and the frontmatter check |
| `regcheck` | The regulation checks of each declared regulation |

`web-lint` and `web-test` need the web tools. Run `make web-setup` once, with the Node.js version of `web/.nvmrc`. The browser tests are not in `make check`: run `make web-e2e`, or `make web-e2e-changed` for the e2e tests that a change can reach.

## The PR body

Write the PR body in STE (Simplified Technical English). It has 3 sections and no other text.

```markdown
## What

<The change in 1 to 3 sentences.>

## Intent

<The requirement ID, and why the change is needed.>

## How to check

1. `<command>`: <expected result>.
2. `<command>`: <expected result>.
```

Do not add an AI attribution line to a PR body or to a commit.

## Commits

- The squash commit title is `<type>: <what>`, 72 characters or less.
- The types are `feat`, `fix`, `docs`, `test`, `chore`, `ci`, `refactor` and `perf`.
- The commit body names the requirement ID and the card ID.
- Commits are not signed.

## Merge rule

An agent merges a PR only when all 3 conditions are true:

1. `gh pr checks <n>` shows `check` and `privacy` green.
2. The `house-rules:reviewer` verdict is `approve`.
3. The `reg-check:compliance-officer` check shows no FAIL.

GitHub refused the branch rule on `main`, because the repo is private on a free plan. Thus each person and each agent obeys this merge rule without a GitHub gate. Do not push to `main` directly.

A third failure of a card moves it to `BLOCKED.md`. The PR stays open as a draft.

## Kit parts that you use

| Kit part | Kind | When to use it |
|---|---|---|
| `house-rules:reviewer` | Agent | Reads one PR diff and gives one verdict |
| `house-rules:tester` | Agent | Writes the failing outcome test of a card |
| `house-rules:slice-plan` | Skill | Splits a card that is too big |
| `reg-check:compliance-officer` | Agent | Runs the regulation checks on a PR diff |
| `reg-check:<id>` | Skill | Checks one regulation, for example `reg-check:gdpr` or `reg-check:osl` |
| `pii-guard:check-privacy` | Skill | Checks a change for personal data before the push |
| `team-build:team-run` | Skill | Works a task file of 2 or more cards until no task is open |

### A round of 2 or more cards

1. Write the cards in one task file, for example `TASKS.md`.
2. Start the round with `/team-build:team-run`. The `[team] mode` in `devkit.toml` is `team`, so the delivery team works the cards.
3. Make one integration branch from `main`. Each card PR merges into it.
4. Run `make eval` one time on the integration branch, after the last card.
5. Open one PR from the integration branch to `main`.

To work the cards in one session, say "solo". To use the role team, say "role team" and give a profile path.

## Before each push

1. Run `make hooks` one time in each clone. See [Git hooks](#git-hooks).
2. While you work, run `make verify` (from card T4). It is the fast loop: it runs only the checks and the tests that your change can reach. `make why FILE=<path>` tells why a file selects its tests. [docs/test-plan.md](docs/test-plan.md) tells how the selector works.
3. Before the push, run the full gate:

```bash
make check
make slice-check BASE=main REPORT=1
git ls-files | grep -ciE '\.docx$|(^|/)\.env$'
```

The last command must print 0.

### When to add the label `ci:full` to a PR

CI on a PR runs only the tests that the change can reach. Add the label `ci:full` to run the full suite in CI when:

- The change touches a shared test fixture or a test helper that many tests read.
- You are not sure that the selector found each test that the change can reach.
- The PR comes before a release.

Run `gh pr edit <n> --add-label ci:full`. [docs/github-setup.md](docs/github-setup.md) lists the full-suite triggers.

## Git hooks

Run `make hooks` one time in each clone. It installs the hooks of `lefthook.yml` with the `lefthook` tool of the dev group in `uv.lock`.

| Hook | What it runs |
|---|---|
| pre-commit | `ruff check` and `ruff format --check` on the staged Python files. `lint_code` when a Python file is staged. `lint_frontmatter` and `lint_style` when a Markdown file is staged. `gitleaks git --staged` |
| pre-push | `make verify`. Before `make verify` is in the `Makefile`, the hook runs `make plan`, or `make lint` when `make plan` is not there |

- The pre-commit commands run in parallel. A typical commit takes less than 10 seconds.
- When `gitleaks` is not installed, the hook skips the scan and shows a message.
- No hook runs an eval.
- `git commit --no-verify` and `git push --no-verify` skip the hooks. CI still runs all gates.
