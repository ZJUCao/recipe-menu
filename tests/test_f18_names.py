"""Tests of F18 for ``weeks_date_range`` and ``DataFolder.shopping_file`` (T02, T03)."""

from pathlib import Path

import pytest

from f18_support import iso
from f18_texts import DATE_RANGES
from recipe_menu.datafile import DataFolder
from recipe_menu.lang import BiText
from recipe_menu.menus import IsoWeek, weeks_date_range


def _weeks(*numbers: int, year: int = 2026) -> tuple[IsoWeek, ...]:
    """Gives the weeks of one year with the numbers."""
    return tuple(IsoWeek(year, number) for number in numbers)


def test_f18_t02_weeks_that_follow_each_other_share_one_range_and_gaps_give_more() -> None:
    """The example of 3.3 and inputs 2 to 9: ranges in one month, two months, and two years."""
    for names, english, chinese in DATE_RANGES:
        weeks = [iso(name) for name in names]
        assert weeks_date_range(weeks) == BiText(english, chinese), names
        assert weeks_date_range(tuple(weeks)) == BiText(english, chinese), names


def test_f18_t02_one_week_gives_its_own_date_range() -> None:
    """Input 1: a list of one week gives ``date_range`` for weeks of every kind."""
    singles = [(2026, 1), (2026, 23), (2026, 47), (2026, 53), (2027, 1), (1, 1)]
    for year, number in singles:
        week = IsoWeek(year, number)
        assert weeks_date_range((week,)) == week.date_range, week


def test_f18_t02_a_list_is_taken_as_well_as_a_tuple() -> None:
    """The weeks may be a list, as in input 6 and in the example."""
    expected = BiText("5 October to 29 November 2026", "2026年10月5日至11月29日")
    assert weeks_date_range(list(_weeks(*range(41, 49)))) == expected
    assert weeks_date_range(_weeks(*range(41, 49))) == expected


def test_f18_t02_no_week_or_weeks_out_of_order_raise_value_error() -> None:
    """Input 10 and the example: an empty sequence, a repeat, and weeks out of order."""
    wrong = [(), _weeks(48, 47), _weeks(47, 47), _weeks(47, 48, 48), _weeks(48, 49, 47)]
    for weeks in wrong:
        with pytest.raises(ValueError):
            weeks_date_range(weeks)
    with pytest.raises(ValueError):
        weeks_date_range([])


def test_f18_t02_an_item_that_is_not_a_week_raises_type_error() -> None:
    """Input 11 and the example: a number, a text, and ``None`` in place of a week."""
    for weeks in [(IsoWeek(2026, 47), 48), (None,), (IsoWeek(2026, 47), "2026-W48")]:
        with pytest.raises(TypeError):
            weeks_date_range(weeks)  # type: ignore[arg-type]


def test_f18_t03_the_names_are_joined_with_plus_in_their_order(tmp_path: Path) -> None:
    """The example of 3.4 and inputs 1 to 4 and 6, and the folder stays empty."""
    root = tmp_path / "root"
    root.mkdir()
    folder = DataFolder(root)
    shopping = root / "shopping"
    assert folder.shopping_file("2026-W47") == shopping / "2026-W47.md"
    assert folder.shopping_file("2026-W47", "2026-W48") == shopping / "2026-W47+2026-W48.md"
    three = folder.shopping_file("2026-W47", "2026-W48", "2026-W49")
    assert three.name == "2026-W47+2026-W48+2026-W49.md"
    names = [f"2026-W{number}" for number in range(41, 49)]
    eight = folder.shopping_file(*names)
    assert eight == shopping / f"{'+'.join(names)}.md"
    assert len(eight.name) == 74
    assert folder.shopping_file("2026-W47", "2026-W49") == shopping / "2026-W47+2026-W49.md"
    assert folder.shopping_file("2026-W53", "2027-W01") == shopping / "2026-W53+2027-W01.md"
    assert folder.shopping_file("a", "b") == shopping / "a+b.md"
    expected = shopping / "2026-W47+2026-W48+x.md"
    assert folder.shopping_file("2026-W47", "2026-W48", "x") == expected
    assert folder.shopping_file("2026-W10", "2026-W9") == shopping / "2026-W10+2026-W9.md"
    with pytest.raises(ValueError):
        folder.shopping_file("2026-W9", "2026-W10")
    assert folder.shopping_file("2026-W47") == shopping / "2026-W47.md"
    assert list(root.iterdir()) == []


WRONG_NAMES = [
    ("2026-W47", ""),
    ("2026-W47", "a/b"),
    ("2026-W47", "a\\b"),
    ("2026-W47", "a:b"),
    ("2026-W47", "a\x00b"),
    ("..", "a"),
    ("", "a"),
    ("2026-W47", "2026-W47"),
    ("2026-W48", "2026-W47"),
    ("2026-W47", "2026-W49", "2026-W48"),
    ("2026-W48", "2026-W47"),
    ("2026-W47", "2026-W48", "2026-W48"),
    ("2026-W47", "2026-W48/x"),
]


def test_f18_t03_a_name_that_breaks_the_rule_or_the_order_raises_value_error(
    tmp_path: Path,
) -> None:
    """Input 5 and the example: each wrong set of names raises, and the folder stays empty."""
    root = tmp_path / "root"
    root.mkdir()
    folder = DataFolder(root)
    for names in WRONG_NAMES:
        with pytest.raises(ValueError):
            folder.shopping_file(*names)
    assert list(root.iterdir()) == []
