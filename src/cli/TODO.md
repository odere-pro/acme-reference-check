---
description: "Open items of cli."
tags: [todo, cli]
timestamp: 2026-12-08T20:30:35Z
---

# TODO: cli

**Bottom line:** 2 open items. Remove an item when it is done.

| Item | Why it is open | Who decides |
|---|---|---|
| Make the degraded tests independent of the wall clock | `test_bad_json_after_retries_gives_degraded_output` failed once under the load of `make check` and passed on the next run. `src/cli/tests/test_cli.py` line 185 sets a real time limit of 0.05 s for these tests | developer |
| Read the model name in the real-model tests from `models.yaml` | `src/cli/tests/test_e2e_model.py` lines 48 and 68 copy the name `gemma4:e4b-mlx` into an assert message. A new model in `models.yaml` makes the message false (house rule subtly-wrong #3) | developer |
