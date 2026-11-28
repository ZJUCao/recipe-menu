"""Tests of F16 for what every command does with the key ``editor`` of the settings."""

from pathlib import Path

import pytest

from f05_support import make_home
from f07_support import AFTER, call, expect, rep
from f07_texts import PORK
from f09_support import at
from f09_texts import LIST, TOMATO, out, stop
from f11_texts import SHOW_47
from f13_support import pristine
from f15_support import fresh
from f16_support import editor_v, guard, run_edit  # noqa: F401 - the fixture that ``pytestmark`` applies
from f16_texts import (
    E_EDITOR_COMMAND,
    E_EDITOR_EMPTY,
    E_EDITOR_NOT_A_TEXT,
    editor_not_found,
    result,
)
from recipe_menu.datafile import DataFolder
from recipe_menu.lang import Lang
from recipe_menu.settings import Settings, read_settings

pytestmark = pytest.mark.usefixtures("guard")

ZH = Lang.ZH


def _check_right_value(home: Path, source: DataFolder, tmp_path: Path) -> None:
    """Line 1: a right value changes no output of the other commands."""
    folder = fresh(source, tmp_path, "right", editor_v('"code --wait"'))
    assert at(home, folder, "check") == expect(0, AFTER)
    assert at(home, folder, "list") == out(LIST)
    assert at(home, folder, "show", "tomato-egg") == out(TOMATO)
    assert at(home, folder, "menu", "show", "2026-W47") == out(SHOW_47)


def _check_wrong_text(home: Path, source: DataFolder, tmp_path: Path) -> None:
    """Line 2: a value that is not a text stops every command but ``check``."""
    folder = fresh(source, tmp_path, "number", editor_v("1"))
    for lang, argv in ((Lang.EN, ()), (ZH, ("--lang", "zh"))):
        wanted = rep(1, 7, 1, [E_EDITOR_NOT_A_TEXT], [PORK], lang)
        assert at(home, folder, "check", *argv) == wanted
    assert at(home, folder, "list") == stop(E_EDITOR_NOT_A_TEXT)
    assert at(home, folder, "show", "tomato-egg") == stop(E_EDITOR_NOT_A_TEXT)
    assert run_edit(home, folder, "tomato-egg") == stop(E_EDITOR_NOT_A_TEXT)
    assert run_edit(home, folder, "tomato-egg", "--lang", "zh") == stop(E_EDITOR_NOT_A_TEXT, ZH)


def _check_other_wrong_values(home: Path, source: DataFolder, tmp_path: Path) -> None:
    """Lines 3 and 4: a text that does not split, and a text of only whitespace."""
    folder = fresh(source, tmp_path, "command", editor_v("""'"" --wait'"""))
    assert at(home, folder, "check") == rep(1, 7, 1, [E_EDITOR_COMMAND], [PORK])
    assert at(home, folder, "list") == stop(E_EDITOR_COMMAND)
    assert at(home, folder, "list", "--lang", "zh") == stop(E_EDITOR_COMMAND, ZH)
    blank = fresh(source, tmp_path, "blank", editor_v('"   "'))
    assert at(home, blank, "check") == rep(1, 7, 1, [E_EDITOR_EMPTY], [PORK])


def test_f16_t06_every_command_reads_the_key_editor_and_a_wrong_value_stops_all_but_check(
    example_folder: DataFolder, tmp_path: Path
) -> None:
    """Four lines of a right value and the wrong ones, and a new data folder of ``init``."""
    home = make_home(tmp_path)
    source = pristine(example_folder, tmp_path)
    _check_right_value(home, source, tmp_path)
    _check_wrong_text(home, source, tmp_path)
    _check_other_wrong_values(home, source, tmp_path)
    fresh_root = tmp_path / "fresh"
    assert call(home, ["init", "--data", str(fresh_root)])[0] == 0
    settings = (fresh_root / "settings.toml").read_text(encoding="utf-8")
    assert not [line for line in settings.splitlines() if line.startswith("editor")]
    read, problems = read_settings(DataFolder(fresh_root))
    assert problems == ()
    assert isinstance(read, Settings)
    assert read.editor == ("notepad",)
    shown = run_edit(home, fresh_root, "tomato-egg")
    assert shown == result(1, err=[editor_not_found("notepad")[0]])
