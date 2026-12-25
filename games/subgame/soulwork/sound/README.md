# 声音：名字和什么时候响

声音由 Codex 照 `../../art-tool/sound/briefs/soulwork.json` 做，`install.mjs` 放进 `assets/sfx` 并写出 `sounds.ts`。
播放：`hear(ctx, 'swing')`，有几个变化的会自动换着放，不要自己写 `swing1`。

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
| `foe-down` `souls` | 敌人倒下；魂飞到身上时，比倒下晚约 0.5 秒 |
| `death` | 玩家死。其他声音在 0.3 秒内收掉 |

不放背景音乐：平时只有风和脚步，Boss 战才有曲子。环境声、休息点、怪物的叫声和 Boss 的曲子等世界定了再加到这张表。
