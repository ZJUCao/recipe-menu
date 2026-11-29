"""Flow `add` (F15): v0.2-S09 to v0.2-S11."""

from support import World, cells, check_result, file_bytes, snapshot
from support_v02 import answers
from support_v02 import run as run_with
from texts_v02 import (
    ADD_EMPTY_ZH,
    ADD_EN,
    ADD_EXISTS,
    ADD_ZH,
    ANSWERS_EN,
    ANSWERS_ZH,
    CHECK_FIXED_8,
    GARLIC_BROCCOLI_FILE,
    GARLIC_STEPS_EN,
    GARLIC_STEPS_ZH,
)


def test_v0_2_s09_add_a_recipe_in_chinese_with_one_wrong_answer(world: World) -> None:
    """v0.2-S09: `add --lang zh` saves the recipe, and `show`, `list`, and `check` read it."""
    world.copy_example()
    before = snapshot(world.home, world.work)
    result = run_with(world, "add", "--lang", "zh", stdin=answers(ANSWERS_ZH))
    check_result(world, result, 0, ADD_ZH)
    saved = world.data / "recipes" / "garlic-broccoli.toml"
    assert saved.read_bytes() == file_bytes(GARLIC_BROCCOLI_FILE)
    after = snapshot(world.home, world.work)
    assert set(after.files) - set(before.files) == {saved}
    assert all(after.files[path] == before.files[path] for path in before.files)
    shown = world.run("show", "garlic-broccoli")
    assert (shown.code, shown.err) == (0, "")
    lines = shown.out.split("\n")
    assert lines[:2] == ["Garlic broccoli  蒜蓉西兰花", "Servings: 2   Tags: quick, vegetarian"]
    start = lines.index("Ingredients") + 1
    assert [cells(line) for line in lines[start : start + 4]] == [
        ["Broccoli", "300 g"],
        ["Garlic", "4 cloves"],
        ["Cooking oil", "1 tbsp"],
        ["Salt", "to taste"],
    ]
    steps = lines.index("Steps") + 1
    assert lines[steps : steps + 3] == list(GARLIC_STEPS_EN)
    chinese = world.run("show", "garlic-broccoli", "--lang", "zh")
    assert (chinese.code, chinese.err) == (0, "")
    zh_lines = chinese.out.split("\n")
    zh_start = next(i for i, line in enumerate(zh_lines) if line == GARLIC_STEPS_ZH[0])
    assert zh_lines[zh_start : zh_start + 3] == list(GARLIC_STEPS_ZH)
    listed = world.run("list")
    assert (listed.code, listed.err) == (0, "")
    rows = listed.out.split("\n")
    wings = next(i for i, row in enumerate(rows) if row.startswith("cola-wings"))
    assert rows[wings + 1].startswith("garlic-broccoli")
    assert rows[-3:] == ["", "8 recipes.", ""]
    check_result(world, world.run("check"), 0, CHECK_FIXED_8, report=True)


def test_v0_2_s10_add_asks_again_after_each_wrong_answer_in_english(world: World) -> None:
    """v0.2-S10: each wrong answer gets one message, and the recipe is saved with what was right."""
    world.copy_example()
    result = run_with(world, "add", stdin=answers(ANSWERS_EN))
    check_result(world, result, 0, ADD_EN)
    saved = world.data / "recipes" / "egg-fried-rice.toml"
    lines = saved.read_bytes().decode("utf-8").split("\n")
    assert '  { item = "Cooking oil", amount = "2 tbsp" },' in lines
    assert '  { item = "Salt", amount = "to taste" },' in lines
    shown = world.run("show", "egg-fried-rice")
    assert (shown.code, shown.err) == (0, "")
    out = shown.out.split("\n")
    assert out[:2] == ["Egg fried rice  蛋炒饭", "Servings: 3   Tags: quick, staple"]
    start = out.index("Ingredients") + 1
    assert [cells(line) for line in out[start : start + 5]] == [
        ["Rice", "300 g"],
        ["Egg", "3 pieces"],
        ["Scallion", "1 stalk"],
        ["Salt", "to taste"],
        ["Cooking oil", "2 tbsp"],
    ]


def test_v0_2_s11_an_id_that_exists_and_an_empty_first_answer(world: World) -> None:
    """v0.2-S11: `add` ends at an empty first answer, and it changes no file."""
    world.copy_example()
    before = snapshot(world.home, world.work)
    check_result(world, run_with(world, "add", stdin=answers(["tomato-egg", ""])), 0, ADD_EXISTS)
    zh = run_with(world, "add", "--lang", "zh", stdin=answers([""]))
    check_result(world, zh, 0, ADD_EMPTY_ZH)
    assert snapshot(world.home, world.work).files == before.files
