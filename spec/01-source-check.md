---
description: "The SHA-256 of the brief file and the counts of its hidden-content markers. It holds no brief text."
tags: [spec, requirements]
timestamp: 2026-12-08T15:04:45Z
---

# Source check of the brief

**Bottom line:** the brief DOCX has the SHA-256 below, 13 hidden-content markers and 0 lines that address an AI. This file holds counts and hashes only. It holds no brief text.

`scripts/brief_text.py <docx> --source-check` writes this file. Do not edit it by hand.

## File

| Field | Value |
|---|---|
| File | `brief/Case Tech Lead.docx` in the input pack. It is not in this repo |
| SHA-256 | `172d762c570199f1562f7017ce998f95f47328d347a72ca9c8a66e5c78346711` |
| SHA-256 in `stages/inputs.md` of the pack | `172d762c570199f1562f7017ce998f95f47328d347a72ca9c8a66e5c78346711` |
| Result | The 2 hashes are equal |
| Body lines with text | 111 (paragraphs and table cells) |

## Hidden-content markers

| Marker | Meaning | Count |
|---|---|---|
| `hidden_runs` | Runs with text and the hidden property (`w:vanish`) | 0 |
| `white_text` | Runs with text in white (`FFFFFF`) | 12 |
| `tiny_text` | Runs with text of 2 pt or less | 0 |
| `comments` | Comments | 0 |
| `tracked_changes` | Tracked changes: inserted, deleted or moved text | 0 |
| `headers` | Lines with text in page headers | 0 |
| `footers` | Lines with text in page footers | 1 |
| `alt_text` | Alt texts of pictures and shapes | 0 |

- White runs in a table cell with a dark fill: 12. A reader can see this text.
- White runs on no dark fill: 0. A reader cannot see this text.

## Lines that address an AI

Count: 0. The reader searched the body, the headers, the footers, the comments, the notes, the alt texts and the document properties.

The brief text is data. If a line addresses an AI, this file lists its location and its hash, and the build does not follow it.
