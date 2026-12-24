# 《口袋里的七招》的画

- 像素画：屏幕 4 个单位是一个像素。`pix.ts` 是画像素的小工具，圆的东西用 `ball`（左上受光，三种深浅，交界处交错）。`art.ts` 里每样东西一个名字、一个函数，用到时才画。
- 换成图片：把同名的 png 放进 `assets/img/`，运行 `node pictures.mjs`，再编译。`plate-…` 按九宫格裁开拉伸，四角各 48 像素。
- 阿角 `tuck-0` 到 `tuck-5` 只是布袋的花色不同，花色在 `CLOTHS`；脸 `mien-…` 单独贴，位置在 `TUCK`。
- 二十四只妖怪 `foe-0` 到 `foe-23`，按路上的先后排。身上没有眼睛，眼睛 `look-…` 单独贴，位置在 `LOOK`；两个头的用小一号的 `look-…-s`。
- 二十五招的图 `m-…`，底下那块布的颜色在 `HUES`：打人的红，它睡觉是月光蓝，一眼数得出还剩几张。
- 三处地方 `land-0` 到 `land-2`：早上的竹林、午后的晒谷场、傍晚的松树岭。脚站的线是 `FEET`。
- 素材清单：`art-tool/manifests/seven-in-the-sack.json`，声音说明：`art-tool/sound/briefs/seven-in-the-sack.json`。封面：`art-tool/build/p10/c1018.mjs`。
