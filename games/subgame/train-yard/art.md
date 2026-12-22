# 《玩具调车场》图片清单

现在画面全部由程序用形状画出来，没有图片也能玩。图片做好后放进 `assets/`，再在 `look.ts` 的 `IMAGES` 里加一行（例如 `tree: 'tree.png'`），那一样东西就换成图片，其余的不受影响。

显示尺寸写在 `look.ts` 的 `SIZES` 里，文件做成 3 倍大。画布四边按显示尺寸留 2 像素空白，主体居中，全部透明背景。木头轨道、道岔、信号灯和列车上的白色记号由程序画，不做图片。

每条提示词都以东西本身开头，再接上这一段画风，最后一句不能省：

> Glossy painted wooden toy, 3D game icon seen straight from above, soft light from the upper left, bright flat colours, clean edges, no outline, no text, no logo, no border, no ground shadow, transparent background, centred. Only this object, no people, no scenery.

## 第一批：火车（要一起画、一起看）

五种颜色依次是 0 红、1 蓝、2 黄、3 绿、4 紫。五个车头除了颜色必须一模一样，五节车厢也一样。车头朝右，正上方俯视；车头中间要留一块平的空地，程序会在那里画白色记号。

| 名字 / 文件 | 显示尺寸 | 提示词 |
| --- | --- | --- |
| `engine0` 到 `engine4` / engine0.png … | 52×44 | A short toy steam engine in {red / blue / yellow / green / purple} pointing to the right, a dark cab roof at the left end, a small round dark chimney near the right end, a flat plain area in the middle. |
| `car0` 到 `car4` / car0.png … | 46×40 | A short open toy goods waggon in {red / blue / yellow / green / purple}, filled with round light brown wooden balls. |
| `waggon` / waggon.png | 46×40 | A short open toy goods waggon in plain light grey, filled with round light brown wooden balls. |

## 第二批：场上的东西

车站的记号由程序的形状车站自带；换成图片时，记号要画在图片里，必须是纯白、居中、很大。

| 名字 / 文件 | 显示尺寸 | 提示词 |
| --- | --- | --- |
| `station0` / station0.png | 98×104 | The square flat roof of a red toy station seen from above, a white square frame on it, one large white dot in the middle. |
| `station1` / station1.png | 98×104 | The square flat roof of a blue toy station seen from above, a white square frame on it, one large white ring in the middle. |
| `station2` / station2.png | 98×104 | The square flat roof of a yellow toy station seen from above, a white square frame on it, one large white plus sign in the middle. |
| `station3` / station3.png | 98×104 | The square flat roof of a green toy station seen from above, a white square frame on it, two white dots side by side in the middle. |
| `station4` / station4.png | 98×104 | The square flat roof of a purple toy station seen from above, a white square frame on it, one large white horizontal bar in the middle. |
| `tunnel` / tunnel.png | 98×104 | A rounded square green toy hill seen from above, a few pale green round spots, a flat top. |
| `tree` / tree.png | 54×56 | A round green toy tree seen from above. |
| `heart` / heart.png | 40×36 | A plump glossy red heart. |
| `noheart` / noheart.png | 40×36 | A flat dark blue heart, the same shape as the red one. |
| `star` / star.png | 50×50 | A plump golden eight-pointed star. |
| `nostar` / nostar.png | 50×50 | A flat pale grey eight-pointed star, the same shape as the golden one. |

## 封面（给网站用，不进游戏）

| 文件 | 尺寸 | 透明 | 提示词 |
| --- | --- | --- | --- |
| cover.png | 1200×675 | 否 | Curving wooden toy railway tracks on a pale green felt mat, seen from above at a slight angle, a long red toy train with many waggons rolling over a crossing, a short blue toy train waiting at a small red signal, three square toy stations in red, blue and yellow, round toy trees, soft daylight, empty space on the left for a title, no people, no text. |

封面不接上面的画风段。卡片颜色：`#e5484d`（火车红）和 `#cfe8c9`（浅绿）。
