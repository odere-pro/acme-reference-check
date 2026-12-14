---
description: "Open items of the project as a whole: the release, the review, the gates and the root config."
tags: [todo, root]
timestamp: 2026-12-09T09:59:52Z
---

# TODO: root

**Bottom line:** 11 open items. Remove an item when it is done.

| Item | Why it is open | Who decides |
|---|---|---|
| Align the package version with the release tag | `pyproject.toml` has `version = "0.1.0"`, and the release tag is `v1.0.0` | owner |
| Get a review from a person | No person reviewed a change. On 2026-12-14, `gh pr list` gives 68 merged PRs and 0 with a review. `docs/guardrails.md` still gives 28 merged PRs, see `docs/TODO.md` | owner |
| Add a GitHub gate for the merge rule | GitHub refused the branch rule on `main` (`docs/github-setup.md` line 9). No GitHub setting stops a merge that breaks the merge rule in `CONTRIBUTING.md`. On 2026-12-14, the GitHub API gives `Branch not protected` for `main` | owner |
| Gate a FAIL row of the regulation checks | `spec/regulations.yaml` has `stage: scaffold`. At that stage, the `regcheck` target in the `Makefile` exits 0 on a FAIL row. | owner |
| Turn on STE level 2 | `devkit.toml` has `ste_level = 1`. Level 2 adds a vocabulary rule, and the installed kit does not ship the vocabulary folder skills/ste/references | owner |
| Block the style lint opt-out | A hand-written Markdown file with a `lint-style: off` line passes `make check`. Rule 14 allows the line in no file. No gate checks it. A check in `scripts/structure_lint.py` can close it | owner |
| Check the items of each `TODO.md` | A `TODO.md` with no item row passes `make lint-structure`. A wrong count in its Bottom line also passes. `todo_problems` in `scripts/structure_lint.py` checks only for an `AGENTS.md` in the same folder | owner |
| Keep the regulation check out of session worktrees | `make regcheck REG=all` in a checkout that holds copies under `.claude/worktrees/` reports GDPR-10 FAIL rows for each copy of `src/gateway/clients.py`. A checkout with no such copy reports no FAIL row. `SKIP_DIRS` in the kit file `devkit_regcheck/checks.py` line 14 does not hold `.claude`, so the fix is in the kit repo `agentic-dev-kit` | owner |
| Correct the evidence text in `README.md` | Line 55 says that the evidence is `null` when the element is missing. `src/merge/findings.py` also gives `null` for an `unclear` finding with source `rule` and for a medicine from the record. Line 55 does not list the field `ehr_hint` | owner |
| Align the test marks with rule 6 | Rule 6 of `AGENTS.md` says that each test mark has the requirement ID. 29 marks have a card ID: `S9-slides` 14, `S2-lint` 9, `S1-lint` 3, and `S1-text`, `S4-repo` and `S9-arch` 1 each. No requirement file defines these card IDs | owner |
| Secure the API before a deployment or real data | `src/api` has basic authentication and an optional TLS pair (ADR 0015), but no sign-on, no access control and no rate limit per caller. [src/api/TODO.md](src/api/TODO.md) lists 17 open security items | owner |
