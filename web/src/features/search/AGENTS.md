---
description: "The feature of the search of the home page: the results and the search dialog."
tags: [agents, presentation]
timestamp: 2026-12-27T23:36:00Z
---

# web/src/features/search

**Bottom line:** `search.ts` makes the search results of the home page from the parts and the site data. `Search.astro` shows them in the SearchDialog of `ui-components-kit`.

## Why

The home page is one long page. A reader looks for one section, one make target, one question or one case. The search gives a link to each of them. The build writes each result into the page, so the search needs no server and no index file.

## How

| File | What it holds |
|---|---|
| `search.ts` | `searchGroups` gives 4 groups: the parts, sections and `h3` headings, the make targets, the questions and the cases. Each result links to an ID of the page. A make target links to the heading above the `{{make}}` widget. `FILTERS` has one filter for each group, and `ICONS` has one icon |
| `Search.astro` | The SearchDialog with the texts, the filters and the results. Each result has the icon of its kind. Cmd+K on a Mac and Ctrl+K on other systems open it. Its script also opens it on the `/` key |
| `dock.ts` | `bindDock` moves the search button and its dialog to the bar of the main column while the left column is closed, and back. A dialog in a hidden column does not open |
| `slash.ts` | `bindSlash` calls the open function on the `/` key. It does nothing in a text field, while a dialog is open, or with the Ctrl, Cmd or Alt key |
| `search.test.ts` | The groups, the links and the filters |
| `dock.dom.test.ts` | The place of the search, in happy-dom |
| `slash.dom.test.ts` | The `/` key, in happy-dom |
| `widget.test.ts` | The widget with the Astro Container API and the synthetic site data |

- **IDs:** a question has the ID `q<number>` from `features/faq/nodes.ts`. A case has its case ID, which `features/data-review/cases.ts` sets on the row.
- **Check:** `pnpm exec vitest run src/features/search` in `web/`.
