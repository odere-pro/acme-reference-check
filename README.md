---
description: "What the referral check does, its intended purpose, the quick start, the folder map and the links to the main docs."
tags: [readme, root]
timestamp: 2026-12-08T15:21:16Z
---

# acme-reference-check

**Bottom line:** this tool reads a draft GP referral and the patient record, and lists the elements that the referral does not have. Each finding shows its evidence. All data in this repo is synthetic.

## What the tool does

- It reads a synthetic FHIR R4 bundle: the draft referral and the record.
- Rules in code decide which elements the receiving unit needs.
- A model finds text in the referral and gives an exact quote. Code checks each quote.
- The output is a list of the missing elements, each with its evidence.
- The GP decides. The check never stops the GP from sending the referral.

## Intended purpose

> Checks a draft referral against the receiving unit's documented referral requirements and lists missing elements. It does not suggest diagnoses, tests, urgency or treatment.

The tool does not suggest a diagnosis, a test, an urgency or a treatment. QA/RA (quality and regulatory affairs) must confirm the intended purpose and the MDR status before a release to customers.

## Data

All data is synthetic. The repo has no real patient data. Do not add real patient data.

## Quick start

You need `uv`, `gitleaks` and `make`. Run the commands from the repo root.

```bash
make setup
make check
```

`make check` runs the code lints, the structure lint, the STE lint, the type check, the offline tests, the PII scan and the secret scan. It also runs the spec linter, the front matter lint and the regulation checks. The lints come from the `agentic-dev-kit` at commit `708abcc` (kit version 0.4.0, no tag yet). Run `make site` to build the presentation site into `site/`. Run `make help` for the other targets.

## Run the check

You need Ollama with the model `gemma4:e4b-mlx`. The route and the model come from `models.yaml`.

1. Set up the project once: copy `.env.example` to `.env`, put the audit key in it and run `direnv allow`. The steps are in [docs/usage.md](docs/usage.md#set-up-the-project). The tool signs each audit line with the key.

2. Check one bundle. Use the `make` target or the CLI. Both do the same check.

   ```bash
   make run BUNDLE=data/synthetic/bundle-08.json
   uv run refgap check data/synthetic/bundle-08.json
   ```

   `make run` uses `bundle-08.json` when you do not give `BUNDLE`. It stops before the check when `AUDIT_HMAC_KEY` is not set. The `make` command exits 2 on each failure. Use the CLI to see the exit codes below.

The output is JSON: `request_id`, `degraded`, `findings` and `versions`. Each finding has an element, a status, a source, its `evidence` and its `ehr_hint`. The evidence is an exact quote from the referral, or `lab <date>` for a lab from the record. It is `null` for a missing element, for an `unclear` finding with source `rule` and for a medicine from the record. A `conflict` keeps the quote of the referral.

`ehr_hint` is a count from the record: the active medicines, or the labs with a code of the element. It is `null` when the record does not change the finding.

To test the real model end to end, run `make test-model`. `make test` and `make check` skip these tests.

| Case | Exit code | Output |
|---|---:|---|
| The check ran | 0 | The findings |
| The local model is down or slow | 0 | `degraded: true`. Each text element is `unclear` with source `rule` |
| The bundle is not valid or not found | 2 | `{"error_code": "bad_bundle"}` |
| `AUDIT_HMAC_KEY` is not set | 3 | `audit_key_missing` |

The command reads `models.yaml` from the current folder. From another folder, it stops with exit code 1. [`src/config/TODO.md`](src/config/TODO.md) has the open item.

For the demo steps, see [docs/presentation/demo.md](docs/presentation/demo.md).

## Run the API

The API is for tests on this computer. It binds to 127.0.0.1 and uses the local model only. It has no login: see [src/api/TODO.md](src/api/TODO.md).

1. Set up the project, as for the check. `direnv` then loads the audit key in each new terminal.
2. Start the server: `make api`.
3. Open Swagger at `127.0.0.1:8000/docs`, and send a bundle to `POST /v1/check`.

The guide [docs/usage.md](docs/usage.md) has the details of the CLI, the API, the logs and the traces. The guide [docs/guide-models.md](docs/guide-models.md) tells how to change the model and how the fallback works.

## Folders

| Path | What it holds |
|---|---|
| `src/` | The code: one top-level package per feature, each with its tests. [src/AGENTS.md](src/AGENTS.md) has the map |
| `data/` | The synthetic FHIR bundles |
| `eval/` | The labelled cases, the thresholds and the results of the real-model runs |
| `spec/` | The requirements, the compiled spec, the decisions, the regulations and the models |
| `docs/` | The design, the test plan, the decision records, the presentation and the agent reviews |
| `scripts/` | The tools that check the docs and the folder structure, and the tools that build the site |

## Site

The presentation site is at <https://odere-pro.github.io/acme-reference-check/>. It holds the idea, the run steps, the design, the evals and the next steps. The next steps part lists each open item of each `TODO.md` file, by group, with a link to its file.

- `make site` builds the site into `site/` from the repo files.
- On each push to `main`, the workflow `.github/workflows/pages.yml` runs the CI checks and builds the site. Then it runs the PII scan and deploys the site to GitHub Pages.

## Links

- [AGENTS.md](AGENTS.md): the hard rules for each agent and each person.
- [CONTRIBUTING.md](CONTRIBUTING.md): how a change flows, the PR body and the merge rule.
- [CHANGELOG.md](CHANGELOG.md): the changes of each release.
- [TODO.md](TODO.md): the open items of the project.
- [docs/architecture.md](docs/architecture.md) and [docs/system-design.md](docs/system-design.md): the design.
- [docs/patterns.md](docs/patterns.md): the design patterns, with the code, the decision record, the gate and the diagrams of each one.
- [docs/test-plan.md](docs/test-plan.md): where each test lives and what it proves.
- [spec/02-compiled-spec.md](spec/02-compiled-spec.md): the requirements with their IDs.
