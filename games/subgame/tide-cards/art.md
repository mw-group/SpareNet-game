# 《潮汐接龙》图片清单

现在画面全部由程序用形状画出来，没有图片也能玩。图片做好后放进 `assets/`，再在 `look.ts` 的 `IMAGES` 里加一行（例如 `bucket: 'bucket.png'`），那一样东西就换成图片，其余的不受影响。

显示尺寸写在 `look.ts` 的 `SIZES` 里，文件做成 3 倍大。画布四边按显示尺寸留 2 像素空白，主体居中，全部透明背景。

**牌面不做图片。** 数字和花色由程序画，在手机上才能保证清楚；海水、浪花和木托盘也由程序画。

每条提示词都以东西本身开头，再接上这一段画风，最后一句不能省：

> Smooth glossy 3D game icon, soft sunlight from the upper left, bright flat colours, clean edges, no outline, no text, no logo, no border, no ground shadow, transparent background, centred. Only this object, no people, no scenery.

| 名字 / 文件 | 显示尺寸 | 提示词 |
| --- | --- | --- |
| `back` / back.png | 100×144 | The back of a playing card seen straight from the front, upright, rounded corners, a thin white edge, deep sea blue with one large pale blue crescent moon in the middle and four small pale dots near the corners. |
| `shell` / shell.png | 78×70 | A single coral pink scallop shell seen from the front, five clear ribs, the narrow end at the bottom. |
| `bucket` / bucket.png | 96×92 | A small red toy beach bucket seen from the front, full of clear blue water, a grey handle standing up. |
| `starfish` / starfish.png | 66×66 | An orange starfish with five round arms seen from above, a few pale dots on it. |
| `crab` / crab.png | 106×76 | A small round red crab seen from the front, two big claws held up, two eyes with black pupils. |
| `star` / star.png | 50×50 | A plump golden eight-pointed star. |
| `nostar` / nostar.png | 50×50 | A flat pale grey-blue eight-pointed star, the same shape as the golden one. |

`back` 不接画风段里的 “centred” 一词，牌要占满画布（只留 2 像素）。`shell` 画在白色牌面中间，颜色要够深。

## 封面（给网站用，不进游戏）

| 文件 | 尺寸 | 透明 | 提示词 |
| --- | --- | --- | --- |
| cover.png | 1200×675 | 否 | Seven plain white playing cards with simple red hearts and black spades standing in golden beach sand, a gentle blue wave with white foam washing over the lower cards, a small red crab and an orange starfish next to them, a red toy bucket, warm morning light, empty space on the left for a title, no people, no text, no numbers. |

封面不接上面的画风段。卡片颜色：`#1f8fc4`（海蓝）和 `#f6e2b5`（沙色）。
