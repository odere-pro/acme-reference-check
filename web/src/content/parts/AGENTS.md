---
description: "The short source text of each part of the one site page, and the rules for its text and its {{name}} lines."
tags: [agents, presentation]
timestamp: 2026-12-10T15:00:00Z
---

# web/src/content/parts

**Bottom line:** each file here is the text of one part of the site page. `PARTS` in `scripts/site_source.py` sets their order. The Astro build reads these files. Keep it short: 450 words of prose or less. A chart, a table or a diagram comes from a `{{name}}` line, never from a number in the text.

## Why

A reader of the site reads for a few minutes. The long docs in `docs/` stay the detail, and each page ends with "Read more" links to them.

## How

- **Shape:** a title, one lead sentence, then the sections. The home page does not show the lead. Put each "Read more" link in `docs.md`, under the `###` heading of its part, or under "The repo and its rules". Do not write a "Bottom line" label or a talk-point card here.
- **Parts:** a line `{{name}}` becomes one part, with its data from `scripts/site_widgets.py`, for example `{{tiles}}`, `{{latency}}` or `{{diagram: data-flow}}`. In the Astro build, `web/src/lib/segments.ts` reads the title and the lead, and the registry in `web/src/features/presentation/` maps each name to a component.
- **Callouts:** a quote that starts with `**Warning:**` or `**Before you start:**` becomes a callout. A key in code style, such as `Ctrl + C`, becomes a key.
- **No folds:** do not hide text in a collapsed part. Use a `###` heading, or link to the full doc.
- **Links:** write a link to a repo file relative to this folder. The build links it, and each path in code style that names a repo file, to GitHub. A link to a file that does not exist stops the build.
- **Check:** `uv run pytest scripts/tests/test_site_source.py -q` counts the prose words and checks each part.
