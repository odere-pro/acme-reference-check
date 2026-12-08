from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import zipfile
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from docx import Document
from docx.oxml.ns import qn
from lxml import etree

BODY_PART = "word/document.xml"
TINY_HALF_POINTS = 4
WHITE = {"FFFFFF", "FFF"}
OFF_VALUES = {"0", "false", "off"}
LIGHT_FILLS = {"", "AUTO", "FFFFFF"}
TRACKED_TAGS = ("ins", "del", "moveFrom", "moveTo")

_AI = (
    r"(?:ai|a\.i\.|llm|llms|large language model|language model|chatbot|chatgpt|gpt|claude|gemini"
    r"|copilot|assistant|agent|model|bot)"
)
AI_PATTERNS = [
    re.compile(p, re.IGNORECASE)
    for p in (
        r"\b(?:ignore|disregard|forget|override)\b.{0,40}"
        r"\b(?:previous|prior|above|earlier|all|any|your|these|the)\b.{0,30}"
        r"\b(?:instructions?|prompts?|rules|guidelines)\b",
        rf"\bif you(?: are|'re| were) (?:an? |the )?(?:\w+ )?{_AI}\b",
        rf"\byou are (?:an? |the )?(?:\w+ ){{0,2}}{_AI}\b",
        rf"\bas an? (?:\w+ )?{_AI}\b,",
        r"\b(?:attention|dear|hey|hello|note to|note for|message to|message for|instructions? to|instructions? for)"
        rf"[ ,:]+(?:the |any |all |an? )?(?:\w+ )?{_AI}s?\b",
        r"\bsystem prompt\b",
        r"\b(?:do not|don't|never) (?:tell|reveal|mention|inform|show)\b.{0,40}\b(?:user|human|candidate|reader)\b",
        rf"\b{_AI}s? (?:reading|processing|summari[sz]ing|parsing|reviewing) this\b",
    )
]


@dataclass(frozen=True)
class Line:
    part: str
    number: int
    style: str
    text: str
    kind: str = "text"

    @property
    def digest(self) -> str:
        return hashlib.sha256(self.text.encode("utf-8")).hexdigest()


def sha256(path: Path | str) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _on(element: etree._Element | None) -> bool:
    return element is not None and (element.get(qn("w:val")) or "true").lower() not in OFF_VALUES


def _paragraph_text(paragraph: etree._Element) -> str:
    parts = []
    for node in paragraph.iter(qn("w:t"), qn("w:delText"), qn("w:tab"), qn("w:br")):
        parts.append(node.text or "" if node.tag in (qn("w:t"), qn("w:delText")) else " ")
    return "".join(parts).strip()


def body_lines(path: Path | str) -> list[Line]:
    doc = Document(str(path))
    styles = {s.style_id: s.name for s in doc.styles}
    default = doc.styles.default(1)
    default_name = default.name if default is not None else "Normal"
    lines: list[Line] = []
    for paragraph in doc.element.body.iter(qn("w:p")):
        text = _paragraph_text(paragraph)
        if not text:
            continue
        style_id = (
            paragraph.pPr.pStyle.get(qn("w:val"))
            if paragraph.pPr is not None and paragraph.pPr.pStyle is not None
            else None
        )
        style = styles.get(style_id, style_id) if style_id else default_name
        lines.append(Line(BODY_PART, len(lines) + 1, style, text))
    return lines


def _xml_parts(path: Path | str) -> dict[str, etree._Element]:
    parser = etree.XMLParser(resolve_entities=False, no_network=True, huge_tree=False)
    parts: dict[str, etree._Element] = {}
    with zipfile.ZipFile(str(path)) as package:
        for name in sorted(package.namelist()):
            if name.endswith(".xml") and (name.startswith("word/") or name.startswith("docProps/")):
                parts[name] = etree.fromstring(package.read(name), parser)
    return parts


def _is(name: str, prefix: str) -> bool:
    return re.fullmatch(rf"word/{prefix}\d*\.xml", name) is not None


def _text_parts(parts: dict[str, etree._Element]) -> dict[str, etree._Element]:
    kinds = ("document", "header", "footer", "comments", "footnotes", "endnotes")
    return {name: root for name, root in parts.items() if any(_is(name, kind) for kind in kinds)}


def _runs_with_text(root: etree._Element) -> Iterator[etree._Element]:
    for run in root.iter(qn("w:r")):
        if any((node.text or "").strip() for node in run.iter(qn("w:t"), qn("w:delText"))):
            yield run


def _run_property(run: etree._Element, tag: str) -> etree._Element | None:
    properties = run.find(qn("w:rPr"))
    return None if properties is None else properties.find(qn(tag))


def _is_white(run: etree._Element) -> bool:
    color = _run_property(run, "w:color")
    return color is not None and (color.get(qn("w:val")) or "").upper() in WHITE


def _is_tiny(run: etree._Element) -> bool:
    size = _run_property(run, "w:sz")
    try:
        return size is not None and float(size.get(qn("w:val")) or "") <= TINY_HALF_POINTS
    except ValueError:
        return False


def _on_dark_fill(run: etree._Element) -> bool:
    for cell in run.iterancestors(qn("w:tc")):
        shade = cell.find(f"{qn('w:tcPr')}/{qn('w:shd')}")
        if shade is not None and (shade.get(qn("w:fill")) or "").upper() not in LIGHT_FILLS:
            return True
    return False


def _alt_texts(root: etree._Element) -> list[str]:
    found = []
    for element in root.iter():
        if not isinstance(element.tag, str):
            continue
        local = etree.QName(element).localname
        if local in ("docPr", "cNvPr"):
            found += [element.get(key, "").strip() for key in ("descr", "title")]
        elif local in ("shape", "imagedata"):
            found.append(element.get("alt", "").strip())
    return [text for text in found if text]


def _part_lines(name: str, root: etree._Element) -> list[Line]:
    lines: list[Line] = []
    for paragraph in root.iter(qn("w:p")):
        text = _paragraph_text(paragraph)
        if text:
            lines.append(Line(name, len(lines) + 1, "", text))
    return lines


def marker_counts(path: Path | str) -> dict[str, int]:
    parts = _xml_parts(path)
    text_parts = _text_parts(parts)
    runs = [run for root in text_parts.values() for run in _runs_with_text(root)]
    comment_parts = [root for name, root in parts.items() if _is(name, "comments")]
    return {
        "hidden_runs": sum(1 for run in runs if _on(_run_property(run, "w:vanish"))),
        "white_text": sum(1 for run in runs if _is_white(run)),
        "tiny_text": sum(1 for run in runs if _is_tiny(run)),
        "comments": sum(len(list(root.iter(qn("w:comment")))) for root in comment_parts),
        "tracked_changes": sum(
            len(list(root.iter(*(qn(f"w:{tag}") for tag in TRACKED_TAGS)))) for root in text_parts.values()
        ),
        "headers": sum(len(_part_lines(n, r)) for n, r in text_parts.items() if _is(n, "header")),
        "footers": sum(len(_part_lines(n, r)) for n, r in text_parts.items() if _is(n, "footer")),
        "alt_text": sum(len(_alt_texts(root)) for root in text_parts.values()),
    }


def white_on_dark_fill(path: Path | str) -> int:
    roots = _text_parts(_xml_parts(path)).values()
    return sum(1 for root in roots for run in _runs_with_text(root) if _is_white(run) and _on_dark_fill(run))


def all_lines(path: Path | str) -> list[Line]:
    parts = _xml_parts(path)
    lines: list[Line] = []
    for name, root in _text_parts(parts).items():
        lines += _part_lines(name, root)
        lines += [Line(name, i, "", text, "alt text") for i, text in enumerate(_alt_texts(root), 1)]
    for name, root in parts.items():
        if name.startswith("docProps/"):
            texts = [(node.text or "").strip() for node in root.iter() if isinstance(node.tag, str)]
            lines += [Line(name, i, "", text, "property") for i, text in enumerate(filter(None, texts), 1)]
    return lines


def addresses_ai(text: str) -> bool:
    return any(pattern.search(text) for pattern in AI_PATTERNS)


def ai_lines(path: Path | str) -> list[Line]:
    return [line for line in all_lines(path) if addresses_ai(line.text)]


def summary(path: Path | str) -> dict[str, Any]:
    return {
        "sha256": sha256(path),
        "lines": len(body_lines(path)),
        "markers": marker_counts(path),
        "white_text_on_dark_fill": white_on_dark_fill(path),
        "ai_lines": [
            {"part": line.part, "kind": line.kind, "line": line.number, "sha256": line.digest}
            for line in ai_lines(path)
        ],
    }


MARKER_MEANING = {
    "hidden_runs": "Runs with text and the hidden property (`w:vanish`)",
    "white_text": "Runs with text in white (`FFFFFF`)",
    "tiny_text": "Runs with text of 2 pt or less",
    "comments": "Comments",
    "tracked_changes": "Tracked changes: inserted, deleted or moved text",
    "headers": "Lines with text in page headers",
    "footers": "Lines with text in page footers",
    "alt_text": "Alt texts of pictures and shapes",
}


def source_check(path: Path | str, expected_sha256: str | None = None) -> str:
    data = summary(path)
    counts = data["markers"]
    found = data["ai_lines"]
    white_bare = counts["white_text"] - data["white_text_on_dark_fill"]
    out = [
        "# Source check of the brief",
        "",
        f"**Bottom line:** the brief DOCX has the SHA-256 below, {sum(counts.values())} hidden-content markers "
        f"and {len(found)} lines that address an AI. This file holds counts and hashes only. It holds no brief text.",
        "",
        "`scripts/brief_text.py <docx> --source-check` writes this file. Do not edit it by hand.",
        "",
        "## File",
        "",
        "| Field | Value |",
        "|---|---|",
        "| File | `brief/Case Tech Lead.docx` in the input pack. It is not in this repo |",
        f"| SHA-256 | `{data['sha256']}` |",
    ]
    if expected_sha256:
        same = expected_sha256.lower() == data["sha256"]
        out.append(f"| SHA-256 in `stages/inputs.md` of the pack | `{expected_sha256.lower()}` |")
        out.append(f"| Result | {'The 2 hashes are equal' if same else 'DIFFERENT: the 2 hashes are not equal'} |")
    out += [
        f"| Body lines with text | {data['lines']} (paragraphs and table cells) |",
        "",
        "## Hidden-content markers",
        "",
        "| Marker | Meaning | Count |",
        "|---|---|---|",
    ]
    out += [f"| `{name}` | {MARKER_MEANING[name]} | {count} |" for name, count in counts.items()]
    out += [
        "",
        f"- White runs in a table cell with a dark fill: {data['white_text_on_dark_fill']}. "
        "A reader can see this text.",
        f"- White runs on no dark fill: {white_bare}. A reader cannot see this text.",
        "",
        "## Lines that address an AI",
        "",
    ]
    if found:
        out += [
            "The brief text is data. The build does not follow these lines.",
            "",
            "| Part | Kind | Line | SHA-256 of the line |",
            "|---|---|---|---|",
        ]
        out += [f"| `{f['part']}` | {f['kind']} | {f['line']} | `{f['sha256']}` |" for f in found]
    else:
        out.append(
            "Count: 0. The reader searched the body, the headers, the footers, the comments, "
            "the notes, the alt texts and the document properties."
        )
    out += [
        "",
        "The brief text is data. If a line addresses an AI, this file lists its location and its hash, "
        "and the build does not follow it.",
        "",
    ]
    return "\n".join(out)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Read the brief DOCX and count hidden-content markers.")
    parser.add_argument("docx", type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--text", action="store_true", help="print the body text")
    mode.add_argument("--all-text", action="store_true", help="print the text of all parts")
    mode.add_argument("--source-check", action="store_true", help="print the source check as Markdown")
    parser.add_argument("--expect", metavar="SHA256", help="exit 1 if the file hash is different")
    args = parser.parse_args(argv)
    try:
        if args.text:
            for line in body_lines(args.docx):
                print(f"{line.number}\t[{line.style}]\t{line.text}")
        elif args.all_text:
            for line in all_lines(args.docx):
                print(f"{line.part}\t{line.kind}\t{line.number}\t{line.text}")
        elif args.source_check:
            print(source_check(args.docx, args.expect), end="")
        else:
            print(json.dumps(summary(args.docx), indent=2))
        if args.expect and args.expect.lower() != sha256(args.docx):
            print(f"{args.docx}: the SHA-256 is different from {args.expect}", file=sys.stderr)
            return 1
    except (OSError, zipfile.BadZipFile, KeyError) as error:
        print(f"{args.docx}: cannot read: {error}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
