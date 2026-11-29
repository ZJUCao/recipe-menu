"""Test of bug 145: ``edit`` never looks for a program without a folder in the current folder."""

import os
from pathlib import Path

import pytest

from f05_support import make_home
from f13_support import pristine
from f15_support import fresh
from f16_stand_in import StandIn, new_stand_in
from f16_support import (
    NOTE,
    editor_v,
    guard,  # noqa: F401 - the fixture that ``pytestmark`` applies
    recipe_bytes,
    run_edit,
)
from f16_texts import editor_not_found, notepad, ok, report, result
from recipe_menu.datafile import DataFolder

pytestmark = pytest.mark.usefixtures("guard")

VARIABLE = "NoDefaultCurrentDirectoryInExePath"


def _not_found(editor: str) -> tuple[int, str, str]:
    """Gives the result of ``EDITOR_NOT_FOUND`` for a program: exit code 1 and one error line."""
    return result(1, err=[editor_not_found(editor)[0]])


def _runs_of(stand_in: StandIn) -> int:
    """Gives the number of runs of a stand-in since the last call, and forgets them."""
    return len(stand_in.take())


def test_b145_edit_does_not_look_in_the_current_folder(
    example_folder: DataFolder, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Four lines of ``PATH`` and folder parts.

    A relative, an empty full-path, and an unset ``PATH`` give not found. A program in a
    full-path folder of ``PATH`` runs, not the planted one and not a later one. A folder part
    such as ``./notepad`` reaches the current folder.
    """
    home = make_home(tmp_path)
    source = pristine(example_folder, tmp_path)
    here = tmp_path / "f16-b145-here"
    here.mkdir()
    monkeypatch.chdir(here)
    planted = new_stand_in(tmp_path, "b145-planted", NOTE)
    planted.named("notepad", into=here)
    planted_code = new_stand_in(tmp_path, "b145-planted-code", NOTE)
    planted_code.named("code", into=here)

    # Line 2 first: an empty full-path folder and the variable deleted, then an unset PATH.
    monkeypatch.delenv(VARIABLE, raising=False)
    empty = tmp_path / "f16-b145-empty"
    empty.mkdir()
    monkeypatch.setenv("PATH", str(empty))
    three = fresh(source, tmp_path, "three")
    assert run_edit(home, three, "rice") == _not_found("notepad")
    assert _runs_of(planted) == 0
    monkeypatch.delenv("PATH")
    four = fresh(source, tmp_path, "four")
    assert run_edit(home, four, "rice") == _not_found("notepad")
    assert _runs_of(planted) == 0

    # Line 1: a relative entry of the PATH is not searched, with the variable set.
    monkeypatch.setenv(VARIABLE, "1")
    monkeypatch.setenv("PATH", os.curdir)
    one = fresh(source, tmp_path, "one")
    assert run_edit(home, one, "rice") == _not_found("notepad")
    two = fresh(source, tmp_path, "two", editor_v('"code --wait"'))
    assert run_edit(home, two, "rice") == _not_found("code")
    assert (_runs_of(planted), _runs_of(planted_code)) == (0, 0)

    # Line 3: the program in a full-path folder runs after a relative and an empty entry,
    # not the planted one and not a later one, with the variable deleted and then set.
    real = new_stand_in(tmp_path, "b145-real", NOTE)
    later = new_stand_in(tmp_path, "b145-later", NOTE)
    entries = [os.curdir, "", str(empty), str(real.named("notepad")), str(later.named("notepad"))]
    expected = result(0, [notepad("rice"), *report("rice", [], [])])
    for index, value in enumerate((None, "1")):
        if value is None:
            monkeypatch.delenv(VARIABLE, raising=False)
        else:
            monkeypatch.setenv(VARIABLE, value)
        monkeypatch.setenv("PATH", os.pathsep.join(entries))
        folder = fresh(source, tmp_path, f"five-{index}")
        assert run_edit(home, folder, "rice") == expected
        assert (_runs_of(planted), _runs_of(real), _runs_of(later)) == (0, 1, 0)

    # Line 4: a folder part still reaches the current folder.
    six = fresh(source, tmp_path, "six", editor_v('"./notepad"'))
    assert run_edit(home, six, "rice") == result(0, ok("rice", "./notepad"))
    assert (_runs_of(planted), _runs_of(real), _runs_of(later)) == (1, 0, 0)
    for folder in (one, two, three, four):
        assert recipe_bytes(folder, "rice") == recipe_bytes(source, "rice")
