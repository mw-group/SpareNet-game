# 点灯太鼓 / ともし太鼓 / Lantern Drums

夏夜山坡小镇的灯笼祭。灯笼顺着两根绳子滑向大鼓，踩着拍子敲亮它们，巷子从漆黑变得满是灯火。横屏 960×540，一个人，或两个人并排。

## 玩法

- 左绳橙色灯笼用左手（鼓面），右绳水蓝灯笼用右手（鼓边），金色两手一起（单手也算），粉色珠子连敲。拍子到来前 0.6 秒，一个细圈向草圈合拢，合上的那一刻就是拍子，草圈同时亮起来。
- 三档难度用的是作曲者写的同一份鼓谱：1 级音符给第一档，1、2 级给第二档，全部给第三档。
- 没有失败，曲子总会放完。打的时候条旁写着照这样能亮几盏，结算时写着离下一盏还差多少。暂停后从两小节前接着放，已经打过的不变。第一档的判定最宽，漏了也只说“下一盏”，连漏四盏会提示怎么看细圈。
- 巷子跟着亮度走：窗户一家一家亮，听鼓的人走出来跟着点头，河上有船，一半亮度时已经是热闹的祭典。
-60%、80%、95% 的亮度各点亮一盏大灯笼。
- 「校准声音」用一串固定间隔的拍子量出这台设备（多半是蓝牙耳机）的声音晚多少，灯笼和判定都按玩家听到的时间走。

## 文件

| 文件 | 内容 |
| --- | --- |
| judge.ts | 规则：哪一敲碰到哪盏灯、多准、值多少分，没有画面 |
| songs.ts | 曲目，以及一张谱怎么变成灯笼 |
| content/charts.ts | 全部鼓谱，8 首各 3 档共 24 张，存在平台上，不编进游戏（由 sound/parts.mjs 生成，只要谱面时加 `--charts`）。最好成绩和总分也由平台记 |
| clock.ts | 曲子现在放到第几秒（ctx.audio.track） |
| stage.ts / lights.ts | 巷子、人、船、绳子、草圈、鼓、灯笼 / 每家灯光的位置（由 pictures/lights.mjs 生成） |
| play.ts | 一首歌：手指、键盘、手柄，提示、分数、声音 |
| main.ts / panel.ts / skin.ts / effects.ts / text.ts / save.ts | 画面切换和菜单 / 按钮 / 样子 / 粒子 / 三种语言 / 存档 |
| check-rules.mjs | `node --experimental-transform-types check-rules.mjs`：每首歌每档都打一遍，检查鼓谱能打、有层次，乱敲拿不到高分 |

## 重做

- 图片：`../art-tool/manifests/lantern-drums.json`，`node ../art-tool/draw.mjs --game lantern-drums --wait`
- 灯光：换了 lane.png 之后跑 `node pictures/lights.mjs`，由它从这一张画算出没点灯的巷子、每家的灯光和细圈
- 声音：`../art-tool/sound/briefs/lantern-drums.json` → compose.mjs → install.mjs → `node sound/parts.mjs`
- 字体：`node tools/fonts.mjs games/subgame/lantern-drums`，要用系统自带的 /usr/bin/python3（里面有 fonttools）
- 其余的曲子：每首单独作曲。`node sound/order.mjs <名字>` 写出要求（内容在 order.mjs 里）→ `nice -n 10 node ../art-tool/sound/compose.mjs lantern-drums-<名字>` → `node sound/parts.mjs`（收进 mp3、鼓谱和作曲程序 sound/songs/）→ check-rules.mjs
- 加一首歌：order.mjs 加一段要求，鼓谱到了以后 songs.ts 加一行，再跑 parts.mjs，画一张 `art-<名字>`
