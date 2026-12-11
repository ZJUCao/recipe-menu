"""Helpers that the F17 tests share: the data folders, the replay of a draw, and the checks.

The module makes the folders of the cases, which are the 40 recipes of F14 with the example's menu
of 2026-W47 and the example with a second menu, and the changes that add the setting for the
weeks to the settings or write a menu file whose meals hold given recipes. It replays the random
choices that a run makes on a generator and deals the drawn recipes to the empty meals as a
person would by hand, runs one line of the command and records the week's file before and after,
gives the expected result of ``menu new``, builds the lines of ``check`` for a count of recipes
and week menus, and checks the problems of
the settings with a list of six keys. Nothing here calls an interface of F17 when the module is
imported, so the test files import against the mock and against a broken implementation. The
expected texts are in ``f17_texts``.
"""

import re
from collections.abc import Sequence
from pathlib import Path
from random import Random
from typing import NamedTuple

from f03_support import put_bytes, write
from f05_support import TODAY, copy_example
from f05_texts import KEYS_MARK, Msg, Result, entry
from f05_texts import assert_problems as check_problems
from f07_changes import append
from f07_support import AFTER
from f08_support import EXAMPLE
from f09_support import at, made
from f09_texts import out
from f11_texts import DATES, new
from f13_support import Change
from f14_support import (
    IN_ZH,
    LUNCH_DINNER,
    WEEK_48,
    FrontSource,
    dinners,
    filled,
    menu_as,
    one_each,
    stamp,
    suggest,
    suggest_folder,
    week_line,
)
from f17_texts import SIX_KEYS, TWO_WEEK_MENU, new_lines, plus
from recipe_menu.datafile import DataFolder, Problem
from recipe_menu.lang import BiText, Lang
from recipe_menu.settings import Meal, Settings, read_settings

# ---------------------------------------------------------------- the data folders


def recent_folder(example: DataFolder, tmp_path: Path, name: str) -> Path:
    """Makes a new folder of 40 recipes that holds the example's menu of 2026-W47, and gives it.

    The folder is made from a copy of the example, and the menu comes from the test data, which
    stays as it is.
    """
    root = suggest_folder(example, tmp_path, name)
    data = (EXAMPLE / "menus" / "2026-W47.toml").read_bytes().replace(b"\r\n", b"\n")
    put_bytes(root / "menus" / "2026-W47.toml", data)
    return root


def two_week_root(example: DataFolder, tmp_path: Path, name: str) -> Path:
    """Makes a new example at ``tmp_path / name`` with a menu for 2026-W48, and gives its path."""
    root = copy_example(example, tmp_path / name)
    write(root / "menus" / "2026-W48.toml", TWO_WEEK_MENU)
    return root


def with_recent(value: str) -> Change:
    """Gives the change that adds the line for the weeks, with a value, to the settings."""
    return lambda root: append(root / "settings.toml", f"recent_weeks = {value}\n")


def menu_of(week: str, ids: Sequence[str], meals: Sequence[Meal] = LUNCH_DINNER) -> Change:
    """Gives the change that writes a menu with the first meals holding one recipe each."""
    return lambda root: put_bytes(
        root / "menus" / f"{week}.toml", filled(week, meals, one_each(ids))
    )


def round_of(week: str, ids: Sequence[str]) -> Change:
    """Gives the change that deals the recipes round over the 14 meals of lunch and dinner.

    Meal ``i`` gets the recipes whose index leaves ``i`` when divided by 14, in their order.
    """
    fills = [[item for j, item in enumerate(ids) if j % 14 == i] for i in range(14)]
    return lambda root: put_bytes(
        root / "menus" / f"{week}.toml", filled(week, LUNCH_DINNER, fills)
    )


def dinners_text(week: str, *lists: Sequence[str]) -> str:
    """Gives the text of a week of dinners, with an empty list for each day after the lists."""
    return dinners(week, *lists, *([[]] * (7 - len(lists))))


def dinners_of(week: str, *lists: Sequence[str]) -> Change:
    """Gives the change that writes the week of dinners that ``dinners_text`` gives."""
    return menu_as(week, dinners_text(week, *lists))


def two_week_menu(root: Path) -> None:
    """Writes the menu of 2026-W48 of the two-week folder into a data folder."""
    write(root / "menus" / "2026-W48.toml", TWO_WEEK_MENU)


# ---------------------------------------------------------------- the draws


def replay(
    source: Random, other: Sequence[str], groups: Sequence[Sequence[str]], need: int
) -> list[str]:
    """Draws on a source as a run does: once with the other recipes, then once for each group.

    A group is drawn from only while fewer than ``need`` recipes are chosen, and an empty group
    is skipped. The result is the list of the chosen recipes.
    """
    chosen = list(source.sample(list(other), min(need, len(other))))
    for group in groups:
        if len(chosen) >= need:
            break
        if group:
            chosen += source.sample(list(group), min(need - len(chosen), len(group)))
    return chosen


def calls_of(
    other: Sequence[str], groups: Sequence[Sequence[str]], need: int
) -> list[tuple[list[str], int]]:
    """Gives the calls of a run to its source, as the population and the count of each."""
    calls = [(list(other), min(need, len(other)))]
    drawn = calls[0][1]
    for group in groups:
        if drawn >= need:
            break
        if group:
            count = min(need - drawn, len(group))
            calls.append((list(group), count))
            drawn += count
    return calls


def deal(ids: Sequence[str], sizes: Sequence[int]) -> list[list[str] | None]:
    """Deals the recipes to the empty meals in order, as a person would by hand.

    A meal takes its number of dishes from the front of what is left when that many are left.
    Otherwise it stays empty, which is ``None``, and the next meals go on.
    """
    fills: list[list[str] | None] = []
    used = 0
    for size in sizes:
        if used + size <= len(ids):
            fills.append(list(ids[used : used + size]))
            used += size
        else:
            fills.append(None)
    return fills


def fill_text(original: bytes, fills: Sequence[Sequence[str] | None]) -> bytes:
    """Gives a menu file with its empty meals filled in order.

    A fill of ``None`` leaves an empty meal empty.
    """
    lines = original.decode("utf-8").splitlines()
    empty = [index for index, line in enumerate(lines) if line.endswith(" = []")]
    assert len(fills) <= len(empty)
    for index, fill in zip(empty, fills, strict=False):
        if fill is not None:
            items = ", ".join(f'"{recipe_id}"' for recipe_id in fill)
            lines[index] = lines[index][:-2] + f"[{items}]"
    return "".join(f"{line}\n" for line in lines).encode("utf-8")


# ---------------------------------------------------------------- the runs


def pair_of(
    base: tuple[Sequence[str], Sequence[str]],
    left: tuple[int, Sequence[str]] | None = None,
    after: tuple[int, Sequence[str]] | None = None,
    tag: Msg | None = None,
) -> tuple[Result, Result]:
    """Gives the English and the Chinese result of a run that exits with 0.

    Args:
        base: The lines of the run without the new lines, in English and in Chinese.
        left: The count and the weeks of the left-out line, or ``None`` for no such line.
        after: The count and the weeks of the after-all line, or ``None`` for no such line.
        tag: The English and the Chinese name of the tag of the run, or ``None``.
    """
    english = out(plus(base[0], *new_lines(False, left, after, tag)))
    chinese = out(plus(base[1], *new_lines(True, left, after, tag)))
    return english, chinese


class Ran(NamedTuple):
    """One run of ``menu suggest``.

    Attributes:
        result: The exit code and the two streams.
        before: The bytes and the time of the week's file before the run.
        after: The bytes and the time of the week's file after the run.
        source: The generator that the run got.
    """

    result: Result
    before: tuple[bytes, int]
    after: tuple[bytes, int]
    source: Random


def ran(
    home: Path,
    root: Path,
    *rest: str,
    week: str = WEEK_48,
    random: Random | None = None,
) -> Ran:
    """Runs ``menu suggest`` for a week, and records the week's file before and after.

    Args:
        home: The home folder.
        root: The data folder.
        *rest: The words of the line after the week, such as the option for a tag.
        week: The week.
        random: The generator to pass on. A new front source when ``None``.
    """
    file = root / "menus" / f"{week}.toml"
    before = stamp(file)
    used = FrontSource() if random is None else random
    result = suggest(home, root, *week_line(week, *rest), random=used, today=TODAY)
    return Ran(result, before, stamp(file), used)


class Both(NamedTuple):
    """The runs of one line in English and in Chinese, in two new examples.

    Attributes:
        english: The result of the run in English.
        chinese: The result of the run in Chinese.
        source: The source of the run in English, which recorded its calls.
        root: The data folder of the run in English.
    """

    english: Result
    chinese: Result
    source: FrontSource
    root: Path


def run_both(
    home: Path,
    base: DataFolder,
    tmp_path: Path,
    name: str,
    changes: Sequence[Change],
    *rest: str,
    week: str = WEEK_48,
) -> Both:
    """Makes two new examples with the changes, and runs ``menu suggest`` in each.

    The run in the first example is in English, and the run in the second adds the Chinese
    option. Each run gets a new front source.

    Args:
        home: The home folder.
        base: The example that the two new examples are copies of.
        tmp_path: The folder that holds the new examples.
        name: The start of the names of the two new examples.
        changes: The changes that make each new example, in order.
        *rest: The words of the line after the week.
        week: The week.
    """
    english = made(base, tmp_path, f"{name}e", *changes)
    chinese = made(base, tmp_path, f"{name}z", *changes)
    source = FrontSource()
    first = suggest(home, english, *week_line(week, *rest), random=source)
    second = suggest(home, chinese, *week_line(week, *rest, *IN_ZH), random=FrontSource())
    return Both(first, second, source, english)


def new_week(home: Path, folder: DataFolder | Path, week: str) -> Path:
    """Runs ``menu new`` for a week, checks the exit code and the new file, and gives its path."""
    root = folder.root if isinstance(folder, DataFolder) else folder
    path = root / "menus" / f"{week}.toml"
    assert at(home, root, "menu", "new", week)[0] == 0
    assert path.is_file()
    return path


def created(root: Path, week: str) -> Result:
    """Gives the result of ``menu new`` for a week with lunch and dinner, in English."""
    path = root / "menus" / f"{week}.toml"
    return out(new(path, DATES[week][0], "lunch and dinner"))


def week_reads(calls: Sequence[str]) -> list[str]:
    """Gives the records of the reads of menu files, in order."""
    return [call for call in calls if call.startswith("read menus/")]


def check_lines(recipes: int, weeks: int) -> list[str]:
    """Gives the lines of ``check`` for the example's problems with other counts of files."""
    counts = (
        f"{recipes} {'recipe' if recipes == 1 else 'recipes'}, "
        f"and {weeks} {'week menu' if weeks == 1 else 'week menus'}"
    )
    return [AFTER[0].replace("7 recipes, and 1 week menu", counts), *AFTER[1:]]


# ---------------------------------------------------------------- the settings


def settings_of(folder: DataFolder, *lines: str) -> tuple[Settings | None, tuple[Problem, ...]]:
    """Writes the lines as the settings, each ended by a line break, and reads them."""
    write(folder.settings, "".join(f"{line}\n" for line in lines))
    return read_settings(folder)


def assert_problems(
    problems: Sequence[Problem], expected: Sequence[tuple[BiText | None, Msg]]
) -> None:
    """Checks the whole tuple of problems of the settings, in order, as F05 does.

    Each expected text with the mark of a list of keys must also start its list with the six
    keys of the settings, in this order, in English and in Chinese. The list may go on with
    later keys.
    """
    check_problems(problems, [entry(place, msg) for place, msg in expected])
    for problem, (_, msg) in zip(problems, expected, strict=True):
        if KEYS_MARK not in msg[0]:
            continue
        for lang, text, split in (
            (Lang.EN, msg[0], r", (?:and )?"),
            (Lang.ZH, msg[1], r"、| 和 "),
        ):
            head, tail = text.split(KEYS_MARK)
            got = problem.text(lang)
            keys = re.split(split, got[len(head) : len(got) - len(tail)])
            assert keys[: len(SIX_KEYS)] == SIX_KEYS, got
