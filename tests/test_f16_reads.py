"""Test of F16 for what ``edit`` reads and lists, and where each early end stops the reads."""

import errno
from pathlib import Path
from typing import TextIO

import pytest

from f05_support import make_home
from f07_changes import mapo_mistake, pantry_not_text, the_typo
from f13_support import READ_SETTINGS, pristine, shop_faults
from f15_support import fresh, plain
from f16_stand_in import PY, raise_popen
from f16_support import (
    MAPO_FIX,
    NOTE,
    editor_v,
    guard,  # noqa: F401 - the fixture that ``pytestmark`` applies
    run_edit,
    with_stand_in,
)
from f16_texts import (
    MAPO_ERROR,
    PROTO_UNKNOWN,
    editor_failed,
    editor_not_found,
    editor_not_started,
    gone,
    not_a_recipe_id,
    ok,
    opened,
    quick_ok,
    report,
    result,
)
from recipe_menu.datafile import DataFolder

pytestmark = pytest.mark.usefixtures("guard")

type Traced = tuple[tuple[int, str, str], list[str], list[str]]


def _traced(home: Path, folder: DataFolder, *argv: str, stdin: TextIO | None = None) -> Traced:
    """Runs ``edit`` in the fault harness, and gives the result, the reads, and the listings."""
    with shop_faults(folder.root) as state:
        shown = run_edit(home, folder, *argv, stdin=stdin)
    return shown, state.calls, state.listings


def _full_reads(recipe_id: str) -> list[str]:
    """Gives the reads of a run to its end: the editor ends at once, so the file is read twice."""
    file = f"read recipes/{recipe_id}.toml"
    return [READ_SETTINGS, file, file, "read catalog.toml", file]


def _check_to_the_end(home: Path, source: DataFolder, tmp_path: Path) -> None:
    """Lines 1 to 3: a whole run reads the settings, the file twice, the catalog, and the file."""
    folder, _ = with_stand_in(source, tmp_path, "one", MAPO_FIX)
    shown, calls, listings = _traced(home, folder, "mapo-tofu")
    lines = [opened("mapo-tofu", PY), *report("mapo-tofu", [MAPO_ERROR], [])]
    assert shown == result(1, lines)
    assert calls == _full_reads("mapo-tofu")
    assert listings == ["recipes", "recipes"]
    folder, _ = with_stand_in(source, tmp_path, "two")
    shown, calls, listings = _traced(home, folder, "tomato-egg", stdin=plain([]))
    assert shown == result(0, quick_ok("tomato-egg", PY))
    assert (calls, listings) == (_full_reads("tomato-egg"), ["recipes", "recipes"])
    others = [mapo_mistake, the_typo, pantry_not_text]
    folder, _ = with_stand_in(source, tmp_path, "three", NOTE, changes=others)
    shown, calls, listings = _traced(home, folder, "tomato-egg")
    assert shown == result(0, ok("tomato-egg", PY))
    assert (calls, listings) == (_full_reads("tomato-egg"), ["recipes", "recipes"])


def _check_early_ends(home: Path, source: DataFolder, tmp_path: Path) -> None:
    """Lines 4 and 5: an ID that breaks the rule, an unknown ID, and an editor not found."""
    folder, _ = with_stand_in(source, tmp_path, "four", NOTE)
    shown, calls, listings = _traced(home, folder, "Mapo")
    assert shown == result(2, err=[not_a_recipe_id("Mapo")[0]])
    assert (calls, listings) == ([READ_SETTINGS], [])
    shown, calls, listings = _traced(home, folder, "mapo")
    assert shown == result(1, err=PROTO_UNKNOWN)
    assert (calls, listings) == ([READ_SETTINGS], ["recipes"])
    folder = fresh(source, tmp_path, "five", editor_v('"no-such-editor-f16"'))
    shown, calls, listings = _traced(home, folder, "rice")
    assert shown == result(1, err=[editor_not_found("no-such-editor-f16")[0]])
    assert (calls, listings) == ([READ_SETTINGS], ["recipes"])


def _check_after_the_start(home: Path, source: DataFolder, tmp_path: Path) -> None:
    """Lines 7 and 8: an exit code other than 0, and a file that is gone."""
    start = [READ_SETTINGS, "read recipes/rice.toml"]
    folder, _ = with_stand_in(source, tmp_path, "seven", ("exit", "3"))
    shown, calls, listings = _traced(home, folder, "rice")
    assert shown == result(1, [opened("rice", PY)], [editor_failed(PY, 3)[0]])
    assert (calls, listings) == (start, ["recipes"])
    folder, _ = with_stand_in(source, tmp_path, "eight", ("delete",))
    shown, calls, listings = _traced(home, folder, "rice")
    assert shown == result(1, [opened("rice", PY)], [gone("rice")[0]])
    assert (calls, listings) == ([*start, "read recipes/rice.toml"], ["recipes", "recipes"])


def _check_failed_start(
    home: Path, source: DataFolder, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Line 6: a start that raises ``OSError`` reads the settings and the file, and lists once."""
    folder, _ = with_stand_in(source, tmp_path, "six", NOTE)
    raise_popen(monkeypatch, PermissionError(errno.EACCES, "Access is denied"))
    shown, calls, listings = _traced(home, folder, "rice")
    assert shown == result(1, err=[editor_not_started(PY, "Access is denied")[0]])
    assert (calls, listings) == ([READ_SETTINGS, "read recipes/rice.toml"], ["recipes"])


def test_f16_t23_edit_reads_only_the_listing_the_file_the_catalog_and_the_file_again(
    example_folder: DataFolder, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Eight lines: the reads and the listings of a whole run and of each early end."""
    home = make_home(tmp_path)
    source = pristine(example_folder, tmp_path)
    _check_to_the_end(home, source, tmp_path)
    _check_early_ends(home, source, tmp_path)
    _check_after_the_start(home, source, tmp_path)
    _check_failed_start(home, source, tmp_path, monkeypatch)
