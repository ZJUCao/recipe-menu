"""Test of F16 for finding the editor: a path, the ``PATH``, the current folder, and the default."""

from pathlib import Path

import pytest

from f03_support import write
from f05_support import make_home
from f13_support import pristine
from f15_support import Watched, fresh
from f16_stand_in import StandIn, new_stand_in, on_path
from f16_support import (
    NOTE,
    WINDOWS,
    editor_v,
    guard,  # noqa: F401 - the fixture that ``pytestmark`` applies
    new_context,
    recipe_bytes,
    run_edit,
    text_of,
)
from f16_texts import editor_not_found, notepad, ok, report, result
from recipe_menu.app import Arguments
from recipe_menu.commands.edit import EDIT_COMMAND
from recipe_menu.datafile import DataFolder
from recipe_menu.lang import Lang
from recipe_menu.settings import Settings

pytestmark = pytest.mark.usefixtures("guard")

ZH = ("--lang", "zh")
VARIABLE = "NoDefaultCurrentDirectoryInExePath"


def _not_found(editor: str, *, zh: bool = False) -> tuple[int, str, str]:
    """Gives the result of ``EDITOR_NOT_FOUND`` for a program: exit code 1 and one error line."""
    return result(1, err=[editor_not_found(editor)[1 if zh else 0]])


def _check_not_found(home: Path, source: DataFolder, tmp_path: Path) -> None:
    """Lines 1 to 3: a name that is not on the ``PATH``, a missing path, and a file not to run."""
    first = fresh(source, tmp_path, "one", editor_v('"no-such-editor-f16"'))
    assert run_edit(home, first, "rice") == _not_found("no-such-editor-f16")
    assert run_edit(home, first, "rice", *ZH) == _not_found("no-such-editor-f16", zh=True)
    missing = str(tmp_path / "none" / "ed.exe")
    second = fresh(source, tmp_path, "two", editor_v(f"'\"{missing}\"'"))
    assert run_edit(home, second, "rice") == _not_found(missing)
    plain = tmp_path / "f16-plain" / "ed"
    write(plain, "#!/bin/sh\n")
    third = fresh(source, tmp_path, "three", editor_v(f"'\"{plain}\"'"))
    assert run_edit(home, third, "rice") == _not_found(str(plain))
    for folder in (first, second, third):
        assert recipe_bytes(folder, "rice") == recipe_bytes(source, "rice")


def _check_default(home: Path, source: DataFolder, tmp_path: Path) -> None:
    """Line 4: without the key the program is ``notepad``, which the guard's ``PATH`` lacks."""
    folder = fresh(source, tmp_path, "four")
    assert run_edit(home, folder, "rice") == _not_found("notepad")
    assert run_edit(home, folder, "rice", *ZH) == _not_found("notepad", zh=True)
    context, out, err = new_context(Lang.EN, folder, Settings(), input=Watched())
    assert EDIT_COMMAND.run(context, Arguments(("rice",))) == 1
    assert (text_of(out), text_of(err)) == ("", editor_not_found("notepad")[0] + "\n")
    assert recipe_bytes(folder, "rice") == recipe_bytes(source, "rice")


def _check_relative(
    home: Path, source: DataFolder, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Line 5: a program with a folder part counts from the current folder."""
    here = tmp_path / "f16-here"
    here.mkdir()
    monkeypatch.chdir(here)
    stand_in = new_stand_in(tmp_path, "tools", NOTE)
    stand_in.named("ed", into=here / "tools")
    folder = fresh(source, tmp_path, "five", editor_v('"tools/ed"'))
    assert run_edit(home, folder, "rice") == result(0, ok("rice", "tools/ed"))
    assert stand_in.take() == [[str(folder.recipe_file("rice"))]]
    other = fresh(source, tmp_path, "five-none", editor_v('"tools/none"'))
    assert run_edit(home, other, "rice") == _not_found("tools/none")
    assert stand_in.take() == []
    assert recipe_bytes(other, "rice") == recipe_bytes(source, "rice")


def _runs_of(stand_in: StandIn) -> int:
    """Gives the number of runs of a stand-in since the last call, and forgets them."""
    return len(stand_in.take())


def _check_current_folder(
    home: Path, source: DataFolder, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Line 6: the current folder comes first on Windows, and never on Linux."""
    here = tmp_path / "f16-c"
    here.mkdir()
    monkeypatch.chdir(here)
    current = new_stand_in(tmp_path, "current", NOTE)
    current.named("notepad", into=here)
    on_path_stand_in = new_stand_in(tmp_path, "on-path", NOTE)
    on_path(monkeypatch, on_path_stand_in.named("notepad"))
    folder = fresh(source, tmp_path, "six")
    expected = result(0, [notepad("rice"), *report("rice", [], [])])
    monkeypatch.delenv(VARIABLE, raising=False)
    assert run_edit(home, folder, "rice") == expected
    assert (_runs_of(current), _runs_of(on_path_stand_in)) == ((1, 0) if WINDOWS else (0, 1))
    monkeypatch.setenv(VARIABLE, "1")
    assert run_edit(home, folder, "rice") == expected
    assert (_runs_of(current), _runs_of(on_path_stand_in)) == (0, 1)


def test_f16_t14_edit_finds_the_editor_with_which_and_gives_not_found_when_it_fails(
    example_folder: DataFolder, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Six lines: a path, a name on the ``PATH``, the current folder, and the default."""
    home = make_home(tmp_path)
    source = pristine(example_folder, tmp_path)
    _check_not_found(home, source, tmp_path)
    _check_default(home, source, tmp_path)
    _check_relative(home, source, tmp_path, monkeypatch)
    _check_current_folder(home, source, tmp_path, monkeypatch)
