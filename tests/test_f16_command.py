"""Tests of F16 for ``EDIT_COMMAND`` and its ``run``: the fields, the help, the context."""

from datetime import date
from pathlib import Path

import pytest

import recipe_menu.commands.edit as edit_module
from f05_support import make_home
from f05_texts import lines_text
from f07_support import call
from f13_support import pristine
from f13_texts import shop_help_forms
from f14_support import FrontSource
from f15_support import fresh
from f16_stand_in import PY, new_stand_in
from f16_support import (
    MAPO_FIX,
    Sources,
    editor_v,
    guard,  # noqa: F401 - the fixture that ``pytestmark`` applies
    new_context,
    recipe_bytes,
    replace,
    text_of,
)
from f16_texts import (
    HELP_16,
    HELP_16_ZH,
    MAPO_ERROR,
    PROTO_UNKNOWN,
    ok,
    opened,
    report,
    result,
    unknown_id,
)
from recipe_menu.app import Argument, Arguments, FolderUse
from recipe_menu.commands.edit import EDIT_COMMAND
from recipe_menu.datafile import DataFolder
from recipe_menu.lang import BiText, Lang
from recipe_menu.settings import Meal, Settings
from recipe_menu.text import Message

pytestmark = pytest.mark.usefixtures("guard")


def _check_fields() -> None:
    """The assertions of the example of 2.1 about the fields."""
    assert edit_module.__all__ == ["EDIT_COMMAND"]
    assert EDIT_COMMAND.words == ("edit",)
    assert EDIT_COMMAND.usage == BiText("edit ID", "edit ID")
    assert EDIT_COMMAND.help_line.render(Lang.EN) == "Edit a recipe in your editor, then check it."
    assert EDIT_COMMAND.help_line.render(Lang.ZH) == "在编辑器里修改一个菜谱，然后检查它。"
    assert EDIT_COMMAND.argument == Argument(Message("ID", "ID"))
    assert EDIT_COMMAND.options == ()
    assert EDIT_COMMAND.folder is FolderUse.READ


def _check_unknown_id(home: Path, example: DataFolder) -> None:
    """Line 3: the line of an unknown ID in both languages, and no read of the input."""
    context, out, err = new_context(Lang.EN, example, Settings())
    assert EDIT_COMMAND.run(context, Arguments(("mapo",))) == 1
    assert (out.getvalue(), err.getvalue()) == ("", lines_text(*PROTO_UNKNOWN))
    context, out, err = new_context(Lang.ZH, example, Settings())
    assert EDIT_COMMAND.run(context, Arguments(("mapo",))) == 1
    assert (out.getvalue(), err.getvalue()) == ("", lines_text(unknown_id("mapo")[1]))


def test_f16_t01_the_command_has_its_fields_its_help_line_and_its_unknown_id_line(
    example_folder: DataFolder, tmp_path: Path
) -> None:
    """The example of 2.1: the fields, the whole help in both languages, and the unknown ID."""
    home = make_home(tmp_path)
    _check_fields()
    english = call(home, ["--help"])
    assert (english[0], english[2]) == (0, "")
    assert english[1] in [lines_text(*form) for form in shop_help_forms(HELP_16)]
    chinese = call(home, ["--help", "--lang", "zh"])
    assert (chinese[0], chinese[2]) == (0, "")
    assert chinese[1] in [lines_text(*form) for form in shop_help_forms(HELP_16_ZH)]
    _check_unknown_id(home, example_folder)


def _line(folder: DataFolder, lang: Lang, settings: Settings, today: date) -> tuple[int, str, str]:
    """Runs ``run`` for ``mapo-tofu`` with a fixed language, settings, date, and a failing draw."""
    random = FrontSource()
    context, out, err = new_context(lang, folder, settings, random=random, today=today)
    code = EDIT_COMMAND.run(context, Arguments(("mapo-tofu",)))
    assert random.calls == []
    return code, text_of(out), text_of(err)


def test_f16_t02_run_uses_its_context_and_not_the_settings_file_or_the_date(
    example_folder: DataFolder, tmp_path: Path
) -> None:
    """The language, the editor, and the date come from the context, and no state stays."""
    source = pristine(example_folder, tmp_path)
    sources = Sources(source, tmp_path)
    first = new_stand_in(tmp_path, "s1", MAPO_FIX)
    second = new_stand_in(tmp_path, "s2", replace("豆瓣酱", "郫县豆瓣酱"))
    editors = ((PY, str(first.script)), (PY, str(second.script)))
    changes = editor_v('"no-such-editor-f16"')
    folder = fresh(source, tmp_path, "f", changes)
    target = str(folder.recipe_file("mapo-tofu"))
    one = Settings(Lang.EN, (Meal.DINNER,), 5, editor=editors[0])
    two = Settings(Lang.ZH, tuple(Meal), 1, editor=editors[1])
    expected = result(
        1, [opened("mapo-tofu", PY, zh=True), *report("mapo-tofu", [MAPO_ERROR], [], zh=True)]
    )
    assert _line(folder, Lang.ZH, one, date(2030, 1, 1)) == expected
    assert first.take() == [[target]]
    assert recipe_bytes(folder, "mapo-tofu") == sources.data("MAPO_1")
    assert _line(folder, Lang.EN, two, date(2026, 11, 10)) == result(0, ok("mapo-tofu", PY))
    assert second.take() == [[target]]
    assert recipe_bytes(folder, "mapo-tofu") == sources.data("MAPO_0")
    other = fresh(source, tmp_path, "g", changes)
    again = _line(other, Lang.ZH, one, date(2030, 1, 1))
    assert again == expected
    assert first.take() == [[str(other.recipe_file("mapo-tofu"))]]
