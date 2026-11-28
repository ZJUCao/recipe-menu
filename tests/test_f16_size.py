"""Test of F16 for a data folder of the size of requirements 7: 1,000 recipes."""

from pathlib import Path

import pytest

from f05_support import make_home
from f05_texts import lines_text
from f09_support import at
from f15_support import plain
from f16_stand_in import PY, new_stand_in
from f16_support import (
    guard,  # noqa: F401 - the fixture that ``pytestmark`` applies
    run_edit,
    use,
)
from f16_texts import quick_ok, result, unknown_id
from pt01_support import PT01_LINES, make_pt01
from recipe_menu.datafile import DataFolder

pytestmark = pytest.mark.usefixtures("guard")


def test_f16_t29_edit_and_check_work_on_a_data_folder_with_1000_recipes(tmp_path: Path) -> None:
    """The run of v0.2-S16 step 3: the prompt of a quiet editor, an unknown ID, a clean check."""
    home = make_home(tmp_path)
    root = tmp_path / "pt01"
    make_pt01(root)
    stand_in = new_stand_in(tmp_path, "pt01")
    use(stand_in)(root)
    folder = DataFolder(root)
    shown = run_edit(home, folder, "recipe-1000", stdin=plain([]))
    assert shown == result(0, quick_ok("recipe-1000", PY))
    assert shown[1].splitlines()[-1] == "Checked recipe-1000: no errors."
    assert stand_in.take() == [[str(root / "recipes" / "recipe-1000.toml")]]
    assert run_edit(home, folder, "recipe-1001") == result(1, err=[unknown_id("recipe-1001")[0]])
    assert at(home, folder, "check") == (0, lines_text(*PT01_LINES), "")
