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
    file: str
    label: str
    title: str
    lead: str
    body: str
    minutes: int


@dataclass(frozen=True)
class Slide:
    slug: str
    title: str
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


def as_slides(page: Page, number: int) -> list[Slide]:
    seen: set[str] = set()
    pieces = H2.split(page.body)
    pairs = [(pieces[i], pieces[i + 1]) for i in range(1, len(pieces) - 1, 2)]
    kicker = f'<p class="kicker">{number} · {html.escape(page.label)} · {page.minutes} min</p>'
    head = f'{kicker}<h1>{html.escape(page.title)}</h1><p class="lead">{html.escape(page.lead)}</p>'
    intro = head + with_ids(pieces[0], seen)
    if not pairs:
        return [Slide(unique(page.title, seen), page.title, intro)]
    slides = []
    for title, content in pairs:
        name = unique(title, seen)
        slides.append(Slide(name, TAG.sub("", title), f"<h2>{title}</h2>{with_ids(content, seen)}"))
    first = slides[0]
    slides[0] = Slide(first.slug, first.title, intro + first.html)
    return slides


def tree(pages: list[Page], decks: list[list[Slide]], current: int, start: int) -> str:
    items = []
    for index, (page, slides) in enumerate(zip(pages, decks, strict=True)):
        label = f"{index + 1} {html.escape(page.label)} · {page.minutes} min"
        if index != current:
            items.append(f'<li class="part"><a href="{page.file}">{label}</a></li>')
            continue
        links = "".join(
            f'<li><a href="#{s.slug}" data-n="{start + k}">{html.escape(s.title)}</a></li>'
            for k, s in enumerate(slides)
        )
        head = f'<a href="{page.file}" aria-current="page">{label}</a>'
        items.append(f'<li class="part open">{head}<ol>{links}</ol></li>')
    return f'<nav class="tree" aria-label="Parts of the talk"><ol>{"".join(items)}</ol></nav>'


def neighbours(pages: list[Page], decks: list[list[Slide]], current: int) -> tuple[str, str]:
    before = f"{pages[current - 1].file}#{decks[current - 1][-1].slug}" if current > 0 else ""
    after = pages[current + 1].file if current + 1 < len(pages) else ""
    return before, after


def sidebar(nav: str, start: int, total: int, authors: str, build: str) -> str:
    percent = round(100 * start / total)
    return f"""<aside class="side"><div class="brand"><a href="index.html">{BRAND}</a>
<p class="label">Prototype. Synthetic data only.</p></div>
<details class="fold" open><summary>Contents</summary>{nav}</details>
<div class="progress"><div class="bar" id="progress" role="progressbar" aria-label="Progress through the talk"
 aria-valuemin="1" aria-valuemax="{total}" aria-valuenow="{start}">
<span style="clip-path:inset(0 {100 - percent}% 0 0)"></span></div>
<span id="percent">{percent}%</span></div>
<p class="counter" id="counter">Section {start} / {total}</p>
<div class="foot"><p class="author">{authors}</p>
<button type="button" id="mode" class="mode">Mode</button>
<p class="build">Built by <code>make site</code> from {html.escape(build)}.</p></div></aside>"""


def frame(pages: list[Page], decks: list[list[Slide]], current: int, authors: str, build: str) -> str:
    total = sum(len(d) for d in decks)
    start = 1 + sum(len(d) for d in decks[:current])
    page = pages[current]
    before, after = neighbours(pages, decks, current)
    body = "\n".join(
        f'<section class="slide" id="{s.slug}" data-n="{start + k}">{s.html}</section>'
        for k, s in enumerate(decks[current])
    )
    side = sidebar(tree(pages, decks, current, start), start, total, authors, build)
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(page.title)} | {BRAND}</title>{MODE_SCRIPT}
<link rel="icon" href="favicon.svg" type="image/svg+xml"><link rel="icon" href="favicon.ico" sizes="32x32">
<link rel="stylesheet" href="style.css"></head>
<body>{side}
<main id="main" data-total="{total}" data-prev="{before}" data-next="{after}">{body}
<nav class="pager" aria-label="Slides"><button type="button" id="prev">← Prev</button>
<button type="button" id="next">Next →</button></nav></main>
<aside class="outline" aria-label="On this slide"><p class="label">On this slide</p><ol id="outline"></ol></aside>
<script src="site.js"></script></body></html>
"""


def site_pages(pages: list[Page], authors: str, build: str) -> dict[str, str]:
    decks = [as_slides(page, number) for number, page in enumerate(pages, 1)]
    return {page.file: frame(pages, decks, index, authors, build) for index, page in enumerate(pages)}
