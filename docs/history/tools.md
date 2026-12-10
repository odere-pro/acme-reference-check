---
description: "The tools of the build: the job of each tool, its approval status and the file that shows its use."
tags: [history, record]
timestamp: 2026-12-09T22:14:54Z
---

# Tools

**Bottom line:** 7 tools did the work of this build. One Claude Code session per stage built the cards. No role agent of the kit was available to the stage sessions. Each row names the job, the approval status and a file that shows the use.

| Tool | Job | Approval status | Evidence |
|---|---|---|---|
| Claude Code, main session | Read each stage prompt, planned the cards, wrote the code and the tests first, and merged after a green CI | The owner approved it for this prototype, with synthetic data only. Acme approval: not asked | [docs/history/stages.md](stages.md), [docs/stage-prompts/00-rules.md](../stage-prompts/00-rules.md) |
| Sub-agents and workflows | Did research, checks and QA in parallel. The QA agent found 3 problems after the run | Same as the main session. They are general agents, not the role agents of the kit | [docs/history/hours.md](hours.md), section "Total development time" |
| The local model through `src/gateway` | Found text in the referral and gave an exact quote. Code checked each quote. It ran the eval cases | Local only: no data leaves the laptop. The gateway refuses each host that `models.yaml` does not list | [src/gateway/door.py](../../src/gateway/door.py), [models.yaml](../../models.yaml), [eval/calls.jsonl](../../eval/calls.jsonl) |
| Kit hooks and lints | Stopped PII, secrets, comments in code and calls outside the gateway. Checked STE and the regulations | The kit `agentic-dev-kit` at tag `v0.3.0`, pinned in `uv.lock` | [.claude/settings.json](../../.claude/settings.json), [devkit.toml](../../devkit.toml), [Makefile](../../Makefile) |
| mypy, ruff and pytest | Type check, lint and the offline tests with a coverage gate of 85 % | Open source, pinned in `uv.lock` | [pyproject.toml](../../pyproject.toml), [.github/workflows/ci.yml](../../.github/workflows/ci.yml) |
| gh | Opened and merged the PRs, read the CI runs and measured the PR counts | The owner's GitHub account | [docs/guardrails.md](../guardrails.md), section "Measured PR signals", [docs/github-setup.md](../github-setup.md) |
| gitleaks | Scanned the working tree for secrets in `make check` | Open source, installed on the laptop | [Makefile](../../Makefile), target `secrets` |

## What the tools did not do

- No tool set the thresholds, the labels, the intended purpose or the release. The owner keeps these decisions.
- No tool gave a reviewer verdict on a PR. [docs/guardrails.md](../guardrails.md) records this gap.
