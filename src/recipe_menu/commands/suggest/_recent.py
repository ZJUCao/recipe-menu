"""The recent weeks of ``menu suggest``: the counted weeks, their menus, and the groups to draw."""

from dataclasses import dataclass
from datetime import date, timedelta
from typing import cast

from recipe_menu.app import Context, first_error, stop_at_error
from recipe_menu.menus import IsoWeek, WeekMenu, read_week_menu

_DAYS_IN_WEEK = 7


@dataclass(frozen=True, slots=True)
class Groups:
    """The candidates of a draw, split into the other recipes and the left-out recipes.

    Attributes:
        other: The candidates that no counted menu names, in the order of the listing.
        later: One pair for each counted week whose group is not empty, from the earliest week to
            the latest. A pair holds the week and its left-out recipes, in the order of the
            listing. A recipe is in the group of the latest counted week that names it.
        named: Each counted week whose menu names at least one left-out recipe, from the earliest
            to the latest.
        left_out: The number of left-out recipes, each once.
    """

    other: tuple[str, ...]
    later: tuple[tuple[IsoWeek, tuple[str, ...]], ...]
    named: tuple[IsoWeek, ...]
    left_out: int


def counted_weeks(week: IsoWeek, recent_weeks: int) -> list[IsoWeek]:
    """Finds the weeks right before a week that count.

    Args:
        week: The week that ``menu suggest`` fills.
        recent_weeks: The number of weeks before it that count.

    Returns:
        The week of the Monday 1 to ``recent_weeks`` weeks before the Monday of ``week``, from
        the earliest to the latest. A week before 0001-W01 does not count, and no date before
        0001-01-01 is computed.
    """
    monday = week.dates[0]
    room = (monday - date.min).days // _DAYS_IN_WEEK
    return [
        IsoWeek.of(monday - timedelta(days=_DAYS_IN_WEEK * back))
        for back in range(min(recent_weeks, room), 0, -1)
    ]


def read_recent(
    context: Context, week: IsoWeek, listed: frozenset[IsoWeek], ids: tuple[str, ...]
) -> tuple[tuple[IsoWeek, frozenset[str]], ...] | int:
    """Reads the menu of each counted week that the listing holds, and stops at an error.

    Args:
        context: The language, the data folder, the settings, and the error stream.
        week: The week that ``menu suggest`` fills.
        listed: The weeks that the listing of ``menus/`` holds.
        ids: The recipe IDs, in the order of the listing.

    Returns:
        One pair for each counted week that has a menu, from the earliest to the latest: the week
        and the IDs that its dishes name. Or the exit code 1 after the first error of a menu.
    """
    known = frozenset(ids)
    recent: list[tuple[IsoWeek, frozenset[str]]] = []
    for earlier in counted_weeks(week, context.settings.recent_weeks):
        if earlier not in listed:
            continue
        menu, problems = read_week_menu(context.folder, earlier, context.settings, known)
        error = first_error(problems)
        if error is not None:
            return stop_at_error(context, error)
        # The menu is None only after an error.
        slots = cast(WeekMenu, menu).slots
        named = frozenset(dish.recipe_id for slot in slots for dish in slot.dishes)
        recent.append((earlier, named))
    return tuple(recent)


def split_groups(
    candidates: tuple[str, ...], recent: tuple[tuple[IsoWeek, frozenset[str]], ...]
) -> Groups:
    """Splits the candidates into the other recipes and the groups of the left-out recipes.

    Args:
        candidates: The IDs that can be chosen, in the order of the listing.
        recent: The counted weeks that have a menu, with the IDs of each, earliest first.

    Returns:
        The groups. A candidate that no counted menu names is in ``other``, and one that some
        menu names is in the group of the latest week that names it.
    """
    other: list[str] = []
    members: dict[IsoWeek, list[str]] = {earlier: [] for earlier, _ in recent}
    for recipe_id in candidates:
        holders = [earlier for earlier, named in recent if recipe_id in named]
        if holders:
            members[holders[-1]].append(recipe_id)
        else:
            other.append(recipe_id)
    later = tuple((earlier, tuple(ids)) for earlier, ids in members.items() if ids)
    wanted = frozenset(candidates)
    named = tuple(earlier for earlier, held in recent if held & wanted)
    left_out = sum(len(ids) for _, ids in later)
    return Groups(tuple(other), later, named, left_out)
