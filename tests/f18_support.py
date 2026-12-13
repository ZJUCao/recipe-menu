"""Helpers that the F18 tests share: the folders of the cases, the builders, and the calls.

The module makes the example folder with the menu of a second week, writes a menu file from a
mapping of days to dishes, and runs the command line on a date, also inside the fault harness. It
builds the expected shopping list of several weeks, its lines for the terminal, its file, and its
dates, as the design says and with no code of F18: it reads the menus with the readers of the
earlier features, puts every dish of the weeks into one meal of one menu, and gives that menu to
the list builder of one week, so the sums, the order, and the pantry follow the rules of one week.
It also gives the expected result of the PT01 run for two weeks and the records of the reads and
the writes of a run. Nothing here calls an interface of F18 when the module is imported, so the
test files import against the mock and against a broken implementation. The expected texts are in
a module of their own.
"""

from collections.abc import Callable, Mapping, Sequence
from datetime import date, timedelta
from pathlib import Path
from typing import NamedTuple

from f03_support import write
from f05_support import copy_example
from f05_texts import Result
from f08_support import Rule
from f09_support import made
from f11_support import on
from f12_support import read_week
from f13_support import READ_SETTINGS, shop_faults, shop_file, shop_lines, shop_list
from f18_texts import W48_MENU, and_text
from recipe_menu.datafile import DataFolder
from recipe_menu.lang import BiText, Lang
from recipe_menu.menus import IsoWeek, MealSlot, WeekMenu
from recipe_menu.shopping import ShoppingList, build_shopping_list

type Change = Callable[[Path], None]

# Tuesday 17 November 2026, in 2026-W47, as in the prototype of F18.
TUE = date(2026, 11, 17)
DAYS = ("monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday")
PANTRY_LINE_EN = "Not on the list, because they are in the pantry: "
LISTINGS = ["recipes", "menus"]
READ_SETTINGS_ONLY = [READ_SETTINGS]
READS_BEFORE_MENUS = [READ_SETTINGS, "read catalog.toml", "read pantry.toml"]
RECIPE_ORDER_47 = (
    "tomato-egg",
    "choy-sum",
    "rice",
    "mapo-tofu",
    "tomato-egg-noodles",
    "cola-wings",
)

_MONTHS = (
    "January",
    "February",
    "March",
    "April",
    "May",
    "June",
    "July",
    "August",
    "September",
    "October",
    "November",
    "December",
)

# ---------------------------------------------------------------- the folders of the cases


def iso(name: str) -> IsoWeek:
    """Gives the week that a name such as ``2026-W47`` writes, and fails for any other text."""
    week = IsoWeek.parse(name)
    assert week is not None, name
    return week


def menu(week: str, dinners: Mapping[str, Sequence[str]]) -> str:
    """Gives the text of a menu file for a week, with lunch and dinner for each of the seven days.

    Args:
        week: The week, such as ``2026-W49``.
        dinners: The recipe IDs of the dinner of each day that has any, by the name of the day.

    Returns:
        The line ``week``, and for each day from Monday an empty line, the day in brackets, an
        empty list of lunch, and the list of dinner as JSON. Each line ends with LF.
    """
    lines = [f'week = "{week}"']
    for day in DAYS:
        dishes = ", ".join(f'"{recipe}"' for recipe in dinners.get(day, ()))
        lines += ["", f"[{day}]", "lunch = []", f"dinner = [{dishes}]"]
    return "".join(f"{line}\n" for line in lines)


def week_as(week: str, dinners: Mapping[str, Sequence[str]]) -> Change:
    """Gives the change that writes the menu file of a week with the dinners of ``menu``."""
    return lambda root: write(root / "menus" / f"{week}.toml", menu(week, dinners))


def w48_written(root: Path) -> None:
    """Writes the menu of 2026-W48 of the prototype into a data folder."""
    write(root / "menus" / "2026-W48.toml", W48_MENU)


# The menu of 2026-W49 with one dish, the menu of the egg week of the v0.3 scenarios.
egg_week = week_as("2026-W49", {"wednesday": ["tomato-egg"]})


def two_weeks(example: DataFolder, tmp_path: Path, name: str, *changes: Change) -> Path:
    """Makes a new example at ``tmp_path / name`` with the menu of 2026-W48, then the changes."""
    return made(example, tmp_path, name, w48_written, *changes)


def copy_of(root: Path, tmp_path: Path, name: str) -> Path:
    """Copies a data folder to ``tmp_path / name``, byte for byte, and gives the copy."""
    return copy_example(DataFolder(root), tmp_path / name)


# ---------------------------------------------------------------- the calls


def shop_on(home: Path, root: Path | None, *argv: str, today: date = TUE) -> Result:
    """Runs ``main`` with the real commands on a date in a data folder, or in none for ``None``."""
    return on(home, root, today, *argv)


def traced_on(
    home: Path, root: Path, rules: Sequence[Rule], *argv: str, today: date = TUE
) -> tuple[Result, list[str], list[str]]:
    """Runs ``main`` on a date inside the fault harness, and gives the result and the record.

    Args:
        home: The home folder.
        root: The data folder, which the harness records its paths against.
        rules: The rules of the harness.
        *argv: The command line before ``--data``.
        today: The date that ``main`` gets as today.

    Returns:
        The result, the calls that the harness recorded, and its listings.
    """
    with shop_faults(root, *rules) as state:
        result = on(home, root, today, *argv)
    return result, state.calls, state.listings


def save_of(name: str) -> list[str]:
    """Gives the calls of ``replace_file`` for the list file of the weeks that ``name`` joins."""
    temp = f"shopping/{name}.md.tmp"
    return [f"unlink {temp}", f"open {temp}", f"move {temp} shopping/{name}.md"]


def reads_of(*weeks: str, recipes: Sequence[str] = ()) -> list[str]:
    """Gives the reads of a run: the three files, the menus of the weeks, and the recipes."""
    return [
        *READS_BEFORE_MENUS,
        *[f"read menus/{week}.toml" for week in weeks],
        *[f"read recipes/{recipe}.toml" for recipe in recipes],
    ]


# ---------------------------------------------------------------- the dates of several weeks


def _range(first: date, last: date, lang: Lang) -> str:
    """Writes the dates from a Monday to a Sunday with the templates of one week's range."""
    zh = lang is Lang.ZH
    if first.year != last.year:
        if zh:
            return (
                f"{first.year}年{first.month}月{first.day}日至"
                f"{last.year}年{last.month}月{last.day}日"
            )
        return (
            f"{first.day} {_MONTHS[first.month - 1]} {first.year} to "
            f"{last.day} {_MONTHS[last.month - 1]} {last.year}"
        )
    if first.month != last.month:
        if zh:
            return f"{first.year}年{first.month}月{first.day}日至{last.month}月{last.day}日"
        return (
            f"{first.day} {_MONTHS[first.month - 1]} to "
            f"{last.day} {_MONTHS[last.month - 1]} {first.year}"
        )
    if zh:
        return f"{first.year}年{first.month}月{first.day}日至{last.day}日"
    return f"{first.day} to {last.day} {_MONTHS[first.month - 1]} {first.year}"


def dates(weeks: Sequence[str]) -> BiText:
    """Gives the dates of weeks as design choice 4 says: one range for each run of weeks.

    A run is weeks that follow each other. It goes from its first Monday to its last Sunday. The
    ranges are joined as a list of a sentence.
    """
    mondays = [date.fromisocalendar(iso(name).year, iso(name).week, 1) for name in weeks]
    runs: list[list[date]] = [[mondays[0]]]
    for monday in mondays[1:]:
        if monday - runs[-1][-1] == timedelta(days=7):
            runs[-1].append(monday)
        else:
            runs.append([monday])
    texts = {
        lang: [_range(run[0], run[-1] + timedelta(days=6), lang) for run in runs]
        for lang in (Lang.EN, Lang.ZH)
    }
    return BiText(and_text(texts[Lang.EN]), and_text(texts[Lang.ZH], True))


# ---------------------------------------------------------------- the list of several weeks


class Merged(NamedTuple):
    """The list of the weeks as one week's rules give it, and the counts of all the weeks.

    Attributes:
        shopping: The list that ``build_shopping_list`` gives for one menu that holds every dish.
        meals: The slots of all the menus that hold a dish.
        dishes: The dishes of all the menus.
    """

    shopping: ShoppingList
    meals: int
    dishes: int


def weeks_list(folder: DataFolder, weeks: Sequence[str]) -> Merged:
    """Reads each week with the readers, and builds the list of all of them by one week's rules.

    The first slot of one menu of the first week holds every dish of the menus in the order of
    the weeks, each menu as it walks its slots, and its other slots are empty. The recipes of all
    the weeks are kept in one mapping.
    """
    menus: list[WeekMenu] = []
    recipes = {}
    for name in weeks:
        found, mapping, catalog, pantry = read_week(folder, iso(name), [])
        menus.append(found)
        recipes.update(mapping)
    every = tuple(dish for each in menus for slot in each.slots for dish in slot.dishes)
    first = menus[0]
    slots = [MealSlot(slot.day, slot.meal) for slot in first.slots]
    slots[0] = MealSlot(first.slots[0].day, first.slots[0].meal, every)
    one = WeekMenu(first.week, first.meals, tuple(slots))
    meals = sum(1 for each in menus for slot in each.slots if slot.dishes)
    return Merged(build_shopping_list(one, recipes, catalog, pantry), meals, len(every))


def _counts(meals: int, dishes: int, lang: Lang) -> tuple[str, str]:
    """Writes the counts of meals and of dishes of a heading, in a language."""
    if lang is Lang.ZH:
        return f"{meals} 餐", f"{dishes} 道菜"
    return (
        f"{meals} meal{'' if meals == 1 else 's'}",
        f"{dishes} dish{'' if dishes == 1 else 'es'}",
    )


def _as_list(got: Merged) -> ShoppingList:
    """Gives the list with the counts of all the weeks, so that the lines of one week apply."""
    base = got.shopping
    return ShoppingList(base.week, got.meals, got.dishes, base.groups, base.pantry_used)


def weeks_lines(
    folder: DataFolder, weeks: Sequence[str], lang: Lang, path: Path | str
) -> list[str]:
    """Gives the lines of the output of 2.2 for the weeks in a language, with the file ``path``.

    The lines are those of one week, with a heading that names the weeks N, their dates D, and
    the meals M and the dishes K of all of them.
    """
    got = weeks_list(folder, weeks)
    lines = shop_lines(_as_list(got), lang, path)
    zh = lang is Lang.ZH
    names, ranges = and_text(weeks, zh), dates(weeks).get(lang)
    meals, dishes = _counts(got.meals, got.dishes, lang)
    lines[0] = (
        f"{names} 购物清单，{ranges}：{meals}，{dishes}"
        if zh
        else f"Shopping list for {names}, {ranges}: {meals}, {dishes}"
    )
    return lines


def weeks_file(folder: DataFolder, weeks: Sequence[str], lang: Lang) -> bytes:
    """Gives the bytes of the file of the weeks in a language, each line ended by LF.

    The title names the weeks, and the line after it gives their dates, the meals, and the
    dishes. The other lines are those of one week.
    """
    got = weeks_list(folder, weeks)
    lines = shop_file(_as_list(got), lang).decode("utf-8").split("\n")
    zh = lang is Lang.ZH
    names, ranges = and_text(weeks, zh), dates(weeks).get(lang)
    meals, dishes = _counts(got.meals, got.dishes, lang)
    lines[0] = f"# {names} 购物清单" if zh else f"# Shopping list for {names}"
    lines[2] = f"{ranges}：{meals}，{dishes}。" if zh else f"{ranges}: {meals}, {dishes}."
    return "\n".join(lines).encode("utf-8")


def one_lines(folder: DataFolder, week: str, lang: Lang, path: Path | str) -> list[str]:
    """Gives the output of one week, as the command of the earlier feature writes it."""
    return shop_lines(shop_list(folder, iso(week)), lang, path)


def one_file(folder: DataFolder, week: str, lang: Lang) -> bytes:
    """Gives the file of one week, as the command of the earlier feature writes it."""
    return shop_file(shop_list(folder, iso(week)), lang)


def listed(lines: Sequence[str]) -> str:
    """Gives the text of an output stream: the lines, each ended by a line break."""
    return "".join(f"{line}\n" for line in lines)


def pt01_weeks(root: Path) -> Result:
    """Gives the result of ``shop 2026-W26 2026-W27`` on the PT01 folder: ``(0, out, "")``."""
    names = ["2026-W26", "2026-W27"]
    path = root / "shopping" / "2026-W26+2026-W27.md"
    return 0, listed(weeks_lines(DataFolder(root), names, Lang.EN, path)), ""
