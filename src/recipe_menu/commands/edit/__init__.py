"""The ``edit`` command: open a recipe in the editor of the settings, then check the recipe."""

from typing import Final

from recipe_menu.app import Argument, Command, FolderUse
from recipe_menu.commands.edit._run import run_edit
from recipe_menu.commands.edit.messages import EDIT_HELP, ID_ARGUMENT

__all__ = ["EDIT_COMMAND"]

# The description of ``recipe-menu edit``, with the required argument ``ID`` and no option.
EDIT_COMMAND: Final[Command] = Command(
    words=("edit",),
    help_line=EDIT_HELP,
    run=run_edit,
    argument=Argument(ID_ARGUMENT),
    options=(),
    folder=FolderUse.READ,
)
