"""Test of F18 on random folders: random menus, settings, and lines of weeks."""

import random
from datetime import date, timedelta
from pathlib import Path
from typing import NamedTuple

from f03_support import write
from f05_support import make_home
from f05_texts import Result
from f09_support import extra_recipes, made
from f09_texts import err, out
from f11_texts import no_menu, no_menu_zh, not_a_week, not_a_week_zh
from f13_support import pristine
from f13_texts import no_dishes, no_dishes_zh
from f18_support import READ_SETTINGS_ONLY, traced_on, weeks_file, weeks_lines
from f18_texts import no_dishes_n, no_dishes_n_zh, too_many, too_many_zh
from recipe_menu.datafile import DataFolder
from recipe_menu.lang import Lang
from recipe_menu.menus import IsoWeek

SEED = 20261210
FOLDERS = 100
DAYS = ("monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday")
WINDOW = [IsoWeek(2026, number) for number in range(46, 54)] + [
    IsoWeek(2027, number) for number in range(1, 5)
]
FIRST_DAY = date(2026, 11, 9)
RECIPES = (
    "tomato-egg",
    "choy-sum",
    "rice",
    "mapo-tofu",
    "cola-wings",
    "tomato-egg-noodles",
    "red-braised-pork",
    "water",
)


class Folder(NamedTuple):
    """A random folder: its data folder and the number of dishes of each week that has a file.

    Attributes:
        data: The data folder.
        dishes: The number of dishes of the menu file of each week, for the weeks that have one.
    """

    data: DataFolder
    dishes: dict[IsoWeek, int]


def _dish(rng: random.Random) -> str:
    """Writes one dish of a random recipe in one of the three forms."""
    recipe = rng.choice(RECIPES)
    form = rng.randrange(3)
    if form == 0:
        return f'"{recipe}"'
    if form == 1:
        return f'{{ recipe = "{recipe}" }}'
    return f'{{ recipe = "{recipe}", servings = {rng.randint(1, 12)} }}'


def _menu(rng: random.Random, week: IsoWeek, meals: list[str]) -> tuple[str, int]:
    """Writes the text of a menu file, and gives it with its number of dishes."""
    lines = [f'week = "{week}"']
    bare = rng.random() < 0.2
    total = 0
    for day in DAYS:
        if rng.random() < 0.25:
            continue
        lines += ["", f"[{day}]"]
        for meal in rng.sample(meals, len(meals)):
            count = 0 if bare else rng.randint(0, 3)
            total += count
            lines.append(f"{meal} = [{', '.join(_dish(rng) for _ in range(count))}]")
    return "\n".join(lines) + "\n", total


def _make_folder(rng: random.Random, source: DataFolder, tmp_path: Path, number: int) -> Folder:
    """Makes random folder ``number``: a new example with the extra recipes and random menus."""
    root = made(source, tmp_path, f"random-{number}", extra_recipes)
    (root / "menus" / "2026-W47.toml").unlink()
    meals = rng.sample(["breakfast", "lunch", "dinner"], rng.randint(1, 3))
    names = ", ".join(f'"{meal}"' for meal in meals)
    write(
        root / "settings.toml",
        f'language = "en"\nmeals = [{names}]\nservings = {rng.randint(1, 5)}\n',
    )
    dishes = {}
    for week in WINDOW:
        if rng.random() < 0.75:
            text, count = _menu(rng, week, meals)
            write(root / "menus" / f"{week}.toml", text)
            dishes[week] = count
    return Folder(DataFolder(root), dishes)


def _line(rng: random.Random) -> list[str]:
    """Chooses the values of one line: 1 to 12, of which one in ten is not a week."""
    pool = [str(week) for week in WINDOW] + ["this", "next"]
    values = [rng.choice(pool) for _ in range(rng.randint(1, 12))]
    if rng.random() < 0.1:
        values[rng.randrange(len(values))] = rng.choice(["2026-W99", "x"])
    return values


class Expected(NamedTuple):
    """What the rules give for a line: the result, and the file and the weeks of a saved list.

    Attributes:
        result: The code and the two streams.
        path: The list file that the run saves, or ``None`` when it saves none.
        weeks: The names of the weeks of the list, in the order of time.
    """

    result: Result
    path: Path | None
    weeks: list[str]


def _expected(folder: Folder, values: list[str], today: date, lang: Lang) -> Expected:
    """Gives the result that the rules of design choices 2, 3, 7, and 8 give."""
    zh = lang is Lang.ZH
    names = {
        "this": IsoWeek.of(today),
        "next": IsoWeek.of(today + timedelta(days=7)),
        **{str(week): week for week in WINDOW},
    }
    for value in values:
        if value not in names:
            return Expected(err(2, [(not_a_week_zh if zh else not_a_week)(value)]), None, [])
    weeks = sorted({names[value] for value in values})
    if len(weeks) > 8:
        return Expected(err(2, [(too_many_zh if zh else too_many)(len(weeks))]), None, [])
    for week in weeks:
        if week not in folder.dishes:
            return Expected(err(1, [(no_menu_zh if zh else no_menu)(str(week))]), None, [])
    texts = [str(week) for week in weeks]
    if not any(folder.dishes[week] for week in weeks):
        if len(weeks) == 1:
            return Expected(out([(no_dishes_zh if zh else no_dishes)(texts[0])]), None, [])
        return Expected(out([(no_dishes_n_zh if zh else no_dishes_n)(texts)]), None, [])
    path = folder.data.shopping_file(*texts)
    return Expected(out(weeks_lines(folder.data, texts, lang, path)), path, texts)


def _check_line(home: Path, folder: Folder, rng: random.Random) -> None:
    """Runs one random line and checks its result, its record, and the folder ``shopping/``."""
    values = _line(rng)
    today = FIRST_DAY + timedelta(days=rng.randrange(84))
    lang = rng.choice([Lang.EN, Lang.ZH])
    expected = _expected(folder, values, today, lang)
    shopping = folder.data.shopping
    before = sorted(item.name for item in shopping.iterdir()) if shopping.exists() else None
    argv = ("shop", *values, "--lang", lang.value)
    result, calls, _ = traced_on(home, folder.data.root, (), *argv, today=today)
    assert result == expected.result, (argv, today)
    if expected.result[0] == 2:
        assert calls == READ_SETTINGS_ONLY, argv
    if expected.path is None:
        after = sorted(item.name for item in shopping.iterdir()) if shopping.exists() else None
        assert after == before, argv
        return
    assert expected.path.read_bytes() == weeks_file(folder.data, expected.weeks, lang), argv


def test_f18_t21_random_folders_and_lines_give_the_result_of_the_rules(
    example_folder: DataFolder, tmp_path: Path
) -> None:
    """A hundred random folders with three random lines each, in both languages."""
    home = make_home(tmp_path)
    source = pristine(example_folder, tmp_path)
    rng = random.Random(SEED)  # noqa: S311 - a fixed seed, no security
    for number in range(FOLDERS):
        folder = _make_folder(rng, source, tmp_path, number)
        for _ in range(3):
            _check_line(home, folder, rng)
