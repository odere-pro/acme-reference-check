---
description: "Open items of the data-review feature."
tags: [todo, presentation]
timestamp: 2026-12-15T01:43:51Z
---

# TODO: data-review

**Bottom line:** 2 open items. Remove an item when it is done.

| Item | Why it is open | Who decides |
|---|---|---|
| Show the `tags` column of the cases as text only | DataTable gives a badge to each cell with a value of the `badges` map. A `tags` cell with one status word, such as `conflict`, shows as a badge. The old page showed the tags as text | developer |
| Close the note panel when a filter hides the open case row | `bindCases` and the FilterBar behaviour do not know of each other. A filter can hide the open row, and its note stays under the table | developer |
