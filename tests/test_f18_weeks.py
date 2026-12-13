"""Tests of F18 for the order of the weeks, their dates, and weeks with no dish (T09 to T11)."""

from pathlib import Path

from f05_support import make_home
from f09_texts import out
from f13_support import empty_shopping, rice_week, water_week
from f13_texts import FILE_47, no_dishes, shop_47
from f14_support import stamp
from f18_support import (
    egg_week,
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
    FILE_47_48,
    PROTOTYPE_FILE_18,
    no_dishes_n,
    no_dishes_n_zh,
    shop_47_48,
    shop_47_48_zh,
)
from recipe_menu.datafile import DataFolder
from recipe_menu.lang import Lang

EN, ZH = Lang.EN, Lang.ZH
HEAD_48 = "Shopping list for 2026-W48, 23 to 29 November 2026: 2 meals, 5 dishes"


def _names(folder: DataFolder) -> list[str]:
    """Gives the sorted names of the entries of ``shopping/``."""
    return sorted(item.name for item in folder.shopping.iterdir())


def test_f18_t09_the_weeks_in_any_order_and_repeated_give_one_list_and_one_file(
    example_folder: DataFolder, tmp_path: Path
) -> None:
    """v0.3-S10: five lines of the same two weeks, and the files of the single weeks stay."""
    home = make_home(tmp_path)
    y = DataFolder(two_weeks(example_folder, tmp_path, "y", empty_shopping))
    p47, p48 = y.shopping_file("2026-W47"), y.shopping_file("2026-W48")
    both = y.shopping_file("2026-W47", "2026-W48")
    assert shop_on(home, y.root, "shop", "2026-W47") == out(shop_47(p47))
    first = shop_on(home, y.root, "shop", "2026-W48")
    assert first == out(one_lines(y, "2026-W48", EN, p48))
    assert first[1].splitlines()[0] == HEAD_48
    assert p47.read_bytes() == FILE_47
    assert p48.read_bytes() == one_file(y, "2026-W48", EN)
    singles = {path: stamp(path) for path in (p47, p48)}
    for argv in (
        ("2026-W48", "2026-W47"),
        ("2026-W47", "2026-W48", "2026-W47"),
    ):
        result = shop_on(home, y.root, "shop", *argv, "--lang", "zh")
        assert result == out(shop_47_48_zh(both)), argv
        assert both.read_bytes() == PROTOTYPE_FILE_18
        assert {path: stamp(path) for path in (p47, p48)} == singles
    assert shop_on(home, y.root, "shop", "2026-W48", "2026-W48") == first
    assert p48.read_bytes() == singles[p48][0]
    for argv in (("next", "this", "this", "next"), ("2026-W48", "this")):
        assert shop_on(home, y.root, "shop", *argv) == out(shop_47_48(both)), argv
        assert both.read_bytes() == FILE_47_48
    assert _names(y) == ["2026-W47+2026-W48.md", "2026-W47.md", "2026-W48.md"]


def _with(lines: list[str], head: str, changes: dict[str, str]) -> list[str]:
    """Gives the lines with the heading and the rows that ``changes`` names replaced."""
    return [head, *(changes.get(line, line) for line in lines[1:])]


def test_f18_t10_weeks_with_a_gap_give_one_range_for_each_run_of_weeks(
    example_folder: DataFolder, tmp_path: Path
) -> None:
    """v0.3-S11: two weeks with a gap and three weeks, in English and in Chinese."""
    home = make_home(tmp_path)
    z = DataFolder(two_weeks(example_folder, tmp_path, "z", egg_week))
    gap, three = ("2026-W47", "2026-W49"), ("2026-W47", "2026-W48", "2026-W49")
    p_gap, p_three = z.shopping_file(*gap), z.shopping_file(*three)
    head = (
        "Shopping list for 2026-W47 and 2026-W49, "
        "16 to 22 November 2026 and 30 November to 6 December 2026: 5 meals, 10 dishes"
    )
    rows = {
        "  Tomato          600 g": "  Tomato          900 g",
        "  Scallion        5 stalks": "  Scallion        6 stalks",
        "  Egg             5 pieces": "  Egg             8 pieces",
    }
    expected = _with(shop_47(p_gap), head, rows)
    assert shop_on(home, z.root, "shop", "2026-W49", "2026-W47") == out(expected)
    assert expected == weeks_lines(z, list(gap), EN, p_gap)
    assert p_gap.read_bytes() == weeks_file(z, list(gap), EN)
    assert p_gap.read_bytes().startswith(
        b"# Shopping list for 2026-W47 and 2026-W49\n\n"
        b"16 to 22 November 2026 and 30 November to 6 December 2026: 5 meals, 10 dishes.\n"
    )
    head = (
        "Shopping list for 2026-W47, 2026-W48, and 2026-W49, "
        "16 November to 6 December 2026: 7 meals, 15 dishes"
    )
    rows = {
        "  Tomato          900 g": "  Tomato          1.2 kg",
        "  Scallion        8 stalks": "  Scallion        9 stalks",
        "  Egg             8 pieces": "  Egg             11 pieces",
    }
    expected = _with(shop_47_48(p_three), head, rows)
    assert shop_on(home, z.root, "shop", "2026-W49", "2026-W48", "2026-W47") == out(expected)
    assert expected == weeks_lines(z, list(three), EN, p_three)
    assert p_three.read_bytes() == weeks_file(z, list(three), EN)
    assert _names(z) == ["2026-W47+2026-W48+2026-W49.md", "2026-W47+2026-W49.md"]
    _check_chinese_and_next_to_each_other(home, z, gap, three)


def _check_chinese_and_next_to_each_other(
    home: Path, z: DataFolder, gap: tuple[str, ...], three: tuple[str, ...]
) -> None:
    """Inputs 2 and 3 of T10: the Chinese headings and titles, and 2026-W48 with 2026-W49."""
    first = shop_on(home, z.root, "shop", "2026-W49", "2026-W47", "--lang", "zh")
    assert first == out(weeks_lines(z, list(gap), ZH, z.shopping_file(*gap)))
    assert first[1].splitlines()[0] == (
        "2026-W47 和 2026-W49 购物清单，"
        "2026年11月16日至22日和 2026年11月30日至12月6日：5 餐，10 道菜"
    )
    assert (
        z.shopping_file(*gap).read_bytes().startswith("# 2026-W47 和 2026-W49 购物清单\n".encode())
    )
    argv = ("2026-W47", "2026-W49", "2026-W48", "--lang", "zh")
    second = shop_on(home, z.root, "shop", *argv)
    assert second == out(weeks_lines(z, list(three), ZH, z.shopping_file(*three)))
    assert second[1].splitlines()[0] == (
        "2026-W47、2026-W48 和 2026-W49 购物清单，2026年11月16日至12月6日：7 餐，15 道菜"
    )
    title = "# 2026-W47、2026-W48 和 2026-W49 购物清单\n".encode()
    assert z.shopping_file(*three).read_bytes().startswith(title)
    adjacent = ("2026-W48", "2026-W49")
    result = shop_on(home, z.root, "shop", "2026-W49", "2026-W48")
    assert result == out(weeks_lines(z, list(adjacent), EN, z.shopping_file(*adjacent)))
    assert result[1].splitlines()[0] == (
        "Shopping list for 2026-W48 and 2026-W49, 23 November to 6 December 2026: 3 meals, 6 dishes"
    )


NEW_YEAR = [
    (("2026-W01", "2025-W52"), ("2025-W52", "2026-W01"), EN),
    (("2027-W01", "2026-W52", "2026-W53"), ("2026-W52", "2026-W53", "2027-W01"), EN),
    (("2026-W52", "2027-W02", "--lang", "zh"), ("2026-W52", "2027-W02"), ZH),
    (("2027-W02", "2026-W53"), ("2026-W53", "2027-W02"), EN),
]
NEW_YEAR_HEADINGS = [
    "Shopping list for 2025-W52 and 2026-W01, "
    "22 December 2025 to 4 January 2026: 2 meals, 2 dishes",
    "Shopping list for 2026-W52, 2026-W53, and 2027-W01, "
    "21 December 2026 to 10 January 2027: 3 meals, 3 dishes",
    "2026-W52 和 2027-W02 购物清单，2026年12月21日至27日和 2027年1月11日至17日：2 餐，2 道菜",
    "Shopping list for 2026-W53 and 2027-W02, "
    "28 December 2026 to 3 January 2027 and 11 to 17 January 2027: 2 meals, 2 dishes",
]


def test_f18_t10_runs_of_weeks_cross_two_months_a_new_year_and_a_year_of_53_weeks(
    example_folder: DataFolder, tmp_path: Path
) -> None:
    """Input 4: the rice week of six weeks, and four lines across the new year."""
    home = make_home(tmp_path)
    weeks = ("2025-W52", "2026-W01", "2026-W52", "2026-W53", "2027-W01", "2027-W02")
    root = two_weeks(example_folder, tmp_path, "g", *(rice_week(week) for week in weeks))
    g = DataFolder(root)
    for (argv, names, lang), heading in zip(NEW_YEAR, NEW_YEAR_HEADINGS, strict=True):
        path = g.shopping_file(*names)
        result = shop_on(home, root, "shop", *argv)
        expected = weeks_lines(g, list(names), lang, path)
        assert result == out(expected), names
        assert expected[0] == heading
        assert path.read_bytes() == weeks_file(g, list(names), lang), names
    assert _names(g) == [
        "2025-W52+2026-W01.md",
        "2026-W52+2026-W53+2027-W01.md",
        "2026-W52+2027-W02.md",
        "2026-W53+2027-W02.md",
    ]


def _menu_new(home: Path, root: Path, week: str) -> None:
    """Runs ``menu new`` for a week and checks its exit code."""
    assert shop_on(home, root, "menu", "new", week)[0] == 0


def test_f18_t11_a_week_with_no_dish_is_named_but_adds_nothing(
    example_folder: DataFolder, tmp_path: Path
) -> None:
    """v0.3-S13: an empty week among others, and weeks that all hold no dish."""
    home = make_home(tmp_path)
    e = DataFolder(two_weeks(example_folder, tmp_path, "e"))
    for week in ("2026-W46", "2026-W49"):
        _menu_new(home, e.root, week)
    path = e.shopping_file("2026-W46", "2026-W47")
    head = "Shopping list for 2026-W46 and 2026-W47, 9 to 22 November 2026: 4 meals, 9 dishes"
    expected = _with(shop_47(path), head, {})
    assert shop_on(home, e.root, "shop", "2026-W46", "2026-W47") == out(expected)
    assert expected == weeks_lines(e, ["2026-W46", "2026-W47"], EN, path)
    assert path.read_bytes() == weeks_file(e, ["2026-W46", "2026-W47"], EN)
    nothing = no_dishes_n(["2026-W46", "2026-W49"])
    assert nothing == (
        "The menus for 2026-W46 and 2026-W49 have no dishes, so there is nothing to buy. "
        "No file was saved."
    )
    assert shop_on(home, e.root, "shop", "2026-W46", "2026-W49") == out([nothing])
    assert _names(e) == ["2026-W46+2026-W47.md"]
    zh = shop_on(home, e.root, "shop", "2026-W49", "2026-W46", "--lang", "zh")
    assert zh == out([no_dishes_n_zh(["2026-W46", "2026-W49"])])
    assert no_dishes_n_zh(["2026-W46", "2026-W49"]) == (
        "2026-W46 和 2026-W49 的菜单没有菜，所以没有要买的东西。没有保存文件。"
    )
    assert shop_on(home, e.root, "shop", "2026-W46", "2026-W46") == out([no_dishes("2026-W46")])
    assert _names(e) == ["2026-W46+2026-W47.md"]
    _empty_weeks_keep_the_old_file(home, e)


def _empty_weeks_keep_the_old_file(home: Path, e: DataFolder) -> None:
    """Inputs 3 and 4 of T11: an old file of the weeks stays, and three empty weeks."""
    old = e.shopping_file("2026-W46", "2026-W49")
    old.write_bytes(b"old\n")
    before = stamp(old)
    result, calls, _ = traced_on(home, e.root, (), "shop", "2026-W49", "2026-W46")
    assert result == out([no_dishes_n(["2026-W46", "2026-W49"])])
    assert not [call for call in calls if call.split()[0] in ("mkdir", "unlink", "open", "move")]
    assert stamp(old) == before
    _menu_new(home, e.root, "2026-W45")
    three = ["2026-W45", "2026-W46", "2026-W49"]
    result = shop_on(home, e.root, "shop", "2026-W49", "2026-W45", "2026-W46")
    assert result == out([no_dishes_n(three)])
    assert result[1] == (
        "The menus for 2026-W45, 2026-W46, and 2026-W49 have no dishes, so there is nothing to "
        "buy. No file was saved.\n"
    )
    result = shop_on(home, e.root, "shop", "2026-W46", "2026-W45", "2026-W49", "--lang", "zh")
    assert result == out([no_dishes_n_zh(three)])
    assert result[1].startswith("2026-W45、2026-W46 和 2026-W49 的菜单没有菜")


def test_f18_t11_weeks_with_dishes_that_need_nothing_to_buy_are_saved(
    example_folder: DataFolder, tmp_path: Path
) -> None:
    """Input 5: the water week and an empty week give the line of nothing to buy and a file."""
    home = make_home(tmp_path)
    v = DataFolder(two_weeks(example_folder, tmp_path, "v", water_week, week_as("2026-W51", {})))
    weeks = ["2026-W50", "2026-W51"]
    path = v.shopping_file(*weeks)
    heading = "Shopping list for 2026-W50 and 2026-W51, 7 to 20 December 2026: 1 meal, 1 dish"
    expected = [heading, "", "There is nothing to buy.", "", f"Saved {path}"]
    assert shop_on(home, v.root, "shop", *weeks) == out(expected)
    assert expected == weeks_lines(v, weeks, EN, path)
    assert path.read_bytes() == weeks_file(v, weeks, EN)
    result = shop_on(home, v.root, "shop", "2026-W51", "2026-W50", "--lang", "zh")
    expected = [
        "2026-W50 和 2026-W51 购物清单，2026年12月7日至20日：1 餐，1 道菜",
        "",
        "没有要买的东西。",
        "",
        f"已保存 {path}",
    ]
    assert result == out(expected)
    assert expected == weeks_lines(v, weeks, ZH, path)
    assert path.read_bytes() == weeks_file(v, weeks, ZH)
