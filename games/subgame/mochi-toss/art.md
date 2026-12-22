# 年糕投石：图片清单

现在的画面全部用形状画，图片到位后逐项替换。换图方法：图片放进 `assets/`，再把文件名（不带 .png）加进 `look.ts` 的 `READY`，没加的继续用形状。表里是显示尺寸；普通图片画成 3 倍，天空、远山和草地画成 2 倍。道路、木板、柱子、绳子长短不一，一直由代码画。

## 共同画风（每条提示词后面都加上）

> Flat vector game art, soft rounded shapes, no outlines, gentle two-tone shading, clean silhouette readable at small size, original design, no text, no letters, no numbers, no watermark. Only this object, no people, no scenery.

主要颜色：年糕 `#fffaf0`，木板 `#f0bd72`，道路 `#b9793f`，柱子 `#7d5136`，木箱 `#d9734e`，石头 `#8b8fa3`，灯笼 `#ef4b3f`，便当盒 `#2f2437` 和 `#c93a3a`，围巾 `#3e8fb0`，竹子 `#8fae4f`。

## 第一批：角色和物件（透明背景，内容贴满图片四边）

| 文件 | 显示尺寸 | 提示词 |
| --- | --- | --- |
| `ball.png` | 36×36 | One perfectly round white rice ball seen from the front, a small dark green seaweed rectangle at its lower middle, two black dot eyes, two pink cheeks, exactly centred, fills the picture |
| `mochi_air.png` | 32×32 | One round smooth white mochi with two black dot eyes and two pink cheeks, exactly centred, fills the picture |
| `mochi.png` | 48×26 | One soft white mochi pressed flat and wide on a surface, slightly drooping at both ends, two black dot eyes and two pink cheeks on top half |
| `mochi_side.png` | 40×34 | One soft white mochi stuck to a surface below it, round on top, wider where it sticks, two black dot eyes and two pink cheeks |
| `stone.png` | 48×48 | One round grey stone ball with two narrow dark eyes and a straight mouth, one light spot at the upper left, exactly centred, fills the picture |
| `lantern.png` | 52×62 | One round red Japanese paper lantern with black caps at top and bottom, warm glow inside, thin horizontal ribs |
| `box.png` | 40×40 | One square orange wooden crate seen straight from the front, round knob in the middle, fills the picture edge to edge |
| `lunchbox.png` | 96×66 | One open black and red lacquered lunch box cut open towards the viewer, high right wall and low left wall, small yellow and green balls inside at both ends, empty round space in the middle |
| `rabbit.png` | 60×84 | One white rabbit standing on its hind legs, blue scarf, both long ears up, seen from the side facing right |
| `arm.png` | 84×24 | One thin green bamboo rod lying horizontally with a small brown wooden cup at its right end |
| `tower.png` | 96×200 | One narrow wooden scaffold tower with crossed beams and a flat platform on top, seen straight from the front |

## 第二批：背景（铺满，不透明；远山透明背景）

| 文件 | 显示尺寸 | 提示词 |
| --- | --- | --- |
| `sky1.png` `sky2.png` `sky3.png` | 1000×580 | Plain evening sky with a few flat clouds, in even bands of colour, (warm orange / violet dusk / blue-green moonlight), no sun, no moon |
| `hills1.png` `hills2.png` `hills3.png` | 1000×260 | Three rows of soft round hills one behind the other, left and right edge fit together, (terracotta / dark violet / teal green), top edge transparent |
| `moon.png` | 220×220 | One large pale yellow full moon with a very soft glow, exactly centred |
| `grass.png` | 1000×60 | One flat strip of green grass with a straight upper edge, left and right edge fit together |

## 封面

`cover.png` 1280×720：A white rabbit with a blue scarf on a wooden tower at the left has just thrown a round white mochi, which stretches and glues a tilting wooden bridge to a post; a small round rice ball with a seaweed patch rolls over the bridge towards an open red lunch box at the right, warm orange evening sky, big pale moon, soft hills, calm empty space at the upper middle for a title.
