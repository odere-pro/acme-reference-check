---
description: "Open items of the Astro site."
tags: [todo, design]
timestamp: 2026-12-15T00:55:08Z
---

# TODO: web

**Bottom line:** 4 open items. Remove an item when it is done.

| Item | Why it is open | Who decides |
|---|---|---|
| Lint the `<style>` blocks of the `.astro` files with Stylelint | `package.json` runs Stylelint on `**/*.css` only. A component style goes into an `.astro` file from card W5 | owner |
| Add the Content Security Policy (CSP) meta tag and `scripts/csp_check.py` (card W3) | `src/layouts/Frame.astro` has no CSP meta tag | owner |
| Read `${}` in a template literal in `scripts/web_comments.py` | `skip_literal` stops at the first inner backtick, so a comment can hide in the text after it | owner |
| Skip `it(` and `test(` inside a string in `scripts/web_trace.py` | `CALL` also matches the text `it(x)` in a string and reports a title that is not a string literal | owner |
