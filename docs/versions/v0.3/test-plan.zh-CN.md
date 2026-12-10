---
troy-doc: "v0.3-test-plan"
lang: "zh-CN"
version: "0.2"
updated: "2026-12-10"
status: "草稿。"
mirror-of: "test-plan.md"
---

# v0.3 版本测试方案

## 1. 版本

- 版本：v0.3
- 功能：F17、F18
- 需求：[docs/requirements.zh-CN.md](../../requirements.zh-CN.md#6-版本计划)

## 2. 端到端场景

这些场景沿用[需求 3](../../requirements.zh-CN.md#3-用户如何使用)里 v0.3 的流程：只要还有别的菜谱可选，`menu suggest` 就避开所填那一周之前两周的菜谱；`shop` 为几周生成一份清单，比如 `recipe-menu shop this next`。它们也沿用[需求 4](../../requirements.zh-CN.md#4-功能点)里 F17 和 F18 这两行、[需求 7.1](../../requirements.zh-CN.md#71-性能指标)里的 PT01，以及原型 `docs/prototypes/F17-recent.md` 和 `docs/prototypes/F18-shop-weeks.md`。

Claude 把场景作为 `version-tests/` 里的版本测试来运行。发布测试在 Troy 的电脑上运行这些版本测试，从不在 CI 里运行。[v0.1 测试方案第 2 节](../v0.1/test-plan.zh-CN.md#2-端到端场景)的规则对 Claude 的每个场景都适用，[v0.2 测试方案第 2 节](../v0.2/test-plan.zh-CN.md#2-端到端场景)里“随机选择”和“文件的其余部分”这两条规则也适用。简单说：

- 每个 `recipe-menu` 步骤都把项目环境里的 `recipe-menu` 命令作为一个新进程运行，当前文件夹是一个空的临时文件夹，主文件夹是一个临时的 `<home>`。没有场景会读取或修改 `C:\Users\Troy\recipe-menu`。
- “示例文件夹”是 `tests/data/example/` 的一份新副本，放在 `<home>\recipe-menu`，带一个空的 `shopping\` 文件夹。它的 `menus\2026-W47.toml` 用到 7 个菜谱里的 6 个，只有 `red-braised-pork` 没用到：`tomato-egg`、`choy-sum`、`rice`、`mapo-tofu`、`tomato-egg-noodles` 和 `cola-wings`。每个场景步骤开头的“起始”写明它从哪个文件夹开始。
- 测试按 UTF-8 读取 stdout 和 stderr，把 CRLF 和 LF 当作同一种换行符。
- 步骤“打印”原型某一节（比如 F17 的“Enough other recipes”）的输出，指它的输出与该节 `PS>` 那一行之后的各行逐字符相同，只是用 `<home>\recipe-menu` 代替 `C:\Users\Troy\recipe-menu`。原型各节的标题照英文原文引用。一节里有几个命令时，各步骤按顺序取它们的输出。
- 以退出码 1 或 2 结束命令的提示在 stderr 上，其他输出都在 stdout 上。
- 拿输出和原型比较的步骤写出 ISO 周，比如 `2026-W47`，而不写 `this` 和 `next`。只有 v0.3-S14 用 `this` 和 `next`。

v0.3 增加这些规则：

- **近期文件夹。** 它是 F17 原型的数据文件夹：示例文件夹，加上 v0.2 方案的推荐文件夹新加的 33 个菜谱，其中 13 个带标签 快手，2 个带标签 辣，18 个带标签 家常。所以它有 40 个菜谱，还有示例里的 `menus\2026-W47.toml`。下文的“新加的菜谱”就是这 33 个。设置与示例相同：午餐和晚餐，每餐 1 道菜，没有 `recent_weeks` 这个键，所以 `menu suggest` 避开 2 周。
- **两周文件夹。** 它是 F18 原型的数据文件夹：示例文件夹，加上那个原型里的 `menus\2026-W48.toml`。这个菜单的周一晚餐是 `red-braised-pork`、`choy-sum` 和 `rice`，周四晚餐是 `tomato-egg` 和 `rice`。
- **步骤写出的菜单。** 它有 `week` 那一行，然后是周一到周日每天一张表，每张表有 `lunch` 和 `dinner` 两行，和 `menu new` 写出的一样。步骤点名的那几餐放它给出的菜，其他每餐都是 `[]`。“一周 14 道菜”指 14 餐每餐一道菜，每道菜是不同的菜谱。一餐可以有好几道菜（Q16），所以步骤可以把很多菜谱放进一周。
- **避开的菜谱。** F17 规定 `menu suggest` 可以选哪些菜谱，以及哪些餐得到它们（F17 设计，选择 5）。得到菜的是这一周按顺序排在前面的那些空餐，和 F14 一样。其中排在前面的几餐得到别的菜谱，也就是避开的那几周的菜单里都没有的菜谱。这些菜谱用完了，接下来的几餐得到避开的菜谱，先用最早那一周的。步骤检查每个已填的餐里是哪一类菜谱。它不检查同一类里哪个菜谱进了哪一餐，因为抽取是随机的。
- **`menu suggest` 读取的菜单。** `menu suggest` 读取之前几周的菜单，以便知道要避开哪些菜谱。它从不修改这些菜单。有这些菜单的每个场景都检查它们的字节和修改时间不变。
- **由设计给出文字的地方。** 没有原型给出的那一行，预期结果引用 [F17 设计](../../features/F17-suggest-without-recent-dishes/design.zh-CN.md)或 [F18 设计](../../features/F18-shop-for-several-weeks/design.zh-CN.md)里的那一行，Troy 在 2026-12-10 批准了这两个设计。步骤把引用的行逐字符比较，和比较原型里的行一样。

| 编号 | 场景 | 由谁运行 | 步骤 | 预期结果 |
| --- | --- | --- | --- | --- |
| v0.3-S01 | 前一周有菜单时推荐一周。 | Claude | 起始：近期文件夹。1. 运行 `recipe-menu menu new 2026-W48`。2. 运行 `recipe-menu menu suggest 2026-W48`。3. 运行 `recipe-menu menu show 2026-W48`。4. 运行 `recipe-menu check`。 | 步骤 1 和 2 打印 F17“Enough other recipes”一节的两个输出，退出码为 0。步骤 2 之后，`menus\2026-W48.toml` 的 14 餐每餐有 1 道菜，来自 14 个不同的菜谱，其中没有一个是 2026-W47 的 6 个菜谱之一。文件的其余部分保持 `menu new` 写出的样子，`menus\2026-W47.toml` 的字节和修改时间都不变。步骤 3 每餐都显示一道菜，最后一行是 `14 meals, 14 dishes. ×n: servings.`。步骤 4 打印 F07“After the fixes”一节的输出，用 `40 recipes, and 2 week menus` 代替 `7 recipes, and 1 week menu`。步骤 3 和 4 的退出码为 0。 |
| v0.3-S02 | 剩下的别的菜谱太少，用英文和中文。 | Claude | 起始：近期文件夹，带 `menus\2026-W48.toml` 和 `menus\2026-W49.toml`，每个都是用新加的菜谱排的一周 14 道菜，两周一共 28 个不同的新加菜谱。所以有 12 个菜谱不在这两周里：示例的 7 个菜谱和 5 个新加的菜谱。1. 运行 `recipe-menu menu new 2026-W50`。2. 运行 `recipe-menu menu suggest 2026-W50`。3. 把 `menus\2026-W50.toml` 写回步骤 1 创建时的文字。4. 运行 `recipe-menu menu suggest 2026-W50 --lang zh`。 | 步骤 1 和 2 打印 F17“Too few other recipes”一节的两个输出。步骤 4 打印 F17“Too few other recipes, in Chinese”一节的输出。每个命令的退出码都是 0。步骤 2 之后，以及步骤 4 之后，2026-W50 的 14 餐每餐有 1 道菜，来自 14 个不同的菜谱。前 12 餐，也就是周一午餐到周六晚餐，放 2026-W48 和 2026-W49 都没有的全部 12 个菜谱。周日午餐和周日晚餐放 2026-W48 的 2 个菜谱。没有一餐用 2026-W49 的菜谱。这 12 个菜谱里有 2026-W47 的 6 个菜谱，因为 2026-W47 是 2026-W50 之前的第三周。文件的其余部分保持 `menu new` 写出的样子。2026-W47、2026-W48 和 2026-W49 的菜单的字节和修改时间都不变。 |
| v0.3-S03 | 只有紧挨着的前两周算数，每餐的菜数保持不变。 | Claude | 起始：近期文件夹，`settings.toml` 里有一行 `dishes = { dinner = 2 }`，也就是 F14 设计里让晚餐有 2 道菜的设置。这个文件夹还有 `menus\2026-W45.toml` 和 `menus\2026-W49.toml`。这两个菜单都把 2026-W47 没有的 34 个菜谱（33 个新加的菜谱和 `red-braised-pork`）分放在它的 14 餐里。没有 2026-W46 的菜单。1. 运行 `recipe-menu menu new 2026-W48`。2. 运行 `recipe-menu menu suggest 2026-W48`。 | 步骤 2 打印 F17“Enough other recipes”一节的第二个输出，退出码为 0。它只提到 2026-W47，因为 2026-W46 没有菜单，而 2026-W45 是之前的第三周。2026-W48 每顿午餐有 1 道菜，每顿晚餐有 2 道菜，来自 21 个不同的菜谱，其中没有一个是 2026-W47 的 6 个菜谱之一。所以 `menu suggest` 既没有用 2026-W45 顶替缺少的 2026-W46 去避开，也没有避开 2026-W48 之后的 2026-W49。只要避开了其中任何一周，就不会剩下别的菜谱。2026-W45、2026-W47 和 2026-W49 的菜单的字节和修改时间都不变。 |
| v0.3-S04 | 之前的几周跨过新年。 | Claude | 起始：近期文件夹，带 `menus\2026-W51.toml`、`menus\2026-W52.toml` 和 `menus\2026-W53.toml`。2026-W52 和 2026-W53 都是用新加的菜谱排的一周 14 道菜，两周一共 28 个不同的新加菜谱，和 v0.3-S02 里的 2026-W48 和 2026-W49 一样。2026-W51 放这两周都没有的 12 个菜谱，在它的前 12 餐里每餐一个。1. 运行 `recipe-menu menu new 2027-W01`。2. 运行 `recipe-menu menu suggest 2027-W01`。 | 步骤 1 打印 `Created <home>\recipe-menu\menus\2027-W01.toml for 4 to 10 January 2027:`，后面是 F17“Enough other recipes”一节第一个输出的第二行和第三行。步骤 2 打印 F17“Too few other recipes”一节的第二个输出，用 `2027-W01` 代替 `2026-W50`，用 `2026-W52` 代替 `2026-W48`，用 `2026-W53` 代替 `2026-W49`。两个步骤的退出码都是 0。2027-W01 的 14 餐每餐有 1 道菜。前 12 餐放 2026-W51 的 12 个菜谱，周日午餐和周日晚餐放 2026-W52 的 2 个菜谱。所以 2027-W01 之前的两周是 2026-W52 和 2026-W53，2026-W51 不算。 |
| v0.3-S05 | 别的菜谱都在之前的周里时，避开的菜谱还是会填进各餐，剩下的餐空着。 | Claude | 起始：示例文件夹。1. 运行 `recipe-menu menu new 2026-W48`。2. 运行 `recipe-menu menu suggest 2026-W48`。3. 运行 `recipe-menu menu show 2026-W48`。 | 步骤 2 打印 `Filled 7 of 14 empty meals of 2026-W48.`、`Left out the 6 recipes of the menu of 2026-W47.`、`6 meals got a recipe of 2026-W47 after all, because no other recipe was left.` 和 `7 meals stay empty: no other recipe is left.`。步骤 2 之后，`menus\2026-W48.toml` 的周一午餐是 `red-braised-pork`，它是唯一不在 2026-W47 里的菜谱。接下来的 6 餐，也就是周一晚餐到周四午餐，放 2026-W47 的 6 个菜谱，各用一次。其他 7 餐保持空着，文件的其余部分保持 `menu new` 写出的样子。步骤 3 的最后一行是 `7 meals, 7 dishes. ×n: servings.`。每个步骤的退出码都是 0。 |
| v0.3-S06 | `--tag` 只在带这个标签的菜谱里选，还是用避开的菜谱时也一样。 | Claude | 起始：近期文件夹。1. 运行 `recipe-menu menu new 2026-W48`，再运行 `recipe-menu menu suggest 2026-W48 --tag quick`。2. 运行 `recipe-menu menu new 2026-W49`，再运行 `recipe-menu menu suggest 2026-W49 --tag spicy`。 | 步骤 1 之后，2026-W48 的前 13 餐，也就是周一午餐到周日午餐，放带标签 快手 的 13 个新加菜谱。周日晚餐放 2026-W47 里带这个标签的 3 个菜谱之一：`tomato-egg`、`choy-sum` 或 `tomato-egg-noodles`。`menu suggest` 的输出是 F14“Fill an empty week”一节的第二个输出，在它的第一行之后多出两行：`Left out the 3 recipes of the menu of 2026-W47 that have the tag "quick".` 和 `1 meal got a recipe of 2026-W47 after all, because no other recipe with the tag "quick" was left.`。在步骤 2 里，2026-W49 之前的两周是 2026-W47 和 2026-W48，只有 2026-W47 里有带标签 辣 的菜谱。2026-W49 的周一午餐和周一晚餐放带这个标签的 2 个新加菜谱，周二午餐放 2026-W47 的 `mapo-tofu`。其他 11 餐保持空着。`menu suggest` 的输出是 F14“Not enough recipes”一节的输出，在它的第一行之后多出两行：`Left out the 1 recipe of the menu of 2026-W47 that has the tag "spicy".` 和 `1 meal got a recipe of 2026-W47 after all, because no other recipe with the tag "spicy" was left.`。每个命令的退出码都是 0。 |
| v0.3-S07 | 设置改变避开的周数。 | Claude | 起始：近期文件夹，带 v0.3-S02 里 2026-W48 和 2026-W49 的菜单，以及 `recipe-menu menu new 2026-W50` 创建的空 `menus\2026-W50.toml`。1. 在 `settings.toml` 末尾加上一行 `recent_weeks = 3`。运行 `recipe-menu menu suggest 2026-W50`。2. 把 `menus\2026-W50.toml` 写回空菜单的文字，并把这一行改成 `recent_weeks = 0`。运行 `recipe-menu menu suggest 2026-W50`。3. 再写回空菜单的文字，并把这一行改成 `recent_weeks = -1`。运行 `recipe-menu menu suggest 2026-W50`，再运行 `recipe-menu check`。 | 步骤 1 打印 F17“Too few other recipes”一节的第二个输出，只是第二行和第三行换成这两行：`Left out the 34 recipes of the menus of 2026-W47, 2026-W48, and 2026-W49.` 和 `8 meals got a recipe of the menus of 2026-W47 and 2026-W48 after all, because no other recipe was left.`。步骤 1 之后，2026-W50 的 14 餐每餐有 1 道菜，来自 14 个不同的菜谱。前 6 餐，也就是周一午餐到周三晚餐，放不在之前三周任何一周里的 6 个菜谱：`red-braised-pork` 和 5 个新加的菜谱。接下来的 6 餐，也就是周四午餐到周六晚餐，放三周里最早的 2026-W47 的 6 个菜谱。周日午餐和周日晚餐放 2026-W48 的 2 个菜谱。没有一餐用 2026-W49 的菜谱。步骤 2 打印 F17“No weeks left out”一节的输出：F14 设计里第一次填满的四行，没有关于避开菜谱的那一行。这四行是 `Filled 14 empty meals of 2026-W50.`、`No recipe appears twice in the week.`、`Run "recipe-menu menu show 2026-W50" to see the week.` 和 `To swap a dish, empty its meal in menus\2026-W50.toml, then run "recipe-menu menu suggest 2026-W50" again.`。它的 14 餐用的是 40 个菜谱里 14 个不同的菜谱。步骤 1 和 2 的退出码为 0。在步骤 3 里，`menu suggest` 在 stderr 上打印 `settings.toml, recent_weeks`、`  "recent_weeks" must be a whole number from 0 to 52, such as 2, or 0 to leave out no week.` 和 `Run "recipe-menu check" to see every problem.`。它的退出码为 1，`menus\2026-W50.toml` 的字节和修改时间都不变。`check` 列出同一个错误，位置是 `settings.toml, recent_weeks`，提示也相同，退出码为 1。 |
| v0.3-S08 | 之前某一周的菜单有错误时，`menu suggest` 停下。 | Claude | 起始：近期文件夹。1. 运行 `recipe-menu menu new 2026-W48`。然后测试记下 `<home>` 下每个文件的字节和修改时间。2. 在 `menus\2026-W47.toml` 里，把周一晚餐的 `tomato-egg` 改成 `tomato-eggs`。然后运行 `recipe-menu menu suggest 2026-W48`。 | 步骤 2 在 stderr 上打印 F11“A menu with a mistake”一节的输出：`menus\2026-W47.toml, Monday dinner`、`  Unknown recipe "tomato-eggs".` 和 `Run "recipe-menu check" to see every problem.`。它的退出码为 1。`menus\2026-W48.toml` 保持步骤 1 给它的字节和修改时间，也没有添加文件。除了步骤 2 里的修改，每个文件的字节和修改时间都不变。 |
| v0.3-S09 | 用英文和中文为两周购物。 | Claude | 起始：两周文件夹。1. 运行 `recipe-menu shop 2026-W47 2026-W48`。2. 运行 `recipe-menu shop 2026-W47 2026-W48 --lang zh`。 | 步骤 1 打印 F18“In English”一节的输出，退出码为 0。它把同一份英文清单保存为 `shopping\2026-W47+2026-W48.md`，是一份 Markdown 勾选清单，16 项每项一行 `- [ ]`。步骤 2 打印 F18“In Chinese”一节的输出，退出码为 0。它用 F18“The saved file”一节的文字替换这个文件，逐字节相同，用不带字节顺序标记的 UTF-8 和 LF 换行符。之后 `shopping\` 里只有这个文件。 |
| v0.3-S10 | 周的顺序无关紧要，同一周写两次只算一次。 | Claude | 起始：两周文件夹。1. 运行 `recipe-menu shop 2026-W47`，再运行 `recipe-menu shop 2026-W48`。测试记下它们保存的两个文件的字节和修改时间。2. 运行 `recipe-menu shop 2026-W48 2026-W47 --lang zh`。3. 运行 `recipe-menu shop 2026-W47 2026-W48 2026-W47 --lang zh`。4. 运行 `recipe-menu shop 2026-W48 2026-W48`。 | 步骤 2 和 3 都打印 F18“In Chinese”一节的输出。每次之后，`shopping\2026-W47+2026-W48.md` 都是 F18“The saved file”一节的文字。在步骤 2 和 3 里，`shopping\2026-W47.md` 和 `shopping\2026-W48.md` 的字节和修改时间都不变。步骤 4 和 `recipe-menu shop 2026-W48` 一样，按 F13 说的那样工作。它打印的各行与步骤 1 第二个命令的相同，以 `Shopping list for 2026-W48, 23 to 29 November 2026: 2 meals, 5 dishes` 开头，并保存 `shopping\2026-W48.md`，字节与步骤 1 的相同。每个命令的退出码都是 0。之后 `shopping\` 里恰好是这 3 个文件。 |
| v0.3-S11 | 不相邻的几周，以及三周。 | Claude | 起始：两周文件夹，带一个 `menus\2026-W49.toml`，它只有周三晚餐一道菜 `tomato-egg`。1. 运行 `recipe-menu shop 2026-W49 2026-W47`。2. 运行 `recipe-menu shop 2026-W49 2026-W48 2026-W47`。 | 步骤 1 生成 2026-W47 和 2026-W49 的清单，不含 2026-W48 的菜。它的第一行是 `Shopping list for 2026-W47 and 2026-W49, 16 to 22 November 2026 and 30 November to 6 December 2026: 5 meals, 10 dishes`。在第一行和最后一行之间，它打印 F13“In English”一节的各行，其中有三行因为 2026-W49 的 `tomato-egg` 而改变：Tomato 900 g、Scallion 6 stalks 和 Egg 8 pieces，与其他各行对齐。所以它没有 Pork belly 和 Rock sugar 这两行。它的最后一行是 `Saved <home>\recipe-menu\shopping\2026-W47+2026-W49.md`。步骤 2 的第一行是 `Shopping list for 2026-W47, 2026-W48, and 2026-W49, 16 November to 6 December 2026: 7 meals, 15 dishes`。在第一行和最后一行之间，它打印 F18“In English”一节的各行，其中是 Tomato 1.2 kg、Scallion 9 stalks 和 Egg 11 pieces 这三行。它的最后一行是 `Saved <home>\recipe-menu\shopping\2026-W47+2026-W48+2026-W49.md`。两个步骤的退出码都是 0。之后 `shopping\` 里是这两个文件。 |
| v0.3-S12 | 某一周没有菜单、周写错了，以及菜单有错误。 | Claude | 起始：两周文件夹。测试记下 `<home>` 下每个文件的字节和修改时间。1. 运行 `recipe-menu shop 2026-W47 2026-W49`。2. 运行 `recipe-menu shop 2026-W50 2026-W47 2026-W49 2026-W48`。3. 运行 `recipe-menu shop 2026-W47 2026-W99`。4. 在 `menus\2026-W48.toml` 里，把周四晚餐的 `tomato-egg` 改成 `tomato-eggs`。然后运行 `recipe-menu shop 2026-W47 2026-W48`。5. 运行 `recipe-menu shop 2026-W48 2026-W49`。 | 步骤 1 和 2 都在 stderr 上打印 F18“One week has no menu”一节的输出 `There is no menu for 2026-W49. Run "recipe-menu menu new 2026-W49" to create it.`，退出码为 1。在步骤 2 里，2026-W50 也没有菜单，而且写在最前面，但提示写出的是 2026-W49，也就是没有菜单的最早那一周。步骤 3 在 stderr 上打印 F11“A week without a menu”一节的第二个输出 `"2026-W99" is not a week. Write an ISO week such as 2026-W47, "this", or "next".`，退出码为 2。步骤 4 在 stderr 上打印 `menus\2026-W48.toml, Thursday dinner`、`  Unknown recipe "tomato-eggs".` 和 `Run "recipe-menu check" to see every problem.`，退出码为 1。步骤 5 在 stderr 上打印步骤 1 和 2 里关于 2026-W49 的那一行，而不是步骤 4 的错误，因为 `shop` 先查找每一周，再读取菜单。它的退出码为 1。没有步骤保存文件，所以 `shopping\` 保持为空。除了步骤 4 里的修改，每个文件的字节和修改时间都不变。 |
| v0.3-S13 | 有几周的菜单是空的。 | Claude | 起始：两周文件夹，带 `recipe-menu menu new` 创建的 2026-W46 和 2026-W49 的空菜单。1. 运行 `recipe-menu shop 2026-W46 2026-W47`。2. 运行 `recipe-menu shop 2026-W46 2026-W49`。 | 步骤 1 生成 2026-W47 那些菜的清单。它的第一行是 `Shopping list for 2026-W46 and 2026-W47, 9 to 22 November 2026: 4 meals, 9 dishes`。在第一行和最后一行之间，它打印 F13“In English”一节的各行。它的最后一行是 `Saved <home>\recipe-menu\shopping\2026-W46+2026-W47.md`，退出码为 0。在步骤 2 里，两周都没有菜。`shop` 在 stdout 上打印一行 `The menus for 2026-W46 and 2026-W49 have no dishes, so there is nothing to buy. No file was saved.`。它不保存文件，退出码为 0。之后 `shopping\` 里只有步骤 1 的文件。 |
| v0.3-S14 | `this` 和 `next` 跟随电脑上的日期。 | Claude | 起始：示例文件夹，`menus\` 为空。`<T>` 是电脑当天日期所在的 ISO 周，`<N>` 是 7 天后那天所在的 ISO 周。1. 运行 `recipe-menu menu new`，再运行 `recipe-menu menu new next`。2. 在 `menus\<T>.toml` 里，把 `"tomato-egg"` 放进周一晚餐，把 `"mapo-tofu"` 放进周二晚餐。3. 运行 `recipe-menu menu suggest next`。4. 运行 `recipe-menu shop this next`。5. 运行 `recipe-menu shop next this`。6. 运行 `recipe-menu shop next next`。7. 运行 `recipe-menu shop`。 | 步骤 3 打印 `Filled 7 of 14 empty meals of <N>.`、`Left out the 2 recipes of the menu of <T>.`、`2 meals got a recipe of <T> after all, because no other recipe was left.` 和 `7 meals stay empty: no other recipe is left.`。它填上 `menus\<N>.toml` 的前 7 餐。周一午餐到周三午餐放 `<T>` 里没有的 5 个菜谱。周三晚餐和周四午餐放 `tomato-egg` 和 `mapo-tofu`，顺序不限。步骤 4 的第一行是 `Shopping list for <T> and <N>, <D>: 9 meals, 9 dishes`。`<D>` 是一段日期，从 `<T>` 的周一到 `<N>` 的周日，比如 `16 to 29 November 2026`、`23 November to 6 December 2026` 或 `28 December 2026 to 10 January 2027`。步骤 4 保存 `shopping\<T>+<N>.md`。步骤 5 打印的各行与步骤 4 的相同，并再次保存那个文件，字节相同。步骤 6 只打印 `<N>` 的清单，和 `recipe-menu shop <N>` 一样：它的第一行以 `Shopping list for <N>, ` 开头，以 `: 7 meals, 7 dishes` 结尾。它保存 `shopping\<N>.md`。步骤 7 只打印 `<T>` 的清单，第一行以 `: 2 meals, 2 dishes` 结尾，并保存 `shopping\<T>.md`。每个命令的退出码都是 0。之后 `shopping\` 里恰好是这 3 个文件。 |
| v0.3-S15 | 帮助、版本，以及没有数据文件夹。 | Claude | 起始：没有数据文件夹。1. 运行 `recipe-menu --help`。2. 运行 `recipe-menu --help --lang zh`。3. 运行 `recipe-menu --version`。4. 运行 `recipe-menu shop 2026-W47 2026-W48`。5. 运行 `recipe-menu shop 2026-W47 2026-W48 --lang zh`。 | 步骤 1 打印 F05“Help in English”一节的第一个输出，步骤 2 打印 F05“Help in Chinese”一节的输出。F18 的验收 PR 把这个原型两份帮助里 `shop` 那一行改成 F18 设计里的两行 `  shop [WEEK...]        Make the shopping list of one or more week menus.` 和 `  shop [周...]          生成一个或多个周菜单的购物清单。`，所以这两个步骤预期的就是这两行。步骤 3 打印 `recipe-menu 0.3.0`，也就是这次发布的版本（R28）。步骤 1 到 3 的退出码为 0。步骤 4 和 5 在 stderr 上打印 F05“No data folder yet”一节的两个输出，退出码为 1。它们不创建任何文件夹。 |
| v0.3-S16 | 每个 v0.3 命令只修改它自己的文件。 | Claude | 起始：两周文件夹，带 `recipe-menu menu new 2026-W49` 创建的空 `menus\2026-W49.toml`。每个步骤之前，测试记下 `<home>` 下和当前文件夹下每个文件和文件夹的字节和修改时间。1. 运行 `recipe-menu menu suggest 2026-W49`。2. 运行 `recipe-menu shop 2026-W48 2026-W47`。3. 运行 `recipe-menu shop 2026-W47 2026-W48`。 | 步骤 1 之后，`menus\2026-W49.toml` 是唯一字节或时间改变了的文件。步骤 1 读取的 2026-W47 和 2026-W48 的菜单，字节和时间都不变。文件夹 `menus\` 可能因为保存文件时的移动而得到新的修改时间，和 v0.2-S15 一样。步骤 2 之后，`shopping\2026-W47+2026-W48.md` 是唯一的新文件，其他每个文件的字节和时间都不变。步骤 3 之后，那个文件的字节不变，也没有别的文件改变。在步骤 2 和 3 里，文件夹 `shopping\` 可能得到新的修改时间。没有步骤留下别的文件或文件夹，比如临时文件，或者每周一份的清单。 |
| v0.3-S17 | 有 1,000 个菜谱时，`menu suggest` 和几周的 `shop` 都能工作。 | Claude | 起始：[v0.1 测试方案第 3 节](../v0.1/test-plan.zh-CN.md#3-性能和压力用例)的 PT01 数据文件夹，生成在 `<home>\recipe-menu`。它的设置有早餐、午餐和晚餐，既没有 `dishes` 这个键，也没有 `recent_weeks` 这个键。所以每餐 1 道菜，`menu suggest` 避开 2 周。1. 运行 `recipe-menu menu new 2026-W53`，再运行 `recipe-menu menu suggest 2026-W53`。2. 运行 `recipe-menu shop 2026-W49 2026-W50 2026-W51 2026-W52`。3. 运行 `recipe-menu check`。 | 步骤 1 给 `menus\2026-W53.toml` 的全部 21 餐每餐填 1 道菜，来自 21 个不同的菜谱。其中没有一个在 2026-W51 和 2026-W52 的菜单里，这两周一共有 126 个不同的菜谱。`menu suggest` 的输出里有一行 `Left out the 126 recipes of the menus of 2026-W51 and 2026-W52.`。步骤 2 生成一份 84 餐、252 道菜的清单，来自 252 个不同的菜谱。它的第一行是 `Shopping list for 2026-W49, 2026-W50, 2026-W51, and 2026-W52, 30 November to 27 December 2026: 84 meals, 252 dishes`，并保存 `shopping\2026-W49+2026-W50+2026-W51+2026-W52.md`。步骤 3 打印 `Checked the settings, the catalog, the pantry, 1000 recipes, and 53 week menus.`、一个空行和 `No errors. No warnings.`。每个步骤的退出码都是 0。没有步骤计时，因为 PT01 既没有列出 `menu suggest`，也没有列出四周的 `shop`（第 3 节）。 |
| v0.3-S18 | 安装这次发布，在两种 shell 里从任意文件夹运行它。 | Troy | 在你的电脑上：1. 在一个能用 uv 的 PowerShell 里，比如已激活的 `recipe-menu` 环境，运行 `uv tool install --managed-python --python 3.13 --force "git+ssh://git@github.com/ZJUCao/recipe-menu.git@<commit>"`，`<commit>` 用发布测试写出的那个提交。然后运行 `uv tool update-shell`。2. 在 Windows Terminal 里新开一个 Windows PowerShell 5.1 标签页。运行 `cd $HOME`，再运行 `recipe-menu --version`。3. 在新开的 PowerShell 7 标签页里再做一次步骤 2。 | 两个标签页都打印 `recipe-menu 0.3.0`。 |
| v0.3-S19 | 在 Windows Terminal 里推荐一周，并为两周购物。 | Troy | 在你的电脑上，使用 v0.3-S18 的两个标签页。如果你的同步工具把另一个文件夹同步到手机，就在这里和 v0.3-S20 里用那个文件夹代替 `$HOME\OneDrive`。1. 在第一个标签页里运行 `Copy-Item -Recurse D:\Troy\Projects\recipe-menu\tests\data\example $HOME\OneDrive\recipe-menu-v0.3`，再运行 `New-Item -ItemType Directory -Force $HOME\OneDrive\recipe-menu-v0.3\shopping`。2. 在每个标签页里运行 `$env:RECIPE_MENU_DATA = "$HOME\OneDrive\recipe-menu-v0.3"`。3. 在第一个标签页里运行 `recipe-menu menu new 2026-W48`，再运行 `recipe-menu menu suggest 2026-W48 --lang zh`，再运行 `recipe-menu menu show 2026-W48 --lang zh`。4. 在第二个标签页里运行 `chcp 437`，再运行 `recipe-menu shop 2026-W47 2026-W48 --lang zh`。 | 在步骤 3 里，`menu suggest` 打印 `已为 2026-W48 填好 14 个空餐中的 7 个。`、`避开了 2026-W47 菜单里的 6 个菜谱。`、`有 6 餐还是用了 2026-W47 的菜谱，因为没有别的菜谱可选了。` 和 `7 餐仍是空的：没有别的菜谱可选了。`。`menu show` 在周一午餐显示 红烧肉，在周一晚餐到周四午餐的每一餐里显示一道菜，其他 7 餐显示 `—`。在步骤 4 里，清单以 `2026-W47 和 2026-W48 购物清单，2026年11月16日至29日：11 餐，16 道菜` 开头。它的最后一行是 `已保存`、一个空格，以及你那个文件夹里 `shopping\2026-W47+2026-W48.md` 的完整路径。在两个标签页里，每个汉字都显示为它本身，没有问号、方框或乱码。每张表的各列对齐，和 F11、F18 原型里的一样。你没有改动任何 Windows 设置。 |
| v0.3-S20 | 在手机上勾选两周的清单。 | Troy | 1. 在你的手机上，用你打开 Markdown 文件的应用，打开 v0.3-S19 那个文件夹里的 `shopping/2026-W47+2026-W48.md`。2. 勾选两项。 | 手机按完整的文件名列出这个文件，包括 `+`，并能打开它。它显示标题 `2026-W47 和 2026-W48 购物清单`、写着日期和数目的那一行、六个类别、v0.3-S19 步骤 4 打印的各项，以及常备那一行，每个汉字都正确。每一项都是一个勾选框，你勾选的两项显示为已勾选。 |
| v0.3-S22 | 一份清单最多包括 8 个不同的周。 | Claude | 起始：两周文件夹，带 `recipe-menu menu new` 创建的 2026-W41 到 2026-W46 的空菜单。2026-W40 没有菜单。测试记下 `<home>` 下每个文件的字节和修改时间。1. 运行 `recipe-menu shop 2026-W40 2026-W41 2026-W42 2026-W43 2026-W44 2026-W45 2026-W46 2026-W47 2026-W48`。2. 运行 `recipe-menu shop 2026-W48 2026-W47 2026-W46 2026-W45 2026-W44 2026-W43 2026-W42 2026-W41 2026-W40 2026-W48 --lang zh`。3. 运行 `recipe-menu shop 2026-W48 2026-W41 2026-W47 2026-W42 2026-W46 2026-W43 2026-W45 2026-W44 2026-W48`。 | 步骤 1 写了 9 个不同的周。它在 stderr 上打印 `Name at most 8 different weeks for one list, not 9.`，退出码为 2。它没有提到没有菜单的 2026-W40，因为这个上限在 `shop` 查找菜单之前就让它停下。步骤 2 写了 10 个周，其中 9 个不同。它在 stderr 上打印 `一份清单最多写 8 个不同的周，这里写了 9 个。`，退出码为 2。步骤 1 和 2 在 stdout 上什么都不打印，也不修改任何文件。步骤 3 不按顺序写了 9 个周，其中 8 个不同。它的第一行是 `Shopping list for 2026-W41, 2026-W42, 2026-W43, 2026-W44, 2026-W45, 2026-W46, 2026-W47, and 2026-W48, 5 October to 29 November 2026: 6 meals, 14 dishes`。在第一行和最后一行之间，它打印 F18“In English”一节的各行，因为 2026-W41 到 2026-W46 没有菜。它的最后一行是 `Saved <home>\recipe-menu\shopping\2026-W41+2026-W42+2026-W43+2026-W44+2026-W45+2026-W46+2026-W47+2026-W48.md`，文件名有 74 个字符。它的退出码为 0。之后 `shopping\` 里只有这个文件，其他每个文件的字节和修改时间都不变。 |

**为什么有三个场景由 Troy 运行。** 凡是脚本能通过 `recipe-menu` 命令运行的场景，都由 Claude 运行。v0.3-S18 把工具安装进 Troy 自己的 uv 工具文件夹，并修改 Troy 的 PATH，测试不能这样做。只有新开的 PowerShell 标签页才能说明 PATH 生效了（[ADR-0006](../../adr/ADR-0006-install-with-uv-tool.zh-CN.md)）。v0.3-S19 需要 Troy 的眼睛。测试通过管道读取输出，所以它既看不到 Windows Terminal 里的字体，也看不到各列（[架构 10](../../architecture.zh-CN.md#10-测试配置)）。这个场景在两种 shell 里显示 `menu suggest` 新的中文行和两周的清单，其中一个用代码页 437。v0.3-S20 需要 Troy 的手机和 Troy 的同步工具。几周的文件名里有 `+`，只有 Troy 自己的同步工具和 Markdown 应用才能说明这样的文件能同步过去并打开。

**本方案不包括的内容。**

- Linux。CI 在 Linux 和 Windows 上运行每个 PR 的测试（[需求 7](../../requirements.zh-CN.md#7-非功能需求)）。Claude 的场景只在 Troy 电脑上的发布测试里运行，所以没有一个在 Linux 上运行。
- 网络。和 v0.1、v0.2 一样，版本测试无法证明一个进程从没用过网络，所以没有场景检查这一点。

**设计定下的内容。** Troy 在 2026-12-10 批准了 F17 和 F18 的设计，所以本方案不再等任何一个设计。没有原型给出的每一行，场景都引用设计里的文字。两个设计定下了这些点：

- F17，设置。`settings.toml` 里的键 `recent_weeks` 给出周数，是 0 到 52 之间的整数，没有这个键时是 2（选择 4）。别的值，比如 `-1`、`53`、`2.5`、`"2"` 或 `true`，在位置 `recent_weeks` 给出错误 `"recent_weeks" must be a whole number from 0 to 52, such as 2, or 0 to leave out no week.`。和设置里的每个错误一样，它让除 `check` 和 `init` 以外的每个命令停下，`check` 会报告它（v0.3-S07）。`init` 不写这个键（B 点），所以 v0.1-S01、v0.1-S02 和 `example-data.md` 里的设置保持不变。
- F17，新的几行。`menu suggest` 避开了菜谱时，它的第一行之后跟着一行，比如 `Left out the 6 recipes of the menu of 2026-W47.`。有餐用了避开的菜谱时，接下来还有一行统计这些餐，比如 `6 meals got a recipe of 2026-W47 after all, because no other recipe was left.`（选择 7）。`Left out ...` 那一行把每个避开的菜谱只算一次，只提到菜单里有避开菜谱的那几周。带 `--tag` 时，它只统计带这个标签的避开菜谱，并写出这个标签（C 点）。没有避开任何菜谱时，这两行都不出现，和 F17“No weeks left out”一节以及 F14 原型显示的一样。v0.3-S05 到 v0.3-S07、v0.3-S14 和 v0.3-S19 引用这些行。
- F17，各餐。排在前面的空餐得到别的菜谱，后面的几餐得到避开的菜谱，先用最早那一周的（选择 5）。某个菜谱在其中两周里都有时，它算最晚那一周的，也就是你最近一次吃它的那一周（选择 6，D 点）。没有场景依赖这条规则，因为 v0.3-S02、v0.3-S04 和 v0.3-S07 里的各周没有共同的菜谱。
- F17，之前某一周的菜单有错误。`menu suggest` 在第一个错误处停下，打印 F11“A menu with a mistake”一节的各行，不写任何文件（选择 2，v0.3-S08）。它用当前的设置读取这些菜单。所以某一餐已不在设置里，而那一餐里有菜时，它也会停下，和那一周的 `menu show` 一样。没有场景需要这种情况。
- F18，标题行和文件的标题。它们按顺序写出各周，比如 `2026-W47, 2026-W48, and 2026-W49`。日期是每一段相邻的周写一个范围，用“and”连起来，比如 2026-W47 和 2026-W49 写成 `16 to 22 November 2026 and 30 November to 6 December 2026`（D 点，选择 4）。v0.3-S11、v0.3-S13、v0.3-S14、v0.3-S17 和 v0.3-S22 引用它们。
- F18，没有菜的周。菜单没有菜的那一周，标题行仍然写出它和它的日期，但它不给数目或各行添加任何内容（选择 4，v0.3-S13 步骤 1）。没有一周有菜时，`shop` 打印 `The menus for 2026-W46 and 2026-W49 have no dishes, so there is nothing to buy. No file was saved.`，不保存文件，退出码为 0（选择 7，v0.3-S13 步骤 2）。
- F18，没有菜单的周。提示写出没有菜单的最早那一周。`shop` 先查找每一周，再读取菜单，所以缺了某一周时，它在读到另一周菜单里的错误之前就停下（选择 3，v0.3-S12 步骤 2 和 5）。
- F18，帮助。`shop` 那一行变成 `  shop [WEEK...]        Make the shopping list of one or more week menus.` 和 `  shop [周...]          生成一个或多个周菜单的购物清单。`（B 点）。F18 的验收 PR 把这两行写进 F05 原型的两份帮助（v0.3-S15）。
- F18，周数。一份清单最多包括 8 个不同的周。写了第 9 个周时，`shop` 在查找菜单之前给出 `Name at most 8 different weeks for one list, not 9.`，退出码为 2（C 点，选择 8，v0.3-S22）。8 周的文件名有 74 个字符。在 `C:\Users\Troy\recipe-menu` 里，它的临时文件的路径有 113 个字符，远在 Windows 允许的 259 个字符以内。这个上限是 Troy 在 F18 设计的 C 点里选的。在 Troy 批准的需求修改把它加进 F18 那一行之前，它以设计为准。

**v0.3 改变的 v0.2 和 v0.1 场景。**

- v0.2-S01 到 v0.2-S04 以及 v0.2-S06 从 v0.2 方案的推荐文件夹开始，它带着示例里的 `menus\2026-W47.toml`。这一周是 2026-W48 和 2026-W49 之前的两周之一。有了 F17，`menu suggest` 会避开它的 6 个菜谱，所以输出不再与 F14 原型的相同。在 v0.2-S01 和 v0.2-S02 里，有 1 餐还是用了 2026-W47 的快手菜。在 v0.2-S04 里，`mapo-tofu` 先被避开，然后还是用上了。v0.2-S06 多出一行关于避开菜谱的内容，v0.2-S03 也可能多出一行。F14 原型现在写明它所填那一周之前的两周没有菜单。所以这些场景需要一个不带 `menus\2026-W47.toml` 的推荐文件夹。它们的检查步骤，也就是 v0.2-S01 和 v0.2-S06 的步骤 4，就要预期用 `40 recipes` 代替 `7 recipes`，`1 week menu` 保持 F07“After the fixes”一节里的样子。v0.2 方案和这些测试需要在 v0.3 的发布测试之前做这个修改。运行文件 `docs/prototypes/F14-suggest.run.toml` 也复制同一个菜单，所以 F14 原型的实际运行也需要同样的修改。
- v0.2-S05、v0.2-S07 和 v0.2-S08 所填的那一周，之前两周都没有菜单，或者它们在填之前就停下了，所以它们保持不变。v0.2-S15 和 v0.2-S16 只检查文件和菜数，F17 不改变这些。在 v0.2-S16 里，2026-W51 和 2026-W52 有 126 个菜谱，所以还剩 874 个别的菜谱可填 2026-W53 的 21 餐。
- v0.2-S14 的步骤 1 到 3 预期 v0.2 的帮助和 `recipe-menu 0.2.0`。v0.3 把版本升到 0.3.0，F18 设计也改变了 `shop` 那一行（B 点）。所以这几步移到 v0.3-S15，v0.2-S14 保留它的步骤 4 到 6。v0.2 方案和那个测试需要在 v0.3 的发布测试之前做这个修改，就像 v0.1-S19 为 v0.2 改过一样。
- 只写一周时，`shop` 和 F13 说的一样。所以运行 `shop` 的 v0.1 场景 v0.1-S08、v0.1-S14 到 v0.1-S18，以及 v0.1-S23 保持不变。
- v0.1 的 PT01 用例在 v0.3 里再运行一次（第 3 节）。

**每个流程由哪些场景覆盖。**

| 需求里的流程、规则或原型 | 场景 |
| --- | --- |
| `menu suggest` 避开所填那一周紧挨着的前几周的菜谱，默认 2 周 | v0.3-S01 到 v0.3-S06、v0.3-S14、v0.3-S17 和 v0.3-S19 |
| 没有菜单文件的那一周不避开任何菜谱，之后的周不算 | v0.3-S01 和 v0.3-S03 |
| 设置改变周数，设为 0 就不避开 | v0.3-S07 |
| 没有别的菜谱可选时，还是用避开的菜谱，先用最早那一周的，并说明有几餐用了 | v0.3-S02、v0.3-S04 到 v0.3-S07、v0.3-S14 和 v0.3-S19 |
| 只有避开的菜谱也用完了，才会有餐空着 | v0.3-S05、v0.3-S06 和 v0.3-S14 |
| F14 的规则不变：同一周里不重复同一个菜谱，`--tag`，以及每餐的菜数 | v0.3-S01 到 v0.3-S03、v0.3-S06 和 v0.3-S17 |
| `shop` 为几周生成一份清单，几周都用到的食材只占一行 | v0.3-S09、v0.3-S11、v0.3-S13、v0.3-S14、v0.3-S17 和 v0.3-S19 |
| 清单写明这几周和它们的日期，并统计这几周一共的餐数和菜数 | v0.3-S09、v0.3-S11、v0.3-S13、v0.3-S14、v0.3-S17 和 v0.3-S22 |
| 一个文件，名字按周的先后顺序由这几周组成，不论输入的顺序如何；同一周写了两次只算一次 | v0.3-S10、v0.3-S11、v0.3-S14 和 v0.3-S22 |
| 某一周没有菜单时，`shop` 停下，什么都不保存 | v0.3-S12 |
| F18 设计的上限：一份清单最多包括 8 个不同的周 | v0.3-S22 |
| 只写一周时，`shop` 和 F13 说的一样 | v0.3-S10 和 v0.3-S14 |
| `shop` 替换同几周的文件，不修改别的文件 | v0.3-S09、v0.3-S10 和 v0.3-S16 |
| F17 原型：“Enough other recipes”、“Too few other recipes”、“Too few other recipes, in Chinese”和“No weeks left out” | v0.3-S01 到 v0.3-S04，以及 v0.3-S07 |
| F18 原型：“How the two weeks add up”、“In English”、“In Chinese”、“The saved file”和“One week has no menu” | v0.3-S09、v0.3-S10、v0.3-S12、v0.3-S19 和 v0.3-S20 |
| 语言 | v0.3-S02、v0.3-S09、v0.3-S10、v0.3-S15、v0.3-S19、v0.3-S20 和 v0.3-S22 |
| `this` 和 `next` | v0.3-S14 |
| 数据文件夹 | v0.3-S15 和 v0.3-S19 |
| 错误和退出码 | v0.3-S07、v0.3-S08、v0.3-S12、v0.3-S15 和 v0.3-S22 |
| 你写的文件保持原样 | v0.3-S01 到 v0.3-S03、v0.3-S08、v0.3-S10、v0.3-S12、v0.3-S16 和 v0.3-S22 |
| 需求 7 里的规模 | v0.3-S17 |
| 需求 7 里的安装和中文文字 | v0.3-S18 到 v0.3-S20 |
| PT01，包括两周的 `shop` | 第 3 节 |

## 3. 性能和压力用例

PT01 现在也列出了 F18 新加的两周的 `shop`（[需求 7.1](../../requirements.zh-CN.md#71-性能指标)）。所以 v0.3 有一个新用例。PT01 没有列出 `menu suggest`，所以 F17 没有用例（R14）。v0.3-S17 在 PT01 数据文件夹上运行 `menu suggest` 和四周的 `shop`，不计时，以检查需求 7 要求的规模。

| 编号 | 指标 | 负载 | 时长 | 机器 | 由谁运行 |
| --- | --- | --- | --- | --- | --- |
| v0.3-S21 | PT01：两周的 `recipe-menu shop` 在 1 秒内结束。 | PT01 数据文件夹。`shop 2026-W26 2026-W27` 为两周生成并保存一份清单，每周 63 道菜：42 餐、126 道菜，来自 126 个不同的菜谱。 | 运行 5 次，每次从启动到退出。取中位数。 | Troy 的电脑，Windows 11，在发布测试里 | Claude |

**用例何时通过。** [v0.1 测试方案第 3 节](../v0.1/test-plan.zh-CN.md#3-性能和压力用例)的规则适用。每次运行都是一个新进程 `python -m recipe_menu shop 2026-W26 2026-W27`，用 `--data` 指定 PT01 数据文件夹，从启动到退出计时。只有退出码为 0、打印的清单标题行统计 `42 meals, 126 dishes`、并保存了 `shopping\2026-W26+2026-W27.md` 的运行才算数。这样计时的工作确实做了：`shop` 读取了两个菜单和 126 个菜谱，生成了一份清单并保存了它。5 次运行的中位数低于 1 秒时，用例通过，1 秒之上没有余量。测试把 5 次运行的中位数和范围记在发布测试的 JUnit 报告里。以前的版本没有这个用例。发布测试把它的中位数和 v0.1-S32（一周 63 个菜谱）的中位数记在一起，让总结显示第二周的开销。

**PT01 在 v0.3 里仍然成立。** v0.1 的六个 PT01 用例 v0.1-S27 到 v0.1-S32 留在 `version-tests/` 里，在 v0.3 的发布测试里按同样的规则再运行一次。v0.3 修改了其中一个用例计时的代码：F18 修改 `shop`，v0.1-S32 为一周运行它。F17 在每个命令都读取的设置里加一个键。基线是 2026-11-29 在 Troy 的电脑上进行的 v0.2.0 最后一次发布测试，以它的 JUnit 报告记下的数字为准：

| 用例 | 命令 | 中位数 | 5 次运行的范围 |
| --- | --- | --- | --- |
| v0.1-S27 | `check` | 0.835 秒 | 0.827 到 2.188 秒 |
| v0.1-S28 | `list` | 0.782 秒 | 0.779 到 0.790 秒 |
| v0.1-S29 | `show` | 0.161 秒 | 0.158 到 0.169 秒 |
| v0.1-S30 | `search` | 0.781 秒 | 0.770 到 0.794 秒 |
| v0.1-S31 | `menu show` | 0.199 秒 | 0.197 到 0.205 秒 |
| v0.1-S32 | `shop` | 0.211 秒 | 0.209 到 0.227 秒 |

`check` 仍然用掉它那 1 秒的 84%，`list` 和 `search` 用掉 78%。和 v0.2 一样，发布测试把每个中位数和它的基线记在一起。比基线高出 20% 以上的中位数，只要低于 1 秒，仍然通过，发布测试的总结会写出它。

## 4. 设备

| 设备 | 操作系统 | 由谁运行 |
| --- | --- | --- |
| Troy 的电脑 | Windows 11，Windows Terminal 里的 Windows PowerShell 5.1 和 PowerShell 7 | Troy |
| Troy 的电脑 | Windows 11，`recipe-menu` 环境里的 Python 3.13，在发布测试里 | Claude |
| Troy 的手机 | 需求里没有写明。Troy 报告 v0.3-S20 时写明。 | Troy |

## 5. 验收记录

无。

## 6. 修改记录

| 版本 | 日期 | 修改 |
| --- | --- | --- |
| 0.1 | 2026-12-10 | 初稿。 |
| 0.2 | 2026-12-10 | 按 Troy 在 2026-12-10 批准的 F17 和 F18 设计修改。没有原型给出的每一行，场景都引用设计里的文字：v0.3-S05 到 v0.3-S07、v0.3-S14 和 v0.3-S19 里关于避开菜谱的几行，v0.3-S07 里的键 `recent_weeks` 和它的错误，以及 v0.3-S15 里帮助中 `shop` 那一行。v0.3-S11、v0.3-S13、v0.3-S14 和 v0.3-S17 的第一行给相邻的周写一个日期范围，v0.3-S13 步骤 2 给出几周都没有菜时的那一行。“避开的菜谱”这条规则和填餐的各场景写明每个已填的餐里是哪一类菜谱。v0.3-S12 检查 `shop` 写出没有菜单的最早那一周，并且先查找每一周，再读取菜单。新加的 v0.3-S22 检查 8 个不同的周这个上限。“本方案在等设计的地方”改为“设计定下的内容”，本方案也不再把非常多周的清单列为不包括的内容。 |
