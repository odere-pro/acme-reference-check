---
description: "Open items of the Astro site."
tags: [todo, design]
timestamp: 2026-12-15T00:55:08Z
---

# TODO: web

**Bottom line:** the scaffold has no lint, no tests and no Content Security Policy (CSP) yet. Cards W2 and W3 of `docs/plan/astro/TASKS.md` add them.

- [ ] Add the ESLint, Stylelint, Prettier and Vitest gates (card W2). Evidence: `make check` does not run a web target.
- [ ] Add the CSP meta tag and `scripts/csp_check.py` (card W3). Evidence: `src/layouts/Frame.astro` has no CSP meta tag.
