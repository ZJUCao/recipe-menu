"""Test of F18 for the performance target PT01 of recipe-menu shop of two weeks (T22)."""

from collections.abc import Callable
from pathlib import Path

import pytest

from f18_support import pt01_weeks, weeks_file
from pt01_support import command_run, command_runs, make_pt01, record_times, time_limit
from recipe_menu.datafile import DataFolder
from recipe_menu.lang import Lang

CATEGORIES = [
    "Vegetables and fruit",
    "Meat and seafood",
    "Eggs, dairy, and tofu",
    "Rice, flour, and oil",
    "Seasonings",
    "Other",
]


def _check_facts(text: str) -> None:
    """Checks the facts that the plan takes from the model: the lines, the groups, the pantry."""
    lines = text.split("\n")[:-1]
    assert lines[0] == (
        "Shopping list for 2026-W26 and 2026-W27, 22 June to 5 July 2026: 42 meals, 126 dishes"
    )
    assert len(lines) == 302
    assert [line for line in lines if line in CATEGORIES] == CATEGORIES
    assert sum(line.startswith("  ") for line in lines) == 290
    pantry = next(line for line in lines if line.startswith("Not on the list"))
    assert len(pantry.split(": ", 1)[1].split(", ")) == 10


# pytest warns that record_property is incompatible with xunit2, but pytest 9.2.0 writes the
# properties into the xunit2 JUnit file anyway, so the warning is silenced.
@pytest.mark.filterwarnings("ignore:record_property is incompatible:pytest.PytestWarning")
def test_f18_t22_shop_finishes_two_pt01_weeks_within_the_limit(
    tmp_path: Path, record_property: Callable[[str, object], None]
) -> None:
    """PT01: the median of 5 runs of python -m recipe_menu shop of two weeks is under the limit."""
    pt01 = tmp_path / "pt01"
    make_pt01(pt01)
    expected = pt01_weeks(pt01)
    _check_facts(expected[1])
    argv = ["shop", "2026-W26", "2026-W27"]
    command_run(tmp_path, pt01, argv, expected)
    times = command_runs(tmp_path, pt01, argv, expected)
    saved = pt01 / "shopping"
    assert [path.name for path in saved.iterdir()] == ["2026-W26+2026-W27.md"]
    data = (saved / "2026-W26+2026-W27.md").read_bytes()
    assert data == weeks_file(DataFolder(pt01), ["2026-W26", "2026-W27"], Lang.EN)
    assert len(data) == 12051
    median = record_times(record_property, times)
    assert median < time_limit(), (median, times)
