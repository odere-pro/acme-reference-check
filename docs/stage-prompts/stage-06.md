---
description: "Structured prompt of stage 6: copy the eval data from the pack and build the features privacy, gateway, audit and config. The build clock starts."
tags: [stage-prompt]
timestamp: 2026-12-08T15:36:09Z
---

# Stage 6: data and foundations

**Bottom line:** bring the eval set into git and build the safety foundations before the core checks. The build clock starts here.

## Goal

The repo holds the 20 synthetic bundles, the labels, the frozen test split, the thresholds and the checklist, byte for byte from the pack. It also holds the features privacy, gateway, audit and config. Stage 7 builds each core check on these foundations, and each check meets its test at once.

## Context

- **Design:** `docs/history/plan.md`, `docs/system-design.md`, `docs/test-plan.md`, `src/AGENTS.md`.
- **Pack:** `PACK/data/synthetic/`, `PACK/eval/cases.yaml`, `PACK/eval/test.sha256`, `PACK/eval/thresholds.yaml`, `PACK/checklist/cardiology.yaml`.
- **Stage spec:** `PACK/stages/06-data-and-foundations.md`, with the case mix of the 20 cases.
- **Final decisions:** the labels are final, so the stage has no owner review and no freeze step. 15 cases are dev and 5 are test.
- **Models:** `models.yaml` from stage 3. The gateway reads its routes there.

## Task

1. Run `make worklog-start` before the first card. Code starts the clock, not a model.
2. Copy the bundles, the eval files and the checklist from the pack without a byte change (card S6-data, R-M11).
3. Write `data/tests/test_data.py`: 20 cases, the tag counts, 15 dev and 5 test, valid FHIR R4B, no `draft` label.
4. Build `src/privacy/` test first: mask the name, the personal identity number, the phone and the address (card S6-mask, R-M4).
5. Build `src/gateway/` test first: the one model door (card S6-gateway, R-M4).
6. Make the gateway refuse unmasked personal data and each host that is not on the allowlist.
7. Build `src/audit/` test first: one audit line per check, with the fields of the design (card S6-audit, R-M10).
8. Build `src/config/` test first: load `models.yaml` and the checklist with closed schemas (card S6-config, R-M5).
9. Give each feature folder an `AGENTS.md`, an `__init__.py`, its code and `tests/test_*.py`. Follow "Add a feature" in `src/AGENTS.md`.
10. Set `stage: build` in `spec/regulations.yaml` in the last card. Add one work-log row per card with `make worklog-add`.

## Constraints

- Change no byte of `data/synthetic/`, `eval/cases.yaml`, `eval/test.sha256` or `eval/thresholds.yaml`.
- Check the test hash with `make test-hash`. The file holds a bare digest, so `shasum -c` cannot pass.
- Keep personal-data-shaped text only in `data/synthetic/` and `src/privacy/tests/fixtures/`.
- Put no free text in the audit line. Without `AUDIT_HMAC_KEY`, exit 3 with `audit_key_missing`. Give the key no default value.
- Name no model in code. Fail on an unknown field in a config file.
- Use a fake model, a fixed clock and a fixed seed in tests. Use no network.
- Put only `test_*.py` files and data files in a tests folder: no `conftest.py`, no helper module, no `__init__.py`.
- Write no comments. Keep a docstring only when it states a product rule.
- Stop point at minute 45: if the cards are not merged, cut the next item of the cut order. The order is page, model ladder, second specialty, HL7.

## Roles and agents

| Step | Role, kit agent | Model |
|---|---|---|
| 1 | Runner or QA: runs `make worklog-start` | Haiku |
| 2, 3 | Developer, `team-build:developer` | Sonnet: a copy and its tests |
| 4 to 6 | Developer, `team-build:developer` | Opus: personal data and the model door carry risk |
| 7 | Developer, `team-build:developer` | Opus: the audit line is a regulation control |
| 8 | Developer, `team-build:developer` | Sonnet |
| Each PR | QA, `team-build:qa`: sees the test fail, then runs the gate | Haiku |

- **Parallel:** up to 4 pods: S6-data, S6-mask, S6-audit and S6-config. S6-gateway starts after S6-mask is merged.
- **Review:** `house-rules:reviewer` gives one verdict on each PR diff. Merges run one at a time. Each feature card adds one line to `pyproject.toml`, so solve a conflict there with `git merge main`.
- **Regulations:** `reg-check:compliance-officer` checks the PRs of S6-data, S6-mask, S6-gateway and S6-audit. Run `pii-guard:check-privacy` before each push.
- **Handover:** at 40 % of its context, an agent commits, saves its branch and returns `handover` with a note.

## Output

| File | Card |
|---|---|
| `data/synthetic/`, `data/tests/test_data.py`, `data/AGENTS.md` | S6-data |
| `eval/cases.yaml`, `eval/test.sha256`, `eval/thresholds.yaml`, `src/rules/checklists/cardiology.yaml` | S6-data |
| `src/privacy/`, with `src/privacy/tests/fixtures/planted_identity.json` | S6-mask |
| `src/gateway/` | S6-gateway |
| `src/audit/` | S6-audit |
| `src/config/` | S6-config |
| `pyproject.toml`: one line in `packages` per new feature folder | Each feature card |
| `spec/regulations.yaml` | The last card of the stage |

## Acceptance commands

```bash
make check
make label-check
make test-hash
make pii-scan
make verify
diff -r "$PACK/data/synthetic" data/synthetic
for f in cases.yaml test.sha256 thresholds.yaml; do cmp -s "$PACK/eval/$f" "eval/$f" || exit 1; done
```
