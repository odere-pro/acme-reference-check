---
description: "Open items of the project as a whole: the release, the review, the gates and the root configuration."
tags: [todo, root]
timestamp: 2026-12-09T09:59:52Z
---

# TODO: root

**Bottom line:** 8 open items. Remove an item when it is done.

| Item | Why it is open | Who decides |
|---|---|---|
| Get a review from a person | No person reviewed a change. On 2026-12-14, `gh pr list` gives 69 merged PRs in this repo and 0 with a review. The Measured PR signals table of `docs/guardrails.md` holds the counts | owner |
| Add a GitHub gate for the merge rule | GitHub refused the branch rule on `main` (the Bottom line of `docs/github-setup.md`). No GitHub setting stops a merge that breaks the merge rule in `CONTRIBUTING.md`. On 2026-12-14, the GitHub API gives `Branch not protected` for `main` | owner |
| Gate a FAIL row of the regulation checks | `spec/regulations.yaml` has `stage: scaffold`. At that stage, the `regcheck` target in the `Makefile` exits 0 on a FAIL row. | owner |
| Block the style lint opt-out | A hand-written Markdown file with a `lint-style: off` line passes `make check`. Rule 14 allows the line in no file. No gate checks it. A check in `scripts/structure_lint.py` can close it | owner |
| Check the items of each TODO file | A `TODO.md` with no item row passes `make lint-structure`. A wrong count in its Bottom line also passes. `todo_problems` in `scripts/structure_lint.py` checks only for an `AGENTS.md` in the same folder | owner |
| Keep the regulation check out of session worktrees | `make regcheck REG=all` in a checkout that holds copies under `.claude/worktrees/` reports GDPR-10 FAIL rows for each copy of `src/gateway/clients.py`. A checkout with no such copy reports no FAIL row. `SKIP_DIRS` in the kit file `devkit_regcheck/checks.py` does not hold `.claude`, so the fix is in the kit repo `agentic-dev-kit` | owner |
| Align the test marks with rule 6 | Rule 6 of `AGENTS.md` says that each test mark has the requirement ID. 29 marks have a card ID: `S9-slides` 14, `S2-lint` 9, `S1-lint` 3, and `S1-text`, `S4-repo` and `S9-arch` 1 each. No requirement file defines these card IDs | owner |
| Secure the API before a deployment or real data | `src/api` has basic authentication and an optional TLS pair (ADR 0015), but no sign-on, no access control and no rate limit per caller. [src/api/TODO.md](src/api/TODO.md) lists 17 open security items | owner |
