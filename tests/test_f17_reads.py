"""Tests of F17 for the reads of the counted menus and the stop at an error in one (T14, T15)."""

from pathlib import Path

from f03_support import M_ACCESS_DENIED
from f05_support import make_home
from f07_changes import mapo_mistake, the_typo
from f07_support import snapshot
from f07_texts import MAPO, TYPO, Prob, m_menu_meal, m_unknown_recipe, p_slot
from f08_support import DENIED, rule
from f09_support import assert_among_check, at, made
from f09_texts import err, out, stop
from f13_support import LISTINGS, READ_SETTINGS, pristine
from f14_support import (
    DINNER,
    EXAMPLE_FILES,
    IN_ZH,
    LUNCH_DINNER,
    READ_CATALOG,
    W47,
    WEEK_48,
    assert_no_write,
    menu_as,
    new_menu,
    reads,
    save_of,
    stamp,
    suggest,
    traced,
    week_line,
)
from f14_texts import cannot, full, some
from f17_support import dinners_of, menu_of, new_week, recent_folder, with_recent
from f17_texts import TEXT_S, after_all, left_out, plus
from recipe_menu.datafile import DataFolder
from recipe_menu.lang import Lang
from recipe_menu.settings import Meal

FILE_46 = "menus/2026-W46.toml"
FILE_47 = "menus/2026-W47.toml"
FILE_48 = "menus/2026-W48.toml"
NEW_48 = new_menu(WEEK_48, LUNCH_DINNER)


def _check_reads(home: Path, source: DataFolder, tmp_path: Path) -> None:
    """Lines 1 and 2: the reads of a fill, with the menu of 2026-W46 in line 2."""
    base = (dinners_of("2026-W45", ["rice"]), new_menu("2026-W49", LUNCH_DINNER))
    first = made(source, tmp_path, "f1", *base, NEW_48)
    result, calls, listings = traced(home, first, [], *week_line(WEEK_48))
    lines = plus(some(WEEK_48, 7, 14, 0, "left"), left_out(6, [W47]), after_all(6, [W47]))
    assert result == out(lines)
    recipes = [*reads(FILE_48, FILE_48, FILE_47), *reads(*EXAMPLE_FILES)]
    assert calls == [READ_SETTINGS, READ_CATALOG, *recipes, *save_of(WEEK_48)]
    assert listings == LISTINGS
    second = made(source, tmp_path, "f2", *base, dinners_of("2026-W46", ["rice"]), NEW_48)
    result, calls, listings = traced(home, second, [], *week_line(WEEK_48))
    weeks = ["2026-W46", W47]
    lines = plus(some(WEEK_48, 7, 14, 0, "left"), left_out(6, weeks), after_all(6, [W47]))
    assert result == out(lines)
    recipes = [*reads(FILE_48, FILE_48, FILE_46, FILE_47), *reads(*EXAMPLE_FILES)]
    assert calls == [READ_SETTINGS, READ_CATALOG, *recipes, *save_of(WEEK_48)]
    assert listings == LISTINGS


def _check_no_counted_reads(home: Path, source: DataFolder, tmp_path: Path) -> None:
    """Lines 3 and 4: a week with no empty meal, and a file that the command cannot fill."""
    base = (dinners_of("2026-W45", ["rice"]), new_menu("2026-W49", LUNCH_DINNER), the_typo)
    full_week = made(source, tmp_path, "f3", *base, menu_of(WEEK_48, ["rice"] * 14))
    file = full_week / "menus" / f"{WEEK_48}.toml"
    before = stamp(file)
    result, calls, _ = traced(home, full_week, [], *week_line(WEEK_48))
    assert result == out(full(WEEK_48))
    assert calls == [READ_SETTINGS, READ_CATALOG, f"read {FILE_48}"]
    assert stamp(file) == before
    refused = made(source, tmp_path, "f4", *base, menu_as(WEEK_48, TEXT_S))
    file = refused / "menus" / f"{WEEK_48}.toml"
    before = stamp(file)
    result, calls, _ = traced(home, refused, [], *week_line(WEEK_48))
    assert result == err(1, cannot(WEEK_48))
    assert calls == [READ_SETTINGS, READ_CATALOG, *reads(FILE_48, FILE_48)]
    assert stamp(file) == before


def test_f17_t14_the_run_reads_each_counted_menu_once_after_the_two_reads_of_the_week(
    example_folder: DataFolder, tmp_path: Path
) -> None:
    """Four lines: the reads of one and two counted menus, of none, and of none after a refusal."""
    home = make_home(tmp_path)
    source = pristine(example_folder, tmp_path)
    _check_reads(home, source, tmp_path)
    _check_no_counted_reads(home, source, tmp_path)


def _stopped(home: Path, root: Path, expected: tuple[int, str, str], *rest: str) -> None:
    """Checks a run of ``menu suggest`` for 2026-W48 and that no file of the folder changes."""
    before = snapshot(root)
    assert suggest(home, root, *week_line(WEEK_48, *rest)) == expected
    assert snapshot(root) == before


def _check_menu_errors(home: Path, source: DataFolder, tmp_path: Path) -> None:
    """Inputs 1 to 4: the mistake in a counted menu, in both languages, and the order of stops."""
    root = recent_folder(source, tmp_path, "r")
    new_week(home, root, WEEK_48)
    the_typo(root)
    _stopped(home, root, stop(TYPO))
    _stopped(home, root, stop(TYPO, Lang.ZH), *IN_ZH)
    assert_among_check(home, root, TYPO)
    meal = m_menu_meal("lunch", ("dinner", "dinner"))
    unknown = Prob(FILE_47, p_slot("saturday", "lunch"), meal)
    dinner = made(source, tmp_path, "i2", DINNER, new_menu(WEEK_48, [Meal.DINNER]))
    _stopped(home, dinner, stop(unknown))
    assert at(home, dinner, "menu", "show", W47) == stop(unknown)
    wrong = m_unknown_recipe("tomato-eggs")
    changes = (the_typo, dinners_of("2026-W46", ["tomato-eggs"]), NEW_48)
    root = made(source, tmp_path, "i3", *changes)
    _stopped(home, root, stop(Prob(FILE_46, p_slot("monday", "dinner"), wrong)))
    root = made(source, tmp_path, "i4", the_typo, menu_of(WEEK_48, ["tomato-eggs"]))
    _stopped(home, root, stop(Prob(FILE_48, p_slot("monday", "lunch"), wrong)))


def _check_other_stops(home: Path, source: DataFolder, tmp_path: Path) -> None:
    """Inputs 5 and 6: an error of a recipe comes after the menus, and a read that is denied."""
    root = made(source, tmp_path, "i5a", mapo_mistake, the_typo, NEW_48)
    _stopped(home, root, stop(TYPO))
    root = made(source, tmp_path, "i5b", mapo_mistake, NEW_48)
    _stopped(home, root, stop(MAPO))
    root = made(source, tmp_path, "i6", NEW_48)
    before = snapshot(root)
    denied = [rule("read", root / "menus" / "2026-W47.toml", DENIED)]
    result, calls, _ = traced(home, root, denied, *week_line(WEEK_48))
    assert result == stop(Prob(FILE_47, None, M_ACCESS_DENIED))
    assert calls == [READ_SETTINGS, READ_CATALOG, *reads(FILE_48, FILE_48, FILE_47)]
    assert_no_write(calls)
    assert snapshot(root) == before


def _check_weeks_that_do_not_count(home: Path, source: DataFolder, tmp_path: Path) -> None:
    """Input 7: menus with mistakes in weeks that do not count, and with no weeks counted."""
    changes = (
        dinners_of("2026-W45", ["tomato-eggs"]),
        dinners_of("2026-W49", ["tomato-eggs"]),
        NEW_48,
    )
    root = made(source, tmp_path, "i7a", *changes)
    lines = plus(some(WEEK_48, 7, 14, 0, "left"), left_out(6, [W47]), after_all(6, [W47]))
    assert suggest(home, root, *week_line(WEEK_48)) == out(lines)
    root = made(source, tmp_path, "i7b", the_typo, with_recent("0"), NEW_48)
    assert suggest(home, root, *week_line(WEEK_48)) == out(some(WEEK_48, 7, 14, 0, "left"))


def test_f17_t15_an_error_in_a_counted_menu_stops_the_run_and_writes_no_file(
    example_folder: DataFolder, tmp_path: Path
) -> None:
    """Seven inputs: v0.3-S08, a dropped meal, the order of the stops, and a denied read."""
    home = make_home(tmp_path)
    source = pristine(example_folder, tmp_path)
    _check_menu_errors(home, source, tmp_path)
    _check_other_stops(home, source, tmp_path)
    _check_weeks_that_do_not_count(home, source, tmp_path)
