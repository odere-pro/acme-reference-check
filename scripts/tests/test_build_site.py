import html
import re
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
