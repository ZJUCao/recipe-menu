"""Shared fixtures of the tests, and the ``only_on`` marker that keeps a test to one system.

The module holds fixtures and two pytest hooks, one that registers the marker and one that
deselects the tests of another system. It does not choose tests by anything but the marker.
Project rule P01 forbids naming the module's own functions or imported names in this comment,
and ``.github/workflows/project-rules.yml`` checks it in CI.
"""

import sys
from collections.abc import Iterator
from pathlib import Path

import pytest

from recipe_menu.datafile import DataFolder

EXAMPLE_DATA = Path(__file__).parent / "data" / "example"
_SYSTEMS = ("linux", "win32")


def pytest_configure(config: pytest.Config) -> None:
    """Registers the marker ``only_on(system)``, which keeps a test to one system."""
    config.addinivalue_line(
        "markers", "only_on(system): run the test only when sys.platform is system"
    )


def pytest_collection_modifyitems(config: pytest.Config, items: list[pytest.Item]) -> None:
    """Deselects each test whose ``only_on`` system is not ``sys.platform``.

    Raises:
        pytest.UsageError: A marker has a value other than "linux" or "win32".
    """
    kept: list[pytest.Item] = []
    gone: list[pytest.Item] = []
    for item in items:
        marker = item.get_closest_marker("only_on")
        if marker is None:
            kept.append(item)
            continue
        system = marker.args[0] if marker.args else None
        if system not in _SYSTEMS:
            raise pytest.UsageError(f"{item.nodeid}: only_on takes {_SYSTEMS}, not {system!r}")
        (kept if system == sys.platform else gone).append(item)
    if gone:
        config.hook.pytest_deselected(items=gone)
        items[:] = kept


@pytest.fixture
def default_int_limit() -> Iterator[None]:
    """Sets Python's limit on int digits to its default of 4,300, then restores the old one."""
    old = sys.get_int_max_str_digits()
    sys.set_int_max_str_digits(4300)
    try:
        yield
    finally:
        sys.set_int_max_str_digits(old)


@pytest.fixture
def folder(tmp_path: Path) -> DataFolder:
    """Gives a ``DataFolder`` on the empty ``tmp_path`` of the test."""
    return DataFolder(tmp_path)


@pytest.fixture
def example_folder(tmp_path: Path) -> DataFolder:
    """Copies ``tests/data/example/`` into ``tmp_path`` and gives a ``DataFolder`` on the copy.

    Each file is copied with LF line ends, whatever line ends the checkout gave it, so no test
    depends on the checkout's line ends.
    """
    root = tmp_path / "recipe-menu"
    root.mkdir()
    for source in sorted(EXAMPLE_DATA.rglob("*")):
        target = root / source.relative_to(EXAMPLE_DATA)
        if source.is_dir():
            target.mkdir(parents=True, exist_ok=True)
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(source.read_bytes().replace(b"\r\n", b"\n"))
    return DataFolder(root)
