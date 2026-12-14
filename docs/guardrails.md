---
description: "The 8 guardrails of the agent work, each with a command, an exit code and a measured number."
tags: [guardrails, docs]
timestamp: 2026-12-08T21:03:43Z
---

# Guardrails and team

**Bottom line:** 8 guardrails keep the work of the agents safe. Each row has a command, its exit code and the measured number of this repo. The logs are in `out/gate-<name>.log`. One gap is open: no PR has a reviewer verdict on GitHub. The mutation score is 94.9 %, over the gate of 80 %.

| Field | Value |
|---|---|
| Part | Part 5 of the presentation, about 6 min |
| Measured on | `main` after S8-evidence merged, 2026-12-08 |
| Repo | `oleksandrderechei-ai/acme-reference-check`, private |
| Logs | `out/gate-*.log`. The folder `out/` is not in Git. Run the commands again to make the logs |
| Next file | [docs/presentation/slides.md](presentation/slides.md), slides 11 and 12 |

## Guardrails with baselines

| Guardrail | Check | Command | Exit | Measured baseline | Log |
|---|---|---|---:|---|---|
| The author owns each line | Reviewer verdict on each PR. A person owns the release | `gh pr list --state merged` | 0 | See the Measured PR signals table: no merged PR has a review on GitHub. Review rounds: 0 | `out/gate-prs.log` |
| Small slices | 300 changed lines and 1 requirement per PR | `make slice-check BASE=main REPORT=1` | 0 | `lines=0/300 ids=0/1` on the open work. On GitHub, 47 merged PRs have more than 300 changed lines of all kinds (Measured PR signals table). The maximum is 3961, the S6-data PR with synthetic data | `out/gate-slice-check.log`, `out/gate-prs.log` |
| Tests first, traced | Each Must has a test or an eval threshold | `make verify` (kit 0.3, removed in kit 0.4) | 0 | 12 of 12 Musts have tests. 11 Musts: `intent not approved`. R-M11: `eval failed` (dev split). 3 Shoulds: `not built` | `out/gate-verify.log` |
| Test quality | Mutation score. Gate 80 %, target 90 % | `make mutation` | 0 | 94.9 %: 258 of 272 mutants killed in `src/validate/`, `src/merge/` and `src/rules/`. 14 survivors | `docs/mutation.md` |
| Test determinism | No sleep, network or unseeded random in tests | `make lint-tests` | 0 | 0 problems in 17 test files | `out/gate-lint-tests.log` |
| One model door | A model call outside the gateway fails | `make ai-inventory`, `gateway-guard` hook | 0 | 0 call sites and 0 problems on 13 Dec. Since ADR 0007, the models file lists 4 models, and only the local default model is a fallback | `out/gate-ai-inventory.log` |
| No personal data | Hooks and a scan | `make pii-scan`, `make secrets` | 0, 0 | 0 PII-shaped strings outside synthetic data. No leaks found | `out/gate-pii-scan.log`, `out/gate-secrets.log` |
| Prototype label | Intended purpose and "synthetic data only" in the README | `make regcheck REG=mdr` | 0 | FAIL 10, PASS 2, REVIEW 2. The 10 FAIL rows were MDR-03 on the stage trail records in the old folder docs/prompts. The stage is `scaffold`, thus no gate. A later change removed the records, and the command gives PASS 3, REVIEW 2 and no FAIL | `out/gate-regcheck-mdr.log` |

### Measured PR signals

This table is the one source of the PR and CI counts. It has counts only, no PR numbers. Slides 10 and 11 cite it.

| Signal | Count |
|---|---:|
| Merged PRs, total | 97 |
| Merged PRs in v1.0.0 | 28 |
| Merged PRs after v1.0.0 | 69 |
| PRs reviewed by a person | 0 |
| PRs over 300 lines | 47 |
| Median changed lines per PR | 292 |
| CI runs | 282 |
| CI failures | 61 |

| Field | Value |
|---|---|
| Date | 2026-12-14 for this repo. 2026-12-08T21:58 (UTC+1) for the old repo, before the tag v1.0.0 of 2026-12-09T10:59:52 (UTC+1) |
| Commands | `gh pr list --state merged --limit 500 --json number,mergedAt,additions,deletions,reviews` and `gh run list --limit 1000 --json conclusion,event,headBranch` |
| Saved output | `out/prs.json` and `out/runs.json` of the old repo, outside Git |
| Split | The history cut-over removed the old GitHub repo. Its capture gives 28 merged PRs, all in v1.0.0, 8 over 300 lines, a median of 182.5 lines, 60 CI runs and 0 CI failures. This repo gives 69 merged PRs, all merged after the tag, 39 over 300 lines, a median of 358 lines, 222 CI runs and 61 CI failures. Of the 61 failures, 47 are on PR runs and 14 on push runs |

### Team signals from GitHub

This run has real PRs and CI. Thus these signals are measured with `gh`.

| Signal | Value | Command | Log |
|---|---|---|---|
| PR size | Median 292 changed lines, maximum 3961. v1.0.0: median 182.5. After v1.0.0: median 358, maximum 3446 | `gh pr list --state merged` | `out/gate-prs.log` |
| Review rounds | 0 reviews (Measured PR signals table) | `gh pr list --state merged` | `out/gate-prs.log` |
| CI failure rate | 61 of 282 runs = 0.216. v1.0.0: 0 of 60 runs. After v1.0.0: 61 of 222 runs = 0.275 | `gh run list` | `out/gate-ci.log` |
| Trust in the tools | Needs the team | A survey | None |
| Time to merge for a person | Needs the team | Team PRs | None |

### What the numbers say

- **No PR has a reviewer verdict.** The reviewer agents were not available in this run. The owner merged each PR after a green CI. This is the largest gap.
- **The slice rule holds for code, but not for all PRs.** `slice-check` counts production lines only. The large PRs hold data, eval results or docs.
- **CI failed after v1.0.0.** Up to v1.0.0, CI never failed, because each PR ran `make check` before the push. After v1.0.0, 61 of 222 runs failed. A CI failure rate of 0 can also mean that CI checks too little. The mutation score answers this question: 258 of 272 mutants fail a test (94.9 %).
- **The one model door holds.** No call site is outside the gateway. The inventory file `docs/ai-inventory.md` is in Git, and `make check` compares it with the code.

### Open items

- Kill the 14 surviving mutants. The `TODO.md` file of each module lists them.
- A person gives the reviewer verdict of each PR before the release.
- The owner approves the intent of the 11 Musts.

## The 4 team situations

Each situation has the actions ("do") and the signal that shows that the actions worked ("worked if").

### How we know the practices work

Each row is one "worked if" signal of a team situation below. The baseline is the value of this repo today. A person reviews each signal on its review date. The review dates are `[Assumption]`.

| Signal | Worked if | Baseline here | Command | Review date |
|---|---|---|---|---|
| Developer: PR size | Median PR below 300 changed lines | Median 292 changed lines. PRs over 300 lines: 47 | `gh pr list --state merged --json additions,deletions` | Week 4 |
| Reviewer gate | Each merged PR has a review by a person | PRs reviewed by a person: 0 | `gh pr list --state merged --json reviews` | Week 4 |
| Tester: test quality | Mutation score of validate, merge and rules 80 % or more | 94.9 %, 258 of 272 mutants killed | `make mutation` | Each release |
| UX designer: prototypes at customers | No prototype with real data runs without a decision | This prototype: synthetic data only, 0 PII strings | `make pii-scan`, `make regcheck REG=mdr` | Week 1 |
| Full-stack developer: tool that bypasses the AI Gateway | 0 model call sites outside the gateway | 0 call sites outside the gateway | `make ai-inventory`, `src/gateway/tests/test_one_door.py` | Each merge, in `make check` |

### Developer: large PRs

- **Do:** talk with the developer in private first. Pair on the split of the next PR. Start "explain your PR" for each person, not only for this developer. Measure PR size and review rounds with `gh`.
- **Worked if:** the median PR size of the developer goes below 300 changed lines in 4 weeks. Review rounds per PR go down. The developer splits a PR before a person asks.
- **Baseline here:** median 292 changed lines, 47 merged PRs over 300 lines (Measured PR signals table).

### Tester: who tests the tests

- **Do:** the tester owns the acceptance criteria and the eval sets. The person who writes the acceptance test is not the author of the code. Run mutation tests on the critical modules: validate, merge and rules. Each test traces to a requirement ID.
- **Worked if:** the mutation score of the critical modules is 80 % or more. `make lint-tests` shows a requirement mark on each test. The tester signs the labels of the eval cases.
- **Baseline here:** 12 of 12 Musts traced (`out/gate-verify.log`). Mutation score 94.9 %, 258 of 272 (`docs/mutation.md`).

### UX designer: prototypes at customers

- **Do:** list each live prototype. Pause each prototype with real patient data. Add a light gate before a customer sees a prototype: the prototype label, the PII scan and the regulation check. Make a handover path to the product team.
- **Worked if:** the list is complete in 1 week. No prototype with real data runs without a decision. Each new prototype passes the light gate before a customer sees it.
- **Baseline here:** this prototype has the label and synthetic data only. `make regcheck REG=mdr` exits 0. `make pii-scan` finds 0 strings (`out/gate-regcheck-mdr.log`, `out/gate-pii-scan.log`).

### Full-stack developer: tool that bypasses the AI Gateway

- **Do:** treat it as an incident. Stop the calls. Find out what data was sent. Tell information security, and assess the breach with the data protection officer within 72 h, the GDPR limit to tell the authority. Move the tool behind the gateway. Find the friction that caused the bypass and fix it.
- **Worked if:** the inventory shows 0 call sites outside the gateway. The incident has a written record. The full-stack developer uses the gateway for the next tool without a bypass.
- **Baseline here:** 0 call sites outside the gateway (`out/gate-ai-inventory.log`). `src/gateway/tests/test_one_door.py` fails on a model library or a URL outside `src/gateway/`, and `make check` runs `make ai-inventory`.
