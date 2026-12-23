# 《六面小镇》 / 六面タウン / Six-Sided Town: pictures

The game is complete without pictures: `look.ts` builds every 3D model from simple parts.
Only the cover for the site is still to be drawn. It does not go into the game.

| file | size | transparent | what |
| --- | --- | --- | --- |
| cover.png | 1280×720 | no | A small toy cube planet floating in a clear blue sky with soft white clouds, seen from one corner so that three sides show, each side a square grid of tiles: the top side meadow green, one side sandy yellow, one side pink. On the green side a tiny postman in a blue uniform and blue cap pushes a brown parcel with a red ribbon over the edge towards the yellow side; round trees stand up from the green side, cactuses stick out sideways from the yellow side, cherry trees stick out sideways from the pink side; a red balloon on a string marks a red doormat. Calm empty sky in the upper left for a title. Soft rounded toy-like 3D shapes, clear bright light, no text, no letters, no logo, no border. Original design. |

Card colours: `#5a4a9c` (violet) and `#8fd45f` (meadow green).

## 打磨：整个游戏的样子

- 邮局和信件。颜色：天空蓝、邮戳紫、信封米色、邮筒红。
- 字：标题和大数字用 Mochiy Pop One（中文标题 站酷快乐体），按钮和说明用霞鹜文楷。文字改了以后运行 `node tools/fonts.mjs games/subgame/six-sided-town`。
- 主按钮是邮筒红的珐琅牌，关卡卡片是邮票（四种票面颜色），成绩板是航空信封的红蓝边，下方三个按钮用图标：退一步、重来、看背面。
- 挡住时谁挡的谁有反应：树歪一下掉叶子（每面颜色不同），栅栏晃，水面起波纹，推不动的包裹和它后面的东西都顶一下；写在 `globe.ts` 的 `bump()`、`alive()`。
- 平时：树随风轻摆，送到的包裹上气球慢慢摆，站着五秒后邮递员会四处看或招手；退一步时大家滑回原位。
- 特效：走路有小尘土，推箱子落地有灰，箱子落水溅水花并变成桥，包裹送到后光圈、彩纸和星点，门打开时有亮点，翻过棱边有星光。
- 不震动画面，不快速闪烁，每个特效都短。
- 样子写在 `skin.ts`，特效在 `effects.ts`，按钮和面板在 `panel.ts`。

图片（提示词在 `../art-tool/manifests/six-sided-town.json`）：`btn-main`、`btn-side`、`tile`、`panel`、`plaque`、`star`、`ic-undo`、`ic-again`、`ic-look`、`ic-parcel`、`map-bg`。`w-splash`、`w-foam`、`w-glint`、`w-drop` 与《潮光》相同，是白色特效图，颜色由游戏上。

## 模型（Blender）

- 邮递员 `blender/man.py`（带骨骼，动作 stand / walk / push / cheer，以及只播一次的 over 翻过棱边、bump 被挡住后扶帽子、wave 招手、look 四处看），地面、树、房子、包裹、箱子、按钮、栅栏、云 `blender/town.py`；共用的做法在 `../art-tool/blender/`。
- 重做：`/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P games/subgame/six-sided-town/blender/town.py -- crate --look 预览图文件夹`，不写名字就全部重做；结果写进 `assets/*.glb`，再重新编译。
- 每一面的地面在 `look.ts` 里用这些小模型拼成一个模型（吃舞台灯光）。

## 声音

标题和选关是 `sky`，关卡里是 `town`。

声音由 Codex 按 `../art-tool/sound/briefs/six-sided-town.json` 里写的需求设计，全部由 `sound/make.py` 算出来，没有素材。改需求或要求改进：`../art-tool/sound/README.md`。播放用 `sounds.ts` 的 `hear()`，常响的音效有几个变化，自动换着放。
