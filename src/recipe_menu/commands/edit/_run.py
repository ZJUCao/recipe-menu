"""The run function of the ``edit`` command."""

from recipe_menu.app import Arguments, Context, UsageError, first_error, stop_at_error
from recipe_menu.commands.edit._editor import find_editor, pause_for_enter, run_editor
from recipe_menu.commands.edit._report import report_check
from recipe_menu.commands.edit.messages import (
    EDITOR_FAILED,
    GONE,
    NOT_A_RECIPE_ID,
    UNKNOWN_ID,
)
from recipe_menu.datafile import read_file_text
from recipe_menu.recipes import is_recipe_id, list_recipe_ids

# An editor that ends with exit code 0 within this many seconds, and leaves the recipe as it was,
# is taken for one that handed the file to a window that was already open.
QUICK_SECONDS = 2


def _list_ids(context: Context) -> frozenset[str] | int:
    """Lists ``recipes/``, and stops at the first error of the listing.

    Args:
        context: The data folder, the language, and the error stream.

    Returns:
        The recipe IDs, or 1 after the first error went to ``context.err``.
    """
    ids, problems = list_recipe_ids(context.folder)
    error = first_error(problems)
    if error is not None:
        return stop_at_error(context, error)
    return frozenset(ids)


def _after_editor(context: Context, recipe_id: str) -> int:
    """Lists ``recipes/`` again and writes the report of the check.

    Args:
        context: The language, the data folder, and the streams.
        recipe_id: The ID of the recipe.

    Returns:
        The exit code: 1 for an error of the listing, a recipe that is gone, or an error found by
        the check, and 0 otherwise.
    """
    ids = _list_ids(context)
    if isinstance(ids, int):
        return ids
    if recipe_id not in ids:
        context.err.write(GONE.render(context.lang, id=recipe_id) + "\n")
        return 1
    path = context.folder.recipe_file(recipe_id)
    return report_check(context, recipe_id, path)


def run_edit(context: Context, arguments: Arguments) -> int:
    """Edits one recipe in the editor of the settings, then checks it.

    It checks ``ID`` with ``is_recipe_id`` before it reads a file, and lists ``recipes/`` with
    ``list_recipe_ids``. It finds the editor with ``shutil.which``, reads the recipe's file with
    ``read_file_text``, and starts the editor with ``subprocess.Popen``, with the recipe's full
    path as its last argument. It waits until the editor ends, in steps of half a second. When
    the editor ended with exit code 0 in less than 2 seconds, it reads the recipe's file again
    and, when both reads gave the same result, writes the ``QUICK_EXIT`` prompt and reads one line
    from ``context.input``. It lists ``recipes/`` again and checks the recipe with ``check_recipe``.
    It writes the first line, the prompt, the line it echoes when the input is not a terminal,
    and the report to ``context.out``. The error lines go to
    ``context.err``: ``UNKNOWN_ID``, ``EDITOR_NOT_FOUND``, ``EDITOR_NOT_STARTED``,
    ``EDITOR_FAILED``, ``GONE``, and the lines of ``stop_at_error`` at the first error of a
    listing. It lets ``KeyboardInterrupt`` go on to ``cli``. It writes no file.

    Args:
        context: The language, the data folder, the settings, the streams, and the input stream.
            It uses ``context.settings.editor``, and neither ``context.today`` nor
            ``context.random``.
        arguments: What the command line gave. ``arguments.values`` is ``(ID,)``.

    Returns:
        0 when the check found no error, and 1 for an error of a listing, an unknown ID, an
        editor that cannot be found, cannot start, or ends with an exit code other than 0, a
        recipe that is gone after the editor, or an error found by the check.

    Raises:
        UsageError: ``ID`` breaks the rule of ``is_recipe_id``. It is raised before a file is
            read.
    """
    recipe_id = arguments.values[0]
    if not is_recipe_id(recipe_id):
        raise UsageError(NOT_A_RECIPE_ID, None, id=recipe_id)
    ids = _list_ids(context)
    if isinstance(ids, int):
        return ids
    if recipe_id not in ids:
        context.err.write(UNKNOWN_ID.render(context.lang, id=recipe_id) + "\n")
        return 1
    found = find_editor(context)
    if found is None:
        return 1
    path = context.folder.recipe_file(recipe_id)
    before = read_file_text(context.folder, path)
    ended = run_editor(context, found, path)
    if isinstance(ended, int):
        return ended
    if ended.code != 0:
        program = context.settings.editor[0]
        context.err.write(
            EDITOR_FAILED.render(context.lang, editor=program, code=ended.code) + "\n"
        )
        return 1
    if ended.seconds < QUICK_SECONDS and read_file_text(context.folder, path) == before:
        pause_for_enter(context)
    return _after_editor(context, recipe_id)
