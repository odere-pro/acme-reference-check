---
description: "The reviews of code diffs. Each review names who did it, and an agent review is never a person's review."
tags: [agents, docs]
timestamp: 2026-12-09T23:59:00Z
---

# reviews

**Bottom line:** this folder holds the reviews of code diffs. Each review names its reviewer. An agent review does not replace the review of a person.

## Why

No PR of the build had a reviewer verdict from a person. A review that an agent writes is still useful, but it must not look like the review of a person.

## How

| File | What it holds |
|---|---|
| `agent-review.md` | The agent review of the 2 changes to the validate step: the question rule and the checker-talk rule |
| `2026-12-pattern-review.md` | The agent review of the design patterns at `b709559`: the gaps between each stated pattern and the code, and the slice plan for the fixes |

- **Name:** each file says "agent review" or the name of the person.
- **Verdict:** each verdict is "keep", "change" or "revert", with the reason and the open items.
- **Sources:** each verdict cites the code and the tests, not the commit hash.
