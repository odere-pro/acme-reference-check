---
description: "Open items of the project as a whole: the release, the review, the gates and the root config."
tags: [todo, root]
timestamp: 2026-12-09T09:59:52Z
---

# TODO: root

**Bottom line:** 12 open items. Remove an item when it is done.

| Item | Why it is open | Who decides |
|---|---|---|
| Align the package version with the release tag | `pyproject.toml` has `version = "0.1.0"`, and the release tag is `v1.0.0` | owner |
| Get a review from a person | No person reviewed a change. `docs/history/stages.md` lines 184 and 240 record no reviewer verdict on the PRs | owner |
| Add a GitHub gate for the merge rule | GitHub refused the branch rule on `main` (`docs/github-setup.md` line 9). No GitHub setting stops a merge that breaks the merge rule in `CONTRIBUTING.md` | owner |
| Gate a FAIL row of the regulation checks | `spec/regulations.yaml` has `stage: scaffold`. At that stage, the `regcheck` target in the `Makefile` exits 0 on a FAIL row. Today the checks find no FAIL row | owner |
| Turn on STE level 2 | `devkit.toml` has `ste_level = 1`. Level 2 adds a vocabulary rule, and the installed kit does not ship the vocabulary folder skills/ste/references | owner |
| Remove the old paths from the comments of `models.yaml` | Lines 2 and 3 of `models.yaml` name shared/src/caseshared/gateway/config.py and spec/09-tech-stack.md. Neither file exists. `spec/regulation-profile.yaml` cites `models.yaml:207`, so a removed line moves that pointer | owner |
| Block the style lint opt-out | A hand-written Markdown file with a `lint-style: off` line passes `make check`. Rule 14 allows the line only in `docs/history/ai-work-log.md`. No gate checks it. A check in `scripts/structure_lint.py` can close it | owner |
| Pin the creation timestamp | A changed `timestamp` value passes `make docs`. Rule 13 says that the timestamp does not change. `timestamp_problems` in `scripts/md_frontmatter.py` checks only the format | owner |
| Check the items of each `TODO.md` | A `TODO.md` with no item row passes `make lint-structure`. A wrong count in its Bottom line also passes. `todo_problems` in `scripts/structure_lint.py` checks only for an `AGENTS.md` in the same folder | owner |
| Keep the regulation check out of session worktrees | `make regcheck REG=all` in a checkout that holds copies under `.claude/worktrees/` reports GDPR-10 FAIL rows for each copy of `src/gateway/clients.py`. A checkout with no such copy reports no FAIL row | owner |
| Correct the evidence text in `README.md` | Line 56 says that the evidence is `null` when the element is missing. `src/merge/findings.py` also gives `null` for an `unclear` finding with source `rule` and for a medicine from the record. Line 56 does not list the field `ehr_hint` | owner |
| Align the test marks with rule 6 | Rule 6 of `AGENTS.md` says that each test mark has the requirement ID. 30 marks have a card ID such as `S9-slides`. `scripts/tests/test_md_frontmatter.py` line 7 has `R02-frontmatter`, and no file defines it | owner |
