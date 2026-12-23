# 《积木高尔夫》图片说明

画面全部是图片，提示词以 `art-tool/manifests/toybox-golf.json` 为准；显示尺寸写在 `look.ts` 的 `SIZES` 里，文件做成 3 倍大（整屏背景按画出来的大小）。

- 墙、水、蜂蜜、磁带、坑、传送带、门、面板和按钮每洞大小都不同：图切成九块拉伸，四边不变形，边宽写在 `EDGES` 里，要和清单里的 `skin` 一致。
- 墙上的圆粒是单独的图 `stud-*`，按墙的大小排开；场地四周的外框也用黄色积木拼成。
- 四颗球的球身必须一样大，缩小后一眼就能分清。磁球滚动时会转。
- 绿、蓝、紫、黄按钮和暗星不画：重画 `btn-red.png` 或 `star.png` 以后运行 `python3 make-colours.py`。
- 粒子写在 `effects.ts`：场地很亮，所以大多用实色，只有金色发光；短，不闪。
- 画风：亮面塑料积木和软布，光从左上来。用户的要求：不闪烁、不快速晃动、镜头不震。
- 小火车的原图更细长，去掉空边后手工压成 190×58 的画布；不要用 `--refit` 重做它。

## 封面（给网站用，不进游戏）

| 文件 | 尺寸 | 透明 | 提示词 |
| --- | --- | --- | --- |
| cover.png | 1200×675 | 否 | A miniature golf course built from bright red, blue, yellow and green plastic toy bricks on a cream floor, seen from above at a slight angle, a honey covered golf ball rolling towards a hole with a small red flag, a blue water puddle, an amber honey puddle, a small orange toy train, a pink toy drum, soft daylight, empty space on the left for a title, no people, no text. |

封面不接上面的画风段。卡片颜色：`#2f86e0`（积木蓝）和 `#ffc42e`（积木黄）。

## 声音

一首曲子 `toys`。

声音由 Codex 按 `../art-tool/sound/briefs/toybox-golf.json` 里写的需求设计，全部由 `sound/make.py` 算出来，没有素材。改需求或要求改进：`../art-tool/sound/README.md`。播放用 `sounds.ts` 的 `hear()`，常响的音效有几个变化，自动换着放。
