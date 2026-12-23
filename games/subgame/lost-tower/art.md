# 《失物魔王塔》东西是怎么做的

- 图片：`../art-tool/manifests/lost-tower.json` 里每张图有一条说明，用 `node games/subgame/art-tool/draw.mjs --game lost-tower --only 名字 --wait` 由 Codex 画。原图留在工具那边，`assets/` 里是裁好的。
- 声音：`../art-tool/sound/briefs/lost-tower.json` 写着每首曲子、每个音效要做什么，由 Codex 写程序算出来；`install.mjs lost-tower` 装进 `assets/sfx/` 并改写 `sounds.ts`。
- 字体：改了文字以后运行 `node tools/fonts.mjs games/subgame/lost-tower`。
- 数值和地图：`beasts.ts`、`floors.ts`、`rules.ts`。改完一定运行
  - `node check-plans.mjs`：地图有没有走不到的地方、绕得过去的门、对不上的楼梯；
  - `node check-tower.mjs 80`：三种难度从一层打到顶，看还剩多少血、大魔王要掉多少血；
  - `node check-warning.mjs`：明明还有路，纸鸟却说没有路的情况，应该是 0 次。
- 剧情：人物对话在 `story.ts`，信、首领的话、结局在 `letters.ts`。有小鸟脚印的信是公主写的，句句是真；有扣子印的是大魔王冒充的，句句帮倒忙。改信时别让真信说错话。
