---
troy-doc: "F17-design"
lang: "en"
version: "1.0"
updated: "2026-12-10"
status: "Approved by Troy on 2026-12-10"
mirror: "design.zh-CN.md"
---

# F17 Suggest without recent dishes: interface design

## 1. Feature

- ID and name: F17 Suggest without recent dishes
- Requirement: [docs/requirements.md](../../requirements.md#4-features)
- Hard dependencies: F05, F14
- Soft dependencies: F06

## 2. Interfaces

F17 changes two accepted modules and no other: the command module `suggest` of F14 and the module `settings` of F05 ([architecture 3](../../architecture.md#3-modules)). `recipe-menu menu suggest` (2.1) now leaves out the recipes in the menus of the weeks right before the week that it fills, and takes them after all when no other recipe is left. `settings` gets the key `recent_weeks` of `settings.toml`, which `read_settings` reads into the new field `Settings.recent_weeks` (3.1 and 3.2). F17 adds no command, no option, and no exported name. `suggest` still exports only `MENU_SUGGEST_COMMAND`, whose fields stay as F14 design 2.1 gives them, so `COMMANDS` and the help do not change. The new messages live in `src/recipe_menu/commands/suggest/messages.py` and `src/recipe_menu/settings/messages.py`, internal to each module (architecture 8). The F17 prototype `docs/prototypes/F17-recent.md` shows the command. Section 3 lists the changes to accepted interfaces, which the requirement change of #163 approved. The key goes beyond the data model of the architecture as written, so point F puts its record in the architecture to Troy (section 3).

The table maps each part of the requirement to the interfaces that meet it.

| The requirement says | F17 gives |
| --- | --- |
| `menu suggest` leaves out the recipes in the menus of the weeks right before the week it fills ([requirements 4](../../requirements.md#4-features)). | Choices 1 to 3: the counted weeks, the read of their menus in step 9 of 2.1, and the left-out recipes. |
| The 2 weeks before by default, a number of weeks that the settings change, where 0 leaves out none. | The key `recent_weeks`, a whole number from 0 to 52, and 2 without the key (choice 4, 3.1, 3.2, points A, B, and F). |
| A week with no menu file leaves out nothing, and the weeks after the week it fills do not count. | Choice 1: only the weeks before count, and a counted week that the listing of `menus/` lacks leaves out nothing. |
| When no other recipe is left for an empty meal, it takes one of the left-out recipes after all, first those of the earliest week. | Choice 5: the draw takes the other recipes first, then the left-out recipes week by week from the earliest, and the first empty meals get the other recipes. Choice 6 and point D for a recipe in two of the weeks. |
| It says how many meals got one. | `AFTER_ALL` and its forms (choice 7). `LEFT_OUT` and its forms say what was left out, as the prototype shows. |
| Only when those run out too do meals stay empty. | Choice 5: meals stay empty only when the draw holds fewer recipes than they need, with `STAY_EMPTY` or `TOO_FEW` of F14. |
| The rules of F14 stay: no recipe twice in the week, `--tag`, and the number of dishes of each meal. | Choices 3 and 5: the candidates are those of F14, each drawn at most once, and each meal takes `dishes_for(meal)` recipes or none (F14 point C). Choice 7 and point C for `--tag`. |

These rules hold for every interface below:

- `suggest` imports from the package only what it imports today: `app`, `lang`, `text`, `datafile`, `catalog`, `recipes`, `settings`, and `menus`. From `menus` it uses `IsoWeek.of`, `IsoWeek.dates`, `list_menu_weeks`, `read_week_menu`, and `NO_MENU`, which F06 and F11 built. It finds the weeks before with `datetime.timedelta` itself (choice 1). So F17 changes nothing in `menus`, which F18 changes in v0.3, and nothing in `app`, `cli`, or `datafile`.
- `suggest` reaches the disk only through the readers of F03, F04, and F06, through `read_file_text`, and through `replace_file`, as before (F14 design, section 2). It reads the menus of the counted weeks with `read_week_menu` and never writes them. It still writes only the week's menu file, and the temporary file of `replace_file` while it writes that file.
- A reader never raises for bad data ([architecture 6](../../architecture.md#6-error-handling)). `menu suggest` stops at the first error, also at one in the menu of a week before, with `first_error` and `stop_at_error` (choice 2). `run` raises a `UsageError` only for a value of `WEEK` that is not a week, as before.
- `Settings.recent_weeks` is an `int`. F17 adds no value type, and `Settings` stays a frozen dataclass with `slots=True` ([architecture 8](../../architecture.md#8-naming-and-coding-rules)).
- Doc comments are in English only (R05). Chinese text appears only in string literals.
- No F17 interface has a performance target. PT01 does not time `menu suggest` ([requirements 7.1](../../requirements.md#71-performance-targets)). Choice 8 gives the cost.

The design makes these choices. 2.1 and section 3 give their rules.

1. **The weeks that count.** `n` is `context.settings.recent_weeks`. The counted weeks are the `n` weeks right before the week that `menu suggest` fills. For each `k` from 1 to `n`, the counted week is `IsoWeek.of(week.dates[0] - timedelta(days=7 * k))`, the week of the Monday `k` weeks before the week's Monday. So the weeks before 2027-W01 are 2026-W53 and 2026-W52, across the new year (v0.3-S04).
   - With `n` set to 0, no week counts.
   - The week itself and the weeks after it never count.
   - A week before 0001-W01 does not exist. When the Monday `k` weeks before would fall before 1 January 0001, that week and every earlier one do not count, and `menu suggest` computes no such date.
   - A counted week that `weeks` of step 5 does not hold has no menu file, and it leaves out nothing. The next week further back does not take its place (v0.3-S03).
2. **What `menu suggest` reads, and where it stops.** F17 adds one step to the reads of F14 design choice 3: step 9 of 2.1, after the text of the week's menu and before the recipes. For each counted week that `weeks` holds, from the earliest to the latest, it reads the menu with `read_week_menu(context.folder, earlier, context.settings, frozenset(ids))`. These are the settings and the listing of recipes with which it reads the week itself. It reads none of these menus when the week has no empty meal (step 7) or when it cannot fill the file (step 8). So those outputs, and the files that they read, stay as in F14.
   - The first error of such a menu stops `menu suggest` with `first_error` and `stop_at_error`, which write the problem and `RUN_CHECK` and give 1, as for the week's own menu. It writes no file (v0.3-S08). The lines are those of F11 "A menu with a mistake", such as `menus\2026-W47.toml, Monday dinner` and `  Unknown recipe "tomato-eggs".`. Every command other than `check` stops at the first error (architecture 6). `check` reads every menu with the same reader and the same arguments (F07 design, choice 8), so this error is among the errors of `check`.
   - `menu suggest` reads a menu of a week before with the settings of today. A dish in a meal that the settings no longer name, such as a lunch after you set `meals = ["dinner"]`, gives the error `UNKNOWN_MEAL` of `menus` (F06 design 2.9). That error stops `menu suggest`, as it stops `menu show` of that week, and `check` reports it.
3. **The left-out recipes.** The candidates are those of F14 design choice 6. They are the IDs of `list_recipe_ids` that no dish of the week names, whose recipe reads with no error, and, with `--tag`, whose recipe has the tag. `menu suggest` still reads every recipe that the week does not hold, also one that a counted menu names, so an error in it stops the run as in F14.
   - A left-out recipe is a candidate that a dish of a counted menu names.
   - The other recipes are the candidates that no counted menu names.
   - A recipe that the week holds is no candidate, so it is never left out and never counted. With `--tag`, a recipe without the tag is no candidate either (point C).
4. **The setting** (points A, B, and F, 3.1 and 3.2).
   - `settings.toml` may hold the key `recent_weeks`, a whole number from 0 to 52, such as `recent_weeks = 3`. Without the key, the number is 2, as the requirement says. With 0, no week counts, and `menu suggest` works as in F14.
   - 52 weeks are a year of menus. A typing mistake such as `200` or `-1` gives an error, not a run that leaves out years or nothing.
   - A wrong value, such as `-1`, `53`, `2.5`, `"2"`, or `true`, gives the error `RECENT_WEEKS_NOT_0_TO_52` at the place `recent_weeks`. An error in the settings stops every command but `check` and `init` (F05 design 2.5), and `check` reports it, as for `dishes` and `editor` (v0.3-S07).
   - The keys of the top of the file become `language`, `meals`, `servings`, `dishes`, `editor`, and `recent_weeks`, in this order. So `UNKNOWN_KEY` names six keys.
   - `init` keeps writing its settings file without the key, as it does without `dishes` and `editor`. So the files of `init`, the settings of `example-data.md`, and v0.1-S01 and v0.1-S02 stay as they are (point B).
   - The architecture as written names neither the key nor the field (section 3). By point F, the Architect records them in architecture 3, 5.1, and 5.2, in a `[docs] Change the architecture` PR that Troy approves together with this design, before the F17 mock PR.
5. **The draw, and the order of the meals.** `need` is the sum of `context.settings.dishes_for(slot.meal)` over the empty meals, as in F14. The groups are the other recipes, and then one group of left-out recipes for each counted week, from the earliest to the latest. Each group holds its IDs in the order of `ids`. Choice 6 says in which week's group a recipe is.
   - `menu suggest` calls `context.random.sample(other, min(need, len(other)))` once, where `other` is the group of the other recipes. The result is the start of `chosen`.
   - Then, while `chosen` holds fewer than `need` recipes, it takes the next group of left-out recipes that is not empty. It calls `context.random.sample(group, min(need - len(chosen), len(group)))` and adds the result to the end of `chosen`. It calls `context.random` for nothing else.
   - So `chosen` holds `min(need, len(candidates))` different candidates, as in F14: first the other recipes, then the left-out recipes of the earliest week, then those of the next week.
   - The empty meals take their dishes from `chosen` in their order, by the rule of F14. A meal takes `dishes_for(meal)` recipes from the front of what is left. When fewer are left, it stays empty, and the next meals go on (F14 point C). So the first empty meals of the week get the other recipes, and the last ones get the left-out recipes (v0.3-S05 and v0.3-S14). A meal of two dishes can get one of each kind.
   - Meals stay empty only when `chosen` holds fewer recipes than the meals need. That is the case only when the left-out recipes run out too, or by F14 point C.
   - When no candidate is left out, the only call is F14's call `context.random.sample(candidates, min(need, len(candidates)))`. So the same seed and the same files choose the same recipes as in F14, and the output has no new line (F17 "No weeks left out"). That holds with `recent_weeks = 0`, when no counted week has a menu, and when the counted menus name no candidate.
   - A test fixes the choice with `main(random=Random(seed))`, and replays it with the same calls on a new `Random(seed)`, as the example of 2.1 does.
6. **A recipe in two of the weeks** (point D). A left-out recipe is in the group of the latest counted week whose menu names it, the week in which you last had it. So a recipe of both 2026-W48 and 2026-W49 comes back after all only after the recipes that only 2026-W48 holds. `LEFT_OUT` counts it once. No scenario of the v0.3 plan depends on this rule, because their weeks share no recipe.
7. **The output** (point C). F17 adds at most two lines to each output of F14 design choice 9, right after its first line, as the prototype shows. The other lines and their order stay.
   - The left-out line follows the first line when at least one candidate is left out. Its `count` is the number of left-out recipes, each once, also those that meals got after all. It names each counted week whose menu names at least one left-out recipe, in the order of time. So it names only weeks that have a menu. It also names no week all of whose recipes are in the week itself or, with `--tag`, lack the tag. With one week, the line is `LEFT_OUT`, such as `Left out the 6 recipes of the menu of 2026-W47.`. With more weeks, it is `LEFT_OUT_OF_WEEKS`, such as `Left out the 28 recipes of the menus of 2026-W48 and 2026-W49.`. When nothing is left out, the line does not appear.
   - With `--tag`, `count` holds only the left-out recipes with the tag, because only they could be chosen, and the line names the tag: `Left out the 3 recipes of the menu of 2026-W47 that have the tag "quick".` (point C).
   - The after-all line follows when at least one meal got a left-out recipe. Its `count` is the number of meals that got at least one. It names the weeks of the groups whose recipes went into a meal, in the order of time. With one week, it is `AFTER_ALL`, such as `2 meals got a recipe of 2026-W48 after all, because no other recipe was left.`. With more weeks, it is `AFTER_ALL_OF_WEEKS`, such as `8 meals got a recipe of the menus of 2026-W47 and 2026-W48 after all, because no other recipe was left.`. With `--tag`, its forms end with `because no other recipe with the tag "quick" was left.`.
   - The other lines follow as in F14. When every empty meal got its dishes, `RUN_SHOW` follows, with `NO_TWICE` before it and `SWAP_HINT` after it when no meal held a dish before. When meals stay empty, the reason follows, `STAY_EMPTY` or `TOO_FEW`.
   - A week with no empty meal gives `NO_EMPTY_MEAL` and `SWAP_HINT`, as in F14, with no new line, because `menu suggest` reads no counted menu then.
   - `text` has no list joined with "or". So the forms for more weeks speak of "the menus of" the weeks, which `and_list` joins, such as `2026-W47, 2026-W48, and 2026-W49` and `2026-W47、2026-W48 和 2026-W49`.
8. **Speed.** No performance target names `menu suggest`. F17 adds one read of each counted menu that exists, at most 52 and 2 by default, each a TOML file of a few kilobytes, and a few set operations on the IDs. On the PT01 folder, v0.3-S17 reads 2 more menus than v0.2-S16. So `menu suggest` should stay near F14's estimate, below 1 second. This is an estimate, not a measurement. Every command reads the settings, and the new key adds the check of one value. The PT01 cases of v0.1 run again in the release test of v0.3.
9. **Numbers in messages.** The new lines show a week as `str(week)`, several weeks through `and_list`, a count of meals, at most 21, and a count of left-out recipes, at most the number of recipe files. A tag goes into a message as the `BiText` of its name. `RECENT_WEEKS_NOT_0_TO_52` shows no number, so a value of thousands of digits never reaches F02's limit of 4,300 digits (F02 design 2.3).

The v0.3 scenarios that run `menu suggest` hold with these choices:

- v0.3-S01: step 2 prints the second output of F17 "Enough other recipes". 2026-W46 has no menu, so the line names only 2026-W47, and 34 other recipes fill the 14 meals (choices 1, 5, and 7).
- v0.3-S02: the 12 other recipes fill the first 12 meals, and the group of 2026-W48, the earlier week, fills the last 2 (choice 5). 2026-W47 is the third week before 2026-W50, so its recipes are among the 12.
- v0.3-S03: 21 dishes come from the 34 other recipes. 2026-W45 does not take the place of 2026-W46, and 2026-W49 comes after the week (choice 1).
- v0.3-S04: 2026-W53 and 2026-W52 count for 2027-W01 (choice 1).
- v0.3-S05: the output is `Filled 7 of 14 empty meals of 2026-W48.`, `Left out the 6 recipes of the menu of 2026-W47.`, `6 meals got a recipe of 2026-W47 after all, because no other recipe was left.`, and `7 meals stay empty: no other recipe is left.`, as the example of 2.1 shows.
- v0.3-S06: step 1 prints `Filled 14 empty meals of 2026-W48 with recipes that have the tag "quick".`, `Left out the 3 recipes of the menu of 2026-W47 that have the tag "quick".`, `1 meal got a recipe of 2026-W47 after all, because no other recipe with the tag "quick" was left.`, and the three lines of a first fill. Step 2 prints `Filled 3 of 14 empty meals of 2026-W49 with recipes that have the tag "spicy".`, `Left out the 1 recipe of the menu of 2026-W47 that has the tag "spicy".`, `1 meal got a recipe of 2026-W47 after all, because no other recipe with the tag "spicy" was left.`, and `11 meals stay empty: no other recipe has the tag "spicy".`. The menu of 2026-W48 names no recipe with the tag 辣, so the line names only 2026-W47.
- v0.3-S07: step 1 sets `recent_weeks = 3` and prints `Left out the 34 recipes of the menus of 2026-W47, 2026-W48, and 2026-W49.` and `8 meals got a recipe of the menus of 2026-W47 and 2026-W48 after all, because no other recipe was left.` after its first line. Step 2 sets `recent_weeks = 0` and prints the four lines of a first fill. Step 3 sets `recent_weeks = -1`. `cli` then prints `settings.toml, recent_weeks`, the message of `RECENT_WEEKS_NOT_0_TO_52` after two spaces, and `RUN_CHECK`, and exits with 1.
- v0.3-S08: step 9 stops at the error of 2026-W47 and writes no file (choice 2).
- v0.3-S14: `<T>` holds 2 recipes, so the 5 other recipes and then `tomato-egg` and `mapo-tofu` fill the first 7 meals. The lines are `Filled 7 of 14 empty meals of <N>.`, `Left out the 2 recipes of the menu of <T>.`, `2 meals got a recipe of <T> after all, because no other recipe was left.`, and `7 meals stay empty: no other recipe is left.`.
- v0.3-S16: step 1 reads the menus of 2026-W47 and 2026-W48 and changes only `menus\2026-W49.toml` (the rules of section 2).
- v0.3-S17: step 1 prints `Left out the 126 recipes of the menus of 2026-W51 and 2026-W52.` after its first line, and 21 of the other 874 recipes fill the week.
- v0.3-S19: the Chinese lines are `已为 2026-W48 填好 14 个空餐中的 7 个。`, `避开了 2026-W47 菜单里的 6 个菜谱。`, `有 6 餐还是用了 2026-W47 的菜谱，因为没有别的菜谱可选了。`, and `7 餐仍是空的：没有别的菜谱可选了。`.

Troy decides these six points. The design follows the recommendation of each.

- **A. The setting for the weeks** (choice 4).
  - Option 1, recommended: the key `recent_weeks`, a whole number from 0 to 52, and 2 without the key, such as `recent_weeks = 3`.
  - Option 2: the key `leave_out_weeks`, with the same values. Choice 4, 3.1, 3.2, the messages, and the examples change before the mock PR.
  - The reason for option 1: the name says which weeks count, the recent ones, as the name of the feature does.
- **B. Whether `init` writes the key** (choice 4).
  - Option 1, recommended: no. The default of 2 holds without the key, as the defaults of `dishes` and `editor` do.
  - Option 2: `init` writes `recent_weeks = 2` with a comment, so you see the setting in a new data folder. The settings that `init` writes, the settings of `example-data.md`, and v0.1-S01 and v0.1-S02 with their tests change, the prototype through the requirement change flow, before the F17 test plan.
  - The reason for option 1: F17 then changes no file that `init` writes and no scenario of v0.1, as F14 and F16 did for their keys.
- **C. What the left-out line counts with `--tag`** (choice 7).
  - Option 1, recommended: only the left-out recipes with the tag, and the line names the tag, such as `Left out the 3 recipes of the menu of 2026-W47 that have the tag "quick".`.
  - Option 2: every recipe of those menus that the week does not hold, in the words of the prototype, such as `Left out the 6 recipes of the menu of 2026-W47.`. Choice 7, the messages, and the examples change before the mock PR.
  - The reason for option 1: with `--tag`, only the recipes with the tag can be chosen, so only they are kept from you, and the number matches what `menu suggest` can take back after all.
- **D. A recipe in two of the weeks** (choice 6).
  - Option 1, recommended: it counts for the latest of those weeks, so it comes back after all only after the recipes of the earlier weeks.
  - Option 2: it counts for the earliest of those weeks, so it comes back with that week's recipes. Choice 6 changes before the mock PR.
  - The reason for option 1: the requirement takes the earliest week first because you had its dishes longest ago, and you had a recipe that a later week also names more recently.
- **E. New texts.** No prototype shows these texts in full. They follow the words of the prototype's lines and of F14's messages. The recommendation is to accept them as 2.1 and 3.2 give them. They are 10 messages, and the prototype shows 3 of them in part:
  - The Chinese line for the prototype's English line of one week, and the forms for one recipe: `避开了 2026-W47 菜单里的 6 个菜谱。`, `Left out the 1 recipe of the menu of 2026-W47.`, and `Left out the 1 recipe of the menus of 2026-W48 and 2026-W49.`.
  - The forms for one meal: `1 meal got a recipe of 2026-W48 after all, because no other recipe was left.`.
  - The after-all line for several weeks: `8 meals got a recipe of the menus of 2026-W47 and 2026-W48 after all, because no other recipe was left.` and `有 8 餐还是用了 2026-W47 和 2026-W48 菜单里的菜谱，因为没有别的菜谱可选了。`.
  - The four messages with a tag, such as `Left out the 3 recipes of the menu of 2026-W47 that have the tag "quick".`, `避开了 2026-W47 菜单里带有标签“快手”的 3 个菜谱。`, `1 meal got a recipe of 2026-W47 after all, because no other recipe with the tag "quick" was left.`, and `有 1 餐还是用了 2026-W47 的菜谱，因为没有别的带有标签“快手”的菜谱可选了。`.
  - The place and the problem of the setting: `recent_weeks` and `避开的周数`, `"recent_weeks" must be a whole number from 0 to 52, such as 2, or 0 to leave out no week.` and `“recent_weeks”必须是 0 到 52 之间的整数，比如 2；写 0 就不避开任何一周。`.
- **F. The setting in the architecture** (choice 4, section 3).
  - The proposal, recommended: the Architect records `recent_weeks`, a whole number from 0 to 52 and 2 without the key, which `settings` reads and `menu suggest` uses, in the three texts of the architecture that section 3 names: the first sentence and the row of `settings.toml` of 5.1, the row of `Settings` of 5.2, and the row of `settings` of 3. That happens in a `[docs] Change the architecture` PR that Troy approves together with this design, before the F17 mock PR. Under option 2 of point A, the three texts name `leave_out_weeks`.
  - The point has no second option. The requirement asks for a setting, so the architecture must name one. Only a change of the requirement, through the requirement change flow, could do without it.
  - The reason for the proposal: the key goes beyond the data model of the architecture as written, and Troy approves every change of the architecture, in its own PR.

troy-mode's flow has one mock PR and one implementation PR. The Developer never edits a test (R08), and every test of an accepted feature must pass (R10). The mock adds the field `recent_weeks`, so F16-T03, which compares the names of the fields of `Settings`, changes in a test-fix PR before the F17 mock PR, so that it holds with and without the field. The implementation changes the text of `UNKNOWN_KEY` for the settings, which two F16-T04 tests compare. It also changes each run of `menu suggest` in a folder where a counted week has a menu, which 17 F14 tests make (section 3). Those tests change in the same test-fix PR or in F17's tests PR, so that they hold with and without F17. The test plan names the tests and the PR that changes each.

The mock (PR 3) adds the field `recent_weeks` with its default to `Settings`, without the checks of 3.1, the two messages of 3.2 to `src/recipe_menu/settings/messages.py`, and the eight messages of 2.1 to `src/recipe_menu/commands/suggest/messages.py`. It leaves `read_settings` as it is, so `recent_weeks` is still an unknown key. It leaves `run` as F14 built it, so `menu suggest` leaves out nothing. So a new test fails against the mock (R09) when it checks a left-out line or an after-all line, a draw that leaves out recipes, the read of a menu of a week before or the stop at its error, the value or a problem of the key `recent_weeks`, or a check of `Settings`. These tests pass against the mock and break R09: a test that checks only a message, the default of `Settings.recent_weeks`, or the output of a run in which nothing is left out, such as a run with a `Context` whose settings give 0 weeks. Each such test must also check something that the mock gets wrong. The mock changes 3 files in about 80 lines by estimate.

The implementation (PR 5) holds the checks of `Settings` and the read of the key in `settings`, in `_settings.py`, `_read.py`, and `_read_parts.py` or a new internal file. In `suggest`, it holds the counted weeks and their reads, the groups and the draw, and the new lines, in `_read.py`, `_choose.py`, `_output.py`, and `_run.py`, or in a new internal file such as `_recent.py`. By estimate, it changes about 7 files in about 300 lines, more than R03's 5 files, so its description gives a soft-limit reason: the tests of the setting reach it both directly and through `menu suggest`, so both modules come in one stage, as in F14.

### 2.1 `recipe-menu menu suggest`

- Module: suggest
- Purpose: The command of F14 design 2.2, which now leaves out the recipes in the menus of the weeks right before the week that it fills, and takes them after all when no other recipe is left ([requirements 4](../../requirements.md#4-features)). The F17 prototype shows it. What this section does not change stays as F14 design 2.2 gives it: the parameters, the change of the text and its check, the save, the refusals, and the failure.

Signature:

```text
recipe-menu menu suggest [WEEK] [--tag TAG] [--lang en|zh] [--data FOLDER]
```

Parameters:

| Name | Type | Meaning | Constraints |
| --- | --- | --- | --- |
| `WEEK` | A text | The week of the menu: an ISO week such as `2026-W48`, `this`, or `next`. | As in F14 design 2.2. |
| `--tag` | A tag's name | Chooses only recipes with that tag, also among the left-out recipes. | As in F14 design 2.2. |
| `--lang` | `en` or `zh` | The language of the output and of every message. | As in F14 design 2.2. |
| `--data` | A folder | The data folder. | As in F14 design 2.2. |
| `--help` | A flag | Shows the help and does not run `menu suggest`. | None |
| The setting `recent_weeks` | A whole number | The number of weeks before the week whose menus count (choice 1). `menu suggest` reads it as `context.settings.recent_weeks`. | From 0 to 52, and 2 without the key (3.2). |

`menu suggest` takes these steps, in order. `path` is `context.folder.menu_file(str(week))`. Steps 1 to 8 are those of F14 design 2.2, step 9 is new, and steps 10 to 14 are F14's steps 9 to 13, of which step 11 changes. Each step that finds an error stops the command (choice 2).

1. It turns the value of `WEEK` into a week with `week_from_argument(value, context.today)`. For a result of `None`, it raises `UsageError(NOT_A_WEEK, None, week=value)`.
2. `read_catalog(context.folder)` gives `catalog` and its problems. With an error among them, `menu suggest` gives `stop_at_error(context, error)` for the first one.
3. With `--tag`, `catalog.find_tag(value)` gives `tag`. When it gives `None`, `menu suggest` writes `UNKNOWN_TAG` or `NO_TAGS` to the error stream and gives 1.
4. `list_recipe_ids(context.folder)` gives `ids` and their problems. With an error among them, `menu suggest` stops at the first one with `stop_at_error`.
5. `list_menu_weeks(context.folder)` gives `weeks` and their problems. With an error among them, `menu suggest` stops at the first one with `stop_at_error`. When `weeks` does not hold the week, it writes `NO_MENU` with `week=str(week)` to the error stream and gives 1.
6. `read_week_menu(context.folder, week, context.settings, frozenset(ids))` gives `menu` and its problems. With an error among them, `menu suggest` stops at the first one with `stop_at_error`.
7. The empty meals are the slots of `menu` that hold no dish, and the kept meals are the others. When there is no empty meal, `menu suggest` writes `NO_EMPTY_MEAL` and `SWAP_HINT` to the output stream and gives 0.
8. `read_file_text(context.folder, path)` gives the text. When it gives a `Problem`, `menu suggest` gives `stop_at_error(context, problem)`. It turns each CR LF into LF and finds the place of every empty meal. When an empty meal has no place, it writes the three lines of `CANNOT_FILL` to the error stream and gives 1.
9. It finds the counted weeks by choice 1. For each of them that `weeks` holds, from the earliest to the latest, `read_week_menu(context.folder, earlier, context.settings, frozenset(ids))` gives its menu and its problems (F06 design 2.9). With an error among them, `menu suggest` stops at the first one with `stop_at_error`. When no counted week is in `weeks`, this step reads nothing.
10. For each ID of `ids` that no dish of `menu` names, in the order of `ids`, `read_recipe(context.folder, catalog, recipe_id)` gives the recipe and its problems. With an error among them, `menu suggest` stops at the first one with `stop_at_error`.
11. It splits the candidates into the other recipes and the groups of the left-out recipes (choices 3 and 6), draws `chosen` by choice 5, and gives the recipes to the empty meals in their order.
12. When no meal gets a dish, it writes the output below to the output stream and gives 0. It writes no file.
13. It builds the new text by the rules of F14 design 2.2 and checks it. When the check fails, it writes the three lines of `CANNOT_FILL` to the error stream and gives 1.
14. It calls `replace_file(context.folder, path, new_text)` once. For `FAILED`, it writes the three lines of a failure to the error stream and gives 1. For `CREATED`, it writes the output below to the output stream and gives 0.

The warnings of steps 2, 4, and 10 change nothing. A menu of step 9 gives no warning, because every problem of `read_week_menu` is an error.

- Return value: The exit code, with the output on its stream:

| Exit code | When | Stream |
| --- | --- | --- |
| 0 | `replace_file` gave `CREATED`, or no meal got a dish, or the week has no empty meal. | The output stream: the lines below. |
| 1 | The tag is unknown, the week has no menu file, a file has an error, also the menu of a counted week, `menu suggest` cannot fill the file, or `replace_file` gave `FAILED`. | The error stream: the lines of F14 design 2.2. Nothing goes to the output stream. |
| 2 | The value of `WEEK` is not a week. | The error stream: `NOT_A_WEEK`, which `cli` writes, with no hint. Nothing goes to the output stream. |

The output is these lines, each ended by a line break. `empty`, `filled`, and `kept` count the empty meals, the empty meals that got dishes, and the kept meals, as in F14 design 2.2. `left_out` is the number of left-out recipes, and `after_all` is the number of meals that got at least one left-out recipe (choice 7).

| Case | Lines, in order |
| --- | --- |
| `filled` equals `empty`, and `kept` is 0 | 1. `FILLED`, or `FILLED_WITH_TAG` with `--tag`. 2. The left-out line, when `left_out` is more than 0. 3. The after-all line, when `after_all` is more than 0. Then `NO_TWICE`, `RUN_SHOW`, and `SWAP_HINT`. |
| `filled` equals `empty`, and `kept` is more than 0 | 1. `WITH_KEPT`, with the line of the case above and `KEPT`. 2. The left-out line and the after-all line, when they apply. Then `RUN_SHOW`. |
| `filled` is less than `empty`, and `kept` is 0 | 1. `FILLED_SOME`, or `FILLED_SOME_WITH_TAG` with `--tag`. 2. The left-out line and the after-all line, when they apply. Then the reason of F14: `STAY_EMPTY` or `TOO_FEW`, each in its form with the tag when `--tag` is given. |
| `filled` is less than `empty`, and `kept` is more than 0 | 1. `WITH_KEPT`, with the line of the case above and `KEPT`. 2. The left-out line and the after-all line, when they apply. Then the reason, as above. |
| The week has no empty meal (step 7) | 1. `NO_EMPTY_MEAL`. 2. `SWAP_HINT`. |

The first lines, `KEPT`, the reasons, and the other lines are those of F14 design 2.2, with the values that it gives them. The left-out line and the after-all line are picked by this table. A message for one week takes `week`, and a message for more weeks takes `weeks`.

| Line | One week, no `--tag` | More weeks, no `--tag` | One week, with `--tag` | More weeks, with `--tag` | `count` |
| --- | --- | --- | --- | --- | --- |
| The left-out line | `LEFT_OUT` | `LEFT_OUT_OF_WEEKS` | `LEFT_OUT_WITH_TAG` | `LEFT_OUT_OF_WEEKS_WITH_TAG` | `left_out` |
| The after-all line | `AFTER_ALL` | `AFTER_ALL_OF_WEEKS` | `AFTER_ALL_WITH_TAG` | `AFTER_ALL_OF_WEEKS_WITH_TAG` | `after_all` |

These are the new messages of `menu suggest`. Each is a `Plural` (F02 design 2.4), picked by its `count`. Its form "for more" is the form for every count other than 1, and its Chinese text is the same in both forms. The messages of F14 design 2.2 stay as they are.

| Name | English | Chinese |
| --- | --- | --- |
| `LEFT_OUT`, for one | `Left out the {count} recipe of the menu of {week}.` | `避开了 {week} 菜单里的 {count} 个菜谱。` |
| `LEFT_OUT`, for more | `Left out the {count} recipes of the menu of {week}.` | `避开了 {week} 菜单里的 {count} 个菜谱。` |
| `LEFT_OUT_OF_WEEKS`, for one | `Left out the {count} recipe of the menus of {weeks}.` | `避开了 {weeks} 菜单里的 {count} 个菜谱。` |
| `LEFT_OUT_OF_WEEKS`, for more | `Left out the {count} recipes of the menus of {weeks}.` | `避开了 {weeks} 菜单里的 {count} 个菜谱。` |
| `LEFT_OUT_WITH_TAG`, for one | `Left out the {count} recipe of the menu of {week} that has the tag "{tag}".` | `避开了 {week} 菜单里带有标签“{tag}”的 {count} 个菜谱。` |
| `LEFT_OUT_WITH_TAG`, for more | `Left out the {count} recipes of the menu of {week} that have the tag "{tag}".` | `避开了 {week} 菜单里带有标签“{tag}”的 {count} 个菜谱。` |
| `LEFT_OUT_OF_WEEKS_WITH_TAG`, for one | `Left out the {count} recipe of the menus of {weeks} that has the tag "{tag}".` | `避开了 {weeks} 菜单里带有标签“{tag}”的 {count} 个菜谱。` |
| `LEFT_OUT_OF_WEEKS_WITH_TAG`, for more | `Left out the {count} recipes of the menus of {weeks} that have the tag "{tag}".` | `避开了 {weeks} 菜单里带有标签“{tag}”的 {count} 个菜谱。` |
| `AFTER_ALL`, for one | `{count} meal got a recipe of {week} after all, because no other recipe was left.` | `有 {count} 餐还是用了 {week} 的菜谱，因为没有别的菜谱可选了。` |
| `AFTER_ALL`, for more | `{count} meals got a recipe of {week} after all, because no other recipe was left.` | `有 {count} 餐还是用了 {week} 的菜谱，因为没有别的菜谱可选了。` |
| `AFTER_ALL_OF_WEEKS`, for one | `{count} meal got a recipe of the menus of {weeks} after all, because no other recipe was left.` | `有 {count} 餐还是用了 {weeks} 菜单里的菜谱，因为没有别的菜谱可选了。` |
| `AFTER_ALL_OF_WEEKS`, for more | `{count} meals got a recipe of the menus of {weeks} after all, because no other recipe was left.` | `有 {count} 餐还是用了 {weeks} 菜单里的菜谱，因为没有别的菜谱可选了。` |
| `AFTER_ALL_WITH_TAG`, for one | `{count} meal got a recipe of {week} after all, because no other recipe with the tag "{tag}" was left.` | `有 {count} 餐还是用了 {week} 的菜谱，因为没有别的带有标签“{tag}”的菜谱可选了。` |
| `AFTER_ALL_WITH_TAG`, for more | `{count} meals got a recipe of {week} after all, because no other recipe with the tag "{tag}" was left.` | `有 {count} 餐还是用了 {week} 的菜谱，因为没有别的带有标签“{tag}”的菜谱可选了。` |
| `AFTER_ALL_OF_WEEKS_WITH_TAG`, for one | `{count} meal got a recipe of the menus of {weeks} after all, because no other recipe with the tag "{tag}" was left.` | `有 {count} 餐还是用了 {weeks} 菜单里的菜谱，因为没有别的带有标签“{tag}”的菜谱可选了。` |
| `AFTER_ALL_OF_WEEKS_WITH_TAG`, for more | `{count} meals got a recipe of the menus of {weeks} after all, because no other recipe with the tag "{tag}" was left.` | `有 {count} 餐还是用了 {weeks} 菜单里的菜谱，因为没有别的带有标签“{tag}”的菜谱可选了。` |

The values of the placeholders are these:

| Placeholder | Value |
| --- | --- |
| `count` | `left_out` in a left-out line, and `after_all` in an after-all line. |
| `week` | `str(week)` of the one week that the line names, such as `2026-W47`. |
| `weeks` | `and_list` of `str(week)` of the weeks that the line names, in the order of time, such as `2026-W48 and 2026-W49` and `2026-W48 和 2026-W49`. |
| `tag` | The name of the tag that `find_tag` gave, as its `BiText`, so each language shows its own name, as in F14 design 2.2. |

With these messages, the lines of the F17 prototype follow, such as `Left out the 28 recipes of the menus of 2026-W48 and 2026-W49.`, `2 meals got a recipe of 2026-W48 after all, because no other recipe was left.`, `避开了 2026-W48 和 2026-W49 菜单里的 28 个菜谱。`, and `有 2 餐还是用了 2026-W48 的菜谱，因为没有别的菜谱可选了。`.

Errors:

The errors of F14 design 2.2 stay. `cli` reports a wrong value of `recent_weeks` before it runs `menu suggest`, as for every error in the settings.

| Error | When |
| --- | --- |
| Exit code 1, with the three lines of `stop_at_error` on the error stream, such as `menus\2026-W47.toml, Monday dinner`, `  Unknown recipe "tomato-eggs".`, and `RUN_CHECK` | The menu of a counted week has an error (step 9, choice 2). No file changes. |
| Exit code 1, with the first error of the settings and `RUN_CHECK` on the error stream, such as `settings.toml, recent_weeks` and `  "recent_weeks" must be a whole number from 0 to 52, such as 2, or 0 to leave out no week.` | The settings have an error, such as a wrong value of `recent_weeks` (3.2). `cli` checks them in step 9 of F05 design 2.10, because `menu suggest` has `FolderUse.READ`. |

- Side effects: Those of F14 design 2.2, and one more read. After step 8, `menu suggest` reads the menu file of each counted week that `weeks` holds, once, through `read_week_menu`, from the earliest to the latest. It never writes those files. After an error in one of them, it reads nothing more. It reads neither `pantry.toml`, the menu of a week that does not count, nor a recipe that the week holds.
- Performance target: None

Example:

In this example, `folder` is a `DataFolder` on a fresh copy of the example data folder `tests/data/example/`, whose `menus/2026-W47.toml` holds 6 of its 7 recipes, and `home` is an empty temporary folder outside it. Each run passes `main` a new `Random(5)`, so a new `Random(5)` with the same calls gives the recipes that a run chooses (choice 5). The first run is v0.3-S05: `red-braised-pork`, the one other recipe, fills Monday lunch, and the 6 left-out recipes fill the next 6 meals. With `recent_weeks = 0`, the same week gets F14's draw and output. A wrong value of the setting stops the run in `cli`, and a mistake in the menu of 2026-W47 stops it in step 9. Neither changes the week's file.

```python
import io
from datetime import date
from pathlib import Path
from random import Random

from recipe_menu.cli import main
from recipe_menu.recipes import list_recipe_ids


def run(*argv: str) -> tuple[int, list[str], list[str]]:
    out, err = io.StringIO(), io.StringIO()
    code = main(
        [*argv, "--data", str(folder.root)],
        environ={},
        home=home,
        today=date(2026, 11, 10),
        stdout=out,
        stderr=err,
        random=Random(5),
    )
    return code, out.getvalue().splitlines(), err.getvalue().splitlines()


def meal_lines() -> list[str]:
    text = week48.read_text(encoding="utf-8")
    return [line for line in text.splitlines() if line.startswith(("lunch =", "dinner ="))]


week47 = folder.menu_file("2026-W47")
week48 = folder.menu_file("2026-W48")
before = week47.read_bytes()
assert run("menu", "new", "2026-W48")[0] == 0
empty = week48.read_text(encoding="utf-8")
names = ["lunch", "dinner"] * 7
stay = [f"{name} = []" for name in names[7:]]

assert run("menu", "suggest", "2026-W48") == (
    0,
    [
        "Filled 7 of 14 empty meals of 2026-W48.",
        "Left out the 6 recipes of the menu of 2026-W47.",
        "6 meals got a recipe of 2026-W47 after all, because no other recipe was left.",
        "7 meals stay empty: no other recipe is left.",
    ],
    [],
)
replay = Random(5)
picks = replay.sample(["red-braised-pork"], 1)
left_out = ["choy-sum", "cola-wings", "mapo-tofu", "rice", "tomato-egg", "tomato-egg-noodles"]
picks += replay.sample(left_out, 6)
filled = [f'{name} = ["{pick}"]' for name, pick in zip(names[:7], picks, strict=True)]
assert meal_lines() == filled + stay
assert week47.read_bytes() == before

week48.write_text(empty, encoding="utf-8")
settings = folder.settings.read_text(encoding="utf-8")
folder.settings.write_text(settings + "recent_weeks = 0\n", encoding="utf-8")
assert run("menu", "suggest", "2026-W48") == (
    0,
    ["Filled 7 of 14 empty meals of 2026-W48.", "7 meals stay empty: no other recipe is left."],
    [],
)
ids, _ = list_recipe_ids(folder)
picks = Random(5).sample(ids, 7)
filled = [f'{name} = ["{pick}"]' for name, pick in zip(names[:7], picks, strict=True)]
assert meal_lines() == filled + stay

week48.write_text(empty, encoding="utf-8")
saved = week48.read_bytes()
folder.settings.write_text(settings + "recent_weeks = -1\n", encoding="utf-8")
wrong = '"recent_weeks" must be a whole number from 0 to 52, such as 2, or 0 to leave out no week.'
run_check = 'Run "recipe-menu check" to see every problem.'
assert run("menu", "suggest", "2026-W48") == (
    1,
    [],
    ["settings.toml, recent_weeks", f"  {wrong}", run_check],
)
assert week48.read_bytes() == saved

folder.settings.write_text(settings, encoding="utf-8")
mistake = week47.read_text(encoding="utf-8").replace('["tomato-egg", ', '["tomato-eggs", ')
week47.write_text(mistake, encoding="utf-8")
relative = Path("menus", "2026-W47.toml")
assert run("menu", "suggest", "2026-W48") == (
    1,
    [],
    [f"{relative}, Monday dinner", '  Unknown recipe "tomato-eggs".', run_check],
)
assert week48.read_bytes() == saved
```

## 3. Changes to existing interfaces

F17 changes two accepted interfaces. The requirement change of the `[docs]` PR #163, merged as 9c39723, approved them: the F17 row of [requirements 4](../../requirements.md#4-features) and version 3.1 of the requirements' change log, which Troy approved on 2026-12-09. No call of an exported name of F01 to F16 breaks.

1. `suggest`: `recipe-menu menu suggest` reads the menus of the counted weeks, leaves out their recipes, takes them after all, and writes the new lines (2.1). Its usage, options, exit codes, and every output in which nothing is left out stay as F14 design 2.2 gives them. `MENU_SUGGEST_COMMAND` keeps its fields, so `COMMANDS` and the help do not change. F14 design choice 3 and the side effects of its 2.2 say that `menu suggest` reads no other menu. After F17, 2.1 gives the rule, and the approved F14 design keeps its text and its examples. The example of its 2.2 stops holding with F17, at its run for 2026-W48, which now leaves out the 6 recipes of 2026-W47. Its examples of 2.1 and 3.2 have failed on main since F15 and F16, at the 22 lines of the help and the four keys of `UNKNOWN_KEY`. A later `[docs]` PR can bring the three examples up to date, as the F16 review asked for the example of F05 design 2.3.
2. `settings`: `Settings` gets the field `recent_weeks` (3.1), and `read_settings` reads the key `recent_weeks` (3.2). Two settings are now equal when their six fields are equal. The new field comes last, with a default, so every call that gives up to five values by position keeps its meaning. The key gave `UNKNOWN_KEY` before, and the text of `UNKNOWN_KEY` for the settings now lists six keys.

These changes follow outside the design:

- The key `recent_weeks` and the field `Settings.recent_weeks` go beyond three texts of the architecture as written. The first is [architecture 5.1](../../architecture.md#51-data-files). Its first sentence gives the keys of every file as those of `docs/prototypes/example-data.md`, which has no `recent_weeks` (point B), and its row of `settings.toml` names `language`, `meals`, and `servings`, with F14's dishes and F16's editor as the only additions. The second is the row of `Settings` in [5.2](../../architecture.md#52-values), which names the fields up to F16's `editor`. The third is the row of `settings` in [3](../../architecture.md#3-modules), which says that F14 and F16 add their settings in v0.2. By point F, the Architect records `recent_weeks`, a whole number from 0 to 52 and 2 without the key, which `settings` reads and `menu suggest` uses, in those three texts. That happens in a `[docs] Change the architecture` PR that Troy approves together with this design, before the F17 mock PR.
- At F17's acceptance, the Product Manager changes `docs/prototypes/F14-suggest.run.toml` so that its data folder holds no `menus\2026-W47.toml`, as the F14 prototype says. Otherwise the real run of the F14 prototype leaves out the 6 recipes of 2026-W47 and prints other lines.
- The Test Manager changes v0.2-S01 to v0.2-S04 and v0.2-S06 and their version tests, so that they start from a suggest folder without `menus\2026-W47.toml`, before the release test of v0.3, as the v0.3 test plan says. Their check steps then expect `40 recipes`. The Test Manager also updates the F17 points of "Where the plan waits for the designs" with the words of this design.

These tests of accepted features change, and section 2 says in which PR. The list comes from reading the tests. In round 1 of the review, the whole suite on the Architect's model of F17 failed exactly these 20 tests (section 4). The Test Manager confirms the list in the test plan.

- F16-T03 compares the names of the fields of `Settings` with five names. The mock adds the sixth.
- Two F16-T04 tests, the one of the order of the problems and the one of the design's example, compare the text of `UNKNOWN_KEY` for the settings with the five keys of `unknown_key_of_five` in `tests/f16_texts.py`. Once `read_settings` reads `recent_weeks`, the text lists six keys.
- These F14 tests run `menu suggest` for a week right after 2026-W47 in a copy of the example data folder, or for 2026-W53 in a folder whose 2026-W51 and 2026-W52 have menus: F14-T01, F14-T02, F14-T03, F14-T04, F14-T05, F14-T06, F14-T08, F14-T11, F14-T14, F14-T16, F14-T17, F14-T19 in its case r7, F14-T28, F14-T31, F14-T32, F14-T33, and F14-T34. With F17, those runs leave out the recipes of those menus, so their draws, their outputs, or the files that they read differ. Four of them then stop at an error of `menus\2026-W47.toml`. F14-T01 and F14-T02 read it with settings that name only dinner, which gives `UNKNOWN_MEAL` for its Saturday lunch. Case r7 of F14-T19 empties `recipes/`, which gives `UNKNOWN_RECIPE`, `Unknown recipe "tomato-egg".`, at its Monday dinner. Some seeds of F14-T33 give settings that name only breakfast, which gives `UNKNOWN_MEAL` with the meal `dinner` first. Each of them holds with and without F17 when its folder has no menu in the two weeks before the week that it fills, for example without `menus/2026-W47.toml`.

These tests stay true. F05-T10 and F05-T11 check only that the keys of `UNKNOWN_KEY` start with `language`, `meals`, and `servings`, and F14-T23 only that the fourth key is `dishes`. The tests that build `Settings` give at most five values, so `recent_weeks` gets its default on both sides of each comparison. The other F14 tests fill weeks whose two weeks before have no menu, or stop before step 9, such as F14-T09 for a week with no empty meal. No test writes the key `recent_weeks`. `init` and `menu new` write the same files as before, so v0.1-S01, v0.1-S02, and v0.1-S13 hold.

F17 uses these interfaces as their designs give them, and changes none of them:

- F02's `BiText`, `Message`, `Plural`, and `and_list`.
- `DataFolder`, `Problem`, `Report`, `read_toml`, and `report_unknown_keys` of `datafile`, from F03 and F04.
- F04's `list_recipe_ids` and `read_recipe`.
- F05's `first_error` and `stop_at_error` in `app`.
- F06's `IsoWeek` with `of` and `dates`, `list_menu_weeks`, and `read_week_menu`, and F11's `NO_MENU`, in `menus`.
- F14's `MENU_SUGGEST_COMMAND`, `Context.random`, `read_file_text`, `parse_toml`, and the rules of F14 design 2.2 that 2.1 keeps.

### 3.1 `Settings.recent_weeks`

- Module: settings
- Purpose: The number of weeks right before a week whose menus `menu suggest` leaves out, 2 by default ([requirements 4](../../requirements.md#4-features)). `read_settings` fills it from the key `recent_weeks` (3.2), and `menu suggest` reads it (choice 1).

Signature:

```python
@dataclass(frozen=True, slots=True)
class Settings:
    language: Lang | None = None
    meals: tuple[Meal, ...] = (Meal.LUNCH, Meal.DINNER)
    servings: int = 2
    dishes: tuple[int, int, int] = (1, 1, 1)
    editor: tuple[str, ...] = ("notepad",)
    recent_weeks: int = 2

    def dishes_for(self, meal: Meal) -> int: ...
```

Parameters:

| Name | Type | Meaning | Constraints |
| --- | --- | --- | --- |
| `recent_weeks` | `int` | The number of weeks right before the week that `menu suggest` fills whose menus count. 0 leaves out no week. | A whole number from 0 to 52. Not a `bool`. |

The other fields keep their meanings and constraints (F05 design 2.2, F14 design 3.1, F16 design 3.1).

- Return value: A `Settings`. Two settings are equal when their six fields are equal, and a `Settings` is hashable. `Settings()` and every call that F01 to F16 make keep `recent_weeks` at 2.

Errors:

The errors of F05 design 2.2, F14 design 3.1, and F16 design 3.1 stay, and these come with `recent_weeks`:

| Error | When |
| --- | --- |
| `TypeError` | `recent_weeks` is not an `int`, or it is a `bool`. |
| `ValueError` | `recent_weeks` is less than 0 or more than 52. |

- Side effects: None
- Performance target: None

Example:

```python
from recipe_menu.lang import Lang
from recipe_menu.settings import Meal, Settings

defaults = Settings()
assert defaults.recent_weeks == 2
assert Settings(recent_weeks=0).recent_weeks == 0
assert Settings(recent_weeks=52) != defaults
whole = Settings(Lang.EN, (Meal.LUNCH, Meal.DINNER), 2, (1, 1, 1), ("notepad",), 2)
assert whole == Settings(Lang.EN)
assert hash(whole) == hash(Settings(Lang.EN))

Settings(recent_weeks=-1)  # raises ValueError
Settings(recent_weeks=53)  # raises ValueError
Settings(recent_weeks=True)  # raises TypeError
Settings(recent_weeks=2.0)  # raises TypeError
Settings(recent_weeks="2")  # raises TypeError
```

### 3.2 `read_settings`: the key `recent_weeks`

- Module: settings
- Purpose: Reads the optional key `recent_weeks` of `settings.toml` into `Settings.recent_weeks`, and reports its problem with its place, as for the other keys (F05 design 2.3, choice 4). `cli` and `check` call `read_settings` as before.

Signature:

```python
def read_settings(folder: DataFolder) -> tuple[Settings | None, tuple[Problem, ...]]: ...
```

Parameters:

| Name | Type | Meaning | Constraints |
| --- | --- | --- | --- |
| `folder` | `DataFolder` | The data folder. | None |

- Return value: The pair `(settings, problems)` of F05 design 2.3, F14 design 3.2, and F16 design 3.2, with these additions.
  - The file may hold the key `recent_weeks`, a whole number from 0 to 52, such as `recent_weeks = 3`. Without the key, `settings.recent_weeks` is 2.
  - The keys of the top of the file are `language`, `meals`, `servings`, `dishes`, `editor`, and `recent_weeks`, in this order. So `UNKNOWN_KEY` names "language, meals, servings, dishes, editor, and recent_weeks" and "language、meals、servings、dishes、editor 和 recent_weeks", in its form for more keys.

The place of the new problem is this:

| Place | English | Chinese |
| --- | --- | --- |
| `recent_weeks` | `recent_weeks` | `避开的周数` |

`read_settings` makes this check of `recent_weeks`. A missing key gives no problem.

| Part | Check | Problem | Place | Kind |
| --- | --- | --- | --- | --- |
| `recent_weeks` | The value is not an `int` from 0 to 52, or it is a `bool`, such as `-1`, `53`, `2.5`, `"2"`, or `true`. | `RECENT_WEEKS_NOT_0_TO_52` | `recent_weeks` | Error |

The problem of `recent_weeks` comes after those of `editor` and before the unknown keys of the top of the file.

These are the new messages of `settings`. `RECENT_WEEKS_NOT_0_TO_52` shows no number, so a value of thousands of digits never reaches F02's limit.

| Name | English | Chinese |
| --- | --- | --- |
| `RECENT_WEEKS` | `recent_weeks` | `避开的周数` |
| `RECENT_WEEKS_NOT_0_TO_52` | `"recent_weeks" must be a whole number from 0 to 52, such as 2, or 0 to leave out no week.` | `“recent_weeks”必须是 0 到 52 之间的整数，比如 2；写 0 就不避开任何一周。` |

Errors: None. `read_settings` never raises for bad data.

- Side effects: Reads `settings.toml` through `read_toml`, as before. It writes nothing.
- Performance target: None

Example:

In this example, `folder` is a `DataFolder` on a fresh copy of the example data folder `tests/data/example/`.

```python
from recipe_menu.lang import BiText, Lang
from recipe_menu.settings import Settings, read_settings


def settings_of(*lines: str) -> tuple[Settings | None, list[str]]:
    folder.settings.write_text("".join(f"{line}\n" for line in lines), encoding="utf-8")
    settings, problems = read_settings(folder)
    return settings, [problem.text(Lang.EN) for problem in problems]


assert settings_of("recent_weeks = 3") == (Settings(recent_weeks=3), [])
assert settings_of("recent_weeks = 0") == (Settings(recent_weeks=0), [])
assert settings_of("recent_weeks = 52") == (Settings(recent_weeks=52), [])

wrong = '"recent_weeks" must be a whole number from 0 to 52, such as 2, or 0 to leave out no week.'
for value in ("-1", "53", "2.5", '"2"', "true", "[2]"):
    assert settings_of(f"recent_weeks = {value}") == (None, [wrong])

keys = "language, meals, servings, dishes, editor, and recent_weeks"
settings, texts = settings_of("editor = 1", "recent_weeks = 99", "colour = 1")
assert settings is None
assert texts[1:] == [wrong, f'Unknown key "colour". The keys are {keys}.']

folder.settings.write_text("recent_weeks = 99\ncolour = 1\n", encoding="utf-8")
_, problems = read_settings(folder)
assert [problem.place for problem in problems] == [BiText("recent_weeks", "避开的周数"), None]
wrong_zh = "“recent_weeks”必须是 0 到 52 之间的整数，比如 2；写 0 就不避开任何一周。"
assert problems[0].text(Lang.ZH) == wrong_zh
keys_zh = "未知键“colour”。可用的键：language、meals、servings、dishes、editor 和 recent_weeks。"
assert problems[1].text(Lang.ZH) == keys_zh
```

## 4. Architect review

| Item | Result | Note |
| --- | --- | --- |
| Fits the module layout and the data model | Pass | The module layout fits. F17 changes only `suggest` and `settings`. `suggest` imports only `app`, `lang`, `text`, `datafile`, `catalog`, `recipes`, `settings`, and `menus`, all of them in its row of architecture 3, and it finds the weeks before with `datetime.timedelta`, a standard module (ADR-0001). So `menus`, `app`, `cli`, and `datafile` stay as they are, and architecture 4 gets no arrow. `suggest` reads the menus of the counted weeks only through `read_week_menu`, the reader that architecture 5.1 gives `menus/<week>.toml`, and it still writes only the week's file, through `replace_file`. `Settings.recent_weeks` is an `int` with a default, the last field of a frozen dataclass with `slots=True`, so the value rules of architecture 8 hold. The key `recent_weeks` and the field `Settings.recent_weeks` go beyond three texts of the architecture as written: the first sentence and the row of `settings.toml` of 5.1, the row of `Settings` of 5.2, and the row of `settings` of 3. Version 0.2 names these three texts in section 3, points to them from section 2 and choice 4, and puts their change to Troy as point F, with its recommendation. The change comes in a `[docs] Change the architecture` PR that Troy approves with this design, before the F17 mock PR, as section 5.7 of troy-mode's requirements asks. So finding 1 of round 1 is resolved. The Architect also read the rest of the architecture for other departures and found none. Section 1 holds, because F17 writes no new file and the speed limit names no target for `menu suggest`. So do the row of `menus/<week>.toml` of 5.1, the rows of `Context` and `WeekMenu` of 5.2, sections 6 and 10, the rule "Reading only what is needed" of 8, and ADR-0001 to ADR-0004, ADR-0008, and ADR-0011. The row of `suggest` in 3, "Built by F14 in v0.2", gives no rule that F17 breaks, as the row of `menus` still says "Built by F06" after F11 added `NO_MENU`. |
| Follows the error handling and naming conventions | Pass | A mistake in the menu of a counted week stops `menu suggest` at its first error through `first_error` and `stop_at_error`, with `RUN_CHECK` and exit code 1, before it writes any file. Architecture 6 says this of every command but `check`, and `check` reads the same menus with the same reader and arguments, so it reports the same error. Reading those menus with today's settings keeps to architecture 6 too. A dish in a meal that `meals` no longer names is already an error of `check`, and of `menu show` for that week, and choice 2 and the first risk say what it does to `menu suggest`. A wrong value of `recent_weeks` is a `Problem` of `read_settings` at the place `recent_weeks`. So `cli` stops every command but `check` and `init` with it, as for `dishes` and `editor`, and `Settings` raises `TypeError` and `ValueError` as for its other fields. The names follow architecture 8. `recent_weeks` is two lowercase English words joined by `_`. The ten new messages are UPPER_SNAKE constants in the `messages.py` of each module, the counts are `Plural` values, and the lists of weeks come from `and_list`. `RECENT_WEEKS_NOT_0_TO_52` follows `DISHES_NOT_1_TO_10` and shows no number. Version 0.2 changes none of these rules, and the runs of item 5 give the stop at a mistake in the menu of 2026-W47 and the error of `recent_weeks = -1` again. |
| Does not duplicate an existing interface | Pass | The weeks come from `IsoWeek.of` and `IsoWeek.dates`, the listing from `list_menu_weeks`, and the menus from `read_week_menu`. The candidates come from the reads of F14, the plurals and lists from `text`, and the stop from `stop_at_error`. F17 builds none of them again. No exported interface gives the week `k` weeks before another, so one subtraction in `suggest` copies nothing, and `menus`, which F18 changes in v0.3, stays out of F17. The ten messages are new. Point F adds no interface, because it changes only the text of the architecture. |
| Depends only on features earlier in the order | Pass | F17 uses F02's `text`, the `datafile` of F03, F04, F13, and F14, F04's `recipes`, F05's `app` and `settings`, F06's and F11's `menus`, and F14's `suggest` and `Context.random`. It changes tests of F14 and F16. Each of these features comes before F17 and is accepted on main. F05 and F14 are the hard dependencies of the F17 row, and F06 is the soft one. F17 takes nothing from F18. `datetime` is a standard module (ADR-0001), so R16 has nothing to review. `docs/rules.md` 4.1 has no P rule of type Review for the Architect. |
| Adds no hidden coupling between modules | Pass | The design writes down what `suggest` assumes of the other modules. `dates[0]` is the Monday of the week (F06 design 2.1). A counted week counts only when `list_menu_weeks` gave it. Its menu is read with the settings and the listing of recipes of the week itself, and every problem of `read_week_menu` is an error (F06 design 2.9). Choice 5 gives each call of `context.random`, so a test replays a draw on a new `Random(seed)`, and a run that leaves out nothing makes exactly F14's call. In round 1, the Architect built a model of sections 2 and 3 in a copy of the checkout outside the repository, with Python 3.13.18 on Windows. The model follows choices 1 to 7, so its runs check the rules of the design, not an implementation. In round 2, version 0.2 ran on the same model, which differs from main only in the files of `suggest` and `settings` that F17 changes. The three examples hold in both files: 24 assertions and the 5 `# raises`. In process, the model gives the lines that the design gives for v0.3-S01 to v0.3-S08, v0.3-S14, and v0.3-S19, in English and in Chinese. It also gives the kinds of recipes that the v0.3 test plan expects in the filled meals of v0.3-S01 to v0.3-S04 and v0.3-S07, and it counts 2026-W52 and 2026-W53 for 2027-W01. The first run of round 2 failed at the script's own check of the report of `check` in v0.3-S07: the script looked for the line `settings.toml, recent_weeks` without the two spaces that the report puts before it. With the two spaces, the check passes, and `check` gives exit code 1 with that error. |
| Changes an implemented interface only through the change flow | Pass | The PR changes only the two design files. F17 changes F14's accepted `menu suggest`, and F05's `Settings` and `read_settings`, through the requirement change of #163 (9c39723), which Troy approved with version 4.0 of the requirements on 2026-12-09. No call of an exported name breaks, because the new field comes last, with a default. The change of the architecture goes to Troy through point F, in its own PR (item 1). In round 1, the whole suite on the model gave 708 passed, 20 failed, and 4 deselected on Windows, where an unchanged copy gave 728 passed. The 20 failures were exactly the tests that section 3 names: F16-T03, the two F16-T04 tests, and the 17 F14 tests. Of the version tests of v0.2 that run `menu suggest`, exactly v0.2-S01 to v0.2-S04 and v0.2-S06 failed on the model, as section 3 and the v0.3 test plan say. v0.2-S05, v0.2-S07, v0.2-S08, v0.2-S15, and v0.2-S16 passed, and the eight tests of `version-tests/test_v02_suggest.py` passed on the unchanged copy. In round 2, the 63 test cases of F05-T10, F05-T11, F14, F16-T03, and F16-T04 ran again on the model. Exactly the 20 tests that section 3 names failed, and the other 43 passed, among them F05-T10, F05-T11, F14-T09, and F14-T23, which section 3 says stay true. Section 3 now holds notes 1 and 2 of round 1. It names the errors at which F14-T19 in its case r7 and F14-T33 stop, and it says that the approved F14 design keeps its examples, which a later `[docs]` PR brings up to date. |
| The summary for Troy says what the design says, and lists every point Troy decides | Pass | Findings 2 and 3 of round 1 are resolved. The summary in the brief equals the one at the top of PR #168 at b0b3bfd, as `gh pr view` gives it. troy-check's summary functions, run on that description, all pass: 875 characters in Chinese and 1,908 in English, the three parts in order, six numbered items in each with a recommendation, and no internal ID. The six items are points A to F, in their order. Each gives its options, or for points E and F its one proposal, as the template allows, and a recommendation with its reason. Item 6 asks Troy to approve the change of the architecture with this design (finding 2). The second line of "What changes for you" now quotes the left-out line for what was left out, and the after-all line for the meals that took left-out recipes (finding 3). It also says that those recipes go to the last meals (note 4), and point E shows the one-recipe form of `LEFT_OUT_OF_WEEKS` (note 3). The two risks are those of choice 2 and section 3. Note 5, not blocking: "Those recipes go to the last meals", like "the last ones get the left-out recipes" in choice 5, is exact when every empty meal gets its dishes. When meals stay empty, the left-out recipes go to the last meals that get dishes, as in v0.3-S05, where meals 2 to 7 get them and meals 8 to 14 stay empty. The rule of choice 5 and the example of 2.1 give that order exactly, so the short forms can stay. |

| Round | Issue | Resolution |
| --- | --- | --- |
| 1 | Three blocking findings. The Architect checked the 9 choices, sections 2 and 3, and points A to E against the requirements, section 5.7 of troy-mode's requirements, architecture 1, 3 to 6, 8, and 10, ADR-0003, the designs of F05, F06, F14, and F16, the F14 and F17 prototypes, the v0.3 test plan with its points for F17, the code of `suggest` and `settings` on main, and the summary. Finding 1 (item 1): the key `recent_weeks` and the field `Settings.recent_weeks` go beyond architecture 3, 5.1, and 5.2 as they are written, and section 3 plans their record as a follow-up, not as a change that Troy approves. Finding 2 (item 7): the summary does not list that point. Finding 3 (item 7): "What changes for you" quotes the left-out line where it speaks of the after-all line. The two files have the same 9 headings and 17 tables, 96 table lines with the same cell counts, and 6 code blocks, each equal to its mirror, with no control or invisible character and no template marker. `ruff format --check` passes at the repository root, where CI runs it and reads both files. Items 5 and 6 give the runs on the model. Not run: `troy-check pr`, which needs the commits and passed in CI at 87f6cfc; the model on Linux; and v0.3-S17 on the PT01 folder, whose 126 left-out recipes follow from the menus that `version-tests/pt01_folder.py` writes. Notes 1 to 4 do not block. | Changes requested. For finding 1, the Interface Designer names in section 3 the three texts that the key goes beyond as written: the first sentence and the row of `settings.toml` of architecture 5.1, the row of `Settings` of 5.2, and the row of `settings` of 3. That replaces "as earlier versions named `dishes` and `editor`". It adds a point F that puts the change to Troy with a recommendation: the Architect records `recent_weeks`, a whole number from 0 to 52 and 2 without the key, which `settings` reads and `menu suggest` uses, in those three places. That happens in a `[docs] Change the architecture` PR that Troy approves with this design, before the F17 mock PR. The requirement asks for a setting, so the point needs no second option, or it can name a change of the requirement as the other way. Under option 2 of point A, the rows name `leave_out_weeks`. For finding 2, the summary gets that item in both languages, in plain words, within 2,000 characters each. The English part has 190 characters left, so another item may need to get shorter. For finding 3, the second line of "What changes for you" says, in both languages, that the output names what was left out, such as `Left out the 6 recipes of the menu of 2026-W47.`. When meals take left-out recipes after all, the output also counts them, such as `6 meals got a recipe of 2026-W47 after all, because no other recipe was left.`. Notes 1 and 2 can go into section 3, or into the Test Manager's brief for the F17 test plan. Notes 3 and 4 can go into point E and the summary, or not. Round 2 checks the revision. |
| 2 | No blocking finding. The Architect checked version 0.2 against the three findings and four notes of round 1, in section 2, choice 4, points E and F, section 3, and the summary at b0b3bfd. The Architect also read the rest of the architecture again for other departures (item 1). On the working tree, troy-check's functions find matching headers at version 0.2, the same 9 headings and 17 tables in both files, 98 table lines with the same cell counts, and 6 code blocks, each equal to its mirror, with no template marker and no control or invisible character. `ruff format --check` and `ruff check` pass at the repository root, where CI runs them and reads both files. At b0b3bfd, CI passed troy-mode checks, troy-mode code checks, Project rules, and P02 code checks on Windows. Items 5 and 6 give the runs on the model. Not run: `troy-check pr` on the working tree, because it needs the commit; the whole suite on the model, which ran in round 1; the model on Linux; and v0.3-S17 on the PT01 folder. Note 6, not blocking: in the Chinese mirror, the last sentence of the bullet of the 17 F14 tests in section 3 reads "它们每个都能有没有 F17 都成立". "有没有 F17，它们每个都成立" would say what the English says. The English is the source, so note 6 does not block, and neither does note 5 of item 7. | Approved. Troy decides points A to F. The follow-ups #168.1 to #168.6 stay open for their later PRs, and note 6 is one more, for the Interface Designer. |

## 5. Change log

| Version | Date | Change |
| --- | --- | --- |
| 0.1 | 2026-12-10 | First draft. |
| 0.2 | 2026-12-10 | Revised for round 1 of the Architect review. Section 3 names the three texts of the architecture that the key `recent_weeks` goes beyond, and the new point F puts their change to Troy, with choice 4 and section 2 pointing to it (finding 1). Point E shows the one-recipe form of `LEFT_OUT_OF_WEEKS` (note 3). Section 3 names the errors at which F14-T19 and F14-T33 stop (note 1), says that the approved F14 design keeps its examples (note 2), and records that the Architect's model confirmed the 20 broken tests. |
| 1.0 | 2026-12-10 | Approved by Troy. |
