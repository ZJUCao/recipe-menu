"""The messages of ``edit``: the help line, the name of its argument, and the lines it writes.

``ERROR_COUNT`` and ``WARNING_COUNT`` are plurals, each picked by its ``count``. ``QUICK_EXIT``
ends with no line break. Every message is internal to the module.
"""

from typing import Final

from recipe_menu.text import Message, Plural

# The line of ``edit`` in the help, and the name of its argument.
EDIT_HELP: Final[Message] = Message(
    "Edit a recipe in your editor, then check it.",
    "在编辑器里修改一个菜谱，然后检查它。",
)
ID_ARGUMENT: Final[Message] = Message("ID", "ID")
# The errors about the ID. The first is raised as a usage error, the second is written.
NOT_A_RECIPE_ID: Final[Message] = Message(
    '"{id}" is not a recipe ID. Run "recipe-menu list" to see the IDs.',
    "“{id}”不是菜谱 ID。运行“recipe-menu list”查看菜谱 ID。",
)
UNKNOWN_ID: Final[Message] = Message(
    'No recipe has the ID "{id}". Run "recipe-menu search {id}" to find it.',
    "没有 ID 为“{id}”的菜谱。运行“recipe-menu search {id}”查找它。",
)
# The first line, once the editor has started.
OPENED_IN_NOTEPAD: Final[Message] = Message(
    "Opened {file} in Notepad. Close Notepad when you are done.",
    "已用记事本打开 {file}。改完后关闭记事本。",
)
OPENED_IN_EDITOR: Final[Message] = Message(
    'Opened {file} in "{editor}". Close the editor when you are done.',
    "已用“{editor}”打开 {file}。改完后关闭编辑器。",
)
# The lines of an editor that cannot be found, cannot start, or ends with an error.
EDITOR_NOT_FOUND: Final[Message] = Message(
    'Cannot start the editor "{editor}": no program of that name was found. '
    'Name your editor in settings.toml, such as editor = "code --wait".',
    "无法启动编辑器“{editor}”：找不到这个名称的程序。"
    '请在 settings.toml 里写上你的编辑器，比如 editor = "code --wait"。',
)
EDITOR_NOT_STARTED: Final[Message] = Message(
    'Cannot start the editor "{editor}". The system says: {reason}',
    "无法启动编辑器“{editor}”。系统提示：{reason}",
)
EDITOR_FAILED: Final[Message] = Message(
    'The editor "{editor}" ended with exit code {code}, so the recipe was not checked. '
    'Run "recipe-menu check" to check it.',
    "编辑器“{editor}”以退出码 {code} 结束，所以没有检查这个菜谱。运行“recipe-menu check”检查它。",
)
# The prompt of an editor that ends at once. It ends with no line break.
QUICK_EXIT: Final[Message] = Message(
    "The editor closed at once, maybe because it opened the recipe in a window that was "
    "already open. When you have saved the recipe there, press Enter: ",
    "编辑器马上就关闭了，可能是因为它在已经打开的窗口里打开了这个菜谱。"
    "在那里改完并保存后，按 Enter：",
)
GONE: Final[Message] = Message(
    "The recipe {id} is gone: its file was deleted or renamed while the editor was open.",
    "菜谱 {id} 不见了：编辑器打开期间，它的文件被删除或改了名。",
)
# The count lines of the report.
CHECKED_CLEAN: Final[Message] = Message(
    "Checked {id}: no errors.",
    "已检查 {id}：没有错误。",
)
CHECKED_WARNINGS: Final[Message] = Message(
    "Checked {id}: no errors, {warnings}.",
    "已检查 {id}：没有错误，有 {warnings}。",
)
CHECKED_PROBLEMS: Final[Message] = Message(
    "Checked {id}: {problems}.",
    "已检查 {id}：有 {problems}。",
)
# The closing lines after an error.
EDIT_AGAIN: Final[Message] = Message(
    'Run "recipe-menu edit {id}" to fix it.',
    "运行“recipe-menu edit {id}”改正它。",
)
FIX_AND_CHECK: Final[Message] = Message(
    'Fix the errors, then run "recipe-menu check".',
    "改正错误后，运行“recipe-menu check”。",
)

# The counts of problems in ``CHECKED_WARNINGS`` and ``CHECKED_PROBLEMS``.
ERROR_COUNT: Final[Plural] = Plural(
    Message("{count} error", "{count} 个错误"),
    Message("{count} errors", "{count} 个错误"),
)
WARNING_COUNT: Final[Plural] = Plural(
    Message("{count} warning", "{count} 个警告"),
    Message("{count} warnings", "{count} 个警告"),
)
