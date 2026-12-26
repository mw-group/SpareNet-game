# 声音

声音由 Codex 照两份需求做：`../../art-tool/sound/briefs/soulwork.json`（战斗和走路）和 `soulwork-world.json`（环境、怪物、大秤、音乐）。

| 文件 | 做什么 |
|---|---|
| `ear.ts` | 听一步里发生的事，看身体，放声音。主程序只调 `tell` 和 `update`，不用自己挑名字 |
| `install.mjs` | 把两批声音放进 `assets/sfx`，写 `sounds.ts` |
| `fight.py` `world.py` | 算出声音的程序，再跑一遍结果一样 |
| `check-ear.mjs` | 用真的规则打几场、走一段，查名字都在、出手的声音对得上、不挤成一团 |
| `mix.py` | 把上面那几场混成能听的文件 |
| `FIELD-PILLAR.md` | 坠物原和秤柱中段的声音单子，还没有做声音 |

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
- 怪物的每一招响什么，写在 `ear.ts` 的 `SAYS`，招式改名或加新招要告诉 08。预备的声音正好在打中那一刻结束，闭着眼也躲得开。
- 某种敌人独有的声音还要写进 `VOICES`：它在的场景才取进内存，走远就放掉。漏写的话 `check-world.mjs` 会报错。`check-ear.mjs` 会查有没有放一个不在内存里的声音，也查正在响的会不会被放掉。
- 所在的地方由地形自己决定：头上有顶是厅里，旁边是深渊是悬崖，四面有墙是坑，其他是关口的风。新的一片不用填。
- 灯的火声来自 `Area.lamps`，看见之前先听见。
- 大怪的曲子三段，同一个速度，越轻越快：剩 68% 换第二段，飘起来换第三段。
- 平时没有音乐。

## 名字

| 名字 | 什么时候响 |
|---|---|
| `swing` `swing-heavy` | 武器真正挥出去的那一刻，不是按键的那一刻。`swing` 最响处在开头 0.1 秒内，`swing-heavy` 在 0.15 秒 |
| `hit` `hit-heavy` | 碰到怪物的那一帧。停顿也从这一帧开始 |
| `hit-bone` `hit-stone` `hit-iron` | 骨头，墙和石头身体，铁甲。每种敌人在数据里写自己的材料 |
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
| 音乐 `title` `lamp` `boss1` `boss2` `boss3` | 标题，坐在灯旁，大怪三段 |
