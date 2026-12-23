# 《接星星》：什么是用什么做的

| 内容 | 做法 | 重做 |
| --- | --- | --- |
| 图片（`assets/*.png`、`cover.png`） | Codex 画，提示词在 `../subgame/art-tool/manifests/meteor.json` | `node games/subgame/art-tool/draw.mjs --game meteor --only 名字 --redo` |
| 小熊 | 一张图 12 格：站、换气、闭眼、高兴、跑 4 格、冲刺、受伤、欢呼、坐下 | 同上，名字 `bear` |
| 音乐和音效（`assets/sfx`） | Codex 写程序算出来（`sound/make.py`），要求在 `../subgame/art-tool/sound/briefs/meteor.json` | `compose.mjs meteor`，再 `install.mjs meteor --into games/meteor` |
| 字体 | `fonts.json`，改了文字后重新裁 | `node tools/fonts.mjs games/meteor` |
| 星座 | `pictures.ts` 里的线，星星沿着线均匀排开 | 直接改 |
| 关卡 | `rules.ts` 的 `NIGHTS` | 改完跑 `node games/meteor/check-nights.mjs` |

图片的文件是屏幕大小的 3 倍，小熊的图是 2 倍。
