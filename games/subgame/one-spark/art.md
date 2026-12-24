# 《一粒火星过雨夜》的画

- 刮画：`scratch.ts` 是刮刀（深色底、色块、顺着形状的细刮线、亮边），`art.ts` 里每样东西一个名字、一个函数，用到时才刮。
- 换成图片：把同名的 png 放进 `assets/img/`，运行 `node pictures.mjs`，再编译。`plate-…` 按九宫格裁开拉伸，四角各 48 像素。
- 黑夜是一整张盖在最上面的深蓝（`night`），中间一个洞跟着火星走，洞的大小就是亮度；洞底下垫一层暖光（`halo`）。这两张和表示还剩多少的 `ring-0` 到 `ring-24` 由程序算，不在素材清单里。
- 东西在烧的时候，`char-…` 慢慢盖住 `it-…`，两张要对得上；烧完换成 `ash`。
- 地面每种两张，左右互相接得上。
- 素材清单：`art-tool/manifests/one-spark.json`，声音说明：`art-tool/sound/briefs/one-spark.json`。封面：`art-tool/build/p10/c1015.mjs` 用游戏里的画拼成。
- 颜色见 `PAL`。暖色只给火、灯和火照到的地方。
