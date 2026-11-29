"""Expected texts of the v0.2 flows (F14, F15, F16), from the prototypes and the designs.

Every text is a tuple of lines written out as literals, or built from the v0.1 texts of
``texts_start``, so no test reads a prototype file. A few texts are single lines as strings,
which the tuples use. `<data>` stands for the
data folder and `<home>` for the home folder. The helper module ``support`` fills them in.

At import the module holds only these texts. It runs no program and reads no file.
"""

from texts_start import CHECK_FIXED, HELP_EN, HELP_ZH

# F14 "Fill an empty week", output 1, for the week of the scenarios.
MENU_NEW_W48: tuple[str, ...] = (
    "Created <data>\\menus\\2026-W48.toml for 23 to 29 November 2026:",
    "7 days with lunch and dinner, all empty.",
    'Add recipe IDs to the meals, then run "recipe-menu check".',
)

# F14 "Fill an empty week", output 2.
SUGGEST_QUICK: tuple[str, ...] = (
    'Filled 14 empty meals of 2026-W48 with recipes that have the tag "quick".',
    "No recipe appears twice in the week.",
    'Run "recipe-menu menu show 2026-W48" to see the week.',
    'To swap a dish, empty its meal in menus\\2026-W48.toml, then run "recipe-menu menu suggest '
    '2026-W48" again.',
)

# F14 "Swap one dish".
SUGGEST_SWAP_ZH: tuple[str, ...] = (
    "已为 2026-W48 填好 1 个空餐。保留了已经有菜的 13 餐。",
    "运行“recipe-menu menu show 2026-W48”查看这一周。",
)

# F14 design choice 9: a week with no empty meal.
SUGGEST_FULL: tuple[str, ...] = (
    "2026-W48 has no empty meal. Nothing was changed.",
    'To swap a dish, empty its meal in menus\\2026-W48.toml, then run "recipe-menu menu suggest '
    '2026-W48" again.',
)

# F14 "Not enough recipes".
SUGGEST_SPICY: tuple[str, ...] = (
    'Filled 3 of 14 empty meals of 2026-W49 with recipes that have the tag "spicy".',
    '11 meals stay empty: no other recipe has the tag "spicy".',
)

# F14 design choice 9: the example week with one recipe left.
SUGGEST_PART: tuple[str, ...] = (
    "Filled 1 of 10 empty meals of 2026-W47. Kept the 4 meals that already have dishes.",
    "9 meals stay empty: no other recipe is left.",
)

# F14 design choice 9: a first fill with 3 meals a day.
SUGGEST_FIRST_THREE_MEALS: tuple[str, ...] = (
    "Filled 21 empty meals of 2026-W48.",
    "No recipe appears twice in the week.",
    'Run "recipe-menu menu show 2026-W48" to see the week.',
    'To swap a dish, empty its meal in menus\\2026-W48.toml, then run "recipe-menu menu suggest '
    '2026-W48" again.',
)

# F07 "After the fixes", for the suggest folder: 40 recipes and 2 week menus.
CHECK_FIXED_40: tuple[str, ...] = (
    CHECK_FIXED[0].replace("7 recipes, and 1 week menu", "40 recipes, and 2 week menus"),
    *CHECK_FIXED[1:],
)

# F07 "After the fixes", for the example folder with the recipe that `add` saved.
CHECK_FIXED_8: tuple[str, ...] = (
    CHECK_FIXED[0].replace("7 recipes", "8 recipes"),
    *CHECK_FIXED[1:],
)

# The help of F16 design 2.1, in English, from its first 4 lines to its last line.
_COMMANDS_EN: tuple[str, ...] = (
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
HELP_V02_EN: tuple[str, ...] = (*HELP_EN[:4], *_COMMANDS_EN, "", HELP_EN[-1])

# The help of F16 design 2.1, in Chinese.
_COMMANDS_ZH: tuple[str, ...] = (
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
HELP_V02_ZH: tuple[str, ...] = (*HELP_ZH[:4], *_COMMANDS_ZH, "", HELP_ZH[-1])

# F15 "In Chinese, with one wrong answer": the answers, one per line.
ANSWERS_ZH: tuple[str, ...] = (
    "garlic-broccoli",
    "蒜蓉西兰花",
    "Garlic broccoli",
    "",
    "快手, 素",
    "西兰花 300 g",
    "大蒜 4 瓣",
    "橄榄油 1 tbsp",
    "食用油 1 tbsp",
    "盐 适量",
    "",
    "西兰花切小朵，焯水 1 分钟，捞出沥干。",
    "大蒜切末，热油爆香。",
    "倒入西兰花翻炒，加盐调味。",
    "",
    "Cut the broccoli into florets. Blanch them for 1 minute and drain.",
    "Mince the garlic, and fry it in the hot oil until fragrant.",
    "Add the broccoli, stir-fry it, and season with salt.",
    "",
)

# F15 "In Chinese, with one wrong answer": the output, empty answers as two spaces.
ADD_ZH: tuple[str, ...] = (
    "菜谱 ID（也是文件名）：garlic-broccoli",
    "中文名：蒜蓉西兰花",
    "英文名：Garlic broccoli",
    "份数 [2]：",
    "标签，用逗号分隔：快手, 素",
    "食材，每行一个，写“名称 数量”，空行结束：",
    "  西兰花 300 g",
    "  大蒜 4 瓣",
    "  橄榄油 1 tbsp",
    "  目录里没有“橄榄油”。请输入目录里的名称，或先把它加入目录后再运行 add。",
    "  食用油 1 tbsp",
    "  盐 适量",
    "  ",
    "中文步骤，每行一步，空行结束：",
    "  西兰花切小朵，焯水 1 分钟，捞出沥干。",
    "  大蒜切末，热油爆香。",
    "  倒入西兰花翻炒，加盐调味。",
    "  ",
    "英文步骤，每行一步，空行结束（可以不写）：",
    "  Cut the broccoli into florets. Blanch them for 1 minute and drain.",
    "  Mince the garlic, and fry it in the hot oil until fragrant.",
    "  Add the broccoli, stir-fry it, and season with salt.",
    "  ",
    "已保存 <home>\\recipe-menu\\recipes\\garlic-broccoli.toml。检查没有发现问题。",
)

# F15 design 2.2, example of `add`: the file that the answers of F15 "In Chinese ..." make.
GARLIC_BROCCOLI_FILE: tuple[str, ...] = (
    'name = { zh = "蒜蓉西兰花", en = "Garlic broccoli" }',
    "servings = 2",
    'tags = ["快手", "素"]',
    "",
    "ingredients = [",
    '  { item = "西兰花", amount = "300 g" },',
    '  { item = "大蒜", amount = "4 瓣" },',
    '  { item = "食用油", amount = "1 tbsp" },',
    '  { item = "盐", amount = "适量" },',
    "]",
    "",
    "[steps]",
    "zh = [",
    '  "西兰花切小朵，焯水 1 分钟，捞出沥干。",',
    '  "大蒜切末，热油爆香。",',
    '  "倒入西兰花翻炒，加盐调味。",',
    "]",
    "en = [",
    '  "Cut the broccoli into florets. Blanch them for 1 minute and drain.",',
    '  "Mince the garlic, and fry it in the hot oil until fragrant.",',
    '  "Add the broccoli, stir-fry it, and season with salt.",',
    "]",
)

# The Chinese steps and the English steps of that recipe, as `show` lists them.
GARLIC_STEPS_ZH: tuple[str, ...] = (
    "  1. 西兰花切小朵，焯水 1 分钟，捞出沥干。",
    "  2. 大蒜切末，热油爆香。",
    "  3. 倒入西兰花翻炒，加盐调味。",
)
GARLIC_STEPS_EN: tuple[str, ...] = (
    "  1. Cut the broccoli into florets. Blanch them for 1 minute and drain.",
    "  2. Mince the garlic, and fry it in the hot oil until fragrant.",
    "  3. Add the broccoli, stir-fry it, and season with salt.",
)

# v0.2-S10: the answers of the English session, one per line.
ANSWERS_EN: tuple[str, ...] = (
    "egg-fried-rice",
    "蛋炒饭",
    "Egg fried rice",
    "0",
    "two",
    "3",
    "breakfast",
    "quick, staple",
    "Rice 1 cups",
    "Rice 300 g",
    "Egg 3",
    "Peanut 30 g",
    "Scallion 1 stalk",
    "Salt to taste",
    "Cooking oil 2 tbsp",
    "",
    "鸡蛋打散。",
    "热油炒蛋，加米饭和葱花翻炒。",
    "",
    "Beat the eggs.",
    "Scramble the eggs, then stir-fry them with the rice and scallion.",
    "",
)

# v0.2-S10: the output of the English session.
_SERVINGS_WRONG = "Servings must be a whole number from 1 to 100, such as 2."
_PEANUT = (
    '  The catalog has no "Peanut". Enter a name from the catalog, or add it to the catalog '
    "first and then run add again."
)
ADD_EN: tuple[str, ...] = (
    "Recipe ID (also the file name): egg-fried-rice",
    "Chinese name: 蛋炒饭",
    "English name: Egg fried rice",
    "Servings [2]: 0",
    _SERVINGS_WRONG,
    "Servings [2]: two",
    _SERVINGS_WRONG,
    "Servings [2]: 3",
    "Tags, separated by commas: breakfast",
    'Unknown tag "breakfast". The tags are quick, home-style, vegetarian, spicy, and staple.',
    "Tags, separated by commas: quick, staple",
    'Ingredients, one per line, as "name quantity". An empty line ends the list:',
    "  Rice 1 cups",
    '  Unknown unit "cups" in "1 cups".',
    "  Rice 300 g",
    "  Egg 3",
    "  Peanut 30 g",
    _PEANUT,
    "  Scallion 1 stalk",
    "  Salt to taste",
    "  Cooking oil 2 tbsp",
    "  ",
    "Chinese steps, one per line. An empty line ends the list:",
    "  鸡蛋打散。",
    "  热油炒蛋，加米饭和葱花翻炒。",
    "  ",
    "English steps, one per line. An empty line ends the list (optional):",
    "  Beat the eggs.",
    "  Scramble the eggs, then stir-fry them with the rice and scallion.",
    "  ",
    "Saved <home>\\recipe-menu\\recipes\\egg-fried-rice.toml. The check found no problems.",
)

# v0.2-S11: step 1, and step 2.
ADD_EXISTS: tuple[str, ...] = (
    "Recipe ID (also the file name): tomato-egg",
    'The recipe tomato-egg already exists. Enter another ID, or run "recipe-menu edit tomato-egg".',
    "Recipe ID (also the file name): ",
)
ADD_EMPTY_ZH: tuple[str, ...] = ("菜谱 ID（也是文件名）：",)

# F16 "An edit that leaves a mistake", with the first line of v0.2-S12.
EDIT_MISTAKE: tuple[str, ...] = (
    'Opened recipes\\mapo-tofu.toml in "stand-in-editor". Close the editor when you are done.',
    "",
    "Checked mapo-tofu: 1 error.",
    "  recipes\\mapo-tofu.toml, ingredient 3",
    '    Unknown ingredient "豆瓣酱". Add it to the catalog, or use its name in the catalog.',
    'Run "recipe-menu edit mapo-tofu" to fix it.',
)

# F16 "A clean edit, in Chinese", with the first line of v0.2-S12.
EDIT_CLEAN_ZH: tuple[str, ...] = (
    "已用“stand-in-editor”打开 recipes\\mapo-tofu.toml。改完后关闭编辑器。",
    "",
    "已检查 mapo-tofu：没有错误。",
)

# F16 "An unknown ID".
EDIT_UNKNOWN: tuple[str, ...] = (
    'No recipe has the ID "mapo". Run "recipe-menu search mapo" to find it.',
)

# v0.2-S13: `edit` with no ID.
EDIT_NO_ID: tuple[str, ...] = (
    'An argument is missing. Write "recipe-menu edit ID".',
    'Run "recipe-menu --help" to see the commands.',
)

# v0.2-S13: step 3, a recipe that the editor broke.
EDIT_BROKEN: tuple[str, ...] = (
    'Opened recipes\\tomato-egg.toml in "stand-in-editor". Close the editor when you are done.',
    "",
    "Checked tomato-egg: 1 error.",
    "  recipes\\tomato-egg.toml, line 3",
    '    The file cannot be read: a closing "]" is missing.',
    'Run "recipe-menu edit tomato-egg" to fix it.',
)

# v0.2-S15 and v0.2-S16: the question of an editor that ends at once, with its space at the end.
QUICK_EXIT: str = (
    "The editor closed at once, maybe because it opened the recipe in a window that was already "
    "open. When you have saved the recipe there, press Enter: "
)

# v0.2-S15: step 3, an edit that makes no change.
EDIT_NO_CHANGE: tuple[str, ...] = (
    'Opened recipes\\tomato-egg.toml in "stand-in-editor". Close the editor when you are done.',
    QUICK_EXIT,
    "",
    "Checked tomato-egg: no errors.",
)

# v0.2-S16: step 3, an edit of the last recipe of the PT01 folder that makes no change.
EDIT_NO_CHANGE_1000: tuple[str, ...] = (
    'Opened recipes\\recipe-1000.toml in "stand-in-editor". Close the editor when you are done.',
    QUICK_EXIT,
    "",
    "Checked recipe-1000: no errors.",
)

# v0.2-S16: step 4, `check` on the PT01 folder with the recipe that `add` saved and week 53.
CHECK_PT01_PLUS: tuple[str, ...] = (
    "Checked the settings, the catalog, the pantry, 1001 recipes, and 53 week menus.",
    "",
    "No errors. No warnings.",
)
