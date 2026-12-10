---
description: "The short source page of each site tab, and the rules for its text and its {{name}} lines."
tags: [agents, presentation]
timestamp: 2026-12-10T15:00:00Z
---

# site/pages

**Bottom line:** each file here is the text of one site tab. Keep it short: 450 words of prose or less. A chart, a table or a diagram comes from a `{{name}}` line, never from a number in the text.

## Why

A reader of the site reads for a few minutes. The long docs in `docs/` stay the detail, and each page ends with "Read more" links to them.

## How

- **Shape:** a title, one lead sentence, the sections, then "Read more". Do not write a "Bottom line" label or a talk-point card here.
- **Parts:** a line `{{name}}` becomes one part from `scripts/site_widgets.py`, for example `{{tiles}}`, `{{latency}}` or `{{diagram: data-flow}}`.
- **Folds:** a line `{{fold: Summary}}` opens a fold, and a line `{{end}}` closes it.
- **Links:** write a link to a repo file relative to this folder. The build shows its path, or links to GitHub in CI.
- **Check:** `uv run pytest scripts/tests/test_build_site.py -q` counts the prose words and checks each tab.
