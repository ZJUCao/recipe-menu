"""Tests of F18 for ``recipe-menu shop`` with too many weeks and what ``cli`` does first (T16)."""

from pathlib import Path

from f05_support import make_home
from f05_texts import no_data_folder
from f07_changes import broken_settings
from f07_support import snapshot
from f09_support import made
from f09_texts import E_SETTINGS, RUN_HELP_OPTIONS, err, out, stop
from f11_texts import no_menu, no_menu_zh, not_a_week
from f13_support import empty_shopping
from f18_support import READ_SETTINGS_ONLY, shop_on, traced_on, two_weeks, weeks_file, weeks_lines
from f18_texts import (
    HELP_18,
    HELP_18_ZH,
    NINE,
    shop_47_48,
    too_many,
    too_many_zh,
)
from recipe_menu.datafile import DataFolder
from recipe_menu.lang import Lang

EN = Lang.EN
type Snapshot = dict[str, tuple[bytes | None, int]]
EIGHT = tuple(f"2026-W{number}" for number in range(41, 49))
NO_TAG = [
    '"shop" has no option "--tag". It has no options of its own.',
    RUN_HELP_OPTIONS[0],
]


def _first_q(example: DataFolder, home: Path, tmp_path: Path) -> DataFolder:
    """Makes the two-week folder with an empty shopping and the empty menus 2026-W41 to W46."""
    q = DataFolder(two_weeks(example, tmp_path, "q", empty_shopping))
    for number in range(41, 47):
        assert shop_on(home, q.root, "menu", "new", f"2026-W{number}")[0] == 0
    return q


def _refused(home: Path, q: DataFolder, expected: object, *argv: str) -> None:
    """Runs a line of ``shop`` inside the harness: it gives ``expected`` and reads no file."""
    result, calls, listings = traced_on(home, q.root, (), "shop", *argv)
    assert result == expected, argv
    assert (calls, listings) == (READ_SETTINGS_ONLY, []), argv


def _check_eight_weeks(home: Path, q: DataFolder, before: Snapshot) -> None:
    """Input 3: nine values that name eight different weeks make the list of 74 characters."""
    argv = ("shop", "2026-W48", "2026-W41", "2026-W47", "2026-W42", "2026-W46", "2026-W43")
    argv = (*argv, "2026-W45", "2026-W44", "2026-W48")
    path = q.shopping_file(*EIGHT)
    assert len(path.name) == 74
    result, _, _ = traced_on(home, q.root, (), *argv)
    expected = weeks_lines(q, list(EIGHT), EN, path)
    assert result == out(expected)
    assert expected[0] == (
        "Shopping list for 2026-W41, 2026-W42, 2026-W43, 2026-W44, 2026-W45, 2026-W46, "
        "2026-W47, and 2026-W48, 5 October to 29 November 2026: 6 meals, 14 dishes"
    )
    assert expected[1:] == shop_47_48(path)[1:]
    assert path.read_bytes() == weeks_file(q, list(EIGHT), EN)
    assert [item.name for item in q.shopping.iterdir()] == [path.name]
    after = snapshot(q.root)
    kept = {name: value for name, value in before.items() if name != "shopping"}
    assert {name: after[name] for name in kept} == kept
    assert set(after) - set(before) == {f"shopping/{path.name}"}


def _check_cli_first(home: Path, example: DataFolder, tmp_path: Path, q: DataFolder) -> None:
    """Inputs 6, 7, and 9: an unknown option, the help, a missing folder, and broken settings."""
    assert shop_on(home, q.root, "shop", *NINE, "--tag", "x") == err(2, NO_TAG)
    assert shop_on(home, q.root, "shop", *NINE, "--help") == out(HELP_18)
    missing = tmp_path / "missing"
    assert shop_on(home, missing, "shop", *NINE) == no_data_folder(missing)
    assert not missing.exists()
    broken = made(example, tmp_path, "broken", broken_settings)
    assert shop_on(home, broken, "shop", *NINE) == stop(E_SETTINGS)
    assert shop_on(home, q.root, "shop", "--help") == out(HELP_18)
    assert shop_on(home, q.root, "shop", "next", "next", "--help", "--lang", "zh") == out(
        HELP_18_ZH
    )


def test_f18_t16_more_than_eight_different_weeks_give_too_many_weeks_and_read_no_file(
    example_folder: DataFolder, tmp_path: Path
) -> None:
    """v0.3-S22 and its Chinese form, eight different weeks with repeats, and wrong values."""
    home = make_home(tmp_path)
    q = _first_q(example_folder, home, tmp_path)
    before = snapshot(q.root)
    _refused(home, q, err(2, [too_many(9)]), *NINE)
    reversed_nine = ("2026-W48", "2026-W47", "2026-W46", "2026-W45", "2026-W44", "2026-W43")
    reversed_nine = (*reversed_nine, "2026-W42", "2026-W41", "2026-W40", "2026-W48", "--lang", "zh")
    _refused(home, q, err(2, [too_many_zh(9)]), *reversed_nine)
    _check_eight_weeks(home, q, before)
    twelve = tuple(f"2026-W{number:02d}" for number in range(1, 13))
    _refused(home, q, err(2, [too_many(12)]), *twelve)
    _refused(home, q, err(2, [too_many(9)]), "this", "next", *NINE[:7])
    _refused(home, q, err(2, [not_a_week("2026-W99")]), *NINE, "2026-W99")
    _refused(home, q, err(2, [not_a_week("2026-W99")]), "2026-W99", *NINE)
    _refused(home, q, err(2, [not_a_week("2026-W99")]), "2026-W47", "2026-W99")
    _check_cli_first(home, example_folder, tmp_path, q)


def test_f18_t16_a_second_week_is_a_week_and_no_longer_a_wrong_argument(
    example_folder: DataFolder, tmp_path: Path
) -> None:
    """Input 8: two weeks of which one has no menu give ``NO_MENU``, not a usage error."""
    home = make_home(tmp_path)
    example = example_folder
    result = shop_on(home, example.root, "shop", "2026-W47", "2026-W48")
    assert result == err(1, [no_menu("2026-W48")])
    result = shop_on(home, example.root, "shop", "2026-W47", "2026-W48", "--lang", "zh")
    assert result == err(1, [no_menu_zh("2026-W48")])
    assert not example.shopping.exists()
