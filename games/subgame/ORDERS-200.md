# 第二批 100 款游戏：先写代码，素材后补

用户 12-25 12:37 “拉上10个线程把另外100个游戏也跑完吧 还是不需要codex参与”，12:54 在卡片上选“开始，3D 先用平面画”。
这是 200 款提示词里剩下的 100 款：小 22、中 73、大 5。每人 10 款，先小后大。

**[ORDERS-100.md](ORDERS-100.md) 的“绝对不做”“每款要做到”“次序”和 [GUIDE.md](GUIDE.md) 全部有效**（文件名里的 100 换成 200），下面是这次不同的地方。

## 不同的地方

1. **原写 3D 的改成平面画。** 不造 3D 模型，不用方块圆球拼。用 2D 或 2.5D：斜上方看、侧面多层景深、影子、远近大小、朝几个方向各画一幅。玩法、关卡、数值照旧；有一条玩法离了 3D 不成立的，换一个同样好玩的平面办法，写回提示词。以后要不要换成真 3D 由用户定，素材清单按平面图写，标签里的 `3d` 改成 `2d` 或 `25d`。
2. **有联网的先不联网。** 先做单人、和电脑玩、同一台机器几个人玩，三样里适合的都做好，电脑对手要像人。规则和画面分开写，每一步能用一小段数据表示，以后接联网不用重写。标签里的 `online` 先去掉，写在提示词最后一节“以后再加”里。
3. **中型和大型的先做完整的骨架**：从标题到结尾能走通，再一段一段加内容，每段加完都能玩、都提交。大型的 5 款不缩水，但可以减少重复的内容，把减掉的写明。长的游戏要能随时存档接着玩。
4. **不用报第一款。** 只在十款都做完时给 00 一条消息；卡住了、要改玩法大方向的才中间发。
5. 看意见的地方是 [NOTES-200.md](NOTES-200.md)，每开始一款新的以前读一遍自己那一节和共通。试玩记录在 `CHECK-200.md`。
6. **不要像第一批，也不要彼此像。** 每人十款里至少七种不同的画法，写在 `NOTES-200.md` 自己那一节开头，一款一行（颜色、画法、字体），后面的人能看见，不要撞。
7. 小工具加 `BATCH=200`：`BATCH=200 python3 art-tool/batch-100.py` 看进度，`BATCH=200 python3 art-tool/check-lists-100.py lists <id>` 查清单；`node games/subgame/art-tool/check-fonts.mjs` 查字体。报完成以前自己那十款清单和字体都要没有毛病。

## 名单

### 01

1. 0108 [传脸](prompts-100/0108-pass-the-face.md) → `games/subgame/pass-the-face/`（小）
2. 0103 [九层荞麦面](prompts-100/0103-nine-trays.md) → `games/subgame/nine-trays/`（中，原写 3D）
3. 0104 [最后一名修路](prompts-100/0104-last-lays-road.md) → `games/subgame/last-lays-road/`（中，有联网）
4. 0106 [不好意思，我要下](prompts-100/0106-excuse-me-lift.md) → `games/subgame/excuse-me-lift/`（中）
5. 0107 [有人拿错了地图](prompts-100/0107-wrong-map.md) → `games/subgame/wrong-map/`（中，有联网）
6. 0109 [关灯火锅](prompts-100/0109-dark-pot.md) → `games/subgame/dark-pot/`（中，原写 3D，有联网）
7. 0117 [转一格，全都变](prompts-100/0117-one-notch-round.md) → `games/subgame/one-notch-round/`（中）
8. 0120 [十六格的小人](prompts-100/0120-sixteen-squares.md) → `games/subgame/sixteen-squares/`（中）
9. 0613 [这一段归我](prompts-100/0613-track-taken.md) → `games/subgame/track-taken/`（中，有联网）
10. 0719 [数到第二下](prompts-100/0719-seconds-to-the-quake.md) → `games/subgame/seconds-to-the-quake/`（中）

### 02

1. 0207 [照他们那样走](prompts-100/0207-walk-like-them.md) → `games/subgame/walk-like-them/`（小）
2. 0203 [向风暴里打一根线](prompts-100/0203-line-over-mast.md) → `games/subgame/line-over-mast/`（中，原写 3D）
3. 0204 [一句话一梭子](prompts-100/0204-loaded-sentence.md) → `games/subgame/loaded-sentence/`（中）
4. 0206 [今晚烧什么](prompts-100/0206-what-to-burn.md) → `games/subgame/what-to-burn/`（中）
5. 0208 [别等他抬头](prompts-100/0208-until-it-looks-up.md) → `games/subgame/until-it-looks-up/`（中）
6. 0209 [多了一个](prompts-100/0209-thirteen-lanterns.md) → `games/subgame/thirteen-lanterns/`（中）
7. 0210 [绳子那头](prompts-100/0210-rope-answers.md) → `games/subgame/rope-answers/`（中，原写 3D）
8. 0213 [合影，别挡我](prompts-100/0213-nobody-block-me.md) → `games/subgame/nobody-block-me/`（中，有联网）
9. 0214 [说好了去吃饺子](prompts-100/0214-meet-you-at-dumplings.md) → `games/subgame/meet-you-at-dumplings/`（中，有联网）
10. 0217 [转起来才好看](prompts-100/0217-made-to-spin.md) → `games/subgame/made-to-spin/`（中，原写 3D）

### 03

1. 0304 [再绕一圈](prompts-100/0304-round-again.md) → `games/subgame/round-again/`（小，原写 3D）
2. 0303 [布景后面的人](prompts-100/0303-behind-the-flats.md) → `games/subgame/behind-the-flats/`（中）
3. 0305 [一条接力带](prompts-100/0305-one-sash.md) → `games/subgame/one-sash/`（中）
4. 0307 [等一等再开](prompts-100/0307-wait-or-go.md) → `games/subgame/wait-or-go/`（中）
5. 0308 [追花人](prompts-100/0308-after-the-bloom.md) → `games/subgame/after-the-bloom/`（中）
6. 0310 [每一公斤](prompts-100/0310-every-kilo.md) → `games/subgame/every-kilo/`（中，原写 3D）
7. 0312 [少割一点](prompts-100/0312-cut-what-you-need.md) → `games/subgame/cut-what-you-need/`（中，原写 3D）
8. 0313 [你是锤我是砧](prompts-100/0313-hammer-and-anvil.md) → `games/subgame/hammer-and-anvil/`（中，原写 3D，有联网）
9. 0318 [举手表决的海盗船](prompts-100/0318-show-of-hands.md) → `games/subgame/show-of-hands/`（中）
10. 0320 [三步一换边](prompts-100/0320-trading-sides.md) → `games/subgame/trading-sides/`（中，有联网）

### 04

1. 0216 [借你帽子戴戴](prompts-100/0216-lend-me-your-hat.md) → `games/subgame/lend-me-your-hat/`（小）
2. 0401 [一人九役](prompts-100/0401-nine-layers.md) → `games/subgame/nine-layers/`（小）
3. 0403 [门童不肯说](prompts-100/0403-dress-code.md) → `games/subgame/dress-code/`（小）
4. 0402 [一只箱子七天](prompts-100/0402-seven-pieces.md) → `games/subgame/seven-pieces/`（中，原写 3D）
5. 0404 [一件外套八十年](prompts-100/0404-long-coat.md) → `games/subgame/long-coat/`（中）
6. 0405 [乌鸦记得你](prompts-100/0405-crows-remember.md) → `games/subgame/crows-remember/`（中，原写 3D）
7. 0413 [火种罐](prompts-100/0413-ember-pot.md) → `games/subgame/ember-pot/`（中，原写 3D）
8. 0414 [四种大小](prompts-100/0414-four-sizes.md) → `games/subgame/four-sizes/`（中，原写 3D）
9. 0417 [七格盐田](prompts-100/0417-seven-salt-pans.md) → `games/subgame/seven-salt-pans/`（中，原写 3D）
10. 0418 [一锅热水往下流](prompts-100/0418-hot-water-downhill.md) → `games/subgame/hot-water-downhill/`（中）

### 05

1. 0509 [八点开花](prompts-100/0509-bloom-at-eight.md) → `games/subgame/bloom-at-eight/`（小，原写 3D）
2. 0513 [滚铁环](prompts-100/0513-hoop-and-stick.md) → `games/subgame/hoop-and-stick/`（小，原写 3D）
3. 0517 [边线上的旗](prompts-100/0517-keep-level.md) → `games/subgame/keep-level/`（小，原写 3D）
4. 0520 [一朵水花](prompts-100/0520-same-splash.md) → `games/subgame/same-splash/`（小，原写 3D）
5. 0501 [对折就碰头](prompts-100/0501-fold-and-meet.md) → `games/subgame/fold-and-meet/`（中）
6. 0503 [一船两家](prompts-100/0503-even-keel.md) → `games/subgame/even-keel/`（中）
7. 0504 [传下来的牌](prompts-100/0504-hand-me-downs.md) → `games/subgame/hand-me-downs/`（中）
8. 0511 [借过，梯子](prompts-100/0511-long-ladder.md) → `games/subgame/long-ladder/`（中，原写 3D）
9. 0514 [薄冰](prompts-100/0514-thin-ice-dash.md) → `games/subgame/thin-ice-dash/`（中，有联网）
10. 0516 [只管扫的人](prompts-100/0516-just-the-brooms.md) → `games/subgame/just-the-brooms/`（中，原写 3D）

### 06

1. 0602 [只有一个巨人](prompts-100/0602-one-giant.md) → `games/subgame/one-giant/`（小）
2. 0609 [磨到哪儿，跟到哪儿](prompts-100/0609-smooth-again.md) → `games/subgame/smooth-again/`（小，原写 3D）
3. 0601 [别让蚂蚁记住路](prompts-100/0601-crumb-line.md) → `games/subgame/crumb-line/`（中）
4. 0603 [沙丘在身后](prompts-100/0603-dune-behind.md) → `games/subgame/dune-behind/`（中）
5. 0604 [昨天的水位](prompts-100/0604-yesterdays-river.md) → `games/subgame/yesterdays-river/`（中）
6. 0605 [轻一点，山在听](prompts-100/0605-hush-slope.md) → `games/subgame/hush-slope/`（中，原写 3D）
7. 0612 [车尾也有方向盘](prompts-100/0612-steer-the-tail.md) → `games/subgame/steer-the-tail/`（中，原写 3D）
8. 0615 [歇也是赶路](prompts-100/0615-rest-is-racing.md) → `games/subgame/rest-is-racing/`（中，原写 3D）
9. 0619 [家是一块冰](prompts-100/0619-home-on-ice.md) → `games/subgame/home-on-ice/`（中）
10. 0620 [钩子下面有人](prompts-100/0620-under-the-hook.md) → `games/subgame/under-the-hook/`（大，原写 3D，有联网）

### 07

1. 0704 [寄居蟹又要搬家](prompts-100/0704-one-crab-home.md) → `games/subgame/one-crab-home/`（小，原写 3D）
2. 0706 [号子手](prompts-100/0706-rope-caller.md) → `games/subgame/rope-caller/`（小，原写 3D）
3. 0707 [一哨两犬](prompts-100/0707-one-whistle.md) → `games/subgame/one-whistle/`（小，原写 3D）
4. 0713 [别做最暖的那个](prompts-100/0713-not-the-warmest.md) → `games/subgame/not-the-warmest/`（小）
5. 0703 [轮到你回巢](prompts-100/0703-chimney-shift.md) → `games/subgame/chimney-shift/`（中）
6. 0705 [蛙池要对拍](prompts-100/0705-pond-in-time.md) → `games/subgame/pond-in-time/`（中）
7. 0708 [借你一个岩点](prompts-100/0708-borrowed-holds.md) → `games/subgame/borrowed-holds/`（中）
8. 0709 [地图上没有你](prompts-100/0709-no-blue-dot.md) → `games/subgame/no-blue-dot/`（中，原写 3D）
9. 0712 [少了两步](prompts-100/0712-two-paces-short.md) → `games/subgame/two-paces-short/`（中，原写 3D）
10. 0716 [早一点才正好](prompts-100/0716-early-is-on-time.md) → `games/subgame/early-is-on-time/`（中）

### 08

1. 0714 [别让屋子静下来](prompts-100/0714-keep-it-talking.md) → `games/subgame/keep-it-talking/`（小）
2. 0811 [咔嗒，就是这个](prompts-100/0811-caught-you-doing-it.md) → `games/subgame/caught-you-doing-it/`（小，原写 3D）
3. 0813 [挤成一排](prompts-100/0813-squeeze-up.md) → `games/subgame/squeeze-up/`（小，原写 3D）
4. 0518 [照着投](prompts-100/0518-copy-that-shot.md) → `games/subgame/copy-that-shot/`（中，原写 3D，有联网）
5. 0801 [轮到第几响](prompts-100/0801-turn-of-the-bells.md) → `games/subgame/turn-of-the-bells/`（中）
6. 0806 [一伞雨](prompts-100/0806-brimful.md) → `games/subgame/brimful/`（中）
7. 0808 [一线缝](prompts-100/0808-one-long-thread.md) → `games/subgame/one-long-thread/`（中）
8. 0810 [背着门跑](prompts-100/0810-bring-your-own-door.md) → `games/subgame/bring-your-own-door/`（中）
9. 0812 [憋着的小火山](prompts-100/0812-pocket-volcano.md) → `games/subgame/pocket-volcano/`（中）
10. 0804 [巷口长绳](prompts-100/0804-long-rope-lane.md) → `games/subgame/long-rope-lane/`（大，原写 3D，有联网）

### 09

1. 0907 [一把伞的回家路](prompts-100/0907-left-on-the-tram.md) → `games/subgame/left-on-the-tram/`（小）
2. 0901 [裂缝里的金](prompts-100/0901-mended-in-gold.md) → `games/subgame/mended-in-gold/`（中）
3. 0903 [影子够得着的地方](prompts-100/0903-long-shadows.md) → `games/subgame/long-shadows/`（中）
4. 0908 [老狗的鼻子记得](prompts-100/0908-old-dogs-nose.md) → `games/subgame/old-dogs-nose/`（中）
5. 0909 [岸上的声音](prompts-100/0909-talk-them-home.md) → `games/subgame/talk-them-home/`（中）
6. 0914 [只有一门炮](prompts-100/0914-one-gun-many-towers.md) → `games/subgame/one-gun-many-towers/`（中）
7. 0915 [我走路，你瞄准](prompts-100/0915-my-legs-your-aim.md) → `games/subgame/my-legs-your-aim/`（中，有联网）
8. 0917 [背面归你看](prompts-100/0917-your-side-of-the-card.md) → `games/subgame/your-side-of-the-card/`（中，有联网）
9. 0919 [转门夜](prompts-100/0919-turning-doors.md) → `games/subgame/turning-doors/`（中，原写 3D）
10. 0905 [传到第五双手](prompts-100/0905-fifth-hands.md) → `games/subgame/fifth-hands/`（大）

### 10

1. 1001 [赊刀娘子](prompts-100/1001-knives-on-credit.md) → `games/subgame/knives-on-credit/`（小）
2. 1002 [没烧成的骑士](prompts-100/1002-unfired.md) → `games/subgame/unfired/`（小）
3. 1004 [一根绳一头骡](prompts-100/1004-rope-and-mule.md) → `games/subgame/rope-and-mule/`（中，原写 3D）
4. 1008 [会翻身的山](prompts-100/1008-rollover-hill.md) → `games/subgame/rollover-hill/`（中，原写 3D）
5. 1012 [够一米五](prompts-100/1012-tall-enough.md) → `games/subgame/tall-enough/`（中）
6. 1013 [塔要倒四分钟](prompts-100/1013-falling-tower.md) → `games/subgame/falling-tower/`（中，原写 3D）
7. 1019 [别把史莱姆打光](prompts-100/1019-leave-some-slimes.md) → `games/subgame/leave-some-slimes/`（中）
8. 1020 [魔王下周来吃饭](prompts-100/1020-demon-king-dinner.md) → `games/subgame/demon-king-dinner/`（中）
9. 1005 [九刀传完](prompts-100/1005-nine-strokes.md) → `games/subgame/nine-strokes/`（大，原写 3D）
10. 1009 [白天归你夜里归我](prompts-100/1009-day-side-night-side.md) → `games/subgame/day-side-night-side/`（大，原写 3D，有联网）
