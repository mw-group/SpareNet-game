# 《深夜屋台》图片清单

现在画面全部由程序用形状画出来，没有图片也能玩。图片做好后放进 `assets/`，再在 `main.ts` 的 `IMAGES` 里加一行（例如 `food0: 'food0.png'`），那一样东西就换成图片，其余的不受影响。

表里的尺寸是显示尺寸，写在 `main.ts` 的 `sizeOf` 里；文件本身做成 3 倍大，手机上才清楚。画布四边按显示尺寸留 2 像素空白，主体居中。

## 共同的画风（每条提示词前面都加上这一段）

> Flat, rounded, hand-painted mobile game icon. Soft warm light from the upper left, thick simple shapes, clean edges, no outline, no text, no logo, no border, no shadow on the ground. Cosy Japanese late-night food stall mood. Original design, not resembling any existing character or brand.

## 第一批：食材和特殊食材（最影响手感，先做）

六种食材靠轮廓和颜色两样来区分，所以轮廓不能画得相近。

| 名字 / 文件 | 尺寸 | 透明 | 提示词 |
| --- | --- | --- | --- |
| `food0` / food0.png | 80×80 | 是 | A single ripe red tomato, perfectly round, small green leaf crown on top. |
| `food1` / food1.png | 80×80 | 是 | A single fried egg seen from above, wide soft white shape, big glossy yellow yolk. |
| `food2` / food2.png | 80×80 | 是 | A single white rice ball with softly rounded corners and a dark seaweed strip at the bottom. |
| `food3` / food3.png | 80×80 | 是 | A bundle of three upright green leeks tied with a pale straw band, tall narrow silhouette. |
| `food4` / food4.png | 80×80 | 是 | A single golden-orange fried shrimp lying diagonally, tail at the upper right. |
| `food5` / food5.png | 80×80 | 是 | A single glossy purple aubergine lying diagonally, green cap at the upper left, tip at the lower right. |
| `pot` / pot.png | 86×86 | 是 | A round black iron cooking pot seen from the front, golden glowing stew, two small puffs of steam. |
| `skewer-row` / skewer-row.png | 90×90 | 是 | One horizontal bamboo skewer across the full width with a soft golden glow, nothing else, middle kept thin so an ingredient behind it stays visible. |
| `skewer-col` / skewer-col.png | 90×90 | 是 | 不用单独出图：把 skewer-row.png 转 90 度。 |
| `ember` / ember.png | 92×92 | 是 | A ring of glowing orange charcoal embers with small sparks, empty transparent centre. 画在食材后面。 |

## 第二批：障碍

| 名字 / 文件 | 尺寸 | 透明 | 提示词 |
| --- | --- | --- | --- |
| `ice1` / ice1.png | 88×88 | 是（半透明） | A thin rounded square sheet of clear ice, very transparent, a few white highlights and one small crack. |
| `ice2` / ice2.png | 90×90 | 是（半透明） | A thick rounded square block of blue ice, half transparent, strong white highlights. |
| `crate1` / crate1.png | 88×88 | 是 | A small square wooden market crate seen from the front, light brown planks, one diagonal brace. |
| `crate2` / crate2.png | 90×90 | 是 | The same wooden crate, darker, reinforced with two grey metal bands. |

## 第三批：客人

每位客人两张：等菜的表情（`guest`）和吃到菜的表情（`happy`）。两张的姿势、位置、大小要完全一样，只换表情，所以第二张用第一张当参考图来改。半身，正面，底边是平的，因为下半截会被柜台挡住。

| 名字 / 文件 | 尺寸 | 透明 | 提示词 |
| --- | --- | --- | --- |
| `guest0` `happy0` | 200×270 | 是 | Bust portrait of a tired young office worker in a navy suit and red tie, short black hair. |
| `guest1` `happy1` | 200×270 | 是 | Bust portrait of an adult woman in a teal knitted sweater, shoulder-length brown hair, small pink hair clip. |
| `guest2` `happy2` | 200×270 | 是 | Bust portrait of a kind grandfather, white hair at the sides, blue headband, brown work jacket. |
| `guest3` `happy3` | 200×270 | 是 | Bust portrait of a black cat sitting upright like a customer, golden eyes, red scarf. |
| `guest4` `happy4` | 200×270 | 是 | Bust portrait of a festival drummer, blue happi coat with a plain white collar, red and white twisted headband. |

表情写法：`guest` 用 calm, waiting, small closed mouth；`happy` 用 delighted, eyes bright, open smiling mouth。

## 第四批：封面（给网站用，不进游戏）

| 文件 | 尺寸 | 透明 | 提示词 |
| --- | --- | --- | --- |
| cover.png | 1200×675 | 否 | A tiny Japanese food stall glowing at night, red and cream striped awning, two paper lanterns, a black cat with a red scarf at the counter, tomato, fried egg, rice ball, leek, fried shrimp and aubergine floating in a row above the counter with small sparks, deep purple night behind, empty space at the upper left for a title. |

卡片颜色：`#d8432f`（灯笼红）和 `#241a3f`（夜空紫）。

## 现在用上了哪些（12-23）

- 已换成图片：`food0`～`food5`、`pot`、`guest1` `guest2` `guest4`、`happy1` `happy2` `happy4`，还有封面 cover.png。
- 图片没问题，但不用：`ember`。炭火圈会被食材挡住，几乎看不见，改用程序画的亮橙色圆盘。
- 内容不对、要重画：`skewer-row` `skewer-col` `ice1` `ice2` `crate1` `crate2` `guest0` `happy0` `guest3` `happy3`。
- 0 号和 3 号客人没有图片时，由 4 号和 2 号代替（`main.ts` 的 `STAND_IN`）；重画好以后，在 `IMAGES` 里加上，再把 `STAND_IN` 清空。

## 第四批：界面、背景、菜、粒子（打磨）

画风见 `style.md`。这一批的画风写在每条提示词里，不用上面那段共同画风。完整提示词在 `../art-tool/manifests/midnight-yatai.json`。

| 名字 | 是什么 | 显示尺寸 |
| --- | --- | --- |
| `bg-street` | 夜巷背景，三个画面共用 | 760×1400 |
| `stall-back`、`awning`、`counter` | 摊子的后墙、遮阳棚、柜台 | 760×320、780×130、780×64 |
| `title-stall` | 标题画面的整辆摊车 | 700×600 |
| `frame`、`cell`、`pick` | 棋盘托盘（九宫格）、格子、选中框 | 240×240、92×92、104×104 |
| `lantern`、`lantern-off` | 亮的和灭的灯笼 | 120×150 |
| `order`、`dish-plate` | 订单纸、食材下面的碟子 | 352×226、92×92 |
| `panel`、`sign` | 面板（九宫格）、标题招牌（九宫格） | 360×360、460×112 |
| `btn-red`、`btn-gold`、`btn-indigo`、`btn-green`、`btn-pause` | 按钮（前四个九宫格） | 270×92、76×76 |
| `star`、`star-off`、`hand` | 星星、没得到的星星、教学的手 | 120×120、100×120 |
| `stick-row`、`stick-col` | 串（粗一些，代替 skewer-row/col） | 104×104 |
| `dish0`～`dish9` | 十道做好的菜 | 170×130 |
| `p-ice`、`p-wood`、`p-steam`、`p-petal` | 粒子：冰碴、木屑、蒸汽、花瓣 | 44、44、96、40 |

## 声音

声音由 Codex 按 `../art-tool/sound/briefs/midnight-yatai.json` 里写的需求设计，全部由 `sound/make.py` 算出来，没有素材。改需求或要求改进：`../art-tool/sound/README.md`。播放用 `sounds.ts` 的 `hear()`，常响的音效有几个变化，自动换着放。
