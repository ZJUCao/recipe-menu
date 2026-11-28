"""Test of F16 for an editor that ends at once: the prompt, the read of one line, and the check."""

import io
from collections.abc import Sequence
from pathlib import Path

import pytest

from f03_support import M_NOT_UTF8
from f05_support import make_home
from f07_changes import edit
from f07_texts import Prob, p_line
from f09_support import folder_x
from f09_texts import FILE_IS_FOLDER
from f13_support import pristine
from f15_support import FlushOut, Hooked, RecordingIn, plain, terminal
from f16_stand_in import PY, StandIn
from f16_support import (
    NOTE,
    Change,
    Sources,
    guard,  # noqa: F401 - the fixture that ``pytestmark`` applies
    new_context,
    not_utf8,
    run_edit,
    text_of,
    with_stand_in,
)
from f16_texts import (
    MAPO_ERROR,
    QUICK,
    gone,
    ok,
    opened,
    quick_ok,
    report,
    result,
)
from recipe_menu.app import Arguments
from recipe_menu.commands.edit import EDIT_COMMAND
from recipe_menu.datafile import DataFolder
from recipe_menu.lang import Lang
from recipe_menu.settings import Settings

pytestmark = pytest.mark.usefixtures("guard")

ZH = ("--lang", "zh")
TOMATO = "tomato-egg"
E_NOT_UTF8 = Prob("recipes/rice.toml", p_line(1), M_NOT_UTF8)
E_FOLDER = Prob("recipes/x.toml", None, FILE_IS_FOLDER)


def _quiet(
    source: DataFolder,
    tmp_path: Path,
    name: str,
    *actions: tuple[str, ...],
    changes: Sequence[Change] = (),
) -> tuple[DataFolder, StandIn]:
    """Makes a new example with a stand-in that has the actions, and none for the quiet one."""
    return with_stand_in(source, tmp_path, name, *actions, changes=changes)


def _check_inputs(home: Path, source: DataFolder, tmp_path: Path) -> None:
    """Lines 1 to 5: the input is empty, one empty line, one line, a line with CR, a console."""
    folder, _ = _quiet(source, tmp_path, "one")
    expected = result(0, quick_ok(TOMATO, PY))
    assert run_edit(home, folder, TOMATO, stdin=plain([])) == expected
    assert run_edit(home, folder, TOMATO, stdin=plain([""])) == expected
    zh = result(0, quick_ok(TOMATO, PY, zh=True))
    assert run_edit(home, folder, TOMATO, *ZH, stdin=plain([])) == zh
    stream = plain(["ok then", "second"])
    lines = [opened(TOMATO, PY), QUICK[0] + "ok then", *report(TOMATO, [], [])]
    assert run_edit(home, folder, TOMATO, stdin=stream) == result(0, lines)
    assert stream.readline() == "second\n"
    code, out, err = run_edit(home, folder, TOMATO, stdin=io.StringIO("x\r\n"))
    shown = opened(TOMATO, PY) + "\n" + QUICK[0] + "x\r\n" + "\n" + report(TOMATO, [], [])[1]
    assert (code, out, err) == (0, shown + "\n", "")
    code, out, err = run_edit(home, folder, TOMATO, stdin=terminal([""]))
    shown = opened(TOMATO, PY) + "\n" + QUICK[0] + "\n" + report(TOMATO, [], [])[1] + "\n"
    assert (code, out, err) == (0, shown, "")


def _check_flush(source: DataFolder, tmp_path: Path) -> None:
    """Line 6: the prompt is flushed before the read, with the first line before it."""
    folder, stand_in = _quiet(source, tmp_path, "six")
    out = FlushOut()
    reading = RecordingIn([""], out)
    context, _, err = new_context(
        Lang.EN, folder, Settings(editor=(PY, str(stand_in.script))), input=reading, out=out
    )
    assert EDIT_COMMAND.run(context, Arguments((TOMATO,))) == 0
    assert text_of(err) == ""
    assert len(reading.seen) == 1
    now, last = reading.seen[0]
    assert now == last
    assert now.endswith(QUICK[0])
    assert now.startswith(opened(TOMATO, PY) + "\n")


def _change_mapo(root: Path) -> None:
    """Replaces the Chinese name of ingredient 3 of ``mapo-tofu``, as you would in a window."""
    edit(root / "recipes" / "mapo-tofu.toml", "郫县豆瓣酱", "豆瓣酱")


def _delete_tomato(root: Path) -> None:
    """Deletes ``recipes/tomato-egg.toml``."""
    (root / "recipes" / "tomato-egg.toml").unlink()


def _check_changes_at_the_prompt(home: Path, source: DataFolder, tmp_path: Path) -> None:
    """Lines 7 and 8: a second program changes the recipe while ``edit`` waits for Enter."""
    folder, _ = _quiet(source, tmp_path, "seven")
    hooked = Hooked([""], folder.root, _change_mapo, 1)
    lines = [opened("mapo-tofu", PY), QUICK[0], *report("mapo-tofu", [MAPO_ERROR], [])]
    assert run_edit(home, folder, "mapo-tofu", stdin=hooked) == result(1, lines)
    folder, _ = _quiet(source, tmp_path, "eight")
    hooked = Hooked([""], folder.root, _delete_tomato, 1)
    shown = run_edit(home, folder, TOMATO, stdin=hooked)
    assert shown == result(1, [opened(TOMATO, PY), QUICK[0]], [gone(TOMATO)[0]])


def _check_same_text(home: Path, source: DataFolder, tmp_path: Path, sources: Sources) -> None:
    """Lines 9 and 10: the same text counts as no change, and a changed text does not."""
    expected = result(0, quick_ok(TOMATO, PY))
    for name, action in (("nine-a", ("same",)), ("nine-b", sources.copy("TOMATO_BOM"))):
        folder, _ = _quiet(source, tmp_path, name, action)
        assert run_edit(home, folder, TOMATO, stdin=plain([])) == expected, name
    for name, action in (("ten-a", sources.copy("TOMATO_CRLF")), ("ten-b", NOTE)):
        folder, _ = _quiet(source, tmp_path, name, action)
        assert run_edit(home, folder, TOMATO) == result(0, ok(TOMATO, PY)), name


def _check_problem_texts(home: Path, source: DataFolder, tmp_path: Path, sources: Sources) -> None:
    """Lines 11 and 12: a problem is a result of reading, so it counts as a text."""
    folder, _ = _quiet(source, tmp_path, "eleven", changes=(not_utf8,))
    lines = [opened("rice", PY), QUICK[0], *report("rice", [E_NOT_UTF8], [])]
    assert run_edit(home, folder, "rice", stdin=plain([])) == result(1, lines)
    fixed, _ = _quiet(source, tmp_path, "eleven-b", sources.copy("RICE_0"), changes=(not_utf8,))
    assert run_edit(home, fixed, "rice") == result(0, ok("rice", PY))
    folder, stand_in = _quiet(source, tmp_path, "twelve", changes=(folder_x,))
    lines = [opened("x", PY), QUICK[0], *report("x", [E_FOLDER], [])]
    assert run_edit(home, folder, "x", stdin=plain([])) == result(1, lines)
    assert stand_in.take() == [[str(folder.recipe_file("x"))]]


def test_f16_t19_an_editor_that_ends_at_once_gets_the_prompt_and_then_the_check(
    example_folder: DataFolder, tmp_path: Path
) -> None:
    """Twelve lines: the prompt, the input that answers it, and what counts as a change."""
    home = make_home(tmp_path)
    source = pristine(example_folder, tmp_path)
    sources = Sources(source, tmp_path)
    _check_inputs(home, source, tmp_path)
    _check_flush(source, tmp_path)
    _check_changes_at_the_prompt(home, source, tmp_path)
    _check_same_text(home, source, tmp_path, sources)
    _check_problem_texts(home, source, tmp_path, sources)
