"""Tests of F17 for the counted weeks: the weeks before, the new year, and the first week (T08)."""

from pathlib import Path

from f05_support import copy_example, make_home
from f09_support import at, made
from f09_texts import out
from f11_support import empty_menus
from f13_support import pristine
from f14_support import (
    EXAMPLE_IDS,
    LUNCH_DINNER,
    W47,
    WEEK_48,
    FrontSource,
    filled,
    new_menu,
    one_each,
    stamp,
    suggest,
    traced,
    week_line,
    with_dishes,
)
from f14_texts import first, some
from f17_support import (
    created,
    deal,
    dinners_of,
    menu_of,
    new_week,
    recent_folder,
    round_of,
    week_reads,
    with_recent,
)
from f17_texts import (
    HOME14,
    MIX14,
    OTHER34,
    TWELVE,
    after_all,
    left_out,
    plus,
)
from recipe_menu.datafile import DataFolder

# The weeks of the folder H of input 2 in the order of time, each with its one recipe.
H_MENUS = [
    ("2025-W47", "rice"),
    ("2025-W48", "tomato-egg"),
    ("2026-W45", "mapo-tofu"),
    ("2026-W46", "choy-sum"),
    (W47, "cola-wings"),
]
# The weeks of those menus that count for 2026-W48 with each number of weeks.
COUNTED = {1: H_MENUS[-1:], 2: H_MENUS[-2:], 3: H_MENUS[-3:], 52: H_MENUS[1:]}


def _input_1(home: Path, source: DataFolder, tmp_path: Path) -> None:
    """Input 1, v0.3-S03: 21 dishes from the 34 other recipes, and 2026-W45 does not count."""
    root = recent_folder(source, tmp_path, "r")
    for change in (
        with_dishes("{ dinner = 2 }"),
        round_of("2026-W45", OTHER34),
        round_of("2026-W49", OTHER34),
    ):
        change(root)
    path = new_week(home, root, WEEK_48)
    menus = [root / "menus" / f"2026-W{number}.toml" for number in (45, 47, 49)]
    before = [stamp(menu) for menu in menus]
    front = FrontSource()
    result = suggest(home, root, *week_line(WEEK_48), random=front)
    assert result == out(plus(first(WEEK_48, 14), left_out(6, [W47])))
    assert front.calls == [(OTHER34, 21)]
    fills = deal(OTHER34[:21], [1, 2] * 7)
    assert path.read_bytes() == filled(WEEK_48, LUNCH_DINNER, fills)
    assert [stamp(menu) for menu in menus] == before


def _input_2(home: Path, source: DataFolder, tmp_path: Path) -> None:
    """Input 2: 1, 2, 3, and 52 weeks, with a menu of one recipe in each of six weeks."""
    menus = [*H_MENUS, ("2026-W49", "red-braised-pork")]
    changes = [dinners_of(week, [recipe]) for week, recipe in menus]
    base = made(source, tmp_path, "h", *changes)
    for number, counted in COUNTED.items():
        root = copy_example(DataFolder(base), tmp_path / f"h{number}")
        for change in (with_recent(str(number)), new_menu(WEEK_48, LUNCH_DINNER)):
            change(root)
        weeks = [week for week, _ in counted]
        named = [recipe for _, recipe in counted]
        other = [recipe for recipe in EXAMPLE_IDS if recipe not in named]
        front = FrontSource()
        result, calls, _ = traced(home, root, [], *week_line(WEEK_48), random=front)
        expected = plus(
            some(WEEK_48, 7, 14, 0, "left"),
            left_out(len(named), weeks),
            after_all(len(named), weeks),
        )
        assert result == out(expected), number
        assert front.calls == [(other, len(other)), *(([recipe], 1) for recipe in named)]
        file = root / "menus" / f"{WEEK_48}.toml"
        assert file.read_bytes() == filled(WEEK_48, LUNCH_DINNER, one_each([*other, *named]))
        if number == 52:
            reads = ["read menus/2026-W48.toml"] * 2 + [f"read menus/{week}.toml" for week in weeks]
            assert week_reads(calls) == reads
            assert "read menus/2025-W47.toml" not in calls
            assert "read menus/2026-W49.toml" not in calls


def _input_3(home: Path, source: DataFolder, tmp_path: Path) -> None:
    """Input 3, v0.3-S04: 2026-W53 and 2026-W52 count for 2027-W01, and 2026-W51 does not."""
    root = recent_folder(source, tmp_path, "r2")
    for change in (
        menu_of("2026-W51", TWELVE),
        menu_of("2026-W52", HOME14),
        menu_of("2026-W53", MIX14),
    ):
        change(root)
    path = root / "menus" / "2027-W01.toml"
    assert at(home, root, "menu", "new", "2027-W01") == created(root, "2027-W01")
    front = FrontSource()
    result = suggest(home, root, *week_line("2027-W01"), random=front)
    lines = plus(
        first("2027-W01", 14),
        left_out(28, ["2026-W52", "2026-W53"]),
        after_all(2, ["2026-W52"]),
    )
    assert result == out(lines)
    assert front.calls == [(TWELVE, 12), (HOME14, 2)]
    ids = [*TWELVE, "home-01", "home-02"]
    assert path.read_bytes() == filled("2027-W01", LUNCH_DINNER, one_each(ids))


def _input_4(home: Path, source: DataFolder, tmp_path: Path) -> None:
    """Input 4: the first week of the calendar has no week before it, and the second has one."""
    root = made(source, tmp_path, "z", empty_menus, with_recent("52"))
    new_menu("0001-W01", LUNCH_DINNER)(root)
    front = FrontSource()
    result = suggest(home, root, *week_line("0001-W01"), random=front)
    assert result == out(some("0001-W01", 7, 14, 0, "left"))
    assert front.calls == [(list(EXAMPLE_IDS), 7)]
    new_menu("0001-W02", LUNCH_DINNER)(root)
    front = FrontSource()
    result = suggest(home, root, *week_line("0001-W02"), random=front)
    expected = plus(
        some("0001-W02", 7, 14, 0, "left"),
        left_out(7, ["0001-W01"]),
        after_all(7, ["0001-W01"]),
    )
    assert result == out(expected)
    assert front.calls == [([], 0), (list(EXAMPLE_IDS), 7)]


def test_f17_t08_the_counted_weeks_are_the_weeks_right_before_the_week(
    example_folder: DataFolder, tmp_path: Path
) -> None:
    """Four inputs: v0.3-S03, the numbers of weeks, v0.3-S04, and the first weeks of the years."""
    home = make_home(tmp_path)
    source = pristine(example_folder, tmp_path)
    for check_input in (_input_1, _input_2, _input_3, _input_4):
        check_input(home, source, tmp_path)
