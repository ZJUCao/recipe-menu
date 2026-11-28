"""Test of F16 for Ctrl+C: at the wait for the editor, and at the prompt of an editor that ended."""

import subprocess
from collections.abc import Mapping
from pathlib import Path

import pytest

from f05_support import make_home
from f13_support import pristine
from f15_support import Stopping
from f16_stand_in import PY, watch_popen
from f16_support import (
    NOTE,
    guard,  # noqa: F401 - the fixture that ``pytestmark`` applies
    new_context,
    recipe_bytes,
    run_edit,
    text_of,
    with_stand_in,
)
from f16_texts import QUICK, opened, result
from recipe_menu.app import Arguments
from recipe_menu.commands.edit import EDIT_COMMAND
from recipe_menu.datafile import DataFolder
from recipe_menu.lang import Lang
from recipe_menu.settings import Settings

pytestmark = pytest.mark.usefixtures("guard")

NOTE_LINE = b"# edited by the stand-in\n"


def _timeouts(count: int, then: BaseException) -> Mapping[int, BaseException]:
    """Gives the planned exceptions of the calls of ``wait``: timeouts, then the last one."""
    planned: dict[int, BaseException] = {
        index: subprocess.TimeoutExpired("editor", 0.5) for index in range(1, count + 1)
    }
    planned[count + 1] = then
    return planned


def _runs_on(
    home: Path,
    source: DataFolder,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    name: str,
    *,
    waits: int,
    argv: tuple[str, ...] = (),
) -> None:
    """Runs ``edit`` with a Ctrl+C at a wait, and checks that the editor runs on and ends.

    Args:
        home: The home folder.
        source: The pristine example.
        tmp_path: The folder of the case.
        monkeypatch: The fixture that replaces the start of the editor.
        name: The name of the new example.
        waits: The number of timeouts before the wait that raises ``KeyboardInterrupt``.
        argv: The words after the ID.
    """
    go = tmp_path / f"f16-go-{name}"
    folder, _ = with_stand_in(source, tmp_path, name, ("until", str(go)), NOTE)
    before = recipe_bytes(folder, "rice")
    record = watch_popen(monkeypatch, raising=_timeouts(waits, KeyboardInterrupt()))
    zh = bool(argv)
    try:
        shown = run_edit(home, folder, "rice", *argv)
        assert shown == result(130, [opened("rice", PY, zh=zh)])
        assert len(record.waits) == waits + 1
        assert {timeout for timeout, _ in record.waits} == {0.5}
        assert record.processes[0].poll() is None
        assert record.stops == []
        assert recipe_bytes(folder, "rice") == before
    finally:
        go.write_text("go", encoding="utf-8")
        code = record.finish() if record.processes else None
    if code is not None:
        assert code == 0
        assert recipe_bytes(folder, "rice") == before + NOTE_LINE


def test_f16_t20_ctrl_c_at_a_wait_goes_to_cli_and_leaves_the_editor_open(
    example_folder: DataFolder, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Lines 1 to 3: exit code 130, the first line only, and an editor that ends on its own."""
    home = make_home(tmp_path)
    source = pristine(example_folder, tmp_path)
    _runs_on(home, source, tmp_path, monkeypatch, "one", waits=0)
    _runs_on(home, source, tmp_path, monkeypatch, "two", waits=2)
    _runs_on(home, source, tmp_path, monkeypatch, "three", waits=0, argv=("--lang", "zh"))


def _check_prompt(home: Path, source: DataFolder, tmp_path: Path) -> None:
    """Line 4: Ctrl+C at the read of the prompt gives 130 after the prompt, and checks nothing."""
    folder, stand_in = with_stand_in(source, tmp_path, "four")
    before = recipe_bytes(folder, "rice")
    shown = run_edit(home, folder, "rice", stdin=Stopping([""], 1))
    assert shown == (130, opened("rice", PY) + "\n" + QUICK[0], "")
    assert recipe_bytes(folder, "rice") == before
    assert len(stand_in.take()) == 1


def test_f16_t20_ctrl_c_at_the_prompt_gives_130_after_the_prompt_and_checks_nothing(
    example_folder: DataFolder, tmp_path: Path
) -> None:
    """Line 4: the prompt is the last text of the output."""
    home = make_home(tmp_path)
    _check_prompt(home, pristine(example_folder, tmp_path), tmp_path)


def test_f16_t20_run_lets_keyboard_interrupt_go_on(
    example_folder: DataFolder, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Line 5: ``run`` raises ``KeyboardInterrupt`` at a wait and at the read of the prompt."""
    source = pristine(example_folder, tmp_path)
    go = tmp_path / "f16-go-five"
    folder, stand_in = with_stand_in(source, tmp_path, "five", ("until", str(go)), NOTE)
    record = watch_popen(monkeypatch, raising={1: KeyboardInterrupt()})
    settings = Settings(editor=(PY, str(stand_in.script)))
    context, out, _ = new_context(Lang.EN, folder, settings)
    try:
        with pytest.raises(KeyboardInterrupt):
            EDIT_COMMAND.run(context, Arguments(("rice",)))
        assert text_of(out) == opened("rice", PY) + "\n"
    finally:
        go.write_text("go", encoding="utf-8")
        if record.processes:
            record.finish()
    quiet, quiet_stand_in = with_stand_in(source, tmp_path, "five-quiet")
    quiet_settings = Settings(editor=(PY, str(quiet_stand_in.script)))
    context, out, _ = new_context(Lang.EN, quiet, quiet_settings, input=Stopping([""], 1))
    with pytest.raises(KeyboardInterrupt):
        EDIT_COMMAND.run(context, Arguments(("rice",)))
    assert text_of(out) == opened("rice", PY) + "\n" + QUICK[0]
