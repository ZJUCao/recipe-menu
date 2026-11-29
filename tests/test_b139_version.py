"""Reproduction test of B139: the version of the v0.2.0 release is still 0.1.0."""

import re
from pathlib import Path

import recipe_menu
from f05_support import VERSION, go, make_home


def test_b139_the_version_is_0_2_0_or_later_in_pyproject_init_and_the_version_line(
    tmp_path: Path,
) -> None:
    """The three versions are equal, are three whole numbers, and are at least 0.2.0."""
    (code, out, err), _kit = go(make_home(tmp_path), "--version")
    assert (code, err) == (0, "")
    prefix = "recipe-menu "
    assert out.startswith(prefix)
    assert out.endswith("\n")
    line_version = out[len(prefix) : -1]
    found = {"pyproject": VERSION, "__version__": recipe_menu.__version__, "line": line_version}
    assert len(set(found.values())) == 1, f"the versions differ: {found}"
    match = re.fullmatch(r"(\d+)\.(\d+)\.(\d+)", VERSION)
    assert match is not None, f"the version is not three whole numbers: {VERSION!r}"
    numbers = tuple(int(part) for part in match.groups())
    assert numbers >= (0, 2, 0), f"the version is {VERSION}, expected 0.2.0 or later"
