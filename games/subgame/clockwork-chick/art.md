# 发条小鸡：图片清单

图片都画好并用上了（提示词以 `art-tool/manifests/clockwork-chick.json` 为准）。名字写在 `main.ts` 的 `READY` 里，拿掉一个名字，那件东西就回到形状画法。`cut-ground.py` 把 `ground1.png` 切成地面图块 `soil1`～`soil3`（三种场景三种颜色）；重画地面后再运行一次。远景和近景条 `far*`、`near*` 是在花纹相同的两列之间剪断的，左右能接上；用 `--refit` 会变回混合接缝，要重新剪。`far2`、`far3` 的剪影另外调亮了一点，不然和墙面分不开。

## 共同画风（每条提示词前面都加上）

> Flat vector game art, soft rounded shapes, no outlines, gentle two-tone shading, painted tin and wooden toys in a cosy workshop at night, warm lamp light on deep teal walls, side view, clean silhouette readable at small size, original character design, no text, no letters, no numbers, no watermark.

主要颜色：墙 `#1d4b57` 到 `#478f93`，木架 `#a8683a`，架面 `#efc07c`，小鸡黄 `#ffd23f`，嘴和脚 `#ff8a3d`，发条红 `#d94b57`，齿轮金 `#ffd84a`，惊吓盒 `#3aa7a0`，刺甲虫紫 `#7b4fb3`。

## 第一批：会走动的玩具（透明背景，只画零件）

走动的角色不画动作表：每次重画的身体都会差一点，连起来会抖。身体只有一张图，脚、翅膀、发条、轮子由代码来动，受伤、下砸、翻倒也由代码转动。全部朝右，内容贴满图片四边。

| 文件 | 显示尺寸 | 提示词 |
| --- | --- | --- |
| `chick_body.png` | 48×50 | A round yellow tin body of a wind-up chick with a riveted seam down its middle, small orange beak on the right, one open eye, two small tufts on top. No key, no wing, no feet |
| `chick_foot.png` | 18×16 | One orange tin foot with a short leg, toes to the right, flat sole on the bottom edge, leg reaching the top edge |
| `chick_wing.png` | 22×15 | One small darker yellow tin wing, root at the right end, tip to the left |
| `chick_key.png` | 28×42 | A red winding key seen from the side, two round loops one above the other at the left, a short grey steel stem pointing to the right at half height |
| `mouse_body.png` | 68×34 | A grey tin mouse body with round ears, pink nose at the right and a thin pink tail at the left, flat underside. No wheels, no key |
| `beetle_body.png` | 58×42 | A purple tin beetle with three shiny steel pins standing up on its shell, gold eye at the right, flat underside. No legs |

老鼠背上的发条用 `chick_key.png` 缩小，轮子和甲虫的腿由代码画。`mouse_body` 和 `chick_key` 要一起加进 `READY`。

## 第二批：场景物件（透明背景）

| 文件 | 尺寸 | 提示词 |
| --- | --- | --- |
| `marble.png` | 40×40 | A blue glass marble with a light swirl, exactly centred, fills the picture |
| `plane.png` | 96×40 | A folded white paper plane flying to the right, seen from the side, flat top |
| `crate.png` | 48×48 | A square wooden toy crate with crossed planks, front view, fills the whole picture edge to edge |
| `jack_shut.png` | 58×40 | A closed teal jack-in-the-box with a red lid and a gold star, front view, bottom edge on the ground |
| `jack_open.png` | 64×104 | The same teal box open at the bottom of the picture, a smiling gold puppet head on a steel spring above it, red lid hanging at the left |
| `clock_off.png` `clock_on.png` | 60×76 | A round alarm clock with two bells on small feet, hands but no numbers, (dull grey / bright red with a cream face) |
| `music_box.png` | 220×100 | A wide rose-coloured music box with gold trim and a round gold platform on top, a small crank with a red knob at the right side, bottom edge on the ground |
| `sweeper.png` | 300×400 | A huge teal cleaning machine leaning to the right, two round red lamps like eyes in a dark window, a yellow and black bumper, a big round red bristle brush at the lower right edge, bottom edge on the ground |
| `gear.png` | 30×30 | A small shiny gold gear wheel with a round hole, exactly centred |
| `key.png` | 44×44 | A golden winding key with two round loops, upright, loops on top |
| `heart.png` | 40×40 | A glossy pink-red tin heart with one tiny rivet |
| `lamp.png` | 120×170 | A dark desk lamp with a bent arm, warm yellow glowing shade pointing down to the right |

## 第三批：背景

| 文件 | 尺寸 | 背景 | 提示词 |
| --- | --- | --- | --- |
| `wall1.png` | 1000×580 | 不透明 | A deep teal workshop wall at night, soft light from above, calm and empty |
| `wall2.png` | 1000×580 | 不透明 | A dark plum machine hall wall with a warm glow near the floor, calm and empty |
| `wall3.png` | 1000×580 | 不透明 | A deep blue night sky with a few small stars, no moon, calm and empty |
| `far1.png` | 1680×460 | 透明 | Dark teal shelves with silhouettes of toys, two warm hanging lamps, left and right edges match so it repeats |
| `far2.png` | 1680×460 | 透明 | Dark plum silhouettes of big gear wheels and small lit windows, left and right edges match so it repeats |
| `far3.png` | 1620×460 | 透明 | Dark blue silhouettes of toy towers with pointed roofs and small lit windows, left and right edges match so it repeats |
| `near1.png` `near2.png` `near3.png` | 1680×330 | 透明 | Large soft silhouettes of building blocks and balls, one flat dark colour (`#143541` / `#312133` / `#131940`), left and right edges match so it repeats |

木架、铅笔桥、升降台、传送带、图钉和装饰积木的长度会变，继续用形状画。

## 封面

| 文件 | 尺寸 | 提示词 |
| --- | --- | --- |
| `cover.png` | 1280×720 | The round yellow tin wind-up chick with a big red key in its back leaping to the right over wooden toy crates on a workshop shelf at night, golden gears in an arc in front of it, a huge teal cleaning machine with red lamp eyes and a round brush close behind, warm hanging lamps, calm empty space in the upper left for a title |
