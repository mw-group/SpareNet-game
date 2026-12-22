# 《积木高尔夫》图片清单

现在画面全部由程序用形状画出来，没有图片也能玩。图片做好后放进 `assets/`，再在 `look.ts` 的 `IMAGES` 里加一行（例如 `cup: 'cup.png'`），那一样东西就换成图片，其余的不受影响。

显示尺寸写在 `look.ts` 的 `SIZES` 里，文件做成 3 倍大。画布四边按显示尺寸留 2 像素空白，主体居中，全部透明背景。墙、水、蜂蜜、磁带、毛巾、坑、传送带、鼓、门和火车每洞大小都不同，由程序画，不做图片。

每条提示词都以东西本身开头，再接上这一段画风，最后一句不能省：

> Smooth glossy plastic toy, 3D game icon seen straight from above, soft light from the upper left, bright flat colours, clean edges, no outline, no text, no logo, no border, no ground shadow, transparent background, centred. Only this object, no people, no scenery.

## 第一批：四种球（玩法全靠它们，要一起画、一起看）

四颗球的球身必须一样大（显示直径 30 像素），缩小后一眼就能分清。湿球和蜂蜜球的画布大一圈，多出来的地方给水膜和蜂蜜。磁球在滚动时会转。

| 名字 / 文件 | 显示尺寸 | 提示词 |
| --- | --- | --- |
| `ball-dry` / ball-dry.png | 34×34 | A plain white golf ball with a few large shallow dimples. |
| `ball-wet` / ball-wet.png | 42×42 | A golf ball completely covered in shiny bright blue water, one large white highlight, a thin pale blue film of water around it. |
| `ball-honey` / ball-honey.png | 42×42 | A golf ball completely covered in thick amber honey, three fat drips bulging out at its lower edge. |
| `ball-magnet` / ball-magnet.png | 36×36 | A ball with a bright red upper half and a bright blue lower half, a white band between the halves. |

## 第二批：场上的东西

| 名字 / 文件 | 显示尺寸 | 提示词 |
| --- | --- | --- |
| `cup` / cup.png | 56×56 | A round golf hole seen straight from above, dark navy inside, a thin silver grey rim. |
| `flag` / flag.png | 84×180 | A small red toy flag on a thin grey pole, seen from the front, the flag points to the right. |
| `magnet` / magnet.png | 56×60 | A red horseshoe magnet with white tips pointing down, lying on a round dark blue disc. |
| `pipe` / pipe.png | 70×70 | The round open end of a thick green toy pipe seen straight into the opening, dark green inside. |
| `mouth` / mouth.png | 62×62 | The round open end of a pale mint green toy pipe seen straight into the opening, green inside. |
| `button` / button.png | 70×70 | A round purple push button standing up from a round light grey base. |
| `pressed` / pressed.png | 70×70 | A round dark purple push button pressed flat into a round light grey base. |
| `star` / star.png | 50×50 | A plump golden eight-pointed star. |
| `nostar` / nostar.png | 50×50 | A flat pale grey eight-pointed star, the same shape as the golden one. |

`flag` 的旗杆脚要在画布正中央（那里就是球洞），所以画布下半截是空的。

## 封面（给网站用，不进游戏）

| 文件 | 尺寸 | 透明 | 提示词 |
| --- | --- | --- | --- |
| cover.png | 1200×675 | 否 | A miniature golf course built from bright red, blue, yellow and green plastic toy bricks on a cream floor, seen from above at a slight angle, a honey covered golf ball rolling towards a hole with a small red flag, a blue water puddle, an amber honey puddle, a small orange toy train, a pink toy drum, soft daylight, empty space on the left for a title, no people, no text. |

封面不接上面的画风段。卡片颜色：`#2f86e0`（积木蓝）和 `#ffc42e`（积木黄）。
