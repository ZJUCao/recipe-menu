---
troy-doc: "F18-design"
lang: "zh-CN"
version: "1.0"
updated: "2026-12-10"
status: "Troy 已于 2026-12-10 批准"
mirror-of: "design.md"
---

# F18 几周合买：接口设计

## 1. 功能

- 编号和名称：F18 几周合买
- 需求：[docs/requirements.zh-CN.md](../../requirements.zh-CN.md#4-功能点)
- 硬依赖：F05、F12、F13
- 软依赖：无

## 2. 接口

F18 修改 F13 在 `src/recipe_menu/commands/shop/` 里构建的命令模块 `shop`（[架构 3](../../architecture.zh-CN.md#3-模块)）。`recipe_menu.commands.shop` 仍然只导出一个名称 `SHOP_COMMAND`（2.1），你输入的命令仍然是 `recipe-menu shop`（2.2）。它现在接受一个或多个周。它的提示仍然放在 `src/recipe_menu/commands/shop/messages.py` 里，只在模块内部使用（架构 8）。模块背后的其他文件由开发工程师决定。`SHOP_COMMAND` 在 `COMMANDS` 里的位置不变，而 F05 的 `Argument` 已经能写出和解析可以重复的参数（F05 设计 2.5 和 2.10）。所以 `cli` 和 `app` 都不改。F18 还给三个已经实现的模块加上一份几周清单需要的东西（第 3 节）：`shopping` 里 `ShoppingList` 的字段 `weeks` 和函数 `build_weeks_shopping_list`，`menus` 里的函数 `weeks_date_range`，以及 `datafile` 里 `DataFolder.shopping_file` 能接受的更多名称。F18 原型 `docs/prototypes/F18-shop-weeks.md` 展示了这个命令。F05 原型展示了它在帮助里的那一行，这一行在 F18 的验收 PR 里修改（B 点）。

下表把需求的每一部分对应到满足它的接口。

| 需求的说法 | F18 提供的接口 |
| --- | --- |
| `recipe-menu shop [WEEK...]` 接受一个或多个周，按第 3 节的规则把它们的所有菜单合成一份购物清单，几周都用到的食材只占一行（[需求 4](../../requirements.zh-CN.md#4-功能点)）。 | 带可重复参数的 `SHOP_COMMAND`（2.1），以及 `recipe-menu shop`（2.2）。它用 `build_weeks_shopping_list`（3.2）把所有菜单合成一份清单，这个函数对每一周的菜都按 F12 的规则处理（选择 5）。 |
| 清单写出这些周和它们的日期，并统计所有这些周的餐数和菜数。 | 标题行和文件的标题用 `and_list` 写出这些周，用 `weeks_date_range`（3.3）写出它们的日期（选择 4）。计数就是这一份清单的计数。 |
| 它把清单保存为一份 Markdown 勾选清单，按时间顺序以这些周命名，无论你按什么顺序输入，比如 `shopping/2026-W47+2026-W48.md`。写了两次的周只算一次。 | `run` 给这些周排序，每周只留一次（选择 2），`DataFolder.shopping_file` 用 `+` 连接它们的名称，并拒绝顺序不对的名称（3.4）（选择 6）。 |
| 其中一周没有菜单时，`shop` 为那一周给出 F13 的提示，不保存任何东西，以退出码 1 退出。 | 在 `shop` 读任何菜单之前，为最早的没有菜单的周给出 F11 的 `NO_MENU`（选择 3）。 |
| 只有一周时，`shop` 按 F13 的说法工作。 | 每一步对一周都给出 F13 的结果（选择 9）。 |
| `shop` 只在 `shopping/` 里写它自己的文件，并替换同一周或同几周的文件（[需求 3](../../requirements.zh-CN.md#3-用户如何使用)）。 | F13 的 `replace_file`，用这几周的路径调用一次（选择 6）。 |
| 两周的 `shop` 和一周的 `shop` 一样在 1 秒内结束（PT01，[需求 7.1](../../requirements.zh-CN.md#71-性能指标)）。 | 2.2 的性能指标，以及选择 10。 |

下面每个接口都遵守这些规则：

- `shop` 在包内仍然只引用 `app`、`lang`、`text`、`datafile`、`catalog`、`recipes`、`menus` 和 `shopping`，架构 3 里它那一行允许这些模块。`shopping` 本来就为 `IsoWeek` 和 `WeekMenu` 引用 `menus`。`menus` 为 `and_list` 引用 `text`，它那一行允许这样做。`datafile` 不引用新的模块。所以没有模块得到 [架构 3](../../architecture.zh-CN.md#3-模块) 和 [4](../../architecture.zh-CN.md#4-依赖规则) 不允许的依赖。
- `shop` 和 F13 一样，只通过 F03、F04 和 F06 的读取函数以及 `replace_file` 访问磁盘。它需要的每个文件只读一次。它只写这几周的清单文件、写这个文件时的临时文件，以及在那个路径上什么都没有时的文件夹 `shopping/`（F13 设计，选择 6）。它只写入 `context.out` 和 `context.err`，也不保存状态。
- 读取函数遇到坏数据从不抛异常，`replace_file` 把每个 `OSError` 变成一个值（[架构 6](../../architecture.zh-CN.md#6-错误处理)）。`shop` 在数据文件的第一个错误处用 `first_error` 和 `stop_at_error` 停下（F05 设计 2.8）。`run` 只为不是周的 `WEEK` 值和太多的周抛出 `UsageError`（选择 2），而且在访问磁盘、写出任何输出之前抛出。`ShoppingList`、`build_weeks_shopping_list`、`weeks_date_range` 和 `shopping_file` 只在调用写错时抛出 `TypeError` 或 `ValueError`，而 `shop` 从不这样调用。传到 `cli` 的任何其他异常都是 bug。
- `ShoppingList` 仍然是带 `slots=True` 的冻结值，它的新字段是元组（架构 8）。F18 不增加值类型。
- 英文的复数和列表来自 `text`，通过 `Plural` 和 `and_list`（架构 8）。没有模块手工拼周的列表或复数。
- 文档注释只用英文（R05）。所以文档注释用英文描述提示，从不引用它的中文模板。
- `recipe-menu shop` 保持性能指标 PT01，它现在也写到了两周（选择 10）。它把每个文件只读一次，把清单文件只写一次，并在写完文件之后一次写出输出。`run` 调用单一用途的内部函数（R04）。

这份设计做了以下选择。2.2 和第 3 节给出它们的规则。

1. **可以重复的参数。** `SHOP_COMMAND` 的命令词、在 `COMMANDS` 里的位置、选项和对数据文件夹的用法都不变。它的参数变成 `Argument(WEEK_ARGUMENT, required=False, repeats=True)`。F05 的 `Command.usage` 把这样的参数写成 `[WEEK...]`（F05 设计 2.5），所以帮助写成 `shop [WEEK...]` 和 `shop [周...]`，分别占 14 列和 12 列。`shop` 是第一个带可选的可重复参数的命令，`search WORD...` 带的是必填的那种。`cli` 把命令行上的每个值都传给 `run`，第二个周不再得到 `TOO_MANY_ARGUMENTS`（F05 设计 2.10）。帮助里最宽的第一格仍然是 `menu suggest [WEEK]`，占 19 列，所以两张表的第二列仍然从第 24 列之后开始。帮助仍然是 24 行。只有 `shop` 那一行改变：它的用法和它的文字 `SHOP_HELP`（B 点）。说明 `WEEK is an ISO week such as 2026-W47, "this", or "next". Default: this.` 保持不变，因为它对每个值都成立。
2. **周。** `run` 按命令行上的顺序，用 `week_from_argument(value, context.today)`（F06 设计 2.7）把每个值变成周。命令行没有值时，得到本周，和 F13 一样。第一个给出 `None` 的值抛出 `UsageError(NOT_A_WEEK, None, week=value)`，所以 `shop 2026-W47 2026-W99` 写出的是 `2026-W99`。然后 `run` 让每周只留一次并排序：`weeks = tuple(sorted(set(found)))`。周按时间排序，这也是它们的 `str` 的顺序（F06 设计 2.1）。所以 `shop this next`、`shop next this` 和 `shop this next this` 得到相同的周，`shop next next` 得到一周。剩下的不同的周多于 8 个时，`run` 抛出 `UsageError(TOO_MANY_WEEKS, None, limit=8, number=len(weeks))`（选择 8）。这两个错误都在 `shop` 访问磁盘、写出任何输出之前抛出。`cli` 只写出这条提示，并以 2 退出（ADR-0008，决定 A）。之后的每一步、每一行都按 `weeks` 的顺序处理这些周。
3. **`shop` 读什么，在哪里停下。** `shop` 读 F13 读的东西，再加上每周一个菜单和这些菜单写到的菜谱（F13 设计，选择 3）：
   - 它按 F13 的顺序，把目录、常备清单、`recipes/` 的列表和 `menus/` 的列表各读一次。
   - 它按时间顺序，在列表给出的周里查找 `weeks` 里的每一周。列表里没有的最早那一周，在错误流上给出写着这一周的 `NO_MENU`，退出码 1。命令在第一个错误处停下，只给出一条提示（架构 6），所以即使两周或更多周没有菜单，`shop` 也只写出一周。所以 2026-W50 和 2026-W51 都没有菜单时，`shop 2026-W51 2026-W47 2026-W50` 写出 `2026-W50`。运行 `menu new 2026-W50` 之后，它写出 `2026-W51`。`shop` 在读任何菜单之前先查找每一周，所以缺少的周会比另一周菜单里的错误先让它停下。
   - 它按时间顺序，用 `read_week_menu` 和 `context.settings` 读每一周的菜单。
   - 它用 `read_recipe` 读每道菜写到的每个菜谱，每个只读一次，按第一道写到它的菜的顺序：各周按时间顺序，每一周按 F13 的走法。两周都写到的菜谱只读一次。它把这些菜谱放在一个只在一次运行里存在的字典里。

   每个读取函数的第一个错误都会让 `shop` 用 `first_error` 和 `stop_at_error` 停下，和 F13 一样。所以让 `shop` 停下的错误一定在 `check` 的错误里，`check` 用相同的读取函数读这些文件。遇到错误或 `NO_MENU` 之后，`shop` 不再读任何东西，也不写任何文件。2026-W48 的菜单里有错误时，`shop 2026-W47 2026-W48` 在读任何菜谱之前就停下。
4. **标题行和文件的标题。** 标题行 `LIST_HEADING` 和标题 `FILE_TITLE` 把这些周写成一段文字 `and_list(str(week) for week in weeks)`（F02 设计 2.6）：英文是 `2026-W47 and 2026-W48` 和 `2026-W47, 2026-W48, and 2026-W49`，中文是 `2026-W47 和 2026-W48` 和 `2026-W47、2026-W48 和 2026-W49`。它们的占位符 `week` 变成 `weeks`。标题行和 `FILE_DATES` 的日期是 `weeks_date_range(weeks)`（3.3）。它为每一段前后相接的周写一个日期范围，并用 `and_list` 把这些范围连起来（D 点）。所以 2026-W47 和 2026-W48 得到 `16 to 29 November 2026`，和原型一样。2026-W47 和 2026-W49 得到 `16 to 22 November 2026 and 30 November to 6 December 2026`，三周得到 `16 November to 6 December 2026`。计数是这一份清单的 `meal_count` 和 `dish_count`，涵盖所有的周。菜单里没有菜的周仍然写在标题行里，它的日期也在，只是不给计数和各行添任何东西。不相邻的周很多时，标题行会很长，在终端里折行：8 周、每两周之间都有空档时，有 8 个范围。
5. **所有周的一份清单。** `build_weeks_shopping_list(menus, recipes, catalog, pantry)`（3.2）对每个菜单的每道菜都按 F12 的规则处理：各菜单按时间顺序，每个菜单按 F12 的走法（F12 设计，选择 4）。所以几周都用到的食材只占一行，数量是所有这些周的总和。总和只在总数上取整一次（F12 设计，选择 8）：2026-W47 的 1.5 kg 菜心和 2026-W48 的 1 斤得到 `2 kg`。清单的 `week` 是第一周，新字段 `weeks` 存放所有的周（3.1）。`build_shopping_list` 的签名、结果和错误都不变。它用它那一个菜单调用 `build_weeks_shopping_list`，让 F12 的规则只在一个地方。
6. **这几周的文件。** `shop` 用 `context.folder.shopping_file(*(str(week) for week in weeks))` 得到路径。它给出 `shopping/` 加上用 `+` 连起来的名称，再加 `.md`（3.4）。名称不是按文字严格递增时，它抛出 `ValueError`，所以每一组周只有一个文件名。这样 `DataFolder` 仍然是唯一知道文件名的地方，这条规则也由它守住（架构 5.2）。一周得到 `shopping/2026-W47.md`，也就是 F13 的文件。`shop` 用这个路径调用一次 `replace_file`（F13 设计，选择 6）。所以它替换同几周的文件，而单独每一周的文件，以及其他每一组周的文件，都保持原样。每一组周有自己的文件：`2026-W47+2026-W48.md` 和 `2026-W47+2026-W49.md` 是两个文件，`shop` 两个都不读。所以在一个文件里打的勾不会出现在另一个文件里，几周的清单也不知道你按其中一周的清单买了什么。你按两份清单都去买时，同一周可能买两次。一次运行替换它那几周的文件，所以那个文件里的勾会消失，和 F13 里一周的情况一样。8 周得到 74 个字符的名称，比如 `2026-W40+2026-W41+2026-W42+2026-W43+2026-W44+2026-W45+2026-W46+2026-W47.md`，临时文件的名称是 78 个字符。在 `C:\Users\Troy\recipe-menu` 里，临时文件的路径这时有 113 个字符。路径超过约 170 个字符的数据文件夹，仍然可能让这个路径对 Windows 来说太长。这时 `replace_file` 给出带系统原因的 `FAILED`，`shop` 写出 F13 的失败各行，并以 1 退出，和一周时一样。这些行的第一行用完整路径写出这几周的清单文件，和 F13 写出一周的文件一样，依据的是 E 点对架构 6 的修改。
7. **没有菜的周。** 所有周都没有菜时，清单的 `dish_count` 是 0。这时 `shop` 把 `NO_DISHES` 写到输出流，并给出 0，和 F13 对一周的做法一样（F13 设计，选择 7）。它不调用 `replace_file`，所以不写任何文件，这几周的旧文件保留下来。`NO_DISHES` 变成一个 `Plural`（F02 设计 2.4），按周的个数挑选。一周时它保留 F13 的那一行 `The menu for 2026-W46 has no dishes, so there is nothing to buy. No file was saved.`。更多周时它给出 `The menus for 2026-W46 and 2026-W50 have no dishes, so there is nothing to buy. No file was saved.`（A 点）。两种中文形式都是 F13 的那一行加上这些周，比如 `2026-W46 和 2026-W50 的菜单没有菜，所以没有要买的东西。没有保存文件。`。其中一周有菜时，`shop` 保存清单，标题行也写出没有菜的周（选择 4）。有菜却没有要买的东西的清单给出 `NOTHING_TO_BUY`，和 F13 一样。
8. **一份清单最多几周。** 需求没有设上限。每多一周，文件名就多 9 个字符，比如 `+2026-W49`。`replace_file` 先在文件名后面加上 `.tmp` 写出文件。Windows 的文件名最多 255 个字符，所以从 28 周起临时文件的名称太长。除非 Windows 允许长路径，路径最多 259 个字符。在 `C:\Users\Troy\recipe-menu` 里，25 周时临时文件的路径有 266 个字符。不设上限时，从这里起保存都会失败，而且是在 `shop` 读完每个文件之后，给出的系统原因也不说该改什么。上限由 Troy 决定（C 点）。这份设计采用做法 1，也就是推荐的做法：一份清单最多 8 个不同的周，大约两个月。写了两次的周在这里也只算一次。第 9 个周给出 `TOO_MANY_WEEKS`，`Name at most 8 different weeks for one list, not 9.`，退出码 2，在 `shop` 访问磁盘之前（选择 2）。数字 8 只在 `shop` 里的一个地方。
9. **一周就是 F13。** 只有一周时，每一步给出的都是 F13 给出的结果。`weeks` 只有这一周，`and_list` 只给出它，`weeks_date_range` 给出它的 `date_range`。`NO_DISHES` 挑选一周的形式，`shopping_file` 给出 `shopping/<week>.md`。所以各行、文件和退出码都是 F13 的，F13 里用一周运行 `shop` 的每个测试都仍然成立。运行 `shop` 的 v0.1 场景也是如此：v0.1-S08、v0.1-S14 到 v0.1-S18，以及 v0.1-S23。
10. **速度。** PT01 现在还要求两周的 `shop` 在 Troy 的电脑上 1 秒内结束，取 5 次运行的中位数（v0.3-S21）。两个 PT01 周各有 63 道菜，来自 126 个不同的菜谱。在 v0.2.0 最后一次发布测试里，一个 PT01 周的 `shop` 中位数是 0.211 秒（v0.1-S32）。第二周多出一个菜单文件和 63 个菜谱。`list` 读 1,000 个菜谱用 0.782 秒，`show` 读一个用 0.161 秒，所以一个菜谱约 0.62 毫秒，多出的 63 个约 40 毫秒。`build_shopping_list` 处理一周用了 5.19 毫秒（F12 的实现），所以 126 道菜的清单约 10 毫秒。输出和文件最多约是一周的两倍行数。所以两个 PT01 周的 `shop` 应该约 0.26 秒，8 周约 0.55 秒，都低于 1 秒。这是估计，不是测量。v0.3-S21 会测量它。
11. **导出什么。** `shop` 仍然只导出 `SHOP_COMMAND`。`shopping` 还导出 `build_weeks_shopping_list`，`menus` 导出 `weeks_date_range`，因为 `shop` 要调用它们。提示仍然只在内部使用。

在这些选择下，v0.3 的场景都成立。v0.3 测试计划把某一行的措辞留给这份设计时，这个列表给出它，测试经理在版本测试 PR 之前把它写进计划：

- v0.3-S09 和 v0.3-S10：F18“In English”和“In Chinese”的输出，以及原型里的文件（选择 2、4 和 6）。`shop 2026-W48 2026-W48` 只给出 2026-W48 的清单（选择 9）。
- v0.3-S11：第 1 步以 `Shopping list for 2026-W47 and 2026-W49, 16 to 22 November 2026 and 30 November to 6 December 2026: 5 meals, 10 dishes` 开头。第 2 步以 `Shopping list for 2026-W47, 2026-W48, and 2026-W49, 16 November to 6 December 2026: 7 meals, 15 dishes` 开头。计划要求每一周都带上它的日期。按 D 点的做法 1，相邻的周共用一个范围，和原型里的两周一样。
- v0.3-S12：第 1 步和第 2 步为 2026-W49 给出 `NO_MENU`，它是唯一没有菜单的周。第 3 步为 `2026-W99` 给出 `NOT_A_WEEK`，第 4 步在 2026-W48 的错误处停下（选择 2 和 3）。
- v0.3-S13：第 1 步以 `Shopping list for 2026-W46 and 2026-W47, 9 to 22 November 2026: 4 meals, 9 dishes` 开头。第 2 步打印 `The menus for 2026-W46 and 2026-W49 have no dishes, so there is nothing to buy. No file was saved.`（选择 7）。
- v0.3-S14：`this next` 和 `next this` 给出同一个标题行，两周共用一个范围。`next next` 和不写周都给出一周（选择 2 和 9）。
- v0.3-S15：选择 1 的两段帮助，在 F05 原型展示它们之后（B 点）。
- v0.3-S16：`shop` 只写这几周的文件（选择 6）。
- v0.3-S17：四周，低于 C 点的上限。标题行写出 `2026-W49, 2026-W50, 2026-W51, and 2026-W52` 和 `30 November to 27 December 2026`。
- v0.3-S19 和 v0.3-S20：文件名里有 `+`。只有 Troy 的手机能看出 Troy 的同步工具和 Markdown 应用能否处理这样的名称。
- v0.3-S21：PT01（选择 10）。
- 计划的最后一点，非常多周的清单：按 C 点的做法 1，9 个不同的周给出 `TOO_MANY_WEEKS` 和退出码 2，计划可以为它加一个场景。

这五点由 Troy 决定。设计采用了每一点的建议。

- **A. 新的文字。** 没有原型展示这些文字。每一段都沿用 F13 或某个原型里的文字。建议按 2.2 的写法接受它们。共 3 段文字：
  - 几周都没有菜时的英文那一行（选择 7）：`The menus for 2026-W46 and 2026-W50 have no dishes, so there is nothing to buy. No file was saved.`。中文那一行是 F13 的，加上这些周。
  - 按 C 点的做法 1，周太多时的那一行（选择 8）：`Name at most 8 different weeks for one list, not 9.` 和 `一份清单最多写 8 个不同的周，这里写了 9 个。`。
- **B. 帮助里 `shop` 那一行**（选择 1）。F05 的规则把可选的可重复参数写成 `[WEEK...]`，所以无论哪种做法，用法都变成 `shop [WEEK...]` 和 `shop [周...]`。F05 原型的两段帮助归 Troy 所有，所以修改它们要 Troy 批准。
  - 做法 1，推荐：用一段说明这个命令接受几周的新文字：`  shop [WEEK...]        Make the shopping list of one or more week menus.` 和 `  shop [周...]          生成一个或多个周菜单的购物清单。`。
  - 做法 2：文字保持不变：`  shop [WEEK...]        Make the shopping list of a week menu.` 和 `  shop [周...]          生成一个周菜单的购物清单。`。
  - 推荐做法 1 的理由：这样文字说的就是用法显示的东西，这一行也仍然对得上其他各行的列。
  - 无论哪种做法，F18 的验收 PR 都修改 F05 原型两段帮助里 `shop` 那一行，v0.3-S15 跟随原型。
- **C. 一份清单最多几周**（选择 8）。需求没有设上限，在默认的数据文件夹里，从 25 周起保存会失败。
  - 做法 1，推荐：最多 8 个不同的周。第 9 个周给出 `Name at most 8 different weeks for one list, not 9.`，退出码 2，在 `shop` 读任何文件之前。文件名最多 74 个字符。需求里 F18 那一行写的是“一个或多个周”，所以产品经理在 F18 测试计划之前，用一个 Troy 批准的 `[docs]` PR 把上限加进这一行。
  - 做法 2：不设上限。在默认的数据文件夹里从 25 周起，在任何文件夹里从 28 周起，保存都会在 `shop` 读完每个文件之后失败。`shop` 写出带系统原因的 F13 失败各行，并以 1 退出。需求保持不变。
  - 做法 3：换一个上限，比如 12，提示和退出码与做法 1 相同。这时文件名最多 110 个字符。需求和做法 1 一样要修改。
  - 推荐做法 1 的理由：8 周远远超过一次采购的需要，而且这条提示说清楚了该改什么，系统的原因却说不清楚。
- **D. 几周的日期**（选择 4）。原型展示的是两个相邻的周，用一个范围。没有原型展示中间有空档的周。
  - 做法 1，推荐：每一段前后相接的周写一个范围，用 `and` 和 `和` 连起来：2026-W47 和 2026-W48 是 `16 to 29 November 2026`，2026-W47 和 2026-W49 是 `16 to 22 November 2026 and 30 November to 6 December 2026`。
  - 做法 2：从第一个周一到最后一个周日写一个范围，比如 2026-W47 和 2026-W49 写成 `16 November to 6 December 2026`。读起来像是 2026-W48 也在清单里。
  - 做法 3：每一周写自己的范围，用 `and` 连起来，比如 2026-W47 和 2026-W48 写成 `16 to 22 November 2026 and 23 to 29 November 2026`。原型的标题行和文件要在 F18 测试计划之前通过需求变更流程修改。
  - 推荐做法 1 的理由：它保留了原型里两周的那一行，又能看出每一个空档。
  - 按做法 1，测试经理按上面列表给出的样子，把 v0.3-S11、v0.3-S13 和 v0.3-S14 的标题行写成相邻的周共用一个范围。
- **E. 几周清单的架构**（选择 3、5 和 6）。架构在六处描述的是一周的清单，第 6 节还给了 F13 的 `shop` 一个情况：用完整路径写出它没能写入的文件。F18 为一个或多个周生成一份清单和一个文件。修改架构要 Troy 批准，所以这个修改作为一点交给 Troy 决定。建议接受它。这七处会写成：
  - 第 1 节的规则“你的文件保持你写的样子”：`shop` 只替换 `shopping/` 里它那几周的文件，代替“它自己那一周的文件”。
  - 第 3 节 `shopping` 那一行：它从一个或多个周菜单、它们的菜谱、目录和常备清单生成购物清单。
  - 5.1：`shopping/<week>.md` 那一行变成 `shopping/<weeks>.md`，一个或多个周的 Markdown 勾选清单。表格下面的说明写明 `<weeks>` 是按时间顺序用 `+` 连起来的这些周，比如 `2026-W47+2026-W48`，所以一周仍然是 `shopping/2026-W47.md`。
  - 5.2 `ShoppingList` 那一行：按时间顺序的这些周（其中第一周作为这一周）、所有这些周的餐数和菜数、按目录顺序分类分组的各行，以及这些菜单用到的常备食材。`DataFolder` 那一行不变：它仍然是唯一知道文件名的地方。
  - 5.3：一个 `ShoppingList` 来自一个或多个 `WeekMenu`、它们各道菜的菜谱、`Catalog` 和 `Pantry`。
  - 第 6 节里提示怎样写出文件的规则：句子“F13 的 `shop` 也可以用完整路径写出它没能写入的文件”改成“`shop` 也可以用完整路径写出它没能写入的文件，也就是它那几周的清单文件”。这样这个情况也涵盖 F13 从不写的几周清单文件，保存失败时的第一行用完整路径写出这个文件，和一周时一样（选择 6，2.2 第 13 步）。这放宽了 ADR-0009 给 F13 的 `shop`、ADR-0010 保留下来的那个情况。这两份记录的第 5 节都要求以后的写入为此单独修改架构 6，这就是那个修改。`datafile` 要替换的文件的例子“比如一周的购物清单”保持不变，因为一周的清单仍然是这样的文件。
  - 第 8 节的规则“只读需要的内容”：`show`、`menu show` 和 `shop` 解析设置、目录、需要时的常备清单、菜单（`shop` 是它那几周的菜单），以及它们点名的菜谱。
  - 理由：Troy 批准的需求里 F18 那一行要求为几周生成一份清单和一个文件，而这个修改只是把这七处从一周放宽到一周或多周。错误规则里只有第 6 节的这一个情况放宽，从一周的清单文件放宽到 `shop` 那几周的清单文件，保存失败时仍然是 F13 的三行。没有新增模块或依赖箭头，数据文件除了清单文件的名称以外都不变，一周时这个名称也不变。
  - Troy 批准这份设计之后，架构师在 F18 的 mock PR 之前，用一个由 Troy 批准的 `[docs]` PR 把这个修改记进架构和一份新的 ADR，就像 F14 设计的 D 点那样。

没有后续功能在 F18 的基础上构建，它是顺序里的最后一个功能。

troy-mode 的流程有一个 mock PR 和一个实现 PR。可以重复的参数改变了帮助，也改变了 `cli` 对第二个周的处理。所以 F13、F14、F15 和 F16 的七个测试要改（第 3 节）。开发工程师从不修改测试（R08），已验收功能的每个测试都必须通过（R10）。所以在 F18 的 mock PR 之前，一个修测试的 PR 修改它们，让每个测试有没有 `shop` 的新那一行都成立，就像 F14 的修测试的 PR 那样。F13-T22 要求 `shop 2026-W47 2026-W48` 给出 `TOO_MANY_ARGUMENTS`，这在 mock 之后不可能成立。所以那个 PR 从 F13-T22 里拿掉这种情况，或者测试经理找一种两边都成立的写法，两周由 F18 的测试检查。测试计划列出这七个测试，以及修改它们的 PR。

mock（PR 3）把 `src/recipe_menu/commands/shop/__init__.py` 里的 `SHOP_COMMAND` 改成选择 1 的参数。它把 `TOO_MANY_WEEKS` 和 `SHOP_HELP` 的新文字加进 `src/recipe_menu/commands/shop/messages.py`。其他提示和 `run` 保持 F13 构建时的样子，所以 `run` 仍然只取第一个值。它给 `src/recipe_menu/shopping/_model.py` 里的 `ShoppingList` 加上带默认值的字段 `weeks`，但不带 3.1 的检查，也不填入第一周。它把 `build_weeks_shopping_list` 加进 `src/recipe_menu/shopping/_build.py` 和 `src/recipe_menu/shopping/__init__.py`，把 `weeks_date_range` 加进 `src/recipe_menu/menus/_week.py` 和 `src/recipe_menu/menus/__init__.py`。这两个函数都抛出 `NotImplementedError`。它给 `src/recipe_menu/datafile/_folder.py` 里的 `DataFolder.shopping_file` 加上参数 `*more`，mock 忽略它。所以检查以下内容的新测试在 mock 上会失败（R09）：两周或更多周的输出或文件、这个文件的名称、`shopping_file` 对两个或更多名称给出或抛出的东西、带退出码 2 的 `TOO_MANY_WEEKS`、不是第一个值的那一周的 `NO_MENU`、几周的 `NO_DISHES`、清单的字段 `weeks` 或它的检查，或者两个新函数给出或抛出的东西。这些测试在 mock 上会通过，从而违反 R09：只检查 `SHOP_COMMAND` 的字段、帮助、某条提示或退出码 0 的测试。用一周运行 `shop` 的测试也是如此，因为它和 F13 一样工作。只检查 `shop` 不改变任何文件或 `shopping\` 保持为空的测试也是如此。只检查 `ShoppingList` 和 `shopping_file` 对一周保持原来结果的测试也是如此。每个这样的测试都还要检查 mock 做错的内容，比如几周的输出或文件。按估计，mock 改动 8 个文件，约 120 行，文件数超过 R03 的 5 个，所以它的说明要写明软限制的理由。理由是测试既直接用到 `shopping`、`menus` 和 `datafile`，也通过 `shop` 用到它们，所以这四个模块要在同一个阶段一起带上，和 F13、F14 的 mock 一样。

实现（PR 5）把处理周、读取和输出的 `run` 放在 `shop` 的内部文件 `_run.py`、`_read.py` 和 `_output.py` 里，把 2.2 的提示放在 `messages.py` 里。它还包含 `ShoppingList.weeks` 的检查、`build_weeks_shopping_list`、`weeks_date_range`，以及 `shopping_file` 连起来的名称和对它们顺序的检查。`build_shopping_list` 用它那一个菜单调用 `build_weeks_shopping_list`，让 F12 的规则只在一个地方。按估计，它改动 8 个文件，约 350 行，文件数超过 R03 的 5 个，所以它的说明也要写明软限制的理由：几周的 `shop` 的测试同时需要这些部分。开发工程师要早一点运行 troy-check。

### 2.1 `SHOP_COMMAND`

- 模块：shop
- 功能：对 `shop` 命令的描述。`cli` 读取它来解析命令行、写出帮助、检查数据文件夹和设置，并运行命令（F05 设计 2.5 和 2.9）。F18 修改它的参数和帮助行。它的 `run` 为一个或多个周生成 2.2 的清单并保存它。

签名：

```python
SHOP_COMMAND: Final[Command]

# Its fields, as F05 design 2.5 defines them:
#   words = ("shop",)
#   help_line = SHOP_HELP
#   run: Callable[[Context, Arguments], int]
#   argument = Argument(WEEK_ARGUMENT, required=False, repeats=True)
#   options = ()
#   folder = FolderUse.READ
```

参数：

| 名称 | 类型 | 含义 | 约束 |
| --- | --- | --- | --- |
| `words` | `str` 的元组 | `("shop",)`，和 F13 一样。 | 无 |
| `help_line` | `Message` | `SHOP_HELP`：“Make the shopping list of one or more week menus.”和“生成一个或多个周菜单的购物清单。”（B 点）。 | 没有占位符。 |
| `run` | 接收一个 `Context` 和 `Arguments`、给出一个 `int` 的可调用对象 | 把每个参数变成周，读选择 3 的文件，生成一份清单，通过 `replace_file` 保存它，并写出 2.2 的输出。 | 给出 0 或 1。为不是周的值和多于 8 个的不同的周抛出 `UsageError`，而且在访问磁盘、写出任何输出之前抛出。遇到坏数据或磁盘上的失败时不抛异常。 |
| `argument` | `Argument` | `Argument(WEEK_ARGUMENT, required=False, repeats=True)`，它是可选的，可以重复。`WEEK_ARGUMENT` 仍然是 `WEEK` 和 `周`。 | 所以 `cli` 不传值，或传入任意个值（F05 设计 2.5）。 |
| `options` | `str` 的元组 | `()`。`shop` 没有自己的选项。 | 无 |
| `folder` | `FolderUse` | `FolderUse.READ`：数据文件夹不存在或设置有错误时，`cli` 不运行 `shop`（F05 设计 2.5）。 | 无 |
| `context` | `Context` | `run` 从 `cli` 得到的东西（F05 设计 2.4）。 | `run` 用 `context.lang`、`context.folder`、给 `read_week_menu` 用的 `context.settings`、`context.out`、`context.err` 和 `context.today`。 |
| `arguments` | `Arguments` | 命令行给 `shop` 的东西（F05 设计 2.6）。 | `arguments.values` 是 `()`，或按命令行的顺序有一个或多个值，比如 `("this", "next")`。它没有选项。 |

- 返回值：`SHOP_COMMAND`，一个 `Command`。
  - `SHOP_COMMAND.usage` 英文是 `shop [WEEK...]`，中文是 `shop [周...]`，所以帮助显示它们。
  - `SHOP_COMMAND.run(context, arguments)` 按 2.2 的步骤执行，用 `context.lang` 写出各行，并给出 0 或 1。

F18 之后，帮助列出这些命令和选项，第二列从第 24 列之后开始（选择 1）。只有 `shop` 那一行和 F05 原型的帮助不同。英文：

```text
Commands:
  init                  Create the data folder with example data.
  check                 Check every data file for mistakes.
  list                  List the recipes.
  show ID               Show one recipe.
  search WORD...        Find recipes by name, ingredient, or tag.
  add                   Add a recipe by answering questions.
  edit ID               Edit a recipe in your editor, then check it.
  menu new [WEEK]       Create an empty week menu.
  menu show [WEEK]      Show a week menu.
  menu suggest [WEEK]   Fill the empty meals of a week menu.
  shop [WEEK...]        Make the shopping list of one or more week menus.

Options:
  --lang en|zh          The language of the output. Default: the settings, else English.
  --data FOLDER         The data folder. Default: RECIPE_MENU_DATA, else ~/recipe-menu.
  --version             Show the version.
  --help                Show this help.

WEEK is an ISO week such as 2026-W47, "this", or "next". Default: this.
```

中文：

```text
命令：
  init                  创建数据文件夹和示例数据。
  check                 检查每个数据文件有没有错误。
  list                  列出菜谱。
  show ID               查看一个菜谱。
  search 词...          按名称、食材或标签找菜谱。
  add                   回答问题，添加一个菜谱。
  edit ID               在编辑器里修改一个菜谱，然后检查它。
  menu new [周]         创建一个空的周菜单。
  menu show [周]        查看一个周菜单。
  menu suggest [周]     给一个周菜单的空餐填上菜。
  shop [周...]          生成一个或多个周菜单的购物清单。

选项：
  --lang en|zh          输出语言。默认：设置里的语言，否则英文。
  --data 文件夹         数据文件夹。默认：RECIPE_MENU_DATA，否则 ~/recipe-menu。
  --version             显示版本。
  --help                显示这份帮助。

“周”是 ISO 周，比如 2026-W47，也可以是 this（本周）或 next（下周）。默认：本周。
```

错误：

`run` 在访问磁盘之前把参数变成周。

| 错误 | 何时发生 |
| --- | --- |
| `UsageError(NOT_A_WEEK, None, week=value)` | `week_from_argument` 为 `WEEK` 的某个值给出 `None`。写出的是命令行上第一个这样的值（选择 2）。 |
| `UsageError(TOO_MANY_WEEKS, None, limit=8, number=n)` | 这些值给出 `n` 个不同的周，而 `n` 大于 8（选择 2 和 8）。 |

- 副作用：与 2.2 相同。`run` 通过 F03、F04 和 F06 的读取函数读目录、常备清单、两个列表、每一周的菜单文件和这些菜单写到的菜谱，通过 `replace_file` 保存清单，并写入 `context.out` 或 `context.err`。
- 性能指标：无。PT01 为 `recipe-menu shop`（2.2）从启动到退出计时，它运行的就是这个 `run`。

示例：

在这个示例里，`folder` 是一个 `DataFolder`，指向示例数据文件夹 `tests/data/example/` 的一份新副本，`home` 是它外面的一个空临时文件夹（[架构 10](../../architecture.zh-CN.md#10-测试配置)）。今天是 2026 年 11 月 17 日星期二，在 2026-W47 里，和 F18 原型一样。帮助来自 `COMMANDS`，它有帮助里的十一个命令。抛出异常的两次调用不碰任何文件，也不向任何流写出一行。

```python
import io
from datetime import date

from recipe_menu.app import Argument, Arguments, Context, FolderUse
from recipe_menu.cli import main
from recipe_menu.commands.shop import SHOP_COMMAND
from recipe_menu.lang import BiText, Lang
from recipe_menu.settings import Settings
from recipe_menu.text import Message

assert SHOP_COMMAND.words == ("shop",)
assert SHOP_COMMAND.usage == BiText("shop [WEEK...]", "shop [周...]")
assert SHOP_COMMAND.help_line.render(Lang.EN) == "Make the shopping list of one or more week menus."
assert SHOP_COMMAND.help_line.render(Lang.ZH) == "生成一个或多个周菜单的购物清单。"
assert SHOP_COMMAND.argument == Argument(Message("WEEK", "周"), required=False, repeats=True)
assert SHOP_COMMAND.options == ()
assert SHOP_COMMAND.folder is FolderUse.READ


def help_lines(*argv: str) -> list[str]:
    out = io.StringIO()
    code = main(
        list(argv),
        environ={},
        home=home,
        today=date(2026, 11, 17),
        stdout=out,
        stderr=io.StringIO(),
    )
    assert code == 0
    return out.getvalue().splitlines()


english = help_lines("--help")
assert len(english) == 24
assert english[14:16] == [
    "  menu suggest [WEEK]   Fill the empty meals of a week menu.",
    "  shop [WEEK...]        Make the shopping list of one or more week menus.",
]
chinese = help_lines("--help", "--lang", "zh")
assert chinese[14:16] == [
    "  menu suggest [周]     给一个周菜单的空餐填上菜。",
    "  shop [周...]          生成一个或多个周菜单的购物清单。",
]

out, err = io.StringIO(), io.StringIO()
context = Context(Lang.EN, folder, Settings(), out, err, date(2026, 11, 17))
nine = tuple(f"2026-W{week}" for week in range(40, 49))
SHOP_COMMAND.run(context, Arguments(("this", "2026-W99")))  # raises UsageError
SHOP_COMMAND.run(context, Arguments(nine))  # raises UsageError
```

### 2.2 `recipe-menu shop`

- 模块：shop
- 功能：这个命令用所选语言打印一个或多个周的菜单合成的一份购物清单，并把它保存为一份以这些周命名的 Markdown 勾选清单，比如 `shopping/2026-W47+2026-W48.md`（[需求 3](../../requirements.zh-CN.md#3-用户如何使用) 和 [4](../../requirements.zh-CN.md#4-功能点)）。F18 原型展示了两周的情况，F13 原型展示了一周的情况。

签名：

```text
recipe-menu shop [WEEK...] [--lang en|zh] [--data FOLDER]
```

参数：

| 名称 | 类型 | 含义 | 约束 |
| --- | --- | --- | --- |
| `WEEK...` | 文字 | 菜单的周，每个都是 ISO 周（比如 `2026-W47`）、`this` 或 `next`，顺序随意。 | 可选。不写时为本周。写了两次的周只算一次。最多 8 个不同的周（选择 8）。其他任何文字都是用法错误（选择 2）。 |
| `--lang` | `en` 或 `zh` | 输出、保存的文件和每条提示的语言。 | 按 F05 设计 2.10 的规定。不写这个选项时，用设置里的语言，否则英文。 |
| `--data` | 一个文件夹 | 数据文件夹。 | 按 F05 设计 2.10 的规定。不写这个选项时，用 `RECIPE_MENU_DATA`，否则 `~/recipe-menu`。 |
| `--help` | 一个开关 | 显示帮助（2.1），不运行 `shop`。 | 无 |

`shop` 按顺序执行这些步骤。第 1 步和第 2 步不读文件。每个读文件的步骤都使用前面步骤给出的东西，每个发现错误的步骤都会让命令停下（选择 3）。

1. 按命令行上的顺序，`week_from_argument(value, context.today)` 给出 `WEEK` 每个值的周。命令行没有值时，得到 `week_from_argument(None, context.today)`，也就是本周。对第一个结果 `None`，`shop` 抛出 `UsageError(NOT_A_WEEK, None, week=value)`（选择 2）。
2. `weeks` 是第 1 步里不同的周，排好序：`tuple(sorted(set(found)))`。它多于 8 周时，`shop` 抛出 `UsageError(TOO_MANY_WEEKS, None, limit=8, number=len(weeks))`（选择 8）。
3. `read_catalog(context.folder)` 给出 `catalog` 和它的问题（F03 设计 2.8）。问题里有错误时，`shop` 为第一个错误给出 `stop_at_error(context, error)`。
4. `read_pantry(context.folder, catalog)` 给出 `pantry` 和它的问题（F03 设计 2.9）。问题里有错误时，`shop` 用 `stop_at_error` 在第一个错误处停下。
5. `list_recipe_ids(context.folder)` 给出 `ids` 和它们的问题（F04 设计 2.5）。问题里有错误时，`shop` 用 `stop_at_error` 在第一个错误处停下。
6. `list_menu_weeks(context.folder)` 给出有菜单文件的周和它们的问题（F06 设计 2.8）。问题里有错误时，`shop` 用 `stop_at_error` 在第一个错误处停下。
7. 对 `weeks` 里第 6 步没有给出的第一周，`shop` 把带 `week=str(week)` 的 `NO_MENU` 写到错误流，并给出 1（F11 设计 3.1）。所以只写出最早的这样一周。
8. 按顺序，对 `weeks` 里的每一周，`read_week_menu(context.folder, week, context.settings, frozenset(ids))` 给出它的菜单和问题（F06 设计 2.9）。问题里有错误时，`shop` 用 `stop_at_error` 在第一个错误处停下。
9. 对这些菜单的菜写到的每个菜谱 ID，每个一次，按第一道写到它的菜的顺序，`read_recipe(context.folder, catalog, recipe_id)` 给出菜谱和它的问题（F04 设计 2.6）。问题里有错误时，`shop` 用 `stop_at_error` 在第一个错误处停下。
10. `build_weeks_shopping_list(menus, recipes, catalog, pantry)` 给出 `shopping`（3.2）。`menus` 按 `weeks` 的顺序存放第 8 步的菜单，`recipes` 把第 9 步的每个 ID 对应到它的菜谱。
11. `shopping.dish_count` 是 0 时，`shop` 把带 `weeks` 的 `NO_DISHES.pick(len(weeks))` 写到输出流，并给出 0（选择 7）。
12. 它生成文件的文字，并调用一次 `replace_file(context.folder, path, text)`，其中 `path = context.folder.shopping_file(*(str(week) for week in weeks))`（3.4）。
13. 对 `CREATED`，它把输出写到输出流，并给出 0。对 `FAILED`，它把失败时的三行写到错误流，并给出 1（F13 设计，选择 6）。第一行用完整路径写出这几周的清单文件（E 点）。

第 3 到 6 步、第 8 步和第 9 步的警告不改变任何东西（选择 3）。

- 返回值：退出码，输出写在它对应的流上：

| 退出码 | 何时 | 流 |
| --- | --- | --- |
| 0 | `replace_file` 给出 `CREATED`。 | 输出流：清单、有常备食材时的常备食材那一行，以及 `SAVED`。 |
| 0 | 这几周的菜单都没有菜。 | 输出流：`NO_DISHES`。不写任何文件。 |
| 1 | 某一周没有菜单文件。 | 错误流：最早的这样一周的 `NO_MENU`。输出流上什么都没有。 |
| 1 | 某个文件有错误。 | 错误流：`stop_at_error` 的三行。输出流上什么都没有。 |
| 1 | `replace_file` 给出 `FAILED`。 | 错误流：失败时的三行。输出流上什么都没有。 |
| 2 | `WEEK` 的某个值不是周。 | 错误流：`cli` 写出的 `NOT_A_WEEK`，不带下一行。输出流上什么都没有。 |
| 2 | 这些值写出了多于 8 个的不同的周。 | 错误流：`cli` 写出的 `TOO_MANY_WEEKS`，不带下一行。输出流上什么都没有。 |

保存成功时的输出、文件的文字和失败时的各行，都有 F13 设计 2.2 的那些块，顺序相同，各行也相同。只有占位符的值改变，见下面的表。所以标题行和标题写出所有的周，日期和计数涵盖所有的周。

`shop` 的提示是这些。`MEAL_COUNT`、`DISH_COUNT` 和 `NO_DISHES` 是 `Plural` 值（F02 设计 2.4）。它们“更多时”的形式用于 1 以外的每个数。`shop` 还用到 `menus` 的 `NO_MENU`（F11 设计 3.1），以及读取函数和 `replace_file` 给出的问题。

| 名称 | 英文 | 中文 | F18 的修改 |
| --- | --- | --- | --- |
| `SHOP_HELP` | `Make the shopping list of one or more week menus.` | `生成一个或多个周菜单的购物清单。` | 新的文字（B 点）。 |
| `WEEK_ARGUMENT` | `WEEK` | `周` | 无 |
| `LIST_HEADING` | `Shopping list for {weeks}, {dates}: {meals}, {dishes}` | `{weeks} 购物清单，{dates}：{meals}，{dishes}` | 用 `weeks` 代替 `week`。 |
| `MEAL_COUNT`，一个时 | `{count} meal` | `{count} 餐` | 无 |
| `MEAL_COUNT`，更多时 | `{count} meals` | `{count} 餐` | 无 |
| `DISH_COUNT`，一个时 | `{count} dish` | `{count} 道菜` | 无 |
| `DISH_COUNT`，更多时 | `{count} dishes` | `{count} 道菜` | 无 |
| `NOTHING_TO_BUY` | `There is nothing to buy.` | `没有要买的东西。` | 无 |
| `PANTRY_LINE` | `Not on the list, because they are in the pantry: {items}` | `常备，不用买：{items}` | 无 |
| `SAVED` | `Saved {file}` | `已保存 {file}` | 无 |
| `NO_DISHES`，一个时 | `The menu for {weeks} has no dishes, so there is nothing to buy. No file was saved.` | `{weeks} 的菜单没有菜，所以没有要买的东西。没有保存文件。` | 变成 `Plural`，用 `weeks` 代替 `week`。 |
| `NO_DISHES`，更多时 | `The menus for {weeks} have no dishes, so there is nothing to buy. No file was saved.` | `{weeks} 的菜单没有菜，所以没有要买的东西。没有保存文件。` | 新的形式（A 点）。 |
| `FILE_TITLE` | `Shopping list for {weeks}` | `{weeks} 购物清单` | 用 `weeks` 代替 `week`。 |
| `FILE_DATES` | `{dates}: {meals}, {dishes}.` | `{dates}：{meals}，{dishes}。` | 无 |
| `NO_FILE_SAVED` | `No file was saved.` | `没有保存文件。` | 无 |
| `LEFT_BEHIND` | `No file was saved, but shop could not remove {file}. Delete it.` | `没有保存文件，但 shop 没能删除 {file}。请删除它。` | 无 |
| `TOO_MANY_WEEKS` | `Name at most {limit} different weeks for one list, not {number}.` | `一份清单最多写 {limit} 个不同的周，这里写了 {number} 个。` | 新的（A 点和 C 点）。 |

占位符的值是这些：

| 占位符 | 值 |
| --- | --- |
| `weeks` | `and_list(str(week) for week in weeks)`（F02 设计 2.6），一个 `BiText`：`2026-W47 and 2026-W48` 和 `2026-W47 和 2026-W48`。一周时是 `str(week)`，比如 `2026-W47`。 |
| `dates` | `weeks_date_range(weeks)`（3.3），一个 `BiText`：`16 to 29 November 2026` 和 `2026年11月16日至29日`。一周时是 `week.date_range`。 |
| `meals` | `MEAL_COUNT.pick(n).to_bitext(count=n)`，其中 `n` 是 `shopping.meal_count`，也就是所有周的餐数。 |
| `dishes` | `DISH_COUNT.pick(n).to_bitext(count=n)`，其中 `n` 是 `shopping.dish_count`，也就是所有周的菜数。 |
| `count` | `MEAL_COUNT` 和 `DISH_COUNT` 的数。`NO_DISHES` 按 `len(weeks)` 挑选，没有占位符 `count`。 |
| `items` | `comma_list(ingredient.name for ingredient in shopping.pantry_used)`，和 F13 一样。 |
| `file` | 一个完整路径，和 F13 一样。在 `SAVED` 里是 `str(path)`，也就是这几周的清单文件。 |
| `limit` | 8，一份清单最多的不同的周数（选择 8）。 |
| `number` | `len(weeks)`，这些值给出的不同的周的个数。 |

有了这些提示，F18 原型的各行在两种语言里都能得到，比如 `Shopping list for 2026-W47 and 2026-W48, 16 to 29 November 2026: 6 meals, 14 dishes`、`2026-W47 和 2026-W48 购物清单，2026年11月16日至29日：6 餐，14 道菜`、`# 2026-W47 和 2026-W48 购物清单` 和 `已保存 C:\Users\Troy\recipe-menu\shopping\2026-W47+2026-W48.md`。

错误：

`cli` 在运行 `shop` 之前报告命令行上的错误、缺少的数据文件夹和设置里的错误（F05 设计 2.10）。

| 错误 | 何时发生 |
| --- | --- |
| 退出码 2，`NOT_A_WEEK`，不带下一行：`"2026-W99" is not a week. Write an ISO week such as 2026-W47, "this", or "next".` | `WEEK` 的某个值不是周。写出的是第一个这样的值（第 1 步）。 |
| 退出码 2，`TOO_MANY_WEEKS`，不带下一行：`Name at most 8 different weeks for one list, not 9.` | 这些值写出了多于 8 个的不同的周（第 2 步）。 |
| 退出码 1，错误流上是 `NO_MENU`：`There is no menu for 2026-W49. Run "recipe-menu menu new 2026-W49" to create it.` | `menus/` 的列表里没有某一周的文件。写出的是最早的这样一周（第 7 步）。 |
| 退出码 1，错误流上是 `stop_at_error` 的三行，比如 `menus\2026-W48.toml, Thursday dinner`、`  Unknown recipe "tomato-eggs".` 和 `RUN_CHECK` | 目录、常备清单、`recipes/` 的列表、`menus/` 的列表、某一周的菜单文件，或者某个菜单写到的某个菜谱文件有错误（第 3 到 6 步、第 8 步和第 9 步）。 |
| 退出码 1，错误流上是失败时的三行 | `replace_file` 给出 `FAILED`，和 F13 一样（F13 设计，选择 6）。旧文件保持原来的字节。 |
| 退出码 1，错误流上是 `NO_DATA_FOLDER` 和 `RUN_INIT`，或者是设置的第一个错误和 `RUN_CHECK` | 数据文件夹不是文件夹，或者设置有错误。因为 `shop` 有 `FolderUse.READ`，`cli` 在 F05 设计 2.10 的第 9 步检查这两点。 |
| 退出码 2，先是没有选项时的 `UNKNOWN_OPTION`，然后是 `RUN_HELP_FOR_OPTIONS`，比如 `"shop" has no option "--tag". It has no options of its own.` | 四个全局选项以外的选项。 |
| 退出码 2，F05 设计 2.10 里 `--lang` 和 `--data` 的错误 | 某个全局选项违反了它的规则。 |
| 退出码 130 | Ctrl+C。`replace_file` 删除临时文件，`cli` 不再写出任何东西（F13 设计，选择 6）。 |

- 副作用：`cli` 查看数据文件夹并读取 `settings.toml`（F05 设计 2.10）。然后 `shop` 把 `catalog.toml` 和 `pantry.toml` 各读一次，把 `recipes/` 列一次，把 `menus/` 列一次，把每一周的菜单文件读一次，并把这些菜单的菜写到的每个菜谱文件读一次，全都通过 F03、F04 和 F06 的读取函数。周写错或周太多时，它不读任何文件。遇到错误或没有菜单的周之后，它不再读任何东西。这几周的菜单里有菜时，它调用一次 `replace_file`，这次调用可能创建 `shopping/`，写入并删除临时文件，并创建或替换这几周的清单文件。它不写其他文件，所以单独每一周的文件，以及其他每一组周的文件，都保持原来的字节和修改时间（v0.3-S16）。它写入输出流或错误流。
- 性能指标：PT01

示例：

在这个示例里，`folder` 是一个 `DataFolder`，指向示例数据文件夹 `tests/data/example/` 的一份新副本，`home` 是它外面的一个空临时文件夹。今天是 2026 年 11 月 17 日星期二，在 2026-W47 里，和 F18 原型一样。`write_menu` 先写出 F18 原型里 2026-W48 的菜单。最先的几次运行给出 F18 原型“In English”和“In Chinese”的输出，以及原型里的文件。接下来的几次运行依次是：写了两次的一周、中间有空档的周、三周、其他周里夹着一个空的周，以及全都是空的周。最后几次运行给出各种错误，它们不保存任何东西。`row` 写出分组里的一行，名称宽 13 列（F13 设计，选择 4）。英文清单里每个字符都占一列，所以用 `str` 补空格得到的各行和 `format_table` 相同。`one_week` 存放 F13 原型“In English”的各个分组，`two_weeks` 存放 F18 原型“In English”的各个分组。

```python
import io
import json
from datetime import date

from recipe_menu.cli import main

DAYS = ("monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday")
PANTRY = "Cooking oil, Salt, Sugar, Soy sauce, Sichuan pepper"


def run(*argv: str) -> tuple[int, list[str], list[str]]:
    out, err = io.StringIO(), io.StringIO()
    code = main(
        [*argv, "--data", str(folder.root)],
        environ={},
        home=home,
        today=date(2026, 11, 17),
        stdout=out,
        stderr=err,
    )
    return code, out.getvalue().splitlines(), err.getvalue().splitlines()


def write_menu(week: str, dinners: dict[str, list[str]]) -> None:
    lines = [f'week = "{week}"']
    for day in DAYS:
        lines += ["", f"[{day}]", "lunch = []", f"dinner = {json.dumps(dinners.get(day, []))}"]
    folder.menu_file(week).write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")


def row(name: str, amount: str) -> str:
    return f"  {name:13}   {amount}"


def listed(heading: str, groups: list[str], *weeks: str) -> list[str]:
    return [
        heading,
        "",
        *groups,
        "",
        f"Not on the list, because they are in the pantry: {PANTRY}",
        "",
        f"Saved {folder.shopping_file(*weeks)}",
    ]


write_menu(
    "2026-W48",
    {"monday": ["red-braised-pork", "choy-sum", "rice"], "thursday": ["tomato-egg", "rice"]},
)
one_week = [
    "Vegetables and fruit",
    row("Tomato", "600 g"),
    row("Choy sum", "1.5 kg"),
    row("Scallion", "5 stalks"),
    row("Ginger", "6 slices"),
    row("Garlic", "11 cloves"),
    "Meat and seafood",
    row("Minced pork", "100 g"),
    row("Chicken wings", "1 kg"),
    "Eggs, dairy, and tofu",
    row("Egg", "5 pieces"),
    row("Tofu", "1 block"),
    "Rice, flour, and oil",
    row("Rice", "640 g"),
    row("Noodles", "200 g"),
    "Seasonings",
    row("Doubanjiang", "15 ml"),
    row("White pepper", "to taste"),
    "Other",
    row("Cola", "2 cans"),
]
two_weeks = [
    "Vegetables and fruit",
    row("Tomato", "900 g"),
    row("Choy sum", "2 kg"),
    row("Scallion", "8 stalks"),
    row("Ginger", "9 slices"),
    row("Garlic", "14 cloves"),
    "Meat and seafood",
    row("Pork belly", "500 g"),
    row("Minced pork", "100 g"),
    row("Chicken wings", "1 kg"),
    "Eggs, dairy, and tofu",
    row("Egg", "8 pieces"),
    row("Tofu", "1 block"),
    "Rice, flour, and oil",
    row("Rice", "960 g"),
    row("Noodles", "200 g"),
    "Seasonings",
    row("Rock sugar", "30 g"),
    row("Doubanjiang", "15 ml"),
    row("White pepper", "to taste"),
    "Other",
    row("Cola", "2 cans"),
]

# The F18 prototype, in English and then in Chinese.
heading = "Shopping list for 2026-W47 and 2026-W48, 16 to 29 November 2026: 6 meals, 14 dishes"
assert run("shop", "this", "next") == (0, listed(heading, two_weeks, "2026-W47", "2026-W48"), [])
code, out, err = run("shop", "next", "this", "2026-W47", "--lang", "zh")
file = folder.shopping_file("2026-W47", "2026-W48")
assert (code, err) == (0, [])
assert out[0] == "2026-W47 和 2026-W48 购物清单，2026年11月16日至29日：6 餐，14 道菜"
assert out[-1] == f"已保存 {file}"
text = file.read_bytes().decode("utf-8")
assert text.splitlines()[:3] == [
    "# 2026-W47 和 2026-W48 购物清单",
    "",
    "2026年11月16日至29日：6 餐，14 道菜。",
]
assert text.endswith("- [ ] 可乐 2 罐\n\n常备，不用买：食用油、盐、糖、生抽、花椒\n")
assert "\r" not in text

# One week named twice is the list of F13 for that week.
code, out, err = run("shop", "2026-W48", "2026-W48")
assert (code, err) == (0, [])
assert out[0] == "Shopping list for 2026-W48, 23 to 29 November 2026: 2 meals, 5 dishes"
assert out[-1] == f"Saved {folder.shopping_file('2026-W48')}"

# Weeks with a gap, and three weeks.
write_menu("2026-W49", {"wednesday": ["tomato-egg"]})
gap = list(one_week)
gap[1] = row("Tomato", "900 g")
gap[3] = row("Scallion", "6 stalks")
gap[10] = row("Egg", "8 pieces")
heading = (
    "Shopping list for 2026-W47 and 2026-W49, "
    "16 to 22 November 2026 and 30 November to 6 December 2026: 5 meals, 10 dishes"
)
assert run("shop", "2026-W49", "2026-W47") == (0, listed(heading, gap, "2026-W47", "2026-W49"), [])
three = list(two_weeks)
three[1] = row("Tomato", "1.2 kg")
three[3] = row("Scallion", "9 stalks")
three[11] = row("Egg", "11 pieces")
heading = (
    "Shopping list for 2026-W47, 2026-W48, and 2026-W49, "
    "16 November to 6 December 2026: 7 meals, 15 dishes"
)
weeks = ("2026-W47", "2026-W48", "2026-W49")
assert run("shop", "2026-W49", "2026-W48", "2026-W47") == (0, listed(heading, three, *weeks), [])

# An empty week among others, and weeks that are all empty.
write_menu("2026-W46", {})
heading = "Shopping list for 2026-W46 and 2026-W47, 9 to 22 November 2026: 4 meals, 9 dishes"
expected = listed(heading, one_week, "2026-W46", "2026-W47")
assert run("shop", "2026-W46", "2026-W47") == (0, expected, [])
write_menu("2026-W50", {})
nothing = "The menus for 2026-W46 and 2026-W50 have no dishes, so there is nothing to buy. No file was saved."
assert run("shop", "2026-W50", "2026-W46") == (0, [nothing], [])

# Errors, which save nothing.
no_menu = 'There is no menu for 2026-W51. Run "recipe-menu menu new 2026-W51" to create it.'
assert run("shop", "2026-W53", "2026-W47", "2026-W51") == (1, [], [no_menu])
not_a_week = '"2026-W99" is not a week. Write an ISO week such as 2026-W47, "this", or "next".'
assert run("shop", "2026-W47", "2026-W99") == (2, [], [not_a_week])
nine = [f"2026-W{week}" for week in range(40, 49)]
assert run("shop", *nine) == (2, [], ["Name at most 8 different weeks for one list, not 9."])
no_menu = 'There is no menu for 2026-W40. Run "recipe-menu menu new 2026-W40" to create it.'
assert run("shop", *nine[:8], "2026-W47") == (1, [], [no_menu])
assert sorted(path.name for path in folder.shopping.iterdir()) == [
    "2026-W46+2026-W47.md",
    "2026-W47+2026-W48+2026-W49.md",
    "2026-W47+2026-W48.md",
    "2026-W47+2026-W49.md",
    "2026-W48.md",
]
```

## 3. 对已有接口的修改

F18 修改 F13 构建的 `shop` 的两个接口 `SHOP_COMMAND` 和 `recipe-menu shop`（2.1 和 2.2），并给三个已经实现的模块加上一份几周清单需要的东西。需求 4 里 F18 那一行要求了这一切。这一行来自加入 v0.3 的那次需求变更，Troy 于 2026-12-09 把它批准为需求的 4.0 版（commit 9c39723，`[docs] Change the requirements: add v0.3 with F17 and F18`）。所以不需要另一个 `[docs]` PR 批准这些接口修改，架构的文字则在它自己的 `[docs]` PR 里修改（E 点）。架构师在这份设计里审查这些接口，就像审查 F13 的 `replace_file` 和 F14 的那些新增内容一样。F01 到 F17 的调用都不会失效：新字段有默认值，新参数接受任意个名称（包括零个），两个新函数只是增加名称。

1. `shopping`：`ShoppingList` 得到字段 `weeks`（3.1），`build_weeks_shopping_list` 是新的（3.2）。现在两份清单的六个字段都相等时，它们才相等。`build_shopping_list` 的签名、结果和错误都不变，它调用 `build_weeks_shopping_list`（选择 5）。
2. `menus`：`weeks_date_range` 是新的（3.3）。`IsoWeek.date_range` 保持原样。
3. `datafile`：`DataFolder.shopping_file` 接受更多名称（3.4）。一个名称给出和以前相同的路径。名称不是按文字严格递增时抛出 `ValueError`。
4. `shop`：`SHOP_COMMAND` 得到可以重复的参数和新的 `SHOP_HELP`，`run` 执行 2.2 的步骤（选择 1 到 8）。

已验收功能的这些测试要改，在 F18 的 mock PR 之前的修测试的 PR 里修改（第 2 节）：

- `tests/test_f13_command.py` 里的 F13-T01 检查 `SHOP_COMMAND` 的字段：用法 `shop [WEEK]` 和 `shop [周]`、`SHOP_HELP` 的文字，以及 `Argument(Message("WEEK", "周"), required=False)`。它还把真正的帮助和 `tests/f05_texts.py` 里 F05 原型的帮助比较，并查找它的 `shop` 那一行。mock 之后，用法、文字和参数都改变。
- `tests/test_f13_cli.py` 里的 F13-T22 要求 `shop 2026-W47 2026-W48` 在两种语言里都给出 `Unexpected argument "2026-W48". Write "recipe-menu shop [WEEK]".` 和退出码 2。mock 之后，`cli` 把两个值都传给 `run`。
- `tests/test_f14_command.py` 里的 F14-T01 检查真正的帮助里 `shop` 那一行，并把帮助和 `tests/f14_texts.py` 里的 `HELP_14` 和 `HELP_14_ZH` 比较。
- `tests/test_f15_command.py` 里的 F15-T01 把真正的帮助和 `tests/f15_blocks.py` 里的帮助比较。
- `tests/test_f16_command.py` 里的 F16-T01、`tests/test_f16_cli.py` 里的 F16-T24 和 `tests/test_f16_integration.py` 里的 F16-T27 把真正的帮助和 `tests/f16_texts.py` 里的 `HELP_16` 比较。

这些测试仍然成立。F05 的测试用它们自己的命令和自己的文字，比如 F05-T45 和 F05-T46。F02-T57 到 F02-T66 复制原型里的表格，不读任何文件。F07-T17、F08-T14、F09-T01、F10-T01 和 F11-T01 检查真正的帮助里其他命令的那几行，以及它们的文字是否从 `--lang en|zh` 的文字所在的列开始，这一列仍然在第 24 列之后。F13-T27 把 `shop --help` 和 `--help` 比较，它们一起改变。F12 的测试用五个字段构建 `ShoppingList`，并比较 `build_shopping_list` 给出的清单，它们的相等性保持不变（3.1）。F03-T01 到 F03-T04 用一个名称调用 `shopping_file`（3.4）。F06 的测试检查 `date_range`，它保持不变。F13 的其他测试用一周运行 `shop`（选择 9）。没有测试检查 `menus` 或 `shopping` 的 `__all__`。v0.2-S14 的第 1 到 3 步比较帮助和版本，所以按 v0.3 测试计划的说法，它们移到 v0.3-S15，v0.2-S14 保留它的第 4 到 6 步。

这些文档在这份设计之外修改：

- 架构 1、3、5.1、5.2、5.3 和 8 描述的是一周的清单，架构 6 还给了只保存这份清单的 F13 的 `shop` 一个情况。`shop` 替换“它自己那一周的文件”。`shopping`“从一个周菜单”生成清单。`shopping/<week>.md` 是“一周的 Markdown 勾选清单”。`ShoppingList` 存放“这一周”。“一个 `ShoppingList` 来自一个 `WeekMenu`”。第 6 节写的是“F13 的 `shop` 也可以用完整路径写出它没能写入的文件”。第 8 节让 `shop` 解析“这个菜单”。Troy 批准 E 点之后，架构师按 E 点的写法修改这七处，并把这个修改记进一份新的 ADR，放在 F18 的 mock PR 之前、由 Troy 批准的一个 `[docs]` PR 里。这份设计不修改它们。
- F18 的验收 PR 修改 F05 原型两段帮助里 `shop` 那一行（B 点）。
- 按 C 点的做法 1 或 3，产品经理在 F18 测试计划之前，用一个 `[docs]` PR 把上限加进需求里 F18 那一行。

F18 按这些接口的设计使用它们，不修改其中任何一个：

- F02 的 `BiText`、`Lang`、`Message`、`Plural`、`and_list`、`comma_list`、`display_width` 和 `format_table`。
- F03 的 `DataFolder`（带 `menu_file`）、`Catalog`、`Pantry`、`Problem`、`read_catalog` 和 `read_pantry`，以及 3.4 的修改。
- F04 的 `Recipe`、`list_recipe_ids` 和 `read_recipe`。
- F05 在 `app` 里的 `Argument`、`Arguments`、`Command`、`Context`、`FolderUse`、`UsageError`、`first_error` 和 `stop_at_error`，`settings` 里的 `Settings`，以及 `cli` 里的 `COMMANDS`。
- F06 的 `IsoWeek`（带 `date_range`）、`WeekMenu`、`NOT_A_WEEK`、`list_menu_weeks`、`read_week_menu` 和 `week_from_argument`。
- F11 在 `menus` 里的 `NO_MENU`，以及 `datafile` 里的 `FileOutcome` 和 `FileCreation`。
- F12 的 `ShoppingLine`、`ShoppingGroup` 和 `build_shopping_list`，以及 3.1 的修改。
- F13 在 `datafile` 里的 `replace_file`。

### 3.1 `ShoppingList.weeks`

- 模块：shopping
- 功能：清单的周，让几周的清单说明它涵盖哪几周。`build_weeks_shopping_list` 填入它（3.2），`shop` 从它写出这些周和它们的日期（选择 4）。一周的清单，也就是 `build_shopping_list` 和 F12、F13 的每次调用生成的清单，只有那一周。

签名：

```python
@dataclass(frozen=True, slots=True)
class ShoppingList:
    week: IsoWeek
    meal_count: int
    dish_count: int
    groups: tuple[ShoppingGroup, ...]
    pantry_used: tuple[Ingredient, ...]
    weeks: tuple[IsoWeek, ...] = ()
```

参数：

| 名称 | 类型 | 含义 | 约束 |
| --- | --- | --- | --- |
| `week` | `IsoWeek` | 清单的第一周。 | 和 F12 设计 2.4 一样。 |
| `weeks` | `IsoWeek` 值的元组 | 清单涵盖其菜单的那些周，按时间顺序。 | 为空（默认值），或者是第一周等于 `week`、各周严格递增的元组，所以没有周出现两次。构造函数把空元组变成 `(week,)`。 |

其他字段保持它们的含义和约束（F12 设计 2.4）。几周时，`meal_count` 和 `dish_count` 统计所有这些周的餐和菜，`groups` 和 `pantry_used` 存放所有这些周的各行和常备食材。

- 返回值：一个 `weeks` 永远不为空的 `ShoppingList`。两份清单的六个字段都相等时，它们相等，`ShoppingList` 可以求哈希。所以 `ShoppingList(week, 0, 0, (), ())` 等于 `ShoppingList(week, 0, 0, (), (), (week,))`，F12 和 F13 生成的每份清单都保持它的相等性。

错误：

F12 设计 2.4 的错误保持不变，`weeks` 带来这些错误：

| 错误 | 何时发生 |
| --- | --- |
| `TypeError` | `weeks` 不是元组，或者它有一项不是 `IsoWeek`。 |
| `ValueError` | `weeks` 不为空，而且它的第一周不等于 `week`，或者它的各周不是严格递增。 |

- 副作用：无
- 性能指标：无

示例：

```python
from recipe_menu.menus import IsoWeek
from recipe_menu.shopping import ShoppingList

w46, w47, w49 = IsoWeek(2026, 46), IsoWeek(2026, 47), IsoWeek(2026, 49)
one = ShoppingList(w47, 0, 0, (), ())
assert one.weeks == (w47,)
assert one == ShoppingList(w47, 0, 0, (), (), (w47,))
assert hash(one) == hash(ShoppingList(w47, 0, 0, (), (), (w47,)))
several = ShoppingList(w46, 0, 0, (), (), (w46, w47, w49))
assert several.week == w46
assert several.weeks == (w46, w47, w49)
assert several != ShoppingList(w46, 0, 0, (), ())

ShoppingList(w47, 0, 0, (), (), (w46, w47))  # raises ValueError
ShoppingList(w46, 0, 0, (), (), (w46, w49, w47))  # raises ValueError
ShoppingList(w46, 0, 0, (), (), (w46, w46))  # raises ValueError
ShoppingList(w46, 0, 0, (), (), [w46, w47])  # raises TypeError
ShoppingList(w46, 0, 0, (), (), (w46, "2026-W47"))  # raises TypeError
```

### 3.2 `build_weeks_shopping_list`

- 模块：shopping
- 功能：按 F12 的规则把一个或多个周的菜单合成一份购物清单，所以几周都用到的食材只占一行，数量是所有这些周的总和（[需求 4](../../requirements.zh-CN.md#4-功能点)，F18）。`shop` 用它那几周的菜单调用它（2.2）。

签名：

```python
def build_weeks_shopping_list(
    menus: Sequence[WeekMenu],
    recipes: Mapping[str, Recipe],
    catalog: Catalog,
    pantry: Pantry,
) -> ShoppingList: ...
```

参数：

| 名称 | 类型 | 含义 | 约束 |
| --- | --- | --- | --- |
| `menus` | `WeekMenu` 值的序列 | 这些菜单，也就是 `read_week_menu` 没有报错时给出的菜单。 | 至少一个。它们的周严格递增，所以没有周出现两次。 |
| `recipes` | 从 `str` 到 `Recipe` 的映射 | 这些菜单的菜写到的每个 ID 的菜谱。 | 和 `build_shopping_list` 一样（F12 设计 2.5），涵盖所有菜单的菜。 |
| `catalog` | `Catalog` | 读取菜谱和常备清单时用的目录。 | 和 `build_shopping_list` 一样。 |
| `pantry` | `Pantry` | 常备清单，也就是 `read_pantry` 用 `catalog` 给出的常备清单。 | 和 `build_shopping_list` 一样。 |

- 返回值：一个 `ShoppingList`，按 F12 设计 2.5 的步骤在所有菜单的餐位上生成：各菜单按它们的顺序，每个菜单的餐位按 `menu.slots` 的顺序。`meal_count` 是所有菜单里至少有一道菜的餐位数，`dish_count` 是它们里所有菜的数目。`week` 是 `menus[0].week`，`weeks` 是这些菜单的周按顺序组成的元组（3.1）。只有一个菜单时，清单等于 `build_shopping_list(menu, recipes, catalog, pantry)`。常备清单的检查通过、菜单里都没有菜时，给出 `ShoppingList(menus[0].week, 0, 0, (), (), weeks)`。

错误：

| 错误 | 何时发生 |
| --- | --- |
| `ValueError` | `menus` 为空，或者它的菜单的周不是严格递增。函数在 F12 的检查之前检查这一点。 |
| `ValueError` | F12 设计 2.5 的错误，涵盖所有菜单的菜：常备清单的某种食材不在目录里，某道菜写的 ID 不在 `recipes` 里，或者这个 ID 对应的是另一个菜谱，或者这样一个菜谱的某种食材不在目录里。 |

- 副作用：无。这个函数不读文件，不改变它的任何参数，也不在两次调用之间保存状态。
- 性能指标：无。PT01 为调用它的 `recipe-menu shop`（2.2）计时。

示例：

在这个示例里，`folder` 是 2.2 示例里的数据文件夹，`write_menu` 已经写出了 2026-W48 和 2026-W49 的菜单。

```python
from recipe_menu.catalog import read_catalog, read_pantry
from recipe_menu.lang import Lang
from recipe_menu.menus import IsoWeek, read_week_menu
from recipe_menu.recipes import list_recipe_ids, read_recipe
from recipe_menu.settings import Settings
from recipe_menu.shopping import build_shopping_list, build_weeks_shopping_list

catalog, _ = read_catalog(folder)
pantry, _ = read_pantry(folder, catalog)
ids, _ = list_recipe_ids(folder)
w47, w48, w49 = (
    read_week_menu(folder, IsoWeek(2026, week), Settings(), frozenset(ids))[0]
    for week in (47, 48, 49)
)
recipes = {recipe_id: read_recipe(folder, catalog, recipe_id)[0] for recipe_id in ids}

both = build_weeks_shopping_list((w47, w48), recipes, catalog, pantry)
assert both.week == IsoWeek(2026, 47)
assert both.weeks == (IsoWeek(2026, 47), IsoWeek(2026, 48))
assert (both.meal_count, both.dish_count) == (6, 14)
vegetables = [line.amount_text(Lang.EN) for line in both.groups[0].lines]
assert vegetables == ["900 g", "2 kg", "8 stalks", "9 slices", "14 cloves"]
three = build_weeks_shopping_list((w47, w48, w49), recipes, catalog, pantry)
assert (three.meal_count, three.dish_count) == (7, 15)
assert three.groups[0].lines[0].amount_text(Lang.EN) == "1.2 kg"
gap = build_weeks_shopping_list([w47, w49], recipes, catalog, pantry)
assert gap.weeks == (IsoWeek(2026, 47), IsoWeek(2026, 49))
assert (gap.meal_count, gap.dish_count) == (5, 10)
one = build_weeks_shopping_list((w47,), recipes, catalog, pantry)
assert one == build_shopping_list(w47, recipes, catalog, pantry)

build_weeks_shopping_list((), recipes, catalog, pantry)  # raises ValueError
build_weeks_shopping_list((w48, w47), recipes, catalog, pantry)  # raises ValueError
build_weeks_shopping_list((w47, w47), recipes, catalog, pantry)  # raises ValueError
build_weeks_shopping_list((w47, w48), {}, catalog, pantry)  # raises ValueError
```

### 3.3 `weeks_date_range`

- 模块：menus
- 功能：把一个或多个周的日期写成两种语言的一段文字，给 `shop` 的标题行和文件用（选择 4）。它放在 `IsoWeek.date_range` 旁边，`IsoWeek.date_range` 保持原样（F06 设计 2.2）。

签名：

```python
def weeks_date_range(weeks: Sequence[IsoWeek]) -> BiText: ...
```

参数：

| 名称 | 类型 | 含义 | 约束 |
| --- | --- | --- | --- |
| `weeks` | `IsoWeek` 值的序列 | 这些周，按时间顺序。 | 至少一个。它们严格递增，所以没有周出现两次。 |

- 返回值：一个两种语言都有的 `BiText`。这些周分成若干段：一周的周一正好在 `weeks` 里前一周的周一之后 7 天时，它接着前一段，否则它开始新的一段。每一段从它的第一个周一写到最后一个周日，用 `IsoWeek.date_range` 的模板（F06 设计 2.2）。和 `date_range` 一样，第一个适用的情况决定模板。这些情况是两个日期在同一个月、在同一年的不同月，以及在不同的年。文字是各段按顺序组成的 `and_list`（F02 设计 2.6）。所以一周给出它的 `date_range`，前后相接的几周给出一个范围，跨过新年也一样。

错误：

| 错误 | 何时发生 |
| --- | --- |
| `TypeError` | `weeks` 有一项不是 `IsoWeek`。 |
| `ValueError` | `weeks` 为空，或者它的各周不是严格递增。 |

- 副作用：无
- 性能指标：无

示例：

```python
from recipe_menu.lang import BiText
from recipe_menu.menus import IsoWeek, weeks_date_range


def week(number: int) -> IsoWeek:
    return IsoWeek(2026, number)


assert weeks_date_range((week(47),)) == week(47).date_range
assert weeks_date_range((week(47), week(48))) == BiText(
    "16 to 29 November 2026", "2026年11月16日至29日"
)
assert weeks_date_range([week(46), week(47)]) == BiText(
    "9 to 22 November 2026", "2026年11月9日至22日"
)
assert weeks_date_range((week(47), week(48), week(49))) == BiText(
    "16 November to 6 December 2026", "2026年11月16日至12月6日"
)
assert weeks_date_range((week(47), week(49))) == BiText(
    "16 to 22 November 2026 and 30 November to 6 December 2026",
    "2026年11月16日至22日和 2026年11月30日至12月6日",
)
assert weeks_date_range((week(45), week(47), week(49))) == BiText(
    "2 to 8 November 2026, 16 to 22 November 2026, and 30 November to 6 December 2026",
    "2026年11月2日至8日、2026年11月16日至22日和 2026年11月30日至12月6日",
)
assert weeks_date_range((IsoWeek(2026, 53), IsoWeek(2027, 1))) == BiText(
    "28 December 2026 to 10 January 2027", "2026年12月28日至2027年1月10日"
)

weeks_date_range(())  # raises ValueError
weeks_date_range((week(48), week(47)))  # raises ValueError
weeks_date_range((week(47), week(47)))  # raises ValueError
weeks_date_range((week(47), "2026-W48"))  # raises TypeError
```

### 3.4 `DataFolder.shopping_file`

- 模块：datafile
- 功能：一个或多个周的清单文件的路径。`DataFolder` 仍然是唯一知道文件名的地方（架构 5.2）。用一个名称调用时，和以前一样给出 F13 的文件（F03 设计 2.1）。这些名称必须严格递增，所以每一组周只有一个文件名。

签名：

```python
class DataFolder:
    def shopping_file(self, week: str, *more: str) -> Path: ...
```

参数：

| 名称 | 类型 | 含义 | 约束 |
| --- | --- | --- | --- |
| `week` | `str` | 第一周的名称，比如 `2026-W47`。 | 和 F03 设计 2.1 一样：不为空，不是 `.` 或 `..`，不含 `/`、`\`、`:` 或 U+0000。 |
| `more` | `str` 值 | 其他周的名称，按文件名里的顺序。 | 每一个都和 `week` 一样。任意个，包括零个。每个名称按文字都大于它前面的名称，所以这些名称严格递增，没有名称出现两次。对 ISO 周来说，文字的顺序就是时间的顺序（F06 设计 2.1）。 |

- 返回值：`self.shopping / (name + ".md")`，其中 `name` 是 `"+".join((week, *more))`。所以 `shopping_file("2026-W47")` 和以前一样给出 `shopping/2026-W47.md`，`shopping_file("2026-W47", "2026-W48")` 给出 `shopping/2026-W47+2026-W48.md`。它不查看磁盘上的任何东西。

错误：

| 错误 | 何时发生 |
| --- | --- |
| `ValueError` | `week` 或 `more` 里的某个名称违反 F03 设计 2.1 的规则，比如 `""`、`".."`、`"../catalog"` 或 `"a:b"`。 |
| `ValueError` | `more` 里的某个名称按文字不大于它前面的名称，比如 `shopping_file("2026-W48", "2026-W47")` 和 `shopping_file("2026-W47", "2026-W47")` 里那样。 |

- 副作用：无
- 性能指标：无

示例：

在这个示例里，`root` 是一个空临时文件夹。

```python
from recipe_menu.datafile import DataFolder

folder = DataFolder(root)
assert folder.shopping_file("2026-W47") == root / "shopping" / "2026-W47.md"
assert folder.shopping_file("2026-W47", "2026-W48") == root / "shopping" / "2026-W47+2026-W48.md"
three = folder.shopping_file("2026-W47", "2026-W48", "2026-W49")
assert three.name == "2026-W47+2026-W48+2026-W49.md"
assert not (root / "shopping").exists()

folder.shopping_file("2026-W48", "2026-W47")  # raises ValueError
folder.shopping_file("2026-W47", "2026-W48", "2026-W48")  # raises ValueError
folder.shopping_file("2026-W47", "2026-W48/x")  # raises ValueError
folder.shopping_file("2026-W47", "a:b")  # raises ValueError
```

## 4. 架构师审查

| 项目 | 结果 | 备注 |
| --- | --- | --- |
| 符合模块划分和数据模型 | 通过 | `shop` 仍是架构 3 交给 F13 的命令模块。它仍然只导出 `SHOP_COMMAND`，也只引用它那一行列出的模块。`shopping` 和 `datafile` 没有新的引用，`menus` 从 `text` 取 `and_list`，它那一行允许这样，所以架构 4 没有新增箭头，也没有环。`ShoppingList` 仍是带 `slots=True` 的冻结数据类，新字段 `weeks` 是元组（架构 8）。E 点点出了架构 1、3、5.1、5.2、5.3 和 8 描述一周清单的地方，写出了每一处的新文字，并把这个修改连同建议交给 Troy 决定。第 3 节把这个修改交给架构师，带一份新的 ADR，放在 mock PR 之前、由 Troy 批准的 `[docs]` PR 里。第 3 节里写明各模块由哪些功能构建的文字，以及第 10 节里原型的日期，不改变任何规则，仍是后续事项 #169.8 和 #169.7。 |
| 遵守错误处理和命名约定 | 通过 | `NOT_A_WEEK` 和 `TOO_MANY_WEEKS` 是仅有的两个 `UsageError`。`run` 在碰磁盘之前抛出它们，`cli` 写出它们，退出码为 2，不带下一行，ADR-0008 的决定 A 允许一条已经说清该怎么写的消息这样做，`Name at most 8 different weeks for one list, not 9.` 正是这样。`NO_MENU` 说出最早缺菜单的那一周，符合架构 6 里命令在第一个错误处停下、只给一条消息的规则。错误地调用新接口会抛出 `TypeError` 或 `ValueError`，架构 6 把这算作缺陷。名字遵守 PEP 8 和架构 8，`TOO_MANY_WEEKS` 放在 `shop/messages.py` 里，每一串列表和每个复数都由 `text` 的 `and_list` 和 `Plural` 生成。保存失败时，第一行用完整路径说出这几周的清单文件（选择 6、2.2 第 13 步）。现在 E 点把第 6 节作为第七处。它引用了句子“F13 的 `shop` 也可以用完整路径写出它没能写入的文件”，并给出新的写法。它写明这个修改放宽了 ADR-0009 和 ADR-0010 的那个情况，也就是这两份记录第 5 节要求的那次架构 6 修改，它的理由也写明第 6 节只有这一个情况放宽。所以第 2 轮的发现 1 已经解决。`SAVED` 和 `LEFT_BEHIND` 用完整路径写出它们的文件，符合架构 6 对问题以外每条消息的要求，读取函数的问题经 `stop_at_error` 仍用相对路径。 |
| 不和已有接口重复 | 通过 | `build_weeks_shopping_list` 在几个菜单的所有餐次上执行 F12 的步骤。`build_shopping_list` 的签名、结果和错误都不变，它用它那一个菜单调用 `build_weeks_shopping_list`（选择 5、第 3 节），所以 F12 的规则只在一个地方。`weeks_date_range` 用 `IsoWeek.date_range` 的模板写出每一段相接的周，一周时给出它的 `date_range`。`shopping_file` 接受更多名字，而不是另加一个方法。`shop` 重用 `week_from_argument`、`NO_MENU`、F03、F04 和 F06 的读取函数、`stop_at_error` 和 `replace_file`，F18 没有新增值类型。 |
| 只依赖排序在前面的功能 | 通过 | F18 用到 F02 的 `and_list` 和 `Plural`、F03 的 `DataFolder`、F04 的读取函数、F05 的 `app`、`settings` 和 `cli`、F06 的 `menus`、F11 的 `NO_MENU`、F12 的 `shopping`，以及 F13 的 `shop` 和 `replace_file`。这些功能在顺序里都排在 F18 前面，在 main 上都已验收，F05、F12 和 F13 是它的硬依赖。F18 不用 F17 的任何东西。它只需要标准库，所以 R16 没有要审查的。`docs/rules.md` 的 4.1 版里没有由架构师检查的 Review 类 P 规则。 |
| 不在模块之间增加隐性耦合 | 通过 | 每个新名字只通过它所在模块的 `__init__.py` 和 `__all__` 跨模块使用。`shop` 调用 `shopping` 的 `build_weeks_shopping_list` 和 `menus` 的 `weeks_date_range`（选择 11），`DataFolder` 给出路径。名字不是按文字严格递增时，`shopping_file` 抛出 `ValueError`（3.4），所以“每组周一个文件名”的规则由 `DataFolder` 自己守住。`str` 用四位数字写出一周的年份（F06 设计 2.1），所以对每一周来说，文字的顺序就是时间的顺序，`shop` 排好序的这几周总能通过这项检查。上限 8 只在 `shop` 的一个地方，`shop` 不保存状态。 |
| 修改已实现的接口时走了变更流程 | 通过 | Troy 在 2026-12-09 随需求 4.0 版批准了 F18 那一行，即 PR #163 的提交 9c39723。F18 就是 troy-mode 需求 5.4 在修改涉及已验收功能时要求的新功能，硬依赖 F12 和 F13。已有的调用都不会出错：`weeks` 有默认值，每个一周清单的相等关系不变，`*more` 也可以不给名字，一个名字给出 F13 的路径，两个函数是新名字。第 3 轮没有修改任何接口。两个文件的 14 个代码块和提交 9207c6a 里的逐字节相同，其余的修改在 E 点、选择 6、2.2 的第 13 步、第 3 节的文档列表，以及第 4 节和第 5 节。所以第 2 轮在第 2 节和第 3 节的模型上运行项目整套测试的结果仍然成立：只有第 3 节点出的七个测试失败，mock 之前的一个测试修正 PR 修改它们，和 F14 一样。第 3 轮架构师没有再运行整套测试。架构的修改见 E 点。 |
| 给 Troy 的摘要和设计说的一致，并列出了需要 Troy 决定的每一件事 | 通过 | PR #169 顶部的摘要和设计说的一致：一个或多个周按任意顺序合成一份清单，每种食材一行；一份按时间顺序以这些周命名的勾选清单；一周时和现在一样；A 到 E 五点及其做法和推荐，顺序和设计相同；以及三项风险。它的第 5 点现在数的是七处，其中包括允许 `shop` 用完整路径写出没能保存的文件的那条规则，也就是 E 点里第 6 节的那个情况。所以第 2 轮的发现 1 已经解决。troy-check 数出中文 799 个字符、英文 1,861 个，都在 R22 的 2,000 以内，也没有发现内部编号。需要 Troy 决定的事没有遗漏：后续事项 #169.6 到 #169.8 不改变任何规则，Troy 会在 #169.1 的 `[docs]` PR 里看到它们，并批准那个 PR。 |

| 轮次 | 问题 | 解决方式 |
| --- | --- | --- |
| 1 | 发现 1 是阻塞问题（第一项和第七项）。第 3 节点出了架构描述一周清单的六处，但把修改交给主会话的 `[docs]` PR，也没有把它作为一点交给 Troy 决定。修改架构要 Troy 批准（troy-mode 需求 5.7），这个修改还要有一份 ADR（5.4）。备注 2 不是阻塞问题：调用方不按顺序传入这几周时，`shopping_file` 会给出同一组周的第二个文件；名字不严格递增时抛出 `ValueError`，就能把“每组周一个文件”的规则留在 `DataFolder` 里（架构 5.2）。备注 3 不是阻塞问题：实现那一段说 `build_shopping_list` 可以调用 `build_weeks_shopping_list`，写成“调用”就能确保 F12 的规则只在一个地方。架构师对照需求、架构、ADR-0008 和 ADR-0009、F05、F12 和 F13 的设计、F05 和 F18 的原型以及 v0.3 测试计划检查了设计。两个文件的标题和 126 行表格相同，14 个代码块都和镜像一致，没有不可见字符。第 2 节和第 3 节的模型运行了六个示例，57 个断言和 18 行 `# raises` 全部成立。用 PR #169 的摘要在提交 6bd324c 上运行 troy-check pr，结果通过。 | 要求修改。接口设计师用两种语言在第 2 节和摘要里加上 E 点，即架构的修改。第 3 节把这个修改交给架构师，带一份 ADR，放在 mock PR 之前的 `[docs]` PR 里。接口设计师可以采纳备注 2 和 3。 |
| 2 | 发现 1 是阻塞问题（第二项和第七项）。几周的保存失败时，第一行用完整路径说出它们的清单文件（选择 6、2.2 第 13 步）。架构 6 把这个情况交给“F13 的 `shop`”，ADR-0009 和 ADR-0010 的第 5 节说，以后的写入要采用这个情况，需要另改一次架构 6。按字面读，这个情况不包括几周的清单文件，F13 从不写这种文件。第 1 轮按“F18 没有新增写入”的理解让第二项通过，把这句话的修改放进了后续事项 #169.1，没有作为发现提出。E 点点出六处，说第 6 节只有一个仍然成立的例子，理由里还说错误规则不变。第 1 轮的发现 1 以及备注 2 和 3 都已解决：E 点用两种语言写进了第 2 节和摘要；第 3 节把这个修改交给架构师，带一份 ADR，放在 mock PR 之前；`shopping_file` 拒绝顺序不对的名字；`build_shopping_list` 调用 `build_weeks_shopping_list`。架构师检查的是提交 9207c6a，也就是工作区。用 PR #169 的说明运行 troy-check pr，结果通过。用 ruff 0.17.4 在整个工作区运行 `ruff format --check` 和 `ruff check`，都通过，ruff 也格式化两个文件里的 python 代码块。加上这一行后，两个文件有相同的 12 个标题、129 行表格和 14 个代码块，每个代码块都和镜像一致，没有不可见字符。在第 2 节和第 3 节的模型上，六个示例都成立，共 56 个断言和 19 行 `# raises`；项目的整套测试只有第 3 节点出的七个测试失败。 | 要求修改。接口设计师用两种语言把第 6 节作为第七处加进 E 点：其中“F13 的 `shop` 也可以用完整路径写出它没能写入的文件”这句话将改为写 `shop`，让它也包括它那几周的清单文件，作为对 ADR-0009 和 ADR-0010 那个情况的修改。E 点的理由随之说明第 6 节的这一个情况放宽了。第 3 节“这些文档在这份设计之外修改”列表的第一项也点出架构 6，摘要的第 5 点改为七处。 |
| 3 | 没有阻塞问题。第 2 轮的发现 1 已经解决：E 点把第 6 节作为第七处，写出了要改的句子、新的写法，以及它放宽的 ADR-0009 和 ADR-0010 的那个情况。它的理由、第 3 节的文档列表、选择 6、2.2 的第 13 步和摘要的第 5 点都这样写，两种语言都是。有一项后续事项在这个 PR 以外：需求 3 里数据文件夹表格的 `shopping/` 那一行仍写着“每周一份 Markdown 勾选清单”，而 F18 也为一组周保存一份。架构师检查的是提交 dc2ffbb，也就是加这一行之前的工作区。troy-check pr 在这个提交上用 PR #169 的描述通过。`ruff format --check` 和 `ruff check` 用 ruff 0.17.4 在整个代码树上通过，它也格式化两个文件里的 python 代码块。加上这一行后，两个文件的标题和表格列数相同，都有 112 个表格行和同样的 14 个代码块，也没有模板标记。项目 `text` 的 `and_list` 给出了选择 4 和 3.3 写出的五串周和日期范围。 | 批准。设计不用修改。产品经理在这个 PR 以外放宽需求 3 的 `shopping/` 那一行。 |

## 5. 修改记录

| 版本 | 日期 | 修改 |
| --- | --- | --- |
| 0.1 | 2026-12-10 | 初稿。 |
| 0.2 | 2026-12-10 | 架构师审查第 1 轮。加上 E 点，即几周清单的架构修改，由架构师在 mock PR 之前用一个 `[docs]` PR 记进架构和一份新的 ADR，第 3 节也把这个 PR 交给架构师（发现 1）。名称不是按文字严格递增时，`shopping_file` 抛出 `ValueError`（发现 2）。`build_shopping_list` 调用 `build_weeks_shopping_list`（发现 3）。2.2 的示例按 ruff 在项目的行宽 100 下的格式写出。 |
| 0.3 | 2026-12-10 | 架构师审查第 2 轮。E 点把架构第 6 节作为第七处加进来：它的句子“F13 的 `shop` 也可以用完整路径写出它没能写入的文件”会改成写 `shop`，让它涵盖它那几周的清单文件，这放宽了 ADR-0009 和 ADR-0010 的那个情况。E 点的理由写明第 6 节只有这一个情况放宽，第 3 节把架构 6 列进这份设计以外要修改的文档，选择 6 和 2.2 的第 13 步都指向 E 点（发现 1）。 |
| 1.0 | 2026-12-10 | Troy 批准。 |
