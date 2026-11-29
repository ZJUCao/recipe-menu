---
troy-doc: "ADR-0014"
lang: "zh-CN"
version: "1.0"
updated: "2026-11-29"
status: "Troy 已于 2026-11-29 批准"
mirror-of: "ADR-0014-edit-thread-error-mode.md"
---

# ADR-0014：edit 启动编辑器期间设置自己线程的错误模式

## 1. 状态

已接受。Troy 于 2026-11-29 批准 `docs/architecture.md`，接受了这条记录。

它记录 F16 设计 1.1 版里 F 点的做法 1，针对 bug #132。

## 2. 背景

在 Windows 上，`subprocess.Popen` 通过 `CreateProcess` 启动程序。`CreateProcess` 拿到一个不是程序的文件时，比如一个名为 `bogus.exe` 的文本文件，Windows 会弹出一个模态对话框“Unsupported 16-Bit Application”。`Popen` 一直等到有人点击这个对话框，然后才抛出 `OSError`。所以设置 `editor` 写的是这样的文件时，`recipe-menu edit` 会一直停在这个对话框上（bug #132）。在 Linux 上，`Popen` 马上抛出带 `ENOEXEC` 的 `OSError`。

调用 `CreateProcess` 的那个线程的错误模式里有 `SEM_FAILCRITICALERRORS`（`0x0001`）时，Windows 不弹出这种对话框。Windows 有两种错误模式。`SetErrorMode` 设置进程的模式，进程启动的程序会继承它。`SetThreadErrorMode` 设置一个线程的模式，新进程不继承它。PowerShell 和 cmd 启动 `recipe-menu` 时不带这个标志。Git Bash 会把这个标志传下去，所以只有一部分运行会出现这个对话框，从 Git Bash 运行时则一次也不会出现。

ADR-0013 以及架构 4 和 8 允许 `edit` 用 `shutil.which` 找到编辑器，用不经 shell 的 `subprocess.Popen` 启动它，并等它结束，还允许它只在启动编辑器的函数里引用 `subprocess` 和 `shutil`。它们没有提到调用 Windows、`ctypes` 或错误模式，架构 10 也没有提到对这些的测试。F16 设计 1.1 版的选择 9 点出了这几处，它的 F 点把这项修改交给 Troy 决定。

`ctypes` 用来从 Python 调用 Windows 的函数，它是标准库模块（ADR-0001），所以 R16 没有要审查的东西。只有 Windows 上的 `ctypes` 才有 `WinDLL`。

## 3. 决定

- 在 Windows 上，`edit` 在 `Popen` 启动编辑器之前，把 `SEM_FAILCRITICALERRORS` 加到自己线程的错误模式里；`Popen` 一返回或一抛出异常，在写出任何一行之前，就把原来的模式改回去（F16 设计，选择 4）。所以 Windows 运行不了的文件会马上给出 `EDITOR_NOT_STARTED` 和退出码 1，不弹对话框，和 Linux 上一样。
- 每次启动编辑器时，`edit` 都读取 `getattr(ctypes, "WinDLL", None)`。它给出 `None` 时（除了 Windows，在其他系统上都是这样），`edit` 不修改任何模式。否则它用 `kernel32` 的 `GetThreadErrorMode` 读出原来的模式，通过 `SetThreadErrorMode` 设置加上这个标志之后的模式，之后再把原来的模式设回去。线程原有的其他标志都保留。
- `edit` 只调用 `GetThreadErrorMode` 和 `SetThreadErrorMode`，从不调用 `SetErrorMode`。所以编辑器什么也不继承，启动时的错误模式和不做这项修改时一样。
- `edit` 只在启动编辑器的函数里引用 `ctypes`，和引用 `subprocess`、`shutil` 一样。所以 `import recipe_menu.cli` 不会加载 `ctypes`，测试也能通过 `monkeypatch` 替换 `ctypes.WinDLL`。架构 3 里的其他模块都不引用 `ctypes`。
- `edit` 不捕获调用 `kernel32` 时的任何异常。每个 Windows 进程都已经加载了 `kernel32`，这两个函数用返回值报告失败。`edit` 仍然只捕获 `Popen` 的 `OSError`，以及它每一步等待抛出的 `subprocess.TimeoutExpired`，所以架构 6 照旧成立。
- 这项修改的测试通过 `monkeypatch` 把 `ctypes.WinDLL` 设成一个替身，替身的 `kernel32` 保存一个模式，所以同一个测试在 Linux 上和 CI 里都能运行。它不能改为设置 `sys.platform`，因为 `shutil.which` 每次调用都读取 `sys.platform`。只有在 Windows 上手动检查，才能看出对话框确实不再弹出，因为让对话框弹出来的测试会一直等人点击。
- ADR-0013 仍是已接受，内容不变。这条记录在它决定的启动方式里加上错误模式这一步。

## 4. 考虑过的方案

| 方案 | 优点 | 缺点 |
| --- | --- | --- |
| 线程的模式：`edit` 在调用 `Popen` 期间，通过 `SetThreadErrorMode` 加上这个标志。已选。 | 不弹对话框：手动检查表明，`Popen` 会马上抛出 `OSError`。编辑器不继承这个标志，所以它的启动方式和以前一样。修改只在启动编辑器的那一个函数里，只影响调用 `Popen` 的那个线程，也只持续这一次调用。提示、退出码和接口都不变。测试在 Linux 上和 CI 里都能运行。 | `edit` 通过 `ctypes` 调用 Windows，架构 4、8 和 10 现在都要写明这一点。`edit` 启动编辑器时，`import ctypes` 在 Windows 上大约要 7 毫秒，而且需要 Python 的 `_ctypes` 扩展。Windows 拒绝这项修改时，对话框仍可能弹出。只有手动检查才能看出对话框确实不再弹出。 |
| 进程的模式：`edit` 用 `SetErrorMode` 设置这个标志。 | 同样不弹对话框，而且只要一次调用。 | 编辑器继承进程的模式，所以它启动时会带着一个本来不会有的模式，Windows 会把编辑器自己的对话框也藏起来。这个模式属于整个进程，而不只属于那一次 `Popen` 调用。 |
| 保留对话框：`edit` 按 F16 设计 1.0 版的写法启动编辑器。 | 架构不变，工具也不调用 Windows 的任何函数。 | 在 Windows 上，不是程序的文件会弹出对话框，`edit` 要等有人点击它之后才写出 `EDITOR_NOT_STARTED`。bug #132 不修复，设计的 E 点也就不用决定了。 |

## 5. 影响

- 架构 4、8 和 10 在 6.1 版写明这项修改，第 11 节列出这条记录。架构 6 不变：它对命令启动的程序的那一行仍然成立，不是程序的文件仍然给出 `EDITOR_NOT_STARTED` 和退出码 1，只是现在马上给出。架构 3、5 和 9 不变：这项修改不增加模块、值、数据文件或依赖。
- 在 Windows 11 上做过两次手动检查，每次都把进程的错误模式设成 0，和 PowerShell 启动 `recipe-menu` 时一样，结果表明这项修改有效。产品经理于 2026-11-29 在 Troy 的电脑上用 Python 3.14 检查过；架构师在评审 F16 设计 1.1 版的第 1 轮里，用项目的 Python 3.13.18 检查过。设置了线程的模式之后，用 `Popen` 启动一个名为 `bogus.exe` 的文本文件，0.01 到 0.014 秒内就抛出了 `winerror` 为 216 的 `OSError`，没有弹出对话框。改回原来的模式之后，线程回到最初的模式，从 0x8001 回到 0x8000，进程的模式一直是 0。设置了这个标志时启动的子进程报告的模式是 0，和不设置时启动的子进程一样。不做这项修改时，对话框弹了出来，`Popen` 一直在等。在 WSL 里用 Python 3.10.12 检查时，`ctypes` 没有 `WinDLL`，在它上面设置的替身给出了设计预期的模式，替身的 `SetThreadErrorMode` 给出 0 时也是这样。
- Windows 拒绝这项修改时，`SetThreadErrorMode` 给出 0，对话框仍可能像修复之前那样弹出。这时 `edit` 怎么做，由 F16 设计的 E 点决定。按它推荐的做法 1，`edit` 照样启动编辑器，不写出任何关于它的内容，你点掉对话框之后写出 `EDITOR_NOT_STARTED`。改回原来的模式失败时，线程会一直带着这个标志，直到 `recipe-menu` 结束，编辑器不会继承它。
- `edit` 在每个系统上都引用 `ctypes`，看它有没有 `WinDLL`。按设计评审的测量，这在 `edit` 启动编辑器时只发生一次，大约 7 毫秒：在 Troy 的电脑上 9 次运行是 6.7 到 7.2 毫秒，在 WSL 里 5 次运行是 1.1 到 1.6 毫秒。`import recipe_menu.cli` 不加载 `ctypes`，所以其他命令的启动不变。
- `import ctypes` 在每个系统上都需要 Python 的 `_ctypes` 扩展，包括 Linux，尽管 `edit` 在那里用不到 `ctypes` 的任何东西。项目的 Python 和 WSL 里的 Python 都有它。在没有它的 Python 上，`edit` 启动编辑器时会以回溯信息结束。
- 在 CI 上，mypy 按 Linux 检查，而 Linux 上没有 `ctypes.WinDLL`，所以带默认值的 `getattr` 也正是 mypy 需要的写法。ruff 会标出函数里的引用（`PLC0415`），那一行带一条写明理由的 `noqa` 注释，和 `subprocess`、`shutil` 的引用一样。
- 这个 bug 的测试在 CI 的 Linux 上运行。`main` 上 `edit` 的代码从不读取 `ctypes`，所以测试会在 `Popen` 运行期间看到最初的模式，并在那里失败，这正是 R09 对这个 bug 的测试 PR 的要求。从 Git Bash，或者从任何模式里已经带着这个标志的进程做手动检查，看不出这项修复有没有效果。
- 这条规则管的是架构 3 里的模块，测试不在其中。现在 `tests/f08_support.py` 在 Windows 上用 `ctypes` 隐藏文件，`tests/test_f16_start.py` 在 F16-T16 的一次启动前后用 `SetErrorMode` 设置进程的模式，让这个用例不会停在对话框上。
- 规则变更流程可以用 ruff 的禁用 API 规则 `TID251`，在 `src/` 里 `edit` 以外的地方，把“其他模块都不引用 `ctypes`”变成代码检查，和 ADR-0013 列出的那些禁用一起。再调用 Windows 的其他函数，或者在别的模块里用 `ctypes`，都需要另外修改架构 8，并写一份 ADR。

## 6. 相关

- 功能：F16，针对 bug #132
- 规则：R09、R10、R16
