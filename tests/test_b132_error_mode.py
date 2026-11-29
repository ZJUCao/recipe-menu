"""Reproduction tests of bug B132: the thread's error mode around the start of the editor.

On Windows, ``edit`` must hold ``SEM_FAILCRITICALERRORS`` in the error mode of its thread while
``Popen`` runs, so that a file that is not a program raises ``OSError`` and opens no box (F16
design, choice 4). The tests replace ``ctypes.WinDLL`` by a fake whose ``kernel32`` keeps a mode,
so they run on Linux and start no real file that is not a program.
"""

import ctypes
import errno
import io
import subprocess
import time
from pathlib import Path
from typing import Any

import pytest

from f05_support import make_home
from f13_support import pristine
from f16_stand_in import PY, REAL_POPEN, StandIn
from f16_support import (
    NOTE,
    guard,  # noqa: F401 - the fixture that ``pytestmark`` applies
    run_edit,
    with_stand_in,
)
from f16_texts import editor_not_started, ok, result
from recipe_menu.datafile import DataFolder

pytestmark = pytest.mark.usefixtures("guard")

START = 0x8000
FLAG = 0x0001


class FakeKernel:
    """A ``kernel32`` that keeps the error mode of the thread.

    Attributes:
        mode: The mode now.
        calls: Each call, as ``("get",)`` or ``("set", mode)``.
        refuse: When true, ``SetThreadErrorMode`` changes nothing and gives 0.
        refuse_nth: The number (from 1) of the one set that changes nothing and gives 0, or
            ``None`` for none.
    """

    def __init__(
        self, refuse: bool = False, mode: int = START, refuse_nth: int | None = None
    ) -> None:
        """Starts with the given mode, ``0x8000`` unless the case says another."""
        self.mode = mode
        self.calls: list[tuple[Any, ...]] = []
        self.refuse = refuse
        self.refuse_nth = refuse_nth

    def GetThreadErrorMode(self) -> int:  # noqa: N802 - the name of the Windows function
        """Gives the mode."""
        self.calls.append(("get",))
        return self.mode

    def SetThreadErrorMode(self, mode: int, old: object) -> int:  # noqa: N802
        """Stores the mode and gives 1, or gives 0 when the case makes it refuse."""
        sets = sum(1 for call in self.calls if call[0] == "set") + 1
        self.calls.append(("set", mode))
        assert old is None
        if self.refuse or sets == self.refuse_nth:
            return 0
        self.mode = mode
        return 1


class ModeOut(io.StringIO):
    """An output stream that records the mode of the fake kernel at each write.

    Attributes:
        kernel: The fake kernel.
        modes: The mode at each write.
    """

    def __init__(self, kernel: FakeKernel) -> None:
        """Keeps the kernel."""
        super().__init__()
        self.kernel = kernel
        self.modes: list[int] = []

    def write(self, text: str, /) -> int:
        """Records the mode and writes the text."""
        self.modes.append(self.kernel.mode)
        return super().write(text)


def _install_kernel(monkeypatch: pytest.MonkeyPatch, kernel: FakeKernel) -> list[str]:
    """Sets ``ctypes.WinDLL`` to a fake that gives the kernel, and gives the names it was asked."""
    names: list[str] = []

    def win_dll(name: str, *rest: object, **named: object) -> FakeKernel:
        """Records the name and gives the fake kernel."""
        names.append(name)
        return kernel

    monkeypatch.setattr(ctypes, "WinDLL", win_dll, raising=False)
    return names


def _record_start(
    monkeypatch: pytest.MonkeyPatch, kernel: FakeKernel, waits: list[int] | None = None
) -> list[int]:
    """Replaces ``Popen`` by one that records the mode at its call and starts the editor.

    Args:
        monkeypatch: The fixture that undoes the change.
        kernel: The fake kernel.
        waits: When given, the list that gets the mode at each call of ``wait``.

    Returns:
        The list that gets the mode at each call of ``Popen``.
    """
    seen: list[int] = []

    class Recording(REAL_POPEN):  # type: ignore[valid-type, misc]
        """The real Popen that records the mode of the fake kernel."""

        def __init__(self, *args: Any, **kwargs: Any) -> None:
            """Records the mode and starts the process."""
            seen.append(kernel.mode)
            super().__init__(*args, **kwargs)

        def wait(self, timeout: float | None = None) -> int:
            """Records the mode and waits."""
            if waits is not None:
                waits.append(kernel.mode)
            return super().wait(timeout=timeout)  # type: ignore[no-any-return]

    monkeypatch.setattr(subprocess, "Popen", Recording)
    return seen


class _ReasonError(OSError):
    """An ``OSError`` whose reason is the mode of the fake kernel when it is read."""

    kernel: FakeKernel

    @property  # type: ignore[override]
    def strerror(self) -> str:
        """Gives the mode at the time of the read."""
        return f"mode {self.kernel.mode:#06x}"


def _setup(example_folder: DataFolder, tmp_path: Path) -> tuple[Path, DataFolder, StandIn]:
    """Makes the home folder, a data folder, and a stand-in that appends a note to the recipe."""
    home = make_home(tmp_path)
    folder, stand_in = with_stand_in(pristine(example_folder, tmp_path), tmp_path, "b132", NOTE)
    return home, folder, stand_in


def test_b132_the_flag_is_set_while_popen_runs_and_removed_after_and_no_windll_changes_nothing(
    example_folder: DataFolder, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The mode is 0x8001 during ``Popen`` and 0x8000 before the first line and during the wait.

    A second run without ``WinDLL`` calls no ``kernel32`` and changes no mode.
    """
    home, folder, stand_in = _setup(example_folder, tmp_path)
    kernel = FakeKernel()
    names = _install_kernel(monkeypatch, kernel)
    waits: list[int] = []
    seen = _record_start(monkeypatch, kernel, waits)
    out = ModeOut(kernel)
    assert run_edit(home, folder, "rice", out=out) == result(0, ok("rice", PY))
    assert seen == [START | FLAG]
    assert out.modes
    assert set(out.modes) == {START}
    assert waits
    assert set(waits) == {START}
    assert kernel.mode == START
    assert names == ["kernel32"]
    first_run = [("get",), ("set", START | FLAG), ("set", START)]
    assert kernel.calls == first_run
    assert len(stand_in.take()) == 1
    monkeypatch.delattr(ctypes, "WinDLL", raising=False)
    again = _record_start(monkeypatch, kernel)
    assert run_edit(home, folder, "rice") == result(0, ok("rice", PY))
    assert again == [START]
    assert kernel.calls == first_run
    assert names == ["kernel32"]
    assert len(stand_in.take()) == 1


def test_b132_a_mode_that_has_the_flag_already_gets_it_back_the_same(
    example_folder: DataFolder, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """From 0x8001, ``Popen`` runs with 0x8001, and the old mode 0x8001 is put back."""
    home, folder, stand_in = _setup(example_folder, tmp_path)
    kernel = FakeKernel(mode=START | FLAG)
    _install_kernel(monkeypatch, kernel)
    seen = _record_start(monkeypatch, kernel)
    assert run_edit(home, folder, "rice") == result(0, ok("rice", PY))
    assert seen == [START | FLAG]
    assert kernel.mode == START | FLAG
    assert kernel.calls == [("get",), ("set", START | FLAG), ("set", START | FLAG)]
    assert len(stand_in.take()) == 1


def test_b132_a_start_that_raises_oserror_has_the_flag_during_the_call_and_not_after(
    example_folder: DataFolder, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The mode is back to 0x8000 before the message is made, and the exit code is 1."""
    home, folder, stand_in = _setup(example_folder, tmp_path)
    kernel = FakeKernel()
    _install_kernel(monkeypatch, kernel)
    during: list[int] = []

    class ReasonError(_ReasonError):
        """The error of this case."""

    ReasonError.kernel = kernel

    def popen(*args: object, **named: object) -> None:
        """Records the mode and raises."""
        during.append(kernel.mode)
        raise ReasonError(errno.ENOEXEC, "unused")

    monkeypatch.setattr(subprocess, "Popen", popen)
    shown = result(1, err=[editor_not_started(PY, f"mode {START:#06x}")[0]])
    assert run_edit(home, folder, "rice") == shown
    assert during == [START | FLAG]
    assert kernel.mode == START
    assert kernel.calls == [("get",), ("set", START | FLAG), ("set", START)]
    assert stand_in.take() == []


def test_b132_an_interrupt_in_popen_gives_130_and_puts_the_mode_back(
    example_folder: DataFolder, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A ``KeyboardInterrupt`` from ``Popen`` ends in 130, with the old mode put back."""
    home, folder, stand_in = _setup(example_folder, tmp_path)
    kernel = FakeKernel()
    _install_kernel(monkeypatch, kernel)
    during: list[int] = []

    def popen(*args: object, **named: object) -> None:
        """Records the mode and raises ``KeyboardInterrupt``."""
        during.append(kernel.mode)
        raise KeyboardInterrupt

    monkeypatch.setattr(subprocess, "Popen", popen)
    assert run_edit(home, folder, "rice") == result(130)
    assert during == [START | FLAG]
    assert kernel.mode == START
    assert kernel.calls == [("get",), ("set", START | FLAG), ("set", START)]
    assert stand_in.take() == []


def test_b132_a_refused_change_starts_the_editor_and_asks_once_without_a_second_call(
    example_folder: DataFolder, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """When ``SetThreadErrorMode`` gives 0, ``edit`` starts anyway and puts nothing back."""
    home, folder, stand_in = _setup(example_folder, tmp_path)
    kernel = FakeKernel(refuse=True)
    _install_kernel(monkeypatch, kernel)
    seen = _record_start(monkeypatch, kernel)
    assert run_edit(home, folder, "rice") == result(0, ok("rice", PY))
    assert kernel.calls == [("get",), ("set", START | FLAG)]
    assert seen == [START]
    assert kernel.mode == START
    assert len(stand_in.take()) == 1


def test_b132_a_refused_restore_alone_changes_no_line_and_the_editor_starts(
    example_folder: DataFolder, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """When only the second ``SetThreadErrorMode`` gives 0, ``edit`` ends as it would otherwise."""
    home, folder, stand_in = _setup(example_folder, tmp_path)
    kernel = FakeKernel(refuse_nth=2)
    _install_kernel(monkeypatch, kernel)
    seen = _record_start(monkeypatch, kernel)
    assert run_edit(home, folder, "rice") == result(0, ok("rice", PY))
    assert seen == [START | FLAG]
    assert kernel.calls == [("get",), ("set", START | FLAG), ("set", START)]
    assert len(stand_in.take()) == 1


def test_b132_the_clock_starts_after_the_flag_is_set_and_stops_after_it_is_removed(
    example_folder: DataFolder, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """``time.monotonic`` is read with 0x8001 before ``Popen`` and with 0x8000 at the end."""
    home, folder, stand_in = _setup(example_folder, tmp_path)
    kernel = FakeKernel()
    _install_kernel(monkeypatch, kernel)
    modes: list[int] = []
    real_monotonic = time.monotonic

    def monotonic() -> float:
        """Records the mode and gives the real clock."""
        modes.append(kernel.mode)
        return real_monotonic()

    monkeypatch.setattr(time, "monotonic", monotonic)
    assert run_edit(home, folder, "rice") == result(0, ok("rice", PY))
    assert modes == [START | FLAG, START]
    assert len(stand_in.take()) == 1
