# 《纸船竞渡》 / 紙ふねレース / Paper Boats: pictures

The 3D models come from Blender, see the end of this file.
Only the cover for the site is still to be drawn. It does not go into the game.

| file | size | transparent | what |
| --- | --- | --- | --- |
| cover.png | 1280×720 | no | Four small folded white paper boats racing down a bright blue garden stream towards the viewer, seen from low above the water, each boat with a coloured rim and a tiny flag: in front the red one with a round red ladybird as its sailor, behind it a blue one with a snail, a yellow one with a bee and a green one with a caterpillar. White foam and drops fly up, a grey pebble and a green lily pad with a pink flower lie in the water, giant grass blades, daisies and red mushrooms with white dots stand on both banks, a warm ray of sunlight falls on the water. Calm clear sky in the upper left for a title. Soft rounded toy-like 3D shapes, clear bright light, no people, no text, no letters, no logo, no border. Original design. |

Card colours: `#2b6f86` (stream) and `#ef5b45` (ladybird red).

## 打磨：整个游戏的样子

- 夏天的小溪和折纸。颜色：深水蓝绿、纸白、竹黄、纸船红。
- 字：标题和大数字用 Potta One（中文标题 Ma Shan Zheng），按钮和说明用霞鹜文楷。文字改了以后运行 `node tools/fonts.mjs games/subgame/paper-boats`。
- 按钮是折起四角的厚纸，关卡卡片是毛边水彩纸，成绩板是麻绳扎的竹框，得分和提示写在细竹边的小牌里，进度条是一截竹筒。
- 特效：撞到溅起一圈水花，船尾留下水沫，冲进急流有水雾，晒太阳时冒白气，滑过荷叶和名次上升时有光点，到终点撒纸屑，得星时星星依次落下。
- 不震动画面，不快速闪烁，每个特效都短。
- 样子写在 `skin.ts`，特效在 `effects.ts`，按钮和面板在 `panel.ts`。

图片（提示词在 `../art-tool/manifests/paper-boats.json`）：`btn-main`、`btn-side`、`tile`、`panel`、`plaque`、`bar`、`star`、`ic-drop`、`map-bg`。`w-splash`、`w-foam`、`w-glint`、`w-drop` 与《潮光》相同，是白色特效图，颜色由游戏上。

## 模型（Blender）

- 四种颜色的纸船（每只三个湿度）、四位小船员、鸭子、石头、荷叶荷花、岸上的花草蘑菇、瓶盖、灯笼、终点彩旗：`blender/garden.py`；共用的做法在 `../art-tool/blender/`。水面、河岸、急流和光要跟着小溪弯，所以在 `look.ts` 里做。
- 重做：`/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P games/subgame/paper-boats/blender/garden.py -- duck crew1 --look 预览图文件夹`，不写名字就全部重做；结果写进 `assets/*.glb`，再重新编译。
