---
description: "The saved output of the demo steps. The site itself is built by Astro in web/."
tags: [agents, docs]
timestamp: 2026-12-10T00:30:00Z
---

# site

**Bottom line:** this folder holds only the saved output of the demo, as a backup for the talk. The presentation site is built by Astro from `web/` into `web/dist`. GitHub Pages deploys `web/dist`.

## Why

The live demo uses the local model. When the model is slow or not there, the saved output shows the same 5 steps.

## How

| File | What it holds |
|---|---|
| `demo/step-*.txt` | The saved output of the 5 demo steps, from `scripts/demo_live.sh` with the local model |

- **Write the demo again:** run `scripts/demo_live.sh`. Set `DEMO_OUT` to write to another folder.
- **The site:** see `web/AGENTS.md`. `make web-build` builds it and `make web-verify` checks it.
