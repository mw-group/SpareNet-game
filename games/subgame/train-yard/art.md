# 《玩具调车场》图片说明

画面全部是图片，提示词以 `art-tool/manifests/train-yard.json` 为准；显示尺寸写在 `look.ts` 的 `SIZES` 里，文件做成 3 倍大（整屏背景按画出来的大小）。火车和车厢一律头朝右、从正上方看，因为它们会转弯。

- 弯轨由直轨弯出来：重画 `wood.png` 或 `gold.png` 以后运行 `python3 make-colours.py` 和 `node make-curves.mjs`，这样接头总能对齐。
- 蓝、黄、绿、紫的车头、车厢、车站、圆牌和按钮由红色的那一张换色得到，五种颜色的形状完全一样；白色记号（圆点、圆环、加号、两点、横条）、暗星和暗心也由程序做：重画红色图、`star.png` 或 `heart.png` 以后运行 `python3 make-colours.py`。
- 颜色之外每列火车都有记号，分不清颜色的人也能玩。
- 画平的底板（毡布、木板）时，画风那一句不能提玩具，否则会把玩具画上去。
- 粒子写在 `effects.ts`：短，不闪。画风：上漆的木头和软毡布，光从左上来。用户的要求：不闪烁、不快速晃动、镜头不震。

## 封面（给网站用，不进游戏）

| 文件 | 尺寸 | 透明 | 提示词 |
| --- | --- | --- | --- |
| cover.png | 1200×675 | 否 | Curving wooden toy railway tracks on a pale green felt mat, seen from above at a slight angle, a long red toy train with many waggons rolling over a crossing, a short blue toy train waiting at a small red signal, three square toy stations in red, blue and yellow, round toy trees, soft daylight, empty space on the left for a title, no people, no text. |

封面不接上面的画风段。卡片颜色：`#e5484d`（火车红）和 `#cfe8c9`（浅绿）。

## 声音

一首曲子 `yard`。

声音由 Codex 按 `../art-tool/sound/briefs/train-yard.json` 里写的需求设计，全部由 `sound/make.py` 算出来，没有素材。改需求或要求改进：`../art-tool/sound/README.md`。播放用 `sounds.ts` 的 `hear()`，常响的音效有几个变化，自动换着放。
