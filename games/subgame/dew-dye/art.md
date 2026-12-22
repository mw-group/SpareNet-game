# 《染露珠》图片清单

现在画面全部由程序用形状画出来，没有图片也能玩。图片做好后放进 `assets/`，再在 `look.ts` 的 `IMAGES` 里加一行（例如 `l: 'l.png'`），那一样东西就换成图片，其余的不受影响。

显示尺寸写在 `look.ts` 的 `SIZES` 里，文件做成 3 倍大。画布四边按显示尺寸留 2 像素空白，主体居中，全部透明背景。

每条提示词都以东西本身开头，再接上这一段画风，最后一句不能省：

> Smooth glossy 3D game icon, soft light from the upper left, clean edges, no outline, no text, no logo, no border, no ground shadow, transparent background, centred. Only this object, no people, no scenery.

## 第一批：六色露珠（决定手感，要一起画、一起看）

六种颜色靠颜色和中间的白色记号两样来区分，看不清颜色的人只靠记号，所以记号必须大、纯白、一模一样粗，不能省。混合色的记号就是两种原色的记号叠在一起。七颗露珠的大小和圆度必须完全相同。

| 名字 / 文件 | 显示尺寸 | 提示词 |
| --- | --- | --- |
| `r` / r.png | 76×76 | A perfectly round red water drop, a bold white dot in the middle. |
| `y` / y.png | 76×76 | A perfectly round yellow water drop, a bold white horizontal bar in the middle. |
| `b` / b.png | 76×76 | A perfectly round blue water drop, a bold white vertical bar in the middle. |
| `o` / o.png | 76×76 | A perfectly round orange water drop, a bold white horizontal bar with a white dot on its centre. |
| `p` / p.png | 76×76 | A perfectly round purple water drop, a bold white vertical bar with a white dot on its centre. |
| `g` / g.png | 76×76 | A perfectly round green water drop, a bold white plus sign in the middle. |
| `w` / w.png | 76×76 | A perfectly round clear colourless water drop, very pale blue, no mark in it. |

## 第二批：瓢虫、石子和花

| 名字 / 文件 | 显示尺寸 | 提示词 |
| --- | --- | --- |
| `l` / l.png | 76×76 | A red ladybug with black spots seen from above, eyes closed, curled up inside a perfectly round pale green water drop. |
| `awake` / awake.png | 76×76 | A red ladybug with black spots seen from above, head up, eyes open, both clear wings spread wide. |
| `s` / s.png | 76×76 | A perfectly round smooth grey pebble with two small dents. |
| `flower` / flower.png | 150×170 | A pink flower seen straight from the front, eight round petals around a large flat empty yellow centre, a short yellow spout pointing up from the centre past the top petals. |
| `leaf` / leaf.png | 100×100 | A single round green leaf seen from above, one pale vein from corner to corner. |
| `star` / star.png | 50×50 | A plump golden eight-pointed star. |
| `nostar` / nostar.png | 50×50 | A flat pale grey-green eight-pointed star, the same shape as the golden one. |

`flower` 会跟着瞄准方向转动，喷嘴必须朝正上方，花心在画布正中央（转动中心就在那里）。

## 封面（给网站用，不进游戏）

| 文件 | 尺寸 | 透明 | 提示词 |
| --- | --- | --- | --- |
| cover.png | 1200×675 | 否 | A cluster of round red, yellow, blue, orange, green and purple dew drops hanging from a leafy green branch, two red ladybugs asleep inside clear drops, one ladybug flying off with open wings, a pink flower below shooting a yellow drop upwards, pale green morning garden, soft sunlight, empty space on the left for a title, no people, no text. |

封面不接上面的画风段。卡片颜色：`#57bd68`（叶绿）和 `#f0605f`（瓢虫红）。
