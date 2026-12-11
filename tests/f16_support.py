"""Helpers that the F16 tests share: the guard, the calls, the source files, and the changes.

The module keeps every test away from a real editor with a guard, runs the command line and the
command with a watched input, holds the files that the stand-ins copy, and the named changes of
the data folders. It also checks the problems that the settings reader gives, with the list
of keys of an unknown key checked by its start. Nothing here calls an interface of F16 when the
module is imported, so the test files import against the mock and against a broken
implementation. The stand-ins are in ``f16_stand_in`` and the expected texts in ``f16_texts``.
"""

import io
import re
import sys
from collections.abc import Callable, Sequence
from datetime import date
from pathlib import Path
from random import Random
from typing import Any, TextIO

import pytest

from f03_support import put_bytes
from f05_support import copy_example
from f05_texts import KEYS_MARK, Msg, Result
from f07_changes import append, catalog_brace
from f15_support import Watched
from f16_stand_in import Action, StandIn, new_stand_in
from f16_texts import FIVE_KEYS
from recipe_menu.app import Context
from recipe_menu.cli import main
from recipe_menu.datafile import DataFolder, Problem, Severity
from recipe_menu.lang import BiText, Lang
from recipe_menu.settings import Settings, read_settings
from recipe_menu.text import and_list

type Change = Callable[[Path], None]

WINDOWS = sys.platform == "win32"
TODAY = date(2026, 11, 10)

# ---------------------------------------------------------------- the guard


@pytest.fixture
def guard(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Keeps a real editor from starting: an empty ``PATH`` and an empty current folder.

    On Windows it also sets ``PATHEXT`` to the four usual extensions, so a test that runs the
    command without the key ``editor`` finds no program on either system.
    """
    path = tmp_path / "f16-path"
    cwd = tmp_path / "f16-cwd"
    path.mkdir()
    cwd.mkdir()
    monkeypatch.setenv("PATH", str(path))
    monkeypatch.chdir(cwd)
    if WINDOWS:
        monkeypatch.setenv("PATHEXT", ".COM;.EXE;.BAT;.CMD")


def editor_v(value: str) -> Change:
    """Makes the change that adds the line ``editor = VALUE`` at the end of ``settings.toml``."""

    def make(root: Path) -> None:
        """Adds the line."""
        append(root / "settings.toml", f"editor = {value}\n")

    return make


def use(stand_in: StandIn, *options: str) -> Change:
    """Makes the change that names the stand-in, with the options, as the editor."""
    return editor_v(stand_in.line(*options))


def with_stand_in(
    source: DataFolder,
    tmp_path: Path,
    name: str,
    *actions: Action,
    options: Sequence[str] = (),
    changes: Sequence[Change] = (),
    label: str | None = None,
) -> tuple[DataFolder, StandIn]:
    """Makes a new example at ``tmp_path / name`` with a stand-in that has the actions.

    The changes are made first, then the editor line is added. The stand-in's folder is
    ``tmp_path / "f16-stand-ins" / label``, and the label is the name when it is ``None``.
    """
    root = copy_example(source, tmp_path / name)
    for change in changes:
        change(root)
    stand_in = new_stand_in(tmp_path, name if label is None else label, *actions)
    use(stand_in, *options)(root)
    return DataFolder(root), stand_in


# ---------------------------------------------------------------- the source files of ``copy``


class Sources:
    """The files that the actions ``copy`` write, made from the example's files.

    Attributes:
        folder: The folder that holds them, outside the data folder.
    """

    def __init__(self, source: DataFolder, tmp_path: Path) -> None:
        """Makes the files from the pristine example ``source``."""
        self.folder = tmp_path / "f16-sources"
        self.folder.mkdir()
        recipes = source.root / "recipes"
        mapo = (recipes / "mapo-tofu.toml").read_bytes()
        tomato = (recipes / "tomato-egg.toml").read_bytes()
        catalog = (source.root / "catalog.toml").read_bytes()
        brace = tmp_path / "f16-brace"
        put_bytes(brace / "catalog.toml", catalog)
        catalog_brace(brace)
        self._bytes = {
            "MAPO_0": mapo,
            "MAPO_1": mapo.replace("郫县豆瓣酱".encode(), "豆瓣酱".encode(), 1),
            "TOMATO_0": tomato,
            "TOMATO_COMMA": tomato.replace('"快手", "家常"'.encode(), '"快手" "家常"'.encode(), 1),
            "TOMATO_BOM": b"\xef\xbb\xbf" + tomato,
            "TOMATO_CRLF": tomato.replace(b"\n", b"\r\n"),
            "RICE_0": (recipes / "rice.toml").read_bytes(),
            "CATALOG_0": catalog,
            "CATALOG_BRACE": (brace / "catalog.toml").read_bytes(),
        }
        assert self._bytes["MAPO_1"] != mapo
        assert self._bytes["TOMATO_COMMA"] != tomato
        assert self._bytes["CATALOG_BRACE"] != catalog
        for name, data in self._bytes.items():
            put_bytes(self.folder / name, data)

    def path(self, name: str) -> str:
        """Gives the path of the source file of a name, as text."""
        return str(self.folder / name)

    def data(self, name: str) -> bytes:
        """Gives the bytes of the source file of a name."""
        return self._bytes[name]

    def copy(self, name: str, dest: Path | None = None) -> Action:
        """Gives the action that writes the source file into the recipe or into ``dest``."""
        return ("copy", self.path(name)) if dest is None else ("copy", self.path(name), str(dest))


def replace(old: str, new: str) -> Action:
    """Gives the action that replaces the first ``old`` by ``new`` in the recipe's file."""
    return ("replace", old, new)


MAPO_FIX: Action = replace("郫县豆瓣酱", "豆瓣酱")
NOTE: Action = ("note",)


# ---------------------------------------------------------------- the named changes


def not_utf8(root: Path) -> None:
    """Puts the byte ``0xff`` before the first byte of ``recipes/rice.toml``."""
    path = root / "recipes" / "rice.toml"
    put_bytes(path, b"\xff" + path.read_bytes())


def renamed(name: str) -> Change:
    """Makes the change that renames ``recipes/tomato-egg.toml`` to ``recipes/NAME``."""

    def make(root: Path) -> None:
        """Renames the file."""
        (root / "recipes" / "tomato-egg.toml").rename(root / "recipes" / name)

    return make


def only_rice(root: Path) -> None:
    """Deletes every file of ``recipes/`` but ``rice.toml``."""
    for path in (root / "recipes").iterdir():
        if path.name != "rice.toml":
            path.unlink()


def settings_text(root: Path) -> str:
    """Gives the text of ``settings.toml``."""
    return (root / "settings.toml").read_text(encoding="utf-8")


def recipe_bytes(folder: DataFolder, recipe_id: str) -> bytes:
    """Gives the bytes of the file of a recipe."""
    return folder.recipe_file(recipe_id).read_bytes()


# ---------------------------------------------------------------- the calls


def run_edit(
    home: Path,
    folder: DataFolder | Path | None,
    *argv: str,
    stdin: TextIO | None = None,
    out: io.StringIO | None = None,
) -> Result:
    """Runs ``main`` for ``edit``, as the test plan's conventions say, and gives its result.

    The command line is ``edit --data FOLDER`` and the words of ``argv``, or ``edit`` and the
    words alone for a line with no folder. ``main`` gets no ``commands``, so it uses the real
    ones. The input is a watched stream unless the case gives another. A ``KeyboardInterrupt``
    that leaves ``main`` fails the case.

    Args:
        home: The home folder.
        folder: The data folder, or ``None`` for a line with no ``--data``.
        *argv: The words after ``--data FOLDER``: the ID, and other options.
        stdin: The stream to pass as the standard input, a watched one when ``None``.
        out: The output stream, a new one when ``None``.
    """
    words = ["edit"]
    if folder is not None:
        root = folder.root if isinstance(folder, DataFolder) else folder
        words += ["--data", str(root)]
    err = io.StringIO()
    stream = io.StringIO() if out is None else out
    try:
        code = main(
            [*words, *argv],
            environ={},
            home=home,
            today=TODAY,
            stdout=stream,
            stderr=err,
            stdin=Watched() if stdin is None else stdin,
        )
    except KeyboardInterrupt:
        pytest.fail("a KeyboardInterrupt left main")
    return code, stream.getvalue(), err.getvalue()


def new_context(
    lang: Lang,
    folder: DataFolder,
    settings: Settings,
    *,
    input: TextIO | None = None,
    out: TextIO | None = None,
    random: Random | None = None,
    today: date = TODAY,
) -> tuple[Context, TextIO, TextIO]:
    """Makes a ``Context`` with new streams, and gives it with its output and error streams.

    The input is a watched stream unless the case gives another.
    """
    stream = io.StringIO() if out is None else out
    err = io.StringIO()
    extra: dict[str, Any] = {} if random is None else {"random": random}
    context = Context(
        lang,
        folder,
        settings,
        stream,
        err,
        today,
        input=Watched() if input is None else input,
        **extra,
    )
    return context, stream, err


def text_of(stream: TextIO) -> str:
    """Gives the text that a ``StringIO`` holds."""
    assert isinstance(stream, io.StringIO)
    return stream.getvalue()


def write_settings(folder: DataFolder, *lines: str) -> None:
    """Writes ``settings.toml`` with the lines, each followed by a line break."""
    put_bytes(folder.settings, "".join(f"{line}\n" for line in lines).encode("utf-8"))


def settings_of(folder: DataFolder, *lines: str) -> tuple[Settings | None, tuple[Problem, ...]]:
    """Writes ``settings.toml`` with the lines, and gives what ``read_settings`` gives."""
    write_settings(folder, *lines)
    return read_settings(folder)


def assert_keys_text(got: str, want: str, lang: Lang) -> list[str] | None:
    """Checks a text against the expected one, whose mark ``KEYS_MARK`` may stand for a key list.

    Without the mark the texts must be equal, and the result is None. With it, the text must have
    the head and the tail of the expected one, and between them ``and_list`` of one list of keys
    that starts with ``FIVE_KEYS``, in this order, and may go on with later keys. The result is
    that list of keys, so that a caller can compare the English list with the Chinese one.
    """
    if KEYS_MARK not in want:
        assert got == want, (got, want)
        return None
    head, tail = want.split(KEYS_MARK)
    assert got.startswith(head) and got.endswith(tail), (got, want)
    keys = got[len(head) : len(got) - len(tail)]
    separator = r", (?:and )?" if lang is Lang.EN else r"、| 和 "
    items = re.split(separator, keys)
    assert items[: len(FIVE_KEYS)] == FIVE_KEYS, got
    assert and_list(items).get(lang) == keys, got
    return items


def assert_problems(
    problems: Sequence[Problem], expected: Sequence[tuple[BiText | None, Msg]]
) -> None:
    """Checks the whole tuple of problems of ``read_settings``, in order.

    Each problem must be an error with the file ``settings.toml``, and its place and both texts
    must be the expected ones. A text with the mark ``KEYS_MARK`` has its list of keys checked
    by ``assert_keys_text``, and the English list must equal the Chinese list.
    """
    assert len(problems) == len(expected), [problem.text(Lang.EN) for problem in problems]
    for index, (problem, (place, msg)) in enumerate(zip(problems, expected, strict=True)):
        assert problem.severity is Severity.ERROR, index
        assert str(problem.file) == "settings.toml", index
        assert problem.place == place, index
        keys_en = assert_keys_text(problem.text(Lang.EN), msg[0], Lang.EN)
        keys_zh = assert_keys_text(problem.text(Lang.ZH), msg[1], Lang.ZH)
        assert keys_en == keys_zh, (index, keys_en, keys_zh)
