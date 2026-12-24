# 一百款的清单和声音

08 写，12-24 19:58 量的。程序是 [check-lists-100.py](art-tool/check-lists-100.py)，只读不改；几款当时还在做，做完再跑一次就行（最后一节）。数字都是程序量的，**没有用耳朵听过**。

## 总的结果

- 100 款里 92 款已经有代码，8 款还没开始：0110 齿轮钟表铺、0408 晚一分钟、0316 请先喝杯茶、0317 拆东墙补西墙、0102 借风而行、0920 当面洗牌、1017 一锅汤的队伍、1018 口袋里的七招。
- 图片清单缺 2 款，声音说明缺 2 款（下面有名单）。有清单的一共 10263 张图。
- **最要紧的一条：有清单不等于能直接画。** 对照 `draw.mjs` 和 `compose.mjs` 读的格式，22 款的图片清单会让画图程序停下，或者把 undefined 写进提示词；30 款的整幅图会画成透明底；10 款的声音说明缺栏目。额度恢复以前改好就行，都是改格式，不用重写。
- 写了乐器名的 11 款；另有 5 款是场景里真有那件乐器，不用改。
- 声音 2151 个：没有一个爆音，最高的峰值是 -2.7 dB。特别响、特别轻和循环接不上的在后面。

## 一、缺的

| 谁 | 哪款 | 缺什么 |
|---|---|---|
| 01 | 0105 你切我选 | 图片清单、声音说明 |
| 03 | 0315 五节高跷 | 还没编译 |
| 06 | 0611 一升油跑到头 | borrowed.md |
| 07 | 0715 切成一首歌 | borrowed.md |
| 07 | 0701 第七罐面种 | 清单里的封面、borrowed.md |
| 07 | 0702 养一只回声 | 清单里的封面、borrowed.md |
| 07 | 0710 尝一勺就知道 | 清单里的封面、borrowed.md |
| 07 | 0711 洞有多大 | 清单里的封面、borrowed.md |
| 07 | 0717 越拍越慢 | 清单里的封面、borrowed.md |
| 07 | 0718 叫卖声的缝 | 清单里的封面、borrowed.md |
| 07 | 0720 只翻要紧的 | 清单里的封面 |
| 07 | 0802 隧道里别乱拍 | 清单里的封面、borrowed.md |
| 09 | 0918 就知道你下这儿 | 图片清单、声音说明、封面图 |

封面图文件：64 款已经有 `cover.png`；28 款没有，其中清单里写好了、等额度恢复再画的 27 款。

## 二、图片清单里画图程序读不了的

`draw.mjs` 认的写法：`size` 是 `[宽, 高]`；`ref` 是同一份清单里的**名字**，不是文件路径；`refUse` 只能是 `same`、`cast`、`part` 三个词之一；没写 `transparent` 就当作透明，`fill` 这个词它不认，所以背景和封面要写 `"transparent": false`。

| 谁 | 哪款 | 哪里 |
|---|---|---|
| 01 | 0111 兑到刚刚好 | ref 写的不是清单里的名字，draw.mjs 会停（23）：bg-title、bg-wood、cup-thick、guest-hedgehog-glad、guest-hedgehog-hmm、guest-lizard-glad 等；refUse 只能是 same、cast、part，现在会变成 undefined（23）：bg-title、bg-wood、cup-thick、guest-hedgehog-glad、guest-hedgehog-hmm、guest-lizard-glad 等 |
| 01 | 0112 只差一样 | ref 写的不是清单里的名字，draw.mjs 会停（26）：body-0-glad、body-0-hmm、body-1、body-1-glad、body-1-hmm、body-2 等；refUse 只能是 same、cast、part，现在会变成 undefined（26）：body-0-glad、body-0-hmm、body-1、body-1-glad、body-1-hmm、body-2 等 |
| 01 | 0113 先盖哪个章 | ref 写的不是清单里的名字，draw.mjs 会停（6）：who-0-glad、who-1-glad、who-2-glad、who-3-glad、bg-book、bg-dawn；refUse 只能是 same、cast、part，现在会变成 undefined（6）：who-0-glad、who-1-glad、who-2-glad、who-3-glad、bg-book、bg-dawn；提示词没有或不到 12 个字母（1）：i-pause |
| 01 | 0115 猫还没决定 | ref 写的不是清单里的名字，draw.mjs 会停（15）：cat-0-smug、cat-0-caught、sit-0、cat-1-smug、cat-1-caught、sit-1 等；refUse 只能是 same、cast、part，现在会变成 undefined（15）：cat-0-smug、cat-0-caught、sit-0、cat-1-smug、cat-1-caught、sit-1 等 |
| 01 | 0116 大泡泡追小泡泡 | ref 写的不是清单里的名字，draw.mjs 会停（29）：guest-0-glad、guest-1-glad、guest-2-glad、guest-3-glad、guest-4-glad、guest-5-glad 等；refUse 只能是 same、cast、part，现在会变成 undefined（29）：guest-0-glad、guest-1-glad、guest-2-glad、guest-3-glad、guest-4-glad、guest-5-glad 等 |
| 02 | 0202 正负拆车场 | ref 写的不是清单里的名字，draw.mjs 会停（43）：barrel_flat、dog1、drum1、dozer1、rubber1、plusbot1 等；refUse 只能是 same、cast、part，现在会变成 undefined（43）：barrel_flat、dog1、drum1、dozer1、rubber1、plusbot1 等；整幅的图没写 "transparent": false，会画成透明底（6）：yard0、yard1、yard2、board、bench、cover |
| 02 | 0201 子弹绕一圈 | 整幅的图没写 "transparent": false，会画成透明底（4）：sky0、sky1、sky2、cover；ref 写的不是清单里的名字，draw.mjs 会停（83）：sky1、sky2、flesh0、flesh1、flesh2、flesh3 等；refUse 只能是 same、cast、part，现在会变成 undefined（83）：sky1、sky2、flesh0、flesh1、flesh2、flesh3 等 |
| 02 | 0205 一共只有七颗 | refUse 只能是 same、cast、part，现在会变成 undefined（50）：me_d1、me_s0、me_s1、me_u0、me_u1、folk_d1 等；整幅的图没写 "transparent": false，会画成透明底（1）：cover |
| 02 | 0211 四个角，一张床单 | 大小写成了 "300x472" 这样的字，draw.mjs 只认 [300, 472]（121）：yard0、yard1、yard2、kid_0、kid_0_glad、kid_1 等；refUse 只能是 same、cast、part，现在会变成 undefined（75）：kid_0_glad、kid_1、kid_1_glad、kid_2、kid_2_glad、kid_3 等；整幅的图没写 "transparent": false，会画成透明底（1）：cover |
| 02 | 0212 谁先松手谁去 | 大小写成了 "300x472" 这样的字，draw.mjs 只认 [300, 472]（146）：room0、room1、room2、tim、tim_tell、tim_sigh 等；refUse 只能是 same、cast、part，现在会变成 undefined（79）：room1、room2、tim_tell、tim_sigh、tim_glad、bro_tell 等；提示词没有或不到 12 个字母（1）：pip；整幅的图没写 "transparent": false，会画成透明底（1）：cover |
| 02 | 0215 两件并一件 | 大小写成了 "300x472" 这样的字，draw.mjs 只认 [300, 472]（123）：scissors、room0、room1、room2、rail、bell 等；refUse 只能是 same、cast、part，现在会变成 undefined（74）：room1、room2、bell_off、g0_glad、g0_sad、g0_body 等；整幅的图没写 "transparent": false，会画成透明底（1）：cover |
| 02 | 0218 格子要对上 | 大小写成了 "300x472" 这样的字，draw.mjs 只认 [300, 472]（90）：h0、h0_glad、h0_sad、h1、h1_glad、h1_sad 等；refUse 只能是 same、cast、part，现在会变成 undefined（44）：h0_glad、h0_sad、h1_glad、h1_sad、h2_glad、h2_sad 等；整幅的图没写 "transparent": false，会画成透明底（1）：cover |
| 02 | 0219 四个砝码赶集 | 大小写成了 "300x472" 这样的字，draw.mjs 只认 [300, 472]（103）：market、dawn、shelf、iron、iron_on、post 等；refUse 只能是 same、cast、part，现在会变成 undefined（49）：base_wood、pan1、pan2、pan3、pan4、g0_glad 等；整幅的图没写 "transparent": false，会画成透明底（1）：cover |
| 02 | 0220 这张图先别登 | 大小写成了 "300x472" 这样的字，draw.mjs 只认 [300, 472]（111）：tang、tang_ok、tang_hm、fish、fish_ok、fish_hm 等；refUse 只能是 same、cast、part，现在会变成 undefined（56）：tang_ok、tang_hm、fish_ok、fish_hm、qi_ok、qi_hm 等；整幅的图没写 "transparent": false，会画成透明底（1）：cover |
| 03 | 0319 剪一刀长两枝 | 整幅的图没写 "transparent": false，会画成透明底（1）：cover |
| 03 | 0301 骨牌追上来了 | 整幅的图没写 "transparent": false，会画成透明底（1）：cover；refUse 只能是 same、cast、part，现在会变成 undefined（13）：pim-arm、pim-thigh、pim-shin、pim-flat、ode-stand、dot-pim 等 |
| 03 | 0302 来时撒的光 | 整幅的图没写 "transparent": false，会画成透明底（1）：cover；refUse 只能是 same、cast、part，现在会变成 undefined（2）：boot、sleeve |
| 03 | 0306 九天窑 | 整幅的图没写 "transparent": false，会画成透明底（1）：cover；refUse 只能是 same、cast、part，现在会变成 undefined（2）：who-1、who-2 |
| 03 | 0309 墙很薄 | 整幅的图没写 "transparent": false，会画成透明底（1）：cover；refUse 只能是 same、cast、part，现在会变成 undefined（19）：t-girl、t-nurse、t-baker、t-parrot、t-brush、t-twins 等 |
| 03 | 0311 抽地毯的人 | 整幅的图没写 "transparent": false，会画成透明底（1）：cover；refUse 只能是 same、cast、part，现在会变成 undefined（30）：plain-1-a、plain-2-a、plain-3-a、large-a、hasty-a、pillow-a 等 |
| 03 | 0314 喂大了再打 | 整幅的图没写 "transparent": false，会画成透明底（1）：cover；refUse 只能是 same、cast、part，现在会变成 undefined（5）：goat-0-a、hog-0-a、bear-0-a、thief-0-a、king-0-a |
| 03 | 0315 五节高跷 | 整幅的图没写 "transparent": false，会画成透明底（1）：cover；ref 写的不是清单里的名字，draw.mjs 会停（37）：shore-0、shore-1、shore-2、roof-willow、roof-bridge、roof-vine 等 |
| 04 | 0412 木筏能拆 | 提示词没有或不到 12 个字母（1）：back |
| 04 | 0415 名声先到 | 提示词没有或不到 12 个字母（3）：roadStone、tick、back |
| 04 | 0416 林子底下的行情 | 提示词没有或不到 12 个字母（3）：back、eye、moon |
| 04 | 0419 全村互助会 | 提示词没有或不到 12 个字母（5）：lid、says0、back、plus、tick |
| 05 | 0506 一圈一圈 | 整幅的图没写 "transparent": false，会画成透明底（7）：pond-0、pond-1、pond-2、pond-3、pond-4、pond-5 等 |
| 05 | 0502 一寸高低 | 整幅的图没写 "transparent": false，会画成透明底（2）：table、cover |
| 05 | 0505 晾衣巷 | 整幅的图没写 "transparent": false，会画成透明底（6）：yard-0、yard-1、yard-2、yard-3、yard-4、cover |
| 05 | 0507 分你一块冰 | 整幅的图没写 "transparent": false，会画成透明底（4）：sea、warm、night、cover |
| 05 | 0508 四十八个抽屉 | 整幅的图没写 "transparent": false，会画成透明底（58）：face-0、face-1、face-2、face-3、face-4、face-5 等 |
| 05 | 0510 拿月亮当钟 | 整幅的图没写 "transparent": false，会画成透明底（5）：night、island、door、away、cover |
| 05 | 0512 大一步，小一步 | 整幅的图没写 "transparent": false，会画成透明底（12）：sky-0、sky-1、sky-2、sky-3、water-0、water-1 等 |
| 05 | 0515 被五条狗遛 | 整幅的图没写 "transparent": false，会画成透明底（5）：ground、morning、board、dusk、cover |
| 05 | 0519 谁先落水 | 整幅的图没写 "transparent": false，会画成透明底（14）：bank-0、bank-1、bank-2、bank-3、water-0-0、water-0-1 等 |
| 05 | 0118 再多一个也接得住 | 整幅的图没写 "transparent": false，会画成透明底（7）：wall-0、wall-1、wall-2、wall-3、street、front 等 |
| 06 | 0618 合上是书，打开是城 | 整幅的图没写 "transparent": false，会画成透明底（1）：cover；名字重复（1）：cover |
| 07 | 0715 切成一首歌 | 整幅的图没写 "transparent": false，会画成透明底（1）：cover |
| 07 | 0820 那天星期几 | 整幅的图没写 "transparent": false，会画成透明底（3）：cover.0、cover.1、cover.2 |
| 09 | 0906 道听途说地图册 | refUse 只能是 same、cast、part，现在会变成 undefined（31）：river-0-0、river-0-1、river-1-0、river-1-1、river-2-0、river-2-1 等 |

### 大图没写 transparent 的

宽 900、高 600 以上，清单里没说透明还是不透明，会按透明画。背景要补上 `"transparent": false`；本来就要透明的一层，不用管。

| 谁 | 哪款 | 哪些 |
|---|---|---|
| 02 | 0202 正负拆车场 | 2 张：book、card |
| 02 | 0201 子弹绕一圈 | 25 张：fruit0、flesh0、fruit1、flesh1、fruit2、flesh2 等 |
| 02 | 0205 一共只有七颗 | 5 张：ground0、ground1、ground2、ground3、street |
| 02 | 0211 四个角，一张床单 | 5 张：yard0、yard1、yard2、shade、slab |
| 02 | 0212 谁先松手谁去 | 4 张：room0、room1、room2、sheet |
| 02 | 0215 两件并一件 | 4 张：room0、room1、room2、window |
| 02 | 0218 格子要对上 | 2 张：mat、shop |
| 02 | 0219 四个砝码赶集 | 2 张：market、dawn |
| 02 | 0220 这张图先别登 | 7 张：room、pages、street、board、paper、poster 等 |
| 03 | 0301 骨牌追上来了 | 4 张：sky-0、sky-1、sky-2、sky-3 |
| 03 | 0302 来时撒的光 | 1 张：shade |
| 03 | 0311 抽地毯的人 | 1 张：back |
| 03 | 0315 五节高跷 | 5 张：sky-0、sky-1、sky-2、sky-3、chart |
| 04 | 0406 盒中盒小铺 | 4 张：tray3、tray4、tray5、cloth |
| 04 | 0407 地图说了算 | 1 张：country |
| 04 | 0409 折几下，剪一刀 | 1 张：frame |
| 04 | 0411 气在楼上 | 24 张：ship0、ship1、ship2、ship3、ship4、ship5 等 |
| 04 | 0412 木筏能拆 | 1 张：stones |
| 04 | 0415 名声先到 | 7 张：talk0、talk1、talk2、talk3、talk4、talk5 等 |
| 07 | 0715 切成一首歌 | 1 张：bg |
| 07 | 0702 养一只回声 | 1 张：valley |
| 07 | 0710 尝一勺就知道 | 12 张：bg.0、bg.1、bg.2、bg.3、bg.4、bg.5 等 |
| 07 | 0711 洞有多大 | 2 张：room、outside |
| 07 | 0717 越拍越慢 | 2 张：sky.0、sky.1 |
| 07 | 0718 叫卖声的缝 | 5 张：street.0、street.1、street.2、street.3、street.4 |
| 07 | 0720 只翻要紧的 | 2 张：hall、front |
| 08 | 0805 风筝会哼歌 | 2 张：p-peaks-0、p-peaks-1 |

### 说“同一个”，却没说是哪一张

提示词以 The same … 开头，但没有 `ref`。每张图是单独画的，画的人看不到上一张，多半画成另一个样子。加上 `ref` 和 `refUse`，或者把样子写全。

| 谁 | 哪款 | 哪些 |
|---|---|---|
| 01 | 0112 只差一样 | 1 张：bg-night |
| 01 | 0113 先盖哪个章 | 1 张：tile-on |
| 01 | 0115 猫还没决定 | 3 张：ask-0、bg-title、bg-night |
| 01 | 0119 换，还是不换 | 24 张：bud-0、roll-0、bud-1、roll-1、bud-2、roll-2 等 |
| 01 | 0101 跟刚才的我赛跑 | 5 张：down-0、down-1、down-2、down-3、nostar |
| 02 | 0202 正负拆车场 | 4 张：strip_s、strip_l、slab、round_red |
| 02 | 0201 子弹绕一圈 | 3 张：shell_open、sheet_s、tag_shut |
| 02 | 0205 一共只有七颗 | 16 张：well_big、gun_full、parasol_shut、cork_off、donkey1、donkey2 等 |
| 02 | 0211 四个角，一张床单 | 5 张：yard1、yard2、plate_s、gold、gold_off |
| 02 | 0212 谁先松手谁去 | 1 张：plate_s |
| 02 | 0215 两件并一件 | 1 张：plate_s |
| 03 | 0314 喂大了再打 | 1 张：lamp-on |
| 04 | 0420 越修越堵 | 1 张：hollow |
| 04 | 0406 盒中盒小铺 | 2 张：torn、notally |
| 04 | 0407 地图说了算 | 7 张：c1、c2、c3、c4、rose1、rose2 等 |
| 04 | 0409 折几下，剪一刀 | 14 张：glad0、glad1、glad2、glad3、glad4、glad5 等 |
| 04 | 0410 七成会下雨 | 28 张：un0、un1、un2、un3、un4、un5 等 |
| 04 | 0411 气在楼上 | 20 张：doorOpen、hatchOpen、exitDim、standPail、swimPail、upPail 等 |
| 04 | 0412 木筏能拆 | 21 张：cover、cliff00、cliff10、cliff01、cliff11、cliff02 等 |
| 04 | 0415 名声先到 | 16 张：hero0、hero1、hero2、hero3、hero4、hero5 等 |
| 04 | 0416 林子底下的行情 | 3 张：cover、sprout、shoot |
| 04 | 0419 全村互助会 | 8 张：wide0、wide1、wide2、wide3、wide4、wide5 等 |
| 05 | 0506 一圈一圈 | 5 张：bud-warm、bud-lily-warm、pond-5、sign-done、stepleaf-shut |
| 05 | 0505 晾衣巷 | 29 张：sock-0-down、sock-0-up、sock-1-down、sock-1-up、sock-2-down、sock-2-up 等 |
| 05 | 0507 分你一块冰 | 3 张：dot-on、floe-off、floe-now |
| 05 | 0508 四十八个抽屉 | 7 张：sky-1、sky-2、sky-3、sky-4、sky-5、sheet-now 等 |
| 05 | 0510 拿月亮当钟 | 5 张：needle-true、walk-1、mark-gold、mark-bare、house-lit |
| 05 | 0512 大一步，小一步 | 7 张：mine、boy-wet、ring-no、aim-no、dot-red、dot-good 等 |
| 05 | 0515 被五条狗遛 | 17 张：under-0、over-0、fan-0、under-1、over-1、fan-1 等 |
| 05 | 0519 谁先落水 | 2 张：lamp-1、lamp-2 |
| 05 | 0118 再多一个也接得住 | 33 张：glad-0、glad-1、glad-2、glad-3、glad-4、glad-5 等 |
| 06 | 0616 泡膜抄近路 | 4 张：bell-lit、granny-glad、kid-glad、gecko-asleep |
| 06 | 0606 照到才动 | 21 张：sea-day、row0b、row1b、row2b、row-dark、dinghy-dark 等 |
| 06 | 0607 一根绳，五口钟 | 33 张：street-snow、tower-snow、bell0-sing、bell0-dim、sign0、bell1-sing 等 |
| 06 | 0608 只有刹车的电梯 | 9 张：go-on、water-on、door-on、key-lit、key-shut、lamp-on 等 |
| 06 | 0610 给猫遮太阳 | 107 张：yard1、yard2、walker1、paw-light、paw-dark、paw-off 等 |
| 06 | 0611 一升油跑到头 | 6 张：badge、pedal-on、brake-on、light-off、board-won、board-shut |
| 06 | 0614 只够一辆车 | 1 张：bay-own |
| 06 | 0617 六块踏板 | 3 张：rods、shop、desk |
| 07 | 0702 养一只回声 | 2 张：lamp1、star0 |
| 07 | 0710 尝一勺就知道 | 3 张：b.9.1、h1、h2 |
| 07 | 0711 洞有多大 | 5 张：pail0、tub1、tub2、lantern0、hut0 |
| 07 | 0717 越拍越慢 | 3 张：sky.1、up、strapon |
| 07 | 0720 只翻要紧的 | 4 张：front、off、calm、winon |
| 07 | 0802 隧道里别乱拍 | 3 张：dropoff、himeno1、cat1 |
| 07 | 0820 那天星期几 | 7 张：pin、goal、year、yleap、noteback、card1 等 |
| 09 | 0906 道听途说地图册 | 4 张：land-p-0、land-h-0、land-w-0、land-s-0 |
| 09 | 0910 留一半给回程 | 1 张：crow-day |
| 09 | 0911 飞远了才算数 | 1 张：heart-0 |
| 09 | 0916 您先请 | 1 张：dark |
| 10 | 1006 一声谷 | 1 张：plate-lit |
| 10 | 1003 今天戴谁的脸 | 19 张：me-up、ox-up、elder-ox-up、crow-up、elder-crow-up、ape-up 等 |
| 10 | 1007 一颗钉子上的村 | 5 张：garden2、hen2、plate-lit、plate-grey、plate-hot |
| 10 | 1015 一粒火星过雨夜 | 14 张：char-paper、char-match、char-hay、char-chips、char-cloth、char-cone 等 |

### 名字和 art.ts 对不上

| 谁 | 哪款 | 哪里 |
|---|---|---|
| 02 | 0215 两件并一件 | 清单里有，art.ts 里找不到（34）：cut00、cut01、cut02、cut03、trim00、trim01 等 |
| 02 | 0218 格子要对上 | 清单里有，art.ts 里找不到（2）：weave、cat |
| 01 | 0114 拔一颗就掉 | art.ts 里有、清单里没有（28）：cross、halo、i-pause、ring、rope-0、rope-0-begun、rope-0-lit、rope-1 等 |
| 02 | 0215 两件并一件 | art.ts 里有、清单里没有（11）：c--0、c--7、c000、c039、c10e、c111、c217、c222 等 |
| 03 | 0319 剪一刀长两枝 | art.ts 里有、清单里没有（17）：aim、day、day-gone、dot、dot-end、dot-kudzu、i-back、i-cut 等 |
| 07 | 0715 切成一首歌 | art.ts 里有、清单里没有（36）：ear、glow、h.boat、h.brother、h.carpenter、h.cashier、h.chess、h.choir 等 |
| 07 | 0701 第七罐面种 | art.ts 里有、清单里没有（19）：bit.0、bit.c、bit.g、bit.r、bit.w、drop、fire、flake 等 |
| 07 | 0702 养一只回声 | art.ts 里有、清单里没有（11）：arrow、back、dash、dot0、dot1、halo、ring、shut 等 |
| 07 | 0717 越拍越慢 | art.ts 里有、清单里没有（6）：breath、dark、light、lock、puff、ring |
| 07 | 0720 只翻要紧的 | art.ts 里有、清单里没有（94）：dust、finger、j.alone、j.attic、j.back、j.badge、j.bell、j.big 等 |

art.ts 里多出五张以内的没有列：看过名字，都是光点、圆圈、影子这类一直由程序画的小东西。多的那几款里也可能大半是这一类，由作者自己看一眼。

## 三、声音说明

### 栏目不全

`compose.mjs` 要 `title`、`game`、`player`、`mood`、`music`（每段有 `what`）、`effects`（每个有 `often` 和 `what`）。少了的会在给 Codex 的话里变成 undefined，少 `effects` 的会直接停。

| 谁 | 哪款 | 少了 |
|---|---|---|
| 03 | 0302 来时撒的光 | mood |
| 03 | 0306 九天窑 | mood |
| 03 | 0309 墙很薄 | mood |
| 03 | 0311 抽地毯的人 | mood |
| 03 | 0314 喂大了再打 | mood |
| 03 | 0315 五节高跷 | mood |
| 07 | 0718 叫卖声的缝 | player、mood、effects |
| 07 | 0720 只翻要紧的 | player、mood、effects |
| 07 | 0802 隧道里别乱拍 | player、mood、effects、what（每段音乐） |
| 07 | 0820 那天星期几 | player、mood、effects、what（每段音乐） |

### 写了乐器、音阶或合成方法

| 谁 | 哪款 | 几处 | 头两处 |
|---|---|---|---|
| 01 | 0116 大泡泡追小泡泡 | 1 | zh：…声音像夏天傍晚的池塘，慢、湿、圆。一到八格正好一个音阶，合成时听得见往上走。… |
| 04 | 0411 气在楼上 | 6 | quay：…The pier: accordion, a little wind, unhurried.…；deep：…In the ship: low strings, single accordion notes from far above, much… |
| 04 | 0415 名声先到 | 4 | mood：…Sunny, dry humour, small-town brass band without the band: a tuba, a whistle, two spo…；mood：…r, small-town brass band without the band: a tuba, a whistle, two spoons.… |
| 04 | 0419 全村互助会 | 1 | home：…Title and end: a few plucked strings, evening.… |
| 05 | 0118 再多一个也接得住 | 3 | night：…iet. During a show the thrown things are the drums and the tune, so nothing here may have a bea…；beat：…The beat, three of four: a brush on a drum, very quiet.… |
| 06 | 0618 合上是书，打开是城 | 2 | room：…with a soft clock; at most a few single low piano notes far apart. Loops without a seam.…；done：…Four soft notes going up, music box and felt… |
| 07 | 0717 越拍越慢 | 2 | hum：…One very low resting chord without beat; the program swells it with her…；hum：…底下的和弦… |
| 07 | 0720 只翻要紧的 | 11 | n0：…One stroke on a small wooden xylophone, dry, friendly. Step 1 of eight, upwards, G…；n1：…One stroke on a small wooden xylophone, dry, friendly. Step 2 of eight, upwards, G… |
| 07 | 0802 隧道里别乱拍 | 1 | arrive：…One warm chord, opened slowly.… |
| 10 | 1015 一粒火星过雨夜 | 1 | night：…雨夜里几下拨弦，留很多空… |
| 10 | 1016 一副盔甲四个人 | 5 | mood：…A very small brass band that takes itself seriously. Funny, warm, ne…；march：…A little parade march for a tuba, a trumpet and plucked strings, 104 beats a… |

场景里真有那件乐器，不用改：0112 只差一样、0309 墙很薄、0409 折几下，剪一刀、0718 叫卖声的缝、0818 敲窗人。

### 别的

| 谁 | 哪款 | 哪里 |
|---|---|---|
| 03 | 0314 喂大了再打 | 说明里有、现在还没有声音文件：hill、eat、lost |
| 03 | 0315 五节高跷 | 说明里有、现在还没有声音文件：night |
| 04 | 0415 名声先到 | 说明里有、现在还没有声音文件：play |
| 07 | 0701 第七罐面种 | 说明里有、现在还没有声音文件：morning、evening |
| 07 | 0702 养一只回声 | 说明里有、现在还没有声音文件：night |
| 07 | 0710 尝一勺就知道 | 说明里有、现在还没有声音文件：kitchen |
| 07 | 0711 洞有多大 | 说明里有、现在还没有声音文件：end |
| 07 | 0802 隧道里别乱拍 | line0 没有写要什么感觉；line1 没有写要什么感觉；line2 没有写要什么感觉；line3 没有写要什么感觉；line4 没有写要什么感觉；line4a 没有写要什么感觉；line4b 没有写要什么感觉；line5 没有写要什么感觉；star1 没有写要什么感觉；star2 没有写要什么感觉；说明里有、现在还没有声音文件：line0、line1、line2、line3、line4、line4a、line4b、line5 |
| 07 | 0820 那天星期几 | square 没有写要什么感觉；room 没有写要什么感觉；说明里有、现在还没有声音文件：square、room |
| 09 | 0902 排成一列上山 | 几个名字写在一格里：bonk1, bonk2, bonk3；几个名字写在一格里：ouch1, ouch2, ouch3；几个名字写在一格里：leave1, leave2, leave3 |

## 四、借来的声音

超过 3 MB 的：0309 墙很薄 3.18 MB（有借来的）；0819 竹筒一歪 3.31 MB（全是自己算的，不在“借来的不超过 3 MB”这一条里）；0805 风筝会哼歌 3.02 MB（全是自己算的，不在“借来的不超过 3 MB”这一条里）。

没有 `borrowed.md`，但有的声音和别的游戏一模一样（按文件内容比的）。分不出是谁借谁的：若是别人从这里拿去的，就不用写。

| 谁 | 哪款 | 一样的 |
|---|---|---|
| 06 | 0611 一升油跑到头 | coin 同 four-weights、hold-that-chart |
| 07 | 0715 切成一首歌 | buy 同 after-you-please、boxes-in-boxes、feed-it-first 等；coin 同 everyone-chips-in、talked-about；foot 同 four-corners、talked-about；good 同 knew-it；peel 同 knew-it、talked-about、under-the-wood 等；pop-l 同 talked-about；pour 同 map-says；spoon 同 everyone-chips-in、talked-about、under-the-wood |
| 07 | 0701 第七罐面种 | pour 同 four-weights、seven-in-ten；rain 同 four-corners、seven-in-ten |
| 07 | 0702 养一只回声 | clap 同 talked-about；star1 同 seven-between-us |
| 07 | 0710 尝一勺就知道 | bean0 同 seven-in-ten；bean1 同 seven-in-ten；buy 同 seven-in-ten；scrape 同 raft-comes-apart |
| 07 | 0711 洞有多大 | bubbles 同 air-upstairs；under 同 after-you-please、air-upstairs |
| 07 | 0717 越拍越慢 | frog 同 big-bubble |
| 07 | 0718 叫卖声的缝 | swap 同 cut-and-choose、swap-or-not |
| 07 | 0802 隧道里别乱拍 | rain 同 under-the-wood |

## 五、三种语言

把每款 `words.ts` 和 `manual.json` 里的每一句按三种语言对了一遍：有没有少一种、空着、串了语言。程序拼出来的句子（写成函数的）看不到。0906 的几处是夹在两个词中间的助词，英文和中文本来就空着，不用改。

| 谁 | 哪款 | 哪里 |
|---|---|---|
| 09 | 0906 道听途说地图册 | REL.1.1: en is empty；REL.1.1: zh is empty；REL.2.1: en is empty；REL.3.1: en is empty |

## 六、声音：响和轻

单位是 LUFS（人耳觉得多响），数字越大越响，差 10 大约听起来差一倍。音效 1975 个，中间值 -22.7；循环的声音和音乐 176 段，中间值 -18.4。这是文件本身的响度，游戏里还要乘代码给的音量。

### 特别响（音效高于 -12，循环高于 -13）

| 谁 | 哪款 | 文件 | LUFS | 峰值 dB | 代码里的音量 |
|---|---|---|---|---|---|
| 01 | 0112 只差一样 | n-flute.wav | -7.9 | -4.9 | 0.35 |
| 04 | 0412 木筏能拆 | reed.wav | -7.9 | -4.9 | 0.5 |
| 08 | 0805 风筝会哼歌 | voice.wav | -9.5 | -7.4 | 没查到 |
| 09 | 0913 全都睡着才算 | hoot.wav | -9.5 | -7.4 | 0.45 |
| 07 | 0702 养一只回声 | v5.wav | -9.7 | -7.2 | 没查到 |
| 01 | 0112 只差一样 | n-cat.wav | -9.9 | -7.4 | 没查到 |
| 10 | 1003 今天戴谁的脸 | stuck.wav | -10.6 | -8.2 | 没查到 |
| 07 | 0715 切成一首歌 | s-l.wav | -11.1 | -11.0 | 没查到 |
| 03 | 0309 墙很薄 | v-cello.wav | -11.3 | -7.3 | 没查到 |
| 03 | 0311 抽地毯的人 | waltz-reed.wav | -11.4 | -9.8 | 没查到 |
| 07 | 0715 切成一首歌 | v-low.wav | -11.6 | -8.2 | 没查到 |
| 07 | 0718 叫卖声的缝 | me1.wav | -11.7 | -7.4 | 没查到 |
| 08 | 0807 还东西的小偷 | rooster.wav | -11.7 | -9.0 | 没查到 |
| 03 | 0311 抽地毯的人 | pull2.wav | -11.8 | -5.0 | 没查到 |
| 07 | 0702 养一只回声 | v1.wav | -11.8 | -7.2 | 没查到 |
| 03 | 0311 抽地毯的人 | pull1.wav | -11.9 | -5.0 | 没查到 |
| 04 | 0419 全村互助会 | wind.wav | -12.1 | -9.0 | 0.4 |
| 08 | 0805 风筝会哼歌 | wind.wav | -12.1 | -9.0 | 没查到 |
| 07 | 0715 切成一首歌 | s-r.wav | -12.3 | -10.5 | 没查到 |

### 特别轻（低于 -33）

脚步这类每秒响几次的，轻是对的；要看的是只响一次、又要人听见的。

| 谁 | 哪款 | 文件 | LUFS | 峰值 dB | 代码里的音量 |
|---|---|---|---|---|---|
| 06 | 0618 合上是书，打开是城 | room.wav | -36.8 | -23.0 | 0.8 |
| 02 | 0219 四个砝码赶集 | step.wav | -35.8 | -26.0 | 没查到 |
| 02 | 0220 这张图先别登 | step.wav | -35.8 | -26.0 | 没查到 |
| 06 | 0610 给猫遮太阳 | cicada.wav | -35.2 | -20.7 | 0.4 |
| 09 | 0906 道听途说地图册 | step4.wav | -34.9 | -22.6 | 没查到 |
| 09 | 0911 飞远了才算数 | step4.wav | -34.9 | -22.6 | 没查到 |
| 03 | 0302 来时撒的光 | step2.wav | -34.7 | -19.1 | 没查到 |
| 04 | 0407 地图说了算 | step4b.wav | -34.7 | -19.1 | 没查到 |
| 09 | 0906 道听途说地图册 | step2.wav | -34.7 | -19.9 | 没查到 |
| 09 | 0910 留一半给回程 | step2.wav | -34.7 | -19.1 | 没查到 |
| 09 | 0911 飞远了才算数 | step2.wav | -34.7 | -19.9 | 没查到 |
| 09 | 0913 全都睡着才算 | step2.wav | -34.7 | -19.9 | 0.3 |
| 09 | 0916 您先请 | step2.wav | -34.7 | -19.9 | 没查到 |
| 09 | 0906 道听途说地图册 | step3.wav | -34.2 | -22.8 | 没查到 |
| 09 | 0911 飞远了才算数 | step3.wav | -34.2 | -22.8 | 没查到 |
| 09 | 0916 您先请 | step3.wav | -34.2 | -22.8 | 没查到 |
| 03 | 0319 剪一刀长两枝 | bloom1.wav | -34.1 | -23.6 | 没查到 |
| 04 | 0416 林子底下的行情 | grow.wav | -34.1 | -23.6 | 0.35 |
| 09 | 0906 道听途说地图册 | step1.wav | -34.0 | -22.0 | 没查到 |
| 09 | 0911 飞远了才算数 | step1.wav | -34.0 | -22.0 | 没查到 |
| 09 | 0913 全都睡着才算 | step1.wav | -34.0 | -22.0 | 0.4 |
| 09 | 0916 您先请 | step1.wav | -34.0 | -22.0 | 没查到 |
| 06 | 0606 照到才动 | sea.wav | -33.9 | -21.4 | 0.12 |
| 04 | 0407 地图说了算 | step1b.wav | -33.7 | -21.2 | 没查到 |
| 08 | 0803 别让钟停 | c-rain.wav | -33.7 | -25.5 | 没查到 |
| 03 | 0319 剪一刀长两枝 | bloom2.wav | -33.5 | -24.0 | 没查到 |
| 03 | 0311 抽地毯的人 | step4.wav | -33.5 | -22.5 | 没查到 |
| 04 | 0407 地图说了算 | step1a.wav | -33.4 | -19.7 | 没查到 |
| 03 | 0309 墙很薄 | put2.wav | -33.3 | -18.6 | 没查到 |
| 03 | 0311 抽地毯的人 | step3.wav | -33.3 | -18.6 | 没查到 |
| 01 | 0114 拔一颗就掉 | wind1.wav | -33.2 | -21.2 | 没查到 |
| 01 | 0114 拔一颗就掉 | wind3.wav | -33.2 | -21.1 | 没查到 |
| 01 | 0114 拔一颗就掉 | wind2.wav | -33.1 | -22.0 | 没查到 |
| 03 | 0309 墙很薄 | put1.wav | -33.1 | -22.3 | 没查到 |
| 03 | 0311 抽地毯的人 | step1.wav | -33.1 | -22.3 | 没查到 |
| 04 | 0407 地图说了算 | step3a.wav | -33.1 | -22.3 | 没查到 |
| 07 | 0715 切成一首歌 | oil.wav | -33.1 | -16.2 | 0.35 |

### 整款偏响或偏轻

各款音效的中间值，和一百款的中间值 -22.9 相差 5 以上的。换着玩时会觉得忽大忽小。

| 谁 | 哪款 | 音效的中间值 | 相差 |
|---|---|---|---|
| 04 | 0407 地图说了算 | -30.1 | -7.2 |
| 06 | 0616 泡膜抄近路 | -28.5 | -5.6 |
| 01 | 0115 猫还没决定 | -28.3 | -5.4 |
| 03 | 0311 抽地毯的人 | -17.7 | +5.2 |
| 10 | 1003 今天戴谁的脸 | -17.7 | +5.2 |

## 七、爆音

没有。超过满格的采样点 0 个，被削平的波顶 0 处，峰值高于 -1 dB 的 0 个。这是单个文件；几十个声音叠在一起响时的峰值没有量。

放一次的声音，结尾没有收住就断了（最后一点还在 -25 dB 以上，会“咔”一声；如果它其实是循环放的，就不算）：

| 谁 | 哪款 | 文件 | 结尾 dB |
|---|---|---|---|
| 02 | 0211 四个角，一张床单 | rain.wav | -20.0 |
| 02 | 0211 四个角，一张床单 | wind.wav | -11.0 |
| 03 | 0309 墙很薄 | v-cello.wav | -8.0 |
| 03 | 0309 墙很薄 | v-radio3.wav | -19.0 |
| 03 | 0311 抽地毯的人 | waltz-bells.wav | -22.0 |
| 04 | 0410 七成会下雨 | rain1.wav | -19.0 |
| 04 | 0410 七成会下雨 | rain3.wav | -20.0 |
| 06 | 0611 一升油跑到头 | engine.wav | -18.0 |
| 07 | 0802 隧道里别乱拍 | rain.wav | -15.0 |
| 07 | 0802 隧道里别乱拍 | wind.wav | -20.0 |
| 09 | 0913 全都睡着才算 | hoot.wav | -8.0 |
| 10 | 1014 别砸那只花瓶 | hit-chest.wav | -23.0 |

## 八、循环的接口

查了 173 段。看两件事：结尾接回开头时波形跳不跳，接口处有没有一段空白。

### 会“咔”一声的（要改）

最后几个采样点淡到 0，开头却不是 0，每转一圈响一下。改法：去掉结尾的淡出，把最后一小段叠到开头上。

| 谁 | 哪款 | 文件 | 一圈几秒 | 接口处的跳动 |
|---|---|---|---|---|
| 06 | 0614 只够一辆车 | drive.wav | 3.0 | 平常的 314 倍 |
| 06 | 0611 一升油跑到头 | tyre.wav | 4.4 | 平常的 62 倍 |
| 06 | 0614 只够一辆车 | reverse.wav | 3.0 | 平常的 21 倍 |
| 06 | 0607 一根绳，五口钟 | wind.wav | 7.0 | 平常的 16 倍 |

### 可能听得出的

跳动比上面小得多；若开头正好是一下重音，就听不出来。请用耳朵听一次。

| 谁 | 哪款 | 文件 | 一圈几秒 | 接口处的跳动 |
|---|---|---|---|---|
| 03 | 0319 剪一刀长两枝 | street.mp3 | 96.0 | 平常的 6 倍 |
| 09 | 0902 排成一列上山 | big.mp3 | 75.0 | 平常的 6 倍 |
| 09 | 0906 道听途说地图册 | isle.mp3 | 96.0 | 平常的 6 倍 |
| 09 | 0910 留一半给回程 | hut.mp3 | 45.71 | 平常的 5 倍 |
| 10 | 1007 一颗钉子上的村 | sway.mp3 | 53.33 | 平常的 5 倍 |
| 10 | 1015 一粒火星过雨夜 | night.mp3 | 43.64 | 平常的 6 倍 |

### 接口处停一下的

头尾加起来有 0.1 秒以上没有声音。有的是故意的：打呼噜、一问一答、演完一段的收尾。连着响的音乐就该接上。08 的七段是故意的：各家的动静轮流响，戏演完有收尾。

| 谁 | 哪款 | 文件 | 一圈几秒 | 空白几秒 |
|---|---|---|---|---|
| 03 | 0315 五节高跷 | river.mp3 | 85.71 | 0.20 |
| 04 | 0411 气在楼上 | under.wav | 4.0 | 0.31 |
| 05 | 0519 谁先落水 | mouth.wav | 25.6 | 0.26 |
| 08 | 0816 坐开一点 | play0.wav | 7.77 | 0.53 |
| 08 | 0816 坐开一点 | play1.wav | 8.68 | 0.33 |
| 08 | 0816 坐开一点 | play2.wav | 7.42 | 0.49 |
| 08 | 0818 敲窗人 | p-goose.wav | 8.89 | 1.61 |
| 08 | 0818 敲窗人 | p-horn.wav | 8.89 | 0.27 |
| 08 | 0818 敲窗人 | p-pan.wav | 8.89 | 0.77 |
| 08 | 0818 敲窗人 | snore.wav | 2.22 | 0.34 |
| 10 | 1003 今天戴谁的脸 | high.mp3 | 41.74 | 0.15 |
| 10 | 1003 今天戴谁的脸 | low.mp3 | 36.92 | 0.11 |

## 九、每款一行

“要改”只数二、三节里挡住画图或配音的。

| 谁 | 哪款 | 图 | 音乐／音效 | 声音文件 | MB | 封面图 | 说明书 | 词句（三语各一算一句） | 清单 |
|---|---|---|---|---|---|---|---|---|---|
| 01 | 0114 拔一颗就掉 | 60 | 2／19 | 28 | 1.7 | 有 | 有 | 133 | 可以 |
| 01 | 0111 兑到刚刚好 | 69 | 2／14 | 19 | 1.92 | 有 | 有 | 158 | 要改 |
| 01 | 0112 只差一样 | 69 | 1／17 | 19 | 1.3 | 有 | 有 | 134 | 要改 |
| 01 | 0113 先盖哪个章 | 92 | 2／10 | 16 | 1.78 | 有 | 有 | 136 | 要改 |
| 01 | 0115 猫还没决定 | 50 | 2／13 | 17 | 1.83 | 有 | 有 | 121 | 要改 |
| 01 | 0116 大泡泡追小泡泡 | 82 | 2／13 | 15 | 1.83 | 有 | 有 | 118 | 要改 |
| 01 | 0119 换，还是不换 | 88 | 2／13 | 17 | 1.52 | 有 | 有 | 142 | 可以 |
| 01 | 0101 跟刚才的我赛跑 | 97 | 2／18 | 25 | 2.75 | 有 | 有 | 160 | 可以 |
| 01 | 0105 你切我选 | 没有 | 没有 | 19 | 1.11 | 有 | 有 | 188 | 要改 |
| 01 | 0110 齿轮钟表铺 | 还没开始 |  |  |  |  |  |  |  |
| 02 | 0202 正负拆车场 | 140 | 2／22 | 34 | 1.66 | 有 | 有 | 149 | 要改 |
| 02 | 0201 子弹绕一圈 | 144 | 2／26 | 39 | 1.61 | 有 | 有 | 124 | 要改 |
| 02 | 0205 一共只有七颗 | 166 | 2／25 | 36 | 1.87 | 有 | 有 | 149 | 要改 |
| 02 | 0211 四个角，一张床单 | 121 | 1／21 | 28 | 2.07 | 有 | 有 | 137 | 要改 |
| 02 | 0212 谁先松手谁去 | 146 | 1／18 | 23 | 1.21 | 有 | 有 | 160 | 要改 |
| 02 | 0215 两件并一件 | 123 | 1／18 | 26 | 1.73 | 有 | 有 | 116 | 要改 |
| 02 | 0218 格子要对上 | 90 | 1／14 | 19 | 1.13 | 有 | 有 | 177 | 要改 |
| 02 | 0219 四个砝码赶集 | 103 | 1／16 | 19 | 1.1 | 有 | 有 | 135 | 要改 |
| 02 | 0220 这张图先别登 | 111 | 1／16 | 19 | 1.5 | 有 | 有 | 160 | 要改 |
| 02 | 0408 晚一分钟 | 还没开始 |  |  |  |  |  |  |  |
| 03 | 0319 剪一刀长两枝 | 80 | 1／16 | 28 | 1.47 | 没有 | 有 | 135 | 要改 |
| 03 | 0301 骨牌追上来了 | 100 | 1／17 | 24 | 1.76 | 没有 | 有 | 136 | 要改 |
| 03 | 0302 来时撒的光 | 90 | 1／18 | 28 | 1.16 | 没有 | 有 | 150 | 要改 |
| 03 | 0306 九天窑 | 205 | 1／17 | 23 | 1.31 | 没有 | 有 | 208 | 要改 |
| 03 | 0309 墙很薄 | 154 | 1／30 | 32 | 3.18 | 没有 | 有 | 188 | 要改 |
| 03 | 0311 抽地毯的人 | 193 | 1／19 | 34 | 2.28 | 没有 | 有 | 148 | 要改 |
| 03 | 0314 喂大了再打 | 195 | 2／22 | 45 | 2.09 | 没有 | 有 | 169 | 要改 |
| 03 | 0315 五节高跷 | 113 | 3／25 | 42 | 2.04 | 没有 | 有 | 144 | 要改 |
| 03 | 0316 请先喝杯茶 | 还没开始 |  |  |  |  |  |  |  |
| 03 | 0317 拆东墙补西墙 | 还没开始 |  |  |  |  |  |  |  |
| 04 | 0420 越修越堵 | 70 | 1／16 | 24 | 1.34 | 有 | 有 | 168 | 可以 |
| 04 | 0406 盒中盒小铺 | 106 | 1／19 | 20 | 1.67 | 有 | 有 | 156 | 可以 |
| 04 | 0407 地图说了算 | 83 | 1／22 | 23 | 1.59 | 有 | 有 | 138 | 可以 |
| 04 | 0409 折几下，剪一刀 | 95 | 1／14 | 15 | 1.51 | 有 | 有 | 150 | 可以 |
| 04 | 0410 七成会下雨 | 104 | 1／10 | 20 | 2.81 | 有 | 有 | 294 | 可以 |
| 04 | 0411 气在楼上 | 115 | 2／18 | 21 | 1.92 | 有 | 有 | 183 | 可以 |
| 04 | 0412 木筏能拆 | 138 | 0／16 | 18 | 1.51 | 有 | 有 | 221 | 要改 |
| 04 | 0415 名声先到 | 160 | 1／14 | 14 | 0.32 | 有 | 有 | 27 | 要改 |
| 04 | 0416 林子底下的行情 | 42 | 0／11 | 13 | 0.91 | 有 | 有 | 28 | 要改 |
| 04 | 0419 全村互助会 | 208 | 2／11 | 15 | 1.68 | 有 | 有 | 29 | 要改 |
| 05 | 0506 一圈一圈 | 120 | 1／29 | 30 | 1.77 | 有 | 有 | 154 | 要改 |
| 05 | 0502 一寸高低 | 93 | 1／34 | 35 | 2.81 | 有 | 有 | 176 | 要改 |
| 05 | 0505 晾衣巷 | 118 | 1／29 | 30 | 2.27 | 有 | 有 | 154 | 要改 |
| 05 | 0507 分你一块冰 | 53 | 1／19 | 20 | 2.5 | 有 | 有 | 180 | 要改 |
| 05 | 0508 四十八个抽屉 | 154 | 2／18 | 20 | 2.66 | 有 | 有 | 140 | 要改 |
| 05 | 0510 拿月亮当钟 | 128 | 2／10 | 12 | 2.5 | 有 | 有 | 195 | 要改 |
| 05 | 0512 大一步，小一步 | 56 | 1／20 | 21 | 1.59 | 有 | 有 | 111 | 要改 |
| 05 | 0515 被五条狗遛 | 85 | 1／14 | 15 | 2.09 | 有 | 有 | 154 | 要改 |
| 05 | 0519 谁先落水 | 280 | 2／12 | 14 | 1.84 | 有 | 有 | 172 | 要改 |
| 05 | 0118 再多一个也接得住 | 97 | 2／22 | 24 | 2.22 | 有 | 有 | 128 | 要改 |
| 06 | 0616 泡膜抄近路 | 23 | 1／9 | 13 | 1.15 | 没有 | 有 | 141 | 可以 |
| 06 | 0606 照到才动 | 111 | 1／14 | 20 | 2.34 | 没有 | 有 | 117 | 可以 |
| 06 | 0607 一根绳，五口钟 | 186 | 0／10 | 18 | 2.04 | 没有 | 有 | 118 | 可以 |
| 06 | 0608 只有刹车的电梯 | 127 | 1／18 | 19 | 1.26 | 没有 | 有 | 140 | 可以 |
| 06 | 0610 给猫遮太阳 | 187 | 0／17 | 17 | 1.56 | 没有 | 有 | 132 | 可以 |
| 06 | 0611 一升油跑到头 | 230 | 0／15 | 15 | 2.37 | 没有 | 有 | 111 | 可以 |
| 06 | 0614 只够一辆车 | 90 | 0／15 | 15 | 2.08 | 没有 | 有 | 119 | 可以 |
| 06 | 0617 六块踏板 | 63 | 0／19 | 19 | 1.32 | 没有 | 有 | 144 | 可以 |
| 06 | 0618 合上是书，打开是城 | 54 | 1／14 | 15 | 1.22 | 没有 | 有 | 145 | 要改 |
| 06 | 0102 借风而行 | 还没开始 |  |  |  |  |  |  |  |
| 07 | 0715 切成一首歌 | 70 | 0／24 | 24 | 0.89 | 有 | 有 | 227 | 要改 |
| 07 | 0701 第七罐面种 | 57 | 2／26 | 26 | 2.02 | 有 | 有 | 224 | 可以 |
| 07 | 0702 养一只回声 | 85 | 1／26 | 26 | 1.65 | 有 | 有 | 219 | 可以 |
| 07 | 0710 尝一勺就知道 | 116 | 1／14 | 14 | 0.79 | 有 | 有 | 227 | 可以 |
| 07 | 0711 洞有多大 | 49 | 1／26 | 26 | 2.84 | 有 | 有 | 146 | 可以 |
| 07 | 0717 越拍越慢 | 88 | 0／31 | 31 | 2.92 | 有 | 有 | 123 | 可以 |
| 07 | 0718 叫卖声的缝 | 84 | 0／28 | 28 | 2.4 | 有 | 有 | 154 | 要改 |
| 07 | 0720 只翻要紧的 | 151 | 0／20 | 20 | 1.17 | 有 | 有 | 195 | 要改 |
| 07 | 0802 隧道里别乱拍 | 206 | 8／31 | 31 | 2.3 | 有 | 有 | 296 | 要改 |
| 07 | 0820 那天星期几 | 110 | 2／22 | 22 | 1.66 | 有 | 有 | 256 | 要改 |
| 08 | 0819 竹筒一歪 | 41 | 0／13 | 18 | 3.31 | 没有 | 有 | 185 | 可以 |
| 08 | 0803 别让钟停 | 42 | 0／35 | 35 | 2.83 | 没有 | 有 | 155 | 可以 |
| 08 | 0805 风筝会哼歌 | 170 | 0／23 | 23 | 3.02 | 没有 | 有 | 168 | 可以 |
| 08 | 0807 还东西的小偷 | 249 | 5／34 | 39 | 2.73 | 没有 | 有 | 162 | 可以 |
| 08 | 0809 半步 | 88 | 6／18 | 24 | 2.13 | 没有 | 有 | 193 | 可以 |
| 08 | 0814 跟着前面那只学 | 98 | 2／17 | 19 | 1.56 | 没有 | 有 | 154 | 可以 |
| 08 | 0815 替你尝一颗 | 129 | 2／17 | 19 | 2.12 | 没有 | 有 | 135 | 可以 |
| 08 | 0816 坐开一点 | 133 | 4／20 | 24 | 2.67 | 没有 | 有 | 172 | 可以 |
| 08 | 0817 敲掉一堵墙 | 95 | 1／18 | 19 | 1.49 | 没有 | 有 | 151 | 可以 |
| 08 | 0818 敲窗人 | 86 | 6／20 | 26 | 2.53 | 没有 | 有 | 167 | 可以 |
| 09 | 0912 往下瞄一点 | 60 | 2／11 | 13 | 1.41 | 有 | 有 | 92 | 可以 |
| 09 | 0902 排成一列上山 | 63 | 2／17 | 25 | 2.1 | 有 | 有 | 156 | 可以 |
| 09 | 0904 过路台阶 | 74 | 2／26 | 28 | 2.4 | 有 | 有 | 162 | 可以 |
| 09 | 0906 道听途说地图册 | 102 | 2／24 | 26 | 2.07 | 有 | 有 | 219 | 要改 |
| 09 | 0910 留一半给回程 | 95 | 2／19 | 21 | 1.56 | 有 | 有 | 224 | 可以 |
| 09 | 0911 飞远了才算数 | 87 | 2／29 | 31 | 2.42 | 有 | 有 | 117 | 可以 |
| 09 | 0913 全都睡着才算 | 94 | 2／26 | 28 | 2.45 | 有 | 有 | 125 | 可以 |
| 09 | 0916 您先请 | 98 | 2／23 | 25 | 1.75 | 有 | 有 | 208 | 可以 |
| 09 | 0918 就知道你下这儿 | 没有 | 没有 | 19 | 2.32 | 没有 | 有 | 263 | 要改 |
| 09 | 0920 当面洗牌 | 还没开始 |  |  |  |  |  |  |  |
| 10 | 1006 一声谷 | 71 | 1／12 | 13 | 0.59 | 有 | 有 | 208 | 可以 |
| 10 | 1003 今天戴谁的脸 | 110 | 2／33 | 35 | 1.82 | 有 | 有 | 334 | 可以 |
| 10 | 1007 一颗钉子上的村 | 126 | 1／24 | 25 | 1.6 | 有 | 有 | 208 | 可以 |
| 10 | 1010 照牌子办事的镇 | 389 | 2／24 | 26 | 1.28 | 有 | 有 | 297 | 可以 |
| 10 | 1011 圆规腿 | 121 | 2／22 | 24 | 1.28 | 有 | 有 | 146 | 可以 |
| 10 | 1014 别砸那只花瓶 | 136 | 2／34 | 36 | 1.47 | 有 | 有 | 170 | 可以 |
| 10 | 1015 一粒火星过雨夜 | 136 | 1／25 | 26 | 1.5 | 有 | 有 | 202 | 可以 |
| 10 | 1016 一副盔甲四个人 | 97 | 2／25 | 27 | 1.42 | 有 | 有 | 172 | 可以 |
| 10 | 1017 一锅汤的队伍 | 还没开始 |  |  |  |  |  |  |  |
| 10 | 1018 口袋里的七招 | 还没开始 |  |  |  |  |  |  |  |

## 十、再跑一次

```
cd games/subgame
python3 art-tool/check-lists-100.py lists [游戏 …]    # 约半分钟
python3 art-tool/check-lists-100.py sounds [游戏 …]   # 全部约两分钟
python3 art-tool/check-lists-100.py write             # 重写这个文件
```
