---
troy-doc: "ADR-0015"
lang: "en"
version: "1.0"
updated: "2026-11-29"
status: "Approved by Troy on 2026-11-29"
mirror: "ADR-0015-edit-editor-search-full-path-folders.zh-CN.md"
---

# ADR-0015: edit looks for an editor without a folder part only in the full-path folders of PATH

## 1. Status

Accepted. Troy accepted it on 2026-11-29 by approving `docs/architecture.md`.

It records Troy's decision of 2026-11-29 for bug #145, option A of the escalation on the release PR of v0.2.0: `edit` never takes an editor named without a folder part from the current folder. It also records the Product Manager's choice of the rule, the wording of issue #145, which Troy approves or changes with this record.

## 2. Context

ADR-0013 lets `edit` find the editor with `shutil.which(program)`, where `program` is the first word of the setting `editor`. For a name without a folder part, such as the default `notepad` or `code`, `shutil.which` on Windows looks in the current folder before the folders of `PATH`, unless `NoDefaultCurrentDirectoryInExePath` is set. Consequence 5 of ADR-0013 accepted this, the fourth risk of the F16 design named it, and F16-T14 line 6 tests it.

The security review of v0.2.0 found the risk in `find_editor` (`src/recipe_menu/commands/edit/_editor.py`, lines 81 and 82): `edit`, run from a folder that holds a file such as `notepad.cmd` or `code.bat`, starts that file in place of the real editor. A cloned repository or an unpacked archive can hold such a file (issue #145). Troy withdrew the acceptance on 2026-11-29.

The Test Manager checked these facts with Python 3.13.18 on Windows, and the Architect checked them again on 2026-11-29 with the same Python:

- With `NoDefaultCurrentDirectoryInExePath` unset, `shutil.which(name)` and `shutil.which(name, path=...)` both look in the current folder first, also when `path` holds only full-path folders. So the parameter `path` cannot fix the risk.
- A relative entry of `PATH`, such as `.`, and an empty entry also reach the current folder, on Linux too. When `PATH` is unset, `shutil.which` takes `os.defpath`, which is `.;C:\bin` on Windows, so it reaches the current folder again.
- A name with a folder part skips both the `PATH` and the step of the current folder. `shutil.which(str(Path(folder, name)))` gives the file in that folder, and on Windows it tries each extension of `PATHEXT`.
- `./notepad` and `.\notepad` both give `.\notepad.CMD`, the same result as the current folder gives for `notepad`. So only the setting, not the result, tells the two cases apart.
- `os.path.dirname("./notepad")` gives `.`, but `pathlib` drops the leading `./`: `Path("./notepad").parent` is `.`, as `Path("notepad").parent` is.

## 3. Decision

- A program has a folder part when `os.path.dirname(program)` is not empty, the same test that `shutil.which` makes. Examples are `tools/ed` and `./ed` on every system, and `C:\Tools\ed.exe`, `.\ed`, and `C:ed` on Windows, where `\` and a drive also mark a folder part. `edit` looks up such a program at that path with `shutil.which(program)`, as before, and a relative path counts from the current folder. `edit` does not test the folder part with `pathlib`, which reads `./ed` as `ed`.
- `edit` looks for a program without a folder part only in the folders of `PATH` that are full paths, in the order of `PATH`. For each such folder, it calls `shutil.which(str(Path(folder, program)))`, and the first result that is not `None` is the editor. A folder is a full path when `Path(folder).is_absolute()` is true: on Windows, a drive and a root, such as `C:\Windows\System32`, or a share, such as `\\server\share\tools`.
- `edit` skips every other entry of `PATH`: an empty entry, a relative one such as `.` or `bin`, and on Windows `C:tools` and `\tools`, which depend on the current folder or the current drive.
- `edit` reads `PATH` from the environment of the process, as `shutil.which` did. When `PATH` is unset or empty, `edit` looks in no folder. It does not fall back to `os.defpath`.
- The rule holds on every system and whatever `NoDefaultCurrentDirectoryInExePath` says. `edit` never passes `shutil.which` a name without a folder part, so `shutil.which` never takes its own step into the current folder, and the variable changes nothing that `edit` finds.
- On Windows, `shutil.which` still tries each extension of `PATHEXT` in each folder, so `code` finds `code.cmd` in the `bin` folder of VS Code, and `notepad` finds `C:\Windows\System32\notepad.exe`. On Linux, it still finds a file that you may run.
- When no place holds the program, `edit` writes `EDITOR_NOT_FOUND` and gives 1, as before. No message, exit code, stream, setting, or interface signature changes.
- `edit` still imports `shutil` inside the function that finds the editor and calls `shutil.which` as an attribute of its module, so a test can replace it through `monkeypatch`.

## 4. Options considered

| Option | Pros | Cons |
| --- | --- | --- |
| Option 1, the wording of issue #145: look for a program without a folder part only in the full-path folders of `PATH`. Chosen. | The planted file never runs. `edit` still opens the real Notepad from any folder, also from a folder that holds a planted `notepad.cmd`. The rule is the same on Windows and Linux. PowerShell, Troy's shell, also never runs a program from the current folder by its name alone. A program in the current folder can still be named as `.\name` or by its full path. | `edit` reads `PATH` itself and walks its folders in a loop around `shutil.which`, which is more code than one call. A relative or empty entry of `PATH` no longer leads to an editor, on Linux either. On Windows, an editor that sits only in the current folder now needs `.\name` in the setting. |
| Option 2, the wording of the security review: a result of `shutil.which` that is not a full path counts as not found. | One test after the call of today. | When the current folder and a folder of `PATH` both hold the name, which is the attack itself, `edit` says that it cannot find the editor although Notepad exists. So a planted file still blocks the editor. `./notepad` gives the same result as a planted `notepad`, so the test must still look at the folder part of the setting. |
| Option 3: set `NoDefaultCurrentDirectoryInExePath` in the environment of the process before `shutil.which`. | One line, and `shutil.which` does the rest. | `edit` would write the environment, which the editor then inherits. A relative or empty entry of `PATH` still reaches the current folder, and the variable does nothing on Linux. |
| Option 4: keep the accepted risk of ADR-0013. | No change before v0.2.0. | Troy withdrew the acceptance on 2026-11-29. |

## 5. Consequences

- Architecture 4, 6, 8, and 10 name the rule in version 7.1, and section 11 lists this record. Architecture 3, 5, and 9 do not change, because the rule adds no module, value, data file, or dependency.
- ADR-0013 stays Accepted, and this record withdraws its consequence 5. The rest of ADR-0013 holds: `edit` finds the editor with `shutil.which`, starts it with `subprocess.Popen` and no shell, and waits for it in half-second steps. ADR-0014 does not change.
- `edit` reads `PATH` from the environment of the process itself, as the rule "Programs" of architecture 8 now says. ADR-0003's rule that only `cli` reads the environment holds for every other read, as ADR-0013 says.
- `main(environ={})` still does not keep `edit` from the `PATH` of the process, and a program with a relative folder part still counts from the current folder of the process. So the guard of the F16 tests still sets both. Its empty current folder now keeps a relative folder part away from the repository. It no longer guards against a search of the current folder for a name without a folder part.
- F16 changes through the flow of bug #145. The design changes choice 4 with its fourth risk, the reason in choice 10 for the temporary current folder, and step 4 of 2.2. The test plan changes F16-T14, its line 6 and the text of the case, the item of "Both systems" about `shutil.which`, and the reason for the guard's current folder. An `[F16 test-fix]` removes the first half of line 6 from `tests/test_f16_find.py`. The bug's reproduction test stays (R15), and `find_editor` changes in the bug's fix PR. No requirement, prototype, run file, or v0.2 scenario changes, and F05, F07, and F15 do not change. The v0.2 version tests put the folder of the stand-in first on `PATH` as a full path, so they still hold.
- On Troy's PC, `edit` with the default opens `C:\Windows\System32\notepad.exe` from any folder, also from one that holds a `notepad.cmd`. On 2026-11-29, the `PATH` that Windows keeps for Troy, system and user together, had 33 entries, and none was relative or empty. On that `PATH`, the walk of this record and today's `shutil.which` found the same `notepad.EXE` and `code.CMD`, and both found nothing for a name that does not exist. The walk took 0.9 to 11.2 ms for each name, and today's call took 1.0 to 10.0 ms.
- Windows `cmd.exe` accepts an entry of `PATH` in double quotation marks. `Path.is_absolute` gives false for such an entry, so `edit` skips it. Today's `shutil.which` does not find a program there either, because it keeps the quotation marks in the path.
- The rule covers only the search for a name without a folder part. A setting such as `editor = '.\ed'` still runs that file from the current folder, because you named it.

## 6. Related

- Features: F16, for bug #145
- Rules: R09, R15
