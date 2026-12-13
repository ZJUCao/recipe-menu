"""Test of F18 for the size of requirements 7: shop of four weeks of the PT01 folder (T20)."""

from pathlib import Path

from f05_support import make_home
from f09_texts import out
from f18_support import shop_on, weeks_file, weeks_lines
from pt01_support import PT01_LINES, make_pt01
from recipe_menu.datafile import DataFolder
from recipe_menu.lang import Lang

WEEKS = ["2026-W49", "2026-W50", "2026-W51", "2026-W52"]
CATEGORIES = [
    "Vegetables and fruit",
    "Meat and seafood",
    "Eggs, dairy, and tofu",
    "Rice, flour, and oil",
    "Seasonings",
    "Other",
]
HEADING = (
    "Shopping list for 2026-W49, 2026-W50, 2026-W51, and 2026-W52, "
    "30 November to 27 December 2026: 84 meals, 252 dishes"
)


def _check_facts(lines: list[str]) -> None:
    """Checks the facts that the plan takes from the model: the lines, the groups, the pantry."""
    assert lines[0] == HEADING
    assert len(lines) == 302
    assert [line for line in lines if line in CATEGORIES] == CATEGORIES
    assert sum(line.startswith("  ") for line in lines) == 290
    pantry = next(line for line in lines if line.startswith("Not on the list"))
    assert len(pantry.split(": ", 1)[1].split(", ")) == 10


def test_f18_t20_shop_of_four_weeks_of_the_pt01_folder_makes_one_list_and_check_passes(
    tmp_path: Path,
) -> None:
    """One list of 84 meals and 252 dishes, one range of dates, and a folder that checks clean."""
    home = make_home(tmp_path)
    pt01 = tmp_path / "pt01"
    make_pt01(pt01)
    folder = DataFolder(pt01)
    path = folder.shopping_file(*WEEKS)
    expected = weeks_lines(folder, WEEKS, Lang.EN, path)
    _check_facts(expected)
    result = shop_on(home, pt01, "shop", "2026-W52", "2026-W51", "2026-W50", "2026-W49")
    assert result == out(expected)
    assert [item.name for item in folder.shopping.iterdir()] == [path.name]
    data = path.read_bytes()
    assert data == weeks_file(folder, WEEKS, Lang.EN)
    assert len(data) == 13859
    assert shop_on(home, pt01, "check") == out(PT01_LINES)
