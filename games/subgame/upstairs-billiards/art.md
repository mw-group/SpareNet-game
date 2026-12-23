# 《二楼台球房》素材清单

## 图片（Codex 画）

提示词都在 `art-tool/manifests/upstairs-billiards.json`，用 `node games/subgame/art-tool/draw.mjs --game upstairs-billiards` 画。

- 界面：`btn-red` `btn-gold` `btn-green` `btn-menu` `btn-view` `panel` `plate` `cue-gauge` `chalk` `trophy`
- 人物：`face-mina` `face-gan` `face-ryo` `face-you` `face-guest`
- 标题背景 `bg-title`，封面 `cover.png`
- 房间贴图在 `blender/tex/`：两扇窗、黑板、钟、两张海报、两幅画、地毯、墙纸。它们先烘焙进 `room.glb`，不单独放进游戏。

## 模型（Blender 做）

脚本在 `blender/`，不带窗口运行，写进 `assets/`：

| 脚本 | 做出来的东西 |
| --- | --- |
| `balls.py` | 16 颗球 |
| `table.py` | 球桌、四种颜色的台呢、吊灯 |
| `room.py` | 整个房间 |
| `cues.py` | 四支球杆 |
| `flat.py` | 球的小图标、影子、白球击球点 |

加 `-- --quick` 很快，但是颗粒粗，只用来看样子。

## 声音（Codex 写程序算出来）

给 Codex 的说明在 `art-tool/sound/briefs/upstairs-billiards.json`，声音在 `assets/sfx/`，什么时候放哪个写在 `sounds.ts`。

## 检查

- `node check-rules.mjs`：八球、九球规则
- `node check-balls.mjs`：球的物理，同一杆每次结果都一样
- `node check-puzzles.mjs`：30 道花式球题都能打成，同时算出示范 `assets/ways.json`
