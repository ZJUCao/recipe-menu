"""Tests of F17 for MENU_SUGGEST_COMMAND: its run as a unit, and the example of 2.1 (T03, T04)."""

import io
from datetime import date
from pathlib import Path
from random import Random

import recipe_menu.commands.suggest
import recipe_menu.settings
from f03_support import write
from f05_support import copy_example, make_home
from f07_changes import append, the_typo
from f07_texts import TYPO
from f09_support import at, made
from f09_texts import out, stop
from f11_support import empty_menus
from f13_support import pristine
from f14_support import (
    EXAMPLE_IDS,
    IN_ZH,
    LUNCH_DINNER,
    W47,
    WEEK_48,
    FrontSource,
    filled,
    new_menu,
    one_each,
    picks,
    seeded,
    suggest,
    week_line,
)
from f14_texts import some, some_zh
from f17_support import dinners_of, new_week, replay
from f17_texts import E_RECENT, W47_IDS, after_all, after_all_zh, left_out, left_out_zh, plus
from recipe_menu.app import Arguments, Context
from recipe_menu.commands.suggest import MENU_SUGGEST_COMMAND
from recipe_menu.datafile import DataFolder
from recipe_menu.lang import Lang
from recipe_menu.settings import Settings

RUN = MENU_SUGGEST_COMMAND.run
W46 = "2026-W46"


def _run(
    root: Path,
    lang: Lang,
    settings: Settings,
    today: date,
    arguments: tuple[str, ...],
    *,
    source: Random | None = None,
) -> tuple[int, str, str]:
    """Calls ``run`` with a new ``Context`` and new streams, and gives the code and the streams."""
    streams = (io.StringIO(), io.StringIO())
    values = (lang, DataFolder(root), settings, *streams, today)
    context = Context(*values) if source is None else Context(*values, source)
    code = RUN(context, Arguments(arguments))
    return code, streams[0].getvalue(), streams[1].getvalue()


def test_f17_t03_run_takes_the_weeks_from_the_context_and_the_lines_in_its_language(
    example_folder: DataFolder, tmp_path: Path
) -> None:
    """Four calls: one week and Chinese, no week, a context with no generator, and the exports."""
    source = pristine(example_folder, tmp_path)
    changes = (
        empty_menus,
        dinners_of(W46, ["rice"]),
        dinners_of(W47, ["tomato-egg"]),
        new_menu(WEEK_48, LUNCH_DINNER),
    )
    folder = made(source, tmp_path, "f", *changes)
    other = copy_example(DataFolder(folder), tmp_path / "f2")
    sources = (FrontSource(), FrontSource())
    first = _run(
        folder,
        Lang.ZH,
        Settings(Lang.EN, recent_weeks=1),
        date(2026, 11, 24),
        (),
        source=sources[0],
    )
    lines = plus(some_zh(WEEK_48, 7, 14, 0, "left"), left_out_zh(1, [W47]), after_all_zh(1, [W47]))
    assert first == out(lines)
    first_ids = [*(i for i in EXAMPLE_IDS if i != "tomato-egg"), "tomato-egg"]
    assert sources[0].calls == [(first_ids[:6], 6), (["tomato-egg"], 1)]
    expected = filled(WEEK_48, LUNCH_DINNER, one_each(first_ids))
    assert (folder / "menus" / f"{WEEK_48}.toml").read_bytes() == expected
    second = _run(
        other, Lang.ZH, Settings(Lang.EN, recent_weeks=0), date(2026, 11, 24), (), source=sources[1]
    )
    assert second == out(some_zh(WEEK_48, 7, 14, 0, "left"))
    assert sources[1].calls == [(list(EXAMPLE_IDS), 7)]
    third = made(source, tmp_path, "g", new_menu(WEEK_48, LUNCH_DINNER))
    result = _run(third, Lang.EN, Settings(Lang.EN), date(2026, 11, 10), (WEEK_48,))
    lines = plus(some(WEEK_48, 7, 14, 0, "left"), left_out(6, [W47]), after_all(6, [W47]))
    assert result == out(lines)
    drawn = replay(seeded(0), ["red-braised-pork"], [W47_IDS], 14)
    assert drawn[0] == "red-braised-pork"
    file = third / "menus" / f"{WEEK_48}.toml"
    assert file.read_bytes() == filled(WEEK_48, LUNCH_DINNER, one_each(drawn))
    assert recipe_menu.commands.suggest.__all__ == ["MENU_SUGGEST_COMMAND"]
    assert recipe_menu.settings.__all__ == ["Meal", "Settings", "read_settings"]


def _meal_lines(file: Path) -> list[str]:
    """Gives the lines of the meals of a menu file."""
    text = file.read_text(encoding="utf-8")
    return [line for line in text.splitlines() if line.startswith(("lunch =", "dinner ="))]


def _check_the_example(home: Path, example: DataFolder) -> None:
    """The lines of the example of 2.1: the draw, no weeks left out, a wrong value, a mistake."""
    week47, week48 = example.menu_file(W47), example.menu_file(WEEK_48)
    before = week47.read_bytes()
    new_week(home, example, WEEK_48)
    empty = week48.read_bytes()
    names = ["lunch", "dinner"] * 7
    stay = [f"{name} = []" for name in names[7:]]
    lines = plus(some(WEEK_48, 7, 14, 0, "left"), left_out(6, [W47]), after_all(6, [W47]))
    assert suggest(home, example, *week_line(WEEK_48), random=seeded(5)) == out(lines)
    drawn = replay(seeded(5), ["red-braised-pork"], [W47_IDS], 14)
    expected = [f'{name} = ["{pick}"]' for name, pick in zip(names[:7], drawn, strict=True)]
    assert _meal_lines(week48) == expected + stay
    assert week47.read_bytes() == before
    week48.write_bytes(empty)
    settings = example.settings.read_text(encoding="utf-8")
    append(example.settings, "recent_weeks = 0\n")
    result = suggest(home, example, *week_line(WEEK_48), random=seeded(5))
    assert result == out(some(WEEK_48, 7, 14, 0, "left"))
    expected = [
        f'{name} = ["{pick}"]'
        for name, pick in zip(names[:7], picks(5, EXAMPLE_IDS, 7), strict=True)
    ]
    assert _meal_lines(week48) == expected + stay
    week48.write_bytes(empty)
    write(example.settings, settings + "recent_weeks = -1\n")
    assert suggest(home, example, *week_line(WEEK_48), random=seeded(5)) == stop(E_RECENT)
    assert week48.read_bytes() == empty
    write(example.settings, settings)
    the_typo(example.root)
    assert suggest(home, example, *week_line(WEEK_48), random=seeded(5)) == stop(TYPO)
    assert week48.read_bytes() == empty


def test_f17_t04_the_example_of_the_command_runs_with_the_real_commands(
    example_folder: DataFolder, tmp_path: Path
) -> None:
    """The example of 2.1 in order, then the Chinese lines of v0.3-S19 and the week's table."""
    home = make_home(tmp_path)
    source = pristine(example_folder, tmp_path)
    _check_the_example(home, example_folder)
    root = made(source, tmp_path, "f")
    path = new_week(home, root, WEEK_48)
    result = suggest(home, root, *week_line(WEEK_48, *IN_ZH), random=seeded(5))
    lines = plus(some_zh(WEEK_48, 7, 14, 0, "left"), left_out_zh(6, [W47]), after_all_zh(6, [W47]))
    assert result == out(lines)
    assert lines[1:3] == [
        "避开了 2026-W47 菜单里的 6 个菜谱。",
        "有 6 餐还是用了 2026-W47 的菜谱，因为没有别的菜谱可选了。",
    ]
    drawn = replay(seeded(5), ["red-braised-pork"], [W47_IDS], 14)
    assert path.read_bytes() == filled(WEEK_48, LUNCH_DINNER, one_each(drawn))
    shown = at(home, root, "menu", "show", WEEK_48)
    assert (shown[0], shown[2]) == (0, "")
    assert shown[1].splitlines()[-1] == "7 meals, 7 dishes. ×n: servings."
