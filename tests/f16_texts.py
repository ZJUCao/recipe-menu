"""The expected texts of F16, as literals and as builders from literal templates.

The module holds the messages of ``edit`` and of the key ``editor`` of the settings as pairs of an
English text and a Chinese text, the first lines, the prompt, and the report of the check as
builders, the prototype texts, and the help. The list of keys in the message of an unknown key is
a mark that the check of ``f16_support`` reads by its start. Every other text is written out in
full, so a test imports no message of the command, of the settings, of the check, or of the
application, and reads no prototype file. A line names a recipe's file with the system's separator,
as a problem does. Nothing here calls an interface of F16 when the module is imported. Chinese
full-width marks are written in string literals only.
"""

from collections.abc import Sequence
from pathlib import Path

from f05_texts import (
    HELP_EN_LINES,
    HELP_ZH_LINES,
    Msg,
    Result,
    empty_text,
    lines_text,
    not_a_text,
    unknown_key,
)
from f07_texts import MISSING_BRACKET, PORK, Prob, p_line
from f09_texts import E_MAPO
from f15_texts import block, pick
from recipe_menu.lang import BiText

MAPO_ERROR = E_MAPO
MISSING_BRACKET_AT_3 = Prob("recipes/tomato-egg.toml", p_line(3), MISSING_BRACKET)

# ---------------------------------------------------------------- the messages of edit

EDIT_HELP: Msg = (
    "Edit a recipe in your editor, then check it.",
    "在编辑器里修改一个菜谱，然后检查它。",
)
QUICK: Msg = (
    "The editor closed at once, maybe because it opened the recipe in a window that was already "
    "open. When you have saved the recipe there, press Enter: ",
    "编辑器马上就关闭了，可能是因为它在已经打开的窗口里打开了这个菜谱。"
    "在那里改完并保存后，按 Enter：",
)
FIX_AND_CHECK: Msg = (
    'Fix the errors, then run "recipe-menu check".',
    "改正错误后，运行“recipe-menu check”。",
)


def not_a_recipe_id(value: str) -> Msg:
    """Gives ``NOT_A_RECIPE_ID`` of ``edit`` for a value."""
    return (
        f'"{value}" is not a recipe ID. Run "recipe-menu list" to see the IDs.',
        f"“{value}”不是菜谱 ID。运行“recipe-menu list”查看菜谱 ID。",
    )


def unknown_id(value: str) -> Msg:
    """Gives ``UNKNOWN_ID`` of ``edit`` for an ID."""
    return (
        f'No recipe has the ID "{value}". Run "recipe-menu search {value}" to find it.',
        f"没有 ID 为“{value}”的菜谱。运行“recipe-menu search {value}”查找它。",
    )


def editor_not_found(editor: str) -> Msg:
    """Gives ``EDITOR_NOT_FOUND`` for a program as the settings write it."""
    return (
        f'Cannot start the editor "{editor}": no program of that name was found. Name your '
        'editor in settings.toml, such as editor = "code --wait".',
        f"无法启动编辑器“{editor}”：找不到这个名称的程序。"
        '请在 settings.toml 里写上你的编辑器，比如 editor = "code --wait"。',
    )


def editor_not_started(editor: str, reason: str) -> Msg:
    """Gives ``EDITOR_NOT_STARTED`` for a program and the system's reason."""
    return (
        f'Cannot start the editor "{editor}". The system says: {reason}',
        f"无法启动编辑器“{editor}”。系统提示：{reason}",
    )


def editor_failed(editor: str, code: int) -> Msg:
    """Gives ``EDITOR_FAILED`` for a program and the exit code that it gave."""
    return (
        f'The editor "{editor}" ended with exit code {code}, so the recipe was not checked. '
        'Run "recipe-menu check" to check it.',
        f"编辑器“{editor}”以退出码 {code} 结束，所以没有检查这个菜谱。"
        "运行“recipe-menu check”检查它。",
    )


def gone(recipe_id: str) -> Msg:
    """Gives ``GONE`` for an ID."""
    return (
        f"The recipe {recipe_id} is gone: its file was deleted or renamed while the editor "
        "was open.",
        f"菜谱 {recipe_id} 不见了：编辑器打开期间，它的文件被删除或改了名。",
    )


def edit_again(recipe_id: str) -> Msg:
    """Gives ``EDIT_AGAIN`` for an ID."""
    return (
        f'Run "recipe-menu edit {recipe_id}" to fix it.',
        f"运行“recipe-menu edit {recipe_id}”改正它。",
    )


# ---------------------------------------------------------------- the first lines


def relative(recipe_id: str) -> str:
    """Gives the file of a recipe relative to the data folder, with the system's separator."""
    return str(Path("recipes", f"{recipe_id}.toml"))


def opened(recipe_id: str, editor: str, *, zh: bool = False) -> str:
    """Gives ``OPENED_IN_EDITOR`` for a recipe and a program as the settings write it."""
    file = relative(recipe_id)
    if zh:
        return f"已用“{editor}”打开 {file}。改完后关闭编辑器。"
    return f'Opened {file} in "{editor}". Close the editor when you are done.'


def notepad(recipe_id: str, *, zh: bool = False) -> str:
    """Gives ``OPENED_IN_NOTEPAD`` for a recipe."""
    file = relative(recipe_id)
    if zh:
        return f"已用记事本打开 {file}。改完后关闭记事本。"
    return f"Opened {file} in Notepad. Close Notepad when you are done."


# ---------------------------------------------------------------- the report of the check


def _count_of(number: int, *, errors: bool, zh: bool) -> str:
    """Gives ``ERROR_COUNT`` or ``WARNING_COUNT`` for a number."""
    if zh:
        return f"{number} 个{'错误' if errors else '警告'}"
    word = "error" if errors else "warning"
    return f"{number} {word}" + ("" if number == 1 else "s")


def count_line(
    recipe_id: str, errors: Sequence[Prob], warnings: Sequence[Prob], *, zh: bool = False
) -> str:
    """Gives the count line of the report for the errors and the warnings of a check."""
    if not errors and not warnings:
        return f"已检查 {recipe_id}：没有错误。" if zh else f"Checked {recipe_id}: no errors."
    if not errors:
        count = _count_of(len(warnings), errors=False, zh=zh)
        if zh:
            return f"已检查 {recipe_id}：没有错误，有 {count}。"
        return f"Checked {recipe_id}: no errors, {count}."
    parts = [_count_of(len(errors), errors=True, zh=zh)]
    if warnings:
        parts.append(_count_of(len(warnings), errors=False, zh=zh))
    if zh:
        return f"已检查 {recipe_id}：有 {'和 '.join(parts)}。"
    return f"Checked {recipe_id}: {' and '.join(parts)}."


def report(
    recipe_id: str, errors: Sequence[Prob], warnings: Sequence[Prob], *, zh: bool = False
) -> list[str]:
    """Gives the lines of the report: an empty line, the count line, the blocks, the last line.

    The last line is written only with an error: it asks for another edit when every error is in
    the recipe's file, and otherwise for a fix and a check.
    """
    lines = [
        "",
        count_line(recipe_id, errors, warnings, zh=zh),
        *block(zh, *errors),
        *block(zh, *warnings),
    ]
    if errors:
        mine = f"recipes/{recipe_id}.toml"
        message = edit_again(recipe_id) if all(e.file == mine for e in errors) else FIX_AND_CHECK
        lines.append(pick(message, zh))
    return lines


def ok(recipe_id: str, editor: str, *, zh: bool = False) -> list[str]:
    """Gives the first line and the report of a clean check."""
    return [opened(recipe_id, editor, zh=zh), *report(recipe_id, [], [], zh=zh)]


def quick_ok(recipe_id: str, editor: str, *, zh: bool = False) -> list[str]:
    """Gives the first line, the prompt, and the report of a clean check."""
    return [
        opened(recipe_id, editor, zh=zh),
        pick(QUICK, zh),
        *report(recipe_id, [], [], zh=zh),
    ]


def result(code: int, out: Sequence[str] = (), err: Sequence[str] = ()) -> Result:
    """Gives ``(code, out, err)`` for the lines of each stream, each ended by a line break."""
    return code, lines_text(*out), lines_text(*err)


# ---------------------------------------------------------------- the prototype


def _proto_mistake() -> list[str]:
    """Gives the 6 lines of the prototype "An edit that leaves a mistake"."""
    mapo = relative("mapo-tofu")
    return [
        notepad("mapo-tofu"),
        "",
        "Checked mapo-tofu: 1 error.",
        f"  {mapo}, ingredient 3",
        '    Unknown ingredient "豆瓣酱". Add it to the catalog, or use its name in the catalog.',
        'Run "recipe-menu edit mapo-tofu" to fix it.',
    ]


PROTO_MISTAKE = _proto_mistake()
PROTO_CLEAN_ZH = [notepad("mapo-tofu", zh=True), "", "已检查 mapo-tofu：没有错误。"]
PROTO_UNKNOWN = [unknown_id("mapo")[0]]
PORK_WARNING = PORK

# ---------------------------------------------------------------- the settings

EDITOR_PLACE = BiText("editor", "编辑器")
EDITOR_NOT_A_COMMAND: Msg = (
    '"editor" must name a program and then its options, such as editor = "code --wait". '
    "Put a path with spaces in double quotation marks, and close each one.",
    '“editor”必须先写程序，再写它的选项，比如 editor = "code --wait"。'
    "带空格的路径要放在英文双引号里，每个引号都要配对。",
)


FIVE_KEYS = ["language", "meals", "servings", "dishes", "editor"]


def unknown_key_of_five(key: str) -> Msg:
    """Gives the two texts of an unknown-key problem for the settings.

    With the key colour they are the plan's ``KEYS_5``.

    The list of keys is a mark. ``assert_problems`` and ``assert_keys_text`` of ``f16_support``
    replace the mark by a check of the list: ``and_list`` of one list of keys that starts with
    ``FIVE_KEYS``, in this order, as F05-T10 checks its three keys. With the keys of F16 the
    texts are ``Unknown key "colour". The keys are language, meals, servings, dishes, and
    editor.`` and its Chinese text, and the check holds when a later feature adds a key.
    """
    return unknown_key(key)


# ---------------------------------------------------------------- the help

_COMMANDS_EN = (
    "Commands:",
    "  init                  Create the data folder with example data.",
    "  check                 Check every data file for mistakes.",
    "  list                  List the recipes.",
    "  show ID               Show one recipe.",
    "  search WORD...        Find recipes by name, ingredient, or tag.",
    "  add                   Add a recipe by answering questions.",
    "  edit ID               Edit a recipe in your editor, then check it.",
    "  menu new [WEEK]       Create an empty week menu.",
    "  menu show [WEEK]      Show a week menu.",
    "  menu suggest [WEEK]   Fill the empty meals of a week menu.",
    "  shop [WEEK]           Make the shopping list of a week menu.",
    "",
    "Options:",
    "  --lang en|zh          The language of the output. Default: the settings, else English.",
    "  --data FOLDER         The data folder. Default: RECIPE_MENU_DATA, else ~/recipe-menu.",
    "  --version             Show the version.",
    "  --help                Show this help.",
)
_COMMANDS_ZH = (
    "命令：",
    "  init                  创建数据文件夹和示例数据。",
    "  check                 检查每个数据文件有没有错误。",
    "  list                  列出菜谱。",
    "  show ID               查看一个菜谱。",
    "  search 词...          按名称、食材或标签找菜谱。",
    "  add                   回答问题，添加一个菜谱。",
    "  edit ID               在编辑器里修改一个菜谱，然后检查它。",
    "  menu new [周]         创建一个空的周菜单。",
    "  menu show [周]        查看一个周菜单。",
    "  menu suggest [周]     给一个周菜单的空餐填上菜。",
    "  shop [周]             生成一个周菜单的购物清单。",
    "",
    "选项：",
    "  --lang en|zh          输出语言。默认：设置里的语言，否则英文。",
    "  --data 文件夹         数据文件夹。默认：RECIPE_MENU_DATA，否则 ~/recipe-menu。",
    "  --version             显示版本。",
    "  --help                显示这份帮助。",
)
HELP_16 = [*HELP_EN_LINES[:4], *_COMMANDS_EN, "", HELP_EN_LINES[-1]]
HELP_16_ZH = [*HELP_ZH_LINES[:4], *_COMMANDS_ZH, "", HELP_ZH_LINES[-1]]

# ---------------------------------------------------------------- the problems of the key editor

_EDITOR_PAIR: Msg = ("editor", "编辑器")
E_EDITOR_NOT_A_TEXT = Prob("settings.toml", _EDITOR_PAIR, not_a_text("editor"))
E_EDITOR_EMPTY = Prob("settings.toml", _EDITOR_PAIR, empty_text("editor"))
E_EDITOR_COMMAND = Prob("settings.toml", _EDITOR_PAIR, EDITOR_NOT_A_COMMAND)
