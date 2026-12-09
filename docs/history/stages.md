---
description: "The prompt, the result, the numbers, the failures and the cards of each stage, with the rules sent before each stage."
tags: [record, history]
timestamp: 2026-12-08T15:07:36Z
---

# Stage trail

**Bottom line:** each section links the prompt of one stage and holds what came out, the numbers, the failures with their fixes and the cards. The prompts are in [docs/stage-prompts/](../stage-prompts/). The full agent reports are cut. Each number comes from the reports of the stage sessions.

- [Rules sent before every stage prompt](#rules-sent-before-every-stage-prompt)
- [Stage 1](#stage-1)
- [Stage 2](#stage-2)
- [Stage 3](#stage-3)
- [Stage 4](#stage-4)
- [Stage 5](#stage-5)
- [Stage 6](#stage-6)
- [Stage 7](#stage-7)
- [Stage 8](#stage-8)
- [Stage 9](#stage-9)
- [Stage 10](#stage-10)
- [After the run](#after-the-run)
  - [Runner fixes during the run](#runner-fixes-during-the-run)
  - [PRs after stage 10](#prs-after-stage-10)
  - [Checks after the run](#checks-after-the-run)

## Rules sent before every stage prompt

The runner sent the rules prompt of [00-rules.md](../stage-prompts/00-rules.md) before each stage prompt. It also sent its overrides: the repo name, a private GitHub repo, unsigned commits and the test-hash rule.

Facts that hold for all stages:

- No role agent of the kit was available to the stage sessions. Each session built the cards itself, test first, and did the review itself.
- Commits are unsigned, as the overrides ask.

## Stage 1

Prompt: [stage-01.md](../stage-prompts/stage-01.md).

Result:

- 3 cards, 3 commits, one branch each (`card/S1-*`), fast-forwarded to main. No push: the repo stayed local until stage 4.
- Output: `scripts/spec_lint.py`, `scripts/brief_text.py` with 66 tests, `spec/01-source-check.md` and `spec/01-requirements.md`.
- The requirements file has 46 Musts (B-M1 to B-M46) and 14 suggestions (B-S1 to B-S14).
- `spec_lint --ids` exits 0 with 60 IDs and 0 errors. `pytest scripts -q` exits 0 with 66 passed.
- The SHA-256 of the brief equals the value in `inputs.md` (`172d762c...6711`). The contact email of the brief stays out of the repo as `[EMAIL-1]`.
- [Assumption] "No secret in the delivery" is not in the brief. The spec keeps it as an own rule.

Failure:

- The command `git ls-files | grep -ci '\.docx$'` prints 0, which is the pass value. But `grep -c` exits 1 when the count is 0. The runner judged by exit code and reported a failure 2 times.
- Both fix passes changed nothing in the repo. The only way to exit 0 is to track a `.docx` file, which the spec forbids.
- The fix was in the runner. See "Runner fixes during the run".

Cards on main:

- S1-lint: add the spec linter for ID tables
- S1-text: add the brief reader and the source check
- S1-req: write the requirements of the brief

## Stage 2

Prompt: [stage-02.md](../stage-prompts/stage-02.md).

Result:

- 3 cards, each on a `card/` branch, fast-forwarded to main.
- S2-lint adds a `--decisions` mode to the linter, test first. It exits 1 when a Decision cell is empty. `pytest scripts` gives 79 passed.
- S2-dec holds the 17 decisions (S2 to S22) word for word from the pack, with their `[Assumption]` marks. It also keeps the column of rehearsal guesses.
- S2-spec scores the use cases (29 against 22) and picks the referral check. It holds the intended purpose, the riskiest assumption, R-M1 to R-M12, R-S1 to R-S3 with their cut tags and the Not now list.
- All 3 acceptance commands exit 0.
- Nobody did the PM accept step, because no role agent was available.
- The commits carry the AI attribution trailer of the session settings, although the pack asks for no attribution line.

Cards on main:

- S2-lint: add the --decisions mode to the spec linter
- S2-dec: write the 17 decided values
- S2-spec: write the compiled spec

## Stage 3

Prompt: [stage-03.md](../stage-prompts/stage-03.md).

Result:

- S3-reg writes `spec/03-regulations.md`, with one row per regulation, a reason and a source row. It also copies `spec/regulations.yaml` and `spec/regulation-profile.yaml` from the pack. The evidence points to lines in this repo.
- The expected router result: gdpr, pdl and ai-act apply. mdr is a scope guard. ehds and nis2 are indirect.
- S3-models copies `models.yaml` unchanged and writes `spec/04-models.md`. The default model is `local/gemma4:e4b-mlx`. The chains fall back on an error, a time-out or a bad schema, with a rules-only result last.
- S3-time writes the timetable with 11 rows (stages 0 to 10) and the planned minutes of each.
- `spec_lint --ids` exits 0. The YAML load exits 0. `grep -ci compliant` prints 0 and exits 1, which is the pass case.
- [Assumption] The red-line file paths wait for the design of stage 5.

Cards on main:

- S3-reg: write the regulation map
- S3-models: write the model choice and the chains
- S3-time: write the timetable with the planned minutes

## Stage 4

Prompt: [stage-04.md](../stage-prompts/stage-04.md).

Result:

- 4 cards, 4 commits on main. Main went to the private repo `oleksandrderechei-ai/acme-reference-check`. Both CI jobs, `check` and `privacy`, are green on the S4-protect commit.
- GitHub refused the branch rule with HTTP 403: a private repo on this plan has no branch protection. `docs/github-setup.md` records the refusal and the exit code of each command.
- `make check` exits 0. `claude plugin list` exits 0 with 7 kit plugins enabled at project scope. The hash of the user settings equals the expected hash.
- `spec/regulations.yaml` is set to `stage: scaffold`. Thus `make check` prints 15 regcheck FAIL rows for code that stage 6 builds, and it does not fail. Stage 6 sets the stage back to `build`.
- The slice key is `lines`, the kit name, not `max_lines`.
- `make route` matches the declared list, except iec-62304, which is not declared.
- The stage fixed 2 lines of the spec and the scripts of stages 1 and 2 so that the gate passes.

Cards on main:

- S4-repo: add the uv project, the kit gate and the hard rules
- S4-time: add the time logger and copy the stage 1 to 3 times
- S4-ci: add the CI jobs check and privacy and the PR template
- S4-protect: record the repo setup and the refused branch rule

## Stage 5

Prompt: [stage-05.md](../stage-prompts/stage-05.md).

Result:

- 3 PRs, each squash-merged after the `check` and `privacy` jobs passed. CI on main is green.
- `make check` exits 0. `make docs` exits 0. Each architecture decision record is 38 lines.
- `make regcheck` shows the same 16 scaffold FAIL rows as main had before. The PRs add none.
- The plan splits S7-rules into S7-rules and S7-record, and S7-cli into S7-cli, S7-fallback and S7-audit-wire. A PR holds 1 requirement ID.
- [Assumption] The exit code 2 for `bad_checklist`.
- A hook blocked the `claude.com` link in the PR bodies. They end with the plain words "Generated with Claude Code".

Cards:

- S5-team merged: docs: add the contributor guide and the agent context layers
- S5-tests merged: docs: add the test plan with outcome tests and failure paths
- S5-design merged: docs: add the plan, the system design and ADRs 0001 and 0002

## Stage 6

Prompt: [stage-06.md](../stage-prompts/stage-06.md).

Result:

- 7 PRs, with 6 cards plus the hash fix.
- `make check` exits 0 with 165 tests. `make label-check` exits 0: 20 cases, 15 dev, 5 test, 0 draft. `make pii-scan` exits 0 with 0 hits.
- `make verify` exits 0. It traces R-M4 (2 tests) and R-M10 (1 test). Both show "intent not approved", because the owner has not approved them.
- The regcheck result had 15 rows that fail, 13 that pass, 18 for review, 9 skipped and 1 warning. In the scaffold stage, a FAIL row is open work and not a gate.
- The audit line has a 14th field, `result`, for example `pii_refused`.
- S6-trace swaps the Verify and Also columns of the compiled spec, so that `make verify` sees R-M1 to R-M12.
- The copied data matches the pack byte for byte. No threshold, label or test hash file changed.

Failure 1: the SSH agent.

- The 1Password SSH agent refused to sign: "Permission denied (publickey)". Each `git push` and `git fetch` failed. The stage lost about 4 h.
- The PRs of S6-data, S6-mask and S6-audit merged. S6-config, S6-gateway and S6-trace stayed on local branches. Local main fell 14 commits away from the main of GitHub.
- The first fix passes merged the local branches. A hook blocked an HTTPS push to github.com, and the sessions did not work around it.
- The third run landed S6-config, S6-gateway, S6-trace and S6-hash as squash PRs after green CI. Local main was reset to the main of GitHub. The trees were equal, and the old local main stays as the branch `backup/local-main-s6`.

Failure 2: the test hash.

- The command `shasum -a 256 -c eval/test.sha256` cannot pass. The file holds one bare digest with no file name. It is the kit digest of the 5 test cases, `held_out_digest`. A byte change of the file is forbidden.
- The digest matches the frozen value (`0cd37f9d...`). The fix is the new target `make test-hash`, card S6-hash. It prints `eval/test.sha256: OK` on a match and fails on a mismatch. A wrong hash in a scratch copy proved the failure path.
- `docs/test-plan.md` has an [Assumption] note about it. The runner now runs `make test-hash` in place of the command.

Cards:

- S6-data merged: feat: add the synthetic data, the labels and the frozen test split
- S6-mask merged: feat: mask name, personnummer, phone and address before the model
- S6-audit merged: feat: write one audit line per check without free text
- S6-config merged: feat: load models.yaml and the checklist with a closed schema
- S6-gateway merged: feat: add the gateway that refuses unmasked text and unknown hosts
- S6-trace merged: docs: put the Verify column last so make verify traces each Must
- S6-hash merged: fix: check the frozen test hash with make test-hash

## Stage 7

Prompt: [stage-07.md](../stage-prompts/stage-07.md).

Result:

- 12 PRs, each squash-merged after green CI. They cover R-M1 to R-M10 test first, an outcome-test PR, a regcheck fix and the trace.
- `make check` exits 0 with 288 tests and 97 % coverage. `make verify` exits 0. R-M11 and R-M12 wait for stage 8.
- `make regcheck REG=all` exits 0. FAIL went from 15 to 0. The result is 31 rows that pass, 18 for review and 7 skipped.
- `make slice-check` exits 0.
- The CLI without `AUDIT_HMAC_KEY` exits 3. With the key it exits 0, and the local model answers with `degraded: false`. 12 tests expect `degraded: true`.
- The page extra (R-S1) is cut, because the stop point of minute 85 was missed. The core trace records this.
- The real build ran from 19:53:51Z to 20:29:41Z, about 35.8 min. The re-run of the stage logged 1.2 min. Nobody edited the time by hand, because a model never writes a time.

Rule breaks and open items:

- The PRs of S7-validate and S7-outcome hold more than one requirement ID. The slice check only reported it.
- `openrouter.ai` is an allowed host. The owner confirms it.
- No PR has a reviewer verdict. The owner approves the intent of R-M1 to R-M10.

Failure: exit 3 as a pass.

- The command `env -u AUDIT_HMAC_KEY ... refgap check ...; echo "exit $?"` prints `audit_key_missing` and `exit 3`. The stage spec requires exit 3: "The first `refgap` call must print exit 3."
- The runner judged the printed 3 as a failure. 2 fix passes changed nothing. A CLI that exits 0 here breaks the spec.

Cards:

- S7-bundle merged: feat: read a FHIR R4 bundle into one Referral
- S7-rules merged: feat: load the checklist rules in checklist order
- S7-extract merged: feat: ask the model for a status and a quote per element
- S7-record merged: feat: check active medicines and the lab age in the record
- S7-validate merged: feat: keep a model quote only when it is in the sent text
- S7-merge merged: feat: merge rules, record and model into one finding per element
- S7-cli merged: feat: print the output contract from the check CLI
- S7-fallback merged: feat: give a rules-only result when the model fails or is slow
- S7-audit-wire merged: feat: write one audit line per check from the CLI
- S7-outcome merged: test: add the CLI outcome tests of the core Musts
- S7-regcheck merged: fix: clear the regulation check FAIL rows of the core
- S7-trace merged: docs: add the core trace of stage 7 and cut the page extra

## Stage 8

Prompt: [stage-08.md](../stage-prompts/stage-08.md).

Result:

- 5 PRs: S8-adapter, S8-run1, S8-fix, S8-run2 and S8-evidence. An outside PR is in "After the run".
- The eval ran exactly 2 times on `local/gemma4:e4b-mlx`, 100 calls per run.
- Run 1 (`eval/RESULTS.before.md`): 18 of 20 cases passed all 5 runs. `pass_k` is 0.900, below the bar of 0.95. The model missed case-06 (`clinical_question`) and case-20 (`ecg`).
- The one fix is in the validate step: a present clinical question needs a "?" in its quote.
- Run 2 (`eval/RESULTS.md`): 19 of 20, `pass_k` 0.950, `recall_missing` 65 of 65. Each overall threshold passes.
- `make check` exits 0 with 305 tests. `make test-hash` exits 0. The thresholds and the test hash have no diff.
- Open: the dev split has `pass_k` 0.933, so `make verify` shows "eval failed" for R-M11. Case-20 (Swedish `EKG ua.`) is still missed.
- The model-ladder extra (R-S2) is cut. `eval/evidence.md` records it.
- Regcheck reports 10 MDR-03 FAIL rows on files under `docs/prompts/`, which an outside PR added. Stage 8 did not change them.

Cards:

- S8-adapter merged: feat: add the eval adapter with task, baseline, scorer and notes
- S8-run1 merged: test: record eval run 1 before the fix
- S8-fix merged: fix: mark a clinical question without a question mark as unclear
- S8-run2 merged: test: record eval run 2 after the fix
- S8-evidence merged: docs: add the eval evidence of stage 8 and cut the model-ladder extra

## Stage 9

Prompt: [stage-09.md](../stage-prompts/stage-09.md).

Result:

- 4 PRs. The second-specialty extra (R-S3) is cut.
- `make check` exits 0. `spec_lint --sources` and `--slides` exit 0 (12 slides, 30 min). `make demo-check` exits 0 (5 of 5 steps).
- Measured: p95 latency 0.857 s against the target of 2 s. The cold first call took 5.8 s. The cost is 0 dollars per call, but nobody measured the token counts.
- Regcheck gives 30 rows that pass, 10 that fail (all MDR-03 on `docs/prompts/`), 18 for review and 7 skipped.
- No PR has a reviewer verdict (0 of 28 before this stage). CI failed 0 of 60 runs.
- Open gaps: `make mutation` exits 2, because `pyproject.toml` has no `[tool.mutmut]` section. `make ai-inventory` exits 2, because `docs/ai-inventory.md` does not exist.
- The SSH agent refused to sign the push of S9-slides. The same unsigned commit (same SHA) went through `gh api`.

Cards:

- S9-guard merged: docs: add the guardrails with measured baselines and the 4 team cases
- S9-arch merged: docs: add the architecture with measured NFRs and the regulations result
- S9-demo merged: feat: add the demo script and make demo-check with a fake model
- S9-slides merged: docs: add the 12 slides and the sources and slides modes of spec_lint

## Stage 10

Prompt: [stage-10.md](../stage-prompts/stage-10.md).

Result:

- 2 PRs, S10-log and S10-release, merged with `check` and `privacy` green. The unsigned tag `v1.0.0` is on the S10-release commit. No PR stays open.
- `docs/history/ai-work-log.md` has 30 rows. `docs/history/hours.md` shows preparation 30 min, build 60 min of 180 min and total 90 min, each from `make worklog-status`.
- The timetable has measured values for stages 1 to 10. Stage 4 comes from `PROGRESS.md`. Stage 10 took 19.0 min.
- `CHANGELOG.md` has one line per stage. Slide 10 shows the hours.
- The cuts of stages 7, 8 and 9 (page, model ladder, second specialty) are in `CHANGELOG.md`. The wall clock was 365 min because of the stop of 4 h in stage 6.
- The target `make worklog` now adds a lint-style opt-out line to the generated log. The stage also ran `devkit-worklog sessions --record` to measure the preparation time.
- `make worklog-status`, `make check`, `make pii-scan` and `make secrets` exit 0.
- Pushes over SSH failed on and off, when the 1Password agent refused to sign. The session retried until each push passed.
- Regcheck still has the 10 FAIL rows from before this stage.

Cards:

- S10-log merged: docs: add the AI work log, the hours and the measured timetable
- S10-release merged: docs: add the CHANGELOG of v1.0.0 and end the stage 10 clock

## After the run

**Bottom line:** after stage 10, 4 more PRs changed the repo. They record the stage trail, clear the regulation check FAIL rows, add real-model end-to-end tests and document how to run the check.

### Runner fixes during the run

The runner stopped 3 times on an acceptance command that cannot pass as written. Each fix changed the runner only, not the product.

| Stage | Command | Why it could not pass | Runner fix |
|---|---|---|---|
| 1 | `git ls-files \| grep -ci '\.docx$'` | `grep -c` prints 0 and exits 1 | Exit 1 with a printed count of 0 passes |
| 6 | `shasum -a 256 -c eval/test.sha256` | The pack file holds a bare digest with no file name. The pack forbids a byte change | Run `make test-hash` in its place |
| 7 | `env -u AUDIT_HMAC_KEY ... refgap check ...; echo "exit $?"` | The spec expects exit 3. The runner judged exit 3 as a failure | Pass only when the output shows `exit 3` |

Stage 6 also lost about 4 h: the 1Password SSH agent refused to sign while it was locked.

### PRs after stage 10

| Change | Evidence |
|---|---|
| Record the stage trail of stages 1 to 8 | `make check` exit 0 |
| Record the stage trail of stages 8 to 10. Add the last stage 10 end time to `docs/history/timetable.md` | `make check` exit 0 |
| Move the records from `docs/prompts/` to `docs/history/stages.md` | MDR-03 read each record as a product prompt without `@vN`: 10 FAIL rows at the v1.0.0 tag, 12 later. After the move: PASS 31, REVIEW 18, SKIP 7, no FAIL |
| Add `make test-model` and `src/cli/tests/test_e2e_model.py`. Add "Run the check" to the README. Fix the case-06 quote in `docs/presentation/demo.md`. Amend `AGENTS.md` rule 7 | See the next section. The owner approved the rule 7 change |

The release first tagged the S10-release commit as v1.0.0. That commit holds the 10 FAIL rows of the records in `docs/prompts/`. On 2026-12-09 the owner moved the tag to the `main` commit that includes this record. Thus v1.0.0 has no FAIL row, and it includes the work after the run. No GitHub release object uses the tag.

### Checks after the run

| Check | Command | Result |
|---|---|---|
| Gate | `make check` | exit 0 |
| Offline tests and coverage | `make test` | 336 passed, 6 skipped. Coverage 97.52 % (gate 85 %) |
| Real-model end-to-end tests | `make test-model` | 6 passed in 12.5 s |
| The tests catch a broken model | Model route on a dead port, then `make test-model` | 5 failed, 1 passed (the missing-key test needs no model) |
| Real CLI, 5 demo bundles | `uv run refgap check data/synthetic/bundle-NN.json` | Each status equals its label in `eval/cases.yaml`. 2.2 s to 7.4 s per check |
| Model down | Copy of the repo with the route on a dead port | exit 0, `degraded: true`, text elements `unclear` with source `rule` |
| Bad input | Empty bundle, missing file | exit 2, `bad_bundle` |
| No audit key | `env -u AUDIT_HMAC_KEY ...` | exit 3, `audit_key_missing` |
| Real-model eval | `make eval ... RUNS=5` in a scratch copy | Overall PASS. `pass_k` 0.950, `recall_missing` 65 of 65, p95 1.27 s. Dev split 0.933 (case-20) |
| Independent QA | `team-build:qa` agent on the PR of the end-to-end tests | 3 findings (format, README field name, rule 7). All 3 fixed before the merge |

The eval ran in a copy, so `eval/RESULTS.md` keeps the stage 8 record.
