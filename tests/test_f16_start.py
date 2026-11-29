"""Tests of F16 for the start of the editor: its arguments, its streams, and a start that fails."""

import contextlib
import ctypes
import errno
import sys
from collections.abc import Iterator
from pathlib import Path

import pytest

from f03_support import write
from f05_support import make_home
from f13_support import pristine
from f15_support import FlushOut, fresh
from f16_stand_in import PY, StandIn, new_stand_in, on_path, raise_popen, same_file, watch_popen
from f16_support import (
    NOTE,
    editor_v,
    guard,  # noqa: F401 - the fixture that ``pytestmark`` applies
    recipe_bytes,
    run_edit,
    with_stand_in,
)
from f16_texts import editor_not_started, ok, opened, result
from recipe_menu.datafile import DataFolder

pytestmark = pytest.mark.usefixtures("guard")

ZH = ("--lang", "zh")
OPTIONS = ("--a", "b c", "", "x\\y", "中文")


def _rice(folder: DataFolder) -> str:
    """Gives the full path of the file of ``rice``."""
    return str(folder.recipe_file("rice"))


def _check_arguments(home: Path, source: DataFolder, tmp_path: Path) -> None:
    """Lines 1 to 3: the options as words, a relative data folder, and a name with odd marks."""
    folder, stand_in = with_stand_in(source, tmp_path, "one", NOTE, options=OPTIONS)
    assert run_edit(home, folder, "rice") == result(0, ok("rice", PY))
    assert stand_in.take() == [[*OPTIONS, _rice(folder)]]
    root = tmp_path / "f16-cwd" / "data"
    relative, stand_in = with_stand_in(source, tmp_path, "f16-cwd/data", NOTE, label="two")
    assert run_edit(home, None, "rice", "--data", "data") == result(0, ok("rice", PY))
    assert stand_in.take() == [[str(root / "recipes" / "rice.toml")]]
    assert relative.root == root
    odd, stand_in = with_stand_in(
        source, tmp_path, "数据 文件夹 a&b ^c %PATH%", NOTE, label="three"
    )
    assert run_edit(home, odd, "rice") == result(0, ok("rice", PY))
    assert stand_in.take() == [[_rice(odd)]]


def _check_named(
    home: Path, source: DataFolder, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Lines 4 and 5: a named stand-in on the ``PATH``, and one given by its full path."""
    stand_in = new_stand_in(tmp_path, "four", NOTE)
    on_path(monkeypatch, stand_in.named("stand-in-editor"))
    folder = fresh(source, tmp_path, "数据 文件夹", editor_v('"stand-in-editor --wait"'))
    assert run_edit(home, folder, "rice") == result(0, ok("rice", "stand-in-editor"))
    assert run_edit(home, folder, "rice", *ZH) == result(0, ok("rice", "stand-in-editor", zh=True))
    assert stand_in.take() == [["--wait", _rice(folder)]] * 2
    tools = tmp_path / "f16 tools"
    other = new_stand_in(tmp_path, "five", NOTE)
    other.named("ed", into=tools)
    program = str(tools / "ed")
    five = fresh(source, tmp_path, "five", editor_v(f"'\"{program}\" -w'"))
    assert run_edit(home, five, "rice") == result(0, ok("rice", program))
    assert other.take() == [["-w", _rice(five)]]


def test_f16_t15_edit_starts_the_editor_with_its_options_and_the_full_path_of_the_file(
    example_folder: DataFolder, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Lines 1 to 5: the list that the editor gets, whatever its folders hold."""
    home = make_home(tmp_path)
    source = pristine(example_folder, tmp_path)
    _check_arguments(home, source, tmp_path)
    _check_named(home, source, tmp_path, monkeypatch)


def test_f16_t15_the_editor_gets_the_environment_the_folder_and_the_output_of_the_process(
    example_folder: DataFolder,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capfd: pytest.CaptureFixture[str],
) -> None:
    """Line 6: no environment, folder, or stream is passed, and the editor's output stays out."""
    home = make_home(tmp_path)
    monkeypatch.setenv("F16_MARK", "mark-16")
    folder, stand_in = with_stand_in(
        pristine(example_folder, tmp_path), tmp_path, "six", ("say", "stand-in-ran"), NOTE
    )
    capfd.readouterr()
    assert run_edit(home, folder, "rice") == result(0, ok("rice", PY))
    runs = stand_in.runs()
    assert [run.args for run in runs] == [[_rice(folder)]]
    assert same_file(runs[0].cwd, str(Path.cwd()))
    assert runs[0].mark == "mark-16"
    assert "stand-in-ran" in capfd.readouterr().out.splitlines()


def test_f16_t15_the_first_line_is_written_and_flushed_after_the_start_before_the_wait(
    example_folder: DataFolder, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Line 7: out is empty at the start, and holds the first line at the first wait."""
    home = make_home(tmp_path)
    folder, _ = with_stand_in(pristine(example_folder, tmp_path), tmp_path, "seven", NOTE)
    out = FlushOut()
    record = watch_popen(monkeypatch, out)
    code, text, err = run_edit(home, folder, "rice", out=out)
    assert (code, err) == (0, "")
    assert text == result(0, ok("rice", PY))[1]
    assert record.starts == [""]
    assert len(record.processes) == 1
    assert record.waits[0][1] == opened("rice", PY) + "\n"


@contextlib.contextmanager
def _no_system_dialog() -> Iterator[None]:
    """Keeps Windows from opening a modal box for a start that it refuses.

    A text file named like a program makes ``CreateProcess`` open an "Unsupported 16-Bit
    Application" box and wait for a click, unless the process error mode has
    ``SEM_FAILCRITICALERRORS`` set. The mode is set around one start and then restored. Other
    systems need nothing.
    """
    if sys.platform != "win32":
        yield
        return
    sem_failcriticalerrors = 0x0001
    kernel32 = ctypes.windll.kernel32  # type: ignore[attr-defined,unused-ignore]
    old = kernel32.SetErrorMode(sem_failcriticalerrors)
    try:
        yield
    finally:
        kernel32.SetErrorMode(old)


def _check_bogus(home: Path, source: DataFolder, tmp_path: Path) -> None:
    """Line 1: a file that the system cannot run gives its own reason."""
    bogus = tmp_path / "f16-bogus" / "bogus.exe"
    write(bogus, "not a program\n")
    bogus.chmod(0o755)
    folder = fresh(source, tmp_path, "one", editor_v(f"'\"{bogus}\"'"))
    prefixes = (
        f'Cannot start the editor "{bogus}". The system says: ',
        f"无法启动编辑器“{bogus}”。系统提示：",
    )
    for argv, prefix in (((), prefixes[0]), (ZH, prefixes[1])):
        with _no_system_dialog():
            code, out, err = run_edit(home, folder, "rice", *argv)
        lines = err.splitlines()
        assert (code, out, len(lines)) == (1, "", 1)
        assert lines[0].startswith(prefix)
        assert len(lines[0]) > len(prefix)
    assert recipe_bytes(folder, "rice") == recipe_bytes(source, "rice")


ERRORS = [
    (PermissionError(errno.EACCES, "Access is denied"), "Access is denied"),
    (OSError(errno.ENOEXEC, "Exec format error"), "Exec format error"),
    (OSError(), "OSError"),
    (FileNotFoundError(), "FileNotFoundError"),
]


def _check_raising(
    home: Path, source: DataFolder, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> StandIn:
    """Lines 2 and 3: a start that raises ``OSError``, with the reason of the error."""
    folder, stand_in = with_stand_in(source, tmp_path, "two", NOTE)
    script = str(stand_in.script)
    for error, reason in ERRORS:
        calls = raise_popen(monkeypatch, error)
        shown = result(1, err=[editor_not_started(PY, reason)[0]])
        assert run_edit(home, folder, "rice") == shown, reason
        assert len(calls) == 1
        assert same_file(calls[0][0], PY)
        assert calls[0][1:] == [script, _rice(folder)]
    raise_popen(monkeypatch, ERRORS[0][0])
    zh = run_edit(home, folder, "rice", *ZH)
    assert zh == result(1, err=[editor_not_started(PY, "Access is denied")[1]])
    assert recipe_bytes(folder, "rice") == recipe_bytes(source, "rice")
    return stand_in


def test_f16_t16_a_start_that_fails_gives_the_reason_of_the_system_and_checks_nothing(
    example_folder: DataFolder, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Three lines: a file that cannot run, and each ``OSError`` of a start."""
    home = make_home(tmp_path)
    source = pristine(example_folder, tmp_path)
    _check_bogus(home, source, tmp_path)
    stand_in = _check_raising(home, source, tmp_path, monkeypatch)
    assert stand_in.take() == []
