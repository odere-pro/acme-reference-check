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

