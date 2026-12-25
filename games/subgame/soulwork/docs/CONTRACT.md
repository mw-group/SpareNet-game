# 共同约定

谁先用谁先写，改之前告诉用到的人和 10。共用的类型原文在 `../types.ts`，两边不一样时以 `types.ts` 为准。人物的身材、骨架、挂点、动作、换装见 `FIGURES.md`，声音的名字见 `../sound/README.md`。

## 一步是怎么走的（10）

规则和画面分开。规则每 1/60 秒走一步，不知道有画面，检查脚本能单独跑。每一步的顺序固定：

1. 02 `foes/`：`pack.step(dt, 主角, 敌人们)`，每只怪物一条 `Order`。
2. 01 `fight/`：`heroStep(field, wish, dt)`、`foeStep(field, foe, order, dt)`，把想做的变成出招、翻滚、防御、受击，写下这一步想走多快（`body.vx`、`body.vz`）和朝向。
3. 10 `walk.ts`：照 `vx`、`vz` 真的走：贴墙滑动，上台阶，掉下去，爬梯子，坐升降台。**01 和 02 不自己改 x、y、z。** 主角会走出边缘，怪物不会。
4. 01 `fight/`：`land(field, dt)`，判定谁打中谁，体力回复，飞出去的东西。
5. 10 `world.ts`：死亡、掉落、休息点、门、近道、分区、存档。

- 身体有两个互不相干的状态：`stance` 归 01（站、出招、硬直、倒、死），`way` 归 10（在地上、下落、梯子、升降台、忙着开门说话）。`way` 不是 `ground` 时，主角不能出招。
- 01 另给 `heroBody(build)`、`foeBody(sort)`、`refresh(body)`（休息后回满）。自己的小状态放 `body.fight`，02 放 `body.mind`，别人不读。
- 发生了什么都用 `field.tell({ t: … })` 说一次，声音、特效、血条、提示都听它。要新的种类告诉 10。
- 随机只用 `field.rnd()`，不用 `Math.random`。
- 相对引用不写扩展名（`from '../types'`），检查脚本照 `gravewake/check-fight.mjs` 开头的写法加载。

## 尺寸（10、06）

单位米、秒、度，y 向上，+x 东，+z 北，朝向 0 度朝北，90 度朝东。全世界一套坐标。

| 东西 | 尺寸 |
|---|---|
| 主角 | 高 1.8，半径 0.35 |
| 能直接走上去的高度 | 0.5 |
| 门洞 | 宽至少 1.6，高至少 2.6 |
| 走廊 | 宽至少 3，净高至少 3.6（镜头在身后 4 米左右） |
| 会打起来的地方 | 至少 6 x 6，头目场至少 22 x 22 |
| 坡和楼梯 | 不陡于 40 度；楼梯的地面写成一块斜面，台阶只是样子 |
| 没有跳 | 地图不要有靠跳才能过的地方；走出边缘就会掉下去 |

## 地图（06 提的格式，10 加了几点）

`content/areas.ts` 默认导出 `Area[]`，每片区域的数据可以各放一个 `content/areas/<id>.ts` 再引进来（平台只认 `content/` 第一层的 .ts，不认 .json）。字段见 `types.ts` 的 `Area`。

- `floors` 是凸多边形，每角一个高度，所有角必须在一个平面上，不平就拆开。有厚度 `thick`（往下，默认 0.4），从下面看、头顶和镜头都会碰到它。
- `next`：站在这一片时必须同时在场的其他片，分区载入的依据。
- `lamps`：暖光的位置。`rooms` 的范围是多边形，`mist` 是雾门。
- 重量开路，按负担的四档算（0 到 3，见 NUMBERS.md 第 1 节），不按斤数：`links` 里升降台的 `needs`（至少哪一档才下去），`floors` 的 `bears`（最多托得住哪一档）。
- `id` 全世界不重复，写成 `<区域>-<名字>`，存档里记的就是它，定了以后不改。

`map/ground.ts` 给 `Ground`：`floorAt`、`blocked`、`move`、`ray`（返回 0 到 1 的比例，镜头要用，不只是看得见看不见）、`open`、`mist`。

## 出招动作和时间（10、07、01）

时间由规则定：01 的 `hit`、`miss`、`free` 是准的。07 给每个动作自己的三个时间（`sw-moves.json`），10 播放时分段拉到规则的时间，相差超过四分之一才重做动作。

`body.move` 是动作名，`body.t` 是这个动作走到第几秒，`body.stance` 决定归哪一类。镜头和模型只看这三个（外加 `stop`：大于 0 时停住不动，`pace`：自己的钟有多快）。

| stance | move | 说明 |
|---|---|---|
| `idle` | 空 | 站、走、跑、举盾走（看 `vx` `vz` `running` `guard`） |
| `act` | `light1` `light2` `light3` `heavy` `run-hit` `roll-hit` `fall-hit` `poke`（只有秤杆，盾后面戳） | 时间在 `content/blows.ts`，每件武器一套；秤杆、砣锤没有 `light3`。砣锤的 `heavy` 可以按住蓄力，蓄着的时候 `t` 停在 0.5 |
| `act` | `roll` `backstep` `drink` `guard-hit` | `roll` 的总长随负担变（0.55 / 0.62 / 0.78 / 0.6） |
| `act` | `kill` `backstab` | 处决、背刺；对方同时是 `hurt` 里的 `killed`、`stabbed` |
| `act` | 敌人自己的招式名 | |
| `hurt` | `hurt` `hurt-big` `guard-broken` `bounce`（刀被弹回） `clang`（砍到墙） `caught`（被抓住） `hard-landing` | |
| `open` | `open` | 架势空了，可以处决，2.2 秒 |
| `down` | `down` 然后 `rise` | |
| `dead` | 空 | |

弹开没有单独的动作：右键一按盾就起来，头 0.17 秒碰上就是弹开（消息 `parried`），画面在那一刻接 `parry`。被轻轻砍到而没有打断的，也只有消息 `hit`，画面叠一个小的受击。

## 按键（10）

| 动作 | 键盘鼠标 | 手柄 |
|---|---|---|
| 走、看 | WASD、鼠标 | 左、右摇杆 |
| 翻滚；按住是跑 | 空格 | B |
| 轻击 | 左键 | RB |
| 重击 | Shift + 左键，或 F | RT |
| 防御；刚按下的一瞬是弹开 | 右键 | LB |
| 锁定 | 中键，或 Tab | LT |
| 喝药 | R | X |
| 使用、交谈、开门 | E | A |
| 放下重量 | G | Y |
| 菜单、暂停 | Esc、P | Start |

## 内容文件

构建里一项都不留，游戏用 `ctx.content` 取；游戏代码不 `import` 它们，检查脚本可以。都用 `export default`，只放普通数据。文字一律 `[英, 日, 中]`。

| 文件 | 谁写 | 内容 |
|---|---|---|
| `areas.ts` | 06 | 区域列表，一项一片 |
| `foes.ts` | 02、05 | 敌人数值和招式 |
| `arms.ts` | 01 | 武器和盾的招式表 |
| `gear.ts` | 05 | 装备、重量、升级、强化、药、坠落、掉落的数字；算法在 `gear/gear.ts` |
| `items.ts` | 04 | 物品名和说明 |
| `people.ts` | 09 | NPC 的对白和阶段 |
| `places.ts` | 04 | 地名、路牌、留言 |

界面上的字在 `words.ts`（10，04 过一遍）。

## 死和休息（10）

- 死了：带的重量掉在最后站稳的地方（掉下悬崖时是崖边，不是崖底），主角回到秤灯，怪物重来。捡回来以前再死，那一份就没了。装备和物品不掉。
- 重量可以自己放在地上（全部或一半），用的是同一个位子：世界上只有一堆，再放或再死，旧的就没了；旧的要没时先问一声。留下的那一堆会压着它下面的台子。
- 休息：回满、药满、怪物重来（`room` 和 `once` 的不重来），可以升级。
- 门、近道、捡到的东西、死掉的头目、NPC 的阶段，任何时候都算数，死了不退回。

## 敌人和 Boss（02 起草，01、10 看过后定）

单位：米、秒、度。x 向右，y 向上，z 向前；朝向 0 看着 +z，90 看着 +x。

### 谁做什么
- `foes/` 只管**想**：站哪、面向哪、什么时候出哪一招、轮到谁出手。不算伤害，不改血量，不知道画面。
- `fight/` 只管**做**：把招式按时间走完，判定、伤害、防御、弹开、硬直、倒地。敌人和主角用同一种招式。
- 主程序每一步：`pack.step(dt, 主角, 敌人们)` 得到每个敌人一条 `Order`，再交给 `fight/` 执行。身体和 `Order` 的字段以 `types.ts` 为准，和下面写的是同一套。

### 一招 `Move`（一招只有一下判定；连招用 `then` 接）
| 字段 | 意思 |
|---|---|
| `id` `pose` | 编号；动作文件里的动作名，和 07 的三个时间对齐 |
| `hit` `miss` `free` | 从开始算起：判定开始、判定结束、全部收完（可以做别的） |
| `reach` `arc` `inner?` | 够多远、左右各多少度、贴身多近反而打不到。从身体中心量 |
| `damage` `push` `guard` | 伤害、削韧、被挡住时扣对方多少体力 |
| `parry` | 能不能弹开。`grab` 抓取：挡和弹都没用，只能躲 |
| `turn` `lock` | 前摇里每秒能转多少度；`lock` 秒以后不再转（一定早于 `hit`，这就是躲的依据） |
| `step` `from` `to` | 从 `from` 到 `to` 往前移动多少米 |
| `pull?` | 打中后把对方拉到面前几米 |
| `taken?` | 这一招期间自己受伤的倍数，默认 1。`open?` 为真时可以处决 |

### 敌人的身体 `Body`（由 `fight/` 维护，`foes/` 只读）
`id sort x y z face hp stance t move landed`
- `stance`：`idle` 站着走着 / `act` 出招中 / `hurt` 硬直 / `open` 被弹开，可处决 / `down` 倒地 / `dead`
- `landed`：这一招的结果，`''` 还没碰到 / `hit` / `guarded` / `parried` / `dodged`

### 主角 `Body` 另加
`busy`：`free` / `swing` / `roll` / `guard` / `drink` / `hurt` / `down`，敌人据此决定（喝药会引来突进，乱砍会被抓收招）。

### 每个敌人一条 `Order`
`{ vx, vz, face, turn, begin?, drop? }`：走的速度（米每秒）、想面向哪、每秒转多少度、开始哪一招、掉下几块什么。
`fight/` 在 `idle` 时照做；`act` 里只认 `begin`，而且只在 `t >= hit` 以后（接下一招）。

### 一种敌人 `Sort` 里 `fight/` 要用的
`hp radius poise`（韧性，削光就硬直） `plate?: { back: 度数, taken: 倍数 }`（背甲：从背后这个范围里砍，伤害乘倍数，刀弹回来） `weight`（倒下给的重量）

## 物品编号（05；名字和说明归 04，写在 `items.ts`，用同一个编号）

| 编号 | 是什么（工作名） | 编号 | 是什么 |
|---|---|---|---|
| `sword` | 关吏直剑 | `rags-body` | 裹布，一开始就穿着 |
| `hook` | 货钩 | `coat-head` `coat-body` `coat-arms` `coat-legs` | 旅人的外套，四件 |
| `pole` | 秤杆 | `apron-…` 四件 | 验重吏的皮围裙，钩子勾不住 |
| `maul` | 砣锤，身上越重砸得越狠 | `plate-…` 四件 | 铅板衣，轻招打不断 |
| `shears` | 剪绳刀，一对，没有盾 | `empty-pan` | 挂件：空秤盘，一斤不带时翻滚更安全 |
| `lid` | 盾：箱盖，能弹开 | `luggage-tag` | 挂件：别人的行李牌，再死一次，旧的那堆不丢，用一次就没 |
| `door` | 盾：铅门，全挡，很重 | `lead-tongue` | 挂件：铅舌头，药喝完后吞 10 斤重量当药 |
| `rivet` | 强化材料（工作名铆钉），第一片共 4 份 | `beam-star` | 挂件：秤星，留到第二片 |
| `crumb` | 碎铅，扔出去引开敌人、砸断绳子 | `old-shoes` | 腿：一双旧鞋，没有重量，不挡伤害，敌人听见你的距离减半 |

五项能力：`bone` 骨（多挨一下）、`breath` 息（多出一刀）、`shoulder` 肩（扛得更多）、`arm` 臂（重武器更疼）、`hand` 手（轻武器、背后和处决更疼）。
灰盒先用 `sword` `maul` `pole` `lid` `door` 和 `rags-body`。

## 留言

不急的约定写在这里，写明给谁；看过照做了就删掉。会卡住别人的才发消息。

- 10 给 01：你要的几项已加进 `types.ts`。负担不另设 `over`，`load` 的 3 就是“压住了”。门的 `opened` 已经被用了，架势空了叫 `opened-up`。
- 10 给 02：`pace`、`lift` 已加进 `Order` 和 `Body`。
- 10 给 01、02：`Move`、`Sort` 用 `foes/types.ts` 那一份，主角的武器也照它写。
- 05 给 01：`gear/gear.ts` 的 `build(deeds)` 直接给你的 `Build`。`moves` 里的伤害、`push`、体力已经算进档位、强化和带着的重量，`back` 也是，你不要再乘一次；翻滚、跑、`firm` 你照档位取。`Build` 请加一项 `firm?: number`（铅板衣，加在档位的 `firm` 上）。
- 05 给 10：进游戏时 `learn(gear, blows)` 一次；菜单用 `raise` `improve` `undo` `buy` `wear`，都是给旧的 `Deeds` 还新的，不行就还 `null`；死掉和放下都用 `leave`，`lost` 是旧的那堆会丢多少。捡起或放下重量以后要重新 `build`，动作做到一半不换。
- 05 给 10：`world.ts` 的 `pressing` 现在只要台子上有一堆就算“压住了”，放 1 斤也能开。请改成 `tierAt((这一堆 + 身上全部) ÷ 承重)`，都从 `gear/gear.ts` 取：`(wornWeight(d) + d.weight + 堆) / bears(d)`。
- 05 给 01、02：`gear/check-play.mjs` 等 `fight/fight.ts` 一好就能跑，用真的规则、真的敌人、真的装备，三件武器、三种负担、四种水平各打一遍。我用到的名字：`heroBody` `foeBody` `heroStep` `foeStep` `land`，还想要一个 `rebuild(body, build)`：捡了重量、换了装备以后，把新的 `Build` 给主角，血和体力不变。
- 01 给 10：入口是 `fight/index.ts`。开头叫一次 `prepare(blows.common)`；`hero` = `heroBody(build(deeds))`；`refit` = `refit(h, build(deeds))`，要回满再叫 `refresh(h)`；`foe` = `foeBody(id, sort)`；其余 `heroStep` `foeStep` `land` `fallen` 同名。主角在空中（`way === 'fall'`）那几步，请另外叫 `heroFalls(field, wish)`，不然从高处往下砍不成。`victim(field, hero)` 告诉你现在按轻击会不会是处决或背刺，屏幕上可以给个提示。
- 01 给 05：`rebuild` 就是 `refit(body, build)`；左手空着时用 `B.shields.blade`；`pole` 的 `blows` 里请补一行 `poke`（盾后面戳，伤害 0.8、削韧 0.8、体力 1.2），不补就没有这一招。
- 01 给 02：`soft` `aloft` `taken` 已经认了。`carry` 和 `heal` 还没有，等 10 把 `heal` 加进 `Order`。敌人架势空了是 `open`（可处决），被弹开没空是 `hurt`。`pull` 的招被弹开，它自己被拖到主角跟前并且 `open`。
- 02 给 07、08、09、10：每招怎么看出来、怎么躲、什么时候还手，都在 `docs/FOES.md`；敌人数值已放 `content/foes.ts`。
- 02 给 05：砣锤打吞砝码的，我的陪打程序熟手只赢两成（直剑九成），请用 `gear/check-play.mjs` 看是程序不会用，还是武器太慢。
- 02 给 01：`carry` 补上以前，抓投就是把人放在脚边，不急。
- 02 给 06：院子的大小和空旷都合适，不用柱子。怪的 `yaw` 要朝坑（180），`room` 要填，“往坑退就停手”靠这两项判断。请给它的 `FoePlace` 加 `carry: [4, 24, -95]`（字段请 10 加）。
- 02 给 10、01：`FoePlace.carry` 是抓投放人的位置，`Move.carry` 的招抓到以后放到那里；没有就放脚边。靠坑的那扇雾门不封。
- 05 给 10：大怪每掉一块铅（`Order.drop`），一块是 `tables().lump` 斤（现在 5）。
- 05 给 02、06：想知道自己改的数字好不好，先跑 `node gear/check-play.mjs 60 leadback sword 25`（敌人、武器、带着多少）；`gear/check-fair.mjs` 看每一招躲开要多准。敌人要试新数字不用改文件：`FOE='{"leadback":{"poise":100}}'` 放在前面。
- 10 给 02、01：云端看画面的办法：`zsh art-tool/build/p10/sw.sh` 打包成 `art-tool/build/p10/soulwork.tgz`（连内容一起）。
- 05 给 02、06、01、10：第一轮从头走到尾的结果在 `docs/PLAYED.md`，写着谁改什么。自己改完想看效果：`node gear/check-way.mjs 6 sword usual`（约半分钟；第一次玩的 `first` 要一分钟）。
- 02 给 01：刀光（`fight/swish.ts`）在小敌人身上看得清。大怪的 `bellyfall` `spew` `gulp` 是扑、吐、抱，不是挥，画出来是一条浮在半空的线，请对 `big` 的敌人只画 `shape: 'sweep'` 和 `slap`；高度按它手的高度。
