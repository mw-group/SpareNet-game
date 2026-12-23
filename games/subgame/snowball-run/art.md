# 《滚雪球》 / ころころ雪だま / Snowball Run: pictures

The cover for the site does not go into the game.

| file | size | transparent | what |
| --- | --- | --- | --- |
| cover.png | 1280×720 | no | A huge white snowball rolling down a snowy slope towards the viewer's right, smashing through a wooden fence, planks flying; behind it a smaller snowball slips through a narrow stone gate with golden bells; pine trees with snow on both sides, a small village with red and blue roofs at the bottom of the slope where a snowman's head with a black top hat, carrot nose and red scarf waits on a post; clear blue morning sky, calm empty space in the upper left for a title. Soft rounded toy-like 3D shapes, clear bright light, no people, no text, no letters, no logo, no border. Original design. |

Card colours: `#3f8fe6` (morning sky) and `#e4593f` (village red).

## 打磨：整个游戏的样子

- 晴天的雪坡和山村。颜色：雪白、冰蓝、毛线红、铃铛金。
- 字：标题和大数字用 Cherry Bomb One（中文标题站酷快乐体，日文标题 Mochiy Pop One，因为 Cherry Bomb One 没有汉字），按钮和说明用霞鹜文楷。文字改了以后运行 `node tools/fonts.mjs games/subgame/snowball-run`。
- 按钮是毛线织的（红）和冰做的（蓝），成绩板和小牌是积着雪的木板，数字前面有雪人、铃铛、门、栅栏、冰面的小图标。
- 特效：撞碎栅栏飞出木屑和雪粉，穿过石门铃铛撒金光，长大时一圈雪粉，热气处冒白气，滚进大门时撒彩点，标题和选关下着小雪。原来的镜头震动去掉了。
- 不震动画面，不快速闪烁，每个特效都短。
- 样子写在 `skin.ts`，特效在 `effects.ts`，按钮和面板在 `panel.ts`。

图片（提示词在 `../art-tool/manifests/snowball-run.json`）：`btn-main`、`btn-side`、`tile`、`panel`、`plaque`、`bar`、`star`、`ic-snowman`、`ic-bell`、`ic-gate`、`ic-fence`、`ic-ice`、`map-bg`、`w-flake`、`w-powder`。`w-splash`、`w-foam`、`w-glint`、`w-drop` 与《潮光》相同，是白色特效图，颜色由游戏上。

## 模型（Blender）

- 雪坡、雪球、栅栏、冰墙、木箱、石墙、铃铛、松树、村子、大门、雪人头：`blender/slope.py`；共用的做法在 `../art-tool/blender/`。名字带 `Go` 的是“够大了能撞开”的绿旗样子。
- 重做：`/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P games/subgame/snowball-run/blender/slope.py -- fence fenceGo --look 预览图文件夹`，不写名字就全部重做；结果写进 `assets/*.glb`，再重新编译。
- 雪橇上的雪人头：`blender/rider.py` → `rider.glb`（网格 man、sledge；动作 ride / cheer / shock）。他沿着雪球走过的路跟在后面，撞开栅栏时欢呼，雪球被撞时吓一跳，到终点从雪橇跳到身体上。
- 会动的地方：转弯时雪球向外甩雪，贴着边时雪堆把雪弹回来；大小跨过一档时雪球鼓一下、亮一圈；大墙倒下时旁边的松树摇一摇、落雪。

## 声音

标题和选关是 `hut`，滑坡是 `slope`。连着碰铃铛时 `bell1` 到 `bell6` 升高；雪球长大一档时响 `grow`。

声音由 Codex 按 `../art-tool/sound/briefs/snowball-run.json` 里写的需求设计，全部由 `sound/make.py` 算出来，没有素材。改需求或要求改进：`../art-tool/sound/README.md`。播放用 `sounds.ts` 的 `hear()`，常响的音效有几个变化，自动换着放。
