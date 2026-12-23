# 扫雷：画面和声音怎么来的

- 格子（翻开的石面、数字、釉面瓷片、旗、雷）：`blender/cells.py` 渲染，每种一张 132 像素，光都从左上来。
  `node ../art-tool/heavy.mjs /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P blender/cells.py -- [名字] [--quick]`
- 封面、桌面、按钮、面板：`../art-tool/manifests/minesweeper.json`，用 `draw.mjs --game minesweeper --only 名字 --wait` 重画。
- 声音：`../art-tool/sound/briefs/minesweeper.json`，程序在 `sound/make.py`，`install.mjs` 装入。
- 字体：`/usr/bin/python3` 有 fonttools，跑 `tools/fonts.mjs` 时要让它排在 PATH 前面。
- 规则检查：`node check.mjs`，自动玩几百盘，看第一下是否翻开一片、“不用猜”的盘面是否真的不用猜、提示有没有说错。
