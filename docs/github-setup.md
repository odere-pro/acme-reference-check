---
description: "The GitHub setup of the repo: the merge settings, the branch rule that GitHub refused, and the ruleset on main."
tags: [github, docs]
timestamp: 2026-12-08T15:24:19Z
---

# GitHub setup

**Bottom line:** the repo `odere-pro/acme-reference-check` is public now. On 2026-12-14 a ruleset on `main` makes the merge rule a GitHub gate. It asks for a PR, green `check` and `privacy` checks and a squash merge. It stops a force push and a delete. The older branch rule failed on 2026-12-08, because the repo was private on a free plan.

| Field | Value |
|---|---|
| Repo | `oleksandrderechei-ai/acme-reference-check`, private |
| Card | S4-protect |
| Date | 2026-12-08 |
| Commits | Unsigned. The branch rule does not ask for signed commits |
| Record rule | Commands and exit codes only. No token and no account detail |

## Public-repo checks before the push

| Command | Exit code |
|---|---:|
| `make pii-scan` | 0 |
| `gitleaks detect --no-banner` | 0 |
| `git ls-files \| grep -ciE '\.docx$\|(^\|/)\.env$'` | 0 (it printed 0) |

## Repo, push and merge settings

| Command | Exit code |
|---|---:|
| `gh repo create oleksandrderechei-ai/acme-reference-check --private --source . --remote origin --description "..."` | 0 |
| `git push -u origin main` | 0 |
| `gh api -X PATCH repos/oleksandrderechei-ai/acme-reference-check -F allow_squash_merge=true -F allow_merge_commit=false -F allow_rebase_merge=false -F delete_branch_on_merge=true` | 0 |

## Branch rule on `main`

| Command | Exit code |
|---|---:|
| `gh api -X PUT repos/oleksandrderechei-ai/acme-reference-check/branches/main/protection --input -` | 1 |

GitHub refused the rule with HTTP 403. The message says that a private repo needs a paid plan for branch protection. The repo stays private, as the owner decided.

The request asked for these values:

```json
{
  "required_status_checks": { "strict": false, "contexts": ["check", "privacy"] },
  "enforce_admins": false,
  "required_pull_request_reviews": { "required_approving_review_count": 0 },
  "restrictions": null,
  "required_linear_history": true,
  "allow_force_pushes": false,
  "allow_deletions": false
}
```

## Ruleset on `main` (2026-12-14)

The repo moved to `odere-pro/acme-reference-check` and is public. A public repo can have a branch rule and a ruleset on the free plan. The owner chose a ruleset with 0 approvals, because GitHub does not let the author approve the PR of the author.

| Command | Exit code |
|---|---:|
| `gh api repos/odere-pro/acme-reference-check/branches/main/protection` (before) | 1 (`Branch not protected`) |
| `gh api repos/odere-pro/acme-reference-check/rulesets` (before) | 0 (`[]`) |
| `gh api -X POST repos/odere-pro/acme-reference-check/rulesets --input -` | 0 (ruleset `main`, ID 29523510, active) |
| `gh api repos/odere-pro/acme-reference-check/rules/branches/main` | 0 (4 rules) |

| Rule | Value |
|---|---|
| Target | The default branch (`main`). No bypass actor |
| `pull_request` | A PR is necessary. 0 approvals. Squash merge only |
| `required_status_checks` | `check` and `privacy` of GitHub Actions must pass |
| `non_fast_forward` | No force push |
| `deletion` | `main` cannot be deleted |

- The branch protection API still gives `Branch not protected`, because a ruleset is not a branch rule. Use `gh api repos/odere-pro/acme-reference-check/rules/branches/main` to see the rules.
- The ruleset does not ask for a review by a person. The root `TODO.md` keeps this item open.

## Before the ruleset

- Each agent obeys the merge rule of `AGENTS.md`. From stage 5, each card is one PR. A squash merge needs a green `check` and `privacy`.
- Do not push to `main` directly after stage 4.
- When the plan changes or the repo becomes public, send the same `gh api -X PUT` request again. Then record the new exit code here.

## CI: change-scoped tests and the full suite (R-S7)

On a PR, `ci` runs only the tests that the change can reach (from card T6). [test-plan.md](test-plan.md) tells how the selector chooses them. `ci` runs the full suite on these 3 triggers:

| Trigger | How to start it |
|---|---|
| A push to `main` | The squash merge of a PR |
| The label `ci:full` on a PR (from card T6) | `gh pr edit <n> --add-label ci:full` |
| A manual run with the input `suite=full` (from card T6) | `gh workflow run ci.yml -f suite=full --ref <branch>` |

- The required checks of the ruleset keep the names `check` and `privacy`. The other tasks of `ci` are not required checks.
- No task of `ci` runs an eval. Evals are local only: `make eval-check`.

### Owner action: make the label

The label `ci:full` must exist before a PR can use it. The owner makes it one time:

```bash
gh label create ci:full --description "Run the full test suite in CI" --color B60205
```

## Pages deploy and rollback

- The `pages` workflow starts after a green `ci` run of a push to `main`. It deploys the `site-dist` artifact of that run. These are the same bytes that `ci` tested. It does not build the site again.
- The `deploy` step makes a provenance attestation of the Pages tarball before the deploy.

To deploy an older commit of `main`:

1. Find the full commit SHA (40 hex characters): `git log --format=%H origin/main`.
2. Run `gh workflow run pages.yml -f ref=<SHA>`.
3. The workflow checks the SHA format. It checks that the commit is on `main`. Then it runs `make web-verify` at that commit and deploys the result.
4. Do `gh run watch` and make sure that the run is green.

To verify the provenance of a deploy, download the `github-pages` artifact of the `pages` run (`gh run download <run-id> -n github-pages`). Then run `gh attestation verify artifact.tar --repo odere-pro/acme-reference-check`. The command must exit 0.
