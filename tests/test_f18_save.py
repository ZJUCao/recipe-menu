"""Tests of F18 for the save of the list file of several weeks and its failures (T15)."""

from pathlib import Path

from f03_support import put_bytes
from f05_support import make_home
from f05_texts import Result
from f08_support import CTRL_C, DENIED, NO_SPACE, Effect, call_main, rule
from f08_texts import FILE_WRITE_DENIED, FOLDER_CREATE_DENIED, file_error
from f09_texts import err, out
from f11_support import first_half
from f13_support import shop_faults
from f13_texts import shop_fail, shop_fail_zh, shop_left
from f14_support import stamp
from f18_support import save_of, traced_on, two_weeks
from f18_texts import FILE_47_48, shop_47_48
from recipe_menu.datafile import DataFolder

NAME = "2026-W47+2026-W48"
NO_SPACE_MSG = file_error("No space left on device")
TICKED = "# 2026-W47 和 2026-W48 购物清单\n\n- [x] 番茄 900 g\n"


def _two(example: DataFolder, tmp_path: Path, name: str, *files: tuple[str, bytes]) -> DataFolder:
    """Makes a two-week folder, and writes the files of ``shopping/`` with their bytes."""
    root = two_weeks(example, tmp_path, name)
    for file, data in files:
        put_bytes(root / "shopping" / file, data)
    return DataFolder(root)


def _check_replace(home: Path, example: DataFolder, tmp_path: Path) -> None:
    """Input 1: the file of the same weeks is replaced, and no other file changes."""
    others = [
        ("2026-W47.md", b"one\n"),
        ("2026-W48.md", b"one\n"),
        ("2026-W47+2026-W49.md", b"other\n"),
    ]
    r = _two(example, tmp_path, "i1", *others, (f"{NAME}.md", TICKED.encode("utf-8")))
    path = r.shopping_file("2026-W47", "2026-W48")
    before = {name: stamp(r.shopping / name) for name, _ in others}
    result, calls, _ = traced_on(home, r.root, (), "shop", "2026-W47", "2026-W48")
    assert result == out(shop_47_48(path))
    assert path.read_bytes() == FILE_47_48
    assert b"- [x]" not in path.read_bytes()
    assert {name: stamp(r.shopping / name) for name, _ in others} == before
    assert calls[-3:] == save_of(NAME)
    assert not [call for call in calls if call.startswith(("mkdir", "read shopping"))]


type Spec = tuple[str, Effect, str]


def _list_file(folder: DataFolder) -> Path:
    """Gives the list file of 2026-W47 and 2026-W48."""
    return folder.shopping_file("2026-W47", "2026-W48")


def _failed(
    home: Path,
    example: DataFolder,
    tmp_path: Path,
    *,
    name: str,
    specs: list[Spec],
    lines: list[tuple[str, ...]],
) -> tuple[DataFolder, list[str], list[Result]]:
    """Runs lines in a folder with an old list file under rules, and checks that it stays old.

    Args:
        home: The home folder.
        example: The example folder to copy.
        tmp_path: The folder of the case.
        name: The name of the new folder.
        specs: The kind, the effect, and the way of each rule on the temporary file.
        lines: The command lines.

    Returns:
        The folder, the calls of the last line, and the result of each line.
    """
    r = _two(example, tmp_path, name, (f"{NAME}.md", b"old\n"))
    temp = r.shopping / f"{NAME}.md.tmp"
    rules = [rule(kind, temp, effect, how) for kind, effect, how in specs]
    results = []
    calls: list[str] = []
    for argv in lines:
        result, calls, _ = traced_on(home, r.root, rules, *argv)
        results.append(result)
        assert _list_file(r).read_bytes() == b"old\n"
    return r, calls, results


def _check_failures(home: Path, example: DataFolder, tmp_path: Path) -> None:
    """Input 2: four faults of the save give the lines of a failure, and the old file stays."""
    both = [("shop", "2026-W48", "2026-W47"), ("shop", "2026-W48", "2026-W47", "--lang", "zh")]
    r, _, results = _failed(
        home, example, tmp_path, name="i2a", specs=[("open", DENIED, "raise")], lines=both
    )
    assert results[0] == err(1, shop_fail(_list_file(r), FILE_WRITE_DENIED))
    assert results[1] == err(1, shop_fail_zh(_list_file(r), FILE_WRITE_DENIED))
    assert not list(r.shopping.glob("*.tmp"))
    this_next = [("shop", "this", "next")]
    space = [("write", NO_SPACE, "raise")]
    r, _, results = _failed(home, example, tmp_path, name="i2b", specs=space, lines=this_next)
    assert results == [err(1, shop_fail(_list_file(r), NO_SPACE_MSG))]
    assert not list(r.shopping.glob("*.tmp"))
    later = [*space, ("unlink", DENIED, "later")]
    r, _, results = _failed(home, example, tmp_path, name="i2c", specs=later, lines=this_next)
    temp = r.shopping / f"{NAME}.md.tmp"
    assert results == [err(1, shop_left(_list_file(r), NO_SPACE_MSG, temp))]
    assert temp.read_bytes() == first_half(FILE_47_48)
    assert [item.name for item in r.shopping.glob("*.tmp")] == [temp.name]
    moved = [("move", DENIED, "raise")]
    r, calls, results = _failed(home, example, tmp_path, name="i2d", specs=moved, lines=this_next)
    assert results == [err(1, shop_fail(_list_file(r), FILE_WRITE_DENIED))]
    assert calls[-2:] == [
        f"move shopping/{NAME}.md.tmp shopping/{NAME}.md",
        f"unlink shopping/{NAME}.md.tmp",
    ]
    assert not list(r.shopping.glob("*.tmp"))


def _check_no_folder(home: Path, example: DataFolder, tmp_path: Path) -> None:
    """Input 3: a folder that cannot be made gives the list file as the first line."""
    r = _two(example, tmp_path, "i3")
    refuse = [rule("mkdir", r.shopping, DENIED)]
    result, _, _ = traced_on(home, r.root, refuse, "shop", "this", "next")
    assert result == err(
        1, shop_fail(r.shopping_file("2026-W47", "2026-W48"), FOLDER_CREATE_DENIED)
    )
    assert not r.shopping.exists()


def _check_interrupt(home: Path, example: DataFolder, tmp_path: Path) -> None:
    """Input 4: Ctrl+C exits with 130 and leaves the old file whole, and the next run saves."""
    r = _two(example, tmp_path, "i4", (f"{NAME}.md", b"old\n"))
    path = r.shopping_file("2026-W47", "2026-W48")
    temp = r.shopping / f"{NAME}.md.tmp"
    with shop_faults(r.root, rule("write", temp, CTRL_C)):
        result = call_main(home, ["shop", "2026-W47", "2026-W48", "--data", str(r.root)])
    assert result == (130, "", "")
    assert path.read_bytes() == b"old\n"
    assert not temp.exists()
    result, _, _ = traced_on(home, r.root, (), "shop", "2026-W47", "2026-W48")
    assert result == out(shop_47_48(path))
    assert path.read_bytes() == FILE_47_48


def test_f18_t15_shop_replaces_the_file_of_its_weeks_and_a_failed_save_names_that_file(
    example_folder: DataFolder, tmp_path: Path
) -> None:
    """The replace, four faults of the disk, a folder that cannot be made, and Ctrl+C."""
    home = make_home(tmp_path)
    _check_replace(home, example_folder, tmp_path)
    _check_failures(home, example_folder, tmp_path)
    _check_no_folder(home, example_folder, tmp_path)
    _check_interrupt(home, example_folder, tmp_path)
