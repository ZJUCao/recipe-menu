"""Tests of F17 for the draw and the groups: the order of the calls and of the meals (T09, T10)."""

from pathlib import Path

from f05_support import make_home
from f09_support import made
from f09_texts import out
from f13_support import pristine
from f14_support import (
    DINNER,
    IN_ZH,
    LUNCH_DINNER,
    SUGGEST_IDS,
    W47,
    WEEK_48,
    BackSource,
    FrontSource,
    filled,
    new_menu,
    one_each,
    seeded,
    suggest,
    week_line,
    with_dishes,
)
from f14_texts import first, some, some_zh
from f17_support import deal, dinners_of, menu_of, new_week, recent_folder, replay, two_week_root
from f17_texts import W47_IDS, after_all, left_out, new_lines, plus
from recipe_menu.datafile import DataFolder
from recipe_menu.settings import Meal

RBP = "red-braised-pork"
TWO = with_dishes("{ dinner = 2 }")


def _check_five_meals(home: Path, source: DataFolder, tmp_path: Path) -> None:
    """Input 1: dinners of 2 dishes, a front source, a back source, and a seeded one."""
    expected = plus(some(WEEK_48, 5, 14, 0, "left"), left_out(6, [W47]), after_all(4, [W47]))
    runs = (
        ("a1", FrontSource(), [RBP, *W47_IDS]),
        ("a2", BackSource(), [RBP, *reversed(W47_IDS)]),
        ("a3", seeded(5), replay(seeded(5), [RBP], [W47_IDS], 21)),
    )
    for name, used, drawn in runs:
        root = made(source, tmp_path, name, TWO, new_menu(WEEK_48, LUNCH_DINNER))
        assert suggest(home, root, *week_line(WEEK_48), random=used) == out(expected), name
        if isinstance(used, FrontSource | BackSource):
            assert used.calls == [([RBP], 1), (W47_IDS, 6)], name
        file = root / "menus" / f"{WEEK_48}.toml"
        fills = deal(drawn, [1, 2] * 7)
        assert file.read_bytes() == filled(WEEK_48, LUNCH_DINNER, fills), name
    by_hand = [[RBP], ["choy-sum", "cola-wings"], ["mapo-tofu"], ["rice", "tomato-egg"]]
    fills = [*by_hand, ["tomato-egg-noodles"]]
    written = (tmp_path / "a1" / "menus" / f"{WEEK_48}.toml").read_bytes()
    assert written == filled(WEEK_48, LUNCH_DINNER, fills)


def _check_a_meal_that_needs_more(home: Path, source: DataFolder, tmp_path: Path) -> None:
    """Input 2: Thursday needs 2 dishes and 1 is left, so Thursday to Sunday stay empty."""
    changes = (
        DINNER,
        TWO,
        dinners_of(W47, ["rice"], ["tomato-egg"]),
        new_menu(WEEK_48, [Meal.DINNER]),
    )
    other = ["choy-sum", "cola-wings", "mapo-tofu", RBP, "tomato-egg-noodles"]
    fills = [["choy-sum", "cola-wings"], ["mapo-tofu", RBP], ["tomato-egg-noodles", "rice"]]
    for name, rest, zh in (("b1", (), False), ("b2", IN_ZH, True)):
        root = made(source, tmp_path, name, *changes)
        used = FrontSource()
        result = suggest(home, root, *week_line(WEEK_48, *rest), random=used)
        base = some_zh(WEEK_48, 3, 7, 0, "few") if zh else some(WEEK_48, 3, 7, 0, "few")
        lines = plus(base, *new_lines(zh, (2, [W47]), (1, [W47])))
        assert result == out(lines), name
        assert used.calls == [(other, 5), (["rice", "tomato-egg"], 2)], name
        file = root / "menus" / f"{WEEK_48}.toml"
        assert file.read_bytes() == filled(WEEK_48, [Meal.DINNER], fills), name


def test_f17_t09_the_calls_go_to_the_other_recipes_first_and_the_meals_take_them_first(
    example_folder: DataFolder, tmp_path: Path
) -> None:
    """Two inputs: dishes of 5 meals from 2 groups, and a meal that needs more than is left."""
    home = make_home(tmp_path)
    source = pristine(example_folder, tmp_path)
    _check_five_meals(home, source, tmp_path)
    _check_a_meal_that_needs_more(home, source, tmp_path)


def test_f17_t10_a_recipe_of_two_weeks_comes_back_with_the_later_week(
    example_folder: DataFolder, tmp_path: Path
) -> None:
    """Three inputs: the groups of two weeks, a group with no call, and no after-all line."""
    home = make_home(tmp_path)
    source = pristine(example_folder, tmp_path)
    root = two_week_root(source, tmp_path, "p")
    path = new_week(home, root, "2026-W49")
    front = FrontSource()
    result = suggest(home, root, *week_line("2026-W49"), random=front)
    weeks = [W47, WEEK_48]
    lines = plus(some("2026-W49", 7, 14, 0, "left"), left_out(7, weeks), after_all(7, weeks))
    assert result == out(lines)
    earlier = ["cola-wings", "mapo-tofu", "tomato-egg-noodles"]
    later = ["choy-sum", RBP, "rice", "tomato-egg"]
    assert front.calls == [([], 0), (earlier, 3), (later, 4)]
    assert path.read_bytes() == filled("2026-W49", LUNCH_DINNER, one_each([*earlier, *later]))
    changes = (dinners_of("2026-W46", ["rice"]), new_menu(WEEK_48, LUNCH_DINNER))
    front = FrontSource()
    result = suggest(home, made(source, tmp_path, "q", *changes), *week_line(WEEK_48), random=front)
    lines = plus(
        some(WEEK_48, 7, 14, 0, "left"),
        left_out(6, ["2026-W46", W47]),
        after_all(6, [W47]),
    )
    assert result == out(lines)
    assert front.calls == [([RBP], 1), (W47_IDS, 6)]
    recent = recent_folder(source, tmp_path, "r")
    menu_of(WEEK_48, ["rice", "quick-01"])(recent)
    new_week(home, recent, "2026-W49")
    front = FrontSource()
    result = suggest(home, recent, *week_line("2026-W49"), random=front)
    assert result == out(plus(first("2026-W49", 14), left_out(7, [W47, WEEK_48])))
    rest = [i for i in SUGGEST_IDS if i not in W47_IDS and i != "quick-01"]
    assert len(rest) == 33
    assert front.calls == [(rest, 14)]
