---
description: "Open items of the Astro site."
tags: [todo, design]
timestamp: 2026-12-15T00:55:08Z
---

# TODO: web

**Bottom line:** 7 open items. Remove an item when it is done.

| Item | Why it is open | Who decides |
|---|---|---|
| Lint the `<style>` blocks of the `.astro` files with Stylelint | `package.json` runs Stylelint on `**/*.css` only. A component style goes into an `.astro` file from card W5 | owner |
| Read `${}` in a template literal in `scripts/web_comments.py` | `skip_literal` stops at the first inner backtick, so a comment can hide in the text after it | owner |
| Skip `it(` and `test(` inside a string in `scripts/web_trace.py` | `CALL` also matches the text `it(x)` in a string and reports a title that is not a string literal | owner |
| Read `//` in plain text and in an unquoted `href` inside an Astro expression in `scripts/web_comments.py` | `expressions()` reads each `{…}` as code, so a URL or a `//` in text is a false comment | owner |
| Match the braces and the closing tags of an Astro template in `scripts/web_comments.py` | `</` starts a regex skip that can hide a `//`. A brace in a string, like `{"{"}`, breaks the brace count | owner |
| Keep the `#` part of a repo link | `repoPath` in `src/lib/repo-links.ts` drops it, as `repo_path` in `scripts/build_site.py` does. A link to a section of a doc goes to the top of the file | owner |
| Check the heading ids against the section ids of the frame | `src/lib/markdown.ts` adds an id to each heading, and the old page did not (card W17) | owner |
| Start `repoRoot` from the folder of the module, not from `process.cwd()` | `src/lib/repo-files.ts` finds `pyproject.toml` above the folder where the command runs, so a test or a build from outside the repo fails | owner |
