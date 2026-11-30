---
troy-doc: "ADR-0016"
lang: "en"
version: "1.0"
updated: "2026-11-29"
status: "Approved by Troy on 2026-11-29"
mirror: "ADR-0016-windows-ci-job.zh-CN.md"
---

# ADR-0016: CI also runs the code checks on Windows, in the project's own workflow

## 1. Status

Accepted. Troy accepted it on 2026-11-29 by approving `docs/architecture.md`.

It records the project rule P02, which Troy picked in the retrospective of v0.2.0 and approved on 2026-11-29 with option A of the Architect's proposal. It also records the line of requirements 7 that Troy approved with P02: "CI runs the tests on Linux and on Windows." Troy accepted that the job departs from a limit of troy-mode's rule change flow, which allows a step in a project's own workflow only when the step needs no environment.

## 2. Context

The tool runs only on Troy's Windows PC. Until this record, CI ran the code checks only on Linux, in the pack's job `troy-code` of `.github/workflows/troy-mode.yml`.

- Both code bugs of v0.2 were Windows-only. In #132, `edit` waited behind a Windows box for an editor that is not a program. In #145, `edit` could start a file named like the editor from the current folder on Windows. CI on Linux could show neither.
- R10 counts a skipped test as not passed. So #132's reproduction test needed a seam in the code, `getattr(ctypes, "WinDLL", None)`, which the test replaces through `monkeypatch` so that it runs on Linux (ADR-0014). #145's test needed lines that fail on `main` in a different way on each system.
- R09 checks that a bug's new tests fail before the fix, in the report of the job that runs them. Only the Linux job ran them.
- Four tests can run on Linux only, because a Windows folder cannot hold two names that differ only in case, or may open the console device for `con.toml`: F04-T12, F04-T51, F06-T28, and F11-T11. Each carries `skipif` on Windows, so Troy's PC skips it and only CI runs it.
- The project's own workflow, `.github/workflows/project-rules.yml`, holds the CI steps of the project's rules. The P01 check created it, and troy-init never changes it. troy-mode's rule change flow allows a step there only when the step needs no environment. A job that runs the code checks needs micromamba, uv, and the lock.
- On 2026-11-29, the Architect ran the code checks on Windows on a clean clone of `main` at the release of v0.2.0. ruff, its format check, and mypy found nothing. Of the tests, 728 passed and the four Linux-only tests were skipped, so `troy-check code` failed R10 four times. Three performance cases took 0.80 to 0.91 seconds on Troy's PC, close to their 1-second limit on Windows: F07-T25, F09-T28, and F10-T21.

## 3. Decision

- The job `windows-code` in `.github/workflows/project-rules.yml` runs on `windows-2025` for every PR, in parallel with the pack's jobs. It runs the steps of the pack's job `troy-code` on Windows, in Git Bash. It installs the environment from `environment.yml` with the same pinned `setup-micromamba` action and installs `requirements-dev.lock` with uv. Then it runs ruff, ruff's format check, mypy, pytest, and `troy-check code` from the base commit.
- The job runs pytest without coverage.py and gives `troy-check code` no coverage report. So R11's coverage is judged once, by the Linux job, as before. A second judge on Windows would also fail every changed branch that runs on Linux only.
- troy-mode merges a PR only when every check on its head commit passed. So a failing Windows job blocks the merge, as the pack's jobs do.
- A test that can run on one system only carries `@pytest.mark.only_on("linux")` or `@pytest.mark.only_on("win32")`, and its test plan says why. Two hooks in `tests/conftest.py` register the marker and apply it. `pytest_configure` registers it. `pytest_collection_modifyitems` deselects each test whose value is not `sys.platform` and reports those tests through `pytest_deselected`. A value other than `linux` or `win32` stops the run with `pytest.UsageError`, so a typo cannot hide a test.
- A deselected test does not appear in the job's JUnit report. So R10 holds in each job: each report holds only the tests that must pass on its system, and the job of the test's own system runs it and must pass it. No test carries `skipif` on the system.
- The job adds no third-party dependency. It uses the same pinned actions as the pack's jobs.

## 4. Options considered

| Option | Pros | Cons |
| --- | --- | --- |
| A: the job `windows-code` in the project's own `.github/workflows/project-rules.yml`. Chosen. | Every PR runs the code checks on the system that Troy uses. troy-init never changes the file, so an upgrade of troy-mode keeps the job. A test that runs on Windows only can stay after a fix and keep guarding the bug. | It departs from the rule change flow's limit that a project's step needs no environment. The job copies the steps of the pack's job, so a change to the pack's job reaches it only when someone copies the change. |
| B: a matrix of Linux and Windows in the pack's job in `.github/workflows/troy-mode.yml`. | One job for both systems. | troy-init owns the file and keeps its hash in `.troy-mode/install.toml`. After an edit, every later upgrade stops on the file as a conflict, and replacing the file drops the Windows half without a word. |
| C: wait for a rule for every troy-mode project in tstack: a Windows job in the Python pack, and a troy-check that reads the reports of both systems. | The right long-term home. It could also let R09 see a test that runs on Windows only. | It waits for tstack's design flow and a new plugin version. Until then, a Windows-only bug shows only on Troy's PC. |
| D: keep `skipif` on the system for the tests that can run on one system only. | No change to the tests. | R10 counts a skipped test as not passed, so the Windows job fails on the four Linux-only tests in every PR. |
| E: a Process row only, with no new CI job. | Nothing new to run or pay for. | Nothing new runs in CI. troy-mode runs the checks on Troy's PC before each push, but not on a clean checkout. |

## 5. Consequences

- Architecture 1, 2, and 10 name the Windows job in version 8.1, and section 11 lists this record. Architecture 3 to 9 do not change, because the rule adds no module, value, data file, error, or dependency.
- The job is free while the repository is public, because GitHub's standard runners cost nothing for a public repository. If the repository becomes private, GitHub bills the job's minutes. Without payment, GitHub stops the job within seconds and before its first step, as it stopped the jobs of 2026-11-21, when the repository was private.
- By the Architect's estimate, a run takes about 6 to 10 minutes, in parallel with the Linux jobs. The tests took 137 to 167 seconds on Troy's PC. The job runs on every PR, also on a documents PR and after an edit of a description, as the pack's job does. troy-mode waits 540 seconds for checks by default, so a longer run needs a second wait, not a fix.
- The four Linux-only tests move from `skipif` to `only_on("linux")` in a `[P02 test-fix]` PR, which also adds the hooks to `tests/conftest.py`. Troy's PC then deselects the four tests too.
- The 1-second limit of the performance target is the limit for Troy's PC. A Windows runner is not fixed and is likely slower. So a performance case in `tests/` needs a CI margin on a runner, which the Test Manager sets in the test plans and a second `[P02 test-fix]` PR applies in `tests/pt01_support.py`. The performance target itself stays measured on Troy's PC.
- Each job's `troy-check code` reads only the report of its own job. So when every test of a bug runs on Windows only, R09 in the Linux job finds no test of the bug. A bug's reproduction test still needs a line that fails on Linux, as #145's did. After the fix, a test that runs on Windows only works and keeps guarding the bug (R15). Letting R09 read both reports is a change to troy-check in tstack.
- Two facts of the runner are unchecked, and the job's first run settles them. One is whether long paths are on, which the 300-character names of F08's tests need. The other is whether a start of a file that is not a program opens a box that hangs the job. `edit` and its tests set the error mode themselves (ADR-0014).
- The test plans of F04, F06 to F11, and F13 to F16 change before the test fixes. They say that CI runs on Linux only, tie the 1-second limit to Windows, or describe the four tests as skipped on Windows. The released test plans of v0.1 and v0.2 stay as they are.
- The PR `[rules] Add P02` adds the job and the row of `docs/rules.md` after the test fixes merge, so P02 needs no baseline. Its own CI is the job's first run on Windows.

## 6. Related

- Features: no design or code changes. The test plans of F04, F06 to F11, and F13 to F16 change, and so do the tests of F04, F06, and F11 and the performance helper. Bugs #132 and #145 led to it.
- Rules: P02, R09, R10, R11, R14, R15
