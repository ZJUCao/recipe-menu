# Prototype: shop for several weeks

Feature: F18, in v0.3. A PowerShell session in Windows Terminal, in the week of 2026-W47, so `this` is 2026-W47 and `next` is 2026-W48. The data folder holds the example data in `example-data.md`, with `menus\2026-W47.toml`, and this menu for 2026-W48:

```toml
# 2026-W48: 23 to 29 November 2026
week = "2026-W48"

[monday]
lunch = []
dinner = ["red-braised-pork", "choy-sum", "rice"]

[tuesday]
lunch = []
dinner = []

[wednesday]
lunch = []
dinner = []

[thursday]
lunch = []
dinner = ["tomato-egg", "rice"]

[friday]
lunch = []
dinner = []

[saturday]
lunch = []
dinner = []

[sunday]
lunch = []
dinner = []
```

## How the two weeks add up

2026-W47 alone gives the list of the F13 prototype. 2026-W48 adds 2 meals and 5 dishes, each of 2 servings.

| Line | Where it comes from |
| --- | --- |
| 番茄 900 g | 600 g in 2026-W47, + `tomato-egg` 300 g |
| 菜心 2 kg | 1.5 kg in 2026-W47, + `choy-sum` 1 斤 = 500 g |
| 葱 8 根 | 5 in 2026-W47, + `red-braised-pork` 2 + `tomato-egg` 1 |
| 姜 9 片 | 6 in 2026-W47, + `red-braised-pork` 3 |
| 大蒜 14 瓣 | 11 in 2026-W47, + `choy-sum` 3 |
| 五花肉 500 g | `red-braised-pork` 1 斤 |
| 鸡蛋 8 个 | 5 in 2026-W47, + `tomato-egg` 3 |
| 大米 960 g | 640 g in 2026-W47, + `rice` 160 g × 2 |
| 冰糖 30 g | `red-braised-pork` |
| The other lines | As in 2026-W47 alone. |
| Left out | 食用油, 盐, 糖, 生抽, and 花椒 are in the pantry. |

## In English

```text
PS> recipe-menu shop this next
Shopping list for 2026-W47 and 2026-W48, 16 to 29 November 2026: 6 meals, 14 dishes

Vegetables and fruit
  Tomato          900 g
  Choy sum        2 kg
  Scallion        8 stalks
  Ginger          9 slices
  Garlic          14 cloves
Meat and seafood
  Pork belly      500 g
  Minced pork     100 g
  Chicken wings   1 kg
Eggs, dairy, and tofu
  Egg             8 pieces
  Tofu            1 block
Rice, flour, and oil
  Rice            960 g
  Noodles         200 g
Seasonings
  Rock sugar      30 g
  Doubanjiang     15 ml
  White pepper    to taste
Other
  Cola            2 cans

Not on the list, because they are in the pantry: Cooking oil, Salt, Sugar, Soy sauce, Sichuan pepper

Saved C:\Users\Troy\recipe-menu\shopping\2026-W47+2026-W48.md
```

## In Chinese

```text
PS> recipe-menu shop this next --lang zh
2026-W47 和 2026-W48 购物清单，2026年11月16日至29日：6 餐，14 道菜

蔬菜水果
  番茄         900 g
  菜心         2 kg
  葱           8 根
  姜           9 片
  大蒜         14 瓣
肉类水产
  五花肉       500 g
  猪肉末       100 g
  鸡翅中       1 kg
蛋奶豆制品
  鸡蛋         8 个
  豆腐         1 块
米面粮油
  大米         960 g
  面条         200 g
调味品
  冰糖         30 g
  郫县豆瓣酱   15 ml
  白胡椒粉     适量
其他
  可乐         2 罐

常备，不用买：食用油、盐、糖、生抽、花椒

已保存 C:\Users\Troy\recipe-menu\shopping\2026-W47+2026-W48.md
```

## The saved file

`shopping\2026-W47+2026-W48.md` after the Chinese run. A run in English writes the same list in English. Each run replaces the file of the same weeks, and leaves `shopping\2026-W47.md` and `shopping\2026-W48.md` as they are. Typing `recipe-menu shop next this`, or one of the weeks twice, gives the same list and the same file.

~~~markdown
# 2026-W47 和 2026-W48 购物清单

2026年11月16日至29日：6 餐，14 道菜。

## 蔬菜水果

- [ ] 番茄 900 g
- [ ] 菜心 2 kg
- [ ] 葱 8 根
- [ ] 姜 9 片
- [ ] 大蒜 14 瓣

## 肉类水产

- [ ] 五花肉 500 g
- [ ] 猪肉末 100 g
- [ ] 鸡翅中 1 kg

## 蛋奶豆制品

- [ ] 鸡蛋 8 个
- [ ] 豆腐 1 块

## 米面粮油

- [ ] 大米 960 g
- [ ] 面条 200 g

## 调味品

- [ ] 冰糖 30 g
- [ ] 郫县豆瓣酱 15 ml
- [ ] 白胡椒粉 适量

## 其他

- [ ] 可乐 2 罐

常备，不用买：食用油、盐、糖、生抽、花椒
~~~

## One week has no menu

The example data has no menu for 2026-W49. `shop` saves nothing.

```text
PS> recipe-menu shop this 2026-W49
There is no menu for 2026-W49. Run "recipe-menu menu new 2026-W49" to create it.
PS> $LASTEXITCODE
1
```
