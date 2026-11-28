"""Test of F16 for what ``edit`` reads before the editor: the catalog is read once, after it."""

from pathlib import Path

import pytest

from f05_support import make_home
from f07_changes import catalog_brace, mapo_mistake, pantry_not_text, the_typo
from f07_texts import PORK
from f09_support import no_catalog
from f09_texts import E_BRACE, E_NO_CATALOG
from f13_support import pristine
from f16_stand_in import PY
from f16_support import (
    NOTE,
    Sources,
    guard,  # noqa: F401 - the fixture that ``pytestmark`` applies
    run_edit,
    with_stand_in,
)
from f16_texts import MISSING_BRACKET_AT_3, ok, opened, report, result
from recipe_menu.datafile import DataFolder

pytestmark = pytest.mark.usefixtures("guard")


def test_f16_t13_a_mistake_in_the_catalog_stops_nothing_before_the_editor(
    example_folder: DataFolder, tmp_path: Path
) -> None:
    """Six lines: the catalog is read once, after the editor, and nothing else is read."""
    home = make_home(tmp_path)
    source = pristine(example_folder, tmp_path)
    sources = Sources(source, tmp_path)
    folder, stand_in = with_stand_in(source, tmp_path, "one", NOTE, changes=[no_catalog])
    expected = result(1, [opened("tomato-egg", PY), *report("tomato-egg", [E_NO_CATALOG], [])])
    assert run_edit(home, folder, "tomato-egg") == expected
    assert stand_in.take() == [[str(folder.recipe_file("tomato-egg"))]]
    for zh, name in ((False, "two"), (True, "two-zh")):
        folder, stand_in = with_stand_in(source, tmp_path, name, NOTE, changes=[catalog_brace])
        argv = ("--lang", "zh") if zh else ()
        lines = [
            opened("red-braised-pork", PY, zh=zh),
            *report("red-braised-pork", [E_BRACE], [PORK], zh=zh),
        ]
        assert run_edit(home, folder, "red-braised-pork", *argv) == result(1, lines)
        assert len(stand_in.take()) == 1
    folder, stand_in = with_stand_in(
        source, tmp_path, "three", sources.copy("TOMATO_COMMA"), changes=[catalog_brace]
    )
    lines = [
        opened("tomato-egg", PY),
        *report("tomato-egg", [E_BRACE, MISSING_BRACKET_AT_3], []),
    ]
    assert run_edit(home, folder, "tomato-egg") == result(1, lines)
    assert len(stand_in.take()) == 1
    _catalog_changed_by_the_editor(home, source, tmp_path, sources)


def _catalog_changed_by_the_editor(
    home: Path, source: DataFolder, tmp_path: Path, sources: Sources
) -> None:
    """Lines 4 to 6: the catalog that the editor breaks or fixes counts as it is then."""
    folder, stand_in = with_stand_in(source, tmp_path, "four")
    stand_in.act(NOTE, sources.copy("CATALOG_BRACE", folder.root / "catalog.toml"))
    lines = [opened("tomato-egg", PY), *report("tomato-egg", [E_BRACE], [])]
    assert run_edit(home, folder, "tomato-egg") == result(1, lines)
    assert len(stand_in.take()) == 1
    folder, stand_in = with_stand_in(source, tmp_path, "five", changes=[catalog_brace])
    stand_in.act(NOTE, sources.copy("CATALOG_0", folder.root / "catalog.toml"))
    assert run_edit(home, folder, "tomato-egg") == result(0, ok("tomato-egg", PY))
    assert len(stand_in.take()) == 1
    others = [mapo_mistake, the_typo, pantry_not_text]
    folder, stand_in = with_stand_in(source, tmp_path, "six", NOTE, changes=others)
    assert run_edit(home, folder, "tomato-egg") == result(0, ok("tomato-egg", PY))
    assert len(stand_in.take()) == 1
