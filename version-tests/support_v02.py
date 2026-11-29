"""Helpers of the v0.2 version tests: answers on standard input, the stand-in editor, and the data.

A test runs ``recipe-menu`` as a new process, as the helpers of ``support`` do, and here it can also
give the answers of ``add`` on the standard input and put the folder of a stand-in editor on the
``PATH`` of the process. The stand-in editor is a batch file, a real program, that records its
arguments outside the home folder and the working folder, and when the step sets a change, waits 1
second and makes it. A second batch file, ``notepad.cmd``, has the same content, so the default
editor name ``notepad`` also leads to the stand-in when its folder is first on the ``PATH``. The
module also builds the suggest folder of the v0.2 test plan, reads the dishes of a
menu file and the tags of the recipes with the standard library, and writes the editor setting.

The module imports nothing of ``recipe_menu``: only the program runs, as a new process. It starts
no stand-in editor itself and starts the program only when a test calls it. At import it starts no
process and reads and writes no file.
"""

import json
import os
import re
import subprocess
import sys
import tomllib
from collections.abc import Sequence
from pathlib import Path

from support import SCRIPT, TIMEOUT, Result, World, environment, file_bytes, put, read

DAYS = ("monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday")
EDITOR_LINE = 'editor = "stand-in-editor --wait"'

_STAND_IN_SCRIPT = '''"""A stand-in editor.

It records its arguments. When a change is set, it also waits and changes the file.
"""

import json
import sys
import time
from pathlib import Path

here = Path(__file__).resolve().parent
with (here / "runs.log").open("a", encoding="utf-8") as log:
    log.write(json.dumps(sys.argv[1:]) + "\\n")
spec = here / "change.json"
if spec.exists():
    time.sleep(1)
    old, new = json.loads(spec.read_text(encoding="utf-8"))
    target = Path(sys.argv[-1])
    content = target.read_bytes().decode("utf-8")
    assert old in content, old
    target.write_bytes(content.replace(old, new, 1).encode("utf-8"))
'''


class StandIn:
    """A stand-in editor in a folder of its own, outside the home folder and the working folder.

    Attributes:
        folder: The folder with ``stand-in-editor.cmd`` and ``notepad.cmd``. A test puts it on the
            ``PATH``.
    """

    def __init__(self, folder: Path) -> None:
        """Writes the batch file and its script in ``folder``, which it makes."""
        assert sys.executable.isascii(), f"the Python path must be ASCII: {sys.executable}"
        self.folder = folder
        folder.mkdir(parents=True)
        (folder / "stand_in.py").write_text(_STAND_IN_SCRIPT, encoding="utf-8")
        batch = f'@echo off\r\n"{sys.executable}" -I "%~dp0stand_in.py" %*\r\n'
        for name in ("stand-in-editor.cmd", "notepad.cmd"):
            (folder / name).write_bytes(batch.encode("utf-8"))

    def will_change(self, old: str, new: str) -> None:
        """Makes the next runs replace the first ``old`` in the file by ``new``."""
        (self.folder / "change.json").write_text(json.dumps([old, new]), encoding="utf-8")

    def will_not_change(self) -> None:
        """Makes the next runs leave the file as it is."""
        (self.folder / "change.json").unlink(missing_ok=True)

    def runs(self) -> list[list[str]]:
        """Gives the arguments of every run so far, in order."""
        log = self.folder / "runs.log"
        if not log.exists():
            return []
        return [json.loads(line) for line in log.read_text(encoding="utf-8").splitlines()]


def run(
    world: World,
    *args: str | Path,
    stdin: str = "",
    stand_in: StandIn | None = None,
    data: str | Path | None = None,
) -> Result:
    """Runs ``recipe-menu`` with the arguments and the standard input, and closes the input.

    Args:
        world: The folders of the scenario.
        *args: The arguments after ``recipe-menu``.
        stdin: The text to send as UTF-8. The input closes after it.
        stand_in: The stand-in editor whose folder goes first on the ``PATH``, or ``None``.
        data: The value of ``RECIPE_MENU_DATA``, or ``None`` to leave it out.
    """
    env = environment(world.home, data)
    if stand_in is not None:
        env["PATH"] = str(stand_in.folder) + os.pathsep + env["PATH"]
    done = subprocess.run(  # noqa: S603
        [str(SCRIPT), *[str(arg) for arg in args]],
        cwd=world.work,
        env=env,
        input=stdin.encode("utf-8"),
        capture_output=True,
        check=False,
        timeout=TIMEOUT,
    )
    out = done.stdout.decode("utf-8").replace("\r\n", "\n")
    err = done.stderr.decode("utf-8").replace("\r\n", "\n")
    return Result(done.returncode, out, err)


def answers(lines: Sequence[str]) -> str:
    """Gives the standard input of these answers: one per line, each ended with LF."""
    return "".join(f"{line}\n" for line in lines)


def use_stand_in(world: World) -> StandIn:
    """Makes the stand-in editor and names it as the editor in the settings of the data folder."""
    settings = world.data / "settings.toml"
    settings.write_bytes((read(settings) + EDITOR_LINE + "\n").encode("utf-8"))
    return StandIn(world.root / "stand-in")


def _recipe_file(tag: str, number: int, group: str) -> list[str]:
    """Gives the lines of one new recipe of the suggest folder."""
    return [
        f'name = {{ zh = "{group}菜{number:02d}", en = "{group} dish {number:02d}" }}',
        "servings = 2",
        f'tags = ["{tag}"]',
        "",
        "ingredients = [",
        '  { item = "番茄", amount = "300 g" },',
        '  { item = "盐", amount = "适量" },',
        "]",
        "",
        "[steps]",
        "zh = [",
        '  "把番茄切好，下锅炒熟，加盐。",',
        "]",
        "en = [",
        '  "Cut the tomatoes, stir-fry them, and add salt.",',
        "]",
    ]


def make_suggest_folder(world: World) -> None:
    """Makes the suggest folder: the example folder and 33 more recipes.

    13 of them have the tag quick, 2 have spicy, and 18 have home-style, one tag each. So 16
    recipes have quick, and 3 have spicy. The recipes make 2 servings and use only catalog
    ingredients.
    """
    world.copy_example()
    groups = (("快手", "quick", 13), ("辣", "spicy", 2), ("家常", "home", 18))
    for tag, name, count in groups:
        for number in range(1, count + 1):
            path = world.data / "recipes" / f"extra-{name}-{number:02d}.toml"
            put(path, _recipe_file(tag, number, name))


def menu_dishes(path: Path) -> dict[tuple[str, str], list[str]]:
    """Reads a menu file and gives the recipe IDs of each meal, as (day, meal) to a list."""
    table = tomllib.loads(read(path))
    dishes: dict[tuple[str, str], list[str]] = {}
    for day in DAYS:
        for meal, items in table.get(day, {}).items():
            dishes[(day, meal)] = [
                item if isinstance(item, str) else item["recipe"] for item in items
            ]
    return dishes


def recipes_with_tag(data: Path, tag: str) -> set[str]:
    """Gives the IDs of the recipes in the data folder whose ``tags`` hold ``tag`` (Chinese)."""
    found = set()
    for path in sorted((data / "recipes").glob("*.toml")):
        if tag in tomllib.loads(read(path)).get("tags", []):
            found.add(path.stem)
    return found


def recipe_ids(data: Path) -> set[str]:
    """Gives the IDs of all the recipes in the data folder."""
    return {path.stem for path in (data / "recipes").glob("*.toml")}


def without_dishes(text: str) -> str:
    """Gives a menu file with every one-line meal list written as ``[]``."""
    return re.sub(r"^(\w+) = \[.*\]$", r"\1 = []", text, flags=re.MULTILINE)


def empty_meal(path: Path, day: str, meal: str) -> str:
    """Writes ``[]`` as the list of a one-line meal of a menu file, and gives its old line.

    Raises:
        AssertionError: If the menu has no table of the day, or the meal has no line under it
            before the next table starts.
    """
    lines = read(path).split("\n")
    if f"[{day}]" not in lines:
        raise AssertionError(f"no table [{day}] in {path}")
    start = lines.index(f"[{day}]")
    for index in range(start + 1, len(lines)):
        if lines[index].startswith("["):
            break
        if lines[index].startswith(f"{meal} = "):
            old = lines[index]
            lines[index] = f"{meal} = []"
            path.write_bytes(file_bytes(lines[:-1]))
            return old
    raise AssertionError(f"no line of {meal} under [{day}] in {path}")
