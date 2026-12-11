"""The expected texts of F17: the new lines of ``menu suggest``, the setting, and the recipe lists.

Every text is written out as a literal, or built from literal templates, so a test imports no
message of the command or of the settings, and reads no prototype file. A count of 1 takes the
form for one, as the test plan says. The module holds the left-out line and the after-all line in
English and in Chinese, with the forms for one week, for more weeks, and for a tag, the place and
the message of the wrong value of the number of weeks, the text of the unknown-key message, the
lists of recipe IDs that the cases name, the menu of the two-week folder, and the text that the
command cannot fill. Nothing here calls an interface of F17 when the module is imported.
"""

from collections.abc import Sequence

from f05_texts import Msg, lines_text, unknown_key
from f07_texts import Prob
from recipe_menu.lang import BiText

# ---------------------------------------------------------------- the lists of recipe IDs

# The 6 recipes that the example's menu of 2026-W47 holds.
W47_IDS = ["choy-sum", "cola-wings", "mapo-tofu", "rice", "tomato-egg", "tomato-egg-noodles"]
# The 34 recipes of the recent folder that 2026-W47 does not hold.
OTHER34 = [
    *(f"home-{number:02d}" for number in range(1, 19)),
    *(f"quick-{number:02d}" for number in range(1, 14)),
    "red-braised-pork",
    "spicy-01",
    "spicy-02",
]
HOME14 = [f"home-{number:02d}" for number in range(1, 15)]
MIX14 = [
    *(f"home-{number:02d}" for number in range(15, 19)),
    *(f"quick-{number:02d}" for number in range(1, 11)),
]
# The 12 recipes of the recent folder that neither of the two lists above holds.
TWELVE = [
    "choy-sum",
    "cola-wings",
    "mapo-tofu",
    "quick-11",
    "quick-12",
    "quick-13",
    "red-braised-pork",
    "rice",
    "spicy-01",
    "spicy-02",
    "tomato-egg",
    "tomato-egg-noodles",
]
QUICK13 = [f"quick-{number:02d}" for number in range(1, 14)]
# The name of the tag that the cases give to the option for a tag, in English and in Chinese.
QUICK_TAG: Msg = ("quick", "快手")

# ---------------------------------------------------------------- the weeks as a list


def _and_list(weeks: Sequence[str], zh: bool) -> str:
    """Joins the weeks as a list with "and", as the lines of the command show them."""
    if len(weeks) == 1:
        return weeks[0]
    if zh:
        return "、".join(weeks[:-1]) + " 和 " + weeks[-1]
    if len(weeks) == 2:
        return f"{weeks[0]} and {weeks[1]}"
    return ", ".join(weeks[:-1]) + f", and {weeks[-1]}"


# ---------------------------------------------------------------- the new lines


def left_out(count: int, weeks: Sequence[str], tag: str | None = None) -> str:
    """Gives the left-out line in English, for one week or more, with the tag when it is given."""
    recipes = "recipe" if count == 1 else "recipes"
    have = "has" if count == 1 else "have"
    menus = "the menu of" if len(weeks) == 1 else "the menus of"
    line = f"Left out the {count} {recipes} of {menus} {_and_list(weeks, False)}"
    if tag is not None:
        line += f' that {have} the tag "{tag}"'
    return line + "."


def left_out_zh(count: int, weeks: Sequence[str], tag: str | None = None) -> str:
    """Gives the left-out line in Chinese, which is the same for every count."""
    names = _and_list(weeks, True)
    if tag is None:
        return f"避开了 {names} 菜单里的 {count} 个菜谱。"
    return f"避开了 {names} 菜单里带有标签“{tag}”的 {count} 个菜谱。"


def after_all(count: int, weeks: Sequence[str], tag: str | None = None) -> str:
    """Gives the after-all line in English, for one week or more, with the tag when it is given."""
    meals = "meal" if count == 1 else "meals"
    of = weeks[0] if len(weeks) == 1 else f"the menus of {_and_list(weeks, False)}"
    if tag is None:
        end = "no other recipe was left"
    else:
        end = f'no other recipe with the tag "{tag}" was left'
    return f"{count} {meals} got a recipe of {of} after all, because {end}."


def after_all_zh(count: int, weeks: Sequence[str], tag: str | None = None) -> str:
    """Gives the after-all line in Chinese, which is the same for every count."""
    of = weeks[0] + " 的菜谱" if len(weeks) == 1 else _and_list(weeks, True) + " 菜单里的菜谱"
    end = "没有别的菜谱可选了" if tag is None else f"没有别的带有标签“{tag}”的菜谱可选了"
    return f"有 {count} 餐还是用了 {of}，因为{end}。"


def new_lines(
    zh: bool,
    left: tuple[int, Sequence[str]] | None = None,
    after: tuple[int, Sequence[str]] | None = None,
    tag: Msg | None = None,
) -> list[str]:
    """Gives the left-out line and the after-all line that a run writes, in a language.

    Args:
        zh: Whether the lines are in Chinese.
        left: The count and the weeks of the left-out line, or ``None`` for no such line.
        after: The count and the weeks of the after-all line, or ``None`` for no such line.
        tag: The English and the Chinese name of the tag of the run, or ``None``.
    """
    name = None if tag is None else tag[1 if zh else 0]
    lines: list[str] = []
    if left is not None:
        lines.append((left_out_zh if zh else left_out)(left[0], left[1], name))
    if after is not None:
        lines.append((after_all_zh if zh else after_all)(after[0], after[1], name))
    return lines


def plus(lines: Sequence[str], *added: str) -> list[str]:
    """Gives the lines with the added lines put in right after the first line."""
    return [lines[0], *added, *lines[1:]]


# ---------------------------------------------------------------- the setting

RECENT_WEEKS = BiText("recent_weeks", "避开的周数")
RECENT_WEEKS_NOT_0_TO_52: Msg = (
    '"recent_weeks" must be a whole number from 0 to 52, such as 2, or 0 to leave out no week.',
    "“recent_weeks”必须是 0 到 52 之间的整数，比如 2；写 0 就不避开任何一周。",
)
E_RECENT = Prob("settings.toml", ("recent_weeks", "避开的周数"), RECENT_WEEKS_NOT_0_TO_52)
SIX_KEYS = ["language", "meals", "servings", "dishes", "editor", "recent_weeks"]


def keys_6(key: str) -> Msg:
    """Gives the two texts of the unknown-key problem of the settings, with a mark for the keys.

    The checks of the tests replace the mark by a check of the list: one list of the six keys in
    their order, joined as a list with "and", which may go on with the keys of a later feature.
    """
    return unknown_key(key)


# ---------------------------------------------------------------- the files of the cases

# The text whose Monday dinner has no place that the command can find.
TEXT_S = lines_text('week = "2026-W48"', "[monday]", "dinner = [", "]")

TWO_WEEK_MENU = """\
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
