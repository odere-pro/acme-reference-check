---
description: "Structured stage prompts that build this product, the rules of the run and the inputs of the build."
tags: [agents, stage-prompt]
timestamp: 2026-12-08T14:59:59Z
---

# stage-prompts

**Bottom line:** this folder holds ten structured prompts that build this product in the order in which it grows. Start a stage only when each acceptance command of the stage before it exits 0.

## Why

A thin prompt that only points at a stage spec of the input pack leaves the goal, the roles and the checks to the agent. The owner asked for prompts with a goal, the context, the constraints, the roles and the way to run the agents. Each prompt ends with acceptance commands, so code decides when a stage is done.

## How

| File | What it holds |
|---|---|
| `00-rules.md` | The rules of every stage prompt, the rules prompt, the fix prompt and the command traps |
| `inputs.md` | Each input: where it is, which stage reads it, which file holds the result |
| `stage-01.md` to `stage-10.md` | One prompt per stage: Goal, Context, Task, Constraints, Roles and agents, Output, Acceptance commands |
| `TODO.md` | The gaps that need a decision of the owner |

- **Order:** stages 1 to 5 write the spec, the rules, the harness and the design. Stages 6 to 10 build, evaluate, present and release.
- **Runner:** start a fresh session per stage. Send the rules prompt of `00-rules.md`, then the stage file. A person types them, or a Workflow script sends them.
- **Pass or fail:** code decides. Each acceptance command exits 0, or the runner sends the fix prompt, 2 times at most, and then stops.
- **Models:** Opus for design and risky code, Sonnet for writing and plain code, Haiku for running commands.
- **Parallel lanes:** cards that share no file run at the same time, each in its own worktree and branch. Merges run one at a time.
- **Handover:** at 40 % of its context, an agent commits, saves its branch and returns `handover` with a note. A fresh agent goes on from the branch, 3 times at most per card.
- **Inputs:** Brief DOCX. See `inputs.md`.
- **Rules:** name no folder `prompts` here. A path in backticks exists in this repo. Each stage file has exactly 7 sections and 120 lines at most.
- **Run:** `uv run python scripts/structure_lint.py` checks this file and `TODO.md`. `make lint-style` checks the STE of each file.
- **Tests:** `scripts/tests/test_structure_lint.py` proves the structure lint. The acceptance commands of each stage file exit 0 in this repo.
- **Docs:** [00-rules.md](00-rules.md), [the stage trail](../history/stages.md), [the feature map](../../src/AGENTS.md).
