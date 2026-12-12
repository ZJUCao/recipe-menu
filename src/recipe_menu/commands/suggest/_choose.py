"""The random choice of ``menu suggest``: the draw, and the dishes of each empty meal."""

from dataclasses import dataclass

from recipe_menu.app import Context
from recipe_menu.commands.suggest._recent import Groups
from recipe_menu.menus import Day, IsoWeek, MealSlot
from recipe_menu.settings import Meal


@dataclass(frozen=True, slots=True)
class Fill:
    """The dishes that one empty meal gets.

    Attributes:
        day: The day of the meal.
        meal: The meal.
        ids: The recipe IDs of its dishes, in the order of the draw.
    """

    day: Day
    meal: Meal
    ids: tuple[str, ...]


def draw(context: Context, groups: Groups, empties: tuple[MealSlot, ...]) -> list[str]:
    """Draws the recipes for all the empty meals, the other recipes first.

    It calls ``context.random.sample`` once for the other recipes. While fewer recipes than the
    meals need are drawn, it calls it once more for each group of left-out recipes that is not
    empty, from the earliest week.

    Args:
        context: The settings and the random generator.
        groups: The candidates that can be chosen.
        empties: The empty meals.

    Returns:
        ``min(need, number of candidates)`` different IDs, where ``need`` is the sum of
        ``dishes_for`` over the empty meals: first the other recipes, then those of each group.
    """
    need = sum(context.settings.dishes_for(slot.meal) for slot in empties)
    other = list(groups.other)
    chosen = context.random.sample(other, min(need, len(other)))
    for _, ids in groups.later:
        if len(chosen) >= need:
            break
        chosen += context.random.sample(list(ids), min(need - len(chosen), len(ids)))
    return chosen


def distribute(context: Context, empties: tuple[MealSlot, ...], chosen: list[str]) -> list[Fill]:
    """Gives the chosen recipes to the empty meals in their order.

    A meal takes ``dishes_for(meal)`` recipes from the front of what is left when that many are
    left. Otherwise it stays empty, and the next meals go on.

    Args:
        context: The settings.
        empties: The empty meals, in the order of the week.
        chosen: The drawn IDs.

    Returns:
        One ``Fill`` for each empty meal that got its dishes, in the order of the meals.
    """
    fills: list[Fill] = []
    used = 0
    for slot in empties:
        count = context.settings.dishes_for(slot.meal)
        if used + count <= len(chosen):
            fills.append(Fill(slot.day, slot.meal, tuple(chosen[used : used + count])))
            used += count
    return fills


def after_all(groups: Groups, fills: list[Fill]) -> tuple[int, tuple[IsoWeek, ...]]:
    """Finds the meals that got a left-out recipe, and the weeks that those recipes come from.

    Args:
        groups: The candidates that could be chosen.
        fills: The meals that got dishes.

    Returns:
        The number of meals that got at least one left-out recipe, and the weeks of the groups of
        the recipes in the meals, from the earliest to the latest.
    """
    week_of = {recipe_id: week for week, ids in groups.later for recipe_id in ids}
    meals = sum(any(recipe_id in week_of for recipe_id in fill.ids) for fill in fills)
    used = {week_of[recipe_id] for fill in fills for recipe_id in fill.ids if recipe_id in week_of}
    return meals, tuple(week for week, _ in groups.later if week in used)
