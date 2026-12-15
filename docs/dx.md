---
description: "The developer experience practices of this repo: software, agentic work, enforcement, ease of use, the kit, the context layers and the frontmatter."
tags: [docs, agents]
timestamp: 2026-12-10T13:00:00Z
---

# Developer experience (DX) best practices

**Bottom line:** good developer experience (DX) here means one command per question, fast and exact feedback, and rules that a machine checks. People and agents follow the same rules. A hook stops a bad action at the time of the action, and `make check` stops a bad change before the commit. Each practice below names its evidence.

## Software development practices

| Practice | Why | Evidence |
|---|---|---|
| One gate command | A person or an agent runs one command and gets one exit code | `make check` in the `Makefile` |
| Small slices | A reviewer can read a change of 300 production lines or less | Hard rule 8 in `AGENTS.md`, `make slice-check` |
| One requirement for each change | Each change traces to one requirement ID or one doc | Hard rule 6, `make lint-tests` |
| Tests first, outcome tests | The test shows what a caller sees, not how the code works | `CONTRIBUTING.md` step 4, `docs/test-plan.md` |
| Break the code once | A test protects code only if it fails when the code breaks | Mutation score in `docs/mutation.md` |
| Deterministic tests | A fake model, a fixed clock and no network. A flaky test is a bug | `make lint-tests`, `pytest --disable-socket` |
| Strict types and lints | The tools find the simple faults before a person reads the code | `ruff`, `mypy --strict` in `make check` |
| Feature folders | One feature is one folder with its code, tests and docs | Hard rule 11, `make lint-structure` |
| No comments in code | Names and tests explain the code. Open items go to a `TODO.md` | Hard rule 12, `make lint-code` |
| Docs in the same change | The docs of a folder change with its code | `CONTRIBUTING.md` step 6 |

## Agentic development practices

| Practice | Why | Evidence |
|---|---|---|
| Code before model | Code decides each fact. The model only finds text and gives an exact quote | ADR 0001, `src/validate/` |
| One model door | Each model call goes through one gateway, so one place controls hosts, keys and time limits | Hard rule 2, `src/gateway/tests/test_one_door.py` |
| No personal data to a model | The mask removes personal data before the gateway. The gateway refuses unmasked text | `src/privacy/mask.py`, `make pii-scan` |
| A person owns each decision | Thresholds, labels, the intended purpose and the release stay with the owner | `web/src/content/parts/built.md`, "What I did not let AI do" |
| Evidence, not claims | An agent pastes the command and its output. A number without a command does not go on a slide | `house-rules:verify` skill |
| Feature folders with a small blast radius | One feature is one folder, as in a Unix tree. An agent reads and changes one folder, so a change cannot break the other features | Hard rule 11, `make lint-structure`, `src/AGENTS.md` |
| A `TODO.md` in each folder | The next improvements of a folder stay next to its code, with their evidence. An agent finds them without a search | Hard rule 12, `src/api/TODO.md` |
| No comments in code | A comment can go out of date and mislead the next agent. Names, tests and the `TODO.md` hold that text | Hard rule 12, `make lint-code` |
| Real-model tests are opt-in | `make check` stays fast and free. The real model runs only in `make eval` and `make test-model` | Hard rule 7 |

## Observability practices

| Practice | Why | Evidence |
|---|---|---|
| Logs with codes only | A log line travels to screens and other systems. It holds names, IDs, codes, counts and times, never referral text | `src/observe/log.py`, `LogFieldError` |
| One check ID | The `X-Request-ID` header, the audit line and the `check_done` event share one random ID for each check. One search finds each record of a check | `src/pipeline/trail.py` |
| One code for each fault | The audit tells a slow model (`time_out`) from a down model (`model_error`) and a bad answer (`bad_schema`) | `src/audit/AGENTS.md` |
| A log event for each model call | `app_start` names the provider and the model of the run. `model_call` shows how long each call took and its outcome | `src/gateway/door.py` |
| Metrics from the log events | `REFGAP_METRICS=console` prints a counter for each event. One table maps each event to its labels | `src/pipeline/meters.py` |
| Traces without content | `REFGAP_TRACE=console` prints spans with the model, the route and the outcome, never the prompt | `src/observe/trace.py` |
| Fail closed on the audit | A check whose audit line cannot be written gives no result: exit 4 or HTTP 503 | `write_line`, `AuditWriteFailed` |
| Fail fast on the start | An unknown route, a missing model, an unlisted model, a missing key or a bad log level stops the start with a code, before any model call | `preflight` in `src/pipeline/wiring.py` |

## How the rules are enforced

The rules have 4 layers. Each layer stops a fault earlier and cheaper than the next layer.

| Layer | When | What it stops | Example |
|---|---|---|---|
| Hooks | At the time of the tool call, before the action | A model host off the list, personal data, a write to another worktree | The `gateway-guard` hook stopped a URL in a shell command during this build |
| Lints and tests | Before each commit, in `make check` | Comments in code, long sentences, a missing frontmatter, a call outside the gateway | `make lint-code`, `make lint-style`, `make docs`, `make ai-inventory` |
| Continuous integration (CI) | On each push and pull request (PR) | Any change that skips `make check` on the laptop | `.github/workflows/ci.yml` |
| A person | Before the merge and the release | Faults of judgement that pass each check | The reviewer verdict. Open gap: no PR has a review by a person yet |

- A rule that a machine can check is a lint or a hook, not a sentence in a doc.
- A rule that only a person can check is a review row in `docs/reg-review.md`.

## How easy it is to use

1. Run `make setup` one time.
2. Run `make help` to see each target with one line of help.
3. Run one command for each question:

| Question | Command |
|---|---|
| Is my change safe to commit? | `make check` |
| How do I change the model? | `docs/guide-models.md`, then `make eval` |
| Which model answered, and why did it switch? | `REFGAP_LOG_LEVEL=info uv run refgap check <bundle>` |
| Do the demo steps still work? | `make demo-check` |
| Does each test name its requirement? | `make lint-tests` |
| Which checks match my change? | `make verify-changed` |
| Is my change small enough? | `make slice-check BASE=main REPORT=1` |
| Does the model still pass the thresholds? | `make eval` |
| Can I try the API in a browser? | `make api`, then Swagger at `/docs` |
| Can I see the presentation? | `make web-build`, then `pnpm exec astro preview` in `web/` |

- Each error gives a code and the file and line, not free text. For example `ST-01 sentence has 26 words` names the rule and the place.
- Each folder has an `AGENTS.md` that tells what the folder holds and how to change it.

## The role of the marketplace and the skills

The repo pins one marketplace, `agentic-dev-kit` at commit `708abcc` (kit version 0.4.0, no tag yet), in `.claude/settings.json` (architecture decision record (ADR) [0005](adr/0005-plugin-marketplace.md)). It turns on 6 plugins. Each person and each agent gets the same rules, hooks and skills from one pinned version.

| Plugin | Role |
|---|---|
| `house-rules` | The rules of work: code before model, outcome tests, determinism, evidence. Skills: `slice-plan`, `verify`, `build-step`, `ste` |
| `reg-check` | One skill for each regulation, and the `compliance-officer` agent. `make regcheck` runs the code checks |
| `pii-guard` | Hooks and a scan that stop personal data. Skill: `check-privacy` |
| `gateway-guard` | A hook that stops a model call or a host outside the gateway |
| `eval-kit` | The eval runner, the label check and the frozen test split |
| `team-build` | Role agents for a team run: developer, QA, privacy officer, product manager |

- A skill holds the steps of one task, for example how to split a card. The agent loads a skill only when the task needs it.
- A new repo gets the same practices with one line of settings. A new kit version is one tag change, and its changes are in one place.

## The role of the context layers in AGENTS.md

An agent reads only the layers that its task needs. It starts at layer 0 and stops at the first layer that answers the question.

| Layer | What | Where |
|---|---|---|
| L0 | The 14 hard rules | `AGENTS.md` at the root |
| L1 | The kit rules | The plugins of the marketplace |
| L2 | The rules of one folder | The `AGENTS.md` of that folder, and its `TODO.md` |
| L3 | The spec and the design | `spec/` and `docs/` |
| L4 | The kit skills | Loaded for one task |

- Small context gives better answers and lower cost. An agent does not read 50 files to change one folder.
- Each `AGENTS.md` starts with a bottom line, then "Why", then "How". A person reads the same file as the agent.
- `make lint-structure` fails when a folder has no `AGENTS.md`.

## The role of the frontmatter

Each Markdown file starts with 3 keys: `description`, `tags` and `timestamp`.

| Key | Role |
|---|---|
| `description` | One sentence that tells what the file holds. An agent reads it to choose a file without reading the full file |
| `tags` | Words from a closed list, at most 5. A tool finds each file of one kind, for example each `presentation` file |
| `timestamp` | The creation time. It does not change, so the history of a doc is clear |

- `make lint-frontmatter` checks each block with the kit lint `lint_frontmatter`. A new tag needs a change to `[frontmatter] kinds` or `scopes` in `devkit.toml`. The lint also fails a timestamp that changed after `origin/main`.
- The site build removes the frontmatter, so a reader does not see it.

## Simplified Technical English (STE) in each text

Each doc, commit message and answer uses Simplified Technical English (STE): short sentences, one meaning for each word, and the point first. `make lint-style` checks each Markdown file. A person who reads English as a second language reads the docs faster, and an agent follows the rules with fewer errors.
