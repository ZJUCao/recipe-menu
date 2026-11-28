"""The run function of the ``edit`` command."""

from recipe_menu.app import Arguments, Context


def run_edit(context: Context, arguments: Arguments) -> int:
    """Edits one recipe in the editor of the settings, then checks it.

    It checks ``ID`` with ``is_recipe_id`` before it reads a file, and lists ``recipes/`` with
    ``list_recipe_ids``. It starts the editor with the recipe's full path as its last argument,
    waits until the editor ends, lists ``recipes/`` again, and checks the recipe with
    ``check_recipe``. It writes the report to ``context.out``. It stops at the first error of a
    listing with ``stop_at_error``. It writes no file.

    The mock reads no file, starts nothing, writes nothing, raises nothing, and gives 0.

    Args:
        context: The language, the data folder, the settings, and the streams. It uses
            ``context.settings.editor`` and ``context.input``, and neither ``context.today`` nor
            ``context.random``.
        arguments: What the command line gave. ``arguments.values`` is ``(ID,)``.

    Returns:
        0 when the check found no error, and 1 for an error of a listing, an unknown ID, an
        editor that cannot be found, cannot start, or ends with an exit code other than 0, a
        recipe that is gone after the editor, or an error found by the check.

    Raises:
        UsageError: ``ID`` breaks the rule of ``is_recipe_id``.
    """
    return 0
