---
description: "The trace of the core checks R-M1 to R-M10 to their tests, built in stage 7."
tags: [record, spec]
timestamp: 2026-12-08T20:29:35Z
---

# Core trace: stage 7

**Bottom line:** the core checks R-M1 to R-M10 are built, test first, in the build order of decision S20. Each Must has tests, and `make verify` lists each of them. The CLI runs on `bundle-05` and exits 0. Without `AUDIT_HMAC_KEY` it exits 3. The stop point of minute 85 was missed, so the extra `page` (R-S1) is cut.

| Field | Value |
|---|---|
| Stage spec | `stages/07-core-checks.md` of the input pack |
| Plan | [docs/history/plan.md](plan.md), stage 7 |
| Pull requests | S7-bundle to S7-regcheck, each merged with a squash after green CI |
| Tests | 288 pass in `make test`. Coverage 97 % |
| Degraded tests | 12 tests in `src/cli/tests/test_cli.py` use a failing or hanging fake model and expect `degraded: true` |

## Acceptance commands

The commands ran on `main` after S7-regcheck merged.

| Command | Exit code | Result |
|---|---:|---|
| `make check` | 0 | 288 tests pass. Coverage 97 % |
| `make verify` | 0 | R-M1 to R-M10 have tests. R-M11 and R-M12 wait for the eval of stage 8 |
| `make regcheck REG=all` | 0 | PASS 31, REVIEW 18, SKIP 7, no FAIL |
| `make slice-check BASE=main REPORT=1` | 0 | `slice-check: ok` |
| `env -u AUDIT_HMAC_KEY uv run refgap check data/synthetic/bundle-05.json` | 3 | `audit_key_missing`. No output and no model call |
| `AUDIT_HMAC_KEY=... uv run refgap check data/synthetic/bundle-05.json` | 0 | `degraded: false`. The local model answered in 6.8 s. `ecg` is `missing`, as the label of case-05 says |

## Output of `make verify`

```text
| ID | Verify | Tests | Eval | Status |
|---|---|---|---|---|
| R-M1 | test | 2 | - | intent not approved |
| R-M2 | test | 2 | - | intent not approved |
| R-M3 | test | 2 | - | intent not approved |
| R-M4 | test | 3 | - | intent not approved |
| R-M5 | test | 3 | yes | intent not approved |
| R-M6 | test | 10 | yes | intent not approved |
| R-M7 | test | 2 | - | intent not approved |
| R-M8 | test | 7 | - | intent not approved |
| R-M9 | test | 10 | yes | intent not approved |
| R-M10 | test | 8 | - | intent not approved |
| R-M11 | eval | 1 | yes | eval not run |
| R-M12 | eval | 2 | yes | eval not run |
| R-S1 | test | 0 | - | not built |
| R-S2 | eval | 0 | - | not built |
| R-S3 | test | 0 | - | not built |
Intent not approved: 10 (Must: 10)
```

## Minutes per card

The time logger `scripts/timelog.py` wrote each time from the system clock. The cards ran one after the other. Thus the minutes of a card are the time from the end of the card before it.

| Card | Req | End (UTC) | Measured (min) |
|---|---|---|---:|
| S7-bundle | R-M1 | 2026-12-08T19:58:53Z | 5.0 |
| S7-rules | R-M2 | 2026-12-08T20:00:21Z | 1.5 |
| S7-extract | R-M5 | 2026-12-08T20:04:56Z | 4.6 |
| S7-record | R-M3 | 2026-12-08T20:07:15Z | 2.3 |
| S7-validate | R-M6 | 2026-12-08T20:09:33Z | 2.3 |
| S7-merge | R-M7 | 2026-12-08T20:11:49Z | 2.3 |
| S7-cli | R-M8 | 2026-12-08T20:14:58Z | 3.1 |
| S7-fallback | R-M9 | 2026-12-08T20:17:30Z | 2.5 |
| S7-audit-wire | R-M10 | 2026-12-08T20:20:57Z | 3.5 |
| S7-outcome | R-M1 to R-M7, R-M12 | 2026-12-08T20:22:59Z | 2.0 |
| S7-regcheck | R-M4 | 2026-12-08T20:26:39Z | 3.7 |
| **Sum** | | | **32.8** |

The stage started at 2026-12-08T19:53:51Z. The planned box is 45 min.

## Cut

The stop point at minute 85 of the timed build is "the CLI runs on one bundle". The clock was at minute 260 when stage 7 started, because stage 6 stopped and started again after a gap of 4 hours. Thus the stop point was missed.

- The cut order is: page, model ladder, second specialty, HL7.
- This stage cuts the first item: `page`, the extra R-S1 (web page with findings, evidence, dismiss and send anyway).
- R-S1 is not built. The CLI output is the only user output.
- The model ladder (R-S2) and the second specialty (R-S3) stay in the plan until the next stop point.

## Cards that differ from the plan

- **S7-outcome** is a new card. The outcome tests of R-M1 to R-M7 need the CLI of S7-cli. Thus one PR adds them, with tests only. The slice check reports 8 requirement IDs for this PR.
- **S7-regcheck** is a new card. The stage spec asks for a `make regcheck` with no FAIL. The card set the `[regcheck]` keys of `devkit.toml` and added 6 hazards with a control and a test each. It also changed the gateway and the audit schema to the form that the kit checks.
- **S7-validate** has a test of R-M12 for decision S15. Thus the slice check reports 2 requirement IDs for the PR of S7-validate.
- The plan names `src/cli/` for the CLI. The code is in `src/cli/main.py`, `src/cli/trail.py` and `src/pipeline/contract.py`, with the wiring in `src/pipeline/wiring.py`.

## Open items

- **Reviewer verdict.** The agents `house-rules:reviewer` and `reg-check:compliance-officer` were not available in this session. The stage session read each diff before the merge and ran `make regcheck REG=all` on each PR. A person or the reviewer agent gives the verdict of the PRs of stage 7.
- **Intent approval.** The owner approves the intent of R-M1 to R-M10 in the kit.
- **Allowed host.** `devkit.toml` lists `openrouter.ai` as an allowed host, because `models.yaml` names it as a route. Use it for synthetic data only. The owner confirms the processor before a real use.
- **Clinical question.** The code has no rule on `clinical_question` beyond the quote check of R-M6. Stage 8 finds the first real failure from the eval.
