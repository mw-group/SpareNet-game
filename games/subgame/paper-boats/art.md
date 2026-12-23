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
- 船员用两片叶子当桨：划水、转弯时一边刹一边划、湿透了缩着头慢划、被撞时举桨后仰、有人超过时转头看、冲线后举桨欢呼。船被撞会歪一下再摆回来；荷叶被船压下去；鸭子被撞会扑翅膀掉毛；撞岸飞草屑；跟在别人船后有亮线；第一名冲线时彩旗晃动。
- 特效：撞到溅起一圈水花，船尾留下水沫，冲进急流有水雾，晒太阳时冒白气，滑过荷叶和名次上升时有光点，到终点撒纸屑，得星时星星依次落下。
- 不震动画面，不快速闪烁，每个特效都短。
- 样子写在 `skin.ts`，特效在 `effects.ts`，按钮和面板在 `panel.ts`。

图片（提示词在 `../art-tool/manifests/paper-boats.json`）：`btn-main`、`btn-side`、`tile`、`panel`、`plaque`、`bar`、`star`、`ic-drop`、`map-bg`。`w-splash`、`w-foam`、`w-glint`、`w-drop` 与《潮光》相同，是白色特效图，颜色由游戏上。

## 模型（Blender）

- 四位小船员和鸭子带骨骼：`blender/crew.py`（同样的命令，换成这个文件名）。船员动作 wait / row / left / right / cold / cheer 循环，hit / glanceL / glanceR 播一次；鸭子 swim 循环，flap 播一次。什么时候播哪个写在 `water.ts` 的 `crew()` 和 `react()`。
- 四种颜色的纸船（每只三个湿度）、石头、荷叶荷花、岸上的花草蘑菇、瓶盖、灯笼、终点彩旗：`blender/garden.py`；共用的做法在 `../art-tool/blender/`。水面、河岸、急流和光要跟着小溪弯，所以在 `look.ts` 里做。
- 重做：`/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P games/subgame/paper-boats/blender/garden.py -- rock pad --look 预览图文件夹`，不写名字就全部重做；结果写进 `assets/*.glb`，再重新编译。

## 声音

标题和选关是 `garden`，比赛是 `stream`。自己的船每划一下响一次 `row`（`water.ts`），标题画面里不响。

声音由 Codex 按 `../art-tool/sound/briefs/paper-boats.json` 里写的需求设计，全部由 `sound/make.py` 算出来，没有素材。改需求或要求改进：`../art-tool/sound/README.md`。播放用 `sounds.ts` 的 `hear()`，常响的音效有几个变化，自动换着放。

## 几个人一起玩

- 菜单里四位船员的头像 `face0`–`face3` 由 `blender/faces.py` 从船员模型拍成，换了船员要重跑：`/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P games/subgame/paper-boats/blender/faces.py`。
- 同一台设备 2 人：`water.ts` 把画面分成上下两半，各跟一条船；面对面坐时上半边倒过来，那一半的文字（`hud.ts`）和特效也倒过来。
- 网上 2 到 4 人：座位号就是船号，空位由电脑划。`link.ts`：每台机器只算自己的船，电脑的船和离开、断线的人的船由房主那台算；位置每秒发约 18 次，别人的船按最后的速度往前推算再慢慢对准；每秒另发一次可靠的位置，刷新网页后从那里接着划；到终点的时间用可靠消息发，每条船以第一条为准，所以各台的名次一样。
- 几个人比赛时四条船并排出发，不算星星，也不进排行榜。一个人的八条小溪没有变。
