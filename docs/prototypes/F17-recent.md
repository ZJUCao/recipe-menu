# Prototype: suggest without recent dishes

Feature: F17, in v0.3. A PowerShell session in Windows Terminal. The data folder holds the 40 recipes of the F14 prototype, with the example data's `menus\2026-W47.toml`. The settings give each meal 1 dish, and they give no number of weeks, so `menu suggest` leaves out the recipes of the 2 weeks before the week it fills.

## Enough other recipes

The weeks before 2026-W48 are 2026-W46, which has no menu, and 2026-W47, whose menu holds 6 recipes. 34 other recipes are left for 14 meals.

```text
PS> recipe-menu menu new 2026-W48
Created C:\Users\Troy\recipe-menu\menus\2026-W48.toml for 23 to 29 November 2026:
7 days with lunch and dinner, all empty.
Add recipe IDs to the meals, then run "recipe-menu check".

PS> recipe-menu menu suggest 2026-W48
Filled 14 empty meals of 2026-W48.
Left out the 6 recipes of the menu of 2026-W47.
No recipe appears twice in the week.
Run "recipe-menu menu show 2026-W48" to see the week.
To swap a dish, empty its meal in menus\2026-W48.toml, then run "recipe-menu menu suggest 2026-W48" again.
```

## Too few other recipes

The menus of 2026-W48 and 2026-W49 each hold 14 dishes, one in each meal, 28 different recipes in all. Only 12 other recipes are left for the 14 meals of 2026-W50, so 2 meals get a recipe of 2026-W48, the earlier of the two weeks.

```text
PS> recipe-menu menu new 2026-W50
Created C:\Users\Troy\recipe-menu\menus\2026-W50.toml for 7 to 13 December 2026:
7 days with lunch and dinner, all empty.
Add recipe IDs to the meals, then run "recipe-menu check".

PS> recipe-menu menu suggest 2026-W50
Filled 14 empty meals of 2026-W50.
Left out the 28 recipes of the menus of 2026-W48 and 2026-W49.
2 meals got a recipe of 2026-W48 after all, because no other recipe was left.
No recipe appears twice in the week.
Run "recipe-menu menu show 2026-W50" to see the week.
To swap a dish, empty its meal in menus\2026-W50.toml, then run "recipe-menu menu suggest 2026-W50" again.
```

## Too few other recipes, in Chinese

The same data folder, with the menu of 2026-W50 empty again.

```text
PS> recipe-menu menu suggest 2026-W50 --lang zh
已为 2026-W50 填好 14 个空餐。
避开了 2026-W48 和 2026-W49 菜单里的 28 个菜谱。
有 2 餐还是用了 2026-W48 的菜谱，因为没有别的菜谱可选了。
这一周里没有重复的菜谱。
运行“recipe-menu menu show 2026-W50”查看这一周。
要换掉一道菜，就在 menus\2026-W50.toml 里清空它那一餐，然后再运行“recipe-menu menu suggest 2026-W50”。
```

## No weeks left out

With 0 weeks in the settings, `menu suggest` chooses from every recipe, as in v0.2, and its output is the output of the F14 prototype, without the line "Left out ...".
