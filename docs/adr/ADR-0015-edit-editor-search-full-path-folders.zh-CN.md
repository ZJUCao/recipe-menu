---
troy-doc: "ADR-0015"
lang: "zh-CN"
version: "1.0"
updated: "2026-11-29"
status: "Troy 已于 2026-11-29 批准"
mirror-of: "ADR-0015-edit-editor-search-full-path-folders.md"
---

# ADR-0015：edit 只在 PATH 里写成完整路径的文件夹中查找不带文件夹部分的编辑器

## 1. 状态

已接受。Troy 于 2026-11-29 批准 `docs/architecture.md`，接受了这条记录。

它记录 Troy 于 2026-11-29 针对 bug #145 做出的决定，即 v0.2.0 发布 PR 上那次上报的选项 A：编辑器的名字不带文件夹部分时，`edit` 从不从当前文件夹里取它。它还记录产品经理选定的规则，即 issue #145 的写法，Troy 随这份记录批准或修改它。

## 2. 背景

ADR-0013 让 `edit` 用 `shutil.which(program)` 找到编辑器，其中 `program` 是设置 `editor` 的第一个词。对于不带文件夹部分的名字，比如默认的 `notepad` 或 `code`，在 Windows 上，除非设置了 `NoDefaultCurrentDirectoryInExePath`，`shutil.which` 会先在当前文件夹里找，再到 `PATH` 的文件夹里找。ADR-0013 的影响 5 接受了这一点，F16 设计的第四条风险写出了它，F16-T14 第 6 行测试它。

v0.2.0 的安全审查在 `find_editor`（`src/recipe_menu/commands/edit/_editor.py` 第 81 和 82 行）里发现了这个风险：在一个有 `notepad.cmd` 或 `code.bat` 这类文件的文件夹里运行 `edit`，它会启动这个文件，而不是真正的编辑器。克隆下来的仓库或解开的压缩包里都可能有这样的文件（issue #145）。Troy 于 2026-11-29 撤回了对这个风险的接受。

测试经理在 Windows 上用 Python 3.13.18 核实了下面这些事实，架构师于 2026-11-29 用同一个 Python 又核实了一遍：

- 没有设置 `NoDefaultCurrentDirectoryInExePath` 时，`shutil.which(name)` 和 `shutil.which(name, path=...)` 都先在当前文件夹里找，即使 `path` 里只有完整路径的文件夹也是这样。所以参数 `path` 解决不了这个风险。
- `PATH` 里的相对条目（比如 `.`）和空条目也会找到当前文件夹，在 Linux 上也是这样。`PATH` 没有设置时，`shutil.which` 改用 `os.defpath`，它在 Windows 上是 `.;C:\bin`，所以又会找到当前文件夹。
- 带文件夹部分的名字既不经过 `PATH`，也不经过当前文件夹这一步。`shutil.which(str(Path(folder, name)))` 给出这个文件夹里的文件，在 Windows 上还会逐个尝试 `PATHEXT` 里的扩展名。
- `./notepad` 和 `.\notepad` 都给出 `.\notepad.CMD`，和当前文件夹为 `notepad` 给出的结果一样。所以只有设置能区分这两种情况，结果不能。
- `os.path.dirname("./notepad")` 给出 `.`，但 `pathlib` 会去掉开头的 `./`：`Path("./notepad").parent` 是 `.`，`Path("notepad").parent` 也是。

## 3. 决定

- `os.path.dirname(program)` 不为空时，程序带文件夹部分，这和 `shutil.which` 用的判断相同。例子有每个系统上的 `tools/ed` 和 `./ed`，以及 Windows 上的 `C:\Tools\ed.exe`、`.\ed` 和 `C:ed`，因为在 Windows 上 `\` 和盘符也表示文件夹部分。`edit` 像以前一样，用 `shutil.which(program)` 在这个路径上查找这样的程序，相对路径从当前文件夹算起。`edit` 不用 `pathlib` 判断文件夹部分，因为 `pathlib` 把 `./ed` 读成 `ed`。
- 对于不带文件夹部分的程序，`edit` 只在 `PATH` 里写成完整路径的文件夹中查找，按 `PATH` 的顺序。对每个这样的文件夹，它调用 `shutil.which(str(Path(folder, program)))`，第一个不是 `None` 的结果就是编辑器。`Path(folder).is_absolute()` 为真时，文件夹是完整路径：在 Windows 上，是带盘符和根的路径，比如 `C:\Windows\System32`，或者共享路径，比如 `\\server\share\tools`。
- `edit` 跳过 `PATH` 里的其他条目：空条目、`.` 或 `bin` 这样的相对条目，以及 Windows 上的 `C:tools` 和 `\tools`，它们取决于当前文件夹或当前盘。
- `edit` 像 `shutil.which` 以前那样，从进程的环境里读取 `PATH`。`PATH` 没有设置或为空时，`edit` 不在任何文件夹里找。它不改用 `os.defpath`。
- 这条规则在每个系统上都成立，不管 `NoDefaultCurrentDirectoryInExePath` 怎么设。`edit` 从不把不带文件夹部分的名字交给 `shutil.which`，所以 `shutil.which` 从不自己去当前文件夹里找，这个变量也不会改变 `edit` 找到的东西。
- 在 Windows 上，`shutil.which` 仍然在每个文件夹里逐个尝试 `PATHEXT` 里的扩展名，所以 `code` 能在 VS Code 的 `bin` 文件夹里找到 `code.cmd`，`notepad` 能找到 `C:\Windows\System32\notepad.exe`。在 Linux 上，它仍然找你有权运行的文件。
- 哪里都没有这个程序时，`edit` 像以前一样写出 `EDITOR_NOT_FOUND`，返回 1。提示、退出码、输出流、设置和接口签名都不变。
- `edit` 仍然在查找编辑器的函数里引用 `shutil`，并以模块属性的写法调用 `shutil.which`，所以测试可以通过 `monkeypatch` 替换它。

## 4. 考虑过的方案

| 方案 | 优点 | 缺点 |
| --- | --- | --- |
| 做法 1，issue #145 的写法：对于不带文件夹部分的程序，只在 `PATH` 里写成完整路径的文件夹中查找。已选。 | 放进来的文件从不运行。`edit` 在任何文件夹里都仍然打开真正的记事本，在放了 `notepad.cmd` 的文件夹里也是这样。这条规则在 Windows 和 Linux 上相同。Troy 用的 shell，PowerShell，也从不只凭名字运行当前文件夹里的程序。当前文件夹里的程序仍然可以写成 `.\name` 或写出完整路径。 | `edit` 自己读取 `PATH`，并在 `shutil.which` 外面用循环逐个查它的文件夹，比只调用一次多一些代码。`PATH` 里的相对条目或空条目不再能找到编辑器，在 Linux 上也是这样。在 Windows 上，只放在当前文件夹里的编辑器，现在要在设置里写成 `.\name`。 |
| 做法 2，安全审查的写法：`shutil.which` 给出的结果不是完整路径时，算作找不到。 | 在现在的调用之后加一个判断即可。 | 当前文件夹和 `PATH` 的某个文件夹里都有这个名字时（这正是攻击本身），`edit` 会说找不到编辑器，尽管记事本就在那里。所以放进来的文件仍然能挡住编辑器。`./notepad` 和放进来的 `notepad` 给出相同的结果，所以这个判断仍然要看设置里的文件夹部分。 |
| 做法 3：在调用 `shutil.which` 之前，在进程的环境里设置 `NoDefaultCurrentDirectoryInExePath`。 | 一行代码，其余交给 `shutil.which`。 | `edit` 会改写环境，编辑器也会继承它。`PATH` 里的相对条目或空条目仍然会找到当前文件夹，这个变量在 Linux 上也不起作用。 |
| 做法 4：保留 ADR-0013 接受的风险。 | v0.2.0 之前不用改。 | Troy 于 2026-11-29 撤回了这个接受。 |

## 5. 影响

- 架构 4、6、8 和 10 在 7.1 版写明这条规则，第 11 节列出这份记录。架构 3、5 和 9 不变，因为这条规则不增加模块、值、数据文件或依赖。
- ADR-0013 仍是已接受，这份记录撤回它的影响 5。ADR-0013 的其余部分仍然成立：`edit` 用 `shutil.which` 找到编辑器，用不经 shell 的 `subprocess.Popen` 启动它，并每半秒一次地等它结束。ADR-0014 不变。
- `edit` 自己从进程的环境里读取 `PATH`，架构 8 的“程序”一条现在写明了这一点。ADR-0003 的“只有 `cli` 读取环境”这条规则对其他每次读取都成立，和 ADR-0013 说的一样。
- `main(environ={})` 仍然不能让 `edit` 避开进程的 `PATH`，带相对文件夹部分的程序也仍然从进程的当前文件夹算起。所以 F16 测试的守卫仍然设置这两样。它的空当前文件夹现在让相对的文件夹部分远离仓库，而不再是防止为不带文件夹部分的名字搜索当前文件夹。
- F16 按 bug #145 的流程修改。设计修改选择 4 和它的第四条风险、选择 10 里换到临时当前文件夹的理由，以及 2.2 的第 4 步。测试计划修改 F16-T14 的第 6 行和这个用例的说明、“两个系统”里关于 `shutil.which` 的一条，以及守卫设置当前文件夹的理由。一个 `[F16 test-fix]` 从 `tests/test_f16_find.py` 里删去第 6 行的前一半。这个 bug 的复现测试保留下来（R15），`find_editor` 在这个 bug 的修复 PR 里修改。不改任何需求、原型、运行文件或 v0.2 场景，F05、F07 和 F15 也不变。v0.2 的版本测试把替身所在的文件夹以完整路径放在 `PATH` 的最前面，所以它们仍然成立。
- 在 Troy 的电脑上，使用默认设置的 `edit` 在任何文件夹里都打开 `C:\Windows\System32\notepad.exe`，在有 `notepad.cmd` 的文件夹里也是这样。2026-11-29，Windows 为 Troy 保存的 `PATH`（系统和用户的合在一起）有 33 个条目，没有一个是相对条目或空条目。在这个 `PATH` 上，这份记录的逐个查找和现在的 `shutil.which` 找到的是同样的 `notepad.EXE` 和 `code.CMD`，对一个不存在的名字也都找不到。每个名字的逐个查找用了 0.9 到 11.2 毫秒，现在的调用用了 1.0 到 10.0 毫秒。
- Windows 的 `cmd.exe` 接受用双引号括起来的 `PATH` 条目。对这样的条目，`Path.is_absolute` 给出假，所以 `edit` 跳过它。现在的 `shutil.which` 在那里也找不到程序，因为它把引号留在路径里。
- 这条规则只管不带文件夹部分的名字的查找。`editor = '.\ed'` 这样的设置仍然运行当前文件夹里的这个文件，因为是你点名要它。

## 6. 相关

- 功能：F16，针对 bug #145
- 规则：R09、R15
