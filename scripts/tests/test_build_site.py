import json
import re
from html.parser import HTMLParser
from pathlib import Path

import pytest
from build_site import TABS, build, prose, read
from site_data import all_csv

pytestmark = pytest.mark.req("B-M40")

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").is_file())


@pytest.fixture(scope="module")
def site(tmp_path_factory: pytest.TempPathFactory) -> Path:
    out = tmp_path_factory.mktemp("site")
    build(out)
    return out


NAMES = ("Anna", "Jesper", "Fatima", "Oskar", "Li")
BRIEF_WORDS = {
    "index.html": ("riskiest assumption", "core problem", "Why this idea"),
    "try.html": ("brew install", "ollama pull", "refgap check", "/v1/check", "OpenAPI", "Review the synthetic data"),
    "architecture.html": ("AI Gateway", "FHIR", "HL7", "ADR 0001", "NFR", "Monitor", "data-flow.svg"),
    "built.html": ("Timeline", "Where AI was wrong", "What I did not let AI do", "Tools", "out of the scope"),
    "practices.html": ("Developer with large PRs", "Tester", "UX designer", "Full-stack developer", "Signals"),
}


def pages(site: Path) -> dict[str, str]:
    return {file: (site / file).read_text(encoding="utf-8") for file, _title in TABS}


def test_each_tab_is_one_page_with_the_full_tree(site: Path) -> None:
    assert len(TABS) == 5
    for page in pages(site).values():
        tree = page[page.index('<nav class="tree"') : page.index("</nav>")]
        assert all(f'href="{other}"' in tree for other, _ in TABS)
        assert "Synthetic data only" in page
        assert "<header" not in page and 'class="tabs"' not in page


def test_each_page_opens_with_its_kicker_and_marks_its_part(site: Path) -> None:
    for number, (file, label) in enumerate(TABS, 1):
        page = (site / file).read_text(encoding="utf-8")
        assert re.search(rf'<p class="kicker">{number} · {label} · \d+ min</p>', page), file
        assert f'<a href="{file}" aria-current="page">{number} {label} · ' in page
        assert [w for w in ("Bottom line", "Talk points", "mermaid") if w in page] == [], file


def test_the_slides_count_on_from_page_to_page(site: Path) -> None:
    numbers, totals = [], set()
    for page in pages(site).values():
        numbers += [int(n) for n in re.findall(r'<section class="slide" id="[^"]+" data-n="(\d+)"', page)]
        totals.update(re.findall(r'<main id="main" data-total="(\d+)"', page))
    assert numbers == list(range(1, len(numbers) + 1))
    assert totals == {str(len(numbers))}
    assert len(numbers) >= len(TABS)


def test_each_tree_link_opens_a_slide_of_its_page(site: Path) -> None:
    for file, page in pages(site).items():
        ids = set(re.findall(r'<section class="slide" id="([^"]+)"', page))
        links = re.findall(r'<a href="#([^"]+)" data-n=', page)
        assert links and set(links) == ids, file


def test_each_page_has_the_frame_controls(site: Path) -> None:
    for file, page in pages(site).items():
        for part in ('id="prev"', 'id="next"', 'id="progress"', 'id="counter"', 'id="outline"', 'id="mode"'):
            assert part in page, f"{file}: {part}"
        assert 'localStorage.getItem("theme")' in page.split("</head>")[0], file


def test_the_first_and_last_page_end_the_deck(site: Path) -> None:
    first, last = (site / TABS[0][0]).read_text(encoding="utf-8"), (site / TABS[-1][0]).read_text(encoding="utf-8")
    assert 'data-prev=""' in first and 'data-next="try.html"' in first
    assert 'data-next=""' in last and 'data-prev="built.html#' in last


def test_each_page_links_the_icon_and_the_local_font(site: Path) -> None:
    for page in pages(site).values():
        assert '<link rel="icon" href="favicon.svg" type="image/svg+xml">' in page
        assert '<link rel="icon" href="favicon.ico" sizes="32x32">' in page
    assert (ROOT / "site" / "favicon.svg").is_file() and (ROOT / "site" / "favicon.ico").is_file()
    style = (ROOT / "site" / "style.css").read_text(encoding="utf-8")
    fonts = re.findall(r'url\("([^"]+)"\)', style)
    assert fonts and all((ROOT / "site" / f).is_file() for f in fonts)
    assert (ROOT / "site" / "fonts" / "OFL.txt").is_file()


def test_each_page_has_450_words_of_prose_or_less() -> None:
    for file, _ in TABS:
        words = len(re.findall(r"[A-Za-z][\w'-]*", prose(read(f"site/pages/{file.replace('.html', '.md')}"))))
        assert words <= 450, f"{file}: {words} words"


def test_each_nfr_cell_has_200_characters_or_less() -> None:
    text = read("docs/architecture.md")
    table = text[text.index("| NFR | Target and measured |") : text.index("### NFR sources")]
    cells = [row.split("|")[2].strip() for row in table.splitlines()[2:] if row.startswith("|")]
    assert len(cells) >= 9
    assert [c for c in cells if len(c) > 200] == []


def test_the_cli_reference_lists_each_option_and_each_make_target(site: Path) -> None:
    page = (site / "try.html").read_text(encoding="utf-8")
    options = ("bundle", "--checklist", "--models", "--audit", "--user", "refgap-api")
    assert [o for o in options if f"<code>{o}</code>" not in page] == []
    targets = re.findall(r"^([\w-]+):.*?## ", (ROOT / "Makefile").read_text(encoding="utf-8"), re.M)
    assert [t for t in targets if f"<code>make {t}</code>" not in page] == []


def test_each_tab_answers_its_part_of_the_brief(site: Path) -> None:
    for file, words in BRIEF_WORDS.items():
        page = (site / file).read_text(encoding="utf-8")
        assert [w for w in words if w not in page] == [], file


@pytest.mark.req("B-M35")
def test_no_page_names_a_team_member(site: Path) -> None:
    for file, page in pages(site).items():
        assert [n for n in NAMES if re.search(rf"\b{n}\b", page)] == [], file


def test_each_page_links_the_author(site: Path) -> None:
    for page in pages(site).values():
        assert all(f">{name}</a>" in page for name in ("LinkedIn", "Blog", "GitHub"))
        assert 'rel="noopener"' in page


def test_no_page_loads_a_file_from_another_host(site: Path) -> None:
    for page in pages(site).values():
        assert not re.search(r'<(script|link|img)[^>]+(src|href)="(https?:)?//', page)


class _ElementText(HTMLParser):
    def __init__(self, element_id: str) -> None:
        super().__init__(convert_charrefs=True)
        self.element_id = element_id
        self.inside = False
        self.parts: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.inside = self.inside or dict(attrs).get("id") == self.element_id

    def handle_endtag(self, tag: str) -> None:
        self.inside = False

    def handle_data(self, data: str) -> None:
        if self.inside:
            self.parts.append(data)


def embedded_text(page: str, element_id: str) -> str:
    parser = _ElementText(element_id)
    parser.feed(page)
    return "".join(parser.parts)


def test_the_browser_reads_the_embedded_csv_unchanged(site: Path) -> None:
    page = (site / "try.html").read_text(encoding="utf-8")
    csv_text = all_csv(ROOT)["evals"]
    assert "<=" in csv_text
    assert embedded_text(page, "csv-evals") == csv_text
    assert (site / "data" / "evals.csv").read_text(encoding="utf-8") == csv_text


def test_the_review_holds_one_masked_note_for_each_case(site: Path) -> None:
    page = (site / "try.html").read_text(encoding="utf-8")
    assert len(re.findall(r'<template id="note-case-\d\d">', page)) == 20
    assert "[NAME-1]" in page
    assert embedded_text(page, "csv-review") == all_csv(ROOT)["review"]


def test_the_openapi_file_has_the_check_path_and_no_example_body(site: Path) -> None:
    schema = json.loads((site / "openapi.json").read_text(encoding="utf-8"))
    assert "/v1/check" in schema["paths"]
    assert '"examples"' not in json.dumps(schema)
    assert "<td><code>/v1/check</code></td>" in (site / "try.html").read_text(encoding="utf-8")


def test_the_architecture_tab_shows_the_target_diagram(site: Path) -> None:
    page = (site / "architecture.html").read_text(encoding="utf-8")
    for name in ("target-architecture", "data-flow", "ai-unavailable"):
        assert f'<img src="{name}.svg"' in page
        assert (site / f"{name}.svg").is_file()


def test_no_page_shows_a_comment_or_frontmatter(site: Path) -> None:
    for page in pages(site).values():
        assert "lint-style: off" not in page
        assert "timestamp:" not in page


def test_the_practices_tab_has_the_dx_page_and_the_faq(site: Path) -> None:
    page = (site / "practices.html").read_text(encoding="utf-8")
    assert "Developer experience" in page
    assert "blast radius" in page
    roles = ("Engineering manager", "Product manager", "Tech lead", "AI engineer", "General practitioner")
    assert all(re.search(rf"<h3[^>]*>{r}", page) for r in roles)
    assert re.search(r'<p class="q"><b>Q1:</b>.*?</p><p class="a"><b>A1:</b>', page)


def test_only_the_full_work_log_is_collapsed(site: Path) -> None:
    folds = {f: p[p.index("<main") :].count("<details") for f, p in pages(site).items()}
    assert folds == {"index.html": 0, "try.html": 0, "architecture.html": 0, "built.html": 1, "practices.html": 0}
    assert "<summary>Each row of the AI work log</summary>" in (site / "built.html").read_text(encoding="utf-8")


def test_each_file_reference_links_to_the_repo_on_github(site: Path) -> None:
    for file, page in pages(site).items():
        assert '<span class="ref">' not in page, file
        for path in re.findall(r"(?<!\">)<code>([\w./-]+\.(?:md|py|yaml|json))</code>(?!</a>)", page):
            assert not (ROOT / path).is_file(), f"{file}: {path} has no link"
    page = (site / "practices.html").read_text(encoding="utf-8")
    assert "acme-reference-check/blob/main/docs/guardrails.md" in page


def test_the_cards_are_a_table_with_a_total_row(site: Path) -> None:
    page = (site / "built.html").read_text(encoding="utf-8")
    assert re.search(
        r"<td><strong>Total</strong></td>\s*<td>30 cards</td>\s*<td><strong>\d+h? ?\d*(min)?</strong></td>", page
    )


def test_the_models_table_shows_only_the_models_that_pass(site: Path) -> None:
    page = (site / "try.html").read_text(encoding="utf-8")
    table, rest = page.split("Models that do not pass", 1)
    table = table[table.index("The models you can use") :]
    assert "<td>local/gemma4:e4b-mlx</td>" in table
    assert "<td>local/qwen3.5:4b</td>" not in table
    assert "<code>local/qwen3.5:4b</code>: <strong>Fail</strong>" in rest
