"""Tests of F17 for every command: the settings with the number of weeks are read by all (T16)."""

from pathlib import Path

from f05_support import make_home
from f07_support import AFTER, check, expect, rep
from f07_texts import PORK
from f08_support import init
from f09_support import at, made
from f09_texts import LIST, ZH, out, stop
from f11_texts import SHOW_47
from f13_support import pristine
from f13_texts import shop_47
from f17_support import with_recent
from f17_texts import E_RECENT
from recipe_menu.datafile import DataFolder
from recipe_menu.settings import read_settings


def _a_right_value(home: Path, source: DataFolder, tmp_path: Path) -> None:
    """Input 1: the number 3 changes no output of the other commands."""
    root = made(source, tmp_path, "f", with_recent("3"))
    assert check(home, root) == expect(0, AFTER)
    assert at(home, root, "list") == out(LIST)
    assert at(home, root, "menu", "show", "2026-W47") == out(SHOW_47)
    shop = at(home, root, "shop", "2026-W47")
    assert shop == out(shop_47(root / "shopping" / "2026-W47.md"))


def _a_wrong_value(home: Path, source: DataFolder, tmp_path: Path) -> None:
    """Input 2: -1 is an error that ``check`` reports and that stops every other command."""
    root = made(source, tmp_path, "g", with_recent("-1"))
    assert check(home, root) == rep(1, 7, 1, [E_RECENT], [PORK])
    assert check(home, root, "--lang", "zh") == rep(1, 7, 1, [E_RECENT], [PORK], ZH)
    week = root / "menus" / "2026-W47.toml"
    before = week.read_bytes()
    for argv in (
        ("list",),
        ("menu", "new", "2026-W48"),
        ("menu", "suggest", "2026-W48"),
        ("shop", "2026-W47"),
    ):
        assert at(home, root, *argv) == stop(E_RECENT), argv
    assert at(home, root, "menu", "suggest", "2026-W48", "--lang", "zh") == stop(E_RECENT, ZH)
    assert not (root / "menus" / "2026-W48.toml").exists()
    assert not (root / "shopping" / "2026-W47.md").exists()
    assert week.read_bytes() == before


def test_f17_t16_every_command_reads_the_settings_with_the_number_of_weeks(
    example_folder: DataFolder, tmp_path: Path
) -> None:
    """A right value changes no output, a wrong one stops each command, and ``init`` writes none."""
    home = make_home(tmp_path)
    source = pristine(example_folder, tmp_path)
    _a_right_value(home, source, tmp_path)
    _a_wrong_value(home, source, tmp_path)
    for number, value in enumerate(("53", "true", '"2"')):
        root = made(source, tmp_path, f"h{number}", with_recent(value))
        assert check(home, root) == rep(1, 7, 1, [E_RECENT], [PORK]), value
    assert init(home)[0] == 0
    folder = DataFolder(home / "recipe-menu")
    lines = folder.settings.read_text(encoding="utf-8").splitlines()
    assert not [line for line in lines if line.startswith("recent_weeks")]
    settings, problems = read_settings(folder)
    assert problems == ()
    assert settings is not None
    assert settings.recent_weeks == 2
