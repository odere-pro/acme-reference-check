---
description: "Open items of the Astro site."
tags: [todo, design]
timestamp: 2026-12-15T00:55:08Z
---

# TODO: web

**Bottom line:** 2 open items. Remove an item when it is done.

| Item | Why it is open | Who decides |
|---|---|---|
| Lint the `<style>` blocks of the `.astro` files with Stylelint | `package.json` runs Stylelint on `**/*.css` only. A component style goes into an `.astro` file from card W5 | owner |
| Add the Content Security Policy (CSP) meta tag and `scripts/csp_check.py` (card W3) | `src/layouts/Frame.astro` has no CSP meta tag | owner |
