# 点灯太鼓 / ともし太鼓 / Lantern Drums

夏夜山坡小镇的灯笼祭。灯笼顺着两根绳子滑向大鼓，踩着拍子敲亮它们，巷子从漆黑变得满是灯火。横屏 960×540，一个人，或两个人并排。

## 玩法

- 左绳橙色灯笼用左手（鼓面），右绳水蓝灯笼用右手（鼓边），金色两手一起（单手也算），粉色珠子连敲。
- 三档难度用的是作曲者写的同一份鼓谱：1 级音符给第一档，1、2 级给第二档，全部给第三档。
- 没有失败，曲子总会放完。60%、80%、95% 的亮度各点亮一盏大灯笼。
- 「校准声音」用一串固定间隔的拍子量出这台设备（多半是蓝牙耳机）的声音晚多少，灯笼和判定都按玩家听到的时间走。

## 文件

| 文件 | 内容 |
| --- | --- |
| judge.ts | 规则：哪一敲碰到哪盏灯、多准、值多少分，没有画面 |
| songs.ts / parts.ts | 曲目 / 作曲者写的鼓谱（parts.ts 由 sound/parts.mjs 生成） |
| clock.ts | 曲子现在放到第几秒（ctx.audio.track） |
| stage.ts | 巷子、绳子、草圈、鼓、灯笼 |
| play.ts | 一首歌：手指、键盘、手柄，提示、分数、声音 |
| main.ts / panel.ts / skin.ts / effects.ts / text.ts / save.ts | 画面切换和菜单 / 按钮 / 样子 / 粒子 / 三种语言 / 存档 |
| check-rules.mjs | `node --experimental-transform-types check-rules.mjs`：每首歌每档都打一遍，检查鼓谱能打、有层次，乱敲拿不到高分 |

## 重做

- 图片：`../art-tool/manifests/lantern-drums.json`，`node ../art-tool/draw.mjs --game lantern-drums --wait`
- 声音：`../art-tool/sound/briefs/lantern-drums.json` → compose.mjs → install.mjs → `node sound/parts.mjs`
- 字体：`node tools/fonts.mjs games/subgame/lantern-drums`，要用系统自带的 /usr/bin/python3（里面有 fonttools）
- 加一首歌：在声音清单里加一段音乐和它的 `<名字>.part.json`，在 songs.ts 里加一行，画一张 `art-<名字>`，再跑 check-rules.mjs
