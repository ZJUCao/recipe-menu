"""Tests of F17 for the F17 prototype, v0.3-S01, v0.3-S02, and v0.3-S07 step 2 (T05-T07)."""

from pathlib import Path

from f05_support import copy_example, make_home
from f07_support import check, expect
from f09_support import at, made
from f09_texts import out
from f13_support import pristine
from f14_support import (
    IN_ZH,
    LUNCH_DINNER,
    SUGGEST_IDS,
    W47,
    WEEK_48,
    FrontSource,
    filled,
    new_menu,
    one_each,
    seeded,
    stamp,
    suggest,
    traced,
    week_line,
)
from f14_texts import first, first_zh, some
from f17_support import (
    check_lines,
    created,
    dinners_of,
    menu_of,
    new_week,
    recent_folder,
    replay,
    with_recent,
)
from f17_texts import (
    HOME14,
    MIX14,
    OTHER34,
    QUICK_TAG,
    TWELVE,
    W47_IDS,
    after_all,
    after_all_zh,
    left_out,
    left_out_zh,
    plus,
)
from recipe_menu.datafile import DataFolder


def _last_line(result: tuple[int, str, str], text: str) -> None:
    """Checks that a call of ``menu show`` worked and that its last line is the text."""
    assert (result[0], result[2]) == (0, "")
    assert result[1].splitlines()[-1] == text


def test_f17_t05_the_prototype_with_enough_other_recipes_leaves_out_the_menu_of_w47(
    example_folder: DataFolder, tmp_path: Path
) -> None:
    """The first prototype section and v0.3-S01: 34 other recipes fill the 14 meals at once."""
    home = make_home(tmp_path)
    source = pristine(example_folder, tmp_path)
    root = recent_folder(source, tmp_path, "r")
    week47 = root / "menus" / "2026-W47.toml"
    before = stamp(week47)
    path = root / "menus" / f"{WEEK_48}.toml"
    assert at(home, root, "menu", "new", WEEK_48) == created(root, WEEK_48)
    front = FrontSource()
    result = suggest(home, root, *week_line(WEEK_48), random=front)
    assert result == out(plus(first(WEEK_48, 14), left_out(6, [W47])))
    assert front.calls == [(OTHER34, 14)]
    assert path.read_bytes() == filled(WEEK_48, LUNCH_DINNER, one_each(HOME14))
    assert stamp(week47) == before
    _last_line(at(home, root, "menu", "show", WEEK_48), "14 meals, 14 dishes. ×n: servings.")
    assert check(home, root) == expect(0, check_lines(40, 2))
    second = recent_folder(source, tmp_path, "r2")
    path = new_week(home, second, WEEK_48)
    result = suggest(home, second, *week_line(WEEK_48), random=seeded(5))
    assert result == out(plus(first(WEEK_48, 14), left_out(6, [W47])))
    drawn = replay(seeded(5), OTHER34, [W47_IDS], 14)
    assert len(drawn) == 14
    assert set(drawn) <= set(OTHER34)
    assert path.read_bytes() == filled(WEEK_48, LUNCH_DINNER, one_each(drawn))
    third = recent_folder(source, tmp_path, "r3")
    new_week(home, third, WEEK_48)
    result = suggest(home, third, *week_line(WEEK_48, *IN_ZH))
    assert result == out(plus(first_zh(WEEK_48, 14), left_out_zh(6, [W47])))


def test_f17_t06_the_prototype_with_too_few_other_recipes_takes_the_earlier_week_first(
    example_folder: DataFolder, tmp_path: Path
) -> None:
    """The two sections with 2026-W50 and v0.3-S02: 12 other recipes, then 2 of 2026-W48."""
    home = make_home(tmp_path)
    source = pristine(example_folder, tmp_path)
    root = recent_folder(source, tmp_path, "r")
    for change in (menu_of("2026-W48", HOME14), menu_of("2026-W49", MIX14)):
        change(root)
    week = "2026-W50"
    path = root / "menus" / f"{week}.toml"
    assert at(home, root, "menu", "new", week) == created(root, week)
    empty = path.read_bytes()
    other = copy_example(DataFolder(root), tmp_path / "other")
    menus = [root / "menus" / f"2026-W{number}.toml" for number in (47, 48, 49)]
    before = [stamp(menu) for menu in menus]
    front = FrontSource()
    result = suggest(home, root, *week_line(week), random=front)
    english = plus(
        first(week, 14), left_out(28, ["2026-W48", "2026-W49"]), after_all(2, ["2026-W48"])
    )
    assert result == out(english)
    assert front.calls == [(TWELVE, 12), (HOME14, 2)]
    expected = filled(week, LUNCH_DINNER, one_each([*TWELVE, "home-01", "home-02"]))
    assert path.read_bytes() == expected
    path.write_bytes(empty)
    result = suggest(home, root, *week_line(week, *IN_ZH))
    chinese = plus(
        first_zh(week, 14),
        left_out_zh(28, ["2026-W48", "2026-W49"]),
        after_all_zh(2, ["2026-W48"]),
    )
    assert result == out(chinese)
    assert path.read_bytes() == expected
    assert [stamp(menu) for menu in menus] == before
    result = suggest(home, other, *week_line(week), random=seeded(9))
    assert result == out(english)
    drawn = replay(seeded(9), TWELVE, [HOME14, MIX14], 14)
    assert sorted(drawn[:12]) == TWELVE
    assert set(drawn[12:]) <= set(HOME14)
    assert (other / "menus" / f"{week}.toml").read_bytes() == filled(
        week, LUNCH_DINNER, one_each(drawn)
    )


def test_f17_t07_with_nothing_left_out_the_run_is_the_run_of_v0_2(
    example_folder: DataFolder, tmp_path: Path
) -> None:
    """The prototype "No weeks left out" and v0.3-S07 step 2: one call, and no new line."""
    home = make_home(tmp_path)
    source = pristine(example_folder, tmp_path)
    ids = list(SUGGEST_IDS)
    root = recent_folder(source, tmp_path, "r")
    with_recent("0")(root)
    new_week(home, root, WEEK_48)
    front = FrontSource()
    result, calls, _ = traced(home, root, [], *week_line(WEEK_48), random=front)
    assert result == out(first(WEEK_48, 14))
    assert front.calls == [(ids, 14)]
    assert "read menus/2026-W47.toml" not in calls
    second = recent_folder(source, tmp_path, "r2")
    new_week(home, second, "2026-W50")
    front = FrontSource()
    assert suggest(home, second, *week_line("2026-W50"), random=front) == out(first("2026-W50", 14))
    assert front.calls == [(ids, 14)]
    held = made(source, tmp_path, "a", menu_of(WEEK_48, W47_IDS))
    front = FrontSource()
    result = suggest(home, held, *week_line(WEEK_48), random=front)
    assert result == out(some(WEEK_48, 1, 8, 6, "left"))
    assert front.calls == [(["red-braised-pork"], 1)]
    changes = (dinners_of(W47, ["cola-wings"]), new_menu(WEEK_48, LUNCH_DINNER))
    tagged = made(source, tmp_path, "b", *changes)
    front = FrontSource()
    result = suggest(home, tagged, *week_line(WEEK_48, "--tag", QUICK_TAG[0]), random=front)
    assert result == out(some(WEEK_48, 3, 14, 0, "left", QUICK_TAG[0]))
    assert front.calls == [(["choy-sum", "tomato-egg", "tomato-egg-noodles"], 3)]
    third = recent_folder(source, tmp_path, "r3")
    with_recent("0")(third)
    path = new_week(home, third, WEEK_48)
    assert suggest(home, third, *week_line(WEEK_48), random=seeded(5)) == out(first(WEEK_48, 14))
    expected = seeded(5).sample(ids, 14)
    assert path.read_bytes() == filled(WEEK_48, LUNCH_DINNER, one_each(expected))
