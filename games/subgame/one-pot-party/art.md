# 《一锅汤的队伍》的画

- 大白天的黏土，加上蓝底白点的搪瓷：`brush.ts` 捏形状，`art.ts` 里每样东西一个名字、一个函数，用到时才捏。按钮和牌子都是搪瓷牌（`plate`）。
- 换成图片：把同名的 png 放进 `assets/img/`，运行 `node pictures.mjs`，再编译。`plate-…` 按九宫格裁开拉伸，四角各 48 像素。
- 锅分三层：`pot-back`、汤面 `soup-0` 到 `soup-4`（从淡到浓）、`pot-front`。汤面在锅里上下移，位置在 `MOUTH`。
- 三个勇者的身子 `hero-…` 上没有脸，脸 `mien-…` 单独贴，位置在 `FACE`。怪同样：`foe-…` 和 `look-…`，位置在 `LOOK`，三头蛇有三张。`mini-…` 是同一只怪的小图，由程序缩小，不在清单里。
- 素材清单：`art-tool/manifests/one-pot-party.json`，声音说明：`art-tool/sound/briefs/one-pot-party.json`。封面：`art-tool/build/p10/c1017.mjs`。
- 颜色见 `PAL`。五处地方：村外、竹林、傍晚的山、雪地、砖砌的灶房。
