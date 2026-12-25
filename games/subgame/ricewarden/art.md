# 《梯田看水人》 / 棚田の水番 / Ricewarden：画面和声音怎么来的

- 样子：雨后早晨的梯田。颜色：稻绿、水蓝、泥土褐，界面是红漆闸板、靛青杉木板和稻草绳。
- 字：标题 Yuji Boku（中文 Ma Shan Zheng，英文 Potta One），数字 Potta One，正文霞鹜文楷。文字改了以后运行 `node tools/fonts.mjs games/subgame/ricewarden`。
- 界面图由 `art-tool/manifests/ricewarden.json` 画出：`node games/subgame/art-tool/draw.mjs --game ricewarden --only 名字 --wait`。
- 声音由 `art-tool/sound/briefs/ricewarden.json` 做出，见 `art-tool/sound/README.md`。

## Blender

重活都要排队，见 GUIDE.md 的 heavy.mjs。

- `blender/hill.py`：每一关一张山坡 `assets/hill/N.png` 和它的水 `wN.png`（每一格水一小块，游戏按水量改变透明度）。
- `blender/things.py`：器械、稻田、虫子和几个小标记。
- 改了 `content/hills.ts` 之后：`node check-map.mjs`（手指点得开吗），`node check-hills.mjs`（赢得了吗，水量平不平），`node blender/export.mjs > blender/hills.json`，再 `sh blender/all.sh "改过的关"`。加 `--quick` 是草稿。
- `look.ts` 和 `hill.py` 用同一个算式把山坡变成屏幕位置，两边要一起改。

## 难度

`node check-hills.mjs [从] [到] [次数] [难度 0 1 2]`。目标：轻松档手忙脚乱的人也能赢；普通档细心的人每关都能赢；困难档高手大约三次赢一次。只放水不造东西、或只造东西不管水，第 3 关起都赢不了。
