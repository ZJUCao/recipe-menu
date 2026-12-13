"""Tests of F18 at ``main`` and at ``python -m recipe_menu``: this and next week (T17 to T19)."""

from datetime import date
from pathlib import Path

import pytest

from f03_support import write
from f05_support import copy_example, make_home, run_module
from f07_support import snapshot
from f09_support import made
from f09_texts import out
from f11_support import empty_menus
from f11_texts import no_menu
from f13_support import empty_shopping
from f18_support import (
    listed,
    one_file,
    one_lines,
    shop_on,
    two_weeks,
    w48_written,
    weeks_file,
    weeks_lines,
)
from f18_texts import (
    FILE_47_48,
    NINE,
    PROTOTYPE_FILE_18,
    shop_47_48,
    shop_47_48_zh,
    too_many_zh,
)
from recipe_menu.datafile import DataFolder
from recipe_menu.lang import Lang

EN = Lang.EN
DINNERS_NEXT = (
    "choy-sum",
    "cola-wings",
    "red-braised-pork",
    "rice",
    "tomato-egg-noodles",
    "mapo-tofu",
    "tomato-egg",
)
# The date of each case, this week and next week, and the dates of the two weeks together.
CASES = [
    (date(2026, 11, 10), "2026-W46", "2026-W47", "9 to 22 November 2026"),
    (date(2026, 11, 24), "2026-W48", "2026-W49", "23 November to 6 December 2026"),
    (date(2026, 12, 30), "2026-W53", "2027-W01", "28 December 2026 to 10 January 2027"),
]


def _dishes(root: Path, this: str, following: str) -> None:
    """Puts the dishes of the case into the menu files of this week and of next week."""
    path = root / "menus" / f"{this}.toml"
    text = path.read_text(encoding="utf-8")
    for recipe in ("tomato-egg", "mapo-tofu"):
        text = text.replace("dinner = []", f'dinner = ["{recipe}"]', 1)
    write(path, text)
    path = root / "menus" / f"{following}.toml"
    text = path.read_text(encoding="utf-8")
    for recipe in DINNERS_NEXT:
        text = text.replace("[]", f'["{recipe}"]', 1)
    write(path, text)


@pytest.mark.parametrize(("today", "this", "following", "span"), CASES)
def test_f18_t17_this_and_next_follow_the_date_in_either_order_and_give_one_heading(
    example_folder: DataFolder, tmp_path: Path, *, today: date, this: str, following: str, span: str
) -> None:
    """Steps 4 to 7 of v0.3-S14: this and next, next and this, next twice, and no week."""
    home = make_home(tmp_path)
    f = DataFolder(made(example_folder, tmp_path, "f", empty_menus))
    assert shop_on(home, f.root, "menu", "new", today=today)[0] == 0
    assert shop_on(home, f.root, "menu", "new", "next", today=today)[0] == 0
    _dishes(f.root, this, following)
    both = [this, following]
    path = f.shopping_file(*both)
    first = shop_on(home, f.root, "shop", "this", "next", today=today)
    expected = weeks_lines(f, both, EN, path)
    assert first == out(expected)
    assert expected[0] == f"Shopping list for {this} and {following}, {span}: 9 meals, 9 dishes"
    assert path.read_bytes() == weeks_file(f, both, EN)
    kept = path.read_bytes()
    assert shop_on(home, f.root, "shop", "next", "this", today=today) == first
    assert path.read_bytes() == kept
    next_path, this_path = f.shopping_file(following), f.shopping_file(this)
    result = shop_on(home, f.root, "shop", "next", "next", today=today)
    assert result == out(one_lines(f, following, EN, next_path))
    head = result[1].splitlines()[0]
    assert head.startswith(f"Shopping list for {following}, ")
    assert head.endswith(": 7 meals, 7 dishes")
    assert next_path.read_bytes() == one_file(f, following, EN)
    result = shop_on(home, f.root, "shop", today=today)
    assert result == out(one_lines(f, this, EN, this_path))
    assert result[1].splitlines()[0].endswith(": 2 meals, 2 dishes")
    assert sorted(item.name for item in f.shopping.iterdir()) == sorted(
        item.name for item in (path, next_path, this_path)
    )


def _same_except(
    before: dict[str, tuple[bytes | None, int]],
    after: dict[str, tuple[bytes | None, int]],
    changed: set[str],
) -> None:
    """Checks that two snapshots agree on every entry that is not named in ``changed``."""
    assert {name for name in after if name not in changed} == {
        name for name in before if name not in changed
    }
    for name, value in before.items():
        if name not in changed:
            assert after[name] == value, name


def test_f18_t18_shop_writes_only_the_file_of_its_weeks_and_no_other_file(
    example_folder: DataFolder, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Steps 2 and 3 of v0.3-S16: the folder of the data, the home folder, and the current one."""
    home = make_home(tmp_path)
    root = copy_example(example_folder, home / "recipe-menu")
    w48_written(root)
    empty_shopping(root)
    cwd = tmp_path / "cwd"
    cwd.mkdir()
    monkeypatch.chdir(cwd)
    assert shop_on(home, None, "menu", "new", "2026-W49")[0] == 0
    file = DataFolder(root).shopping_file("2026-W47", "2026-W48")
    key = "recipe-menu/shopping/" + file.name
    changed = {"recipe-menu/shopping", key}
    start = snapshot(cwd)
    before = snapshot(home)
    assert shop_on(home, None, "shop", "2026-W48", "2026-W47") == out(shop_47_48(file))
    after = snapshot(home)
    assert key not in before
    assert after[key][0] == FILE_47_48
    _same_except(before, after, changed)
    result = shop_on(home, None, "shop", "2026-W47", "2026-W48")
    assert result == out(shop_47_48(file))
    again = snapshot(home)
    assert again[key][0] == FILE_47_48
    _same_except(after, again, changed)
    assert [item.name for item in (root / "shopping").iterdir()] == [file.name]
    assert snapshot(cwd) == start


def test_f18_t19_python_dash_m_runs_shop_of_several_weeks_and_writes_utf8(
    example_folder: DataFolder, tmp_path: Path
) -> None:
    """The real entry point: the list in both languages, too many weeks, and a week with no menu."""
    x = DataFolder(two_weeks(example_folder, tmp_path, "x"))
    path = x.shopping_file("2026-W47", "2026-W48")
    data = str(x.root)
    result = run_module(tmp_path, "shop", "2026-W48", "2026-W47", "--lang", "zh", "--data", data)
    assert result == out(shop_47_48_zh(path))
    assert path.read_bytes() == PROTOTYPE_FILE_18
    result = run_module(tmp_path, "shop", "2026-W47", "2026-W48", "--data", data)
    assert result == (0, listed(shop_47_48(path)), "")
    assert path.read_bytes() == FILE_47_48
    result = run_module(tmp_path, "shop", *NINE, "--lang", "zh", "--data", data)
    assert result == (2, "", f"{too_many_zh(9)}\n")
    result = run_module(tmp_path, "shop", "2026-W47", "2026-W49", "--data", data)
    assert result == (1, "", f"{no_menu('2026-W49')}\n")
