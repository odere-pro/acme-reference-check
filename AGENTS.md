---
description: "The 14 hard rules of the repo, the context layers that each agent reads and a map of the top folders."
tags: [agents, root]
timestamp: 2026-12-08T15:21:16Z
---

# AGENTS

**Bottom line:** each agent and each person obeys these 14 hard rules. A change that breaks a rule does not merge. `make check` finds many violations in code. The reviewer finds the other violations.

## Why

The referral check reads patient data and calls a model. These rules keep personal data out of models and logs and keep each fact in code. They also keep each change small, traced and easy to review.

## How

### Hard rules

1. **Synthetic data only.** Use only the synthetic data in this repo. Do not add real patient data. Do not add a real name, a real personal identity number or a real address.
2. **One model door.** Each model call goes through the gateway in `src/gateway/`. Do not import a provider library in other code. Do not call a model host directly.
3. **Code before model.** Code decides the facts. The model only finds text and gives an exact quote. Code checks each quote before the output uses it.
4. **No content in logs.** A log line, an audit line or a trace has no referral text and no record text. Write IDs, codes, counts and times only.
5. **Declared regulations.** `spec/regulations.yaml` lists each regulation that applies. Run `make route` and `make regcheck` after a change to the scope.
6. **Traced requirements.** Each change names one requirement ID or one doc. Each test has a `pytest.mark.req` mark with the requirement ID.
7. **Deterministic tests.** Tests use a fixed clock, a fixed seed and the fake model. Tests do not use the network. A real model runs only in `make eval` and in the opt-in `make test-model` (tests with the `model` mark). `make test` and `make check` skip them.
8. **Small modules.** One change has 300 production lines or less.
9. **Git rules for PRs.** Each card is one branch and one PR. Merge with a squash only when CI is green, the reviewer approves and the compliance check has no FAIL. Do not push to `main` directly. Do not add an AI attribution line.
10. **Never read `.env`.** Do not read, print or commit `.env`. Keys come only from the environment that the owner sets.
11. **Feature folders.** One feature is one folder under `src/`, with its code, tests, docs and assets. Each feature folder and each top folder has an `AGENTS.md` with a Bottom line, a Why part and a How part. `make lint-structure` checks the layout.
12. **No comments in code.** Python and shell code has no comments. A docstring stays only when it states a product rule. A TODO item goes in the `TODO.md` of its folder, with its evidence. `make lint-code` checks the code.
13. **Frontmatter on each Markdown file.** Each Markdown file starts with a block of `description`, `tags` and `timestamp`. The timestamp is the creation time and does not change. `make docs` checks the block.
14. **STE in all text.** Write all text in Simplified Technical English (STE) (architecture decision record (ADR) [0006](docs/adr/0006-simplified-technical-english.md)). `make lint-style` checks each Markdown file. No file turns the lint off.

### Context layers

Each agent reads only the layers that its task needs. Start at L0 and stop at the first layer that answers the question.

| Layer | What | Where |
|---|---|---|
| L0 | This file: the hard rules | `AGENTS.md` |
| L1 | The kit rules | The `house-rules`, `reg-check` and `pii-guard` plugins |
| L2 | The rules of the folder that a change touches | The `AGENTS.md` of that folder, and its `TODO.md` when it has open items |
| L3 | The spec, the design and the patterns | `spec/` and `docs/`, first `docs/system-design.md`, `docs/patterns.md` and `docs/test-plan.md` |
| L4 | The kit skills | `house-rules:slice-plan`, `house-rules:verify`, `reg-check:<id>`, `pii-guard:check-privacy` |

- Do not read a full layer when one file answers the question.

### Folders

| Folder | What it holds |
|---|---|
| `src/` | The code: one top-level package per feature. [src/AGENTS.md](src/AGENTS.md) has the feature map and the call order |
| `data/` | The synthetic FHIR bundles and the tests of the data |
| `eval/` | The labelled cases, the pass thresholds and the results of the real-model runs |
| `spec/` | The requirements, the decisions, the regulations and the models |
| `docs/` | The design, the test plan and the decision records |
| `ops/` | The Prometheus alert rules of the runbook alarms |
| `scripts/` | The tools that check the docs and the folder structure, and the tools that write the site data |
| `web/` | The Astro site. Its look comes from the npm package `ui-components-kit`. [web/AGENTS.md](web/AGENTS.md) has the layout. GitHub Pages deploys `web/dist` |

### Kit parts

[CONTRIBUTING.md](CONTRIBUTING.md) tells how a change flows and when to use each kit part: `house-rules:reviewer`, `house-rules:tester`, `reg-check:<id>` and `pii-guard:check-privacy`.

### Before each commit

```bash
make check
```

The command must exit 0.
