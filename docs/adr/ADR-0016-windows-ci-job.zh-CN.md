---
troy-doc: "ADR-0016"
lang: "zh-CN"
version: "1.0"
updated: "2026-11-29"
status: "Troy 已于 2026-11-29 批准"
mirror-of: "ADR-0016-windows-ci-job.md"
---

# ADR-0016：CI 也在 Windows 上运行代码检查，放在项目自己的工作流里

## 1. 状态

已接受。Troy 于 2026-11-29 批准 `docs/architecture.md`，接受了这条记录。

它记录项目规则 P02：Troy 在 v0.2.0 的回顾里选定它，并于 2026-11-29 按架构师提案的选项 A 批准。它还记录 Troy 随 P02 一起批准的需求 7 的那一行：“CI 在 Linux 和 Windows 上运行测试。”troy-mode 的规则变更流程只允许项目自己的工作流里放不需要环境的步骤；Troy 接受了这个作业偏离这条限制。

## 2. 背景

工具只在 Troy 的 Windows 电脑上运行。在这份记录之前，CI 只在 Linux 上运行代码检查，由 `.github/workflows/troy-mode.yml` 里语言包的作业 `troy-code` 运行。

- v0.2 的两个代码 bug 都只在 Windows 上出现。#132 里，`edit` 为一个不是程序的编辑器，在 Windows 的对话框后面一直等着。#145 里，在 Windows 上，`edit` 可能启动当前文件夹里一个和编辑器同名的文件。Linux 上的 CI 两个都看不到。
- R10 把跳过的测试算作没有通过。所以 #132 的复现测试需要代码里的一个接缝 `getattr(ctypes, "WinDLL", None)`，测试通过 `monkeypatch` 替换它，这样测试才能在 Linux 上运行（ADR-0014）。#145 的测试需要几行在每个系统上以不同方式在 `main` 上失败的检查。
- R09 在运行测试的那个作业的报告里，检查一个 bug 的新测试在修复之前都失败。只有 Linux 作业运行它们。
- 有四个测试只能在 Linux 上运行，因为 Windows 的文件夹放不下只有大小写不同的两个名字，或者可能为 `con.toml` 打开控制台设备：F04-T12、F04-T51、F06-T28 和 F11-T11。每个都在 Windows 上带 `skipif`，所以 Troy 的电脑跳过它们，只有 CI 运行它们。
- 项目自己的工作流 `.github/workflows/project-rules.yml` 存放项目规则的 CI 步骤。它由 P01 的检查创建，troy-init 从不修改它。troy-mode 的规则变更流程只允许那里放不需要环境的步骤。运行代码检查的作业需要 micromamba、uv 和锁定文件。
- 2026-11-29，架构师在 Windows 上，对 v0.2.0 发布时 `main` 的一个干净克隆运行了代码检查。ruff、它的格式检查和 mypy 都没有发现问题。测试里 728 个通过，四个只能在 Linux 上运行的测试被跳过，所以 `troy-check code` 报了四次 R10 失败。三个性能用例在 Troy 的电脑上用了 0.80 到 0.91 秒，接近它们在 Windows 上 1 秒的限制：F07-T25、F09-T28 和 F10-T21。

## 3. 决定

- `.github/workflows/project-rules.yml` 里的作业 `windows-code` 为每个 PR 在 `windows-2025` 上运行，和语言包的作业同时运行。它在 Windows 上用 Git Bash 运行语言包作业 `troy-code` 的步骤：用同一个固定版本的 `setup-micromamba` 动作按 `environment.yml` 安装环境，用 uv 安装 `requirements-dev.lock`，然后运行 ruff、ruff 的格式检查、mypy、pytest，以及取自基础提交的 `troy-check code`。
- 这个作业运行 pytest 时不用 coverage.py，也不给 `troy-check code` 覆盖率报告。所以 R11 的覆盖率像以前一样只判断一次，由 Linux 作业判断。如果在 Windows 上再判断一次，每个只在 Linux 上运行的改动分支也会失败。
- troy-mode 只在 PR 头提交上的每项检查都通过时才合并它。所以 Windows 作业失败时会挡住合并，和语言包的作业一样。
- 只能在一个系统上运行的测试带 `@pytest.mark.only_on("linux")` 或 `@pytest.mark.only_on("win32")`，并在测试计划里写明原因。`tests/conftest.py` 里的两个钩子注册并应用这个标记。`pytest_configure` 注册它。`pytest_collection_modifyitems` 不选中值不等于 `sys.platform` 的每个测试，并通过 `pytest_deselected` 报告这些测试。值不是 `linux` 或 `win32` 时，它用 `pytest.UsageError` 停下运行，所以写错的值藏不住测试。
- 不选中的测试不出现在作业的 JUnit 报告里。所以 R10 在每个作业里都成立：每份报告只含必须在该系统上通过的测试，测试所属系统的作业运行它，并且它必须通过。没有测试按系统带 `skipif`。
- 这个作业不增加第三方依赖。它用的固定版本动作和语言包的作业相同。

## 4. 考虑过的方案

| 方案 | 优点 | 缺点 |
| --- | --- | --- |
| A：项目自己的 `.github/workflows/project-rules.yml` 里的作业 `windows-code`。已选。 | 每个 PR 都在 Troy 用的系统上运行代码检查。troy-init 从不修改这个文件，所以升级 troy-mode 时作业保留下来。只能在 Windows 上运行的测试在修复之后可以留下，继续守住这个 bug。 | 它偏离规则变更流程里“项目的步骤不需要环境”这条限制。作业照抄语言包作业的步骤，所以语言包作业的改动要有人照抄过来，才会到达它。 |
| B：在 `.github/workflows/troy-mode.yml` 里语言包的作业上加 Linux 和 Windows 的矩阵。 | 两个系统共用一个作业。 | troy-init 拥有这个文件，并在 `.troy-mode/install.toml` 里保存它的哈希。改过之后，以后每次升级都会在这个文件上作为冲突停下；替换这个文件又会悄悄丢掉 Windows 那一半。 |
| C：等 tstack 里一条适用于每个 troy-mode 项目的规则：Python 语言包里的 Windows 作业，以及读两个系统报告的 troy-check。 | 长远来看最合适的位置。它还能让 R09 看到只能在 Windows 上运行的测试。 | 它要等 tstack 的设计流程和新的插件版本。在那之前，只在 Windows 上出现的 bug 只会在 Troy 的电脑上显出来。 |
| D：只能在一个系统上运行的测试继续按系统带 `skipif`。 | 不用改测试。 | R10 把跳过的测试算作没有通过，所以 Windows 作业在每个 PR 里都会因为四个只能在 Linux 上运行的测试而失败。 |
| E：只加一条流程规则，不加新的 CI 作业。 | 没有新东西要运行或付费。 | CI 里没有新的运行。troy-mode 每次推送前在 Troy 的电脑上运行检查，但那不是干净的检出。 |

## 5. 影响

- 架构 1、2 和 10 在 8.1 版写明 Windows 作业，第 11 节列出这份记录。架构 3 到 9 不变，因为这条规则不增加模块、值、数据文件、错误或依赖。
- 仓库公开时这个作业免费，因为 GitHub 的标准运行机对公开仓库不收费。仓库改成私有后，GitHub 按作业的分钟数收费。没有付费时，GitHub 在几秒内、第一个步骤之前就停下作业，就像 2026-11-21 仓库还是私有时它停下那些作业一样。
- 按架构师的估计，一次运行大约 6 到 10 分钟，和 Linux 作业同时进行。测试在 Troy 的电脑上用了 137 到 167 秒。这个作业像语言包的作业一样，在每个 PR 上运行，文档 PR 和改过描述之后也运行。troy-mode 默认等检查 540 秒，所以运行得更久时，需要再等一次，而不是修什么。
- 四个只能在 Linux 上运行的测试在一个 `[P02 test-fix]` PR 里从 `skipif` 改成 `only_on("linux")`，这个 PR 同时把钩子加进 `tests/conftest.py`。之后 Troy 的电脑也不选中这四个测试。
- 性能指标的 1 秒限制是给 Troy 的电脑的。Windows 的 CI 机器不是固定的，很可能更慢。所以 `tests/` 里的性能用例在 CI 机器上需要 CI 的余量；测试经理在测试计划里定下余量，第二个 `[P02 test-fix]` PR 把它写进 `tests/pt01_support.py`。性能指标本身仍然在 Troy 的电脑上衡量。
- 每个作业的 `troy-check code` 只读自己作业的报告。所以一个 bug 的所有测试都只能在 Windows 上运行时，Linux 作业的 R09 找不到这个 bug 的测试。bug 的复现测试仍然需要一行在 Linux 上失败的检查，就像 #145 的测试那样。修复之后，只能在 Windows 上运行的测试可以正常工作，继续守住这个 bug（R15）。让 R09 读两份报告，是 tstack 里 troy-check 的改动。
- 运行机上有两件事没有核实，作业第一次运行时就会知道。一是长路径是否打开，F08 测试里 300 个字符的名字需要它。二是启动一个不是程序的文件时，会不会弹出对话框让作业卡住。`edit` 和它的测试自己设置错误模式（ADR-0014）。
- F04、F06 到 F11、F13 到 F16 的测试计划在修测试之前修改。它们写着 CI 只在 Linux 上运行，把 1 秒的限制和 Windows 绑在一起，或者把这四个测试写成在 Windows 上跳过。已发布的 v0.1 和 v0.2 测试计划保持不变。
- PR `[rules] Add P02` 在修测试的 PR 合并之后加入作业和 `docs/rules.md` 的那一行，所以 P02 不需要基线。这个 PR 自己的 CI 就是作业在 Windows 上的第一次运行。

## 6. 相关

- 功能：设计和代码都不变。F04、F06 到 F11、F13 到 F16 的测试计划修改，F04、F06 和 F11 的测试以及性能辅助模块也修改。起因是 bug #132 和 #145。
- 规则：P02、R09、R10、R11、R14、R15
