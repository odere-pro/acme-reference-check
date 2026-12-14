---
description: "The command line, the exit codes and the audit line of one check."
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
| `main.py` | Argument parser and `main`. `main` gives the load step to `pipeline.service.run` and changes the `Outcome` into stdout and an exit code |
| `exits.py` | `EXIT_CODES`: the one table from each `Code` to its exit code |
| `__main__.py` | Entry for `python -m cli check <bundle>` |

- **Exit codes:** `EXIT_CODES` in `exits.py` gives each value.
  - Exit 0 gives a result.
  - Exit 1 is an unexpected error. Only the code goes to stderr.
  - Exit 2 is a bad bundle or a bad configuration. Stdout has `{"error_code": ...}`.
  - Exit 3 tells that the audit key is missing.
  - Exit 4 tells that the audit write failed. No output goes to stdout.
- **Rules:** an audit line holds IDs, codes, counts, hashes and times. It holds no free text.
- **Run:** `uv run refgap check <bundle>`: options `--checklist`, `--models`, `--audit` and `--user`. `make run BUNDLE=<bundle>` runs the same check with the default options.
- **Tests:** `src/cli/tests/test_cli.py` uses a fake model. `src/cli/tests/test_e2e_model.py` starts the command as a subprocess with the real local model and compares each finding with `eval/cases.yaml`. Run it with `make test-model`. `make test` skips it.
- **Model warm-up:** before the first real-model test, the fixture `warm_model` runs one check until the model answers, at most `WARMUP_TRIES` times. A warm-up timeout does not stop the tests. A cold model load can use all of the 10 s deadline, and then the first test gets a degraded result.
- **Docs:** `spec/02-compiled-spec.md`, `docs/guardrails.md`.

### Rules in the code

Each row is a product rule of one part of the code.

| File | Part | Rule |
|---|---|---|
| `main.py` | `main` | The output goes to stdout only after its audit line is written. A failed audit write gives exit 4. |
