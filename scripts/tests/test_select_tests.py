import json
import tomllib
from pathlib import Path
from typing import Any

import pytest
import select_tests
from select_tests import Selector, build, grimp_importers, homes_of, pattern

pytestmark = pytest.mark.req("R-S7")

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").is_file())
TABLE = tomllib.loads((ROOT / "devkit.toml").read_text(encoding="utf-8"))["select"]
KEYS = {"full", "python", "vitest", "e2e", "reasons", "base"}


@pytest.fixture(scope="module")
def repo() -> Selector:
    return Selector(ROOT, TABLE, grimp_importers(ROOT))


def put(root: Path, rel: str, text: str = "") -> None:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


@pytest.fixture
def tree(tmp_path: Path) -> Selector:
    put(tmp_path, "src/api/__init__.py")
    put(tmp_path, "src/api/x.py")
    put(tmp_path, "src/api/tests/test_x.py", "from api import x\n")
    put(tmp_path, "src/kernel/tests/test_k.py", "import kernel\n")
    put(tmp_path, "scripts/site.py", "from api.x import y\n")
    put(tmp_path, "scripts/other.py", "import kernel\n")
    put(tmp_path, "scripts/tests/test_site.py", "import site\n")
    put(tmp_path, "scripts/tests/test_mark.py", "import pytest\npytestmark = pytest.mark.eval\n")
    put(tmp_path, "data/tests/test_data.py", "import kernel\n")
    put(tmp_path, "data/tests/test_text.py", 'X = "pytest.mark.eval"\n')
    return Selector(tmp_path, TABLE, lambda module: {"api"} if module.startswith("api.") else set())


def plan_of(selector: Selector, *paths: str) -> dict[str, Any]:
    return selector.plan(paths, "origin/main").as_json(homes_of(selector.root))


def test_a_validate_module_selects_validate_and_each_upstream_feature(repo: Selector) -> None:
    plan = plan_of(repo, "src/validate/quotes.py")
    expected = {f"src/{f}/tests" for f in ("validate", "pipeline", "cli", "api")}
    assert expected <= set(plan["python"])
    assert "src/kernel/tests" not in plan["python"] and "src/merge/tests" not in plan["python"]
    assert not plan["full"] and not plan["vitest"] and plan["e2e"] == []


def test_a_prompt_file_selects_the_extract_tests(repo: Selector) -> None:
    plan = plan_of(repo, "src/extract/prompts/extract@v2.md")
    assert "src/extract/tests" in plan["python"] and not plan["full"]


def test_the_readme_selects_no_feature_test(repo: Selector) -> None:
    plan = plan_of(repo, "README.md")
    assert plan["python"] == ["scripts/tests/test_diagrams.py"]
    assert not plan["full"] and not plan["vitest"] and plan["e2e"] == []


def test_the_lock_file_gives_the_full_suite(repo: Selector) -> None:
    plan = plan_of(repo, "uv.lock")
    assert plan["full"] and plan["vitest"] and plan["e2e"] == ["all"]
    assert plan["python"] == homes_of(ROOT) and "eval/tests" not in plan["python"]


def test_an_unknown_top_folder_gives_the_full_suite(tree: Selector) -> None:
    plan = plan_of(tree, "newtop/x.txt")
    assert plan["full"] and plan["reasons"][0]["rule"] == "unknown path"


def test_an_eval_file_selects_nothing_and_says_how_to_run_it(tree: Selector) -> None:
    plan = plan_of(tree, "eval/x.py", "eval/tests/test_y.py")
    assert plan["python"] == [] and not plan["full"]
    assert all("make eval-check" in r["rule"] for r in plan["reasons"])


def test_a_changed_test_selects_itself_but_never_an_eval_test(tree: Selector) -> None:
    plan = plan_of(tree, "scripts/tests/test_site.py", "scripts/tests/test_mark.py", "data/tests/test_text.py")
    assert plan["python"] == ["data/tests/test_text.py", "scripts/tests/test_site.py"]


def test_a_fixture_or_a_deleted_test_selects_its_folder(tree: Selector) -> None:
    plan = plan_of(tree, "src/api/tests/fixtures/a.json", "data/tests/test_gone.py")
    assert plan["python"] == ["data/tests", "src/api/tests"]


def test_a_script_that_imports_the_change_selects_its_tests(tree: Selector) -> None:
    plan = plan_of(tree, "src/api/x.py")
    assert plan["python"] == ["scripts/tests", "src/api/tests"]


def test_a_web_file_sets_vitest_and_its_e2e_tags(tree: Selector) -> None:
    assert plan_of(tree, "web/packages/ui/components/Badge/Badge.astro")["e2e"] == ["@ds:Badge"]
    assert plan_of(tree, "web/packages/ui/layouts/Frame/Frame.astro")["e2e"] == ["@ds:Frame"]
    assert plan_of(tree, "web/src/pages/index.astro")["e2e"] == ["@page:home"]
    plan = plan_of(tree, "web/src/lib/url.ts", "web/packages/ui/components/Badge/x.ts")
    assert plan["vitest"] and plan["e2e"] == ["all"] and plan["python"] == []


@pytest.mark.parametrize(
    ("glob", "path", "hit"),
    [
        ("**/conftest.py", "conftest.py", True),
        ("**/conftest.py", "src/a/tests/conftest.py", True),
        ("src/*/prompts/**", "src/a/b/prompts/x.md", False),
        ("models*.yaml", "models.production.yaml", True),
        ("models*.yaml", "src/models.yaml", False),
    ],
)
def test_a_glob_matches_whole_path_parts(glob: str, path: str, hit: bool) -> None:
    assert bool(pattern(glob).match(path)) is hit


def test_a_selector_error_gives_the_full_suite(tmp_path: Path) -> None:
    put(tmp_path, "devkit.toml", "[select]\n")
    plan = build(tmp_path, "origin/main", full=False, importers=lambda m: set())
    assert plan["full"] and plan["reasons"][0]["rule"].startswith("selector error")


def test_main_writes_the_contract_keys(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    out = tmp_path / "plan.json"
    assert select_tests.main(["--full", "--out", str(out), "--base", "origin/x"]) == 0
    plan = json.loads(out.read_text(encoding="utf-8"))
    assert set(plan) == KEYS and plan["full"] and plan["base"] == "origin/x"
    assert "plan: * [FULL=1] -> full" in capsys.readouterr().out


def test_a_selected_folder_holds_its_changed_test(tree: Selector) -> None:
    plan = plan_of(tree, "src/api/x.py", "src/api/tests/test_x.py")
    assert plan["python"] == ["scripts/tests", "src/api/tests"]
