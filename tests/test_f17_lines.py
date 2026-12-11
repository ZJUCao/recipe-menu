"""Tests of F17 for the new lines: the left-out line, the after-all line, and the tag (T11-T13)."""

from pathlib import Path

from f05_support import copy_example, make_home
from f05_texts import Result
from f09_support import made
from f09_texts import out
from f13_support import pristine
from f14_support import (
    DINNER,
    IN_ZH,
    LUNCH_DINNER,
    W47,
    WEEK_48,
    FrontSource,
    filled,
    new_menu,
    one_each,
    stamp,
    suggest,
    week_line,
    with_dishes,
)
from f14_texts import first, first_zh, refill, refill_zh, some, some_zh
from f17_support import (
    Both,
    dinners_of,
    dinners_text,
    menu_of,
    new_week,
    pair_of,
    recent_folder,
    run_both,
    with_recent,
)
from f17_texts import (
    QUICK13,
    QUICK_TAG,
    W47_IDS,
    after_all,
    after_all_zh,
    left_out,
    left_out_zh,
    plus,
)
from recipe_menu.datafile import DataFolder
from recipe_menu.settings import Meal

RBP = "red-braised-pork"
W46 = "2026-W46"
NEW_48 = new_menu(WEEK_48, LUNCH_DINNER)
THREE_QUICK = ["choy-sum", "tomato-egg", "tomato-egg-noodles"]


def _same(both: Both, expected: tuple[Result, Result]) -> None:
    """Checks the English and the Chinese result of a pair of runs."""
    assert both.english == expected[0]
    assert both.chinese == expected[1]


def _some(
    filled_count: int, empty: int, kept: int, why: str = "left", tag: tuple[str, str] | None = None
) -> tuple[list[str], list[str]]:
    """Gives the lines of 2026-W48 for the counts of a run that fills some meals."""
    names = (None, None) if tag is None else tag
    return (
        some(WEEK_48, filled_count, empty, kept, why, names[0]),
        some_zh(WEEK_48, filled_count, empty, kept, why, names[1]),
    )


def test_f17_t11_the_left_out_line_counts_the_recipes_once_and_names_the_weeks(
    example_folder: DataFolder, tmp_path: Path
) -> None:
    """Four inputs: the forms for one recipe and for more, one week and more, and 3 weeks."""
    home = make_home(tmp_path)
    source = pristine(example_folder, tmp_path)
    both = run_both(home, source, tmp_path, "i1", [dinners_of(W47, ["rice"]), NEW_48])
    _same(both, pair_of(_some(7, 14, 0), (1, [W47]), (1, [W47])))
    assert both.english[1].splitlines()[1] == "Left out the 1 recipe of the menu of 2026-W47."
    changes = [dinners_of(W46, [RBP]), menu_of(WEEK_48, [RBP])]
    both = run_both(home, source, tmp_path, "i2", changes)
    _same(both, pair_of(_some(6, 13, 1), (6, [W47]), (6, [W47])))
    assert both.source.calls == [([], 0), (W47_IDS, 6)]
    changes = [dinners_of(W46, ["rice"]), dinners_of(W47, ["rice"]), NEW_48]
    both = run_both(home, source, tmp_path, "i3", changes)
    _same(both, pair_of(_some(7, 14, 0), (1, [W46, W47]), (1, [W47])))
    line = "Left out the 1 recipe of the menus of 2026-W46 and 2026-W47."
    assert both.english[1].splitlines()[1] == line
    weeks = ["2026-W45", W46, W47]
    changes = [
        with_recent("3"),
        dinners_of("2026-W45", ["mapo-tofu"]),
        dinners_of(W46, ["choy-sum"]),
        dinners_of(W47, ["cola-wings"]),
        NEW_48,
    ]
    both = run_both(home, source, tmp_path, "i4", changes)
    _same(both, pair_of(_some(7, 14, 0), (3, weeks), (3, weeks)))
    lines = both.chinese[1].splitlines()
    assert lines[1:3] == [
        "避开了 2026-W45、2026-W46 和 2026-W47 菜单里的 3 个菜谱。",
        "有 3 餐还是用了 2026-W45、2026-W46 和 2026-W47 菜单里的菜谱，因为没有别的菜谱可选了。",
    ]


def _kept_meals(home: Path, source: DataFolder, tmp_path: Path) -> None:
    """Inputs 1 and 2: the table with kept meals, and the refill of 2 and of 1 meal."""
    both = run_both(home, source, tmp_path, "k1", [menu_of(WEEK_48, [RBP] * 12)])
    base = (refill(WEEK_48, 2, 12), refill_zh(WEEK_48, 2, 12))
    _same(both, pair_of(base, (6, [W47]), (2, [W47])))
    assert both.source.calls == [([], 0), (W47_IDS, 2)]
    both = run_both(home, source, tmp_path, "k2", [menu_of(WEEK_48, ["choy-sum"] * 13)])
    base = (refill(WEEK_48, 1, 13), refill_zh(WEEK_48, 1, 13))
    _same(both, pair_of(base, (5, [W47])))
    assert both.source.calls == [([RBP], 1)]


def _no_meal_filled(home: Path, source: DataFolder, tmp_path: Path) -> None:
    """Input 3: a meal of 2 dishes with 1 recipe left, so no meal is filled and no file written."""
    lists = (["choy-sum"], ["cola-wings"], ["mapo-tofu"], [RBP], ["rice"], ["tomato-egg"], [])
    changes = [DINNER, with_dishes("{ dinner = 2 }"), dinners_of(W47, ["tomato-egg-noodles"])]
    expected = pair_of(_some(0, 1, 6, "few"), (1, [W47]))
    for name, rest, wanted in (("k3e", (), expected[0]), ("k3z", IN_ZH, expected[1])):
        root = made(source, tmp_path, name, *changes, dinners_of(WEEK_48, *lists))
        file = root / "menus" / f"{WEEK_48}.toml"
        before = stamp(file)
        front = FrontSource()
        assert suggest(home, root, *week_line(WEEK_48, *rest), random=front) == wanted
        assert front.calls == [([], 0), (["tomato-egg-noodles"], 1)]
        assert stamp(file) == before
        assert file.read_text(encoding="utf-8") == dinners_text(WEEK_48, *lists)


def _three_weeks(home: Path, source: DataFolder, tmp_path: Path) -> None:
    """Input 4: a meal of 3 dishes with one recipe of each group, and one meal filled."""
    week = ["choy-sum"], ["cola-wings"], ["mapo-tofu"], ["tomato-egg-noodles"]
    changes = [DINNER, with_dishes("{ dinner = 3 }"), dinners_of(W46, ["rice"])]
    changes += [dinners_of(W47, ["tomato-egg"]), dinners_of(WEEK_48, *week)]
    both = run_both(home, source, tmp_path, "k4", changes)
    _same(both, pair_of(_some(1, 3, 4), (2, [W46, W47]), (1, [W46, W47])))
    third = "1 meal got a recipe of the menus of 2026-W46 and 2026-W47 after all, because "
    assert both.english[1].splitlines()[2] == third + "no other recipe was left."
    assert both.source.calls == [([RBP], 1), (["rice"], 1), (["tomato-egg"], 1)]
    friday = [RBP, "rice", "tomato-egg"]
    expected = dinners_text(WEEK_48, *week, friday)
    assert (both.root / "menus" / f"{WEEK_48}.toml").read_text(encoding="utf-8") == expected


def test_f17_t12_the_after_all_line_counts_the_meals_and_the_table_holds_the_new_lines(
    example_folder: DataFolder, tmp_path: Path
) -> None:
    """Four inputs: a refill, a refill with no after-all line, no meal filled, and 3 dishes."""
    home = make_home(tmp_path)
    source = pristine(example_folder, tmp_path)
    _kept_meals(home, source, tmp_path)
    _no_meal_filled(home, source, tmp_path)
    _three_weeks(home, source, tmp_path)


def _first_with_tag(home: Path, source: DataFolder, tmp_path: Path) -> None:
    """Input 1, v0.3-S06: the tag quick on 2026-W48, and the tag spicy on 2026-W49."""
    root = recent_folder(source, tmp_path, "r")
    path = new_week(home, root, WEEK_48)
    front = FrontSource()
    result = suggest(home, root, *week_line(WEEK_48, "--tag", "quick"), random=front)
    tag = "quick"
    lines = plus(first(WEEK_48, 14, tag), left_out(3, [W47], tag), after_all(1, [W47], tag))
    assert result == out(lines)
    assert front.calls == [(QUICK13, 13), (THREE_QUICK, 1)]
    assert path.read_bytes() == filled(WEEK_48, LUNCH_DINNER, one_each([*QUICK13, "choy-sum"]))
    path = new_week(home, root, "2026-W49")
    zh_root = copy_example(DataFolder(root), tmp_path / "r4")
    front = FrontSource()
    result = suggest(home, root, *week_line("2026-W49", "--tag", "spicy"), random=front)
    lines = plus(
        some("2026-W49", 3, 14, 0, "left", "spicy"),
        left_out(1, [W47], "spicy"),
        after_all(1, [W47], "spicy"),
    )
    assert result == out(lines)
    assert front.calls == [(["spicy-01", "spicy-02"], 2), (["mapo-tofu"], 1)]
    spicy = ["spicy-01", "spicy-02", "mapo-tofu"]
    assert path.read_bytes() == filled("2026-W49", LUNCH_DINNER, one_each(spicy))
    front = FrontSource()
    result = suggest(home, zh_root, *week_line("2026-W49", "--tag", "spicy", *IN_ZH), random=front)
    lines = plus(
        some_zh("2026-W49", 3, 14, 0, "left", "辣"),
        left_out_zh(1, [W47], "辣"),
        after_all_zh(1, [W47], "辣"),
    )
    assert result == out(lines)
    assert result[1].splitlines()[1] == "避开了 2026-W47 菜单里带有标签“辣”的 1 个菜谱。"
    assert front.calls == [(["spicy-01", "spicy-02"], 2), (["mapo-tofu"], 1)]
    file = zh_root / "menus" / "2026-W49.toml"
    assert file.read_bytes() == filled("2026-W49", LUNCH_DINNER, one_each(spicy))


def _tag_in_both_names(home: Path, source: DataFolder, tmp_path: Path) -> None:
    """Input 2: the tag in Chinese gives Chinese lines, and in English gives English lines."""
    root = recent_folder(source, tmp_path, "r2")
    new_week(home, root, WEEK_48)
    other = copy_example(DataFolder(root), tmp_path / "r3")
    result = suggest(home, root, *week_line(WEEK_48, "--tag", "快手", *IN_ZH))
    lines = plus(
        first_zh(WEEK_48, 14, "快手"),
        left_out_zh(3, [W47], "快手"),
        after_all_zh(1, [W47], "快手"),
    )
    assert result == out(lines)
    result = suggest(home, other, *week_line(WEEK_48, "--tag", "快手"))
    lines = plus(
        first(WEEK_48, 14, "quick"), left_out(3, [W47], "quick"), after_all(1, [W47], "quick")
    )
    assert result == out(lines)


def _tag_inputs(home: Path, source: DataFolder, tmp_path: Path) -> None:
    """Inputs 3 to 5: the tag in a week with one group, with two groups, and with a shared one."""
    both = run_both(home, source, tmp_path, "t3", [NEW_48], "--tag", "quick")
    base = _some(3, 14, 0, "left", QUICK_TAG)
    _same(both, pair_of(base, (3, [W47]), (3, [W47]), QUICK_TAG))
    assert both.source.calls == [([], 0), (THREE_QUICK, 3)]
    meal = new_menu(WEEK_48, [Meal.DINNER])
    changes = [DINNER, dinners_of(W46, ["choy-sum"]), dinners_of(W47, ["tomato-egg"]), meal]
    both = run_both(home, source, tmp_path, "t4", changes, "--tag", "quick")
    base = _some(3, 7, 0, "left", QUICK_TAG)
    _same(both, pair_of(base, (2, [W46, W47]), (2, [W46, W47]), QUICK_TAG))
    calls = [(["tomato-egg-noodles"], 1), (["choy-sum"], 1), (["tomato-egg"], 1)]
    assert both.source.calls == calls
    changes = [DINNER, with_dishes("{ dinner = 3 }"), *changes[1:]]
    both = run_both(home, source, tmp_path, "t5", changes, "--tag", "quick")
    base = _some(1, 7, 0, "left", QUICK_TAG)
    _same(both, pair_of(base, (2, [W46, W47]), (1, [W46, W47]), QUICK_TAG))
    file = both.root / "menus" / f"{WEEK_48}.toml"
    dishes = ["tomato-egg-noodles", "choy-sum", "tomato-egg"]
    assert file.read_bytes() == filled(WEEK_48, [Meal.DINNER], [dishes])
    changes = [DINNER, dinners_of(W46, ["choy-sum"]), dinners_of(W47, ["choy-sum"]), meal]
    both = run_both(home, source, tmp_path, "t6", changes, "--tag", "quick")
    base = _some(3, 7, 0, "left", QUICK_TAG)
    _same(both, pair_of(base, (1, [W46, W47]), (1, [W47]), QUICK_TAG))
    assert both.source.calls == [(["tomato-egg", "tomato-egg-noodles"], 2), (["choy-sum"], 1)]


def test_f17_t13_with_a_tag_the_lines_count_only_the_recipes_with_the_tag_and_name_it(
    example_folder: DataFolder, tmp_path: Path
) -> None:
    """Five inputs: v0.3-S06, the tag in both names, and the groups of the recipes with the tag."""
    home = make_home(tmp_path)
    source = pristine(example_folder, tmp_path)
    _first_with_tag(home, source, tmp_path)
    _tag_in_both_names(home, source, tmp_path)
    _tag_inputs(home, source, tmp_path)
