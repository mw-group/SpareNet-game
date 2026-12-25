# 共同约定

谁先用谁先写，改之前告诉用到的人。人物的身材、骨架、动作见 FIGURES.md。

## 敌人和 Boss（02 起草，01、10 看过后定）

单位：米、秒、度。x 向右，y 向上，z 向前；朝向 0 看着 +z，90 看着 +x。

### 谁做什么
- `foes/` 只管**想**：站哪、面向哪、什么时候出哪一招、轮到谁出手。不算伤害，不改血量，不知道画面。
- `fight/` 只管**做**：把招式按时间走完，判定、伤害、防御、弹开、硬直、倒地。敌人和主角用同一种招式。
- 主程序每一步：`pack.step(dt, 主角, 敌人们)` 得到每个敌人一条 `Order`，再交给 `fight/` 执行。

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
