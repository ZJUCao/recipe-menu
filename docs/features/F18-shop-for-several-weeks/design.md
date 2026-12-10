---
troy-doc: "F18-design"
lang: "en"
version: "1.0"
updated: "2026-12-10"
status: "Approved by Troy on 2026-12-10"
mirror: "design.zh-CN.md"
---

# F18 Shop for several weeks: interface design

## 1. Feature

- ID and name: F18 Shop for several weeks
- Requirement: [docs/requirements.md](../../requirements.md#4-features)
- Hard dependencies: F05, F12, F13
- Soft dependencies: None

## 2. Interfaces

F18 changes the command module `shop` in `src/recipe_menu/commands/shop/`, which F13 built ([architecture 3](../../architecture.md#3-modules)). `recipe_menu.commands.shop` still exports one name, `SHOP_COMMAND` (2.1), and the command that you type is still `recipe-menu shop` (2.2). It now takes one or more weeks. Its messages stay in `src/recipe_menu/commands/shop/messages.py` and are internal to the module (architecture 8). The other files behind it are the Developer's choice. `SHOP_COMMAND` keeps its place in `COMMANDS`, and F05's `Argument` already writes and parses an argument that repeats (F05 design 2.5 and 2.10). So neither `cli` nor `app` changes. F18 also adds to three implemented modules what one list of several weeks needs (section 3): the field `weeks` of `ShoppingList` and the function `build_weeks_shopping_list` in `shopping`, the function `weeks_date_range` in `menus`, and more names for `DataFolder.shopping_file` in `datafile`. The F18 prototype `docs/prototypes/F18-shop-weeks.md` shows the command. The F05 prototype shows its line in the help, which changes in F18's acceptance PR (point B).

The table maps each part of the requirement to the interfaces that meet it.

| The requirement says | F18 gives |
| --- | --- |
| `recipe-menu shop [WEEK...]` takes one or more weeks and makes one shopping list of all their menus by the rules of section 3, so an ingredient that several weeks use gets one line ([requirements 4](../../requirements.md#4-features)). | `SHOP_COMMAND` with an argument that repeats (2.1), and `recipe-menu shop` (2.2). It builds one list of all the menus with `build_weeks_shopping_list` (3.2), which follows F12's rules over the dishes of every week (choice 5). |
| The list names the weeks with their dates, and counts the meals and dishes of all of them. | The heading and the title of the file name the weeks with `and_list`, and give their dates with `weeks_date_range` (3.3) (choice 4). The counts are those of the one list. |
| It saves the list as one Markdown checklist named after the weeks in their order, whatever order you type them in, such as `shopping/2026-W47+2026-W48.md`. A week named twice counts once. | `run` sorts the weeks and keeps each one once (choice 2), and `DataFolder.shopping_file` joins their names with `+` and refuses names out of order (3.4) (choice 6). |
| When one of the weeks has no menu, `shop` gives the message of F13 for that week, saves nothing, and exits with code 1. | F11's `NO_MENU` for the earliest week without a menu, before `shop` reads any menu (choice 3). |
| With one week, `shop` works as F13 says. | Each step gives F13's result for one week (choice 9). |
| `shop` writes only its own file in `shopping/`, and replaces the file of the same week, or of the same weeks ([requirements 3](../../requirements.md#3-how-users-interact-with-it)). | F13's `replace_file`, called once with the path of the weeks (choice 6). |
| `shop` of two weeks finishes within 1 second, as `shop` of one week does (PT01, [requirements 7.1](../../requirements.md#71-performance-targets)). | The performance target of 2.2, and choice 10. |

These rules hold for every interface below:

- `shop` still imports only `app`, `lang`, `text`, `datafile`, `catalog`, `recipes`, `menus`, and `shopping` from the package, which its row of architecture 3 allows. `shopping` already imports `menus`, for `IsoWeek` and `WeekMenu`. `menus` imports `text` for `and_list`, which its row allows. `datafile` imports nothing new. So no module gets a dependency that [architecture 3](../../architecture.md#3-modules) and [4](../../architecture.md#4-dependency-rules) do not allow.
- `shop` reaches the disk only through the readers of F03, F04, and F06 and through `replace_file`, as in F13. It reads each file that it needs once. It writes only the list file of the weeks, its temporary file while it writes that file, and the folder `shopping/` when nothing is at that path (F13 design, choice 6). It writes only to `context.out` and `context.err`, and it keeps no state.
- A reader never raises for bad data, and `replace_file` turns each `OSError` into a value ([architecture 6](../../architecture.md#6-error-handling)). `shop` stops at the first error in a data file with `first_error` and `stop_at_error` (F05 design 2.8). `run` raises a `UsageError` only for a value of `WEEK` that is not a week and for too many weeks (choice 2), before it touches the disk or writes any output. `ShoppingList`, `build_weeks_shopping_list`, `weeks_date_range`, and `shopping_file` raise `TypeError` or `ValueError` only for a wrong call, which `shop` never makes. Any other exception that reaches `cli` is a bug.
- `ShoppingList` stays a frozen value with `slots=True`, and its new field is a tuple (architecture 8). F18 adds no value type.
- English plurals and lists come from `text`, through `Plural` and `and_list` (architecture 8). No module builds a list of weeks or a plural by hand.
- Doc comments are in English only (R05). So a doc comment describes a message in English and never quotes its Chinese template.
- `recipe-menu shop` keeps the performance target PT01, which now names two weeks too (choice 10). It reads each file once, writes the list file once, and writes its output once, after the file. `run` calls single-purpose internal functions (R04).

The design makes these choices. 2.2 and section 3 give their rules.

1. **An argument that repeats.** `SHOP_COMMAND` keeps its words, its place in `COMMANDS`, its options, and its use of the data folder. Its argument becomes `Argument(WEEK_ARGUMENT, required=False, repeats=True)`. F05's `Command.usage` writes such an argument as `[WEEK...]` (F05 design 2.5), so the help writes `shop [WEEK...]` and `shop [周...]`, of 14 and 12 columns. `shop` is the first command with an optional argument that repeats, and `search WORD...` has a required one. `cli` passes every value of the line to `run`, and no longer gives `TOO_MANY_ARGUMENTS` for a second week (F05 design 2.10). The widest first cell of the help stays `menu suggest [WEEK]`, of 19 columns, so the second column of both tables still starts after 24 columns. The help keeps its 24 lines. Only the line of `shop` changes: its usage and its text `SHOP_HELP` (point B). The note `WEEK is an ISO week such as 2026-W47, "this", or "next". Default: this.` stays, because it holds for each value.
2. **The weeks.** `run` turns each value into a week with `week_from_argument(value, context.today)` (F06 design 2.7), in the order of the line. A line with no value gives this week, as in F13. The first value that gives `None` raises `UsageError(NOT_A_WEEK, None, week=value)`, so `shop 2026-W47 2026-W99` names `2026-W99`. `run` then keeps each week once and sorts them: `weeks = tuple(sorted(set(found)))`. Weeks sort in the order of time, which is also the order of their `str` (F06 design 2.1). So `shop this next`, `shop next this`, and `shop this next this` give the same weeks, and `shop next next` gives one week. When more than 8 different weeks are left, `run` raises `UsageError(TOO_MANY_WEEKS, None, limit=8, number=len(weeks))` (choice 8). Both errors come before `shop` touches the disk or writes any output. `cli` writes the message alone and exits with 2 (ADR-0008, decision A). Every later step and line takes the weeks in the order of `weeks`.
3. **What `shop` reads, and where it stops.** `shop` reads what F13 reads, with one menu for each week and the recipes that those menus name (F13 design, choice 3):
   - It reads the catalog, the pantry, the listing of `recipes/`, and the listing of `menus/` once each, in F13's order.
   - It looks for each week of `weeks` among the weeks of the listing, in the order of time. The earliest week that the listing lacks gives `NO_MENU` with that week on the error stream and exit code 1. A command stops at its first error with one message (architecture 6), so `shop` names one week, also when two or more weeks have no menu. So `shop 2026-W51 2026-W47 2026-W50` names `2026-W50` when neither 2026-W50 nor 2026-W51 has a menu, and it names `2026-W51` after `menu new 2026-W50`. `shop` looks for every week before it reads a menu, so a missing week stops it before a mistake in the menu of another week does.
   - It reads the menu of each week with `read_week_menu` and `context.settings`, in the order of time.
   - It reads each recipe that a dish names with `read_recipe`, once, in the order of the first dish that names it: the weeks in the order of time, and each week as F13 walks it. A recipe that two weeks name is read once. It keeps the recipes in one dictionary for one run.

   The first error of each reader stops `shop` with `first_error` and `stop_at_error`, as in F13. So the error that stopped `shop` is among the errors of `check`, which reads the same files with the same readers. After an error or `NO_MENU`, `shop` reads nothing more and writes no file. A mistake in the menu of 2026-W48 stops `shop 2026-W47 2026-W48` before it reads any recipe.
4. **The heading and the title of the file.** The heading `LIST_HEADING` and the title `FILE_TITLE` name the weeks as one text, `and_list(str(week) for week in weeks)` (F02 design 2.6): `2026-W47 and 2026-W48`, and `2026-W47, 2026-W48, and 2026-W49` in English, and `2026-W47 和 2026-W48` and `2026-W47、2026-W48 和 2026-W49` in Chinese. Their placeholder `week` becomes `weeks`. The dates of the heading and of `FILE_DATES` are `weeks_date_range(weeks)` (3.3). It writes one range of dates for each run of weeks that follow each other, and joins the ranges with `and_list` (point D). So 2026-W47 and 2026-W48 give `16 to 29 November 2026`, as the prototype shows. 2026-W47 and 2026-W49 give `16 to 22 November 2026 and 30 November to 6 December 2026`, and the three weeks give `16 November to 6 December 2026`. The counts are the `meal_count` and `dish_count` of the one list, over all the weeks. A week whose menu has no dish is still named, and its dates are still in the heading, but it adds nothing to the counts or to the lines. With many weeks that are not next to each other, the heading gets long and wraps in the terminal: 8 weeks with a gap between each two give 8 ranges.
5. **One list of all the weeks.** `build_weeks_shopping_list(menus, recipes, catalog, pantry)` (3.2) follows F12's rules over every dish of every menu: the menus in the order of time, and each menu as F12 walks it (F12 design, choice 4). So an ingredient that several weeks use gets one line with the sums of all the weeks. The sums are rounded once, on the total (F12 design, choice 8): the 1.5 kg of choy sum of 2026-W47 and the 1 斤 of 2026-W48 give `2 kg`. The list's `week` is the first week, and its new field `weeks` holds all of them (3.1). `build_shopping_list` keeps its signature, its result, and its errors. It calls `build_weeks_shopping_list` with its one menu, so F12's rules stay in one place.
6. **The file of the weeks.** `shop` gets the path from `context.folder.shopping_file(*(str(week) for week in weeks))`. It gives `shopping/` and the names joined with `+`, then `.md` (3.4). It raises `ValueError` for names that do not strictly increase as text, so each set of weeks has one file name. `DataFolder` thus stays the only place that knows the names of the files, and it keeps that rule too (architecture 5.2). One week gives `shopping/2026-W47.md`, F13's file. `shop` calls `replace_file` once with that path (F13 design, choice 6). So it replaces the file of the same weeks, and leaves the file of each single week, and of every other set of weeks, as it is. Each set of weeks has its own file: `2026-W47+2026-W48.md` and `2026-W47+2026-W49.md` are two files, and `shop` reads neither of them. So a tick in one file does not show in another file, and a list of several weeks does not know what you bought from the list of one of them. When you shop from both lists, you can buy for a week twice. A run replaces the file of its weeks, so the ticks in that file go, as for one week in F13. 8 weeks give a name of 74 characters, such as `2026-W40+2026-W41+2026-W42+2026-W43+2026-W44+2026-W45+2026-W46+2026-W47.md`, and a temporary name of 78 characters. In `C:\Users\Troy\recipe-menu`, the path of the temporary file then has 113 characters. A data folder whose path has more than about 170 characters can still make that path too long for Windows. `replace_file` then gives `FAILED` with the system's reason, and `shop` writes the failure lines of F13 and exits with 1, as it does for one week. The first of those lines names the list file of the weeks by its full path, as F13 names the file of one week, under the change of architecture 6 in point E.
7. **Weeks with no dish.** When no week has a dish, the list's `dish_count` is 0. `shop` then writes `NO_DISHES` to the output stream and gives 0, as F13 does for one week (F13 design, choice 7). It calls no `replace_file`, so it writes no file, and an old file of those weeks stays. `NO_DISHES` becomes a `Plural` (F02 design 2.4), picked by the number of weeks. For one week it keeps F13's line, `The menu for 2026-W46 has no dishes, so there is nothing to buy. No file was saved.`. For more weeks it gives `The menus for 2026-W46 and 2026-W50 have no dishes, so there is nothing to buy. No file was saved.` (point A). Both Chinese forms are F13's line with the weeks, such as `2026-W46 和 2026-W50 的菜单没有菜，所以没有要买的东西。没有保存文件。`. When one of the weeks has a dish, `shop` saves the list, and the heading names the weeks with no dish too (choice 4). A list with dishes and nothing to buy gives `NOTHING_TO_BUY`, as in F13.
8. **How many weeks one list covers.** The requirements set no limit. Each week adds 9 characters to the name of the file, such as `+2026-W49`. `replace_file` first writes the file with `.tmp` after its name. A file name on Windows has at most 255 characters, so the temporary name is too long from 28 weeks on. A path has at most 259 characters unless Windows allows long paths. In `C:\Users\Troy\recipe-menu`, the path of the temporary file has 266 characters for 25 weeks. Without a limit, the save fails from there on, after `shop` read every file, with a reason of the system that does not say what to change. Troy decides the limit (point C). This design follows option 1, the recommendation: one list covers at most 8 different weeks, about two months. A week named twice counts once here too. A 9th week gives `TOO_MANY_WEEKS`, `Name at most 8 different weeks for one list, not 9.`, with exit code 2, before `shop` touches the disk (choice 2). The number 8 is in one place in `shop`.
9. **One week is F13.** With one week, each step gives what F13 gives. `weeks` holds that week, `and_list` gives it alone, and `weeks_date_range` gives its `date_range`. `NO_DISHES` picks its form for one week, and `shopping_file` gives `shopping/<week>.md`. So the lines, the file, and the exit codes are F13's, and every test of F13 that runs `shop` with one week stays true. So do the v0.1 scenarios that run `shop`: v0.1-S08, v0.1-S14 to v0.1-S18, and v0.1-S23.
10. **Speed.** PT01 now also asks that `shop` of two weeks finish within 1 second on Troy's PC, the median of 5 runs (v0.3-S21). The two PT01 weeks hold 63 dishes each, from 126 different recipes. `shop` of one PT01 week took a median of 0.211 s in the last release test of v0.2.0 (v0.1-S32). The second week adds one menu file and 63 recipes. `list` reads 1,000 recipes in 0.782 s and `show` reads one in 0.161 s, so a recipe takes about 0.62 ms, and 63 more take about 40 ms. `build_shopping_list` took 5.19 ms for one week (F12's implementation), so the list of 126 dishes takes about 10 ms. The output and the file hold at most about twice the lines of one week. So `shop` of two PT01 weeks should take about 0.26 s, and of 8 weeks about 0.55 s, both below 1 second. This is an estimate, not a measurement. v0.3-S21 measures it.
11. **What is exported.** `shop` still exports only `SHOP_COMMAND`. `shopping` also exports `build_weeks_shopping_list`, and `menus` exports `weeks_date_range`, because `shop` calls them. The messages stay internal.

The v0.3 scenarios hold with these choices. Where the v0.3 test plan leaves the words of a line to this design, this list gives them, and the Test Manager writes them into the plan before the version tests PR:

- v0.3-S09 and v0.3-S10: the outputs of F18 "In English" and "In Chinese", and the prototype's file (choices 2, 4, and 6). `shop 2026-W48 2026-W48` gives the list of 2026-W48 alone (choice 9).
- v0.3-S11: step 1 starts with `Shopping list for 2026-W47 and 2026-W49, 16 to 22 November 2026 and 30 November to 6 December 2026: 5 meals, 10 dishes`. Step 2 starts with `Shopping list for 2026-W47, 2026-W48, and 2026-W49, 16 November to 6 December 2026: 7 meals, 15 dishes`. The plan expects each week with its dates. Under option 1 of point D, weeks next to each other share one range, as the prototype's two weeks do.
- v0.3-S12: steps 1 and 2 give `NO_MENU` for 2026-W49, the only week without a menu. Step 3 gives `NOT_A_WEEK` for `2026-W99`, and step 4 stops at the mistake in 2026-W48 (choices 2 and 3).
- v0.3-S13: step 1 starts with `Shopping list for 2026-W46 and 2026-W47, 9 to 22 November 2026: 4 meals, 9 dishes`. Step 2 prints `The menus for 2026-W46 and 2026-W49 have no dishes, so there is nothing to buy. No file was saved.` (choice 7).
- v0.3-S14: `this next` and `next this` give one heading with one range for the two weeks. `next next` and no week give one week (choices 2 and 9).
- v0.3-S15: the helps of choice 1, once the F05 prototype shows them (point B).
- v0.3-S16: `shop` writes only the file of the weeks (choice 6).
- v0.3-S17: four weeks, below the limit of point C. The heading names `2026-W49, 2026-W50, 2026-W51, and 2026-W52` with `30 November to 27 December 2026`.
- v0.3-S19 and v0.3-S20: the file name holds `+`. Only Troy's phone shows that Troy's sync tool and Markdown app take such a name.
- v0.3-S21: PT01 (choice 10).
- The plan's last point, a list of very many weeks: under option 1 of point C, 9 different weeks give `TOO_MANY_WEEKS` and exit code 2, and the plan can add a scenario for it.

Troy decides these five points. The design follows the recommendation of each.

- **A. New texts.** No prototype shows these texts. Each follows a text that F13 or a prototype shows. The recommendation is to accept them as 2.2 gives them. They are 3 texts:
  - The English line when no week of several has a dish (choice 7): `The menus for 2026-W46 and 2026-W50 have no dishes, so there is nothing to buy. No file was saved.`. The Chinese line is F13's, with the weeks.
  - The line for too many weeks, under option 1 of point C (choice 8): `Name at most 8 different weeks for one list, not 9.` and `一份清单最多写 8 个不同的周，这里写了 9 个。`.
- **B. The line of `shop` in the help** (choice 1). F05's rule writes an optional argument that repeats as `[WEEK...]`, so the usage becomes `shop [WEEK...]` and `shop [周...]` under every option. The two helps of the F05 prototype are Troy's, so their change needs Troy's approval.
  - Option 1, recommended: a new text that says that the command takes several weeks: `  shop [WEEK...]        Make the shopping list of one or more week menus.` and `  shop [周...]          生成一个或多个周菜单的购物清单。`.
  - Option 2: the text stays: `  shop [WEEK...]        Make the shopping list of a week menu.` and `  shop [周...]          生成一个周菜单的购物清单。`.
  - The reason for option 1: the text then says what the usage shows, and the line still fits the columns of the other lines.
  - Under either option, F18's acceptance PR changes the line of `shop` in the two helps of the F05 prototype, and v0.3-S15 follows the prototype.
- **C. How many weeks one list covers** (choice 8). The requirements set no limit, and in the default data folder the save fails from 25 weeks on.
  - Option 1, recommended: at most 8 different weeks. A 9th week gives `Name at most 8 different weeks for one list, not 9.` with exit code 2, before `shop` reads a file. The name of the file has at most 74 characters. The F18 row of the requirements says "one or more weeks", so the Product Manager adds the limit to that row in a `[docs]` PR, which Troy approves, before the F18 test plan.
  - Option 2: no limit. From 25 weeks in the default data folder, and from 28 weeks in every folder, the save fails after `shop` read every file. `shop` writes the failure lines of F13 with the system's reason and exits with 1. The requirements stay as they are.
  - Option 3: another limit, such as 12, with the line and the exit code of option 1. The name of the file then has at most 110 characters. The requirements change as under option 1.
  - The reason for option 1: 8 weeks is far more than one shopping trip needs, and the message says what to change, where the reason of the system does not.
- **D. The dates of several weeks** (choice 4). The prototype shows two weeks next to each other with one range. No prototype shows weeks with a gap between them.
  - Option 1, recommended: one range for each run of weeks that follow each other, joined with `and` and `和`: `16 to 29 November 2026` for 2026-W47 and 2026-W48, and `16 to 22 November 2026 and 30 November to 6 December 2026` for 2026-W47 and 2026-W49.
  - Option 2: one range from the first Monday to the last Sunday, such as `16 November to 6 December 2026` for 2026-W47 and 2026-W49. It reads as if 2026-W48 were in the list.
  - Option 3: the range of each week, joined with `and`, such as `16 to 22 November 2026 and 23 to 29 November 2026` for 2026-W47 and 2026-W48. The prototype's heading and file change through the requirement change flow, before the F18 test plan.
  - The reason for option 1: it keeps the prototype's line for two weeks, and still shows each gap.
  - Under option 1, the Test Manager writes the headings of v0.3-S11, v0.3-S13, and v0.3-S14 with one range for weeks next to each other, as the list above gives them.
- **E. The architecture of a list of several weeks** (choices 3, 5, and 6). The architecture describes the list of one week in six places, and section 6 gives F13's `shop` the case of a file that it could not write, named by its full path. F18 makes one list and one file of one or more weeks. Troy approves a change of the architecture, so the change is a point that Troy decides. The recommendation is to accept it. The seven places will say:
  - Section 1, the rule "Your files stay as you wrote them": `shop` replaces only the file of its weeks in `shopping/`, in place of "its own week's file".
  - Section 3, the row of `shopping`: it builds the shopping list from one or more week menus, their recipes, the catalog, and the pantry.
  - 5.1: the row of `shopping/<week>.md` becomes `shopping/<weeks>.md`, the Markdown checklist of one or more weeks. The note under the table says that `<weeks>` is the weeks in time order joined with `+`, such as `2026-W47+2026-W48`, so one week keeps `shopping/2026-W47.md`.
  - 5.2, the row of `ShoppingList`: its weeks in time order, the first of them as the week, the number of meals and of dishes of all of them, the lines grouped by category in catalog order, and the pantry ingredients that the menus use. The row of `DataFolder` stays: it is still the only place that knows the file names.
  - 5.3: a `ShoppingList` comes from one or more `WeekMenu` values, the recipes of their dishes, the `Catalog`, and the `Pantry`.
  - Section 6, the rule on how a message names a file: the sentence "F13's `shop` may also name a file that it could not write by its full path" becomes "`shop` may also name a file that it could not write, the list file of its weeks, by its full path". So the case also covers the list file of several weeks, which F13 never writes, and the first line of a failed save names that file by its full path, as for one week (choice 6, 2.2 step 13). This widens the case that ADR-0009 gave F13's `shop` and that ADR-0010 kept. Section 5 of both asks a later write for its own change to architecture 6, and this is that change. The example "such as a week's shopping list", for a file that `datafile` replaces, stays, because the list of one week is still such a file.
  - Section 8, the rule "Reading only what is needed": `show`, `menu show`, and `shop` parse the settings, the catalog, the pantry when they need it, the menu or, for `shop`, the menus of its weeks, and only the recipes that they name.
  - The reason: the F18 row of the requirements, which Troy approved, asks for one list and one file of several weeks, and the change only widens these seven places from one week to one or more. Of the error rules, only this one case of section 6 widens, from the list file of one week to the list file of the weeks of `shop`, and a failed save keeps the three lines of F13. No module or dependency arrow is added, and no data file changes apart from the name of the list file, which stays the same for one week.
  - After Troy approves this design, the Architect records the change in the architecture and a new ADR, in a `[docs]` PR before the F18 mock PR, which Troy approves, as for point D of the F14 design.

No later feature builds on F18, which is the last feature of the order.

troy-mode's flow has one mock PR and one implementation PR. The argument that repeats changes the help and what `cli` does with a second week. So seven tests of F13, F14, F15, and F16 change (section 3). The Developer never edits a test (R08), and every test of an accepted feature must pass (R10). So a test-fix PR before the F18 mock PR changes them, so that each holds with and without the new line of `shop`, as F14's test-fix PR did. F13-T22 expects `TOO_MANY_ARGUMENTS` for `shop 2026-W47 2026-W48`, which cannot hold after the mock. So that PR takes that case out of F13-T22, or the Test Manager finds a form of it that holds both ways, and F18's tests check two weeks. The test plan names the seven tests and the PR that changes them.

The mock (PR 3) changes `SHOP_COMMAND` in `src/recipe_menu/commands/shop/__init__.py` to the argument of choice 1. It adds `TOO_MANY_WEEKS` and the new text of `SHOP_HELP` to `src/recipe_menu/commands/shop/messages.py`. The other messages and `run` stay as F13 built them, so `run` still takes only the first value. It adds the field `weeks` with its default to `ShoppingList` in `src/recipe_menu/shopping/_model.py`, without the checks of 3.1 and without filling in the first week. It adds `build_weeks_shopping_list` to `src/recipe_menu/shopping/_build.py` and `src/recipe_menu/shopping/__init__.py`, and `weeks_date_range` to `src/recipe_menu/menus/_week.py` and `src/recipe_menu/menus/__init__.py`. Both raise `NotImplementedError`. It adds the parameter `*more` to `DataFolder.shopping_file` in `src/recipe_menu/datafile/_folder.py`, which the mock ignores. So a new test fails against the mock (R09) when it checks the output or the file of two or more weeks, the name of that file, what `shopping_file` gives or raises for two or more names, `TOO_MANY_WEEKS` with exit code 2, `NO_MENU` for a week that is not the first value, `NO_DISHES` for several weeks, the field `weeks` of a list or its checks, or what the two new functions give or raise. These tests pass against the mock and break R09: a test that checks only the fields of `SHOP_COMMAND`, the help, a message, or exit code 0. So does a test of `shop` with one week, which works as in F13, and a test that checks only that `shop` changes no file or that `shopping\` stays empty. So does a test that checks only that `ShoppingList` and `shopping_file` keep their results for one week. Each such test must also check something that the mock gets wrong, such as the output or the file of several weeks. The mock changes 8 files, more than R03's 5, in about 120 lines by estimate, so its description gives a soft-limit reason. The reason is that the tests reach `shopping`, `menus`, and `datafile` both directly and through `shop`, so the four modules come in one stage, as in the mocks of F13 and F14.

The implementation (PR 5) holds `run` with the weeks, the reads, and the output in the internal files of `shop`, `_run.py`, `_read.py`, and `_output.py`, and the messages of 2.2 in `messages.py`. It also holds the checks of `ShoppingList.weeks`, `build_weeks_shopping_list`, `weeks_date_range`, and the joined names of `shopping_file` with the check of their order. `build_shopping_list` calls `build_weeks_shopping_list` with its one menu, so F12's rules stay in one place. By estimate, it changes 8 files in about 350 lines, more than R03's 5 files, so its description gives a soft-limit reason too: the tests of `shop` with several weeks need all these parts at once. The Developer runs troy-check early.

### 2.1 `SHOP_COMMAND`

- Module: shop
- Purpose: The description of the `shop` command. `cli` reads it to parse the command line, write the help, check the data folder and the settings, and run the command (F05 design 2.5 and 2.9). F18 changes its argument and its help line. Its `run` makes the list of 2.2 for one or more weeks and saves it.

Signature:

```python
SHOP_COMMAND: Final[Command]

# Its fields, as F05 design 2.5 defines them:
#   words = ("shop",)
#   help_line = SHOP_HELP
#   run: Callable[[Context, Arguments], int]
#   argument = Argument(WEEK_ARGUMENT, required=False, repeats=True)
#   options = ()
#   folder = FolderUse.READ
```

Parameters:

| Name | Type | Meaning | Constraints |
| --- | --- | --- | --- |
| `words` | A tuple of `str` | `("shop",)`, as in F13. | None |
| `help_line` | `Message` | `SHOP_HELP`: "Make the shopping list of one or more week menus." and "生成一个或多个周菜单的购物清单。" (point B). | No placeholders. |
| `run` | A callable that takes a `Context` and the `Arguments` and gives an `int` | Turns each argument into a week, reads the files of choice 3, builds one list, saves it through `replace_file`, and writes the output of 2.2. | Gives 0 or 1. Raises `UsageError` for a value that is not a week and for more than 8 different weeks, before it touches the disk or writes any output. Raises nothing for bad data or for a failure on the disk. |
| `argument` | `Argument` | `Argument(WEEK_ARGUMENT, required=False, repeats=True)`, which is optional and repeats. `WEEK_ARGUMENT` stays `WEEK` and `周`. | So `cli` passes no value or any number of values (F05 design 2.5). |
| `options` | A tuple of `str` | `()`. `shop` has no option of its own. | None |
| `folder` | `FolderUse` | `FolderUse.READ`: `cli` stops `shop` when the data folder is missing or the settings have an error (F05 design 2.5). | None |
| `context` | `Context` | What `run` gets from `cli` (F05 design 2.4). | `run` uses `context.lang`, `context.folder`, `context.settings` for `read_week_menu`, `context.out`, `context.err`, and `context.today`. |
| `arguments` | `Arguments` | What the command line gives `shop` (F05 design 2.6). | `arguments.values` is `()` or holds one or more values in the order of the line, such as `("this", "next")`. It has no options. |

- Return value: `SHOP_COMMAND`, a `Command`.
  - `SHOP_COMMAND.usage` is `shop [WEEK...]` in English and `shop [周...]` in Chinese, so the help shows them.
  - `SHOP_COMMAND.run(context, arguments)` takes the steps of 2.2, writes its lines in `context.lang`, and gives 0 or 1.

After F18, the help lists these commands and options, with the second column after 24 columns (choice 1). Only the line of `shop` differs from the helps of the F05 prototype. In English:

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
  shop [WEEK...]        Make the shopping list of one or more week menus.

Options:
  --lang en|zh          The language of the output. Default: the settings, else English.
  --data FOLDER         The data folder. Default: RECIPE_MENU_DATA, else ~/recipe-menu.
  --version             Show the version.
  --help                Show this help.

WEEK is an ISO week such as 2026-W47, "this", or "next". Default: this.
```

In Chinese:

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
  shop [周...]          生成一个或多个周菜单的购物清单。

选项：
  --lang en|zh          输出语言。默认：设置里的语言，否则英文。
  --data 文件夹         数据文件夹。默认：RECIPE_MENU_DATA，否则 ~/recipe-menu。
  --version             显示版本。
  --help                显示这份帮助。

“周”是 ISO 周，比如 2026-W47，也可以是 this（本周）或 next（下周）。默认：本周。
```

Errors:

`run` turns the arguments into weeks before it touches the disk.

| Error | When |
| --- | --- |
| `UsageError(NOT_A_WEEK, None, week=value)` | `week_from_argument` gives `None` for a value of `WEEK`. The first such value of the line is named (choice 2). |
| `UsageError(TOO_MANY_WEEKS, None, limit=8, number=n)` | The values give `n` different weeks, and `n` is more than 8 (choices 2 and 8). |

- Side effects: Those of 2.2. `run` reads the catalog, the pantry, two listings, the menu file of each week, and the recipes that the menus name through the readers of F03, F04, and F06, saves the list through `replace_file`, and writes to `context.out` or `context.err`.
- Performance target: None. PT01 times `recipe-menu shop` (2.2) from start to exit, which runs this `run`.

Example:

In this example, `folder` is a `DataFolder` on a fresh copy of the example data folder `tests/data/example/`, and `home` is an empty temporary folder outside it ([architecture 10](../../architecture.md#10-test-setup)). Today is Tuesday 17 November 2026, in 2026-W47, as in the F18 prototype. The help comes from `COMMANDS`, which holds the eleven commands of the help. The two calls that raise touch no file and write no line to either stream.

```python
import io
from datetime import date

from recipe_menu.app import Argument, Arguments, Context, FolderUse
from recipe_menu.cli import main
from recipe_menu.commands.shop import SHOP_COMMAND
from recipe_menu.lang import BiText, Lang
from recipe_menu.settings import Settings
from recipe_menu.text import Message

assert SHOP_COMMAND.words == ("shop",)
assert SHOP_COMMAND.usage == BiText("shop [WEEK...]", "shop [周...]")
assert SHOP_COMMAND.help_line.render(Lang.EN) == "Make the shopping list of one or more week menus."
assert SHOP_COMMAND.help_line.render(Lang.ZH) == "生成一个或多个周菜单的购物清单。"
assert SHOP_COMMAND.argument == Argument(Message("WEEK", "周"), required=False, repeats=True)
assert SHOP_COMMAND.options == ()
assert SHOP_COMMAND.folder is FolderUse.READ


def help_lines(*argv: str) -> list[str]:
    out = io.StringIO()
    code = main(
        list(argv),
        environ={},
        home=home,
        today=date(2026, 11, 17),
        stdout=out,
        stderr=io.StringIO(),
    )
    assert code == 0
    return out.getvalue().splitlines()


english = help_lines("--help")
assert len(english) == 24
assert english[14:16] == [
    "  menu suggest [WEEK]   Fill the empty meals of a week menu.",
    "  shop [WEEK...]        Make the shopping list of one or more week menus.",
]
chinese = help_lines("--help", "--lang", "zh")
assert chinese[14:16] == [
    "  menu suggest [周]     给一个周菜单的空餐填上菜。",
    "  shop [周...]          生成一个或多个周菜单的购物清单。",
]

out, err = io.StringIO(), io.StringIO()
context = Context(Lang.EN, folder, Settings(), out, err, date(2026, 11, 17))
nine = tuple(f"2026-W{week}" for week in range(40, 49))
SHOP_COMMAND.run(context, Arguments(("this", "2026-W99")))  # raises UsageError
SHOP_COMMAND.run(context, Arguments(nine))  # raises UsageError
```

### 2.2 `recipe-menu shop`

- Module: shop
- Purpose: The command that prints one shopping list of the menus of one or more weeks in the chosen language, and saves it as one Markdown checklist named after the weeks, such as `shopping/2026-W47+2026-W48.md` ([requirements 3](../../requirements.md#3-how-users-interact-with-it) and [4](../../requirements.md#4-features)). The F18 prototype shows it for two weeks, and the F13 prototype for one week.

Signature:

```text
recipe-menu shop [WEEK...] [--lang en|zh] [--data FOLDER]
```

Parameters:

| Name | Type | Meaning | Constraints |
| --- | --- | --- | --- |
| `WEEK...` | Texts | The weeks of the menus, each an ISO week such as `2026-W47`, `this`, or `next`, in any order. | Optional. Without one, this week. A week named twice counts once. At most 8 different weeks (choice 8). Any other text is a usage error (choice 2). |
| `--lang` | `en` or `zh` | The language of the output, of the saved file, and of every message. | As F05 design 2.10 gives it. Without the option, the language of the settings, else English. |
| `--data` | A folder | The data folder. | As F05 design 2.10 gives it. Without the option, `RECIPE_MENU_DATA`, else `~/recipe-menu`. |
| `--help` | A flag | Shows the help (2.1) and does not run `shop`. | None |

`shop` takes these steps, in order. Steps 1 and 2 read no file. Each step that reads a file uses what the earlier steps gave, and each one that finds an error stops the command (choice 3).

1. For each value of `WEEK`, in the order of the line, `week_from_argument(value, context.today)` gives its week. A line with no value gives `week_from_argument(None, context.today)`, this week. For the first result of `None`, `shop` raises `UsageError(NOT_A_WEEK, None, week=value)` (choice 2).
2. `weeks` is the different weeks of step 1, sorted: `tuple(sorted(set(found)))`. When it holds more than 8 weeks, `shop` raises `UsageError(TOO_MANY_WEEKS, None, limit=8, number=len(weeks))` (choice 8).
3. `read_catalog(context.folder)` gives `catalog` and its problems (F03 design 2.8). With an error among the problems, `shop` gives `stop_at_error(context, error)` for the first one.
4. `read_pantry(context.folder, catalog)` gives `pantry` and its problems (F03 design 2.9). With an error among the problems, `shop` stops at the first one with `stop_at_error`.
5. `list_recipe_ids(context.folder)` gives `ids` and their problems (F04 design 2.5). With an error among the problems, `shop` stops at the first one with `stop_at_error`.
6. `list_menu_weeks(context.folder)` gives the weeks that have a menu file, and their problems (F06 design 2.8). With an error among the problems, `shop` stops at the first one with `stop_at_error`.
7. For the first week of `weeks` that step 6 does not give, `shop` writes `NO_MENU` with `week=str(week)` to the error stream and gives 1 (F11 design 3.1). So only the earliest such week is named.
8. For each week of `weeks`, in order, `read_week_menu(context.folder, week, context.settings, frozenset(ids))` gives its menu and its problems (F06 design 2.9). With an error among the problems, `shop` stops at the first one with `stop_at_error`.
9. For each recipe ID that a dish of the menus names, once, in the order of the first dish that names it, `read_recipe(context.folder, catalog, recipe_id)` gives the recipe and its problems (F04 design 2.6). With an error among the problems, `shop` stops at the first one with `stop_at_error`.
10. `build_weeks_shopping_list(menus, recipes, catalog, pantry)` gives `shopping` (3.2). `menus` holds the menus of step 8 in the order of `weeks`, and `recipes` maps each ID of step 9 to its recipe.
11. When `shopping.dish_count` is 0, `shop` writes `NO_DISHES.pick(len(weeks))` with `weeks` to the output stream and gives 0 (choice 7).
12. It builds the text of the file and calls `replace_file(context.folder, path, text)` once, with `path = context.folder.shopping_file(*(str(week) for week in weeks))` (3.4).
13. For `CREATED`, it writes the output to the output stream and gives 0. For `FAILED`, it writes the three lines of a failure to the error stream and gives 1 (F13 design, choice 6). The first line names the list file of the weeks by its full path (point E).

The warnings of steps 3 to 6, 8, and 9 change nothing (choice 3).

- Return value: The exit code, with the output on its stream:

| Exit code | When | Stream |
| --- | --- | --- |
| 0 | `replace_file` gave `CREATED`. | The output stream: the list, the pantry line when there is one, and `SAVED`. |
| 0 | No menu of the weeks has a dish. | The output stream: `NO_DISHES`. No file is written. |
| 1 | A week has no menu file. | The error stream: `NO_MENU` for the earliest such week. Nothing goes to the output stream. |
| 1 | A file has an error. | The error stream: the three lines of `stop_at_error`. Nothing goes to the output stream. |
| 1 | `replace_file` gave `FAILED`. | The error stream: the three lines of a failure. Nothing goes to the output stream. |
| 2 | A value of `WEEK` is not a week. | The error stream: `NOT_A_WEEK`, which `cli` writes, with no hint. Nothing goes to the output stream. |
| 2 | The values name more than 8 different weeks. | The error stream: `TOO_MANY_WEEKS`, which `cli` writes, with no hint. Nothing goes to the output stream. |

The output of a saved list, the text of the file, and the lines of a failure have the blocks of F13 design 2.2, in the same order and with the same lines. Only the values of the placeholders change, as the table below gives them. So the heading and the title name all the weeks, and the dates and the counts cover all of them.

The messages of `shop` are these. `MEAL_COUNT`, `DISH_COUNT`, and `NO_DISHES` are `Plural` values (F02 design 2.4). Their form "for more" is the form for every number other than 1. `shop` also uses `NO_MENU` of `menus` (F11 design 3.1), and the problems that the readers and `replace_file` give.

| Name | English | Chinese | Change in F18 |
| --- | --- | --- | --- |
| `SHOP_HELP` | `Make the shopping list of one or more week menus.` | `生成一个或多个周菜单的购物清单。` | New text (point B). |
| `WEEK_ARGUMENT` | `WEEK` | `周` | None |
| `LIST_HEADING` | `Shopping list for {weeks}, {dates}: {meals}, {dishes}` | `{weeks} 购物清单，{dates}：{meals}，{dishes}` | `weeks` in place of `week`. |
| `MEAL_COUNT`, for one | `{count} meal` | `{count} 餐` | None |
| `MEAL_COUNT`, for more | `{count} meals` | `{count} 餐` | None |
| `DISH_COUNT`, for one | `{count} dish` | `{count} 道菜` | None |
| `DISH_COUNT`, for more | `{count} dishes` | `{count} 道菜` | None |
| `NOTHING_TO_BUY` | `There is nothing to buy.` | `没有要买的东西。` | None |
| `PANTRY_LINE` | `Not on the list, because they are in the pantry: {items}` | `常备，不用买：{items}` | None |
| `SAVED` | `Saved {file}` | `已保存 {file}` | None |
| `NO_DISHES`, for one | `The menu for {weeks} has no dishes, so there is nothing to buy. No file was saved.` | `{weeks} 的菜单没有菜，所以没有要买的东西。没有保存文件。` | A `Plural`, with `weeks` in place of `week`. |
| `NO_DISHES`, for more | `The menus for {weeks} have no dishes, so there is nothing to buy. No file was saved.` | `{weeks} 的菜单没有菜，所以没有要买的东西。没有保存文件。` | New form (point A). |
| `FILE_TITLE` | `Shopping list for {weeks}` | `{weeks} 购物清单` | `weeks` in place of `week`. |
| `FILE_DATES` | `{dates}: {meals}, {dishes}.` | `{dates}：{meals}，{dishes}。` | None |
| `NO_FILE_SAVED` | `No file was saved.` | `没有保存文件。` | None |
| `LEFT_BEHIND` | `No file was saved, but shop could not remove {file}. Delete it.` | `没有保存文件，但 shop 没能删除 {file}。请删除它。` | None |
| `TOO_MANY_WEEKS` | `Name at most {limit} different weeks for one list, not {number}.` | `一份清单最多写 {limit} 个不同的周，这里写了 {number} 个。` | New (points A and C). |

The values of the placeholders are these:

| Placeholder | Value |
| --- | --- |
| `weeks` | `and_list(str(week) for week in weeks)` (F02 design 2.6), a `BiText`: `2026-W47 and 2026-W48` and `2026-W47 和 2026-W48`. One week gives `str(week)`, such as `2026-W47`. |
| `dates` | `weeks_date_range(weeks)` (3.3), a `BiText`: `16 to 29 November 2026` and `2026年11月16日至29日`. One week gives `week.date_range`. |
| `meals` | `MEAL_COUNT.pick(n).to_bitext(count=n)`, with `n` set to `shopping.meal_count`, the meals of all the weeks. |
| `dishes` | `DISH_COUNT.pick(n).to_bitext(count=n)`, with `n` set to `shopping.dish_count`, the dishes of all the weeks. |
| `count` | The number of `MEAL_COUNT` and `DISH_COUNT`. `NO_DISHES` is picked by `len(weeks)` and has no placeholder `count`. |
| `items` | `comma_list(ingredient.name for ingredient in shopping.pantry_used)`, as in F13. |
| `file` | A full path, as in F13. In `SAVED`, `str(path)`, the list file of the weeks. |
| `limit` | 8, the most different weeks of one list (choice 8). |
| `number` | `len(weeks)`, the number of different weeks that the values give. |

With these messages, the lines of the F18 prototype follow in both languages, such as `Shopping list for 2026-W47 and 2026-W48, 16 to 29 November 2026: 6 meals, 14 dishes`, `2026-W47 和 2026-W48 购物清单，2026年11月16日至29日：6 餐，14 道菜`, `# 2026-W47 和 2026-W48 购物清单`, and `已保存 C:\Users\Troy\recipe-menu\shopping\2026-W47+2026-W48.md`.

Errors:

`cli` reports the mistakes on the command line, a missing data folder, and an error in the settings before it runs `shop` (F05 design 2.10).

| Error | When |
| --- | --- |
| Exit code 2, with `NOT_A_WEEK` and no hint: `"2026-W99" is not a week. Write an ISO week such as 2026-W47, "this", or "next".` | A value of `WEEK` is not a week. The first such value is named (step 1). |
| Exit code 2, with `TOO_MANY_WEEKS` and no hint: `Name at most 8 different weeks for one list, not 9.` | The values name more than 8 different weeks (step 2). |
| Exit code 1, with `NO_MENU` on the error stream: `There is no menu for 2026-W49. Run "recipe-menu menu new 2026-W49" to create it.` | The listing of `menus/` holds no file for a week. The earliest such week is named (step 7). |
| Exit code 1, with the three lines of `stop_at_error` on the error stream, such as `menus\2026-W48.toml, Thursday dinner`, `  Unknown recipe "tomato-eggs".`, and `RUN_CHECK` | The catalog, the pantry, the listing of `recipes/`, the listing of `menus/`, the menu file of a week, or a recipe file that a menu names has an error (steps 3 to 6, 8, and 9). |
| Exit code 1, with the three lines of a failure on the error stream | `replace_file` gave `FAILED`, as in F13 (F13 design, choice 6). The old file keeps its bytes. |
| Exit code 1, with `NO_DATA_FOLDER` and `RUN_INIT`, or with the first error of the settings and `RUN_CHECK`, on the error stream | The data folder is not a folder, or the settings have an error. `cli` checks both in step 9 of F05 design 2.10, because `shop` has `FolderUse.READ`. |
| Exit code 2, with `UNKNOWN_OPTION` in its form for no options and then `RUN_HELP_FOR_OPTIONS`, such as `"shop" has no option "--tag". It has no options of its own.` | An option other than the four global options. |
| Exit code 2, with the errors of `--lang` and `--data` of F05 design 2.10 | A global option breaks its rule. |
| Exit code 130 | Ctrl+C. `replace_file` removes the temporary file, and `cli` writes nothing more (F13 design, choice 6). |

- Side effects: `cli` looks at the data folder and reads `settings.toml` (F05 design 2.10). `shop` then reads `catalog.toml` and `pantry.toml` once, lists `recipes/` once, lists `menus/` once, reads the menu file of each week once, and reads each recipe file that a dish of those menus names once, all through the readers of F03, F04, and F06. After a wrong week or too many weeks, it reads no file. After an error or a week with no menu, it reads nothing more. When a menu of the weeks has a dish, it calls `replace_file` once, which may create `shopping/`, writes and removes the temporary file, and creates or replaces the list file of the weeks. It writes no other file, so the file of each single week, and of every other set of weeks, keeps its bytes and its modification time (v0.3-S16). It writes to the output stream or the error stream.
- Performance target: PT01

Example:

In this example, `folder` is a `DataFolder` on a fresh copy of the example data folder `tests/data/example/`, and `home` is an empty temporary folder outside it. Today is Tuesday 17 November 2026, in 2026-W47, as in the F18 prototype. `write_menu` first writes the 2026-W48 menu of the F18 prototype. The first runs give the outputs of the F18 prototype "In English" and "In Chinese", and the prototype's file. The next runs give one week named twice, weeks with a gap, three weeks, an empty week among others, and weeks that are all empty. The last runs give the errors, which save nothing. `row` writes one line of a group, whose names are 13 columns wide (F13 design, choice 4). Every character of the English list takes one column, so `str` padding gives the same lines as `format_table`. `one_week` holds the groups of the F13 prototype "In English", and `two_weeks` those of the F18 prototype "In English".

```python
import io
import json
from datetime import date

from recipe_menu.cli import main

DAYS = ("monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday")
PANTRY = "Cooking oil, Salt, Sugar, Soy sauce, Sichuan pepper"


def run(*argv: str) -> tuple[int, list[str], list[str]]:
    out, err = io.StringIO(), io.StringIO()
    code = main(
        [*argv, "--data", str(folder.root)],
        environ={},
        home=home,
        today=date(2026, 11, 17),
        stdout=out,
        stderr=err,
    )
    return code, out.getvalue().splitlines(), err.getvalue().splitlines()


def write_menu(week: str, dinners: dict[str, list[str]]) -> None:
    lines = [f'week = "{week}"']
    for day in DAYS:
        lines += ["", f"[{day}]", "lunch = []", f"dinner = {json.dumps(dinners.get(day, []))}"]
    folder.menu_file(week).write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")


def row(name: str, amount: str) -> str:
    return f"  {name:13}   {amount}"


def listed(heading: str, groups: list[str], *weeks: str) -> list[str]:
    return [
        heading,
        "",
        *groups,
        "",
        f"Not on the list, because they are in the pantry: {PANTRY}",
        "",
        f"Saved {folder.shopping_file(*weeks)}",
    ]


write_menu(
    "2026-W48",
    {"monday": ["red-braised-pork", "choy-sum", "rice"], "thursday": ["tomato-egg", "rice"]},
)
one_week = [
    "Vegetables and fruit",
    row("Tomato", "600 g"),
    row("Choy sum", "1.5 kg"),
    row("Scallion", "5 stalks"),
    row("Ginger", "6 slices"),
    row("Garlic", "11 cloves"),
    "Meat and seafood",
    row("Minced pork", "100 g"),
    row("Chicken wings", "1 kg"),
    "Eggs, dairy, and tofu",
    row("Egg", "5 pieces"),
    row("Tofu", "1 block"),
    "Rice, flour, and oil",
    row("Rice", "640 g"),
    row("Noodles", "200 g"),
    "Seasonings",
    row("Doubanjiang", "15 ml"),
    row("White pepper", "to taste"),
    "Other",
    row("Cola", "2 cans"),
]
two_weeks = [
    "Vegetables and fruit",
    row("Tomato", "900 g"),
    row("Choy sum", "2 kg"),
    row("Scallion", "8 stalks"),
    row("Ginger", "9 slices"),
    row("Garlic", "14 cloves"),
    "Meat and seafood",
    row("Pork belly", "500 g"),
    row("Minced pork", "100 g"),
    row("Chicken wings", "1 kg"),
    "Eggs, dairy, and tofu",
    row("Egg", "8 pieces"),
    row("Tofu", "1 block"),
    "Rice, flour, and oil",
    row("Rice", "960 g"),
    row("Noodles", "200 g"),
    "Seasonings",
    row("Rock sugar", "30 g"),
    row("Doubanjiang", "15 ml"),
    row("White pepper", "to taste"),
    "Other",
    row("Cola", "2 cans"),
]

# The F18 prototype, in English and then in Chinese.
heading = "Shopping list for 2026-W47 and 2026-W48, 16 to 29 November 2026: 6 meals, 14 dishes"
assert run("shop", "this", "next") == (0, listed(heading, two_weeks, "2026-W47", "2026-W48"), [])
code, out, err = run("shop", "next", "this", "2026-W47", "--lang", "zh")
file = folder.shopping_file("2026-W47", "2026-W48")
assert (code, err) == (0, [])
assert out[0] == "2026-W47 和 2026-W48 购物清单，2026年11月16日至29日：6 餐，14 道菜"
assert out[-1] == f"已保存 {file}"
text = file.read_bytes().decode("utf-8")
assert text.splitlines()[:3] == [
    "# 2026-W47 和 2026-W48 购物清单",
    "",
    "2026年11月16日至29日：6 餐，14 道菜。",
]
assert text.endswith("- [ ] 可乐 2 罐\n\n常备，不用买：食用油、盐、糖、生抽、花椒\n")
assert "\r" not in text

# One week named twice is the list of F13 for that week.
code, out, err = run("shop", "2026-W48", "2026-W48")
assert (code, err) == (0, [])
assert out[0] == "Shopping list for 2026-W48, 23 to 29 November 2026: 2 meals, 5 dishes"
assert out[-1] == f"Saved {folder.shopping_file('2026-W48')}"

# Weeks with a gap, and three weeks.
write_menu("2026-W49", {"wednesday": ["tomato-egg"]})
gap = list(one_week)
gap[1] = row("Tomato", "900 g")
gap[3] = row("Scallion", "6 stalks")
gap[10] = row("Egg", "8 pieces")
heading = (
    "Shopping list for 2026-W47 and 2026-W49, "
    "16 to 22 November 2026 and 30 November to 6 December 2026: 5 meals, 10 dishes"
)
assert run("shop", "2026-W49", "2026-W47") == (0, listed(heading, gap, "2026-W47", "2026-W49"), [])
three = list(two_weeks)
three[1] = row("Tomato", "1.2 kg")
three[3] = row("Scallion", "9 stalks")
three[11] = row("Egg", "11 pieces")
heading = (
    "Shopping list for 2026-W47, 2026-W48, and 2026-W49, "
    "16 November to 6 December 2026: 7 meals, 15 dishes"
)
weeks = ("2026-W47", "2026-W48", "2026-W49")
assert run("shop", "2026-W49", "2026-W48", "2026-W47") == (0, listed(heading, three, *weeks), [])

# An empty week among others, and weeks that are all empty.
write_menu("2026-W46", {})
heading = "Shopping list for 2026-W46 and 2026-W47, 9 to 22 November 2026: 4 meals, 9 dishes"
expected = listed(heading, one_week, "2026-W46", "2026-W47")
assert run("shop", "2026-W46", "2026-W47") == (0, expected, [])
write_menu("2026-W50", {})
nothing = "The menus for 2026-W46 and 2026-W50 have no dishes, so there is nothing to buy. No file was saved."
assert run("shop", "2026-W50", "2026-W46") == (0, [nothing], [])

# Errors, which save nothing.
no_menu = 'There is no menu for 2026-W51. Run "recipe-menu menu new 2026-W51" to create it.'
assert run("shop", "2026-W53", "2026-W47", "2026-W51") == (1, [], [no_menu])
not_a_week = '"2026-W99" is not a week. Write an ISO week such as 2026-W47, "this", or "next".'
assert run("shop", "2026-W47", "2026-W99") == (2, [], [not_a_week])
nine = [f"2026-W{week}" for week in range(40, 49)]
assert run("shop", *nine) == (2, [], ["Name at most 8 different weeks for one list, not 9."])
no_menu = 'There is no menu for 2026-W40. Run "recipe-menu menu new 2026-W40" to create it.'
assert run("shop", *nine[:8], "2026-W47") == (1, [], [no_menu])
assert sorted(path.name for path in folder.shopping.iterdir()) == [
    "2026-W46+2026-W47.md",
    "2026-W47+2026-W48+2026-W49.md",
    "2026-W47+2026-W48.md",
    "2026-W47+2026-W49.md",
    "2026-W48.md",
]
```

## 3. Changes to existing interfaces

F18 changes the two interfaces of `shop` that F13 built, `SHOP_COMMAND` and `recipe-menu shop` (2.1 and 2.2), and adds to three implemented modules what one list of several weeks needs. The F18 row of requirements 4 asks for all of it. That row came with the requirements change that added v0.3, which Troy approved on 2026-12-09 as version 4.0 of the requirements (commit 9c39723, `[docs] Change the requirements: add v0.3 with F17 and F18`). So no other `[docs]` PR approves these changes of interfaces, and the words of the architecture change in their own `[docs]` PR (point E). The Architect reviews the interfaces in this design, as it reviewed F13's `replace_file` and F14's additions. No call that F01 to F17 make breaks: the new field has a default, the new parameter takes any number of names, none included, and the two new functions add names.

1. `shopping`: `ShoppingList` gets the field `weeks` (3.1), and `build_weeks_shopping_list` is new (3.2). Two lists are now equal when their six fields are equal. `build_shopping_list` keeps its signature, its result, and its errors, and calls `build_weeks_shopping_list` (choice 5).
2. `menus`: `weeks_date_range` is new (3.3). `IsoWeek.date_range` stays as it is.
3. `datafile`: `DataFolder.shopping_file` takes more names (3.4). One name gives the same path as before. Names that do not strictly increase as text raise `ValueError`.
4. `shop`: `SHOP_COMMAND` gets an argument that repeats and a new `SHOP_HELP`, and `run` takes the steps of 2.2 (choices 1 to 8).

These tests of accepted features change, in the test-fix PR before the F18 mock PR (section 2):

- F13-T01, in `tests/test_f13_command.py`, checks the fields of `SHOP_COMMAND`: the usage `shop [WEEK]` and `shop [周]`, the texts of `SHOP_HELP`, and `Argument(Message("WEEK", "周"), required=False)`. It also compares the real help with the helps of the F05 prototype in `tests/f05_texts.py`, and looks for its line of `shop`. With the mock, the usage, the text, and the argument change.
- F13-T22, in `tests/test_f13_cli.py`, expects `shop 2026-W47 2026-W48` to give `Unexpected argument "2026-W48". Write "recipe-menu shop [WEEK]".` and exit code 2, in both languages. With the mock, `cli` passes both values to `run`.
- F14-T01, in `tests/test_f14_command.py`, checks the line of `shop` in the real help, and compares the help with `HELP_14` and `HELP_14_ZH` of `tests/f14_texts.py`.
- F15-T01, in `tests/test_f15_command.py`, compares the real help with the help of `tests/f15_blocks.py`.
- F16-T01 in `tests/test_f16_command.py`, F16-T24 in `tests/test_f16_cli.py`, and F16-T27 in `tests/test_f16_integration.py` compare the real help with `HELP_16` of `tests/f16_texts.py`.

These tests stay true. The tests of F05 run their own commands with their own texts, such as F05-T45 and F05-T46. F02-T57 to F02-T66 copy the tables of the prototypes and read no file. F07-T17, F08-T14, F09-T01, F10-T01, and F11-T01 check the lines of other commands in the real help, and that their text starts at the column of the text of `--lang en|zh`, which stays after 24 columns. F13-T27 compares `shop --help` with `--help`, which change together. The tests of F12 build `ShoppingList` with five fields and compare the lists of `build_shopping_list`, which keep their equality (3.1). F03-T01 to F03-T04 call `shopping_file` with one name (3.4). The tests of F06 check `date_range`, which stays. The other tests of F13 run `shop` with one week (choice 9). No test checks `__all__` of `menus` or of `shopping`. Steps 1 to 3 of v0.2-S14 compare the help and the version, so they move to v0.3-S15, as the v0.3 test plan says, and v0.2-S14 keeps its steps 4 to 6.

These documents change outside this design:

- Architecture 1, 3, 5.1, 5.2, 5.3, and 8 describe the list of one week, and architecture 6 gives a case to F13's `shop`, which saves only that list. `shop` replaces "its own week's file". `shopping` builds the list "from a week menu". `shopping/<week>.md` is "the Markdown checklist of one week". `ShoppingList` holds "the week". "A `ShoppingList` comes from one `WeekMenu`". Section 6 has "F13's `shop` may also name a file that it could not write by its full path". Section 8 has `shop` parse "the menu". After Troy approves point E, the Architect changes these seven places as point E gives them and records the change in a new ADR, in a `[docs]` PR before the F18 mock PR, which Troy approves. This design does not change them.
- F18's acceptance PR changes the line of `shop` in the two helps of the F05 prototype (point B).
- Under option 1 or 3 of point C, the Product Manager adds the limit to the F18 row of the requirements in a `[docs]` PR before the F18 test plan.

F18 uses these interfaces as their designs give them, and changes none of them:

- F02's `BiText`, `Lang`, `Message`, `Plural`, `and_list`, `comma_list`, `display_width`, and `format_table`.
- F03's `DataFolder` with `menu_file`, `Catalog`, `Pantry`, `Problem`, `read_catalog`, and `read_pantry`, with the change of 3.4.
- F04's `Recipe`, `list_recipe_ids`, and `read_recipe`.
- F05's `Argument`, `Arguments`, `Command`, `Context`, `FolderUse`, `UsageError`, `first_error`, and `stop_at_error` in `app`, `Settings` in `settings`, and `COMMANDS` in `cli`.
- F06's `IsoWeek` with `date_range`, `WeekMenu`, `NOT_A_WEEK`, `list_menu_weeks`, `read_week_menu`, and `week_from_argument`.
- F11's `NO_MENU` in `menus`, and `FileOutcome` and `FileCreation` in `datafile`.
- F12's `ShoppingLine`, `ShoppingGroup`, and `build_shopping_list`, with the change of 3.1.
- F13's `replace_file` in `datafile`.

### 3.1 `ShoppingList.weeks`

- Module: shopping
- Purpose: The weeks of a list, so that a list of several weeks says which weeks it covers. `build_weeks_shopping_list` fills it (3.2), and `shop` names the weeks and their dates from it (choice 4). A list of one week, as `build_shopping_list` and every call of F12 and F13 make it, holds that week alone.

Signature:

```python
@dataclass(frozen=True, slots=True)
class ShoppingList:
    week: IsoWeek
    meal_count: int
    dish_count: int
    groups: tuple[ShoppingGroup, ...]
    pantry_used: tuple[Ingredient, ...]
    weeks: tuple[IsoWeek, ...] = ()
```

Parameters:

| Name | Type | Meaning | Constraints |
| --- | --- | --- | --- |
| `week` | `IsoWeek` | The first week of the list. | As in F12 design 2.4. |
| `weeks` | A tuple of `IsoWeek` values | The weeks whose menus the list covers, in the order of time. | Empty, the default, or a tuple whose first week equals `week` and whose weeks strictly increase, so no week appears twice. The constructor turns an empty tuple into `(week,)`. |

The other fields keep their meanings and constraints (F12 design 2.4). For several weeks, `meal_count` and `dish_count` count the meals and the dishes of all of them, and `groups` and `pantry_used` hold the lines and the pantry ingredients of all of them.

- Return value: A `ShoppingList` whose `weeks` is never empty. Two lists are equal when their six fields are equal, and a `ShoppingList` is hashable. So `ShoppingList(week, 0, 0, (), ())` equals `ShoppingList(week, 0, 0, (), (), (week,))`, and every list that F12 and F13 build keeps its equality.

Errors:

The errors of F12 design 2.4 stay, and these come with `weeks`:

| Error | When |
| --- | --- |
| `TypeError` | `weeks` is not a tuple, or it holds an item that is not an `IsoWeek`. |
| `ValueError` | `weeks` is not empty, and its first week does not equal `week`, or its weeks do not strictly increase. |

- Side effects: None
- Performance target: None

Example:

```python
from recipe_menu.menus import IsoWeek
from recipe_menu.shopping import ShoppingList

w46, w47, w49 = IsoWeek(2026, 46), IsoWeek(2026, 47), IsoWeek(2026, 49)
one = ShoppingList(w47, 0, 0, (), ())
assert one.weeks == (w47,)
assert one == ShoppingList(w47, 0, 0, (), (), (w47,))
assert hash(one) == hash(ShoppingList(w47, 0, 0, (), (), (w47,)))
several = ShoppingList(w46, 0, 0, (), (), (w46, w47, w49))
assert several.week == w46
assert several.weeks == (w46, w47, w49)
assert several != ShoppingList(w46, 0, 0, (), ())

ShoppingList(w47, 0, 0, (), (), (w46, w47))  # raises ValueError
ShoppingList(w46, 0, 0, (), (), (w46, w49, w47))  # raises ValueError
ShoppingList(w46, 0, 0, (), (), (w46, w46))  # raises ValueError
ShoppingList(w46, 0, 0, (), (), [w46, w47])  # raises TypeError
ShoppingList(w46, 0, 0, (), (), (w46, "2026-W47"))  # raises TypeError
```

### 3.2 `build_weeks_shopping_list`

- Module: shopping
- Purpose: Turns the menus of one or more weeks into one shopping list by F12's rules, so an ingredient that several weeks use gets one line with the sums of all of them ([requirements 4](../../requirements.md#4-features), F18). `shop` calls it with the menus of its weeks (2.2).

Signature:

```python
def build_weeks_shopping_list(
    menus: Sequence[WeekMenu],
    recipes: Mapping[str, Recipe],
    catalog: Catalog,
    pantry: Pantry,
) -> ShoppingList: ...
```

Parameters:

| Name | Type | Meaning | Constraints |
| --- | --- | --- | --- |
| `menus` | A sequence of `WeekMenu` values | The menus, as `read_week_menu` gave them with no error. | At least one. Their weeks strictly increase, so no week appears twice. |
| `recipes` | A mapping from `str` to `Recipe` | The recipe of each ID that a dish of the menus names. | As for `build_shopping_list` (F12 design 2.5), over the dishes of all the menus. |
| `catalog` | `Catalog` | The catalog that the recipes and the pantry were read with. | As for `build_shopping_list`. |
| `pantry` | `Pantry` | The pantry, as `read_pantry` gave it with `catalog`. | As for `build_shopping_list`. |

- Return value: A `ShoppingList`, built by the steps of F12 design 2.5 over the slots of all the menus: the menus in their order, and the slots of each menu in the order of `menu.slots`. `meal_count` is the number of slots of all the menus that hold at least one dish, and `dish_count` is the number of dishes in all of them. `week` is `menus[0].week`, and `weeks` is the tuple of the weeks of the menus, in their order (3.1). For one menu, the list equals `build_shopping_list(menu, recipes, catalog, pantry)`. Menus with no dish give `ShoppingList(menus[0].week, 0, 0, (), (), weeks)` when the pantry check passes.

Errors:

| Error | When |
| --- | --- |
| `ValueError` | `menus` is empty, or the weeks of its menus do not strictly increase. The function checks this before the checks of F12. |
| `ValueError` | The errors of F12 design 2.5, over the dishes of all the menus: an ingredient of the pantry is not in the catalog, a dish names an ID that `recipes` does not hold or that holds another recipe, or an ingredient of such a recipe is not in the catalog. |

- Side effects: None. The function reads no file, changes none of its arguments, and keeps no state between calls.
- Performance target: None. PT01 times `recipe-menu shop` (2.2), which calls it.

Example:

In this example, `folder` is the data folder of the example of 2.2, after `write_menu` wrote the menus of 2026-W48 and 2026-W49.

```python
from recipe_menu.catalog import read_catalog, read_pantry
from recipe_menu.lang import Lang
from recipe_menu.menus import IsoWeek, read_week_menu
from recipe_menu.recipes import list_recipe_ids, read_recipe
from recipe_menu.settings import Settings
from recipe_menu.shopping import build_shopping_list, build_weeks_shopping_list

catalog, _ = read_catalog(folder)
pantry, _ = read_pantry(folder, catalog)
ids, _ = list_recipe_ids(folder)
w47, w48, w49 = (
    read_week_menu(folder, IsoWeek(2026, week), Settings(), frozenset(ids))[0]
    for week in (47, 48, 49)
)
recipes = {recipe_id: read_recipe(folder, catalog, recipe_id)[0] for recipe_id in ids}

both = build_weeks_shopping_list((w47, w48), recipes, catalog, pantry)
assert both.week == IsoWeek(2026, 47)
assert both.weeks == (IsoWeek(2026, 47), IsoWeek(2026, 48))
assert (both.meal_count, both.dish_count) == (6, 14)
vegetables = [line.amount_text(Lang.EN) for line in both.groups[0].lines]
assert vegetables == ["900 g", "2 kg", "8 stalks", "9 slices", "14 cloves"]
three = build_weeks_shopping_list((w47, w48, w49), recipes, catalog, pantry)
assert (three.meal_count, three.dish_count) == (7, 15)
assert three.groups[0].lines[0].amount_text(Lang.EN) == "1.2 kg"
gap = build_weeks_shopping_list([w47, w49], recipes, catalog, pantry)
assert gap.weeks == (IsoWeek(2026, 47), IsoWeek(2026, 49))
assert (gap.meal_count, gap.dish_count) == (5, 10)
one = build_weeks_shopping_list((w47,), recipes, catalog, pantry)
assert one == build_shopping_list(w47, recipes, catalog, pantry)

build_weeks_shopping_list((), recipes, catalog, pantry)  # raises ValueError
build_weeks_shopping_list((w48, w47), recipes, catalog, pantry)  # raises ValueError
build_weeks_shopping_list((w47, w47), recipes, catalog, pantry)  # raises ValueError
build_weeks_shopping_list((w47, w48), {}, catalog, pantry)  # raises ValueError
```

### 3.3 `weeks_date_range`

- Module: menus
- Purpose: Writes the dates of one or more weeks as one text in both languages, for the heading and the file of `shop` (choice 4). It sits beside `IsoWeek.date_range`, which stays as it is (F06 design 2.2).

Signature:

```python
def weeks_date_range(weeks: Sequence[IsoWeek]) -> BiText: ...
```

Parameters:

| Name | Type | Meaning | Constraints |
| --- | --- | --- | --- |
| `weeks` | A sequence of `IsoWeek` values | The weeks, in the order of time. | At least one. They strictly increase, so no week appears twice. |

- Return value: A `BiText` with both languages set. The weeks fall into runs: a week starts a new run unless its Monday is 7 days after the Monday of the week before it in `weeks`. Each run is written from its first Monday to its last Sunday with the templates of `IsoWeek.date_range` (F06 design 2.2). As in `date_range`, the first case that applies picks the template. The cases are two dates in one month, in different months of one year, and in different years. The text is `and_list` of the runs, in their order (F02 design 2.6). So one week gives its `date_range`, and weeks that follow each other give one range, also across a new year.

Errors:

| Error | When |
| --- | --- |
| `TypeError` | `weeks` holds an item that is not an `IsoWeek`. |
| `ValueError` | `weeks` is empty, or its weeks do not strictly increase. |

- Side effects: None
- Performance target: None

Example:

```python
from recipe_menu.lang import BiText
from recipe_menu.menus import IsoWeek, weeks_date_range


def week(number: int) -> IsoWeek:
    return IsoWeek(2026, number)


assert weeks_date_range((week(47),)) == week(47).date_range
assert weeks_date_range((week(47), week(48))) == BiText(
    "16 to 29 November 2026", "2026年11月16日至29日"
)
assert weeks_date_range([week(46), week(47)]) == BiText(
    "9 to 22 November 2026", "2026年11月9日至22日"
)
assert weeks_date_range((week(47), week(48), week(49))) == BiText(
    "16 November to 6 December 2026", "2026年11月16日至12月6日"
)
assert weeks_date_range((week(47), week(49))) == BiText(
    "16 to 22 November 2026 and 30 November to 6 December 2026",
    "2026年11月16日至22日和 2026年11月30日至12月6日",
)
assert weeks_date_range((week(45), week(47), week(49))) == BiText(
    "2 to 8 November 2026, 16 to 22 November 2026, and 30 November to 6 December 2026",
    "2026年11月2日至8日、2026年11月16日至22日和 2026年11月30日至12月6日",
)
assert weeks_date_range((IsoWeek(2026, 53), IsoWeek(2027, 1))) == BiText(
    "28 December 2026 to 10 January 2027", "2026年12月28日至2027年1月10日"
)

weeks_date_range(())  # raises ValueError
weeks_date_range((week(48), week(47)))  # raises ValueError
weeks_date_range((week(47), week(47)))  # raises ValueError
weeks_date_range((week(47), "2026-W48"))  # raises TypeError
```

### 3.4 `DataFolder.shopping_file`

- Module: datafile
- Purpose: The path of the list file of one or more weeks. `DataFolder` stays the only place that knows the names of the files (architecture 5.2). A call with one name gives F13's file, as before (F03 design 2.1). The names must strictly increase, so each set of weeks has one file name.

Signature:

```python
class DataFolder:
    def shopping_file(self, week: str, *more: str) -> Path: ...
```

Parameters:

| Name | Type | Meaning | Constraints |
| --- | --- | --- | --- |
| `week` | `str` | The name of the first week, such as `2026-W47`. | As in F03 design 2.1: not empty, not `.` or `..`, and no `/`, `\`, `:`, or U+0000. |
| `more` | `str` values | The names of the other weeks, in the order of the file name. | Each one as `week`. Any number, none included. Each name is greater as text than the name before it, so the names strictly increase and none appears twice. For ISO weeks, the order of text is the order of time (F06 design 2.1). |

- Return value: `self.shopping / (name + ".md")`, where `name` is `"+".join((week, *more))`. So `shopping_file("2026-W47")` gives `shopping/2026-W47.md`, as before, and `shopping_file("2026-W47", "2026-W48")` gives `shopping/2026-W47+2026-W48.md`. It looks at nothing on the disk.

Errors:

| Error | When |
| --- | --- |
| `ValueError` | `week` or a name of `more` breaks the rule of F03 design 2.1, such as `""`, `".."`, `"../catalog"`, or `"a:b"`. |
| `ValueError` | A name of `more` is not greater as text than the name before it, such as in `shopping_file("2026-W48", "2026-W47")` and `shopping_file("2026-W47", "2026-W47")`. |

- Side effects: None
- Performance target: None

Example:

In this example, `root` is an empty temporary folder.

```python
from recipe_menu.datafile import DataFolder

folder = DataFolder(root)
assert folder.shopping_file("2026-W47") == root / "shopping" / "2026-W47.md"
assert folder.shopping_file("2026-W47", "2026-W48") == root / "shopping" / "2026-W47+2026-W48.md"
three = folder.shopping_file("2026-W47", "2026-W48", "2026-W49")
assert three.name == "2026-W47+2026-W48+2026-W49.md"
assert not (root / "shopping").exists()

folder.shopping_file("2026-W48", "2026-W47")  # raises ValueError
folder.shopping_file("2026-W47", "2026-W48", "2026-W48")  # raises ValueError
folder.shopping_file("2026-W47", "2026-W48/x")  # raises ValueError
folder.shopping_file("2026-W47", "a:b")  # raises ValueError
```

## 4. Architect review

| Item | Result | Note |
| --- | --- | --- |
| Fits the module layout and the data model | Pass | `shop` stays the command module that architecture 3 gives F13. It still exports only `SHOP_COMMAND`, and it imports only modules of its row. `shopping` and `datafile` import nothing new, and `menus` takes `and_list` from `text`, which its row allows, so architecture 4 gains no arrow and no cycle. `ShoppingList` stays a frozen dataclass with `slots=True`, and its new field `weeks` is a tuple (architecture 8). Point E names the places where architecture 1, 3, 5.1, 5.2, 5.3, and 8 describe a list of one week, gives the words of each, and puts the change to Troy with a recommendation. Section 3 gives that change to the Architect, with a new ADR, in a `[docs]` PR that Troy approves before the mock PR. The words of section 3 that name the features that build each module, and the prototypes' date in section 10, change no rule and stay follow-ups #169.8 and #169.7. |
| Follows the error handling and naming conventions | Pass | `NOT_A_WEEK` and `TOO_MANY_WEEKS` are the only `UsageError` values. `run` raises them before it touches the disk, and `cli` writes them with exit code 2 and no hint, which ADR-0008, decision A, allows for a message that says what to write, as `Name at most 8 different weeks for one list, not 9.` does. `NO_MENU` names the earliest week without a menu, as architecture 6 has a command stop at its first error with one message. A wrong call of a new interface raises `TypeError` or `ValueError`, which architecture 6 counts as a bug. The names follow PEP 8 and architecture 8, `TOO_MANY_WEEKS` lives in `shop/messages.py`, and `and_list` and `Plural` of `text` build every list and plural. The first line of a failed save names the list file of the weeks by its full path (choice 6, 2.2 step 13). Point E now takes section 6 as its seventh place. It quotes the sentence "F13's `shop` may also name a file that it could not write by its full path" and gives its new words. It says that the change widens the case of ADR-0009 and ADR-0010 and is the change of architecture 6 that section 5 of both asks for, and its reason says that only this case of section 6 widens. So finding 1 of round 2 is resolved. `SAVED` and `LEFT_BEHIND` name their files by their full paths, as architecture 6 has every message other than a problem do, and the problems of the readers keep their relative paths through `stop_at_error`. |
| Does not duplicate an existing interface | Pass | `build_weeks_shopping_list` takes F12's steps over the slots of several menus. `build_shopping_list` keeps its signature, its result, and its errors, and calls `build_weeks_shopping_list` with its one menu (choice 5, section 3), so F12's rules stay in one place. `weeks_date_range` writes each run of weeks with the templates of `IsoWeek.date_range`, and one week gives its `date_range`. `shopping_file` takes more names rather than a second method. `shop` reuses `week_from_argument`, `NO_MENU`, the readers of F03, F04, and F06, `stop_at_error`, and `replace_file`, and F18 adds no value type. |
| Depends only on features earlier in the order | Pass | F18 uses F02's `and_list` and `Plural`, F03's `DataFolder`, F04's readers, F05's `app`, `settings`, and `cli`, F06's `menus`, F11's `NO_MENU`, F12's `shopping`, and F13's `shop` and `replace_file`. Each of these features comes before F18 in the order and is accepted on main, and F05, F12, and F13 are its hard dependencies. F18 uses nothing of F17. It needs only the standard library, so R16 has nothing to review. Version 4.1 of `docs/rules.md` has no P rule of type Review for the Architect. |
| Adds no hidden coupling between modules | Pass | Each new name crosses modules only through its module's `__init__.py` and `__all__`. `shop` calls `build_weeks_shopping_list` of `shopping` and `weeks_date_range` of `menus` (choice 11), and `DataFolder` gives the path. `shopping_file` raises `ValueError` for names that do not strictly increase as text (3.4), so `DataFolder` itself keeps the rule of one file name for each set of weeks. `str` writes the year of a week in four digits (F06 design 2.1), so the order of text is the order of time for every week, and the sorted weeks of `shop` always pass that check. The limit of 8 is in one place in `shop`, and `shop` keeps no state. |
| Changes an implemented interface only through the change flow | Pass | Troy approved the F18 row with version 4.0 of the requirements on 2026-12-09, in commit 9c39723 of PR #163. F18 is the new feature with hard dependencies on F12 and F13 that troy-mode requirements 5.4 asks for when a change touches accepted features. No existing call breaks: `weeks` has a default and keeps the equality of every list of one week, `*more` also takes no name, one name gives F13's path, and the two functions are new names. Round 3 changed no interface. The 14 code blocks of both files are byte for byte those of commit 9207c6a, and the other changes are in point E, choice 6, step 13 of 2.2, the list of documents in section 3, and sections 4 and 5. So round 2's run of the project's suite on a model of sections 2 and 3 still holds: only the seven tests that section 3 names fail, and a test-fix PR before the mock changes them, as for F14. The Architect did not run the suite again in round 3. The change of the architecture is point E. |
| The summary for Troy says what the design says, and lists every point Troy decides | Pass | The summary at the top of PR #169 says what the design says: one list of one or more weeks in any order, with one line for each ingredient; one checklist named after the weeks in time order; one week as today; points A to E with their options and recommendations, in the design's order; and the three risks. Its point 5 now counts seven places, including the rule that lets `shop` show the full path of a file it could not save, which is the case of section 6 in point E. So finding 1 of round 2 is resolved. troy-check counts 799 characters in Chinese and 1,861 in English, within the 2,000 of R22, and finds no internal ID. No point that Troy decides is missing: follow-ups #169.6 to #169.8 change no rule, and Troy sees them in the `[docs]` PR of #169.1, which Troy approves. |

| Round | Issue | Resolution |
| --- | --- | --- |
| 1 | Finding 1 blocks (items 1 and 7). Section 3 names the six places where the architecture describes a list of one week, but it gives their change to the main session's `[docs]` PR and puts it to Troy as no point. Troy approves a change of the architecture (troy-mode requirements 5.7), and the change gets an ADR (5.4). Note 2 does not block: `shopping_file` gives a second file for the same weeks when its caller passes them out of order, and a `ValueError` for names that do not strictly increase would keep the rule of one file for each set of weeks in `DataFolder` (architecture 5.2). Note 3 does not block: the implementation paragraph says that `build_shopping_list` may call `build_weeks_shopping_list`, and "calls" would keep F12's rules in one place for certain. The Architect checked the design against the requirements, the architecture, ADR-0008 and ADR-0009, the designs of F05, F12, and F13, the F05 and F18 prototypes, and the v0.3 test plan. Both files have the same headings and 126 table rows, and 14 code blocks, each equal to its mirror, with no invisible character. A model of sections 2 and 3 ran the six examples, and all 57 assertions and 18 `# raises` lines hold. troy-check pr passes on commit 6bd324c with the summary of PR #169. | Changes requested. The Interface Designer adds point E, the change of the architecture, to section 2 and to the summary, in both languages. Section 3 gives that change to the Architect, with an ADR, in a `[docs]` PR before the mock PR. The Interface Designer can take notes 2 and 3. |
| 2 | Finding 1 blocks (items 2 and 7). A failed save of several weeks names their list file by its full path (choice 6, 2.2 step 13). Architecture 6 gives that case to "F13's `shop`", and section 5 of ADR-0009 and of ADR-0010 says that a later write needs its own change to architecture 6 to use it. Read as written, the case does not cover the list file of several weeks, which F13 never writes. Round 1 passed item 2 on the reading that F18 adds no write, and left the change of that sentence to follow-up #169.1 without a finding. Point E names six places, says that section 6 changes only in an example that stays true, and gives as its reason that no error rule changes. Finding 1 and notes 2 and 3 of round 1 are resolved: point E is in section 2 and in the summary, in both languages; section 3 gives the change to the Architect with an ADR, before the mock PR; `shopping_file` refuses names out of order; and `build_shopping_list` calls `build_weeks_shopping_list`. The Architect checked commit 9207c6a, which is the working tree. troy-check pr passes with the description of PR #169. `ruff format --check` and `ruff check` pass on the whole tree with ruff 0.17.4, which also formats the python blocks of both files. With this row, both files have the same 12 headings, 129 table rows, and 14 code blocks, each equal to its mirror, with no invisible character. On the model of sections 2 and 3, the six examples hold, with 56 assertions and 19 `# raises` lines, and the project's suite fails only the seven tests that section 3 names. | Changes requested. The Interface Designer adds section 6 to point E as a seventh place, in both languages. Its sentence "F13's `shop` may also name a file that it could not write by its full path" will name `shop`, so that it covers the list file of its weeks, as a change to the case of ADR-0009 and ADR-0010. The reason of point E then says that this one case of section 6 widens. In section 3, the first item of the list of documents that change outside this design names architecture 6 too, and point 5 of the summary says seven places. |
| 3 | No finding blocks. Finding 1 of round 2 is resolved: point E takes section 6 as its seventh place, with the sentence that changes, its new words, and the case of ADR-0009 and ADR-0010 that it widens. Its reason, the list of documents in section 3, choice 6, step 13 of 2.2, and point 5 of the summary say the same, in both languages. One follow-up is outside this PR: the `shopping/` row of the table of the data folder in requirements 3 still says "One Markdown checklist per week", and F18 also saves one for a set of weeks. The Architect checked commit dc2ffbb, which is the working tree before this row. troy-check pr passes on it with the description of PR #169. `ruff format --check` and `ruff check` pass on the whole tree with ruff 0.17.4, which also formats the python blocks of both files. With this row, both files have the same headings and table columns, 112 table rows, and the same 14 code blocks, with no template marker. `and_list` of the project's `text` gives the five lists of weeks and of date ranges that choice 4 and 3.3 write. | Approved. The design does not change. The Product Manager widens the `shopping/` row of requirements 3, outside this PR. |

## 5. Change log

| Version | Date | Change |
| --- | --- | --- |
| 0.1 | 2026-12-10 | First draft. |
| 0.2 | 2026-12-10 | Round 1 of the Architect review. Adds point E, the change of the architecture for a list of several weeks, which the Architect records with a new ADR in a `[docs]` PR before the mock PR, and gives that PR to the Architect in section 3 (finding 1). `shopping_file` raises `ValueError` for names that do not strictly increase as text (finding 2). `build_shopping_list` calls `build_weeks_shopping_list` (finding 3). The example of 2.2 is written as ruff formats it, with the project's line length of 100. |
| 0.3 | 2026-12-10 | Round 2 of the Architect review. Point E adds section 6 of the architecture as a seventh place: its sentence "F13's `shop` may also name a file that it could not write by its full path" will name `shop`, so that it covers the list file of its weeks, which widens the case of ADR-0009 and ADR-0010. The reason of point E says that this one case of section 6 widens, section 3 names architecture 6 among the documents that change outside this design, and choice 6 and step 13 of 2.2 point to point E (finding 1). |
| 1.0 | 2026-12-10 | Approved by Troy. |
