"""Tests of F17 for the setting recent_weeks: Settings and read_settings (T01, T02)."""

import dataclasses

import pytest

from f05_texts import (
    LANGUAGE,
    MEALS,
    SERVINGS,
    language_not_en_or_zh,
    not_a_list,
    not_a_text,
    servings_too_few,
)
from f14_texts import DISHES, DISHES_NOT_A_TABLE
from f16_texts import EDITOR_PLACE
from f17_support import assert_problems, settings_of
from f17_texts import RECENT_WEEKS, RECENT_WEEKS_NOT_0_TO_52, keys_6
from recipe_menu.datafile import DataFolder
from recipe_menu.lang import Lang
from recipe_menu.settings import Meal, Settings


def _check_the_example_of_the_values() -> None:
    """The lines of the example of 3.1 with each ``# raises`` line inside ``pytest.raises``."""
    defaults = Settings()
    assert defaults.recent_weeks == 2
    assert Settings(recent_weeks=0).recent_weeks == 0
    assert Settings(recent_weeks=52) != defaults
    whole = Settings(Lang.EN, (Meal.LUNCH, Meal.DINNER), 2, (1, 1, 1), ("notepad",), 2)
    assert whole == Settings(Lang.EN)
    assert hash(whole) == hash(Settings(Lang.EN))
    for number in (-1, 53):
        with pytest.raises(ValueError):
            Settings(recent_weeks=number)
    for wrong in (True, 2.0, "2"):
        with pytest.raises(TypeError):
            Settings(recent_weeks=wrong)


def _check_the_fields_and_the_equality() -> None:
    """Items 1 to 4: the names of the fields, a whole call, the limits, and the equality."""
    names = [field.name for field in dataclasses.fields(Settings)]
    assert names[:6] == ["language", "meals", "servings", "dishes", "editor", "recent_weeks"]
    whole = Settings(Lang.EN, (Meal.LUNCH,), 3, (1, 1, 2), ("code", "--wait"), 0)
    assert whole.recent_weeks == 0
    assert (whole.language, whole.meals, whole.servings) == (Lang.EN, (Meal.LUNCH,), 3)
    assert (whole.dishes, whole.editor) == ((1, 1, 2), ("code", "--wait"))
    for number in (0, 1, 2, 51, 52):
        assert Settings(recent_weeks=number).recent_weeks == number
    five = Settings(Lang.ZH, (Meal.DINNER,), 3, (1, 1, 2), ("vi",))
    assert five.recent_weeks == 2
    assert Settings() == Settings(recent_weeks=2)
    assert hash(Settings()) == hash(Settings(recent_weeks=2))
    assert Settings(recent_weeks=3) != Settings()
    assert Settings(recent_weeks=3) != Settings(recent_weeks=2)
    assert len({Settings(), Settings(recent_weeks=2), Settings(recent_weeks=3)}) == 2


def _check_the_wrong_values() -> None:
    """Items 5 to 7: numbers out of range, values that are no ``int``, and a changed field."""
    for number in (-1, 53, -52, 10**20):
        with pytest.raises(ValueError):
            Settings(recent_weeks=number)
    for wrong in (True, False, 2.0, "2", None):
        with pytest.raises(TypeError):
            Settings(recent_weeks=wrong)
    settings = Settings()
    with pytest.raises(dataclasses.FrozenInstanceError):
        settings.recent_weeks = 3  # type: ignore[misc]


def test_f17_t01_settings_hold_the_number_of_weeks_and_check_it() -> None:
    """The example of 3.1, the sixth field, its default, its limits, and the equality."""
    _check_the_example_of_the_values()
    _check_the_fields_and_the_equality()
    _check_the_wrong_values()


def _check_the_example_of_the_reads(folder: DataFolder) -> None:
    """The lines of the example of 3.2, with the texts of the two languages."""
    assert settings_of(folder, "recent_weeks = 3") == (Settings(recent_weeks=3), ())
    assert settings_of(folder, "recent_weeks = 0") == (Settings(recent_weeks=0), ())
    assert settings_of(folder, "recent_weeks = 52") == (Settings(recent_weeks=52), ())
    for value in ("-1", "53", "2.5", '"2"', "true", "[2]"):
        settings, problems = settings_of(folder, f"recent_weeks = {value}")
        assert settings is None, value
        assert_problems(problems, [(RECENT_WEEKS, RECENT_WEEKS_NOT_0_TO_52)])
    settings, problems = settings_of(folder, "editor = 1", "recent_weeks = 99", "colour = 1")
    assert settings is None
    assert [problem.place for problem in problems][1:] == [RECENT_WEEKS, None]
    assert_problems(
        problems,
        [
            (EDITOR_PLACE, not_a_text("editor")),
            (RECENT_WEEKS, RECENT_WEEKS_NOT_0_TO_52),
            (None, keys_6("colour")),
        ],
    )
    settings, problems = settings_of(folder, "recent_weeks = 99", "colour = 1")
    assert settings is None
    assert [problem.place for problem in problems] == [RECENT_WEEKS, None]
    assert_problems(problems, [(RECENT_WEEKS, RECENT_WEEKS_NOT_0_TO_52), (None, keys_6("colour"))])


def _check_the_values_that_read(folder: DataFolder, example_lines: list[str]) -> None:
    """Inputs 1 to 3: no key, the key added to the example, and the numbers that TOML writes."""
    settings, problems = settings_of(folder, *example_lines)
    assert (settings, problems) == (Settings(Lang.EN), ())
    assert settings is not None
    assert settings.recent_weeks == 2
    assert settings_of(folder, *example_lines, "recent_weeks = 3") == (
        Settings(Lang.EN, recent_weeks=3),
        (),
    )
    values = [("0", 0), ("1", 1), ("51", 51), ("52", 52), ("+3", 3), ("0x2", 2), ("1_0", 10)]
    for value, number in [*values, ("-0", 0)]:
        assert settings_of(folder, f"recent_weeks = {value}") == (
            Settings(recent_weeks=number),
            (),
        ), value


def _check_the_wrong_values_of_the_key(folder: DataFolder) -> None:
    """Inputs 4 and 5: each wrong value gives the one problem, and a long number raises nothing."""
    values = ["-1", "53", "100", "2.5", "2.0", '"2"', "true", "false", "[2]", "{ n = 2 }"]
    values += ["2026-12-10", "inf", "nan", "0x" + "f" * 5000]
    for value in values:
        settings, problems = settings_of(folder, f"recent_weeks = {value}")
        assert settings is None, value[:20]
        assert_problems(problems, [(RECENT_WEEKS, RECENT_WEEKS_NOT_0_TO_52)])


def _check_the_order_and_the_unknown_keys(folder: DataFolder) -> None:
    """Inputs 6 and 7: the order of every problem, and the keys that differ in a letter or case."""
    lines = ["recent_weeks = 99", "editor = 1", "colour = 1", "dishes = 2", "servings = 0"]
    settings, problems = settings_of(folder, *lines, "meals = 3", 'language = "fr"')
    assert settings is None
    assert_problems(
        problems,
        [
            (LANGUAGE, language_not_en_or_zh("fr")),
            (MEALS, not_a_list("meals")),
            (SERVINGS, servings_too_few(0)),
            (DISHES, DISHES_NOT_A_TABLE),
            (EDITOR_PLACE, not_a_text("editor")),
            (RECENT_WEEKS, RECENT_WEEKS_NOT_0_TO_52),
            (None, keys_6("colour")),
        ],
    )
    settings, problems = settings_of(folder, "recent_week = 3", "Recent_weeks = 3")
    assert settings is None
    assert_problems(problems, [(None, keys_6("recent_week")), (None, keys_6("Recent_weeks"))])


def test_f17_t02_read_settings_reads_the_key_and_reports_its_problems(
    example_folder: DataFolder, default_int_limit: None
) -> None:
    """The example of 3.2, then the seven inputs for the key, the order, and the six keys."""
    example_lines = example_folder.settings.read_text(encoding="utf-8").splitlines()
    _check_the_example_of_the_reads(example_folder)
    _check_the_values_that_read(example_folder, example_lines)
    _check_the_wrong_values_of_the_key(example_folder)
    _check_the_order_and_the_unknown_keys(example_folder)
