# 《七把钥匙到天亮》东西是怎么做的

- 模型：`../art-tool/models/np-*.json` 是给 Codex 的说明，用 `node games/subgame/art-tool/model.mjs` 做（Codex 用 Blender），收下的成品和脚本在同名文件夹里。
- `node make-house.mjs` 把它们拼进旅馆：每个房间不动的东西合成一块，会变的东西每种样子各一块（`<地方>|<样子>`），写出 `assets/*.glb` 和 `house.ts`。改了 `plan.ts` 里的家具、`spots.ts` 或任何模型以后都要运行。七位客人是三个人物换了衣服颜色；关着的窗玻璃在这里调暗。
- 墙、地、天花板和灯光由 `place.ts` 按 `plan.ts` 的平面图搭，每种“哪些灯亮着”第一次用到时算一次。
- 图片：`art/list.py` 生成 `../art-tool/manifests/night-porter.json`，用 `draw.mjs --game night-porter` 由 Codex 画；门牌数字是 `art/numbers.py`。
- 声音：`../art-tool/sound/briefs/night-porter.json`，由 Codex 写程序算出来，`install.mjs night-porter` 装进 `assets/sfx/`。装好以后四个循环声（radio、wind、hearth、ticks）要再转成单声道 22 kHz，不然包会大很多。
- 字体：改了文字以后运行 `node tools/fonts.mjs games/subgame/night-porter`。
- 改了 `plan.ts`、`spots.ts`、`rules.ts` 以后运行 `node check-night.mjs 10`：每件事都要走得到、摸得着；全做对的人三种难度都要能走到天亮；乱来的人不能赢。
