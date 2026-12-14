---
description: "Open items of the ds command of odere_ds."
tags: [todo, design]
timestamp: 2026-12-15T19:10:00Z
---

# TODO: cli

**Bottom line:** 2 open items. Remove an item when it is done.

| Item | Why it is open | Who decides |
|---|---|---|
| Check the kind of each value in the save endpoint | `ds token set` refuses a value of a different kind and a string with `;`, `{`, `}`, `<` or `>`. `POST /__ds/tokens` of `save.ts` takes the full token set and does not do this check. Thus a value such as `1px;}body{x:1` can go into `tokens.css` through the endpoint. The check must move to `checkTokens`, so that the two paths are the same | owner |
| Keep the mode of a file after a write | `writeAtomic` of `save.ts` writes a temp file and renames it. The new file gets the default mode, so a `0600` file becomes `0644`. The text does not change | owner |
