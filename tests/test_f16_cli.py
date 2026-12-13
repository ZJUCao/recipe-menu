"""Tests of F16 for what ``cli`` does before it runs ``edit``: usage, the folder, the settings."""

from pathlib import Path

import pytest

from f05_support import copy_example, make_home
from f05_texts import ZH as ZH_LANG
from f05_texts import lines_text, no_data_folder
from f07_changes import broken_settings
from f07_support import call
from f09_texts import E_MAPO, E_SETTINGS, RUN_HELP_COMMANDS, RUN_HELP_OPTIONS, err, stop
from f10_support import chinese_settings
from f13_support import pristine
from f13_texts import shop_help_forms
from f15_support import fresh
from f16_stand_in import PY, new_stand_in
from f16_support import (
    MAPO_FIX,
    NOTE,
    guard,  # noqa: F401 - the fixture that ``pytestmark`` applies
    replace,
    run_edit,
    use,
    with_stand_in,
)
from f16_texts import HELP_16, HELP_16_ZH, ok, opened, report, result
from recipe_menu.datafile import DataFolder

pytestmark = pytest.mark.usefixtures("guard")

ZH = ("--lang", "zh")
MISSING = 'An argument is missing. Write "recipe-menu edit ID".'
MISSING_ZH = "缺少参数。请写成“recipe-menu edit ID”。"
UNEXPECTED = 'Unexpected argument "rice". Write "recipe-menu edit ID".'
UNEXPECTED_ZH = "多余的参数“rice”。请写成“recipe-menu edit ID”。"
NO_OPTION = '"edit" has no option "--tag". It has no options of its own.'
NO_OPTION_ZH = "“edit”没有选项“--tag”。它没有自己的选项。"


def _check_usage(home: Path, example: DataFolder) -> None:
    """Line 1: the mistakes on the command line give exit code 2 and start no editor."""
    lines = (
        ((), MISSING, RUN_HELP_COMMANDS[0]),
        (ZH, MISSING_ZH, RUN_HELP_COMMANDS[1]),
        (("mapo-tofu", "rice"), UNEXPECTED, RUN_HELP_COMMANDS[0]),
        (("mapo-tofu", "rice", *ZH), UNEXPECTED_ZH, RUN_HELP_COMMANDS[1]),
        (("mapo-tofu", "--tag", "quick"), NO_OPTION, RUN_HELP_OPTIONS[0]),
        (("mapo-tofu", "--tag", "quick", *ZH), NO_OPTION_ZH, RUN_HELP_OPTIONS[1]),
    )
    for argv, message, hint in lines:
        assert run_edit(home, example, *argv) == err(2, [message, hint]), argv
    for option in (["--lang", "fr"], ["--lang"]):
        wanted = call(home, ["list", "--data", str(example.root), *option])
        assert wanted[0] == 2
        assert run_edit(home, example, "mapo-tofu", *option) == wanted, option


def _check_help(home: Path, example: DataFolder) -> None:
    """Line 2: ``--help`` shows the help and does not run ``edit``."""
    shown = run_edit(home, example, "mapo-tofu", "--help")
    assert (shown[0], shown[2]) == (0, "")
    assert shown[1] in [lines_text(*form) for form in shop_help_forms(HELP_16)]
    shown = run_edit(home, example, "Mapo", "--help", *ZH)
    assert (shown[0], shown[2]) == (0, "")
    assert shown[1] in [lines_text(*form) for form in shop_help_forms(HELP_16_ZH)]


def _check_folders(home: Path, source: DataFolder, tmp_path: Path) -> None:
    """Lines 3 and 4: a missing data folder and broken settings stop ``edit`` first."""
    missing = tmp_path / "missing"
    assert run_edit(home, missing, "mapo-tofu") == no_data_folder(missing)
    assert run_edit(home, missing, "mapo-tofu", *ZH) == no_data_folder(missing, ZH_LANG)
    assert not missing.exists()
    stand_in = new_stand_in(tmp_path, "broken", NOTE)
    broken = fresh(source, tmp_path, "broken", broken_settings, use(stand_in))
    assert run_edit(home, broken, "mapo-tofu") == stop(E_SETTINGS)
    assert stand_in.take() == []


def _check_language(home: Path, source: DataFolder, tmp_path: Path) -> None:
    """Line 5: the language of the settings picks the language, and ``--lang`` beats it."""
    folder, stand_in = with_stand_in(
        source, tmp_path, "chinese", MAPO_FIX, changes=[chinese_settings]
    )
    lines = [opened("mapo-tofu", PY, zh=True), *report("mapo-tofu", [E_MAPO], [], zh=True)]
    assert run_edit(home, folder, "mapo-tofu") == result(1, lines)
    stand_in.act(replace("豆瓣酱", "郫县豆瓣酱"))
    assert run_edit(home, folder, "mapo-tofu", "--lang", "en") == result(0, ok("mapo-tofu", PY))
    assert len(stand_in.take()) == 2


def _check_default_folder(home: Path, source: DataFolder, tmp_path: Path) -> None:
    """Line 6: with no ``--data``, the data folder is ``recipe-menu`` in the home folder."""
    root = copy_example(source, home / "recipe-menu")
    stand_in = new_stand_in(tmp_path, "six", NOTE)
    use(stand_in)(root)
    assert run_edit(home, None, "rice") == result(0, ok("rice", PY))
    assert stand_in.take() == [[str(home / "recipe-menu" / "recipes" / "rice.toml")]]


def test_f16_t24_cli_reports_its_mistakes_before_edit_starts_an_editor(
    example_folder: DataFolder, tmp_path: Path
) -> None:
    """Seven lines: usage, the help, a missing folder, the settings, the language, the default."""
    home = make_home(tmp_path)
    source = pristine(example_folder, tmp_path)
    editing = new_stand_in(tmp_path, "example", NOTE)
    use(editing)(example_folder.root)
    _check_usage(home, example_folder)
    _check_help(home, example_folder)
    _check_folders(home, source, tmp_path)
    assert editing.take() == []
    _check_language(home, source, tmp_path)
    _check_default_folder(home, source, tmp_path)
    assert run_edit(home, example_folder, "rice") == result(0, ok("rice", PY))
    assert len(editing.take()) == 1
