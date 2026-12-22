# 狐火夜祭：图片清单

现在的画面全部用形状画，图片到位后逐项替换。换图方法：图片放进 `assets/`，再把文件名（不带 .png）加进 `main.ts` 的 `READY`，没加的继续用形状。文件放在 `assets/`，表里是显示尺寸；文件可以更大（普通图片任意倍数，精灵表固定 2 倍，见 `main.ts` 的 `SIZE` 和 `SHEET_SCALE`）。

## 这个游戏该有的样子（打磨时按这一页检查）

**一句话**：夏夜庙会，所有东西都像拿在手里的庙会物件：漆器、和纸、麻绳、旧木头、灯笼光。

- **材质**：按钮是朱漆或靛蓝漆的漆块，金边，有厚度；面板是黑漆木框夹深蓝和纸；提示牌是挂麻绳的旧木板；计数牌是两头圆的黑漆小牌。没有纯色圆角方块。
- **颜色**：夜靛 `#1d1840`、朱红 `#d9343f`、灯火 `#ffb84d`、金 `#e8bf6a`、狐火青 `#6fe7ff`。绿色只属于草和萤火，青色只属于狐火，玩家一眼能认出来。
- **字**：标题像毛笔写在灯笼上的字，圆头、有粗细变化，奶白字、深色描边、下面压一层朱红影；按钮和数字用同一种圆润手写感的粗体；长句子用清楚的正文字。
- **光**：灯笼光是一整片柔和的光，没有一圈一圈的边，随灯火变小，只缓慢呼吸。

| 时刻 | 感觉 | 画面 |
| --- | --- | --- |
| 狐火跳 | 轻、冷、往上提 | 脚下一圈青色光环张开，五六片火苗向下散开再往上飘，身后拖一条渐细的青色尾迹 |
| 落地 | 软 | 两侧贴地的一小撮尘土和两三根草叶，落得越高越多 |
| 踩妖怪 | 脆、有弹性 | 一次白光、几道向外的光丝，妖怪化成一团紫烟和纸片 |
| 点亮石灯笼 | 暖、慢慢铺开 | 光从灯窗涨满，火星往上飘两秒，地面也亮一下 |
| 吃到萤火虫 | 小而清楚 | 一点黄绿光飞进灯笼，灯笼亮一下 |
| 拿到面具 | 珍贵 | 金色光环加慢慢落下的金粉 |
| 受伤 | 看得懂、不吓人 | 灯火抖出几点火星，屏幕轻轻一震 |
| 到达鸟居 | 盛大 | 大灯笼亮起、光浪扫过画面，花瓣雨和远处的烟花 |

## 共同画风（每条提示词前面都加上）

> Flat vector game art, soft rounded shapes, no outlines, gentle two-tone shading, warm lantern light against a deep indigo summer night, Japanese village festival mood, side view, clean silhouette readable at small size, original character design, no text, no letters, no watermark.

主要颜色：夜空 `#0d1030` 到 `#472d6b`，狐狸 `#ff9140`，奶白 `#fff4e0`，朱红 `#e0344b`，灯火 `#ffb84d`，狐火 `#6fe7ff`，萤火 `#d8ff7a`，草地 `#6f9a5c`。

## 第一批：主角和妖怪（透明背景）

精灵表：每格同样大小，从左到右、从上到下排列，角色朝右，脚底贴在每格底边往上 4 像素的同一条线上，各格角色大小一致。

| 文件 | 单格尺寸 | 格数（列×行） | 内容 |
| --- | --- | --- | --- |
| `fox.png` | 128×96 | 4×4 | 第 1 行：站立 2 格、眨眼、坐下。第 2、3 行：跑步 8 格循环。第 4 行：起跳、最高点、下落、受伤 |
| `umbrella.png` | 72×80 | 4×1 | 伞妖：蹲、跳起、空中、被踩扁 |
| `moth.png` | 72×56 | 4×1 | 飞蛾：翅膀上、中、下、被踩扁 |

- `fox.png`：A small orange fox on four short legs, cream belly, muzzle and tail tip, short red scarf, holding a thin wooden stick in its mouth with a small round paper lantern hanging in front. Same fox in every frame.
- `umbrella.png`：A mischievous paper umbrella spirit, purple canopy, one big round eye, small red tongue, single wooden leg.
- `moth.png`：A pale blue-grey night moth with one red eye spot on each wing, seen from the front, slightly grumpy.

狐狸的灯笼亮度随剩余灯火变化，这一层由程序叠加，图里的灯笼画成中等亮度即可。

## 第二批：场景物件（透明背景）

| 文件 | 尺寸 | 提示词 |
| --- | --- | --- |
| `stall_red.png` `stall_blue.png` `stall_orange.png` `stall_green.png` | 150×140 | A small wooden festival food stall, front view, striped cloth roof in (red / blue / orange / green) and cream, flat top edge, one glowing paper lantern, sweets on the counter |
| `lamp_off.png` `lamp_on.png` | 60×96 | A Japanese stone lantern, front view, (dark window / warm glowing window) |
| `drum.png` | 72×44 | A low red festival drum seen from the side, cream drum skin on top |
| `spikes.png` | 48×44 | Three short sharpened bamboo stakes standing in the ground |
| `lift.png` | 144×48 | A wooden plank seen from the side with three paper lanterns hanging below, middle one red |
| `torii.png` | 250×205 | A vermilion torii gate with a large unlit paper lantern hanging in the middle |
| `torii_lantern_on.png` | 54×64 | The same large paper lantern, brightly lit |
| `mask.png` | 48×48 | A white fox festival mask with red markings, front view |
| `firefly.png` | 40×40 | A single yellow-green glowing firefly light, soft halo |
| `pine.png` | 130×180 | A small stylised pine tree with three rounded layers, dark teal green |
| `bamboo.png` | 110×290 | A group of three tall bamboo stems with a few leaves, dark green |
| `lantern_a.png` `lantern_b.png` | 28×34 | A small round paper lantern, (amber / red), glowing |

## 第三批：背景

| 文件 | 尺寸 | 背景 | 提示词 |
| --- | --- | --- | --- |
| `sky.png` | 1400×900 | 不透明 | Indigo to violet night sky with a few stars, no moon, empty lower half |
| `moon.png` | 240×240 | 透明 | A large pale yellow full moon with a soft halo, the disc itself takes up only 40% of the picture width |
| `hills.png` | 1890×320 | 透明 | A long row of rounded dark blue hills, left and right edges match so it repeats |
| `town.png` | 2160×360 | 透明 | Silhouettes of old Japanese town roofs with a few small warm windows, edges match so it repeats |

## 第四批：打磨用的地面、界面和特效图

清单和提示词在 `../art-tool/manifests/kitsunebi.json`，从 `ground` 起。

- 地面 `ground`：左右相接的长条，草边和泥土画在一起，按 48 像素一格取用，底部渐变到 `#1f1734`，再往下由代码接同一种颜色。
- 布棚 `awning_*`、木牌 `sign`、界面 `ui_*`：四边贴满，中间留空，可以拉长。
- 鸟居 `torii_on` 和 `torii` 同一位置，点亮时换图。
- 前景 `reeds`，草丛 `tuft`、绣球 `hydrangea`、石头 `rocks` 只做装饰。
- 特效 `fx_flame`、`fx_petal`；光、烟、火星用引擎自带的。

## 封面

| 文件 | 尺寸 | 提示词 |
| --- | --- | --- |
| `cover.png` | 1280×720 | The orange fox with the red scarf leaping to the right across festival stall roofs, its paper lantern trailing blue foxfire, big full moon, strings of lanterns, fireflies, empty calm sky in the upper left for a title |

封面里不要出现文字，标题由网站叠加。

## 跑步动作怎么保持稳定

画图工具每一格都是重新画的，头和尾巴的位置各不相同，连起来看会抖。`fox.png` 重新画过之后要运行一次 `python3 steady-run.py`：把跑步各格按头对齐，再换成同一个上半身，只有腿在动。跑步各格的先后顺序在 `main.ts` 的 `run0` 到 `run5`，换帧跟着走过的距离，不跟时间。
