# 声音

声音由 Codex 照六份需求做，都在 `../../art-tool/sound/briefs/`：`soulwork.json`（战斗和走路），`soulwork-world.json`（环境、怪物、大秤、音乐），`soulwork-field.json`（坠物原的空气、掉东西、新武器），`soulwork-kin.json`（坠物原三种怪和一家子），`soulwork-pillar.json`（秤柱的空气、长音、三种怪和扶正的），`soulwork-small.json`（两片的小声音，长尺和铅坠打中）。

| 文件 | 做什么 |
|---|---|
| `ear.ts` | 听一步里发生的事，看身体，放声音。主程序只调 `tell` 和 `update`，不用自己挑名字 |
| `install.mjs` | 把六批声音放进 `assets/sfx`，写 `sounds.ts` |
| `fight.py` `world.py` `field.py` `kin.py` `pillar.py` `small.py` | 算出声音的程序，再跑一遍结果一样 |
| `check-ear.mjs` | 用真的规则打几场、走一段，查名字都在、出手的声音对得上、不挤成一团 |
| `mix.py` | 把上面那几场混成能听的文件 |
| `FIELD-PILLAR.md` | 坠物原和秤柱中段的声音单子；标 ○ 的还没做 |

## 接法（10）

```ts
import { Ear } from './sound/ear';
ear = new Ear(ctx, world);          // 进场景
ear.tell(n);                        // 每条消息，和现在的 tell 并排
ear.update(dt, this.open);          // 每一帧最后，菜单开着时第二个是 true
ear.stop();                         // 离开场景
```
接上以后，`play.ts` 里 `this.sound(...)` 那些都去掉，不然会响两遍。只有菜单里的归主程序：锁定 `lock`，换装备 `gear`，升级 `grow`，用 `hear(ctx, 名字)`。标题画面自己放 `ctx.audio.music('title', { volume: 0.5, fade: 2 })`。

- 出手的风声比打中早一点响，所以按身体的时钟排，不等 `swing` 那条消息。
- 怪物的每一招响什么，写在 `ear.ts` 的 `SAYS`；坠物原和秤柱的怪按种分开写在 `OWN`，因为招式有重名。查一招用 `saysOf(种, 招)`。招式改名或加新招要告诉 08。预备的声音正好在打中那一刻结束，闭着眼也躲得开。
- 某种敌人独有的声音还要写进 `VOICES`：它在的场景才取进内存，走远就放掉。漏写的话 `check-world.mjs` 会报错。`check-ear.mjs` 会查有没有放一个不在内存里的声音，也查正在响的会不会被放掉。
- 所在的地方由地形自己决定：头上有顶是厅里，旁边是深渊是悬崖，四面有墙是坑，其他是关口的风。新的一片不用填。
- 坠物原（片的 `id` 是 `field`）自己认得出露天、堆顶（地面 `look` 是 `junk`）、堆里（头上有顶）。地形看不出来的，在片里写 `airs: [{ air, at: [x, y, z], r }]`：`air-below-pan` 高盘正下方，`home` 没有墙的家（踏进去风退开），`doors` 门田（一阵风过，门挨个响）。
- 坠物原的风一阵一阵来，隔 15 到 40 秒。`ear.gust` 是这阵风开始以后的秒数，2.5 秒到主角身上，6 秒过去；草和布跟着它动。
- 上面掉东西：影子出现响 `drop-loose`，落地前 1.2 秒响 `drop-fall`，落地响哪一种按那一处定，每次一样；`falls` 的 `id` 里写 `mattress` 或 `clock` 就响床垫、座钟。
- 灯的火声来自 `Area.lamps`，看见之前先听见。
- 大怪的曲子三段，同一个速度，越轻越快：剩 68% 换第二段，飘起来换第三段。
- 一家子和扶正的各两段：散开（`collapse`）、站直（`stand`）那一招开始时换第二段。三场的曲子写在 `SONGS`。
- 怪物还没发现人时，各有一种日常的声音，写在 `NEAR`；发现了就停。翻东西的只要站着翻就一直响。
- 一家子在开打以前自己敲桌子数人：0.5 秒第一下，隔 0.6 秒，六下，第七下是空椅子挪了一点，6 秒一轮（`KNOCK`）。
- 秤柱（片的 `id` 是 `pillar`）有两声长音，针的永远准，楼的按人站的高度走高一点点：24 米合在一起，84 米以上错得最开（`CROOKED`）。头上有楼板是 `air-stairs`，没有是 `air-shaft`。断木撑旁边写 `airs` 的 `props`。铅坠第一次放下（`opened`，`pillar-plumb`）响一次 `plumb-falls`。
- 秤柱楼顶那扇不开的门：`street-behind`，离门 9 米以内才有，越近越清楚；扶正的倒下以前一直没有（`STREET`）。门要是挪了地方，改 `STREET.at`。
- 界面的纸声（09 在菜单里放）：`ui-open` `ui-close` `ui-page` `ui-move` `ui-seal` `ui-coin` `ui-slip`。有 `ear` 的地方用 `ear.play('ui-move')`，标题画面用 `hear(ctx, 'ui-move')`，名字都不带数字。
- 换空气：新的文件到了才开始换，没到之前旧的一直响；同一片里换 2.5 秒，过交界换 5 秒，一升一落合起来一样响。`AIR` 里的音量是按 300 Hz 以上量出来的，各处差不多响（露天和高盘底下故意静一点）。换了空气的文件要重新量。
- 小声音认的是告示的编号，挪了位置也跟着走，改名要告诉 08：`look-rope` 绳桩，`look-clocks` 九座钟，`look-wedges` 看针人的碗。没有墙的家里站 6、15、24 秒，隔壁各响一声，每间一次。通往矮门的小路（z -112 那一条，`PATH`）上脚步和风都轻下来。
- 身上带着门铃（`doorbell`），9 米内有躲着没动的怪物就轻轻响一次，一只一次。撑伞下落时响 `umbrella-opens`，一直到落地循环 `umbrella-falls`。
- 平时没有音乐。

## 名字

| 名字 | 什么时候响 |
|---|---|
| `swing` `swing-heavy` | 武器真正挥出去的那一刻，不是按键的那一刻。`swing` 最响处在开头 0.1 秒内，`swing-heavy` 在 0.15 秒 |
| `hit` `hit-heavy` | 碰到怪物的那一帧。停顿也从这一帧开始 |
| `hit-iron` | 刀被弹回来 |
| `on-stone` `on-wood` `on-lead` `on-iron` `on-soft` | 被打的那一边的回声，和兵器自己的打中声同一刻响。怪是什么做的写在 `ear.ts` 的 `MADE`（没写的是布和身体），墙按 `look` 写在 `WALLS`（没写的是石头）。新的怪、新的墙面请告诉 08 |
| `block` `block-heavy` `guard-break` | 盾挡住，勉强挡住重击，被打破防。三个只响一个 |
| `parry` | 弹开成功的那一帧。这一刻不要同时放 `block` 或 `hit-iron` |
| `riposte` | 处决和背刺开始刺入的那一帧；0.6 秒是拔出来，动作对准它 |
| `roll` `roll-heavy` | 翻滚开始。超重和重装用 `roll-heavy` |
| `step-stone` `step-earth` `step-wood` `step-water` `step-iron` | 脚落地的那一帧，按脚下的地面选。走路音量 0.35，跑 0.55 |
| `gear` | 穿重甲时每两步一次，音量 0.25 |
| `land` | 跳下落地 |
| `spent` | 体力刚到零，只响一次；回满一半以前不再响 |
| `hurt` | 玩家挨打 |
| `drink` | 喝药开始；0.45 秒是咽下去，血从这时开始回 |
| `empty` | 按了喝药但没有了 |
| `lock` | 锁定，换目标 |
| `foe-down` `weight` | 还没有自己声音的敌人倒下；重量落到身上，比倒下晚 0.6 秒 |
| `death` | 玩家死。其他声音在 0.3 秒内收掉 |
| `air-pit` `air-gate` `air-hall` `air-cliff` | 四种地方的空气，一直循环 |
| `far-chain` `far-fall` `far-rope` `paper` `scale-small` | 远处偶尔一声，打架时不响 |
| `scale-moves` | 大怪倒下后，大秤转动；7 秒时停住 |
| `lamp-near` `lamp-lit` `rest` `wake` `grow` | 灯的火，点灯，坐下，醒来，升级 |
| `weight-left` `weight-back` | 重量留在地上，捡回来 |
| `door` `door-shut` `bar` `lift` `lift-stop` `too-light` `too-heavy` `mist` `found` | 门，打不开，拿开门闩，升降台，太轻，板子要断，雾门，拿到东西 |
| `tied-…` `laden-…` `hook-…` `gate-…` `notice` | 拴脚的，背铅的，钩秤的，大怪，发现了人 |
| `opened` `stagger` `heavier` `lighter` `weight-lost` | 架势打空、可以处决；踉跄；负担重一档、轻一档；旧的那堆永远没了 |
| `gulp-windup` `swoop-windup` `drop-windup` `billow-windup` `slap-windup` `slap-last` `slap` | 大怪每一招自己的预备声，和扇过去的那一下 |
| `stamp-windup` `belly-windup` `spew-windup` `shove-windup` `rake-windup` | 大怪抬腿、挺起来压下、要吐铅；背铅的收肘；钩秤的往回带钩 |
| `reap-windup` `heave-knees` `tied-drag` `thrown-lead` | 举钩劈，蹲得更深，石头拖起来转，铅块飞过 |
| `beat1` `beat2` `beat3` | 连着第一、二、三下跟上钟摆的拍子 |
| `shattered` `burst` | 窗扇的玻璃碎；落在枕头上 |
| `gust` `gust-doors` `home-in` `home-out` | 一阵风，门挨个响，踏进踏出没有墙的家 |
| `drop-loose` `drop-fall` `drop-wardrobe` `drop-bed` `drop-chairs` `drop-mattress` `drop-clock` | 上面掉东西 |
| `junk-breaks` `step-junk` `bolt-soft` | 踩穿，走在家具堆上，裹着布的插销（还没有接） |
| `shut-…` `catch-…` `rummage-…` `rummage` | 关着门的，接人的，翻东西的 |
| `count-1` 到 `count-6` `count-missing` | 一家子坐着敲桌子，六个人六种敲法；空着的那一位 |
| `tread-1` 到 `tread-6` | 同样六个人站起来跺脚 |
| `house-…` `ring-…` | 一家子还是房子时；散开以后手拉手 |
| `needle` `tower` `air-shaft` `air-stairs` | 针的长音，楼的长音，柱心，楼梯和廊子 |
| `above` `below` `props-creak` `plumb-falls` | 上面有人过日子，很深处有东西翻身，断木撑，铅坠落到底 |
| `lean-…` `carve-…` `call-…` `ruler-…` | 顶着的，改零的，报数的（`call-1` 是它自己，2 到 4 一层比一层远），扶正的 |
| `anchor-rope` `clocks` `home-cup` `home-chair` `home-page` `drop-far` | 绳桩，九座钟，隔壁的三声，远处掉下东西 |
| `doorbell` `umbrella-opens` `umbrella-falls` `hooks-catch` `bowl-wood` | 门铃，撑伞，挂在伞下，衣帽架卡住对方，碗自己转半圈 |
| `plumb-swing` `hit-plumb` | 铅坠出手、打中 |
| 音乐 `house1` `house2` `ruler1` `ruler2` | 一家子两段，扶正的两段 |
| 音乐 `title` `lamp` `boss1` `boss2` `boss3` | 标题，坐在灯旁，大怪三段 |

## 高盘和吊链（第三批，地图还没搭，先接好）

程序是 `high.py`、`chain.py`，自己写的，没有用 Codex。片子的编号认 `high` 和 `chain`。

**给 06：摆好这些地方，声音就自己响**

| 写在哪 | 写什么 | 听见什么 |
|---|---|---|
| 区域的 `airs` | `air-court` 院子，`air-dome` 圆顶，`air-ropes` 绳井，`air-gap` 断口 | 那一处自己的空气。没写的地方：高盘有顶是空屋，没顶是街；吊链铁上是环，毡子和稻草上是垫满的屋 |
| 区域的 `airs` | `morning` | 走进这个圈，天花板上一句“早上好”，每次回来都有。一家一个 |
| 区域的 `airs` | `morning-light`、`morning-lost` | “今天也很轻”和“刚才我要说什么来着”，一辈子只响一次。`morning-lost` 全片只摆一个 |
| 区域的 `airs` | `joint-padded`、`joint-bare` | 接头：垫着的闷，没有垫的尖 |
| 告示 | `look-tautrope` | 收绳的倒下以后，14 米内听得见往下那一根，一直同一个音 |
| 告示 | `look-thin` | 12 米内听得见两个人中间的链子 |
| 地板的 `look` | `iron`、`felt`、`quilt`、`straw` | 脚步、落地、翻滚。吊链里的 `iron` 带着整环的回声 |
| 自己动的升降台 | 高盘里就是浮席 | `mat-goes`、`mat-stops` |

环越往上，风的音越高一点（一环 23.7 米，从区域的 `start` 算起）。

**敲墙、听筒、吊索（12-27 接好）**，都不用别人发新的消息：
- 吊链里没有怪在追的时候，砍到或戳到铁墙（`look` 是 `iron`，栏杆不算）就是敲墙，响 `wall-knock`，不再响武器砍铁的声音。停手 1.9 秒以后楼上回敲：第二环比玩家多一下，第四环一样多，别的环没有人回，玩家的最多算五下。第几环按他的高度算（`KNOCKS`）；**改了环的高度、敲的办法，要改这里**。打起来的时候墙就是墙，没有人回。
- 戴着听铁筒，`overheard` 来了响 `tube-hears`，越远越轻，一次听完（4.2 秒）才有下一次。
- `chain-cable` 那趟车从头到尾响 `cable-slide`，到了响 `lift-stop`；换了名字要改 `CABLE`。
- 铅渣落在吊链的铁上响 `crumb-rings`；放下的重量被扫着走响一次 `load-swept`；`cord-cut` 先断绳，0.35 秒后在高盘里袍子升走。
- 一刀砍过几个人，材质声和踉跄声 0.2 秒里只响一次（`ONCE`）。一个拉一个的松手时已经响过，倒下不再响第二遍。

第七环的小链子接好了（12-27）：砍进去铁响一声，刀太轻只碰一下，站上去铁边吱一声，断了 `two-parted`，滑脱 `two-freed`，之后 `two-chain` 不再响。曲子 `gap` 很安静，断口那里照设定只有风和链子，不放；想放在滑回早秤街那一段。

**怪**：高盘的三种和收绳的，每一招的预备声都按 02 的时间做好接好了，最响处就是打到的那一刻；改了 `hit` 要跑 `check-ear.mjs`。吊链的四种（贴着听的、一个拉一个的、散开的、刮锈的）也一样，招招都有；八种怪在 `check-ear.mjs` 里各打两场（收绳的打到赢一场）。绳子的消息都有声音，绷直是一声低音，拖人的时候绞盘一直转（`gather-hauls`）。
收绳的曲子 `gather1`、`gather2` 小节一样，按他的 `phase` 换；倒下 2 秒后绳子松，8 秒后 `gather-end` 响一遍，剩一个低音。

## 三个结局的十五张画面（`shots.ts`，程序 `shots.py`）

照 `docs/SHOTS.md` 做，一张画面一个文件，从墨开始化开的那一刻算起，秒数和分镜对得上。**给放画面的（01、10）**：

1. 第一张以前先 `ear.stop()`，再 `await ctx.load(SHOT_FILES('given'))`；
2. 换到第 n 张的那一刻 `shots.show('given', n)`，同一张变成第二个样子、墨开始化开时 `shots.turns()`（搭地方要花时间，屋子落地的声音跟着它走），每帧 `shots.update(dt)`，暂停时不调就停住；
3. 最后或者跳过时 `shots.stop()`；回标题以后重新建 `Ear`。
4. 按住三秒：按下去 `const h = shots.hold()`，松手或满了 `h.stop()`。纸条、印章仍用 `ui-slip` `ui-seal`。

| 画面 | 文件 | 里面的时刻（秒） |
|---|---|---|
| 还回去 1 到 5 | `end-lead` `end-houses` `end-footstep` `end-nests` `end-bowls` | 三格铅 1.7、2.9、4.1；屋子从第二眼（灯亮起来）开始算，近 0.25、远 1.35，哭 2.55 到 4.2；脚步 0.1 到 2，地板 4.15；风 2.5 停，草 2.5 起；她收碗到 6，水 7.2 到 10.8，扣碗 11.35 |
| 剪绳 1 到 5 | `end-chain` `end-away` `end-tilt` `end-scales` `end-one-more` | 锤子的尾声 3 秒，以后没有；钟 0.9、2.35、3.8、5.25，一声比一声轻；木头 1.45 到 2.6，绳子一个音到完；小秤近处 1.3 先停，最后一杆 4.8；碗 0.95 |
| 站上去 1 到 5 | `end-wind-stops` `end-needle` 街上的 `air-street` `end-far-wind` `end-cools` | 风 1.5 停，问句在这以后；指针 2.36 停，喇叭 2.7，开窗 4.75，倒水 5.75，咳嗽 7.05；第三张和平常走过一样；第五张碗 0.95，汤 6.5 起淡，9.5 没有 |

哭只有呼吸，没有嗓音。剪绳第 2 张没有喊声，也没有别的。改了哪张的时刻，告诉 08。

## 泥床、大梁和影子（程序 `last.py`，自己写的，没有用 Codex）

区域的编号认 `mud` 和 `beam`；换了编号告诉 08。**给 06**：

| 写在哪 | 写什么 | 听见什么 |
|---|---|---|
| 地板的 `look` | `grass` | 软草上的脚步和落地（`mud` 早就是土） |
| `mud` | 不用写 | 几乎没有声音：水隔十来秒滴几下，极远的一声铁一分钟一次。站满 20 秒，标题的曲子完整走一遍，一架琴，82 秒，一趟只有一次 |
| `beam` | 不用写 | 没有风，只有挂在它上面的东西的一个低音，差不多听不见 |
| `airs` | `air-paper` | 堆满纸的屋子，很干，声音不出去。柱子里往上的楼梯写 `air-stairs` |

**怪**：躺不住的、栽下去的、抄写的，每一招都按 02 的时间，最响处就是打到的那一刻。放下重量它收走：`settled`；它再起来也有一声；踩湿墨滑出去：`slid`。
**影子**：只有鼓，没有曲调：打的是标题曲的节奏。血过半第二面鼓跟着打，慢半拍。它举手的时候、坐下以后，鼓停，什么都没有。它用人的招，拖得多长，起手的声音就放多长（`FITS`）。抱下来：布一声，空盘子一声，然后**连空气都没有**，走出第一步才回来。

## 整条路量过一遍（12-27）

`art-tool/build/p08/way.mjs` 按真的规则从第一盏灯走到冷铸坊，打三个大怪，35 分钟，记下每一声；`way.py` 混成一条，`look.py` 按每处空气列出响度。没有人用耳朵听过，下面都是量出来的。

- 走路时中间响度 -30 到 -40，打起来最响 -13 上下（改之前 -11.6），坐下的曲子 -27 到 -28，三场大怪的曲子一样响，都是 -27。
- `LEVEL` 里压低的是在安静里突然冒出来的：大秤转动、远处掉东西、一家子坐下、喇叭、弹开。
- 处决和背刺那一刻只留 `riposte`，打中的那两声不再叠上去。
- 3 秒内又响的，每次高低差 5% 以内；有音高、有拍子的不动（`KEEPS`）。很多声同时响时每声轻一点（`CROWD`）。
- 大剑的打中声比材料响得多，会盖住材料，所以有材料时只留三成，斧子留五成（`OWNED`）。

## 几个一起打，兵器一下一下（12-27）

`way2.mjs` 同样走早秤街、冷铸坊、低盘，另外把三四个怪叫到一起打 30 秒；`told2.py` 量每一声记号比同时响的别的声音高多少；`three.mjs`、`three.py` 量十八件兵器连打三下和重击。

- 两个以上在打时，出手前至少 0.25 秒开始的声音是“记号”（`SIGN`）：它响起后 0.35 秒里别的都轻到六成，只有落下来的那一击和他自己必须知道的（挨打、弹开、破绽）不让。
- 同一片里两种怪的记号太像的，一个调高一点（`turn-lifts` `pave-trembles` `strike-both` `mis-high` `weigh-turns`）。新加怪时用 `apart.py` 比一下。
- 兵器：`STROKES` 写每一下的高低和轻重；只有一两招轻击的兵器数到第三下也按第三下算；重击最低，底下垫 `UNDERNEATH`。这些不再随机高低，不然差别会被抹掉。

## 什么时候取

开头只取 3.2 兆（原来 6.6 兆）。一片自己的声音写在 `PLACES`，到了才取；只有一件兵器或盾用得上的写在 `ITEMS`，拿上才取，以后留着；大秤的两声在大怪开打时取。新加的声音如果只属于一片或一件东西，请写进这两张表。

低盘（12-27 量的）：走到才取 1.8 兆（怪 1.48，地方 0.30）；环境声四种各 0.55 兆，走进哪种取哪种；大怪的四段曲子一共 1.5 兆，开打时才取。早秤街到了取 1.2 兆，冷铸坊 2.1 兆。离开 10 秒没人听的长声音会放掉。
