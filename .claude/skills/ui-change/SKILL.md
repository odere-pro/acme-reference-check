---
description: "Change the look of the site or of odere_ds: a colour, a space, a style, a token, a fixture, a component or a layout. Use it for each visual change of the user interface (UI)."
tags: [docs, design]
timestamp: 2026-12-15T19:31:46Z
---

# ui-change

**Bottom line:** follow the procedure "Change the UI" in [web/packages/ui/AGENTS.md](../../../web/packages/ui/AGENTS.md). This file holds no copy of its steps.

## Why

One procedure in one file stays correct. The package `AGENTS.md` is the single source of the steps of a change to the user interface (UI).

## How

1. Read the part "Change the UI" of [web/packages/ui/AGENTS.md](../../../web/packages/ui/AGENTS.md).
2. Do each step in its order. Report the exit code of `ds diff`, `ds check` and `make check`.
3. Read [web/packages/ui/cli/AGENTS.md](../../../web/packages/ui/cli/AGENTS.md) for the options and the exit codes of the `ds` command.
