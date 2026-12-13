"""Tests of F18 for the weeks with no menu, the reads, and the stops at an error (T12 to T14)."""

from pathlib import Path

from f03_support import M_ACCESS_DENIED, put_bytes
from f05_support import make_home
from f06_support import MEALS_DINNER, m_unknown_meal
from f07_changes import catalog_brace, edit, mapo_mistake, pantry_sesame, the_typo
from f07_texts import NOT_A_WEEK_NAME, TYPO, Prob, m_unknown_recipe, p_slot
from f08_support import DENIED, rule
from f09_support import assert_among_check, rice_bowl
from f09_texts import E_BRACE, E_MAPO, E_RICE_BOWL, ZH, err, out, stop
from f11_support import settings_meals
from f11_texts import no_menu, no_menu_zh
from f13_support import E_PANTRY, empty_menu_file
from f14_support import stamp
from f18_support import (
    LISTINGS,
    READS_BEFORE_MENUS,
    RECIPE_ORDER_47,
    one_lines,
    reads_of,
    save_of,
    shop_on,
    traced_on,
    two_weeks,
    week_as,
    weeks_lines,
)
from f18_texts import shop_47_48
from recipe_menu.datafile import DataFolder
from recipe_menu.lang import Lang
from recipe_menu.settings import Meal

EN = Lang.EN
W47, W48, W49 = "2026-W47", "2026-W48", "2026-W49"
WRITES = ("mkdir", "unlink", "open", "move")
MAPO_AND_PORK = week_as(W49, {"monday": ["mapo-tofu", "red-braised-pork"]})
UNKNOWN_48 = Prob(
    "menus/2026-W48.toml", p_slot("thursday", "dinner"), m_unknown_recipe("tomato-eggs")
)
SATURDAY = Prob(
    "menus/2026-W47.toml", p_slot("saturday", "lunch"), m_unknown_meal("lunch", MEALS_DINNER)
)
E_LOWER_49 = Prob("menus/2026-w49.toml", None, NOT_A_WEEK_NAME)


def _typo_48(root: Path) -> None:
    """Writes ``tomato-eggs`` in Thursday dinner of ``menus/2026-W48.toml``."""
    edit(root / "menus" / "2026-W48.toml", '"tomato-egg", "rice"]', '"tomato-eggs", "rice"]')


def _dinner_only(root: Path) -> None:
    """Makes the meals of the settings dinner alone."""
    settings_meals(root, Meal.DINNER)


def _no_menu_run(home: Path, root: Path, text: str, *argv: str) -> None:
    """Runs a line in the harness and checks ``NO_MENU``, the reads, and that nothing is written."""
    result, calls, listings = traced_on(home, root, (), *argv)
    assert result == err(1, [text]), argv
    assert calls == READS_BEFORE_MENUS, argv
    assert listings == LISTINGS, argv
    assert not (root / "shopping").exists(), argv


def test_f18_t12_no_menu_names_the_earliest_week_without_a_file_before_any_menu_is_read(
    example_folder: DataFolder, tmp_path: Path
) -> None:
    """v0.3-S12 steps 1, 2, and 5: one week is named, whatever the order of the line."""
    home = make_home(tmp_path)
    m = two_weeks(example_folder, tmp_path, "m")
    _no_menu_run(home, m, no_menu(W49), "shop", W47, W49)
    _no_menu_run(home, m, no_menu(W49), "shop", "2026-W50", W47, W49, W48)
    _no_menu_run(home, m, no_menu("2026-W50"), "shop", "2026-W51", W47, "2026-W50")
    assert shop_on(home, m, "menu", "new", "2026-W50")[0] == 0
    _no_menu_run(home, m, no_menu("2026-W51"), "shop", "2026-W51", W47, "2026-W50")
    _no_menu_run(home, m, no_menu_zh(W49), "shop", W47, W49, "--lang", "zh")
    _no_menu_run(home, m, no_menu("2026-W46"), "shop", "next", "2026-W46")
    typo = two_weeks(example_folder, tmp_path, "typo", _typo_48)
    _no_menu_run(home, typo, no_menu(W49), "shop", W48, W49)


def _stopped(home: Path, root: Path, problem: Prob, reads: list[str], *argv: str) -> None:
    """Runs a line in the harness and checks the stop, the reads, and that nothing is written."""
    result, calls, _ = traced_on(home, root, (), *argv)
    lang = ZH if "zh" in argv else EN
    assert result == stop(problem, lang), argv
    assert calls == reads, argv
    assert not (root / "shopping").exists(), argv


def test_f18_t13_each_file_is_read_once_in_the_order_of_time_and_of_the_first_dish(
    example_folder: DataFolder, tmp_path: Path
) -> None:
    """The reads of two weeks, and of two weeks of which the earlier has a file of its own."""
    home = make_home(tmp_path)
    x = DataFolder(two_weeks(example_folder, tmp_path, "x"))
    path = x.shopping_file(W47, W48)
    result, calls, listings = traced_on(home, x.root, (), "shop", W48, W47)
    assert result == out(shop_47_48(path))
    recipes = [*RECIPE_ORDER_47, "red-braised-pork"]
    reads = reads_of(W47, W48, recipes=recipes)
    assert calls == [*reads, "mkdir shopping", *save_of(f"{W47}+{W48}")]
    assert listings == LISTINGS
    assert len(set(calls)) == len(calls)
    f = DataFolder(two_weeks(example_folder, tmp_path, "f", MAPO_AND_PORK))
    one = f.shopping_file(W48)
    put_bytes(one, b"one\n")
    before = stamp(one)
    both = f.shopping_file(W48, W49)
    result, calls, _ = traced_on(home, f.root, (), "shop", W49, W48)
    assert result == out(weeks_lines(f, [W48, W49], EN, both))
    recipes = ["red-braised-pork", "choy-sum", "rice", "tomato-egg", "mapo-tofu"]
    assert calls == [*reads_of(W48, W49, recipes=recipes), *save_of(f"{W48}+{W49}")]
    assert not [call for call in calls if call.startswith("read shopping")]
    assert stamp(one) == before


def _check_menu_errors(home: Path, example: DataFolder, tmp_path: Path) -> None:
    """Inputs 1 and 2: the earliest menu with an error stops the run before any recipe."""
    root = two_weeks(example, tmp_path, "i1", _typo_48)
    reads = reads_of(W47, W48)
    _stopped(home, root, UNKNOWN_48, reads, "shop", W47, W48)
    _stopped(home, root, UNKNOWN_48, reads, "shop", W47, W48, "--lang", "zh")
    assert_among_check(home, root, UNKNOWN_48)
    assert not (root / "shopping").exists()
    root = two_weeks(example, tmp_path, "i2", _typo_48, the_typo)
    _stopped(home, root, TYPO, reads_of(W47), "shop", W48, W47)


def _check_recipe_errors(home: Path, example: DataFolder, tmp_path: Path) -> None:
    """Input 3: a recipe that only a later week names stops the run, and one week still works."""
    root = two_weeks(example, tmp_path, "i3", mapo_mistake, MAPO_AND_PORK)
    names = ["red-braised-pork", "choy-sum", "rice", "tomato-egg", "mapo-tofu"]
    _stopped(home, root, E_MAPO, reads_of(W48, W49, recipes=names), "shop", W48, W49)
    folder = DataFolder(root)
    result = shop_on(home, root, "shop", W48)
    one = folder.shopping_file(W48)
    assert result == out(one_lines(folder, W48, EN, one))


def _check_early_errors(home: Path, example: DataFolder, tmp_path: Path) -> None:
    """Input 6: the catalog, the pantry, and the listings stop the run, whatever the weeks."""
    changes = [
        (catalog_brace, E_BRACE),
        (pantry_sesame, E_PANTRY),
        (rice_bowl, E_RICE_BOWL),
        (empty_menu_file("2026-w49.toml"), E_LOWER_49),
    ]
    for number, (change, problem) in enumerate(changes):
        root = two_weeks(example, tmp_path, f"i6-{number}", change)
        for argv in (("shop", W47, W48), ("shop", W48, W49)):
            result, calls, _ = traced_on(home, root, (), *argv)
            assert result == stop(problem), (number, argv)
            assert not [call for call in calls if call.split()[0] in WRITES]
            assert not (root / "shopping").exists()


def test_f18_t14_the_first_error_stops_shop_and_it_is_among_the_errors_of_check(
    example_folder: DataFolder, tmp_path: Path
) -> None:
    """The order of the stops: menus before recipes, the earliest menu, and a denied read."""
    home = make_home(tmp_path)
    _check_menu_errors(home, example_folder, tmp_path)
    _check_recipe_errors(home, example_folder, tmp_path)
    root = two_weeks(example_folder, tmp_path, "i4", _dinner_only)
    _stopped(home, root, SATURDAY, reads_of(W47), "shop", W48, W47)
    result = shop_on(home, root, "shop", W47)
    assert result == stop(SATURDAY)
    root = two_weeks(example_folder, tmp_path, "i5")
    denied = Prob("menus/2026-W48.toml", None, M_ACCESS_DENIED)
    rules = [rule("read", root / "menus" / "2026-W48.toml", DENIED)]
    result, calls, _ = traced_on(home, root, rules, "shop", W47, W48)
    assert result == stop(denied)
    assert calls == reads_of(W47, W48)
    assert not (root / "shopping").exists()
    _check_early_errors(home, example_folder, tmp_path)
