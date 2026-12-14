import zipfile
from pathlib import Path

import pytest
from site_bundle import bundle, is_excluded, tracked_zip

pytestmark = pytest.mark.req("B-M42")


@pytest.fixture(scope="module")
def names(tmp_path_factory: pytest.TempPathFactory) -> list[str]:
    dist = tmp_path_factory.mktemp("dist")
    (dist / "data").mkdir()
    (dist / "index.html").write_text("<!doctype html>", encoding="utf-8")
    (dist / "data" / "evals.csv").write_text("suite\n", encoding="utf-8")
    out = tmp_path_factory.mktemp("bundle") / "bundle.zip"
    listed = bundle("HEAD", out, dist=dist)
    with zipfile.ZipFile(out) as zipped:
        assert sorted(zipped.namelist()) == listed
    return listed


def test_the_bundle_holds_the_cases_the_results_and_the_site(names: list[str]) -> None:
    for name in ("eval/cases.yaml", "eval/RESULTS.md", "web/dist/index.html", "web/dist/data/evals.csv"):
        assert name in names
    assert any(name.startswith("data/synthetic/") for name in names)


def test_the_bundle_holds_no_env_file_and_no_out_folder(names: list[str]) -> None:
    assert not [name for name in names if Path(name).name == ".env" or name.startswith(("out/", ".claude/worktrees/"))]


@pytest.mark.parametrize("name", [".env", "out/bundle.zip", ".claude/worktrees/x/a.py", "src/.env"])
def test_excluded_paths_are_found(name: str) -> None:
    assert is_excluded(name)


def test_a_dist_with_no_page_is_refused(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        bundle("HEAD", tmp_path / "bundle.zip", dist=tmp_path)


def test_a_normal_path_is_kept() -> None:
    assert not is_excluded("src/cli/main.py")


@pytest.mark.parametrize("ref", ["--output=/tmp/x", "", "HEAD; ls"])
def test_a_ref_that_is_not_a_name_is_refused(ref: str) -> None:
    with pytest.raises(ValueError):
        tracked_zip(ref, Path("."))
