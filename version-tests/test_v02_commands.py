"""The help and the data folder, the files of each command, and the size: v0.2-S14 to v0.2-S16."""

from pathlib import Path

from pt01_folder import make_pt01
from support import Snapshot, World, check_result, snapshot
from support_v02 import StandIn, answers, menu_dishes, use_stand_in
from support_v02 import run as run_with
from texts_start import NO_FOLDER_EN
from texts_v02 import (
    ADD_ZH,
    ANSWERS_ZH,
    CHECK_PT01_PLUS,
    EDIT_NO_CHANGE,
    EDIT_NO_CHANGE_1000,
    HELP_V02_EN,
    HELP_V02_ZH,
)


def changed_folders(before: Snapshot, after: Snapshot) -> set[Path]:
    """Gives the folders whose modification time differs between two snapshots."""
    return {p for p in before.folders if after.folders[p] != before.folders[p]}


def test_v0_2_s14_the_help_the_version_and_a_missing_data_folder(world: World) -> None:
    """v0.2-S14: the help lists the new commands, and a missing folder stops them."""
    check_result(world, world.run("--help"), 0, HELP_V02_EN)
    assert len(HELP_V02_EN) == 24
    check_result(world, world.run("--help", "--lang", "zh"), 0, HELP_V02_ZH)
    check_result(world, world.run("--version"), 0, ["recipe-menu 0.2.0"])
    before_commands = snapshot(world.home, world.work)
    check_result(world, world.run("menu", "suggest", "2026-W48"), 1, NO_FOLDER_EN)
    check_result(world, run_with(world, "add"), 1, NO_FOLDER_EN)
    stand_in = StandIn(world.root / "stand-in")
    check_result(world, run_with(world, "edit", "tomato-egg", stand_in=stand_in), 1, NO_FOLDER_EN)
    assert stand_in.runs() == []
    assert not world.data.exists()
    assert snapshot(world.home, world.work) == before_commands


def test_v0_2_s15_each_v02_command_changes_only_its_own_file(world: World) -> None:
    """v0.2-S15: each command changes only its own file."""
    world.copy_example()
    stand_in = use_stand_in(world)
    assert world.run("menu", "new", "2026-W48").code == 0
    menu = world.data / "menus" / "2026-W48.toml"

    before = snapshot(world.home, world.work)
    suggest = world.run("menu", "suggest", "2026-W48")
    assert (suggest.code, suggest.err) == (0, "")
    after = snapshot(world.home, world.work)
    assert set(after.files) == set(before.files)
    assert {p for p in before.files if after.files[p] != before.files[p]} == {menu}
    assert set(after.folders) == set(before.folders)
    assert changed_folders(before, after) == {menu.parent}

    before = after
    added = run_with(world, "add", "--lang", "zh", stdin=answers(ANSWERS_ZH))
    check_result(world, added, 0, ADD_ZH)
    after = snapshot(world.home, world.work)
    new_recipe = world.data / "recipes" / "garlic-broccoli.toml"
    assert set(after.files) - set(before.files) == {new_recipe}
    assert set(before.files) <= set(after.files)
    assert all(after.files[p] == before.files[p] for p in before.files)
    assert set(after.folders) == set(before.folders)
    assert changed_folders(before, after) == {new_recipe.parent}

    before = after
    stand_in.will_not_change()
    edited = run_with(world, "edit", "tomato-egg", stand_in=stand_in)
    check_result(world, edited, 0, EDIT_NO_CHANGE, report=True)
    assert snapshot(world.home, world.work) == before


def test_v0_2_s16_the_commands_work_with_1000_recipes(world: World) -> None:
    """v0.2-S16: the new commands work on the PT01 folder."""
    make_pt01(world.data)
    stand_in = use_stand_in(world)
    assert world.run("menu", "new", "2026-W53").code == 0
    suggested = world.run("menu", "suggest", "2026-W53")
    assert (suggested.code, suggested.err) == (0, "")
    dishes = menu_dishes(world.data / "menus" / "2026-W53.toml")
    assert len(dishes) == 21
    assert all(len(ids) == 1 for ids in dishes.values())
    assert len({ids[0] for ids in dishes.values()}) == 21
    size_check = [
        "size-check",
        "规模检查",
        "Size check",
        "",
        "quick",
        "食材300 100 g",
        "食材150 适量",
        "",
        "检查规模。",
        "",
        "Check the size.",
        "",
    ]
    added = run_with(world, "add", stdin=answers(size_check))
    assert (added.code, added.err) == (0, "")
    saved = world.data / "recipes" / "size-check.toml"
    assert saved.is_file()
    last = f"Saved {saved}. The check found no problems."
    assert added.out.split("\n")[-2] == last
    stand_in.will_not_change()
    edited = run_with(world, "edit", "recipe-1000", stand_in=stand_in)
    check_result(world, edited, 0, EDIT_NO_CHANGE_1000, report=True)
    check_result(world, world.run("check"), 0, CHECK_PT01_PLUS, report=True)
