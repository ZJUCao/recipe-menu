"""The stand-in editors of the F16 tests, the named programs, and the replaced start of a program.

A stand-in editor is a Python script that changes a recipe's file as a case asks and then ends,
with a record of its runs in a folder of its own. A named stand-in is a program that a search of
the ``PATH`` finds and that runs such a script. The module also replaces the start of a program
by one that watches the calls of the command, or by one that raises. It starts no real editor and
calls no interface of F16 when it is imported. The guard and the calls are in ``f16_support``.
"""

import io
import json
import subprocess
import sys
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import pytest

from f03_support import put_bytes
from f15_support import FlushOut

type Action = tuple[str, ...]

PY = sys.executable
WINDOWS = sys.platform == "win32"

# The real Popen, taken before any case replaces it.
REAL_POPEN = subprocess.Popen

# ---------------------------------------------------------------- the stand-in editor

_SCRIPT = '''\
import json
import os
import shutil
import signal
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ARGS = sys.argv[1:]


def _record() -> None:
    """Appends the arguments, the current folder, and the mark of this run."""
    run = {"args": ARGS, "cwd": os.getcwd(), "mark": os.environ.get("F16_MARK")}
    with (HERE / "runs.jsonl").open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(run, ensure_ascii=False) + "\\n")


def _act(action: list[str], target: Path) -> None:
    """Takes one action."""
    name, rest = action[0], action[1:]
    if name == "sleep":
        time.sleep(float(rest[0]))
    elif name == "until":
        deadline = time.monotonic() + 30
        while not Path(rest[0]).exists():
            if time.monotonic() > deadline:
                sys.exit(9)
            time.sleep(0.05)
    elif name == "replace":
        data = target.read_bytes()
        old = rest[0].encode("utf-8")
        if old not in data:
            sys.exit(9)
        target.write_bytes(data.replace(old, rest[1].encode("utf-8"), 1))
    elif name == "copy":
        Path(rest[1] if len(rest) > 1 else target).write_bytes(Path(rest[0]).read_bytes())
    elif name == "same":
        target.write_bytes(target.read_bytes())
    elif name == "note":
        with target.open("ab") as handle:
            handle.write(b"# edited by the stand-in\\n")
    elif name == "delete":
        target.unlink()
    elif name == "rename":
        target.rename(target.with_name(rest[0]))
    elif name == "entry":
        (target.parent / rest[0]).write_bytes(b"mine\\n")
    elif name == "drop-folder":
        shutil.rmtree(target.parent)
    elif name == "say":
        sys.stdout.write(rest[0] + "\\n")
        sys.stdout.flush()
    elif name == "exit":
        sys.exit(int(rest[0]))
    elif name == "kill":
        os.kill(os.getpid(), signal.SIGTERM)


def main() -> None:
    """Records the run, takes the actions in order, and ends with exit code 0."""
    _record()
    actions = json.loads((HERE / "actions.json").read_text(encoding="utf-8"))
    target = Path(ARGS[-1]) if ARGS else Path()
    for action in actions:
        _act(action, target)


main()
'''


@dataclass(frozen=True)
class Run:
    """One run of a stand-in editor.

    Attributes:
        args: The arguments that it got after its script.
        cwd: Its current folder.
        mark: The value of the environment variable ``F16_MARK``, or ``None``.
    """

    args: list[str]
    cwd: str
    mark: str | None


class StandIn:
    """A stand-in editor in a folder of its own, outside the data folder and the home folder.

    Attributes:
        folder: The folder that holds the script, the file of its actions, and the record.
        script: The path of the script.
    """

    def __init__(self, folder: Path) -> None:
        """Makes the folder and the script, with no actions."""
        folder.mkdir(parents=True)
        self.folder = folder
        self.script = folder / "stand_in.py"
        self.script.write_text(_SCRIPT, encoding="utf-8")
        self.act()

    def act(self, *actions: Action) -> None:
        """Writes the actions of the next runs. No action makes the quiet stand-in."""
        text = json.dumps([list(action) for action in actions], ensure_ascii=False)
        (self.folder / "actions.json").write_text(text, encoding="utf-8")

    def line(self, *options: str) -> str:
        """Gives the value of ``editor`` in TOML: the test's Python, the script, and the options."""
        words = " ".join(f'"{word}"' for word in (PY, str(self.script), *options))
        return f"'{words}'"

    def named(self, name: str, into: Path | None = None) -> Path:
        """Makes a program of this name that runs the stand-in, and gives its folder.

        Args:
            name: The name without an extension. It is ``NAME.cmd`` on Windows.
            into: The folder to make the program in, the folder of the stand-in when ``None``.
        """
        folder = self.folder if into is None else into
        folder.mkdir(parents=True, exist_ok=True)
        if WINDOWS:
            text = f'@"{PY}" "{self.script}" %*\r\n'
            put_bytes(folder / f"{name}.cmd", text.encode("utf-8"))
        else:
            file = folder / name
            put_bytes(file, f"#!/bin/sh\nexec '{PY}' '{self.script}' \"$@\"\n".encode())
            file.chmod(0o755)
        return folder

    def runs(self) -> list[Run]:
        """Gives each run since the last call of ``take``, without removing them."""
        record = self.folder / "runs.jsonl"
        if not record.exists():
            return []
        lines = record.read_text(encoding="utf-8").splitlines()
        return [Run(**json.loads(line)) for line in lines]

    def take(self) -> list[list[str]]:
        """Gives the arguments of each run since the last call, and forgets those runs."""
        found = [run.args for run in self.runs()]
        (self.folder / "runs.jsonl").unlink(missing_ok=True)
        return found


def new_stand_in(tmp_path: Path, label: str, *actions: Action) -> StandIn:
    """Makes a stand-in editor at ``tmp_path / "f16-stand-ins" / label`` with its actions."""
    stand_in = StandIn(tmp_path / "f16-stand-ins" / label)
    stand_in.act(*actions)
    return stand_in


def on_path(monkeypatch: pytest.MonkeyPatch, folder: Path) -> None:
    """Sets ``PATH`` to the folder alone."""
    monkeypatch.setenv("PATH", str(folder))


# ---------------------------------------------------------------- the start of the editor


class WatchRecord:
    """What the watching Popen saw.

    Attributes:
        processes: Each process that it started.
        starts: For each start, the text of the output stream at that time.
        waits: For each call of ``wait``, its timeout and the text of the output stream at its
            last flush.
        stops: Each call of ``kill``, ``terminate``, and ``send_signal``.
    """

    def __init__(self, out: io.StringIO | None) -> None:
        """Makes an empty record for the output stream that it watches."""
        self._out = out
        self.processes: list[Any] = []
        self.starts: list[str] = []
        self.waits: list[tuple[float | None, str]] = []
        self.stops: list[str] = []

    def last_flush(self) -> str:
        """Gives the text of the output stream at its last flush, or the empty text."""
        return self._out.last if isinstance(self._out, FlushOut) else ""

    def text(self) -> str:
        """Gives the text of the output stream now."""
        return "" if self._out is None else self._out.getvalue()

    def finish(self, timeout: float = 30) -> int:
        """Waits for the first process to end with the real wait, and gives its exit code."""
        return REAL_POPEN.wait(self.processes[0], timeout=timeout)


def watch_popen(
    monkeypatch: pytest.MonkeyPatch,
    out: io.StringIO | None = None,
    raising: Mapping[int, BaseException] | None = None,
) -> WatchRecord:
    """Replaces ``subprocess.Popen`` by a subclass that starts the editor and records the calls.

    Args:
        monkeypatch: The fixture that undoes the change.
        out: The output stream of the case, whose text it records at each start and wait.
        raising: For the k-th call of ``wait``, counted from 1, the exception to raise at once
            in place of waiting. Every other call waits as the real one does.

    Returns:
        The record.
    """
    record = WatchRecord(out)
    real = REAL_POPEN
    planned = dict(raising or {})

    class Watching(real):  # type: ignore[valid-type, misc]
        """The real Popen that records its start, its waits, and its stops."""

        def __init__(self, *args: Any, **kwargs: Any) -> None:
            """Records the output stream, starts the process, and records it."""
            record.starts.append(record.text())
            super().__init__(*args, **kwargs)
            record.processes.append(self)

        def wait(self, timeout: float | None = None) -> int:
            """Records the call, raises the exception that was planned, or waits."""
            record.waits.append((timeout, record.last_flush()))
            if len(record.waits) in planned:
                raise planned[len(record.waits)]
            return super().wait(timeout)

        def kill(self) -> None:
            """Records the call, and passes it on."""
            record.stops.append("kill")
            super().kill()

        def terminate(self) -> None:
            """Records the call, and passes it on."""
            record.stops.append("terminate")
            super().terminate()

        def send_signal(self, sig: int) -> None:
            """Records the call, and passes it on."""
            record.stops.append("send_signal")
            super().send_signal(sig)

    monkeypatch.setattr(subprocess, "Popen", Watching)
    return record


def raise_popen(monkeypatch: pytest.MonkeyPatch, error: BaseException) -> list[list[str]]:
    """Replaces ``subprocess.Popen`` by a function that records its list and raises the error.

    Returns:
        The list of the calls, each the list of arguments that the call got.
    """
    calls: list[list[str]] = []

    def popen(args: Sequence[str], *rest: object, **named: object) -> None:
        """Records the call, and raises."""
        calls.append([str(item) for item in args])
        raise error

    monkeypatch.setattr(subprocess, "Popen", popen)
    return calls


def same_file(left: str, right: str) -> bool:
    """Tells whether two paths name the same file."""
    return Path(left).samefile(right)
