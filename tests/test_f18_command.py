"""Tests of F18 for SHOP_COMMAND and its run: the fields, the help, and the weeks (T05, T06)."""

from datetime import date
from pathlib import Path

import pytest

import recipe_menu.commands.shop
import recipe_menu.menus
import recipe_menu.shopping
from f05_support import make_home
from f06_support import MEALS_DINNER, m_unknown_meal
from f07_changes import edit
from f07_texts import Prob, p_slot
from f09_support import new_context, run_command
from f09_texts import out, stop
from f11_support import on
from f11_texts import not_a_week, not_a_week_zh
from f13_support import shop_faults
from f18_support import TUE, listed, one_lines, two_weeks, weeks_lines
from f18_texts import (
    HELP_18,
    HELP_18_ZH,
    NINE,
    PROTOTYPE_FILE_18,
    shop_47_48,
    shop_47_48_zh,
    too_many,
    too_many_zh,
)
from recipe_menu.app import Argument, Arguments, FolderUse, UsageError
from recipe_menu.commands.shop import SHOP_COMMAND
from recipe_menu.datafile import DataFolder
from recipe_menu.lang import BiText, Lang
from recipe_menu.settings import Meal, Settings
from recipe_menu.text import Message


def _help(home: Path, *argv: str) -> list[str]:
    """Runs ``main`` with the arguments and no data folder, and gives the lines of the help."""
    code, shown, error = on(home, None, TUE, *argv)
    assert (code, error) == (0, "")
    return shown.splitlines()


def _raises(folder: DataFolder, values: tuple[str, ...]) -> UsageError:
    """Runs ``shop`` with the values, and checks that it raises and writes no line."""
    context, stdout, stderr = new_context(Lang.EN, folder, today=TUE)
    with pytest.raises(UsageError) as caught:
        SHOP_COMMAND.run(context, Arguments(values))
    assert (stdout.getvalue(), stderr.getvalue()) == ("", "")
    return caught.value


def test_f18_t05_the_command_takes_weeks_that_repeat_and_raises_before_it_reads_a_file(
    example_folder: DataFolder, tmp_path: Path
) -> None:
    """The example of 2.1: the fields, the help, two calls that raise, and the exports."""
    home = make_home(tmp_path)
    example = example_folder
    assert SHOP_COMMAND.words == ("shop",)
    assert SHOP_COMMAND.usage == BiText("shop [WEEK...]", "shop [周...]")
    assert SHOP_COMMAND.help_line.render(Lang.EN) == (
        "Make the shopping list of one or more week menus."
    )
    assert SHOP_COMMAND.help_line.render(Lang.ZH) == "生成一个或多个周菜单的购物清单。"
    assert SHOP_COMMAND.argument == Argument(Message("WEEK", "周"), required=False, repeats=True)
    assert SHOP_COMMAND.options == ()
    assert SHOP_COMMAND.folder is FolderUse.READ
    assert _help(home, "--help") == HELP_18
    assert _help(home, "--help", "--lang", "zh") == HELP_18_ZH
    with shop_faults(example.root) as state:
        wrong = _raises(example, ("this", "2026-W99"))
        many = _raises(example, NINE)
        assert (state.calls, state.listings) == ([], [])
    assert (wrong.text(Lang.EN), wrong.text(Lang.ZH)) == (
        not_a_week("2026-W99"),
        not_a_week_zh("2026-W99"),
    )
    assert (many.text(Lang.EN), many.text(Lang.ZH)) == (too_many(9), too_many_zh(9))
    assert (wrong.hint, many.hint) == (None, None)
    assert not example.shopping.exists()
    assert recipe_menu.commands.shop.__all__ == ["SHOP_COMMAND"]
    assert "build_weeks_shopping_list" in recipe_menu.shopping.__all__
    assert "weeks_date_range" in recipe_menu.menus.__all__


BAD_VALUES = [
    (("2026-W47", "2026-W99"), "2026-W99"),
    (("this", "x", "2026-W99"), "x"),
    (("2026-W99", "x"), "2026-W99"),
    (("2026-W47", "next", ""), ""),
    ((*NINE, "2026-W99"), "2026-W99"),
]
MANY_VALUES = [
    (NINE, 9),
    ((*reversed(NINE), "2026-W48"), 9),
    (tuple(f"2026-W{number:02d}" for number in range(1, 13)), 12),
    (tuple(f"2026-W{number:02d}" for number in range(1, 54)), 53),
    (("this", "next", *(f"2026-W{number}" for number in range(40, 47))), 9),
]


def test_f18_t06_the_first_value_that_is_not_a_week_is_named_before_the_weeks_are_counted(
    example_folder: DataFolder, tmp_path: Path
) -> None:
    """Input 1: a wrong value raises, after good ones and before the count of weeks."""
    root = two_weeks(example_folder, tmp_path, "f")
    folder = DataFolder(root)
    with shop_faults(root) as state:
        for values, value in BAD_VALUES:
            error = _raises(folder, values)
            assert error.text(Lang.EN) == not_a_week(value), values
            assert error.text(Lang.ZH) == not_a_week_zh(value), values
            assert error.hint is None
        assert (state.calls, state.listings) == ([], [])
    assert not folder.shopping.exists()


def test_f18_t06_more_than_eight_different_weeks_raise_with_their_number(
    example_folder: DataFolder, tmp_path: Path
) -> None:
    """Input 2: a week that is named twice counts once, and this and next are weeks too."""
    root = two_weeks(example_folder, tmp_path, "f")
    folder = DataFolder(root)
    with shop_faults(root) as state:
        for values, number in MANY_VALUES:
            error = _raises(folder, values)
            assert error.text(Lang.EN) == too_many(number), values
            assert error.text(Lang.ZH) == too_many_zh(number), values
            assert error.hint is None
        assert (state.calls, state.listings) == ([], [])
    assert not folder.shopping.exists()


def test_f18_t06_run_sorts_the_weeks_keeps_each_once_and_uses_its_context(
    example_folder: DataFolder, tmp_path: Path
) -> None:
    """Inputs 3 to 6: the list of two weeks in each order, the settings, and one week twice."""
    root = two_weeks(example_folder, tmp_path, "f")
    folder = DataFolder(root)
    servings = DataFolder(two_weeks(example_folder, tmp_path, "g"))
    edit(servings.settings, "servings = 2", "servings = 3")
    file = folder.shopping_file("2026-W47", "2026-W48")
    settings = Settings(Lang.EN)
    for _ in range(3):
        result = run_command(
            SHOP_COMMAND,
            Lang.ZH,
            folder,
            Arguments(("next", "this", "2026-W47")),
            settings,
            today=TUE,
        )
        assert result == out(shop_47_48_zh(file))
        assert file.read_bytes() == PROTOTYPE_FILE_18
    every = Settings(Lang.EN, (Meal.LUNCH, Meal.DINNER), 3)
    other = servings.shopping_file("2026-W47", "2026-W48")
    result = run_command(
        SHOP_COMMAND,
        Lang.EN,
        servings,
        Arguments(("this", "2026-W47")),
        every,
        today=date(2026, 11, 24),
    )
    expected = weeks_lines(servings, ["2026-W47", "2026-W48"], Lang.EN, other)
    assert result == (0, listed(expected), "")
    assert expected != shop_47_48(other)
    dinner = Settings(Lang.EN, (Meal.DINNER,), 2)
    saturday = Prob(
        "menus/2026-W47.toml", p_slot("saturday", "lunch"), m_unknown_meal("lunch", MEALS_DINNER)
    )
    result = run_command(
        SHOP_COMMAND, Lang.EN, folder, Arguments(("2026-W48", "2026-W47")), dinner, today=TUE
    )
    assert result == stop(saturday)
    result = run_command(
        SHOP_COMMAND, Lang.EN, folder, Arguments(("2026-W48",) * 20), Settings(), today=TUE
    )
    one = folder.shopping_file("2026-W48")
    assert result == (0, listed(one_lines(folder, "2026-W48", Lang.EN, one)), "")
