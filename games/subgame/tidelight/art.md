
## 打磨：整个游戏的样子

- 傍晚的海和灯笼光。颜色：深海蓝 #14213d、帆布蓝 #1a2a4c、奶白 #fffaf0、灯光金 #ffd98a、珊瑚红 #e2624a、海玻璃青 #1d5a72、潮水 #58cfe2。
- 字：标题用行书（中文 Zhi Mang Xing）和粗明体（日文、英文 Kaisei Tokumin），数字用 Kaisei Tokumin，按钮和说明用霞鹜文楷。文字改了以后运行 `node tools/fonts.mjs games/subgame/tidelight`。
- 按钮是镶铜边的海玻璃，成绩板和目标板是缝线的帆布配绳结，上方的数字放在珐琅小牌里，提示写在一条帆布上，前面带小图标。
- 特效都在 `effects.ts`：拿到光像点亮一盏小灯；落水是一圈水花；撞到是珊瑚色的光和木屑；泡泡破开；拿到道具有它自己的颜色；灯塔点亮时光铺开整个海湾；潮水近了，画面下边溅起水沫；新纪录时飘下光点。
- 不震动画面，不快速闪烁，每个特效都短。
- 样子写在 `look.ts`，按钮、面板和得分显示在 `panels.ts`。

图片（提示词在 `../art-tool/manifests/tidelight.json`）：
`btn-main`、`btn-side`、`panel`、`plaque`、`bar`、`banner`（九宫格）；`ic-light`、`ic-tide`、`ic-lamp`、`ic-shell`、`ic-bubble`、`ic-kite` 是小图标；`w-splash`、`w-foam`、`w-glint`、`w-drop` 是白色特效图，颜色由游戏上。

## 模型（Blender）

- 主角 `blender/kid.py`（带骨骼，动作 stand / run / cheer / jump / slide / stumble / fly / caught），道路、障碍、礼物、海上景物 `blender/props.py`；共用的做法在 `../art-tool/blender/`（sculpt.py 做圆润的，forge.py 做有棱角的）。
- 重做一个：`/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P games/subgame/tidelight/blender/props.py -- crab --look 预览图文件夹`，不写名字就全部重做；结果写进 `assets/*.glb`，再重新编译。
- 半透明和发光的东西（水面、气泡、光晕、影子、灯塔光束）仍在 `models.ts` 里用简单形状拼。
- 会动的地方：起跳和换道时向反方向扬沙，每一步有一点沙，落地屈膝；被撞时踉跄三步；拿到礼物、点亮灯塔时举起一只手跑；船被踩到会沉一下并溅水；渔网从下面滑过时晃动；螃蟹在孩子靠近时举起钳子（动作 snap）。

## 声音

标题和结算是 `shore`，跑的时候是 `run`。脚步声跟着孩子真正的步子；连着捡光时 `light1` 到 `light6` 升高。

声音由 Codex 按 `../art-tool/sound/briefs/tidelight.json` 里写的需求设计，全部由 `sound/make.py` 算出来，没有素材。改需求或要求改进：`../art-tool/sound/README.md`。播放用 `sounds.ts` 的 `hear()`，常响的音效有几个变化，自动换着放。
