import html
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


def test_each_tab_is_one_page_with_the_full_nav(site: Path) -> None:
    for file, _title in TABS:
        page = (site / file).read_text(encoding="utf-8")
        assert all(f'href="{other}"' in page for other, _ in TABS)
        assert "Synthetic data only" in page


def test_the_presentation_has_each_slide_with_its_part(site: Path) -> None:
    page = (site / "presentation.html").read_text(encoding="utf-8")
    parts = re.findall(r'data-part="Part (\d)', page)
    assert len(parts) == 12
    assert sorted(set(parts)) == ["1", "2", "3", "4", "5"]
    assert 'id="prev"' in page and 'id="next"' in page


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
    page = (site / "evals.html").read_text(encoding="utf-8")
    csv_text = all_csv(ROOT)["evals"]
    assert "<=" in csv_text
    assert embedded_text(page, "csv-evals") == csv_text


def test_the_evals_tab_renders_the_evals_csv(site: Path) -> None:
    page = (site / "evals.html").read_text(encoding="utf-8")
    csv_text = all_csv(ROOT)["evals"]
    assert html.escape(csv_text) in page
    assert (site / "data" / "evals.csv").read_text(encoding="utf-8") == csv_text


def test_the_design_tab_holds_the_target_product_diagram(site: Path) -> None:
    page = (site / "design.html").read_text(encoding="utf-8")
    assert '<pre class="mermaid">' in page
    assert "AI Gateway" in page


def test_no_page_shows_a_comment_or_frontmatter(site: Path) -> None:
    for file, _title in TABS:
        page = (site / file).read_text(encoding="utf-8")
        assert "lint-style: off" not in page
        assert "timestamp:" not in page


def test_the_guide_tab_covers_the_cli_the_api_and_the_kit(site: Path) -> None:
    page = (site / "guide.html").read_text(encoding="utf-8")
    assert "refgap check" in page
    assert "/v1/check" in page
    assert 'odere-pro/agentic-dev-kit"' in page
