"""The expected texts of F18: the outputs and the files for two weeks, the messages, and the helps.

Every text is written out as a literal, or built from literal templates, so a test reads no message
of the command and no prototype file. The two outputs and the file of the Chinese run are those of
the F18 prototype, the file of an English run follows the design, and each output ends with the
full path of the list file. The module also holds the menu of the second week, the nine weeks that
are one more than a list takes, the line for weeks with no dish, the line for too many weeks, the
two helps of the whole command, and the joining of weeks and of date ranges into one text. Nothing
here calls an interface of F18 when the module is imported. At import the module holds texts, lists
of texts, tuples, two byte strings, and functions.
"""

from collections.abc import Sequence
from pathlib import Path

from f05_texts import HELP_EN_LINES, HELP_ZH_LINES, lines_text

# ---------------------------------------------------------------- the menu of the second week

# The menu of 2026-W48 of the prototype, as the example folder of the two weeks holds it.
W48_MENU = """\
# 2026-W48: 23 to 29 November 2026
week = "2026-W48"

[monday]
lunch = []
dinner = ["red-braised-pork", "choy-sum", "rice"]

[tuesday]
lunch = []
dinner = []

[wednesday]
lunch = []
dinner = []

[thursday]
lunch = []
dinner = ["tomato-egg", "rice"]

[friday]
lunch = []
dinner = []

[saturday]
lunch = []
dinner = []

[sunday]
lunch = []
dinner = []
"""

# The nine weeks 2026-W40 to 2026-W48, one more than a list takes.
NINE = tuple(f"2026-W{number}" for number in range(40, 49))

# ---------------------------------------------------------------- joining weeks and ranges


def _ascii_edge(text: str) -> bool:
    """Tells whether a character is an ASCII letter or digit."""
    return text.isascii() and text.isalnum()


def and_text(items: Sequence[str], zh: bool = False) -> str:
    """Joins items into the list of a sentence, in English or in Chinese.

    English joins two items with " and ", and three or more with ", " and "and " before the last.
    Chinese uses a comma of its own between items and the word for "and" before the last one, with
    a space next to that word where the item beside it ends or starts with an ASCII letter or
    digit.

    Args:
        items: The texts, at least one.
        zh: True for the Chinese form.

    Returns:
        The joined text.
    """
    if len(items) == 1:
        return items[0]
    if not zh:
        if len(items) == 2:
            return f"{items[0]} and {items[1]}"
        return f"{', '.join(items[:-1])}, and {items[-1]}"
    head = "、".join(items[:-1])
    left = " " if _ascii_edge(head[-1]) else ""
    right = " " if _ascii_edge(items[-1][0]) else ""
    return f"{head}{left}和{right}{items[-1]}"


# ---------------------------------------------------------------- the two weeks of the prototype


def shop_47_48(path: Path | str) -> list[str]:
    """Gives the 28 lines of the English output for 2026-W47 and 2026-W48, saved at ``path``."""
    return [
        "Shopping list for 2026-W47 and 2026-W48, 16 to 29 November 2026: 6 meals, 14 dishes",
        "",
        "Vegetables and fruit",
        "  Tomato          900 g",
        "  Choy sum        2 kg",
        "  Scallion        8 stalks",
        "  Ginger          9 slices",
        "  Garlic          14 cloves",
        "Meat and seafood",
        "  Pork belly      500 g",
        "  Minced pork     100 g",
        "  Chicken wings   1 kg",
        "Eggs, dairy, and tofu",
        "  Egg             8 pieces",
        "  Tofu            1 block",
        "Rice, flour, and oil",
        "  Rice            960 g",
        "  Noodles         200 g",
        "Seasonings",
        "  Rock sugar      30 g",
        "  Doubanjiang     15 ml",
        "  White pepper    to taste",
        "Other",
        "  Cola            2 cans",
        "",
        "Not on the list, because they are in the pantry: Cooking oil, Salt, Sugar, Soy sauce, "
        "Sichuan pepper",
        "",
        f"Saved {path}",
    ]


def shop_47_48_zh(path: Path | str) -> list[str]:
    """Gives the 28 lines of the Chinese output for 2026-W47 and 2026-W48, saved at ``path``."""
    return [
        "2026-W47 和 2026-W48 购物清单，2026年11月16日至29日：6 餐，14 道菜",
        "",
        "蔬菜水果",
        "  番茄         900 g",
        "  菜心         2 kg",
        "  葱           8 根",
        "  姜           9 片",
        "  大蒜         14 瓣",
        "肉类水产",
        "  五花肉       500 g",
        "  猪肉末       100 g",
        "  鸡翅中       1 kg",
        "蛋奶豆制品",
        "  鸡蛋         8 个",
        "  豆腐         1 块",
        "米面粮油",
        "  大米         960 g",
        "  面条         200 g",
        "调味品",
        "  冰糖         30 g",
        "  郫县豆瓣酱   15 ml",
        "  白胡椒粉     适量",
        "其他",
        "  可乐         2 罐",
        "",
        "常备，不用买：食用油、盐、糖、生抽、花椒",
        "",
        f"已保存 {path}",
    ]


_FILE_ZH_47_48 = [
    "# 2026-W47 和 2026-W48 购物清单",
    "",
    "2026年11月16日至29日：6 餐，14 道菜。",
    "",
    "## 蔬菜水果",
    "",
    "- [ ] 番茄 900 g",
    "- [ ] 菜心 2 kg",
    "- [ ] 葱 8 根",
    "- [ ] 姜 9 片",
    "- [ ] 大蒜 14 瓣",
    "",
    "## 肉类水产",
    "",
    "- [ ] 五花肉 500 g",
    "- [ ] 猪肉末 100 g",
    "- [ ] 鸡翅中 1 kg",
    "",
    "## 蛋奶豆制品",
    "",
    "- [ ] 鸡蛋 8 个",
    "- [ ] 豆腐 1 块",
    "",
    "## 米面粮油",
    "",
    "- [ ] 大米 960 g",
    "- [ ] 面条 200 g",
    "",
    "## 调味品",
    "",
    "- [ ] 冰糖 30 g",
    "- [ ] 郫县豆瓣酱 15 ml",
    "- [ ] 白胡椒粉 适量",
    "",
    "## 其他",
    "",
    "- [ ] 可乐 2 罐",
    "",
    "常备，不用买：食用油、盐、糖、生抽、花椒",
]
_FILE_EN_47_48 = [
    "# Shopping list for 2026-W47 and 2026-W48",
    "",
    "16 to 29 November 2026: 6 meals, 14 dishes.",
    "",
    "## Vegetables and fruit",
    "",
    "- [ ] Tomato 900 g",
    "- [ ] Choy sum 2 kg",
    "- [ ] Scallion 8 stalks",
    "- [ ] Ginger 9 slices",
    "- [ ] Garlic 14 cloves",
    "",
    "## Meat and seafood",
    "",
    "- [ ] Pork belly 500 g",
    "- [ ] Minced pork 100 g",
    "- [ ] Chicken wings 1 kg",
    "",
    "## Eggs, dairy, and tofu",
    "",
    "- [ ] Egg 8 pieces",
    "- [ ] Tofu 1 block",
    "",
    "## Rice, flour, and oil",
    "",
    "- [ ] Rice 960 g",
    "- [ ] Noodles 200 g",
    "",
    "## Seasonings",
    "",
    "- [ ] Rock sugar 30 g",
    "- [ ] Doubanjiang 15 ml",
    "- [ ] White pepper to taste",
    "",
    "## Other",
    "",
    "- [ ] Cola 2 cans",
    "",
    "Not on the list, because they are in the pantry: Cooking oil, Salt, Sugar, Soy sauce, "
    "Sichuan pepper",
]

# The file of the Chinese run, the block "The saved file" of the prototype, and of an English run.
PROTOTYPE_FILE_18 = lines_text(*_FILE_ZH_47_48).encode("utf-8")
FILE_47_48 = lines_text(*_FILE_EN_47_48).encode("utf-8")

# ---------------------------------------------------------------- the dates of several weeks

_EIGHT_EN = (
    "17 to 23 August 2026, 31 August to 6 September 2026, 14 to 20 September 2026, "
    "28 September to 4 October 2026, 12 to 18 October 2026, 26 October to 1 November 2026, "
    "9 to 15 November 2026, and 23 to 29 November 2026"
)
_EIGHT_ZH = (
    "2026年8月17日至23日、2026年8月31日至9月6日、2026年9月14日至20日、"
    "2026年9月28日至10月4日、2026年10月12日至18日、2026年10月26日至11月1日、"
    "2026年11月9日至15日和 2026年11月23日至29日"
)

# The dates of weeks that are more than one: the weeks, the English text, and the Chinese text.
DATE_RANGES: list[tuple[tuple[str, ...], str, str]] = [
    (("2026-W47", "2026-W48"), "16 to 29 November 2026", "2026年11月16日至29日"),
    (("2026-W46", "2026-W47"), "9 to 22 November 2026", "2026年11月9日至22日"),
    (
        ("2025-W52", "2026-W01"),
        "22 December 2025 to 4 January 2026",
        "2025年12月22日至2026年1月4日",
    ),
    (
        ("2026-W52", "2026-W53", "2027-W01"),
        "21 December 2026 to 10 January 2027",
        "2026年12月21日至2027年1月10日",
    ),
    (
        ("2026-W52", "2027-W02"),
        "21 to 27 December 2026 and 11 to 17 January 2027",
        "2026年12月21日至27日和 2027年1月11日至17日",
    ),
    (
        ("2026-W53", "2027-W02"),
        "28 December 2026 to 3 January 2027 and 11 to 17 January 2027",
        "2026年12月28日至2027年1月3日和 2027年1月11日至17日",
    ),
    (
        tuple(f"2026-W{number}" for number in range(41, 49)),
        "5 October to 29 November 2026",
        "2026年10月5日至11月29日",
    ),
    (tuple(f"2026-W{number}" for number in range(34, 49, 2)), _EIGHT_EN, _EIGHT_ZH),
    (
        ("2026-W49", "2026-W50", "2026-W51", "2026-W52"),
        "30 November to 27 December 2026",
        "2026年11月30日至12月27日",
    ),
    (("2026-W26", "2026-W27"), "22 June to 5 July 2026", "2026年6月22日至7月5日"),
    (
        ("2026-W47", "2026-W48", "2026-W49"),
        "16 November to 6 December 2026",
        "2026年11月16日至12月6日",
    ),
    (
        ("2026-W47", "2026-W49"),
        "16 to 22 November 2026 and 30 November to 6 December 2026",
        "2026年11月16日至22日和 2026年11月30日至12月6日",
    ),
    (
        ("2026-W45", "2026-W47", "2026-W49"),
        "2 to 8 November 2026, 16 to 22 November 2026, and 30 November to 6 December 2026",
        "2026年11月2日至8日、2026年11月16日至22日和 2026年11月30日至12月6日",
    ),
    (
        ("2026-W53", "2027-W01"),
        "28 December 2026 to 10 January 2027",
        "2026年12月28日至2027年1月10日",
    ),
]

# ---------------------------------------------------------------- the lines of weeks with no dish


def no_dishes_n(weeks: Sequence[str]) -> str:
    """Gives the English line for two or more weeks whose menus hold no dish."""
    return (
        f"The menus for {and_text(weeks)} have no dishes, so there is nothing to buy. "
        "No file was saved."
    )


def no_dishes_n_zh(weeks: Sequence[str]) -> str:
    """Gives the Chinese line for two or more weeks whose menus hold no dish."""
    return f"{and_text(weeks, True)} 的菜单没有菜，所以没有要买的东西。没有保存文件。"


# ---------------------------------------------------------------- too many weeks


def too_many(number: int) -> str:
    """Gives the English line for ``number`` different weeks, when a list takes at most 8."""
    return f"Name at most 8 different weeks for one list, not {number}."


def too_many_zh(number: int) -> str:
    """Gives the Chinese line for ``number`` different weeks, when a list takes at most 8."""
    return f"一份清单最多写 8 个不同的周，这里写了 {number} 个。"


# ---------------------------------------------------------------- the helps of the command

_COMMANDS_EN = [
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
    "  shop [WEEK...]        Make the shopping list of one or more week menus.",
    "",
    "Options:",
    "  --lang en|zh          The language of the output. Default: the settings, else English.",
    "  --data FOLDER         The data folder. Default: RECIPE_MENU_DATA, else ~/recipe-menu.",
    "  --version             Show the version.",
    "  --help                Show this help.",
]
_COMMANDS_ZH = [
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
    "  shop [周...]          生成一个或多个周菜单的购物清单。",
    "",
    "选项：",
    "  --lang en|zh          输出语言。默认：设置里的语言，否则英文。",
    "  --data 文件夹         数据文件夹。默认：RECIPE_MENU_DATA，否则 ~/recipe-menu。",
    "  --version             显示版本。",
    "  --help                显示这份帮助。",
]

# The 24 lines of the help of the whole command in English and in Chinese.
HELP_18 = [*HELP_EN_LINES[:4], *_COMMANDS_EN, "", HELP_EN_LINES[-1]]
HELP_18_ZH = [*HELP_ZH_LINES[:4], *_COMMANDS_ZH, "", HELP_ZH_LINES[-1]]
