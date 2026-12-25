# 《够一米五》的画

- 远处和十五样游乐设施是黑板上的彩色粉笔画（`chalk`、`rub`，线条有断口，颜色是用粉笔侧面蹭上去的）；人和路上的东西是剪纸，白边加一点影子（`cut`）。
- 风衣分五段画：`legs-*`、`skirt`、`chest`、`top-*`，越往上歪得越多，程序照“晃”的大小摆。换图时每段的中心要留在原处。
- 一米是 132 点。地面高度在 `play.ts` 的 `G`。木尺的红杆正好在 1.5 米。
- 看守的眼神是一片淡黄的光，慢慢亮起来，不闪。
- 底板 `plate-*` 按大小现画，有了图片文件就切九块拉伸。
- 换成图片：把同名的 png 放进 `assets/img/`，运行 `node pictures.mjs`，再编译。`plate-…` 按九宫格裁开拉伸，四角各 48 像素。
- 素材清单：`art-tool/manifests/tall-enough.json`，声音说明：`art-tool/sound/briefs/tall-enough.json`。封面是 `art.ts` 里名叫 `cover` 的一张。
