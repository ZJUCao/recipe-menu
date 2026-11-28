"""Tests of F16 for the end of the editor: an exit code other than 0, and a late end."""

import subprocess
import sys
import time
from pathlib import Path

import pytest

from f05_support import make_home
from f13_support import READ_SETTINGS, pristine, shop_faults
from f16_stand_in import PY, watch_popen
from f16_support import (
    NOTE,
    Sources,
    guard,  # noqa: F401 - the fixture that ``pytestmark`` applies
    recipe_bytes,
    run_edit,
    with_stand_in,
)
from f16_texts import editor_failed, ok, opened, result
from recipe_menu.datafile import DataFolder

pytestmark = pytest.mark.usefixtures("guard")

ZH = ("--lang", "zh")


def _failed(recipe_id: str, code: int, *, zh: bool = False) -> tuple[int, str, str]:
    """Gives the result of an editor that ended with a code: the first line, and the error."""
    return result(
        1,
        [opened(recipe_id, PY, zh=zh)],
        [editor_failed(PY, code)[1 if zh else 0]],
    )


def test_f16_t17_an_editor_that_ends_with_an_error_code_gives_editor_failed_and_no_check(
    example_folder: DataFolder, tmp_path: Path
) -> None:
    """Four lines: codes 3, 1, 2, and the code that the system gives for a signal."""
    home = make_home(tmp_path)
    source = pristine(example_folder, tmp_path)
    sources = Sources(source, tmp_path)
    folder, stand_in = with_stand_in(source, tmp_path, "one", ("exit", "3"))
    assert run_edit(home, folder, "rice") == _failed("rice", 3)
    assert run_edit(home, folder, "rice", *ZH) == _failed("rice", 3, zh=True)
    assert len(stand_in.take()) == 2
    folder, stand_in = with_stand_in(
        source, tmp_path, "two", sources.copy("TOMATO_COMMA"), ("exit", "1")
    )
    assert run_edit(home, folder, "tomato-egg") == _failed("tomato-egg", 1)
    assert recipe_bytes(folder, "tomato-egg") == sources.data("TOMATO_COMMA")
    assert len(stand_in.take()) == 1
    folder, stand_in = with_stand_in(source, tmp_path, "three", ("exit", "2"))
    assert run_edit(home, folder, "tomato-egg") == _failed("tomato-egg", 2)
    assert len(stand_in.take()) == 1
    folder, stand_in = with_stand_in(source, tmp_path, "four", ("kill",))
    killed = 15 if sys.platform == "win32" else -15
    assert run_edit(home, folder, "rice") == _failed("rice", killed)
    assert len(stand_in.take()) == 1


def test_f16_t18_an_editor_that_ends_late_takes_the_plain_way_with_steps_of_waiting(
    example_folder: DataFolder, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Line 1: 2.5 seconds with no prompt and no second read. Line 2: steps that time out."""
    home = make_home(tmp_path)
    source = pristine(example_folder, tmp_path)
    folder, stand_in = with_stand_in(source, tmp_path, "one", ("sleep", "2.5"))
    record = watch_popen(monkeypatch)
    with shop_faults(folder.root) as state:
        began = time.monotonic()
        shown = run_edit(home, folder, "tomato-egg")
        elapsed = time.monotonic() - began
    assert shown == result(0, ok("tomato-egg", PY))
    assert elapsed >= 2.5
    assert state.calls == [
        READ_SETTINGS,
        "read recipes/tomato-egg.toml",
        "read catalog.toml",
        "read recipes/tomato-egg.toml",
    ]
    assert state.listings == ["recipes", "recipes"]
    assert len(record.waits) >= 2
    assert {timeout for timeout, _ in record.waits} == {0.5}
    assert record.stops == []
    assert len(stand_in.take()) == 1
    other, _ = with_stand_in(source, tmp_path, "two", NOTE)
    expiring = {index: subprocess.TimeoutExpired("editor", 0.5) for index in (1, 2, 3)}
    steps = watch_popen(monkeypatch, raising=expiring)
    assert run_edit(home, other, "rice") == result(0, ok("rice", PY))
    assert len(steps.waits) >= 4
    assert {timeout for timeout, _ in steps.waits} == {0.5}
