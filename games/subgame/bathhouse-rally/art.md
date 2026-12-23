# 汤屋乒乓 / ゆあがり卓球 / Bathhouse Rally

老温泉旅馆里的乒乓球。四个人：小虎、阿菊婆婆、烧炉大叔、小枫；四个地方：晚上的休息厅、雪中露天汤、锅炉房、傍晚的晾衣台。竖屏 540×960。

## 玩法

- 单人对馆里的人（三档）、同机两个人（面对面或并排）、网上两个人；一局或三局两胜，11 分、多两分。
- 一划就是一拍：方向是落点，速度是力量，向下是削球，划弯是侧旋；点一下是安全球。键盘 A D W S + 空格、方向键 + 回车，手柄摇杆 + A。
- 人自己跑位，玩家只决定什么时候打、怎么打。白圈收拢到球上就是最好的时机，前后 0.065 秒内是「正好」。第一档的时机放宽到 1.6 倍。
- 旋转看颜色：橙色上旋，蓝色下旋。来回越长，球越快。

## 文件

| 文件 | 内容 |
| --- | --- |
| ball.ts | 球的飞行、旋转、弹跳、过网，只用加减乘除和开方，两台机器算出来一样 |
| score.ts / rally.ts / ai.ts | 计分 / 一场比赛（没有画面）/ 馆里四个人的打法和三档强度 |
| court.ts | 3D：场地、球、影子、尾巴、落点、白圈、人和镜头 |
| play.ts | 手指、键盘、手柄变成击球；比分、文字、声音、联网、结算 |
| lobby.ts / panel.ts / skin.ts / effects.ts / text.ts | 开房间 / 按钮 / 样子 / 粒子 / 三种语言 |
| check-ball.mjs | `node --experimental-strip-types check-ball.mjs`：一万多拍都要过网、落台、来得及回 |
| check-rally.mjs | `node --experimental-transform-types check-rally.mjs`：几百局，看来回长度和胜率 |

## 联网

只传球离开球拍那一刻的数据，或者「没接到」。打没打到由自己的设备决定；球飞向对方时，这边按线路的来回时间放慢一点，所以网络慢也不会把球判没。刷新页面后按顺序重算已打过的球；有人离开，由馆里的人接着打。

## 重做

- 图片：`../art-tool/manifests/bathhouse-rally.json`，`node ../art-tool/draw.mjs --game bathhouse-rally --wait`
- 声音：`../art-tool/sound/briefs/bathhouse-rally.json`，见 `../art-tool/sound/README.md`
- 模型：`Blender -b --factory-startup -P blender/people.py`（人和动作）、`blender/inn.py`（球台、球拍、场地）。挥拍 0.24 秒时球拍碰球，发球 0.55 秒；改动作后要逐帧看球拍是不是碰在球上。
- 字体：改了文字后 `node tools/fonts.mjs games/subgame/bathhouse-rally`
