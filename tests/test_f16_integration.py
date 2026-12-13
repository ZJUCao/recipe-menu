"""Tests of F16 for the scenarios of v0.2 at ``main`` and for the real entry point (T25 to T28)."""

from pathlib import Path

import pytest

from f03_support import write
from f05_support import copy_example, make_home
from f05_texts import lines_text
from f07_support import AFTER, expect, snapshot
from f09_support import at
from f13_support import pristine
from f13_texts import shop_help_forms
from f15_support import pipe_module, plain
from f16_stand_in import PY, StandIn, new_stand_in, on_path
from f16_support import (
    Sources,
    editor_v,
    guard,  # noqa: F401 - the fixture that ``pytestmark`` applies
    recipe_bytes,
    run_edit,
    settings_text,
    use,
    with_stand_in,
)
from f16_texts import (
    HELP_16,
    MAPO_ERROR,
    MISSING_BRACKET_AT_3,
    PROTO_CLEAN_ZH,
    PROTO_MISTAKE,
    PROTO_UNKNOWN,
    QUICK,
    editor_not_found,
    not_a_recipe_id,
    opened,
    quick_ok,
    report,
    result,
)
from recipe_menu.datafile import DataFolder

pytestmark = pytest.mark.usefixtures("guard")

type Snap = dict[str, tuple[bytes | None, int]]

EDITOR = "stand-in-editor"
RUN_HELP = 'Run "recipe-menu --help" to see the commands.'
MISSING = 'An argument is missing. Write "recipe-menu edit ID".'
ZH = ("--lang", "zh")


def _s12_folder(
    home: Path, source: DataFolder, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> tuple[DataFolder, StandIn]:
    """Makes the folder of v0.2-S12: ``recipe-menu`` in the home folder with an empty ``shopping``.

    The editor of the settings is ``stand-in-editor --wait``, and the named stand-in of that
    name is on the ``PATH``.
    """
    root = copy_example(source, home / "recipe-menu")
    (root / "shopping").mkdir()
    stand_in = new_stand_in(tmp_path, "s12")
    on_path(monkeypatch, stand_in.named(EDITOR))
    editor_v(f'"{EDITOR} --wait"')(root)
    return DataFolder(root), stand_in


def test_f16_t25_the_editor_session_of_v02_s12_runs_at_main(
    example_folder: DataFolder, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The edit that leaves a mistake, the edit that fixes it in Chinese, and ``check``."""
    home = make_home(tmp_path)
    source = pristine(example_folder, tmp_path)
    sources = Sources(source, tmp_path)
    folder, stand_in = _s12_folder(home, source, tmp_path, monkeypatch)
    target = str(home / "recipe-menu" / "recipes" / "mapo-tofu.toml")
    stand_in.act(sources.copy("MAPO_1"))
    lines = [opened("mapo-tofu", EDITOR), *PROTO_MISTAKE[1:]]
    assert run_edit(home, None, "mapo-tofu") == result(1, lines)
    assert stand_in.take() == [["--wait", target]]
    stand_in.act(sources.copy("MAPO_0"))
    lines = [opened("mapo-tofu", EDITOR, zh=True), *PROTO_CLEAN_ZH[1:]]
    assert run_edit(home, None, "mapo-tofu", *ZH) == result(0, lines)
    assert stand_in.take() == [["--wait", target]]
    assert at(home, None, "check") == expect(0, AFTER)
    assert recipe_bytes(folder, "mapo-tofu") == sources.data("MAPO_0")


def test_f16_t26_an_unknown_id_and_a_missing_id_start_no_editor_and_change_no_file(
    example_folder: DataFolder, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The runs of v0.2-S13: two refusals, then an edit that deletes a comma."""
    home = make_home(tmp_path)
    source = pristine(example_folder, tmp_path)
    sources = Sources(source, tmp_path)
    folder, stand_in = _s12_folder(home, source, tmp_path, monkeypatch)
    stand_in.act(sources.copy("TOMATO_COMMA"))
    before = snapshot(folder.root)
    assert run_edit(home, None, "mapo") == result(1, err=PROTO_UNKNOWN)
    assert run_edit(home, None) == result(2, err=[MISSING, RUN_HELP])
    assert stand_in.take() == []
    assert snapshot(folder.root) == before
    file = str(Path("recipes", "tomato-egg.toml"))
    shown = run_edit(home, None, "tomato-egg")
    assert shown == result(
        1, [opened("tomato-egg", EDITOR), *report("tomato-egg", [MISSING_BRACKET_AT_3], [])]
    )
    assert shown[1].splitlines()[1:] == [
        "",
        "Checked tomato-egg: 1 error.",
        f"  {file}, line 3",
        '    The file cannot be read: a closing "]" is missing.',
        'Run "recipe-menu edit tomato-egg" to fix it.',
    ]


def _same_but(before: Snap, after: Snap, changed: dict[str, bytes]) -> None:
    """Checks that two snapshots hold the same entries, and that only ``changed`` differ.

    A changed file must hold the new bytes, and may have a new time.
    """
    assert set(before) == set(after)
    for name, held in before.items():
        if name in changed:
            assert after[name][0] == changed[name], name
        else:
            assert after[name] == held, name


def _snapshots(
    home: Path,
) -> tuple[dict[str, tuple[bytes | None, int]], dict[str, tuple[bytes | None, int]]]:
    """Takes the snapshot of the home folder and of the current folder."""
    return snapshot(home), snapshot(Path.cwd())


def test_f16_t27_edit_writes_no_file_and_only_the_editor_changes_the_recipe(
    example_folder: DataFolder, tmp_path: Path
) -> None:
    """The runs of v0.2-S15 step 3: the prompt, an edit, and the runs that end early."""
    home = make_home(tmp_path)
    source = pristine(example_folder, tmp_path)
    sources = Sources(source, tmp_path)
    root = copy_example(source, home / "recipe-menu")
    (root / "shopping").mkdir()
    base = settings_text(root)
    stand_in = new_stand_in(tmp_path, "s15")
    use(stand_in)(root)
    before = _snapshots(home)
    assert run_edit(home, None, "tomato-egg", stdin=plain([])) == result(
        0, quick_ok("tomato-egg", PY)
    )
    assert _snapshots(home) == before
    stand_in.act(("replace", "郫县豆瓣酱", "豆瓣酱"))
    shown = run_edit(home, None, "mapo-tofu")
    assert shown == result(1, [opened("mapo-tofu", PY), *report("mapo-tofu", [MAPO_ERROR], [])])
    after = _snapshots(home)
    key = "recipe-menu/recipes/mapo-tofu.toml"
    _same_but(before[0], after[0], {key: sources.data("MAPO_1")})
    assert after[1] == before[1]
    stand_in.act()
    _early_ends(home, root, base)


def _early_ends(home: Path, root: Path, base: str) -> None:
    """Line 3: refusals and an editor that is not found change nothing."""
    help_texts = [(0, lines_text(*form), "") for form in shop_help_forms(HELP_16)]
    lines = (
        (("mapo",), [result(1, err=PROTO_UNKNOWN)]),
        (("Mapo",), [result(2, err=[not_a_recipe_id("Mapo")[0]])]),
        (("tomato-egg", "--help"), help_texts),
    )
    for argv, wanted in lines:
        before = _snapshots(home)
        assert run_edit(home, None, *argv) in wanted, argv
        assert _snapshots(home) == before, argv
    write(root / "settings.toml", base + 'editor = "no-such-editor-f16"\n')
    before = _snapshots(home)
    shown = run_edit(home, None, "tomato-egg")
    assert shown == result(1, err=[editor_not_found("no-such-editor-f16")[0]])
    assert _snapshots(home) == before


def test_f16_t28_the_real_entry_point_runs_edit_with_utf8_streams(
    example_folder: DataFolder, tmp_path: Path
) -> None:
    """Five lines of ``python -m recipe_menu edit``: output, the prompt, and the errors."""
    source = pristine(example_folder, tmp_path)
    sources = Sources(source, tmp_path)
    folder, _ = with_stand_in(source, tmp_path, "one", ("replace", "郫县豆瓣酱", "豆瓣酱"))
    shown = pipe_module(tmp_path, b"", "edit", "mapo-tofu", *ZH, "--data", str(folder.root))
    lines = [opened("mapo-tofu", PY, zh=True), *report("mapo-tofu", [MAPO_ERROR], [], zh=True)]
    assert shown == result(1, lines)
    assert recipe_bytes(folder, "mapo-tofu") == sources.data("MAPO_1")
    quiet, _ = with_stand_in(source, tmp_path, "two")
    argv = ("edit", "tomato-egg", "--data", str(quiet.root))
    assert pipe_module(tmp_path, b"", *argv) == result(0, quick_ok("tomato-egg", PY))
    assert pipe_module(tmp_path, b"\r\n", *argv) == result(0, quick_ok("tomato-egg", PY))
    answered = pipe_module(tmp_path, "好\r\n".encode(), *argv)
    lines = [opened("tomato-egg", PY), QUICK[0] + "好", *report("tomato-egg", [], [])]
    assert answered == result(0, lines)
    assert "\r" not in answered[1]
    assert pipe_module(tmp_path, b"", "edit", "mapo", "--data", str(quiet.root)) == result(
        1, err=PROTO_UNKNOWN
    )
    assert pipe_module(tmp_path, b"", "edit", "--data", str(quiet.root)) == result(
        2, err=[MISSING, RUN_HELP]
    )
