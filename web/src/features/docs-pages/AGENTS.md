---
description: "The docs pages feature: the frontmatter schema of each doc and the navigation of the docs pages."
tags: [agents, docs]
timestamp: 2026-12-15T02:02:03Z
---

# web/src/features/docs-pages

**Bottom line:** `frontmatter.ts` checks the frontmatter of each doc, and `nav.ts` maps each doc to a link and groups the links by folder. The page `src/pages/docs/[...slug].astro` renders each doc with the Markdown pipeline of `src/lib/`.

## Why

Architecture decision record (ADR) [0025](../../../../docs/adr/0025-astro-site-and-design-system.md) says that the docs pages read `docs/**/*.md` directly. Each doc stays in one place, and the site shows it with no copy.

## How

| File | What it holds |
|---|---|
| `frontmatter.ts` | `docFrontmatter`: the Zod schema of the 3 keys `description`, `tags` and `timestamp`. A doc with a missing key, an extra key or a bad value stops the build. `scripts/md_frontmatter.py` in `make docs` stays the full check: the tag list, the key order and the time format |
| `nav.ts` | `docPage` gives the slug, the link, the title, the folder and the body of a doc. `navGroups` groups the links by folder, with `docs` first, and with no body. `docNodes` stops the build on a doc with a `{{name: arg}}` line, because a widget belongs to a part only |
| `images.ts` | `docImages` changes each paragraph with one `diagrams/<name>.svg` image into the `{{diagram: name}}` widget, with the alt text as the caption. The diagram is inline, so it follows the mode and the tokens. A missing diagram, a diagram with no alt text, a diagram in a paragraph with other text, or one diagram 2 times on a page stops the build. The home page uses `docImages` for the sidecar text too |
| `docs-pages.test.ts` | The schema, the links, the groups and the images |

- **Collections:** `src/content.config.ts` reads `docs/**/*.md` as `docs` and `docs/adr/**/*.md` as `adr`. It does not read `docs/ai-inventory.md`, because a script makes that file with no frontmatter.
- **Safe Markdown:** the page uses `markdownRenderer` of `src/lib/markdown.ts` with raw HTML off, and not the HTML that Astro makes for the collection.
- **Check:** `pnpm exec vitest run src/features/docs-pages` in `web/`, and `make web-build`.
