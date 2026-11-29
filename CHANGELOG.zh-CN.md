---
troy-doc: "changelog"
lang: "zh-CN"
version: "0.2"
updated: "2026-11-29"
status: "已更新到 v0.2.0。"
mirror-of: "CHANGELOG.md"
---

# 更新日志

## v0.2.0 (2026-11-29)

### 新增

- F14：`recipe-menu menu suggest [WEEK]` 用随机挑选的菜谱填满这一周菜单里每一餐空着的位置，每餐的菜数按设置来，同一周里不会有重复的菜谱。`--tag` 只从带某个标签的菜谱里挑；你已经填好的餐和文件的其他部分保持不变。想换一道菜，就把那一餐清空，再运行一次 `menu suggest`。
- F15：`recipe-menu add` 一行一行地问你新菜谱的内容（ID、名称、份数、标签、食材和步骤），对照目录检查每个回答，回答错了会再问一遍，最后写出新的菜谱文件。
- F16：`recipe-menu edit ID` 用设置里指定的编辑器打开这个菜谱的文件，默认是记事本；等你关闭编辑器后，检查这个菜谱。

### 修改

- F05：帮助里列出了 `menu suggest`、`add` 和 `edit`；`settings.toml` 多了两个键：`dishes`，每餐的菜数（F14），以及 `editor`，`edit` 打开的编辑器（F16）。

### 修复

- B132：在 Windows 上，当设置 `editor` 指向一个不是程序的文件时，`recipe-menu edit` 会卡在“Unsupported 16-Bit Application”对话框后面等待。现在它会马上写出“无法启动编辑器”那一行，并以退出码 1 结束。
- B139：`recipe-menu --version` 仍然显示 `recipe-menu 0.1.0`。现在显示 `recipe-menu 0.2.0`。
- B145：在 Windows 上，`recipe-menu edit` 可能会运行你所在文件夹里和编辑器同名的程序，比如 `notepad.cmd`。现在不带文件夹的编辑器名字只在 `PATH` 里写成完整路径的文件夹中查找。要用当前文件夹里的编辑器，就带上文件夹写，比如 `.\myeditor`。

## v0.1.0 (2026-11-16)

### 新增

- F01：菜谱里的数量可以用中文或英文的单位来写，也可以写“适量”；工具会把质量换算成克、体积换算成毫升，按份数换算、相加，并为购物清单取整。
- F02：每条提示都有英文和中文。语言先看 `--lang`，再看设置，最后用英文；菜谱名缺少所选语言时显示另一种语言。中文在表格里能对齐。
- F03：从数据文件夹读取目录（购物分类、食材和标签，以及它们的中英文名称）和常备清单，并报告其中的错误。
- F04：读取 `recipes/` 里的菜谱文件，包括名称、份数、标签、食材和步骤，并报告每个错误及其文件和位置；缺少一种语言是警告。
- F05：`recipe-menu` 命令，带 `--lang`、`--data`、`--help` 和 `--version`。它找到你的数据文件夹（先看 `--data`，再看 `RECIPE_MENU_DATA`，最后用主文件夹里的 `recipe-menu`），读取设置，并以退出码 0、1 或 2 结束。
- F06：读取 `menus/` 里的周菜单文件，包括各天、各餐、各道菜和份数；`this` 和 `next` 表示某一周。
- F07：`recipe-menu check` 读取每个数据文件，列出错误和警告及其位置。
- F08：`recipe-menu init` 创建数据文件夹，里面有设置、目录、常备清单、一个示例菜谱，以及空文件夹 `menus/` 和 `shopping/`。
- F09：`recipe-menu list` 列出你的菜谱，`--tag` 只保留一个标签；`recipe-menu show ID` 打印一个菜谱，可用 `--servings N` 换算份数。
- F10：`recipe-menu search WORD...` 按菜谱名、食材或标签查找菜谱，中英文都可以。
- F11：`recipe-menu menu new [WEEK]` 创建一周的空菜单文件，`recipe-menu menu show [WEEK]` 把这一周打印成按天和餐排列的表。
- F12：根据一周的菜单生成购物清单：换算、合并、相加、去掉常备食材、按分类分组、取整。
- F13：`recipe-menu shop [WEEK]` 用所选语言打印这一周的购物清单，并保存为勾选清单 `shopping/<week>.md`，可以在手机上打勾。

### 修改

无

### 修复

无
