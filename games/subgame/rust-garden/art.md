# 铁锈花园：图片清单

现在的画面全部用形状画，图片到位后逐项替换。换图方法：图片放进 `assets/`，再把文件名（不带 .png）加进 `main.ts` 的 `READY`，没加的继续用形状。表里是显示尺寸；普通图片画成 3 倍，精灵表和背景固定 2 倍（精灵表按像素切格，必须正好 2 倍）。

## 共同画风（每条提示词前面都加上）

> Flat vector game art, soft rounded shapes, no outlines, gentle two-tone shading, bright morning light in an overgrown glasshouse, friendly rusty garden machines, side view, clean silhouette readable at small size, original character design, no text, no letters, no watermark.

主要颜色：温室薄荷绿 `#8fd3d6` 到 `#d3f2e2`，叶绿 `#6fbf4a`，铁锈橙 `#cf5a2e`，钢灰 `#5b6b78`，草帽黄 `#f6d57e`，牛仔蓝 `#2f6fe0`，豌豆黄绿 `#d9ff5e`。敌人子弹是桃红 `#ff2f6d`，图片里不要大面积用这个颜色。

## 第一批：主角和小机器（透明背景）

精灵表：每格同样大小，从左到右、从上到下排列，脚底贴在每格底边往上 4 像素（2 倍图里是 8 像素）的同一条线上，各格角色大小一致、水平位置一致。主角朝右，机器朝右。

| 文件 | 单格显示尺寸 | 格数（列×行） | 整张像素 | 内容 |
| --- | --- | --- | --- | --- |
| `hero.png` | 96×96 | 4×4 | 768×768 | 第 1 行：站立 2 格、趴下、受伤。第 2、3 行：跑步 8 格循环。第 4 行：上升、下落、举手庆祝 2 格 |
| `roller.png` | 72×60 | 4×1 | 576×120 | 小除草车：轮子转动 4 格 |
| `walker.png` | 80×88 | 4×1 | 640×176 | 两脚剪刀机：走路 4 格 |
| `drone.png` | 80×64 | 2×1 | 320×128 | 飞行洒水机：螺旋桨 2 格 |

- `hero.png`：A young gardener with short black hair under a wide straw hat, white shirt, green sleeves, blue dungarees, brown boots. Both hands empty and held forward at chest height as if holding a tool. Same person in every frame. No gun in the picture.
- `roller.png`：A small rusty orange lawn-mower robot on four dark wheels, one round yellow eye, short exhaust pipe.
- `walker.png`：A rusty orange robot with a round boiler body, one round yellow eye, two thin steel legs and a pair of garden shears as its arm, pointing right.
- `drone.png`：A flying orange watering robot, one wide propeller on top, round body, yellow eye, small brass spout below.

主角手里的种子炮由程序单独画并旋转，所以人物图里不能有枪。

## 第二批：武器、道具和场景物件（透明背景）

| 文件 | 尺寸 | 提示词 |
| --- | --- | --- |
| `gun.png` | 64×32 | A toy-like green seed cannon, brass ring at the muzzle, muzzle on the right edge, grip in the middle, side view |
| `turret.png` | 64×64 | A squat garden sprinkler turret on a dark steel base, round rusty head, no barrel |
| `pod.png` | 64×48 | A plump green pea pod with two small white leaf wings, two peas visible |
| `seed_pollen.png` `seed_walnut.png` `seed_vine.png` | 44×44 | A round dark green badge with a cream rim showing (a yellow pollen puff / a brown walnut / a bright green vine shoot) |
| `heart.png` | 40×40 | A glossy pink-red heart with one small leaf |
| `plant.png` | 120×190 | A tall climbing plant with broad leaves and two pink flowers |
| `pot.png` | 64×72 | A terracotta flower pot with a small round shrub |
| `pipe.png` | 72×200 | A vertical boiler pipe with brass joints and one round gauge without numbers |
| `flag_off.png` `flag_on.png` | 48×100 | A thin wooden garden stake, (with a closed sprout on top / with a bright pink open flower and two leaves on top) |

## 第三批：两台大机器（透明背景）

| 文件 | 尺寸 | 提示词 |
| --- | --- | --- |
| `boss1.png` | 240×170 | A huge rusty orange hedge-cutting tractor on caterpillar tracks, facing right, one large red round lamp eye low at the front, dark steel turret and chimney on top, feet line at the bottom edge |
| `boss1_saw.png` | 72×72 | A round steel saw blade with a red centre, seen from the side, exactly centred |
| `boss2.png` | 260×150 | A wide steel watering machine hanging from a ceiling rail, one large red round lamp eye in the middle, brass bolts, spray nozzle below, symmetrical |
| `boss2_pod.png` | 72×72 | A round rusty orange lamp pod with a yellow glowing eye and a small brass nozzle below, symmetrical |

## 第四批：背景

| 文件 | 尺寸 | 背景 | 提示词 |
| --- | --- | --- | --- |
| `sky1.png` | 1000×580 | 不透明 | Pale mint morning sky seen through the roof of a large glasshouse, thin white frame lines, calm and empty |
| `sky2.png` | 1000×580 | 不透明 | Dark plum boiler room wall with faint warm glow, calm and empty |
| `far1.png` | 1560×420 | 透明 | A row of soft mint-green round hedges and glasshouse arches, left and right edges match so it repeats |
| `far2.png` | 1600×420 | 透明 | A row of dark plum boilers, big gears and round lit furnace windows, left and right edges match so it repeats |
| `near1.png` | 1710×330 | 透明 | A row of teal-green palm leaves and ferns, left and right edges match so it repeats |
| `near2.png` | 1820×330 | 透明 | A row of dark red-brown pipes and valves, left and right edges match so it repeats |

地面、走道、升降台、蒸汽、水柱和子弹尺寸会变，继续用形状画。

## 封面

| 文件 | 尺寸 | 提示词 |
| --- | --- | --- |
| `cover.png` | 1280×720 | The gardener with the straw hat leaping to the right inside a bright overgrown glasshouse, firing glowing green peas from a green seed cannon at a huge rusty hedge-cutting tractor with one red lamp eye, petals and gears flying, calm empty space in the upper left for a title |

## 跑步动作怎么保持稳定

`hero.png` 重新画过之后要运行一次 `python3 steady-run.py`：把跑步各格按头和胸对齐，再换成同一个上半身，只有腿在动，手一直握在种子炮上。跑步用第 4、10、5、6、7 格（从 0 数起），换帧跟着走过的距离，不跟时间。
