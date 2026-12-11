"""Tests of F17 on random folders: what menu suggest does for any source and any menus (T21)."""

import tomllib
from pathlib import Path
from random import Random
from typing import NamedTuple

from f03_support import put_bytes
from f05_support import copy_example, make_home
from f05_texts import Msg
from f09_support import made
from f09_texts import out
from f11_support import settings_meals
from f13_support import pristine
from f14_support import (
    DAYS,
    EXAMPLE_IDS,
    SUGGEST_IDS,
    WEEK_48,
    BackSource,
    filled,
    seeded,
    stamp,
    suggest_folder,
    with_dishes,
    without_w47,
)
from f14_texts import outcome
from f17_support import Ran, calls_of, deal, fill_text, ran, replay, with_recent
from f17_texts import new_lines, plus
from recipe_menu.datafile import DataFolder
from recipe_menu.settings import Meal

TAGS: list[Msg] = [
    ("quick", "快手"),
    ("home-style", "家常"),
    ("vegetarian", "素"),
    ("spicy", "辣"),
    ("staple", "主食"),
]
OTHER_WEEKS = [f"2026-W{number}" for number in (43, 44, 45, 46, 47, 49)]
CASES = 100


class Case(NamedTuple):
    """The choices of one random folder.

    Attributes:
        big: Whether the folder is the suggest folder of 40 recipes, and not the example.
        meals: The meals of the settings, in the order of ``Meal``.
        dishes: The number of dishes of some meals, or empty for the settings of no table.
        recent: The number of weeks of the settings, or ``None`` for no such line.
        menus: For each week with a file, the dishes of each meal or ``None`` for an empty one.
        tag: The English and the Chinese name of the tag of the line, or ``None``.
        word: The name that the line gives to the option for a tag.
        seed: The seed of the generator of the run that uses a generator with a seed.
    """

    big: bool
    meals: tuple[Meal, ...]
    dishes: dict[str, int]
    recent: int | None
    menus: dict[str, list[list[str] | None]]
    tag: Msg | None
    word: str
    seed: int


def _menu(rng: Random, ids: tuple[str, ...], slots: int) -> list[list[str] | None]:
    """Gives the dishes of each meal of a week: 1 to 3 recipes for some meals, repeats allowed."""
    empty = rng.choice((0.1, 0.4, 0.7, 0.95))
    return [
        None if rng.random() < empty else rng.choices(ids, k=rng.randint(1, 3))
        for _ in range(slots)
    ]


def _case(rng: Random, index: int) -> Case:
    """Makes the choices of one folder: the settings, the menus of the weeks, and the line."""
    big = index % 4 == 3
    ids = SUGGEST_IDS if big else EXAMPLE_IDS
    meals = tuple(sorted(rng.sample(list(Meal), rng.randint(1, 3)), key=list(Meal).index))
    dishes: dict[str, int] = {}
    if rng.random() < 0.5:
        dishes = {meal.value: rng.randint(1, 3) for meal in Meal if rng.random() < 0.6}
    recent = rng.choice([None, 0, 1, 2, 3, 4])
    slots = 7 * len(meals)
    menus = {WEEK_48: _menu(rng, ids, slots)}
    for week in OTHER_WEEKS:
        if rng.random() < 0.6:
            menus[week] = _menu(rng, ids, slots)
    tag = rng.choice([None, None, None, *TAGS])
    word = "" if tag is None else rng.choice(tag)
    return Case(big, meals, dishes, recent, menus, tag, word, rng.randrange(10**6))


def _make(source: DataFolder, tmp_path: Path, name: str, case: Case) -> Path:
    """Makes the data folder of a case with its settings and its menus."""
    if case.big:
        root = suggest_folder(source, tmp_path, name)
    else:
        root = made(source, tmp_path, name, without_w47)
    settings_meals(root, *case.meals)
    if case.dishes:
        table = ", ".join(f"{meal} = {number}" for meal, number in case.dishes.items())
        with_dishes("{ " + table + " }")(root)
    if case.recent is not None:
        with_recent(str(case.recent))(root)
    for week, fills in case.menus.items():
        put_bytes(root / "menus" / f"{week}.toml", filled(week, case.meals, fills))
    return root


def _named(path: Path) -> set[str]:
    """Gives the recipe IDs that the dishes of a menu file name."""
    table = tomllib.loads(path.read_text(encoding="utf-8"))
    days = [day for day in table.values() if isinstance(day, dict)]
    return {item for day in days for items in day.values() for item in items}


def _tags_of(root: Path) -> dict[str, set[str]]:
    """Gives the Chinese names of the tags of each recipe, from the recipe files."""
    found = {}
    for recipe_id in sorted(path.stem for path in (root / "recipes").glob("*.toml")):
        table = tomllib.loads((root / "recipes" / f"{recipe_id}.toml").read_text(encoding="utf-8"))
        found[recipe_id] = set(table["tags"])
    return found


class Plan(NamedTuple):
    """What a run must do, from the choices of its case and its files.

    Attributes:
        lines: The lines of the output.
        file: The bytes of the menu of 2026-W48 after the run.
        calls: The calls of the run to its source, as the population and the count.
        candidates: The IDs that can be chosen.
        new: The IDs that the meals get, in the order of the meals.
        sizes: The number of dishes of each empty meal.
    """

    lines: list[str]
    file: bytes
    calls: list[tuple[list[str], int]]
    candidates: set[str]
    new: list[str]
    sizes: list[int]


def _plan(case: Case, root: Path, replica: Random) -> Plan:
    """Works out what a run does in a folder, by choices 1, 3, 5, 6, and 7 of the design."""
    original = (root / "menus" / f"{WEEK_48}.toml").read_bytes()
    table = tomllib.loads(original.decode("utf-8"))
    held = _named(root / "menus" / f"{WEEK_48}.toml")
    settings_dishes = {meal.value: case.dishes.get(meal.value, 1) for meal in Meal}
    sizes = [settings_dishes[m.value] for d in DAYS for m in case.meals if table[d][m.value] == []]
    kept = 7 * len(case.meals) - len(sizes)
    tags = _tags_of(root)
    candidates = [i for i in tags if i not in held]
    if case.tag is not None:
        candidates = [i for i in candidates if case.tag[1] in tags[i]]
    number = 2 if case.recent is None else case.recent
    weeks = [f"2026-W{48 - back}" for back in range(number, 0, -1)]
    named = {w: _named(root / "menus" / f"{w}.toml") for w in weeks if w in case.menus}
    order = list(named)
    other = [i for i in candidates if not any(i in names for names in named.values())]
    groups = [
        [i for i in candidates if i in named[w] and not any(i in named[v] for v in order[k + 1 :])]
        for k, w in enumerate(order)
    ]
    need = sum(sizes)
    chosen = replay(replica, other, groups, need) if sizes else []
    fills = deal(chosen, sizes)
    new = [i for fill in fills if fill is not None for i in fill]
    away = {i for group in groups for i in group}
    file = fill_text(original, fills) if new else original
    filled_count = sum(fill is not None for fill in fills)
    why = "few" if len(new) < len(chosen) else "left"
    base = outcome(WEEK_48, len(sizes), filled_count, kept, why, case.tag, False)
    added: list[str] = []
    if sizes:
        left = (len(away), [w for w in order if named[w] & set(candidates)]) if away else None
        got = sum(1 for fill in fills if fill is not None and away & set(fill))
        weeks_after = [w for w, group in zip(order, groups, strict=True) if set(new) & set(group)]
        added = new_lines(False, left, (got, weeks_after) if got else None, case.tag)
    calls = calls_of(other, groups, need) if sizes else []
    return Plan(plus(base, *added), file, calls, set(candidates), new, sizes)


def _run(home: Path, root: Path, case: Case, source: Random) -> tuple[Ran, Plan]:
    """Runs the line of a case with a source, and gives the run with what it must have done."""
    plan = _plan(case, root, BackSource() if isinstance(source, BackSource) else seeded(case.seed))
    rest = ("--tag", case.word) if case.tag is not None else ()
    return ran(home, root, *rest, random=source), plan


def _check_run(case: Case, root: Path, done: Ran, plan: Plan) -> None:
    """Checks the output, the files, and the properties of the new dishes of one run."""
    assert done.result == out(plan.lines)
    assert done.after[0] == plan.file
    if isinstance(done.source, BackSource):
        assert done.source.calls == plan.calls
    assert len(set(plan.new)) == len(plan.new)
    assert set(plan.new) <= plan.candidates
    if case.tag is not None:
        tags = _tags_of(root)
        assert all(case.tag[1] in tags[recipe] for recipe in plan.new)
    if not plan.new:
        assert done.before == done.after


def _others(root: Path) -> dict[str, tuple[bytes, int]]:
    """Gives the bytes and the time of every menu file but the one of 2026-W48."""
    menus = (root / "menus").glob("*.toml")
    return {path.name: stamp(path) for path in menus if path.stem != WEEK_48}


def test_f17_t21_random_folders_follow_the_calls_the_meals_and_the_lines_of_the_design(
    example_folder: DataFolder, tmp_path: Path
) -> None:
    """100 folders, each run with a seeded source and with a back source on the same files."""
    home = make_home(tmp_path)
    source = pristine(example_folder, tmp_path)
    rng = seeded(20261210)
    for index in range(CASES):
        case = _case(rng, index)
        first = _make(source, tmp_path, f"c{index}a", case)
        second = copy_example(DataFolder(first), tmp_path / f"c{index}b")
        for root, used in ((first, seeded(case.seed)), (second, BackSource())):
            before = _others(root)
            done, plan = _run(home, root, case, used)
            _check_run(case, root, done, plan)
            assert _others(root) == before, index
