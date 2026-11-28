"""Tests of F16 for what ``edit`` does after the editor: the second listing and the report."""

from pathlib import Path

import pytest

from f05_support import make_home
from f05_texts import lines_text
from f07_texts import NO_EN_NAME, P_NAME, PORK, Prob, p_ingredient
from f09_support import assert_among_check
from f09_texts import (
    E_CAPITAL,
    E_NO_RECIPES,
    E_RICE_BOWL,
    NOT_A_RECIPE_ID_FILE,
    stop,
    unknown_ingredient,
)
from f13_support import pristine
from f16_stand_in import PY
from f16_support import (
    MAPO_FIX,
    NOTE,
    Action,
    guard,  # noqa: F401 - the fixture that ``pytestmark`` applies
    replace,
    run_edit,
    with_stand_in,
)
from f16_texts import MAPO_ERROR, gone, opened, report, result
from recipe_menu.datafile import DataFolder
from recipe_menu.lang import Lang

pytestmark = pytest.mark.usefixtures("guard")

ZH = ("--lang", "zh")
E_RICE_UPPER = Prob("recipes/Rice.toml", None, NOT_A_RECIPE_ID_FILE)


def _stopped(recipe_id: str, problem: Prob, *, zh: bool) -> tuple[int, str, str]:
    """Gives the result of an error of the second listing: the first line, then three lines."""
    err = stop(problem, Lang.ZH if zh else Lang.EN)[2]
    return 1, lines_text(opened(recipe_id, PY, zh=zh)), err


def _vanished(source: DataFolder, tmp_path: Path, home: Path) -> None:
    """Lines 1 and 2: the file is deleted or renamed, and the listing lacks the ID."""
    for zh, name in ((False, "one"), (True, "one-zh")):
        folder, _ = with_stand_in(source, tmp_path, name, ("delete",))
        shown = run_edit(home, folder, "rice", *(ZH if zh else ()))
        assert shown == result(1, [opened("rice", PY, zh=zh)], [gone("rice")[1 if zh else 0]])
    folder, _ = with_stand_in(source, tmp_path, "two", ("rename", "rice-2.toml"))
    assert run_edit(home, folder, "rice") == result(1, [opened("rice", PY)], [gone("rice")[0]])
    names = sorted(path.name for path in (folder.root / "recipes").iterdir())
    assert "rice-2.toml" in names
    assert "rice.toml" not in names


def _errors_of_the_listing(source: DataFolder, tmp_path: Path, home: Path) -> None:
    """Lines 3 to 6: the first error of the second listing stops ``edit``.

    The two renames to a name that differs only in case come after the action ``note``. On
    Windows, ``rice.toml`` still opens after such a rename, and without a change of its text the
    editor would count as one that ended at once, so ``edit`` would read the input at its prompt.
    """
    cases: list[tuple[str, tuple[Action, ...], Prob]] = [
        ("three", (NOTE, ("rename", "Rice.toml")), E_RICE_UPPER),
        ("four", (NOTE, ("rename", "rice.TOML")), E_CAPITAL),
        ("five", (("drop-folder",),), E_NO_RECIPES),
        ("six", (NOTE, ("entry", "Rice Bowl.toml")), E_RICE_BOWL),
    ]
    for name, actions, problem in cases:
        folder, _ = with_stand_in(source, tmp_path, name, *actions)
        assert run_edit(home, folder, "rice") == _stopped("rice", problem, zh=False), name
        assert_among_check(home, folder.root, problem)
    zh_folder, _ = with_stand_in(source, tmp_path, "three-zh", NOTE, ("rename", "Rice.toml"))
    assert run_edit(home, zh_folder, "rice", *ZH) == _stopped("rice", E_RICE_UPPER, zh=True)


def test_f16_t21_the_second_listing_gives_gone_or_stops_at_its_first_error(
    example_folder: DataFolder, tmp_path: Path
) -> None:
    """Six lines: a file that is gone, a rename, a folder that is gone, and an odd entry."""
    home = make_home(tmp_path)
    source = pristine(example_folder, tmp_path)
    _vanished(source, tmp_path, home)
    _errors_of_the_listing(source, tmp_path, home)


PORK_FILE = "recipes/red-braised-pork.toml"
MAPO_FILE = "recipes/mapo-tofu.toml"
NAME_WARNING = Prob(PORK_FILE, P_NAME, NO_EN_NAME)
RED_SUGAR = Prob(PORK_FILE, p_ingredient(2), unknown_ingredient("红糖"))
OLD_GINGER = Prob(PORK_FILE, p_ingredient(4), unknown_ingredient("老姜"))
PEPPER = Prob(MAPO_FILE, p_ingredient(4), unknown_ingredient("花椒粒"))
DROP_NAME = replace(', en = "Red-braised pork belly"', "")
SUGAR = replace('"冰糖"', '"红糖"')
GINGER = replace('"姜"', '"老姜"')

type Line = tuple[str, tuple[Action, ...], list[Prob], list[Prob]]
LINES: list[Line] = [
    ("tomato-egg", (NOTE,), [], []),
    ("red-braised-pork", (NOTE,), [], [PORK]),
    ("red-braised-pork", (DROP_NAME,), [], [NAME_WARNING, PORK]),
    ("mapo-tofu", (MAPO_FIX,), [MAPO_ERROR], []),
    ("mapo-tofu", (MAPO_FIX, replace('"花椒"', '"花椒粒"')), [MAPO_ERROR, PEPPER], []),
    ("red-braised-pork", (SUGAR,), [RED_SUGAR], [PORK]),
    ("red-braised-pork", (SUGAR, DROP_NAME), [RED_SUGAR], [NAME_WARNING, PORK]),
    (
        "red-braised-pork",
        (SUGAR, DROP_NAME, GINGER),
        [RED_SUGAR, OLD_GINGER],
        [NAME_WARNING, PORK],
    ),
]


def test_f16_t22_the_report_has_the_counts_the_blocks_and_the_closing_line(
    example_folder: DataFolder, tmp_path: Path
) -> None:
    """Eight lines, each in English and in Chinese: counts of 0, 1, and more, and both blocks."""
    home = make_home(tmp_path)
    source = pristine(example_folder, tmp_path)
    for number, (recipe_id, actions, errors, warnings) in enumerate(LINES, start=1):
        for zh in (False, True):
            name = f"line-{number}{'-zh' if zh else ''}"
            folder, _ = with_stand_in(source, tmp_path, name, *actions)
            shown = run_edit(home, folder, recipe_id, *(ZH if zh else ()))
            lines = [opened(recipe_id, PY, zh=zh), *report(recipe_id, errors, warnings, zh=zh)]
            assert shown == result(int(bool(errors)), lines), (number, zh)
