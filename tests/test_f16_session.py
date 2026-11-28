"""Tests of F16 for whole sessions: the example of 2.2, and the prototype with a named editor."""

import io
import sys
from pathlib import Path

import pytest

from f05_support import make_home
from f13_support import pristine
from f15_support import fresh
from f16_stand_in import StandIn
from f16_support import (
    Sources,
    editor_v,
    guard,  # noqa: F401 - the fixture that ``pytestmark`` applies
    recipe_bytes,
    run_edit,
)
from f16_texts import (
    PROTO_CLEAN_ZH,
    PROTO_MISTAKE,
    PROTO_UNKNOWN,
    notepad,
    ok,
    report,
    result,
)
from recipe_menu.datafile import DataFolder

pytestmark = pytest.mark.usefixtures("guard")

PYTHON = sys.executable
DESIGN_SCRIPT = (
    "import sys\n"
    "from pathlib import Path\n"
    "old, new, file = sys.argv[1], sys.argv[2], Path(sys.argv[3])\n"
    "if old != new:\n"
    "    data = file.read_bytes()\n"
    "    file.write_bytes(data.replace(old.encode(), new.encode(), 1))\n"
)
MAPO = str(Path("recipes", "mapo-tofu.toml"))
PORK = str(Path("recipes", "red-braised-pork.toml"))
RICE = str(Path("recipes", "rice.toml"))
QUICK = (
    "The editor closed at once, maybe because it opened the recipe in a window that "
    "was already open. When you have saved the recipe there, press Enter: "
)


class Design:
    """The functions of the example of 2.2: the editor of the settings and the call of ``edit``."""

    def __init__(self, home: Path, folder: DataFolder, stand_in: Path) -> None:
        """Takes the folders, and the text of the settings as they are."""
        self.home = home
        self.folder = folder
        self.stand_in = stand_in
        self.settings_text = folder.settings.read_text(encoding="utf-8")

    def use_editor(self, *words: str) -> None:
        """Names the editor, each word in double quotation marks, in the settings."""
        editor = " ".join(f'"{word}"' for word in words)
        text = self.settings_text + f"editor = '{editor}'\n"
        self.folder.settings.write_text(text, encoding="utf-8")

    def edit(self, *argv: str, stdin: str = "") -> tuple[int, list[str], list[str]]:
        """Runs ``edit`` and gives the code and the lines of both streams."""
        code, out, err = run_edit(self.home, self.folder, *argv, stdin=io.StringIO(stdin))
        return code, out.splitlines(), err.splitlines()


def _first_two(design: Design) -> None:
    """The two sections of the prototype with the stand-in, and the prompt of an editor."""
    python, script = PYTHON, str(design.stand_in)
    design.use_editor(python, script, "郫县豆瓣酱", "豆瓣酱")
    assert design.edit("mapo-tofu") == (
        1,
        [
            f'Opened {MAPO} in "{python}". Close the editor when you are done.',
            "",
            "Checked mapo-tofu: 1 error.",
            f"  {MAPO}, ingredient 3",
            '    Unknown ingredient "豆瓣酱". '
            "Add it to the catalog, or use its name in the catalog.",
            'Run "recipe-menu edit mapo-tofu" to fix it.',
        ],
        [],
    )
    design.use_editor(python, script, "豆瓣酱", "郫县豆瓣酱")
    assert design.edit("mapo-tofu", "--lang", "zh") == (
        0,
        [f"已用“{python}”打开 {MAPO}。改完后关闭编辑器。", "", "已检查 mapo-tofu：没有错误。"],
        [],
    )
    design.use_editor(python, script, "x", "x")
    assert design.edit("red-braised-pork") == (
        0,
        [
            f'Opened {PORK} in "{python}". Close the editor when you are done.',
            QUICK,
            "",
            "Checked red-braised-pork: no errors, 1 warning.",
            f"  {PORK}, steps",
            "    No English steps. Commands show the Chinese steps instead.",
        ],
        [],
    )


def _mistakes(design: Design) -> None:
    """An unknown ID, an ID that breaks the rule, no ID, and a program that does not exist."""
    unknown = 'No recipe has the ID "mapo". Run "recipe-menu search mapo" to find it.'
    assert design.edit("mapo") == (1, [], [unknown])
    not_an_id = '"Mapo" is not a recipe ID. Run "recipe-menu list" to see the IDs.'
    assert design.edit("Mapo") == (2, [], [not_an_id])
    assert design.edit() == (
        2,
        [],
        [
            'An argument is missing. Write "recipe-menu edit ID".',
            'Run "recipe-menu --help" to see the commands.',
        ],
    )
    design.use_editor("no-such-editor-f16")
    not_found = (
        'Cannot start the editor "no-such-editor-f16": no program of that name was found. '
        'Name your editor in settings.toml, such as editor = "code --wait".'
    )
    assert design.edit("tomato-egg") == (1, [], [not_found])


def _failures(design: Design) -> None:
    """An editor that ends with exit code 3, and one that deletes the file."""
    opened_rice = f'Opened {RICE} in "{PYTHON}". Close the editor when you are done.'
    design.use_editor(PYTHON, "-c", "raise SystemExit(3)")
    failed = (
        f'The editor "{PYTHON}" ended with exit code 3, so the recipe was not checked. '
        'Run "recipe-menu check" to check it.'
    )
    assert design.edit("rice") == (1, [opened_rice], [failed])
    design.use_editor(PYTHON, "-c", "import os, sys; os.remove(sys.argv[1])")
    gone = "The recipe rice is gone: its file was deleted or renamed while the editor was open."
    assert design.edit("rice") == (1, [opened_rice], [gone])


def test_f16_t08_the_example_of_the_design_holds_in_order(
    example_folder: DataFolder, tmp_path: Path
) -> None:
    """The runs of the example of 2.2: the prototype, the prompt, the mistakes, the failures."""
    home = make_home(tmp_path)
    stand_in = tmp_path / "f16-design" / "stand_in.py"
    stand_in.parent.mkdir()
    stand_in.write_text(DESIGN_SCRIPT, encoding="utf-8")
    design = Design(home, example_folder, stand_in)
    _first_two(design)
    _mistakes(design)
    _failures(design)


def _full(folder: DataFolder, recipe_id: str) -> str:
    """Gives the full path of a recipe's file."""
    return str(folder.recipe_file(recipe_id))


def _prototype(home: Path, example: DataFolder, named: StandIn, sources: Sources) -> None:
    """Lines 1 to 3: the two sections of the prototype and the unknown ID."""
    target = _full(example, "mapo-tofu")
    named.act(sources.copy("MAPO_1"))
    assert run_edit(home, example, "mapo-tofu") == result(1, PROTO_MISTAKE)
    assert named.take() == [[target]]
    assert recipe_bytes(example, "mapo-tofu") == sources.data("MAPO_1")
    named.act(sources.copy("MAPO_0"))
    assert run_edit(home, example, "mapo-tofu", "--lang", "zh") == result(0, PROTO_CLEAN_ZH)
    assert named.take() == [[target]]
    assert recipe_bytes(example, "mapo-tofu") == sources.data("MAPO_0")
    assert run_edit(home, example, "mapo") == result(1, err=PROTO_UNKNOWN)
    assert named.take() == []


def test_f16_t09_a_named_editor_on_the_path_gives_the_lines_of_the_prototype(
    example_folder: DataFolder, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Without the key the first line is the Notepad line, and any other value names the editor."""
    home = make_home(tmp_path)
    source = pristine(example_folder, tmp_path)
    sources = Sources(source, tmp_path)
    named = StandIn(tmp_path / "f16-stand-ins" / "notepad")
    monkeypatch.setenv("PATH", str(named.named("notepad")))
    _prototype(home, example_folder, named, sources)
    named.act(("note",))
    plain = fresh(source, tmp_path, "plain", editor_v('"notepad"'))
    expected = result(0, [notepad("rice"), *report("rice", [], [])])
    assert run_edit(home, plain, "rice") == expected
    assert named.take() == [[_full(plain, "rice")]]
    with_option = fresh(source, tmp_path, "option", editor_v('"notepad /A"'))
    assert run_edit(home, with_option, "rice") == result(0, ok("rice", "notepad"))
    assert run_edit(home, with_option, "rice", "--lang", "zh") == result(
        0, ok("rice", "notepad", zh=True)
    )
    assert named.take() == [["/A", _full(with_option, "rice")]] * 2
