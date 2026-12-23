# 《百鬼夜行》图片清单

全部放在 `assets/img/`，PNG，按下面的像素尺寸直接输出（引擎按原始像素显示，不缩放）。
图片到了以后，在 `kit.ts` 的 `READY` 里加一行 `名字: 'img/名字.png'`，这一个就从色块换成图片，其余照旧，可以一张一张换。
动作由程序做，不用精灵表：会动的角色拆成几张图，在关节处转（见“动作”一节）。

## 所有图共用的画风（加在每条提示词前面）

> Original 2D mobile game sprite, flat vector-like shapes with soft cel shading, thick dark navy outline (#141a33), rounded cute-but-eerie proportions, Japanese summer-night festival mood, soft moonlight from the upper left, readable at small size on a dark blue-green ground. Single subject, centred, facing right, full body, no text, no letters, no watermark, no border, no ground shadow. Entirely original design, not resembling any existing game, anime or brand character.

## 角色（透明背景）

| 名字 | 尺寸 | 提示词（接在共用画风后面） |
| --- | --- | --- |
| `hero` | 64×80 | A small young talisman apprentice in a loose cream robe with wide sleeves and red trousers, tall black court cap, determined round face, one hand holding a blank paper slip. |
| `lantern` | 48×56 | A floating orange paper lantern spirit with one big round eye, a small pink tongue hanging from a tear in the paper, dark wooden rims at top and bottom. |
| `wisp` | 44×44 | A tiny pale-blue ghost flame with two dot eyes and a curled tail, glowing softly. |
| `umbrella` | 60×64 | A purple oiled-paper umbrella spirit with a single eye on the canopy, hopping on its bamboo handle. |
| `wall` | 80×88 | A stubborn slab of old grey plaster wall with a heavy brow, two dim yellow eyes, a crack across one corner and a bit of moss. |
| `crow` | 60×44 | A blue-violet night crow in a fast dive, wings swept back, golden beak pointing right, side view. |
| `ink` | 52×52 | A teal ceramic ink pot spirit with glowing yellow eyes under its rim, a blob of black ink bubbling out of the top. |
| `boss` | 230×230 | The Lord of the Night: a huge round body of dark violet cloud, two curved bone-coloured horns, one giant central eye with a red iris, many small yellow eyes around it, a wide mouth with two fangs. Front view. |
| `shiki` | 36×40 | A folded white paper doll spirit with outstretched arms and a small red dot on its head, faint pink glow. |

## 场景小物（透明背景）

| 名字 | 尺寸 | 提示词 |
| --- | --- | --- |
| `stoneLantern` | 108×120 | A weathered stone shrine lantern with a warm candle light inside, soft round glow around it, seen slightly from above. |
| `grass` | 32×28 | A small tuft of dark green-blue grass, low contrast, no outline. |
| `peach` | 36×36 | A plump pink charm peach with one green leaf, soft glow. |

`shot`（符纸）、`bullet`（墨弹）、`gem`、`gemBig`（魂）也用图片，见最后的“打磨”一节。

## 背景（不透明）

| 名字 | 尺寸 | 提示词 |
| --- | --- | --- |
| `sky-night` | 540×1400 | Portrait background, no characters: deep indigo night sky, large pale-gold full moon at the upper right about one third from the top, layered dark hills, flat empty dark path across the bottom 30 percent. Calm centre with low detail for menu text. |
| `sky-day` | 540×1400 | The same place and composition at sunrise: warm peach and orange sky, pale sun where the moon was, brown hills, empty path across the bottom 30 percent. Calm centre. |

## 能力图标（透明背景，圆形印章，84×84）

共同提示词：`Round seal-shaped ability icon, solid coloured disc with a slightly rough stamped edge, one simple cream-coloured pictogram in the middle, no text.`

| 名字 | 底色 | 图案 |
| --- | --- | --- |
| `icon-ofuda` | #d8433b | three fanned paper slips |
| `icon-haste` | #3f8fd8 | a writing brush with speed lines |
| `icon-power` | #c96a2b | a large ink drop |
| `icon-pierce` | #7a55c7 | a paper slip passing through a ring |
| `icon-barrier` | #2f9e94 | a circle of rope with zigzag paper streamers |
| `icon-shiki` | #b34a86 | a paper doll |
| `icon-thunder` | #b8932a | a lightning bolt |
| `icon-bell` | #5a8f3c | a round bell with a ribbon |
| `icon-sandal` | #4d6fb5 | a straw sandal |
| `icon-sake` | #a8573f | a small sake bottle and cup |
| `icon-peach` | #d67a94 | a peach |

## 网站封面

| 名字 | 尺寸 | 提示词 |
| --- | --- | --- |
| `cover`（不进游戏包） | 1280×720 | Key art: the small talisman apprentice in the centre foreground seen from behind, throwing glowing paper slips, surrounded by a crowd of lantern, umbrella, wall and ink pot spirits, the huge one-eyed Lord of the Night looming in front of a golden moon. No text. |

## 先后顺序

先出 `hero`、`lantern`、`boss` 三张定画风，满意后再出其余的。合计 27 张（9 个角色、4 个小物、2 张背景、11 个图标、1 张封面）。

## 打磨：整个游戏的样子

- 颜色只用六种：墨 #12141f、夜靛 #1d2b4a、和纸 #f3e6c8、朱漆 #c8372d、金 #e0b054，魂用青玉 #7fe6cf。
- 字：标题、按钮、能力名用毛笔字（日文 Yuji Boku，中文和英文 Ma Shan Zheng），要快读的字用粗明体（Kaisei Tokumin、Noto Serif SC）。文字改了以后运行 `node tools/fonts.mjs games/subgame/hyakki`。
- 按钮是朱漆和墨漆描金，能力卡是和纸，成绩板是藏蓝纸配金框，上面的数字放在小漆牌里。
- 特效都在 `effects.ts`：符纸打中飞纸屑；妖怪化成墨散开；雷落下一道分叉的光和一圈余波；铃是一圈玉色波纹；结界是注连绳圆环；捡魂有青玉光点；升级是一笔圆相；首领从紫墨里浮出来；天亮飘花瓣。
- 不震动画面，不快速闪烁，每个特效都短。
- 地上的小物调暗一些，让魂和妖怪跳出来。

新图片（提示词在 `../art-tool/manifests/hyakki.json`）：
`btn-main`、`btn-side`、`card`、`panel`、`plaque`、`bar`（九宫格）；`ground`（可拼接）；`lily`、`jizo`、`mossrock`、`stump`；`shot`、`bullet`、`gem`、`gemBig`；`w-` 开头的九张是白色特效图，颜色由游戏上。
`light`、`dark`、`red` 和上了色的 `sigil`、`stroke-ink`、`stroke-red` 由 `make-light.mjs` 生成。

## 声音

标题曲 `title`；行进曲 `night1` 到 `night4`（每分钟 112 拍，各 16 小节，和声一样）每分钟换一段，越来越热闹，只在每四小节的头上换，用 `swell` 接过去（1.07 秒处落在新曲的第一拍）；首领曲 `battle`（128 拍）在 `boss` 的 0.95 秒那一击上开始。改了速度要同时改 `kit.ts` 的 `FOUR_BARS`。连着捡魂光时 `soul1` 到 `soul5` 一级一级升高。

声音由 Codex 按 `../art-tool/sound/briefs/hyakki.json` 里写的需求设计，全部由 `sound/make.py` 算出来，没有素材。改需求或要求改进：`../art-tool/sound/README.md`。播放用 `sounds.ts` 的 `hear()`，常响的音效有几个变化，自动换着放。

## 动作

- 一个角色拆成几张图，`kit.ts` 的 `RIGS` 写每张图接在哪里，`animate` 写妖怪怎么动，`run.ts` 的 `drawHero` 写主角怎么动。上半身始终是同一张图，只有腿、手和翅膀转，所以走起来不抖。
- 主角：`heroBody`（正面）、`heroBack`（往上走时）、`heroLeg`（两条腿用同一张）、`heroArm`（拿符的手）。走路迈腿，站着轻轻呼吸，出手前举手、手上聚光，出手时甩出去。
- 乌鸦：`crowBody`、`crowWing`（两只翅膀用同一张）。
- 伞、墙、墨壶的部件是从原图上切下来的，不用另画：换了原图以后运行 `node games/subgame/hyakki/make-parts.mjs`，切的位置写在里面。
- 每个角色脚下有一块影子（`shadow`），跳起来时变小变淡。

## 院子里的东西

规则在 `yard.ts`（没有图片，只管位置、挡路、绕路），用处在 `run.ts` 的 `tend`、`use`、`gate`、`swallow`。

| 东西 | 图 | 用处 |
| --- | --- | --- |
| 石灯笼 ×3 | `lanternOut` 熄灭（`make-parts.mjs` 从点着的那张改色）、`stoneLantern` 点着 | 走近就点着，弹开并灼烧周围的妖怪，6 秒后熄灭 |
| 鸟居 ×1 | `torii` | 穿过去清掉空中的墨弹、弹开妖怪、跑得快 4 秒；走地的妖怪过不去 |
| 水井 ×1 | `well` | 灯笼妖和伞妖会掉进去，满五只浮出一个大魂 |
| 地藏 ×1 | `jizo` | 受伤时走近恢复 15 点体力 |
| 青苔石 ×3、树桩 ×2 | `mossrock`、`stump` | 挡路、挡墨弹；夜之主撞上石头或石灯笼会晕 |

能用的时候有一圈柔光，用过以后光灭，过一会儿再亮。东西之间最少留 140 像素的路，不会把人围住。

## 两人一起

- 第二位主角 `hero2`、`heroBody2`、`heroBack2`、`heroArm2`、`heroLeg2` 是第一位的图把红色转成青色，用 `make-partner.py` 生成；主角的图换了以后再运行一次。
- 单人的一夜不变。两人时院子大一些（`yard.ts` 的 `TWO`），妖怪的数量、体力和升级要的魂写在 `run.ts` 的 `MANY`。
- 同一台设备：一个镜头，站得远一些（1.25 倍），两人不能走出画面；升级时左右各选各的。
- 网上（`link.ts` 开头写了规则）：每一页只判定自己的主角；妖怪由它正在追的那位主角的那一页来带；伤害只相加，谁先到都一样，所以生死、祓除数和等级两边总是相同；放新妖怪、开始升级、宣布结束由房主的那一页说。一个人选能力或暂停时两边都停。
- 倒下的人，同伴在旁边站三秒扶起来；两人都倒下就输。对方离开以后一个人继续，妖怪恢复到单人的数量。
- 排行榜：两人用单独的 `two` 榜，最高分存在 `bestTwo`。
