---
troy-doc: "architecture"
lang: "en"
version: "11.0"
updated: "2026-12-13"
status: "Approved by Troy on 2026-12-13"
mirror: "architecture.zh-CN.md"
---

# recipe-menu architecture

This document covers what crosses features: the stack, the modules and the directions in which they may depend on each other, the data model, errors, output, and tests. Each feature's interfaces go in that feature's design and follow these rules. The decision records in `docs/adr/` give the reasons.

## 1. Context and constraints

- **Windows first, CI on Linux and on Windows.** The tool runs on Troy's Windows 11 PC in Windows Terminal, under Windows PowerShell 5.1 and PowerShell 7. CI runs the tests on Linux and on Windows ([requirements 7](requirements.md#7-non-functional-requirements), ADR-0016). So code and tests build every path with `pathlib`, and the same tests pass on both systems, apart from the few that can run on one system only (section 10).
- **One command on the PATH.** `recipe-menu` runs from any folder in PowerShell ([requirements 7](requirements.md#7-non-functional-requirements)). Troy installs it with `uv tool install` (ADR-0006).
- **Chinese text.** Data files are UTF-8, with or without a byte order mark. Chinese shows correctly in Windows Terminal with no change to a Windows setting, and a Chinese character takes two columns in an aligned table ([requirements 7](requirements.md#7-non-functional-requirements), ADR-0004).
- **No network.** The tool never uses the network ([requirements 7](requirements.md#7-non-functional-requirements)). No module imports a network library, and nothing in the stack needs one at run time.
- **Data outside the code.** The data folder is `~/recipe-menu`, or the folder that `--data` or `RECIPE_MENU_DATA` names ([requirements 3](requirements.md#3-how-users-interact-with-it)). The repository holds only the example data that the tests use and the files that `init` writes.
- **Your files stay as you wrote them.** `init` and `menu new` create a file only where none exists. `shop` replaces only the file of its weeks in `shopping/`: the list of one week, or of a set of at most 8 different weeks (ADR-0017). No other v0.1 command writes a file ([requirements 3](requirements.md#3-how-users-interact-with-it)).
- **Every message in two languages.** Every message, table heading, unit name, day name, and meal name exists in English and in Chinese and follows the chosen language ([requirements 3](requirements.md#3-how-users-interact-with-it) and [7](requirements.md#7-non-functional-requirements), ADR-0004).
- **The place of each mistake.** A message about a data file names the file and the place in it: the line for a syntax mistake, and the field, such as "ingredient 3" or "Monday dinner", for a wrong value ([requirements 3](requirements.md#3-how-users-interact-with-it)).
- **Exit codes.** A command exits with 0 when it worked, 1 when the data has an error or a file is missing, and 2 when the command line is wrong ([requirements 3](requirements.md#3-how-users-interact-with-it)).
- **Size and speed.** The tool handles 1,000 recipes, 300 catalog ingredients, and 52 week menus, and `check`, `list`, `show`, `search`, `menu show`, and `shop` each finish within 1 second on Troy's PC, and so does `shop` of two weeks (PT01, [requirements 7.1](requirements.md#71-performance-targets)). Section 8 limits what each command reads, and ADR-0002 weighs the cost of parsing.

## 2. Tech stack

| Part | Choice | Why |
| --- | --- | --- |
| Language | Python 3.13 or newer, with only the standard library at run time (ADR-0001). | Troy's Python pack runs it on Windows and in CI. The standard library reads TOML, knows ISO weeks, computes with exact fractions, and gives character widths, so the tool needs no third-party package. |
| Data files | TOML 1.0, in the layout of `docs/prototypes/example-data.md`, read with `tomllib` (ADR-0002). | TOML has comments and Unicode strings, and indentation means nothing in it, so Troy can edit it in Notepad. `tomllib` gives the line of a syntax mistake. |
| Writing files | Text that the code builds from templates, written through `datafile`. | `init`, `menu new`, and `shop` write whole new files, so they need no TOML writer. |
| Command line | A small parser in `cli`, not `argparse` (ADR-0005). | The help and every error must exist in both languages. `argparse` writes its own English messages. |
| Amounts | `fractions.Fraction` (ADR-0007). | Scaling by servings and rounding up stay exact. 300 g for 3 servings of a 2-serving recipe is 450 g, never 450.00000001 g that rounds up to 451 g. |
| Weeks and dates | `datetime.date.isocalendar` and `datetime.date.fromisocalendar`. | ISO weeks such as `2026-W47` come from the standard library. |
| Character widths | `unicodedata.east_asian_width`. | Wide and fullwidth characters take two columns, and every other character takes one (ADR-0004). |
| Environment | The Python pack's mamba environment, with uv installing `requirements-dev.lock`. | troy-mode's rule for Python projects. No `.venv` folder. |
| Build | hatchling, the package `src/recipe_menu`, and the console script `recipe-menu = "recipe_menu.cli:main"` in `pyproject.toml`. | The pack's build backend. F05 adds the console script. |
| Installation | `uv tool install` from a release tag (ADR-0006). | uv is in the pack's environment. The tool gets its own environment, so work on a branch never changes the installed command. |
| Checks | ruff, mypy in strict mode, pytest, and coverage.py, with the pack's settings. | The pack's CI job runs them on Linux. troy-check checks R04 to R07 on the code itself and reads the test and coverage reports for R09 to R11. The project's own job `windows-code` in `.github/workflows/project-rules.yml`, which the project rule P02 adds, runs ruff, mypy, pytest, and `troy-check code` on Windows, without coverage.py. So R11's coverage is judged once, by the Linux job, as before (ADR-0016). |

## 3. Modules

The package is `recipe_menu` in `src/recipe_menu/`. Each module is a folder, and its `__init__.py` is the only file that other modules import. The rows run from the base modules up to `cli`. Each row names the features that build the module.

| Module | Owns | External interfaces | May depend on |
| --- | --- | --- | --- |
| lang | `src/recipe_menu/lang/**`. Built by F01 and F02. The language type, and text in two languages with its fallback to the other language. | `src/recipe_menu/lang/__init__.py` | None |
| units | `src/recipe_menu/units/**`. Built by F01. Units and quantities: reads them in either language, converts, scales, adds, and writes them. | `src/recipe_menu/units/__init__.py` | lang |
| text | `src/recipe_menu/text/**`. Built by F02. The message type and the shared messages, the language choice, English plurals and lists, display width, aligned tables, and the console streams. | `src/recipe_menu/text/__init__.py` | lang |
| datafile | `src/recipe_menu/datafile/**`. Created by F03. Later features add the writes and the shared checks that they need. The paths of the data folder's files, reading a TOML file, writing a file, problems with their places, and the value checks that several readers share, such as the servings. | `src/recipe_menu/datafile/__init__.py` | lang, text |
| catalog | `src/recipe_menu/catalog/**`. Built by F03. Reads the catalog and the pantry, finds ingredients and tags by name in either language, and reports their problems. | `src/recipe_menu/catalog/__init__.py` | lang, units, text, datafile |
| recipes | `src/recipe_menu/recipes/**`. Built by F04. Lists the recipe IDs, reads recipe files, and reports their problems. | `src/recipe_menu/recipes/__init__.py` | lang, units, text, datafile, catalog |
| settings | `src/recipe_menu/settings/**`. Built by F05. Reads the settings file: the language, the meals, and the default servings. F14 and F16 add their settings in v0.2, and F17 adds in v0.3 the number of recent weeks whose recipes menu suggest leaves out. | `src/recipe_menu/settings/__init__.py` | lang, text, datafile |
| menus | `src/recipe_menu/menus/**`. Built by F06. ISO weeks, this week and next week, dates and day names in both languages, and reading week menu files with their problems. F18 adds in v0.3 the dates of one or more weeks as one text. | `src/recipe_menu/menus/__init__.py` | lang, text, datafile, settings, recipes |
| shopping | `src/recipe_menu/shopping/**`. Built by F12. Builds one shopping list from one or more week menus, their recipes, the catalog, and the pantry. Reads no file. F18 adds in v0.3 the list of several weeks. | `src/recipe_menu/shopping/__init__.py` | lang, units, catalog, recipes, menus |
| app | `src/recipe_menu/app/**`. Built by F05. The values that connect cli with the commands: the context, the command description, the usage error, and the lines that show a problem in a data file. | `src/recipe_menu/app/__init__.py` | lang, text, datafile, settings |
| check | `src/recipe_menu/commands/check/**`. Built by F07. The check command. add and edit reuse it to check one recipe. | `src/recipe_menu/commands/check/__init__.py` | app, lang, units, text, datafile, catalog, recipes, settings, menus, shopping |
| init | `src/recipe_menu/commands/init/**`. Built by F08. The init command and the example files that it writes. | `src/recipe_menu/commands/init/__init__.py` | app, lang, units, text, datafile, catalog, recipes, settings, menus, shopping, check |
| browse | `src/recipe_menu/commands/browse/**`. Built by F09. The list and show commands. | `src/recipe_menu/commands/browse/__init__.py` | app, lang, units, text, datafile, catalog, recipes, settings, menus, shopping |
| search | `src/recipe_menu/commands/search/**`. Built by F10. The search command. | `src/recipe_menu/commands/search/__init__.py` | app, lang, units, text, datafile, catalog, recipes, settings, menus, shopping, browse |
| menu | `src/recipe_menu/commands/menu/**`. Built by F11. The menu new and menu show commands. | `src/recipe_menu/commands/menu/__init__.py` | app, lang, units, text, datafile, catalog, recipes, settings, menus, shopping |
| shop | `src/recipe_menu/commands/shop/**`. Built by F13. The shop command: the list in the terminal and the Markdown checklist. F18 adds in v0.3 one list of several weeks, at most 8 different ones. | `src/recipe_menu/commands/shop/__init__.py` | app, lang, units, text, datafile, catalog, recipes, settings, menus, shopping |
| suggest | `src/recipe_menu/commands/suggest/**`. Built by F14 in v0.2. The menu suggest command. | `src/recipe_menu/commands/suggest/__init__.py` | app, lang, units, text, datafile, catalog, recipes, settings, menus, shopping, menu |
| add | `src/recipe_menu/commands/add/**`. Built by F15 in v0.2. The add command. | `src/recipe_menu/commands/add/__init__.py` | app, lang, units, text, datafile, catalog, recipes, settings, menus, shopping, check |
| edit | `src/recipe_menu/commands/edit/**`. Built by F16 in v0.2. The edit command. | `src/recipe_menu/commands/edit/__init__.py` | app, lang, units, text, datafile, catalog, recipes, settings, menus, shopping, check |
| cli | `src/recipe_menu/cli/**`, `src/recipe_menu/__init__.py`, `src/recipe_menu/__main__.py`, `src/recipe_menu/commands/__init__.py`. Built by F05. The entry point: the command-line parser, the help and the version, where the data folder is, the language choice at start, running a command, and the exit codes. | `src/recipe_menu/cli/__init__.py` | lang, text, datafile, settings, app, check, init, browse, search, menu, shop, suggest, add, edit |

## 4. Dependency rules

An arrow points from a module to a module that it may depend on. The diagram shows the five layers and the arrows inside a layer. The table in section 3 is the exact list, and troy-check reads it for R07.

```mermaid
flowchart TD
  subgraph entry [Entry]
    cli
  end
  subgraph commands [Commands]
    check
    init
    browse
    search
    menu
    shop
    suggest
    add
    edit
  end
  subgraph application [Application]
    app
  end
  subgraph domain [Domain]
    catalog
    recipes
    settings
    menus
    shopping
  end
  subgraph base [Base]
    lang
    units
    text
    datafile
  end
  entry --> commands
  entry --> application
  commands --> application
  commands --> domain
  application --> domain
  domain --> base
  init --> check
  add --> check
  edit --> check
  search --> browse
  suggest --> menu
  recipes --> catalog
  menus --> settings
  menus --> recipes
  shopping --> catalog
  shopping --> recipes
  shopping --> menus
  units --> lang
  text --> lang
  datafile --> lang
  datafile --> text
```

- A module depends only on modules in lower layers and on the modules of its own layer that an arrow names. Nothing depends on a module in a higher layer, and no module depends on `cli`.
- A module imports another module only as `recipe_menu.<module>` or `recipe_menu.commands.<module>`, which is that module's `__init__.py`. Inside its own folder, a module imports its files directly and never its own `__init__.py`.
- Base and domain modules never print, never read the command line or the environment, and never exit. Only `cli` touches the outside world (section 8). The one exception is `edit`, which reads the `PATH` of the process, finds the editor that the settings name, starts it, and waits for it. It looks for a program without a folder part only in the folders of that `PATH` that are full paths, and never in the current folder. On Windows, while `Popen` starts the editor, `edit` also adds `SEM_FAILCRITICALERRORS` to the error mode of its own thread through `ctypes`, so that Windows opens no box for a file that it cannot run, and then puts the old mode back. No other module starts a program (section 8, ADR-0013, ADR-0014, ADR-0015).
- `shopping` reads no file. It turns values that other modules loaded into the shopping list, so F12's tests need no files.
- `units` does not use `text`, because F01 comes before F02. It reports a wrong quantity as a value that says what is wrong, and `catalog` and `recipes` turn that value into a message.
- Two dependencies come from shared modules, not from the requirements' graph. F01 creates `lang`, and F02 uses it. F03 creates `datafile`, and F05 uses it. Both point to an earlier feature, as the design checklist requires.
- A command feature adds its command to the list of commands in `cli` in its mock PR, so that its tests can run it through `recipe_menu.cli.main`. That entry is the only change a command feature makes in `cli`.

## 5. Data model

The values below cross module boundaries. Each one is an immutable dataclass or an enum. The interface designs give the exact names and signatures. A raw TOML table never leaves the module that reads its file.

### 5.1 Data files

The keys and shapes of every file are those of `docs/prototypes/example-data.md`, and `settings.toml` may also hold the optional keys `dishes`, `editor`, and `recent_weeks`, which that file leaves out. F03 to F06 list the checks on each key in their designs. Files are read as UTF-8, with or without a byte order mark. The tool writes UTF-8 without a byte order mark, with LF line ends.

| File | What it holds | Read by | Written by |
| --- | --- | --- | --- |
| `settings.toml` | `language`, `meals`, and `servings`. In v0.2, F14 adds the dishes per meal and F16 adds the editor. In v0.3, F17 adds `recent_weeks`: `menu suggest` leaves out the recipes in the menus of that many weeks right before the week that it fills. It is a whole number from 0 to 52, 2 without the key, and 0 leaves out no week. `init` writes none of these three keys. | settings | init |
| `catalog.toml` | `categories`, `ingredients`, and `tags`, in shopping order. | catalog | init |
| `pantry.toml` | `pantry`, a list of ingredient names. | catalog | init |
| `recipes/<id>.toml` | `name`, `servings`, `tags`, `ingredients`, and `steps`. | recipes | init writes `tomato-egg.toml`. In v0.2, add writes new recipes. |
| `menus/<week>.toml` | `week`, then one table per day with one list of dishes per meal. | menus | menu new writes an empty week. In v0.2, menu suggest fills empty meals. |
| `shopping/<weeks>.md` | The Markdown checklist of one week, or of a set of at most 8 different weeks that `shop` covers in one list. In v0.3, F18 adds the lists of several weeks. | No module | shop |

`<id>` is the recipe ID, and `<week>` is an ISO week such as `2026-W47`. `<weeks>` is one to 8 different ISO weeks in time order, joined with `+`, such as `2026-W47+2026-W48`. So the list of one week keeps its file, such as `shopping/2026-W47.md` (ADR-0017).

### 5.2 Values

| Value | Module | Fields | Notes |
| --- | --- | --- | --- |
| `Lang` | lang | `EN` with the value "en", and `ZH` with the value "zh". | A `StrEnum`. Its values are what `--lang` and the settings' `language` take. F01 creates it. |
| `BiText` | lang | `en: str or None` and `zh: str or None`, with at least one of them set. | Gives the asked language, or the other one when the asked one is missing. Names and notes use it. F02 adds it. |
| `Unit` | units | Its kind (mass, volume, or count), its size in g or ml for mass and volume, and its names in both languages. | One member for each unit in requirements 3. |
| `Quantity` | units | An exact `amount: Fraction` with a `Unit`, or "to taste". | Mass converts to grams and volume to millilitres. A count unit converts to nothing else. |
| `Message` | text | An English and a Chinese template with the same `{name}` placeholders. | Every text the tool shows that is not data. Creating a message without both languages, or with different placeholders, fails. |
| `DataFolder` | datafile | Its root folder and the path of each file in 5.1. | The only place that knows the file names. |
| `Problem` | datafile | `severity` (error or warning), `file` (the path relative to the data folder), `place` (the line or the field, in both languages), and `message` (a `Message` with its values). | Readers return problems. They never raise them. |
| `Category` | catalog | `key: str` and `name: BiText`. | The file's order is the shopping order. |
| `Ingredient` | catalog | `name: BiText` with both languages, `category: Category`, and `unit: Unit or None`, the default unit. | Names are unique in both languages. Recipes and the pantry refer to the catalog's own `Ingredient` values. The shopping list merges equal ingredients, which for the values that the readers give are the same object (F12 design, choice 3). |
| `Tag` | catalog | `name: BiText` with both languages. | |
| `Catalog` | catalog | The categories, the ingredients, and the tags, in file order. | Finds an ingredient or a tag by its name in either language. |
| `Pantry` | catalog | A set of `Ingredient` values. | |
| `Recipe` | recipes | `id: str`, `name: BiText`, `servings: int` (1 or more), `tags: tuple[Tag, ...]`, `ingredients: tuple[RecipeIngredient, ...]`, and the steps as a tuple of strings for each language. | The ID is the file name without `.toml`. IDs compare exactly as written, so Windows and Linux give the same result. |
| `RecipeIngredient` | recipes | `ingredient: Ingredient`, `quantity: Quantity`, and `note: BiText or None`. | The reader gives a quantity without a unit the ingredient's default unit. |
| `Meal` | settings | `BREAKFAST`, `LUNCH`, and `DINNER`, in this order, with their names in both languages. | A `StrEnum`, with the values that the files use. |
| `Settings` | settings | `language: Lang or None`, `meals: tuple[Meal, ...]`, and `servings: int`. | Defaults: no language, lunch and dinner, and 2 servings. In v0.2, F14 adds `dishes`, the number of dishes of each meal, each from 1 to 10 and 1 by default. F16 adds `editor`, the program that `edit` starts and its options, a tuple of `str` from the key `editor`, `("notepad",)` by default on every system. In v0.3, F17 adds `recent_weeks`, an `int` from the key `recent_weeks`: the number of weeks right before the week that `menu suggest` fills whose menus' recipes it leaves out, from 0 to 52 and 2 by default, where 0 leaves out no week. |
| `IsoWeek` | menus | `year: int` and `week: int`. | Written as `2026-W47`. Gives its seven dates. `this` and `next` come from today's date, which the caller passes in. |
| `Dish` | menus | `recipe_id: str` and `servings: int`. | The reader fills in the settings' servings when the file gives none, so later modules never need the settings for a dish. |
| `WeekMenu` | menus | `week: IsoWeek`, and the dishes of each meal of each day, Monday to Sunday. | Holds the meals that the settings name. |
| `ShoppingList` | shopping | Its weeks in time order, the first of them as the week, the number of meals and of dishes of all of them, the lines grouped by category in catalog order, and the pantry ingredients that the menus use. | F18 adds the weeks in v0.3. A list of one week holds that week alone. `shop` builds the list of at most 8 different weeks, and the value itself sets no limit. |
| `ShoppingLine` | shopping | `ingredient: Ingredient` and `amounts: tuple[Quantity, ...]`, one for each kind that cannot be added to another: grams, millilitres, and each count unit. | An empty `amounts` means "to taste". |
| `Context` | app | The chosen `Lang`, the `DataFolder`, the settings of the folder or the defaults when it has none that can be read, the output and error streams, and today's date. | `cli` builds it and passes it to the command. In v0.2, F15 adds the input stream and F14 adds a random generator. |
| `Command` | app | Its words, such as `menu show`, its help line as a `Message`, its arguments and options, and the function that runs it and returns the exit code. | Each command module defines its own. |
| `UsageError` | app | A `Message` with its values, and its hint: the `Message` of the line that follows it, or `None` (ADR-0008). | The one exception that crosses modules on purpose. `cli` turns it into exit code 2. |

### 5.3 Relations

- A `Recipe` refers to `Ingredient` and `Tag` values of the `Catalog`. The `Pantry` refers to `Ingredient` values.
- A `WeekMenu` refers to recipes by ID only. A command loads the recipes that it needs.
- A `ShoppingList` comes from one or more `WeekMenu` values of different weeks, the recipes of their dishes, the `Catalog`, and the `Pantry`. `shop` builds it from the menus of at most 8 weeks.
- A `Problem` refers to its file by a path relative to `DataFolder`'s root.

## 6. Error handling

| Kind | How it is represented | Caught by | Exit code | What the user sees |
| --- | --- | --- | --- | --- |
| A wrong value in a data file | `Problem` values in a list that the reader returns. | Nobody, because they are values. | 1 | The file and the place on one line, then the message, indented, as in the F07 prototype. A command other than `check` stops at the first error and adds "Run "recipe-menu check" to see every problem." |
| A syntax mistake, or a file that is not UTF-8 | `tomllib.TOMLDecodeError`, the plain `ValueError` or `RecursionError` that `tomllib` raises for a number of too many digits or for nesting that is too deep, or `UnicodeDecodeError`. `datafile` turns each one into a `Problem` with the line (ADR-0002). | datafile | 1 | The file, the line, and the reason in the chosen language. |
| A file that cannot be read or written | `OSError`, which `datafile` turns into a `Problem`. | datafile | 1 | The file and what went wrong: it is missing, access is denied, or another system error. |
| A missing data folder, menu, or recipe | A result that cli or the command checks. | cli for the data folder, for each command whose `FolderUse` asks for it (F05 design 2.5). The command for a menu or a recipe (ADR-0008). | 1 | One message that says what to run next, as in the prototypes. |
| A program that a command starts cannot be found, cannot start, or ends with an exit code other than 0 | `shutil.which` gives `None` at every place that `edit` looks (section 8), `subprocess.Popen` raises `OSError`, or the program's exit code. It is not an error in the data, so it is no `Problem`. Only F16's `edit` starts a program, the editor (section 8, ADR-0013, ADR-0015). | The command. `edit` catches only the `OSError` of `Popen` and the `subprocess.TimeoutExpired` of its half-second steps of waiting, which only means that the editor still runs. | 1 | One line on stderr that names the program as the settings write it and says what went wrong, with the system's reason when the program could not start. Nothing is checked. Ctrl+C while the command waits for the program goes on to `cli`, which gives 130, and the program is left running. |
| A wrong command line or argument value | `UsageError`, raised by the parser or by a command. | cli | 2 | The message, then the line that the error names, such as one that points to `recipe-menu --help`, as in the F05 prototype. An error whose message already says what to write, such as F11's wrong week, can name no line (ADR-0008). |
| Ctrl+C | `KeyboardInterrupt`. | cli | 130 | Nothing more. Writes are atomic, so no file is left half written. |
| A bug | Any other exception. | Nobody | 1, Python's default | Python's traceback on stderr. A traceback always means a bug. |

- A reader never raises for bad data. It skips the broken part, records a `Problem`, and goes on, so one `check` run lists every problem.
- A warning, such as a missing language, never changes the exit code.
- An `except` clause names the exceptions it catches, at the place that turns them into a `Problem`, a result, or a `UsageError`. No code catches `Exception` or uses a bare `except`.
- The parser's English text never reaches the user alone. `datafile` turns the reasons it knows into messages, and shows a general message with the line for any other reason.
- A problem names its file relative to the data folder, with the system's separator, such as `recipes\mapo-tofu.toml` on Windows. Other messages name a file or a folder by its full path. A failure of `init` is an exception to the first rule, because its data folder is one that you just asked it to create, not one that you use every day (ADR-0009). The first line of the failure names the folder or file that `init` could not create by its full path, `str(context.folder.root / problem.file)`. A failure at the data folder or at a folder above it has the file `Path(".")`, so that line names the data folder. The `Problem` still holds its file relative to the data folder (5.2). The first line of a failure of F11's `menu new` names the file that it could not write, or the folder `menus\` that it could not list, by its full path (ADR-0010). `shop` may also name a file that it could not write, the list file of its weeks, by its full path (ADR-0009, ADR-0017). The line of F14's `menu suggest` that tells you how to swap a dish is an exception to the second rule: it names the week's menu file as a problem names its file, relative to the data folder, such as `menus\2026-W48.toml` (ADR-0011). The first line of F16's `edit`, which says in which editor it opened the recipe, is an exception to the second rule too: it names the recipe's file as a problem names its file, relative to the data folder, such as `recipes\mapo-tofu.toml` (ADR-0012). The editor gets the file's full path.
- A command's output goes to stdout. A message that ends a command with exit code 1 or 2 goes to stderr. The report of `check` is its output, so it goes to stdout with either exit code.
- `datafile` opens a new file in exclusive mode, so `init` and `menu new` refuse and never overwrite. It writes a file that it replaces, such as a week's shopping list, to a temporary file in the same folder and then moves it over the old one.

## 7. Logging

- The tool writes no log and sets up no `logging` handler. Its output and its messages are all that it shows.
- No data leaves the data folder. The tool writes no log file, no cache, and no usage data anywhere else.
- A bug shows Python's traceback on stderr (section 6).
- An option for diagnostics, such as `--verbose`, would be a new requirement and goes through the change flow.

## 8. Naming and coding rules

These rules add to R04 to R07. ruff's banned-API rule (`TID251`) can check the rules marked "Lint". The rule change flow can make each of them a project rule in `docs/rules.md`.

- **Layout.** Each module of section 3 is a folder. Its `__init__.py` holds or imports the module's public names and lists them in `__all__`, which mypy's strict mode needs for names that it imports from other files. Every other file in the folder is internal to the module. Every file under `src/recipe_menu/` belongs to exactly one module.
- **Messages.** A module that shows text keeps its messages in `messages.py` in its folder. Each message is a `Message` constant with an UPPER_SNAKE name that says what it says, such as `UNKNOWN_INGREDIENT`.
- **Text the user sees.** Every text the user sees is a `Message`, except the data from the files and symbols that belong to no language, such as `—` and `×`. English plurals, lists such as "a, b, and c" and "a、b、c", and display widths come from `text`. No module builds them by hand.
- **Names.** PEP 8 names, which ruff's `N` rules check: snake_case for modules, functions, and variables, CapWords for classes, and UPPER_SNAKE for constants. A command module has its command's name. F09's `list` and `show` share `browse`, F11's `menu new` and `menu show` share `menu`, and F14's `menu suggest` is `suggest`. Keys in data files are lowercase English words, joined by `_` when one key needs two words.
- **Amounts.** Every amount is a `Fraction`. No `float` holds an amount (ADR-0007).
- **Values.** Values that cross modules are frozen dataclasses with `slots=True`, or enums. Their collections are tuples or frozensets.
- **Files.** Paths are `pathlib.Path` values. Every file is opened with an explicit encoding: `utf-8-sig` to read, and `utf-8` with `newline="\n"` to write. Only `datafile` opens data files.
- **The outside world (Lint).** Only `cli` reads `sys.argv`, the environment variables, the home folder, today's date, the console streams, and a random seed. It passes them on through `Context` and function arguments, so tests give fixed values. The rule "Programs" below gives the one exception.
- **Programs (Lint).** Only `edit` starts a program, and only the editor that the settings name (ADR-0013). It finds the program with `shutil.which`, starts it with `subprocess.Popen` and no shell, and waits for it in half-second steps, so that Ctrl+C stops the wait on Windows too. A program has a folder part when `os.path.dirname` of it is not empty: `tools/ed` and `./ed` on every system, and `C:\Tools\ed.exe` and `.\ed` on Windows. `edit` looks up such a program at that path with `shutil.which(program)`, and a relative path counts from the current folder. It looks for a program without a folder part only in the folders of `PATH` that are full paths, which `Path.is_absolute` gives as true, in the order of `PATH`. For each of them it calls `shutil.which(str(Path(folder, program)))`, and the first result that is not `None` is the editor. It skips every other entry of `PATH`, such as `.`, `bin`, an empty entry, and on Windows `C:tools` and `\tools`, and an unset `PATH` gives no folder. So `edit` never passes `shutil.which` a name without a folder part, which on Windows would look in the current folder first. It never looks in the current folder for a program without a folder part, on any system and whatever `NoDefaultCurrentDirectoryInExePath` says (ADR-0015). On Windows, it adds `SEM_FAILCRITICALERRORS` to the error mode of its own thread right before `Popen`, and puts the old mode back as soon as `Popen` returns or raises, so that Windows opens no modal box for a file that it cannot run (ADR-0014). `edit` reads `PATH` from the environment of the process, and on Windows `shutil.which` reads `PATHEXT` there, not from `Context`. The editor gets the environment, the current folder, and the console of the process. So `main(environ={})` does not keep `edit` from the `PATH` of the process, a relative folder part counts from the current folder of the process, and the tests of `edit` set both (section 10). `edit` imports `subprocess`, `shutil`, and `ctypes` only inside the function that starts the editor, so no other command loads them. It reads `ctypes.WinDLL` with `getattr(ctypes, "WinDLL", None)`, which gives `None` on every system but Windows, and then it changes no mode. It calls only `GetThreadErrorMode` and `SetThreadErrorMode` of `kernel32`, and never `SetErrorMode`, which changes the mode of the whole process. A program inherits the mode of the process that starts it, and not that of the thread, so the editor inherits nothing. No other module imports `ctypes`. No other module starts a program, or calls `shutil.which`, `subprocess`, `os.system`, `os.startfile`, `os.popen`, or the `os.exec` and `os.spawn` functions. The editor is a program of your choice and not part of the tool, so the rule "No network" of section 1 stays as it is.
- **Output.** No code calls `print()` or writes to `sys.stdout` or `sys.stderr` directly. Output goes to the streams in `Context`. ruff's `T20` rules already check `print()`.
- **No network (Lint).** No module imports a network module, such as `socket`, `http`, `urllib.request`, `ftplib`, or `smtplib`.
- **Reading only what is needed.** A command reads only the files it needs. `show`, `menu show`, and `shop` parse the settings, the catalog, the pantry when they need it, the menu or, for `shop`, the menus of its weeks, at most 8, and only the recipes that they name. `shop` parses a recipe that several of its menus name once. `list`, `search`, and `check` parse every recipe. `recipes` lists the recipe IDs from the file names in `recipes/` without parsing the files.
- **State.** No module keeps mutable state at module level, and importing a module does nothing beyond defining its names.
- **Exceptions.** An `except` clause names the exceptions it catches (section 6).

## 9. Third-party dependencies

The tool uses no third-party package at run time. The table lists what builds and checks it. The Python pack brought each one, and troy-init's language step installs them with no further approval.

| Name | Version | License | Why | Approved in |
| --- | --- | --- | --- | --- |
| coverage | 7.6 or newer | Apache-2.0 | Line and branch coverage for R11. | ADR-0001 |
| mypy | 1.13 or newer | MIT | Type checks in strict mode. | ADR-0001 |
| pytest | 8.3 or newer | MIT | The test runner and its JUnit report for R09 and R10. | ADR-0001 |
| ruff | 0.8 or newer | MIT | Lint, format, and the docstring rules of R05. | ADR-0001 |
| hatchling | 1.25 or newer | MIT | The build backend for the wheel and the `recipe-menu` command. | ADR-0001 |
| uv | As the pack's `environment.yml` gives it, from conda-forge | MIT or Apache-2.0 | Installs the lock for development, and installs the tool for use. | ADR-0001, ADR-0006 |

## 10. Test setup

- Test runner: pytest, with the pack's settings. Tests live in `tests/`, in files named `test_<feature>_<topic>.py`, such as `tests/test_f04_recipes.py`, and split to stay within R06. A test file name is unique in `tests/`, because pytest's default import mode needs that. Version tests live in `version-tests/` and run only at release.
- How tests are tagged with feature and bug IDs (R10): each test's own name starts with its case ID or bug ID in lowercase, such as `test_f04_t07_unknown_ingredient` or `test_b12_empty_menu`. troy-check reads the names from pytest's JUnit report and decides from the history of `main` which failures are expected. So no test carries an `xfail` or `skip` marker because its feature is not finished.
- How changed-code coverage is measured (R11): coverage.py measures lines and branches in `src` with `coverage run -m pytest`, then writes `reports/coverage.xml` with `coverage xml`. troy-check compares that report with the PR's changed lines.
- Example data: `tests/data/example/` holds the whole example data folder of `docs/prototypes/example-data.md`, with all seven recipes and the `2026-W47` menu. A fixture copies it into `tmp_path`, so no test changes the repository or touches `~/recipe-menu`.
- Runs in the test process: a test calls `recipe_menu.cli.main` with the command's arguments, the data folder, a fixed date, and string streams. It then checks the exit code and the text. The prototypes' date is Tuesday 10 November 2026. The F18 prototype runs in the week of 2026-W47, so `this` is 2026-W47 and `next` is 2026-W48, and the F18 design takes Tuesday 17 November 2026.
- A program that a command starts: no test in `tests/` or `version-tests/` starts a real editor, and none needs a console. A test that runs `edit` sets the `PATH` that `edit` searches, because `main(environ={})` does not keep `edit` from the `PATH` of the process, and a relative folder part counts from the current folder of the process (section 8). The only editor that it lets `edit` find is a stand-in, a script that opens no window, which the settings name or which the test puts on that `PATH`. In `tests/`, a test that runs `edit` does so under a guard that sets `PATH` and the current folder to empty folders through `monkeypatch`. So a test that leaves out the key `editor` finds no editor on Windows either, where Notepad exists, and a relative folder part counts from an empty folder, not from the repository. The F16 test plan gives the stand-in and the guard. A test of the search for the editor puts a stand-in of the editor's name in the current folder and checks that `edit` never runs it for a program without a folder part, with `NoDefaultCurrentDirectoryInExePath` deleted, and with a relative entry of `PATH`, which reaches the current folder on Linux too, so CI runs the check (ADR-0015). Only a scenario that Troy runs by hand on his PC starts a real editor, such as Notepad. The test of the error mode that `edit` sets on Windows (section 8, ADR-0014) replaces `ctypes.WinDLL` through `monkeypatch` with a stand-in whose `kernel32` holds a mode, so it runs on Linux and in CI. Only a check by hand on Windows shows that the box stays hidden, because a test that let the box open would wait for a click.
- Both systems: CI runs the tests on Linux, in the pack's job, and on Windows, in the project's job `windows-code` (section 2, ADR-0016). Every test passes on both systems, and expected paths come from `pathlib`. A test that can run on one system only carries `@pytest.mark.only_on("linux")` or `@pytest.mark.only_on("win32")`, and its test plan says why. Two hooks in `tests/conftest.py` register the marker and apply it. On the other system, pytest deselects the test, so the test neither runs nor appears in that job's JUnit report. It is deselected, not skipped, so R10 holds in each job: each report holds only the tests that must pass on its system, and the job of the test's own system runs it. No test carries `skipif` on the system. A marker value other than `linux` or `win32` stops the run, so a typo cannot hide a test. Each job's troy-check reads only the report of its own job. So a test that runs on Windows only cannot be a bug's only reproduction test, because the Linux job would find no test of the bug for R09.
- The console: no CI job, on Linux or on Windows, shows its output in Windows Terminal. So the version test plan has Troy check Chinese output in Windows Terminal under Windows PowerShell 5.1 and PowerShell 7.
- Performance (PT01): a helper generates a data folder with 1,000 recipes, 300 ingredients, and 52 week menus in `tmp_path`. The test runs each command with `python -m recipe_menu` from start to exit, 5 times, and takes the median. It runs on Troy's PC (R14). A performance case in `tests/` also runs in CI on Linux and on Windows, on machines that are not fixed. So the Test Manager gives such a case a margin that holds on both CI systems too, or puts it in `version-tests/`. The 1-second limit is the limit for Troy's PC. A Windows runner is not Troy's PC, so on a runner such a case takes the CI margin, not the 1-second limit (ADR-0016).

## 11. Decision records

Troy accepted ADR-0001 to ADR-0007 on 2026-11-10 by approving this document, ADR-0008 on 2026-11-12 in the F05 design, ADR-0009 on 2026-11-13 in the F08 design, ADR-0010 on 2026-11-14 in the F11 design, ADR-0011 on 2026-11-17 in the F14 design, and ADR-0012 and ADR-0013 on 2026-11-21 in the F16 design. ADR-0014, for bug #132, is accepted when Troy approves the architecture that lists it, together with point F of version 1.1 of the F16 design. ADR-0015, for bug #145, is accepted when Troy approves the architecture that lists it, together with the change of the F16 design for that bug. ADR-0016, for the project rule P02 that Troy approved on 2026-11-29, is accepted when Troy approves the architecture that lists it. ADR-0017, for F18, is accepted when Troy approves the architecture that lists it, which records point E of the F18 design that Troy approved on 2026-12-10. Each row gives its status.

| ADR | Title | Status |
| --- | --- | --- |
| ADR-0001 | Python 3.13 with only the standard library at run time | Accepted |
| ADR-0002 | TOML data files read with tomllib | Accepted |
| ADR-0003 | Layered modules, each a folder with one interface file | Accepted |
| ADR-0004 | Messages, display width, and the console | Accepted |
| ADR-0005 | A command-line parser of our own, without argparse | Accepted |
| ADR-0006 | Install recipe-menu with uv tool | Accepted |
| ADR-0007 | Exact amounts with fractions | Accepted |
| ADR-0008 | Usage hints, the data folder check, and the other exceptions of tomllib | Accepted |
| ADR-0009 | A failure of init names its file by its full path | Accepted |
| ADR-0010 | A failure of menu new names its file or folder by its full path | Accepted |
| ADR-0011 | The swap line of menu suggest names its file relative to the data folder | Accepted |
| ADR-0012 | The first line of edit names the recipe's file relative to the data folder | Accepted |
| ADR-0013 | edit starts the editor that the settings name | Accepted |
| ADR-0014 | edit sets the error mode of its own thread while it starts the editor | Accepted |
| ADR-0015 | edit looks for an editor without a folder part only in the full-path folders of PATH | Accepted |
| ADR-0016 | CI also runs the code checks on Windows, in the project's own workflow | Accepted |
| ADR-0017 | shop makes one list and one file of one or more weeks | Accepted |

## 12. Change log

| Version | Date | Change |
| --- | --- | --- |
| 0.1 | 2026-11-10 | First draft. |
| 1.0 | 2026-11-10 | Approved by Troy. |
| 1.1 | 2026-11-12 | Records decisions A to C, which Troy made in the F05 design on 2026-11-12 (ADR-0008). Section 6: a usage error shows the line that it names, and an error whose message already says what to write can name no line (A). cli checks a missing data folder for each command whose `FolderUse` asks for it, and the command still checks a menu or a recipe (B). A syntax mistake also covers the plain `ValueError` and `RecursionError` of `tomllib` (C). Section 5.2: `UsageError` has its hint, and `Context` holds the default settings when the folder has none that can be read. Section 3: the `app` row names the lines that show a problem, and the `datafile` row names the shared value checks, such as the servings. |
| 2.0 | 2026-11-12 | Approved by Troy. |
| 2.1 | 2026-11-13 | Records option 1 of open question D, which Troy decided in the F08 design on 2026-11-13 (ADR-0009). Section 6: the first line of a failure of `init` names the folder or file that `init` could not create by its full path, and names the data folder for a failure at the data folder or at a folder above it. The `Problem` still holds its file relative to the data folder, and every problem that a reader or a check reports keeps the relative path. F11's `menu new` and F13's `shop` may also name a file that they could not write by its full path. Section 11 lists ADR-0009. |
| 3.0 | 2026-11-13 | Approved by Troy. |
| 3.1 | 2026-11-14 | Records option 1 of point C, which Troy decided in the F11 design on 2026-11-14 (ADR-0010). Section 6: the first line of a failure of `menu new` names the file that it could not write, or the folder `menus\` that it could not list, by its full path. The `Problem` still holds its file relative to the data folder, and every problem that a reader or a check reports keeps the relative path, so `check` and `menu show` still name a missing `menus` folder as `menus`. F13's `shop` may still name only a file that it could not write by its full path. Section 11 lists ADR-0010. |
| 4.0 | 2026-11-14 | Approved by Troy. |
| 4.1 | 2026-11-17 | Records option 1 of point D, which Troy decided in the F14 design on 2026-11-17 (ADR-0011). Section 6: the line of `menu suggest` that tells you how to swap a dish names the week's menu file relative to the data folder, as a problem names it. A failed save of `menu suggest` names the file as its problem holds it, and its line about a temporary file that it could not remove names that file by its full path, both as section 6 already said. Every other case of section 6 stays as Troy approved it. Section 5.2: the `Settings` row names the number of dishes of each meal, which F14 adds in v0.2. Section 11 lists ADR-0011. Section 5.2 also rewords the note of the `Ingredient` row, as the Architect planned in the F12 design review: the shopping list merges equal ingredients, which for the values that the readers give are the same object, and no rule changes. |
| 5.0 | 2026-11-17 | Approved by Troy. |
| 5.1 | 2026-11-18 | Section 6: the example in the sentence about the line of `menu suggest` that tells you how to swap a dish reads `menus\2026-W48.toml` again, as ADR-0011 and the F14 design give it. Version 4.1 held a control character there in place of `\202`. No rule changes. Troy let the Product Manager merge this fix without Troy's review. |
| 5.2 | 2026-11-21 | Records option 1 of points B and C, which Troy decided in the F16 design on 2026-11-21 (ADR-0012 and ADR-0013). Section 6: the first line of `edit` names the recipe's file relative to the data folder, as a problem names it, and the editor gets the full path (B). A new row covers a program that a command starts: an editor that cannot be found, cannot start, or ends with an exit code other than 0 gives one line on stderr and exit code 1, and Ctrl+C while `edit` waits gives 130 and leaves the editor running (C). Every other case of section 6 stays as Troy approved it. Sections 4 and 8: only `edit` starts a program, the editor that the settings name. It finds the editor with `shutil.which`, which reads `PATH`, `PATHEXT`, and `NoDefaultCurrentDirectoryInExePath` from the environment of the process, and the editor gets that environment, the current folder, and the console. No other module starts a program (C). The rule "The outside world" points to this exception, and every other rule stays as Troy approved it. Section 5.2: the `Settings` row names `editor`, which F16 adds in v0.2. Section 10: no test starts a real editor, and a test that runs `edit` sets the `PATH` that `edit` searches and lets it find only a stand-in editor. Section 11 lists ADR-0012 and ADR-0013. |
| 6.0 | 2026-11-21 | Approved by Troy. |
| 6.1 | 2026-11-29 | Records option 1 of point F of the F16 design, version 1.1, for bug #132, which Troy decides with this version (ADR-0014, proposed). Section 4: the one exception for `edit` also names that, on Windows, `edit` adds `SEM_FAILCRITICALERRORS` to the error mode of its own thread through `ctypes` while `Popen` starts the editor, and then puts the old mode back. Section 8, the rule "Programs": `edit` imports `ctypes` only inside the function that starts the editor, reads `ctypes.WinDLL` with `getattr`, and calls only `GetThreadErrorMode` and `SetThreadErrorMode` of `kernel32`, never `SetErrorMode`, so the editor inherits nothing. No other module imports `ctypes`. Section 10: the test of the error mode replaces `ctypes.WinDLL` through `monkeypatch`, so it runs on Linux and in CI, and only a check by hand on Windows shows that the box stays hidden. Section 11 lists ADR-0014 as proposed. Every other rule stays as Troy approved it, section 6 included, and ADR-0013 stays Accepted. |
| 7.0 | 2026-11-29 | Approved by Troy. |
| 7.1 | 2026-11-29 | Records Troy's decision of 2026-11-29 for bug #145, option A of the escalation on the release PR of v0.2.0, with the rule of issue #145, which Troy approves with this version (ADR-0015, proposed). Section 4: the one exception for `edit` says that it reads the `PATH` of the process, and looks for a program without a folder part only in the folders of that `PATH` that are full paths, never in the current folder. Section 6: an editor that cannot be found is one for which `shutil.which` gives `None` at every place that `edit` looks. Section 8, the rule "Programs": a program with a folder part, which `os.path.dirname` gives, is looked up at that path as before. A program without one is looked up with `shutil.which` in each full-path folder of `PATH`, in order, and `edit` skips relative and empty entries, also an unset `PATH`. It never looks in the current folder for such a program, on any system and whatever `NoDefaultCurrentDirectoryInExePath` says. `edit` reads `PATH` itself, and `shutil.which` no longer reads `NoDefaultCurrentDirectoryInExePath` for `edit`. Section 10: the guard's empty current folder keeps a relative folder part away from the repository, and a test of the search plants a stand-in in the current folder and checks that it never runs. Section 11 lists ADR-0015 as proposed. ADR-0013 stays Accepted, and ADR-0015 withdraws its consequence 5. Every other rule stays as Troy approved it. |
| 8.0 | 2026-11-29 | Approved by Troy. |
| 8.1 | 2026-11-30 | Records the project rule P02, which Troy approved on 2026-11-29 from the v0.2.0 retrospective with option A of the Architect's proposal (ADR-0016, proposed), and the line of requirements 7 that Troy approved with it: CI runs the tests on Linux and on Windows. Section 1: CI runs on Linux and on Windows. Section 2, the row Checks: the project's job `windows-code` in `.github/workflows/project-rules.yml` runs ruff, mypy, pytest, and `troy-check code` on Windows, and R11's coverage is judged by the Linux job only. Section 10, "Both systems": a test that can run on one system only carries `@pytest.mark.only_on("linux")` or `@pytest.mark.only_on("win32")`, which two hooks in `tests/conftest.py` register and apply. The other system deselects it, so R10 holds in each job, and no test carries `skipif` on the system. A test that runs on Windows only cannot be a bug's only reproduction test. Section 10, the console: no CI job shows its output in Windows Terminal, which keeps the reason for Troy's check by hand true now that CI also runs on Windows. Section 10, Performance: CI runs on both systems, on machines that are not fixed, and the 1-second limit is the limit for Troy's PC. Section 11 lists ADR-0016 as proposed. Every other rule stays as Troy approved it. |
| 9.0 | 2026-11-29 | Approved by Troy. |
| 9.1 | 2026-12-10 | Records the setting `recent_weeks` of version 1.0 of the F17 design, which Troy approved on 2026-12-10 with option 1 of points A and B and the proposal of point F. Section 3, the row of `settings`: F17 adds in v0.3 the number of recent weeks whose recipes menu suggest leaves out. Section 5.1: the first sentence says that `settings.toml` may also hold the optional keys `dishes`, `editor`, and `recent_weeks`, which `docs/prototypes/example-data.md` leaves out. The row of `settings.toml` names `recent_weeks`, a whole number from 0 to 52 and 2 without the key, and says that `init` writes none of the three keys (point B). Section 5.2, the row of `Settings`: F17 adds the field `recent_weeks`. No ADR: the key adds a setting, as `dishes` and `editor` did, and changes no module, dependency direction, or rule, and the F17 design records the choice (choice 4, points A, B, and F). Every other rule stays as Troy approved it. |
| 10.0 | 2026-12-10 | Approved by Troy. |
| 10.1 | 2026-12-10 | Records point E of version 1.0 of the F18 design, which Troy approved on 2026-12-10 with every recommendation of points A to E, and the limit of 8 different weeks of requirements 5.0, which Troy approved on 2026-12-10 (ADR-0017, proposed). Section 1: `shop` replaces only the file of its weeks, one week or a set of at most 8, and `shop` of two weeks also finishes within 1 second (PT01). Section 3: the rows of `menus`, `shopping`, and `shop` name what F18 adds in v0.3, `shopping` builds one list from one or more week menus, and `shop` makes one list of at most 8 different weeks. Section 5.1: the row of `shopping/<weeks>.md`, the checklist of one week or of a set of at most 8, and the note that `<weeks>` is one to 8 different weeks in time order joined with `+`, so one week keeps its file. Section 5.2, the row of `ShoppingList`: its weeks in time order, the first of them as the week, with the counts, the lines, and the pantry ingredients of all of them. `shop` builds the list of at most 8 weeks, and the value sets no limit. Section 5.3: a `ShoppingList` comes from one or more `WeekMenu` values of different weeks. Section 6: the sentence that named F13's `shop` now names `shop`, which may name a file that it could not write, the list file of its weeks, by its full path. This widens the case of ADR-0009 and ADR-0010, which stay Accepted. Section 8, "Reading only what is needed": `shop` parses the menus of its weeks, at most 8, and a recipe that several of them name once. Section 10: the F18 prototype runs in the week of 2026-W47. Section 11 lists ADR-0017 as proposed. No module, dependency direction, value type, or other rule changes. |
| 11.0 | 2026-12-13 | Approved by Troy. |
