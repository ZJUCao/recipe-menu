"""Tests of F18 for ``ShoppingList.weeks`` and ``build_weeks_shopping_list`` (T01, T04)."""

import copy
import dataclasses
from pathlib import Path
from typing import NamedTuple

import pytest

from f12_support import (
    code_catalog,
    code_pantry,
    expected_w47,
    find,
    lines_of,
    menu_of,
    recipes_of,
)
from f18_support import egg_week, two_weeks
from recipe_menu.catalog import Catalog, Ingredient, Pantry, read_catalog, read_pantry
from recipe_menu.datafile import DataFolder
from recipe_menu.lang import BiText, Lang
from recipe_menu.menus import IsoWeek, WeekMenu, read_week_menu
from recipe_menu.recipes import Recipe, list_recipe_ids, read_recipe
from recipe_menu.settings import Settings
from recipe_menu.shopping import ShoppingList, build_shopping_list, build_weeks_shopping_list

EN, ZH = Lang.EN, Lang.ZH
W46, W47, W48, W49 = (IsoWeek(2026, number) for number in range(46, 50))


def test_f18_t01_shopping_list_has_the_field_weeks_with_its_checks() -> None:
    """The example of 3.1, the six fields, the default, and each wrong value."""
    one = ShoppingList(W47, 0, 0, (), ())
    assert one.weeks == (W47,)
    assert one == ShoppingList(W47, 0, 0, (), (), (W47,))
    assert hash(one) == hash(ShoppingList(W47, 0, 0, (), (), (W47,)))
    several = ShoppingList(W46, 0, 0, (), (), (W46, W47, W49))
    assert several.week == W46
    assert several.weeks == (W46, W47, W49)
    assert several != ShoppingList(W46, 0, 0, (), ())
    with pytest.raises(ValueError):
        ShoppingList(W47, 0, 0, (), (), (W46, W47))
    with pytest.raises(ValueError):
        ShoppingList(W46, 0, 0, (), (), (W46, W49, W47))
    with pytest.raises(ValueError):
        ShoppingList(W46, 0, 0, (), (), (W46, W46))
    with pytest.raises(TypeError):
        ShoppingList(W46, 0, 0, (), (), [W46, W47])  # type: ignore[arg-type]
    with pytest.raises(TypeError):
        ShoppingList(W46, 0, 0, (), (), (W46, "2026-W47"))  # type: ignore[arg-type]

    fields = [field.name for field in dataclasses.fields(ShoppingList)]
    assert fields == ["week", "meal_count", "dish_count", "groups", "pantry_used", "weeks"]
    five = expected_w47(code_catalog())
    assert five.weeks == (W47,)
    assert five == expected_w47(code_catalog())
    two = ShoppingList(
        five.week, five.meal_count, five.dish_count, five.groups, five.pantry_used, (W47, W48)
    )
    assert two.weeks == (W47, W48)
    assert _five(two) == _five(five)
    assert two != five
    with pytest.raises(dataclasses.FrozenInstanceError):
        one.weeks = (W47, W48)  # type: ignore[misc]
    across = (IsoWeek(2026, 53), IsoWeek(2027, 1))
    assert ShoppingList(across[0], 0, 0, (), (), across).weeks == across


def _five(shopping: ShoppingList) -> tuple[object, ...]:
    """Gives the first five fields of a list."""
    return (
        shopping.week,
        shopping.meal_count,
        shopping.dish_count,
        shopping.groups,
        shopping.pantry_used,
    )


@pytest.mark.parametrize("weeks", [(W48,), (W47, W49, W48), (W47, W48, W48), (W46, W47)])
def test_f18_t01_weeks_that_break_the_order_or_the_first_week_raise_value_error(
    weeks: tuple[IsoWeek, ...],
) -> None:
    """A tuple that does not start with the week or does not strictly increase is refused."""
    with pytest.raises(ValueError):
        ShoppingList(W47, 0, 0, (), (), weeks)


@pytest.mark.parametrize("weeks", [[W47], (W47, "2026-W48"), (W47, None), "2026-W47"])
def test_f18_t01_weeks_of_another_type_raise_type_error(weeks: object) -> None:
    """A list, a text, or a tuple with an item that is not a week is refused."""
    with pytest.raises(TypeError):
        ShoppingList(W47, 0, 0, (), (), weeks)  # type: ignore[arg-type]


class _Read(NamedTuple):
    """The files of a folder as the readers give them."""

    catalog: Catalog
    pantry: Pantry
    recipes: dict[str, Recipe]
    menus: list[WeekMenu]


def _read(root: Path) -> _Read:
    """Reads the catalog, the pantry, the menus of 2026-W47 to 2026-W49, and every recipe."""
    folder = DataFolder(root)
    catalog, _ = read_catalog(folder)
    assert catalog is not None
    pantry, _ = read_pantry(folder, catalog)
    assert pantry is not None
    ids, _ = list_recipe_ids(folder)
    menus = []
    for week in (47, 48, 49):
        found, _ = read_week_menu(folder, IsoWeek(2026, week), Settings(), frozenset(ids))
        assert found is not None
        menus.append(found)
    recipes = {}
    for name in ids:
        found_recipe, _ = read_recipe(folder, catalog, name)
        assert found_recipe is not None
        recipes[name] = found_recipe
    return _Read(catalog, pantry, recipes, menus)


def test_f18_t04_the_example_of_the_design_with_the_files_of_the_two_week_folder(
    example_folder: DataFolder, tmp_path: Path
) -> None:
    """The example of 3.2: sums over two weeks, three weeks, a gap, and one week."""
    root = two_weeks(example_folder, tmp_path, "t04", egg_week)
    got = _read(root)
    catalog, pantry, recipes = got.catalog, got.pantry, got.recipes
    w47, w48, w49 = got.menus
    both = build_weeks_shopping_list((w47, w48), recipes, catalog, pantry)
    assert both.week == W47
    assert both.weeks == (W47, W48)
    assert (both.meal_count, both.dish_count) == (6, 14)
    vegetables = [line.amount_text(EN) for line in both.groups[0].lines]
    assert vegetables == ["900 g", "2 kg", "8 stalks", "9 slices", "14 cloves"]
    three = build_weeks_shopping_list((w47, w48, w49), recipes, catalog, pantry)
    assert (three.meal_count, three.dish_count) == (7, 15)
    assert three.groups[0].lines[0].amount_text(EN) == "1.2 kg"
    gap = build_weeks_shopping_list([w47, w49], recipes, catalog, pantry)
    assert gap.weeks == (W47, W49)
    assert (gap.meal_count, gap.dish_count) == (5, 10)
    one = build_weeks_shopping_list((w47,), recipes, catalog, pantry)
    assert one == build_shopping_list(w47, recipes, catalog, pantry)
    for wrong in ((), (w48, w47), (w47, w47)):
        with pytest.raises(ValueError):
            build_weeks_shopping_list(wrong, recipes, catalog, pantry)
    with pytest.raises(ValueError):
        build_weeks_shopping_list((w47, w48), {}, catalog, pantry)


def _amounts(shopping: ShoppingList, name: str, catalog: Catalog) -> tuple[str, str]:
    """Gives the English and the Chinese amount text of the line of an ingredient."""
    ingredient = find(catalog, name)
    (found,) = [line for line in lines_of(shopping) if line.ingredient == ingredient]
    return found.amount_text(EN), found.amount_text(ZH)


def test_f18_t04_sums_are_added_over_the_weeks_and_rounded_once() -> None:
    """Inputs 1 to 3: one line for an ingredient, amounts in the order of their first use."""
    catalog = code_catalog()
    pantry = code_pantry(catalog)
    recipes = recipes_of(
        catalog,
        "r1: 菜心 1.5 kg, 葱 5, 食用油 1 tbsp",
        "r2: 菜心 1 斤, 葱 1 把",
        "egg 3: 鸡蛋 1",
    )
    a = menu_of("monday lunch: r1 2", week=47)
    b = menu_of("friday dinner: r2 2", week=48)
    first = build_weeks_shopping_list((a, b), recipes, catalog, pantry)
    assert first.week == W47
    assert first.weeks == (W47, W48)
    assert (first.meal_count, first.dish_count) == (2, 2)
    assert _amounts(first, "菜心", catalog) == ("2 kg", "2 kg")
    assert _amounts(first, "葱", catalog) == ("5 stalks + 1 bunch", "5 根 + 1 把")
    assert first.pantry_used == (find(catalog, "食用油"),)
    a2 = menu_of("monday lunch: r2 2", week=47)
    b2 = menu_of("friday dinner: r1 2", week=48)
    second = build_weeks_shopping_list((a2, b2), recipes, catalog, pantry)
    assert _amounts(second, "菜心", catalog) == ("2 kg", "2 kg")
    assert _amounts(second, "葱", catalog) == ("1 bunch + 5 stalks", "1 把 + 5 根")
    e1 = menu_of("monday lunch: egg 1", week=47)
    e2 = menu_of("monday lunch: egg 1", week=48)
    eggs = build_weeks_shopping_list([e1, e2], recipes, catalog, pantry)
    assert _amounts(eggs, "鸡蛋", catalog) == ("1 piece", "1 个")
    alone = build_weeks_shopping_list((e1,), recipes, catalog, pantry)
    assert _amounts(alone, "鸡蛋", catalog) == ("1 piece", "1 个")


def test_f18_t04_menus_with_no_dish_one_menu_and_the_wrong_calls() -> None:
    """Inputs 4 to 7: an empty list with its weeks, one menu, and each error."""
    catalog = code_catalog()
    pantry = code_pantry(catalog)
    recipes = recipes_of(
        catalog,
        "r1: 菜心 1.5 kg, 葱 5, 食用油 1 tbsp",
        "r2: 菜心 1 斤, 葱 1 把",
        "egg 3: 鸡蛋 1",
    )
    empty = build_weeks_shopping_list(
        (menu_of(week=47), menu_of(week=49)), recipes, catalog, pantry
    )
    assert empty == ShoppingList(W47, 0, 0, (), (), (W47, W49))
    many = menu_of("monday lunch: r1 2, r2 3", "sunday dinner: egg 1", week=48)
    got = build_weeks_shopping_list((many,), recipes, catalog, pantry)
    assert got == build_shopping_list(many, recipes, catalog, pantry)
    assert got.weeks == (W48,)
    a = menu_of("monday lunch: r1 2", week=47)
    b = menu_of("friday dinner: r2 2", week=48)
    lard = Pantry(frozenset({Ingredient(BiText("Lard", "猪油"), find(catalog, "盐").category)}))
    wrong = [
        ((b, a), recipes, pantry),
        ((a, a), recipes, pantry),
        ((), recipes, pantry),
        ((a, b), {"r1": recipes["r1"]}, pantry),
        ((a, b), {**recipes, "r2": recipes["r1"]}, pantry),
        ((a, b), recipes, lard),
    ]
    for menus, mapping, kept in wrong:
        with pytest.raises(ValueError):
            build_weeks_shopping_list(menus, mapping, catalog, kept)


def test_f18_t04_the_arguments_stay_as_they_were() -> None:
    """Input 8: the menus, the recipes, and the pantry equal their copies after the call."""
    catalog = code_catalog()
    pantry = code_pantry(catalog)
    recipes = recipes_of(catalog, "r1: 菜心 1.5 kg, 葱 5, 食用油 1 tbsp", "r2: 菜心 1 斤, 葱 1 把")
    menus = (menu_of("monday lunch: r1 2", week=47), menu_of("friday dinner: r2 2", week=48))
    before = (copy.deepcopy(menus), copy.deepcopy(recipes), copy.deepcopy(pantry))
    result = build_weeks_shopping_list(menus, recipes, catalog, pantry)
    assert result.weeks == (W47, W48)
    assert (menus, recipes, pantry) == before
