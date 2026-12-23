# 《轰隆球馆》说明

十瓶保龄球：一个人打、和电脑比、同机 2 到 4 人、网上 2 到 4 人。

## 文件

| 文件 | 内容 |
| --- | --- |
| `pins.ts` | 球和瓶的物理。同样的投球，结果永远一样（只用加减乘除和开方） |
| `rules.ts` | 十格计分 |
| `match.ts` | 不带画面的一局 |
| `ai.ts` | 四个动物各自的投法，三档强弱 |
| `alley.ts` | 3D 球馆、人物、镜头、扫瓶机 |
| `play.ts` | 一局的过程、手势、按键、记分牌、结算 |
| `lobby.ts` | 网上的房间 |
| `check-pins.mjs`、`check-rules.mjs`、`check-club.mjs` | 用脚本检查物理、计分、电脑强弱 |

## 不能改的规则

- 镜头只慢慢跟，不晃。
- 投出去的方向、速度、转动只在 `throw()` 里定一次。真人的手每次有一点点偏差，在 `human()` 里。
- 网上只传投球和结果：投的人先在自己机器上算完，把结果一起发出去，别人以它为准。每一球有编号，同一编号只认先到的。
- 自己 45 秒不投，由电脑代投；有人离开，由房主的机器代投。
- 模型文件里的 +x 在画面左边，所以 `club.py` 里动作左右对调，球拿在 `handL`。

## 画面

图片由 Codex 画，要求在 `../art-tool/manifests/rumble-alley.json`。重画一张：在 Mac 上 `node games/subgame/art-tool/draw.mjs --game rumble-alley --only 名字 --redo --wait`。

模型由 Blender 脚本做：`blender/club.py` 四个动物，`blender/hall.py` 球、瓶和四座球馆。重做：`/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P club.py -- club0`。

## 声音

由 Codex 做，要求在 `../art-tool/sound/briefs/rumble-alley.json`。球滚的声音 `roll` 是循环音，必须保持 WAV。
