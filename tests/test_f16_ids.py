"""Tests of F16 for the ID: its rule, the unknown ID, and the listing that stops the command."""

from pathlib import Path

import pytest

from f05_support import make_home
from f07_changes import catalog_brace
from f07_texts import Prob
from f09_support import (
    assert_among_check,
    capital_rice,
    no_recipes_folder,
    recipes_as_file,
    rice_bowl,
)
from f09_texts import (
    E_CAPITAL,
    E_NO_RECIPES,
    E_RECIPES_FILE,
    E_RICE_BOWL,
    NOT_A_RECIPE_ID_FILE,
    TOML_ENDING_NOT_SMALL,
    stop,
)
from f13_support import pristine, shop_faults
from f15_support import Watched, fresh
from f16_stand_in import PY, StandIn, new_stand_in
from f16_support import (
    NOTE,
    Change,
    editor_v,
    guard,  # noqa: F401 - the fixture that ``pytestmark`` applies
    new_context,
    only_rice,
    renamed,
    run_edit,
    text_of,
    use,
    with_stand_in,
)
from f16_texts import not_a_recipe_id, result, unknown_id
from recipe_menu.app import Arguments, UsageError
from recipe_menu.commands.edit import EDIT_COMMAND
from recipe_menu.datafile import DataFolder
from recipe_menu.lang import Lang
from recipe_menu.settings import Settings

pytestmark = pytest.mark.usefixtures("guard")

BAD_IDS = [
    "Mapo",
    "../rice",
    "",
    "con",
    "nul",
    "lpt9",
    "rice.toml",
    "tomato egg",
    "tomato_egg",
    "Tomato-Egg",
    "-tomato",
    "a/b",
    "a\\b",
    "番茄炒蛋",
    "ｔomato-egg",
    "tomato-egg\u200b",
]
TOMATO = "tomato-egg"
UNKNOWN_ZH = ("--lang", "zh")


def _check_raises(tmp_path: Path, stand_in: StandIn) -> None:
    """Line 1: ``run`` raises ``UsageError`` before it lists or reads anything."""
    missing = DataFolder(tmp_path / "missing")
    settings = Settings(editor=(PY, str(stand_in.script)))
    for value in BAD_IDS:
        watched = Watched()
        context, out, err = new_context(Lang.EN, missing, settings, input=watched)
        with shop_faults(tmp_path) as state, pytest.raises(UsageError) as caught:
            EDIT_COMMAND.run(context, Arguments((value,)))
        error = caught.value
        assert error.text(Lang.EN) == not_a_recipe_id(value)[0], value
        assert error.text(Lang.ZH) == not_a_recipe_id(value)[1], value
        assert error.hint is None, value
        assert error.values == (("id", value),), value
        assert (text_of(out), text_of(err)) == ("", ""), value
        assert (state.calls, state.listings) == ([], []), value
    assert stand_in.take() == []


def test_f16_t10_an_id_that_breaks_the_rule_is_a_usage_error_before_anything_is_read(
    example_folder: DataFolder, tmp_path: Path
) -> None:
    """Sixteen values at ``run``, and six command lines at ``main`` that give exit code 2."""
    home = make_home(tmp_path)
    stand_in = new_stand_in(tmp_path, "direct", NOTE)
    _check_raises(tmp_path, stand_in)
    editing = new_stand_in(tmp_path, "main", NOTE)
    use(editing)(example_folder.root)
    for value in ("Mapo", "../rice", "", "con", "Tomato-Egg"):
        wanted = result(2, err=[not_a_recipe_id(value)[0]])
        assert run_edit(home, example_folder, value) == wanted, value
    zh = run_edit(home, example_folder, "Tomato-Egg", *UNKNOWN_ZH)
    assert zh == result(2, err=[not_a_recipe_id("Tomato-Egg")[1]])
    assert editing.take() == []


def _new_with_note(
    source: DataFolder, tmp_path: Path, name: str, *changes: Change
) -> tuple[DataFolder, StandIn]:
    """Makes a new example with the stand-in that has the action ``note``."""
    return with_stand_in(source, tmp_path, name, NOTE, changes=changes)


def test_f16_t11_an_id_that_no_file_has_gives_the_unknown_id_line_before_anything_else(
    example_folder: DataFolder, tmp_path: Path
) -> None:
    """Seven lines: the unknown ID with a good editor, no editor, a bad catalog, and one file."""
    home = make_home(tmp_path)
    source = pristine(example_folder, tmp_path)
    editing = new_stand_in(tmp_path, "example", NOTE)
    use(editing)(example_folder.root)
    for value, argv in (
        ("mapo", ()),
        ("mapo", UNKNOWN_ZH),
        ("garlic-broccoli", ()),
        ("tomato-eg", ()),
    ):
        got = run_edit(home, example_folder, value, *argv)
        zh = bool(argv)
        assert got == result(1, err=[unknown_id(value)[1 if zh else 0]]), (value, argv)
    assert editing.take() == []
    no_editor = fresh(source, tmp_path, "no-editor", editor_v('"no-such-editor-f16"'))
    assert run_edit(home, no_editor, "mapo") == result(1, err=[unknown_id("mapo")[0]])
    braced, brace_stand_in = _new_with_note(source, tmp_path, "brace", catalog_brace)
    assert run_edit(home, braced, "mapo") == result(1, err=[unknown_id("mapo")[0]])
    one, one_stand_in = _new_with_note(source, tmp_path, "one", only_rice)
    assert run_edit(home, one, "mapo-tofu") == result(1, err=[unknown_id("mapo-tofu")[0]])
    assert brace_stand_in.take() == [] == one_stand_in.take()


E_TOMATO_UPPER = Prob("recipes/Tomato-Egg.toml", None, NOT_A_RECIPE_ID_FILE)
E_TOMATO_TOML = Prob("recipes/tomato-egg.TOML", None, TOML_ENDING_NOT_SMALL)
STOPS: list[tuple[tuple[Change, ...], Prob]] = [
    ((no_recipes_folder,), E_NO_RECIPES),
    ((recipes_as_file,), E_RECIPES_FILE),
    ((rice_bowl,), E_RICE_BOWL),
    ((capital_rice,), E_CAPITAL),
    ((renamed("Tomato-Egg.toml"),), E_TOMATO_UPPER),
    ((renamed("tomato-egg.TOML"),), E_TOMATO_TOML),
]


def test_f16_t12_the_first_error_of_the_listing_stops_edit_before_the_id_is_compared(
    example_folder: DataFolder, tmp_path: Path
) -> None:
    """Nine lines: each error of the listing stops with three lines and starts no editor."""
    home = make_home(tmp_path)
    source = pristine(example_folder, tmp_path)
    for index, (changes, problem) in enumerate(STOPS):
        folder, stand_in = _new_with_note(source, tmp_path, f"line-{index}", *changes)
        assert run_edit(home, folder, TOMATO) == stop(problem), index
        assert stand_in.take() == [], index
        assert_among_check(home, folder.root, problem)
    kept, kept_stand_in = _new_with_note(source, tmp_path, "kept", renamed("Tomato-Egg.toml"))
    before = (kept.root / "recipes" / "Tomato-Egg.toml").read_bytes()
    assert run_edit(home, kept, TOMATO) == stop(E_TOMATO_UPPER)
    assert (kept.root / "recipes" / "Tomato-Egg.toml").read_bytes() == before
    assert kept_stand_in.take() == []
    assert_among_check(home, kept.root, E_TOMATO_UPPER)
    bowl, bowl_stand_in = _new_with_note(source, tmp_path, "bowl", rice_bowl)
    assert run_edit(home, bowl, "mapo") == stop(E_RICE_BOWL)
    no_editor = fresh(
        source, tmp_path, "bowl-no-editor", rice_bowl, editor_v('"no-such-editor-f16"')
    )
    assert run_edit(home, no_editor, TOMATO) == stop(E_RICE_BOWL)
    for index in (2, 4):
        changes, problem = STOPS[index]
        zh_folder, zh_stand_in = _new_with_note(source, tmp_path, f"zh-{index}", *changes)
        assert run_edit(home, zh_folder, TOMATO, *UNKNOWN_ZH) == stop(problem, Lang.ZH)
        assert zh_stand_in.take() == []
    assert bowl_stand_in.take() == []
