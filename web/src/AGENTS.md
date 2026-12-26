---
description: "The code of the site: the pages, the features and the data, which take their look from ui-components-kit."
tags: [agents, design]
timestamp: 2026-12-15T18:09:24Z
---

# src

**Bottom line:** `web/src/` holds the code of the site. It takes each colour and each size from `ui-components-kit`.

## Why

RL-3 says that the look comes only from the package. Thus the site has no copy of a value. The colours of the diagrams are the one exception (ADR [0027](../../docs/adr/0027-site-uses-ui-components-kit.md)).

## How

- **Style blocks:** use a token (`var(--ui-...)`) or a component of `ui-components-kit`. Do not write a hex colour, a named colour, a colour function or a length unit. Use only `%`, `fr`, `s` and `ms`. The keywords `transparent`, `currentcolor` and `inherit` are not colours of their own, so the gate allows them.
- **Limits:** the gate reads only style blocks and CSS files. It does not see a Scalable Vector Graphics (SVG) attribute such as `fill` in the markup. It also does not see a keyword size such as `thin`. The reviewer checks these.
- **Gate:** `make web-lint` runs Stylelint with the `overrides` entry of `web/.stylelintrc.json`. `lib/stylelint.test.ts` tests the rules.
- **Exceptions:** `TODO.md` lists each value that the gate still lets through. Do not add an exception without an item.
- **Map:** `web/AGENTS.md` lists each file and folder.
