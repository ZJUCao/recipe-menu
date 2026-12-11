"""Tests of F17 on the PT01 data folder, which holds 1,000 recipes and 52 menus: v0.3-S17 (T22)."""

from pathlib import Path

from f05_support import make_home
from f07_support import check, expect
from f09_texts import out
from f14_support import EVERY_MEAL, filled, new_menu, one_each, picks, seeded, suggest, week_line
from f14_texts import first
from f17_texts import left_out, plus
from pt01_support import PT01_LINES, make_pt01

WEEK = "2026-W53"


def test_f17_t22_v0_3_s17_a_folder_of_1000_recipes_leaves_out_the_126_of_two_menus(
    tmp_path: Path,
) -> None:
    """The command leaves out the recipes of 2026-W51 and 2026-W52 and fills 21 meals."""
    home = make_home(tmp_path)
    root = tmp_path / "pt01"
    make_pt01(root)
    new_menu(WEEK, EVERY_MEAL)(root)
    ids = sorted(path.stem for path in (root / "recipes").glob("*.toml"))
    assert len(ids) == 1000
    result = suggest(home, root, *week_line(WEEK), random=seeded(53))
    weeks = ["2026-W51", "2026-W52"]
    lines = plus(first(WEEK, 21), left_out(126, weeks))
    assert result == out(lines)
    assert lines[1] == "Left out the 126 recipes of the menus of 2026-W51 and 2026-W52."
    away = {f"recipe-{number:04d}" for number in range(151, 277)}
    assert len(away) == 126
    other = [recipe_id for recipe_id in ids if recipe_id not in away]
    assert len(other) == 874
    chosen = picks(53, other, 21)
    file = root / "menus" / f"{WEEK}.toml"
    assert file.read_bytes() == filled(WEEK, EVERY_MEAL, one_each(chosen))
    counts = PT01_LINES[0].replace("52 week menus", "53 week menus")
    assert check(home, root) == expect(0, [counts, *PT01_LINES[1:]])
