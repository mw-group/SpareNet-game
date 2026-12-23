# 《破晴》东西是怎么做的

- 图片：`art/list.py` 写出 `../art-tool/manifests/bluebreak.json`，再用 `node games/subgame/art-tool/draw.mjs --game bluebreak --only 名字 --wait` 由 Codex 画。
- 地面：新画的地面要运行一次 `python3 art/loop.py ground1`，上下边融在一起，滚动时没有接缝。
- 子弹：`art/bullets.py` 直接画出 `assets/bullets.png`，四种形状乘四种颜色，加四种自己的子弹。
- 声音：`../art-tool/sound/briefs/bluebreak.json` 写着游戏每一处需要什么；Codex 写程序算出来，`install.mjs bluebreak` 装进来并改写 `sounds.ts`。
- 字体：改了文字以后运行 `node tools/fonts.mjs games/subgame/bluebreak`。
- 关卡：`stages.ts` 是机器、出场表和大机器的打法，`sim.ts` 是规则。改完一定运行 `node check-stages.mjs 6`：
  三个机器飞行员（好、一般、新手）把八关三种难度各飞六次，写出通关次数、损失、时长、同屏最多子弹。好的那个通关少于四分之三就算不合格。
- 弹幕承受能力：标题菜单“弹幕测试”，数字在 `load.md`。
