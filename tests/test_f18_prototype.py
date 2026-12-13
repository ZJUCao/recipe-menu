"""Tests of F18 for the example of the design and the prototype at ``main`` (T07, T08)."""

from collections.abc import Sequence
from pathlib import Path

from f05_support import make_home
from f09_texts import err, out
from f11_texts import no_menu, not_a_week
from f13_support import empty_shopping
from f14_support import stamp
from f18_support import (
    dates,
    iso,
    one_file,
    one_lines,
    shop_on,
    traced_on,
    two_weeks,
    week_as,
    weeks_file,
    weeks_lines,
)
from f18_texts import (
    DATE_RANGES,
    FILE_47_48,
    NINE,
    PROTOTYPE_FILE_18,
    and_text,
    shop_47_48,
    shop_47_48_zh,
    too_many,
)
from recipe_menu.datafile import DataFolder
from recipe_menu.lang import BiText, Lang
from recipe_menu.text import display_width

PANTRY = "Cooking oil, Salt, Sugar, Soy sauce, Sichuan pepper"


def _row(name: str, amount: str) -> str:
    """Writes one line of a group, whose names are 13 columns wide."""
    return f"  {name:13}   {amount}"


def _listed(root: Path, heading: str, groups: list[str], *weeks: str) -> list[str]:
    """Gives the lines of a saved list: the heading, the groups, the pantry line, and ``Saved``."""
    file = DataFolder(root).shopping_file(*weeks)
    return [
        heading,
        "",
        *groups,
        "",
        f"Not on the list, because they are in the pantry: {PANTRY}",
        "",
        f"Saved {file}",
    ]


ONE_WEEK = [
    "Vegetables and fruit",
    _row("Tomato", "600 g"),
    _row("Choy sum", "1.5 kg"),
    _row("Scallion", "5 stalks"),
    _row("Ginger", "6 slices"),
    _row("Garlic", "11 cloves"),
    "Meat and seafood",
    _row("Minced pork", "100 g"),
    _row("Chicken wings", "1 kg"),
    "Eggs, dairy, and tofu",
    _row("Egg", "5 pieces"),
    _row("Tofu", "1 block"),
    "Rice, flour, and oil",
    _row("Rice", "640 g"),
    _row("Noodles", "200 g"),
    "Seasonings",
    _row("Doubanjiang", "15 ml"),
    _row("White pepper", "to taste"),
    "Other",
    _row("Cola", "2 cans"),
]
TWO_WEEKS = [
    "Vegetables and fruit",
    _row("Tomato", "900 g"),
    _row("Choy sum", "2 kg"),
    _row("Scallion", "8 stalks"),
    _row("Ginger", "9 slices"),
    _row("Garlic", "14 cloves"),
    "Meat and seafood",
    _row("Pork belly", "500 g"),
    _row("Minced pork", "100 g"),
    _row("Chicken wings", "1 kg"),
    "Eggs, dairy, and tofu",
    _row("Egg", "8 pieces"),
    _row("Tofu", "1 block"),
    "Rice, flour, and oil",
    _row("Rice", "960 g"),
    _row("Noodles", "200 g"),
    "Seasonings",
    _row("Rock sugar", "30 g"),
    _row("Doubanjiang", "15 ml"),
    _row("White pepper", "to taste"),
    "Other",
    _row("Cola", "2 cans"),
]


def _run(home: Path, root: Path, *argv: str) -> tuple[int, list[str], list[str]]:
    """Runs ``main`` on Tuesday 17 November 2026 and gives the code and the lines of both."""
    code, shown, error = shop_on(home, root, *argv)
    return code, shown.splitlines(), error.splitlines()


def test_f18_t07_the_example_of_the_design_runs_at_main(
    example_folder: DataFolder, tmp_path: Path
) -> None:
    """The prototype in both languages, then weeks twice, with a gap, three, empty, and wrong."""
    home = make_home(tmp_path)
    root = example_folder.root
    folder = example_folder
    week_as(
        "2026-W48",
        {"monday": ["red-braised-pork", "choy-sum", "rice"], "thursday": ["tomato-egg", "rice"]},
    )(root)
    heading = "Shopping list for 2026-W47 and 2026-W48, 16 to 29 November 2026: 6 meals, 14 dishes"
    expected = _listed(root, heading, TWO_WEEKS, "2026-W47", "2026-W48")
    assert _run(home, root, "shop", "this", "next") == (0, expected, [])
    code, lines, error = _run(home, root, "shop", "next", "this", "2026-W47", "--lang", "zh")
    file = folder.shopping_file("2026-W47", "2026-W48")
    assert (code, error) == (0, [])
    assert lines[0] == "2026-W47 和 2026-W48 购物清单，2026年11月16日至29日：6 餐，14 道菜"
    assert lines[-1] == f"已保存 {file}"
    text = file.read_bytes().decode("utf-8")
    assert text.splitlines()[:3] == [
        "# 2026-W47 和 2026-W48 购物清单",
        "",
        "2026年11月16日至29日：6 餐，14 道菜。",
    ]
    assert text.endswith("- [ ] 可乐 2 罐\n\n常备，不用买：食用油、盐、糖、生抽、花椒\n")
    assert "\r" not in text
    code, lines, error = _run(home, root, "shop", "2026-W48", "2026-W48")
    assert (code, error) == (0, [])
    assert lines[0] == "Shopping list for 2026-W48, 23 to 29 November 2026: 2 meals, 5 dishes"
    assert lines[-1] == f"Saved {folder.shopping_file('2026-W48')}"
    _gaps_and_empty_weeks(home, root)
    _errors_save_nothing(home, root)
    assert sorted(path.name for path in folder.shopping.iterdir()) == [
        "2026-W46+2026-W47.md",
        "2026-W47+2026-W48+2026-W49.md",
        "2026-W47+2026-W48.md",
        "2026-W47+2026-W49.md",
        "2026-W48.md",
    ]


def _gaps_and_empty_weeks(home: Path, root: Path) -> None:
    """Weeks with a gap, three weeks, an empty week among others, and weeks that are all empty."""
    week_as("2026-W49", {"wednesday": ["tomato-egg"]})(root)
    gap = list(ONE_WEEK)
    gap[1] = _row("Tomato", "900 g")
    gap[3] = _row("Scallion", "6 stalks")
    gap[10] = _row("Egg", "8 pieces")
    heading = (
        "Shopping list for 2026-W47 and 2026-W49, "
        "16 to 22 November 2026 and 30 November to 6 December 2026: 5 meals, 10 dishes"
    )
    expected = _listed(root, heading, gap, "2026-W47", "2026-W49")
    assert _run(home, root, "shop", "2026-W49", "2026-W47") == (0, expected, [])
    three = list(TWO_WEEKS)
    three[1] = _row("Tomato", "1.2 kg")
    three[3] = _row("Scallion", "9 stalks")
    three[11] = _row("Egg", "11 pieces")
    heading = (
        "Shopping list for 2026-W47, 2026-W48, and 2026-W49, "
        "16 November to 6 December 2026: 7 meals, 15 dishes"
    )
    weeks = ("2026-W47", "2026-W48", "2026-W49")
    expected = _listed(root, heading, three, *weeks)
    assert _run(home, root, "shop", "2026-W49", "2026-W48", "2026-W47") == (0, expected, [])
    week_as("2026-W46", {})(root)
    heading = "Shopping list for 2026-W46 and 2026-W47, 9 to 22 November 2026: 4 meals, 9 dishes"
    expected = _listed(root, heading, ONE_WEEK, "2026-W46", "2026-W47")
    assert _run(home, root, "shop", "2026-W46", "2026-W47") == (0, expected, [])
    week_as("2026-W50", {})(root)
    nothing = (
        "The menus for 2026-W46 and 2026-W50 have no dishes, so there is nothing to buy. "
        "No file was saved."
    )
    assert _run(home, root, "shop", "2026-W50", "2026-W46") == (0, [nothing], [])


def _errors_save_nothing(home: Path, root: Path) -> None:
    """The earliest week without a menu, a wrong week, 9 different weeks, and 8 with a gap."""
    assert _run(home, root, "shop", "2026-W53", "2026-W47", "2026-W51") == (
        1,
        [],
        [no_menu("2026-W51")],
    )
    assert _run(home, root, "shop", "2026-W47", "2026-W99") == (2, [], [not_a_week("2026-W99")])
    assert _run(home, root, "shop", *NINE) == (2, [], [too_many(9)])
    assert _run(home, root, "shop", *NINE[:8], "2026-W47") == (1, [], [no_menu("2026-W40")])


def _amount_column(lines: Sequence[str], column: int) -> None:
    """Checks that the amount of each line of a group starts at the display column."""
    groups = [line for line in lines if line.startswith("  ")]
    assert len(groups) == 16
    for line in groups:
        start = next(
            index for index in range(len(line) + 1) if display_width(line[:index]) >= column
        )
        assert display_width(line[:start]) == column, line
        assert line[start - 1] == " " and line[start] != " ", line


def _check_builders(x: DataFolder, path: Path) -> None:
    """Checks that the builders give the prototype, one week's output, and the dates of T02."""
    both = ["2026-W47", "2026-W48"]
    assert weeks_lines(x, both, Lang.EN, path) == shop_47_48(path)
    assert weeks_file(x, both, Lang.EN) == FILE_47_48
    assert weeks_lines(x, both, Lang.ZH, path) == shop_47_48_zh(path)
    assert weeks_file(x, both, Lang.ZH) == PROTOTYPE_FILE_18
    for week in both:
        single = x.shopping_file(week)
        for lang in (Lang.EN, Lang.ZH):
            assert weeks_lines(x, [week], lang, single) == one_lines(x, week, lang, single)
            assert weeks_file(x, [week], lang) == one_file(x, week, lang)
    for names, english, chinese in DATE_RANGES:
        assert dates(names) == BiText(english, chinese), names
    for name in ("2026-W01", "2026-W23", "2026-W47", "2026-W53", "2027-W01", "0001-W01"):
        assert dates([name]) == iso(name).date_range, name
    assert and_text(["2026-W47", "2026-W48"], True) == "2026-W47 和 2026-W48"


def test_f18_t08_the_prototype_in_english_and_in_chinese_and_its_file(
    example_folder: DataFolder, tmp_path: Path
) -> None:
    """The builders, the two outputs, the files, and the week that has no menu."""
    home = make_home(tmp_path)
    x = DataFolder(two_weeks(example_folder, tmp_path, "x"))
    path = x.shopping_file("2026-W47", "2026-W48")
    _check_builders(x, path)
    result = shop_on(home, x.root, "shop", "this", "next")
    assert result == out(shop_47_48(path))
    assert [item.name for item in x.shopping.iterdir()] == ["2026-W47+2026-W48.md"]
    data = path.read_bytes()
    assert data == FILE_47_48
    assert not data.startswith(b"\xef\xbb\xbf")
    assert b"\r" not in data
    assert sum(line.startswith("- [ ] ") for line in data.decode("utf-8").splitlines()) == 16
    _amount_column(result[1].splitlines(), 18)
    result = shop_on(home, x.root, "shop", "this", "next", "--lang", "zh")
    assert result == out(shop_47_48_zh(path))
    assert path.read_bytes() == PROTOTYPE_FILE_18
    assert [item.name for item in x.shopping.iterdir()] == ["2026-W47+2026-W48.md"]
    _amount_column(result[1].splitlines(), 15)
    before = stamp(path)
    result, calls, _ = traced_on(home, x.root, (), "shop", "this", "2026-W49")
    assert result == err(1, [no_menu("2026-W49")])
    assert not [call for call in calls if call.startswith("read menus/")]
    assert stamp(path) == before


def test_f18_t08_the_scenario_s09_in_a_folder_with_an_empty_shopping(
    example_folder: DataFolder, tmp_path: Path
) -> None:
    """v0.3-S09: the English list, then the Chinese list that replaces its file."""
    home = make_home(tmp_path)
    y = DataFolder(two_weeks(example_folder, tmp_path, "y", empty_shopping))
    path = y.shopping_file("2026-W47", "2026-W48")
    assert shop_on(home, y.root, "shop", "2026-W47", "2026-W48") == out(shop_47_48(path))
    assert shop_on(home, y.root, "shop", "2026-W47", "2026-W48", "--lang", "zh") == out(
        shop_47_48_zh(path)
    )
    assert [item.name for item in y.shopping.iterdir()] == ["2026-W47+2026-W48.md"]
    assert path.read_bytes() == PROTOTYPE_FILE_18
