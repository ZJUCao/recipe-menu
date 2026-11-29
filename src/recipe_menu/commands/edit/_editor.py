"""Finding and starting the editor, waiting for it, and the pause after it ended at once."""

import time
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Any

from recipe_menu.app import Context
from recipe_menu.commands.edit.messages import (
    EDITOR_NOT_FOUND,
    EDITOR_NOT_STARTED,
    OPENED_IN_EDITOR,
    OPENED_IN_NOTEPAD,
    QUICK_EXIT,
)

if TYPE_CHECKING:
    import subprocess

# The length of one step of waiting, in seconds. A wait of this length lets Ctrl+C through.
WAIT_STEP = 0.5

# The Windows flag that makes a start of a file that is not a program fail instead of opening a box.
SEM_FAILCRITICALERRORS = 0x0001


def _hold_flag() -> "tuple[Any, int] | None":
    """Sets ``SEM_FAILCRITICALERRORS`` in the error mode of this thread, on Windows only.

    Returns:
        ``(kernel32, old mode)`` when the set gave a nonzero result, so that the mode can be put
        back. ``None`` when ``ctypes.WinDLL`` does not exist or the set gave 0.
    """
    import ctypes  # noqa: PLC0415 - only the start of the editor needs it

    win_dll = getattr(ctypes, "WinDLL", None)
    if win_dll is None:
        return None
    kernel32 = win_dll("kernel32")
    old = kernel32.GetThreadErrorMode()
    if kernel32.SetThreadErrorMode(old | SEM_FAILCRITICALERRORS, None) == 0:
        return None
    return kernel32, old


def _release_flag(held: "tuple[Any, int] | None") -> None:
    """Puts the old error mode of the thread back, and ignores the result.

    Args:
        held: What ``_hold_flag`` gave.
    """
    if held is not None:
        held[0].SetThreadErrorMode(held[1], None)


@dataclass(frozen=True, slots=True)
class Ended:
    """How an editor ended.

    Attributes:
        code: The exit code of the editor.
        seconds: The seconds from just before the start of the editor to the end of the wait.
    """

    code: int
    seconds: float


def find_editor(context: Context) -> str | None:
    """Finds the program of the editor with ``shutil.which``.

    Args:
        context: The settings, which name the editor, the language, and the error stream.

    Returns:
        What ``shutil.which`` gave for ``context.settings.editor[0]``. When it gave ``None``, the
        line ``EDITOR_NOT_FOUND`` has gone to ``context.err`` and the result is ``None``.
    """
    import shutil  # noqa: PLC0415 - only this command needs it, and it loads slowly

    program = context.settings.editor[0]
    found = shutil.which(program)
    if found is None:
        context.err.write(EDITOR_NOT_FOUND.render(context.lang, editor=program) + "\n")
    return found


def _start(
    context: Context, found: str, path: Path
) -> "tuple[subprocess.Popen[bytes] | None, float]":
    """Starts the editor with the recipe's full path as its last argument.

    The error mode of the thread has ``SEM_FAILCRITICALERRORS`` only while ``Popen`` runs. The
    clock starts after the mode is set and before ``Popen``.

    Args:
        context: The settings, which give the options, the language, and the error stream.
        found: The program that ``shutil.which`` found.
        path: The full path of the recipe's file.

    Returns:
        The process and the start of the clock. When ``Popen`` raised ``OSError``, the line
        ``EDITOR_NOT_STARTED`` has gone to ``context.err`` and the process is ``None``.
    """
    import subprocess  # noqa: PLC0415 - only this command needs it, and it loads slowly

    held = _hold_flag()
    began = time.monotonic()
    try:
        try:
            command = [found, *context.settings.editor[1:], str(path)]
            process = subprocess.Popen(command)  # noqa: S603
        finally:
            _release_flag(held)
    except OSError as error:
        reason = error.strerror or type(error).__name__
        program = context.settings.editor[0]
        context.err.write(
            EDITOR_NOT_STARTED.render(context.lang, editor=program, reason=reason) + "\n"
        )
        return None, began
    return process, began


def _write_first_line(context: Context, path: Path) -> None:
    """Writes the line that says the editor opened the file, and flushes ``context.out``.

    Args:
        context: The language, the data folder, the settings, and the output stream.
        path: The full path of the recipe's file.
    """
    file = str(context.folder.relative(path))
    if context.settings.editor == ("notepad",):
        line = OPENED_IN_NOTEPAD.render(context.lang, file=file)
    else:
        line = OPENED_IN_EDITOR.render(context.lang, file=file, editor=context.settings.editor[0])
    context.out.write(line + "\n")
    context.out.flush()


def _wait(process: "subprocess.Popen[bytes]") -> int:
    """Waits until the process ends, in steps of half a second.

    Args:
        process: The editor's process.

    Returns:
        The exit code of the process.
    """
    import subprocess  # noqa: PLC0415 - only this command needs it, and it loads slowly

    while True:
        try:
            return process.wait(timeout=WAIT_STEP)
        except subprocess.TimeoutExpired:
            continue


def run_editor(context: Context, found: str, path: Path) -> Ended | int:
    """Starts the editor, writes the first line, and waits until the editor ends.

    Args:
        context: The language, the data folder, the settings, and the streams.
        found: The program that ``shutil.which`` found.
        path: The full path of the recipe's file.

    Returns:
        How the editor ended, or 1 when it could not start, after its line went to
        ``context.err``.
    """
    process, began = _start(context, found, path)
    if process is None:
        return 1
    _write_first_line(context, path)
    code = _wait(process)
    return Ended(code, time.monotonic() - began)


def pause_for_enter(context: Context) -> None:
    """Writes the prompt of an editor that ended at once, and reads one line.

    It writes ``QUICK_EXIT`` to ``context.out`` and flushes it, then reads one line with
    ``context.input.readline()``. When the input is not a terminal, it writes the line that it
    read, without the LF at its end, and a line break.

    Args:
        context: The language, the output stream, and the input stream.
    """
    context.out.write(QUICK_EXIT.render(context.lang))
    context.out.flush()
    line = context.input.readline()
    if not context.input.isatty():
        context.out.write(f"{line.removesuffix(chr(10))}\n")
