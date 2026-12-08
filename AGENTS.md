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
7. **Deterministic tests.** Tests use a fixed clock, a fixed seed and the fake model. Tests do not use the network. A real model runs only in `make eval`.
8. **Small modules.** One change has 300 production lines or less. One feature has one folder under `src/`.
9. **Git rules for PRs.** From stage 5, each card is one branch and one PR. Merge with a squash only when CI is green, the reviewer approves and the compliance check has no FAIL. Do not push to `main` directly. Do not add an AI attribution line.
10. **Never read `.env`.** Do not read, print or commit `.env`. Keys come only from the environment that the owner sets.
11. **Feature folders.** One feature is one folder under `src/`, with its code, tests, docs and assets. Each feature folder and each top folder has an `AGENTS.md` with a Bottom line, a Why part and a How part. `make lint-structure` checks the layout.
12. **No comments in code.** Python and shell code has no comments. A docstring stays only when it states a product rule. A TODO item goes in the `TODO.md` of its folder, with its evidence. `make lint-code` checks the code.
13. **Frontmatter on each Markdown file.** Each Markdown file starts with a block of `description`, `tags` and `timestamp`. The timestamp is the creation time and does not change. `make docs` checks the block.
14. **STE in all text.** Write all text in Simplified Technical English (STE). `make lint-style` checks each Markdown file. Only the generated `docs/history/ai-work-log.md` turns the lint off.

## Before each commit

```bash
make check
```

The command must exit 0.
