from pathlib import Path

import pytest
from evaltask.stamp import _files

pytestmark = pytest.mark.eval


def _tree(root: Path) -> None:
    (root / "src" / "kernel").mkdir(parents=True)
    (root / "src" / "kernel" / "__init__.py").write_text("from kernel.clock import Clock\n", encoding="utf-8")
    (root / "src" / "kernel" / "clock.py").write_text("class Clock: ...\n", encoding="utf-8")
    (root / "src" / "pipeline.py").write_text("from kernel import Clock\n", encoding="utf-8")
    (root / "models.yaml").write_text("models: {}\n", encoding="utf-8")


@pytest.mark.req("R-M11")
def test_the_code_hash_takes_each_file_once_with_its_real_name(tmp_path: Path) -> None:
    _tree(tmp_path)
    names = [path.relative_to(tmp_path).as_posix() for path in _files(tmp_path)]
    assert names == ["models.yaml", "src/kernel/__init__.py", "src/kernel/clock.py", "src/pipeline.py"]
