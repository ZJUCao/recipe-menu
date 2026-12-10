---
troy-doc: "F17-design"
lang: "zh-CN"
version: "1.0"
updated: "2026-12-10"
status: "Troy 已于 2026-12-10 批准"
mirror-of: "design.md"
---

# F17 推荐时避开最近的菜：接口设计

## 1. 功能

- 编号和名称：F17 推荐时避开最近的菜
- 需求：[docs/requirements.zh-CN.md](../../requirements.zh-CN.md#4-功能点)
- 硬依赖：F05、F14
- 软依赖：F06

## 2. 接口

F17 只修改两个已验收的模块，不碰别的：F14 的命令模块 `suggest`，以及 F05 的模块 `settings`（[架构 3](../../architecture.zh-CN.md#3-模块)）。`recipe-menu menu suggest`（2.1）现在会避开所填那一周紧挨着的前几周菜单里的菜谱，没有别的菜谱可选时，再从避开的菜谱里取用。`settings` 增加 `settings.toml` 的键 `recent_weeks`，由 `read_settings` 读进新字段 `Settings.recent_weeks`（3.1 和 3.2）。F17 不增加命令、选项或导出的名称。`suggest` 仍然只导出 `MENU_SUGGEST_COMMAND`，它的字段保持 F14 设计 2.1 的样子，所以 `COMMANDS` 和帮助都不变。新的提示放在 `src/recipe_menu/commands/suggest/messages.py` 和 `src/recipe_menu/settings/messages.py` 里，只在各自的模块内部使用（架构 8）。F17 原型 `docs/prototypes/F17-recent.md` 展示了这个命令。第 3 节列出对已验收接口的修改，#163 的需求变更批准了这些修改。这个键超出了架构现在写的数据模型，所以 F 点把它在架构里的记录交给 Troy 决定（第 3 节）。

下表把需求的每一部分对应到满足它的接口。

| 需求的说法 | F17 提供的接口 |
| --- | --- |
| `menu suggest` 避开所填那一周紧挨着的前几周菜单里的菜谱（[需求 4](../../requirements.zh-CN.md#4-功能点)）。 | 选择 1 到 3：计入的周、2.1 第 9 步对它们菜单的读取，以及避开的菜谱。 |
| 默认是前 2 周，周数可以在设置里修改，设为 0 就不避开。 | 键 `recent_weeks`，0 到 52 之间的整数，没有这个键时是 2（选择 4、3.1、3.2，A、B 和 F 点）。 |
| 没有菜单文件的那一周不避开任何菜谱，所填那一周之后的周不算。 | 选择 1：只有之前的周计入，`menus/` 的列表里没有的计入周不避开任何菜谱。 |
| 某个空餐已经没有别的菜谱可选时，它仍会从避开的菜谱里选，先选最早那一周的。 | 选择 5：抽选先取别的菜谱，再从最早的一周起逐周取避开的菜谱，前面的空餐得到别的菜谱。一个菜谱出现在其中两周时，见选择 6 和 D 点。 |
| 并说明有几餐用了这样的菜谱。 | `AFTER_ALL` 和它的各种写法（选择 7）。`LEFT_OUT` 和它的各种写法说明避开了什么，和原型一样。 |
| 只有这些菜谱也用完了，才会有餐空着。 | 选择 5：只有抽选的菜谱少于各餐需要的数目时，才会有餐空着，并给出 F14 的 `STAY_EMPTY` 或 `TOO_FEW`。 |
| F14 的规则不变：同一周里不重复同一个菜谱，`--tag`，以及每餐的菜数。 | 选择 3 和 5：候选菜谱就是 F14 的候选，每个最多抽一次，每一餐要么取 `dishes_for(meal)` 个菜谱，要么一个都不取（F14 的 C 点）。`--tag` 见选择 7 和 C 点。 |

下面每个接口都遵守这些规则：

- `suggest` 在包内只引用它现在引用的那些模块：`app`、`lang`、`text`、`datafile`、`catalog`、`recipes`、`settings` 和 `menus`。它从 `menus` 用的是 F06 和 F11 构建的 `IsoWeek.of`、`IsoWeek.dates`、`list_menu_weeks`、`read_week_menu` 和 `NO_MENU`。它自己用 `datetime.timedelta` 找出之前的周（选择 1）。所以 F17 不改动 `menus`（F18 在 v0.3 里修改它），也不改动 `app`、`cli` 或 `datafile`。
- `suggest` 和以前一样，只通过 F03、F04 和 F06 的读取函数、`read_file_text` 和 `replace_file` 访问磁盘（F14 设计第 2 节）。它用 `read_week_menu` 读计入周的菜单，从不写它们。它仍然只写这一周的菜单文件，以及写这个文件时 `replace_file` 用的临时文件。
- 读取函数遇到坏数据从不抛异常（[架构 6](../../architecture.zh-CN.md#6-错误处理)）。`menu suggest` 用 `first_error` 和 `stop_at_error` 在第一个错误处停下，之前某一周菜单里的错误也一样（选择 2）。`run` 和以前一样，只为不是周的 `WEEK` 值抛出 `UsageError`。
- `Settings.recent_weeks` 是一个 `int`。F17 不增加值类型，`Settings` 仍然是带 `slots=True` 的冻结 dataclass（[架构 8](../../architecture.zh-CN.md#8-命名和编码规范)）。
- 文档注释只用英文（R05）。中文只出现在字符串字面量里。
- F17 的接口都没有性能指标。PT01 不为 `menu suggest` 计时（[需求 7.1](../../requirements.zh-CN.md#71-性能指标)）。选择 8 说明它的开销。

这份设计做了以下选择。2.1 和第 3 节给出它们的规则。

1. **计入的周。** `n` 是 `context.settings.recent_weeks`。计入的周是 `menu suggest` 所填那一周紧挨着的前 `n` 周。对 1 到 `n` 的每个 `k`，计入的周是 `IsoWeek.of(week.dates[0] - timedelta(days=7 * k))`，也就是这一周的周一往前 `k` 周的那个周一所在的周。所以 2027-W01 之前的两周是 2026-W53 和 2026-W52，跨过了新年（v0.3-S04）。
   - `n` 为 0 时，没有周计入。
   - 这一周本身和它之后的周从不计入。
   - 0001-W01 之前的周不存在。往前 `k` 周的周一会早于 0001 年 1 月 1 日时，那一周和更早的每一周都不计入，`menu suggest` 不会算出这样的日期。
   - 第 5 步的 `weeks` 里没有的计入周没有菜单文件，它不避开任何菜谱。再往前的一周不会顶替它（v0.3-S03）。
2. **`menu suggest` 读什么，在哪里停下。** F17 在 F14 设计选择 3 的读取里加了一步：2.1 的第 9 步，在这一周菜单的文字之后、菜谱之前。对 `weeks` 里有的每个计入周，从最早的到最晚的，它用 `read_week_menu(context.folder, earlier, context.settings, frozenset(ids))` 读这个菜单。这里的设置和菜谱列表，就是它读这一周本身时用的那些。这一周没有空餐时（第 7 步），或者它无法填写这个文件时（第 8 步），它一个这样的菜单都不读。所以这些输出和它们读的文件都和 F14 一样。
   - 这样一个菜单的第一个错误会让 `menu suggest` 用 `first_error` 和 `stop_at_error` 停下，它们写出这个问题和 `RUN_CHECK`，并给出 1，和这一周自己的菜单一样。它不写任何文件（v0.3-S08）。各行就是 F11“A menu with a mistake”的那些行，比如 `menus\2026-W47.toml, Monday dinner` 和 `  Unknown recipe "tomato-eggs".`。除了 `check`，每个命令都在第一个错误处停下（架构 6）。`check` 用相同的读取函数、相同的参数读每个菜单（F07 设计，选择 8），所以这个错误一定在 `check` 的错误里。
   - `menu suggest` 用今天的设置读之前某一周的菜单。设置里已经不写的那一餐里的菜，比如你把设置改成 `meals = ["dinner"]` 之后的午餐，会给出 `menus` 的错误 `UNKNOWN_MEAL`（F06 设计 2.9）。这个错误会让 `menu suggest` 停下，就像它让那一周的 `menu show` 停下一样，`check` 也会报告它。
3. **避开的菜谱。** 候选菜谱就是 F14 设计选择 6 的候选：`list_recipe_ids` 给出的、这一周的菜都没写到的 ID，菜谱读起来没有错误，带 `--tag` 时菜谱还要带有这个标签。`menu suggest` 仍然读这一周还没有的每个菜谱，计入的菜单写到的菜谱也读，所以其中的错误和 F14 一样会让运行停下。
   - 避开的菜谱是计入的某个菜单的菜写到的候选。
   - 别的菜谱是计入的菜单都没写到的候选。
   - 这一周已经有的菜谱不是候选，所以从不被避开，也从不被计数。带 `--tag` 时，没有这个标签的菜谱也不是候选（C 点）。
4. **设置**（A、B 和 F 点，3.1 和 3.2）。
   - `settings.toml` 可以有键 `recent_weeks`，它是 0 到 52 之间的整数，比如 `recent_weeks = 3`。没有这个键时，周数是 2，这是需求的说法。为 0 时没有周计入，`menu suggest` 和 F14 一样工作。
   - 52 周是一年的菜单。`200` 或 `-1` 这样的笔误会给出错误，而不是一次避开好几年或什么都不避开的运行。
   - 错误的值，比如 `-1`、`53`、`2.5`、`"2"` 或 `true`，在位置 `recent_weeks` 给出错误 `RECENT_WEEKS_NOT_0_TO_52`。设置里的错误会让 `check` 和 `init` 以外的每个命令停下（F05 设计 2.5），`check` 也会报告它，和 `dishes`、`editor` 一样（v0.3-S07）。
   - 文件顶层的键变成 `language`、`meals`、`servings`、`dishes`、`editor` 和 `recent_weeks`，按这个顺序。所以 `UNKNOWN_KEY` 列出六个键。
   - `init` 写出的设置文件仍然没有这个键，就像它没有 `dishes` 和 `editor` 一样。所以 `init` 写的文件、`example-data.md` 里的设置，以及 v0.1-S01 和 v0.1-S02 都保持不变（B 点）。
   - 架构现在的写法既没有这个键，也没有这个字段（第 3 节）。按 F 点，架构师在一个 `[docs] Change the architecture` PR 里把它们记进架构 3、5.1 和 5.2，Troy 和这份设计一起批准这个 PR，排在 F17 的 mock PR 之前。
5. **抽选，以及各餐的顺序。** `need` 是所有空餐的 `context.settings.dishes_for(slot.meal)` 之和，和 F14 一样。各组是：别的菜谱，然后是每个计入周各一组避开的菜谱，从最早的到最晚的。每组里的 ID 按 `ids` 的顺序。一个菜谱在哪一周的组里，见选择 6。
   - `menu suggest` 调用一次 `context.random.sample(other, min(need, len(other)))`，其中 `other` 是别的菜谱那一组。结果是 `chosen` 的开头。
   - 然后，只要 `chosen` 里的菜谱还少于 `need` 个，它就取下一个不为空的避开菜谱组，调用 `context.random.sample(group, min(need - len(chosen), len(group)))`，把结果加到 `chosen` 的末尾。它不为别的事用 `context.random`。
   - 所以 `chosen` 里有 `min(need, len(candidates))` 个不同的候选，和 F14 一样：先是别的菜谱，然后是最早那一周避开的菜谱，再然后是下一周的。
   - 空餐按 F14 的规则、按顺序从 `chosen` 取菜。一餐从剩下部分的最前面取 `dishes_for(meal)` 个菜谱。剩下的不够时，它保持空着，后面的餐继续取（F14 的 C 点）。所以这一周前面的空餐得到别的菜谱，后面的得到避开的菜谱（v0.3-S05 和 v0.3-S14）。要两道菜的一餐可能两种各得到一个。
   - 只有 `chosen` 里的菜谱少于各餐需要的数目时，才会有餐空着。这只发生在避开的菜谱也用完的时候，或者 F14 的 C 点那种情况。
   - 没有候选被避开时，唯一的调用就是 F14 的 `context.random.sample(candidates, min(need, len(candidates)))`。所以种子相同、文件相同时，选出的菜谱和 F14 相同，输出也没有新的一行（F17“No weeks left out”）。`recent_weeks = 0` 时、计入的周都没有菜单时，以及计入的菜单都没写到候选时，都是这样。
   - 测试用 `main(random=Random(seed))` 固定选择，再在新的 `Random(seed)` 上做相同的调用来重现它，2.1 的示例就是这样做的。
6. **出现在其中两周的菜谱**（D 点）。避开的菜谱属于写到它的计入周里最晚的那一周的组，也就是你最近一次吃它的那一周。所以 2026-W48 和 2026-W49 都有的菜谱，要等只有 2026-W48 才有的菜谱用完之后，才会被取用。`LEFT_OUT` 只把它算一次。v0.3 计划的场景都不依赖这条规则，因为它们的各周没有共同的菜谱。
7. **输出**（C 点）。F17 在 F14 设计选择 9 的每种输出里，紧跟第一行之后最多加两行，和原型显示的一样。其他各行和它们的顺序不变。
   - 至少有一个候选被避开时，第一行之后是避开的那一行。它的 `count` 是避开的菜谱的个数，每个只算一次，各餐最后还是用了的也算在内。它写出每个菜单写到至少一个避开菜谱的计入周，按时间顺序。所以它只写出有菜单的周。它也不写出这样的周：它的菜谱都已经在这一周里，或者带 `--tag` 时都没有这个标签。只有一周时，这一行是 `LEFT_OUT`，比如 `Left out the 6 recipes of the menu of 2026-W47.`。有多周时，是 `LEFT_OUT_OF_WEEKS`，比如 `Left out the 28 recipes of the menus of 2026-W48 and 2026-W49.`。什么都没避开时，没有这一行。
   - 带 `--tag` 时，`count` 只算带这个标签的避开菜谱，因为只有它们可能被选中，这一行也写出标签：`Left out the 3 recipes of the menu of 2026-W47 that have the tag "quick".`（C 点）。
   - 至少有一餐用了避开的菜谱时，接着是还是用了的那一行。它的 `count` 是用了至少一个避开菜谱的餐数。它写出其菜谱进了某一餐的那些组的周，按时间顺序。只有一周时，是 `AFTER_ALL`，比如 `2 meals got a recipe of 2026-W48 after all, because no other recipe was left.`。有多周时，是 `AFTER_ALL_OF_WEEKS`，比如 `8 meals got a recipe of the menus of 2026-W47 and 2026-W48 after all, because no other recipe was left.`。带 `--tag` 时，它的写法以 `because no other recipe with the tag "quick" was left.` 结尾。
   - 其他各行和 F14 一样跟在后面。每个空餐都得到它的菜时，后面是 `RUN_SHOW`；运行之前没有一餐有菜时，它前面还有 `NO_TWICE`，后面还有 `SWAP_HINT`。有餐保持空着时，后面是原因：`STAY_EMPTY` 或 `TOO_FEW`。
   - 没有空餐的周和 F14 一样给出 `NO_EMPTY_MEAL` 和 `SWAP_HINT`，没有新的一行，因为这时 `menu suggest` 不读计入的菜单。
   - `text` 没有用“或”连接的列表。所以多周的写法说的是这些周“菜单里的”菜谱，周由 `and_list` 连接，比如 `2026-W47, 2026-W48, and 2026-W49` 和 `2026-W47、2026-W48 和 2026-W49`。
8. **速度。** 没有性能指标写到 `menu suggest`。F17 多读每个存在的计入周菜单一次，最多 52 个，默认 2 个，每个都是几 KB 的 TOML 文件，另外对 ID 做几次集合运算。在 PT01 文件夹上，v0.3-S17 比 v0.2-S16 多读 2 个菜单。所以 `menu suggest` 应该仍然接近 F14 的估计，低于 1 秒。这是估计，不是测量结果。每个命令都读设置，新的键只多检查一个值。v0.1 的 PT01 用例会在 v0.3 的发布测试里再运行一次。
9. **提示里的数字。** 新的各行用 `str(week)` 写出周，用 `and_list` 写出几个周，写出餐数（最多 21）和避开的菜谱个数（最多是菜谱文件的个数）。标签作为它名称的 `BiText` 放进提示。`RECENT_WEEKS_NOT_0_TO_52` 不显示数字，所以几千位的值也不会碰到 F02 的 4,300 位限制（F02 设计 2.3）。

运行 `menu suggest` 的 v0.3 场景，在这些选择下都成立：

- v0.3-S01：第 2 步打印 F17“Enough other recipes”的第二段输出。2026-W46 没有菜单，所以这一行只写出 2026-W47，34 个别的菜谱填满 14 餐（选择 1、5 和 7）。
- v0.3-S02：12 个别的菜谱填进前 12 餐，较早的 2026-W48 那一组填进最后 2 餐（选择 5）。2026-W47 是 2026-W50 之前的第三周，所以它的菜谱在那 12 个里面。
- v0.3-S03：21 道菜来自 34 个别的菜谱。2026-W45 不顶替 2026-W46，2026-W49 在这一周之后（选择 1）。
- v0.3-S04：2026-W53 和 2026-W52 为 2027-W01 计入（选择 1）。
- v0.3-S05：输出是 `Filled 7 of 14 empty meals of 2026-W48.`、`Left out the 6 recipes of the menu of 2026-W47.`、`6 meals got a recipe of 2026-W47 after all, because no other recipe was left.` 和 `7 meals stay empty: no other recipe is left.`，2.1 的示例展示了它。
- v0.3-S06：第 1 步打印 `Filled 14 empty meals of 2026-W48 with recipes that have the tag "quick".`、`Left out the 3 recipes of the menu of 2026-W47 that have the tag "quick".`、`1 meal got a recipe of 2026-W47 after all, because no other recipe with the tag "quick" was left.`，以及第一次填时的那三行。第 2 步打印 `Filled 3 of 14 empty meals of 2026-W49 with recipes that have the tag "spicy".`、`Left out the 1 recipe of the menu of 2026-W47 that has the tag "spicy".`、`1 meal got a recipe of 2026-W47 after all, because no other recipe with the tag "spicy" was left.` 和 `11 meals stay empty: no other recipe has the tag "spicy".`。2026-W48 的菜单没有写到带标签辣的菜谱，所以这一行只写出 2026-W47。
- v0.3-S07：第 1 步设为 `recent_weeks = 3`，在第一行之后打印 `Left out the 34 recipes of the menus of 2026-W47, 2026-W48, and 2026-W49.` 和 `8 meals got a recipe of the menus of 2026-W47 and 2026-W48 after all, because no other recipe was left.`。第 2 步设为 `recent_weeks = 0`，打印第一次填时的四行。第 3 步设为 `recent_weeks = -1`。这时 `cli` 打印 `settings.toml, recent_weeks`、两个空格加上 `RECENT_WEEKS_NOT_0_TO_52` 的提示，以及 `RUN_CHECK`，并以 1 退出。
- v0.3-S08：第 9 步在 2026-W47 的错误处停下，不写任何文件（选择 2）。
- v0.3-S14：`<T>` 有 2 个菜谱，所以 5 个别的菜谱、然后 `tomato-egg` 和 `mapo-tofu` 填进前 7 餐。各行是 `Filled 7 of 14 empty meals of <N>.`、`Left out the 2 recipes of the menu of <T>.`、`2 meals got a recipe of <T> after all, because no other recipe was left.` 和 `7 meals stay empty: no other recipe is left.`。
- v0.3-S16：第 1 步读 2026-W47 和 2026-W48 的菜单，只改动 `menus\2026-W49.toml`（第 2 节的规则）。
- v0.3-S17：第 1 步在第一行之后打印 `Left out the 126 recipes of the menus of 2026-W51 and 2026-W52.`，从其余 874 个菜谱里选 21 个填满这一周。
- v0.3-S19：中文各行是 `已为 2026-W48 填好 14 个空餐中的 7 个。`、`避开了 2026-W47 菜单里的 6 个菜谱。`、`有 6 餐还是用了 2026-W47 的菜谱，因为没有别的菜谱可选了。` 和 `7 餐仍是空的：没有别的菜谱可选了。`。

这六点由 Troy 决定。设计采用了每一点的建议。

- **A. 周数的设置**（选择 4）。
  - 做法 1，推荐：键 `recent_weeks`，0 到 52 之间的整数，没有这个键时是 2，比如 `recent_weeks = 3`。
  - 做法 2：键 `leave_out_weeks`，取值相同。选择 4、3.1、3.2、各条提示和各个示例在 mock PR 之前修改。
  - 推荐做法 1 的理由：这个名称说明了计入的是哪些周，也就是最近的周，和功能的名称一致。
- **B. `init` 是否写出这个键**（选择 4）。
  - 做法 1，推荐：不写。没有这个键时默认是 2，就像 `dishes` 和 `editor` 的默认值一样。
  - 做法 2：`init` 写出带注释的 `recent_weeks = 2`，让你在新的数据文件夹里看到这项设置。`init` 写出的设置、`example-data.md` 里的设置，以及 v0.1-S01 和 v0.1-S02 和它们的测试都要修改，原型通过需求变更流程修改，都在 F17 的测试计划之前完成。
  - 推荐做法 1 的理由：这样 F17 不改动 `init` 写的任何文件，也不改动 v0.1 的场景，就像 F14 和 F16 对它们的键那样。
- **C. 带 `--tag` 时避开的那一行算什么**（选择 7）。
  - 做法 1，推荐：只算带这个标签的避开菜谱，这一行也写出标签，比如 `Left out the 3 recipes of the menu of 2026-W47 that have the tag "quick".`。
  - 做法 2：算这些菜单里这一周还没有的每个菜谱，用原型的措辞，比如 `Left out the 6 recipes of the menu of 2026-W47.`。选择 7、各条提示和各个示例在 mock PR 之前修改。
  - 推荐做法 1 的理由：带 `--tag` 时，只有带这个标签的菜谱可能被选中，所以被避开的只有它们，这个数也和 `menu suggest` 最后可能还是用上的菜谱对得上。
- **D. 出现在其中两周的菜谱**（选择 6）。
  - 做法 1，推荐：它算作这几周里最晚的那一周的，所以要等更早几周的菜谱用完之后，才会被取用。
  - 做法 2：它算作这几周里最早的那一周的，所以和那一周的菜谱一起被取用。选择 6 在 mock PR 之前修改。
  - 推荐做法 1 的理由：需求先取最早那一周，是因为那一周的菜你吃得最久远，而后面某一周也写到的菜谱，你吃得更近。
- **E. 新的文字。** 没有原型完整展示这些文字。它们沿用原型各行和 F14 提示的措辞。建议按 2.1 和 3.2 的写法接受它们。共 10 条提示，原型展示了其中 3 条的一部分：
  - 原型里一周那一行英文对应的中文，以及一个菜谱时的各种写法：`避开了 2026-W47 菜单里的 6 个菜谱。`、`Left out the 1 recipe of the menu of 2026-W47.` 和 `Left out the 1 recipe of the menus of 2026-W48 and 2026-W49.`。
  - 一餐时的写法：`1 meal got a recipe of 2026-W48 after all, because no other recipe was left.`。
  - 多周时还是用了的那一行：`8 meals got a recipe of the menus of 2026-W47 and 2026-W48 after all, because no other recipe was left.` 和 `有 8 餐还是用了 2026-W47 和 2026-W48 菜单里的菜谱，因为没有别的菜谱可选了。`。
  - 带标签的四条提示，比如 `Left out the 3 recipes of the menu of 2026-W47 that have the tag "quick".`、`避开了 2026-W47 菜单里带有标签“快手”的 3 个菜谱。`、`1 meal got a recipe of 2026-W47 after all, because no other recipe with the tag "quick" was left.` 和 `有 1 餐还是用了 2026-W47 的菜谱，因为没有别的带有标签“快手”的菜谱可选了。`。
  - 设置的位置和问题：`recent_weeks` 和 `避开的周数`，`"recent_weeks" must be a whole number from 0 to 52, such as 2, or 0 to leave out no week.` 和 `“recent_weeks”必须是 0 到 52 之间的整数，比如 2；写 0 就不避开任何一周。`。
- **F. 架构里的这项设置**（选择 4，第 3 节）。
  - 提议，推荐：架构师把 `recent_weeks`（0 到 52 之间的整数，没有这个键时是 2，由 `settings` 读取，由 `menu suggest` 使用）记进第 3 节列出的架构里的三处文字：5.1 的第一句和 `settings.toml` 那一行、5.2 的 `Settings` 那一行，以及 3 的 `settings` 那一行。这在一个 `[docs] Change the architecture` PR 里完成，Troy 和这份设计一起批准它，排在 F17 的 mock PR 之前。在 A 点的做法 2 下，这三处写的是 `leave_out_weeks`。
  - 这一点没有第二种做法。需求要求有一项设置，所以架构必须写到它。只有通过需求变更流程修改需求，才能不要这项设置。
  - 提议的理由：这个键超出了架构现在写的数据模型，而架构的每一次修改都由 Troy 在单独的 PR 里批准。

troy-mode 的流程有一个 mock PR 和一个实现 PR。开发工程师从不修改测试（R08），已验收功能的每个测试都必须通过（R10）。mock 加上字段 `recent_weeks`，所以比较 `Settings` 字段名称的 F16-T03 要在 F17 的 mock PR 之前，由一个修测试的 PR 修改，让它有没有这个字段都成立。实现会改变设置的 `UNKNOWN_KEY` 的文字，两个 F16-T04 测试比较这段文字。实现还会改变在计入周有菜单的文件夹里运行 `menu suggest` 的每一次结果，17 个 F14 测试做这样的运行（第 3 节）。这些测试在同一个修测试的 PR 里修改，或者在 F17 的测试 PR 里修改，让它们有没有 F17 都成立。测试计划列出这些测试，以及修改每个测试的 PR。

mock（PR 3）给 `Settings` 加上带默认值的字段 `recent_weeks`，但不带 3.1 的检查，把 3.2 的两条提示加进 `src/recipe_menu/settings/messages.py`，把 2.1 的八条提示加进 `src/recipe_menu/commands/suggest/messages.py`。它让 `read_settings` 保持原样，所以 `recent_weeks` 仍然是未知的键。它让 `run` 保持 F14 构建的样子，所以 `menu suggest` 什么都不避开。所以检查以下内容的新测试在 mock 上会失败（R09）：避开的那一行或还是用了的那一行、避开了菜谱的抽选、对之前某一周菜单的读取或在它的错误处停下、键 `recent_weeks` 的值或问题，或者 `Settings` 的检查。这些测试在 mock 上会通过，从而违反 R09：只检查某条提示、`Settings.recent_weeks` 的默认值，或者什么都没避开的一次运行的输出的测试，比如用设置为 0 周的 `Context` 做的运行。每个这样的测试都还要检查 mock 做错的内容。按估计，mock 改动 3 个文件，约 80 行。

实现（PR 5）在 `settings` 里包含 `Settings` 的检查和这个键的读取，放在 `_settings.py`、`_read.py` 和 `_read_parts.py` 或一个新的内部文件里。在 `suggest` 里，它包含计入的周和对它们的读取、各组和抽选，以及新的各行，放在 `_read.py`、`_choose.py`、`_output.py` 和 `_run.py` 里，或者放在 `_recent.py` 这样一个新的内部文件里。按估计，它改动约 7 个文件，约 300 行，文件数超过 R03 的 5 个，所以它的说明要写明软限制的理由：设置的测试既直接用到它，也通过 `menu suggest` 用到它，所以两个模块要在同一个阶段一起带上，和 F14 一样。

### 2.1 `recipe-menu menu suggest`

- 模块：suggest
- 功能：F14 设计 2.2 的命令，现在会避开所填那一周紧挨着的前几周菜单里的菜谱，没有别的菜谱可选时再从避开的菜谱里取用（[需求 4](../../requirements.zh-CN.md#4-功能点)）。F17 原型展示了它。这一节没有修改的部分，保持 F14 设计 2.2 的样子：参数、文字的修改和对它的检查、保存、拒绝执行和失败。

签名：

```text
recipe-menu menu suggest [WEEK] [--tag TAG] [--lang en|zh] [--data FOLDER]
```

参数：

| 名称 | 类型 | 含义 | 约束 |
| --- | --- | --- | --- |
| `WEEK` | 文字 | 菜单的周：`2026-W48` 这样的 ISO 周、`this` 或 `next`。 | 和 F14 设计 2.2 一样。 |
| `--tag` | 标签的名称 | 只从带这个标签的菜谱里选，避开的菜谱里也是如此。 | 和 F14 设计 2.2 一样。 |
| `--lang` | `en` 或 `zh` | 输出和每条提示的语言。 | 和 F14 设计 2.2 一样。 |
| `--data` | 文件夹 | 数据文件夹。 | 和 F14 设计 2.2 一样。 |
| `--help` | 开关 | 显示帮助，不运行 `menu suggest`。 | 无 |
| 设置 `recent_weeks` | 整数 | 这一周之前有几周的菜单计入（选择 1）。`menu suggest` 以 `context.settings.recent_weeks` 读取它。 | 0 到 52，没有这个键时是 2（3.2）。 |

`menu suggest` 按顺序执行这些步骤。`path` 是 `context.folder.menu_file(str(week))`。第 1 到 8 步是 F14 设计 2.2 的那些步骤，第 9 步是新的，第 10 到 14 步是 F14 的第 9 到 13 步，其中第 11 步有修改。每个发现错误的步骤都会让命令停下（选择 2）。

1. 它用 `week_from_argument(value, context.today)` 把 `WEEK` 的值变成周。结果是 `None` 时，它抛出 `UsageError(NOT_A_WEEK, None, week=value)`。
2. `read_catalog(context.folder)` 给出 `catalog` 和它的问题。问题里有错误时，`menu suggest` 对第一个错误给出 `stop_at_error(context, error)`。
3. 带 `--tag` 时，`catalog.find_tag(value)` 给出 `tag`。它给出 `None` 时，`menu suggest` 把 `UNKNOWN_TAG` 或 `NO_TAGS` 写到错误流，并给出 1。
4. `list_recipe_ids(context.folder)` 给出 `ids` 和它们的问题。问题里有错误时，`menu suggest` 用 `stop_at_error` 在第一个错误处停下。
5. `list_menu_weeks(context.folder)` 给出 `weeks` 和它们的问题。问题里有错误时，`menu suggest` 用 `stop_at_error` 在第一个错误处停下。`weeks` 里没有这一周时，它把带 `week=str(week)` 的 `NO_MENU` 写到错误流，并给出 1。
6. `read_week_menu(context.folder, week, context.settings, frozenset(ids))` 给出 `menu` 和它的问题。问题里有错误时，`menu suggest` 用 `stop_at_error` 在第一个错误处停下。
7. 空餐是 `menu` 里没有菜的格子，其余的是保留的餐。没有空餐时，`menu suggest` 把 `NO_EMPTY_MEAL` 和 `SWAP_HINT` 写到输出流，并给出 0。
8. `read_file_text(context.folder, path)` 给出文字。它给出 `Problem` 时，`menu suggest` 给出 `stop_at_error(context, problem)`。它把每个 CR LF 变成 LF，找到每个空餐的位置。某个空餐没有位置时，它把 `CANNOT_FILL` 的三行写到错误流，并给出 1。
9. 它按选择 1 找出计入的周。对其中 `weeks` 里有的每一周，从最早的到最晚的，`read_week_menu(context.folder, earlier, context.settings, frozenset(ids))` 给出它的菜单和问题（F06 设计 2.9）。问题里有错误时，`menu suggest` 用 `stop_at_error` 在第一个错误处停下。`weeks` 里没有计入的周时，这一步什么都不读。
10. 对 `ids` 里 `menu` 的菜都没写到的每个 ID，按 `ids` 的顺序，`read_recipe(context.folder, catalog, recipe_id)` 给出菜谱和它的问题。问题里有错误时，`menu suggest` 用 `stop_at_error` 在第一个错误处停下。
11. 它把候选分成别的菜谱和各组避开的菜谱（选择 3 和 6），按选择 5 抽出 `chosen`，再按顺序把菜谱分给各个空餐。
12. 没有一餐得到菜时，它把下面的输出写到输出流，并给出 0。它不写文件。
13. 它按 F14 设计 2.2 的规则拼出新文字，并检查它。检查不通过时，它把 `CANNOT_FILL` 的三行写到错误流，并给出 1。
14. 它调用一次 `replace_file(context.folder, path, new_text)`。结果是 `FAILED` 时，它把失败时的三行写到错误流，并给出 1。结果是 `CREATED` 时，它把下面的输出写到输出流，并给出 0。

第 2、4 和 10 步的警告不改变任何东西。第 9 步的菜单不给出警告，因为 `read_week_menu` 的每个问题都是错误。

- 返回值：退出码，以及写在相应流上的输出：

| 退出码 | 何时 | 流 |
| --- | --- | --- |
| 0 | `replace_file` 给出 `CREATED`，或者没有一餐得到菜，或者这一周没有空餐。 | 输出流：下面的各行。 |
| 1 | 标签未知、这一周没有菜单文件、某个文件有错误（计入周的菜单也算）、`menu suggest` 无法填写这个文件，或者 `replace_file` 给出 `FAILED`。 | 错误流：F14 设计 2.2 的那些行。输出流上什么也没有。 |
| 2 | `WEEK` 的值不是周。 | 错误流：`cli` 写出的 `NOT_A_WEEK`，不带下一行。输出流上什么也没有。 |

输出是下面这些行，每行以换行结束。`empty`、`filled` 和 `kept` 分别是空餐、得到菜的空餐和保留的餐的个数，和 F14 设计 2.2 一样。`left_out` 是避开的菜谱的个数，`after_all` 是用了至少一个避开菜谱的餐数（选择 7）。

| 情况 | 各行，按顺序 |
| --- | --- |
| `filled` 等于 `empty`，`kept` 是 0 | 1. `FILLED`，带 `--tag` 时是 `FILLED_WITH_TAG`。2. `left_out` 大于 0 时，避开的那一行。3. `after_all` 大于 0 时，还是用了的那一行。然后是 `NO_TWICE`、`RUN_SHOW` 和 `SWAP_HINT`。 |
| `filled` 等于 `empty`，`kept` 大于 0 | 1. `WITH_KEPT`，带上一种情况的那一行和 `KEPT`。2. 适用时，避开的那一行和还是用了的那一行。然后是 `RUN_SHOW`。 |
| `filled` 小于 `empty`，`kept` 是 0 | 1. `FILLED_SOME`，带 `--tag` 时是 `FILLED_SOME_WITH_TAG`。2. 适用时，避开的那一行和还是用了的那一行。然后是 F14 的原因：`STAY_EMPTY` 或 `TOO_FEW`，带 `--tag` 时各用带标签的写法。 |
| `filled` 小于 `empty`，`kept` 大于 0 | 1. `WITH_KEPT`，带上一种情况的那一行和 `KEPT`。2. 适用时，避开的那一行和还是用了的那一行。然后是原因，同上。 |
| 这一周没有空餐（第 7 步） | 1. `NO_EMPTY_MEAL`。2. `SWAP_HINT`。 |

第一行、`KEPT`、各种原因和其他各行都是 F14 设计 2.2 的那些，值也按它的规定。避开的那一行和还是用了的那一行按下表选择。一周的提示用 `week`，多周的提示用 `weeks`。

| 行 | 一周，不带 `--tag` | 多周，不带 `--tag` | 一周，带 `--tag` | 多周，带 `--tag` | `count` |
| --- | --- | --- | --- | --- | --- |
| 避开的那一行 | `LEFT_OUT` | `LEFT_OUT_OF_WEEKS` | `LEFT_OUT_WITH_TAG` | `LEFT_OUT_OF_WEEKS_WITH_TAG` | `left_out` |
| 还是用了的那一行 | `AFTER_ALL` | `AFTER_ALL_OF_WEEKS` | `AFTER_ALL_WITH_TAG` | `AFTER_ALL_OF_WEEKS_WITH_TAG` | `after_all` |

`menu suggest` 的新提示如下。每条都是 `Plural`（F02 设计 2.4），按它的 `count` 选择。“多个”的写法用于 1 以外的每个计数，两种写法的中文相同。F14 设计 2.2 的提示保持不变。

| 名称 | 英文 | 中文 |
| --- | --- | --- |
| `LEFT_OUT`，一个 | `Left out the {count} recipe of the menu of {week}.` | `避开了 {week} 菜单里的 {count} 个菜谱。` |
| `LEFT_OUT`，多个 | `Left out the {count} recipes of the menu of {week}.` | `避开了 {week} 菜单里的 {count} 个菜谱。` |
| `LEFT_OUT_OF_WEEKS`，一个 | `Left out the {count} recipe of the menus of {weeks}.` | `避开了 {weeks} 菜单里的 {count} 个菜谱。` |
| `LEFT_OUT_OF_WEEKS`，多个 | `Left out the {count} recipes of the menus of {weeks}.` | `避开了 {weeks} 菜单里的 {count} 个菜谱。` |
| `LEFT_OUT_WITH_TAG`，一个 | `Left out the {count} recipe of the menu of {week} that has the tag "{tag}".` | `避开了 {week} 菜单里带有标签“{tag}”的 {count} 个菜谱。` |
| `LEFT_OUT_WITH_TAG`，多个 | `Left out the {count} recipes of the menu of {week} that have the tag "{tag}".` | `避开了 {week} 菜单里带有标签“{tag}”的 {count} 个菜谱。` |
| `LEFT_OUT_OF_WEEKS_WITH_TAG`，一个 | `Left out the {count} recipe of the menus of {weeks} that has the tag "{tag}".` | `避开了 {weeks} 菜单里带有标签“{tag}”的 {count} 个菜谱。` |
| `LEFT_OUT_OF_WEEKS_WITH_TAG`，多个 | `Left out the {count} recipes of the menus of {weeks} that have the tag "{tag}".` | `避开了 {weeks} 菜单里带有标签“{tag}”的 {count} 个菜谱。` |
| `AFTER_ALL`，一个 | `{count} meal got a recipe of {week} after all, because no other recipe was left.` | `有 {count} 餐还是用了 {week} 的菜谱，因为没有别的菜谱可选了。` |
| `AFTER_ALL`，多个 | `{count} meals got a recipe of {week} after all, because no other recipe was left.` | `有 {count} 餐还是用了 {week} 的菜谱，因为没有别的菜谱可选了。` |
| `AFTER_ALL_OF_WEEKS`，一个 | `{count} meal got a recipe of the menus of {weeks} after all, because no other recipe was left.` | `有 {count} 餐还是用了 {weeks} 菜单里的菜谱，因为没有别的菜谱可选了。` |
| `AFTER_ALL_OF_WEEKS`，多个 | `{count} meals got a recipe of the menus of {weeks} after all, because no other recipe was left.` | `有 {count} 餐还是用了 {weeks} 菜单里的菜谱，因为没有别的菜谱可选了。` |
| `AFTER_ALL_WITH_TAG`，一个 | `{count} meal got a recipe of {week} after all, because no other recipe with the tag "{tag}" was left.` | `有 {count} 餐还是用了 {week} 的菜谱，因为没有别的带有标签“{tag}”的菜谱可选了。` |
| `AFTER_ALL_WITH_TAG`，多个 | `{count} meals got a recipe of {week} after all, because no other recipe with the tag "{tag}" was left.` | `有 {count} 餐还是用了 {week} 的菜谱，因为没有别的带有标签“{tag}”的菜谱可选了。` |
| `AFTER_ALL_OF_WEEKS_WITH_TAG`，一个 | `{count} meal got a recipe of the menus of {weeks} after all, because no other recipe with the tag "{tag}" was left.` | `有 {count} 餐还是用了 {weeks} 菜单里的菜谱，因为没有别的带有标签“{tag}”的菜谱可选了。` |
| `AFTER_ALL_OF_WEEKS_WITH_TAG`，多个 | `{count} meals got a recipe of the menus of {weeks} after all, because no other recipe with the tag "{tag}" was left.` | `有 {count} 餐还是用了 {weeks} 菜单里的菜谱，因为没有别的带有标签“{tag}”的菜谱可选了。` |

占位符的值如下：

| 占位符 | 值 |
| --- | --- |
| `count` | 在避开的那一行里是 `left_out`，在还是用了的那一行里是 `after_all`。 |
| `week` | 这一行写出的那一周的 `str(week)`，比如 `2026-W47`。 |
| `weeks` | 这一行写出的各周的 `str(week)` 的 `and_list`，按时间顺序，比如 `2026-W48 and 2026-W49` 和 `2026-W48 和 2026-W49`。 |
| `tag` | `find_tag` 给出的标签的名称，作为它的 `BiText`，所以每种语言显示它自己的名称，和 F14 设计 2.2 一样。 |

用这些提示，就得出 F17 原型里的各行，比如 `Left out the 28 recipes of the menus of 2026-W48 and 2026-W49.`、`2 meals got a recipe of 2026-W48 after all, because no other recipe was left.`、`避开了 2026-W48 和 2026-W49 菜单里的 28 个菜谱。` 和 `有 2 餐还是用了 2026-W48 的菜谱，因为没有别的菜谱可选了。`。

错误：

F14 设计 2.2 的错误保持不变。和设置里的每个错误一样，`cli` 在运行 `menu suggest` 之前报告 `recent_weeks` 的错误值。

| 错误 | 何时发生 |
| --- | --- |
| 退出码 1，错误流上是 `stop_at_error` 的三行，比如 `menus\2026-W47.toml, Monday dinner`、`  Unknown recipe "tomato-eggs".` 和 `RUN_CHECK` | 某个计入周的菜单有错误（第 9 步，选择 2）。没有文件被改动。 |
| 退出码 1，错误流上是设置的第一个错误和 `RUN_CHECK`，比如 `settings.toml, recent_weeks` 和 `  "recent_weeks" must be a whole number from 0 to 52, such as 2, or 0 to leave out no week.` | 设置有错误，比如 `recent_weeks` 的值不对（3.2）。因为 `menu suggest` 有 `FolderUse.READ`，`cli` 在 F05 设计 2.10 的第 9 步检查它们。 |

- 副作用：F14 设计 2.2 的那些副作用，再加一项读取。第 8 步之后，`menu suggest` 对 `weeks` 里有的每个计入周，从最早的到最晚的，通过 `read_week_menu` 把它的菜单文件读一次。它从不写这些文件。其中一个有错误时，它不再读任何东西。它既不读 `pantry.toml`、不计入的周的菜单，也不读这一周已经有的菜谱。
- 性能指标：无

示例：

在这个示例里，`folder` 是示例数据文件夹 `tests/data/example/` 的一份新副本上的 `DataFolder`，副本的 `menus/2026-W47.toml` 写到了它 7 个菜谱中的 6 个；`home` 是它外面的一个空的临时文件夹。每次运行都给 `main` 一个新的 `Random(5)`，所以在新的 `Random(5)` 上做相同的调用，就得到一次运行选中的菜谱（选择 5）。第一次运行是 v0.3-S05：唯一的别的菜谱 `red-braised-pork` 填进周一午餐，6 个避开的菜谱填进接下来的 6 餐。`recent_weeks = 0` 时，同一周得到 F14 的抽选和输出。设置的错误值让运行在 `cli` 里停下，2026-W47 菜单里的错误让它在第 9 步停下。两者都不改动这一周的文件。

```python
import io
from datetime import date
from pathlib import Path
from random import Random

from recipe_menu.cli import main
from recipe_menu.recipes import list_recipe_ids


def run(*argv: str) -> tuple[int, list[str], list[str]]:
    out, err = io.StringIO(), io.StringIO()
    code = main(
        [*argv, "--data", str(folder.root)],
        environ={},
        home=home,
        today=date(2026, 11, 10),
        stdout=out,
        stderr=err,
        random=Random(5),
    )
    return code, out.getvalue().splitlines(), err.getvalue().splitlines()


def meal_lines() -> list[str]:
    text = week48.read_text(encoding="utf-8")
    return [line for line in text.splitlines() if line.startswith(("lunch =", "dinner ="))]


week47 = folder.menu_file("2026-W47")
week48 = folder.menu_file("2026-W48")
before = week47.read_bytes()
assert run("menu", "new", "2026-W48")[0] == 0
empty = week48.read_text(encoding="utf-8")
names = ["lunch", "dinner"] * 7
stay = [f"{name} = []" for name in names[7:]]

assert run("menu", "suggest", "2026-W48") == (
    0,
    [
        "Filled 7 of 14 empty meals of 2026-W48.",
        "Left out the 6 recipes of the menu of 2026-W47.",
        "6 meals got a recipe of 2026-W47 after all, because no other recipe was left.",
        "7 meals stay empty: no other recipe is left.",
    ],
    [],
)
replay = Random(5)
picks = replay.sample(["red-braised-pork"], 1)
left_out = ["choy-sum", "cola-wings", "mapo-tofu", "rice", "tomato-egg", "tomato-egg-noodles"]
picks += replay.sample(left_out, 6)
filled = [f'{name} = ["{pick}"]' for name, pick in zip(names[:7], picks, strict=True)]
assert meal_lines() == filled + stay
assert week47.read_bytes() == before

week48.write_text(empty, encoding="utf-8")
settings = folder.settings.read_text(encoding="utf-8")
folder.settings.write_text(settings + "recent_weeks = 0\n", encoding="utf-8")
assert run("menu", "suggest", "2026-W48") == (
    0,
    ["Filled 7 of 14 empty meals of 2026-W48.", "7 meals stay empty: no other recipe is left."],
    [],
)
ids, _ = list_recipe_ids(folder)
picks = Random(5).sample(ids, 7)
filled = [f'{name} = ["{pick}"]' for name, pick in zip(names[:7], picks, strict=True)]
assert meal_lines() == filled + stay

week48.write_text(empty, encoding="utf-8")
saved = week48.read_bytes()
folder.settings.write_text(settings + "recent_weeks = -1\n", encoding="utf-8")
wrong = '"recent_weeks" must be a whole number from 0 to 52, such as 2, or 0 to leave out no week.'
run_check = 'Run "recipe-menu check" to see every problem.'
assert run("menu", "suggest", "2026-W48") == (
    1,
    [],
    ["settings.toml, recent_weeks", f"  {wrong}", run_check],
)
assert week48.read_bytes() == saved

folder.settings.write_text(settings, encoding="utf-8")
mistake = week47.read_text(encoding="utf-8").replace('["tomato-egg", ', '["tomato-eggs", ')
week47.write_text(mistake, encoding="utf-8")
relative = Path("menus", "2026-W47.toml")
assert run("menu", "suggest", "2026-W48") == (
    1,
    [],
    [f"{relative}, Monday dinner", '  Unknown recipe "tomato-eggs".', run_check],
)
assert week48.read_bytes() == saved
```

## 3. 对已有接口的修改

F17 修改两个已验收的接口。`[docs]` PR #163（合入为 9c39723）的需求变更批准了它们：[需求 4](../../requirements.zh-CN.md#4-功能点) 里 F17 那一行，以及需求修改记录的 3.1 版，Troy 于 2026-12-09 批准。F01 到 F16 导出的名称，没有一个调用会失效。

1. `suggest`：`recipe-menu menu suggest` 读计入周的菜单，避开它们的菜谱，最后还是可能取用，并写出新的各行（2.1）。它的用法、选项、退出码，以及什么都没避开时的每种输出，都保持 F14 设计 2.2 的样子。`MENU_SUGGEST_COMMAND` 保持它的字段，所以 `COMMANDS` 和帮助都不变。F14 设计的选择 3 和它 2.2 的副作用说 `menu suggest` 不读别的菜单。F17 之后，由 2.1 给出规则，已批准的 F14 设计保留它的文字和示例。有了 F17，它 2.2 的示例在为 2026-W48 运行的那一步不再成立，因为这一步现在会避开 2026-W47 的 6 个菜谱。它 2.1 和 3.2 的示例从 F15 和 F16 起就已经在 main 上不成立，分别在帮助的 22 行和 `UNKNOWN_KEY` 的四个键处。以后的 `[docs]` PR 可以更新这三个示例，就像 F16 的审查对 F05 设计 2.3 的示例提出的那样。
2. `settings`：`Settings` 增加字段 `recent_weeks`（3.1），`read_settings` 读取键 `recent_weeks`（3.2）。两个设置现在要六个字段都相等才相等。新字段放在最后，带默认值，所以按位置给出最多五个值的每个调用，含义都不变。这个键以前给出 `UNKNOWN_KEY`，现在设置的 `UNKNOWN_KEY` 的文字列出六个键。

这些修改在设计之外跟进：

- 键 `recent_weeks` 和字段 `Settings.recent_weeks` 超出了架构现在写法里的三处文字。第一处是 [架构 5.1](../../architecture.zh-CN.md#51-数据文件)。它的第一句说每个文件的键就是 `docs/prototypes/example-data.md` 里的那些，而那里没有 `recent_weeks`（B 点）；它 `settings.toml` 那一行写的是 `language`、`meals` 和 `servings`，唯一的补充是 F14 的菜数和 F16 的编辑器。第二处是 [5.2](../../architecture.zh-CN.md#52-值) 里 `Settings` 那一行，它写的字段到 F16 的 `editor` 为止。第三处是 [3](../../architecture.zh-CN.md#3-模块) 里 `settings` 那一行，它说 F14 和 F16 在 v0.2 里加入各自的设置。按 F 点，架构师把 `recent_weeks`（0 到 52 之间的整数，没有这个键时是 2，由 `settings` 读取，由 `menu suggest` 使用）记进这三处文字。这在一个 `[docs] Change the architecture` PR 里完成，Troy 和这份设计一起批准它，排在 F17 的 mock PR 之前。
- F17 验收时，产品经理修改 `docs/prototypes/F14-suggest.run.toml`，让它的数据文件夹里没有 `menus\2026-W47.toml`，这是 F14 原型的说法。否则 F14 原型的真实运行会避开 2026-W47 的 6 个菜谱，打印出不同的各行。
- 测试经理在 v0.3 的发布测试之前修改 v0.2-S01 到 v0.2-S04 和 v0.2-S06 以及它们的版本测试，让它们从没有 `menus\2026-W47.toml` 的 suggest 文件夹开始，这是 v0.3 测试计划的说法。它们的检查步骤这时要求 `40 recipes`。测试经理还用这份设计的措辞，更新“Where the plan waits for the designs”里 F17 的各点。

这些已验收功能的测试要修改，第 2 节说明在哪个 PR 里修改。这份清单来自阅读测试代码。在第 1 轮审查中，整套测试在架构师的 F17 模型上失败的正好是这 20 个测试（第 4 节）。测试经理在测试计划里确认这份清单。

- F16-T03 把 `Settings` 的字段名称和五个名称比较。mock 加上第六个。
- 两个 F16-T04 测试（问题顺序的那个和设计示例的那个）把设置的 `UNKNOWN_KEY` 的文字，和 `tests/f16_texts.py` 里 `unknown_key_of_five` 的五个键比较。`read_settings` 认识 `recent_weeks` 之后，这段文字列出六个键。
- 这些 F14 测试在示例数据文件夹的副本里为紧跟 2026-W47 的一周运行 `menu suggest`，或者在 2026-W51 和 2026-W52 有菜单的文件夹里为 2026-W53 运行它：F14-T01、F14-T02、F14-T03、F14-T04、F14-T05、F14-T06、F14-T08、F14-T11、F14-T14、F14-T16、F14-T17、F14-T19 的 r7 这一例、F14-T28、F14-T31、F14-T32、F14-T33 和 F14-T34。有了 F17，这些运行会避开那些菜单里的菜谱，所以它们的抽选、输出或读的文件都不同了。其中四个这时会在 `menus\2026-W47.toml` 的错误处停下。F14-T01 和 F14-T02 用只写了晚餐的设置读它，这会为它的周六午餐给出 `UNKNOWN_MEAL`。F14-T19 的 r7 这一例清空了 `recipes/`，这会在它的周一晚餐给出 `UNKNOWN_RECIPE`，即 `Unknown recipe "tomato-egg".`。F14-T33 的某些种子给出只写了早餐的设置，这会先给出餐次为 `dinner` 的 `UNKNOWN_MEAL`。只要文件夹里所填那一周之前的两周都没有菜单，比如没有 `menus/2026-W47.toml`，它们每个都能有没有 F17 都成立。

这些测试仍然成立。F05-T10 和 F05-T11 只检查 `UNKNOWN_KEY` 的键以 `language`、`meals` 和 `servings` 开头，F14-T23 只检查第四个键是 `dishes`。构建 `Settings` 的测试最多给出五个值，所以每次比较的两边，`recent_weeks` 都是默认值。其他 F14 测试填写之前两周没有菜单的周，或者在第 9 步之前就停下，比如没有空餐的周的 F14-T09。没有测试写键 `recent_weeks`。`init` 和 `menu new` 写出的文件和以前一样，所以 v0.1-S01、v0.1-S02 和 v0.1-S13 仍然成立。

F17 按这些接口的设计使用它们，不修改其中任何一个：

- F02 的 `BiText`、`Message`、`Plural` 和 `and_list`。
- F03 和 F04 构建的 `datafile` 的 `DataFolder`、`Problem`、`Report`、`read_toml` 和 `report_unknown_keys`。
- F04 的 `list_recipe_ids` 和 `read_recipe`。
- `app` 里 F05 的 `first_error` 和 `stop_at_error`。
- `menus` 里 F06 的 `IsoWeek`（及其 `of` 和 `dates`）、`list_menu_weeks` 和 `read_week_menu`，以及 F11 的 `NO_MENU`。
- F14 的 `MENU_SUGGEST_COMMAND`、`Context.random`、`read_file_text`、`parse_toml`，以及 2.1 保留的 F14 设计 2.2 的规则。

### 3.1 `Settings.recent_weeks`

- 模块：settings
- 功能：一周之前有几周的菜单要由 `menu suggest` 避开，默认是 2（[需求 4](../../requirements.zh-CN.md#4-功能点)）。`read_settings` 从键 `recent_weeks` 填入它（3.2），`menu suggest` 读取它（选择 1）。

签名：

```python
@dataclass(frozen=True, slots=True)
class Settings:
    language: Lang | None = None
    meals: tuple[Meal, ...] = (Meal.LUNCH, Meal.DINNER)
    servings: int = 2
    dishes: tuple[int, int, int] = (1, 1, 1)
    editor: tuple[str, ...] = ("notepad",)
    recent_weeks: int = 2

    def dishes_for(self, meal: Meal) -> int: ...
```

参数：

| 名称 | 类型 | 含义 | 约束 |
| --- | --- | --- | --- |
| `recent_weeks` | `int` | `menu suggest` 所填那一周紧挨着的前几周里，有几周的菜单计入。0 表示不避开任何一周。 | 0 到 52 之间的整数。不能是 `bool`。 |

其他字段保持它们的含义和约束（F05 设计 2.2、F14 设计 3.1、F16 设计 3.1）。

- 返回值：一个 `Settings`。两个设置的六个字段都相等时才相等，`Settings` 可以求哈希。`Settings()` 以及 F01 到 F16 的每个调用，`recent_weeks` 都保持 2。

错误：

F05 设计 2.2、F14 设计 3.1 和 F16 设计 3.1 的错误保持不变，`recent_weeks` 带来这些错误：

| 错误 | 何时发生 |
| --- | --- |
| `TypeError` | `recent_weeks` 不是 `int`，或者是 `bool`。 |
| `ValueError` | `recent_weeks` 小于 0 或大于 52。 |

- 副作用：无
- 性能指标：无

示例：

```python
from recipe_menu.lang import Lang
from recipe_menu.settings import Meal, Settings

defaults = Settings()
assert defaults.recent_weeks == 2
assert Settings(recent_weeks=0).recent_weeks == 0
assert Settings(recent_weeks=52) != defaults
whole = Settings(Lang.EN, (Meal.LUNCH, Meal.DINNER), 2, (1, 1, 1), ("notepad",), 2)
assert whole == Settings(Lang.EN)
assert hash(whole) == hash(Settings(Lang.EN))

Settings(recent_weeks=-1)  # raises ValueError
Settings(recent_weeks=53)  # raises ValueError
Settings(recent_weeks=True)  # raises TypeError
Settings(recent_weeks=2.0)  # raises TypeError
Settings(recent_weeks="2")  # raises TypeError
```

### 3.2 `read_settings`：键 `recent_weeks`

- 模块：settings
- 功能：把 `settings.toml` 里可选的键 `recent_weeks` 读进 `Settings.recent_weeks`，并和其他键一样报告它的问题和位置（F05 设计 2.3，选择 4）。`cli` 和 `check` 和以前一样调用 `read_settings`。

签名：

```python
def read_settings(folder: DataFolder) -> tuple[Settings | None, tuple[Problem, ...]]: ...
```

参数：

| 名称 | 类型 | 含义 | 约束 |
| --- | --- | --- | --- |
| `folder` | `DataFolder` | 数据文件夹。 | 无 |

- 返回值：F05 设计 2.3、F14 设计 3.2 和 F16 设计 3.2 的 `(settings, problems)` 这一对，加上下面这些内容。
  - 文件可以有键 `recent_weeks`，它是 0 到 52 之间的整数，比如 `recent_weeks = 3`。没有这个键时，`settings.recent_weeks` 是 2。
  - 文件顶层的键是 `language`、`meals`、`servings`、`dishes`、`editor` 和 `recent_weeks`，按这个顺序。所以 `UNKNOWN_KEY` 用它多个键时的写法，列出“language, meals, servings, dishes, editor, and recent_weeks”和“language、meals、servings、dishes、editor 和 recent_weeks”。

新问题的位置如下：

| 位置 | 英文 | 中文 |
| --- | --- | --- |
| `recent_weeks` | `recent_weeks` | `避开的周数` |

`read_settings` 对 `recent_weeks` 做这项检查。没有这个键不算问题。

| 部分 | 检查 | 问题 | 位置 | 种类 |
| --- | --- | --- | --- | --- |
| `recent_weeks` | 值不是 0 到 52 之间的 `int`，或者是 `bool`，比如 `-1`、`53`、`2.5`、`"2"` 或 `true`。 | `RECENT_WEEKS_NOT_0_TO_52` | `recent_weeks` | 错误 |

`recent_weeks` 的问题排在 `editor` 的问题之后、文件顶层的未知键之前。

`settings` 的新提示如下。`RECENT_WEEKS_NOT_0_TO_52` 不显示数字，所以几千位的值也不会碰到 F02 的限制。

| 名称 | 英文 | 中文 |
| --- | --- | --- |
| `RECENT_WEEKS` | `recent_weeks` | `避开的周数` |
| `RECENT_WEEKS_NOT_0_TO_52` | `"recent_weeks" must be a whole number from 0 to 52, such as 2, or 0 to leave out no week.` | `“recent_weeks”必须是 0 到 52 之间的整数，比如 2；写 0 就不避开任何一周。` |

错误：无。`read_settings` 遇到坏数据从不抛异常。

- 副作用：和以前一样，通过 `read_toml` 读取 `settings.toml`。它不写任何东西。
- 性能指标：无

示例：

在这个示例里，`folder` 是示例数据文件夹 `tests/data/example/` 的一份新副本上的 `DataFolder`。

```python
from recipe_menu.lang import BiText, Lang
from recipe_menu.settings import Settings, read_settings


def settings_of(*lines: str) -> tuple[Settings | None, list[str]]:
    folder.settings.write_text("".join(f"{line}\n" for line in lines), encoding="utf-8")
    settings, problems = read_settings(folder)
    return settings, [problem.text(Lang.EN) for problem in problems]


assert settings_of("recent_weeks = 3") == (Settings(recent_weeks=3), [])
assert settings_of("recent_weeks = 0") == (Settings(recent_weeks=0), [])
assert settings_of("recent_weeks = 52") == (Settings(recent_weeks=52), [])

wrong = '"recent_weeks" must be a whole number from 0 to 52, such as 2, or 0 to leave out no week.'
for value in ("-1", "53", "2.5", '"2"', "true", "[2]"):
    assert settings_of(f"recent_weeks = {value}") == (None, [wrong])

keys = "language, meals, servings, dishes, editor, and recent_weeks"
settings, texts = settings_of("editor = 1", "recent_weeks = 99", "colour = 1")
assert settings is None
assert texts[1:] == [wrong, f'Unknown key "colour". The keys are {keys}.']

folder.settings.write_text("recent_weeks = 99\ncolour = 1\n", encoding="utf-8")
_, problems = read_settings(folder)
assert [problem.place for problem in problems] == [BiText("recent_weeks", "避开的周数"), None]
wrong_zh = "“recent_weeks”必须是 0 到 52 之间的整数，比如 2；写 0 就不避开任何一周。"
assert problems[0].text(Lang.ZH) == wrong_zh
keys_zh = "未知键“colour”。可用的键：language、meals、servings、dishes、editor 和 recent_weeks。"
assert problems[1].text(Lang.ZH) == keys_zh
```

## 4. 架构师审查

| 项目 | 结果 | 备注 |
| --- | --- | --- |
| 符合模块划分和数据模型 | 通过 | 模块划分是符合的。F17 只修改 `suggest` 和 `settings`。`suggest` 只引用 `app`、`lang`、`text`、`datafile`、`catalog`、`recipes`、`settings` 和 `menus`，它们都在架构 3 里它的那一行中；它用标准模块 `datetime.timedelta` 找出之前的周（ADR-0001）。所以 `menus`、`app`、`cli` 和 `datafile` 保持原样，架构 4 不增加箭头。`suggest` 只通过 `read_week_menu` 读计入周的菜单，这是架构 5.1 给 `menus/<week>.toml` 的读取函数；它仍然只通过 `replace_file` 写这一周的文件。`Settings.recent_weeks` 是带默认值的 `int`，是带 `slots=True` 的冻结 dataclass 的最后一个字段，所以架构 8 对值的规则成立。键 `recent_weeks` 和字段 `Settings.recent_weeks` 超出了架构现在写法里的三处文字：5.1 的第一句和 `settings.toml` 那一行、5.2 的 `Settings` 那一行，以及 3 的 `settings` 那一行。0.2 版在第 3 节写明了这三处文字，在第 2 节和选择 4 里指向它们，并把它们的修改作为 F 点交给 Troy，附上推荐。这次修改在一个 `[docs] Change the architecture` PR 里完成，Troy 和这份设计一起批准它，排在 F17 的 mock PR 之前，和 troy-mode 需求 5.7 节的要求一样。所以第 1 轮的发现 1 已经解决。架构师还通读了架构的其余部分，查找别的偏离，没有找到。第 1 节成立，因为 F17 不写新的文件，速度限制也没有为 `menu suggest` 定目标。5.1 的 `menus/<week>.toml` 那一行、5.2 的 `Context` 和 `WeekMenu` 那两行、第 6 和 10 节、第 8 节的规则“只读需要的内容”，以及 ADR-0001 到 ADR-0004、ADR-0008 和 ADR-0011 也都成立。3 里 `suggest` 那一行写的是“由 F14 在 v0.2 构建”，它没有给出 F17 会违反的规则，就像 F11 加了 `NO_MENU` 之后，`menus` 那一行仍然写着“由 F06 构建”。 |
| 遵守错误处理和命名约定 | 通过 | 计入周的菜单里有错误时，`menu suggest` 通过 `first_error` 和 `stop_at_error` 在第一个错误处停下，写出 `RUN_CHECK`，以 1 退出，不写任何文件。架构 6 对 `check` 以外的每个命令都这样规定；`check` 用相同的读取函数和参数读同样的菜单，所以会报告同一个错误。用今天的设置读这些菜单也符合架构 6。`meals` 里已经不写的那一餐里的菜，现在就已经是 `check` 的错误，也是那一周 `menu show` 的错误；选择 2 和第一条风险说明了它对 `menu suggest` 的影响。`recent_weeks` 的值不对时，是 `read_settings` 在位置 `recent_weeks` 的一个 `Problem`。所以 `cli` 会因它让 `check` 和 `init` 以外的每个命令停下，和 `dishes`、`editor` 一样；`Settings` 也和它的其他字段一样抛出 `TypeError` 和 `ValueError`。命名符合架构 8。`recent_weeks` 是用 `_` 连接的两个小写英文单词。十条新提示都是各模块 `messages.py` 里的 UPPER_SNAKE 常量，计数用 `Plural`，周的列表来自 `and_list`。`RECENT_WEEKS_NOT_0_TO_52` 沿用 `DISHES_NOT_1_TO_10` 的写法，不显示数字。0.2 版没有改变这些规则；第 5 项的运行再次给出了在 2026-W47 菜单的错误处停下，以及 `recent_weeks = -1` 的错误。 |
| 不和已有接口重复 | 通过 | 周来自 `IsoWeek.of` 和 `IsoWeek.dates`，列表来自 `list_menu_weeks`，菜单来自 `read_week_menu`。候选菜谱来自 F14 的读取，复数和列表来自 `text`，停下来自 `stop_at_error`。F17 没有重新构建其中任何一个。没有导出的接口能给出某一周之前 `k` 周的那一周，所以 `suggest` 里的一次减法没有重复任何东西；F18 在 v0.3 里修改的 `menus` 也不受 F17 影响。十条提示都是新的。F 点不增加接口，因为它只修改架构的文字。 |
| 只依赖排序在前面的功能 | 通过 | F17 用到 F02 的 `text`、F03、F04、F13 和 F14 的 `datafile`、F04 的 `recipes`、F05 的 `app` 和 `settings`、F06 和 F11 的 `menus`，以及 F14 的 `suggest` 和 `Context.random`。它修改 F14 和 F16 的测试。这些功能都排在 F17 之前，并且都已在 main 上验收。F05 和 F14 是 F17 那一行的硬依赖，F06 是软依赖。F17 不用 F18 的任何东西。`datetime` 是标准模块（ADR-0001），所以 R16 没有要评审的。`docs/rules.md` 4.1 里没有由架构师执行的 Review 类 P 规则。 |
| 不在模块之间增加隐性耦合 | 通过 | 设计写明了 `suggest` 对其他模块的假设。`dates[0]` 是这一周的周一（F06 设计 2.1）。计入的周只有在 `list_menu_weeks` 给出它时才算。它的菜单用这一周本身的设置和菜谱列表来读，`read_week_menu` 的每个问题都是错误（F06 设计 2.9）。选择 5 给出了 `context.random` 的每一次调用，所以测试可以在新的 `Random(seed)` 上重现一次抽选；什么都没避开的运行，调用和 F14 完全一样。第 1 轮里，架构师在仓库之外的检出副本里，用 Windows 上的 Python 3.13.18 搭了第 2、3 节的模型。模型按选择 1 到 7 实现，所以它的运行检查的是设计的规则，而不是某个实现。第 2 轮在同一个模型上运行 0.2 版；这个模型和 main 的差别只在 F17 修改的 `suggest` 和 `settings` 的文件里。两个文件里的三个示例都成立：24 个断言和 5 个 `# raises`。在进程内运行时，模型给出了设计为 v0.3-S01 到 v0.3-S08、v0.3-S14 和 v0.3-S19 给出的各行，英文和中文都一样。它也给出了 v0.3 测试计划对 v0.3-S01 到 v0.3-S04 和 v0.3-S07 填好的各餐所期望的菜谱种类，并且把 2026-W52 和 2026-W53 算作 2027-W01 的计入周。第 2 轮的第一次运行在脚本自己对 v0.3-S07 里 `check` 报告的检查处失败：脚本找的是前面没有两个空格的 `settings.toml, recent_weeks` 这一行，而报告在它前面加了两个空格。加上这两个空格后，检查通过，`check` 以 1 退出并给出这个错误。 |
| 修改已实现的接口时走了变更流程 | 通过 | 这个 PR 只修改两个设计文件。F17 通过 #163（9c39723）的需求变更修改 F14 已验收的 `menu suggest`，以及 F05 的 `Settings` 和 `read_settings`；Troy 于 2026-12-09 以需求的 4.0 版批准了这次变更。新字段放在最后，带默认值，所以导出名称的调用都不会失效。架构的修改通过 F 点、在单独的 PR 里交给 Troy（第 1 项）。第 1 轮里，整套测试在模型上于 Windows 得到 708 个通过、20 个失败和 4 个取消选择，未修改的副本得到 728 个通过。这 20 个失败正好是第 3 节列出的测试：F16-T03、两个 F16-T04 测试，以及 17 个 F14 测试。运行 `menu suggest` 的 v0.2 版本测试里，在模型上失败的正好是 v0.2-S01 到 v0.2-S04 和 v0.2-S06，和第 3 节以及 v0.3 测试计划说的一样。v0.2-S05、v0.2-S07、v0.2-S08、v0.2-S15 和 v0.2-S16 都通过；`version-tests/test_v02_suggest.py` 的八个测试在未修改的副本上都通过。第 2 轮里，F05-T10、F05-T11、F14、F16-T03 和 F16-T04 的 63 个测试用例在模型上再次运行。失败的正好是第 3 节列出的 20 个测试，其余 43 个都通过，其中有第 3 节说仍然成立的 F05-T10、F05-T11、F14-T09 和 F14-T23。第 3 节现在写进了第 1 轮的备注 1 和 2：它写明了 F14-T19 的 r7 这一例和 F14-T33 在什么错误处停下，并说明已批准的 F14 设计保留它的示例，由以后的 `[docs]` PR 更新。 |
| 给 Troy 的摘要和设计说的一致，并列出了需要 Troy 决定的每一件事 | 通过 | 第 1 轮的发现 2 和 3 已经解决。任务说明里的摘要，和 `gh pr view` 给出的 PR #168 在 b0b3bfd 时顶部的那段相同。在那段说明上运行 troy-check 的摘要函数，全部通过：中文 875 个字符，英文 1,908 个，三部分顺序正确，每种语言六个编号项，每项都有推荐，没有内部编号。这六项依次是 A 到 F 点。每项都给出各自的做法（E 点和 F 点按模板的允许只给出一个提议），以及带理由的推荐。第 6 项请 Troy 和这份设计一起批准架构的修改（发现 2）。“对你有什么变化”的第二行现在用避开的那一行说明避开了什么，用还是用了的那一行说明哪些餐用了避开的菜谱（发现 3）。它还说明这些菜谱放在最后几餐（备注 4），E 点也列出了 `LEFT_OUT_OF_WEEKS` 一个菜谱时的写法（备注 3）。两条风险来自选择 2 和第 3 节。备注 5，不阻塞：“这些菜谱放在最后几餐”和选择 5 里的“后面的得到避开的菜谱”一样，在每个空餐都得到菜时是准确的。有餐仍是空的时，避开的菜谱进入的是得到菜的最后几餐，比如 v0.3-S05 里第 2 到第 7 餐得到它们，第 8 到第 14 餐仍是空的。选择 5 的规则和 2.1 的示例准确地给出了这个顺序，所以这两处简短的说法可以保留。 |

| 轮次 | 问题 | 解决方式 |
| --- | --- | --- |
| 1 | 三个阻塞的发现。架构师对照需求、troy-mode 需求的 5.7 节、架构 1、3 到 6、8 和 10、ADR-0003、F05、F06、F14 和 F16 的设计、F14 和 F17 的原型、v0.3 测试计划及其中 F17 的各点、main 上 `suggest` 和 `settings` 的代码，以及摘要，检查了 9 个选择、第 2、3 节和 A 到 E 点。发现 1（第 1 项）：键 `recent_weeks` 和字段 `Settings.recent_weeks` 超出了架构 3、5.1 和 5.2 现在的写法，而第 3 节把记录它们当作后续工作，而不是由 Troy 批准的修改。发现 2（第 7 项）：摘要没有列出这一点。发现 3（第 7 项）：“对你有什么变化”在说还是用了的那一行时，引用的是避开的那一行。两个文件有同样的 9 个标题和 17 个表格，96 行表格的单元格数相同，还有 6 个代码块，每个都和镜像相同，没有控制字符、不可见字符或模板标记。`ruff format --check` 在仓库根目录通过；CI 在那里运行它，并读取这两个文件。第 5、6 项给出了在模型上的各次运行。没有运行的：需要提交才能运行的 `troy-check pr`，它在 CI 上于 87f6cfc 通过；Linux 上的模型；以及在 PT01 文件夹上的 v0.3-S17，它避开的 126 个菜谱可以从 `version-tests/pt01_folder.py` 写出的菜单推出。备注 1 到 4 都不阻塞。 | 要求修改。对于发现 1，接口设计师在第 3 节写明这个键超出了哪三处现有文字：架构 5.1 的第一句和 `settings.toml` 那一行、5.2 的 `Settings` 那一行，以及 3 的 `settings` 那一行。这替换掉“就像以前的版本写进 `dishes` 和 `editor` 一样”。它加上 F 点，把这次修改交给 Troy，并给出推荐：架构师把 `recent_weeks`（0 到 52 之间的整数，没有这个键时是 2，由 `settings` 读取、由 `menu suggest` 使用）记进这三处。这在一个 `[docs] Change the architecture` PR 里完成，Troy 和这份设计一起批准它，排在 F17 的 mock PR 之前。需求要求有一项设置，所以这一点不需要第二种做法，也可以把修改需求写成另一种做法。在 A 点的做法 2 下，这几行写的是 `leave_out_weeks`。对于发现 2，摘要在两种语言里都加上这一项，用平实的话，每种语言不超过 2,000 个字符。英文部分还剩 190 个字符，所以可能要缩短另一项。对于发现 3，“对你有什么变化”的第二行在两种语言里都说明：输出会写出避开了什么，比如 `Left out the 6 recipes of the menu of 2026-W47.`。当有餐最后还是用了避开的菜谱时，输出还会数出它们，比如 `6 meals got a recipe of 2026-W47 after all, because no other recipe was left.`。备注 1 和 2 可以写进第 3 节，或者交给测试经理做 F17 测试计划的任务说明。备注 3 和 4 可以写进 E 点和摘要，也可以不写。第 2 轮检查修订。 |
| 2 | 没有阻塞的发现。架构师对照第 1 轮的三个发现和四条备注，检查了 0.2 版的第 2 节、选择 4、E 点和 F 点、第 3 节，以及 b0b3bfd 时的摘要。架构师还再次通读了架构的其余部分，查找别的偏离（第 1 项）。在工作区上，troy-check 的函数得出：两个文件的文件头一致，都是 0.2 版；标题都是 9 个，表格都是 17 个；98 行表格的单元格数相同；6 个代码块，每个都和镜像相同；没有模板标记，也没有控制字符或不可见字符。`ruff format --check` 和 `ruff check` 在仓库根目录通过；CI 在那里运行它们，并读取这两个文件。在 b0b3bfd 上，CI 的 troy-mode checks、troy-mode code checks、Project rules 和 P02 code checks on Windows 都通过了。第 5、6 项给出了在模型上的各次运行。没有运行的：工作区上的 `troy-check pr`，因为它需要提交；模型上的整套测试，它在第 1 轮运行过；Linux 上的模型；以及在 PT01 文件夹上的 v0.3-S17。备注 6，不阻塞：中文镜像第 3 节里 17 个 F14 测试那一条的最后一句是“它们每个都能有没有 F17 都成立”，写成“有没有 F17，它们每个都成立”才和英文的意思一样。英文是事实来源，所以备注 6 不阻塞，第 7 项的备注 5 也不阻塞。 | 批准。由 Troy 决定 A 到 F 点。后续工作 #168.1 到 #168.6 仍然留给各自以后的 PR，备注 6 是新增的一项，交给接口设计师。 |

## 5. 修改记录

| 版本 | 日期 | 修改 |
| --- | --- | --- |
| 0.1 | 2026-12-10 | 初稿。 |
| 0.2 | 2026-12-10 | 按架构师第 1 轮审查修订。第 3 节写明键 `recent_weeks` 超出了架构里的哪三处文字，新加的 F 点把它们的修改交给 Troy 决定，选择 4 和第 2 节都指向它（发现 1）。E 点列出 `LEFT_OUT_OF_WEEKS` 一个菜谱时的写法（备注 3）。第 3 节写明 F14-T19 和 F14-T33 在什么错误处停下（备注 1），说明已批准的 F14 设计保留它的示例（备注 2），并记下架构师的模型确认了那 20 个会失效的测试。 |
| 1.0 | 2026-12-10 | Troy 批准。 |
