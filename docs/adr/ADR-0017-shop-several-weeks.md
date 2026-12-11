---
troy-doc: "ADR-0017"
lang: "en"
version: "1.0"
updated: "2026-12-13"
status: "Approved by Troy on 2026-12-13"
mirror: "ADR-0017-shop-several-weeks.zh-CN.md"
---

# ADR-0017: shop makes one list and one file of one or more weeks

## 1. Status

Accepted. Troy accepted it on 2026-12-13 by approving `docs/architecture.md`. Troy approved point E of the F18 design on 2026-12-10, with every recommendation of points A to E, and approved requirements 5.0 on the same day. The record is accepted when Troy approves the architecture that lists it, version 10.1.

## 2. Context

Requirements 5.0 give F18: `recipe-menu shop [WEEK...]` takes one or more weeks, at most 8 different ones, and makes one shopping list of all their menus. It saves the list as one Markdown checklist named after the weeks in time order, such as `shopping/2026-W47+2026-W48.md`. More than 8 different weeks is a usage error that reads no file and exits with code 2 (Q20). With one week, `shop` works as F13 says.

Architecture 10.0 describes the list of one week in seven places:

- Section 1: `shop` replaces "its own week's file".
- Section 3: `shopping` builds the list "from a week menu".
- 5.1: `shopping/<week>.md` is "the Markdown checklist of one week".
- 5.2: `ShoppingList` holds "the week".
- 5.3: "A `ShoppingList` comes from one `WeekMenu`".
- Section 6: "F13's `shop` may also name a file that it could not write by its full path."
- Section 8: `shop` parses "the menu".

The case of section 6 came with ADR-0009, which let F13's `shop` name a file that it could not write by its full path, and ADR-0010 kept it. F13 writes only the list file of one week, and section 5 of both records asks every later write for its own change to architecture 6. F18's `shop` writes the list file of its weeks through F13's `replace_file`. The first line of a failed save names that file by its full path, as for one week (F18 design, choice 6 and step 13 of 2.2). Read as written, the case does not cover a file that F13 never writes.

The name of the list file grows by 9 characters for each week, such as `+2026-W49`, and `replace_file` first writes the file with `.tmp` after its name. In `C:\Users\Troy\recipe-menu`, the path of the temporary file passes the 259 characters that Windows allows from 25 weeks on. Without a limit, the save then fails after `shop` read every file, with a reason of the system that does not say what to change (F18 design, choice 8). 8 weeks give a name of 74 characters, and a temporary path of 113 characters in that folder.

F18 design 1.0 adds the field `weeks` of `ShoppingList` and `build_weeks_shopping_list` to `shopping`, `weeks_date_range` to `menus`, and more names for `DataFolder.shopping_file` to `datafile`. It adds no module, no value type, and no import that architecture 3 and 4 do not allow.

## 3. Decision

- `shop` makes one shopping list and one list file of one or more ISO weeks, at most 8 different ones. The limit lives in `shop` alone, which checks it before it touches the disk. More than 8 different weeks raise a `UsageError` with exit code 2 and no hint, because the message says what to write (ADR-0008). `shopping`, `menus`, and `datafile` set no limit on the number of weeks.
- The list file is `shopping/<weeks>.md`, where `<weeks>` is the weeks in time order joined with `+`. One week keeps `shopping/<week>.md`, F13's file. `DataFolder` stays the only place that knows the file names. `shopping_file` refuses names that do not strictly increase, so each set of weeks has one file.
- `shop` replaces only the file of its weeks. The file of each single week, and of every other set of weeks, keeps its bytes.
- A `ShoppingList` holds its weeks in time order, the first of them as its `week`. Its counts, lines, and pantry ingredients cover all its weeks. It comes from one or more `WeekMenu` values of different weeks. `shopping` still reads no file, and F12's rules stay in one place, because `build_shopping_list` calls `build_weeks_shopping_list` with its one menu.
- Architecture 6: `shop` may name a file that it could not write, the list file of its weeks, by its full path. This widens the case that ADR-0009 gave F13's `shop` and that ADR-0010 kept, from the list file of one week to the list file of the weeks of `shop`. The `Problem` of `replace_file` still holds its file relative to the data folder, and every problem that a reader or a check reports keeps the relative path.
- Architecture 8: `shop` parses the menus of its weeks, and a recipe that several of them name once.

## 4. Options considered

| Option | Pros | Cons |
| --- | --- | --- |
| Option 1: one list and one file of one to 8 weeks, with the seven places of the architecture widened, and the case of section 6 given to `shop`. Chosen, as point E and option 1 of point C of the F18 design. | It meets the F18 row of the requirements as Troy approved it. One week gives F13's lines and file. No module, dependency arrow, or value type is added. The limit stops a list whose save would fail, with a message that says what to change. A failed save of several weeks gives the same three lines as for one week. | Seven places of the architecture change, and the case of section 6 widens. Each set of weeks has its own file, so a tick in one file does not show in another (F18 design, choice 6). |
| Option 2: widen the six places, and keep the case of section 6 for the list file of one week. A failed save of several weeks names its file relative to the data folder, as a problem names it. | Section 6 and ADR-0009 stay as they are. | The first line of a failed save names the list file one way for one week and another way for several. Choice 6 and step 13 of 2.2 of the F18 design change before the mock PR. |
| Option 3: no limit on the number of weeks, option 2 of point C of the F18 design. | The architecture and `shop` name no limit. | From 25 weeks in the default data folder, and from 28 weeks in every folder, the save fails after `shop` read every file, with a reason of the system. Troy chose the limit in requirements 5.0. |

## 5. Consequences

- Architecture 10.1 changes sections 1, 3, 5.1, 5.2, 5.3, 6, 8, and 10, and section 11 lists this record. Section 4 and the dependencies of section 3 do not change, so R07 checks the same arrows. ADR-0009 and ADR-0010 stay Accepted, and this record widens only the case of `shop`.
- F18 design 1.0 already follows this record: choices 2, 3, 5, 6, and 8, step 13 of 2.2, and 3.1 to 3.4. It needs no change, and neither do requirements 5.0 and the F18 prototype.
- The F18 mock PR waits for the PR of this record, as point E of the F18 design asks. The F18 test plan can check the limit at `recipe-menu shop` and at `SHOP_COMMAND.run`, and checks no limit in `build_weeks_shopping_list`, `weeks_date_range`, `ShoppingList`, or `shopping_file`.
- A change of the limit of 8 later is a change of the requirements and of `shop`, not of `shopping`, `menus`, or `datafile`. The architecture names the limit in sections 1, 3, 5.1, 5.2, 5.3, and 8, which change with it.
- A data folder whose path has more than about 170 characters can still make the path of the temporary file of 8 weeks too long for Windows. `replace_file` then gives `FAILED` with the reason of the system, and `shop` writes F13's failure lines and exits with 1, as for one week (F18 design, choice 6).
- A file of several weeks has `+` in its name. Only Troy's phone shows that Troy's sync tool and Markdown app take such a name, and the v0.3 test plan has Troy check it.
- A later command that writes a file and names it by its full path after a failure still needs its own change to architecture 6, as ADR-0009 says.
- The tests of F12 build `ShoppingList` with five fields, and the tests of F03 call `shopping_file` with one name. Both stay true. The seven tests of F13 to F16 that section 3 of the F18 design names change in a test-fix PR before the F18 mock PR, because of the line of `shop` in the help and the second week, not because of this record.

## 6. Related

- Features: F03, F06, F12, F13, F18
- Rules: None
