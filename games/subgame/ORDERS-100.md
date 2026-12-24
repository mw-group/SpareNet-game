# 100 款小游戏：先写代码，素材后补

用户 12-24 14:28 “可以，那就先做一百款吧”，15:23 “开始”。Codex 现在没有额度，所以只写代码，画面用程序画，图和声音等额度恢复后补上。
从 200 款提示词里选了 100 款 `small`，每人 10 款。规矩、工具、测试照 [GUIDE.md](GUIDE.md) 全部有效，下面是这次不同的地方。

## 绝对不做

- **不启动 Codex**：不跑 `draw.mjs`、`compose.mjs`、`model.mjs`，也不用别的办法叫它。用户说恢复了才行。
- 不用付费的 key，不下载素材，不装软件，不推送，不上架（不改 `server/seed.ts`）。
- 不用自己的脚本造 3D 模型。这 100 款都做成 2D 或 2.5D，提示词里写 3D 的改成平面画法。

## 每款要做到

1. **照提示词做完整**：玩法、全部关卡、数值、成长、存档、通关以后的内容、三种语言、说明书。提示词里“没有模拟”的地方，做的时候补算；真的不好玩就改设计，并把改动写回提示词文件。
2. **一根手指、鼠标、键盘、手柄都能玩**，手机和电脑两种大小都看过，菜单也一样。只有一种难度，不出现难度选择。
3. **程序画的画面也要好看**，不是灰方块：每款先定一套自己的颜色（5 到 7 种）、线条粗细、形状的脾气，和别的款分得开；用渐变、柔和的影子、材质、粒子、慢慢的动作。人物和动物用简单的形状，但要有姿态和表情。文字用 `fonts.json` 选合适的字体。最重要的东西一眼看见。不抖、不闪。
4. **画图的代码集中放在一个文件 `art.ts`**：每样东西一个名字、一个函数，先找同名图片，没有就用程序画。以后把图放进去就自动换上，玩法代码不用改。
5. **素材清单** 写在 `art-tool/manifests/<id>` 的现有格式里（图）和 `art-tool/sound/briefs/` 的现有格式里（声音），名字和 `art.ts` 里一样，尺寸、画什么、统一的风格都写好，额度一恢复就能直接跑。封面也写进去。声音写游戏需要什么，不写乐器。
6. **声音先借**：可以从已上架的游戏里复制合适的音效和一首曲子到自己的文件夹，一款不超过 3 MB，在 `borrowed.md` 写明从哪里来。没有合适的就空着，不要硬凑；节奏类的声音是玩法本身，用引擎能做到的办法自己合成。
7. **调用引擎的新东西**：`mayLeave`（自己的暂停页）、`ctx.platform.event`（开始、过关、失败）、安全区。动手前看一遍 `engine/NEWS.md`。
8. **试玩到底**：规则用脚本证明每一关过得去；在云端浏览器里从头玩到结束画面，电脑和手机大小各一遍；`art-tool/play/play.mjs` 跑一遍。没有试过的写明。
9. 能玩就提交一次，改好再提交，只提交自己的文件，中文说明，写上游戏名。编译照旧排队，只编译自己的那一款，编译好的留在 `dist/<id>`。

## 次序

- 先做自己名单里的第 1 款，做到上面全部要求，编译好，给 00 一条消息（只这一条）。
- 不用停下来等：接着做第 2 款。**每开始一款新的以前，先读 [NOTES-100.md](NOTES-100.md)**，00 看过之后的意见和共通的毛病都写在那里，不另发消息。写给你的那几条改完，在后面写上“已改 + 提交号”。
- 目标是一款约半小时能玩、一小时调好。卡住超过一小时的，记在 `NOTES-100.md` 自己那一段，先做下一款。
- 十款都做完，再给 00 一条消息：每款一行，状态、玩法改了什么、没试过什么。中间不用报。
- Claude 的用量碰到上限会停：所以勤提交，随时能接着做。做到哪里写进项目记忆，每人一份，短。
- 不要两款共用一副外壳：标题页、结算页、选关页的样子各做各的。共用的小工具可以复制，不要互相引用文件夹。

## 名单

### 01

1. 0114 [拔一颗就掉](prompts-100/0114-pull-one-nail.md) → `games/subgame/pull-one-nail/`
2. 0111 [兑到刚刚好](prompts-100/0111-just-warm-enough.md) → `games/subgame/just-warm-enough/`
3. 0112 [只差一样](prompts-100/0112-one-thing-apart.md) → `games/subgame/one-thing-apart/`
4. 0113 [先盖哪个章](prompts-100/0113-which-stamp-first.md) → `games/subgame/which-stamp-first/`
5. 0115 [猫还没决定](prompts-100/0115-cat-undecided.md) → `games/subgame/cat-undecided/`
6. 0116 [大泡泡追小泡泡](prompts-100/0116-big-bubble.md) → `games/subgame/big-bubble/`
7. 0119 [换，还是不换](prompts-100/0119-swap-or-not.md) → `games/subgame/swap-or-not/`
8. 0101 [跟刚才的我赛跑](prompts-100/0101-echo-lap.md) → `games/subgame/echo-lap/`
9. 0105 [你切我选](prompts-100/0105-cut-and-choose.md) → `games/subgame/cut-and-choose/`
10. 0110 [齿轮钟表铺](prompts-100/0110-gear-clock.md) → `games/subgame/gear-clock/`

### 02

1. 0202 [正负拆车场](prompts-100/0202-plus-minus-yard.md) → `games/subgame/plus-minus-yard/`
2. 0201 [子弹绕一圈](prompts-100/0201-one-lap-later.md) → `games/subgame/one-lap-later/`
3. 0205 [一共只有七颗](prompts-100/0205-seven-between-us.md) → `games/subgame/seven-between-us/`
4. 0211 [四个角，一张床单](prompts-100/0211-four-corners.md) → `games/subgame/four-corners/`
5. 0212 [谁先松手谁去](prompts-100/0212-first-to-let-go.md) → `games/subgame/first-to-let-go/`
6. 0215 [两件并一件](prompts-100/0215-two-into-one.md) → `games/subgame/two-into-one/`
7. 0218 [格子要对上](prompts-100/0218-line-up-the-plaid.md) → `games/subgame/line-up-the-plaid/`
8. 0219 [四个砝码赶集](prompts-100/0219-four-weights.md) → `games/subgame/four-weights/`
9. 0220 [这张图先别登](prompts-100/0220-hold-that-chart.md) → `games/subgame/hold-that-chart/`
10. 0408 [晚一分钟](prompts-100/0408-minute-later.md) → `games/subgame/minute-later/`

### 03

1. 0319 [剪一刀长两枝](prompts-100/0319-two-for-every-cut.md) → `games/subgame/two-for-every-cut/`
2. 0301 [骨牌追上来了](prompts-100/0301-topple-behind.md) → `games/subgame/topple-behind/`
3. 0302 [来时撒的光](prompts-100/0302-glow-way-home.md) → `games/subgame/glow-way-home/`
4. 0306 [九天窑](prompts-100/0306-nine-day-kiln.md) → `games/subgame/nine-day-kiln/`
5. 0309 [墙很薄](prompts-100/0309-thin-walls.md) → `games/subgame/thin-walls/`
6. 0311 [抽地毯的人](prompts-100/0311-pull-the-rug.md) → `games/subgame/pull-the-rug/`
7. 0314 [喂大了再打](prompts-100/0314-feed-it-first.md) → `games/subgame/feed-it-first/`
8. 0315 [五节高跷](prompts-100/0315-five-joints-tall.md) → `games/subgame/five-joints-tall/`
9. 0316 [请先喝杯茶](prompts-100/0316-stay-for-tea.md) → `games/subgame/stay-for-tea/`
10. 0317 [拆东墙补西墙](prompts-100/0317-rob-east-mend-west.md) → `games/subgame/rob-east-mend-west/`

### 04

1. 0420 [越修越堵](prompts-100/0420-fewer-roads.md) → `games/subgame/fewer-roads/`
2. 0406 [盒中盒小铺](prompts-100/0406-boxes-in-boxes.md) → `games/subgame/boxes-in-boxes/`
3. 0407 [地图说了算](prompts-100/0407-map-says.md) → `games/subgame/map-says/`
4. 0409 [折几下，剪一刀](prompts-100/0409-one-snip.md) → `games/subgame/one-snip/`
5. 0410 [七成会下雨](prompts-100/0410-seven-in-ten.md) → `games/subgame/seven-in-ten/`
6. 0411 [气在楼上](prompts-100/0411-air-upstairs.md) → `games/subgame/air-upstairs/`
7. 0412 [木筏能拆](prompts-100/0412-raft-comes-apart.md) → `games/subgame/raft-comes-apart/`
8. 0415 [名声先到](prompts-100/0415-talked-about.md) → `games/subgame/talked-about/`
9. 0416 [林子底下的行情](prompts-100/0416-under-the-wood.md) → `games/subgame/under-the-wood/`
10. 0419 [全村互助会](prompts-100/0419-everyone-chips-in.md) → `games/subgame/everyone-chips-in/`

### 05

1. 0506 [一圈一圈](prompts-100/0506-ringpond.md) → `games/subgame/ringpond/`
2. 0502 [一寸高低](prompts-100/0502-lie-of-the-land.md) → `games/subgame/lie-of-the-land/`
3. 0505 [晾衣巷](prompts-100/0505-clothesline-yard.md) → `games/subgame/clothesline-yard/`
4. 0507 [分你一块冰](prompts-100/0507-ice-to-share.md) → `games/subgame/ice-to-share/`
5. 0508 [四十八个抽屉](prompts-100/0508-forty-eight-drawers.md) → `games/subgame/forty-eight-drawers/`
6. 0510 [拿月亮当钟](prompts-100/0510-moon-for-a-clock.md) → `games/subgame/moon-for-a-clock/`
7. 0512 [大一步，小一步](prompts-100/0512-one-more-one-less.md) → `games/subgame/one-more-one-less/`
8. 0515 [被五条狗遛](prompts-100/0515-five-leashes.md) → `games/subgame/five-leashes/`
9. 0519 [谁先落水](prompts-100/0519-log-dance.md) → `games/subgame/log-dance/`
10. 0118 [再多一个也接得住](prompts-100/0118-one-more-in-the-air.md) → `games/subgame/one-more-in-the-air/`

### 06

1. 0616 [泡膜抄近路](prompts-100/0616-soap-shortcut.md) → `games/subgame/soap-shortcut/`
2. 0606 [照到才动](prompts-100/0606-only-when-lit.md) → `games/subgame/only-when-lit/`
3. 0607 [一根绳，五口钟](prompts-100/0607-one-rope.md) → `games/subgame/one-rope/`
4. 0608 [只有刹车的电梯](prompts-100/0608-brake-only.md) → `games/subgame/brake-only/`
5. 0610 [给猫遮太阳](prompts-100/0610-shade-for-the-cat.md) → `games/subgame/shade-for-the-cat/`
6. 0611 [一升油跑到头](prompts-100/0611-one-litre.md) → `games/subgame/one-litre/`
7. 0614 [只够一辆车](prompts-100/0614-one-car-wide.md) → `games/subgame/one-car-wide/`
8. 0617 [六块踏板](prompts-100/0617-four-shafts.md) → `games/subgame/four-shafts/`
9. 0618 [合上是书，打开是城](prompts-100/0618-stands-when-opened.md) → `games/subgame/stands-when-opened/`
10. 0102 [借风而行](prompts-100/0102-borrowed-wind.md) → `games/subgame/borrowed-wind/`

### 07

1. 0715 [切成一首歌](prompts-100/0715-chop-a-tune.md) → `games/subgame/chop-a-tune/`
2. 0701 [第七罐面种](prompts-100/0701-seventh-jar.md) → `games/subgame/seventh-jar/`
3. 0702 [养一只回声](prompts-100/0702-pocket-echo.md) → `games/subgame/pocket-echo/`
4. 0710 [尝一勺就知道](prompts-100/0710-one-spoonful.md) → `games/subgame/one-spoonful/`
5. 0711 [洞有多大](prompts-100/0711-hole-you-cut.md) → `games/subgame/hole-you-cut/`
6. 0717 [越拍越慢](prompts-100/0717-slower-slower.md) → `games/subgame/slower-slower/`
7. 0718 [叫卖声的缝](prompts-100/0718-between-the-cries.md) → `games/subgame/between-the-cries/`
8. 0720 [只翻要紧的](prompts-100/0720-only-what-matters.md) → `games/subgame/only-what-matters/`
9. 0802 [隧道里别乱拍](prompts-100/0802-tunnel-count.md) → `games/subgame/tunnel-count/`
10. 0820 [那天星期几](prompts-100/0820-what-day-was-it.md) → `games/subgame/what-day-was-it/`

### 08

1. 0819 [竹筒一歪](prompts-100/0819-tipping-bamboo.md) → `games/subgame/tipping-bamboo/`
2. 0803 [别让钟停](prompts-100/0803-keep-them-ticking.md) → `games/subgame/keep-them-ticking/`
3. 0805 [风筝会哼歌](prompts-100/0805-kite-hum.md) → `games/subgame/kite-hum/`
4. 0807 [还东西的小偷](prompts-100/0807-put-it-back.md) → `games/subgame/put-it-back/`
5. 0809 [半步](prompts-100/0809-half-a-step.md) → `games/subgame/half-a-step/`
6. 0814 [跟着前面那只学](prompts-100/0814-copy-the-duck-ahead.md) → `games/subgame/copy-the-duck-ahead/`
7. 0815 [替你尝一颗](prompts-100/0815-one-for-me.md) → `games/subgame/one-for-me/`
8. 0816 [坐开一点](prompts-100/0816-not-next-to-each-other.md) → `games/subgame/not-next-to-each-other/`
9. 0817 [敲掉一堵墙](prompts-100/0817-knock-through.md) → `games/subgame/knock-through/`
10. 0818 [敲窗人](prompts-100/0818-window-knocker.md) → `games/subgame/window-knocker/`

### 09

1. 0912 [往下瞄一点](prompts-100/0912-aim-below.md) → `games/subgame/aim-below/`
2. 0902 [排成一列上山](prompts-100/0902-single-file.md) → `games/subgame/single-file/`
3. 0904 [过路台阶](prompts-100/0904-toll-stair.md) → `games/subgame/toll-stair/`
4. 0906 [道听途说地图册](prompts-100/0906-hearsay-atlas.md) → `games/subgame/hearsay-atlas/`
5. 0910 [留一半给回程](prompts-100/0910-way-back.md) → `games/subgame/way-back/`
6. 0911 [飞远了才算数](prompts-100/0911-far-is-big.md) → `games/subgame/far-is-big/`
7. 0913 [全都睡着才算](prompts-100/0913-all-asleep.md) → `games/subgame/all-asleep/`
8. 0916 [您先请](prompts-100/0916-after-you-please.md) → `games/subgame/after-you-please/`
9. 0918 [就知道你下这儿](prompts-100/0918-knew-it.md) → `games/subgame/knew-it/`
10. 0920 [当面洗牌](prompts-100/0920-open-shuffle.md) → `games/subgame/open-shuffle/`

### 10

1. 1006 [一声谷](prompts-100/1006-one-clap-valley.md) → `games/subgame/one-clap-valley/`
2. 1003 [今天戴谁的脸](prompts-100/1003-whose-face.md) → `games/subgame/whose-face/`
3. 1007 [一颗钉子上的村](prompts-100/1007-one-nail-village.md) → `games/subgame/one-nail-village/`
4. 1010 [照牌子办事的镇](prompts-100/1010-sign-town.md) → `games/subgame/sign-town/`
5. 1011 [圆规腿](prompts-100/1011-compass-legs.md) → `games/subgame/compass-legs/`
6. 1014 [别砸那只花瓶](prompts-100/1014-mind-the-vase.md) → `games/subgame/mind-the-vase/`
7. 1015 [一粒火星过雨夜](prompts-100/1015-one-spark.md) → `games/subgame/one-spark/`
8. 1016 [一副盔甲四个人](prompts-100/1016-one-armour.md) → `games/subgame/one-armour/`
9. 1017 [一锅汤的队伍](prompts-100/1017-one-pot-party.md) → `games/subgame/one-pot-party/`
10. 1018 [口袋里的七招](prompts-100/1018-seven-in-the-sack.md) → `games/subgame/seven-in-the-sack/`
