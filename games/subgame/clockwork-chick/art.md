# 发条小鸡：图片清单

现在的画面全部用形状画，图片到位后逐项替换。换图方法：图片放进 `assets/`，再把文件名（不带 .png）加进 `main.ts` 的 `READY`，没加的继续用形状。表里是显示尺寸；普通图片画成 3 倍，精灵表和背景固定 2 倍（精灵表按像素切格，必须正好 2 倍）。

## 共同画风（每条提示词前面都加上）

> Flat vector game art, soft rounded shapes, no outlines, gentle two-tone shading, painted tin and wooden toys in a cosy workshop at night, warm lamp light on deep teal walls, side view, clean silhouette readable at small size, original character design, no text, no letters, no numbers, no watermark.

主要颜色：墙 `#1d4b57` 到 `#478f93`，木架 `#a8683a`，架面 `#efc07c`，小鸡黄 `#ffd23f`，嘴和脚 `#ff8a3d`，发条红 `#d94b57`，齿轮金 `#ffd84a`，惊吓盒 `#3aa7a0`，刺甲虫紫 `#7b4fb3`。

## 第一批：主角和小怪（透明背景）

精灵表：每格同样大小，从左到右、从上到下排列，脚底贴在每格底边往上 4 像素（2 倍图里是 8 像素）的同一条线上，各格角色大小一致、水平位置一致，全部朝右。

| 文件 | 单格显示尺寸 | 格数（列×行） | 整张像素 | 内容 |
| --- | --- | --- | --- | --- |
| `chick.png` | 80×72 | 4×4 | 640×576 | 第 1 行：站立 2 格、下砸（缩成一团脚朝下）、受伤。第 2、3 行：跑步 8 格循环。第 4 行：上升、下落、滑翔 2 格（翅膀张开，上、下） |
| `mouse.png` | 72×52 | 4×1 | 576×104 | 发条老鼠走路 4 格 |
| `beetle.png` | 68×52 | 4×1 | 544×104 | 刺甲虫走路 3 格、第 4 格仰面朝天 |

- `chick.png`：A round yellow tin wind-up chick with a riveted seam down its middle, small orange beak and feet, tiny wings, and a large red winding key with two round loops in its back. Same chick in every frame.
- `mouse.png`：A grey tin wind-up mouse on small wheels, round ears, pink nose, thin pink tail, small red winding key on its back.
- `beetle.png`：A purple tin beetle with three shiny steel pins standing up on its shell, gold eye, short black legs.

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
