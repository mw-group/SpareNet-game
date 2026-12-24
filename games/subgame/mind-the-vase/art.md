# 《别砸那只花瓶》的画

- 剪纸戏台：`cut.ts` 是剪刀（一层纸有毛边、纸纹和投影），`art.ts` 里每样东西一个名字、一个函数，用到时才剪。
- 换成图片：把同名的 png 放进 `assets/img/`，运行 `node pictures.mjs`，再编译。`plate-…` 按九宫格裁开拉伸，四角各 48 像素。
- 人是木偶：头、身子、一条胳膊、一条腿各一张（`Puppet`），胳膊和腿的转轴在图的上边中间；`head-…-x` 是晕了的脸，`head-man-o` 是花瓶碎的那半秒。
- 车身上的补丁按十二家做没做过来画，名字是 `van-` 加十二个 0 或 1；新车是 `van-new`。
- 素材清单：`art-tool/manifests/mind-the-vase.json`，声音说明：`art-tool/sound/briefs/mind-the-vase.json`。封面：`art-tool/build/p10/c1014.mjs` 用游戏里的画拼成。
- 颜色见 `PAL`。红色只给三样东西：头巾、大按钮、快要砸坏的价签。
