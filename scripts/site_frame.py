from __future__ import annotations

import html
import re
from dataclasses import dataclass

H2 = re.compile(r"<h2>(.*?)</h2>", re.DOTALL)
SUB = re.compile(r"<(h[34])>(.*?)</\1>", re.DOTALL)
TAG = re.compile(r"<[^>]+>")
BRAND = "Referral gap check"
MODE_SCRIPT = (
    '<script>document.documentElement.classList.add("js");'
    'try{const t=localStorage.getItem("theme");'
    'if(t==="dark"||t==="light")document.documentElement.dataset.theme=t}catch(e){}</script>'
)


@dataclass(frozen=True)
class Page:
    source: str
    label: str
    title: str
    lead: str
    body: str
    minutes: int


@dataclass(frozen=True)
class Part:
    anchor: str
    label: str
    minutes: int
    sections: tuple[tuple[str, str], ...]
    html: str


def slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", TAG.sub("", html.unescape(text)).lower()).strip("-")


def unique(text: str, seen: set[str]) -> str:
    base = slug(text) or "section"
    name, count = base, 2
    while name in seen:
        name, count = f"{base}-{count}", count + 1
    seen.add(name)
    return name


def with_ids(fragment: str, seen: set[str]) -> str:
    return SUB.sub(lambda m: f'<{m[1]} id="{unique(m[2], seen)}">{m[2]}</{m[1]}>', fragment)


def part_head(page: Page, number: int) -> str:
    kicker = f'<p class="kicker">{number} · {html.escape(page.label)} · {page.minutes} min</p>'
    title = f'<h1>{html.escape(page.title)}</h1><p class="lead">{html.escape(page.lead)}</p>'
    return f'<header class="part-head">{kicker}{title}</header>'


def as_part(page: Page, number: int, seen: set[str]) -> Part:
    anchor = unique(f"part {page.label}", seen)
    pieces = H2.split(page.body)
    blocks, sections = [part_head(page, number) + with_ids(pieces[0], seen)], []
    for index in range(1, len(pieces) - 1, 2):
        title, content = pieces[index], pieces[index + 1]
        name = unique(title, seen)
        sections.append((name, TAG.sub("", title)))
        blocks.append(f'<section class="section" id="{name}"><h2>{title}</h2>{with_ids(content, seen)}</section>')
    body = f'<section class="part" id="{anchor}" data-part="{number}">{"".join(blocks)}</section>'
    return Part(anchor, page.label, page.minutes, tuple(sections), body)


def left(parts: list[Part], authors: str) -> str:
    items = "".join(
        f'<li><a href="#{p.anchor}" data-part="{n}">{n} {html.escape(p.label)} · {p.minutes} min</a></li>'
        for n, p in enumerate(parts, 1)
    )
    return f"""<aside class="side"><div class="brand"><a href="#{parts[0].anchor}">{BRAND}</a>
<p class="label">Prototype. Synthetic data only.</p></div>
<nav class="parts" aria-label="Parts"><ol>{items}</ol></nav>
<div class="progress"><div class="bar" id="progress" role="progressbar" aria-label="Part of the page read"
 aria-valuemin="0" aria-valuemax="100" aria-valuenow="0"><span style="clip-path:inset(0 100% 0 0)"></span></div>
<span id="percent">0%</span></div>
<p class="counter" id="counter">Part 1 of {len(parts)}</p>
<div class="foot"><p class="author">{authors}</p>
<button type="button" id="mode" class="mode">Mode</button></div></aside>"""


def right(parts: list[Part]) -> str:
    lists = []
    for number, part in enumerate(parts, 1):
        links = "".join(f'<li><a href="#{name}">{html.escape(title)}</a></li>' for name, title in part.sections)
        state = " current" if number == 1 else ""
        label = html.escape(part.label)
        lists.append(f'<ol class="toc{state}" data-part="{number}" aria-label="{label}">{links}</ol>')
    head = '<aside class="outline" aria-label="Sections of this part"><p class="label">In this part</p>'
    return f"{head}{''.join(lists)}</aside>"


def site_page(pages: list[Page], authors: str) -> str:
    if not pages:
        raise ValueError("the site has no part")
    seen: set[str] = set()
    parts = [as_part(page, number, seen) for number, page in enumerate(pages, 1)]
    body = "\n".join(p.html for p in parts)
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{BRAND}</title>{MODE_SCRIPT}
<link rel="icon" href="favicon.svg" type="image/svg+xml"><link rel="icon" href="favicon.ico" sizes="32x32">
<link rel="stylesheet" href="style.css"></head>
<body>{left(parts, authors)}
<main id="main">{body}</main>
{right(parts)}
<script src="site.js"></script></body></html>
"""
