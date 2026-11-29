---
troy-doc: "ADR-0014"
lang: "en"
version: "1.0"
updated: "2026-11-29"
status: "Approved by Troy on 2026-11-29"
mirror: "ADR-0014-edit-thread-error-mode.zh-CN.md"
---

# ADR-0014: edit sets the error mode of its own thread while it starts the editor

## 1. Status

Accepted. Troy accepted it on 2026-11-29 by approving `docs/architecture.md`.

It records option 1 of point F of the F16 design, version 1.1, for bug #132.

## 2. Context

On Windows, `subprocess.Popen` starts a program through `CreateProcess`. When `CreateProcess` gets a file that is not a program, such as a text file named `bogus.exe`, Windows opens a modal box, "Unsupported 16-Bit Application". `Popen` waits until someone clicks the box, and only then raises `OSError`. So `recipe-menu edit` waits on the box when the setting `editor` names such a file (bug #132). On Linux, `Popen` raises `OSError` with `ENOEXEC` at once.

Windows opens no such box when the error mode of the thread that calls `CreateProcess` holds `SEM_FAILCRITICALERRORS`, `0x0001`. Windows keeps two error modes. `SetErrorMode` sets the mode of the process, which a program that the process starts inherits. `SetThreadErrorMode` sets the mode of one thread, which a new process does not inherit. PowerShell and cmd start `recipe-menu` without the flag. Git Bash passes the flag on, so only some runs show the box, and a run from Git Bash shows none.

ADR-0013 and architecture 4 and 8 let `edit` find the editor with `shutil.which`, start it with `subprocess.Popen` and no shell, and wait for it, and let it import only `subprocess` and `shutil` inside the function that starts the editor. They name no call of Windows, no `ctypes`, and no error mode, and architecture 10 names no test of one. Choice 9 of the F16 design, version 1.1, names these texts, and its point F puts the change to Troy.

`ctypes`, which calls functions of Windows from Python, is a standard module (ADR-0001), so R16 has nothing to review. It has `WinDLL` only on Windows.

## 3. Decision

- On Windows, `edit` adds `SEM_FAILCRITICALERRORS` to the error mode of its own thread right before `Popen` starts the editor, and puts the old mode back as soon as `Popen` returns or raises, before it writes a line (F16 design, choice 4). So a file that Windows cannot run gives `EDITOR_NOT_STARTED` and exit code 1 at once, with no box, as on Linux.
- Each time it starts the editor, `edit` reads `getattr(ctypes, "WinDLL", None)`. When that gives `None`, as on every system but Windows, it changes no mode. Otherwise it reads the old mode with `GetThreadErrorMode` of `kernel32`, sets the old mode with the flag added through `SetThreadErrorMode`, and later sets the old mode again. The thread keeps every other flag that it holds.
- `edit` calls only `GetThreadErrorMode` and `SetThreadErrorMode`, and never `SetErrorMode`. So the editor inherits nothing, and starts with the error mode that it would have had without the change.
- `edit` imports `ctypes` only inside the function that starts the editor, as it imports `subprocess` and `shutil`. So `import recipe_menu.cli` loads no `ctypes`, and a test can replace `ctypes.WinDLL` through `monkeypatch`. No other module of architecture 3 imports `ctypes`.
- `edit` catches no exception of the calls of `kernel32`. Every Windows process has loaded `kernel32`, and the two functions report a failure by their result. `edit` still catches only the `OSError` of `Popen` and the `subprocess.TimeoutExpired` of its waits, so architecture 6 holds as it is.
- The test of the change sets `ctypes.WinDLL` through `monkeypatch` to a stand-in whose `kernel32` holds a mode, so the same test runs on Linux and in CI. It cannot set `sys.platform` in its place, because `shutil.which` reads `sys.platform` at each call. Only a check by hand on Windows shows that the box stays hidden, because a test that let the box open would wait for a click.
- ADR-0013 stays Accepted and unchanged. This record adds the step of the error mode to the start that it decides.

## 4. Options considered

| Option | Pros | Cons |
| --- | --- | --- |
| The thread's mode: `edit` adds the flag through `SetThreadErrorMode` for the time of the call of `Popen`. Chosen. | No box: `Popen` raises `OSError` at once, as the checks by hand showed. The editor does not inherit the flag, so it starts as it did before. The change stays in the one function that starts the editor, touches only the thread that calls `Popen`, and lasts only for that call. No message, exit code, or interface changes. The test runs on Linux and in CI. | `edit` calls Windows through `ctypes`, which architecture 4, 8, and 10 must now name. `import ctypes` takes about 7 ms on Windows when `edit` starts an editor, and needs Python's `_ctypes` extension. When Windows refuses the change, the box can still open. Only a check by hand shows that the box stays hidden. |
| The process's mode: `edit` sets the flag with `SetErrorMode`. | No box either, with one call. | The editor inherits the process's mode, so it would start with a mode that it would not have had otherwise, and Windows would hide boxes of the editor's own. The mode belongs to the whole process, not to the one call of `Popen`. |
| Keep the box: `edit` starts the editor as version 1.0 of the F16 design gives it. | The architecture does not change, and the tool calls no function of Windows. | On Windows, a file that is not a program opens the box, and `edit` waits until someone clicks it before it writes `EDITOR_NOT_STARTED`. Bug #132 gets no fix, and point E of the design falls away. |

## 5. Consequences

- Architecture 4, 8, and 10 name the change in version 6.1, and section 11 lists this record. Architecture 6 does not change: its row for a program that a command starts still holds, and a file that is not a program still gives `EDITOR_NOT_STARTED` and exit code 1, now at once. Architecture 3, 5, and 9 do not change: the change adds no module, value, data file, or dependency.
- Two checks by hand on Windows 11, each with the process's error mode at 0, as PowerShell starts `recipe-menu`, showed that the change works. The Product Manager checked it on Troy's PC on 2026-11-29 with Python 3.14, and the Architect in round 1 of the review of the F16 design, version 1.1, with the project's Python 3.13.18. With the thread's mode set, `Popen` of a text file named `bogus.exe` raised `OSError` with `winerror` 216 in 0.01 to 0.014 seconds, with no box. Putting the old mode back gave the thread its first mode again, 0x8000 after 0x8001, and the process's mode stayed 0. A child process started with the flag set reported mode 0, as one started without it. Without the change, the box opened and `Popen` waited. In WSL with Python 3.10.12, `ctypes` has no `WinDLL`, and a stand-in set on it gave the modes that the design expects, also when its `SetThreadErrorMode` gave 0.
- When Windows refuses the change, `SetThreadErrorMode` gives 0, and the box can still open, as before the fix. Point E of the F16 design decides what `edit` does then. Under its recommended option 1, `edit` starts the editor anyway, writes nothing about it, and writes `EDITOR_NOT_STARTED` once you click the box. When putting the old mode back fails, the thread keeps the flag until `recipe-menu` ends, and the editor does not inherit it.
- `edit` imports `ctypes` on every system, to see whether it has `WinDLL`. That takes about 7 ms, once, when `edit` starts an editor: 6.7 to 7.2 ms on Troy's PC in 9 runs, and 1.1 to 1.6 ms in WSL in 5 runs, as the design review measured. `import recipe_menu.cli` loads no `ctypes`, so the start of every other command does not change.
- `import ctypes` needs Python's `_ctypes` extension on every system, Linux included, where `edit` uses nothing of `ctypes`. The project's Python and WSL's Python have it. On a Python built without it, `edit` would end with a traceback when it starts an editor.
- On CI, mypy checks for Linux, where `ctypes.WinDLL` does not exist, so the `getattr` with a default is also what mypy needs. ruff flags the import inside the function (`PLC0415`), and that line carries a `noqa` comment with its reason, as the imports of `subprocess` and `shutil` do.
- The bug's test runs in CI on Linux. The code of `edit` on main never reads `ctypes`, so the test sees the first mode while `Popen` runs and fails there, as R09 needs for the bug's test PR. A check by hand from Git Bash, or from any process whose mode already holds the flag, shows nothing about the fix.
- The rule covers the modules of architecture 3, and tests are not among them. Today `tests/f08_support.py` uses `ctypes` to hide a file on Windows, and `tests/test_f16_start.py` sets the process's mode with `SetErrorMode` around one start of F16-T16, so that the case does not wait on the box.
- The rule change flow can make "no other module imports `ctypes`" a lint check with ruff's banned-API rule `TID251` in `src/`, outside `edit`, together with the bans that ADR-0013 names. Another call of Windows, or `ctypes` in another module, needs its own change to architecture 8 with an ADR.

## 6. Related

- Features: F16, for bug #132
- Rules: R09, R10, R16
