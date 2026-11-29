"""Flow `edit` (F16): v0.2-S12 and v0.2-S13."""

from support import World, check_result, snapshot
from support_v02 import run as run_with
from support_v02 import use_stand_in
from texts_start import CHECK_FIXED
from texts_v02 import EDIT_BROKEN, EDIT_CLEAN_ZH, EDIT_MISTAKE, EDIT_NO_ID, EDIT_UNKNOWN


def test_v0_2_s12_an_edit_that_leaves_a_mistake_then_a_clean_edit_in_chinese(world: World) -> None:
    """v0.2-S12: `edit` waits for the editor, checks the recipe, and exits with 1 or 0."""
    world.copy_example()
    stand_in = use_stand_in(world)
    recipe = str(world.data / "recipes" / "mapo-tofu.toml")
    stand_in.will_change('"郫县豆瓣酱"', '"豆瓣酱"')
    first = run_with(world, "edit", "mapo-tofu", stand_in=stand_in)
    check_result(world, first, 1, EDIT_MISTAKE, report=True)
    assert [run[-1] for run in stand_in.runs()] == [recipe]
    stand_in.will_change('"豆瓣酱"', '"郫县豆瓣酱"')
    second = run_with(world, "edit", "mapo-tofu", "--lang", "zh", stand_in=stand_in)
    check_result(world, second, 0, EDIT_CLEAN_ZH, report=True)
    assert [run[-1] for run in stand_in.runs()] == [recipe, recipe]
    check_result(world, world.run("check"), 0, CHECK_FIXED, report=True)


def test_v0_2_s13_an_unknown_id_a_missing_id_and_an_edit_that_breaks_the_file(world: World) -> None:
    """v0.2-S13: a bad ID stops `edit`, and a broken file is reported."""
    world.copy_example()
    stand_in = use_stand_in(world)
    before = snapshot(world.home, world.work)
    check_result(world, run_with(world, "edit", "mapo", stand_in=stand_in), 1, EDIT_UNKNOWN)
    check_result(world, run_with(world, "edit", stand_in=stand_in), 2, EDIT_NO_ID)
    assert stand_in.runs() == []
    assert snapshot(world.home, world.work) == before
    stand_in.will_change('"快手", "家常"', '"快手" "家常"')
    broken = run_with(world, "edit", "tomato-egg", stand_in=stand_in)
    check_result(world, broken, 1, EDIT_BROKEN, report=True)
    assert len(stand_in.runs()) == 1
