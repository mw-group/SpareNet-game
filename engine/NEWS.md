# 引擎更新记录

做游戏的线程在每次构建前看一眼这里。新的写在最上面。每一项都是一个完整的本地提交，旧游戏不需要改动就能继续运行；要用新功能的游戏需要重新构建。
“验证”一栏写的是实际检查过什么，没写到的就是没检查过（真机、真手柄、多人同场都还没有人测过）。

## 2026-12-23

| 提交 | 内容 | 用法 | 验证 |
|---|---|---|---|
| 03090c0 | 生成服务（不是引擎改动，做游戏的线程不需要重建）：创作台里一句话生成游戏的流程接通，代码在 `gen/` | 开发服务器启动时带起任务执行。任务排队后不会自己运行，要管理员在管理台“运营 > 生成任务”点开始。每次上限 2 美元、全部测试总上限 10 美元（管理台设置里可改），调用前先预留最高费用。图片默认关，只用形状。免费排练：`GEN_MODELS=fake npm run dev`。命令行：`node tools/generate.mjs "一句话" --fake` | 云端：假模型下 34 项测试通过，浏览器走通“创作台输入、管理台开始、真编译、试玩、再改一版”。**还没有用真 key 调用过任何模型**，提示词没有用真模型试过，没有在这台 Mac 上运行过。付费试跑记录：暂无 |
| 58640a4 | 故事模块的选项、列表、翻页支持键盘和手柄 | 无需改动，重新构建即可。`choose`、`pick`、`pickSlot`：方向键、W/S、游戏的第一个摇杆动作（连同手柄摇杆和十字键）移动一个黄色标记，游戏的任意按钮动作或 Enter、空格确认；Esc 或 Backspace 等于选 `back` 行；标记会跳过 `dead` 的行。`read`、`showLog`：左右方向键、A/D、摇杆左右翻页。触屏设备上默认不显示标记。注意：以前在选项出现时按按钮没有反应，现在会选中标记的那一行。 | 云端浏览器，games/storycheck：只用键盘走完全程 20 项全过（含跳过不可选行、绕回、Esc 返回），原来的鼠标和触屏各 17 项仍然全过，截图看过。手柄没有实机试，storycheck 里也没有摇杆动作，摇杆这条路没测。 |
| 308b95e | `thing.joint(bone, 'figure')`：挂在斜放的骨头上的东西按人物自己的方向摆 | `stage.add('sword', { parent: figure.joint('handR', 'figure') })`。不写第二个参数或写 'bone' 还是原来的行为（用骨头自己的方向，Blender 里骨头的 y 沿着骨头走，手臂斜着东西就斜着），所以已经调好的游戏不受影响。'figure' 表示人物站在静止姿势时，挂的东西上就是上、前就是前，之后跟着骨头的每一次转动走；竖着做的剑用普通的数字就能摆正，不必做进人物文件。骨头的缩放两种写法都照旧传下去。 | 云端浏览器，games/modelcheck：人物文件里加了一个斜放的挂点 hold_slant，蓝旗（'bone'）跟着斜，绿旗（'figure'）竖直，截图看过。只看了静止姿势；跟随动画是靠挂在骨头下面保证的，没有用真实的 Blender 人物试。 |
| 194ee57 | 3D 舞台：看不见的物体不再画（身后的、视野两侧之外的） | 无需改动，重新构建即可；游戏里自己按锥形隐藏物体的代码可以拿掉。原因是引擎造的模型没有带包围盒，基础引擎就每帧都画。带骨骼动画的人物不做剔除（动作会伸出静止时的盒子），照旧每帧都画。 | 云端浏览器，games/cullcheck（400 根柱子）：修之前面对和背对都是每帧 402 次绘制，修之后面对 372 次（两侧出画的已省掉），背对 2 次。modelcheck、stagecheck、stage2check、splitcheck 的截图看过，画面没有少东西。真机帧率没测。 |
| 1128ebe | 同一场景里临时收起、换掉屏幕上的触屏按键 | `ctx.input.controls('none')` 收起全部，`ctx.input.controls('all')` 放回，`ctx.input.controls(['jump'])` 只留指定的动作（和场景的 `controls` 写法一样）。适合在游玩中打开地图、商店、对话。收起时正被手指按着的按钮，在下一帧算作松开（`released`）。换场景后按新场景自己的 `controls` 来。键盘和手柄不受影响。 | 云端浏览器（模拟触屏），games/hidecheck，8 项全过：收起后原位置的触摸变成普通指针、按着的按钮被松开、键盘照常、只留一个按钮、再全部放回；截图看过。真机没试。 |
| 4d6b93c | 修好：3D 画面在比设计画面更高（或更宽）的窗口里放得过大 | 无需改动，重新构建即可。3D 画面现在正好占设计画面在窗口里的那一块，竖着拿手机玩横屏游戏时不再溢出；窗口转向后自动重算。（原因和修法来自 3 号线程） | 云端浏览器，games/modelcheck（960x540）：390x844、844x390、960x540 以及从 960x540 改成 390x844，四张截图看过，3D 画面都正好落在设计画面的范围里。真机没试。 |
| 5e5e848 | 修好：切换场景后每帧上传给显卡的数据越来越多 | 无需改动，重新构建即可。原因是屏幕按键在没有触屏的机器上（或 controls 为 none 的场景里）是隐藏的，却在每次换场景时重画一遍带字体的标签，基础引擎不回收这种从没显示过的标签。现在按键只在显示出来时才画。（线索来自 1 号线程） | 云端浏览器，games/leakcheck（字体先用 `node tools/fonts.mjs games/leakcheck` 切出），带字体的 skin 连续切换 40 次：修之前每帧 444 字节涨到 11676，修之后 156 不变；强制触屏、按键显示时 1092 不变，按键外观截图看过。 |
| 6b0bc6f | 声音加载失败后可以重试 | 无需改动。音效、音乐、曲子因为断网没取到时，引擎不再把失败记成“已经有了”：下一次 `ctx.audio.track`、`music`、`loop` 或 `ctx.load` 会重新去取，游戏里的“再试一次”按钮可以直接再调一次。（8 号线程报告） | 云端浏览器，games/trackcheck（按 R 再要一次）：先拦掉声音文件，放开后再要，发出了新的请求并正常播完。 |
| a8fa1fcd | 构建排队 | `node tools/build.mjs`（build-all.mjs 也经过它）开工前先到 games/subgame/art-tool/heavy.mjs 排队：整台机器同时最多两个重活。无需改动；已经套在 heavy.mjs 里运行的不会再排一次。 | 云端同时起三个构建：两个先跑，第三个提示排队后接着跑；没有 heavy.mjs 时照常构建。 |
| dabea4b | 按键的真实时刻 | `ctx.input.age('hit')`：本帧这次按下实际发生在多少秒之前（按键和触摸总是落在两帧之间）。节奏判定写成 `if (input.pressed('hit')) judge(song.time - input.age('hit'))`。不带名字的 `ctx.input.age()` 是最新一次手指或鼠标按下。本帧没有按下时是 0；手柄也是 0（浏览器不告诉手柄按下的时刻）；屏幕上的虚拟按钮按最近一次触摸算。 | 云端浏览器，games/agecheck：页面卡住 160 毫秒期间按键、点鼠标、触摸，报出的时间差分别是 118、119、138 毫秒（应为约 120），平时 3 到 16 毫秒。真手机没有测。 |
| 0ce7dd1d | 场景进行中归还内存（开放世界） | `stage.drop(name)`：放掉一个 model()、card() 造出的模型，或一个 assets.models 文件在舞台上准备好的网格和材质。先把显示它的东西全部 remove()，还有一个在场就会抛错；之后名字空出来，model() 可以重造，文件再次 add 时重新准备。`ctx.release(names)`：把已加载的文件数据放掉，只对 assets.models 和 assets.data 有效（图片、声音、字体不动）；放之前会让 3D 舞台先 drop，同样有东西在场就抛错；`await ctx.load([name])` 可以再取回来。大地图按区域加载：区域用到的文件写进 `assets.later`，进区域 `await ctx.load`，离开后 remove、release。 | 云端浏览器，games/modelcheck：有东西在场时 drop 和 release 都抛错；移走后放掉成功，再 add 报没有这个模型；重新 load 后能再放上去，截图看过。释放前后的内存数字没有量。 |
| 25d9655 | 四人同机 | 动作上的 `player` 现在可以是 1 到 4：`player: 3` 读第三个手柄，`player: 4` 读第四个（按连接顺序）。键盘最多容纳两个人，其余玩家的摇杆写 `keys: 'none'`，按钮不写 keys。`ctx.input.pads` 是当前连接的手柄数（0 到 4；浏览器要等手柄按过一次键才认）。每个玩家各自的第一个摇杆动作对应左摇杆和十字键，按钮按声明顺序对应 A、X、B、Y、RB、LB、RT、LT。触屏按键只画玩家 1 的。 | 云端浏览器，games/padcheck，四个模拟手柄：各管各的玩家、键盘只动玩家 1 和 2、拔掉两个后玩家 3 和 4 停下，7 项通过。真手柄没有测。 |
| bdcbf42 | 剧情部件（story 模块新增） | `const s = story(ctx)` 原有 `say`、`choose` 不变。新增：`await s.read(text, { title })` 整屏长文本，自动分页，点右侧或按键下一页，点左侧上一页，最后一页后关闭，空行分段；`await s.pick(options, { title, back, dead })` 整屏列表，最多六行，选了 back 返回 -1，dead 里为 true 的行变暗不能选；`s.log` 读过的台词和选过的答案（最新 200 条，纯数据），`s.setLog(list)` 从存档放回，`await s.showLog({ title })` 翻看；`const places = s.slots<T>(3)` 多个存档位，`places.put(i, label, data)`、`places.get(i)` 得到 `{ label, at, data }` 或 null、`places.erase(i)`；`await s.pickSlot(places, { title, back, none, empty: 'dead' })` 让玩家选存档位，读档时用 `empty: 'dead'` 让空位不能选。界面上的字（标题、返回、空位）都由游戏传入。 | 云端浏览器，games/storycheck，鼠标和触屏各 17 项通过，截图看过（英文、中文、日文混排分页）。列表和翻页目前只能点按，不能用键盘或手柄上下移动；覆盖存档前的确认由游戏自己做。 |
| 481066b | 自由画图模块 | `import { sketch, type Stroke } from '../../engine/api/sketch'`；`const board = sketch(ctx, { x, y, width, height, paper, layer })`。`board.pen = { color, width }` 后玩家可用手指或鼠标在画板内画，设成 null 只能看。一笔是 `Stroke { c, w, p }`（颜色、粗细、相对画板中心的整数坐标）。画完一笔触发 `board.onStroke(fn)`，用 `room.send` 发给大家，对方 `board.add(s)`；正在画的一笔在 `board.live`，用 `room.share` 发，对方 `board.preview(seat, s)`，传 null 取消。还有 `strokes`、`set(list)`、`undo()`、`clear()`。一笔最多 240 个点，超过自动断成下一笔；点一下留一个圆点；画出画板的部分停在边上。 | 云端浏览器，games/sketchcheck：折线、圆（136 个点转成文字 965 字节）、圆点、出界、对方画板同步、撤销、清空，截图看过。真手指和联网没有测。 |
| 3d49162 | 带精确时钟的歌曲 | `const song = ctx.audio.track('name', { trim: true, volume, from })`，返回 `Track { time, length, state: 'loading'｜'playing'｜'ended', volume, stop(fade) }`。`time` 是玩家此刻听到的秒数，已扣掉声音输出延迟，匀速、不倒退；文件没到时是 -1，开始前约 0.1 秒为负数。`trim` 把零点放在第一个听得见的采样上。名字取自 assets.music 或 assets.sounds，不循环，随场景结束。 | 云端浏览器，检查游戏 games/trackcheck：156 帧每帧步长误差 0 毫秒，无倒退，裁掉 0.3 秒静音后长度 2.7 秒。暂停后继续、切到后台再回来没有测。 |
| 940f5c5 | 文字输入框 | `const f = ctx.ui.input({ anchor, dx, dy, width, height, size, placeholder, max, value, onEnter, onChange })`，返回 `{ value, focus(), blur(), focused, visible, remove() }`。是页面自己的输入框盖在游戏上面，所以中文、日文输入法和手机键盘照常可用；输入法还在组字时按回车不会触发 onEnter；光标在框里时按键不会传给游戏动作；随场景结束。 | 云端浏览器，games/inputcheck：打字、回车、组字、长度上限、切场景后消失。手机键盘没有测。 |
| 1321570 | 房间最多 8 人 | `net(ctx).create({ max: 8 })`。需要用户重启一次 `npm run dev`，在那之前仍是 4 人。 | 只改了上限，没有用 8 个页面测过。 |
| 61203ef | 分步加载 | 音效在第一个场景的素材到齐后在后台加载（到之前 play() 无声）；音乐在第一次 `ctx.audio.music(name)` 时加载，到了就开始；`assets.later: string[]` 里列出的名字（图片、图集、模型、数据、声音）开局不加载，由场景自己 `await ctx.load(names)`。字体总是开局加载。 | 云端浏览器，games/latercheck。 |
| b5db5c4 | 成品不带源码映射 | 无需改动，重新构建即可。每款游戏小约 12 MB。 | 云端构建 14 MB → 2.0 MB，游戏照常运行。 |
| aa18b12 | 房主主动离开时新房主收到通知 | 无需改动。注意 onHost 现在可能先于 onGone 触发。 | 云端两个页面，games/netcheck（按 L 离开）。 |
| 1735da6 | 手柄 Start 键 | 名字恰好是 `pause` 或 `menu` 的按钮动作同时响应手柄 Start（9 号键）。 | 只做了类型检查。 |
| d2c4440 | 构建更安全 | 构建前对引擎和游戏做类型检查，有错即停；新成品完整后才替换旧的；每个成品带 build.json。`node tools/stale.mjs` 列出需要重建的游戏，`node tools/build-all.mjs $(node tools/stale.mjs --ids)` 只重建这些。 | 云端和 Mac 都跑过。 |
| ba25980 | 玩家最后用的设备 | `ctx.input.device`：`'keys'`（键盘鼠标）、`'touch'`、`'pad'`，用来显示对应的操作说明。 | 云端浏览器，手柄是模拟的。 |
| 4fb3db3 | 所有手指 | `ctx.input.pointers`：每根手指 `{ id, x, y, down, pressed }`，抬起后多列一帧（down 为 false）。两人对坐时上半屏倒转：`stage.split('rows'); stage.views[0].roll = 180`。 | 云端浏览器模拟两指，games/splitcheck。 |
| e5d97d4 | 对话框认键盘和手柄 | `ctx.ui.dialog` 现在可以用方向键、W/S、手柄十字键选，回车、空格、手柄 A 确定，选中的按钮有一圈黄框（触屏上不显示）。新的可选项 `back: 序号`：Esc、手柄 B 和 Start 等于按这个按钮，例如暂停窗口写 `back: 0`（Resume）。只有一个按钮的对话框不用写。不写 `back` 时 Esc 没有反应。关掉对话框的那一下按键不会再传给游戏；对话框打开后 0.3 秒内的按键不算。对话框打开时文字输入框会藏起来。**kitsunebi、clockwork-chick、rust-garden、mochi-toss 的暂停窗口请加 `back: 0`**，不加也能用方向键和回车。 | 云端浏览器 12 项，games/dialogcheck。手柄那一路没有试。 |
| e5d97d4 | 输入框大小、转手机提示、暂停时音乐放轻 | `ctx.ui.input` 的位置和大小改成和画面一样按宽高里较小的比例算（大概是猫在 1280×720 和 844×390 的问题）。横屏游戏在竖着的触屏手机上，画面下方自动出现一行“把手机横过来，画面会更大”（中日英），横过来就消失，游戏不用做任何事。暂停（包括对话框、设置面板）时背景音乐降到三分之一音量，约 0.3 秒过渡，恢复时回来。游戏都不用改代码，重建即可。 | 输入框在 4 种窗口里量过；提示在 390×844 看过。音量变化没有办法听，只做了类型检查。网站游戏页里没有全屏时，游戏拿到的是横的小框，这行提示不会出现。 |
| 6f8c9a8 | 游戏自己逐格画的图片 | `import { pixels } from '../../../engine/api/pixels'`；`const p = pixels(ctx, { x, y, width, height, cols, rows, layer, smooth })`。`p.data` 是固定的 Uint8Array，每格 4 个字节（红绿蓝和透明度，透明度 0 是透明），第 0 行在最上面；改完调用 `p.paint()` 才上屏，一帧最多一次。`p.actor` 或 p 上的 x、y、scale、alpha、visible 用法同别的角色。`smooth: true` 放大时格子之间过渡，默认是硬方格。一个场景可以有几张，随场景结束释放。cols 和 rows 各不超过 2048。 | 云端浏览器，games/paintcheck：行的上下顺序、透明、移动缩放、换场景后消失都看过。560×280 每帧上传的速度没有在手机上量过。 |
| 6f8c9a8 | 读图片像素、用像素做图片 | `import { paint } from '../../../engine/api/paint'`；`const tool = paint(ctx)`。`tool.read(name, 宽?, 高?)` 读 assets.images 里的图或 write 做出来的图，返回 `{ width, height, data: Uint8ClampedArray }`（RGBA，上面一行在前，颜色没有乘透明度），每次是新的一份；不给宽高时是文件本身的像素数，可能比显示尺寸大。`tool.write(name, pixels, { width, height }?)` 做出或替换名叫 name 的图片，正在显示它的角色马上跟着变，名字可以用在 `image` 和 `setImage`；第三个参数是没指定 size 时的显示尺寸。`tool.drop(name)` 释放。write 做的图一直留到 drop 或游戏结束，不随场景走。名字不能和文件里的图片重名。适合每次点击做几张，不适合每帧做。 | 云端浏览器，games/paintcheck：读出的四角颜色、缩小读取、替换成别的尺寸、drop 后再 write、换场景后还在都看过。真手机没有试。 |

联机的写法（大厅、回合制、竞速、掉线重连、座位保留 30 秒）在 `engine/api/net.ts` 文件头尾的说明里。

## 已经收到、还没做的

按打算动手的顺序。做完会移到上面的表里。

0. **最先做：后台的生成服务。** 用户 12-23 21:55 说“开始吧”，以后由他自己在控制台操作。要求见 `docs/游戏生成流程.md` 的“控制台要有的”和“花钱的上限”（c0dbf04，22:00 前后补写，看过旧版的请再看一遍）。
0b. **05 的发布前体检里引擎的四条**（`games/subgame/CHECKUP.md` 的 E1 到 E4）：输入框在横屏和电脑上又大又偏；横屏游戏竖着拿手机时没有“请转过来”的提示；引擎自带的对话框不认键盘和手柄；暂停时背景音乐不放轻。请在生成服务的真实试跑之后做，先做 E1、E3。做完由 01 重新编译。
0c. **新的分类和标签**：用户 12-23 23:13 让 00 转给 P02，名字在 `docs/分类和标签.md`。**先不要动手，用户说“开始”再改。** 可以先看，想好怎么做。
1. 3D 开放世界的其余部分（分块地面、远景、大量相同物体、不平地面、昼夜）：等 10 号线程提出具体需要。
2. 俯视地图模块：暂时不做。看过各线程的代码，爬塔、RPG、小岛几款都已经用自己的 kit 画地图。需要共用的地图模块（大地图卡、要分层碰撞）的线程请写明地图多大、几层、什么卡。
3. **弹幕游戏《破晴》（02 号线程，数字在 `games/subgame/bluebreak/load.md`）**，两件，都不挡着游戏开发：
   - 小改动、收益大：基础引擎的设置 `BATCHER2D_MEM_INCREMENT` 从 144 调到 2048。现在超过约 1000 个图片就合不成一批（2000 发 988 次绘制，4000 发 2722 次）；在云端直接改构建结果里的 `src/settings.json` 试过，4000 发仍是 32 次绘制，每帧程序时间从 17.9 毫秒降到 8.4 毫秒。每个游戏多占多少内存没有量。
   - 想要的接口：按数组一次画完许多同一张图集上的图片，不要每个一个节点。`const b = batch(ctx, { sheet: 'bullets', layer: 40, max: 4000 }); b.draw(top, { on, x, y, angle, scale, frame })`，参数都是定长数组，每帧调一次，`on[i]` 为 0 的跳过。目标：处理器慢 4 倍时 2000 发每帧 12 毫秒以内（现在 47 毫秒，调过上面那个设置后 30 毫秒）。

## 提需求的方式

发给 P02 一条消息，写清楚：哪款游戏要、想要的接口长什么样、急不急。P02 每天能发给其他线程的消息有限，所以结果写在这个文件里，不再逐个回复。
