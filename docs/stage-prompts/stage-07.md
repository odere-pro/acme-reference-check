---
description: "Structured prompt of stage 7: build the core checks R-M1 to R-M10 test first, so that the command refgap check runs on one bundle."
tags: [stage-prompt]
timestamp: 2026-12-08T19:56:44Z
---

# Stage 7: core checks

**Bottom line:** build the rest of R-M1 to R-M10, test first. Code decides each finding, and the model only extracts.

## Goal

The command `refgap check <bundle>` runs on one bundle and prints the output contract. It has a rules-only fallback, one audit line per check and one model door. Stage 8 runs the eval on this command.

## Context

- **Design:** `docs/history/plan.md`, `docs/system-design.md`, `docs/test-plan.md`, `src/AGENTS.md`.
- **Stage 6 output:** the features privacy, gateway, audit and config, the data and the labels.
- **Stage spec:** `PACK/stages/07-core-checks.md`.
- **Final decisions:** each value in `spec/02-decisions.md`, and the build order S20. The default model is `local/gemma4:e4b-mlx` in `models.yaml`.
- **Model door:** temperature 0, `openai_reasoning_effort` set to `none`, no content in traces, 2 retries and a time limit of 10 s.

## Task

1. Build `src/bundle/` test first: read a FHIR R4 bundle into one `Referral` (card S7-bundle, R-M1).
2. Build the checklist rules in `src/rules/` test first, in checklist order (card S7-rules, R-M2).
3. Build the record check in `src/rules/record.py` test first: active medicines and lab age (card S7-record, R-M3).
4. Build `src/extract/` and the prompt `src/extract/prompts/extract@v1.md` test first (card S7-extract, R-M5).
5. Explain the extract prompt in `src/extract/AGENTS.md`: its input, its output schema and its version rule.
6. Build `src/validate/` test first: a quote that is not in the sent text becomes `unclear` (card S7-validate, R-M6).
7. Build `src/merge/` test first: the record wins for facts, and text against record gives `conflict` (card S7-merge, R-M7).
8. Build `src/pipeline/` and `src/cli/` test first: the output contract and the exit codes (card S7-cli, R-M8).
9. Add the rules-only fallback (card S7-fallback, R-M9) and the audit wiring (card S7-audit-wire, R-M10).
10. Add the outcome tests and the real-model tests with the `model` mark (card S7-outcome). Write `docs/history/core-trace.md` (card S7-trace).

## Constraints

- Write the failing outcome test first, with the requirement ID. QA sees it fail. Then write the smallest code that passes.
- Keep each PR at 300 changed lines and 1 requirement ID. If a card is bigger, load `house-rules:slice-plan` and report the split.
- Add no rule on `clinical_question` beyond R-M6. Stage 8 needs the first real failure from the eval.
- Send each model call through `src/gateway/`. Use a fake, a failing and a hanging model in tests. Use no network.
- Put each referral inside `<untrusted_referral>` tags in the prompt. Give the model no tools.
- Give each prompt file a version `@v` in its name. Write no word that starts with "diagnos" and not the word "urgency" in its frontmatter.
- Write 10 or more tests with a failing or hanging model that expect `degraded: true`.
- Give the real-model tests the `model` mark. `make test` and `make check` skip them, and the target `make test-model` runs them.
- Follow "Add a feature" in `src/AGENTS.md` for each new folder: its `AGENTS.md`, its tests and its line in `pyproject.toml`.
- Stop point at minute 85: if the command does not run on one bundle, cut the next item of the cut order.

## Roles and agents

| Step | Role, kit agent | Model |
|---|---|---|
| 1 to 3 | Developer, `team-build:developer` | Sonnet |
| 4 to 9 | Developer, `team-build:developer` | Opus: the model step, the quote check, the merge and the exit codes carry risk |
| 10 | Developer and document author, `team-build:developer`, `team-build:document-author` | Sonnet |
| Each PR | QA, `team-build:qa`: sees the test fail, then runs the gate | Haiku |

- **Parallel:** up to 4 pods. Wave 1 is S7-bundle, S7-rules and S7-extract. Wave 2 is S7-record and S7-validate. Wave 3 is S7-merge.
- **Serial:** S7-cli, S7-fallback, S7-audit-wire, S7-outcome and S7-trace run one after the other, because they share the files of the command line.
- **Review:** `house-rules:reviewer` gives one verdict on each PR. An item of critical or high severity stops the merge.
- **Regulations:** `reg-check:compliance-officer` checks the PRs of S7-extract, S7-validate, S7-cli, S7-fallback and S7-audit-wire.
- **Handover:** at 40 % of its context, an agent commits, saves its branch and returns `handover` with a note.

## Output

| File | Card |
|---|---|
| `src/bundle/` | S7-bundle |
| `src/rules/AGENTS.md`, `src/rules/checklist.py`, `src/rules/tests/test_rules.py` | S7-rules |
| `src/rules/record.py`, `src/rules/tests/test_record.py` | S7-record |
| `src/extract/`, with `src/extract/prompts/extract@v1.md` and `src/extract/AGENTS.md` | S7-extract |
| `src/validate/` | S7-validate |
| `src/merge/` | S7-merge |
| `src/pipeline/`, `src/cli/` | S7-cli, S7-fallback, S7-audit-wire |
| `src/cli/tests/test_cli.py`, `src/cli/tests/test_e2e_model.py`, `Makefile` | S7-outcome |
| `pyproject.toml`: one line in `packages` per new feature folder | Each feature card |
| `docs/history/core-trace.md` | S7-trace |

## Acceptance commands

```bash
make check
make verify
make regcheck REG=all | tail -1 | grep -q 'no violations found'
env -u AUDIT_HMAC_KEY uv run refgap check data/synthetic/bundle-05.json; test "$?" = 3
AUDIT_HMAC_KEY="$(openssl rand -hex 32)" uv run refgap check data/synthetic/bundle-05.json
```
