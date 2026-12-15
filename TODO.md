---
description: "Open items of the project as a whole: the release, the review, the gates and the root configuration."
tags: [todo, root]
timestamp: 2026-12-09T09:59:52Z
---

# TODO: root

**Bottom line:** 4 open items. Remove an item when it is done.

| Item | Why it is open | Who decides |
|---|---|---|
| Get a review from a person | No person reviewed a change. On 2026-12-15, `gh pr list` gives 73 merged PRs in this repo and 0 with a review. The Measured PR signals table of `docs/guardrails.md` holds the counts. The ruleset on `main` asks for 0 approvals, because the author cannot approve the PR of the author (`docs/github-setup.md`). An agent cannot close this item | owner |
| Gate a FAIL row of the regulation checks | `spec/regulations.yaml` has `stage: scaffold`. At that stage, the `regcheck` target in the `Makefile` exits 0 on a FAIL row. The stage `build` gates a FAIL row, but on 2026-12-14 it gives 4 new FAIL rows for PDL-01 and AIA-04: the kit files `devkit_regcheck/rules/pdl.py` line 11 and `devkit_regcheck/rules/ai_act.py` line 62 look for the name `AuditWriter` and do not read `audit_call = "write_line"` of `devkit.toml`. The stage `build` also turns on the code rules that `scaffold` skips. The fix is in the kit repo `agentic-dev-kit`, or a rename of the audit writer in `src/audit` | owner |
| Keep the regulation check out of session worktrees | `make regcheck REG=all` in a checkout that holds copies under `.claude/worktrees/` reports GDPR-10 FAIL rows for each copy of `src/gateway/clients.py`. `code_bases` in the kit file `devkit_regcheck/checks.py` line 92 scans the app folder, which is the repo root (`apps = ["."]`). `py_files` skips only the names of `SKIP_DIRS` (line 12), which has no `.claude`. `devkit.toml` has no `[regcheck]` exclude key, and `[lints] skip` is not read by `regcheck`. The fix is in the kit repo `agentic-dev-kit` | owner |
| Secure the API before a deployment or real data | `src/api` has basic authentication and an optional TLS pair (ADR 0015), but no sign-on, no access control and no rate limit per caller. [src/api/TODO.md](src/api/TODO.md) lists 17 open security items | owner |
