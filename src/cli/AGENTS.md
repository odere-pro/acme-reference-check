---
description: "The command line, the exit codes and the audit trail of one check."
tags: [agents, cli]
timestamp: 2026-12-08T20:14:51Z
---

# cli

**Bottom line:** `cli` runs `uv run refgap check <bundle>`. It prints the result JSON on stdout and writes one audit line per check.

## Why

A user needs one command and an audit record that holds no content. It serves R-M8 and R-M10.

## How

| File | What it holds |
|---|---|
| `main.py` | Argument parser and `main` |
| `exits.py` | `EXIT_CODES`: the one table from each `Code` to its exit code |
| `trail.py` | Gives `check_line` and `failure_line` from `src/pipeline/trail.py` to `main.py` |
| `__main__.py` | Entry for `python -m cli check <bundle>` |

- **Exit codes:** 0 for a result. 2 for a bad bundle or a bad config; stdout has `{"error_code": ...}`. 3 when the audit key is missing.
- **Rules:** an audit line holds IDs, codes, counts, hashes and times. It holds no free text.
- **Run:** `uv run refgap check <bundle>`: options `--checklist`, `--models`, `--audit` and `--user`. `make run BUNDLE=<bundle>` runs the same check with the default options.
- **Tests:** `src/cli/tests/test_cli.py` uses a fake model. `src/cli/tests/test_e2e_model.py` starts the command as a subprocess with the real local model and compares each finding with `eval/cases.yaml`. Run it with `make test-model`. `make test` skips it.
- **Model warm-up:** before the first real-model test, the fixture `warm_model` runs one check until the model answers, at most `WARMUP_TRIES` times. A warm-up timeout does not stop the tests. A cold model load can use all of the 10 s deadline, and then the first test gets a degraded result.
- **Docs:** `spec/02-compiled-spec.md`, `docs/guardrails.md`.
