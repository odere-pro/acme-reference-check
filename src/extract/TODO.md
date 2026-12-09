---
description: "Open items of extract."
tags: [todo, extract]
timestamp: 2026-12-09T09:59:52Z
---

# TODO: extract

**Bottom line:** 1 open item. Remove an item when it is done.

| Item | Why it is open | Who decides |
|---|---|---|
| Document the hash of the prompt body | `prompt_body` in `src/cli/tests/fixtures/golden.json` pins the prompt text. `test_prompt_body_is_unchanged` in `src/extract/tests/test_extract.py` line 176 checks it. `AGENTS.md` does not name this test | owner |
