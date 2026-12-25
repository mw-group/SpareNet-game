# 《菜市场足球》素材清单

## 图片（Codex 画）

提示词都在 `art-tool/manifests/market-kickabout.json`，用 `node games/subgame/art-tool/draw.mjs --game market-kickabout` 画。

- 界面：三种按钮、菜单按钮、面板、比分牌、四个摊位徽章、传球／射门／快跑图标、奖杯 `cup`、旧靴子 `cup-off`
- 封面 `cover.png`
- 球场贴图在 `blender/tex/`：四块招牌、两扇窗、石板地。它们先烘焙进 `yard.glb`，不单独放进游戏。

## 模型（Blender 做）

脚本在 `blender/`，不带窗口运行，写进 `assets/`：

| 脚本 | 做出来的东西 |
| --- | --- |
| `people.py` | 四个摊位各四个人（0 号是守门员），带全部动作；后面写名字就只做那几个 |
| `yard.py` | 整个球场，光影一起烘焙；`-- --quick` 很快但颗粒粗，只用来看样子 |
| `ball.py` | 拼布皮球 |
| `flat.py` | 球网、影子、石板地 |

## 声音（Codex 写程序算出来）

给 Codex 的说明在 `art-tool/sound/briefs/market-kickabout.json`，声音在 `assets/sfx/`，什么时候放哪个写在 `sounds.ts`。

## 检查

- `node check-match.mjs`：电脑对电脑，三档强度、进球数、存取比赛状态
- `node check-people.mjs`：三种水平的人对三档电脑（游戏里只用最强一档，`rules.ts` 的 `STRENGTH`）。改了 `rules.ts` 就跑一遍
