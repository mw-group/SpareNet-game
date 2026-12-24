# 《一副盔甲四个人》的画

- 黏土摄影棚：`brush.ts` 捏形状（圆边、指纹、左上一盏暖灯、背后一道紫光），`art.ts` 里每样东西一个名字、一个函数，用到时才捏。只有剑、盾、靴、盔是亮的金属（`Pic.metal`）。
- 换成图片：把同名的 png 放进 `assets/img/`，运行 `node pictures.mjs`，再编译。`plate-…` 按九宫格裁开拉伸，四角各 48 像素。
- 四个朋友分三层：身子 `pal-…`、脸 `mien-…`、帽子 `hat-…`。戴上头盔就不画帽子。脸的位置在 `headOf`。
- 怪的身子 `foe-…` 上没有脸，脸 `glare-…` 单独贴，位置在 `LOOK`（双头鹅有两张）。`mini-…` 是同一只怪的小图，由程序缩小，不在清单里。
- 素材清单：`art-tool/manifests/one-armour.json`，声音说明：`art-tool/sound/briefs/one-armour.json`。封面：`art-tool/build/p10/c1016.mjs`。
- 颜色见 `PAL`。五处地方各一个底色：紫、深绿、暗红、夜蓝、橙粉。
