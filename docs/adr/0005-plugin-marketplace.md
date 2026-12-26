---
description: "The decision to get the rules, hooks and skills of development from one plugin marketplace that is pinned to a tag."
tags: [adr, docs, agents]
timestamp: 2026-12-10T10:23:09Z
---

# ADR 0005: one pinned plugin marketplace for development

**Bottom line:** the repo pins one plugin marketplace, `agentic-dev-kit` at one version, and turns on 6 named plugins. Each person and each agent gets the same rules, hooks and skills from one version. This makes the setup one step and gives feedback at the time of the action.

| Field | Value |
|---|---|
| Status | Accepted |
| Date | 2026-12-10 |
| Requirement | None. The tools of development do not change the behaviour of the product |
| Source | `.claude/settings.json`, `docs/usage.md`, `AGENTS.md` (layers L1 and L4) |

## Context

The rules of work, the hooks, the lints and the skills are the same in many repos. A copy in each repo drifts from the other copies. A rule in a doc does not stop an agent at the time of a tool call. A new person or a new agent must get the full setup in one step, without a long guide.

## Options

1. **Rules as text only.** `AGENTS.md` and `CLAUDE.md` hold the rules. No hook stops a bad action, and no skill holds the steps of a task. An agent can miss a rule.
2. **A copy of the kit in each repo.** The scripts, hooks and skills are files in this repo. The copy works offline, but each copy drifts, and a fix must go to each repo.
3. **A marketplace on its `main` branch.** Each start gets the newest kit. A change in the kit can make `make check` fail here without a change in this repo.
4. **A marketplace pinned to a tag, with a closed list of plugins.** Each start gets the same kit. An upgrade is one change in this repo.

## Decision

Option 4.

- `extraKnownMarketplaces` in `.claude/settings.json` names `odere-pro/agentic-dev-kit` at one `ref`. The `ref` is commit `7961adf` (kit version 0.4.0, no tag yet). `pyproject.toml` pins the Python package `agentic-dev-kit` at the same commit.
- `enabledPlugins` turns on 6 plugins by name:

| Plugin | Role |
|---|---|
| `house-rules` | The rules of work, the `reviewer` and `tester` agents, and the skills `slice-plan`, `verify`, `build-step` and `ste` |
| `reg-check` | One skill for each regulation and the `compliance-officer` agent |
| `pii-guard` | Hooks and a scan that stop personal data, and the skill `check-privacy` |
| `gateway-guard` | A hook that stops a model call or a model host outside the gateway |
| `eval-kit` | The eval runner, the label check and the frozen test split |
| `team-build` | The role agents of a team run |

- The `deny` list for `.env` stays in the same file (hard rule 10).
- The repo does not use a plugin that is not on the list.
- A new plugin or a new tag is one change in its own PR. The PR needs a green `make check`.

## Consequences

- **One-step setup.** A person clones the repo and trusts the folder. The agent then has the rules, hooks and skills. `make setup` installs the Python tools.
- **Faster feedback.** A hook stops a bad action at the time of the tool call. The fault does not wait for `make check` or for CI.
- **Smaller context.** An agent loads a skill only for its task (layer L4). `AGENTS.md` stays short.
- **One source of truth.** The lints in `make check` and the plugins come from the same tag, so they agree.
- **A supplier dependency.** The kit is one GitHub repo. The first start needs the network to get it. The NIS2 supplier rules apply to it.
- **Upgrades are not free.** A new tag needs a full `make check` and a review by a person. The change log of the kit tells what changed.
