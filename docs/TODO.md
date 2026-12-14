---
description: "Open items of docs."
tags: [todo, docs]
timestamp: 2026-12-08T21:18:42Z
---

# TODO: docs

**Bottom line:** 3 open items. Remove an item when it is done.

| Item | Why it is open | Who decides |
|---|---|---|
| Change the audit field count to 15 | ADR 0020 adds `key_id`, so the audit line has 15 fields (`audit_fields` in `devkit.toml`). `docs/test-plan.md` line 90 and `docs/architecture.md` line 115 say 14 | owner |
| List ADR 0020 as accepted | ADR 0020 has the status Accepted, and the code writes `key_id` in each audit line. `docs/system-design.md` line 14 lists it under Proposed. The `description` of the ADR also says "proposed" | owner |
| Update the PR counts in `docs/guardrails.md` | Lines 38 to 42 give 28 merged PRs and "not captured" after v1.0.0. On 2026-12-14, `gh pr list` gives 68 merged PRs, and 0 with a review | owner |
