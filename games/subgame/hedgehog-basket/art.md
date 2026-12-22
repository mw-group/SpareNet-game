# 《刺猬采蘑菇》图片清单

现在画面全部由程序用形状画出来，没有图片也能玩。图片做好后放进 `assets/`，再在 `look.ts` 的 `IMAGES` 里加一行（例如 `good: 'good.png'`），那一样东西就换成图片，其余的不受影响。

显示尺寸写在 `look.ts` 的 `SIZES` 里，文件做成 3 倍大。画布四边按显示尺寸留 2 像素空白，主体居中，全部透明背景。数字、圆形和菱形的底、插牌以外的记号、按钮都由程序画，不做图片。

每条提示词都以东西本身开头，再接上这一段画风，最后一句不能省：

> Glossy rounded 3D game icon, soft light from the upper left, bright flat autumn colours, clean edges, no outline, no text, no logo, no border, no ground shadow, transparent background, centred. Only this object, no people, no scenery.

## 第一批：蘑菇（要一起画、一起看）

好蘑菇和毒蘑菇除了颜色，形状也必须一眼分得开：一个又圆又宽、没有斑点，一个又尖又高、有白色大圆点。在 50 像素宽时也要看得清。

| 名字 / 文件 | 显示尺寸 | 提示词 |
| --- | --- | --- |
| `good` / good.png | 68×66 | A wide round mushroom with a smooth plain orange brown cap and a short thick cream stem, front view. |
| `bad` / bad.png | 68×72 | A tall pointed cone mushroom with a deep purple cap, four large white round spots and a thin pale lilac stem, front view. |

## 第二批：场上的东西

四片叶子大小、形状一样，只换颜色；要接近方形、铺满画布，因为它们是盖住格子的牌。

| 名字 / 文件 | 显示尺寸 | 提示词 |
| --- | --- | --- |
| `leaf0` / leaf0.png | 90×90 | A broad orange autumn leaf in the shape of a rounded square tile, light veins, thick soft edge, seen straight from above. |
| `leaf1` / leaf1.png | 90×90 | A broad brick red autumn leaf in the shape of a rounded square tile, light veins, thick soft edge, seen straight from above. |
| `leaf2` / leaf2.png | 90×90 | A broad golden yellow autumn leaf in the shape of a rounded square tile, light veins, thick soft edge, seen straight from above. |
| `leaf3` / leaf3.png | 90×90 | A broad olive green autumn leaf in the shape of a rounded square tile, light veins, thick soft edge, seen straight from above. |
| `stone` / stone.png | 82×66 | A smooth flat grey pebble with one pale highlight. |
| `sign` / sign.png | 66×82 | A purple diamond warning board with a white rim and one large white exclamation mark, on a short brown wooden post, front view. |

## 第三批：刺猬和界面

| 名字 / 文件 | 显示尺寸 | 提示词 |
| --- | --- | --- |
| `hedgehog` / hedgehog.png | 156×136 | A round hedgehog in side view facing right, dark brown spines on its back, cream face, small black nose, one black eye, short feet, nothing on its back. |
| `basket` / basket.png | 66×66 | A small woven brown basket with a high round handle, empty, front view. |
| `heart` / heart.png | 40×36 | A plump red heart with one pale highlight. |
| `noheart` / noheart.png | 40×36 | A plump dark brown heart, matt, without highlight. |
| `star` / star.png | 50×50 | A plump golden five pointed star. |
| `nostar` / nostar.png | 50×50 | A plump pale beige five pointed star, matt. |

标题画面里刺猬会放大到 1.8 倍（281×245），文件按这个尺寸做 3 倍更清楚。蘑菇由程序放到刺猬背上，所以刺猬图片背上不能有东西。

## 封面

| 文件 | 尺寸 | 提示词 |
| --- | --- | --- |
| `cover.png` | 1672×941 | A cheerful round hedgehog carrying orange brown mushrooms on its spines walks through a moss covered autumn forest floor, broad square leaves in orange, red and yellow around it, two purple pointed mushrooms with white spots on the right side, warm morning light, glossy rounded 3D game art, no text, no logo, no people. |
