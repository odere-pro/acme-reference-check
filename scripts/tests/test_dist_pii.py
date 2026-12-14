from pathlib import Path

import dist_pii
import pytest

pytestmark = pytest.mark.req("R-S4")


def site(tmp_path: Path, text: str) -> Path:
    (tmp_path / "data").mkdir()
    (tmp_path / "index.html").write_text("<main>[PNR-1]</main>", encoding="utf-8")
    (tmp_path / "data" / "notes.json").write_text(text, encoding="utf-8")
    return tmp_path


def test_a_masked_site_has_no_hit(tmp_path: Path) -> None:
    dist = site(tmp_path, '{"fullUrl": "urn:uuid:7f1c0a52-0001-4a00-8000-000000000001"}')
    assert dist_pii.scan(dist_pii.ROOT, dist) == []
    assert dist_pii.main(["--dist", str(dist)]) == 0


def test_a_personal_identity_number_in_the_site_is_found_by_place(tmp_path: Path) -> None:
    dist = site(tmp_path, (Path(__file__).parent / "fixtures" / "unmasked-bundle.json").read_text(encoding="utf-8"))
    assert dist_pii.scan(dist_pii.ROOT, dist) == [("data/notes.json", 2, "pnr")]
    assert dist_pii.main(["--dist", str(dist)]) == 1


def test_a_site_with_no_page_is_refused(tmp_path: Path) -> None:
    assert dist_pii.main(["--dist", str(tmp_path)]) == 2
