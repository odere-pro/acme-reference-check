---
description: "The GitHub setup of the repo: the merge settings and the branch rule that GitHub refused."
tags: [github, docs]
timestamp: 2026-12-08T15:24:19Z
---

# GitHub setup

**Bottom line:** the repo `oleksandrderechei-ai/acme-reference-check` is private. `main` is pushed and the merge settings are set. GitHub refused the branch rule on `main`, because a private repo on this plan has no branch protection. This refusal is recorded here and is not a failure of stage 4.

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

## What replaces the rule

- Each agent obeys the merge rule of `AGENTS.md`. From stage 5, each card is one PR. A squash merge needs a green `check` and `privacy`.
- Do not push to `main` directly after stage 4.
- When the plan changes or the repo becomes public, send the same `gh api -X PUT` request again. Then record the new exit code here.
