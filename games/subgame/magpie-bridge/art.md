# 《鹊桥》图片清单

现在画面全部由程序用形状画出来，没有图片也能玩。图片做好后放进 `assets/`，再在 `main.ts` 的 `IMAGES` 里加一行（例如 `star0: 'star0.png'`），那一样东西就换成图片，其余的不受影响。

表里的尺寸是显示尺寸，写在 `main.ts` 的 `SIZES` 里；文件本身做成 3 倍大。画布四边按显示尺寸留 2 像素空白，主体居中。全部要透明背景。

## 共同的画风（每条提示词前面都加上这一段）

> Flat, rounded, hand-painted mobile game icon. Soft moonlight from the upper left, thick simple shapes, clean edges, no outline, no text, no logo, no border, no shadow on the ground. Quiet East Asian star festival night mood. Original design, not resembling any existing character or brand.

## 第一批：星石（最影响手感，先做）

四种星石靠颜色、轮廓和中间的记号三样来区分，轮廓一定不能画得相近。星石会缩小到 22 像素显示在“下一个”里，所以细节要少。

| 名字 / 文件 | 显示尺寸 | 提示词 |
| --- | --- | --- |
| `star0` / star0.png | 74×74 | A perfectly round polished rose-pink gemstone with one pale ring in the centre. |
| `star1` / star1.png | 74×74 | A diamond-shaped (square standing on its corner) golden-yellow gemstone with a small pale diamond in the centre. |
| `star2` / star2.png | 74×74 | A square turquoise gemstone with softly rounded corners and two pale horizontal bars across the middle. |
| `star3` / star3.png | 74×74 | A six-pointed violet gemstone, short blunt points, with a pale plus sign in the centre. |
| `moonstone` / moonstone.png | 74×74 | A round creamy-white glowing full moon with three soft pale craters. |
| `cloud` / cloud.png | 78×74 | A small puffy blue-grey night cloud, three round lobes, dull and heavy, clearly not a gemstone. |

## 第二批：人物和喜鹊

| 名字 / 文件 | 显示尺寸 | 提示词 |
| --- | --- | --- |
| `weaver` / weaver.png | 90×110 | Full figure of a small round-faced weaver princess standing, pink flowing robe with a golden sash, black hair in two loops, gentle smile, facing the viewer. |
| `herder` / herder.png | 90×110 | Full figure of a small round-faced young cowherd standing, blue robe with a white sash, black topknot with a green ribbon, gentle smile, facing the viewer. Same size and style as the weaver princess. |
| `magpie` / magpie.png | 84×60 | A small magpie flying to the right, wings raised, deep blue back and wings, white belly, long tail pointing left, golden beak. |

## 第三批：封面（给网站用，不进游戏）

| 文件 | 尺寸 | 透明 | 提示词 |
| --- | --- | --- | --- |
| cover.png | 1200×675 | 否 | A huge pale full moon over the Milky Way at night, a curved bridge made of flying magpies from the left bank to the right bank, a weaver princess in pink on the left, a cowherd in blue on the right, a row of rose, gold, turquoise and violet gemstones glowing in the river below, deep indigo sky, empty space at the top for a title. |

卡片颜色：`#e8557f`（织女粉）和 `#181945`（夜空蓝）。
