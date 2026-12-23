# 《回铃岛》素材清单

## 图片（Codex 画）

提示词都在 `art-tool/manifests/answer-isle.json`，用 `node games/subgame/art-tool/draw.mjs --game answer-isle` 画。

- 界面：红、蓝两种木牌按钮，帆布面板 `panel`，长条木牌 `plaque`
- 图标（每张 4×3 格）：作物 `ic-crops`、材料和杂物 `ic-goods`、鱼 `ic-fish`、收藏品 `ic-curios`、装饰 `ic-decor`、人物头像 `ic-faces`；每格的顺序写在 `look.ts`
- 封面 `cover.png`

## 模型（Blender 做）

脚本在 `blender/`，不带窗口运行，写进 `assets/`，然后用 `art-tool/blender/pack.py` 压缩：

| 脚本 | 做出来的东西 |
| --- | --- |
| `land.py` | 四个季节的整座岛；高度和小路来自 `make-world.mjs` 写出的 `world.json`，改了 `map.ts` 的地形要先跑它 |
| `props.py` | 树、花草、石头、房屋、菜地、十二种作物 |
| `things.py` | 码头、桥、渡轮、铃和铃架、漂流物等 |
| `decor.py` | 十二种可以买的装饰 |
| `people.py` | 主角和八个人，带动作 |

## 声音（Codex 写程序算出来）

给 Codex 的说明在 `art-tool/sound/briefs/answer-isle.json`，声音在 `assets/sfx/`，什么时候放哪个写在 `sounds.ts`。

## 检查

- `node --experimental-strip-types --no-warnings check-days.mjs 6`：用规则连玩几周，包括天数短、隔很久才来、把时钟往回拨。改了 `rules.ts` 或 `data.ts` 就跑一遍
