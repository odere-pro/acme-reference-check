import json
import re
from html.parser import HTMLParser
from pathlib import Path

import pytest
from build_site import TABS, build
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
    "index.html": ("riskiest assumption", "core technical problem", "Which idea"),
    "try.html": ("make check", "refgap check", "/v1/check", "OpenAPI", "Review the synthetic data"),
    "architecture.html": ("AI Gateway", "FHIR", "HL7", "ADR 0001", "NFR", "Monitor"),
    "built.html": ("Timeline", "Where AI was wrong", "What I did not let AI do", "Tools"),
    "practices.html": ("Developer: large PRs", "Tester", "UX designer", "Full-stack developer", "How we know"),
}


def pages(site: Path) -> dict[str, str]:
    return {file: (site / file).read_text(encoding="utf-8") for file, _title in TABS}


def test_each_tab_is_one_page_with_the_full_nav(site: Path) -> None:
    assert len(TABS) == 5
    for page in pages(site).values():
        assert all(f'href="{other}"' in page for other, _ in TABS)
        assert "Synthetic data only" in page


def test_each_tab_has_the_talk_points_of_its_part(site: Path) -> None:
    found = {f: re.findall(r'data-part="Part (\d)', page) for f, page in pages(site).items()}
    assert [sorted(set(parts)) for parts in found.values()] == [["1"], ["2"], ["3"], ["4"], ["5"]]
    assert sum(len(parts) for parts in found.values()) == 12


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
    assert '<img src="target-architecture.svg"' in page
    assert (ROOT / "site" / "target-architecture.svg").is_file()


def test_no_page_shows_a_comment_or_frontmatter(site: Path) -> None:
    for page in pages(site).values():
        assert "lint-style: off" not in page
        assert "timestamp:" not in page


def test_the_practices_tab_has_the_dx_page_and_the_faq(site: Path) -> None:
    page = (site / "practices.html").read_text(encoding="utf-8")
    assert "Developer experience (DX) best practices" in page
    roles = ("Engineering manager", "Product manager", "Tech lead", "AI engineer", "General practitioner")
    assert all(f"<summary>{r}" in page for r in roles)
