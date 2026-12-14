---
description: "The living docs of the referral check, and the folders of the presentation and the agent reviews."
tags: [agents, docs]
timestamp: 2026-12-08T15:23:51Z
---

# docs

**Bottom line:** this folder holds the design, the test plan and the decisions of the referral check. A living doc is true for the code now.

## Why

A developer reads the design and the test plan before a change to the code. The docs trace each step and each test to the Musts R-M1 to R-M12, and the slides cite them as sources.

## How

The files in this folder and in `adr/` are living docs. The sub-folders `presentation/` and `reviews/` have their own purpose.

| File | What it holds |
|---|---|
| `system-design.md` | The feature packages and their imports, the steps, the statuses, the audit line, the exit codes and the HTTP status codes |
| `patterns.md` | The design patterns: the code, the ADR, the gate and the steps to extend each one. `scripts/tests/test_patterns_doc.py` checks each code reference |
| `usage.md` | The guide for users: what the service does, how to test it, the CLI and the API. The site shows its test table and its API part |
| `framing.md` | Part 1 in full: the idea, the core technical problem and the riskiest assumption. `site/pages/index.md` is the short version |
| `diagrams/*.svg` | The diagrams, written by `make diagrams` from `scripts/diagrams.py`. Do not edit an SVG file. Edit the spec in the script |
| `guide-models.md` | How to pick the model of a run, local or OpenRouter, the start checks, the fallback to the local model, the time values and how to see which model answered |
| `dx.md` | The developer experience (DX) best practices and how the rules are enforced. The site shows a short version |
| `faq.md` | The questions of 5 roles with short answers and sources. The site tab 5 |
| `author.md` | The 3 links of the author that each page of the site shows |
| `test-plan.md` | Where each test lives, one outcome test for each Must, the failure paths and the golden test |
| `architecture.md` | The data flow, the integration assumptions and the table of non-functional requirements (NFR) |
| `guardrails.md` | The guardrails, each with a command, an exit code and a measured baseline |
| `runbook.md` | The alert table, the incident path with the 72 h clock, the outage steps, the audit log review, the restart steps and the time source |
| `regulations-result.md` | The result of `make regcheck REG=all`, now and at stage 9 |
| `reg-review.md` | The written answers to the regulation rules that a person must review, with file and line cites |
| `mutation.md` | The generated mutation score of validate, merge and rules, from `make mutation` |
| `ai-inventory.md` | The generated list of the model call sites, from `make ai-inventory WRITE=1`. `make check` compares it with the code. Do not edit it |
| `github-setup.md` | The GitHub settings of stage 4 and the branch rule that GitHub refused |
| `adr/` | The decision records. Each record from 0003 on has an Enforcement part that names its gate. A record with status Proposed is not yet true for the code |
| `presentation/` | The slides and the demo script of the talk |
| `reviews/` | The agent review of the validate diffs. An agent review is not the review of a person |

- **One home for each fact:** a number, a count or a list has one home: the code, a generated file or one table. Other docs name the home and do not copy the value. Cite a symbol, such as a function, a constant or a test, and not a line number. A line cite needs its hash, as in `reg-review.md`, because `devkit_regcheck drift` checks it.
- **Rules:** a change that moves a file or renames a command updates each living doc in the same change. A Source cell in `architecture.md` and a Source line of a slide cite a path that exists, or the word `expected`. Never change the `timestamp` of a file.
- **Decision record:** copy the form of `adr/0002-model-time-limit-10s.md` and use the next free number. Fill the table, Context, Options, Decision and Consequences. Add a link in `system-design.md`.
- **Run:** `make docs`: the spec lint on the Source cells and the slides, and the frontmatter check of each Markdown file.
- **Tests:** `scripts/tests/test_spec_lint.py`: the doc checks. The kit lint `lint_frontmatter` checks each front matter block. `scripts/tests/test_demo_check.py`: the 5 demo steps.
- **Docs:** [system-design.md](system-design.md) and [test-plan.md](test-plan.md).
