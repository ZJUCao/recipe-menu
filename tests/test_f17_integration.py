"""Tests of F17 for the whole program: the v0.3 scenarios and the entry point (T17-T20)."""

import tomllib
from datetime import date
from pathlib import Path

import pytest

from f05_support import copy_example, make_home, run_module
from f07_changes import edit
from f07_support import check, rep, snapshot
from f07_texts import PORK
from f09_support import made
from f09_texts import out, stop
from f11_support import empty_menus, on
from f13_support import pristine
from f14_support import (
    DAYS,
    IN_ZH,
    LUNCH_DINNER,
    SUGGEST_IDS,
    W47,
    WEEK_48,
    FrontSource,
    filled,
    one_each,
    stamp,
    suggest,
    week_line,
)
from f14_texts import first, some, some_zh
from f17_support import (
    menu_of,
    new_week,
    recent_folder,
    two_week_menu,
    with_recent,
)
from f17_texts import (
    E_RECENT,
    HOME14,
    MIX14,
    W47_IDS,
    after_all,
    after_all_zh,
    left_out,
    left_out_zh,
    plus,
)
from recipe_menu.datafile import DataFolder
from recipe_menu.lang import Lang

RBP = "red-braised-pork"
WEEKS = ["2026-W47", "2026-W48", "2026-W49"]


def test_f17_t17_v0_3_s07_the_number_of_weeks_changes_what_menu_suggest_leaves_out(
    example_folder: DataFolder, tmp_path: Path
) -> None:
    """Three weeks, then none, then -1: the lines, the draw, the stop in ``cli``, and ``check``."""
    home = make_home(tmp_path)
    root = recent_folder(pristine(example_folder, tmp_path), tmp_path, "r")
    for change in (menu_of("2026-W48", HOME14), menu_of("2026-W49", MIX14)):
        change(root)
    week = "2026-W50"
    path = new_week(home, root, week)
    empty = path.read_bytes()
    with_recent("3")(root)
    front = FrontSource()
    result = suggest(home, root, *week_line(week), random=front)
    lines = plus(first(week, 14), left_out(34, WEEKS), after_all(8, WEEKS[:2]))
    assert result == out(lines)
    text = "Left out the 34 recipes of the menus of 2026-W47, 2026-W48, and 2026-W49."
    assert lines[1] == text
    other = ["quick-11", "quick-12", "quick-13", RBP, "spicy-01", "spicy-02"]
    assert front.calls == [(other, 6), (W47_IDS, 6), (HOME14, 2)]
    ids = [*other, *W47_IDS, "home-01", "home-02"]
    assert path.read_bytes() == filled(week, LUNCH_DINNER, one_each(ids))
    path.write_bytes(empty)
    edit(root / "settings.toml", "recent_weeks = 3", "recent_weeks = 0")
    front = FrontSource()
    assert suggest(home, root, *week_line(week), random=front) == out(first(week, 14))
    assert front.calls == [(list(SUGGEST_IDS), 14)]
    path.write_bytes(empty)
    edit(root / "settings.toml", "recent_weeks = 0", "recent_weeks = -1")
    before = stamp(path)
    assert suggest(home, root, *week_line(week)) == stop(E_RECENT)
    assert stamp(path) == before
    assert check(home, root) == rep(1, 40, 4, [E_RECENT], [PORK])


def test_f17_t18_v0_3_s14_the_week_of_this_counts_for_next(
    example_folder: DataFolder, tmp_path: Path
) -> None:
    """Steps 1 to 3 of v0.3-S14 on two dates, the second across the new year."""
    home = make_home(tmp_path)
    source = pristine(example_folder, tmp_path)
    dates = (
        (date(2026, 11, 10), "2026-W46", "2026-W47"),
        (date(2026, 12, 30), "2026-W53", "2027-W01"),
    )
    for number, (today, this, following) in enumerate(dates):
        root = made(source, tmp_path, f"e{number}", empty_menus)
        assert on(home, root, today, "menu", "new")[0] == 0
        assert on(home, root, today, "menu", "new", "next")[0] == 0
        file = root / "menus" / f"{this}.toml"
        edit(file, "dinner = []", 'dinner = ["tomato-egg"]')
        edit(file, "dinner = []", 'dinner = ["mapo-tofu"]')
        front = FrontSource()
        result = suggest(home, root, "menu", "suggest", "next", random=front, today=today)
        left = left_out(2, [this]), after_all(2, [this])
        assert result == out(plus(some(following, 7, 14, 0, "left"), *left)), today
        other = ["choy-sum", "cola-wings", RBP, "rice", "tomato-egg-noodles"]
        assert front.calls == [(other, 5), (["mapo-tofu", "tomato-egg"], 2)], today
        ids = [*other, "mapo-tofu", "tomato-egg"]
        written = (root / "menus" / f"{following}.toml").read_bytes()
        assert written == filled(following, LUNCH_DINNER, one_each(ids)), today


def test_f17_t19_v0_3_s16_menu_suggest_changes_only_the_menu_file_of_the_week(
    example_folder: DataFolder, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The snapshot of ``home`` changes in one file and the time of ``menus/``, and no more."""
    home = make_home(tmp_path)
    root = copy_example(pristine(example_folder, tmp_path), home / "recipe-menu")
    two_week_menu(root)
    (root / "shopping").mkdir()
    cwd = tmp_path / "cwd"
    cwd.mkdir()
    monkeypatch.chdir(cwd)
    assert suggest(home, None, "menu", "new", "2026-W49")[0] == 0
    before = (snapshot(home), snapshot(cwd))
    result = suggest(home, None, *week_line("2026-W49"))
    lines = plus(
        some("2026-W49", 7, 14, 0, "left"),
        left_out(7, [W47, WEEK_48]),
        after_all(7, [W47, WEEK_48]),
    )
    assert result == out(lines)
    after = snapshot(home)
    skip = {"recipe-menu/menus", "recipe-menu/menus/2026-W49.toml"}
    assert {k: v for k, v in after.items() if k not in skip} == {
        k: v for k, v in before[0].items() if k not in skip
    }
    ids = ["cola-wings", "mapo-tofu", "tomato-egg-noodles", "choy-sum", RBP, "rice", "tomato-egg"]
    expected = filled("2026-W49", LUNCH_DINNER, one_each(ids))
    assert after["recipe-menu/menus/2026-W49.toml"][0] == expected
    held = sorted(path.name for path in (root / "menus").iterdir())
    assert held == ["2026-W47.toml", "2026-W48.toml", "2026-W49.toml"]
    assert snapshot(cwd) == before[1]


def _meals_of(path: Path) -> list[list[str]]:
    """Gives the dishes of the 14 meals of a week of lunch and dinner, in the order of the file."""
    table = tomllib.loads(path.read_text(encoding="utf-8"))
    return [table[day][meal] for day in DAYS for meal in ("lunch", "dinner")]


def test_f17_t20_python_dash_m_runs_menu_suggest_and_writes_the_new_lines_as_utf8(
    example_folder: DataFolder, tmp_path: Path
) -> None:
    """The real entry point: a Chinese fill with the new lines, and the error of the setting."""
    home = make_home(tmp_path)
    source = pristine(example_folder, tmp_path)
    root = made(source, tmp_path, "f")
    path = new_week(home, root, WEEK_48)
    result = run_module(tmp_path, "menu", "suggest", WEEK_48, *IN_ZH, "--data", str(root))
    lines = plus(some_zh(WEEK_48, 7, 14, 0, "left"), left_out_zh(6, [W47]), after_all_zh(6, [W47]))
    assert result == out(lines)
    meals = _meals_of(path)
    assert meals[0] == [RBP]
    assert all(len(items) == 1 for items in meals[1:7])
    assert sorted(items[0] for items in meals[1:7]) == W47_IDS
    assert meals[7:] == [[]] * 7
    wrong = made(source, tmp_path, "g", with_recent("-1"))
    argv = ("menu", "suggest", WEEK_48, "--data", str(wrong))
    assert run_module(tmp_path, *argv) == stop(E_RECENT)
    assert run_module(tmp_path, *argv, *IN_ZH) == stop(E_RECENT, Lang.ZH)
