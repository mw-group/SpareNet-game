# 《圆规腿》的画

- 真正的低像素：整块画面 180×320 点，一格地 16 点，每一帧由 `screen.ts` 重画。静止的东西画一次存着，见 `art.ts`。
- `art.ts` 里每样东西一个名字、一个函数。换成图片：把同名的 png 放进 `assets/img/`，运行 `node pictures.mjs`，再编译。图片会按原来的点数缩小了用，所以要给清楚的像素画。`plate-…` 按九宫格裁开拉伸，四角各 48 像素。
- 人只有身子是图，两条腿是画出来的线（`play.ts` 的 `yoichi()`），因为腿的长短和方向每一帧都不同。木屐 `clog-花样-方向`，方向 0 朝右，顺时针数到 7。
- 夜市的街（`street()`）是一整段程序画，要换成图片得先拆开。
- 素材清单：`art-tool/manifests/compass-legs.json`，声音说明：`art-tool/sound/briefs/compass-legs.json`。封面：`art-tool/build/p10/c1011.mjs` 用游戏里的画拼成。
- 颜色见 `PAL`。全场最红的是木屐 #ea3f3a，灯是 #ff9b42，别的都让着它们。
