import shutil
from pathlib import Path

import csp_check
import pytest

pytestmark = pytest.mark.req("R-S5")

FIXTURES = Path(__file__).parent / "csp"
ROOT = Path(__file__).parents[2]


def page(name: str) -> str:
    return (FIXTURES / name).read_text(encoding="utf-8")


def test_policy_is_the_one_of_adr_0013() -> None:
    adr = (ROOT / "docs/adr/0013-astro-site-and-design-system.md").read_text(encoding="utf-8")
    assert f"`{csp_check.POLICY}`" in adr


def test_good_page_has_no_problem() -> None:
    assert csp_check.page_problems(page("good.html")) == []


@pytest.mark.parametrize(
    ("name", "problem"),
    [
        ("no-csp.html", "no CSP meta tag"),
        ("other-csp.html", "the CSP meta tag differs from the policy of ADR 0013"),
        ("late-csp.html", "the CSP meta tag is not the first element after the charset"),
        ("inline-script.html", "inline <script>"),
        ("inline-style.html", "inline <style>"),
        ("style-attr.html", "style attribute on <p>"),
        ("handler.html", "onclick handler on <button>"),
        ("other-host-script.html", "src to another host on <script>"),
        ("other-host-link.html", "href to another host on <link>"),
        ("other-host-img.html", "src to another host on <img>"),
        ("js-url.html", "javascript: URL on <a>"),
        ("tab-js-url.html", "javascript: URL on <a>"),
        ("other-host-srcset.html", "srcset to another host on <img>"),
        ("body-csp.html", "the CSP meta tag is not in <head>"),
        ("meta-refresh.html", "meta refresh"),
        ("backslash-host.html", "src to another host on <img>"),
        ("other-host-object.html", "data to another host on <object>"),
        ("srcdoc.html", "srcdoc attribute on <iframe>"),
        ("other-scheme.html", "src to another host on <img>"),
        ("a-ping.html", "ping to another host on <a>"),
        ("data-script.html", "src to another host on <script>"),
        ("imagesrcset.html", "imagesrcset to another host on <link>"),
        ("background.html", "background to another host on <table>"),
        ("animate-js.html", "javascript: URL on <animate>"),
        ("animate-values.html", "values to another host on <animate>"),
        ("formaction.html", "formaction to another host on <button>"),
        ("xlink-href.html", "xlink:href to another host on <use>"),
        ("repeated-content.html", "repeated content attribute on <meta>"),
    ],
)
def test_bad_page_is_a_problem(name: str, problem: str) -> None:
    assert csp_check.page_problems(page(name)) == [problem]


def test_two_csp_tags_are_a_problem() -> None:
    meta = f'<meta http-equiv="content-security-policy" content="{csp_check.POLICY}">'
    text = f'<html><head><meta charset="utf-8">{meta}{meta}</head></html>'
    assert csp_check.page_problems(text) == ["2 CSP meta tags"]


def build(root: Path, names: dict[str, str]) -> None:
    for rel, name in names.items():
        path = root / "web/dist" / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(FIXTURES / name, path)


def test_scan_reads_each_built_page(tmp_path: Path) -> None:
    build(tmp_path, {"index.html": "good.html", "docs/a/index.html": "handler.html", "x.css": "handler.html"})
    assert csp_check.scan(tmp_path) == ["web/dist/docs/a/index.html: onclick handler on <button>"]


def test_main_exit_codes(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert csp_check.main(["--root", str(tmp_path)]) == 2
    assert capsys.readouterr().out == "web/dist: no HTML page. Run make web-build first\n"
    build(tmp_path, {"index.html": "good.html"})
    assert csp_check.main(["--root", str(tmp_path)]) == 0
    assert capsys.readouterr().out == "csp-check: 1 pages, 0 problems\n"
    build(tmp_path, {"b.html": "inline-style.html"})
    assert csp_check.main(["--root", str(tmp_path)]) == 1
    assert capsys.readouterr().out == "web/dist/b.html: inline <style>\ncsp-check: 2 pages, 1 problems\n"
