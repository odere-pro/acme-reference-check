from collections import Counter

import pytest

from kernel import FAULT_GROUPS, Code

pytestmark = pytest.mark.req("R-M8")


def test_each_code_is_in_exactly_one_fault_group_or_is_ok() -> None:
    counts = Counter(code for group in FAULT_GROUPS for code in group)
    assert set(counts) | {Code.OK} == set(Code)
    assert Code.OK not in counts
    assert [code for code, count in counts.items() if count > 1] == []
