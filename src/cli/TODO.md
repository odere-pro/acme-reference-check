---
description: "Open items of cli."
tags: [todo, cli]
timestamp: 2026-12-08T20:30:35Z
---

# TODO: cli

**Bottom line:** 1 open item. Remove an item when it is done.

| Item | Why it is open | Who decides |
|---|---|---|
| Make the degraded tests independent of the wall clock | `test_bad_json_after_retries_gives_degraded_output` failed once under the load of `make check`. It now uses a limit of 10 s. The other tests that call `run_degraded` in `src/cli/tests/test_cli.py` still use the real clock with `TEST_LIMIT_S` | developer |
