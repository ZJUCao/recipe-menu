---
troy-doc: "F16-design"
lang: "zh-CN"
version: "2.1"
updated: "2026-11-29"
status: "Troy 已于 2026-11-29 批准"
mirror-of: "design.md"
---

# F16 修改菜谱：接口设计

## 1. 功能

- 编号和名称：F16 修改菜谱
- 需求：[docs/requirements.zh-CN.md](../../requirements.zh-CN.md#4-功能点)
- 硬依赖：F05
- 软依赖：F07

## 2. 接口

F16 在 `src/recipe_menu/commands/edit/` 里构建命令模块 `edit`（[架构 3](../../architecture.zh-CN.md#3-模块)）。`recipe_menu.commands.edit` 导出一个名称 `EDIT_COMMAND`（2.1），它的 `__init__.py` 在 `__all__` 里列出它。你输入的命令是 `recipe-menu edit ID`（2.2）。它的提示放在 `src/recipe_menu/commands/edit/messages.py` 里，只在模块内部使用（架构 8）。模块背后的其他文件由开发工程师决定。F16 在它的 mock PR 里把 `EDIT_COMMAND` 加进 `src/recipe_menu/cli/_commands.py` 的 `COMMANDS`，放在 `ADD_COMMAND` 之后（选择 1）。这一项是命令功能对命令列表唯一的改动（架构 4，F05 设计 2.9）。F16 还按架构 5.1 的计划，给 `settings` 加上设置 `editor`：字段 `Settings.editor`（3.1）和 `read_settings` 的键 `editor`（3.2）。它不改动其他已实现的接口。`edit` 按各自设计的规定使用 F15 的 `Context.input`、`check_recipe` 和 `problem_block`，以及 F14 的 `read_file_text`；它不给 `Context` 加字段，也不给 `main` 加参数（选择 10）。F16 原型 `docs/prototypes/F16-edit.md` 展示了这个命令。F07 和 F15 为 F16 做的计划仍然成立：`edit` 用 `check_recipe` 检查菜谱，用 `problem_block` 写出它的问题，`problem_block` 的缩进就是原型里的缩进（F07 设计第 2 节，F15 设计第 2 节）。

下表把需求的每一部分对应到满足它的接口。

| 需求的说法 | F16 提供的接口 |
| --- | --- |
| `recipe-menu edit ID` 用设置里指定的编辑器打开这个菜谱的文件，默认用记事本（[需求 4](../../requirements.zh-CN.md#4-功能点)）。 | `recipe-menu edit`（2.2），以及 `EDIT_COMMAND`（2.1）。设置 `editor` 写出程序和它的选项，设置里没写时是 `notepad`（选择 3，3.1，3.2）。`edit` 找到这个程序，并把 `recipes/<id>.toml` 的完整路径作为最后一个参数启动它（选择 4）。 |
| 它等到你关闭编辑器。 | `edit` 等到它启动的程序结束（选择 5）。那个程序马上就结束、菜谱也没有变时，比如记事本在已经打开的窗口里打开这个文件时，`edit` 等你按 Enter（选择 6，D 点）。 |
| 然后检查这个菜谱。 | 再列一次 `recipes/`，然后是 `check_recipe`，以及原型里的报告：一个空行、计数行、`problem_block` 的各块，有错误时再加一行结尾（选择 7）。 |
| `add` 和 `edit` 复用 `check` 来检查一个菜谱（[架构 3](../../architecture.zh-CN.md#3-模块)）。 | F15 的 `check_recipe` 和 `problem_block`（F15 设计 3.4 和 3.5）。 |
| 在 v0.2，F16 给 `settings.toml` 加上编辑器（[架构 5.1](../../architecture.zh-CN.md#51-数据文件)）。 | `Settings.editor` 和键 `editor`（3.1 和 3.2）。 |

下面每个接口都遵守这些规则：

- `edit` 在包内只引用 `app`、`lang`、`text`、`datafile`、`recipes` 和 `check`。架构 3 里它那一行允许这些模块，`edit --> check` 是架构 4 里的一个箭头。它既不需要 `units`、`catalog`、`settings`、`menus`，也不需要 `shopping`：它通过 `context.settings.editor` 读取编辑器（[架构 3](../../architecture.zh-CN.md#3-模块) 和 [4](../../architecture.zh-CN.md#4-依赖规则)）。
- `edit` 只通过 `list_recipe_ids`、`read_file_text` 和 `check_recipe` 访问数据文件夹，这些函数都通过 `datafile` 工作（架构 8）。它不写任何文件：修改菜谱的是编辑器，`edit` 只读它。它只写入 `context.out` 和 `context.err`，只在选择 6 的提示处读 `context.input`。它启动一个程序，也就是编辑器，用 `subprocess.Popen` 启动，用 `shutil.which` 找到它。对于不带文件夹部分的程序，它从进程的环境里读取 `PATH`，只在 `PATH` 里写成完整路径的文件夹中找，从不在当前文件夹里找（选择 4）。在 Windows 上，它在启动期间给自己线程的错误模式加上一个标志，让 Windows 遇到它启动不了的程序时不弹出对话框（选择 4）。C 点要求架构给出允许启动程序的规则，F 点要求架构写明允许修改错误模式的内容（选择 9）。它不保存状态。
- 读取函数遇到坏数据从不抛异常（[架构 6](../../architecture.zh-CN.md#6-错误处理)）。`edit` 在列表的第一个错误处用 `first_error` 和 `stop_at_error` 停下（F05 设计 2.8）。找不到编辑器、无法启动编辑器或编辑器出错结束，都不是数据里的错误：`edit` 往错误流写一行，并给出 1。只有 ID 违反 `is_recipe_id` 的规则时，`run` 才抛出 `UsageError`，这发生在它读任何文件之前（选择 2）。Ctrl+C 产生的 `KeyboardInterrupt` 继续传给 `cli`，`cli` 给出 130（选择 5）。`edit` 只捕获 `Popen` 的 `OSError`，以及它分段等待时的 `subprocess.TimeoutExpired`。修改错误模式时，它不捕获任何异常。传到 `cli` 的任何其他异常都是 bug。
- `EDIT_COMMAND` 是冻结的 `Command` 值（F05 设计 2.5）。F16 不增加值类型。`Settings.editor` 是 `str` 组成的元组（3.1）。
- 文档注释只用英文（R05），troy-check 会拒绝其中的汉字。所以文档注释用英文描述提示，从不引用它的中文模板。中文只出现在字符串字面量里。
- F16 的接口都没有性能指标。PT01 不为 `edit` 计时（[需求 7.1](../../requirements.zh-CN.md#71-性能指标)）。选择 12 说明 F16 给其他每个命令的启动增加了什么。`run` 调用单一用途的内部函数（R04）。

这份设计做了以下选择。2.2 和第 3 节给出它们的规则。

1. **一个命令，在帮助里紧接在 `add` 之后。** 按 F15 设计第 2 节的计划，F16 把 `EDIT_COMMAND` 加在 `COMMANDS` 里 `ADD_COMMAND` 的后面。所以 `COMMANDS` 变成 `(INIT_COMMAND, CHECK_COMMAND, LIST_COMMAND, SHOW_COMMAND, SEARCH_COMMAND, ADD_COMMAND, EDIT_COMMAND, MENU_NEW_COMMAND, MENU_SHOW_COMMAND, MENU_SUGGEST_COMMAND, SHOP_COMMAND)`。处理菜谱的几个命令放在一起：`list`、`show`、`search`、`add` 和 `edit`。`edit` 有 `FolderUse.READ`，所以数据文件夹不存在或设置有错误时，`cli` 不运行它（F05 设计 2.5），这是 v0.2-S14 第 6 步的要求。它声明必需的参数 `ID`，和 `show` 一样，两种语言里都叫 `ID`，不声明选项。所以两种语言里它的用法都是 `edit ID`，占 7 列。`menu suggest [WEEK]` 占 19 列，仍是最宽的第一格，所以两种语言里两张表的第二列仍从第 24 列之后开始。`edit` 那一行让它下面的各行往下移一行，帮助的其他行都不变。帮助共 24 行（2.1）。已验收功能的测试都不依赖 `add` 后面的那一行（第 3 节）。
2. **ID，以及 `edit` 启动编辑器之前读什么。**
   - `edit` 在读任何文件之前用 `is_recipe_id` 检查 `ID`（F04 设计 2.4）。违反规则的值，比如 `Mapo`、`../rice`、`""` 或 `con`，给出 `UsageError(NOT_A_RECIPE_ID, None, id=value)`，`cli` 以 2 退出，和 `show` 一样（F09 设计，选择 7）。这条提示已经说了该运行什么，所以它不带提示行（ADR-0008）。
   - 然后 `edit` 用 `list_recipe_ids` 列出 `recipes/`。列表的第一个错误会让 `edit` 用 `stop_at_error` 停下，就像它让 `show` 和 `add` 停下一样（F09 设计，选择 2）。所以像 `recipes\Rice Bowl.toml` 这样的条目也会让 `edit` 停下。列表里没有这个 ID 时，`edit` 往错误流写 `UNKNOWN_ID`，并给出 1。这就是原型“An unknown ID”里的那一行，也是 `show` 遇到未知 ID 时的那一行（F09 设计 2.4）。`edit` 拿 ID 和列表里的 ID 逐字比较，所以 Windows 和 Linux 的结果相同。所以 `edit` 从不为 `tomato-egg` 打开 `Tomato-Egg.toml`，而 `read_recipe` 在 Windows 上会这样做（F15 设计 3.4）。
   - `edit` 自己保留一份 `NOT_A_RECIPE_ID` 和 `UNKNOWN_ID`，文字和 `show` 的相同，因为架构 3 不允许 `edit` 引用 `browse`，而 `browse` 把它们留在内部（选择 13）。
   - 编辑器启动之前，`edit` 只读列表和这个菜谱文件的文字，后者用 `read_file_text` 读，供选择 6 使用。它不读目录、常备清单、菜单，也不读别的菜谱。`cli` 已经读了设置（F05 设计 2.10），`edit` 从 `context.settings` 取编辑器。目录只在编辑器之后由 `check_recipe` 读一次。编辑器开着的时候你可能修改目录，而且目录里的错误不应该让你打不开菜谱。所以目录有错误时，编辑器之前什么也不会停下，编辑器之后的检查会写出这个错误（选择 7）。
3. **设置 `editor`**（3.1 和 3.2）。
   - `settings.toml` 可以有键 `editor`，它的文字写出一个程序和它的选项，比如 `editor = "code --wait"`。没有这个键时，编辑器在每个系统上都是 `notepad`。所以 `Settings.editor` 默认是 `("notepad",)`，文件里写 `editor = "notepad"` 得到的设置也一样。
   - 这段文字按一条规则拆成词，Windows 和 Linux 上相同。英文双引号以外的空白把词分开。一个英文双引号开始或结束一个带引号的部分，它本身不属于词，所以带空格的路径放在英文双引号里。一个词可以把带引号的部分和普通部分连在一起，比如 `--file="a b"`；单独的 `""` 是一个空词。其他每个字符都代表它自己，包括 `\` 和 `'`，所以 Windows 路径在值里不需要转义。没有字符能转义英文双引号，所以词里不能有它，Windows 上的路径也不会有它。空白指 `str.isspace` 认为是空白的字符，和 `str.strip` 去掉的一样。第一个词是程序，其他词是它的选项。

     | `settings.toml` 里的那一行 | `Settings.editor` |
     | --- | --- |
     | 没有键 `editor` | `("notepad",)` |
     | `editor = "notepad"` | `("notepad",)` |
     | `editor = "code --wait"` | `("code", "--wait")` |
     | `editor = "  code   --wait  "` | `("code", "--wait")` |
     | `editor = '"C:\Program Files\Notepad++\notepad++.exe" -multiInst -nosession'` | `("C:\Program Files\Notepad++\notepad++.exe", "-multiInst", "-nosession")` |
     | `editor = 'code --file="a b"'` | `("code", "--file=a b")` |
     | `editor = 'code ""'` | `("code", "")` |

   - TOML 把英文双引号里文字中的 `\` 当作转义，所以 `editor = "C:\Program Files\..."` 是语法错误，`read_toml` 会连同它所在的行一起报告（F03 设计 2.3）。那条提示已经说了要把文字放在单引号里。TOML 文字放在单引号里时，每个 `\` 都保持原样，就像上表第五行那样。
   - 错误的值是 `editor` 这个位置上的错误，和其他键一样。不是文字的值给出 `NOT_A_TEXT`，空的或只有空白的文字给出 `EMPTY_TEXT`，两者都是 `datafile` 的提示（F03 设计 2.10），由 `read_text` 给出（F04 设计 3.2）。文字在带引号的部分里结束、第一个词是空的（比如 `'"" --wait'`），或者某个词里有 U+0000 时，给出 `EDITOR_NOT_A_COMMAND`。最后一种情况让 `subprocess` 不会因为空字符抛出 `ValueError`。
   - 设置里有错误时，除了 `check` 和 `init`，每个命令都会停下（F05 设计 2.5）。所以错误的 `editor` 也会让 `list` 和 `show` 停下，就像错误的 `dishes` 一样（F14 设计 3.2），`check` 会报告它。
   - 文件顶层的键是 `language`、`meals`、`servings`、`dishes` 和 `editor`，按这个顺序，所以 `UNKNOWN_KEY` 列出这五个键。
   - `init` 写设置文件时不写这个键，就像它不写 `dishes` 一样（F14 设计，选择 5）。所以 F16 不改动 `init` 写的任何文件，v0.1-S01、v0.1-S02 和 v0.1-S13 都成立，和 v0.2 测试计划预期的一样。
4. **`edit` 怎样找到并启动编辑器**（C 点）。
   - `program` 是 `context.settings.editor` 的第一个词，其他词是它的选项。`edit` 用 `shutil.which` 找这个程序，有两种找法。`os.path.dirname(program)` 不为空时，程序带文件夹部分，这和 `shutil.which` 用的判断相同。`edit` 不用 `pathlib` 判断文件夹部分：`Path("./ed")` 会去掉 `./`，这样 `./ed` 就会走 `PATH` 的查找。
   - 带文件夹部分的程序，比如每个系统上的 `tools/ed` 或 `./ed`，以及 Windows 上的 `C:\Tools\ed.exe`、`.\ed` 或 `C:ed`，用 `shutil.which(program)` 在那个路径上找，相对路径从当前文件夹算起。所以只有设置写出了文件夹部分时，比如 `.\ed`，当前文件夹里的程序才会运行。
   - 不带文件夹部分的程序，比如 `notepad` 或 `code`，只在 `PATH` 里写成完整路径的文件夹中找，按 `PATH` 的顺序。每次查找编辑器时，`edit` 读取 `os.environ.get("PATH")`，按 `os.pathsep` 把它分开，所以测试用 `monkeypatch` 设置 `PATH`。它跳过 `Path(entry).is_absolute()` 为假的每个条目：空条目、`.` 或 `bin` 这样的相对条目、用双引号括起来的条目（以前 `shutil.which` 在那里也找不到东西），以及 Windows 上的 `C:tools` 和 `\tools`。对每个完整路径的文件夹，它按顺序调用 `shutil.which(str(Path(folder, program)))`，第一个不是 `None` 的结果就是 `found`。`PATH` 没有设置或为空时，`edit` 不在任何文件夹里找。它不拿任何默认值代替 `PATH`，比如 `os.defpath` 或 `os.get_exec_path()`：在 Windows 上，`os.defpath` 是 `.;C:\bin`，`PATH` 没有设置时 `os.get_exec_path()` 给出的就是它。
   - 所以 `edit` 从不把不带文件夹部分的名字交给 `shutil.which`，也从不在当前文件夹里找这样的程序。这条规则在 Windows 和 Linux 上相同，不管 `NoDefaultCurrentDirectoryInExePath` 怎么设，所以你运行 `edit` 的那个文件夹里的 `notepad.cmd` 这类文件，从不代替编辑器运行（bug #145，ADR-0015）。`PATH` 里的相对条目或空条目也不再能找到编辑器，在 Linux 上也是这样。
   - 在每个位置上，`shutil.which` 仍然按系统的规则找。在 Windows 上，它逐个尝试 `PATHEXT` 里的扩展名，所以 `code` 能找到 `code.cmd`，`stand-in-editor` 能找到 `stand-in-editor.cmd`。在 Linux 上，它找你有权运行的文件，包括以 `#!` 开头的脚本。对完整路径的文件夹，`shutil.which` 给出完整路径。哪里都没有这个程序时，`edit` 往错误流写 `EDITOR_NOT_FOUND`，并给出 1。
   - 默认的 `notepad` 在 Windows 上找到 `C:\Windows\System32\notepad.exe`，在任何文件夹里都是这样，在有 `notepad.cmd` 的文件夹里也是这样。2026-11-29，Troy 电脑上的 `PATH` 有 33 个条目，没有一个是相对条目或空条目，所以 `edit` 找到的 `notepad.exe` 和 `code.cmd` 和 bug #145 修复之前一样（ADR-0015）。Linux 上没有 `notepad`，所以在那里没有这个键时 `edit` 给出 `EDITOR_NOT_FOUND`，这条提示会说怎样写出一个编辑器。CI 在 Linux 上运行，没有测试需要记事本（选择 10）。
   - `edit` 用 `subprocess.Popen` 启动列表 `[found, *options, str(path)]`，其中 `found` 是 `shutil.which` 给出的结果，`path` 是 `context.folder.recipe_file(recipe_id)`，也就是这个菜谱文件的完整路径。无论它的文件夹里有什么空格，这个文件总是最后一个参数，而且是一个参数。`Popen` 不带 `shell`、`env`、`cwd`，也不带流。所以编辑器得到 `recipe-menu` 的环境、当前文件夹和控制台，就像你在 PowerShell 里输入它的名字一样。有自己窗口的编辑器，比如记事本或 VS Code，不使用控制台。
   - 在 Windows 上，`Popen` 把命令行交给 `CreateProcess`；它拿到 `.cmd` 或 `.bat` 文件的完整路径时，会自己通过 `cmd.exe` 运行这个文件。所以 `code.cmd` 和测试计划里的 `stand-in-editor.cmd` 不用 `shell=True` 也能启动。`cmd.exe` 按它自己的规则读批处理文件的参数，并展开其中的 `%NAME%`，所以数据文件夹的路径里有 `%` 时，批处理编辑器得到的路径会变。`.exe` 编辑器得到的每个参数都和写的一样。
   - 在 Windows 上，`CreateProcess` 拿到一个不是程序的文件时，比如一个名为 `bogus.exe` 的文本文件，会弹出一个模态对话框“Unsupported 16-Bit Application”。`Popen` 这时一直等到有人点击这个对话框，然后才抛出 `OSError`（bug #132）。调用 `CreateProcess` 的那个线程的错误模式里有 `SEM_FAILCRITICALERRORS`（`0x0001`）时，Windows 不弹出这种对话框。PowerShell 和 cmd 启动 `recipe-menu` 时不带这个标志，Git Bash 会把它传下去，所以只有一部分运行会出现这个对话框。Linux 马上抛出带 `ENOEXEC` 的 `OSError`，不弹框。
   - 所以 `edit` 每次启动编辑器时都读取 `win_dll = getattr(ctypes, "WinDLL", None)`。只有 Windows 上的 `ctypes` 才有 `WinDLL`。`win_dll` 是 `None` 时，`edit` 只做下面的第 4 步。否则它按这个顺序做这些步骤：
     1. `kernel32 = win_dll("kernel32")`。
     2. `old = kernel32.GetThreadErrorMode()`。
     3. `kernel32.SetThreadErrorMode(old | SEM_FAILCRITICALERRORS, None)`，其中 `SEM_FAILCRITICALERRORS` 是 `edit` 的内部常量，值为 `0x0001`。线程原有的其他标志都保留。
     4. 为选择 6 读取 `time.monotonic()`，然后用上面的列表调用 `subprocess.Popen`。
     5. `Popen` 一返回或一抛出异常，在 `edit` 写出任何一行之前：第 3 步给出的值不是 0 时，调用 `kernel32.SetThreadErrorMode(old, None)`。

     所以第 5 步放在一个只包住 `Popen` 调用的 `try` 的 `finally` 里，这个 `try` 位于捕获其 `OSError` 的那个 `try` 里面。如果放在捕获 `OSError` 的那个 `try` 的 `finally` 里，它要等 `edit` 写出 `EDITOR_NOT_STARTED` 之后才运行。`Popen` 不放在 `with` 语句里，因为 `Popen.__exit__` 会不带超时地等待，而每次等待都要带选择 5 的超时。

     `edit` 传入 Python 的 `int` 值和 `None`，不设置 `argtypes`，也不设置 `restype`。这些模式值放得进 `int`，`None` 传入的是空指针，`SetThreadErrorMode` 不需要给出原来的模式时就接受空指针。这样，Windows 启动不了的程序会让 `Popen` 马上抛出 `OSError`，`edit` 写出 `EDITOR_NOT_STARTED`，和 Linux 上一样。
   - `edit` 修改的是自己线程的错误模式，不是进程的错误模式。`SetErrorMode` 会修改整个进程的模式，而子进程继承的是进程的模式。子进程不继承线程的模式，所以编辑器启动时的错误模式和不做这个修改时一样。产品经理于 2026-11-29 在 Troy 的电脑上检查过这一点，用的是 Windows 11 和 Python 3.14。设置了线程的模式之后，用 `Popen` 启动一个名为 `bogus.exe` 的文本文件，0.01 秒内就抛出了 `winerror` 为 216 的 `OSError`，没有弹出对话框。进程的模式 `GetErrorMode()` 一直是 0，`SetThreadErrorMode(old, None)` 把线程的模式改了回去。不做这个修改时，对话框弹了出来，`Popen` 一直在等。那次检查把线程的模式直接设成只有 `SEM_FAILCRITICALERRORS`。第 2 步和第 3 步则是把这个标志加到线程已有的模式上。
   - 第 3 步给出 0 时，Windows 没有改动线程的模式。这时 `edit` 照样启动编辑器，跳过第 5 步，也不写出任何关于它的内容（E 点）。这时 Windows 启动不了的程序可能会像 bug #132 修复之前那样弹出对话框，你点击之后 `edit` 写出 `EDITOR_NOT_STARTED`。`edit` 不管第 5 步的结果。那次调用失败时，线程会一直带着这个标志，直到 `recipe-menu` 结束，编辑器不会继承它。
   - `edit` 不捕获第 1、2、3 和 5 步的任何异常。每个 Windows 进程都已经加载了 `kernel32`，这两个函数用返回值报告失败。所以 `edit` 仍然只捕获 `Popen` 的 `OSError`，以及它分段等待时的 `subprocess.TimeoutExpired`。
   - 测试通过设置 `ctypes.WinDLL` 在 Linux 上检查这些步骤（选择 10）。它不能改为设置 `sys.platform`：`shutil.which` 每次调用都读取 `sys.platform`，所以在 Linux 上它会像在 Windows 上那样找编辑器。
   - `Popen` 抛出 `OSError` 时，比如没有访问权限，或者文件不是 Windows 能运行的程序，`edit` 往错误流写 `EDITOR_NOT_STARTED`，带上系统给出的原因（和 `datafile` 一样，是 `error.strerror`，没有时是异常类型的名称），并给出 1。
   - 编辑器启动之后，`edit` 写出第一行，并调用 `context.out.flush()`，让这一行在编辑器开着的时候就显示出来。`context.settings.editor` 是 `("notepad",)` 时，这一行是原型里的 `OPENED_IN_NOTEPAD`；否则是 `OPENED_IN_EDITOR`，带上设置里写的程序，比如 `Opened recipes\mapo-tofu.toml in "code". Close the editor when you are done.`。`edit` 在启动之后才写这一行，所以它从不说自己打开了一个没能打开的文件。在控制台里运行的编辑器可能会盖住这一行。
   - `edit` 在启动编辑器的那个内部函数里引用 `subprocess`、`shutil` 和 `ctypes`（选择 12）。它以 `subprocess.Popen`、`shutil.which` 和 `getattr(ctypes, "WinDLL", None)` 的形式调用它们，所以测试可以用 pytest 的 `monkeypatch` 替换其中每一个（选择 10）。ruff 会标出 `Popen` 的调用（`S603`）和函数里的引用（`PLC0415`），所以这几行各带一条写明理由的 `noqa` 注释，就像代码对 `S311` 做的那样。`import ctypes` 在每个系统上都需要 Python 的 `_ctypes` 扩展，包括 Linux，尽管 `edit` 在那里用不到 `ctypes` 的任何东西。设计假定它存在：项目环境里的 Python 和 WSL 里的 Python 都有它。在没有它的 Python 上，`edit` 启动编辑器时会以回溯信息结束。
5. **等待编辑器，以及 Ctrl+C。**
   - `edit` 等到它启动的程序结束。它在循环里用 `Popen.wait(timeout=0.5)` 等待，程序一结束这个调用就返回。在 Windows 上，Python 等待进程时不会因为 Ctrl+C 醒来；每次等半秒，就能让 Ctrl+C 在两个系统上都生效。
   - `edit` 等待时按 Ctrl+C 会抛出 `KeyboardInterrupt`，`edit` 不捕获它。`cli` 给出 130，不再写出任何东西（架构 6，F05 设计 2.10）。`edit` 不会关掉编辑器：`Popen.wait` 像 Python 在 Ctrl+C 之后做的那样，给编辑器四分之一秒结束，然后让它继续运行。所以编辑器连同你输入的内容一直开着，你保存过的仍然保存着，也不运行检查。在控制台里运行的批处理编辑器，比如 `code.cmd`，也会收到 Ctrl+C，`cmd.exe` 这时可能会问是否终止批处理作业。
   - 程序结束时的退出码不是 0 时，`edit` 往错误流写 `EDITOR_FAILED`，带上这个退出码，不做检查，并给出 1。这样的退出码说明编辑器没有按设置的意思运行，比如选项写错了。记事本和 `code --wait` 都以 0 结束。
6. **马上就结束的编辑器**（D 点）。在 Windows 11 上，记事本可能把文件作为已经打开的窗口里的一个标签页打开。这时 `edit` 启动的 `notepad.exe` 把文件交出去后马上就结束，你还什么都没改。不带 `--wait` 的 `code` 也一样。
   - 程序在 `edit` 启动它之后不到 2 秒就以退出码 0 结束，而且 `read_file_text` 这时给出的结果和启动之前一样（选择 2）时，`edit` 认为这是这样一次交接。它写出提示 `QUICK_EXIT`（结尾不换行），调用 `context.out.flush()`，然后从 `context.input` 读一行，和 `add` 读回答的方式一样（F15 设计，选择 4）。`context.input.isatty()` 为假时，`edit` 接着写出读到的那一行（去掉末尾的 LF）和一个换行；输入结束时只写一个换行。不管这一行是什么，输入结束时也一样，`edit` 都接着做检查。
   - 所以你先看到第一行，然后是这个提示。你在记事本里保存这个菜谱，愿意的话关掉它的标签页，然后按 Enter。接着 `edit` 检查这个菜谱。
   - 改过文件的编辑器，比如 v0.2-S12 里的替身，或者启动 2 秒以后才结束的编辑器，走普通的路，`edit` 马上做检查。只有你本来就不想改、在记事本启动后 2 秒内没改就关掉它时，才会看到这个提示，这时按一次 Enter 就接着做检查。
   - `edit` 用 `time.monotonic()` 计这 2 秒，从调用 `Popen` 之前一刻（设置了选择 4 的错误模式之后）算到等待结束。这是一段时长，不是今天的日期，所以架构 8 没有把它交给 `cli`。测试可以用一个马上结束（改或不改文件）或者等 2 秒以上的替身，分别走到这条规则的两边。
   - 在提示处按 Ctrl+C 给出 130，和在 `add` 的问题处一样。
7. **编辑器之后的检查。**
   - `edit` 再用 `list_recipe_ids` 列一次 `recipes/`，因为编辑器或者你可能删除了文件，或给它改了名。这次列表的第一个错误会让 `edit` 用 `stop_at_error` 停下，和编辑器之前一样。所以在 Windows 上，文件改名成 `Mapo-Tofu.toml` 时，`edit` 会带着这个名称的错误停下。列表里不再有这个 ID 时，`edit` 往错误流写 `GONE`，并给出 1。所以 `check_recipe` 得到的是编辑器结束之后那次列表里的 ID，这是 F15 设计 3.4 的要求。
   - 然后 `check_recipe(context.folder, recipe_id)` 给出问题：先是目录的错误，再是这个菜谱的问题（F15 设计 3.4）。无论退出码是几，`edit` 都把报告写到输出流，因为它是一次检查的报告，这是 v0.2 测试计划的规则“The report of `add` and `edit`”说的（架构 6）。
   - 报告是一个空行、计数行、错误的 `problem_block`、然后是警告的 `problem_block`（F15 设计 3.5），有错误时再加结尾一行。没有问题时计数行是 `CHECKED_CLEAN`，只有警告时是 `CHECKED_WARNINGS`，有错误时是 `CHECKED_PROBLEMS`。每个错误都在这个菜谱的文件里时，结尾一行是 `EDIT_AGAIN`，和原型一样。有错误在别的文件里时，比如目录读不出来，结尾一行是 `FIX_AND_CHECK`，因为修改菜谱改正不了它。
   - 有问题是错误时，`edit` 给出 1，否则给出 0，因为警告从不改变退出码（架构 6）。
   - `edit` 自己从不写这个菜谱，也不写别的任何文件。只有编辑器修改文件，所以 v0.2-S15 和 v0.2-S16 看到的只是编辑器做的修改。
8. **各行怎样写出文件名**（B 点）。第一行写出这个菜谱文件相对于数据文件夹的路径，也就是 `str(context.folder.relative(path))`，比如 Windows 上的 `recipes\mapo-tofu.toml` 和 Linux 上的 `recipes/mapo-tofu.toml`，和原型的写法一样。报告和 `stop_at_error` 的各行是问题，它们也这样写出各自的文件（架构 6）。`edit` 的其他行都不写文件名：`UNKNOWN_ID`、`GONE`、`EDIT_AGAIN` 和各个计数行写的是 ID，关于编辑器的各行写的是设置里的程序。架构 6 规定，不是问题的提示用完整路径写出文件，ADR-0009 要求其他每种情况各自修改架构 6。所以第一行需要一次这样的修改，就像 `menu suggest` 的换菜那一行一样（ADR-0011）。两种做法下，编辑器得到的都是完整路径。
9. **启动程序，以及架构**（C 点和 F 点）。架构 4 说只有 `cli` 接触外部世界，架构 8 列出只有 `cli` 读取的东西，其中包括环境变量。两处都没有说到启动另一个程序。`edit` 启动编辑器。为了找到它，`edit` 从进程的环境里读取 `PATH`，在 Windows 上 `shutil.which` 还从那里读取 `PATHEXT`；编辑器得到这个环境、当前文件夹和控制台。需求要的正是这个程序。按 C 点的做法 1，架构 8 增加一条规则：`edit` 启动设置里指定的编辑器并等它结束，其他模块都不启动程序。架构师在 F16 的 mock PR 之前，用一个 `[docs]` PR 把这条规则写进架构 4 和 8，并写一份 ADR。“不联网”这条规则仍然成立：这个工具从不使用网络，编辑器是你自己选的程序，比如 VS Code，它可能会联网。
   - 选择 4 里为 bug #132 加上的错误模式修改，是启动编辑器的一部分。它只在调用 `Popen` 期间修改 `edit` 所在线程的错误模式。它不改变编辑器得到的命令行、环境、当前文件夹、控制台和错误模式。但它超出了架构现有写法里的四处。架构 4 对“只有 `cli` 接触外部世界”这条规则的唯一例外说，`edit` 在进程的 `PATH` 上找到编辑器，启动它，并等它结束，没有提到调用 Windows。架构 8 的规则“程序”给出了做法：`shutil.which`、不带 shell 的 `subprocess.Popen`、每半秒一次的等待，以及只在启动编辑器的函数里引用 `subprocess` 和 `shutil`。它既没有提到 `ctypes`，也没有提到调用 Windows 或错误模式。架构 10 的“命令启动的程序”一项，既没有提到替换 `ctypes.WinDLL` 的测试，也没有提到手动检查对话框确实不再弹出。ADR-0013 的决定给出的做法和引用与架构 8 相同，它的背景列出了启动接触外部世界的三种方式，其中没有这一种。
   - 所以 F 点问 Troy 是否把这项修改写进架构。按 F 点的做法 1，架构师在这个 bug 的测试 PR 之前，用一个 `[docs]` PR 把它写下来，和 C 点的做法 1 一样；Troy 把那个 PR 和这份设计一起批准。在那个 PR 里，架构 4 的例外写明错误模式这一步。架构 8 的规则“程序”写明：`edit` 只在启动编辑器的函数里引用 `ctypes`，用 `getattr` 读取 `ctypes.WinDLL`，只调用 `kernel32` 的 `GetThreadErrorMode` 和 `SetThreadErrorMode`，从不调用 `SetErrorMode`；其他模块都不引用 `ctypes`。架构 10 写明：这项修改的测试通过 `monkeypatch` 替换 `ctypes.WinDLL`，只有在 Windows 上手动检查才能看出对话框确实不再弹出。一份新的 ADR 记录这个决定、它权衡过的做法和它的后果。ADR-0013 仍是已接受。架构 6 不需要修改，因为它对命令启动的程序的那一行仍然成立。
   - `ctypes` 是标准库模块（ADR-0001），所以 R16 没有要审查的。
   - 针对 bug #145，架构 4、6、8 和 10 以及 ADR-0015 给出了选择 4 的查找方式：`edit` 自己从进程的环境里读取 `PATH`，对于不带文件夹部分的程序，只在 `PATH` 里写成完整路径的文件夹中找，从不在当前文件夹里找。Troy 于 2026-11-29 随架构 8.0 接受了 ADR-0015。ADR-0013 仍是已接受，ADR-0015 撤回 ADR-0013 的影响 5，那一条接受了 Windows 上对当前文件夹的查找。这种查找不增加模块、包内引用或依赖：`os` 和 `pathlib` 都是标准库模块（ADR-0001）。
10. **测试，以及 CI 上的编辑器。** 没有测试启动记事本、VS Code 或任何其他真正的编辑器，也没有测试需要控制台。
    - 测试在 `settings.toml` 里用完整路径写出一个替身编辑器：测试自己的 Python，即 `sys.executable`，以及一个按测试要求修改文件后就结束的脚本。它不打开窗口，也不读控制台，所以能在没有控制台的 CI 上运行。它得到 pytest 捕获的那些流。
    - 测试默认情况（没有键 `editor`）时，用 `monkeypatch` 设置 `PATH`：设成一个空文件夹，测 `EDITOR_NOT_FOUND`；或者设成一个放着名为 `notepad` 的替身的文件夹，替身在 Windows 上是 `notepad.cmd`，在 Linux 上是一个可执行脚本。它还用 `monkeypatch.chdir` 换到一个空的临时当前文件夹，让带相对文件夹部分的程序从这个文件夹算起，而不是从仓库算起。对于不带文件夹部分的程序，`edit` 从不搜索当前文件夹（选择 4），所以这个空文件夹不再是为了防止这种搜索。
    - 测试查找方式时，在当前文件夹里放一个和编辑器同名的替身，比如 `notepad`，并检查对于不带文件夹部分的程序，`edit` 从不运行它。测试分别在两种情况下检查：用 `monkeypatch.delenv` 删除 `NoDefaultCurrentDirectoryInExePath`；以及 `PATH` 里有相对条目（比如 `.`）和空条目，它们在 Linux 上也会找到当前文件夹，所以 CI 会运行这项检查。这时运行的是 `PATH` 里完整路径文件夹中的同名替身；`./notepad` 在两个系统上都运行当前文件夹里的那个。
    - 需要 `Popen` 抛出 `OSError`，或者需要等待时抛出 `KeyboardInterrupt` 的测试，用 `monkeypatch` 替换 `subprocess.Popen`（选择 4）。
    - 测试选择 4 的错误模式修改时，用 `monkeypatch` 设置 `ctypes.WinDLL`，并带上 `raising=False`，因为 Linux 上的 `ctypes` 没有 `WinDLL`。所以同一个测试在 Linux 和 Windows 上都能运行，CI 也会运行它。`WinDLL` 的替身接受唯一的参数 `"kernel32"`，给出一个 `kernel32` 的替身，它保存一个模式（一个 `int`）。它的 `GetThreadErrorMode()` 给出这个模式。它的 `SetThreadErrorMode(mode, None)` 保存 `mode` 并给出 1；测试让它失败时，它什么也不保存，并给出 0。抛出异常的 Popen 或观察用的 Popen 在 `edit` 调用它时读取这个模式。所以测试能看到 `Popen` 运行期间线程的模式，以及 `edit` 结束之后的模式。初始模式里带另一个标志（比如 `0x8000`）时，可以看出 `edit` 是加上自己的标志并保留其他标志。用 `monkeypatch.delattr` 并带 `raising=False` 删除 `ctypes.WinDLL` 的测试，在两个系统上都会看到 `edit` 不修改错误模式就调用 `Popen`。
    - 所以 `edit` 不需要 `Context` 的新字段，也不需要 `main` 的新参数。逐字比较 `Context` 各字段名称的 F15-T03 仍然成立。版本测试按 v0.2 测试计划的规则“The stand-in editor”，把 `stand-in-editor.cmd` 所在的文件夹放到进程的 `PATH` 上。它们把这个文件夹以完整路径放在最前面，所以 `edit` 仍然找得到这个替身（ADR-0015）。
11. **提示里的数字。** `edit` 的提示显示 ID（它符合 `is_recipe_id`）、问题的个数，以及编辑器的退出码。退出码是系统给出的数：在 Windows 上最多 10 位，在 Linux 上因信号结束时是一个小的负数。文件里的问题只通过 `stop_at_error` 和 `problem_block` 进入输出，而读取函数把文件里的数字限制在 15 位以内，或者显示文件里的原文（F04 设计，选择 2）。所以 `edit` 的提示都碰不到 F02 的 4,300 位限制（F02 设计 2.3）。
12. **速度。** 没有性能指标提到 `edit`。在 PT01 的数据文件夹上，它列两次 1,000 个条目，读 300 种食材的目录和一个菜谱，所以它自己读取的时间和 `show` 差不多，v0.1.0 发布测试里 `show` 是 0.164 秒（v0.2 测试计划第 3 节）。其余是你在编辑器里的时间。v0.2-S16 在 PT01 文件夹上运行 `edit`，不计时。其他命令的启动变化很小。`cli` 启动时引用 `edit` 的几个小文件，花几毫秒，和 F15 一样（F15 设计，选择 14）。`read_settings` 多读一个键。`edit` 只在启动编辑器的那个函数里引用 `subprocess`、`shutil` 和 `ctypes`，以及它们引用的模块，比如 `threading`（选择 4），所以其他命令都不加载它们。`edit` 在每个系统上都引用 `ctypes`，用来看它有没有 `WinDLL`。这次引用约用 7 毫秒，只在 `edit` 启动编辑器时发生一次：架构师在审查 1.1 版时测得，在 Troy 的电脑上 9 次为 6.7 到 7.2 毫秒，在 WSL 里 5 次为 1.1 到 1.6 毫秒。在 `PATH` 里写成完整路径的文件夹中查找（选择 4），用时和对整个 `PATH` 调用一次 `shutil.which` 差不多：架构师为 bug #145 测得，在 Troy 有 33 个条目的 `PATH` 上，每个名字用 0.9 到 11.2 毫秒，而一次调用用 1.0 到 10.0 毫秒（ADR-0015）。`import recipe_menu.cli` 不加载 `ctypes`。`time` 是 Python 内置的。F15 之后，在 Troy 的电脑上 `check` 在 PT01 下约用 0.86 秒，所以它还剩约 140 毫秒。`show` 和 `check` 的这些时间没有为 F16 测量过，v0.1 的 PT01 用例会在 v0.2 的发布测试里再运行一次。
13. **只导出命令。** `edit` 只导出 `EDIT_COMMAND`。只有 `cli` 可以引用 `edit`（架构 3），所以别的名称不会有使用者。`edit` 自己保留几份文字相同的副本：`browse` 的 `ID_ARGUMENT`、`NOT_A_RECIPE_ID` 和 `UNKNOWN_ID`，以及 `add` 的 `ERROR_COUNT`、`WARNING_COUNT` 和 `FIX_AND_CHECK`，因为这些模块把它们留在内部（架构 8）。以后的 `[refactor]` PR 可以让它们共用。

用到 `edit` 的 v0.2 场景在这些选择下都成立：

- v0.2-S12：第 1 步启动 `stand-in-editor.cmd` 一次，把 `recipes\mapo-tofu.toml` 的完整路径作为它的最后一个参数（选择 4）。它的第一行是 `Opened recipes\mapo-tofu.toml in "stand-in-editor". Close the editor when you are done.`。替身改了文件，所以替身结束时 `edit` 就检查这个菜谱（选择 6），并打印原型里第一行之后的那几行，退出码 1。第 2 步打印 `已用“stand-in-editor”打开 recipes\mapo-tofu.toml。改完后关闭编辑器。`、一个空行和 `已检查 mapo-tofu：没有错误。`，退出码 0。第 3 步打印 F07 “After the fixes”的输出。
- v0.2-S13：第 1 步打印原型“An unknown ID”的那一行，退出码 1；第 2 步在 stderr 上打印 `An argument is missing. Write "recipe-menu edit ID".` 和 `Run "recipe-menu --help" to see the commands.`，退出码 2（F05 设计 2.10）。这两步里替身都不运行（选择 2）。第 3 步的错误在这个菜谱的文件里，所以结尾一行是 `Run "recipe-menu edit tomato-egg" to fix it.`，退出码 1。
- v0.2-S14：帮助在 `add` 那一行后面紧跟着多了 `edit` 那一行，第二列仍在第 24 列之后（2.1）。第 6 步打印 `cli` 的 `NO_DATA_FOLDER` 和 `RUN_INIT`，以 1 退出，这发生在 `edit` 列出任何东西之前（选择 1）。
- v0.2-S15：第 3 步不改动任何文件或文件夹。`edit` 什么也不写，它只读列表、这个菜谱和目录。没有改文件、2 秒内就结束的替身会得到选择 6 的提示，`edit` 在输入结束时接着做检查。所以测试经理要么给第 3 步一个空的标准输入并要求出现这个提示，要么让这一步的替身等 2 秒以上。
- v0.2-S16：这个菜谱没有警告时，第 3 步以 `Checked recipe-1000: no errors.` 结束；选择 6 的规则和 v0.2-S15 一样适用。
- v0.2-S19：第 1 步和第 2 步里没有打开的记事本窗口，所以 `edit` 启动的 `notepad.exe` 就是那个窗口，`edit` 一直等到你关闭它。第 3 步里，记事本把菜谱作为你那个窗口的一个标签页打开时，`edit` 在第一行之后显示选择 6 的提示，你按 Enter 之后它检查这个菜谱。记事本打开自己的窗口时，`edit` 一直等到你关闭它，和第 1 步一样。不管哪种情况，`edit` 接着都打印一个空行和 `Checked tomato-egg: no errors.`。所以测试经理在第 3 步里加上“`edit` 要求时再按 Enter”，并在预期结果里写上这两种情况。
- v0.1-S01、v0.1-S02 和 v0.1-S13：F16 不改动 `init` 或 `menu new` 写的任何文件，`init` 也不写键 `editor`（选择 3）。

Troy 已在 1.0 版决定了 A 到 D 点，每一点都采用了建议。E 点和 F 点是 1.1 版为 bug #132 加上的，Troy 已于 2026-11-29 决定，每一点都采用了建议。设计采用了每一点的决定。2.1 版不增加新的点：Troy 于 2026-11-29 决定在 v0.2.0 之前修复 bug #145，并随架构 8.0 和 ADR-0015 接受了选择 4 的查找方式。

- **A. 新的文字。** 原型给出了两种语言里记事本的那一行、一个错误时的英文计数行和英文结尾一行，以及没有错误时的中文计数行。其他文字都沿用原型或某条已有提示的措辞。`edit` 有 18 条提示，列在 2.2 里；`settings` 多了 2 条，列在 3.2 里。这 20 条里有 6 条是已有提示的副本，1 条 `OPENED_IN_NOTEPAD` 完全来自原型。建议按 2.2 和 3.2 的写法接受其余 13 条：
  - 帮助里的那一行：`Edit a recipe in your editor, then check it.` 和 `在编辑器里修改一个菜谱，然后检查它。`。
  - 设置里写了编辑器时的第一行：`Opened {file} in "{editor}". Close the editor when you are done.` 和 `已用“{editor}”打开 {file}。改完后关闭编辑器。`。
  - 原型没有显示的计数行：`Checked {id}: no errors.`、`Checked {id}: no errors, 1 warning.`、`已检查 {id}：没有错误，有 1 个警告。` 和 `已检查 {id}：有 1 个错误和 2 个警告。`。中文的结尾一行：`运行“recipe-menu edit {id}”改正它。`。
  - 编辑器马上就结束时的提示（D 点）：`The editor closed at once, maybe because it opened the recipe in a window that was already open. When you have saved the recipe there, press Enter: `。
  - 找不到编辑器、无法启动编辑器或编辑器出错结束时的各行，以及菜谱不见了时的那一行，比如 `Cannot start the editor "code": no program of that name was found. Name your editor in settings.toml, such as editor = "code --wait".`。
  - 位置 `editor` 和 `编辑器`，以及值拆不开时的问题：`"editor" must name a program and then its options, such as editor = "code --wait". Put a path with spaces in double quotation marks, and close each one.`。
- **B. 第一行怎样写出文件名**（选择 8）。
  - 做法 1，推荐：写相对于数据文件夹的路径，和原型的写法一样：`Opened recipes\mapo-tofu.toml in Notepad. Close Notepad when you are done.`。架构 6 为这一行增加一种情况。架构师在 F16 的 mock PR 之前，用一个 `[docs]` PR 把它写进架构 6，并写一份 ADR，就像 ADR-0011 记录 F14 设计的 D 点那样。
  - 做法 2：写完整路径，比如 `Opened C:\Users\Troy\recipe-menu\recipes\mapo-tofu.toml in Notepad. …`，这是架构 6 对不是问题的提示的规定。F16 原型两段的第一行在 F16 测试计划之前走需求变更流程修改，选择 8、2.2 和各个示例在 mock PR 之前修改。
  - 推荐做法 1 的理由：它保留了 Troy 批准的原型里的那一行，而且这一行写出文件名的方式和它下面检查的各行一样。
- **C. `edit` 怎样启动编辑器**（选择 4、9 和 10）。
  - 做法 1，推荐：`edit` 在 `shutil.which` 从 `PATH` 上找到编辑器之后，自己用 `subprocess.Popen` 启动它，编辑器得到 `recipe-menu` 的环境、当前文件夹和控制台。架构 4 和 8 增加选择 9 的规则，架构师在 F16 的 mock PR 之前用一个 `[docs]` PR 把它连同一份 ADR 写下来。测试在设置里写出一个替身编辑器。
  - 做法 2：由 `cli` 替命令启动程序。`Context` 多一个新字段，它是一个启动程序并等它结束的函数，由 `main` 填入，测试在进程里用替身替换它。`edit` 调用它。逐字比较 `Context` 各字段名称的 F15-T03 要在 mock PR 之前由一个修测试的 PR 修改，架构 5.2 里 `Context` 那一行也要改。选择 4、5、9 和 10、第 3 节和各个示例在 mock PR 之前修改。
  - 推荐做法 1 的理由：只有 `edit` 启动程序，而且需求点名了这个程序，所以一条规则就够了。做法 2 给每个命令的上下文都加了一个只有一个命令用的字段，而且它的测试仍然需要一个替身来测真正的启动。
- **D. 马上就结束的编辑器**（选择 6）。
  - 做法 1，推荐：编辑器在 2 秒内以退出码 0 结束、菜谱也没有变时，`edit` 写出选择 6 的提示，等你按 Enter 之后再检查。
  - 做法 2：`edit` 启动的程序一结束，`edit` 就做检查。已经有记事本窗口开着时，检查会马上进行，在你修改任何东西之前。你需要先关掉所有记事本窗口，或者把记事本设成在新窗口里打开文件。选择 6 和各个示例在 mock PR 之前修改，测试经理把 v0.2-S19 第 3 步的预期结果改成马上检查。
  - 推荐做法 1 的理由：不管记事本怎样打开文件，检查都仍然在你修改之后进行；用不带 `--wait` 的 `code` 这样的编辑器时也一样。
- **E. Windows 拒绝修改错误模式时**（选择 4，bug #132）。
  - 做法 1，推荐：`edit` 照样启动编辑器，也不写出任何关于它的内容。这时 Windows 启动不了的程序可能会像修复之前那样弹出对话框，你点击之后 `edit` 写出 `EDITOR_NOT_STARTED`。
  - 做法 2：`edit` 先往错误流写一条警告，再启动编辑器。`edit` 多一条中英文提示，设计在修复之前给出它的文字，测试也要检查它。
  - 推荐做法 1 的理由：对话框只是添麻烦，你点掉之后 `edit` 仍能正常工作，所以警告只是为一个不影响其他任何事的情况多加一条提示。
- **F. 错误模式的修改与架构**（选择 4、9 和 10，bug #132）。这项修改超出了架构 4、8、10 和 ADR-0013 的现有写法（选择 9）。
  - 做法 1，推荐：把这项修改写进架构。架构师在这个 bug 的测试 PR 之前，用一个 `[docs]` PR 把它写进架构 4、8、10 和一份新的 ADR，Troy 把那个 PR 和这份设计一起批准（选择 9）。选择 4、9 和 10 保持这一版的写法，这个 bug 的测试 PR 和修复 PR 按它们来做。
  - 做法 2：保留对话框，放弃修复。架构不变，bug #132 不修复。1.1 版的修改都撤回，`edit` 按 1.0 版的写法启动编辑器：在 Windows 上，不是程序的文件会弹出对话框，你点击之后 `edit` 写出 `EDITOR_NOT_STARTED`。E 点也就不用决定了。
  - 推荐做法 1 的理由：这项修改只在 `edit` 启动编辑器的那个函数里，只影响调用 `Popen` 的那个线程，所以编辑器还像以前一样启动；而不做这项修改，对话框会让 `edit` 一直等到有人点掉它。

没有后续功能在 F16 的基础上构建。它是排序里的最后一个功能，也是 v0.2 的最后一个功能。

troy-mode 的流程有一个 mock PR 和一个实现 PR。`COMMANDS` 里的这一项、字段 `editor` 和键 `editor` 都不会让已验收功能的测试失败（第 3 节），所以 mock PR 之前不需要修测试的 PR。

mock（PR 3）包含 `src/recipe_menu/commands/edit/__init__.py`、`messages.py`、放 `run` 的一个内部文件（比如 `_run.py`），以及 `src/recipe_menu/cli/_commands.py` 里的那一项。它给 `Settings` 加上带默认值的字段 `editor`，不带 3.1 的检查，并把 3.2 的两条提示加进 `src/recipe_menu/settings/messages.py`。它让 `read_settings` 保持原样，所以在那里 `editor` 仍是未知键。它定义每条提示和字段齐全的 `EDIT_COMMAND`。它的 `run` 什么也不检查、不读文件、不启动任何东西、不写任何东西，并给出 0。所以检查以下内容的新测试在 mock 上会失败（R09）：输出的某一行、`edit` 给出的退出码 1 或 2、错误流上的某一行、替身得到的参数、替身做的修改、键 `editor` 的某个问题、列出五个键的 `UNKNOWN_KEY` 文字，或者对 `Settings.editor` 的检查。这些测试在 mock 上会通过，从而违反 R09：只检查 `EDIT_COMMAND` 的字段、帮助、某条提示、退出码 0、空的错误流、`Settings.editor` 的默认值，或者设置是否相等的测试。检查 `cli` 在运行 `edit` 之前做的事的测试也是如此，比如数据文件夹不存在、设置损坏、没有 ID、两个 ID、未知选项或 `edit --help`。只检查一次运行没有写文件或没有启动替身的测试也是如此。每个这样的测试都还要检查 mock 做错的内容，比如输出。按估计，mock 改动 6 个文件，约 200 行，文件数超过 R03 的 5 个，所以它的说明要写明软限制的理由：测试既直接用到设置和 `edit`，也通过 `main` 用到它们，所以它们要在同一个阶段一起带上，和 F14 与 F15 的 mock 一样。

实现（PR 5）把 `run` 放在 `edit` 的内部文件里，包括对 ID 的检查、两次列表、找到并启动编辑器、等待、提示和报告，比如 `_run.py`、`_editor.py` 和 `_report.py`。它还包括 `Settings.editor` 的检查，以及 `settings` 里读取和拆分键 `editor` 的代码，比如在 `_settings.py`、`_read.py` 和 `_read_parts.py` 里。按估计，它改动约 7 个文件，约 450 行，文件数超过 R03 的 5 个，所以它的说明也要写明软限制的理由：`edit` 的测试同时需要这些部分。开发工程师要早一点运行 troy-check。

### 2.1 `EDIT_COMMAND`

- 模块：edit
- 功能：对 `edit` 命令的描述。`cli` 读取它来解析命令行、写出帮助、检查数据文件夹和设置，并运行命令（F05 设计 2.5 和 2.9）。它的 `run` 按 2.2 的规定，用设置里的编辑器打开这个菜谱的文件，等它结束，然后检查这个菜谱。

签名：

```python
EDIT_COMMAND: Final[Command]

# Its fields, as F05 design 2.5 defines them:
#   words = ("edit",)
#   help_line = EDIT_HELP
#   run: Callable[[Context, Arguments], int]
#   argument = Argument(ID_ARGUMENT)
#   options = ()
#   folder = FolderUse.READ
```

参数：

| 名称 | 类型 | 含义 | 约束 |
| --- | --- | --- | --- |
| `words` | `str` 组成的元组 | `("edit",)`。 | 无 |
| `help_line` | `Message` | `EDIT_HELP`：“Edit a recipe in your editor, then check it.”和“在编辑器里修改一个菜谱，然后检查它。”。 | 没有占位符。 |
| `run` | 接受一个 `Context` 和 `Arguments`、给出一个 `int` 的可调用对象 | 按 2.2 的规定检查 ID、列出 `recipes/`、启动编辑器、等它结束，并检查这个菜谱。 | 给出 0 或 1。只有 ID 违反 `is_recipe_id` 的规则时才抛出 `UsageError`，这发生在它读任何文件之前。遇到坏数据、无法启动的编辑器或出错的编辑器都不抛异常。让 `KeyboardInterrupt` 继续传给 `cli`。 |
| `argument` | `Argument` | `Argument(ID_ARGUMENT)`，必需、不重复，两种语言里都叫 `ID`。 | 无 |
| `options` | 空元组 | `edit` 没有自己的选项。 | 无 |
| `folder` | `FolderUse` | `FolderUse.READ`：数据文件夹不存在或设置有错误时，`cli` 不运行 `edit`（F05 设计 2.5）。 | 无 |
| `context` | `Context` | `run` 从 `cli` 得到的东西（F05 设计 2.4，F15 设计 3.1）。 | `run` 用到 `context.lang`、`context.folder`、`context.settings.editor`、`context.out`、`context.err` 和 `context.input`。它既不用 `context.today`，也不用 `context.random`。 |
| `arguments` | `Arguments` | 命令行给 `edit` 的东西（F05 设计 2.6）。 | `arguments.values` 是 `(ID,)`，因为 `cli` 检查值的个数。它没有选项。 |

- 返回值：`EDIT_COMMAND`，一个 `Command`。
  - 两种语言里 `EDIT_COMMAND.usage` 都是 `edit ID`。所以帮助显示 `edit ID`，用法错误引用 `recipe-menu edit ID`。
  - `EDIT_COMMAND.run(context, arguments)` 按 2.2 的步骤执行，用 `context.lang` 写出各行，并给出 0 或 1。

F16 之后，帮助列出这些命令和选项，第二列和 F14、F15 之后一样，在第 24 列之后（选择 1）。帮助的其他行是 F05 原型里的那些行。英文：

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
  shop [WEEK]           Make the shopping list of a week menu.

Options:
  --lang en|zh          The language of the output. Default: the settings, else English.
  --data FOLDER         The data folder. Default: RECIPE_MENU_DATA, else ~/recipe-menu.
  --version             Show the version.
  --help                Show this help.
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
  shop [周]             生成一个周菜单的购物清单。

选项：
  --lang en|zh          输出语言。默认：设置里的语言，否则英文。
  --data 文件夹         数据文件夹。默认：RECIPE_MENU_DATA，否则 ~/recipe-menu。
  --version             显示版本。
  --help                显示这份帮助。
```

错误：`ID` 的值 `value` 让 `is_recipe_id(value)` 为假时，`run` 抛出 `UsageError(NOT_A_RECIPE_ID, None, id=value)`（选择 2）。它不会有意抛出别的异常。

- 副作用：2.2 的那些副作用。`run` 列两次 `recipes/`，通过 `read_file_text` 读这个菜谱的文件，为找到不带文件夹部分的编辑器读取 `PATH`，启动编辑器并等它结束，可能从 `context.input` 读一行，通过 `check_recipe` 读目录和这个菜谱，并写入 `context.out` 或 `context.err`。它不写任何文件。
- 性能指标：无

示例：

这个示例里，`home` 是一个空的临时文件夹（[架构 10](../../architecture.zh-CN.md#10-测试配置)）。帮助来自 `COMMANDS`，F16 之后它有十一个命令。

```python
import io
from datetime import date

from recipe_menu.app import Argument, FolderUse
from recipe_menu.cli import main
from recipe_menu.commands.edit import EDIT_COMMAND
from recipe_menu.lang import BiText, Lang
from recipe_menu.text import Message

assert EDIT_COMMAND.words == ("edit",)
assert EDIT_COMMAND.usage == BiText("edit ID", "edit ID")
assert EDIT_COMMAND.help_line.render(Lang.EN) == "Edit a recipe in your editor, then check it."
assert EDIT_COMMAND.help_line.render(Lang.ZH) == "在编辑器里修改一个菜谱，然后检查它。"
assert EDIT_COMMAND.argument == Argument(Message("ID", "ID"))
assert EDIT_COMMAND.options == ()
assert EDIT_COMMAND.folder is FolderUse.READ


def help_lines(*argv: str) -> list[str]:
    output = io.StringIO()
    code = main(
        list(argv),
        environ={},
        home=home,
        today=date(2026, 11, 10),
        stdout=output,
        stderr=io.StringIO(),
    )
    assert code == 0
    return output.getvalue().splitlines()


english = help_lines("--help")
assert len(english) == 24
assert english[10:13] == [
    "  add                   Add a recipe by answering questions.",
    "  edit ID               Edit a recipe in your editor, then check it.",
    "  menu new [WEEK]       Create an empty week menu.",
]
assert english[18].startswith("  --lang en|zh          The language of the output.")
chinese = help_lines("--help", "--lang", "zh")
assert chinese[11] == "  edit ID               在编辑器里修改一个菜谱，然后检查它。"
```

### 2.2 `recipe-menu edit`

- 模块：edit
- 功能：用设置里指定的编辑器（默认是记事本）打开一个菜谱的文件，等到你关闭编辑器，然后检查这个菜谱的命令（[需求 3](../../requirements.zh-CN.md#3-用户如何使用) 和 [4](../../requirements.zh-CN.md#4-功能点)）。F16 原型展示了它。

签名：

```text
recipe-menu edit ID [--lang en|zh] [--data FOLDER]
```

参数：

| 名称 | 类型 | 含义 | 约束 |
| --- | --- | --- | --- |
| `ID` | 一个菜谱 ID | 要修改的菜谱，比如 `mapo-tofu`。 | 正好一个值。它符合 `is_recipe_id` 的规则，`recipes/` 里有它的文件。 |
| `--lang` | `en` 或 `zh` | 每一行的语言。它不改变文件，也不改变编辑器。 | 按 F05 设计 2.10 的规定。没有这个选项时，用设置里的语言，否则用英文。 |
| `--data` | 一个文件夹 | 数据文件夹。 | 按 F05 设计 2.10 的规定。没有这个选项时，用 `RECIPE_MENU_DATA`，否则用 `~/recipe-menu`。 |
| `--help` | 开关 | 显示帮助（2.1），不运行 `edit`。 | 无 |
| 设置 `editor` | `settings.toml` 里的一段文字 | 程序和它的选项（选择 3）。 | 没有这个键时是 `notepad`。 |
| 标准输入 | 若干行文字 | 只在选择 6 的提示处读。 | 任何文字。输入结束时接着做检查。 |

`edit` 按顺序执行这些步骤。`recipe_id` 是 `ID` 的值，`path` 是 `context.folder.recipe_file(recipe_id)`，`program` 是 `context.settings.editor[0]`。

1. `is_recipe_id(recipe_id)` 为假时，`edit` 在读任何文件之前抛出 `UsageError(NOT_A_RECIPE_ID, None, id=recipe_id)`，`cli` 以 2 退出（选择 2）。
2. `list_recipe_ids(context.folder)` 给出 `ids` 和它们的问题（F04 设计 2.5）。问题里有错误时，`edit` 对第一个错误给出 `stop_at_error(context, error)`。
3. `ids` 里没有 `recipe_id` 时，`edit` 往错误流写 `UNKNOWN_ID`，并给出 1。
4. `edit` 找这个程序（选择 4）。`os.path.dirname(program)` 不为空时，`found` 是 `shutil.which(program)`。否则，对 `PATH` 里每个写成完整路径的 `folder`，按顺序调用 `shutil.which(str(Path(folder, program)))`，`found` 是第一个不是 `None` 的结果；这些文件夹里都没有这个程序时，`found` 是 `None`。对于不带文件夹部分的程序，`edit` 从不在当前文件夹里找。`found` 是 `None` 时，`edit` 往错误流写 `EDITOR_NOT_FOUND`，并给出 1。
5. `read_file_text(context.folder, path)` 给出 `before`，也就是文件的文字或一个 `Problem`（F14 设计 3.5）。
6. `edit` 启动编辑器（选择 4）。在 Windows 上，它先给自己线程的错误模式加上 `SEM_FAILCRITICALERRORS`。然后它读取 `time.monotonic()`，由 `subprocess.Popen([found, *context.settings.editor[1:], str(path)])` 启动编辑器。`Popen` 一返回或一抛出异常，`edit` 就把线程原来的模式改回去。`Popen` 抛出了 `OSError` 时，`edit` 往错误流写 `EDITOR_NOT_STARTED`，并给出 1。
7. `edit` 写出第一行 `OPENED_IN_NOTEPAD` 或 `OPENED_IN_EDITOR`，并刷新 `context.out`（选择 4）。
8. `edit` 每次等半秒，一直等到编辑器结束（选择 5）。
9. 编辑器的退出码不是 0 时，`edit` 往错误流写 `EDITOR_FAILED`，并给出 1（选择 5）。
10. 编辑器在第 6 步读取的时间之后不到 2 秒就结束，而且 `read_file_text(context.folder, path)` 等于 `before` 时，`edit` 写出 `QUICK_EXIT`，刷新 `context.out`，并从 `context.input` 读一行（选择 6）。
11. `list_recipe_ids(context.folder)` 再给出一次 ID 和问题。问题里有错误时，`edit` 对第一个错误给出 `stop_at_error(context, error)`。ID 里没有 `recipe_id` 时，`edit` 往错误流写 `GONE`，并给出 1（选择 7）。
12. `check_recipe(context.folder, recipe_id)` 给出问题（F15 设计 3.4）。`edit` 把报告写到输出流；有问题是错误时给出 1，否则给出 0（选择 7）。

在第 8 步和第 10 步按 Ctrl+C 会抛出 `KeyboardInterrupt`，`edit` 让它继续传给 `cli`。列表里的警告不改变任何东西。

- 返回值：退出码，以及写在相应流上的输出：

| 退出码 | 何时 | 流 |
| --- | --- | --- |
| 0 | 检查没有发现错误。它可能发现了警告。 | 输出流：第一行、`edit` 写出过的选择 6 的提示，以及报告。 |
| 1 | 某次列表有错误，`recipes/` 里没有这个 ID 的文件，找不到编辑器、无法启动编辑器或编辑器的退出码不是 0，编辑器之后菜谱不见了，或者检查发现了错误。 | 错误流上是 `stop_at_error` 的三行，或者 `UNKNOWN_ID`、`EDITOR_NOT_FOUND`、`EDITOR_NOT_STARTED`、`EDITOR_FAILED` 和 `GONE` 中的一条。编辑器启动过时，输出流上有第一行。检查发现错误之后，报告写到输出流，错误流上什么也没有。 |
| 2 | `cli` 的 `UsageError`，或者第 1 步的 `NOT_A_RECIPE_ID`。 | 错误流：提示，有提示行时再加上提示行。 |
| 130 | Ctrl+C。 | 不再写出任何东西，这是 `cli` 的规定（F05 设计 2.10）。 |

输出是下面这些行，每行以换行结束，只是选择 6 的提示本身不带换行：

| 情况 | `edit` 写到输出流的内容 |
| --- | --- |
| 编辑器启动了 | `context.settings.editor` 是 `("notepad",)` 时是 `OPENED_IN_NOTEPAD`，否则是 `OPENED_IN_EDITOR`。 |
| 编辑器马上就结束，文件也没有变（选择 6） | `QUICK_EXIT`。然后，输入不是终端时，是 `edit` 读到的那一行（去掉末尾的 LF）和一个换行；输入结束时只有一个换行。 |
| 检查没有发现问题 | 一个空行和 `CHECKED_CLEAN`。 |
| 检查发现了警告，没有错误 | 一个空行、`CHECKED_WARNINGS`，以及警告的 `problem_block`。 |
| 检查发现了错误 | 一个空行、`CHECKED_PROBLEMS`、错误的 `problem_block`、警告的 `problem_block`，以及结尾一行：每个错误都在这个菜谱的文件里时是 `EDIT_AGAIN`，否则是 `FIX_AND_CHECK`。 |

`edit` 的提示如下。`ERROR_COUNT` 和 `WARNING_COUNT` 是 `Plural` 值（F02 设计 2.4），各自按它的 `count` 选择写法。它们“多个”的写法用于 1 以外的每个数，两种写法的中文相同。`QUICK_EXIT` 的英文以一个空格结束，中文以 `：` 结束，后面没有空格。

| 名称 | 英文 | 中文 |
| --- | --- | --- |
| `EDIT_HELP` | `Edit a recipe in your editor, then check it.` | `在编辑器里修改一个菜谱，然后检查它。` |
| `ID_ARGUMENT` | `ID` | `ID` |
| `NOT_A_RECIPE_ID` | `"{id}" is not a recipe ID. Run "recipe-menu list" to see the IDs.` | `“{id}”不是菜谱 ID。运行“recipe-menu list”查看菜谱 ID。` |
| `UNKNOWN_ID` | `No recipe has the ID "{id}". Run "recipe-menu search {id}" to find it.` | `没有 ID 为“{id}”的菜谱。运行“recipe-menu search {id}”查找它。` |
| `OPENED_IN_NOTEPAD` | `Opened {file} in Notepad. Close Notepad when you are done.` | `已用记事本打开 {file}。改完后关闭记事本。` |
| `OPENED_IN_EDITOR` | `Opened {file} in "{editor}". Close the editor when you are done.` | `已用“{editor}”打开 {file}。改完后关闭编辑器。` |
| `EDITOR_NOT_FOUND` | `Cannot start the editor "{editor}": no program of that name was found. Name your editor in settings.toml, such as editor = "code --wait".` | `无法启动编辑器“{editor}”：找不到这个名称的程序。请在 settings.toml 里写上你的编辑器，比如 editor = "code --wait"。` |
| `EDITOR_NOT_STARTED` | `Cannot start the editor "{editor}". The system says: {reason}` | `无法启动编辑器“{editor}”。系统提示：{reason}` |
| `EDITOR_FAILED` | `The editor "{editor}" ended with exit code {code}, so the recipe was not checked. Run "recipe-menu check" to check it.` | `编辑器“{editor}”以退出码 {code} 结束，所以没有检查这个菜谱。运行“recipe-menu check”检查它。` |
| `QUICK_EXIT` | `The editor closed at once, maybe because it opened the recipe in a window that was already open. When you have saved the recipe there, press Enter: ` | `编辑器马上就关闭了，可能是因为它在已经打开的窗口里打开了这个菜谱。在那里改完并保存后，按 Enter：` |
| `GONE` | `The recipe {id} is gone: its file was deleted or renamed while the editor was open.` | `菜谱 {id} 不见了：编辑器打开期间，它的文件被删除或改了名。` |
| `CHECKED_CLEAN` | `Checked {id}: no errors.` | `已检查 {id}：没有错误。` |
| `CHECKED_WARNINGS` | `Checked {id}: no errors, {warnings}.` | `已检查 {id}：没有错误，有 {warnings}。` |
| `CHECKED_PROBLEMS` | `Checked {id}: {problems}.` | `已检查 {id}：有 {problems}。` |
| `ERROR_COUNT`，一个时 | `{count} error` | `{count} 个错误` |
| `ERROR_COUNT`，多个时 | `{count} errors` | `{count} 个错误` |
| `WARNING_COUNT`，一个时 | `{count} warning` | `{count} 个警告` |
| `WARNING_COUNT`，多个时 | `{count} warnings` | `{count} 个警告` |
| `EDIT_AGAIN` | `Run "recipe-menu edit {id}" to fix it.` | `运行“recipe-menu edit {id}”改正它。` |
| `FIX_AND_CHECK` | `Fix the errors, then run "recipe-menu check".` | `改正错误后，运行“recipe-menu check”。` |

`ID_ARGUMENT`、`NOT_A_RECIPE_ID` 和 `UNKNOWN_ID` 的文字和 `show` 的相同（F09 设计 2.4）。`ERROR_COUNT`、`WARNING_COUNT` 和 `FIX_AND_CHECK` 的文字和 `add` 的相同（F15 设计 2.2）。`OPENED_IN_NOTEPAD` 的两种文字、一个错误时英文的 `CHECKED_PROBLEMS`、英文的 `EDIT_AGAIN` 和中文的 `CHECKED_CLEAN`，都是原型里的行。

占位符的值如下：

| 占位符 | 值 |
| --- | --- |
| `id` | 你输入的 `ID` 的值。除了在 `NOT_A_RECIPE_ID` 里，它都符合 `is_recipe_id` 的规则，所以 `UNKNOWN_ID` 和 `EDIT_AGAIN` 里的命令行都是有效的。 |
| `file` | `str(context.folder.relative(path))`，比如 Windows 上的 `recipes\mapo-tofu.toml`（选择 8）。 |
| `editor` | `context.settings.editor[0]`，即设置里写的程序，不带包住它的引号，比如 `code` 或 `C:\Program Files\Notepad++\notepad++.exe`。 |
| `reason` | `OSError` 的 `error.strerror`，没有时是它的类型名称，和 `datafile` 给出系统原因的方式一样。 |
| `code` | 编辑器的退出码，一个 `int`，就是 `Popen` 给出的那个。 |
| `warnings` | 带警告个数的 `WARNING_COUNT`，作为 `BiText`：`1 warning` 和 `1 个警告`。 |
| `problems` | 带错误个数的 `ERROR_COUNT` 和带警告个数的 `WARNING_COUNT`（各自作为 `BiText`，个数为 0 的不写）的 `and_list`：`1 error and 2 warnings` 和 `1 个错误和 2 个警告`。 |
| `count` | 在 `ERROR_COUNT` 里是错误的个数，在 `WARNING_COUNT` 里是警告的个数。 |

错误：

`cli` 在运行 `edit` 之前报告命令行的错误、不存在的数据文件夹和设置里的错误（F05 设计 2.10）。

| 错误 | 何时发生 |
| --- | --- |
| 退出码 1，错误流上是 `NO_DATA_FOLDER` 和 `RUN_INIT` | 数据文件夹不是文件夹。因为 `edit` 有 `FolderUse.READ`，`cli` 在 F05 设计 2.10 的第 9 步检查它。 |
| 退出码 1，错误流上是设置的第一个错误和 `RUN_CHECK` | 设置有错误，包括错误的 `editor`（选择 3）。 |
| 退出码 2，带 `TOO_FEW_ARGUMENTS`，然后是 `RUN_HELP_FOR_COMMANDS`：`An argument is missing. Write "recipe-menu edit ID".` | `edit` 后面没有 ID。 |
| 退出码 2，带 `TOO_MANY_ARGUMENTS`，然后是 `RUN_HELP_FOR_COMMANDS`，比如 `Unexpected argument "rice". Write "recipe-menu edit ID".` | `edit` 后面有两个或更多 ID。 |
| 退出码 2，带没有选项时那种写法的 `UNKNOWN_OPTION`，然后是 `RUN_HELP_FOR_OPTIONS`，比如 `"edit" has no option "--tag". It has no options of its own.` | 四个全局选项以外的选项。 |
| 退出码 2，带 F05 设计 2.10 里 `--lang` 和 `--data` 的错误 | 某个全局选项违反了它的规则。 |
| 退出码 2，带 `NOT_A_RECIPE_ID`，没有提示行，比如 `"Mapo" is not a recipe ID. Run "recipe-menu list" to see the IDs.` | `ID` 的值违反 `is_recipe_id` 的规则（第 1 步）。 |
| 退出码 1，错误流上是 `stop_at_error` 的三行，比如 `recipes\Rice Bowl.toml`、它的提示和 `RUN_CHECK` | 编辑器之前或之后，`recipes/` 的某次列表有错误（第 2 和 11 步）。 |
| 退出码 1，错误流上是 `UNKNOWN_ID`，比如 `No recipe has the ID "mapo". Run "recipe-menu search mapo" to find it.` | `recipes/` 里没有这个 ID 的文件（第 3 步）。 |
| 退出码 1，错误流上是 `EDITOR_NOT_FOUND` | 在 `edit` 找的每个位置上，`shutil.which` 都没有找到这个程序：带文件夹部分时是它的路径，否则是 `PATH` 里每个写成完整路径的文件夹（第 4 步）。什么也不启动。 |
| 退出码 1，错误流上是 `EDITOR_NOT_STARTED` | `Popen` 抛出 `OSError`（第 6 步）。在 Windows 上，不是程序的文件（比如一个名为 `bogus.exe` 的文本文件）会马上给出这个错误，不弹出对话框（选择 4）。 |
| 退出码 1，输出流上是第一行，错误流上是 `EDITOR_FAILED` | 编辑器的退出码不是 0（第 9 步）。不做检查。 |
| 退出码 1，输出流上是第一行，错误流上是 `GONE` | 编辑器之后，`recipes/` 里不再有这个 ID 的文件（第 11 步）。 |
| 退出码 1，输出流上是报告 | 检查发现了错误（第 12 步）。 |
| 退出码 130 | `edit` 等编辑器时或在选择 6 的提示处按了 Ctrl+C。编辑器一直开着，不做检查（选择 5）。 |

- 副作用：`cli` 查看数据文件夹并读取 `settings.toml`（F05 设计 2.10）。然后 `edit` 列出 `recipes/`，通过 `read_file_text` 读一次这个菜谱的文件，找到编辑器，把它作为一个新进程启动，并等它结束。为了找到不带文件夹部分的编辑器，它从进程的环境里读取 `PATH`，在 `PATH` 里写成完整路径的文件夹中找，从不在当前文件夹里找（选择 4）。在 Windows 上，它在启动之前一刻给自己线程的错误模式加上 `SEM_FAILCRITICALERRORS`，启动之后马上把原来的模式改回去（选择 4）。编辑器马上就结束时，它再读一次这个菜谱的文件，并可能读标准输入的一行。然后它再列一次 `recipes/`，并通过 `check_recipe` 把 `catalog.toml` 和这个菜谱的文件各读一次。它写入输出流和错误流。它不写任何文件。编辑器改了什么，是编辑器做的事。
- 性能指标：无

示例：

这个示例里，`folder` 是示例数据文件夹 `tests/data/example/` 的一份新副本上的 `DataFolder`，`home` 是它外面的一个空的临时文件夹，`stand_in` 是另一个临时文件夹里一个新文件的路径（[架构 10](../../architecture.zh-CN.md#10-测试配置)）。这些路径里没有 `'`。替身是一个 Python 脚本，设置里用测试自己的 Python 写出它，所以它不需要 `PATH`，也不需要控制台。它在最后拿到的那个文件里把第一个 `old` 换成 `new`，两者相同时什么也不改。前两次运行就是原型的两段“An edit that leaves a mistake”和“A clean edit, in Chinese”，只是用替身代替了记事本。第三次运行让 `red-braised-pork` 保持原样，所以替身没改文件就马上结束，`edit` 写出选择 6 的提示。其余几次运行分别给出未知的 ID、违反规则的 ID、没有 ID、不存在的程序、以退出码 3 结束的编辑器，以及删除了文件的编辑器。

```python
import io
import sys
from datetime import date
from pathlib import Path

from recipe_menu.cli import main

stand_in.write_text(
    "import sys\n"
    "from pathlib import Path\n"
    "old, new, file = sys.argv[1], sys.argv[2], Path(sys.argv[3])\n"
    "if old != new:\n"
    "    data = file.read_bytes()\n"
    "    file.write_bytes(data.replace(old.encode(), new.encode(), 1))\n",
    encoding="utf-8",
)
settings_text = folder.settings.read_text(encoding="utf-8")


def use_editor(*words: str) -> None:
    editor = " ".join(f'"{word}"' for word in words)
    folder.settings.write_text(settings_text + f"editor = '{editor}'\n", encoding="utf-8")


def edit(*argv: str, stdin: str = "") -> tuple[int, list[str], list[str]]:
    out, err = io.StringIO(), io.StringIO()
    code = main(
        ["edit", "--data", str(folder.root), *argv],
        environ={},
        home=home,
        today=date(2026, 11, 10),
        stdout=out,
        stderr=err,
        stdin=io.StringIO(stdin),
    )
    return code, out.getvalue().splitlines(), err.getvalue().splitlines()


python = sys.executable
mapo = Path("recipes", "mapo-tofu.toml")
use_editor(python, str(stand_in), "郫县豆瓣酱", "豆瓣酱")
assert edit("mapo-tofu") == (
    1,
    [
        f'Opened {mapo} in "{python}". Close the editor when you are done.',
        "",
        "Checked mapo-tofu: 1 error.",
        f"  {mapo}, ingredient 3",
        '    Unknown ingredient "豆瓣酱". Add it to the catalog, or use its name in the catalog.',
        'Run "recipe-menu edit mapo-tofu" to fix it.',
    ],
    [],
)
use_editor(python, str(stand_in), "豆瓣酱", "郫县豆瓣酱")
assert edit("mapo-tofu", "--lang", "zh") == (
    0,
    [f"已用“{python}”打开 {mapo}。改完后关闭编辑器。", "", "已检查 mapo-tofu：没有错误。"],
    [],
)

pork = Path("recipes", "red-braised-pork.toml")
quick = (
    "The editor closed at once, maybe because it opened the recipe in a window that "
    "was already open. When you have saved the recipe there, press Enter: "
)
use_editor(python, str(stand_in), "x", "x")
assert edit("red-braised-pork") == (
    0,
    [
        f'Opened {pork} in "{python}". Close the editor when you are done.',
        quick,
        "",
        "Checked red-braised-pork: no errors, 1 warning.",
        f"  {pork}, steps",
        "    No English steps. Commands show the Chinese steps instead.",
    ],
    [],
)

unknown = 'No recipe has the ID "mapo". Run "recipe-menu search mapo" to find it.'
assert edit("mapo") == (1, [], [unknown])
not_an_id = '"Mapo" is not a recipe ID. Run "recipe-menu list" to see the IDs.'
assert edit("Mapo") == (2, [], [not_an_id])
assert edit() == (
    2,
    [],
    [
        'An argument is missing. Write "recipe-menu edit ID".',
        'Run "recipe-menu --help" to see the commands.',
    ],
)

use_editor("no-such-editor-f16")
not_found = (
    'Cannot start the editor "no-such-editor-f16": no program of that name was found. '
    'Name your editor in settings.toml, such as editor = "code --wait".'
)
assert edit("tomato-egg") == (1, [], [not_found])

rice = Path("recipes", "rice.toml")
opened_rice = f'Opened {rice} in "{python}". Close the editor when you are done.'
use_editor(python, "-c", "raise SystemExit(3)")
failed = (
    f'The editor "{python}" ended with exit code 3, so the recipe was not checked. '
    'Run "recipe-menu check" to check it.'
)
assert edit("rice") == (1, [opened_rice], [failed])
use_editor(python, "-c", "import os, sys; os.remove(sys.argv[1])")
gone = "The recipe rice is gone: its file was deleted or renamed while the editor was open."
assert edit("rice") == (1, [opened_rice], [gone])
```

## 3. 对已有接口的修改

F16 给一个已实现的模块加上架构 5.1 为它计划的东西：给 `settings.toml`“F16 加上编辑器”，F05 设计第 2 节和 F14 设计第 2 节把它计划为 `Settings` 和 `read_settings` 的一个键。F01 到 F15 导出的名称，没有哪个调用会失效。新字段放在最后，带默认值，所以 F15-T02 的 `Settings(Lang.EN, (Meal.DINNER,), 5)`，以及每个按位置给出三个或四个值的调用，意思都不变。`read_settings` 的签名不变。需求已经写到这个设置（需求 4，F16），所以不需要 `[docs]` PR 来批准这些添加。架构师在这份设计里审查它们，就像审查 F14 的 `dishes` 一样。B 点和 C 点修改架构 4、6 和 8，Troy 决定之后，架构师在 F16 的 mock PR 之前用一个 `[docs]` PR 把它们连同一份 ADR 写下来。

1. `settings`：`Settings` 多了字段 `editor`（3.1），`read_settings` 读取键 `editor`（3.2）。现在两个设置的五个字段都相等时才相等。键 `editor` 以前给出 `UNKNOWN_KEY`，现在设置的 `UNKNOWN_KEY` 文字列出五个键。
2. `cli`：`COMMANDS` 在 `ADD_COMMAND` 之后多了 `EDIT_COMMAND`（选择 1）。

F16 验收时，设计之外还有这些修改：

- 产品经理在 F05 原型的两段帮助“Help in English”和“Help in Chinese”里，按 2.1 的样子在 `add` 那一行后面加上 `edit ID` 那一行。那个原型开头的说明随后写明帮助也列出 `edit`，不再说 F16 加上它。测试经理在 F14 验收时裁定，这两段显示已验收功能的帮助。
- 测试经理按 v0.2 测试计划第 2 节的规定更新它：v0.2-S14 带 `edit` 那一行的帮助、v0.2-S12 的第一行、v0.2-S13 的第 1 到 3 步、v0.2-S15 和 v0.2-S16 的第 3 步（选择 6）、v0.2-S19 的第 3 步，以及“Where the plan waits for the designs”里 F16 的那一点。
- 架构师可以在架构 5.2 的 `Settings` 那一行写上编辑器，就像 4.1 版写上菜数一样。

已验收功能的测试都不用改。这些测试仍然成立：

- F07-T17 和 F13-T01 按开头找到它们的那一行，把它的文字所在的列和 `--lang en|zh` 的比较。`edit ID` 占 7 列，所以第二列仍在第 24 列之后。
- F08-T14 检查 `check` 跟在 `init` 后面，F09-T01 检查 `list` 和 `show` 跟在 `check` 后面，F10-T01 检查 `search` 跟在 `show ID` 后面，F11-T01 检查 `menu new` 在 `search` 之后、`menu show` 跟在它后面，F14-T01 检查 `menu suggest` 跟在 `menu show` 后面，F15-T01 检查 `add` 在 `search` 之后、文字在 `--lang en|zh` 的那一列。`edit` 那一行都不在这些成对的行之间。F15 的修测试之后，F11-T01 按开头找到 `menu new` 那一行，所以 `add` 和 `menu new` 之间多一行没有关系。F15-T01 只对它自己的十个命令比较整份帮助，F14-T01 只对它自己的九个命令比较。
- F09-T19、F11-T27、F11-T32、F11-T35、F13-T22、F13-T27、F14-T21、F14-T31 和 F15-T24 拿真实 `COMMANDS` 的一份帮助和另一份比较。`edit` 是一个词，所以 `recipe-menu menu` 仍然只列出三个 `menu` 命令，这是 F11-T32 和 F14-T21 的要求。
- F15-T03 比较 `Context` 各字段的名称，F16 不加字段。它的第 5 项在被监视的标准输入下运行 `list`、`check`、`show tomato-egg`、`menu show 2026-W47` 和 `--help`。它们都不运行 `edit`，帮助也和它自己相等。
- F05-T10 和 F05-T11 通过 `tests/f05_texts.py` 的 `KEYS_START`，检查设置的 `UNKNOWN_KEY` 的键列表以 `language`、`meals` 和 `servings` 开头。F14-T23 还通过 `tests/f14_support.py` 的 `assert_settings_problems` 检查它的第四个键是 `dishes`。`editor` 是第五个，所以这三个测试都成立。
- F05-T02、F05-T03、F14-T22、F15-T02 和其他创建设置的测试最多给出四个值，所以每次比较的两边 `editor` 都得到它的默认值。
- F03-T30 写的 `editor = "C:\Program Files\notepad.exe"` 是语法错误，`read_toml` 在读任何键之前就报告它。
- 没有测试运行 `edit`，在 mock 之前它给出 `Unknown command "edit".`，也没有测试要求这一行。F15 的 `ID_EXISTS` 只是在文字里写到 `recipe-menu edit`。
- F05 设计 2.3 的示例写了 `editor = 1`，要求得到 `UNKNOWN_KEY`。F16 之后，这一行在位置 `editor` 上给出 `NOT_A_TEXT`。没有测试运行这一行，因为 F05-T11 用的是 `colour = 1`。已批准的 F05 设计保持原文，3.2 给出 F16 之后的规则。

F16 按各自设计的规定使用这些接口，不修改其中任何一个：

- F02 的 `BiText`、`Lang`、`Message`、`Plural` 和 `and_list`。
- F03 的 `DataFolder`（以及 `recipe_file` 和 `relative`）、`Problem`、`Severity` 和 `read_toml`，以及 `datafile` 的提示 `NOT_A_TEXT`、`EMPTY_TEXT` 和 `UNKNOWN_KEY`（F03 设计 2.10）。
- F04 在 `datafile` 里的 `read_text` 和 `report_unknown_keys`（F04 设计 3.2）、`is_recipe_id` 和 `list_recipe_ids`，以及通过 `check_recipe` 使用的 `read_recipe`。
- F05 在 `app` 里的 `Argument`、`Arguments`、`Command`、`Context`、`FolderUse`、`UsageError`、`first_error` 和 `stop_at_error`，在 `settings` 里的 `Settings` 和 `read_settings`（加上 3.1 和 3.2 的添加），以及在 `cli` 里的 `COMMANDS` 和 `main`。
- F14 在 `datafile` 里的 `read_file_text`。
- F15 的 `Context.input`，以及 `check` 里的 `check_recipe` 和 `problem_block`。

### 3.1 `Settings.editor`

- 模块：settings
- 功能：`edit` 用来打开菜谱的程序，以及它的选项（[需求 4](../../requirements.zh-CN.md#4-功能点)，架构 5.1）。`read_settings` 从键 `editor` 填入它（3.2），`edit` 启动它（选择 4）。

签名：

```python
@dataclass(frozen=True, slots=True)
class Settings:
    language: Lang | None = None
    meals: tuple[Meal, ...] = (Meal.LUNCH, Meal.DINNER)
    servings: int = 2
    dishes: tuple[int, int, int] = (1, 1, 1)
    editor: tuple[str, ...] = ("notepad",)

    def dishes_for(self, meal: Meal) -> int: ...
```

参数：

| 名称 | 类型 | 含义 | 约束 |
| --- | --- | --- | --- |
| `editor` | `str` 组成的元组 | 程序，然后是它的选项，也就是选择 3 拆出的词。`edit` 在它们后面加上菜谱的文件。 | 至少一项。第一项不为空。每一项都没有 U+0000。其他项可以为空。 |

其他字段保持它们的含义和约束（F05 设计 2.2，F14 设计 3.1）。

- 返回值：一个 `Settings`。两个设置的五个字段都相等时才相等，`Settings` 可以求哈希。`Settings()` 以及 F01 到 F15 的每个调用，`editor` 都保持 `("notepad",)`。

错误：

F05 设计 2.2 和 F14 设计 3.1 的错误仍然有效，`editor` 带来这些错误：

| 错误 | 何时发生 |
| --- | --- |
| `TypeError` | `editor` 不是元组，或者里面有一项不是 `str`。 |
| `ValueError` | `editor` 是空的，它的第一项是空的，或者某一项里有 U+0000。 |

- 副作用：无
- 性能指标：无

示例：

```python
from recipe_menu.lang import Lang
from recipe_menu.settings import Meal, Settings

defaults = Settings()
assert defaults.editor == ("notepad",)
code = Settings(editor=("code", "--wait"))
assert code.editor == ("code", "--wait")
assert code != defaults
whole = Settings(Lang.EN, (Meal.LUNCH, Meal.DINNER), 2, (1, 1, 1), ("notepad",))
assert whole == Settings(Lang.EN)
assert hash(whole) == hash(Settings(Lang.EN))
assert Settings(editor=("code", "")).editor == ("code", "")

Settings(editor=())  # raises ValueError
Settings(editor=("", "--wait"))  # raises ValueError
Settings(editor=("vi", "a\x00b"))  # raises ValueError
Settings(editor="notepad")  # raises TypeError
Settings(editor=["notepad"])  # raises TypeError
Settings(editor=("code", 1))  # raises TypeError
```

### 3.2 `read_settings`：键 `editor`

- 模块：settings
- 功能：把 `settings.toml` 里可选的键 `editor` 读进 `Settings.editor`，并和其他键一样报告它的问题和位置（F05 设计 2.3，选择 3）。`cli` 和 `check` 和以前一样调用 `read_settings`。

签名：

```python
def read_settings(folder: DataFolder) -> tuple[Settings | None, tuple[Problem, ...]]: ...
```

参数：

| 名称 | 类型 | 含义 | 约束 |
| --- | --- | --- | --- |
| `folder` | `DataFolder` | 数据文件夹。 | 无 |

- 返回值：F05 设计 2.3 和 F14 设计 3.2 的 `(settings, problems)` 这一对，加上下面这些内容。
  - 文件可以有键 `editor`，它的文字按选择 3 拆成词，比如 `editor = "code --wait"`。没有这个键时，`settings.editor` 是 `("notepad",)`。
  - `settings.editor` 按顺序放着这段文字拆出的词，不带把它们括在一起的引号。
  - 文件顶层的键是 `language`、`meals`、`servings`、`dishes` 和 `editor`，按这个顺序。所以 `UNKNOWN_KEY` 用“多个键”的写法列出“language, meals, servings, dishes, and editor”和“language、meals、servings、dishes 和 editor”。

新问题的位置如下：

| 位置 | 英文 | 中文 |
| --- | --- | --- |
| `editor` | `editor` | `编辑器` |

`read_settings` 对 `editor` 做这些检查。没有这个键不产生问题。

| 部分 | 检查 | 问题 | 位置 | 类型 |
| --- | --- | --- | --- | --- |
| `editor` | 值不是文字，比如 `editor = 1` 或 `editor = ["code"]`。 | `datafile` 的 `NOT_A_TEXT`，`key` 设为 `editor` | `editor` | 错误 |
| `editor` | 文字是空的，或者只有空白。 | `datafile` 的 `EMPTY_TEXT`，`key` 设为 `editor` | `editor` | 错误 |
| `editor` | 文字在带引号的部分里结束，第一个词是空的，或者某个词里有 U+0000。 | `EDITOR_NOT_A_COMMAND` | `editor` | 错误 |

每个值最多产生一个问题，就是表中第一个适用的那个。`editor` 的问题排在 `dishes` 的问题之后、文件顶层的未知键之前。

这些是 `settings` 的新提示：

| 名称 | 英文 | 中文 |
| --- | --- | --- |
| `EDITOR` | `editor` | `编辑器` |
| `EDITOR_NOT_A_COMMAND` | `"editor" must name a program and then its options, such as editor = "code --wait". Put a path with spaces in double quotation marks, and close each one.` | `“editor”必须先写程序，再写它的选项，比如 editor = "code --wait"。带空格的路径要放在英文双引号里，每个引号都要配对。` |

错误：无。`read_settings` 遇到坏数据从不抛异常。

- 副作用：和以前一样，通过 `read_toml` 读取 `settings.toml`。它不写任何东西。
- 性能指标：无

示例：

这个示例里，`folder` 是示例数据文件夹 `tests/data/example/` 的一份新副本上的 `DataFolder`。

```python
from recipe_menu.lang import BiText, Lang
from recipe_menu.settings import Settings, read_settings


def settings_of(*lines: str) -> tuple[Settings | None, list[str]]:
    folder.settings.write_text("".join(f"{line}\n" for line in lines), encoding="utf-8")
    settings, problems = read_settings(folder)
    return settings, [problem.text(Lang.EN) for problem in problems]


assert settings_of('editor = "code --wait"') == (Settings(editor=("code", "--wait")), [])
assert settings_of('editor = "  notepad  "') == (Settings(), [])
notepad_pp = r"""editor = '"C:\Program Files\Notepad++\notepad++.exe" -multiInst -nosession'"""
program = r"C:\Program Files\Notepad++\notepad++.exe"
assert settings_of(notepad_pp)[0] == Settings(editor=(program, "-multiInst", "-nosession"))
assert settings_of("editor = 'code --file=\"a b\"'")[0] == Settings(editor=("code", "--file=a b"))

not_a_command = (
    '"editor" must name a program and then its options, such as editor = "code --wait". '
    "Put a path with spaces in double quotation marks, and close each one."
)
assert settings_of(r"""editor = '"C:\Program Files\x.exe --wait'""") == (None, [not_a_command])
assert settings_of("""editor = '"" --wait'""") == (None, [not_a_command])
assert settings_of('editor = "vi \\u0000"') == (None, [not_a_command])
assert settings_of("editor = 1") == (None, ['"editor" must be a text in quotation marks.'])
assert settings_of('editor = "   "') == (None, ['"editor" is empty.'])
settings, texts = settings_of("dishes = 2", "editor = []", "colour = 1")
assert settings is None
assert texts[1:] == [
    '"editor" must be a text in quotation marks.',
    'Unknown key "colour". The keys are language, meals, servings, dishes, and editor.',
]

folder.settings.write_text("editor = 1\ncolour = 1\n", encoding="utf-8")
_, problems = read_settings(folder)
assert [problem.place for problem in problems] == [BiText("editor", "编辑器"), None]
keys_zh = "未知键“colour”。可用的键：language、meals、servings、dishes 和 editor。"
assert problems[1].text(Lang.ZH) == keys_zh
```

## 4. 架构师审查

| 项目 | 结果 | 备注 |
| --- | --- | --- |
| 符合模块划分和数据模型 | 通过 | `edit` 是架构 3 交给 F16 的命令模块，位于 `src/recipe_menu/commands/edit/`，只导出 `EDIT_COMMAND`。它只引用 `app`、`lang`、`text`、`datafile`、`recipes` 和 `check`。这些都在它那一行里，`edit --> check` 也是架构 4 里的一个箭头。它从 `context.settings.editor` 读编辑器，所以既不需要 `settings`，也不需要 `units`、`catalog`、`menus` 或 `shopping`。第 3 节加上的正是架构 3 和 5.1 为 F16 计划的东西：`settings.toml` 的键 `editor`，以及 `Settings.editor`。它是一个 `str` 元组，在带 `slots=True` 的冻结数据类里有默认值，所以架构 8 的值规则成立。拆分这个键的代码放在读这个文件的 `settings` 里，每个新文件都只属于一个模块。`edit` 不写任何文件，所以架构 1 的“你的文件保持你写的样子”成立：只有编辑器修改菜谱。任务说明第 1 点，要点 C：在做法 1 下，`edit` 用三种方式接触外部世界，而架构 4 和 8 把这些留给 `cli`。`shutil.which` 从进程的环境里读 `PATH`、`PATHEXT` 和 `NoDefaultCurrentDirectoryInExePath`，编辑器得到这个环境、当前文件夹和控制台。所以 `main(environ={})` 不再能让 `edit` 不碰进程的 PATH，选择 9 也这样说。架构师在做法 1 下写的规则要写明这三点，而不只是启动一个程序。备注 1，不阻塞：要点 C 对做法 2 的描述是公正的，但漏了它的好处。在做法 2 下，架构 8 的规则保持完整：`main` 会在它的 `environ` 的 PATH 里查找，`edit` 的测试不启动任何进程，只有 `cli` 里启动函数的测试会启动。“它的测试仍然需要一个替身来真正启动”只对那一个测试成立。架构师仍然推荐做法 1：只有一个命令启动一个程序，而且需求点名了这个程序；做法 2 为此给 `app` 加一个启动并等待的接口，给每个上下文加一个字段。摘要说“对你来说一样”是对的，因为 Troy 看不出区别。要点 C 可以在修订时加上这个好处。第 3 节那句“要点 B 和 C 修改架构 4、6 和 8”只对各自的做法 1 成立。要点 B 的做法 2 修改原型，不改架构。要点 C 的做法 2 修改架构 5.2 的 `Context` 一行，架构 8 也要在 `cli` 做的事里写上启动编辑器。任务说明第 4 点，速度：在 main 未改动的副本和模型上，`import recipe_menu.cli` 都不加载 `subprocess`、`shutil` 或 `threading`，而 `time` 已经加载。模型的五个新文件，`edit` 的四个和 `settings` 的一个，在 9 次预热后的 `python -X importtime` 里自身耗时 3.2 到 3.3 毫秒。如果在顶部引用，`subprocess` 会增加 5.0 到 8.7 毫秒，`shutil` 会增加 6.3 到 6.9 毫秒，所以在函数里引用让每个命令启动时少花大约 11 到 15 毫秒。选择 12 的“几毫秒”成立，`check` 在 PT01 下的 0.858 秒会变成大约 0.861 秒。这些时间来自审查在 Troy 电脑上的沙箱，不是 v0.2 的发布测试。 版本 1.1 不通过这一项。它不改任何模块、包内的引用、值或数据文件，`ctypes` 是标准库模块（ADR-0001）。但它给 `edit` 增加了一种接触外部世界的方式，而没有哪条规则写到它。选择 4 让 `edit` 通过 `ctypes` 调用 Windows 的两个函数：`GetThreadErrorMode` 读取它所在线程的错误模式，`SetThreadErrorMode` 在 `Popen` 期间修改它。架构 4 说只有 `cli` 接触外部世界，它唯一的例外写的是：`edit`“在进程的 `PATH` 上找到设置里指定的编辑器，启动它，并等它结束”。架构 8 的规则“程序”和 ADR-0013 的决定写明了做法：`shutil.which`、不带 shell 的 `subprocess.Popen`、每次半秒的等待，而且只在启动编辑器的函数里引用 `subprocess` 和 `shutil`。ADR-0013 列出了启动接触外部世界的三种方式，并让 `edit` 的其他每次读取都遵守 ADR-0003 的规则。这些地方都没有写到 `ctypes`、对 Windows 的调用或错误模式，架构 10 也没有写到替换 `ctypes` 属性的测试。选择 9 把这个例外理解为包括这项修改，因为修改是启动的一部分。架构师按例外的原文理解，所以这项修改需要在架构里写明，由 Troy 批准（发现 1）。修改本身符合模块划分：它留在 `edit` 启动编辑器的那个函数里，只影响调用 `Popen` 的线程，编辑器也不继承它（第 5 项）。第 2 轮这一项通过，因为发现 1 已经改好。选择 9 不再说这项修改符合现有写法。它写出了这项修改超出的四处，并按原文转述每一处：架构 4 的唯一例外，只写了找到、启动和等待；架构 8 的规则“程序”，只写了 `shutil.which`、不经 shell 的 `Popen`、每半秒一次的等待，以及只引用 `subprocess` 和 `shutil`；架构 10 的“命令启动的程序”一项；以及 ADR-0013 的决定和背景。F 点把这项修改交给 Troy：做法 1 把它写进架构（推荐），做法 2 保留对话框、放弃修复，E 点也就不用决定了。按做法 1，选择 9 列出了架构师在这个 bug 的测试 PR 之前用 `[docs]` PR 写下的内容，正是发现 1 要求的：架构 4 的例外写明错误模式这一步；规则“程序”写明只在启动编辑器的函数里引用 `ctypes`，用 `getattr` 读取 `ctypes.WinDLL`，只调用 `GetThreadErrorMode` 和 `SetThreadErrorMode`，从不调用 `SetErrorMode`，其他模块都不引用 `ctypes`；架构 10 写明通过 `monkeypatch` 的测试和在 Windows 上的手动检查；再加一份新的 ADR，ADR-0013 仍是已接受，架构 6 不变。架构师重读了架构 1、4、6、8、10，ADR-0001、ADR-0003 和 ADR-0013，没有找到这项修改超出的其他内容。架构 8 的规则“外部世界”和 ADR-0003 把命令行、环境、日期和控制台留给 `cli`，线程的错误模式不在其中。ADR-0001 列出的标准库模块只是举例，ADR-0013 对 `shutil` 和 `time` 也是这样理解的。这项修改本身仍然符合模块划分，和第 1 轮的结论一样。版本 2.1 这一项通过。它不增加模块、包内引用、值、数据文件或文件。`edit` 现在自己从 `os.environ` 读取 `PATH`，并对每个完整路径的文件夹调用一次 `shutil.which`；从版本 8.0 起，架构 4 的例外和架构 8 的规则“程序”允许这样做，ADR-0015 记录了这个决定。架构师把第 2 节的规则、选择 4、2.2 的第 4 步及其 `EDITOR_NOT_FOUND` 那一行，以及 2.1 和 2.2 的副作用，和这些原文逐一对照。用 `os.path.dirname` 判断文件夹部分及其例子、`Path(entry).is_absolute()`、按 `PATH` 的顺序调用 `shutil.which(str(Path(folder, program)))`、`PATH` 没有设置或为空时不找任何文件夹、不退回到 `os.defpath`，以及不管 `NoDefaultCurrentDirectoryInExePath` 怎么设都不在当前文件夹里找，全部一致。设计没有加上自己的规则：`C:ed` 和跳过用双引号括起来的条目来自 ADR-0015，选择 10 的测试里的空条目，是给架构 10 写明的那个测试多加的一种情况。`os` 和 `pathlib` 是标准库模块（ADR-0001）。备注 16，不阻塞：选择 9 里为 bug #132 写的几条，仍用现在时说错误模式的修改超出了架构 4、8、10 和 ADR-0013 的“现有写法”，并描述了将来记录它的那个 `[docs]` PR。从 2026-11-29 起，架构 7.0 和 ADR-0014 已经记录了这项修改，而设计里没有一处提到 ADR-0014。以后的修订可以像新加的 bug #145 那一条一样，写明架构 4、8、10 和 ADR-0014 给出了这项修改，这样前面几条读起来就是历史。 |
| 遵守错误处理和命名约定 | 通过 | `run` 只在 ID 不符合 `is_recipe_id` 时抛出 `UsageError`，不带提示，和 `show` 一样（ADR-0008）。列目录的第一个错误通过 `first_error` 和 `stop_at_error` 让 `edit` 停下，编辑器之前和之后都是这样。`UNKNOWN_ID`、`EDITOR_NOT_FOUND`、`EDITOR_NOT_STARTED`、`EDITOR_FAILED` 和 `GONE` 在错误流上结束 `edit`，退出码 1。报告不论退出码都写到输出流，正如架构 6 对 `check` 的规定，以及 v0.2 测试计划对 `add` 和 `edit` 的规定。编辑器无法启动或出错时退出码为 1，符合架构 1，因为命令没有成功，和 F15 输入提前结束一样。`edit` 只捕获 `Popen` 的 `OSError` 和分步等待的 `subprocess.TimeoutExpired`，都写明了名字，并让 `KeyboardInterrupt` 传给 `cli`。名称遵守架构 8。模块和它的命令同名。`edit` 的 18 条消息和 `settings` 的 2 条消息是各自模块 `messages.py` 里的 UPPER_SNAKE 常量。计数是 `Plural` 值，计数的列表来自 `and_list`，键 `editor` 是一个小写英文单词。任务说明第 1 点，要点 B：做法 1 修改架构 6，选择 8 也这样说。架构 6 规定，不是问题的消息用完整路径写文件，而 ADR-0009 和 ADR-0011 要求其他每种情况各自修改架构。`edit` 的第一行不是问题，所以做法 1 需要加一种情况，就像 `menu suggest` 的换菜行那样（ADR-0011）。做法 2 不需要修改架构，但要通过需求变更流程修改原型，要点 B 也这样说。架构 6 还没有一行讲命令启动的程序。不论要点 C 选哪种做法，架构师的 `[docs]` PR 都会加上这一行：找不到编辑器、无法启动它，或者它以非 0 的退出码结束时，由 `edit` 捕获，退出码为 1，错误流上写一行。在模型上用 ruff 0.17.4 和项目的 `pyproject.toml` 检查，它只对函数里的每个 import 报 `PLC0415`，对 `Popen` 的调用报 `S603`。加上选择 4 的 `noqa` 注释后，这段代码里它不再报别的。备注 2，不阻塞：`EDITOR_NOT_STARTED` 的原因是 Windows 的文字，用 Windows 的语言，而且可能带一个原样的 `%1`。在模型上，`PATHEXT` 找到的一个 `.py` 文件给出 `The system says: %1 is not a valid Win32 application`，中文时也一样。一个名叫 `bogus.exe` 的文本文件给出 `This version of %1 is not compatible with …`。`datafile` 也这样转述 Windows 的原因，所以选择 4 可以写明这种情况，保持不变。备注 3，不阻塞：选择 5 说按 Ctrl+C 后 `Popen.wait` 给编辑器四分之一秒。CPython 3.13 等待的是 `min(0.25, remaining)` 秒，`remaining` 是超时剩下的时间。在 Windows 上，中断要到半秒的一步结束时才到，所以常常一点也不等。不论哪种情况，编辑器都不会被停止，所以只需要改措辞：“最多四分之一秒”。 版本 1.1 保持这些。`edit` 不捕获新的异常，架构 6 里命令启动的程序那一行仍然成立：不是程序的文件给出 `EDITOR_NOT_STARTED` 和退出码 1，现在是马上给出。按 E 点的做法 1，不增加提示。`SEM_FAILCRITICALERRORS` 是内部的 UPPER_SNAKE 常量，名称就是 Windows 给这个标志的名称。在选择 4 的启动模型上，用项目的 `pyproject.toml` 运行 ruff 0.17.4，它恰好对函数里的三个引用各标出一次 `PLC0415`，对 `Popen` 标出 `S603`；带上选择 4 的 `noqa` 注释后，它什么也不标出：`B009` 不标出带默认值的 `getattr`。mypy 2.4.1 的严格模式在 `--platform linux`（CI 的运行方式）和 `--platform win32` 下都通过这个模型。直接写 `ctypes.WinDLL` 在 `--platform linux` 下会报错（`attr-defined`），所以选择 4 的 `getattr` 也是 CI 上的 mypy 需要的。架构 8 的规则“程序”属于发现 1。备注 9，不阻塞：第 5 步要在“`edit` 写出任何一行之前”把原来的模式改回去。现在的 `_start` 在它的 `except OSError` 里写出 `EDITOR_NOT_STARTED`，所以给同一个 `try` 加上 `finally`，会在写出这一行之后才改回模式。在捕获 `OSError` 的 `try` 里面，只给 `Popen` 的调用套一个带 `finally` 的 `try`，就能保持设计的顺序。带着这个标志写出这一行不会弹出对话框，Troy 也看不出差别，所以测试计划可以检查这个顺序，也可以不检查。第 2 轮这一项仍然通过。选择 4 现在把恢复原来模式的一步放在一个只包住 `Popen` 调用的 `try` 的 `finally` 里，这个 `try` 位于捕获其 `OSError` 的那个 `try` 里面，所以 `edit` 写出 `EDITOR_NOT_STARTED` 之前，模式已经改回去了（采纳了备注 9）。`Popen` 不放在 `with` 语句里，`edit` 仍然只捕获 `Popen` 的 `OSError` 和等待步骤的 `subprocess.TimeoutExpired`。备注 12，不阻塞：选择 4 给出的理由是 `Popen.__exit__` 会不带超时地等待。在项目的 Python 3.13.18 里，除了 `KeyboardInterrupt` 之外，`__exit__` 在每种退出时都不带超时地调用 `wait()`；遇到 `KeyboardInterrupt` 时，它最多等四分之一秒。所以这个理由成立：`with` 里出现 Ctrl+C 以外的异常时，`edit` 会一直等到编辑器关闭。这句话可以加上“Ctrl+C 之后除外”，也可以不改。版本 2.1 这一项仍然通过。查找不会抛出新的异常，`edit` 也不捕获新的异常。某个位置没有这个程序时，`shutil.which` 给出 `None`；所有位置都没有时，接着就是 `EDITOR_NOT_FOUND` 和退出码 1，正如架构 6 那一行所说。提示、退出码和输出流都不变。在第 4 步的模型上，用项目的 `pyproject.toml` 运行 ruff 0.17.4，除了 `shutil` 的引用已经带着的 `PLC0415`，它只在 `os.path.dirname(program)` 上报 `PTH120`；mypy 2.4.1 的严格模式在 `--platform linux` 和 `--platform win32` 下都通过。备注 15，不阻塞：选择 4 写明 ruff 会报的是 `S603` 和 `PLC0415`，没有写 `PTH120`，而项目选用的 `PTH` 规则会对 `os.path.dirname` 报这一条。架构 8 和 ADR-0015 要求用 `os.path.dirname`，选择 4 也说明了为什么不能换成 `pathlib`，所以那一行需要带理由的 `# noqa: PTH120`，和另外两处一样。选择 4 可以在以后的修订里写明这一点，主会话也可以把它写进修复 PR 的任务说明。 |
| 不和已有接口重复 | 通过 | `edit` 用 `is_recipe_id` 和 `list_recipe_ids` 的列表检查 ID，用 `read_file_text` 读文件。它用 `check_recipe` 检查菜谱，用 `problem_block` 写问题，用 `stop_at_error` 停下。`settings` 用 `read_text` 以及 `datafile` 的消息 `NOT_A_TEXT` 和 `EMPTY_TEXT` 读这个键。两者都没有重新造这些东西。选择 3 的拆分规则是新的，标准库里没有合适的。在 POSIX 模式下，`shlex.split` 把引号外的 `\` 当作转义，所以 `C:\Tools\ed.exe` 会丢掉分隔符。在另一种模式下，它把引号留在词里。`ID_ARGUMENT`、`NOT_A_RECIPE_ID`、`UNKNOWN_ID`、`ERROR_COUNT`、`WARNING_COUNT` 和 `FIX_AND_CHECK` 的副本是内部消息，架构 8 把它们留在各自模块里，F13 到 F15 的审查也接受了这种做法。备注 4，不阻塞：`edit` 还重复了 `add` 的内部代码，即问题的计数，以及读列表并在第一个错误处停下。前几次审查提到的后续 `[refactor]` PR 可以让两者共用，比如通过两个命令都引用的 `check`。 版本 1.1 不增加接口：错误模式的修改在 `edit` 启动编辑器的内部函数里，现在 `src/` 里没有哪个模块修改错误模式。`tests/test_f16_start.py` 的 `_no_system_dialog` 在 Windows 上围绕 F16-T16 的一次启动设置进程的模式。它是测试代码，修复之后仍然成立；在修复合并之前，它让 F16-T16 在 Windows 上不必等那个对话框。第 2 轮没有增加接口：选择 4 的 `finally` 在同一个内部函数里。版本 2.1 不增加接口：查找在 `edit` 找编辑器的内部函数里。它没有重新造标准库在这种情况下已经提供的东西。ADR-0015 记录了在 Windows 上 `shutil.which(name, path=...)` 仍然先找当前文件夹，选择 4 也说明了为什么 `os.defpath` 和 `os.get_exec_path()` 不合适。现在除了 `cli`，`src/` 里没有哪个文件读取 `os.environ`。 |
| 只依赖排序在前面的功能 | 通过 | F16 用到 F02 的 `text`、F03 和 F14 的 `datafile`、F04 的 `recipes`、F05 的 `app`、`settings` 和 `cli`、F07 和 F15 的 `check`，以及 F15 的 `Context.input`。它复制了 F09 和 F15 的文字。这些功能都排在 F16 前面，并已在 main 上验收，F15 在提交 902ed65 中验收。F05 是 F16 那一行的硬依赖，F07 是软依赖。F14 和 F15 通过共享模块 `datafile`、`app` 和 `check` 进入 F16，这些模块指向更早的功能，正如架构 4 所允许的。没有后续功能建立在 F16 之上。`subprocess`、`shutil` 和 `time` 是标准模块（ADR-0001），所以 R16 没有要审查的。`docs/rules.md` 里没有类型为 Review、由架构师执行的 P 规则。 版本 1.1 不增加对功能或包的依赖。`ctypes` 是标准库模块（ADR-0001），所以和选择 9 说的一样，R16 没有要审查的。`docs/rules.md` 2.2 里仍然没有类型为 Review、由架构师执行的 P 规则。第 2 轮没有增加依赖。版本 2.1 不增加对功能或包的依赖。`os` 和 `pathlib` 是标准库模块（ADR-0001），所以 R16 没有要审查的。`docs/rules.md` 2.3 里仍然没有类型为 Review、由架构师执行的 P 规则。 |
| 不在模块之间增加隐性耦合 | 通过 | 设计写下了每个假设。`check_recipe` 得到的是编辑器结束后列出的 ID，正如 F15 设计 3.4 的要求。`edit` 精确比较 ID，所以在 Windows 上它不会为 `tomato-egg` 打开 `Tomato-Egg.toml`。第一行取决于 `context.settings.editor == ("notepad",)`，要点 D 的提示只取决于退出码、`time.monotonic()` 量出的时长，以及 `read_file_text` 的两次结果。编辑器得到的是控制台，而不是 `context.out`。选择 4 和 6 写明了这些。任务说明第 2 点，在 Windows 11 上用 Python 3.13.18 在第 2、3 节的模型上运行，替身编辑器都不打开窗口：(a) `shutil.which` 借助 `PATHEXT` 在名为 `Microsoft VS Code\bin` 的文件夹里找到了 `code.CMD` 和 `stand-in-editor.CMD`。`Popen` 不经过 shell 运行了这个 `.cmd`，参数是 `--wait` 和数据文件夹 `数据 文件夹` 的完整路径，路径是一个参数。v0.2-S12 第 1 到 3 步和 v0.2-S13 第 1 到 3 步的输出与设计给出的各行一致。替身在 S12 的每一步各运行一次，在 S13 第 1、2 步里没有运行。(b) 在一个没有窗口的控制台里，`edit` 等待一个运行 6 秒、没有控制台的替身时发出 Ctrl+C，0.24 秒后得到 130，只写出了第一行。替身继续运行并结束。不带超时的普通 `Popen.wait()` 直到替身结束才醒来，即 Ctrl+C 后 4.1 秒，所以选择 5 的半秒分步是必要的。(c) 等 1 秒、不做修改的替身得到了提示，然后在输入结束时进行检查。等 2.2 秒的替身走普通路径。(d) 选择 3 表里的 7 行都成立。`\` 保持原样，制表符和 U+3000 分隔词，`a"b c"d` 给出 `ab cd`，`'""'` 给出 `EDITOR_NOT_A_COMMAND`，放在双引号里的路径给出 TOML 的转义消息，它会指向单引号。4 个示例成立：40 个断言和 6 个 `# raises`。(e) 在不设 `NoDefaultCurrentDirectoryInExePath` 时，也就是 Troy 电脑上的情况，当前文件夹里的 `stand-in-editor.cmd` 比 PATH 上的那个先运行，这就是第四条风险。这个 Claude 会话设置了这个变量，所以在这里 `shutil.which` 跳过当前文件夹。没有运行的：记事本、VS Code，以及在真正的控制台里在提示处按 Ctrl+C，因为测试程序无法在控制台里按键。进程内的检查对提示处的 `KeyboardInterrupt` 给出 130，和 `add` 一样。Windows 11 记事本：在这台电脑上，`shutil.which("notepad")` 给出 `C:\WINDOWS\system32\notepad.EXE`，一个映像文件重定向会改为启动应用商店版记事本 11.2609。微软 2023-01-19 的 Windows Insider 博客只说有一个设置决定文件在新标签页还是新窗口里打开。它没有说被启动的进程交出文件后会做什么，也没有说在没有窗口打开时它是不是那个窗口。任务说明第 5 点：在 WSL Ubuntu 22.04 上用 Python 3.10.12，在 CI 运行器的 PATH 上 `shutil.which("notepad")` 给出 `None`，所以 `edit` 在那里给出 `EDITOR_NOT_FOUND`，什么都不启动。CI 上的测试不会启动默认编辑器。带 `#!` 和可执行位的替身能被找到，并把含空格和中文的路径作为一个参数收到；没有可执行位的文件找不到。Linux 上没有这个键的用户得到 `EDITOR_NOT_FOUND`，它的消息说明怎样写编辑器。备注 5，不阻塞：v0.2-S19 那一项把“第 1、2 步里被启动的 `notepad.exe` 就是那个窗口”当作事实。它可以说明这一点没有验证过。如果记事本在那里也马上结束，要点 D 的做法 1 仍然在你修改之后检查，只是多出提示这一行。备注 6，不阻塞：选择 4 只提到 `%NAME%`。在模型上，含 `&`、不含空格的数据文件夹路径让批处理编辑器收到的路径被截断，cmd.exe 把路径的其余部分当作命令运行。它还丢掉了 `^`。在含空格的路径里，`&` 和 `^` 保留，`%PATH%` 被展开。ID 里从不会有这些字符，数据文件夹是 Troy 自己选的，所以这不是安全漏洞。选择 4 可以写明不含空格的路径里的 `&`、`\|`、`<`、`>` 和 `^`，以及任何路径里的 `%`。备注 7，给测试经理：在 Troy 的电脑上，默认值会找到真正的记事本。一个运行 `edit` 的测试如果既没有这个键，也没有自己的 PATH，就会启动记事本并一直等到有人关闭它。选择 10 让每个测试默认值的测试设置 PATH。测试计划可以让每个运行 `edit` 的测试都这样做，比如用一个把 PATH 设为空文件夹的 fixture，这样忘了写键的测试在 Windows 上也会得到 `EDITOR_NOT_FOUND`。测试当前文件夹的测试要自己设置或删除 `NoDefaultCurrentDirectoryInExePath`，因为 Claude 的会话设置了它，而 Troy 的终端没有。 版本 1.1 写下了它的假设：`Popen` 在调用它的线程上调用 `CreateProcess`，子进程继承进程的错误模式而不继承线程的，测试替换 `ctypes.WinDLL`（选择 4 和 10）。架构师在 Troy 的电脑上，用 Windows 11 和项目环境里的 Python 3.13.18，在选择 4 的模型上检查了这些假设。Git Bash 给进程的模式是 0x0003，给线程的是 0x0000。模型把进程的模式设成 0（和 PowerShell 下一样），把线程的设成 0x8000。这时用 `Popen` 启动一个名为 `bogus.exe` 的文本文件，看到线程的模式是 0x8001，两次运行都在 0.012 到 0.014 秒内抛出 `winerror` 为 216 的 `OSError`，没有弹出对话框。之后线程的模式回到 0x8000，进程的模式一直是 0。通过模型在设置了标志时启动的子 Python 报告进程模式 0x0000、线程模式 0x0000，和不做修改时启动的子进程一样。所以产品经理在 Python 3.14 上的检查在 3.13.18 上也成立，编辑器启动时的错误模式和以前一样。在 WSL Ubuntu 22.04 的 Python 3.10.12 上，`ctypes` 没有 `WinDLL`。在它上面设置一个替身，配上抛出异常的 `Popen`，看到 `Popen` 期间的模式是 0x8001，之后是 0x8000。替身的 `SetThreadErrorMode` 给出 0 时，`Popen` 期间看到的是 0x8000，也没有第二次调用，和 E 点说的一样。Python 3.13.18 的 `shutil.which` 每次调用都检查 `sys.platform == "win32"`，所以选择 10 的接缝是行得通的那个。main 上 `edit` 的代码从不读取 `ctypes`，所以这样的测试在 `Popen` 期间看到的是初始模式，在 Linux 上失败，符合 R09 的要求；CI 也会运行它，符合 R10 的要求。没有运行的：不做修改时的启动，它会在 Troy 的桌面上留下一个对话框；产品经理看到过它。备注 10，不阻塞：`import ctypes` 在每个系统上都需要 Python 的 `_ctypes` 扩展。在没有它的 Python 上，`edit` 会以 traceback 结束，在 Linux 上也一样，而在那里它根本用不到 `ctypes`。项目环境的 Python 和 WSL 的 Python 都有它。选择 4 可以写明这个假设，也可以不写。第 2 轮这一项仍然通过。选择 4 现在写明了备注 10 的假设：`import ctypes` 在每个系统上都需要 Python 的 `_ctypes` 扩展，在没有它的 Python 上，`edit` 启动编辑器时会以回溯信息结束。项目的 Python 3.13.18 有它，第 1 轮的复现已经表明了这一点。所以版本 1.1 没有留下没写明的假设。版本 2.1 写明了它的假设：`os.path.dirname` 和 `shutil.which` 用的是同一个判断，`pathlib` 把 `./ed` 读成 `ed`，在 Windows 上 `os.defpath` 是 `.;C:\bin`，`edit` 每次查找都读取 `PATH`，所以 `monkeypatch` 能改到它，版本测试把替身所在的文件夹以完整路径放在最前面。架构师删除了 `NoDefaultCurrentDirectoryInExePath`，用 Windows 上的 Python 3.13.18 和 WSL Ubuntu 22.04 里的 Python 3.10.12 运行了第 4 步的模型。在 Windows 上，`os.path.dirname` 对 `tools/ed`、`./ed`、`C:\Tools\ed.exe`、`.\ed` 和 `C:ed` 都给出文件夹部分，对 `notepad` 和 `code` 都不给；而 `Path(...).parent` 对 `./ed` 和 `notepad` 都给出 `.`。`Path(entry).is_absolute()` 对空条目、`.`、`bin`、用双引号括起来的条目、`C:tools` 和 `\tools` 为假，对 `C:\Windows\System32` 和 `\\server\share\tools` 为真。当前文件夹和它的 `bin` 里各放一个 `notepad.cmd`，一个完整路径的文件夹里放一个替身 `notepad.cmd`。`PATH` 为 `.`、空条目、`bin`、一个带引号的条目、`C:tools`、`\tools` 和那个完整路径的文件夹时，模型找到的是完整路径文件夹里的替身，而 `shutil.which("notepad")` 给出 `.\notepad.CMD`。`./notepad` 和 `.\notepad` 给出 `.\notepad.CMD`。只有相对条目和空条目时，以及 `PATH` 没有设置时，模型什么都没找到，而 `shutil.which` 两次都给出 `.\notepad.CMD`。在 WSL 里，模型给出同样的结果，有相对条目时 `shutil.which` 给出 `./notepad`，`C:\Tools\ed.exe`、`.\ed` 和 `C:ed` 没有文件夹部分，正如选择 4 只把它们列为 Windows 上的例子。在这个会话有 45 个条目、没有相对条目的 `PATH` 上，模型和 `shutil.which` 找到同样的 `notepad.EXE` 和 `code.CMD`，对 `no-such-editor-f16` 都什么也没找到。在 `version-tests/support_v02.py` 里，替身所在的文件夹在 `tmp_path` 下面，并放在 `PATH` 的最前面，所以它是完整路径。在 `tests/` 里，防护和 `on_path` 都把 `PATH` 设成一个完整路径的文件夹，只有 F16-T14 的第 6 行测试对当前文件夹的查找。ADR-0015 把那一行交给测试计划和一个 `[F16 test-fix]`。 |
| 修改已实现的接口时走了变更流程 | 通过 | 这个 PR 只加了两个设计文件。第 3 节给 `settings` 加上的正是架构 5.1 以及 F05 和 F14 的设计所计划的：最后一个带默认值的第五个字段，再加一个键。`COMMANDS` 加上它的一项，这是架构 4 允许命令功能在 `cli` 里做的唯一修改。需求已经写了这个设置，所以需求不变，由架构师在这里审查这些新增内容，就像审查 F14 的 `dishes` 一样。任务说明第 3 点：在 Windows 上用 Python 3.13.18，在 `EDIT_COMMAND` 排在 `ADD_COMMAND` 后面的模型上单独运行整个测试集，结果是 646 个通过、4 个跳过。main 未改动的副本结果相同，4 个跳过是 main 里只在 Linux 上运行的用例。F05-T10、F05-T11、F14-T23、F15-T02、F15-T03、F05-T02、F05-T03、F14-T22、F03-T30，以及第 3 节点名的每个帮助测试都通过。`tests/` 里的 PT01 用例 F07-T25 和 F10-T21 在两个副本上也都通过。帮助在两种语言里都有 24 行，`edit ID` 在第 12 行，第二列从第 24 列之后开始。所以在模拟 PR 之前不需要修复测试的 PR。备注 8，不阻塞：F05 设计 2.3 的示例写了 `editor = 1` 并期望 `UNKNOWN_KEY`，第 3 节说 F16 之后它不再成立。接口设计师以后可以在一个 `[docs]` PR 里把那里改成 `colour = 1`，和 F05-T11 一样，让已批准设计的每个示例都保持正确。 版本 1.1 通过 bug #132 的 bug 流程修改已验收的 F16：Troy 于 2026-11-29 在聊天里决定在 v0.2.0 之前修复它，这次修改排在这个 bug 的测试 PR 和修复 PR 之前。没有需求改变。`recipe-menu edit` 的签名、提示、退出码和流都不变：版本 1.0 已经对 `Popen` 的 `OSError` 给出 `EDITOR_NOT_STARTED` 和退出码 1，现在只是去掉了它之前的对话框。`Context`、`main`、`Settings`、`read_settings` 以及 F01 到 F15 的每个接口都不变，所以其他功能的测试都不变。这个 PR 只改两个设计文件。第 2 轮没有修改接口，这个 PR 仍然只改两个设计文件。从存有第 1 轮审查的提交 0d80ebc 到 d5c7eb6，`git diff` 在两个文件里改的是第 2 节的规则，选择 4、9 和 12，各点之前的那句话，F 点和修改记录，没有改第 4 节。版本 2.1 在架构 8.0 和 ADR-0015 之后，通过 bug #145 的流程修改已验收的 F16；Troy 于 2026-11-29 在 #146 里批准了它们。`recipe-menu edit` 的签名、提示、退出码和输出流都不变，变的只是它找不带文件夹部分的编辑器的位置。`Context`、`main`、`Settings`、`read_settings` 以及 F01 到 F15 的每个接口都不变，所以其他功能的测试都不变。F16 自己的 F16-T14 第 6 行会变，通过 ADR-0015 列出的测试计划修改和 `[F16 test-fix]`。这个 PR 只改两个设计文件。在 375ba2a 上，`git diff origin/main...HEAD` 在两个文件里改的是第 2 节的规则，选择 4、9、10 和 12，各点之前的那句话，2.1 的副作用，2.2 的第 4 步、`EDITOR_NOT_FOUND` 那一行和副作用，版本和修改记录，没有改第 4 节。备注 13 和 14 已采纳。 |
| 给 Troy 的摘要和设计说的一致，并列出了需要 Troy 决定的每一件事 | 通过 | PR #123 在提交 a0c239c 时顶部的摘要就是任务说明里的那份，它和设计说的一致。“对你有什么变化”写了默认用记事本、键 `editor` 以及怎样给路径加引号、`init` 不写这个键、`edit` 从不写菜谱，以及帮助里的那一行。第 1 到 4 项是要点 A 到 D，每项都有做法和带理由的推荐。要点 A 的数目成立：2.2 和 3.2 共有 20 条消息，其中 6 条是副本，1 条整条来自原型，剩下 13 条。四条风险来自选择 3 到 6。第一条漏了 `init`，而数据文件夹存在时 `init` 只会拒绝，所以它说的就是 Troy 看到的。第四条在 Troy 的电脑上成立，因为那里没有设置 `NoDefaultCurrentDirectoryInExePath`。架构师没有找到需要 Troy 决定的其他事：备注 1 到 8 都不改变 Troy 看到或选择的东西。在描述上运行 troy-check 的 `summary.py` 检查，全部通过。中文部分 864 个字符，英文部分 1,836 个字符，都在 R22 的 2,000 以内。两部分都按顺序有三个小节，各自 4 项里每项都有推荐，都不含内部编号。 版本 1.1 不通过这一项。PR #134 在提交 b1d06d9 时开头的摘要就是任务说明里的那份，它说的和设计一致。“对你有什么变化”写明了不是程序的文件不再弹出对话框、马上写出错误行并以 1 退出，以及编辑器启动时的环境、文件夹、控制台和错误设置都不变。它唯一的一项是 E 点，有两种做法，以及推荐和理由。三条风险是：检查在 Linux 上运行、在 Windows 上只做过一次手动检查；Windows 拒绝时的对话框；以及加载 `ctypes`。但它漏了发现 1 增加的那一点：由 Troy 批准写明错误模式修改的架构变更（发现 2）。troy-check 的 R22 跳过这个 PR，因为它的 `[docs]` 标题既不改需求也不改架构，所以架构师直接在描述上运行了 `summary.py` 的各项检查：全部通过。中文部分有 789 个字符，英文部分有 1,721 个，都不含内部编号，所以英文部分还有 279 个字符可以给新的一项。备注 11，不阻塞：选择 12 和第三条风险说 `import ctypes` 的时间没有测量。这次审查在 Troy 的电脑上，用 `python -X importtime` 运行 9 次，在 `recipe_menu.cli`、`subprocess` 和 `shutil` 之后 `import ctypes` 用了 6.7 到 7.2 毫秒，其中 `_ctypes` 占 2.5 到 2.7 毫秒；在 WSL 里运行 5 次，用了 1.1 到 1.6 毫秒。`import recipe_menu.cli` 不加载 `ctypes`。所以可以把“没有测量”换成“约 7 毫秒，只在 `edit` 启动编辑器时加载一次”。第 2 轮这一项通过，因为发现 2 已经改好。PR #134 描述开头、提交 d5c7eb6 上的摘要，就是任务说明里的那份。它的第 2 项用平实的话写出了 F 点：架构允许 `edit` 启动编辑器，但没有提到请 Windows 隐藏对话框；按方案 1，架构师在一个单独的文档改动里把这一点写进架构，Troy 把它和这份设计一起批准；按方案 2，放弃修复，保留对话框，第 1 项也就不用决定了；推荐方案 1，理由和 F 点一样。第 1 项仍是 E 点。三条风险和选择 4、10、12 一致：只有在 Windows 上手动检查，才能看出对话框确实不再弹出；Windows 拒绝时，对话框仍可能弹出；加载 `ctypes` 约 7 毫秒、只加载一次，并且需要有它的 Python（采纳了备注 11）。“对你有什么变化”仍和选择 4 一致。所以摘要说的和设计一致，并列出了 Troy 要决定的两点，E 和 F。在 `gh pr view` 给出的描述上运行 troy-check 的摘要函数，全部通过：中文 834 个字符，英文 1,830 个字符，每种语言 2 个编号项，每项都有推荐，没有内部编号。架构师没有找到需要 Troy 决定的其他事：备注 12 到 14 不改变 Troy 看到或选择的任何东西。版本 2.1 这一项通过。任务说明里的摘要就是 PR #148 在 375ba2a 时顶部的那份，它和设计说的一致。“对你有什么变化”写了：不带文件夹的编辑器只在 `PATH` 里完整路径的文件夹中找，从不在当前文件夹里找，所以放进来的 `notepad.cmd` 不再运行。它还写了：在 Troy 没有相对条目或空条目的 `PATH` 上，找到的记事本和 VS Code 不变；带文件夹的编辑器在那个位置上找；当前文件夹里的编辑器要写成 `.\ed`；提示、退出码和设置都不变；两个系统上的规则相同；以及 Troy 11 月 29 日的决定。选择 4、各点之前的那句话和修改记录说的相同。“没有需要你决定的事”成立，因为版本 2.1 照原文遵守架构 8.0 和 ADR-0015（第 1 项），没有增加要决定的点。三条风险就是选择 4 和 ADR-0015 里的那些：相对条目或空条目，以及设置里只写名字、放在当前文件夹里的编辑器，不再能找到编辑器；用双引号括起来的条目会被跳过；带文件夹的设置仍然运行当前文件夹里的那个文件。在摘要和 PR 描述上运行 troy-check 的摘要函数，全部通过：中文 822 个字符，英文 1,786 个字符，三部分顺序正确，两种语言都写了没有需要决定的事，没有内部编号。troy-check 的 R22 跳过这个 PR，因为它的 `[docs]` 标题既不改需求，也不改架构。架构师没有找到需要 Troy 决定的其他事：备注 15 和 16 不改变 Troy 看到或选择的任何东西。 |

| 轮次 | 问题 | 解决方式 |
| --- | --- | --- |
| 1 | 没有阻塞问题。架构师对照需求、架构、ADR-0001、ADR-0008、ADR-0009 和 ADR-0011、F05、F07、F14 和 F15 的设计、F16 原型、v0.2 测试计划，以及任务说明的六点，检查了 13 个选择、第 3 节和要点 A 到 D。两个文件有同样的 17 个标题和 124 行表格，单元格相同，还有 10 个代码块，每个都和镜像相同，没有控制字符或不可见字符。7 个 `python` 代码块都能解析。架构师在仓库之外 main 的 `src/` 副本上，用 Windows 上的 Python 3.13.18 搭了第 2、3 节的模型，在 `tests/data/example/` 的新副本上运行了 4 个示例：40 个断言和 6 个 `# raises` 全部成立。第 1、5、6 项给出了各次运行、启动时间和整个测试集。没有运行的：记事本、VS Code、按键的真实控制台、Linux 上的模型，以及 PT01 的版本测试。备注 1 到 8 都不阻塞。 | 批准。Troy 批准这份设计时，主会话把要点 A 到 D 交给 Troy（R18）。在要点 B 的做法 1 和要点 C 的做法 1 下，架构师的 `[docs]` PR 排在 F16 模拟 PR 之前。它用一个 ADR 把要点 B 记进架构 6。它用一个 ADR 把要点 C 记进架构 4 和 8，写明启动编辑器，以及 `shutil.which` 读取 `PATH`、`PATHEXT` 和 `NoDefaultCurrentDirectoryInExePath`。它还给架构 6 加上找不到、无法启动或出错的编辑器那一行（第 2 项），并在架构 5.2 的 `Settings` 一行加上编辑器。要点 B 的做法 2 通过需求变更流程修改原型，不需要 ADR。要点 C 的做法 2 仍然需要一个 ADR，用于架构 5.2 和 8。接口设计师可以在修订时采纳备注 1、2、3、5 和 6，也可以不采纳。备注 4 等后续的 `[refactor]` PR，备注 8 等以后的 `[docs]` PR。给测试经理的任务说明（任务说明第 6 点）：设计解决了“计划在哪里等设计”里 F16 的各点。模型给出了 v0.2-S12 的第一行、v0.2-S13 第 2 步的用法消息，以及设计给出的 `editor` 的拆分方式。第 3 节的列表是完整的：v0.2-S12 到 v0.2-S16、v0.2-S19 第 3 步，以及 F16 那一点。和 F14、F15 一样，更新可以随 F16 测试计划一起做，在版本测试 PR 之前。v0.2-S15 和 v0.2-S16 的第 3 步给一个空的标准输入，并期望出现提示，因为什么都不改的 1 秒替身会得到提示。备注 7 也交给同一份任务说明。 |
| 1（版本 1.1） | 两个阻塞问题。架构师用 `git diff origin/main...HEAD` 审查了 PR #134 里从版本 1.0 到 1.1 的修改：两个文件里第 2 节的规则，选择 4、6、9、10 和 12，E 点之前的那句话和 E 点本身，2.2 的第 6、10 步以及错误和副作用，版本和修改记录。它对照了需求，架构 1、4、6、8 和 10，ADR-0001、ADR-0003 和 ADR-0013，测试计划，main 上的 `src/recipe_menu/commands/edit/_editor.py`，产品经理核实的事实，以及摘要。发现 1（第 1 项）：选择 9 说错误模式的修改符合现有的架构 4 和 8 以及 ADR-0013，但它们的例外写的是找到、启动和等待，以及各自的做法，没有写通过 `ctypes` 调用 Windows 来读取和修改线程的错误模式。所以这项修改需要写进架构 4、8 和 10，并写一份 ADR，由 Troy 批准。发现 2（第 7 项）：摘要漏了这一点。两个文件有同样的 10 个标题和 18 个表格，列数相同，还有 10 个代码块，每个都和镜像相同，没有控制字符或不可见字符，7 个 `python` 代码块都能解析。第 5 项给出了在 Windows 和 WSL 上的运行。没有运行的：对话框本身。备注 9 到 11 都不阻塞。 | 要求修改。针对发现 1，接口设计师在选择 9 里写明这项修改偏离的规则，不再说“符合现有的规则”，并增加一个 F 点，把架构变更交给 Troy，写出各种做法和推荐。架构师推荐把它写进架构。按这种做法，Troy 同意之后、这个 bug 的测试 PR 之前，架构师用一个 `[docs]` PR 写下这些修改。架构 4 的例外写明，在 Windows 上，`edit` 在调用 `Popen` 期间通过 `ctypes` 给自己线程的错误模式加上 `SEM_FAILCRITICALERRORS`，之后把原来的模式改回去。架构 8 的规则“程序”写明，`edit` 只在启动编辑器的函数里引用 `ctypes`，用 `getattr` 读取 `ctypes.WinDLL`，只调用 `kernel32` 的 `GetThreadErrorMode` 和 `SetThreadErrorMode`，从不调用 `SetErrorMode`，所以编辑器什么也不继承；其他模块都不引用 `ctypes`。架构 10 写明，这项修改的测试用 `monkeypatch` 替换 `ctypes.WinDLL`，所以能在 CI 上运行，而对话框是否真的不出现，只有在 Windows 上手动检查才能看到。一份新的 ADR 记下这个决定、它权衡过的做法（比如编辑器会继承的进程模式，以及保留对话框），以及后果：手动检查、E 点的情况，以及在每个系统上引用 `ctypes`。ADR-0013 仍然是 Accepted，新的 ADR 提到它。架构 6 不需要修改，因为它那一行仍然成立。针对发现 2，接口设计师把 F 点加进摘要，两种语言都加，每种不超过 2,000 个字符。备注 9 到 11 可以在修订时采纳，也可以不采纳。第 2 轮检查修订。 |
| 2（版本 1.1） | 没有阻塞问题。架构师用从 0d80ebc（存有第 1 轮审查的提交）到 d5c7eb6 的 `git diff`，审查了第 2 轮在两个文件里的修改：第 2 节的规则，选择 4、9 和 12，各点之前的那句话，F 点和修改记录。第 4 节、文件头和版本 1.1 都和第 1 轮之后一样。发现 1 已改好（第 1 项），发现 2 已改好（第 7 项），备注 9 到 11 已采纳（第 2、5、7 项）。在 d5c7eb6 上，两个文件有相同的 10 个标题和 18 个表格，136 行表格行的单元格数相同；10 个代码块各自和镜像相同，没有控制字符或不可见字符；7 个 `python` 代码块都能解析。备注 13，不阻塞：在选择 9 里，中文镜像把架构 8 的规则写作“Programs”，而中文架构把它叫作“程序”。架构师在中文第 4 节里自己第 1 轮的几行，现在也写作“程序”。备注 14，不阻塞：选择 12 在 `import ctypes` 的时间之后紧接着说“这些时间没有为 F16 测量过”，而那个时间是审查时测得的，所以写成“`show` 和 `check` 的这些时间”会更清楚。 | 通过。Troy 随这份设计决定 E 点和 F 点，由主会话交给 Troy（R18）。按 F 点的做法 1，架构师在这个 bug 的测试 PR 之前，用一个 `[docs] Change the architecture for B132` PR，写下选择 9 和第 1 轮给出的架构 4、8、10 的修改，以及一份状态为 Proposed（提议中）的新 ADR。Troy 在一条消息里批准那个 PR 和这份设计，这个 PR 在这次批准之后合并。按做法 2，接口设计师在一次修订里恢复 1.0 版启动编辑器的写法，E 点不用决定，架构不变。备注 12 到 14 可以在以后的修订里采纳，也可以不采纳。 |
| 1（版本 2.1） | 没有阻塞问题。架构师在 375ba2a 上用 `git diff origin/main...HEAD` 审查了 PR #148 里从版本 2.0 到 2.1 的修改，两个文件都看了。它对照了架构 8.0 的第 4、6、8、10 节，ADR-0001、ADR-0013 和 ADR-0015，F16 测试计划，main 上的 `src/recipe_menu/commands/edit/_editor.py` 和 F16 的测试，`version-tests/support_v02.py`，以及摘要。第 1 到 7 项都通过，备注 13 和 14 已采纳。两个文件有相同的 10 个标题和 18 个表格，139 行表格行的单元格数相同，还有 10 个代码块，每个都和镜像相同，没有控制字符、不可见字符或模板标记。7 个 `python` 代码块都能解析。`ruff format --check` 在两个文件上通过，在仓库根目录上也通过；CI 在根目录运行它，会读到这两个文件。第 5 项给出了第 4 步的模型在 Windows 上和 WSL 里的运行结果。没有运行：需要提交的 `troy-check pr`（主会话运行过）；记事本和 VS Code；以及修复本身。备注 15 和 16 不阻塞。 | 批准。版本 2.1 没有增加需要 Troy 决定的点。它合并之后，bug #145 的流程按 ADR-0015 列出的继续：测试经理更新测试计划（F16-T14 及其第 6 行、“两个系统”里关于 `shutil.which` 的那一项，以及防护的当前文件夹的理由），然后是 `[F16 test-fix]`、这个 bug 的测试 PR 和修复 PR。备注 15 交给修复 PR 的任务说明，给开发者和代码审查员。备注 16 可以在以后的修订里采纳，也可以不采纳。 |

## 5. 修改记录

| 版本 | 日期 | 修改 |
| --- | --- | --- |
| 0.1 | 2026-11-21 | 初稿。 |
| 1.0 | 2026-11-21 | Troy 批准。 |
| 1.1 | 2026-11-29 | Bug #132。在 Windows 上，`edit` 在 `Popen` 之前一刻给自己线程的错误模式加上 `SEM_FAILCRITICALERRORS`，`Popen` 一返回或一抛出异常就把原来的模式改回去。所以不是程序的文件会马上给出 `EDITOR_NOT_STARTED`，不弹出对话框，编辑器仍然继承进程的错误模式（选择 4，2.2 第 6 步）。`ctypes` 有 `WinDLL` 时 `edit` 才做这一步，测试设置 `ctypes.WinDLL`，在 Linux 上检查这一步（选择 4 和 10）。Windows 拒绝这项修改时，`edit` 照样启动编辑器（E 点，由 Troy 决定）。选择 6 的计时从 `Popen` 之前一刻开始，在这项修改之后。第 2 节的规则、选择 9 和 12，以及 2.2 的错误和副作用也都写明了这一点。架构师第 1 轮审查之后：选择 9 写出这项修改超出的架构 4、8、10 和 ADR-0013 的规则，以及在这个 bug 的测试 PR 之前把它写下来的 `[docs]` PR；F 点问 Troy 是把它写进架构，还是保留对话框。选择 4 把恢复原来模式的一步放在只包住 `Popen` 的 `finally` 里，让 `Popen` 不放在 `with` 语句里，并写明需要 `_ctypes`。选择 12 给出 `import ctypes` 的时间。 |
| 2.0 | 2026-11-29 | Troy 批准。 |
| 2.1 | 2026-11-29 | Bug #145，随架构 8.0 和 ADR-0015 修改。对于不带文件夹部分的程序，`edit` 只在 `PATH` 里写成完整路径的文件夹中找，按它们的顺序，在每个系统上都是这样，不管 `NoDefaultCurrentDirectoryInExePath` 怎么设。它自己读取 `PATH`，跳过相对条目和空条目，`PATH` 没有设置时不找任何文件夹，也从不在当前文件夹里找这样的程序。带文件夹部分的程序（由 `os.path.dirname` 判断）和以前一样在那个路径上找（选择 4，2.2 的第 4 步以及错误和副作用，2.1 的副作用，以及第 2 节的规则）。选择 4 不再说 `shutil.which` 在 Windows 上先找当前文件夹。选择 10 给出空的当前文件夹的新理由和查找方式的测试，并写明版本测试把替身所在的文件夹以完整路径放在 `PATH` 上。选择 9 提到 ADR-0015，选择 12 给出查找的用时。提示、退出码、输出流、签名、设置和 `Context` 的字段都不变。另外：各点之前的那句话写明 Troy 已决定 E 点和 F 点；中文镜像的选择 9 把架构 8 的规则“Programs”写作“程序”，和中文架构一样（第 2 轮备注 13）；选择 12 写明没有为 F16 测量的是 `show` 和 `check` 的时间（第 2 轮备注 14）。 |
