import re
from pathlib import Path

import pytest

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").is_file())
HOURS = ROOT / "docs" / "history" / "hours.md"
SLIDES = ROOT / "docs" / "presentation" / "slides.md"
README = ROOT / "README.md"
TOTAL_LINE = re.compile(r"^Reported total: (\d+) min\b", re.MULTILINE)
TOTAL_CITE = re.compile(r"reported total (?:of )?(\d+) min", re.IGNORECASE)


def reported_total(text: str) -> int:
    found = TOTAL_LINE.findall(text)
    assert len(found) == 1, f"hours.md has {len(found)} 'Reported total' lines"
    return int(found[0])


def cited_totals(text: str) -> list[int]:
    return [int(n) for n in TOTAL_CITE.findall(text)]


@pytest.mark.req("B-M43")
def test_hours_file_has_one_reported_total_with_its_command() -> None:
    text = HOURS.read_text(encoding="utf-8")
    line = next(x for x in text.splitlines() if x.startswith("Reported total"))
    assert reported_total(text) > 0
    assert "session_time.py" in line


@pytest.mark.req("B-M43")
@pytest.mark.parametrize("path", [SLIDES, README], ids=["slides", "readme"])
def test_slides_and_readme_cite_the_reported_total_only(path: Path) -> None:
    total = reported_total(HOURS.read_text(encoding="utf-8"))
    text = path.read_text(encoding="utf-8")
    cited = cited_totals(text)
    assert cited, f"{path.name} does not cite the reported total"
    assert set(cited) == {total}
    assert "min in total" not in text


@pytest.mark.req("B-M43")
def test_a_different_total_is_found() -> None:
    assert cited_totals("Hours: reported total 90 min.") == [90]
    assert cited_totals("The reported total of 177 min holds.") == [177]
    with pytest.raises(AssertionError):
        reported_total("Reported total: 1 min\nReported total: 2 min\n")
