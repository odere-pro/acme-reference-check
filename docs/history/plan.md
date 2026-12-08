---
description: "The cards of stages 6 to 10, each with its ID, requirement, files and dependencies."
tags: [plan, history]
timestamp: 2026-12-08T15:31:44Z
---

# Plan: cards of stages 6 to 10

**Bottom line:** this file holds each card of stages 6 to 10 with its ID, requirement, files and deps. The orchestrator plans from this file. The code cards follow the build order of decision S20. A card waits until each card in its "Deps" cell is merged.

| Field | Value |
|---|---|
| Input | `spec/02-compiled-spec.md`, `spec/02-decisions.md`, `docs/system-design.md`, `docs/test-plan.md`; the stage specs 06 to 10 of the input pack |
| Design | [system-design.md](../system-design.md) |
| Tests | [test-plan.md](../test-plan.md) |
| Flow of one card | [CONTRIBUTING.md](../../CONTRIBUTING.md) |
| Packages | `src/`, one top-level package per feature |

## Build order (S20)

| Step | Requirement | What the code does | Card |
|---:|---|---|---|
| 1 | R-M1 | Reads a bundle into one `Referral`. A bad bundle gives `error_code=bad_bundle` | S7-bundle |
| 2 | R-M2 | Loads the checklist. An unknown field fails | S6-config, S7-rules |
| 3 | R-M10 (skeleton) | Writes one audit line per check. The line has no free text | S6-audit |
| 4 | R-M3 | Record check: active medicines, lab age | S7-record |
| 5 | R-M8 | Output contract and the CLI | S7-cli |
| 6 | R-M4 | Masks personal data. The gateway refuses unmasked text | S6-mask, S6-gateway |
| 7 | R-M5 | The model call through the gateway, closed schema | S7-extract |
| 8 | R-M6 | Quote check | S7-validate |
| 9 | R-M7 | Merge, `conflict` and `outdated` | S7-merge |
| 10 | R-M9 | Time limit of 10 s and the rules-only fallback | S7-fallback |

## Folders

| Folder | Feature | Cards |
|---|---|---|
| `src/bundle/` | Bundle adapter | S7-bundle |
| `src/rules/` | Checklist rules and record check | S7-rules, S7-record |
| `src/privacy/` | Mask | S6-mask |
| `src/gateway/` | The one model door | S6-gateway |
| `src/config/` | Load `models.yaml` and the checklist schema | S6-config |
| `src/extract/` | Model extract and the prompt | S7-extract |
| `src/validate/` | Quote check | S7-validate |
| `src/merge/` | Merge of rules, record and model | S7-merge |
| `src/audit/` | Audit line | S6-audit |
| `src/cli/` | CLI and output contract | S7-cli, S7-fallback, S7-audit-wire |

## Split of 3 cards

The stage 7 spec gives `S7-rules` 2 requirements and `S7-cli` 3 requirements. A PR holds 1 requirement ID. Thus this plan splits them. `[Design]`

- `S7-rules` (R-M2, R-M3) becomes `S7-rules` (R-M2) and `S7-record` (R-M3).
- `S7-cli` (R-M8, R-M9, R-M10) becomes `S7-cli` (R-M8), `S7-fallback` (R-M9) and `S7-audit-wire` (R-M10).

The 3 CLI cards touch `src/cli/__main__.py` and `src/pipeline/wiring.py`. Their deps put them in 3 different waves.

## Stage 6: data and foundations

| Card | Kind | Req | Files | Deps |
|---|---|---|---|---|
| S6-data | code | R-M11 | `data/synthetic/bundle-01.json` to `bundle-20.json`, `eval/cases.yaml`, `eval/test.sha256`, `eval/thresholds.yaml`, `src/rules/checklists/cardiology.yaml`, `data/tests/test_data.py` | – |
| S6-mask | code | R-M4 | `src/privacy/`, `src/privacy/tests/test_mask.py`, `src/privacy/tests/fixtures/` | – |
| S6-gateway | code | R-M4 | `src/gateway/`, `src/gateway/tests/test_gateway.py` | S6-mask |
| S6-audit | code | R-M10 | `src/audit/`, `src/audit/tests/test_audit.py` | – |
| S6-config | code | R-M5 | `src/config/`, `src/config/tests/test_config.py` | – |

Waves: S6-data, S6-mask, S6-audit and S6-config first. S6-gateway second.

## Stage 7: core checks

| Card | Kind | Req | Files | Deps |
|---|---|---|---|---|
| S7-bundle | code | R-M1 | `src/bundle/`, `src/bundle/tests/test_bundle.py` | S6-data |
| S7-rules | code | R-M2 | `src/rules/checklist.py`, `src/rules/tests/test_rules.py` | S6-config |
| S7-record | code | R-M3 | `src/rules/record.py`, `src/rules/tests/test_record.py` | S7-rules, S7-bundle |
| S7-extract | code | R-M5 | `src/extract/`, `src/extract/prompts/extract@v1.md`, `src/extract/tests/test_extract.py` | S6-gateway, S6-config |
| S7-validate | code | R-M6 | `src/validate/`, `src/validate/tests/test_validate.py` | S7-extract |
| S7-merge | code | R-M7 | `src/merge/`, `src/merge/tests/test_merge.py` | S7-record, S7-validate |
| S7-cli | code | R-M8 | `src/cli/`, `src/pipeline/wiring.py`, `src/cli/__main__.py`, `src/cli/tests/test_cli.py` | S7-bundle, S7-merge, S6-audit |
| S7-fallback | code | R-M9 | `src/cli/`, `src/pipeline/wiring.py`, `src/cli/tests/test_cli.py` | S7-cli |
| S7-audit-wire | code | R-M10 | `src/cli/`, `src/pipeline/wiring.py`, `src/cli/tests/test_cli.py` | S7-fallback |
| S7-trace | doc | doc | `docs/history/core-trace.md` | S7-audit-wire |

Waves:

1. S7-bundle, S7-rules, S7-extract.
2. S7-record, S7-validate.
3. S7-merge.
4. S7-cli.
5. S7-fallback.
6. S7-audit-wire.
7. S7-trace.

Do not add a rule on `clinical_question` beyond R-M6. Stage 8 finds the first real failure from the eval.

## Stage 8: eval and one fix

| Card | Kind | Req | Files | Deps |
|---|---|---|---|---|
| S8-adapter | code | R-M11 | `eval/evaltask/`, `eval/tests/test_evaltask.py` | S7-trace |
| S8-run1 | code | R-M11 | `eval/RESULTS.before.md`, `eval/calls.jsonl` | S8-adapter |
| S8-fix | code | R-M12 or the failing ID | The module of the cause step and its test | S8-run1 |
| S8-run2 | code | R-M11 | `eval/RESULTS.md`, `eval/calls.jsonl` | S8-fix |
| S8-evidence | doc | R-M11 | `eval/evidence.md` | S8-run2 |

The cards run one after the other. The eval runs 2 times only: in S8-run1 and in S8-run2.

## Stage 9: architecture, guardrails, slides, demo

| Card | Kind | Req | Files | Deps |
|---|---|---|---|---|
| S9-arch | doc | doc | `docs/architecture.md`, `docs/regulations-result.md`, `eval/cost.py`, `eval/tests/test_cost.py` | S8-evidence |
| S9-guard | doc | doc | `docs/guardrails.md` | S8-evidence |
| S9-demo | code | R-M9 | `docs/presentation/demo.md`, `scripts/demo_check.sh`, `scripts/tests/test_demo_check.py`, `Makefile` | S8-evidence |
| S9-slides | doc | doc | `docs/presentation/slides.md`, `scripts/spec_lint.py`, `scripts/tests/test_spec_lint.py` | S9-arch, S9-guard, S9-demo |

Waves: S9-arch, S9-guard and S9-demo first. S9-slides second.

## Stage 10: log, hours, release

| Card | Kind | Req | Files | Deps |
|---|---|---|---|---|
| S10-log | doc | doc | `docs/history/ai-work-log.md`, `docs/history/hours.md`, `docs/history/timetable.md` | S9-slides |
| S10-release | doc | doc | `CHANGELOG.md`, tag `v1.0.0` | S10-log |

The tag `v1.0.0` is not signed. The check is `git tag -l v1.0.0`.

## Shared files

| File | Cards | How the deps keep them apart |
|---|---|---|
| `src/cli/__main__.py`, `src/pipeline/wiring.py`, `src/cli/tests/test_cli.py` | S7-cli, S7-fallback, S7-audit-wire | A chain of deps: 3 waves |
| `eval/calls.jsonl` | S8-run1, S8-run2 | S8-run2 waits for S8-fix |
| `scripts/spec_lint.py` | S9-slides | One card only |
| `Makefile` | S9-demo | One card only |
| `docs/history/timetable.md` | S10-log | One card only. The time logger writes rows outside the PRs |
