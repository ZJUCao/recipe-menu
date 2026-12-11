"""Tests of F16 for the field ``editor`` of ``Settings`` and the key ``editor`` of the settings."""

import dataclasses

import pytest

from f03_support import write
from f05_texts import (
    LANGUAGE,
    SERVINGS,
    empty_text,
    language_not_en_or_zh,
    not_a_text,
    servings_too_few,
)
from f14_texts import DISHES, DISHES_NOT_A_TABLE
from f16_support import assert_keys_text, assert_problems, guard, settings_of  # noqa: F401
from f16_texts import EDITOR_NOT_A_COMMAND, EDITOR_PLACE, unknown_key_of_five
from recipe_menu.datafile import DataFolder
from recipe_menu.lang import BiText, Lang
from recipe_menu.settings import Meal, Settings, read_settings

pytestmark = pytest.mark.usefixtures("guard")

NOTEPAD = ("notepad",)


ACCEPTED = [("code",), (" ",), ("C:\\x y\\ed.exe", "", "--a b"), ("编辑器", "-w")]
NOT_NULL = [("",), ("", "x"), ("\x00",), ("vi", "\x00"), ("vi", "a\x00b")]
NOT_TEXTS = [None, "code", ["code"], ("code", 1), (b"vi",), ("vi", None)]


def _check_values() -> None:
    """Items 1 and 2: the start of the order of the fields, the default, and a ``Settings``."""
    names = [field.name for field in dataclasses.fields(Settings)]
    assert names[:5] == ["language", "meals", "servings", "dishes", "editor"]
    assert Settings().editor == NOTEPAD
    other = Settings(Lang.EN, (Meal.LUNCH,), 3, (1, 1, 2), ("code", "--wait"))
    assert other.language is Lang.EN
    assert (other.meals, other.servings, other.dishes) == ((Meal.LUNCH,), 3, (1, 1, 2))
    assert other.editor == ("code", "--wait")
    assert Settings(editor=("code", "")).editor == ("code", "")


def _check_equality() -> None:
    """Item 4 and the example: equality and the hash cover all five fields."""
    defaults = Settings()
    assert Settings(editor=("code", "--wait")) != defaults
    whole = Settings(Lang.EN, (Meal.LUNCH, Meal.DINNER), 2, (1, 1, 1), NOTEPAD)
    assert whole == Settings(Lang.EN)
    assert hash(whole) == hash(Settings(Lang.EN))
    assert defaults == Settings(editor=NOTEPAD)
    assert hash(defaults) == hash(Settings(editor=NOTEPAD))
    assert defaults != Settings(editor=("Notepad",))
    assert len({defaults, Settings(editor=NOTEPAD), Settings(editor=("Notepad",))}) == 2


def test_f16_t03_settings_has_the_field_editor_with_its_checks() -> None:
    """The example of 3.1: the fields, the checks, and the errors of a wrong value."""
    _check_values()
    _check_equality()
    for editor in ACCEPTED:
        assert Settings(editor=editor).editor == editor
    for editor in NOT_NULL:
        with pytest.raises(ValueError, match=r"."):
            Settings(editor=editor)
    with pytest.raises(ValueError, match=r"."):
        Settings(editor=())
    with pytest.raises(ValueError, match=r"."):
        Settings(editor=("", "--wait"))
    with pytest.raises(TypeError):
        Settings(editor="notepad")  # type: ignore[arg-type]
    with pytest.raises(TypeError):
        Settings(editor=["notepad"])  # type: ignore[arg-type]
    for value in NOT_TEXTS:
        with pytest.raises(TypeError):
            Settings(editor=value)  # type: ignore[arg-type]
    with pytest.raises(dataclasses.FrozenInstanceError):
        Settings().editor = ("vi",)  # type: ignore[misc]


TABLE = [
    ('editor = "notepad"', NOTEPAD),
    ('editor = "code --wait"', ("code", "--wait")),
    ('editor = "  code   --wait  "', ("code", "--wait")),
    (
        r"""editor = '"C:\Program Files\Notepad++\notepad++.exe" -multiInst -nosession'""",
        (r"C:\Program Files\Notepad++\notepad++.exe", "-multiInst", "-nosession"),
    ),
    ("editor = 'code --file=\"a b\"'", ("code", "--file=a b")),
    ("""editor = 'code ""'""", ("code", "")),
]
NOT_A_TEXT = ["1", "1.5", "true", "[]", '["code"]', '{ program = "code" }', "2026-11-21"]
EMPTY = ['""', '"   "', '"\\t\\u3000"']
NOT_A_COMMAND = [
    r"""'"C:\Program Files\x.exe --wait'""",
    """'"" --wait'""",
    """'""'""",
    """'code "--a'""",
    '"\\u0000"',
    '"vi \\u0000"',
    '"code \\"a\\u0000b\\""',
]


def test_f16_t04_a_file_without_the_key_gives_the_default_editor(
    example_folder: DataFolder,
) -> None:
    """Line 1 and line 3: the example's settings, and then with the key added."""
    assert read_settings(example_folder) == (Settings(Lang.EN), ())
    settings, problems = read_settings(example_folder)
    assert settings is not None
    assert (settings.editor, problems) == (NOTEPAD, ())
    text = example_folder.settings.read_text(encoding="utf-8")
    write(example_folder.settings, text.replace("\r\n", "\n") + 'editor = "code --wait"\n')
    assert read_settings(example_folder) == (Settings(Lang.EN, editor=("code", "--wait")), ())


@pytest.mark.parametrize(("line", "editor"), TABLE)
def test_f16_t04_the_key_editor_splits_into_the_program_and_its_options(
    example_folder: DataFolder, line: str, editor: tuple[str, ...]
) -> None:
    """Line 2: each row of the table of choice 3 that has the key, alone."""
    assert settings_of(example_folder, line) == (Settings(editor=editor), ())


@pytest.mark.parametrize("value", NOT_A_TEXT)
def test_f16_t04_a_value_that_is_not_a_text_gives_not_a_text(
    example_folder: DataFolder, value: str
) -> None:
    """Line 4: the one problem ``editor`` with ``NOT_A_TEXT``."""
    got = settings_of(example_folder, f"editor = {value}")
    assert got[0] is None
    assert_problems(got[1], [(EDITOR_PLACE, not_a_text("editor"))])


@pytest.mark.parametrize("value", EMPTY)
def test_f16_t04_an_empty_text_gives_empty_text(example_folder: DataFolder, value: str) -> None:
    """Line 5: the one problem ``editor`` with ``EMPTY_TEXT``."""
    got = settings_of(example_folder, f"editor = {value}")
    assert got[0] is None
    assert_problems(got[1], [(EDITOR_PLACE, empty_text("editor"))])


@pytest.mark.parametrize("value", NOT_A_COMMAND)
def test_f16_t04_a_text_that_does_not_split_gives_editor_not_a_command(
    example_folder: DataFolder, value: str
) -> None:
    """Line 6: the one problem ``editor`` with ``EDITOR_NOT_A_COMMAND``."""
    got = settings_of(example_folder, f"editor = {value}")
    assert got[0] is None
    assert_problems(got[1], [(EDITOR_PLACE, EDITOR_NOT_A_COMMAND)])


def test_f16_t04_the_problem_of_the_editor_comes_after_dishes_and_before_the_unknown_keys(
    example_folder: DataFolder,
) -> None:
    """Lines 7 and 8: the order of the problems, and the five keys of ``UNKNOWN_KEY``."""
    lines = ["editor = []", "servings = 0", "colour = 1", 'language = "fr"', "dishes = 2"]
    settings, problems = settings_of(example_folder, *lines)
    assert settings is None
    assert_problems(
        problems,
        [
            (LANGUAGE, language_not_en_or_zh("fr")),
            (SERVINGS, servings_too_few(0)),
            (DISHES, DISHES_NOT_A_TABLE),
            (EDITOR_PLACE, not_a_text("editor")),
            (None, unknown_key_of_five("colour")),
        ],
    )
    settings, problems = settings_of(example_folder, 'Editor = "code"')
    assert settings is None
    assert_problems(problems, [(None, unknown_key_of_five("Editor"))])


def test_f16_t04_the_example_of_the_design_holds(example_folder: DataFolder) -> None:
    """The example of 3.2: padded words, the order of the problems, and the places in Chinese."""
    assert settings_of(example_folder, 'editor = "  notepad  "') == (Settings(), ())
    settings, problems = settings_of(example_folder, "dishes = 2", "editor = []", "colour = 1")
    assert settings is None
    assert len(problems) == 3
    assert problems[1].text(Lang.EN) == '"editor" must be a text in quotation marks.'
    colour = unknown_key_of_five("colour")
    keys_en = assert_keys_text(problems[2].text(Lang.EN), colour[0], Lang.EN)
    _, problems = settings_of(example_folder, "editor = 1", "colour = 1")
    assert [problem.place for problem in problems] == [BiText("editor", "编辑器"), None]
    keys_zh = assert_keys_text(problems[1].text(Lang.ZH), colour[1], Lang.ZH)
    assert keys_en == keys_zh


SPLIT = [
    (
        [
            '"code\\t--wait"',
            '"code\\n--wait"',
            '"code\\r\\n--wait"',
            '"code\\u00a0--wait"',
            '"code\\u2028--wait"',
            '"code\\u3000--wait"',
        ],
        ("code", "--wait"),
    ),
    (['"code\\u200b--wait"'], ("code\u200b--wait",)),
    (["""'a"b c"d'"""], ("ab cd",)),
    (["""'"a""b"'"""], ("ab",)),
    (["""'x"" y'"""], ("x", "y")),
    (["""'x "" ""'"""], ("x", "", "")),
    ([r"""'C:\Tools\ed.exe --flag'"""], ("C:\\Tools\\ed.exe", "--flag")),
    (['"C:\\\\Tools\\\\ed.exe"'], ("C:\\Tools\\ed.exe",)),
    ([r"""'ed \"x\"'"""], ("ed", "\\x\\")),
    (['''"ed 'a b'"'''], ("ed", "'a", "b'")),
    ([r"""'ed a\ b'"""], ("ed", "a\\", "b")),
    (["""'" " --wait'"""], (" ", "--wait")),
    (["""'"  code  "'"""], ("  code  ",)),
    (['"code \\"a b\\""'], ("code", "a b")),
]
NOT_CLOSED = [r"""'"C:\Program Files\x.exe" "--a b'""", """'code "a" "'"""]


@pytest.mark.parametrize(("values", "editor"), SPLIT)
def test_f16_t05_the_split_rule_holds_beyond_its_table(
    example_folder: DataFolder, values: list[str], editor: tuple[str, ...]
) -> None:
    """Lines 1 to 6: whitespace, quoted parts, and the characters that stand for themselves."""
    for value in values:
        assert settings_of(example_folder, f"editor = {value}") == (Settings(editor=editor), ())


@pytest.mark.parametrize("value", NOT_CLOSED)
def test_f16_t05_a_text_that_ends_inside_a_quoted_part_does_not_split(
    example_folder: DataFolder, value: str
) -> None:
    """Line 7: each gives the one problem ``editor`` with ``EDITOR_NOT_A_COMMAND``."""
    got = settings_of(example_folder, f"editor = {value}")
    assert got[0] is None
    assert_problems(got[1], [(EDITOR_PLACE, EDITOR_NOT_A_COMMAND)])
