"""Flow `menu suggest` (F14): v0.2-S01 to v0.2-S08."""

from pathlib import Path

from support import World, cells, change, check_result, on_one_day, read, snapshot
from support_v02 import (
    DAYS,
    empty_meal,
    make_suggest_folder,
    menu_dishes,
    recipe_ids,
    recipes_with_tag,
    without_dishes,
)
from texts_find import TAG_BREAKFAST
from texts_plan import MENU_MISTAKE, NO_MENU, NOT_A_WEEK
from texts_v02 import (
    CHECK_FIXED_40,
    MENU_NEW_W48,
    SUGGEST_FIRST_THREE_MEALS,
    SUGGEST_FULL,
    SUGGEST_PART,
    SUGGEST_QUICK,
    SUGGEST_SPICY,
    SUGGEST_SWAP_ZH,
)

EM_DASH = "—"
MENU_48 = "menus/2026-W48.toml"


def fill_week_with_quick(world: World) -> str:
    """Runs steps 1 and 2 of v0.2-S01 and gives the text of the new menu file before the fill."""
    check_result(world, world.run("menu", "new", "2026-W48"), 0, MENU_NEW_W48)
    menu = world.data / MENU_48
    new_text = read(menu)
    check_result(
        world, world.run("menu", "suggest", "2026-W48", "--tag", "quick"), 0, SUGGEST_QUICK
    )
    return new_text


def assert_quick_week(world: World, new_text: str) -> None:
    """Checks that each of the 14 meals holds 1 dish with the tag quick, and none comes twice.

    It also checks that the rest of the file stays as ``menu new`` wrote it.
    """
    menu = world.data / MENU_48
    dishes = menu_dishes(menu)
    assert len(dishes) == 14
    assert all(len(ids) == 1 for ids in dishes.values())
    chosen = [ids[0] for ids in dishes.values()]
    assert len(set(chosen)) == 14
    assert set(chosen) <= recipes_with_tag(world.data, "快手")
    assert without_dishes(read(menu)) == new_text


def test_v0_2_s01_fill_an_empty_week_with_quick_recipes(world: World) -> None:
    """v0.2-S01: `menu suggest --tag quick` fills the 14 meals."""
    make_suggest_folder(world)
    assert len(recipes_with_tag(world.data, "快手")) == 16
    new_text = fill_week_with_quick(world)
    assert_quick_week(world, new_text)
    shown = world.run("menu", "show", "2026-W48")
    assert (shown.code, shown.err) == (0, "")
    assert EM_DASH not in shown.out
    assert shown.out.split("\n")[-3:] == ["", "14 meals, 14 dishes. ×n: servings.", ""]
    check_result(world, world.run("check"), 0, CHECK_FIXED_40, report=True)


def test_v0_2_s02_the_choice_is_random_and_tag_takes_either_language(tmp_path: Path) -> None:
    """v0.2-S02: `--tag` in English and in Chinese prints the same, and the two weeks differ."""
    weeks = []
    for name, tag in (("a", "quick"), ("b", "快手")):
        world = World(tmp_path / name)
        make_suggest_folder(world)
        check_result(world, world.run("menu", "new", "2026-W48"), 0, MENU_NEW_W48)
        check_result(
            world, world.run("menu", "suggest", "2026-W48", "--tag", tag), 0, SUGGEST_QUICK
        )
        dishes = menu_dishes(world.data / MENU_48)
        chosen = list(dishes.values())
        assert all(len(ids) == 1 for ids in chosen)
        flat = [ids[0] for ids in chosen]
        assert len(set(flat)) == 14
        assert set(flat) <= recipes_with_tag(world.data, "快手")
        weeks.append(dishes)
    assert weeks[0] != weeks[1]


def test_v0_2_s03_swap_one_dish(world: World) -> None:
    """v0.2-S03: an emptied meal gets a new dish, and a full week changes nothing."""
    make_suggest_folder(world)
    fill_week_with_quick(world)
    menu = world.data / MENU_48
    empty_meal(menu, "wednesday", "dinner")
    before_text = read(menu)
    before = menu_dishes(menu)
    check_result(
        world, world.run("menu", "suggest", "2026-W48", "--lang", "zh"), 0, SUGGEST_SWAP_ZH
    )
    after = menu_dishes(menu)
    assert after.keys() == before.keys()
    others = [key for key in before if key != ("wednesday", "dinner")]
    assert len(others) == 13
    assert all(after[key] == before[key] for key in others)
    new = after[("wednesday", "dinner")]
    assert len(new) == 1
    assert new[0] in recipe_ids(world.data)
    assert new[0] not in {ids[0] for key, ids in after.items() if key != ("wednesday", "dinner")}
    assert without_dishes(read(menu)) == without_dishes(before_text)
    assert read(menu).replace(f'dinner = ["{new[0]}"]', "dinner = []", 1) == before_text
    frozen = snapshot(menu)
    check_result(world, world.run("menu", "suggest", "2026-W48"), 0, SUGGEST_FULL)
    assert snapshot(menu) == frozen


def test_v0_2_s04_too_few_recipes_have_the_tag(world: World) -> None:
    """v0.2-S04: 3 spicy recipes fill the first 3 meals, and the other 11 stay empty."""
    make_suggest_folder(world)
    check_result(
        world,
        world.run("menu", "new", "2026-W49"),
        0,
        [
            "Created <data>\\menus\\2026-W49.toml for 30 November to 6 December 2026:",
            "7 days with lunch and dinner, all empty.",
            'Add recipe IDs to the meals, then run "recipe-menu check".',
        ],
    )
    menu = world.data / "menus" / "2026-W49.toml"
    new_text = read(menu)
    check_result(
        world, world.run("menu", "suggest", "2026-W49", "--tag", "spicy"), 0, SUGGEST_SPICY
    )
    dishes = menu_dishes(menu)
    filled = [key for key, ids in dishes.items() if ids]
    assert filled == [("monday", "lunch"), ("monday", "dinner"), ("tuesday", "lunch")]
    assert all(len(dishes[key]) == 1 for key in filled)
    chosen = {dishes[key][0] for key in filled}
    assert chosen == recipes_with_tag(world.data, "辣")
    assert len(chosen) == 3
    assert without_dishes(read(menu)) == new_text


def test_v0_2_s05_a_week_filled_in_part_keeps_your_dishes(world: World) -> None:
    """v0.2-S05: the last recipe goes to Monday lunch, and the 9 other empty meals stay empty."""
    world.copy_example()
    menu = world.data / "menus" / "2026-W47.toml"
    before_text = read(menu)
    check_result(world, world.run("menu", "suggest", "2026-W47"), 0, SUGGEST_PART)
    expected = before_text.replace("lunch = []", 'lunch = ["red-braised-pork"]', 1)
    assert read(menu) == expected
    shown = world.run("menu", "show", "2026-W47")
    assert (shown.code, shown.err) == (0, "")
    lines = shown.out.split("\n")
    monday = next(line for line in lines if line.startswith("Mon 16 Nov"))
    assert cells(monday)[1] == "Red-braised pork belly ×2"
    assert lines[-3:] == ["", "5 meals, 10 dishes. ×n: servings.", ""]


def test_v0_2_s06_dishes_per_meal_and_the_shopping_list(world: World) -> None:
    """v0.2-S06: 3 meals a day with 2 dinner dishes give 28 dishes, a table, and a shopping list."""
    make_suggest_folder(world)
    settings = world.data / "settings.toml"
    change(settings, '["lunch", "dinner"]', '["breakfast", "lunch", "dinner"]')
    settings.write_bytes((read(settings) + "dishes = { dinner = 2 }\n").encode("utf-8"))
    new = world.run("menu", "new", "2026-W48")
    assert (new.code, new.err) == (0, "")
    check_result(world, world.run("menu", "suggest", "2026-W48"), 0, SUGGEST_FIRST_THREE_MEALS)
    dishes = menu_dishes(world.data / MENU_48)
    assert len(dishes) == 21
    for (_, meal), ids in dishes.items():
        assert len(ids) == (2 if meal == "dinner" else 1)
    flat = [recipe for ids in dishes.values() for recipe in ids]
    assert len(flat) == 28
    assert len(set(flat)) == 28
    shown = world.run("menu", "show", "2026-W48")
    assert (shown.code, shown.err) == (0, "")
    lines = shown.out.split("\n")
    assert cells(lines[2]) == ["Day", "Breakfast", "Lunch", "Dinner"]
    assert lines[-3:] == ["", "21 meals, 28 dishes. ×n: servings.", ""]
    check_result(world, world.run("check"), 0, CHECK_FIXED_40, report=True)
    shopped = world.run("shop", "2026-W48")
    assert (shopped.code, shopped.err) == (0, "")
    first = "Shopping list for 2026-W48, 23 to 29 November 2026: 21 meals, 28 dishes"
    assert shopped.out.startswith(first)
    assert (world.data / "shopping" / "2026-W48.md").is_file()


def test_v0_2_s07_this_and_next_follow_the_pcs_date(tmp_path: Path) -> None:
    """v0.2-S07: `menu suggest next` fills 7 meals, and `this` has no menu."""
    on_one_day(tmp_path, steps_of_s07)


def steps_of_s07(world: World, this_week: str, next_week: str) -> None:
    """Runs the steps of v0.2-S07 for the weeks ``<T>`` and ``<N>``."""
    world.copy_example()
    world.clear_menus()
    new = world.run("menu", "new", "next")
    assert (new.code, new.err) == (0, ""), new
    filled = [
        f"Filled 7 of 14 empty meals of {next_week}.",
        "7 meals stay empty: no other recipe is left.",
    ]
    check_result(world, world.run("menu", "suggest", "next"), 0, filled)
    dishes = menu_dishes(world.data / "menus" / f"{next_week}.toml")
    first_seven = [(day, meal) for day in DAYS for meal in ("lunch", "dinner")][:7]
    assert first_seven[-1] == ("thursday", "lunch")
    assert all(len(dishes[key]) == 1 for key in first_seven)
    assert {dishes[key][0] for key in first_seven} == recipe_ids(world.data)
    assert all(dishes[key] == [] for key in dishes if key not in first_seven)
    missing = (
        f'There is no menu for {this_week}. Run "recipe-menu menu new {this_week}" to create it.'
    )
    check_result(world, world.run("menu", "suggest"), 1, [missing])
    assert [path.name for path in (world.data / "menus").iterdir()] == [f"{next_week}.toml"]


def test_v0_2_s08_a_mistake_stops_menu_suggest_and_changes_no_file(world: World) -> None:
    """v0.2-S08: four mistakes stop `menu suggest`, and no file changes."""
    world.copy_example()
    before = snapshot(world.home, world.work)
    check_result(world, world.run("menu", "suggest", "2026-W99"), 2, NOT_A_WEEK)
    check_result(world, world.run("menu", "suggest", "2026-W48"), 1, NO_MENU)
    tag = world.run("menu", "suggest", "2026-W47", "--tag", "breakfast")
    check_result(world, tag, 1, TAG_BREAKFAST)
    assert snapshot(world.home, world.work).files == before.files
    menu = world.data / "menus" / "2026-W47.toml"
    change(menu, '"tomato-egg"', '"tomato-eggs"')
    changed = snapshot(world.home, world.work)
    assert {path for path in before.files if changed.files[path] != before.files[path]} == {menu}
    assert set(changed.files) == set(before.files)
    check_result(world, world.run("menu", "suggest", "2026-W47"), 1, MENU_MISTAKE)
    assert snapshot(world.home, world.work).files == changed.files
