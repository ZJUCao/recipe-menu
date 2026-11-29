---
troy-doc: "changelog"
lang: "en"
version: "0.2"
updated: "2026-11-29"
status: "Up to date with v0.2.0."
mirror: "CHANGELOG.zh-CN.md"
---

# Changelog

## v0.2.0 (2026-11-29)

### Added

- F14: `recipe-menu menu suggest [WEEK]` fills each empty meal of the week's menu with recipes chosen at random, with the number of dishes that the settings give for each meal and no recipe twice in the week. `--tag` limits the choice to one tag, and the meals you filled and the rest of the file stay as they are. To swap a dish, empty its meal and run `menu suggest` again.
- F15: `recipe-menu add` asks for a new recipe one line at a time (its ID, names, servings, tags, ingredients, and steps), checks each answer against the catalog, asks again after a wrong answer, and writes the new recipe file.
- F16: `recipe-menu edit ID` opens the recipe's file in the editor that the settings name, Notepad by default, waits until you close it, and then checks that recipe.

### Changed

- F05: The help lists `menu suggest`, `add`, and `edit`, and `settings.toml` takes two more keys: `dishes`, the number of dishes for each meal (F14), and `editor`, the editor that `edit` opens (F16).

### Fixed

- B132: On Windows, `recipe-menu edit` waited behind an "Unsupported 16-Bit Application" box when the `editor` setting named a file that is not a program. It now writes its "Cannot start the editor" line at once and ends with exit code 1.
- B139: `recipe-menu --version` still printed `recipe-menu 0.1.0`. It now prints `recipe-menu 0.2.0`.
- B145: On Windows, `recipe-menu edit` could start a program named like the editor, such as a `notepad.cmd`, from the folder where you ran it. An editor named without a folder is now looked for only in the folders that `PATH` lists by their full path. To use an editor in the current folder, name it with its folder, such as `.\myeditor`.

## v0.1.0 (2026-11-16)

### Added

- F01: Quantities in recipes can be written with a unit in Chinese or English, or as "to taste"; the tool converts mass to grams and volume to millilitres, scales them, adds them up, and rounds them for the shopping list.
- F02: Every message comes in English and Chinese. The language comes from `--lang`, then from the settings, then English, and a recipe name that lacks the chosen language shows the other one. Chinese text lines up in tables.
- F03: The catalog of shopping categories, ingredients, and tags, with their Chinese and English names, and the pantry list are read from your data folder, with their mistakes reported.
- F04: Recipe files in `recipes/` are read with their names, servings, tags, ingredients, and steps, and each mistake is reported with its file and place; a missing language is a warning.
- F05: The `recipe-menu` command with `--lang`, `--data`, `--help`, and `--version`. It finds your data folder (`--data`, then `RECIPE_MENU_DATA`, then `recipe-menu` in your home folder), reads the settings, and ends with exit code 0, 1, or 2.
- F06: Week menu files in `menus/` are read with their days, meals, dishes, and servings, and `this` and `next` name a week.
- F07: `recipe-menu check` reads every data file and lists the errors and warnings with their places.
- F08: `recipe-menu init` creates a data folder with the settings, the catalog, the pantry, an example recipe, and the empty folders `menus/` and `shopping/`.
- F09: `recipe-menu list` lists your recipes, `--tag` keeps one tag, and `recipe-menu show ID` prints one recipe, scaled with `--servings N`.
- F10: `recipe-menu search WORD...` finds recipes by name, ingredient, or tag, in either language.
- F11: `recipe-menu menu new [WEEK]` creates a week's empty menu file, and `recipe-menu menu show [WEEK]` prints the week as a table by day and meal.
- F12: The week's shopping list is built from its menu: scaled, merged, added up, without the pantry items, grouped by category, and rounded.
- F13: `recipe-menu shop [WEEK]` prints the week's shopping list in the chosen language and saves it as the checklist `shopping/<week>.md`, which you can tick off on your phone.

### Changed

None

### Fixed

None
